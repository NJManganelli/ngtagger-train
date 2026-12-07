"""Step-through of example tracks through the stages of BR-GBL, as frames and as an animation.

One track, one frame per stage, two views side by side: r-phi and r-z. Both views are drawn ABOUT THE OT HELIX:
the horizontal axis is a cluster's distance from the OT track's helix at the cluster's own radius (u = r dphi in the
r-phi view; v = dz on a barrel layer, dr on a disc, in the r-z view), the vertical axis the radius. The OT track is
then the vertical line at 0, a window is a horizontal bar, and a refitted helix is a curve that leaves the line.
In true x-y or r-z coordinates a 0.5 mm window at 3 cm could not be seen next to a 15 cm lever arm.

WHERE EACH NUMBER COMES FROM (every frame says which):
  stored in the nano           the OT track, the clusters, per surface the window count, the top and second ranker
                               score, the kept cluster and its differences, the step-1 correction and chi2, the
                               fitted parameters, the chi2 word, the kept combination, every track-MVA output
                               (tables L1TSmartPixelsBRGBL[Ext]{Track,Surface}<set>)
  recomputed (Python emulation) the window half-widths (the payload's window tables), which clusters lie in a
                               window, each candidate's differences and its ranker score (the payload's forests
                               evaluated on inputs formed as ALGORITHM.md stages 2 and 6 describe)
The emulation APPROXIMATES CMSSW: it forms its inputs from the nano's full-float cluster table, where the board's
chain uses the set's quantized cluster values, and it reads every cluster where the board reads a capped number.
closure() measures, per track, how well it reproduces what the nano stores; check it before trusting a frame.

Truth (the particle's own clusters, its helix) is drawn for the reader only and enters nothing.
"""
from __future__ import annotations

import glob
import json
import os

import awkward as ak
import matplotlib.pyplot as plt
import numpy as np
import uproot
from matplotlib import animation

import omnibus_support as OSU

SURF = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")
CODE = (1, 2, 3, 4, 11, 12, 13, 14)
INNER, OUTER = (0, 1, 4, 5), (2, 3, 6, 7)
OUTER_NEAREST = {2: 5, 3: 3, 6: 4, 7: 4}
INNER_SLOTS = {0: 8, 1: 4, 4: 8, 5: 4}
HOLD_SECONDS = 4.0
MISSING = -1e9
PAR = ("d0", "z0", "rInv", "phi0", "tanL")
INK, INK2, SURFACE, GRID = "#0b0b0b", "#52514e", "#fcfcfb", "#e4e3df"
C_OT, C_STEP1, C_FIT, C_TRUTH = "#52514e", "#eb6834", "#2a78d6", "#1baf7a"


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


def r_at_z(z, h):
    """Radius where the helix reaches global z; NaN when it heads the other way or curls up first."""
    with np.errstate(invalid="ignore", divide="ignore"):
        s = (z - h["z0"]) / (h["tanL"] if abs(h["tanL"]) >= 1e-6 else np.nan)
        s = np.where(s > 0, s, np.nan)
        rinv = h["rInv"]
        L = s if abs(rinv) < 1e-9 else 2 * np.sin(np.clip(rinv * s / 2, -np.pi / 2, np.pi / 2)) / rinv
        r2 = L * L * (1 + rinv * h["d0"]) + h["d0"] ** 2
        return np.where((np.abs(rinv * s) < np.pi) & (r2 >= 0), np.sqrt(np.abs(r2)), np.nan)


def differences(si, r, phi, z, cot, dirphi, h):
    """(u, v, dct, dph) of clusters on surface index si against helix h."""
    u = r * wrap(phi - phi_at_r(r, h))
    v = z - z_at_r(r, h) if si < 4 else r - r_at_z(z, h)
    dct = np.clip(cot - h["tanL"], -50.0, 50.0)
    dph = wrap(dirphi - (h["phi0"] - h["rInv"] * s_at_r(r, h)))
    reach = np.isfinite(s_at_r(r, h))
    return [np.where(reach, a, np.nan) for a in (u, v, dct, dph)]


# ------------------------------------------------------------------------------------------------ the payload
class Payload:
    """The window tables, forests and constants of one BR-GBL payload folder (the JSON files CMSSW reads)."""

    def __init__(self, folder):
        one = lambda pat: json.load(open(_only(os.path.join(folder, pat))))       # noqa: E731
        self.folder = folder
        self.const = one("common_constants.json")
        self.outer99, self.inner98 = one("common_windows_outer99.json"), one("common_windows_inner98.json")
        self.narrowed = one("*_windows_narrowed.json")
        self.forest = {s: one(f"*_rank_{SURF[s]}.json") for s in (0, 1, 2, 3, 4, 5)}
        cr = self.const["crossing"]
        self.r_ref = [cr["barrel_reference_radius"][n] for n in SURF[:4]]
        self.half_z = [cr["barrel_module_half_z"][n] for n in SURF[:4]]
        self.disc_z = [cr["disc_z"][n] for n in SURF[4:]]
        self.disc_r = cr["disc_r_range"]

    def ot_window(self, si, pt, abs_eta):
        """(W_u, W_v, sigma_u, sigma_v) of the OT-only window: 99 % on the outer surfaces, 98 % on the inner ones."""
        tab, target = (self.outer99, "0.99") if si in OUTER else (self.inner98, "0.98")
        cell = tab["surfaces"][SURF[si]][min(int(abs_eta / tab["eta_cell"]), tab["n_cell"] - 1)]
        f = cell["f"][target][0 if pt < 5 else 1 if pt < 10 else 2]
        shape = [float(np.hypot(*(cell["shape"][target][d] / np.array([1.0, pt])))) for d in ("u", "v")]
        sig = [float(np.hypot(cell[d][0], cell[d][1] / pt)) for d in ("u", "v")]
        return f[0] * shape[0], f[1] * shape[1], sig[0], sig[1]

    def narrowed_window(self, si, n_outer, pt, abs_eta):
        """(W_u, W_v) around the step-1 projection, for n_outer = 1 or 2 outer clusters in it."""
        e = self.narrowed["pt_classes"]
        w = self.narrowed["surfaces"][SURF[si]][n_outer][min(int(abs_eta / self.narrowed["eta_bin"]), 12)][
            0 if pt < e[0] else 1 if pt < e[1] else 2]
        return w[0], w[1]

    def crossing(self, si, h):
        """(crossed, reference radius) of surface index si for helix h, from the nominal geometry."""
        if si < 4:
            z = z_at_r(np.float64(self.r_ref[si]), h)
            return bool(np.isfinite(z) and abs(z) < self.half_z[si]), self.r_ref[si]
        r = float(r_at_z(np.sign(h["tanL"]) * self.disc_z[si - 4], h))
        return bool(np.isfinite(r) and self.disc_r[0] <= r <= self.disc_r[1]), r

    def score(self, si, X):
        """Logistic output of surface si's forest on input rows X."""
        F = self.forest[si]
        out = np.full(len(X), float(F["init_predict"][0]))
        for t in F["trees"]:
            t = t[0] if isinstance(t, list) else t
            node = np.zeros(len(X), np.int64)
            feat, left, right = np.array(t["feature"]), np.array(t["children_left"]), np.array(t["children_right"])
            thr, val = np.array(t["threshold"]), np.array(t["value"])
            for _ in range(F["max_depth"]):
                leaf = left[node] < 0
                go_left = X[np.arange(len(X)), np.maximum(feat[node], 0)] < thr[node]
                node = np.where(leaf, node, np.where(go_left, left[node], right[node]))
            out += val[node]
        return 1 / (1 + np.exp(-out))


def _only(pattern):
    hits = sorted(glob.glob(pattern))
    if len(hits) != 1:
        raise SystemExit(f"expected one match of {pattern}, found {len(hits)}")
    return hits[0]


# ------------------------------------------------------------------------------------------------ one event of a nano
def tables(set_name, extended):
    base = "L1TSmartPixelsBRGBL" + ("Ext" if extended else "")
    return base + "Track" + set_name, base + "Surface" + set_name, "L1TExtTrack" if extended else "L1TTrack"


def load_event(nano, entry, set_name="Trunc4744", extended=False):
    """Everything one event's walk-throughs need, as numpy arrays keyed by table."""
    if OSU.is_sealed(nano):
        raise SystemExit(f"{os.path.basename(nano)} is a sealed file")
    T, S, OT = tables(set_name, extended)
    with uproot.open(f"{nano}:Events") as t:
        a = t.arrays(filter_name=[f"{T}_*", f"{S}_*", f"{OT}_*", "L1TSmartPixelsCluster_*", "L1TTP_*", "run",
                                  "luminosityBlock", "event"], entry_start=entry, entry_stop=entry + 1)

    def tab(name):
        return {k[len(name) + 1:]: ak.to_numpy(a[k][0]) for k in a.fields if k.startswith(name + "_")}
    return {"trk": tab(T), "surf": tab(S), "ot": tab(OT), "cl": tab("L1TSmartPixelsCluster"), "tp": tab("L1TTP"),
            "id": {"nano": os.path.basename(nano), "entry": int(entry), "run": int(a["run"][0]),
                   "lumi": int(a["luminosityBlock"][0]), "event": int(a["event"][0]), "set": set_name,
                   "collection": "extended" if extended else "prompt", "ot_table": OT, "track_table": T}}


def helix_of(tab, i, corrected=False):
    k = "corrected_" if corrected else ""
    return {"d0": float(tab[k + "d0"][i]), "z0": float(tab[k + "z0"][i]), "rInv": float(tab[k + "rInv"][i]),
            "phi0": float(tab[k + "phi0" if corrected else "phi"][i]), "tanL": float(tab[k + "tanL"][i])}


def ot_inputs(ot, j):
    """The 22 OT inputs of both ranking rounds, in the payload's order."""
    bits = [(int(ot["hitPattern"][j]) >> b) & 1 for b in range(7)]
    return np.array([ot["rInv"][j], ot["phi"][j], ot["tanL"][j], ot["z0"][j], ot["d0"][j], ot["cov_rInv_rInv"][j],
                     ot["cov_phi_phi"][j], ot["cov_tanL_tanL"][j], ot["cov_z0_z0"][j], ot["cov_d0_d0"][j],
                     ot["chi2XYRed"][j], ot["chi2ZRed"][j], ot["chi2BendRed"][j], ot["nStubs"][j], ot["trkMVA1"][j]]
                    + bits, np.float64)


def _candidates(ev, pay, si, ref, window, nearest, norm):
    """Clusters of surface si inside `window` (W_u, W_v) around helix `ref`, nearest first; the first `nearest` are slots."""
    cl = ev["cl"]
    idx = np.flatnonzero(cl["surface"] == CODE[si])
    u, v, dct, dph = differences(si, cl["globalR"][idx].astype(float), cl["globalPhi"][idx].astype(float),
                                 cl["globalZ"][idx].astype(float), cl["globalClusterCotTheta"][idx].astype(float),
                                 cl["globalClusterPhi"][idx].astype(float), ref)
    with np.errstate(invalid="ignore"):
        inside = (np.abs(u) < window[0]) & (np.abs(v) < window[1])
    idx, u, v, dct, dph = (x[inside] for x in (idx, u, v, dct, dph))
    order = np.argsort(np.hypot(u / norm[0], v / norm[1]), kind="stable")
    return {"idx": idx[order], "u": u[order], "v": v[order], "dct": dct[order], "dph": dph[order],
            "count": int(inside.sum()), "slots": min(nearest, len(order))}


def _next_inputs(cands, order, si, u, v):
    """The 5 next-surface inputs: slot 0 of the next surface in `order` that has one."""
    later = [s for s in order[order.index(si) + 1:] if s in cands and len(cands[s]["idx"])]
    if not later:
        return np.tile([MISSING, MISSING, MISSING, MISSING, -1.0], (len(u), 1))
    n = cands[later[0]]
    return np.stack([np.full(len(u), n["u"][0]), np.full(len(u), n["v"][0]), u - n["u"][0], v - n["v"][0],
                     np.full(len(u), float(later[0]))], axis=1)


def emulate(ev, pay, i):
    """Stages 1, 2, 5 and 6 for BR-GBL track i, recomputed: windows, candidates, scores. The step-1 helix is the
    stored one (OT + the nano's step-1 correction): the fits are not redone here."""
    trk, ot = ev["trk"], ev["ot"]
    j = int(trk["l1TrackIdx"][i])
    h_ot = helix_of(ot, j)
    pt, abs_eta = float(ot["pt"][j]), abs(float(ot["eta"][j]))
    feats = ot_inputs(ot, j)
    h_s1 = {p: h_ot[p] + float(trk[f"stepCorrection_{p}"][i]) for p in ("d0", "z0", "rInv", "phi0", "tanL")}
    n_outer = int(trk["nOuterProjection"][i])
    out = {"ot": h_ot, "step1": h_s1, "pt": pt, "abs_eta": abs_eta, "n_outer": n_outer, "stage1": {}, "stage5": {}}
    # stage 1: the OT-only window on every surface; its slot 0 feeds the outer scorers' next-surface inputs
    for si in range(8):
        crossed, rref = pay.crossing(si, h_ot)
        if not crossed:
            continue
        wu, wv, su, sv = pay.ot_window(si, pt, abs_eta)
        c = _candidates(ev, pay, si, h_ot, (wu, wv), OUTER_NEAREST.get(si, 10 ** 6), (su, sv))
        c.update(window=(wu, wv), r_ref=rref, sigma=(su, sv))
        out["stage1"][si] = c
    # stage 2: the single scorers on IL3 and IL4 (the disc pair ranker is not emulated: its members carry no score)
    for si in (2, 3):
        c = out["stage1"].get(si)
        if c is None or not c["slots"]:
            continue
        k = c["slots"]
        X = np.concatenate([np.stack([c["u"][:k], c["v"][:k], c["dct"][:k], c["dph"][:k]], axis=1),
                            np.tile(feats, (k, 1)), np.full((k, 1), float(c["count"])),
                            _next_inputs(out["stage1"], list(range(8)), si, c["u"][:k], c["v"][:k])], axis=1)
        c["score"] = pay.score(si, np.nan_to_num(X, nan=MISSING))
    # stage 5 and 6: the inner surfaces around the step-1 projection
    for si in INNER:
        crossed, rref = pay.crossing(si, h_s1)
        if not crossed:
            continue
        if n_outer == 0:
            wu, wv = pay.ot_window(si, pt, abs_eta)[:2]
        else:
            wu, wv = pay.narrowed_window(si, n_outer, pt, abs_eta)
        c = _candidates(ev, pay, si, h_s1, (wu, wv), INNER_SLOTS[si], (wu, wv))
        c.update(window=(wu, wv), r_ref=rref)
        # the views are about the OT helix: the same clusters' differences against it
        cl = ev["cl"]
        g = c["idx"]
        c["u_ot"], c["v_ot"] = differences(si, cl["globalR"][g].astype(float), cl["globalPhi"][g].astype(float),
                                           cl["globalZ"][g].astype(float), cl["globalClusterCotTheta"][g].astype(float),
                                           cl["globalClusterPhi"][g].astype(float), h_ot)[:2]
        out["stage5"][si] = c
    corr = np.array([trk[f"stepCorrection_{p}"][i] for p in ("d0", "z0", "rInv", "phi0", "tanL")], np.float64)
    for si in INNER:
        c = out["stage5"].get(si)
        if c is None or not c["slots"]:
            continue
        k = c["slots"]
        X = np.concatenate([np.stack([c["u"][:k], c["v"][:k], c["dct"][:k], c["dph"][:k]], axis=1),
                            np.tile(feats, (k, 1)), np.tile(corr, (k, 1)), np.full((k, 1), float(n_outer)),
                            np.full((k, 1), float(trk["chi2Projection"][i])), np.full((k, 1), float(c["count"])),
                            _next_inputs(out["stage5"], list(INNER), si, c["u"][:k], c["v"][:k])], axis=1)
        c["score"] = pay.score(si, np.nan_to_num(X, nan=MISSING))
    return out


def stored_surfaces(ev, i):
    """The nano's surface table for BR-GBL track i, by surface index."""
    s = ev["surf"]
    rows = np.flatnonzero(s["trackIdx"] == i)
    return {int(s["surface"][r]): {k: s[k][r] for k in s} for r in rows}


SCORE_TOLERANCE = 0.02


def matches(rec, scores=True):
    """True when a closure() record agrees with the nano on every surface: window count, top cluster and, with
    scores=True, the top score within SCORE_TOLERANCE."""
    return all(e["window count stored"] == e["window count recomputed"] and e.get("same top cluster", True)
               and (not scores or abs(e.get("top score stored", 0.0) - e.get("top score recomputed", 0.0)) <= SCORE_TOLERANCE)
               for e in rec.values())


def closure(ev, pay, i):
    """How the emulation of track i compares with the nano: per ranked surface, the window count, whether the
    highest-scored candidate is the cluster the nano attached as its top choice, and the top score."""
    em, st = emulate(ev, pay, i), stored_surfaces(ev, i)
    rec = {}
    for si in range(8):
        c = (em["stage1"] if si in OUTER else em["stage5"]).get(si)
        s = st.get(si)
        if c is None or s is None or not (int(s["flags"]) & 1):
            continue
        e = {"window count stored": int(s["windowCount"]), "window count recomputed": c["count"]}
        if "score" in c and s["scoreTop"] > -900:
            top = int(np.argmax(c["score"]))
            e.update({"top score stored": float(s["scoreTop"]), "top score recomputed": float(c["score"][top])})
            if int(s["choice"]) == 1 and s["clusterIdx"] >= 0:
                e["same top cluster"] = bool(c["idx"][top] == s["clusterIdx"])
        rec[SURF[si]] = e
    return rec


# ------------------------------------------------------------------------------------------------ drawing
SCORE_SOURCE = {True: "candidate scores recomputed (Python emulation); kept cluster and top/second scores stored in the nano",
                False: "kept cluster and its score stored in the nano; the other candidates' scores are NOT shown (the emulation "
                       "does not reproduce this track's stored scores)"}
STAGES = ("where the track is: the detector views", "OT track", "stage 1: OT-only windows", "stage 2: outer ranking", "stage 3: step-1 fit",
          "stage 5: narrowed windows", "stage 6: inner ranking", "stage 7: final fit", "stage 8: track MVAs")


def describe(ev, i):
    """One line naming the track: sample file, event identity, track index, OT kinematics."""
    d, trk, ot = ev["id"], ev["trk"], ev["ot"]
    j = int(trk["l1TrackIdx"][i])
    return (f"{d['nano']}  run {d['run']} lumi {d['lumi']} event {d['event']}  {d['track_table']} index {i} "
            f"({d['ot_table']} index {j}): pT {ot['pt'][j]:.1f} GeV, η {ot['eta'][j]:+.2f}, OT d0 {1e4 * ot['d0'][j]:+.0f} µm")


def draw_orientation(fig, ev, pay, i, em):
    """Frame 0: the literal x-y and r-z views in cm, with the surfaces, the OT track and the strip the later
    frames zoom into."""
    ot, trk, cl = ev["ot"], ev["trk"], ev["cl"]
    h = em["ot"]
    fig.clear()
    axy, arz = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.84, bottom=0.21, wspace=0.18)
    rr = np.linspace(0.05, 17.0, 300)
    ph, zz = phi_at_r(rr, h), z_at_r(rr, h)
    wu = max([c["window"][0] for c in em["stage1"].values()] or [0.1]) * 1.25
    wv = max([c["window"][1] for c in em["stage1"].values()] or [0.5]) * 1.25
    t = np.linspace(0, 2 * np.pi, 361)
    for si in range(4):
        r = pay.r_ref[si]
        axy.plot(r * np.cos(t), r * np.sin(t), color=GRID, lw=1.4, zorder=1)
        axy.text(r * np.cos(ph[-1] + 0.5), r * np.sin(ph[-1] + 0.5), SURF[si], fontsize=7.5, color=INK2, ha="center")
        arz.plot([-pay.half_z[si], pay.half_z[si]], [r, r], color=GRID, lw=2.0, zorder=1)
        arz.text(-pay.half_z[si] - 0.5, r, SURF[si], fontsize=7.5, color=INK2, ha="right", va="center")
    for k in range(4):
        for sign in (-1, 1):
            arz.plot([sign * pay.disc_z[k]] * 2, pay.disc_r, color=GRID, lw=2.0, zorder=1)
        arz.text(pay.disc_z[k], pay.disc_r[1] + 0.3, SURF[4 + k], fontsize=7.5, color=INK2, ha="center")
    # the strip of the later frames: +- the widest OT-only window about the helix (in x-y drawn 10 times wider to be visible)
    for sgn in (-1, 1):
        axy.plot(rr * np.cos(ph + sgn * 10 * wu / rr), rr * np.sin(ph + sgn * 10 * wu / rr), color=C_STEP1, lw=0.8)
        arz.plot(zz + sgn * wv, rr, color=C_STEP1, lw=0.8)
    axy.plot(rr * np.cos(ph), rr * np.sin(ph), color=C_OT, lw=2.0, ls=":", label="OT track, extrapolated inward")
    arz.plot(zz, rr, color=C_OT, lw=2.0, ls=":")
    kept = [int(r["clusterIdx"]) for r in stored_surfaces(ev, i).values() if r["clusterIdx"] >= 0]
    if kept:
        axy.scatter(cl["globalR"][kept] * np.cos(cl["globalPhi"][kept]), cl["globalR"][kept] * np.sin(cl["globalPhi"][kept]),
                    s=60, facecolors="none", edgecolors="#d03b3b", lw=1.6, zorder=5, label="clusters the chain keeps")
        arz.scatter(cl["globalZ"][kept], cl["globalR"][kept], s=60, facecolors="none", edgecolors="#d03b3b", lw=1.6, zorder=5)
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
    fig.text(0.07, 0.915, describe(ev, i), fontsize=7.8, color=INK2)
    fig.text(0.07, 0.885, "source: stored in the nano (OT track, kept clusters); nominal surface positions from the payload.",
             fontsize=7.8, color=INK2)
    fig.text(0.07, 0.012, "The following frames are these same two projections, zoomed to millimetres about the OT track: the horizontal axis\n"
             "becomes the distance from the OT helix (r Δφ in the r-φ view, Δz or Δr in the r-z view), the vertical axis stays the radius.\n"
             f"Orange lines: the strip those frames show, ± {10 * wu:.1f} mm in r-φ (drawn 10 times wider here: at true scale it is "
             f"thinner than the track's line) and ± {10 * wv:.0f} mm in r-z (true scale).", fontsize=8, color=INK, va="bottom")
    return fig


def draw_frame(fig, ev, pay, i, stage, em=None, recomputed_scores=True):
    """Draw frame number `stage` (index into STAGES) of track i on fig: r-phi view left, r-z view right. Frame 0 is
    the detector view; from frame 1 on the two projections are zoomed about the OT helix. recomputed_scores=False
    (a track whose stored scores the emulation does not reproduce) colours only the kept cluster, by its stored score."""
    em = em or emulate(ev, pay, i)
    if stage == 0:
        return draw_orientation(fig, ev, pay, i, em)
    stage -= 1
    st, trk, ot, cl = stored_surfaces(ev, i), ev["trk"], ev["ot"], ev["cl"]
    j = int(trk["l1TrackIdx"][i])
    tp = int(ot["tpIdx"][j])
    h_ot, h_s1 = em["ot"], em["step1"]
    h_fit = helix_of(trk, i)
    fig.clear()
    axu, axv = fig.subplots(1, 2, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.88, top=0.84, bottom=0.25, wspace=0.06)
    cax = fig.add_axes([0.90, 0.25, 0.015, 0.59])
    norm = plt.Normalize(0, 1)
    cmap = plt.get_cmap("viridis")
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax).set_label("ranker score (own cluster = 1)", fontsize=8)
    # extent: the widest OT-only window, so every frame of a track has the same axes
    wu = max([c["window"][0] for c in em["stage1"].values()] or [0.1]) * 1.25
    wv = max([c["window"][1] for c in em["stage1"].values()] or [0.5]) * 1.25
    rr = np.linspace(1.0, 17.0, 200)

    def line(h, **kw):
        axu.plot(10 * rr * wrap(phi_at_r(rr, h) - phi_at_r(rr, h_ot)), rr, **kw)
        axv.plot(10 * (z_at_r(rr, h) - z_at_r(rr, h_ot)), rr, **{**kw, "label": None})

    def cluster_r(si, c, key_u="u", key_v="v"):
        return cl["globalR"][c["idx"]].astype(float)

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

    def bars(cands, centre, color):
        for si, c in cands.items():
            r = c["r_ref"]
            cu = 10 * r * wrap(phi_at_r(np.float64(r), centre) - phi_at_r(np.float64(r), h_ot))
            cv = 10 * ((z_at_r(np.float64(r), centre) - z_at_r(np.float64(r), h_ot)) if si < 4 else 0.0)
            for ax, c0, w in ((axu, cu, c["window"][0]), (axv, cv, c["window"][1])):
                ax.fill_betweenx([r - 0.35, r + 0.35], c0 - 10 * w, c0 + 10 * w, color=color, alpha=0.13, lw=0)
                ax.plot([c0 - 10 * w, c0 - 10 * w, np.nan, c0 + 10 * w, c0 + 10 * w], [r - 0.35, r + 0.35, np.nan, r - 0.35, r + 0.35],
                        color=color, lw=1.0)
            axu.text(-10 * wu * 0.98, r + 0.45, SURF[si], fontsize=7.5, color=INK2, va="bottom")

    def points(cands, scored, use_ot=False):
        for si, c in cands.items():
            r = cluster_r(si, c)
            u = c.get("u_ot", c["u"]) if use_ot else c["u"]
            v = c.get("v_ot", c["v"]) if use_ot else c["v"]
            sc = c.get("score") if scored and recomputed_scores else None
            s = st.get(si)
            for ax, x in ((axu, u), (axv, v)):
                ax.scatter(10 * x, r, s=22, facecolors="none", edgecolors=INK2, lw=0.7, zorder=3)
                if sc is not None:
                    k = len(sc)
                    ax.scatter(10 * x[:k], r[:k], s=46, c=sc, cmap=cmap, norm=norm, edgecolors=INK, lw=0.5, zorder=4)
                elif scored and s is not None and s["clusterIdx"] >= 0 and s["scoreTop"] > -900:
                    k = c["idx"] == s["clusterIdx"]
                    stored = float(s["scoreTop"] if int(s["choice"]) == 1 else s["scoreSecond"])
                    ax.scatter(10 * x[k], r[k], s=46, c=[stored] * int(k.sum()), cmap=cmap, norm=norm, edgecolors=INK, lw=0.5,
                               zorder=4)

    def marks(surfaces):
        """The kept cluster (ring) and the particle's own clusters (star), in OT-helix coordinates."""
        for si in surfaces:
            idx = np.flatnonzero((cl["surface"] == CODE[si]) & (cl["tpIdx"] == tp)) if tp >= 0 else np.array([], int)
            if len(idx) > 1:
                several.add(f"{SURF[si]} {len(idx)}")
            if len(idx):
                d = differences(si, cl["globalR"][idx].astype(float), cl["globalPhi"][idx].astype(float),
                                cl["globalZ"][idx].astype(float), cl["globalClusterCotTheta"][idx].astype(float),
                                cl["globalClusterPhi"][idx].astype(float), h_ot)
                for ax, x in ((axu, d[0]), (axv, d[1])):
                    ax.scatter(10 * x, cl["globalR"][idx], marker="*", s=150, facecolors="none", edgecolors=C_TRUTH, lw=1.3,
                               zorder=5)
            s = st.get(si)
            if s is not None and s["clusterIdx"] >= 0:
                g = np.array([int(s["clusterIdx"])])
                d = differences(si, cl["globalR"][g].astype(float), cl["globalPhi"][g].astype(float),
                                cl["globalZ"][g].astype(float), cl["globalClusterCotTheta"][g].astype(float),
                                cl["globalClusterPhi"][g].astype(float), h_ot)
                for ax, x in ((axu, d[0]), (axv, d[1])):
                    ax.scatter(10 * x, cl["globalR"][g], marker="o", s=190, facecolors="none", edgecolors="#d03b3b", lw=1.8,
                               zorder=6)

    def stored_scores(surfaces):
        return "; ".join(f"{SURF[si]} top {st[si]['scoreTop']:.2f}" + (f", second {st[si]['scoreSecond']:.2f}"
                                                                      if st[si]["scoreSecond"] > -900 else "")
                         for si in surfaces if si in st and st[si]["scoreTop"] > -900) or "none"

    source = "stored in the nano"
    if stage >= 1:
        bars({si: c for si, c in em["stage1"].items() if stage < 4 or si in OUTER}, h_ot, C_OT)
    if stage == 1:
        points(em["stage1"], False)
        notes.append("clusters in the OT-only window, recomputed (/ stored, outer surfaces; the nano stores the inner "
                     "surfaces' narrowed-window count): " + ", ".join(
            f"{SURF[si]} {c['count']}" + (f"/{int(st[si]['windowCount'])}" if si in OUTER and si in st else "")
            for si, c in em["stage1"].items()))
        notes.append("half-widths u × v [mm]: " + ", ".join(f"{SURF[si]} {10 * c['window'][0]:.2f} × {10 * c['window'][1]:.1f}"
                                                            for si, c in em["stage1"].items()))
        source = "windows and their clusters recomputed (Python emulation); counts compared with the nano"
    if stage >= 2:
        points({si: c for si, c in em["stage1"].items() if si in OUTER}, True)
        marks(OUTER)
    if stage == 2:
        pair = [SURF[si] for si in (6, 7) if si in st and st[si]["clusterIdx"] >= 0]
        notes.append("stored scores: " + stored_scores((2, 3)) + (
            f"; disc pair ranker (stored): best pair score {trk['pairScore'][i]:.2f} (kept at 0.3 or more), members kept on "
            f"{' and '.join(pair) or 'neither disc'}" if trk["pairScore"][i] > -900 else ""))
        notes.append(("recomputed top scores: " + (", ".join(f"{SURF[si]} {em['stage1'][si]['score'].max():.2f}"
                                                             for si in (2, 3) if "score" in em["stage1"].get(si, {})) or "none")
                      if recomputed_scores else "only the kept cluster is coloured, by its stored score")
                     + "; a top choice is kept at 0.1 or more; ID3 and ID4 are chosen as a pair (no single scores)")
        source = SCORE_SOURCE[recomputed_scores]
    if stage >= 3:
        line(h_s1, color=C_STEP1, lw=1.8, ls=(0, (4, 3)), zorder=4, label="step-1 fit (informed projection)")
    if stage == 3:
        fired = bool(int(trk["status"][i]) & 2)
        notes.append(f"step-1 fit of {int(trk['nOuterStep1'][i])} outer cluster(s): χ² {trk['chi2Step1'][i]:.1f}; correction to the "
                     f"OT track: d0 {1e4 * trk['stepCorrection_d0'][i]:+.0f} µm, z0 {1e4 * trk['stepCorrection_z0'][i]:+.0f} µm, "
                     f"φ0 {1e3 * trk['stepCorrection_phi0'][i]:+.2f} mrad")
        notes.append("outer check " + ("FIRED: one outer cluster dropped for the projection" if fired else "did not fire")
                     + f"; outer clusters in the projection: {int(trk['nOuterProjection'][i])}")
    if stage >= 4:
        bars(em["stage5"], h_s1, C_STEP1)
        points(em["stage5"], stage >= 5, use_ot=True)
    if stage == 4:
        notes.append("clusters in the narrowed window, recomputed / stored: " + (", ".join(
            f"{SURF[si]} {c['count']}/{int(st[si]['windowCount']) if si in st else '-'}" for si, c in em["stage5"].items()) or "none"))
        notes.append("OT-only window → narrowed window, u half-width [mm]: " + (", ".join(
            f"{SURF[si]} {10 * em['stage1'][si]['window'][0]:.2f} → {10 * c['window'][0]:.2f}" for si, c in em["stage5"].items()
            if si in em["stage1"]) or "none"))
        source = "windows and their clusters recomputed (Python emulation); counts compared with the nano"
    if stage >= 5:
        marks(INNER)
    if stage == 5:
        notes.append("stored scores: " + stored_scores(INNER))
        notes.append(("recomputed top scores: " + (", ".join(f"{SURF[si]} {c['score'].max():.2f}" for si, c in em["stage5"].items()
                                                             if "score" in c) or "none")
                      if recomputed_scores else "only the kept cluster is coloured, by its stored score")
                     + "; the top choice (0.1 or more) and the second go to the final fit")
        source = SCORE_SOURCE[recomputed_scores]
    if stage >= 6:
        line(h_fit, color=C_FIT, lw=2.6, zorder=3, label="BR-GBL final fit")
    if stage == 6:
        kept = [SURF[s] for s in range(8) if (int(trk["fitPattern"][i]) >> s) & 1]
        notes.append(f"final fit on {', '.join(kept) or 'no cluster'}: χ² word {trk['chi2'][i]:.1f}, kept combination "
                     f"{int(trk['keptCombination'][i])} of 27 (0 = every top choice), surfaces left empty by the price rule: "
                     f"{bin(int(trk['skipsByChoice'][i])).count('1')}")
        notes.append(f"fit: d0 {1e4 * h_fit['d0']:+.0f} ± {1e4 * np.sqrt(trk['variance_d0'][i]):.0f} µm, z0 {h_fit['z0']:+.3f} ± "
                     f"{np.sqrt(trk['variance_z0'][i]):.3f} cm   (OT: d0 {1e4 * h_ot['d0']:+.0f} µm, z0 {h_ot['z0']:+.3f} cm)")
    if stage == 7:
        if tp >= 0:
            t = ev["tp"]
            h_true = {"d0": float(ot["tp_d0"][j]), "z0": float(ot["tp_z0"][j]), "rInv": float(ot["tp_rInv"][j]),
                      "phi0": float(ot["tp_phi0"][j]), "tanL": float(ot["tp_tanL"][j])}
            line(h_true, color=C_TRUTH, lw=1.4, ls="--", label="true particle (for the reader only)")
            notes.append(f"true d0 {1e4 * h_true['d0']:+.0f} µm, z0 {h_true['z0']:+.3f} cm; particle pdgId {int(t['pdgId'][tp])}, "
                         f"produced at r = {np.hypot(t['vx'][tp], t['vy'][tp]):.2f} cm")
        p = lambda x: 1 / (1 + np.exp(-float(x)))        # noqa: E731
        notes.append(f"track MVAs (_BRGBL): clean {p(trk['mvaClean'][i]):.2f}; start radius beyond 0.1 mm / 1 mm / first surface "
                     f"{p(trk['mvaStart_0p01'][i]):.2f} / {p(trk['mvaStart_0p1'][i]):.2f} / {p(trk['mvaStart_first'][i]):.2f}; predicted "
                     f"σ(d0) {np.exp(float(trk['mvaLogSigma_d0'][i])):.0f} µm; d0 correction "
                     f"{1e4 * float(trk['mvaCorrection_d0'][i]):+.0f} µm")
    handles = [plt.Line2D([], [], marker="o", ls="", mfc="none", mec=INK2, ms=5,
                          label="cluster in a window, not scored (beyond the nearest kept, or a disc pair member)"),
               plt.Line2D([], [], marker="o", ls="", mfc="none", mec="#d03b3b", mew=1.8, ms=10, label="cluster the chain keeps"),
               plt.Line2D([], [], marker="*", ls="", mfc="none", mec=C_TRUTH, mew=1.3, ms=11, label="the particle's own cluster")]
    if several:
        notes.append("the particle is the main contributor of several clusters on " + ", ".join(sorted(several))
                     + " (one star each: a cluster broken in pieces, or secondaries on the same module)")
    lines, labels = axu.get_legend_handles_labels()
    fig.legend(lines + handles, labels + [h.get_label() for h in handles], loc="lower center", ncol=3, fontsize=7.5,
               frameon=False, bbox_to_anchor=(0.47, 0.09))
    fig.suptitle(f"{STAGES[stage + 1]}   ({stage + 2} of {len(STAGES)})", fontsize=13, fontweight="bold", x=0.07, ha="left",
                 y=0.975)
    fig.text(0.07, 0.915, describe(ev, i), fontsize=7.8, color=INK2)
    fig.text(0.07, 0.885, f"source: {source}. SmartPixels angles are placeholders from a stand-in.", fontsize=7.8, color=INK2)
    fig.text(0.07, 0.012, "\n".join(notes), fontsize=8, color=INK, va="bottom")
    return fig


def walkthrough(ev, pay, i, hold=HOLD_SECONDS, recomputed_scores=True):
    """(figure, animation) of every stage of track i; each frame is held `hold` seconds."""
    fig = plt.figure(figsize=(12.5, 7.2))
    em = emulate(ev, pay, i)
    anim = animation.FuncAnimation(fig, lambda k: draw_frame(fig, ev, pay, i, k, em, recomputed_scores), frames=len(STAGES),
                                   interval=1000 * hold, repeat=True)
    return fig, anim


def save(ev, pay, i, outdir, name, hold=HOLD_SECONDS, recomputed_scores=True):
    """Write <name>.gif (each frame held `hold` seconds) and one PNG per frame; return their paths."""
    os.makedirs(outdir, exist_ok=True)
    fig, anim = walkthrough(ev, pay, i, hold, recomputed_scores)
    gif = os.path.join(outdir, f"{name}.gif")
    anim.save(gif, writer=animation.PillowWriter(fps=1.0 / hold), dpi=90)
    pngs = []
    em = emulate(ev, pay, i)
    for k in range(len(STAGES)):
        draw_frame(fig, ev, pay, i, k, em, recomputed_scores)
        pngs.append(os.path.join(outdir, f"{name}_frame{k}.png"))
        fig.savefig(pngs[-1], dpi=110, facecolor="white")
    plt.close(fig)
    return gif, pngs


# ------------------------------------------------------------------------------------------------ the example tracks
EXAMPLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "walkthrough_examples.json")
ROLES = "/Users/nmangane/smartpixels/scratch_local/full_precision/samples_roles.json"


def load_example(ex, cfg, roles=ROLES):
    """(event, payload, track index, closure record) of one entry of walkthrough_examples.json. The nano is found by
    the GUID that the roles file gives for (sample, file); the event is checked against (run, lumi, event)."""
    guid = os.path.basename(json.load(open(roles))["samples"][ex["sample"]]["files"][str(ex["file"])]["nano"]).split("_")[-1]
    nano = _only(os.path.join(cfg["nano_root"], ex["folder"], f"*{guid}"))
    extended = ex["collection"] == "extended"
    ev = load_event(nano, ex["entry"], extended=extended)
    if (ev["id"]["run"], ev["id"]["lumi"], ev["id"]["event"]) != (ex["run"], ex["lumi"], ex["event"]):
        raise SystemExit(f"{ex['name']}: entry {ex['entry']} of {nano} is not run/lumi/event {ex['run']}/{ex['lumi']}/{ex['event']}")
    pay = Payload(os.path.join(cfg["payload_root"], cfg["payloads"][ex["collection"]]))
    return ev, pay, ex["track"], closure(ev, pay, ex["track"])


def render_examples(outdir, examples=EXAMPLES, hold=HOLD_SECONDS):
    """Write every example's GIF and frames into outdir. A track is refused unless the emulation matches the nano on
    every surface (window count, top choice, top score within SCORE_TOLERANCE); an example marked
    "recomputed_scores": false needs the first two only and is drawn without recomputed score colours."""
    cfg = json.load(open(examples))
    done = {}
    for ex in cfg["tracks"]:
        ev, pay, i, rec = load_example(ex, cfg)
        scores = ex.get("recomputed_scores", True)
        if not matches(rec, scores):
            raise SystemExit(f"{ex['name']}: the emulation does not match the nano on every surface: {rec}")
        gif, pngs = save(ev, pay, i, outdir, ex["name"], hold, scores)
        done[ex["name"]] = {"gif": gif, "frames": pngs, "closure": rec, "track": describe(ev, i)}
        print(f"  {ex['name']}: {gif}")
    return done


if __name__ == "__main__":
    import sys
    json.dump(render_examples(sys.argv[1]), open(os.path.join(sys.argv[1], "walkthroughs.json"), "w"), indent=1, default=float)
