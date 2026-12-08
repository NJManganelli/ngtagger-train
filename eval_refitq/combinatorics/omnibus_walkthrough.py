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

Truth (the particle's own clusters, its helix) is drawn for the reader only and enters nothing.
"""
from __future__ import annotations

import json
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import animation

SURF = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")
INNER, OUTER = (0, 1, 4, 5), (2, 3, 6, 7)
OUTER_SCORED = {2: 5, 3: 3}                       # nearest clusters the single scorers rank on IL3 and IL4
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


def candidates(rec, stage, si):
    """The chain's window clusters of surface index si, nearest first: stage 1 (OT-only window; differences against the
    OT helix) or 5 (narrowed window; 'u', 'v' against the step-1 projection, 'u_ot', 'v_ot' against the OT helix)."""
    p = f"s{stage}_"
    k = np.flatnonzero(rec[p + "sidx"] == si)
    c = {"cidx": rec[p + "cidx"][k], "u": rec[p + "feat"][k, 0], "v": rec[p + "feat"][k, 1], "dct": rec[p + "feat"][k, 2],
         "dph": rec[p + "feat"][k, 3], "r": rec[p + "rz"][k, 0], "own": rec[p + "own"][k], "score": rec[p + "score"][k].astype(float)}
    if stage == 5:
        c["u_ot"], c["v_ot"] = rec["s5_fot"][k, 0], rec["s5_fot"][k, 1]
    elif si in OUTER_SCORED:
        c["score"][OUTER_SCORED[si]:] = np.nan                       # beyond the nearest kept: not ranked
    elif si in (6, 7):                                               # a disc member: the best score of a pair it is in
        mem, best = rec["pair_a" if si == 6 else "pair_b"], np.full(len(k), np.nan)
        for j, ci in enumerate(c["cidx"]):
            if (mem == ci).any():
                best[j] = rec["pair_scores"][mem == ci].max()
        c["score"] = best
    else:
        c["score"][:] = np.nan                                       # inner surfaces are ranked in stage 6, not here
    return c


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


def _extent(rec):
    w = rec["window1"][rec["cross1"]]
    return (max(w[:, 0].max(), 0.01) if len(w) else 0.1) * 1.25, (max(w[:, 1].max(), 0.05) if len(w) else 0.5) * 1.25


def draw_orientation(fig, rec):
    """Frame 0: the literal x-y and r-z views in cm, with the surfaces, the OT track and the strip the later
    frames zoom into."""
    h = rec["h_ot"]
    fig.clear()
    axy, arz = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.84, bottom=0.21, wspace=0.18)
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
    axy.plot(rr * np.cos(ph), rr * np.sin(ph), color=C_OT, lw=2.0, ls=":", label="OT track, extrapolated inward")
    arz.plot(zz, rr, color=C_OT, lw=2.0, ls=":")
    fit = rec["in_fit"][rec["kept_surface"]]
    if fit.any():
        r, p, z = rec["kept_r"][fit], rec["kept_phi"][fit], rec["kept_z"][fit]
        axy.scatter(r * np.cos(p), r * np.sin(p), s=60, facecolors="none", edgecolors=C_KEPT, lw=1.6, zorder=5,
                    label="clusters in the final fit")
        arz.scatter(z, r, s=60, facecolors="none", edgecolors=C_KEPT, lw=1.6, zorder=5)
    for ax in (axy, arz):
        ax.set_facecolor(SURFACE)
        ax.tick_params(labelsize=8, colors=INK2)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axy.set_aspect("equal")
    axy.set_xlim(-18, 18), axy.set_ylim(-18, 18)
    axy.set_xlabel("x [cm]   (r-φ view)", fontsize=8.5), axy.set_ylabel("y [cm]", fontsize=8.5)
    arz.set_xlim(-60, 60), arz.set_ylim(0, 18.5)
    arz.set_xlabel("z [cm]   (r-z view)", fontsize=8.5), arz.set_ylabel("r [cm]", fontsize=8.5)
    axy.legend(fontsize=7.5, loc="lower center", bbox_to_anchor=(1.1, -0.22), ncol=2, frameon=False)
    fig.suptitle(f"{STAGES[0]}   (1 of {len(STAGES)})", fontsize=13, fontweight="bold", x=0.07, ha="left", y=0.975)
    fig.text(0.07, 0.915, describe(rec), fontsize=7.8, color=INK2)
    fig.text(0.07, 0.885, source(rec), fontsize=7.8, color=INK2)
    fig.text(0.07, 0.012, "The following frames are these same two projections, zoomed to millimetres about the OT track: the horizontal axis\n"
             "becomes the distance from the OT helix (r Δφ in the r-φ view, Δz or Δr in the r-z view), the vertical axis stays the radius.\n"
             f"Orange lines: the strip those frames show, ± {10 * wu:.1f} mm in r-φ (drawn 10 times wider here: at true scale it is "
             f"thinner than the track's line) and ± {10 * wv:.0f} mm in r-z (true scale). Surface positions: nominal.", fontsize=8, color=INK, va="bottom")
    return fig


def draw_frame(fig, rec, stage):
    """Draw frame number `stage` (index into STAGES) of the track on fig: r-phi view left, r-z view right. Frame 0 is
    the detector view; from frame 1 on the two projections are zoomed about the OT helix."""
    if stage == 0:
        return draw_orientation(fig, rec)
    stage -= 1
    m = rec["meta"]
    h_ot, h_s1, h_fit = rec["h_ot"], rec["h_step1"], rec["h_fit"]
    c1 = {si: candidates(rec, 1, si) for si in range(8) if rec["cross1"][si]}
    c5 = {si: candidates(rec, 5, si) for si in INNER if rec["cross2"][si]}
    fig.clear()
    axu, axv = fig.subplots(1, 2, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.88, top=0.84, bottom=0.25, wspace=0.06)
    cax = fig.add_axes([0.90, 0.25, 0.015, 0.59])
    norm = plt.Normalize(0, 1)
    cmap = plt.get_cmap("viridis")
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax).set_label("ranker score (own cluster = 1)", fontsize=8)
    wu, wv = _extent(rec)                                 # the widest OT-only window: every frame of a track has the same axes
    rr = np.linspace(1.0, 17.0, 200)

    def line(h, **kw):
        axu.plot(10 * rr * wrap(phi_at_r(rr, h) - phi_at_r(rr, h_ot)), rr, **kw)
        axv.plot(10 * (z_at_r(rr, h) - z_at_r(rr, h_ot)), rr, **{**kw, "label": None})

    for ax, lab in ((axu, "r-φ view: distance from the OT helix, u = r Δφ [mm]"),
                    (axv, "r-z view: Δz on a barrel layer, Δr on a disc [mm]")):
        ax.set_facecolor(SURFACE)
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.set_xlabel(lab, fontsize=8.5)
        ax.tick_params(labelsize=8, colors=INK2)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axu.set_ylabel("radius of the cluster [cm]", fontsize=8.5)
    axu.set_xlim(-10 * wu, 10 * wu)
    axv.set_xlim(-10 * wv, 10 * wv)
    axu.set_ylim(0, 17.5)
    line(h_ot, color=C_OT, lw=1.6, ls=":", label="OT track (naive projection)")
    notes, several = [], set()

    def bars(windows, surfaces, centre, color):
        for si in surfaces:
            w_u, w_v, r = windows[si][:3]
            cu = 10 * r * wrap(phi_at_r(np.float64(r), centre) - phi_at_r(np.float64(r), h_ot))
            cv = 10 * ((z_at_r(np.float64(r), centre) - z_at_r(np.float64(r), h_ot)) if si < 4 else 0.0)
            for ax, c0, w in ((axu, cu, w_u), (axv, cv, w_v)):
                ax.fill_betweenx([r - 0.35, r + 0.35], c0 - 10 * w, c0 + 10 * w, color=color, alpha=0.13, lw=0)
                ax.plot([c0 - 10 * w, c0 - 10 * w, np.nan, c0 + 10 * w, c0 + 10 * w], [r - 0.35, r + 0.35, np.nan, r - 0.35, r + 0.35],
                        color=color, lw=1.0)
            axu.text(-10 * wu * 0.98, r + 0.45, SURF[si], fontsize=7.5, color=INK2, va="bottom")

    def points(cands, scored, use_ot=False):
        for si, c in cands.items():
            u = c["u_ot"] if use_ot else c["u"]
            v = c["v_ot"] if use_ot else c["v"]
            k = np.isfinite(c["score"]) if scored else np.zeros(len(u), bool)
            for ax, x in ((axu, u), (axv, v)):
                ax.scatter(10 * x, c["r"], s=22, facecolors="none", edgecolors=INK2, lw=0.7, zorder=3)
                if k.any():
                    ax.scatter(10 * x[k], c["r"][k], s=46, c=c["score"][k], cmap=cmap, norm=norm, edgecolors=INK, lw=0.5, zorder=4)

    def marks(surfaces):
        """The kept clusters (ring: in the final fit; dashed ring: a top choice left out of the four-surface fit) and
        the particle's own clusters (star), in OT-helix coordinates."""
        for si in surfaces:
            o = rec["own_surface"] == si
            if o.sum() > 1:
                several.add(f"{SURF[si]} {int(o.sum())}")
            for ax, x in ((axu, rec["own_u"][o]), (axv, rec["own_v"][o])):
                ax.scatter(10 * x, rec["own_r"][o], marker="*", s=150, facecolors="none", edgecolors=C_TRUTH, lw=1.3, zorder=5)
            k = rec["kept_surface"] == si
            for ax, x in ((axu, rec["kept_u"][k]), (axv, rec["kept_v"][k])):
                ax.scatter(10 * x, rec["kept_r"][k], marker="o", s=190, facecolors="none", edgecolors=C_KEPT, lw=1.8, zorder=6,
                           linestyle="-" if rec["in_fit"][si] else "--")

    def scores(surfaces):
        return "; ".join(f"{SURF[si]} top {rec['s1'][si]:.2f}" + (f", second {rec['s2'][si]:.2f}" if np.isfinite(rec["s2"][si]) else "")
                         for si in surfaces if np.isfinite(rec["s1"][si])) or "none"

    if stage >= 1:
        bars(rec["window1"], [si for si in c1 if stage < 4 or si in OUTER], h_ot, C_OT)
    if stage == 1:
        points(c1, False)
        notes.append("clusters in the OT-only window: " + ", ".join(f"{SURF[si]} {int(rec['nwin1'][si])}" for si in c1)
                     + "   (drawn: the nearest the chain stores, after the read width on the outer surfaces)")
        notes.append("half-widths u × v [mm]: " + ", ".join(f"{SURF[si]} {10 * rec['window1'][si, 0]:.2f} × {10 * rec['window1'][si, 1]:.1f}"
                                                            for si in c1))
    if stage >= 2:
        points({si: c for si, c in c1.items() if si in OUTER}, True)
        marks(OUTER)
    if stage == 2:
        pair = [SURF[si] for si in (6, 7) if rec["outer_top_cidx"][si] >= 0]
        notes.append("outer scores: " + scores((2, 3)) + (
            f"; disc pair ranker: best pair score {rec['pair_score']:.2f} (kept at {m['pair threshold']:g} or more), members kept on "
            f"{' and '.join(pair) or 'neither disc'}" if rec["pair_type"] == 1 else ""))
        notes.append(f"a top choice is kept at {m['score threshold']:g} or more; IL3 ranks its nearest 5 clusters, IL4 its nearest 3; ID3 and "
                     "ID4 are chosen as a pair (a disc cluster is coloured by the best score of a pair it belongs to)")
        if rec["pair_type"] == 1 and len(rec.get("pair_scores", ())) and 6 in c1 and 7 in c1:
            # the disc pair ranker's own picture: every ranked ID3-ID4 pair as a segment coloured by its score, the best one thick
            a, b, sc = c1[6], c1[7], rec["pair_scores"].astype(float)
            both = (rec["pair_a"] >= 0) & (rec["pair_b"] >= 0)
            for j in np.argsort(sc):                                        # the best pair is drawn last, on top
                ia, ib = np.flatnonzero(a["cidx"] == rec["pair_a"][j]), np.flatnonzero(b["cidx"] == rec["pair_b"][j])
                if both[j] and len(ia) and len(ib):
                    top = sc[j] == sc.max()
                    for ax, q in ((axu, "u"), (axv, "v")):
                        ax.plot([10 * a[q][ia[0]], 10 * b[q][ib[0]]], [a["r"][ia[0]], b["r"][ib[0]]], color=cmap(norm(sc[j])),
                                lw=2.8 if top else 1.0, alpha=1.0 if top else 0.75, zorder=3.6 if top else 3.4,
                                label="a ranked ID3–ID4 pair (colour: its score; thick: the best)" if top and ax is axu else None)
            ranked = np.sort(sc)[::-1]
            notes.append(f"disc pair ranker: {int(both.sum())} ID3–ID4 pairs and {int((~both).sum())} choices with one disc left empty "
                         f"are ranked together; best {ranked[0]:.2f}" + (f", second {ranked[1]:.2f}, third {ranked[2]:.2f}" if len(ranked) > 2 else "")
                         + "; each segment joins the two clusters of one pair")
    if stage >= 3:
        line(h_s1, color=C_STEP1, lw=1.8, ls=(0, (4, 3)), zorder=4, label="step-1 fit (informed projection)")
    if stage == 3:
        d = rec["projection"] - rec["ot"]
        notes.append(f"step-1 fit of {int(rec['step1_nouter'])} outer cluster(s): χ² {rec['step1_chi2']:.1f}; outer check "
                     + (f"FIRED: {SURF[int(rec['check_surface'])]} dropped for the projection" if rec["check_fired"] else "did not fire")
                     + f"; outer clusters in the projection: {int(rec['projection_nouter'])}")
        notes.append(f"projection − OT track: d0 {1e4 * d[0]:+.0f} µm, z0 {1e4 * d[1]:+.0f} µm, φ0 {1e3 * d[3]:+.2f} mrad")
    if stage >= 4:
        bars(rec["window5"], list(c5), h_s1, C_STEP1)
        points(c5, stage >= 5, use_ot=True)
    if stage == 4:
        notes.append("clusters in the narrowed window: " + (", ".join(f"{SURF[si]} {int(rec['nwin2'][si])}" for si in c5) or "none")
                     + "   (drawn: the nearest 8 / 4 / 8 / 4 the chain keeps on IL1 / IL2 / ID1 / ID2)")
        notes.append("OT-only window → narrowed window, u half-width [mm]: " + (", ".join(
            f"{SURF[si]} {10 * rec['window1'][si, 0]:.2f} → {10 * rec['window5'][si, 0]:.2f}" for si in c5 if rec["cross1"][si]) or "none"))
    if stage >= 5:
        marks(INNER)
    if stage == 5:
        notes.append("inner scores: " + scores(INNER))
        notes.append(f"the top choice ({m['score threshold']:g} or more) and the second go to the final fit")
    if stage >= 6:
        line(h_fit, color=C_FIT, lw=2.6, zorder=3, label="BR-GBL final fit")
    if stage == 6:
        kept = [SURF[s] for s in range(8) if rec["in_fit"][s]]
        left = [SURF[s] for s in rec["kept_surface"] if not rec["in_fit"][s]]
        notes.append(f"final fit on {', '.join(kept) or 'no cluster'}: χ² {rec['chi2']:.1f}, kept combination {int(rec['kept_comb'])} of 27 "
                     f"(0 = every top choice), surfaces left empty by the price rule ({m['price']:g} per surface): {int(rec['nskip'])}"
                     + (f"; top choice outside the four-surface fit (dashed ring): {', '.join(left)}" if left else ""))
        notes.append(f"fit: d0 {1e4 * h_fit['d0']:+.0f} ± {1e4 * np.sqrt(rec['var_tab'][0]):.0f} µm, z0 {h_fit['z0']:+.3f} ± "
                     f"{np.sqrt(rec['var_tab'][1]):.3f} cm   (OT: d0 {1e4 * h_ot['d0']:+.0f} µm, z0 {h_ot['z0']:+.3f} cm)")
    if stage == 7:
        if rec["h_true"] is not None:
            line(rec["h_true"], color=C_TRUTH, lw=1.4, ls="--", label="true particle (for the reader only)")
            notes.append(f"true d0 {1e4 * rec['h_true']['d0']:+.0f} µm, z0 {rec['h_true']['z0']:+.3f} cm; particle produced at r = "
                         f"{rec['truth'][9]:.2f} cm")
        if rec["mva_found"]:
            notes.append(f"track MVAs (_BRGBL, the point's stored evaluation): clean score {rec['mva_board']:+.2f} (higher = cleaner); "
                         f"start radius beyond 1 mm: network {rec['mva_start_net']:.3f}, forest {rec['mva_start_tree']:.3f}; corrected d0 "
                         f"{1e4 * rec['mva_corr'][0]:+.0f} µm (fit {1e4 * h_fit['d0']:+.0f} µm)")
        else:
            notes.append("track MVAs: this track is not in the point's stored evaluation")
    handles = [plt.Line2D([], [], marker="o", ls="", mfc="none", mec=INK2, ms=5, label="cluster in a window, not ranked at this stage"),
               plt.Line2D([], [], marker="o", ls="", mfc="none", mec=C_KEPT, mew=1.8, ms=10, label="cluster the chain keeps"),
               plt.Line2D([], [], marker="*", ls="", mfc="none", mec=C_TRUTH, mew=1.3, ms=11, label="the particle's own cluster")]
    if several:
        notes.append("the particle is the main contributor of several clusters on " + ", ".join(sorted(several))
                     + " (one star each: a cluster broken in pieces, or secondaries on the same module)")
    lines, labels = axu.get_legend_handles_labels()
    fig.legend(lines + handles, labels + [h.get_label() for h in handles], loc="lower center", ncol=3, fontsize=7.5,
               frameon=False, bbox_to_anchor=(0.47, 0.09))
    fig.suptitle(f"{STAGES[stage + 1]}   ({stage + 2} of {len(STAGES)})", fontsize=13, fontweight="bold", x=0.07, ha="left",
                 y=0.975)
    fig.text(0.07, 0.915, describe(rec), fontsize=7.8, color=INK2)
    fig.text(0.07, 0.885, source(rec), fontsize=7.8, color=INK2)
    fig.text(0.07, 0.012, "\n".join(notes), fontsize=8, color=INK, va="bottom")
    return fig


def walkthrough(rec, hold=HOLD_SECONDS):
    """(figure, animation) of every stage of the track; each frame is held `hold` seconds."""
    fig = plt.figure(figsize=(12.5, 7.2))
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
