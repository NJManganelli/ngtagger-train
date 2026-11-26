"""Phase 2, A1: why the phase-1 windows held 96.2 % of prompt particles' own stubs on validation (PLAN.md, phase-2
addendum A1). Reads own3_ttbar_f08 (all genuine seeds, nearest own stub per crossed surface), the phase-1 windows
(windows2.npz) and the phase-1 candidates (cands3_ttbar_f08: what the search offered).

  python -B diag_windows.py   -> out/diag_windows.json, printed tables
"""
from __future__ import annotations

import json
import os

import numpy as np

import otcommon as C
import geom as G
import windows as W

SEEDN = ["L1L2", "L2L3", "L3L4", "L5L6", "D1D2", "D3D4", "L1D1", "L2D1"]


def main():
    o = dict(np.load(os.path.join(C.OUT, "own3_ttbar_f08.npz")))
    w = np.load(os.path.join(C.OUT, "windows2.npz"))
    cd = dict(np.load(os.path.join(C.OUT, "cands3_ttbar_f08.npz")))
    pr = ((o["o_tp_bx"] == 0) & (o["o_tp_pt"] > 2) & (np.abs(o["o_tp_eta"]) < 2.4) & (np.abs(o["o_tp_z0"]) < 15)
          & (np.abs(o["o_tp_d0"]) < 1.0))
    o = {k: (v[pr] if k.startswith("o_") else v) for k, v in o.items()}
    seed, S = o["o_seed"].astype(int), o["o_surf"].astype(int)
    eb, pb = W.eta_bin(o["o_eta"]), W.pt_bin(o["o_pt"])
    ps = o["o_ps"].astype(bool)
    d2s = (S >= 7) & ~ps
    u = np.where(d2s, o["o_u_minus"], o["o_u"])          # phase-1 alpha sign was -1
    vv = np.where(ps, o["o_v"], o["o_w"])
    WU = w["WU"][seed, S, eb, pb]
    WV = np.where(ps | (S <= 6), w["WV"][seed, S, eb, pb], w["WV2"][seed, S, eb, pb])
    fu, fv = np.abs(u) >= WU, np.abs(vv) >= WV
    inside = ~fu & ~fv
    # what the search offered for the same (seed, surface)
    key_c = cd["x_seed_idx"].astype(np.int64) * 16 + cd["x_surf"]
    order = np.argsort(key_c)
    key_o = o["o_seed_idx"].astype(np.int64) * 16 + S
    j = np.minimum(np.searchsorted(key_c[order], key_o), len(order) - 1)
    found = key_c[order][j] == key_o
    rank = np.where(found, cd["x_own_rank"][order][j], -2)
    offered = rank >= 0
    posg = o["o_posgen"].astype(bool)
    rep = {"n": int(len(u)), "contained_by_window_rule": float(inside.mean()), "offered_by_search": float(offered.mean()),
           "inside_but_not_offered": float(np.mean(inside & ~offered)), "offered_but_outside": float(np.mean(~inside & offered))}
    for name, m in (("position-genuine seeds", posg), ("other genuine seeds", ~posg)):
        rep[name] = {"share": float(m.mean()), "contained": float(inside[m].mean()),
                     "fail_u_only": float((fu & ~fv)[m].mean()), "fail_v_only": float((~fu & fv)[m].mean()),
                     "fail_both": float((fu & fv)[m].mean())}
    # surfaces
    rep["by_surface"] = {}
    for s in range(1, 12):
        m = S == s
        rep["by_surface"][G.NAME[s]] = {"n": int(m.sum()), "contained": float(inside[m].mean()),
                                        "posgen": float(inside[m & posg].mean()), "other": float(inside[m & ~posg].mean()),
                                        "fail_u_only": float((fu & ~fv)[m].mean()), "fail_v_only": float((~fu & fv)[m].mean())}
    rep["by_seed"] = {SEEDN[k]: float(inside[seed == k].mean()) for k in range(8)}
    rep["by_pt"] = {c: float(inside[pb == i].mean()) for i, c in enumerate(["<3", "3-5", "5-10", ">=10"])}
    eg = np.minimum((np.abs(o["o_eta"]) / 0.4).astype(int), 5)
    rep["by_eta"] = {f"{0.4 * i:.1f}-{0.4 * i + 0.4:.1f}": float(inside[eg == i].mean()) for i in range(6)}
    # how far outside the misses are (in window units), position-genuine only
    mm = ~inside & posg
    rep["posgen_misses_max_ratio_quantiles"] = np.quantile(np.maximum(np.abs(u) / WU, np.abs(vv) / WV)[mm],
                                                           [0.25, 0.5, 0.75, 0.9]).tolist() if mm.any() else None
    json.dump(rep, open(os.path.join(C.OUT, "diag_windows.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
