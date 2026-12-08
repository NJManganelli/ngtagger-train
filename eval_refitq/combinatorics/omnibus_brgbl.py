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

    def __init__(self, name, draw, caption, grid=None):
        """grid (rows, columns): draw takes that array of axes instead of one (a comparison of several quantities)."""
        self.name, self.draw, self.caption, self.grid = name, draw, caption, grid

    def figure(self):
        """The panel on a figure of its own, with its caption below."""
        if self.grid:
            fig, ax = plt.subplots(*self.grid, figsize=(5.6 * self.grid[1], 3.9 * self.grid[0] + 2.2))
            fig.subplots_adjust(left=0.07, right=0.98, top=0.93, bottom=0.17, hspace=0.42, wspace=0.22)
            self.draw(ax)
            fig.text(0.02, 0.012, _wrap(self.caption, 190), fontsize=7.4, color=INK2, va="bottom", ha="left")
            return fig
        fig, ax = plt.subplots(figsize=(7.4, 6.4))
        fig.subplots_adjust(left=0.12, right=0.97, top=0.91, bottom=0.40)
        self.draw(ax)
        ax.title.set_fontsize(10.5)
        fig.text(0.02, 0.012, _wrap(self.caption, 118), fontsize=7.4, color=INK2, va="bottom", ha="left")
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
    from matplotlib.ticker import FixedLocator, NullFormatter, FuncFormatter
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


# ------------------------------------------------------------------------------------------------ 5. projections and angles
ANGLES = (("dph", "direction azimuth in the bending plane (the chain's input)", "mrad", 1e3),
          ("dct", "cot θ, longitudinal (the chain's input)", "10⁻³", 1e3))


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


def load_projections(files):
    """The projection study's arrays from the Python chain's own intermediates (extract_chain_tracks.py's per-file npz
    files, each checked bit for bit against its matrix point). Per genuine track and crossed surface, for the naive
    projection (the OT helix and its OT-only window) and the informed one (the step-1 projection and the narrowed
    window; inner surfaces of tracks with an outer cluster in the projection): does the particle have a cluster there,
    is it among the window clusters the chain keeps, how many other clusters share the window, and the angle
    differences of own and other clusters to the projected track (the ranking forests' two angle inputs)."""
    keys = ("proj", "surface", "has_own", "own_in", "others", "own_dph", "own_dct")
    rows, other, metas, nev = {k: [] for k in keys + ("pt", "eta", "event")}, {}, [], 0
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
        for p in (0, 1):
            for si in range(8):
                for a in ("dph", "dct"):
                    if f"other_{a}_{p}_{si}" in z.files:
                        other.setdefault((p, si), {}).setdefault(a, []).append(z[f"other_{a}_{p}_{si}"])
    D = {k: np.concatenate(v) for k, v in rows.items()}
    D["other"] = {k: {a: np.concatenate(v[a]) for a in v} for k, v in other.items()}
    assert len({(m["point"], m["collection"]) for m in metas}) == 1, "one point at a time"
    D["meta"] = {"n_events": nev, "files": [f"{m['sample']}:{m['file']}" for m in metas], "point": metas[0]["point"],
                 "collection": metas[0]["collection"], "n_tracks_surfaces": int(len(D["proj"])),
                 "stored slots": metas[0]["stored slots per surface (nearest kept from the OT-only window)"]}
    return D


def projection_panels(D, num):
    """Clusters contained in the naive and the informed projection, and cluster angle against the projected track's
    angle. Physics: the window must hold the particle's cluster and as few others as possible; after two outer
    clusters the extrapolation to the inner surfaces is several times shorter, so the window shrinks. The angle
    difference of an own cluster is the sensor's angle resolution folded with the track's direction error; other
    clusters have unrelated directions, which is what the ranking forests use."""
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
    panels = [versus("own_in", "pt", pt_edges, "projection_own_in_window_vs_pt",
                     "own cluster inside the window (higher is better)", t_in, True),
              versus("own_in", "eta", eta_edges, "projection_own_in_window_vs_eta",
                     "own cluster inside the window (higher is better)", t_in, True),
              versus("others", "pt", pt_edges, "projection_other_clusters_vs_pt",
                     "other clusters in the window, mean (lower is better)", t_ot, False),
              versus("others", "eta", eta_edges, "projection_other_clusters_vs_eta",
                     "other clusters in the window, mean (lower is better)", t_ot, False)]

    def resolution(key, label, unit, scale):
        def draw(ax):
            style(ax)
            rec = {}
            for p, word, col in ((0, "naive (OT track)", C_OT), (1, "informed (step-1 fit)", C_FIT)):
                surf = [s for s in range(8) if ((D["proj"] == p) & (D["surface"] == s) & D["has_own"]).sum() > 100]
                vals = {s: D["own_" + key][(D["proj"] == p) & (D["surface"] == s) & D["has_own"]] * scale for s in surf}
                for part, lab in (([s for s in surf if s < 4], True), ([s for s in surf if s >= 4], False)):   # no line from
                    ax.plot(part, [core_rms(vals[s]) for s in part], "o-", color=col, lw=2, ms=7,              # barrel to discs
                            label=f"{word}: core RMS" if lab else None)
                    ax.plot(part, [full_rms(vals[s]) for s in part], "s--", color=col, lw=1.4, ms=6, mfc="white",
                            label=f"{word}: full RMS" if lab else None)
                rec[word] = {SURF[s]: {"core RMS": core_rms(vals[s]), "full RMS": full_rms(vals[s]), "n": int(len(vals[s]))}
                             for s in surf}
            num[f"own-cluster angle resolution, {key}"] = rec
            ax.set_yscale("log")
            ax.set_xticks(range(8), SURF)
            ax.set_ylabel(f"own cluster − projected track, {unit}  (lower is better)", fontsize=8)
            a, b = rec["naive (OT track)"].get("IL1", {}).get("core RMS", np.nan), rec["informed (step-1 fit)"].get(
                "IL1", {}).get("core RMS", np.nan)
            _title(ax, f"{label.split(' (')[0].capitalize()}: own cluster against the projected track, IL1 core RMS {a:.3g} "
                       f"{unit} (naive) and {b:.3g} (informed)")
            _legend_below(ax)
        return Panel(f"angle_resolution_{key}", draw, ctx + f" {label[0].upper() + label[1:]}. Own cluster: the particle's cluster nearest the "
                     "projection. Core RMS: RMS about zero of the 3σ-clipped core; full RMS: every value. On a disc the track is "
                     "close to the sensor's normal, so the azimuth of its direction is poorly defined there.")

    def distribution(key, label, unit, scale, si=0):
        def draw(ax):
            style(ax)
            own = {p: D["own_" + key][(D["proj"] == p) & (D["surface"] == si) & D["has_own"]] * scale for p in (0, 1)}
            oth = {p: D["other"][(p, si)][key] * scale for p in (0, 1)}
            lim = 6 * core_rms(own[0])
            for p, word, col in ((0, "naive", C_OT), (1, "informed", C_FIT)):
                _hist(ax, own[p], -lim, lim, col, f"{word}: own cluster ({np.isfinite(own[p]).sum():,}), core RMS "
                      f"{core_rms(own[p]):.3g} {unit}", nbins=60)
                _hist(ax, oth[p], -lim, lim, col, f"{word}: other clusters in the window ({np.isfinite(oth[p]).sum():,})",
                      nbins=60, ls="--", lw=1.2)
            ax.set_yscale("log")
            ax.set_xlabel(f"cluster − projected track, {label.split(' (')[0]} [{unit}]  (edge bins hold the overflow)", fontsize=8)
            ax.set_ylabel("share of clusters per bin", fontsize=8)
            _title(ax, f"{SURF[si]}, {label.split(' (')[0]}: own clusters peak at the projected track's angle; other clusters "
                       "in the window do not")
            _legend_below(ax)
        return Panel(f"angle_distribution_{key}_{SURF[si]}", draw, ctx + f" {label[0].upper() + label[1:]}. Surface {SURF[si]}. On a disc the track "
                     "is close to the sensor's normal, so the azimuth of its direction is poorly defined there.")

    for key, label, unit, scale in ANGLES:
        panels += [resolution(key, label, unit, scale), distribution(key, label, unit, scale)]
    return panels


# ------------------------------------------------------------------------------------------------ 6. full precision against a quantization scenario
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


# ------------------------------------------------------------------------------------------------ 6. the other scenarios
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
