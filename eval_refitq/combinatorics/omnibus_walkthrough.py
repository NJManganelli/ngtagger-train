"""Step-through of example tracks through the stages of BR-GBL, as frames and as an animation.

One track, one frame per stage, two views side by side: r-phi and r-z. Both views are drawn ABOUT THE OT HELIX:
the horizontal axis is a cluster's distance from the OT track's helix at the cluster's own radius (u = r dphi in the
r-phi view; v = dz on a barrel layer, dr on a disc, in the r-z view), the vertical axis the radius. The OT track is
then the vertical line at 0, a window is a horizontal bar, and a refitted helix is a curve that leaves the line.
In true x-y or r-z coordinates a 0.5 mm window at 3 cm could not be seen next to a 15 cm lever arm.

WHERE EVERY NUMBER COMES FROM: the Python BR-GBL chain itself, at full precision (matrix points
AAAA_prompt_notruncfloat and AAAA_extended_notruncfloat). extract_chain_tracks.py re-runs the chain on the example
tracks' files with every stage's intermediates kept, checks the re-run against the point's stored arrays bit for bit,
and writes one npz per track; this module only reads those files and draws. Nothing is recomputed here: the windows,
the clusters in them, their differences to the track, every ranker score, the fits and the kept clusters are the
chain's own values. The only things computed for the picture are the three helix curves (OT, step-1 projection, final
fit) drawn from the chain's parameters, and the nominal surface positions of the first frame.

The track MVAs' outputs are the point's stored evaluation (eval/eval_tracks.npz) for the same track.

WHAT STAYS THE SAME FROM FRAME TO FRAME. Every cluster of a track (cluster_table) is drawn on every frame, in both
views, at the same place; only its marker changes with its state (cluster_states): near the track, ranked, chosen by
a ranker, in the final fit, a candidate left out of the fit, not chosen (faded). The legend (legend_entries), the axes,
the scale of the score colours and the box of fit quality and track-MVA outputs (value_box: a dash until a value is
computed) are the same on every frame. A score label (score_labels: the 3 highest per surface, the 3 highest disc
pairs) appears on its surface's ranking frame and then stays where it is.

Truth (the particle's own clusters, its helix) is drawn for the reader only and enters nothing.
"""
from __future__ import annotations

import json
import os
import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import animation

SURF = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")
INNER, OUTER = (0, 1, 4, 5), (2, 3, 6, 7)
HOLD_SECONDS = 4.0
PAR = ("d0", "z0", "rInv", "phi0", "tanL")
INK, INK2, SURFACE, GRID = "#0b0b0b", "#52514e", "#fcfcfb", "#e4e3df"
C_OT, C_STEP1, C_FIT, C_TRUTH, C_KEPT = "#52514e", "#eb6834", "#2a78d6", "#1baf7a", "#d03b3b"
# nominal surface positions, for the first frame's drawing only (cm)
BARREL_R, BARREL_HALF_Z = (2.85, 5.95, 10.33, 14.5), (19.94, 20.07, 20.07, 20.07)
DISC_Z, DISC_R = (25.65, 32.65, 41.57, 52.97), (3.0, 16.5)
SOURCE = "Python chain, full precision"


# ------------------------------------------------------------------------------------------------ helix (exact in d0)
def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def s_at_r(r, h):
    """Transverse arc length from the point of closest approach to radius r; NaN where the helix does not reach r."""
    d0, rinv = h["d0"], h["rInv"]
    with np.errstate(invalid="ignore", divide="ignore"):
        den = 1 + rinv * d0
        L2 = (r * r - d0 * d0) / den
        L = np.where((L2 >= 0) & (den > 0), np.sqrt(np.abs(L2)), np.nan)
        x = rinv * L / 2
        s = L if abs(rinv) < 1e-9 else 2 * np.arcsin(np.clip(x, -1, 1)) / rinv
        return np.where(np.abs(x) <= 1, s, np.nan)


def phi_at_r(r, h):
    d0, rinv = h["d0"], h["rInv"]
    with np.errstate(invalid="ignore", divide="ignore"):
        arg = (d0 + rinv * (r * r + d0 * d0) / 2) / (r * (1 + rinv * d0))
    return h["phi0"] - np.arcsin(np.clip(arg, -1, 1))


def z_at_r(r, h):
    return h["z0"] + h["tanL"] * s_at_r(r, h)


# ------------------------------------------------------------------------------------------------ one track's record
def load_track(path):
    """One example track as extract_chain_tracks.py wrote it: every array of the npz, 'meta' as a dict, and the three
    helices (OT, step-1 projection, final fit) as parameter dicts."""
    z = np.load(path)
    rec = {k: z[k] for k in z.files if k != "meta"}
    rec["meta"] = json.loads(str(z["meta"]))
    if not rec["meta"]["exactness"].startswith("EXACT"):
        raise SystemExit(f"{path}: the chain re-run did not reproduce the stored point")
    for name, key in (("h_ot", "ot"), ("h_step1", "projection"), ("h_fit", "fit")):
        rec[name] = dict(zip(PAR, (float(x) for x in rec[key])))
    rec["h_true"] = dict(zip(PAR, (float(x) for x in rec["truth"][2:7]))) if rec["truth"][0] > 0.5 else None
    return rec


# ------------------------------------------------------------------------------------------------ the clusters and their states
NEAR, RANKED, CHOSEN, FIT, DROPPED, NOT_CHOSEN = range(6)
STATE_WORDS = ("cluster near the track, not ranked (yet)", "ranked cluster (colour: its ranker score)",
               "chosen by a ranker: a candidate for the fit", "cluster in the final fit",
               "candidate left out of the final fit", "not chosen: outside the narrowed window, not ranked, or ranked lower")
F_DETECTOR, F_OT, F_WINDOWS, F_OUTER, F_STEP1, F_NARROWED, F_INNER, F_FIT, F_MVA = range(9)      # the frames, in order


def cluster_table(rec):
    """Every cluster a walk-through draws, once each, the same table for every frame: the clusters the chain stores
    from the OT-only windows and from the narrowed ones, the kept clusters, and the particle's own clusters. Per
    cluster: surface index, index in the event's cluster table, distance from the OT helix (u, v in cm), position
    (r, phi, z), own, inside the narrowed window (in5), the score of the ranker that ranks its surface (NaN: not
    ranked), chosen by that ranker (outer surfaces: the top choice; inner: the top and the second), in the final fit,
    and kept (the chain's final choice on its surface, in the fit or not)."""
    rows = {}

    def put(si, ci, **kw):
        rows.setdefault((int(si), int(ci)), {}).update(kw)

    for nm in ("own", "kept"):
        for j, ci in enumerate(rec[nm + "_cidx"]):
            put(rec[nm + "_surface"][j], ci, u=rec[nm + "_u"][j], v=rec[nm + "_v"][j], r=rec[nm + "_r"][j], phi=rec[nm + "_phi"][j],
                z=rec[nm + "_z"][j], **{nm: True})
    for j, ci in enumerate(rec["s5_cidx"]):
        put(rec["s5_sidx"][j], ci, u=rec["s5_fot"][j, 0], v=rec["s5_fot"][j, 1], r=rec["s5_rz"][j, 0], z=rec["s5_rz"][j, 1],
            phi=rec["s5_phi"][j], in5=True, score5=rec["s5_score"][j])
    for j, ci in enumerate(rec["s1_cidx"]):
        put(rec["s1_sidx"][j], ci, u=rec["s1_feat"][j, 0], v=rec["s1_feat"][j, 1], r=rec["s1_rz"][j, 0], z=rec["s1_rz"][j, 1],
            phi=rec["s1_phi"][j], score1=rec["s1_score"][j])
    keys = sorted(rows)
    col = lambda k, default, kind=float: np.array([rows[q].get(k, default) for q in keys], kind)       # noqa: E731
    T = {"surface": np.array([k[0] for k in keys], int), "cidx": np.array([k[1] for k in keys], int)}
    T.update({k: col(k, np.nan) for k in ("u", "v", "r", "phi", "z")})
    T.update({k: col(k, False, bool) for k in ("own", "kept", "in5")})
    outer = np.isin(T["surface"], OUTER)
    single = np.where(outer, col("score1", -1.0), col("score5", -1.0))
    T["score"] = np.where(single >= 0, single, np.nan)                   # -1: beyond the nearest the ranker reads
    if rec["pair_type"] == 1:                                            # ID3 + ID4 chosen as a pair: a member's score is the
        for j in np.flatnonzero(T["surface"] >= 6):                      # best score of a choice it belongs to
            mem = rec["pair_a" if T["surface"][j] == 6 else "pair_b"] == T["cidx"][j]
            T["score"][j] = rec["pair_scores"][mem].max() if mem.any() else np.nan
    si, ci = T["surface"], T["cidx"]
    T["chosen"] = np.where(outer, ci == rec["outer_top_cidx"][si],
                           (ci == rec["inner_top_cidx"][si]) | (ci == rec["inner_second_cidx"][si]))
    T["fit"] = T["kept"] & rec["in_fit"][si]
    return T


def cluster_states(T, frame):
    """The state of every cluster of the table on one frame. A cluster is never removed: it starts NEAR, and from the
    frame of the selection it fails it is NOT_CHOSEN (drawn faded) on every later frame."""
    outer = np.isin(T["surface"], OUTER)
    ranked = np.isfinite(T["score"])
    ranking = np.where(outer, F_OUTER, F_INNER)                          # the frame on which the cluster's surface is ranked
    st = np.full(len(outer), NEAR)
    st[~outer & ~T["in5"] & (frame >= F_NARROWED)] = NOT_CHOSEN
    st[(frame == ranking) & ranked] = RANKED
    st[((frame >= ranking) & ~ranked) | (frame > ranking)] = NOT_CHOSEN
    st[(frame >= ranking) & T["chosen"]] = CHOSEN
    if frame >= F_FIT:
        st[T["chosen"] | T["kept"]] = DROPPED
        st[T["fit"]] = FIT
    return st


def _slots(x, half, sep):
    """Where the labels of the points x (ascending) go along the axis: above their point where there is room, at least
    sep apart, inside +-half."""
    out = np.clip(np.asarray(x, float), -half + sep / 2, half - sep / 2)
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i - 1] + sep)
    return out - max(out[-1] - (half - sep / 2), 0.0)


def score_labels(rec, T):
    """The score labels of a track, the same on every frame from the surface's ranking frame on: per surface the 3
    highest-scoring clusters; for ID3 + ID4 chosen as a pair, the 3 highest-scoring choices of the disc pair ranker
    (a label points to the middle of the pair, or to the one cluster of a choice with one disc left empty). Each group:
    the frame it appears on, the label row's radius, and per label the text and the point (u, v in mm, r in cm)."""
    groups = []
    for si in range(8):
        k = np.flatnonzero((T["surface"] == si) & np.isfinite(T["score"]))
        if not len(k) or (si >= 6 and rec["pair_type"] == 1):
            continue
        k = k[np.argsort(-T["score"][k], kind="stable")][:3]
        groups.append({"frame": F_OUTER if si in OUTER else F_INNER, "y": float(np.median(T["r"][T["surface"] == si])) + LABEL_RISE,
                       "u": 10 * T["u"][k], "v": 10 * T["v"][k], "r": T["r"][k], "text": [f"{x:.2f}" for x in T["score"][k]]})
    if rec["pair_type"] == 1 and len(rec["pair_scores"]):
        at = {(int(s), int(c)): j for j, (s, c) in enumerate(zip(T["surface"], T["cidx"]))}
        pts, text = [], []
        for j in np.argsort(-rec["pair_scores"], kind="stable")[:3]:
            mem = [at[q] for q in ((6, int(rec["pair_a"][j])), (7, int(rec["pair_b"][j]))) if q in at]
            if mem:
                pts.append([np.mean(T[q][mem]) for q in ("u", "v", "r")])
                text.append(f"{rec['pair_scores'][j]:.2f}")
        if pts:
            pts = np.array(pts)
            groups.append({"frame": F_OUTER, "y": float(np.median(T["r"][T["surface"] >= 6])), "u": 10 * pts[:, 0], "v": 10 * pts[:, 1],
                           "r": pts[:, 2], "text": text})
    return groups


def value_box(rec, frame):
    """The rows of the fixed box of fit quality and track-MVA outputs: (name, value), a value not yet computed on
    this frame shown as a dash, so the box has the same rows on every frame."""
    h, dash = rec["h_fit"], "—"
    mva = frame >= F_MVA and bool(rec["mva_found"])
    return [("step-1 fit χ²", f"{rec['step1_chi2']:.1f}" if frame >= F_STEP1 else dash),
            ("final fit χ²", f"{rec['chi2']:.1f}" if frame >= F_FIT else dash),
            ("fitted d0", f"{1e4 * h['d0']:+.0f} ± {1e4 * np.sqrt(rec['var_tab'][0]):.0f} µm" if frame >= F_FIT else dash),
            ("fitted z0", f"{h['z0']:+.3f} ± {np.sqrt(rec['var_tab'][1]):.3f} cm" if frame >= F_FIT else dash),
            ("clean score (higher = cleaner)", f"{rec['mva_board']:+.2f}" if mva else dash),
            ("start radius beyond 1 mm, network", f"{rec['mva_start_net']:.3f}" if mva else dash),
            ("start radius beyond 1 mm, forest", f"{rec['mva_start_tree']:.3f}" if mva else dash),
            ("corrected d0", f"{1e4 * rec['mva_corr'][0]:+.0f} µm" if mva else dash)]


def describe(rec):
    """One line naming the track: sample file, event identity, track index, OT kinematics."""
    m = rec["meta"]
    return (f"{m['nano']}  run {m['run']} lumi {m['lumi']} event {m['event']}  {m['ot_table']} index {m['ot_track']} "
            f"({m['collection']} collection): pT {rec['pt']:.1f} GeV, η {rec['eta']:+.2f}, OT d0 {1e4 * rec['ot'][0]:+.0f} µm")


def source(rec):
    return (f"source: {SOURCE} (matrix point {rec['meta']['point']}; the re-run reproduces the point's stored arrays bit for bit). "
            "SmartPixels angles are placeholders from a stand-in.")


# ------------------------------------------------------------------------------------------------ drawing
STAGES = ("where the track is: the detector views", "OT track", "stage 1: OT-only windows", "stage 2: outer ranking", "stage 3: step-1 fit",
          "stage 5: narrowed windows", "stage 6: inner ranking", "stage 7: final fit", "stage 8: track MVAs")
FIGSIZE = (13.6, 7.6)
AX_LEFT, AX_RIGHT = (0.055, 0.275, 0.325, 0.555), (0.405, 0.275, 0.325, 0.555)       # the two views, the same on every frame
LEGEND_AT, COLOURBAR_AT, BOX_AT = (0.752, 0.865), (0.772, 0.375, 0.2, 0.014), (0.757, 0.035, 0.236, 0.265)
LABEL_RISE = 0.85                                     # a score label's row sits this far above its surface's clusters (cm)
FADED = "#d2d1cb"
CMAP, NORM = plt.get_cmap("viridis"), plt.Normalize(0, 1)


def _extent(rec):
    w = rec["window1"][rec["cross1"]]
    return (max(w[:, 0].max(), 0.01) if len(w) else 0.1) * 1.25, (max(w[:, 1].max(), 0.05) if len(w) else 0.5) * 1.25


def legend_entries():
    """(handle, text) of the one legend: the same entries in the same order on every frame of every track."""
    line, ranked = plt.Line2D, CMAP(0.62)
    dot = lambda **kw: line([], [], marker="o", ls="", **kw)       # noqa: E731
    fill = dot(mfc=ranked, mec=INK, mew=0.5, ms=6)
    return [(line([], [], color=C_OT, lw=1.6, ls=":"), "OT track (naive projection)"),
            (line([], [], color=C_STEP1, lw=1.8, ls=(0, (4, 3))), "step-1 fit (informed projection)"),
            (line([], [], color=C_FIT, lw=2.6), "BR-GBL final fit"),
            (line([], [], color=C_TRUTH, lw=1.4, ls="--"), "true particle (for the reader only)"),
            (plt.Rectangle((0, 0), 1, 1, fc=C_OT, ec=C_OT, alpha=0.3), "OT-only window (stage 1)"),
            (plt.Rectangle((0, 0), 1, 1, fc=C_STEP1, ec=C_STEP1, alpha=0.3), "narrowed window (after the step-1 fit)"),
            (dot(mfc="none", mec=INK2, mew=0.8, ms=5), STATE_WORDS[NEAR]),
            (fill, STATE_WORDS[RANKED]),
            ((fill, dot(mfc="none", mec=C_KEPT, mew=1.1, ms=10)), STATE_WORDS[CHOSEN]),
            ((fill, dot(mfc="none", mec=C_KEPT, mew=2.2, ms=11)), STATE_WORDS[FIT]),
            ((dot(mfc=FADED, mec=FADED, ms=4), line([], [], marker="o", ls="", mfc="none", mec=C_KEPT, mew=1.1, ms=10, fillstyle="none",
                                                    alpha=0.55)), STATE_WORDS[DROPPED]),
            (dot(mfc=FADED, mec=FADED, ms=4), STATE_WORDS[NOT_CHOSEN]),
            (line([], [], marker="*", ls="", mfc="none", mec=C_TRUTH, mew=1.3, ms=11), "the particle's own cluster (for the reader only)"),
            (line([], [], color=ranked, lw=2.8), "ID3–ID4 pairs of the disc pair ranker (thick: the best)"),
            (line([], [], marker="$0.97$", ls="", color=INK, ms=15), "ranker score: the 3 highest per surface, the 3 highest disc pairs")]


def _furniture(fig, rec, frame, notes):
    """What is the same on every frame: title lines, the legend, the score colours' scale, the value box, the notes' place."""
    from matplotlib.legend_handler import HandlerTuple
    entries = legend_entries()
    fig.legend([h for h, _ in entries], [textwrap.fill(t, 40) for _, t in entries], loc="upper left", bbox_to_anchor=LEGEND_AT, fontsize=7.2,
               frameon=False, handlelength=2.2, labelspacing=0.5, borderaxespad=0, handler_map={tuple: HandlerTuple(ndivide=1, pad=0)})
    cax = fig.add_axes(COLOURBAR_AT)
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=NORM, cmap=CMAP), cax=cax, orientation="horizontal")
    cb.set_label("ranker score of a ranked cluster or pair (0 to 1)", fontsize=7.2)
    cax.tick_params(labelsize=7)
    x0, y0, w, h = BOX_AT
    fig.add_artist(plt.Rectangle((x0, y0), w, h, transform=fig.transFigure, fc="white", ec=INK2, lw=0.6))
    fig.text(x0 + 0.008, y0 + h - 0.03, "Fit quality and track MVAs", fontsize=8, fontweight="bold", color=INK)
    for j, (name, value) in enumerate(value_box(rec, frame)):
        y = y0 + h - 0.06 - 0.027 * j
        fig.text(x0 + 0.008, y, name, fontsize=7.4, color=INK2)
        fig.text(x0 + w - 0.008, y, value, fontsize=7.4, color=INK, ha="right")
    fig.suptitle(f"{STAGES[frame]}   ({frame + 1} of {len(STAGES)})", fontsize=13, fontweight="bold", x=AX_LEFT[0], ha="left", y=0.975)
    fig.text(AX_LEFT[0], 0.915, describe(rec), fontsize=7.8, color=INK2)
    fig.text(AX_LEFT[0], 0.885, source(rec), fontsize=7.8, color=INK2)
    fig.text(AX_LEFT[0], 0.012, "\n".join(textwrap.fill(n, 150) for n in notes), fontsize=8, color=INK, va="bottom")


def _clusters(ax, view, x, y, T, states):
    """Every cluster of the table on one view, drawn by its state; the particle's own clusters starred on top."""
    face = np.array([CMAP(NORM(s)) if np.isfinite(s) else (1, 1, 1, 1) for s in T["score"]]).reshape(-1, 4)
    look = {NEAR: dict(s=24, facecolors="none", edgecolors=INK2, linewidths=0.8, zorder=3),
            NOT_CHOSEN: dict(s=14, facecolors=FADED, edgecolors=FADED, linewidths=0.4, zorder=2),
            DROPPED: dict(s=14, facecolors=FADED, edgecolors=FADED, linewidths=0.4, zorder=2)}
    ring = {CHOSEN: dict(s=150, linewidths=1.1), FIT: dict(s=190, linewidths=2.2), DROPPED: dict(s=150, linewidths=1.1, linestyle="--", alpha=0.55)}
    for st in range(len(STATE_WORDS)):
        k = states == st
        kw = look.get(st) or dict(s=44, facecolors=face[k], edgecolors=INK, linewidths=0.5, zorder=4)
        ax.scatter(x[k], y[k], gid=f"clusters:{view}:{st}", **kw)
        if st in ring and k.any():
            ax.scatter(x[k], y[k], marker="o", facecolors="none", edgecolors=C_KEPT, zorder=6, **ring[st])
    o = T["own"]
    ax.scatter(x[o], y[o], marker="*", s=150, facecolors="none", edgecolors=C_TRUTH, linewidths=1.3, zorder=5, gid=f"own:{view}")


def _style(ax):
    ax.set_facecolor(SURFACE)
    ax.tick_params(labelsize=8, colors=INK2)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def draw_orientation(fig, rec, T):
    """Frame 0: the literal x-y and r-z views in cm, with the surfaces, the OT track, the clusters and the strip the
    later frames zoom into."""
    h = rec["h_ot"]
    axy, arz = fig.add_axes(AX_LEFT), fig.add_axes(AX_RIGHT)
    rr = np.linspace(max(abs(h["d0"]) + 0.01, 0.05), 17.0, 300)
    ph, zz = phi_at_r(rr, h), z_at_r(rr, h)
    wu, wv = _extent(rec)
    t = np.linspace(0, 2 * np.pi, 361)
    for si in range(4):
        r = BARREL_R[si]
        axy.plot(r * np.cos(t), r * np.sin(t), color=GRID, lw=1.4, zorder=1)
        axy.text(r * np.cos(ph[-1] + 0.5), r * np.sin(ph[-1] + 0.5), SURF[si], fontsize=7.5, color=INK2, ha="center")
        arz.plot([-BARREL_HALF_Z[si], BARREL_HALF_Z[si]], [r, r], color=GRID, lw=2.0, zorder=1)
        arz.text(-BARREL_HALF_Z[si] - 0.5, r, SURF[si], fontsize=7.5, color=INK2, ha="right", va="center")
    for k in range(4):
        for sign in (-1, 1):
            arz.plot([sign * DISC_Z[k]] * 2, DISC_R, color=GRID, lw=2.0, zorder=1)
        arz.text(DISC_Z[k], DISC_R[1] + 0.3, SURF[4 + k], fontsize=7.5, color=INK2, ha="center")
    # the strip of the later frames: +- the widest OT-only window about the helix (in x-y drawn 10 times wider to be visible)
    far = rr >= 1.0                                       # nearer the beam line the widened strip would wrap around it
    for sgn in (-1, 1):
        axy.plot((rr * np.cos(ph + sgn * 10 * wu / rr))[far], (rr * np.sin(ph + sgn * 10 * wu / rr))[far], color=C_STEP1, lw=0.8)
        arz.plot(zz + sgn * wv, rr, color=C_STEP1, lw=0.8)
    axy.plot(rr * np.cos(ph), rr * np.sin(ph), color=C_OT, lw=1.6, ls=":")
    arz.plot(zz, rr, color=C_OT, lw=1.6, ls=":")
    states = cluster_states(T, F_DETECTOR)
    _clusters(axy, "r-phi", T["r"] * np.cos(T["phi"]), T["r"] * np.sin(T["phi"]), T, states)
    _clusters(arz, "r-z", T["z"], T["r"], T, states)
    for ax in (axy, arz):
        _style(ax)
    axy.set_aspect("equal")
    axy.set_xlim(-18, 18), axy.set_ylim(-18, 18)
    axy.set_xlabel("x [cm]   (r-φ view)", fontsize=8.5), axy.set_ylabel("y [cm]", fontsize=8.5)
    arz.set_xlim(-60, 60), arz.set_ylim(0, 18.5)
    arz.set_xlabel("z [cm]   (r-z view)", fontsize=8.5), arz.set_ylabel("r [cm]", fontsize=8.5)
    _furniture(fig, rec, F_DETECTOR, [
        "The following frames are these same two projections, zoomed to millimetres about the OT track: the horizontal axis becomes the "
        "distance from the OT helix (r Δφ in the r-φ view, Δz or Δr in the r-z view), the vertical axis stays the radius. Every cluster of "
        f"the later frames ({len(states)}) is already drawn here; at this scale the clusters of one surface fall on top of each other.",
        f"Thin orange lines: the strip those frames show, ± {10 * wu:.1f} mm in r-φ (drawn 10 times wider here: at true scale it is thinner "
        f"than the track's line) and ± {10 * wv:.0f} mm in r-z (true scale). Surface positions: nominal."])
    return fig


def draw_frame(fig, rec, frame):
    """Draw frame number `frame` (index into STAGES) of the track on fig: r-phi view left, r-z view right. Frame 0 is
    the detector view; from frame 1 on the two projections are zoomed about the OT helix, with the same axes on
    every frame. Every cluster of cluster_table(rec) is drawn on every frame; only its state changes."""
    fig.clear()
    T = cluster_table(rec)
    if frame == F_DETECTOR:
        return draw_orientation(fig, rec, T)
    m = rec["meta"]
    h_ot, h_s1, h_fit = rec["h_ot"], rec["h_step1"], rec["h_fit"]
    axu = fig.add_axes(AX_LEFT)
    axv = fig.add_axes(AX_RIGHT, sharey=axu)
    axv.tick_params(labelleft=False)
    wu, wv = _extent(rec)                                 # the widest OT-only window: every frame of a track has the same axes
    rr = np.linspace(1.0, 17.0, 200)

    def line(h, **kw):
        axu.plot(10 * rr * wrap(phi_at_r(rr, h) - phi_at_r(rr, h_ot)), rr, **kw)
        axv.plot(10 * (z_at_r(rr, h) - z_at_r(rr, h_ot)), rr, **kw)

    for ax, lab in ((axu, "r-φ view: distance from the OT helix, u = r Δφ [mm]"),
                    (axv, "r-z view: Δz on a barrel layer, Δr on a disc [mm]")):
        _style(ax)
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.set_xlabel(lab, fontsize=8.5)
    axu.set_ylabel("radius of the cluster [cm]", fontsize=8.5)
    axu.set_xlim(-10 * wu, 10 * wu)
    axv.set_xlim(-10 * wv, 10 * wv)
    axu.set_ylim(0, 17.5)
    line(h_ot, color=C_OT, lw=1.6, ls=":")
    notes = []
    crossed1 = [si for si in range(8) if rec["cross1"][si]]
    crossed5 = [si for si in INNER if rec["cross2"][si]]

    def bars(windows, surfaces, centre, color):
        for si in surfaces:
            w_u, w_v, r = windows[si][:3]
            cu = 10 * r * wrap(phi_at_r(np.float64(r), centre) - phi_at_r(np.float64(r), h_ot))
            cv = 10 * ((z_at_r(np.float64(r), centre) - z_at_r(np.float64(r), h_ot)) if si < 4 else 0.0)
            for ax, c0, w in ((axu, cu, w_u), (axv, cv, w_v)):
                ax.fill_betweenx([r - 0.35, r + 0.35], c0 - 10 * w, c0 + 10 * w, color=color, alpha=0.13, lw=0)
                ax.plot([c0 - 10 * w, c0 - 10 * w, np.nan, c0 + 10 * w, c0 + 10 * w], [r - 0.35, r + 0.35, np.nan, r - 0.35, r + 0.35],
                        color=color, lw=1.0)

    def scores(surfaces):
        return "; ".join(f"{SURF[si]} top {rec['s1'][si]:.2f}" + (f", second {rec['s2'][si]:.2f}" if np.isfinite(rec["s2"][si]) else "")
                         for si in surfaces if np.isfinite(rec["s1"][si])) or "none"

    for si in crossed1:
        axu.text(-10 * wu * 0.98, rec["window1"][si, 2] + 0.45, SURF[si], fontsize=7.5, color=INK2, va="bottom")
    if frame >= F_WINDOWS:
        bars(rec["window1"], crossed1, h_ot, C_OT)
    if frame >= F_NARROWED:
        bars(rec["window5"], crossed5, h_s1, C_STEP1)
    if frame >= F_STEP1:
        line(h_s1, color=C_STEP1, lw=1.8, ls=(0, (4, 3)), zorder=4)
    if frame >= F_FIT:
        line(h_fit, color=C_FIT, lw=2.6, zorder=3)
    if frame >= F_MVA and rec["h_true"] is not None:
        line(rec["h_true"], color=C_TRUTH, lw=1.4, ls="--")
    # the clusters: all of them, at the same place on every frame (one farther than the view is drawn at its edge)
    states = cluster_states(T, frame)
    xu, xv = np.clip(10 * T["u"], -9.8 * wu, 9.8 * wu), np.clip(10 * T["v"], -9.8 * wv, 9.8 * wv)
    _clusters(axu, "r-phi", xu, T["r"], T, states)
    _clusters(axv, "r-z", xv, T["r"], T, states)
    # the disc pair ranker's choices: every ID3-ID4 pair as a segment, coloured by its score on the ranking frame, the best thick
    if frame >= F_OUTER and rec["pair_type"] == 1 and len(rec["pair_scores"]):
        at = {(int(s), int(c)): j for j, (s, c) in enumerate(zip(T["surface"], T["cidx"]))}
        sc = rec["pair_scores"].astype(float)
        for j in np.argsort(sc):                                                # the best pair is drawn last, on top
            ia, ib = at.get((6, int(rec["pair_a"][j]))), at.get((7, int(rec["pair_b"][j])))
            if ia is not None and ib is not None:
                top = sc[j] == sc.max()
                for ax, x in ((axu, xu), (axv, xv)):
                    ax.plot([x[ia], x[ib]], [T["r"][ia], T["r"][ib]], color=CMAP(NORM(sc[j])) if top or frame == F_OUTER else FADED,
                            lw=2.8 if top else 1.0, zorder=3.6 if top else 2.4)
    # the score labels: the same place on every frame from the ranking frame on
    for g in score_labels(rec, T):
        if frame < g["frame"]:
            continue
        for ax, q, half in ((axu, "u", 10 * wu), (axv, "v", 10 * wv)):
            x = np.clip(g[q], -0.98 * half, 0.98 * half)
            order = np.argsort(x, kind="stable")
            for xl, j in zip(_slots(x[order], half, 0.17 * half), order):
                ax.annotate(g["text"][j], xy=(x[j], g["r"][j]), xytext=(xl, g["y"]), fontsize=6.5, color=INK, ha="center", va="bottom",
                            zorder=7, gid=f"score label:{q}", arrowprops=dict(arrowstyle="-", lw=0.6, color=INK2, shrinkA=0, shrinkB=3),
                            bbox=dict(fc="white", ec="none", pad=0.8, alpha=0.85))
    # the frame's own explanation
    if frame == F_OT:
        notes.append(f"the {len(states)} clusters of this walk-through, before any selection: the same clusters are drawn on every frame, and only "
                     "their marker changes as the chain selects among them")
    if frame == F_WINDOWS:
        notes.append("clusters in the OT-only window: " + ", ".join(f"{SURF[si]} {int(rec['nwin1'][si])}" for si in crossed1)
                     + "   (drawn: the nearest the chain stores, after the read width on the outer surfaces)")
        notes.append("half-widths u × v [mm]: " + ", ".join(f"{SURF[si]} {10 * rec['window1'][si, 0]:.2f} × {10 * rec['window1'][si, 1]:.1f}"
                                                            for si in crossed1))
    if frame == F_OUTER:
        pair = [SURF[si] for si in (6, 7) if rec["outer_top_cidx"][si] >= 0]
        notes.append("outer scores: " + scores((2, 3)) + (
            f"; disc pair ranker: best pair score {rec['pair_score']:.2f} (kept at {m['pair threshold']:g} or more), members kept on "
            f"{' and '.join(pair) or 'neither disc'}" if rec["pair_type"] == 1 else ""))
        notes.append(f"a top choice is kept at {m['score threshold']:g} or more; IL3 ranks its nearest 5 clusters, IL4 its nearest 3; ID3 and "
                     "ID4 are chosen as a pair (a disc cluster is coloured by the best score of a pair it belongs to)")
        if rec["pair_type"] == 1 and len(rec["pair_scores"]):
            both = (rec["pair_a"] >= 0) & (rec["pair_b"] >= 0)
            notes.append(f"disc pair ranker: {int(both.sum())} ID3–ID4 pairs and {int((~both).sum())} choices with one disc left empty "
                         "are ranked together; each segment joins the two clusters of one pair")
    if frame == F_STEP1:
        d = rec["projection"] - rec["ot"]
        notes.append(f"step-1 fit of {int(rec['step1_nouter'])} outer cluster(s): χ² {rec['step1_chi2']:.1f}; outer check "
                     + (f"FIRED: {SURF[int(rec['check_surface'])]} dropped for the projection" if rec["check_fired"] else "did not fire")
                     + f"; outer clusters in the projection: {int(rec['projection_nouter'])}")
        notes.append(f"projection − OT track: d0 {1e4 * d[0]:+.0f} µm, z0 {1e4 * d[1]:+.0f} µm, φ0 {1e3 * d[3]:+.2f} mrad")
    if frame == F_NARROWED:
        notes.append("clusters in the narrowed window: " + (", ".join(f"{SURF[si]} {int(rec['nwin2'][si])}" for si in crossed5) or "none")
                     + "   (the chain keeps the nearest 8 / 4 / 8 / 4 on IL1 / IL2 / ID1 / ID2; the others fade)")
        notes.append("OT-only window → narrowed window, u half-width [mm]: " + (", ".join(
            f"{SURF[si]} {10 * rec['window1'][si, 0]:.2f} → {10 * rec['window5'][si, 0]:.2f}" for si in crossed5 if rec["cross1"][si]) or "none"))
    if frame == F_INNER:
        notes.append("inner scores: " + scores(INNER))
        notes.append(f"the top choice ({m['score threshold']:g} or more) and the second go to the final fit")
    if frame == F_FIT:
        kept = [SURF[s] for s in range(8) if rec["in_fit"][s]]
        left = [SURF[s] for s in rec["kept_surface"] if not rec["in_fit"][s]]
        notes.append(f"final fit on {', '.join(kept) or 'no cluster'}: χ² {rec['chi2']:.1f}, kept combination {int(rec['kept_comb'])} of 27 "
                     f"(0 = every top choice), surfaces left empty by the price rule ({m['price']:g} per surface): {int(rec['nskip'])}"
                     + (f"; top choice outside the four-surface fit: {', '.join(left)}" if left else ""))
        notes.append(f"fit: d0 {1e4 * h_fit['d0']:+.0f} ± {1e4 * np.sqrt(rec['var_tab'][0]):.0f} µm, z0 {h_fit['z0']:+.3f} ± "
                     f"{np.sqrt(rec['var_tab'][1]):.3f} cm   (OT: d0 {1e4 * h_ot['d0']:+.0f} µm, z0 {h_ot['z0']:+.3f} cm)")
    if frame == F_MVA:
        if rec["h_true"] is not None:
            notes.append(f"true d0 {1e4 * rec['h_true']['d0']:+.0f} µm, z0 {rec['h_true']['z0']:+.3f} cm; particle produced at r = "
                         f"{rec['truth'][9]:.2f} cm")
        notes.append("track MVAs (_BRGBL): the point's stored evaluation of this track, in the box at the right"
                     + (f"; fitted d0 {1e4 * h_fit['d0']:+.0f} µm" if rec["mva_found"] else ": this track is not in the stored evaluation"))
    several = [f"{SURF[si]} {int(n)}" for si, n in enumerate(np.bincount(T["surface"][T["own"]], minlength=8)) if n > 1]
    if several:
        notes.append("the particle is the main contributor of several clusters on " + ", ".join(several)
                     + " (one star each: a cluster broken in pieces, or secondaries on the same module)")
    edge = int(((np.abs(10 * T["u"]) > 9.8 * wu) | (np.abs(10 * T["v"]) > 9.8 * wv)).sum())
    if edge:
        notes.append(f"{edge} cluster(s) farther from the OT helix than the view are drawn at its edge")
    _furniture(fig, rec, frame, notes)
    return fig


def walkthrough(rec, hold=HOLD_SECONDS):
    """(figure, animation) of every stage of the track; each frame is held `hold` seconds."""
    fig = plt.figure(figsize=FIGSIZE)
    anim = animation.FuncAnimation(fig, lambda k: draw_frame(fig, rec, k), frames=len(STAGES), interval=1000 * hold, repeat=True)
    return fig, anim


def save(rec, outdir, hold=HOLD_SECONDS):
    """Write <name>.gif (each frame held `hold` seconds) and one PNG per frame; return their paths."""
    os.makedirs(outdir, exist_ok=True)
    name = rec["meta"]["name"]
    fig, anim = walkthrough(rec, hold)
    gif = os.path.join(outdir, f"{name}.gif")
    anim.save(gif, writer=animation.PillowWriter(fps=1.0 / hold), dpi=90)
    pngs = []
    for k in range(len(STAGES)):
        draw_frame(fig, rec, k)
        pngs.append(os.path.join(outdir, f"{name}_frame{k}.png"))
        fig.savefig(pngs[-1], dpi=110, facecolor="white")
    plt.close(fig)
    return gif, pngs


# ------------------------------------------------------------------------------------------------ the example tracks
EXAMPLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "walkthrough_examples.json")
TRACKS = "/Volumes/WDMac/smartpixels_scratch/omnibus_companion/chain_rerun/npz"


def track_file(name, folder=TRACKS):
    return os.path.join(folder, f"track__{name}.npz")


def render_examples(outdir, folder=TRACKS, examples=EXAMPLES, hold=HOLD_SECONDS):
    """Write every example's GIF and frames into outdir, from the npz files of extract_chain_tracks.py in `folder`."""
    done = {}
    for ex in json.load(open(examples))["tracks"]:
        rec = load_track(track_file(ex["name"], folder))
        gif, pngs = save(rec, outdir, hold)
        done[ex["name"]] = {"gif": gif, "frames": pngs, "track": describe(rec), "exactness": rec["meta"]["exactness"]}
        print(f"  {ex['name']}: {gif}")
    return done


if __name__ == "__main__":
    import sys
    json.dump(render_examples(sys.argv[1]), open(os.path.join(sys.argv[1], "walkthroughs.json"), "w"), indent=1, default=float)
