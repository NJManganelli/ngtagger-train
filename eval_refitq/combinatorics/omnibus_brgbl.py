"""BR-GBL companion studies of the SmartPixels omnibus (section 1b: seedlessRefit, production variant).

BR-GBL (doc-archive/br-gbl/ALGORITHM.md) ranks the clusters around the OT track's projection with trained
forests, fits the kept ones with a table-driven broken-line fit, and sends every track on with its track MVAs.
The studies here follow the chain in that order: the windows, the ranking forests, the fit, the track MVAs.

INPUT: A POINT FOLDER of the BR-GBL chain's Python reference (--brgbl-point; the pre4 matrix sets,
br_gbl_pre4/matrix/points/<detector>_<collection>_<quantization>). Read from it, on its evaluation files only (the
validation role of its roles.json: never trained on):
  eval/eval_tracks.npz                 per track: truth, fit, corrected fit, every track-MVA output
  mva/chain/<chain>/<sample>_fNN.npz   per track and surface: the kept cluster, its ranker score, own or not,
                                       post-fit residual, window counts; the table variance of the fit
  root/<quantization>/cache/fetch_*    per track and surface: the stage-1 window (OT-only), its top choices
The files of one sample are keyed by sample + file; a track by (sample, file, entry, track). The four sealed
files are refused by name (omnibus_support.is_sealed). Truth enters labels and residuals only.

TRACK TYPE. Every MVA here takes BR-GBL chain tracks (_BRGBL). The baseline in every figure is the same quantity
on the OT track the chain started from (prompt collection: L1TTrack; extended: L1TExtTrack).

STUDIES. windows_panels, rankers_panels, fit_panels and track_mva_panels each return the Panel objects of one
study for a loaded point (a notebook draws them one by one); the study_* wrappers register them with the omnibus.
angle_panels (the clusters' two angles, own against unmatched clusters, per surface), projection_panels (the
windows' contents before and after the step-1 fit) and top_scores_panels (the rankers' three highest scores per track
and surface, and the correlation of the two highest) read the chain re-run files of extract_chain_tracks.py instead.

FIGURES. Each study draws its panels on the omnibus page and writes every panel as its own figure
(<figdir>/<point>/<name>.svg and .png), with a caption: one question per figure, the answer in the title, the OT
baseline marked, at most four curves. Bands are 68 % intervals from a bootstrap over events.

DEFINITIONS (the study scripts' own, kept so numbers compare):
  own cluster      a cluster made by the particle the OT track is matched to
  classes          prompt (production radius <= 1 mm, no b/c ancestor); b/c daughters; displaced (> 1 mm)
  core width       half the distance between the 16 % and 84 % points of estimate - true
  95 % half-width  half the distance between the 2.5 % and 97.5 % points
  pull             (estimate - true) / stated sigma
"""
from __future__ import annotations

import glob
import json
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import NullFormatter

import omnibus_support as OSU

SURF = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")
INNER, OUTER = (0, 1, 4, 5), (2, 3, 6, 7)
PAR = ("d0", "z0", "1/R", "φ0", "tan λ")
PAR_FILE = ("d0", "z0", "invR", "phi0", "tanL")
PAR_UNIT = ("µm", "µm", "10⁻⁵ cm⁻¹", "mrad", "10⁻³")
UNIT = np.array([1e4, 1e4, 1e5, 1e3, 1e3])            # cm -> um, 1/cm -> 1e-5/cm, rad -> mrad, 1 -> 1e-3
TRUTH_PAR = (2, 3, 4, 5, 6)                           # truth columns of d0, z0, 1/R, phi0, tan lambda
WIDTH_HEAD_PAR = (0, 1, 4, 2, 3)                      # the six-output network's width heads: d0, z0, tan lambda, 1/R, phi0
CLASSES = ("prompt", "b/c daughters", "displaced")
OT_TRKMVA1 = 14                                       # column of the OT track's trkMVA1 in ot_feat
NBOOT = 100
# the project's fixed colours (displaced_corrections/dc_common.py): one per entity in every figure
C_OT, C_FIT, C_CORR, C_ALT = OSU.C_OT, OSU.C_FIT, OSU.C_CORR, OSU.C_ALT
INK, INK2, SURFACE, GRID = OSU.INK, OSU.INK2, OSU.SURFACE, OSU.GRID
_POINTS = {}


# ------------------------------------------------------------------------------------------------ the point
def _only(pattern, what):
    hits = sorted(glob.glob(pattern))
    if len(hits) != 1:
        raise SystemExit(f"{what}: expected one match of {pattern}, found {len(hits)}")
    return hits[0]


def load_point(folder):
    """The evaluation tracks of one point folder, every array in eval_tracks' order (cached per folder)."""
    folder = os.path.abspath(folder)
    if folder in _POINTS:
        return _POINTS[folder]
    roles = json.load(open(os.path.join(folder, "roles.json")))
    name = {int(v["code"]): s for s, v in roles["samples"].items()}
    E = dict(np.load(os.path.join(folder, "eval", "eval_tracks.npz")))
    chain = _only(os.path.join(folder, "mva", "chain", "*"), "chain folder")
    cache = _only(os.path.join(folder, "root", "*", "cache"), "stage-1 cache")
    ckeys = ("ot", "ot_feat", "var_tab", "U", "V", "post", "cxx_tab", "score", "s1", "s2", "own", "has_own", "cross",
             "nwin", "in_fit", "kept_comb", "chi2", "ncoord")
    fkeys = ("nwin", "tU", "oS", "oO")
    parts = {k: [] for k in ckeys + tuple("stage1_" + k for k in fkeys)}
    files = []
    n = len(E["ids"])
    order = np.full(n, -1, np.int64)
    at = 0
    for c in np.unique(E["sample"]):
        for f in np.unique(E["ids"][E["sample"] == c, 0]).astype(int):
            stem = f"{name[int(c)]}_f{f:02d}"
            cpath = os.path.join(chain, stem + ".npz")
            fpath = _only(os.path.join(cache, f"fetch_*_{stem}.npz"), "stage-1 cache file")
            if OSU.is_sealed(cpath) or OSU.is_sealed(fpath):
                raise SystemExit(f"{stem} is a sealed file: it must not be among a point's evaluation files")
            rows = np.flatnonzero((E["sample"] == c) & (E["ids"][:, 0] == f))
            B, F = np.load(cpath), np.load(fpath)
            if not (np.array_equal(B["ids"][:, :5], E["ids"][rows]) and np.array_equal(F["ids"], E["ids"][rows])):
                raise SystemExit(f"{stem}: the chain's tracks are not the evaluation tracks, in order")
            for k in ckeys:
                parts[k].append(B[k])
            for k in fkeys:
                parts["stage1_" + k].append(F[k])
            order[rows] = at + np.arange(len(rows))
            at += len(rows)
            files.append(stem)
    assert (order >= 0).all()
    P = {k: np.concatenate(v)[order] for k, v in parts.items()}
    P.update(E)
    # one integer per event (sample, file, entry): the unit of the bootstrap
    P["event_id"] = np.unique(np.stack([E["sample"].astype(np.int64), E["ids"][:, 0].astype(np.int64),
                                        E["ids"][:, 1].astype(np.int64)], axis=1), axis=0, return_inverse=True)[1].ravel()
    P["resid_ot"] = _resid(P["ot"], P["truth"])
    P["eta"] = np.abs(E["ids"][:, 4])
    read = lambda nm: open(os.path.join(folder, nm)).read().strip()        # noqa: E731
    collection = read("COLLECTION")
    P["meta"] = {"folder": folder, "label": os.path.basename(folder), "collection": collection,
                 "chain": os.path.basename(chain), "chain_version": read("CHAIN_VERSION"),
                 "ot_table": "L1TExtTrack" if collection == "extended" else "L1TTrack",
                 "files": files, "n_tracks": int(n), "n_events": int(P["event_id"].max() + 1)}
    _POINTS[folder] = P
    return P


def _resid(est, truth):
    r = (est - truth[:, list(TRUTH_PAR)]) * UNIT
    r[:, 3] = ((est[:, 3] - truth[:, 5] + np.pi) % (2 * np.pi) - np.pi) * UNIT[3]
    return r


# ------------------------------------------------------------------------------------------------ statistics
def core(x):
    x = x[np.isfinite(x)]
    return float(np.diff(np.percentile(x, [16, 84]))[0] / 2) if len(x) > 20 else np.nan


def half95(x):
    x = x[np.isfinite(x)]
    return float(np.diff(np.percentile(x, [2.5, 97.5]))[0] / 2) if len(x) > 50 else np.nan


def _event_weights(event_id, rng):
    """Poisson(1) weights per event, spread to its tracks: one bootstrap draw over events."""
    return rng.poisson(1.0, int(event_id.max()) + 1)[event_id].astype(np.float64)


def boot_stat(fn, x, event_id, nboot=NBOOT, seed=1):
    """(value, low, high): fn of x, with the 68 % interval of a bootstrap over events."""
    rng = np.random.default_rng(seed)
    ev = np.unique(event_id, return_inverse=True)[1]
    idx = np.argsort(ev, kind="stable")
    starts = np.r_[0, np.flatnonzero(np.diff(ev[idx])) + 1, len(ev)]
    draws = []
    for _ in range(nboot):
        pick = rng.integers(0, len(starts) - 1, len(starts) - 1)
        draws.append(fn(x[np.concatenate([idx[starts[p]:starts[p + 1]] for p in pick])]))
    lo, hi = np.nanpercentile(draws, [16, 84])
    return fn(x), float(lo), float(hi)


def roc(score, label, weight=None):
    """(false-positive rate, true-positive rate), from the highest score down; ties share one step."""
    o = np.argsort(-score, kind="stable")
    s, y = score[o], label[o].astype(np.float64)
    w = np.ones(len(s)) if weight is None else weight[o]
    tp, fp = np.cumsum(w * y), np.cumsum(w * (1 - y))
    last = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]
    return np.r_[0, fp[last] / max(fp[-1], 1e-12)], np.r_[0, tp[last] / max(tp[-1], 1e-12)]


def roc_band(score, label, event_id, grid, nboot=NBOOT, seed=1):
    """True-positive rate on a false-positive grid: (central, low, high, AUC, AUC low, AUC high); bootstrap over events."""
    ok = np.isfinite(score)
    score, label, event_id = score[ok], label[ok], event_id[ok]
    fpr, tpr = roc(score, label)
    mid, auc = np.interp(grid, fpr, tpr), float(np.trapezoid(tpr, fpr))
    rng = np.random.default_rng(seed)
    curves, aucs = [], []
    for _ in range(nboot):
        f, t = roc(score, label, _event_weights(event_id, rng))
        curves.append(np.interp(grid, f, t))
        aucs.append(np.trapezoid(t, f))
    lo, hi = np.percentile(curves, [16, 84], axis=0)
    return mid, lo, hi, auc, float(np.percentile(aucs, 16)), float(np.percentile(aucs, 84))


# ------------------------------------------------------------------------------------------------ figure helpers
style = OSU.style          # the omnibus's one figure style


class Panel:
    """One question: a drawing function, used for the omnibus page and for the panel's own figure."""

    def __init__(self, name, draw, caption, grid=None, cell=(5.6, 3.9), adjust=None):
        """grid (rows, columns): draw takes that array of axes instead of one (a comparison of several quantities, or
        small multiples); cell: the (width, height) of one of its axes in inches; adjust: its spacing where it differs."""
        self.name, self.draw, self.caption, self.grid, self.cell, self.adjust = name, draw, caption, grid, cell, adjust or {}

    def figure(self):
        """The panel on a figure of its own, with its caption below."""
        if self.grid:
            width = self.cell[0] * self.grid[1]
            fig, ax = plt.subplots(*self.grid, figsize=(width, self.cell[1] * self.grid[0] + 2.2))
            fig.subplots_adjust(**{**dict(left=0.07, right=0.98, top=0.93, bottom=0.17, hspace=0.42, wspace=0.22), **self.adjust})
            self.draw(ax)
            fig.text(0.02, 0.012, _wrap(self.caption, int(190 * width / 22.4)), fontsize=7.4, color=INK2, va="bottom", ha="left",
                     gid="caption")
            return fig
        fig, ax = plt.subplots(figsize=(7.4, 6.4))
        fig.subplots_adjust(left=0.12, right=0.97, top=0.91, bottom=0.40)
        self.draw(ax)
        ax.title.set_fontsize(10.5)
        fig.text(0.02, 0.012, _wrap(self.caption, 118), fontsize=7.4, color=INK2, va="bottom", ha="left", gid="caption")
        return fig

    def save(self, figdir):
        fig = self.figure()
        os.makedirs(figdir, exist_ok=True)
        paths = [os.path.join(figdir, f"{self.name}.{ext}") for ext in ("svg", "png")]
        for p in paths:
            fig.savefig(p, dpi=150, facecolor="white")
        plt.close(fig)
        return paths[0]


_wrap = OSU.wrap


def _title(ax, text):
    ax.set_title(_wrap(text, 62), fontsize=8.5, color=INK, loc="left")


def _context(P, selection):
    m = P["meta"]
    return (f"{m['label']}: BR-GBL chain {m['chain_version']} on {m['ot_table']} ({m['collection']} collection), detector "
            f"scenario AAAA; the point's {len(m['files'])} evaluation files (validation role), {m['n_events']:,} events. "
            f"{selection} SmartPixels angles are placeholders from a stand-in: no detector conclusion.")


def _figdir(out, P):
    return os.path.join(out.get("_figdir") or os.path.join(out["_outdir"], "figures"), P["meta"]["label"])


def _points(out, ax_row, key):
    """The loaded points, or None after marking the study skipped."""
    folders = out.get("_brgbl_points") or []
    if folders:
        return [load_point(f) for f in folders]
    out[key] = {"skipped": "no BR-GBL point folder (--brgbl-point)"}
    for a in ax_row:
        a.axis("off")
    return None


def _run(panels_of, key, ax_row, out):
    """Draw the first point's panels on the page; write every point's panels as figures; collect the numbers."""
    pts = _points(out, ax_row, key)
    if pts is None:
        return
    res = {}
    for i, P in enumerate(pts):
        numbers = {}
        panels = panels_of(P, numbers)
        if i == 0:
            for ax, pn in zip(ax_row, panels):
                pn.draw(ax)
            for ax in ax_row[len(panels):]:
                ax.axis("off")
        numbers["figures"] = [pn.save(_figdir(out, P)) for pn in panels]
        res[P["meta"]["label"]] = numbers
    out[key] = res


def _plain_log(axis, ticks):
    """A log axis with a few plain-number ticks (no 3 x 10^0 minor labels)."""
    from matplotlib.ticker import FixedLocator, FuncFormatter
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_minor_formatter(NullFormatter())


def _legend_below(ax):
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.16), frameon=False)


def _hist(ax, x, lo, hi, color, label, nbins=80, ls="-", lw=1.6):
    h, e = np.histogram(np.clip(x[np.isfinite(x)], lo, hi), bins=np.linspace(lo, hi, nbins + 1))
    ax.step(e[:-1], h / max(h.sum(), 1), where="post", color=color, ls=ls, lw=lw, label=label)


# ------------------------------------------------------------------------------------------------ 1. the windows
def windows_panels(P, num):
    """What the search is offered. Stage 1 fetches the clusters in a measured rectangle around the OT helix's
    crossing (the naive projection); after the step-1 fit of the outer clusters, the inner surfaces are searched in
    a narrowed rectangle around the step-1 projection (the informed one). Physics: the OT track has no measurement
    inside 20 cm, so at 3-6 cm its error is the lever arm times its direction error plus multiple scattering; two
    clusters at 10-15 cm shorten that lever arm several times."""
    m = P["meta"]
    gen = P["genuine"]
    naive, informed = P["stage1_nwin"].astype(float), P["nwin"].astype(float)
    crossed = P["cross"] & gen[:, None]
    mean = lambda a, s: float(a[crossed[:, s], s].mean()) if crossed[:, s].any() else np.nan       # noqa: E731
    num["clusters in the window, mean"] = {SURF[s]: {"OT-only window": mean(naive, s),
                                                     "window after step 1": mean(informed, s) if s in INNER else None}
                                           for s in range(8)}
    kept = np.where(P["has_own"] & P["cross"], np.isfinite(P["stage1_tU"]).astype(float), np.nan)
    pt_edges = np.array([2, 3, 4, 6, 10, 20, 100.0])

    def counts(ax):
        style(ax)
        x = np.arange(8)
        ax.plot(x, [mean(naive, s) for s in range(8)], "o-", color=C_OT, lw=2, ms=7,
                label="OT-only window (naive projection)")
        ax.plot(INNER[:2], [mean(informed, s) for s in INNER[:2]], "s-", color=C_FIT, lw=2, ms=7,
                label="window after the step-1 fit (informed projection)")
        ax.plot(INNER[2:], [mean(informed, s) for s in INNER[2:]], "s-", color=C_FIT, lw=2, ms=7)
        ax.set_yscale("log")
        _plain_log(ax.yaxis, [1, 2, 5, 10, 20, 50])
        ax.set_xticks(x, SURF)
        ax.set_ylabel("clusters in the window, mean per crossed surface\n(fewer is better)", fontsize=8)
        a, b = mean(naive, 0), mean(informed, 0)
        _title(ax, f"Two outer clusters cut the IL1 search from {a:.0f} to {b:.0f} clusters per track")
        ax.legend(fontsize=7.5, loc="upper right", frameon=False)

    def kept_vs_pt(ax):
        style(ax)
        xc = np.sqrt(pt_edges[:-1] * pt_edges[1:])
        for sis, col, mk, lab in ((INNER, C_FIT, "o", "inner surfaces IL1, IL2, ID1, ID2"),
                                  (OUTER, C_CORR, "s", "outer surfaces IL3, IL4, ID3, ID4")):
            ys = []
            for a, b in zip(pt_edges[:-1], pt_edges[1:]):
                v = kept[gen & (P["pt"] >= a) & (P["pt"] < b)][:, list(sis)].ravel()
                v = v[np.isfinite(v)]
                ys.append(v.mean() if len(v) > 50 else np.nan)
            ax.plot(xc, ys, marker=mk, color=col, lw=2, ms=7, label=lab)
            num[f"own cluster kept at stage 1, {lab}"] = [None if y != y else float(y) for y in ys]
        ax.set_xscale("log")
        _plain_log(ax.xaxis, [2, 3, 5, 10, 20, 50])
        ax.set_ylim(0.9, 1.003)
        ax.set_xlabel("OT track pT [GeV]", fontsize=8)
        ax.set_ylabel("own cluster inside the OT-only window and its slots\n(higher is better)", fontsize=8)
        v = kept[gen][:, list(INNER)].ravel()
        _title(ax, f"The OT-only window keeps {100 * np.nanmean(v):.1f} % of the inner own clusters")
        ax.legend(fontsize=7.5, loc="lower right", frameon=False)

    sel = (f"Genuine {m['ot_table']} tracks ({int(gen.sum()):,}); a surface counts where the OT helix crosses it. "
           "Window counts are not capped by the slots. ")
    return [Panel("windows_clusters_per_surface", counts, _context(
                P, sel + "The OT-only window holds 98 % (inner) or 99 % (outer) of own clusters by construction; "
                "the window after step 1 is centred on the helix fitted to the kept outer clusters.")),
            Panel("windows_own_cluster_kept_vs_pt", kept_vs_pt, _context(
                P, sel + "Own cluster kept: the particle left a cluster on the crossed surface and it is among the "
                "candidates stage 1 stores."))]


def study_brgbl_windows(X, K, P_, ax_row, out):
    """Omnibus study: windows_panels on every --brgbl-point."""
    _run(windows_panels, "brgbl_windows", ax_row, out)


# ------------------------------------------------------------------------------------------------ 2. the rankers
def rankers_panels(P, num):
    """The ranking forests score each candidate "this is the track's own cluster" from its position and direction
    differences to the projection and the OT track's quantities. Shown per barrel layer and inner disc for the
    cluster the chain keeps (its score, own or not), and for IL3 and IL4 for the top choice before the 0.1
    threshold. ID3 and ID4 are chosen as a pair by one forest; their members carry no single score."""
    grid = np.logspace(-3, 0, 121)

    m = P["meta"]
    ok = P["truth"][:, 0] > 0                       # matched tracks: own is defined
    ev = P["event_id"]

    def scores(ax):
        style(ax)
        for sis, col, lab in ((INNER, C_FIT, "inner surfaces"), ((2, 3), C_CORR, "IL3, IL4")):
            s = P["score"][ok][:, list(sis)].ravel()
            o = P["own"][ok][:, list(sis)].ravel()
            f = np.isfinite(s)
            _hist(ax, s[f & o], 0, 1, col, f"{lab}: own cluster ({int((f & o).sum()):,})", nbins=50)
            _hist(ax, s[f & ~o], 0, 1, col, f"{lab}: another cluster ({int((f & ~o).sum()):,})", nbins=50, ls="--")
        ax.set_yscale("log")
        ax.axvline(0.1, color=INK2, lw=0.8, ls=":")
        ax.text(0.11, ax.get_ylim()[1] * 0.5, "threshold 0.1", fontsize=7, color=INK2, va="top")
        ax.set_xlabel("ranker score of the kept cluster", fontsize=8)
        ax.set_ylabel("share of kept clusters per bin", fontsize=8)
        _title(ax, "Kept own clusters score near 1; kept wrong clusters spread over all scores")
        ax.legend(fontsize=7, loc="upper center", frameon=False, ncol=1)

    def roc_panel(surfaces, name, word):
        def draw(ax):
            style(ax)
            rec = {}
            for s, col, ls in zip(surfaces, (C_FIT, C_CORR, C_ALT, "#6250d6"), ("-", "--", "-.", ":")):
                sc, own = P["score"][ok, s], P["own"][ok, s]
                f = np.isfinite(sc)
                if f.sum() < 200 or own[f].all() or not own[f].any():
                    continue
                mid, lo, hi, auc, alo, ahi = roc_band(sc[f], own[f], ev[ok][f], grid)
                ax.fill_between(grid, lo, hi, color=col, alpha=0.25, lw=0)
                ax.plot(grid, mid, color=col, ls=ls, lw=2,
                        label=f"{SURF[s]}: AUC {auc:.3f} [{alo:.3f}, {ahi:.3f}]; {int((f & ~own).sum()):,} wrong")
                rec[SURF[s]] = {"AUC": auc, "AUC 68 %": [alo, ahi], "own": int((f & own).sum()),
                                "wrong": int((f & ~own).sum())}
            num[f"kept-cluster score ROC, {word}"] = rec
            ax.set_xscale("log")
            ax.set_xlim(1e-3, 1)
            ax.set_ylim(0, 1.02)
            ax.set_xlabel("kept wrong clusters passing a score cut (lower is better)", fontsize=8)
            ax.set_ylabel("kept own clusters passing it (higher is better)", fontsize=8)
            _title(ax, f"The score separates own from wrong kept clusters on the {word}")
            _legend_below(ax)
        return Panel(name, draw, _context(
            P, f"Matched {m['ot_table']} tracks; the cluster the chain keeps on each surface, labelled own or not. "
            "A cut on the score is what a downstream user could apply; the board itself only applies 0.1. "
            "Bands: 68 %, bootstrap over events."))

    def top_choice(ax):
        style(ax)
        rec = {}
        for s, col, ls, dy in ((2, C_FIT, "-", -30), (3, C_CORR, "--", -62)):
            sc, own = P["stage1_oS"][ok, s].astype(float), P["stage1_oO"][ok, s]
            f = np.isfinite(sc)
            mid, lo, hi, auc, alo, ahi = roc_band(sc[f], own[f], ev[ok][f], grid)
            ax.fill_between(grid, lo, hi, color=col, alpha=0.25, lw=0)
            ax.plot(grid, mid, color=col, ls=ls, lw=2, label=f"{SURF[s]}: AUC {auc:.3f} [{alo:.3f}, {ahi:.3f}]")
            at = f & (sc >= 0.1)
            x, y = (at & ~own).sum() / max((f & ~own).sum(), 1), (at & own).sum() / max((f & own).sum(), 1)
            ax.plot([x], [y], "o", color=col, ms=8, mec="white", mew=1.5)
            ax.annotate(f"{SURF[s]} at 0.1: keeps {100 * y:.1f} % own, {100 * x:.0f} % wrong", (x, y), xytext=(-8, dy),
                        textcoords="offset points", fontsize=7, color=INK2, ha="right")
            rec[SURF[s]] = {"AUC": auc, "AUC 68 %": [alo, ahi], "own top choices kept at 0.1": float(y),
                            "wrong top choices kept at 0.1": float(x), "top choices": int(f.sum()),
                            "own share of top choices": float(own[f].mean())}
        num["outer top choice against the threshold"] = rec
        ax.set_xscale("log")
        ax.set_xlim(1e-3, 1)
        ax.set_ylim(0, 1.02)
        ax.set_xlabel("wrong top choices kept (lower is better)", fontsize=8)
        ax.set_ylabel("own top choices kept (higher is better)", fontsize=8)
        _title(ax, "Outer ranking: the 0.1 threshold keeps nearly every own top choice")
        _legend_below(ax)

    return [Panel("rankers_score_distributions", scores, _context(
                P, f"Matched {m['ot_table']} tracks; the cluster the chain keeps on each surface. Inner surfaces: "
                "IL1, IL2, ID1, ID2 (ranked in the window after step 1).")),
            roc_panel((0, 1, 2, 3), "rankers_roc_barrel", "barrel layers"),
            roc_panel((4, 5), "rankers_roc_inner_discs", "inner discs"),
            Panel("rankers_outer_top_choice_threshold", top_choice, _context(
                P, f"Matched {m['ot_table']} tracks; the highest-scored of the nearest 5 (IL3) or 3 (IL4) clusters "
                "in the OT-only window, before the threshold. The dot is the board's working point, score >= 0.1. "
                "Bands: 68 %, bootstrap over events."))]


def study_brgbl_rankers(X, K, P_, ax_row, out):
    """Omnibus study: rankers_panels on every --brgbl-point."""
    _run(rankers_panels, "brgbl_rankers", ax_row, out)


# ------------------------------------------------------------------------------------------------ 2b. the three highest scores
PAIR_SURFACE = 6                                      # the panel of ID3 carries the disc pair ranker's choices; ID4's a note
C_TOP3 = ((C_FIT, "-", "highest score"), (C_CORR, "--", "second-highest score"), (C_ALT, "-.", "third-highest score"))
TRUTH_SPLITS = (("all", "", "all tracks"),
                ("top_own", "_top_own", "tracks whose highest-scoring cluster is the particle's own"),
                ("top_not_own", "_top_not_own", "tracks whose highest-scoring cluster is not the particle's own"))


def load_scores(files):
    """The 3 highest ranker scores per track and surface from extract_chain_tracks.py's scores__*.npz files of ONE
    point (each written only after the re-run reproduced the point's stored arrays and the chain's own top and second
    score, bit for bit). Arrays are concatenated over the files; `event` is one integer per (file, entry)."""
    keys = ("top_score", "top_own", "n_ranked", "own_ranked", "pair_top_score", "pair_top_right", "pair_top_member", "n_pair_choices",
            "pair_right_ranked", "pair_type", "cross", "matched")
    parts, metas, events, nev = {k: [] for k in keys}, [], [], 0
    for path in files:
        z = np.load(path)
        m = json.loads(str(z["meta"]))
        if OSU.is_sealed(path) or OSU.is_sealed(m["nano"]):
            raise SystemExit(f"{path}: a sealed file")
        if not m["exactness"].startswith("EXACT"):
            raise SystemExit(f"{path}: the chain re-run did not reproduce the stored point")
        metas.append(m)
        for k in keys:
            parts[k].append(z[k])
        ev = np.unique(z["entry"], return_inverse=True)[1]
        events.append(nev + ev)
        nev += int(ev.max()) + 1
    S = {k: np.concatenate(v) for k, v in parts.items()}
    S["event"] = np.concatenate(events)
    assert len({(m["point"], m["collection"]) for m in metas}) == 1, "one point at a time"
    first = metas[0]
    S["meta"] = {"point": first["point"], "collection": first["collection"], "files": [f"{m['sample']}:{m['file']}" for m in metas],
                 "n_events": nev, "n_tracks": int(len(S["matched"])), "score threshold": first["score threshold"],
                 "pair threshold": first["pair threshold"], "outer": first["outer ranker: nearest clusters ranked"],
                 "inner": first["inner ranker: nearest clusters ranked"], "pair": first["disc pair ranker: nearest clusters per disc"]}
    return S


# One set of axes for every panel of every figure of this set, and for both collections, so they compare at a glance:
SCORE_EDGES = np.linspace(0, 1, 51)                   # the score bins of the distributions
SCORE_EDGES_2D = np.linspace(0, 1, 41)                # the score bins of the highest-against-second figures
NO_BIN = (-0.13, -0.05)                               # the "no cluster" bin, left of (below) the score range, after a gap
AXIS_RANGE = (-0.16, 1.0)                             # the score axis: the "no cluster" bin, the gap, the scores 0 to 1
SHARE_RANGE = (2e-5, 1.5)                             # the distributions' vertical axis (logarithmic)
COLOUR_RANGE = (1e-5, 1.0)                            # the colour scale of the highest-against-second figures (logarithmic)
SCORE_TICKS = (0, 0.2, 0.4, 0.6, 0.8, 1.0)


def top_scores_of(S, si):
    """What one panel shows, for the matched tracks that cross the surface: (scores (tracks, 3), NaN where a track has
    no highest, second or third candidate; the highest is own; event). For PAIR_SURFACE the tracks are the disc-pair
    tracks, the candidates the disc pair ranker's ID3 + ID4 choices and "own" the ranker's right choice; ID4 has no
    score of its own (None)."""
    if si == PAIR_SURFACE + 1:
        return None
    if si == PAIR_SURFACE:
        sel = S["matched"] & ((S["pair_type"] == 1) | (S["n_pair_choices"] > 0))
        return S["pair_top_score"][sel].astype(np.float64), S["pair_top_right"][sel, 0], S["event"][sel]
    sel = S["matched"] & (S["cross"][:, si] | (S["n_ranked"][:, si] > 0))
    return S["top_score"][sel, si].astype(np.float64), S["top_own"][sel, si, 0], S["event"][sel]


def split_of(scores, own, key):
    """The tracks of a truth split: all crossing tracks; or those with a highest-scoring candidate that is own / not own
    (a track without any candidate has no highest and is in neither)."""
    has = np.isfinite(scores[:, 0])
    return {"all": np.ones(len(own), bool), "top_own": has & own, "top_not_own": has & ~own}[key]


def pearson(xy):
    """The correlation coefficient of the two columns; NaN with fewer than 3 entries or a constant column."""
    if len(xy) < 3 or np.ptp(xy[:, 0]) == 0 or np.ptp(xy[:, 1]) == 0:
        return np.nan
    return float(np.corrcoef(xy[:, 0], xy[:, 1])[0, 1])


def top_scores_numbers(S):
    """Per panel and truth split: tracks, the medians of the three scores (over the tracks that have them), the shares
    of the tracks without any candidate, without a second and without a third, and the correlation of the two highest
    on the tracks that have both, with its 68 % interval (bootstrap over events)."""
    rec = {}
    for si in range(8):
        d = top_scores_of(S, si)
        if d is None:
            continue
        sc, own, ev = d
        name = "ID3 + ID4 pairs" if si == PAIR_SURFACE else SURF[si]
        rec[name] = r = {}
        ranked = int(np.isfinite(sc[:, 0]).sum())
        for key in ("all", "top_own", "top_not_own"):
            sel = split_of(sc, own, key)
            x = sc[sel]
            have = np.isfinite(x)
            two = have[:, 1]
            med = [float(np.median(x[have[:, j], j])) if have[:, j].any() else np.nan for j in range(3)]
            c, lo, hi = boot_stat(pearson, x[two][:, :2], ev[sel][two]) if two.sum() >= 50 else (np.nan, np.nan, np.nan)
            share = lambda j: float(1 - have[:, j].mean()) if len(x) else np.nan        # noqa: E731
            r[key] = {"tracks": int(len(x)), "share of the tracks with a candidate": float(len(x) / max(ranked, 1)), "median": med,
                      "no candidate": share(0), "no second": share(1), "no third": share(2),
                      "tracks with two scores": int(two.sum()), "correlation": c, "correlation 68 %": [lo, hi],
                      "two highest equal": float((x[two, 0] == x[two, 1]).mean()) if two.any() else np.nan}
        full = S["pair_right_ranked"] if si == PAIR_SURFACE else S["own_ranked"][:, si]
        sel_all = (S["matched"] & ((S["pair_type"] == 1) | (S["n_pair_choices"] > 0)) if si == PAIR_SURFACE else
                   S["matched"] & (S["cross"][:, si] | (S["n_ranked"][:, si] > 0)))
        not_own = split_of(sc, own, "top_not_own")
        r["top_not_own"]["own among the ranked"] = float(full[sel_all][not_own].mean()) if not_own.any() else np.nan
    return rec


def _score_axis(axis, none_word):
    """The score axis every panel shares: the "no cluster" bin, a gap, then the scores 0 to 1."""
    from matplotlib.ticker import FixedFormatter, FixedLocator
    axis.set_major_locator(FixedLocator([sum(NO_BIN) / 2, *SCORE_TICKS]))
    axis.set_major_formatter(FixedFormatter([none_word] + [f"{t:g}" for t in SCORE_TICKS]))


def top_scores_panels(S, num):
    """The rankers' three highest scores per track, per surface: their distributions, and the highest against the
    second-highest, for all matched tracks and split by whether the highest-scoring cluster is the particle's own.
    A track without a candidate, without a second or without a third fills the "no cluster" bin, so every track that
    crosses the surface is in every distribution. Every panel of every figure, for both collections, has the same
    axes, bins and colour scale. Physics: a ranker that has found the own cluster gives it a score near 1 and the
    others near 0; a second score that is also high means two clusters the ranker cannot tell apart (two clusters of
    the same particle, or a near neighbour), which is what the final fit's second choice is for."""
    m = S["meta"]
    N = top_scores_numbers(S)
    num["three highest ranker scores"] = N
    names = list(N)
    left_out = int((~S["matched"]).sum())

    def n2(x):
        return "–" if not np.isfinite(x) else (f"{x:.2f}" if x >= 0.095 else f"{x:.1g}")

    def pc(x):
        return "–" if not np.isfinite(x) else (f"{100 * x:.0f} %" if x >= 0.0995 or x == 0 else f"{100 * x:.1f} %")

    who = (f"AAAA, Python chain, full precision (matrix point {m['point']}, {m['collection']} collection): the point's {len(m['files'])} "
           f"validation-role files ({', '.join(m['files'])}), {m['n_events']:,} events, {m['n_tracks']:,} OT tracks; the "
           f"{m['n_tracks'] - left_out:,} matched to a particle are used (own is defined for them only), each on every surface it "
           "crosses. Every score is the chain's own: its re-run with the intermediates kept reproduces the point's stored arrays bit "
           "for bit, and the highest and second-highest score found here equal the chain's stored top and second choice. One panel "
           "per surface, barrel layers above, discs below; every panel of this figure set, in both collections, has the same axes, "
           "the same bins and the same scale. ")
    rankers = (f"Which ranker: IL3 and IL4, the outer ranker on the nearest {m['outer']['IL3']} (IL3) and {m['outer']['IL4']} (IL4) "
               f"clusters of the OT-only window; IL1, IL2, ID1, ID2, the inner rankers on the nearest {m['inner']['IL1']}, "
               f"{m['inner']['IL2']}, {m['inner']['ID1']}, {m['inner']['ID2']} clusters of the narrowed window after the step-1 fit. "
               f"ID3 + ID4: the disc pair ranker scores PAIRS, not clusters: every choice of one of the nearest {m['pair']['ID3']} "
               f"ID3 clusters (or none) with one of the nearest {m['pair']['ID4']} ID4 clusters (or none), for tracks that cross a "
               "disc and neither IL3 nor IL4; that panel shows the three highest-scored choices ('no pair' where there is none), "
               "and 'own' there means the right choice (on each crossed disc the particle's own cluster, or the disc left empty "
               "where the particle has no cluster among the nearest). A disc cluster has no score of its own, so ID4 has no panel. "
               "Equal scores are ordered as the chain does (the nearer cluster first). ")

    def missing(key):
        return ("Share of the panel's tracks in the 'no cluster' bin, for the highest / second-highest / third-highest score (no "
                "ranked candidate at all / fewer than 2 / fewer than 3): " + "; ".join(
                    f"{nm} {pc(N[nm][key]['no candidate'])} / {pc(N[nm][key]['no second'])} / {pc(N[nm][key]['no third'])}"
                    for nm in names) + ". ")

    def frame(axs):
        for si, ax in enumerate(axs.ravel()):
            style(ax)
            if si == PAIR_SURFACE + 1:
                ax.axis("off")
                ax.text(0.5, 0.5, _wrap("ID4 has no score of its own: the disc pair ranker scores ID3 + ID4 choices together "
                                        "(panel to the left).", 38), transform=ax.transAxes, ha="center", va="center", fontsize=8.5,
                        color=INK2)

    def result(axs, title):
        axs[0, 0].figure.suptitle(_wrap(title, 150), fontsize=11, color=INK, x=0.03, ha="left", y=0.985)

    def spread(key, j, group):
        v = [N[nm][key]["median"][j] for nm in group if nm in N and np.isfinite(N[nm][key]["median"][j])]
        return "–" if not v else (n2(v[0]) if len(v) == 1 or n2(min(v)) == n2(max(v)) else f"{n2(min(v))} to {n2(max(v))}")

    groups = (("barrel layers", SURF[:4]), ("ID1 and ID2", SURF[4:6]), ("ID3 + ID4 pairs", ("ID3 + ID4 pairs",)))
    only = {"all": "", "top_own": "Only tracks whose highest-scoring cluster is the particle's own (a track without any candidate is "
                                  "in neither split, so the highest score has no 'no cluster' entry here). ",
            "top_not_own": "Only tracks whose highest-scoring cluster is not the particle's own (a track without any candidate is in "
                           "neither split, so the highest score has no 'no cluster' entry here). "}

    def panel_data(si, key):
        d = top_scores_of(S, si)
        nm = names[min(si, PAIR_SURFACE)]
        return nm, N[nm][key], d[0][split_of(d[0], d[1], key)]

    def distributions(key, suffix, words):
        def draw(axs):
            frame(axs)
            width = (NO_BIN[1] - NO_BIN[0]) / 3
            for si, ax in enumerate(axs.ravel()):
                if si == PAIR_SURFACE + 1:
                    continue
                nm, r, sc = panel_data(si, key)
                none = "no pair" if si == PAIR_SURFACE else "no cluster"
                for j, (col, ls, lab) in enumerate(C_TOP3):
                    have = np.isfinite(sc[:, j])
                    h = np.histogram(sc[have, j], bins=SCORE_EDGES)[0] / max(len(sc), 1)
                    ax.step(SCORE_EDGES, np.r_[h, h[-1]], where="post", color=col, ls=ls, lw=1.7, label=lab)
                    ax.bar(NO_BIN[0] + (j + 0.5) * width, (~have).sum() / max(len(sc), 1), width=width, color=col, alpha=0.85,
                           edgecolor="white", lw=0.5, gid="no cluster")
                ax.axvspan(NO_BIN[1], 0, color="white", zorder=0.5)
                ax.axvline(NO_BIN[1] / 2, color=INK2, lw=0.6, ls=":")
                ax.set_yscale("log")
                ax.set_ylim(*SHARE_RANGE)
                ax.set_xlim(*AXIS_RANGE)
                _score_axis(ax.xaxis, none.replace(" ", "\n"))
                ax.set_xlabel(f"ranker score of a {'choice of two discs' if si == PAIR_SURFACE else 'cluster'}; left bin: {none}", fontsize=7.5)
                if len(sc) < 100:
                    ax.text(0.5, 0.5, f"{nm}: fewer than 100 such tracks\nin these files", transform=ax.transAxes, ha="center", fontsize=8,
                            color=INK2)
                _title(ax, f"{nm}: median {n2(r['median'][0])} / {n2(r['median'][1])} / {n2(r['median'][2])} (highest / second / third); "
                           f"{none} {pc(r['no candidate'])} / {pc(r['no second'])} / {pc(r['no third'])} of {r['tracks']:,} tracks"
                           + (f" ({pc(r['share of the tracks with a candidate'])} of those with a candidate)" if key != "all" else ""))
            for row in axs:
                row[0].set_ylabel("share of the panel's tracks per bin", fontsize=8)
            result(axs, f"{words.capitalize()}: median of the highest / second-highest / third-highest score: " + "; ".join(
                f"{g} {spread(key, 0, mem)} / {spread(key, 1, mem)} / {spread(key, 2, mem)}" for g, mem in groups))
            h, lab = axs[0, 0].get_legend_handles_labels()
            axs[0, 0].figure.legend(h, lab, loc="upper left", bbox_to_anchor=(0.025, 0.925), ncol=3, fontsize=8.5, frameon=False)
        extra = only[key] + ("Share of such tracks whose own cluster (right choice) is nevertheless among the ranked candidates, "
                             "scored lower: " + "; ".join(f"{nm} {pc(N[nm][key]['own among the ranked'])}" for nm in names) + ". "
                             if key == "top_not_own" else "")
        return Panel(f"ranker_top3_scores{suffix}", draw, who + rankers + extra + "Read it: three curves per panel, the distribution "
                     "of the highest, the second-highest and the third-highest score of a track's candidates, each over ALL the "
                     "panel's tracks: a track without that candidate is in the separate bin at the left, marked 'no cluster' (three "
                     "bars in the curves' colours and order), so each curve with its bar adds up to 1. Bins of 0.02 in the score; "
                     "logarithmic vertical axis; the medians in the panel titles are over the tracks that have the score. "
                     + missing(key) + PLACEHOLDER, grid=(2, 4), cell=(4.6, 4.4), adjust=dict(top=0.84, hspace=0.55, bottom=0.32))

    def correlation(key, suffix, words):
        def draw(axs):
            from matplotlib.colors import LogNorm
            frame(axs)
            norm, cmap = LogNorm(*COLOUR_RANGE), plt.get_cmap("Blues")
            none_edges = np.array(NO_BIN)
            for si, ax in enumerate(axs.ravel()):
                if si == PAIR_SURFACE + 1:
                    continue
                nm, r, sc = panel_data(si, key)
                none = "no pair" if si == PAIR_SURFACE else "no cluster"
                n = max(len(sc), 1)
                two, one = np.isfinite(sc[:, 1]), np.isfinite(sc[:, 0]) & ~np.isfinite(sc[:, 1])
                shares = (np.histogram2d(sc[two, 0], sc[two, 1], bins=(SCORE_EDGES_2D, SCORE_EDGES_2D))[0] / n,
                          np.histogram(sc[one, 0], bins=SCORE_EDGES_2D)[0][:, None] / n,
                          np.array([[(~np.isfinite(sc[:, 0])).sum() / n]]))
                for (ex, ey), h, gid in (((SCORE_EDGES_2D, SCORE_EDGES_2D), shares[0], "scores"), ((SCORE_EDGES_2D, none_edges), shares[1], "no second"),
                                         ((none_edges, none_edges), shares[2], "no candidate")):
                    ax.pcolormesh(ex, ey, np.where(h > 0, h, np.nan).T, norm=norm, cmap=cmap, rasterized=True, gid=gid)
                ax.plot([0, 1], [0, 1], color=INK2, lw=0.8, ls=":")
                ax.set_xlim(*AXIS_RANGE)
                ax.set_ylim(*AXIS_RANGE)
                ax.set_aspect("equal")
                ax.grid(False)
                _score_axis(ax.xaxis, none.replace(" ", "\n"))
                _score_axis(ax.yaxis, none.replace(" ", "\n"))
                ax.set_xlabel("highest score", fontsize=7.5)
                if len(sc) < 50:
                    ax.text(0.5, 0.5, f"{nm}: fewer than 50 such tracks\nin these files", transform=ax.transAxes, ha="center", fontsize=8,
                            color=INK2)
                lo, hi = r["correlation 68 %"]
                _title(ax, f"{nm}: correlation coefficient {r['correlation']:+.3f} [{lo:+.3f}, {hi:+.3f}] on the {r['tracks with two scores']:,} "
                           f"tracks with two scores (equal in {100 * r['two highest equal']:.1f} %); no second: {pc(r['no second'])} of "
                           f"{r['tracks']:,} tracks")
            for row in axs:
                row[0].set_ylabel("second-highest score", fontsize=8)
            fig = axs[0, 0].figure
            cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=fig.add_axes([0.955, 0.38, 0.008, 0.42]))
            cb.set_label("share of the panel's tracks per bin", fontsize=7.5)
            cb.ax.tick_params(labelsize=7, colors=INK2)
            cb.outline.set_visible(False)
            result(axs, f"{words.capitalize()}: correlation coefficient of the highest and the second-highest score, on the tracks that "
                        "have both: " + "; ".join(f"{nm} {N[nm][key]['correlation']:+.2f}" if np.isfinite(N[nm][key]["correlation"])
                                                  else f"{nm} –" for nm in names))
        return Panel(f"ranker_top2_correlation{suffix}", draw, who + rankers + only[key].split(" (a track")[0].rstrip(". ") + (". " if key != "all" else "")
                     + "Read it: each of the panel's tracks is one entry at (highest score, second-highest score); the colour is the "
                     "share of the panel's tracks in the bin (0.025 × 0.025 in the scores), on one logarithmic scale for all panels; "
                     "white: no track. A track without a second candidate is in the separate strip below the score range, marked 'no "
                     "cluster', at its highest score; a track without any candidate is in the one cell at the lower left. The "
                     "second-highest cannot exceed the highest, so only the triangle below the dotted diagonal is filled. Bottom "
                     "right corner: one clear winner; top right: two candidates the ranker rates alike; bottom left: no candidate "
                     "rated well. The correlation coefficient in a panel's title is the linear (Pearson) one, computed on the tracks "
                     "that have BOTH scores (the 'no cluster' entries are not in it), with its 68 % interval from a bootstrap over "
                     "events. Share of the panel's tracks without a second candidate: "
                     + "; ".join(f"{nm} {pc(N[nm][key]['no second'])}" for nm in names) + ". " + PLACEHOLDER,
                     grid=(2, 4), cell=(4.6, 4.9), adjust=dict(top=0.88, hspace=0.42, bottom=0.31, right=0.94, wspace=0.28))

    return ([distributions(*t) for t in TRUTH_SPLITS] + [correlation(*t) for t in TRUTH_SPLITS])


# ------------------------------------------------------------------------------------------------ 3. the fit
def fit_panels(P, num):
    """The broken-line fit: residuals of the five parameters for the OT track (the input), the fit and the fit plus
    the correction network; pulls with the fit's table variance; resolution against pT and |eta|. Physics: d0 and
    z0 are measured where the innermost clusters are (3-6 cm against 20 cm and more for the OT), so they gain most;
    1/R and phi0 stay dominated by the OT lever arm."""
    m = P["meta"]
    gen = P["genuine"] & P["has_fit"]
    cls = {c: gen & (P["cls"] == k) for k, c in enumerate(CLASSES)}
    est = (("OT track (input)", "resid_ot", C_OT, ":"), ("BR-GBL fit", "resid_fit", C_FIT, "-"),
           ("fit + correction network", "resid_corr", C_CORR, "--"))
    num["core and 95 % half-width"] = {
        c: {PAR[j]: {lab: [core(P[key][cm, j]), half95(P[key][cm, j])] for lab, key, _, _ in est} for j in range(5)}
        for c, cm in cls.items()}
    num["tracks"] = {c: int(cm.sum()) for c, cm in cls.items()}

    def residual(j, c):
        cm = cls[c]

        def draw(ax):
            style(ax)
            lim = max(6 * core(P["resid_fit"][cm, j]), 2.5 * core(P["resid_ot"][cm, j]))
            for lab, key, col, ls in est:
                x = P[key][cm, j]
                _hist(ax, x, -lim, lim, col, f"{lab}: core {core(x):.3g}, 95 % {half95(x):.3g} {PAR_UNIT[j]}", ls=ls,
                      nbins=160)
            ax.set_yscale("log")
            ax.set_xlabel(f"{PAR[j]} estimate − true [{PAR_UNIT[j]}]  (edge bins hold the overflow)", fontsize=8)
            ax.set_ylabel("share of tracks per bin", fontsize=8)
            r = core(P["resid_fit"][cm, j]) / core(P["resid_ot"][cm, j])
            verb = (f"narrows the {PAR[j]} core {1 / r:.1f} times" if r < 0.9 else
                    f"widens the {PAR[j]} core {r:.2f} times" if r > 1.1 else f"leaves the {PAR[j]} core within 10 %")
            _title(ax, f"{c}: the fit {verb} against the OT track")
            _legend_below(ax)
        return Panel(f"fit_residual_{PAR_FILE[j]}_{c.split()[0].replace('/', '')}", draw, _context(
            P, f"Genuine {m['ot_table']} tracks with at least one fitted cluster, class {c} ({int(cm.sum()):,}); the same "
            "tracks for every curve. Narrower is better."))

    def pulls(ax):
        style(ax)
        cm = cls["prompt"]
        pull = (P["fit"] - P["truth"][:, list(TRUTH_PAR)])
        pull[:, 3] = (pull[:, 3] + np.pi) % (2 * np.pi) - np.pi
        pull = pull / np.sqrt(P["var_tab"])
        rec = {}
        for j, col, ls in zip(range(5), (C_FIT, C_CORR, C_ALT, "#6250d6", C_OT), ("-", "--", "-.", ":", "-")):
            x = pull[cm, j]
            rec[PAR[j]] = core(x)
            _hist(ax, x, -6, 6, col, f"{PAR[j]}: core {core(x):.2f}", nbins=60, ls=ls, lw=1.4)
        num["pull core, table variance, prompt"] = rec
        g = np.linspace(-6, 6, 241)
        ax.plot(g, np.exp(-g * g / 2) / np.sqrt(2 * np.pi) * 0.2, color=INK, lw=0.8, label="unit Gaussian")
        ax.set_yscale("log")
        ax.set_ylim(1e-5, 0.3)
        ax.set_xlabel("(fit − true) / σ from the fit's table  (edge bins hold the overflow)", fontsize=8)
        ax.set_ylabel("share of tracks per bin", fontsize=8)
        _title(ax, f"Prompt tracks: the table σ is right within {100 * max(abs(v - 1) for v in rec.values()):.0f} % "
                   "in the core; the tails are wider than Gaussian")
        ax.legend(fontsize=7, loc="upper right", frameon=False)

    def versus(j, var, edges, xlabel, name):
        def draw(ax):
            style(ax)
            cm = cls["prompt"]
            xc = np.sqrt(edges[:-1] * edges[1:]) if var == "pt" else (edges[:-1] + edges[1:]) / 2
            rec = {}
            for lab, key, col, ls in est:
                vals = [boot_stat(core, P[key][cm & (P[var] >= a) & (P[var] < b), j],
                                  P["event_id"][cm & (P[var] >= a) & (P[var] < b)], nboot=40)
                        if (cm & (P[var] >= a) & (P[var] < b)).sum() > 100 else (np.nan,) * 3
                        for a, b in zip(edges[:-1], edges[1:])]
                v = np.array(vals)
                ax.fill_between(xc, v[:, 1], v[:, 2], color=col, alpha=0.25, lw=0)
                ax.plot(xc, v[:, 0], color=col, ls=ls, marker="o", ms=5, lw=2, label=lab)
                rec[lab] = v[:, 0].tolist()
            num[f"{PAR[j]} core against {var}, prompt"] = rec
            if var == "pt":
                ax.set_xscale("log")
                _plain_log(ax.xaxis, [2, 3, 5, 10, 20, 50])
            ax.set_yscale("log")
            ax.set_xlabel(xlabel, fontsize=8)
            ax.set_ylabel(f"{PAR[j]} core width [{PAR_UNIT[j]}]  (lower is better)", fontsize=8)
            gain = np.array(rec["OT track (input)"]) / np.array(rec["BR-GBL fit"])
            _title(ax, f"Prompt tracks: the fit's {PAR[j]} core is {np.nanmin(gain):.0f} to {np.nanmax(gain):.0f} times "
                       f"narrower than the OT track's across {xlabel.split(' [')[0].replace('OT track ', '')}")
            _legend_below(ax)
        return Panel(name, draw, _context(
            P, f"Genuine prompt {m['ot_table']} tracks with at least one fitted cluster ({int(cls['prompt'].sum()):,}); "
            "bins with fewer than 100 tracks are left out. Bands: 68 %, bootstrap over events."))

    pt_edges, eta_edges = np.array([2, 3, 4, 6, 10, 20, 100.0]), np.linspace(0, 2.4, 9)
    panels = [residual(0, "prompt"), residual(1, "prompt"), residual(0, "displaced"),
              Panel("fit_pulls_prompt", pulls, _context(
                  P, f"Genuine prompt {m['ot_table']} tracks with at least one fitted cluster. σ is the variance the "
                  "fit's table entry stores for the track's surfaces; a core of 1 means it is right."))]
    panels += [versus(0, "pt", pt_edges, "OT track pT [GeV]", "fit_d0_core_vs_pt"),
               versus(1, "pt", pt_edges, "OT track pT [GeV]", "fit_z0_core_vs_pt"),
               versus(0, "eta", eta_edges, "OT track |η|", "fit_d0_core_vs_eta"),
               versus(1, "eta", eta_edges, "OT track |η|", "fit_z0_core_vs_eta")]
    panels += [residual(j, c) for c in CLASSES for j in range(5) if (j, c) not in ((0, "prompt"), (1, "prompt"),
                                                                                     (0, "displaced"))]
    return panels


def study_brgbl_fit(X, K, P_, ax_row, out):
    """Omnibus study: fit_panels on every --brgbl-point."""
    _run(fit_panels, "brgbl_fit", ax_row, out)


# ------------------------------------------------------------------------------------------------ 4. the track MVAs
def track_mva_panels(P, num):
    """Every track MVA the board sends with a BR-GBL track (inputs: BR-GBL chain tracks, _BRGBL), on all tracks:
    nothing is gated on the board. The clean score (forest; no wrong cluster in the fit, per window of |fit d0|),
    with the OT track's trkMVA1 as the baseline; the start-radius outputs (network and forest; label: production
    radius beyond 1 mm); the five width outputs (pulls); the correction network (true against regressed)."""
    grid = np.logspace(-3, 0, 121)

    m = P["meta"]
    ev = P["event_id"]
    trk1 = P["ot_feat"][:, OT_TRKMVA1]

    def roc_fig(name, curves, label, sel, title, xlabel, ylabel, caption):
        def draw(ax):
            style(ax)
            rec = {}
            for lab, score, col, ls in curves:
                mid, lo, hi, auc, alo, ahi = roc_band(score[sel], label[sel], ev[sel], grid)
                ax.fill_between(grid, lo, hi, color=col, alpha=0.25, lw=0)
                ax.plot(grid, mid, color=col, ls=ls, lw=2, label=f"{lab}: AUC {auc:.3f} [{alo:.3f}, {ahi:.3f}]")
                rec[lab] = {"AUC": auc, "AUC 68 %": [alo, ahi], "true-positive rate at 1 % and 10 %":
                            [float(np.interp(0.01, grid, mid)), float(np.interp(0.1, grid, mid))]}
            rec["positives"], rec["negatives"] = int(label[sel].sum()), int((~label[sel]).sum())
            num[name] = rec
            ax.set_xscale("log")
            ax.set_xlim(1e-3, 1)
            ax.set_ylim(0, 1.02)
            ax.set_xlabel(xlabel + " (lower is better)", fontsize=8)
            ax.set_ylabel(ylabel + " (higher is better)", fontsize=8)
            _title(ax, title(rec))
            _legend_below(ax)
        return Panel(name, draw, _context(P, caption + " Bands: 68 %, bootstrap over events."))

    def clean(w, word):
        sel = P["win"] == w
        y = P["y_clean"]
        matched = P["truth"][:, 0] > 0
        n_fake, n_wrong = int((sel & ~y & ~matched).sum()), int((sel & ~y & matched).sum())
        chi2 = np.where(P["has_fit"] & np.isfinite(P["chi2"]), -P["chi2"], -1e9)      # no fit: ranked last
        return roc_fig(
            f"mva_clean_roc_{word}_window",
            (("clean score _BRGBL", P["board"], C_FIT, "-"),
             ("the fit's χ² alone (sees the clusters)", chi2, C_CORR, "--"),
             ("OT track's trkMVA1 (sees no cluster)", trk1, C_OT, ":")),
            y, sel,
            lambda r: (f"{word.capitalize()} window, clean against not-clean tracks: clean score AUC "
                       f"{r['clean score _BRGBL']['AUC']:.3f}, the fit's χ² alone "
                       f"{r["the fit's χ² alone (sees the clusters)"]['AUC']:.3f}, trkMVA1 "
                       f"{r["OT track's trkMVA1 (sees no cluster)"]['AUC']:.3f}"),
            "tracks that are not clean, passing the cut", "clean tracks passing the cut",
            f"Every {m['ot_table']} track of the {word} window (|fit d0| inside / beyond the payload's window): "
            f"{int(sel.sum()):,} tracks, {int((sel & y).sum()):,} clean. Clean: matched, and no wrong cluster in the fit. "
            f"Not clean: {n_fake:,} tracks without a matched particle (fake OT tracks) and {n_wrong:,} matched tracks whose "
            "fit holds a wrong cluster. The score is the forest where a cluster is fitted and the passthrough tree "
            "otherwise. The baselines are not like for like: trkMVA1 was trained against fake OT tracks and sees no "
            "SmartPixels cluster; the χ² word sees the fitted clusters (a track without a fit is ranked last).")

    def clean_scores(ax):
        style(ax)
        sel = P["win"] == 0
        lo, hi = np.percentile(P["board"][sel], [0.2, 99.8])
        _hist(ax, P["board"][sel & P["y_clean"]], lo, hi, C_FIT, f"clean ({int((sel & P['y_clean']).sum()):,})", nbins=70)
        _hist(ax, P["board"][sel & ~P["y_clean"]], lo, hi, C_CORR, f"not clean ({int((sel & ~P['y_clean']).sum()):,})",
              nbins=70, ls="--")
        ax.set_yscale("log")
        ax.set_xlabel("clean score _BRGBL (logit; higher = cleaner)", fontsize=8)
        ax.set_ylabel("share of tracks per bin", fontsize=8)
        _title(ax, "Prompt window: clean tracks pile up at high score; the rest spread to low scores")
        ax.legend(fontsize=7.5, loc="upper left", frameon=False)

    has_t = P["has_t"]
    far = P["r_prod"] > 0.1
    start = roc_fig(
        "mva_start_radius_roc",
        (("six-output network _BRGBL", P["start_net"], C_FIT, "-"), ("start-radius forest _BRGBL", P["start_tree"], C_CORR, "--")),
        far, has_t,
        lambda r: (f"Start radius beyond 1 mm: network AUC {r['six-output network _BRGBL']['AUC']:.3f}, forest "
                   f"{r['start-radius forest _BRGBL']['AUC']:.3f}"),
        "tracks produced within 1 mm, passing the cut", "tracks produced beyond 1 mm, passing the cut",
        f"{m['ot_table']} tracks with a matched particle ({int(has_t.sum()):,}; {int((has_t & far).sum()):,} produced beyond "
        "1 mm). No OT baseline exists for this output: the OT track carries no start-radius estimate.")

    nofit = ~P["has_fit"] & np.isfinite(P["passthrough"])
    passthrough = roc_fig(
        "mva_passthrough_roc",
        (("passthrough tree _BRGBL", P["passthrough"], C_FIT, "-"), ("OT track's trkMVA1 (baseline)", trk1, C_OT, ":")),
        P["genuine"], nofit,
        lambda r: (f"Tracks without a fitted cluster ({r['positives'] + r['negatives']:,}): passthrough tree AUC "
                   f"{r['passthrough tree _BRGBL']['AUC']:.3f}, trkMVA1 "
                   f"{r["OT track's trkMVA1 (baseline)"]['AUC']:.3f}"),
        "tracks that are not genuine, passing the cut", "genuine tracks passing the cut",
        f"{m['ot_table']} tracks with no cluster in the fit ({int(nofit.sum()):,}, {100 * nofit.mean():.1f} % of all): they "
        "keep the OT parameters and get this score. Label: genuine. Few tracks: read the bands.")

    def width_pulls(ax):
        style(ax)
        cm = P["genuine"] & P["has_fit"] & (P["cls"] == 0)
        rec = {}
        for k, col, ls in zip(range(5), (C_FIT, C_CORR, C_ALT, "#6250d6", C_OT), ("-", "--", "-.", ":", "-")):
            x = P["six_pull"][cm, k]
            rec[PAR[WIDTH_HEAD_PAR[k]]] = core(x)
            _hist(ax, x, -6, 6, col, f"{PAR[WIDTH_HEAD_PAR[k]]}: core {core(x):.2f}", nbins=60, ls=ls, lw=1.4)
        num["pull core, predicted width, prompt"] = rec
        g = np.linspace(-6, 6, 241)
        ax.plot(g, np.exp(-g * g / 2) / np.sqrt(2 * np.pi) * 0.2, color=INK, lw=0.8, label="unit Gaussian")
        ax.set_yscale("log")
        ax.set_ylim(1e-5, 0.3)
        ax.set_xlabel("(fit − true) / width predicted by the six-output network  (edge bins hold the overflow)", fontsize=8)
        ax.set_ylabel("share of tracks per bin", fontsize=8)
        _title(ax, f"Prompt tracks: the predicted widths give pull cores of {min(rec.values()):.2f} to {max(rec.values()):.2f}")
        ax.legend(fontsize=7, loc="upper right", frameon=False)

    def correction(j, c):
        k = CLASSES.index(c)
        cm = P["genuine"] & P["has_fit"] & (P["cls"] == k)

        def draw(ax):
            style(ax)
            need = -P["resid_fit"][cm, j]                              # true - fit
            given = P["resid_corr"][cm, j] - P["resid_fit"][cm, j]     # corrected - fit
            lim = np.percentile(np.abs(need), 98)
            edges = np.linspace(-lim, lim, 25)
            xc = (edges[:-1] + edges[1:]) / 2
            q = np.array([np.percentile(given[(need >= a) & (need < b)], [16, 50, 84]) if ((need >= a) & (need < b)).sum() > 30
                          else [np.nan] * 3 for a, b in zip(edges[:-1], edges[1:])])
            ax.plot([-lim, lim], [-lim, lim], color=INK, lw=0.8, ls=":", label="perfect correction")
            ax.axhline(0, color=INK2, lw=0.6)
            ax.fill_between(xc, q[:, 0], q[:, 2], color=C_CORR, alpha=0.25, lw=0, label="16-84 % of tracks")
            ax.plot(xc, q[:, 1], color=C_CORR, lw=2, marker="o", ms=4, label="median correction applied")
            slope = np.polyfit(need[np.abs(need) < lim], given[np.abs(need) < lim], 1)[0]
            num[f"correction slope, {PAR[j]}, {c}"] = float(slope)
            ax.set_xlabel(f"correction needed: true − fit, {PAR[j]} [{PAR_UNIT[j]}]", fontsize=8)
            ax.set_ylabel(f"correction applied [{PAR_UNIT[j]}]", fontsize=8)
            _title(ax, f"{c}: a straight line through the applied {PAR[j]} corrections has slope {slope:.2f} "
                       "(1 would be exact)")
            ax.legend(fontsize=7.5, loc="upper left", frameon=False)
        return Panel(f"mva_correction_true_vs_regressed_{PAR_FILE[j]}_{c.split()[0].replace('/', '')}", draw, _context(
            P, f"Genuine {m['ot_table']} tracks with at least one fitted cluster, class {c} ({int(cm.sum()):,}). The "
            "correction network sees the fit's outputs and adds a correction; on the dotted line it would be exact. "
            "Bins of the needed correction with fewer than 30 tracks are left out."))

    return [clean(0, "prompt"),
            Panel("mva_clean_score_distributions", clean_scores, _context(
                P, f"Every {m['ot_table']} track of the prompt window. Clean: matched, and no wrong cluster in the fit.")),
            start, clean(1, "displaced"), passthrough,
            Panel("mva_width_pulls_prompt", width_pulls, _context(
                P, f"Genuine prompt {m['ot_table']} tracks with at least one fitted cluster. The six-output network "
                "predicts a log width per parameter; a core of 1 means the width is right.")),
            correction(0, "displaced"), correction(1, "displaced"), correction(0, "prompt"), correction(1, "prompt")]


def study_brgbl_track_mvas(X, K, P_, ax_row, out):
    """Omnibus study: track_mva_panels on every --brgbl-point."""
    _run(track_mva_panels, "brgbl_track_mvas", ax_row, out)


# the studies that read only a point folder (the omnibus runs them without any nano)
POINT_STUDIES = (study_brgbl_windows, study_brgbl_rankers, study_brgbl_fit, study_brgbl_track_mvas)


# ------------------------------------------------------------------------------------------------ 5. cluster angles: own against unmatched
# (key, name, what it is, unit, scale, column of the difference, of the cluster's angle, of the track's angle) in the
# chain files' per-cluster angle arrays (extract_chain_tracks.py: angle_columns)
ANGLE_INPUTS = (("azimuth", "direction azimuth in the bending plane", "mrad", 1e3, 1, 4, 5, 1e3 * np.pi),
                ("cot_theta", "cot θ", "", 1.0, 0, 2, 3, 50.0))                # last: the largest difference the chain forms
PLACEHOLDER = "SmartPixels angles are placeholders from a stand-in for the sensor: no detector conclusion."
DISC_AZIMUTH = ("On a disc the track is close to the sensor's normal, so the azimuth of its direction is poorly defined there: the disc "
                "panels of the azimuth are shown for completeness.")


def core_rms(x):
    """The project's angle-resolution convention: RMS about zero of the iteratively 3-sigma-clipped core."""
    x = x[np.isfinite(x)]
    if len(x) < 20:
        return np.nan
    keep = np.ones(len(x), bool)
    for _ in range(20):
        s = np.sqrt(np.mean(x[keep] ** 2))
        new = np.abs(x) < 3 * s
        if (new == keep).all():
            break
        keep = new
    return float(np.sqrt(np.mean(x[keep] ** 2)))


def full_rms(x):
    x = x[np.isfinite(x)]
    return float(np.sqrt(np.mean(x ** 2))) if len(x) >= 20 else np.nan


def load_angles(files):
    """The window clusters' angles from the Python chain's own intermediates (extract_chain_tracks.py's per-file npz
    files, each checked bit for bit against its matrix point): for the naive projection (0: the OT helix, OT-only
    window, every surface) and the informed one (1: the step-1 projection, narrowed window, inner surfaces), per
    surface, one entry per window cluster of a genuine track: the angle columns, the kind (0 unmatched: made by
    another particle; 1 own: the matched particle's cluster nearest the projection; 2 a further cluster of that
    particle) and the event. A (projection, surface) without clusters in the files is absent from the result."""
    parts, metas, nev = {}, [], 0
    for path in files:
        z = np.load(path)
        m = json.loads(str(z["meta"]))
        if not m["exactness"].startswith("EXACT"):
            raise SystemExit(f"{path}: the chain re-run did not reproduce the stored point")
        if "angle_columns" not in z.files:
            raise SystemExit(f"{path}: written before the per-cluster angle arrays existed; re-run extract_chain_tracks.py")
        metas.append(m)
        ev = np.unique(z["entry"], return_inverse=True)[1]
        for p in (0, 1):
            for si in range(8):
                if f"ang_{p}_{si}" in z.files and len(z[f"ang_{p}_{si}"]):
                    parts.setdefault((p, si), []).append((z[f"ang_{p}_{si}"], z[f"ang_kind_{p}_{si}"], nev + ev[z[f"ang_trk_{p}_{si}"]]))
        nev += int(ev.max()) + 1
    A = {k: {"a": np.concatenate([x[0] for x in v]), "kind": np.concatenate([x[1] for x in v]),
             "event": np.concatenate([x[2] for x in v])} for k, v in parts.items()}
    assert len({(m["point"], m["collection"]) for m in metas}) == 1, "one point at a time"
    A["meta"] = {"n_events": nev, "files": [f"{m['sample']}:{m['file']}" for m in metas], "point": metas[0]["point"],
                 "collection": metas[0]["collection"]}
    return A


def separation(own, unmatched, ev_own, ev_unmatched, nboot=NBOOT, seed=1):
    """(value, low, high): the share of (own, unmatched) cluster pairs of a surface in which the own cluster has the
    smaller |difference to the track| (0.5: the angle does not separate them; 1: it always does), with the 68 %
    interval of a bootstrap over events. Computed on 2,000 bins of equal content of |difference|."""
    own, unm = np.abs(own), np.abs(unmatched)
    ok_o, ok_u = np.isfinite(own), np.isfinite(unm)
    own, unm, ev_own, ev_unmatched = own[ok_o], unm[ok_u], ev_own[ok_o], ev_unmatched[ok_u]
    if len(own) < 50 or len(unm) < 50:
        return (np.nan,) * 3
    edges = np.unique(np.quantile(np.r_[own, unm], np.linspace(0, 1, 2001)))[1:-1]
    bo, bu, nb = np.searchsorted(edges, own), np.searchsorted(edges, unm), len(edges) + 1

    def value(wo, wu):
        ho, hu = np.bincount(bo, wo, nb), np.bincount(bu, wu, nb)
        above = hu.sum() - np.cumsum(hu)
        return float((ho * (above + 0.5 * hu)).sum() / max(ho.sum() * hu.sum(), 1e-12))

    rng, nev = np.random.default_rng(seed), int(max(ev_own.max(), ev_unmatched.max())) + 1
    draws = []
    for _ in range(nboot):
        w = rng.poisson(1.0, nev).astype(np.float64)
        draws.append(value(w[ev_own], w[ev_unmatched]))
    lo, hi = np.percentile(draws, [16, 84])
    return value(None, None), float(lo), float(hi)


def angle_panels(A, num):
    """The cluster angles of true-matched (own) and unmatched window clusters, per surface, for the chain's two angle
    inputs: the angle itself, the difference to the projected track's angle for the naive and the informed
    projection, and the separation the difference gives. Physics: an own cluster's direction is the particle's, so
    its difference to the projected track is the sensor's angle resolution folded with the track's direction error;
    an unmatched cluster comes from another particle, typically softer or from elsewhere, with an unrelated
    direction. That contrast is what the ranking forests take from the angles."""
    m = A["meta"]
    ctx = (f"AAAA, Python chain, full precision (matrix point {m['point']}, {m['collection']} collection): {m['n_events']} events of "
           f"the validation-role files {', '.join(m['files'])}; genuine tracks; every value is the chain's own (its re-run with "
           "intermediates kept reproduces the point's stored arrays bit for bit). Own (true-matched) cluster: made by the particle "
           "the track is matched to, the one nearest the projection if there are several. Unmatched: every window cluster made by "
           "another particle, among the nearest the chain stores. ")
    word = {0: "naive (OT track)", 1: "informed (after the step-1 fit)"}

    def n3(x):
        return f"{x:,.0f}" if abs(x) >= 100 else f"{x:.3g}"

    def values(p, si, col, kind, scale):
        d = A.get((p, si))
        return np.zeros(0) if d is None else d["a"][d["kind"] == kind, col].astype(np.float64) * scale

    def grid_frame(axs, xlabel):
        for si, ax in enumerate(axs.ravel()):
            style(ax)
            ax.set_xlabel(xlabel, fontsize=7.5)
        for row in axs:
            row[0].set_ylabel("share of clusters per bin", fontsize=8)

    def result(axs, title):
        axs[0, 0].figure.suptitle(_wrap(title, 150), fontsize=11, color=INK, x=0.03, ha="left", y=0.985)

    def itself(key, label, unit, scale, c_cl, c_tk):
        u = f" [{unit}]" if unit else ""

        def draw(axs):
            rec = {}
            grid_frame(axs, f"{label}{u}  (edge bins: overflow)")
            for si, ax in enumerate(axs.ravel()):
                own, unm, trk = (values(0, si, c, k, scale) for c, k in ((c_cl, 1), (c_cl, 0), (c_tk, 1)))
                if len(own) < 100:
                    ax.text(0.5, 0.5, f"{SURF[si]}: fewer than 100 own clusters\nin these files: not drawn", transform=ax.transAxes, ha="center",
                            fontsize=8, color=INK2)
                    rec[SURF[si]] = {"own": int(len(own)), "drawn": False}
                    continue
                lo, hi = np.nanpercentile(np.r_[own, unm[:: max(len(unm) // 200000, 1)]], [1, 99])
                _hist(ax, unm, lo, hi, C_CORR, "unmatched clusters in the window", nbins=60, ls="--", lw=1.4)
                _hist(ax, own, lo, hi, C_FIT, "own (true-matched) cluster", nbins=60, lw=1.8)
                _hist(ax, trk, lo, hi, C_OT, "projected OT track, at the own cluster", nbins=60, ls=":", lw=1.4)
                rec[SURF[si]] = r = {"own": int(len(own)), "unmatched": int(len(unm)), "own half-width": core(own),
                                     "unmatched half-width": core(unm), "track half-width": core(trk), "drawn": True}
                _title(ax, f"{SURF[si]}: central 68 % half-width own {n3(r['own half-width'])}, unmatched {n3(r['unmatched half-width'])}, "
                           f"track {n3(r['track half-width'])}{' ' + unit if unit else ''}; {len(own):,} own, {len(unm):,} unmatched")
            num[f"cluster angle itself, {key}"] = rec
            barrel = [rec[s] for s in SURF[:4] if rec[s]["drawn"]]
            ratio = np.median([b["unmatched half-width"] / b["own half-width"] for b in barrel]) if barrel else np.nan
            result(axs, f"{label.capitalize()} of the cluster itself, barrel layers: unmatched clusters are spread {ratio:.2g} times as widely as "
                        "own clusters (median over the layers of the central 68 % half-width): "
                        + ("own clusters stay near the projected track's angle, unmatched ones less so" if ratio > 1.3 else
                           "own and unmatched clusters of one window have nearly the same distribution, so only the difference to the "
                           "track can tell them apart"))
            h, lab = axs[0, 0].get_legend_handles_labels()
            axs[0, 0].figure.legend(h, lab, loc="upper left", bbox_to_anchor=(0.025, 0.925), ncol=3, fontsize=8.5, frameon=False)
        what = ("The direction azimuth is measured from the radial direction through the cluster (cluster: direction azimuth − azimuth of "
                "its position; track: the same at the cluster's radius), because the absolute azimuth is uniform over the detector; the "
                "chain's input is the difference of the two absolute azimuths. " + DISC_AZIMUTH if key == "azimuth" else
                "cot θ of the cluster's direction, and tan λ (= cot θ) of the projected track. ")
        return Panel(f"cluster_angles_{key}_itself", draw, ctx + what + " One panel per surface (barrel layers above, discs below), each "
                     "with its own horizontal range: the central 98 % of the clusters shown. Naive projection: the clusters of the OT-only "
                     "window. " + PLACEHOLDER, grid=(2, 4), cell=(4.6, 4.1), adjust=dict(top=0.83, hspace=0.55, bottom=0.25))

    def minus_track(key, label, unit, scale, c_d, largest):
        u = f" [{unit}]" if unit else ""

        def draw(axs):
            rec = {}
            for si, ax in enumerate(axs.ravel()):
                style(ax)
                own0 = values(0, si, c_d, 1, scale)
                if len(own0) < 100:
                    ax.text(0.5, 0.5, f"{SURF[si]}: fewer than 100 own clusters\nin these files: not drawn", transform=ax.transAxes, ha="center",
                            fontsize=8, color=INK2)
                    rec[SURF[si]] = {"own": int(len(own0)), "drawn": False}
                    continue
                lim = min(6 * core_rms(own0), largest)
                r = {}
                for p, col in ((0, C_OT), (1, C_FIT)):
                    own, unm = values(p, si, c_d, 1, scale), values(p, si, c_d, 0, scale)
                    if len(own) < 100:
                        continue
                    _hist(ax, own, -lim, lim, col, f"{word[p]}, own ({len(own):,}): core RMS {n3(core_rms(own))}, full {n3(full_rms(own))}",
                          nbins=60)
                    _hist(ax, unm, -lim, lim, col, f"{word[p]}, unmatched ({len(unm):,}): core RMS {n3(core_rms(unm))}, full {n3(full_rms(unm))}",
                          nbins=60, ls="--", lw=1.2)
                    r[word[p]] = {"own": {"n": int(len(own)), "core RMS": core_rms(own), "full RMS": full_rms(own)},
                                  "unmatched": {"n": int(len(unm)), "core RMS": core_rms(unm), "full RMS": full_rms(unm)}}
                rec[SURF[si]] = r
                ax.set_yscale("log")
                ax.yaxis.set_minor_formatter(NullFormatter())
                ax.set_xlabel(f"cluster − projected track{u}  (edge bins: overflow)", fontsize=7.5)
                n0 = r[word[0]]
                _title(ax, f"{SURF[si]}: core RMS own {n3(n0['own']['core RMS'])}, unmatched {n3(n0['unmatched']['core RMS'])}"
                           f"{' ' + unit if unit else ''} ({'naive' if word[1] in r else 'naive only: an outer surface'})")
                ax.legend(fontsize=6.6, loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False, handlelength=1.6)
            for row in axs:
                row[0].set_ylabel("share of clusters per bin", fontsize=8)
            num[f"cluster minus track, {key}"] = rec
            il1 = rec.get("IL1", {}).get(word[0])
            ratio = [np.median([r[word[0]]["unmatched"]["core RMS"] / r[word[0]]["own"]["core RMS"] for s_, r in rec.items()
                                if word[0] in r and (s_ in SURF[:4]) == barrel] or [np.nan]) for barrel in (True, False)]
            result(axs, f"{label.capitalize()}, cluster − projected track (naive projection): the unmatched clusters' core RMS is "
                        f"{ratio[0]:.2g} times the own clusters' on the barrel layers and {ratio[1]:.2g} times on the discs (median over the "
                        "surfaces)" + (f"; IL1: own {n3(il1['own']['core RMS'])}, unmatched {n3(il1['unmatched']['core RMS'])}"
                                       f"{' ' + unit if unit else ''}" if il1 else ""))
        return Panel(f"cluster_angles_{key}_minus_track", draw, ctx + f"{label.capitalize()}: the chain's own input to the ranking forests, "
                     "cluster − projected track. Solid: own cluster; dashed: unmatched. Grey: naive projection (OT track, OT-only window); "
                     "blue: informed projection (step-1 fit, narrowed window), which exists on the inner surfaces IL1, IL2, ID1, ID2 only: the "
                     "step-1 fit is made from the clusters of IL3, IL4, ID3, ID4, so those have no informed projection. Core RMS: RMS about "
                     "zero of the 3σ-clipped core; full RMS: every value. Horizontal range per surface: ± 6 core RMS of the own clusters, at most "
                     "the largest difference the chain forms (± π for the azimuth, ± 50 for cot θ). "
                     + (DISC_AZIMUTH + " " if key == "azimuth" else "") + PLACEHOLDER, grid=(2, 4), cell=(4.6, 4.9),
                     adjust=dict(top=0.88, hspace=0.72, bottom=0.27))

    def summary():
        def draw(axs):
            rec = {}
            for j, (key, label, unit, scale, c_d, _, _, _) in enumerate(ANGLE_INPUTS):
                top, bot = axs[0, j], axs[1, j]
                style(top), style(bot)
                r = {}
                for p, col, dx in ((0, C_OT, -0.08), (1, C_FIT, 0.08)):
                    surf = [s for s in range(8) if len(values(p, s, c_d, 1, scale)) >= 100]
                    own = {s: values(p, s, c_d, 1, scale) for s in surf}
                    unm = {s: values(p, s, c_d, 0, scale) for s in surf}
                    sep = {s: separation(own[s], unm[s], A[(p, s)]["event"][A[(p, s)]["kind"] == 1], A[(p, s)]["event"][A[(p, s)]["kind"] == 0])
                           for s in surf}
                    for part, lab in (([s for s in surf if s < 4], True), ([s for s in surf if s >= 4], False)):       # no line from
                        x = np.array(part) + dx                                                                     # barrel to discs
                        top.plot(x, [core_rms(own[s]) for s in part], "o-", color=col, lw=2, ms=6, label=f"{word[p]}: own, core RMS" if lab else None)
                        top.plot(x, [full_rms(own[s]) for s in part], "o:", color=col, lw=1.2, ms=5, mfc="white",
                                 label=f"{word[p]}: own, full RMS" if lab else None)
                        top.plot(x, [core_rms(unm[s]) for s in part], "s--", color=col, lw=1.4, ms=6, mfc="white",
                                 label=f"{word[p]}: unmatched, core RMS" if lab else None)
                        v = np.array([sep[s] for s in part]).reshape(-1, 3)
                        bot.errorbar(x, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="o-" if p == 0 else "s-", color=col, lw=2, ms=6,
                                     capsize=3, label=word[p] if lab else None)
                    r[word[p]] = {SURF[s]: {"own core RMS": core_rms(own[s]), "own full RMS": full_rms(own[s]),
                                            "unmatched core RMS": core_rms(unm[s]), "unmatched full RMS": full_rms(unm[s]),
                                            "separation": sep[s][0], "separation 68 %": [sep[s][1], sep[s][2]],
                                            "own": int(len(own[s])), "unmatched": int(len(unm[s]))} for s in surf}
                rec[key] = r
                u = f" [{unit}]" if unit else ""
                top.set_yscale("log")
                top.set_ylabel(f"cluster − projected track{u}  (own: lower is better)", fontsize=8)
                bot.axhline(0.5, color=INK2, lw=0.8, ls=":")
                bot.set_ylabel("own cluster nearer the track's angle\nthan an unmatched one (share of pairs)", fontsize=8)
                for ax in (top, bot):
                    ax.set_xticks(range(8), SURF)
                    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False, ncol=2)
                a = r[word[0]]
                best = max(a, key=lambda s: a[s]["separation"])
                il1 = a.get("IL1", {})
                _title(top, f"{label.capitalize()}: own-cluster core RMS {n3(il1.get('own core RMS', np.nan))}{' ' + unit if unit else ''} on IL1, "
                            f"unmatched {n3(il1.get('unmatched core RMS', np.nan))} (naive projection)")
                _title(bot, f"{label.capitalize()} separates own from unmatched clusters in {100 * il1.get('separation', np.nan):.0f} % of pairs on "
                            f"IL1; most on {best} ({100 * a[best]['separation']:.0f} %)")
            num["cluster angle separation"] = rec
        return Panel("cluster_angles_separation", draw, ctx + "Above: the resolution of each angle input per surface, core and full RMS of "
                     "cluster − projected track for own clusters, and the core RMS of the unmatched clusters of the same window. Below: the "
                     "separation the difference gives on its own: of all pairs of one own and one unmatched cluster of a surface, the share "
                     "in which the own cluster has the smaller |cluster − projected track| (0.5, dotted: no separation); bars: 68 %, bootstrap over events. The ranking "
                     "forests use the two angle differences together with the two position differences; this is each angle alone. Informed "
                     "projection: inner surfaces only. A surface with fewer than 100 own clusters in these files is left out. "
                     + DISC_AZIMUTH + " " + PLACEHOLDER, grid=(2, 2), cell=(7.6, 3.9), adjust=dict(hspace=0.62, bottom=0.27))

    panels = []
    for key, label, unit, scale, c_d, c_cl, c_tk, largest in ANGLE_INPUTS:
        panels += [itself(key, label, unit, scale, c_cl, c_tk), minus_track(key, label, unit, scale, c_d, largest)]
    return panels + [summary()]


# ------------------------------------------------------------------------------------------------ 6. the windows' contents, naive and informed
def load_projections(files):
    """The projection study's arrays from the Python chain's own intermediates (extract_chain_tracks.py's per-file npz
    files, each checked bit for bit against its matrix point). Per genuine track and crossed surface, for the naive
    projection (the OT helix and its OT-only window) and the informed one (the step-1 projection and the narrowed
    window; inner surfaces of tracks with an outer cluster in the projection): does the particle have a cluster there,
    is it among the window clusters the chain keeps, and how many other clusters share the window."""
    keys = ("proj", "surface", "has_own", "own_in", "others")
    rows, metas, nev = {k: [] for k in keys + ("pt", "eta", "event")}, [], 0
    for path in files:
        z = np.load(path)
        m = json.loads(str(z["meta"]))
        if not m["exactness"].startswith("EXACT"):
            raise SystemExit(f"{path}: the chain re-run did not reproduce the stored point")
        metas.append(m)
        for k in keys:
            rows[k].append(z[k])
        t = z["trk"]
        ev = np.unique(z["entry"], return_inverse=True)[1]
        rows["pt"].append(z["pt"][t]), rows["eta"].append(np.abs(z["eta"][t])), rows["event"].append(nev + ev[t])
        nev += int(ev.max()) + 1
    D = {k: np.concatenate(v) for k, v in rows.items()}
    assert len({(m["point"], m["collection"]) for m in metas}) == 1, "one point at a time"
    D["meta"] = {"n_events": nev, "files": [f"{m['sample']}:{m['file']}" for m in metas], "point": metas[0]["point"],
                 "collection": metas[0]["collection"], "n_tracks_surfaces": int(len(D["proj"])),
                 "stored slots": metas[0]["stored slots per surface (nearest kept from the OT-only window)"]}
    return D


def projection_panels(D, num):
    """Clusters contained in the naive and the informed projection. Physics: the window must hold the particle's
    cluster and as few others as possible; after two outer clusters the extrapolation to the inner surfaces is
    several times shorter, so the window shrinks. (The clusters' angles: angle_panels.)"""
    m = D["meta"]
    ctx = (f"AAAA, Python chain, full precision (matrix point {m['point']}, {m['collection']} collection): {m['n_events']} events of "
           f"the validation-role files {', '.join(m['files'])}; genuine tracks. Every value is the chain's own (its re-run with "
           "intermediates kept reproduces the point's stored arrays bit for bit). A cluster counts as inside the window when it is "
           f"among the window clusters the chain keeps: the nearest {'/'.join(str(x) for x in m['stored slots'])} on IL1-4, ID1-4 in "
           "the OT-only window, the nearest 8/4/8/4 on IL1, IL2, ID1, ID2 in the narrowed one. Bands: 68 %, bootstrap over events. "
           "SmartPixels angles are placeholders from a stand-in: no detector conclusion.")
    inner = np.isin(D["surface"], INNER)
    groups = (("naive: OT-only window, inner surfaces", (D["proj"] == 0) & inner, C_OT, ":", "o"),
              ("naive: OT-only window, outer surfaces", (D["proj"] == 0) & ~inner, C_ALT, "-.", "^"),
              ("informed: window after the step-1 fit, inner surfaces", (D["proj"] == 1), C_FIT, "-", "s"))
    pt_edges, eta_edges = np.array([2, 3, 4, 6, 10, 100.0]), np.linspace(0, 2.4, 7)

    def versus(quantity, var, edges, name, ylabel, title, need_own):
        def draw(ax):
            style(ax)
            xc = np.sqrt(edges[:-1] * edges[1:]) if var == "pt" else (edges[:-1] + edges[1:]) / 2
            rec = {}
            for lab, sel, col, ls, mk in groups:
                sel = sel & (D["has_own"] if need_own else True)
                vals = []
                for a, b in zip(edges[:-1], edges[1:]):
                    k = sel & (D[var] >= a) & (D[var] < b)
                    vals.append(boot_stat(np.mean, D[quantity][k].astype(float), D["event"][k], nboot=60) if k.sum() > 50
                                else (np.nan,) * 3)
                v = np.array(vals)
                ax.fill_between(xc, v[:, 1], v[:, 2], color=col, alpha=0.25, lw=0)
                ax.plot(xc, v[:, 0], color=col, ls=ls, marker=mk, ms=6, lw=2, label=f"{lab} (all: {D[quantity][sel].mean():.3g})")
                rec[lab] = {"all": float(D[quantity][sel].mean()), "bins": v[:, 0].tolist(), "n": int(sel.sum())}
            num[name] = rec
            if var == "pt":
                ax.set_xscale("log")
                _plain_log(ax.xaxis, [2, 3, 5, 10, 20, 50])
            if quantity == "others":
                ax.set_yscale("log")
                _plain_log(ax.yaxis, [0.5, 1, 2, 5, 10, 20, 50])
            ax.set_xlabel("OT track pT [GeV]" if var == "pt" else "OT track |η|", fontsize=8)
            ax.set_ylabel(ylabel, fontsize=8)
            _title(ax, title(rec))
            _legend_below(ax)
        return Panel(name, draw, ctx + (" Only surfaces where the particle left a cluster." if need_own else
                                         " Every crossed surface; the particle's own clusters are not counted."))

    g0, g2 = groups[0][0], groups[2][0]
    t_in = lambda r: (f"The particle's cluster is inside the window on {100 * r[g0]['all']:.1f} % of inner surfaces before the "   # noqa: E731
                      f"step-1 fit and {100 * r[g2]['all']:.1f} % after")
    t_ot = lambda r: (f"Other clusters sharing the inner window: {r[g0]['all']:.1f} per surface before the step-1 fit, "       # noqa: E731
                      f"{r[g2]['all']:.1f} after")
    return [versus("own_in", "pt", pt_edges, "projection_own_in_window_vs_pt",
                     "own cluster inside the window (higher is better)", t_in, True),
              versus("own_in", "eta", eta_edges, "projection_own_in_window_vs_eta",
                     "own cluster inside the window (higher is better)", t_in, True),
              versus("others", "pt", pt_edges, "projection_other_clusters_vs_pt",
                     "other clusters in the window, mean (lower is better)", t_ot, False),
              versus("others", "eta", eta_edges, "projection_other_clusters_vs_eta",
                     "other clusters in the window, mean (lower is better)", t_ot, False)]


# ------------------------------------------------------------------------------------------------ 7. full precision against a quantization scenario
def quantization_panel(Pa, Pb, num):
    """ONE figure: the window and selection quantities of two points on the same tracks, full precision (Pa) against a
    quantization scenario (Pb), per surface. Both sides are the Python chain's stored point arrays (stage-1 cache and
    chain output): nothing is recomputed. Physics: quantized cluster positions and the sensor's cap on clusters sent
    change which clusters reach a window and how sharply the chain can tell the particle's own from the others."""
    if not (np.array_equal(Pa["ids"], Pb["ids"]) and np.array_equal(Pa["sample"], Pb["sample"])):
        raise SystemExit("the two points do not hold the same evaluation tracks, in order")
    ma, mb = Pa["meta"], Pb["meta"]
    gen = Pa["genuine"]
    sides = ((Pa, "full precision", C_OT, "o", "-"), (Pb, mb["label"].split("_", 2)[2].replace("_", " "), C_CORR, "s", "--"))

    def quantities(P):
        crossed = P["cross"] & gen[:, None]
        has = crossed & P["has_own"]
        informed = crossed
        return (("Clusters in the OT-only window", "clusters in the window, mean (lower is better)", P["stage1_nwin"].astype(float), crossed,
                 range(8), True),
                ("Own cluster among the window clusters the chain keeps, OT-only window", "share of surfaces with an own cluster (higher is better)",
                 np.isfinite(P["stage1_tU"]).astype(float), has, range(8), False),
                ("Clusters in the narrowed window (after the step-1 fit)", "clusters in the window, mean (lower is better)",
                 P["nwin"].astype(float), informed, INNER, True),
                ("The kept cluster is the particle's own", "share of surfaces with an own cluster (higher is better)",
                 (P["own"] & np.isfinite(P["U"])).astype(float), has, range(8), False))

    def draw(axes):
        rec = {}
        for k, ax in enumerate(np.ravel(axes)):
            style(ax)
            for P, word, col, mk, ls in sides:
                title, ylabel, val, sel, surfaces, log = quantities(P)[k]
                v = np.array([boot_stat(np.mean, val[sel[:, s], s], P["event_id"][sel[:, s]], nboot=40) if sel[:, s].sum() > 50
                              else (np.nan,) * 3 for s in surfaces])
                for part in ([j for j, s in enumerate(surfaces) if s < 4], [j for j, s in enumerate(surfaces) if s >= 4]):
                    x = [list(surfaces)[j] for j in part]
                    ax.fill_between(x, v[part, 1], v[part, 2], color=col, alpha=0.25, lw=0)
                    ax.plot(x, v[part, 0], color=col, marker=mk, ls=ls, lw=1.8, ms=6, label=word if part and part[0] == 0 else None)
                rec.setdefault(title, {})[word] = {SURF[s]: float(v[j, 0]) for j, s in enumerate(surfaces)}
            if log:
                ax.set_yscale("log")
                _plain_log(ax.yaxis, [0.5, 1, 2, 5, 10, 20, 50, 100])
            ax.set_xticks(range(8), SURF)
            ax.set_ylabel(ylabel, fontsize=8)
            a, b = (rec[title][w]["IL1"] for w in (sides[0][1], sides[1][1]))
            _title(ax, f"{title}: IL1 {a:.3g} (full precision), {b:.3g} ({sides[1][1]})")
            ax.legend(fontsize=7.5, frameon=False, loc="best")
        num["full precision against " + sides[1][1]] = rec
    return Panel(f"quantization_full_precision_vs_{mb['label'].split('_', 2)[2]}", draw,
                 f"AAAA, {ma['collection']} collection ({ma['ot_table']}), Python chain, both sides from the stored arrays of a matrix point "
                 f"(stage-1 cache and chain output; nothing recomputed): {ma['label']} (full precision) and {mb['label']}. The same "
                 f"{int(gen.sum()):,} genuine tracks of the {len(ma['files'])} evaluation files (validation role), {ma['n_events']:,} events; "
                 "per crossed surface. Bands: 68 %, bootstrap over events. The matrix has no prompt trunc4744 point in the global angle form: "
                 "this one's rankers read the sensor-frame (local) slopes, so the difference between the two sides is quantization (positions, "
                 "angles, the cap on clusters sent) together with the angle form. The angle differences themselves are not compared: they are "
                 "different quantities in the two forms. Own cluster among the window clusters: the nearest 64/32/16/4/64/32/16/8 kept on "
                 "IL1-4, ID1-4. SmartPixels angles are placeholders from a stand-in: no detector conclusion.", grid=(2, 2))


# ------------------------------------------------------------------------------------------------ 8. the other scenarios
QUANT_WORDS = {"notruncfloat": "no cap, full precision", "truncfloat": "cap of 3 clusters, float values",
               "twotruncfloat": "cap of 2 clusters, float values", "onetruncfloat": "cap of 1 cluster, float values",
               "trunc4744": "cap of 3, values in 4/7/4/4 bits", "trunc4444": "cap of 3, values in 4/4/4/4 bits"}
ANGLE_FORM_WORDS = {"both_angles_local": "sensor-frame angles"}
SCENARIO_COLOURS = (C_OT, C_FIT, C_ALT, C_CORR, "#6250d6", "#b8860b")


def point_name(label):
    """(detector scenario, collection, quantization scenario, angle form or '') of a point folder's name."""
    det, coll, rest = label.split("_", 2)
    quant, _, form = rest.partition("_")
    return det, coll, quant, form


def scenario_words(label, with_detector):
    det, _, quant, form = point_name(label)
    w = f"{QUANT_WORDS.get(quant, quant)} ({quant})" + (f", {ANGLE_FORM_WORDS.get(form, form)}" if form else "")
    return f"{det}: {w}" if with_detector else w


def finished_points(root):
    """{name: folder} of the point folders under `root` that are finished (they hold MATRIX_DONE)."""
    return {os.path.basename(d): d for d in sorted(glob.glob(os.path.join(root, "*")))
            if os.path.isfile(os.path.join(d, "MATRIX_DONE")) and os.path.isfile(os.path.join(d, "eval", "eval_tracks.npz"))}


def load_eval(folder):
    """A finished point's stored evaluation arrays (eval/eval_tracks.npz) and nothing else: what the scenario overlays
    read. Refuses a point that is not finished or whose evaluation files include a sealed file."""
    folder = os.path.abspath(folder)
    if not os.path.isfile(os.path.join(folder, "MATRIX_DONE")):
        raise SystemExit(f"{folder}: not a finished point (no MATRIX_DONE)")
    roles = json.load(open(os.path.join(folder, "roles.json")))
    name = {int(v["code"]): s for s, v in roles["samples"].items()}
    E = dict(np.load(os.path.join(folder, "eval", "eval_tracks.npz")))
    files = sorted({f"{name[int(c)]}_f{int(f):02d}" for c, f in zip(E["sample"], E["ids"][:, 0])})
    if any(OSU.is_sealed(f + ".npz") for f in files):
        raise SystemExit(f"{folder}: a sealed file is among the point's evaluation files")
    E["event_id"] = np.unique(np.stack([E["sample"].astype(np.int64), E["ids"][:, 0].astype(np.int64),
                                        E["ids"][:, 1].astype(np.int64)], axis=1), axis=0, return_inverse=True)[1].ravel()
    collection = open(os.path.join(folder, "COLLECTION")).read().strip()
    E["meta"] = {"folder": folder, "label": os.path.basename(folder), "collection": collection,
                 "ot_table": "L1TExtTrack" if collection == "extended" else "L1TTrack", "files": files,
                 "n_tracks": int(len(E["ids"])), "n_events": int(E["event_id"].max() + 1)}
    return E


def scenario_groups(done):
    """The overlays to draw, from the finished points: [(file name, heading, with detector scenario, [point names])];
    the first point of a group is its reference. A group needs its reference and at least one other point. The
    prompt collection carries the detector-scenario comparison; the extended one only AAAA's quantization scenarios."""
    want = (("scenarios_AAAA_prompt", "AAAA, prompt collection, quantization scenarios", False,
             ["AAAA_prompt_notruncfloat", "AAAA_prompt_truncfloat", "AAAA_prompt_twotruncfloat", "AAAA_prompt_onetruncfloat",
              "AAAA_prompt_trunc4744", "AAAA_prompt_trunc4744_both_angles_local", "AAAA_prompt_trunc4444"]),
            ("scenarios_AAAA_extended", "AAAA, extended collection, quantization scenarios", False,
             ["AAAA_extended_notruncfloat", "AAAA_extended_truncfloat", "AAAA_extended_twotruncfloat",
              "AAAA_extended_onetruncfloat", "AAAA_extended_trunc4744", "AAAA_extended_trunc4444"]),
            ("scenarios_AAAI_prompt", "AAAI against AAAA, prompt collection", True,
             ["AAAA_prompt_notruncfloat", "AAAI_prompt_notruncfloat", "AAAI_prompt_truncfloat", "AAAI_prompt_trunc4744",
              "AAAI_prompt_trunc4444"]),
            ("scenarios_IAAA_prompt", "IAAA against AAAA, prompt collection", True,
             ["AAAA_prompt_notruncfloat", "IAAA_prompt_notruncfloat", "IAAA_prompt_truncfloat", "IAAA_prompt_trunc4744",
              "IAAA_prompt_trunc4444"]))
    groups = []
    for name, heading, with_det, names in want:
        have = [n for n in names if n in done]
        if names[0] in have and len(have) > 1:
            groups.append((name, heading, with_det, have))
    return groups


def scenario_group_panels(name, heading, with_det, points, num):
    """Three figures for a group of finished points: the fit's d0 and z0 core width against pT on genuine prompt
    tracks, and the clean score's ROC in the prompt window. `points`: load_eval records, the reference first. Only
    stored arrays are read; every point is evaluated on its own chain's tracks and labels."""
    words = [scenario_words(P["meta"]["label"], with_det) for P in points]
    cols = SCENARIO_COLOURS[:len(points)]
    lss = ("-", "--", "-.", ":", "--", "-.")
    pt_edges = np.array([2, 3, 4, 6, 10, 20, 100.0])
    xc = np.sqrt(pt_edges[:-1] * pt_edges[1:])
    grid = np.logspace(-3, 0, 121)
    sel = [P["genuine"] & P["has_fit"] & (P["cls"] == 0) for P in points]
    fitted = [float(m.sum() / max((P["genuine"] & (P["cls"] == 0)).sum(), 1)) for P, m in zip(points, sel)]
    rec = num.setdefault(heading, {})
    m0 = points[0]["meta"]
    local = [P["meta"]["label"] for P in points if point_name(P["meta"]["label"])[3]]
    source = (f"Reference: {words[0]}. Each finished matrix point's own stored evaluation arrays of the Python chain on "
              f"{m0['ot_table']} (nothing recomputed; {len(m0['files'])} validation files, {m0['n_events']:,} events). Cap: the "
              "clusters a sensor sub-area sends per event. ")
    tail = (("The 4/7/4/4-bit point reads sensor-frame slopes (the only form the matrix has here): quantization and angle "
             "form together. " if local else "")
            + "Bands: 68 %, bootstrap over events. SmartPixels angles are placeholders from a stand-in: no detector conclusion.")

    def resolution(j):
        def draw(ax):
            style(ax)
            overall = [core(P["resid_fit"][m, j]) for P, m in zip(points, sel)]
            for P, m, w, col, ls, tot, eff in zip(points, sel, words, cols, lss, overall, fitted):
                v = np.array([boot_stat(core, P["resid_fit"][m & (P["pt"] >= a) & (P["pt"] < b), j],
                                        P["event_id"][m & (P["pt"] >= a) & (P["pt"] < b)], nboot=40)
                              if (m & (P["pt"] >= a) & (P["pt"] < b)).sum() > 100 else (np.nan,) * 3
                              for a, b in zip(pt_edges[:-1], pt_edges[1:])])
                ax.fill_between(xc, v[:, 1], v[:, 2], color=col, alpha=0.2, lw=0)
                ax.plot(xc, v[:, 0], color=col, ls=ls, marker="o", ms=4, lw=1.8,
                        label=f"{w}: {tot:.3g} {PAR_UNIT[j]} (×{tot / overall[0]:.2f}); fitted {100 * eff:.1f} %")
                rec.setdefault(P["meta"]["label"], {}).update({
                    f"{PAR[j]} core [{PAR_UNIT[j]}]": tot, f"{PAR[j]} core, ratio to the reference": tot / overall[0],
                    f"{PAR[j]} core against pT": v[:, 0].tolist(), "genuine prompt tracks with a fit": int(m.sum()),
                    "share of genuine prompt tracks with a fit": eff})
            ax.set_xscale("log")
            _plain_log(ax.xaxis, [2, 3, 5, 10, 20, 50])
            ax.set_yscale("log")
            _plain_log(ax.yaxis, [5, 10, 20, 30, 50, 70, 100, 150, 200, 300])
            ax.set_xlabel("OT track pT [GeV]", fontsize=8)
            ax.set_ylabel(f"{PAR[j]} core width of the fit [{PAR_UNIT[j]}]  (lower is better)", fontsize=8)
            r = np.array(overall[1:]) / overall[0]
            _title(ax, f"{heading}: {PAR[j]} core of the fit {overall[0]:.3g} {PAR_UNIT[j]} (reference), "
                       f"{OSU.span(r, '{:.2f}')} times that (others)")
            _legend_below(ax)
        return Panel(f"{name}_{PAR_FILE[j]}_core_vs_pt", draw, source +
                     f"Core width (half the 16-84 % interval) of the fit's {PAR[j]} minus the true value against pT, genuine "
                     "prompt tracks with a fitted cluster; legend: the width over all pT, its ratio to the reference, the "
                     "share of genuine prompt tracks that get a fit. " + tail)

    def clean(ax):
        style(ax)
        aucs, shares = [], []
        for P, w, col, ls in zip(points, words, cols, lss):
            win = P["win"] == 0
            shares.append(100 * float((win & P["y_clean"]).sum() / max(win.sum(), 1)))
            mid, lo, hi, auc, alo, ahi = roc_band(P["board"][win], P["y_clean"][win], P["event_id"][win], grid, nboot=40)
            ax.fill_between(grid, lo, hi, color=col, alpha=0.2, lw=0)
            ax.plot(grid, mid, color=col, ls=ls, lw=1.8,
                    label=f"{w}: {shares[-1]:.1f} % clean; AUC {auc:.3f} [{alo:.3f}, {ahi:.3f}]")
            aucs.append(auc)
            rec.setdefault(P["meta"]["label"], {}).update({
                "clean score AUC, prompt window": auc, "clean score AUC 68 %": [alo, ahi],
                "clean tracks kept at 1 % and 10 % of the others": [float(np.interp(0.01, grid, mid)), float(np.interp(0.1, grid, mid))],
                "tracks in the prompt window": int(win.sum()), "clean among them": int((win & P["y_clean"]).sum())})
        ax.set_xscale("log")
        ax.set_xlim(1e-3, 1)
        ax.set_ylim(0, 1.02)
        ax.set_xlabel("tracks that are not clean, passing the cut (lower is better)", fontsize=8)
        ax.set_ylabel("clean tracks passing the cut (higher is better)", fontsize=8)
        _title(ax, f"{heading}: clean tracks {shares[0]:.1f} % (reference), {OSU.span(shares[1:], '{:.1f}')} % (others); "
                   f"clean score AUC {aucs[0]:.3f}, {OSU.span(aucs[1:], '{:.3f}')}")
        _legend_below(ax)

    return [resolution(0), resolution(1),
            Panel(f"{name}_clean_roc", clean, source +
                  "Clean (matched, no wrong cluster in the fit) against the rest, every track of the prompt window. Each "
                  "point's score is trained and labelled on its own chain's tracks: read the share of clean tracks "
                  "(legend) as the cost, and the curve as how well that scenario's score finds them. " + tail)]


def scenario_panels(root, num):
    """The scenario overlays of the finished points under `root` (the matrix's points folder); num records the
    finished points and the detector scenarios without any."""
    done = finished_points(root)
    num["finished points"] = sorted(done)
    num["detector scenarios without a finished point"] = [d for d in ("AAAI", "IAAA")
                                                           if not any(n.startswith(d + "_") for n in done)]
    cache = {}
    get = lambda n: cache.setdefault(n, load_eval(done[n]))       # noqa: E731
    return [pn for name, heading, with_det, names in scenario_groups(done)
            for pn in scenario_group_panels(name, heading, with_det, [get(n) for n in names], num)]


def study_brgbl_projections(X, K, P_, ax_row, out):
    """Omnibus study: projection_panels on the chain files of --brgbl-chain (extract_chain_tracks.py's output folder)."""
    files = sorted(f for f in glob.glob(os.path.join(out.get("_brgbl_chain") or "", "AAAA_prompt_notruncfloat__*.npz"))
                   if not OSU.is_sealed(f))
    if not files:
        out["brgbl_projections"] = {"skipped": "needs the Python chain's per-file arrays (--brgbl-chain: the output folder of "
                                               "extract_chain_tracks.py)"}
        for a in ax_row:
            a.axis("off")
        return
    D = load_projections(files)
    num = {}
    panels = projection_panels(D, num)
    for ax, pn in zip(ax_row, panels):
        pn.draw(ax)
    figdir = os.path.join(out.get("_figdir") or os.path.join(out["_outdir"], "figures"), D["meta"]["point"])
    num["figures"] = [pn.save(figdir) for pn in panels]
    num["meta"] = D["meta"]
    out["brgbl_projections"] = num
