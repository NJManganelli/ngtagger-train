"""Phase 2, A3: the containment line on validation for a window table (PLAN.md phase-2 addendum A3).

  python -B check_containment.py <tag> [own file prefix own3] [sample fnum]   -> out/containment_<tag>.json
A group (surface; surface x |eta| group of 0.4; surface x pT class) with >= 300 own stubs passes if its containment
+ 2 binomial errors >= 99 %; every surface must also reach 99 % outright... (the surface line uses the same 2-error
tolerance only when it has fewer than 3,000 own stubs).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import otcommon as C
import geom as G
import windows as W


def contained(o, w):
    seed, S = o["o_seed"].astype(int), o["o_surf"].astype(int)
    eb, pb = W.eta_bin(o["o_eta"]), W.pt_bin(o["o_pt"])
    ps = o["o_ps"].astype(bool)
    d2s = (S >= 7) & ~ps
    u = np.where(d2s, o["o_u_minus"], o["o_u"])
    vv = np.where(ps, o["o_v"], o["o_w"])
    WU = w["WU"][seed, S, eb, pb]
    WV = np.where(ps | (S <= 6), w["WV"][seed, S, eb, pb], w["WV2"][seed, S, eb, pb])
    return (np.abs(u) < WU) & (np.abs(vv) < WV)


def main():
    tag = sys.argv[1]
    pref = sys.argv[2] if len(sys.argv) > 2 else "own3"
    sample, f = (sys.argv[3], int(sys.argv[4])) if len(sys.argv) > 4 else ("ttbar", 8)
    o = dict(np.load(os.path.join(C.OUT, f"{pref}_{sample}_f{f:02d}.npz")))
    pr = ((o["o_tp_bx"] == 0) & (o["o_tp_pt"] > 2) & (np.abs(o["o_tp_eta"]) < 2.4) & (np.abs(o["o_tp_z0"]) < 15)
          & (np.abs(o["o_tp_d0"]) < 1.0))
    pop = os.environ.get("OTF_CHECKPOP", "all")           # "all" genuine seeds, or "posgen" only
    if pop == "posgen":
        pr &= o["o_posgen"].astype(bool)
    o = {k: (v[pr] if k.startswith("o_") else v) for k, v in o.items()}
    w = np.load(os.path.join(C.OUT, f"windows{tag}.npz"))
    ins = contained(o, w)
    S = o["o_surf"].astype(int)
    eg = np.minimum((np.abs(o["o_eta"]) / 0.4).astype(int), 5)
    pb = W.pt_bin(o["o_pt"])
    rep = {"overall": float(ins.mean()), "n": int(len(ins)), "surface": {}, "groups_failing": [], "groups_small_below": []}
    ok_all = True
    for s in range(1, 12):
        m = S == s
        c, n = float(ins[m].mean()), int(m.sum())
        err = np.sqrt(c * (1 - c) / max(n, 1))
        passes = c >= 0.99 or (n < 3000 and c + 2 * err >= 0.99)
        rep["surface"][G.NAME[s]] = {"n": n, "containment": c, "err": float(err), "passes": bool(passes)}
        ok_all &= passes
        for gname, gv, labels in (("eta", eg, [f"{0.4 * i:.1f}-{0.4 * i + 0.4:.1f}" for i in range(6)]),
                                  ("pt", pb, ["<3", "3-5", "5-10", ">=10"])):
            for i, lab in enumerate(labels):
                mm = m & (gv == i)
                n2 = int(mm.sum())
                if n2 == 0:
                    continue
                c2 = float(ins[mm].mean())
                e2 = np.sqrt(c2 * (1 - c2) / n2)
                entry = {"surface": G.NAME[s], gname: lab, "n": n2, "containment": round(c2, 4), "err": round(float(e2), 4)}
                if n2 >= 300 and c2 + 2 * e2 < 0.99:
                    rep["groups_failing"].append(entry)
                    ok_all = False
                elif n2 < 300 and c2 < 0.99:
                    rep["groups_small_below"].append(entry)
    rep["line_passes"] = bool(ok_all)
    rep["population"] = pop
    json.dump(rep, open(os.path.join(C.OUT, f"containment_{tag}{'' if pop == 'all' else '_' + pop}.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "groups_small_below"}, indent=1))
    print("small groups below 99 %:", len(rep["groups_small_below"]))


if __name__ == "__main__":
    main()
