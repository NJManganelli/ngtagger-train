"""Phase 3, P1: the prompt fit's per-track-coefficient ceiling (PLAN.md phase-3 addendum).

For the baseline's kept tracks (the chain at a given configuration, the slot caps of the environment), the same
broken-line model, the same chosen stubs and the same seed, with K and P computed per track (fitmodel.model_KP at the
track's own seed parameters and stub positions) instead of the binned table. The table's own fit is recomputed per
track too (the key's set applied to the same residuals), as a check of the machinery against the chain's parameters.

  OTF_TAG=_p2c ... OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 python -B fitceiling.py <sample> <fnum> <tau> <price> <C>
      -> out/ceil{T}_<sample>_fNN.npz   (per kept track: ev, tp, seed, the seed's eta and pT, params: chain / table
                                          recomputed / per-track; the prompt-particle keys)
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import chain as CH
import fittables as FT
import fitmodel as FM
from own_resid import stub_arrays, build_rtable

NT = 50


def track_fit(a, sd, s, Rrow, mat, alpha_sign, tab):
    """(per-track params, table params recomputed) for seed s with stub rows Rrow (13, -1 padded)."""
    p = np.array([sd["s_rinv"][s], sd["s_phi0"][s], sd["s_t"][s], sd["s_z0"][s]])
    pt = G.C_B / max(abs(p[0]), 1e-9)
    rows = Rrow[2:]
    surfs = np.flatnonzero(rows >= 0) + 1
    rows = rows[rows >= 0]
    if not len(rows):
        return p.copy(), p.copy()
    pj = {k: a[k][rows] for k in ("ps", "tilt", "x", "y", "z", "r", "phi", "strip", "flip")}
    pj["surf"] = surfs
    pj["t"] = p[2]
    sr = np.array([sd["s_inner"][s], sd["s_outer"][s]])
    ss = {k: a[k][sr] for k in ("ps", "tilt", "z", "r", "phi")}
    ss["surf"] = a["surf"][sr]
    ss["t"] = p[2]
    ss["alpha"] = np.where(ss["surf"] >= 7, G.strip_alpha(a["strip"][sr], a["flip"][sr], a["x"][sr], a["y"][sr],
                                                          a["z"][sr]), 0.0)
    ss["seed"] = int(sd["s_seed"][s])
    x, _ = FM.x_of(pj, p, alpha_sign)
    try:
        K, P, _ = FM.model_KP(p, pt, ss, pj, mat, alpha_sign)
        q = p + K @ x
    except np.linalg.LinAlgError:
        q = p.copy()
    q[1] = G.wrap(q[1])
    # the table's set for this pattern, on the same residuals
    pattern = int(sum((2 if pj["ps"][k] else 1) * 3 ** int(surfs[k]) for k in range(len(surfs))))
    key = tuple(int(v) for v in FT.key_parts(sd["s_seed"][s], p[2], p[0], p[3], pattern))
    if FT.RBITS:
        key = key + (FT.radius_bits(ss["surf"], ss["r"], ss["z"], surfs, pj["r"], pj["z"], tab.rt),)
    if FT.QBIT:
        key = key + (1 if p[0] > 0 else -1,)
    Kt, Pt, _ = tab.get(key)
    _, vpos, m = FT.pattern_layout(pattern)
    xm = x.copy()
    if p[2] < 0:
        xm[vpos] *= -1
    dt = Kt @ xm
    if p[2] < 0:
        dt[2] *= -1
        dt[3] *= -1
    r = p + dt
    r[1] = G.wrap(r[1])
    if tab.fcorr is not None:                       # phase 3, M3: the field correction on both
        sdt = np.array([int(sd["s_seed"][s])])
        q = FT.field_correct(q[None], sdt, tab.fcorr)[0]
        r = FT.field_correct(r[None], sdt, tab.fcorr)[0]
    return q, r


def main():
    sample, f = sys.argv[1], int(sys.argv[2])
    tau, price, Cc = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    sd, cd, scores = CH.load_inputs(sample, f, NT, False)
    tab = FT.Table()
    T = CH.Truth(sample, f, sd)
    score = scores[NT]
    TOP, SEC = CH.per_surface(sd, cd, score)
    F, opt, R, nproj, chi2, ndf, params, ok = CH.run_config(sd, cd, score, TOP, SEC, tau, price, tab)
    cn = chi2 / np.maximum(ndf, 1)
    keep = CH.dr_and_sector(sd, R, ok & (cn < Cc), params, cn, nproj + 2)
    idx = np.flatnonzero(keep)
    tp = CH.match(T, sd["s_ev"][idx], R[idx])
    del F, cd, scores, TOP, SEC
    mat = FM.Material(build_rtable())
    per = np.zeros((len(idx), 4))
    tabp = np.zeros((len(idx), 4))
    ev_of = sd["s_ev"][idx]
    nev = T.nev
    t0 = time.time()
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            for i in np.flatnonzero(ev_of == e):
                per[i], tabp[i] = track_fit(a, sd, idx[i], R[idx[i]], mat, tab.alpha_sign, tab)
        print(f"ceiling {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
    out = {"idx": idx.astype(np.int32), "R": R[idx].astype(np.int32), "ev": ev_of, "tp": tp, "seed": sd["s_seed"][idx], "eta": np.arcsinh(sd["s_t"][idx]),
           "pt": G.C_B / np.maximum(np.abs(sd["s_rinv"][idx]), 1e-9), "nstub": nproj[idx] + 2,
           "par_chain": params[idx], "par_table": tabp, "par_track": per, "pkey": T.pkey, "pm": T.pm,
           "p_pt": sd["p_pt"], "p_eta": sd["p_eta"], "p_phi0": sd["p_phi0"], "p_z0": sd["p_z0"],
           "p_charge": sd["p_charge"], "nev": np.array([nev]), "cfg": np.array([tau, price, Cc])}
    np.savez_compressed(os.path.join(C.OUT, f"ceil{C.T}{C.FINALTAG}_{sample}_f{f:02d}.npz"), **out)
    d = np.abs(tabp - params[idx])
    print("table recomputed vs chain: max |d|", d.max(0), "share identical", np.mean(np.all(d < 1e-9, 1)), flush=True)


if __name__ == "__main__":
    main()
