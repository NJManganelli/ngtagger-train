"""Support for the SmartPixels combinatorics omnibus (spix_combinatorics_omnibus.py).

PROVENANCE FROM THE NANO. A nano does not record the CMSSW build (git) it was made
with; what it does record is every module's configuration, in the ParameterSets
tree. ``pset_blob`` reads that blob, ``module_params`` parses one module's
top-level parameters, ``producer_params`` follows a SmartPixels track table to the
L1SmartPixelsTrackProducer that wrote it (its refit configuration: useAngles,
windows, maxKFUpdates, ...) and ``rechit_params`` finds the SmartPixelsRecHitProducer
(the angle source and the emulator's sigma table, ``emuSigmaSet``). The build hash
must be supplied by the caller (omnibus --build-hash).

THE SIGMA TABLE. ``SigmaTable`` evaluates the emulator's angle-resolution tables
(correctionlib JSON: category on the surface code, binning on |reported cot|,
clamped at the top edge), so a study can compare measured widths with the
sigma the refit was given, bin by bin.

REPORT HELPERS. ``Pages`` (a study's own figures and tables, collected), ``legend_below`` /
``legends_outside`` (legends moved off the data, per the figure format), and the
project's resolution convention ``core_rms`` / ``full_rms`` (eval_refitq/sub2gev).
"""
from __future__ import annotations

import datetime
import glob
import hashlib
import importlib.util
import json
import os
import re
import subprocess

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(rel, name):
    sp = importlib.util.spec_from_file_location(name, os.path.join(_HERE, rel))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


# the project convention: iterative 3-sigma clip about the mean, RMS about zero of
# the kept core (bias counts) -> (core RMS, fraction outside the core)
_S2 = _load(os.path.join("..", "sub2gev", "common.py"), "_sub2gev_common")
core_rms, full_rms = _S2.core_rms, _S2.full_rms


def width68(x):
    """(q84 - q16) / 2: the definition of the emulator sigma table's entries."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if x.size < 20:
        return float("nan")
    lo, hi = np.percentile(x, [15.865, 84.135])
    return float(0.5 * (hi - lo))


def coverage(pull, ks=(1.0, 2.0, 3.0)):
    """Fraction of |pull| < k for each k (Gaussian: 0.683, 0.954, 0.997)."""
    p = np.asarray(pull, float)
    p = p[np.isfinite(p)]
    return {f"lt{k:g}": (float(np.mean(np.abs(p) < k)) if p.size else float("nan")) for k in ks}


GAUSS_COVERAGE = {"lt1": 0.6827, "lt2": 0.9545, "lt3": 0.9973}


# --------------------------------------------------------------------------
# ParameterSets
# --------------------------------------------------------------------------
_PARAM_RE = re.compile(rb"([A-Za-z0-9_@]+)=\+([A-Za-z])\(((?:[^()]|\([^()]*\))*)\)")


def pset_blob(path):
    """The raw ParameterSets blob of a nano (empty bytes when absent)."""
    import uproot
    with uproot.open(path) as F:
        if "ParameterSets" not in F:
            return b""
        br = F["ParameterSets"]["IdToParameterSetsBlobs"]
        return b"".join(bytes(br.basket(i).data) for i in range(br.num_baskets))


def _record(blob, start):
    """The '<...>' record enclosing position `start` (balanced on '<' / '>')."""
    i = blob.rfind(b"<", 0, start)
    depth = 0
    for j in range(i, len(blob)):
        c = blob[j:j + 1]
        if c == b"<":
            depth += 1
        elif c == b">":
            depth -= 1
            if depth == 0:
                return blob[i:j + 1]
    return blob[i:]


def _decode(kind, raw):
    s = raw.decode("latin-1")
    if kind in "Zz":
        if kind == "z":
            return [x for x in s.strip("{}").replace("\x00", "").split(",") if x]
        return s.replace("\x00", "")
    if kind == "B":
        return s == "true"
    if kind in "IUiuLl":
        return int(s.lstrip("+")) if s.lstrip("+-").isdigit() else s
    if kind == "D":
        return float(s)
    if kind == "d":
        return [float(x) for x in s.strip("{}").split(",") if x]
    if kind == "F":                     # FileInPath: "V001 <relative path> <n> <absolute>"
        parts = s.split()
        return parts[1] if len(parts) > 1 else s
    return s                            # InputTag (t), nested sets (P), ...


def module_params(blob, label):
    """{parameter: value} of the module `label`'s top-level parameters (nested
    parameter sets are kept as raw strings). None when the label is absent."""
    k = blob.find(b"@module_label=+Z(" + label.encode() + b"\x00)")
    if k < 0:
        return None
    rec = _record(blob, k)
    out = {}
    for m in _PARAM_RE.finditer(rec):
        name = m.group(1).decode()
        if name not in out:
            out[name] = _decode(m.group(2).decode(), m.group(3))
    return out


def flat_table_src(blob, table):
    """Label of the producer whose collection the flat table `table` is written from."""
    m = re.search(rb"@module_type=\+Z\(L1TTTrackFlatTableProducer[\x00 ]?\);[^>]*?name=\+Z\("
                  + re.escape(table.encode()) + rb"[\x00 ]?\);[^>]*?src=\+t\(([^:)]+)", blob)
    return m.group(1).decode() if m else None


def flat_table_srcs(blob, table):
    """Labels of every producer a flat table named `table` is written from (a streamlined job's file carries the whole
    job's configuration: one such table producer per detector scenario)."""
    return [m.group(1).decode() for m in re.finditer(
        rb"@module_type=\+Z\(L1TTTrackFlatTableProducer[\x00 ]?\);[^>]*?name=\+Z\(" + re.escape(table.encode())
        + rb"[\x00 ]?\);[^>]*?src=\+t\(([^:)]+)", blob)]


def producer_params(blob, track_table, mask=None):
    """Parameters of the L1SmartPixelsTrackProducer behind `track_table`, or None. Several candidates (a streamlined
    job's file): the one whose smartPixelsActiveLayers is `mask` ("1100" form); refused without a mask or when not
    exactly one matches."""
    labs = list(dict.fromkeys(flat_table_srcs(blob, track_table)))
    if len(labs) <= 1:
        lab = labs[0] if labs else None
        return (lab, module_params(blob, lab)) if lab else (None, None)
    cands = [(lab, module_params(blob, lab)) for lab in labs]
    pick = [c for c in cands if mask is not None and c[1].get("smartPixelsActiveLayers") == mask]
    if len(pick) != 1:
        raise RuntimeError(f"{len(labs)} producers behind {track_table} and {len(pick)} with activeLayers {mask!r}")
    return pick[0]


def rechit_params(blob):
    """(label, parameters) of the SmartPixelsRecHitProducer (angle source, emu tables)."""
    m = re.search(rb"@module_label=\+Z\(([^\x00)]+)\x00\);@module_type=\+Z\(SmartPixelsRecHitProducer", blob)
    if not m:
        return None, None
    lab = m.group(1).decode()
    return lab, module_params(blob, lab)


# producer parameter -> ot_refit_projection.PRODUCER_DEFAULTS key
_REFIT_KEYS = {"seedlessRefitUseAngles": "useAngles", "seedlessRefitMaxKFUpdates": "maxKFUpdates",
               "seedlessRefitMaxHitsPerWindow": "maxHitsPerWindow",
               "seedlessRefitWindowRPhi": "windowRPhi", "seedlessRefitWindowZ": "windowZ",
               "seedlessRefitWindowDiscRPhi": "windowDiscRPhi", "seedlessRefitWindowDiscR": "windowDiscR",
               "seedlessRefitMultScattTerm": "multScattTerm",
               "seedlessRefitApplyProcessNoise": "applyProcessNoise",
               "seedlessRefitLayerOrder": "layerOrder"}


def refit_producer_config(params):
    """The refit configuration (ot_refit_projection.PRODUCER_DEFAULTS keys) of a
    producer's parameters; keys the producer does not carry are omitted."""
    if not params:
        return {}
    return {k: (tuple(params[p]) if isinstance(params[p], list) else params[p])
            for p, k in _REFIT_KEYS.items() if p in params}


def resolve_data_path(rel, search):
    """An absolute path for a CMSSW FileInPath-style relative path, trying each
    directory of `search` (e.g. a CMSSW src). None when not found."""
    if not rel:
        return None
    if os.path.isabs(rel) and os.path.exists(rel):
        return rel
    for d in search:
        p = os.path.join(d, rel)
        if os.path.exists(p):
            return p
    return None


# The four sealed files of the Elements 16Aug26-v3 campaign: TTbar 24 and 35, H->tautau 14 and 18. They are never
# opened, not even for a header. A nano carries its GUID in the name; the per-file arrays of the BR-GBL chain are
# named <sample>_f<number>.
SEALED_GUIDS = ("6ab5e6ec", "b1b839d9", "247f6fbb", "a0f854b5")
SEALED_NUMBERS = {"ttbar": (24, 35), "htt": (14, 18)}
_SAMPLE_FILE_RE = re.compile(r"(?:^|_)(ttbar|htt)_f(\d+)(?:\D|$)")


def is_sealed(path):
    """True for a sealed file, by its name alone."""
    name = os.path.basename(path).lower()
    m = _SAMPLE_FILE_RE.search(name)
    return any(g in name for g in SEALED_GUIDS) or bool(m and int(m.group(2)) in SEALED_NUMBERS[m.group(1)])


def expand_inputs(patterns):
    """The files of a list of paths or globs (a pattern without a match stays as given), without the sealed ones."""
    files = [f for p in patterns if p for f in (sorted(glob.glob(p)) or [p])]
    sealed = [f for f in files if is_sealed(f)]
    if sealed:
        print(f"  dropped {len(sealed)} sealed file(s), unopened: {', '.join(os.path.basename(f) for f in sealed)}")
    return [f for f in files if not is_sealed(f)]


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def git_state(path):
    """{commit, dirty} of the git work tree holding `path` (dirty: that file changed)."""
    d = os.path.dirname(os.path.abspath(path))
    try:
        c = subprocess.run(["git", "-C", d, "rev-parse", "--short=12", "HEAD"],
                           capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", d, "status", "--porcelain", "--", d],
                               capture_output=True, text=True).stdout
        return {"commit": c or None,
                "dirty_files": [l[3:] for l in dirty.splitlines() if l.strip() and l[:2] != "??"]}
    except OSError:
        return {"commit": None, "dirty_files": []}


def peak_memory_gb():
    """(peak RSS, peak footprint) of this process so far, in GiB.

    On macOS the RSS peak undercounts under memory pressure: pages the kernel
    compresses or swaps leave the resident set but still occupy the machine. The
    lifetime peak "physical footprint" (libproc, the number `/usr/bin/time -l`
    prints as "peak memory footprint") counts them; it is None elsewhere."""
    import resource
    import sys
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 30 if sys.platform == "darwin" else 1 << 20)
    if sys.platform != "darwin":
        return rss, None
    import ctypes
    buf = (ctypes.c_uint64 * 64)()          # struct rusage_info_v4 (16-byte uuid, then uint64 fields)
    try:
        if ctypes.CDLL("/usr/lib/libproc.dylib").proc_pid_rusage(os.getpid(), 4, ctypes.byref(buf)) != 0:
            return rss, None
    except OSError:
        return rss, None
    return rss, buf[2 + 28] / (1 << 30)    # ri_lifetime_max_phys_footprint


def file_info(paths):
    out = []
    for p in paths:
        st = os.stat(p)
        out.append({"path": os.path.abspath(p), "bytes": st.st_size,
                    "mtime": datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")})
    return out


# --------------------------------------------------------------------------
# the emulator sigma table
# --------------------------------------------------------------------------
class SigmaTable:
    """The SmartPixels-output emulator's angle-resolution tables (correctionlib JSON,
    e.g. spix_emu_sigma_v2.json): sigma(surface, |reported cot|) per angle, binned in
    |cot| (clamped to the last bin above the top edge)."""

    NAMES = {"alpha": "spix_emu_alpha_sigma", "beta": "spix_emu_beta_sigma"}

    def __init__(self, path):
        self.path = path
        with open(path) as fh:
            J = json.load(fh)
        self.description = J.get("description")
        self.tables = {}
        for c in J["corrections"]:
            ang = next((a for a, n in self.NAMES.items() if c["name"] == n), None)
            if ang is None:
                continue
            per = {}
            for item in c["data"]["content"]:
                node = item["value"]
                per[int(item["key"])] = (np.asarray(node["edges"], float), np.asarray(node["content"], float))
            self.tables[ang] = per
        missing = set(self.NAMES) - set(self.tables)
        if missing:
            raise ValueError(f"{path}: no {sorted(missing)} sigma correction")

    def bins(self, angle, surface):
        """(edges, sigma per bin) of `angle` ("alpha"/"beta") on `surface`."""
        return self.tables[angle][int(surface)]

    def evaluate(self, angle, surface, abscot):
        surface = np.asarray(surface)
        abscot = np.asarray(abscot, float)
        out = np.full(abscot.shape, np.nan)
        for s in np.unique(surface):
            if int(s) not in self.tables[angle]:
                continue
            e, v = self.tables[angle][int(s)]
            m = surface == s
            i = np.clip(np.searchsorted(e, abscot[m], side="right") - 1, 0, len(v) - 1)
            out[m] = v[i]
        return out


# --------------------------------------------------------------------------
# the one figure style of the omnibus (the project's fixed colours, displaced_corrections/dc_common.py)
# --------------------------------------------------------------------------
C_OT, C_FIT, C_CORR, C_ALT = "#52514e", "#2a78d6", "#eb6834", "#1baf7a"
C_5, C_6 = "#8a5fd0", "#c2456b"
INK, INK2, SURFACE, GRID = "#0b0b0b", "#52514e", "#fcfcfb", "#e4e3df"
PALETTE = (C_FIT, C_CORR, C_ALT, C_5, C_6, C_OT)
STYLE = {"axes.facecolor": SURFACE, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
         "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK,
         "axes.labelsize": 9, "axes.titlesize": 9, "axes.titlelocation": "left", "axes.titlecolor": INK,
         "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.frameon": False,
         "legend.fontsize": 7.5, "lines.linewidth": 1.6, "figure.facecolor": "white", "savefig.facecolor": "white",
         "axes.prop_cycle": __import__("cycler").cycler(color=PALETTE)}


def style(ax):
    ax.set_facecolor(SURFACE)
    ax.grid(True, color=GRID, lw=0.6, alpha=1.0)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)


def wrap(text, width):
    import textwrap
    return "\n".join(textwrap.fill(line, width) for line in text.split("\n"))


def say(ax, title, caption):
    """What a panel states: `title` is the result in one sentence, `caption` what is plotted and the one thing to
    read from it. The report adds the input (sample, file, build, events) to the caption."""
    ax._omni = {"title": " ".join(title.split()), "caption": " ".join(caption.split())}


def pct(x, digits=1):
    """'93.4 %' of a fraction; '-' when it is missing."""
    return "-" if x is None or not np.isfinite(x) else f"{100.0 * x:.{digits}f} %"


def span(values, f="{:.3g}"):
    """'a to b' of the finite values (one number when they agree as printed)."""
    v = np.asarray([x for x in values if x is not None and np.isfinite(x)], float)
    if not v.size:
        return "-"
    lo, hi = f.format(v.min()), f.format(v.max())
    return lo if lo == hi else f"{lo} to {hi}"


# --------------------------------------------------------------------------
# report helpers (legends off the data, a study's own pages, the notebook view)
# --------------------------------------------------------------------------
def legend_below(ax, ncol=2, fontsize=7.5, **kw):
    """One legend for `ax`, placed BELOW the axes and below its tick labels and axis label (never over the data)."""
    h, l = ax.get_legend_handles_labels()
    if ax.get_legend() is not None:
        ax.get_legend().remove()
    if not h:
        return None
    fig = ax.figure
    fig.canvas.draw()
    low = ax.get_tightbbox(fig.canvas.get_renderer()).y0          # the lowest ink of the axes, in pixels
    y = ax.transAxes.inverted().transform((0.0, low))[1]
    return ax.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, y - 0.03), ncol=ncol,
                     fontsize=fontsize, frameon=False, borderaxespad=0.0)


def legends_outside(axes, fontsize=7.5):
    """Move every legend drawn inside one of `axes` below its axes (same entries); long labels get one column. A
    legend a study placed beside the axes on purpose (legend._omni_keep) stays."""
    for ax in np.ravel(axes):
        lg = ax.get_legend()
        if lg is None or getattr(lg, "_omni_keep", False):
            continue
        n = len(lg.get_texts())
        longest = max((len(t.get_text()) for t in lg.get_texts()), default=0)
        ncol = 1 if longest > 30 else 2 if longest > 16 else 3
        legend_below(ax, ncol=min(ncol, max(1, n)), fontsize=fontsize)


class Pages:
    """A study's own pages beyond its panels, collected in out["_pages"][study] for the notebook (or the command
    line, which writes them as files): a figure is rendered to PNG at once, so it can be closed; a table is kept as
    data. A page carries a caption: what it shows and how to read it."""

    def __init__(self, out, study):
        self.items = out.setdefault("_pages", {}).setdefault(study, [])
        self.label = out.get("_label")          # the input's note (--label), stamped on every figure

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def savefig(self, fig, dpi=110, caption="", **kw):
        import io
        buf = io.BytesIO()
        if self.label:
            fig.text(0.004, 0.003, self.label, fontsize=6.5, color=INK2, ha="left", va="bottom")
        fig.savefig(buf, format="png", dpi=dpi, **kw)
        self.items.append({"png": buf.getvalue(), "caption": " ".join(caption.split())})

    def table(self, title, header, rows, notes=(), highlight=None):
        """`rows`: lists of cells, already formatted; highlight(row) -> bool marks a row."""
        rows = [[str(c) for c in r] for r in rows]
        self.items.append({"table": {"title": title, "header": list(header), "rows": rows, "notes": list(notes),
                                     "highlight": [bool(highlight(r)) for r in rows] if highlight else None}})


# internal names that reach a table cell, and the words shown instead (the JSON keeps the names: monitor_diff keys)
TABLE_WORDS = (("canonical SP (OT link)", "Kalman refit (truth: the OT track's link)"),
               ("canonical SP (SP link)", "Kalman refit (truth: its own clusters' majority)"),
               ("canonical", "Kalman refit"), ("TP pT", "particle pT"), ("A-in", "own cluster, inside the ellipse"),
               ("A-out", "own cluster, outside the ellipse"), ("B1", "inside: of a particle that gave the track a stub"),
               ("B2", "inside: of another particle"), ("B3", "inside: of no particle"),
               ("perfect", "all stubs from one particle"), ("foreign-1", "one stub from another particle"),
               ("foreign-2+", "two or more stubs from other particles"), ("fake-1", "one stub from no particle"),
               ("fake-2+", "two or more stubs from no particle"), ("foreign-fake", "stubs from another particle and from none"))


def plain(cell):
    """A table cell in words: an internal name alone in a cell, or the start of one, is replaced (TABLE_WORDS)."""
    for name, words in TABLE_WORDS:
        if cell == name or cell.startswith(name + " ") and name in ("TP pT", "canonical SP (OT link)", "canonical SP (SP link)"):
            return words + cell[len(name):]
    return cell


# the same for running text (table titles, headers and notes), in order
TEXT_WORDS = ((r"canonical SP \(OT link\)", "Kalman refit (truth: the OT track's link)"),
              (r"canonical SP \(SP link\)", "Kalman refit (truth: its own clusters' majority)"),
              (r"\bSP tracks?\b", "Kalman-refit tracks"), (r"\bSP link\b", "its own clusters' majority"),
              (r"\bTPs\b", "particles"), (r"\bTP's\b", "particle's"), (r"\bTP\b", "particle"),
              (r"\bw68\b", "width (half the 16-84 % span)"), (r"\bq95\b", "1.96 sigma"), (r"\bq68\b", "1 sigma"))


def plain_text(text):
    """Running text of a table (title, header, note) with the internal names in words (TEXT_WORDS)."""
    for pattern, words in TEXT_WORDS:
        text = re.sub(pattern, words, text)
    return text


def figure_png(f, with_caption, dpi=110):
    """One figure record of the report as PNG bytes: with its caption written below the plot (a file that is read
    alone), or without (a notebook, where the caption is text above it)."""
    import io
    fig = f["fig"]
    text = None
    if with_caption:
        lines = wrap(f["caption"], 122)
        n = lines.count("\n") + 1
        w, h = fig.get_size_inches()
        extra = 0.16 * n + 0.25
        fig.set_size_inches(w, h + extra)
        fig.tight_layout(rect=(0, (extra + 0.1) / (h + extra), 1, 1))
        text = fig.text(0.02, 0.035 * 6.0 / (h + extra), lines, fontsize=7.4, color=INK2, va="bottom", ha="left")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
    if text is not None:                     # leave the figure as it was
        text.remove()
        fig.set_size_inches(w, h)
        fig.tight_layout()
    return buf.getvalue()


def show_report(report, supporting=False, figdir=None):
    """In a notebook: per study of the omnibus's report, each of its figures under its own caption (what is
    plotted, the input, the one thing to read); a study that did not run gets one plain sentence. With
    supporting=True the study's own further figures and tables instead (the detail an appendix shows). With
    `figdir` each figure is also written there as <name>.png with its caption below the plot."""
    import html

    import matplotlib.pyplot as plt
    from IPython.display import HTML, Image, display
    section = None
    for r in report:
        if r["section"] != section:
            section = r["section"]
            display(HTML(f"<h3>{html.escape(section)}</h3><p>{html.escape(r['description'])}</p>"))
        note = "" if r["status"] == "ran" else " <b>Not shown:</b> " + html.escape(r["status"].split(": ", 2)[-1][:400]) + "."
        head = r.get("heading") or r["study"]
        display(HTML(f"<h4>{html.escape(head[0].upper() + head[1:])}</h4>" + (f"<p>{note}</p>" if note else "")))
        for f in r["figures"] if r["status"] == "ran" and not supporting else []:
            display(HTML(f"<p><b>{html.escape(f['name'].replace('_', ' '))}.</b> {html.escape(f['caption'])}</p>"))
            display(Image(data=figure_png(f, False, dpi=100)))
            if figdir:
                os.makedirs(figdir, exist_ok=True)
                with open(os.path.join(figdir, f["name"] + ".png"), "wb") as fh:
                    fh.write(figure_png(f, True, dpi=140))
        for f in r["figures"]:
            plt.close(f["fig"])
        for name, items in r["pages"].items() if supporting else ():
            for it in items:
                if "png" in it:
                    if it.get("caption"):
                        display(HTML(f"<p>{html.escape(it['caption'])}</p>"))
                    display(Image(data=it["png"]))
                    continue
                t = it["table"]
                mark = t["highlight"] or [False] * len(t["rows"])
                rows = "".join("<tr%s>%s</tr>" % (' style="background:#f6d2cc"' if hl else "",
                                                  "".join(f"<td>{html.escape(plain(c))}</td>" for c in row))
                               for row, hl in zip(t["rows"], mark))
                display(HTML(f"<b>{html.escape(plain_text(t['title']))}</b><pre>{html.escape(plain_text(chr(10).join(t['notes'])))}</pre>"
                             f"<table><tr>{''.join(f'<th>{html.escape(plain_text(str(h)))}</th>' for h in t['header'])}</tr>{rows}</table>"))


def fmt(v, f="{:.3f}"):
    """A table cell: '-' for None/NaN."""
    if v is None:
        return "-"
    try:
        if not np.isfinite(v):
            return "-"
    except TypeError:
        return str(v)
    return f.format(v)


def jsonable(o):
    """Numpy scalars/arrays -> python, for json.dump."""
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o
