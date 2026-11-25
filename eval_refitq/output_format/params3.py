"""Output track word study, part 1c: the track-parameter fields at the widths of the three allocations (128, 160, 192
bits), offset-averaged as in params2.py.     OMP_NUM_THREADS=3 python -B params3.py   -> OUT/params3.json

Per estimate (seedlessRefit, the recommended chain, the 50 trees x depth 4 chain) and class (prompt, b/c-hadron
daughters, displaced; prompt pT >= 10 GeV at |eta| < 0.8): relative change of the core and 95 % widths for
  today's word (1/R 15 at +-0.006, phi0 12, tanL 16, z0 12, d0 13),
  1/R 15 bits at +-0.0072 (the proposed range) and 16 bits at +-0.012 (today's LSB), and 11 bits at +-0.0072,
  phi0 14, tanL 16, z0 16, d0 17 uniform,
  d0 13 bits nonuniform: steps 1.25 um to 1 mm, 5 to 3 mm, 20 to 1 cm, 80 to 3 cm, 320 to 16 cm (2,206 codes per sign),
  and the 12-bit nonuniform code of params2.py (2.5, 10, 40, 160, 640) for reference.
"""
from __future__ import annotations

import json
import os

import numpy as np

import params as P
from params2 import K, qoff

EDGES = [0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 16.0]


def q_pw(x, lsb_um, u):
    lsbs = [v * 1e-4 for v in lsb_um]
    a, s = np.minimum(np.abs(x), 16.0 * (1 - 1e-12)), np.sign(x)
    v = np.empty_like(a)
    for lo, hi, l in zip(EDGES[:-1], EDGES[1:], lsbs):
        q = (a >= lo) & (a < hi)
        v[q] = lo + (np.clip(np.floor((a[q] - lo) / l - u), -1, None) + 0.5 + u) * l
    return s * v


def main():
    print("internal disk free MB:", P.disk_free(), flush=True)
    D, est = P.load()
    T = D["truth"]
    cls = P.classes(T)
    aeta, pt = np.abs(D["ids"][:, 4]), D["ids"][:, 3]
    sels = dict(cls)
    sels["prompt, pT >= 10 GeV, |eta| < 0.8"] = cls["prompt"] & (pt >= 10) & (aeta < 0.8)
    U = np.random.default_rng(5).random(K)
    keep = ["seedlessRefit as stored", "rank-then-fit, recommended: 50x3 ranker, inner 3x3 (regression-fitted step 1)",
            "rank-then-fit, best: 50x4 ranker, inner 3x3 (broken-line chain)"]
    cases = [("1/R 15 bits, +-0.006 (today)", 2, lambda x, u: qoff(x, 15, 0.006, u)),
             ("1/R 15 bits, +-0.0072", 2, lambda x, u: qoff(x, 15, 0.0072, u)),
             ("1/R 16 bits, +-0.012 (today's LSB)", 2, lambda x, u: qoff(x, 16, 0.012, u)),
             ("1/R 11 bits, +-0.0072", 2, lambda x, u: qoff(x, 11, 0.0072, u)),
             ("phi0 12 bits (today)", 3, lambda x, u: qoff(x, 12, P.WORD["phi"][1], u, clamp=False)),
             ("phi0 14 bits", 3, lambda x, u: qoff(x, 14, P.WORD["phi"][1], u, clamp=False)),
             ("tanL 16 bits (today)", 4, lambda x, u: qoff(x, 16, 8.0, u)),
             ("z0 12 bits (today)", 1, lambda x, u: qoff(x, 12, P.WORD["z0"][1], u)),
             ("z0 16 bits", 1, lambda x, u: qoff(x, 16, P.WORD["z0"][1], u)),
             ("d0 13 bits uniform (today)", 0, lambda x, u: qoff(x, 13, 16.0, u)),
             ("d0 17 bits uniform", 0, lambda x, u: qoff(x, 17, 16.0, u)),
             ("d0 13 bits nonuniform (1.25, 5, 20, 80, 320 um)", 0, lambda x, u: q_pw(x, [1.25, 1.25, 1.25, 5, 20, 80, 320], u)),
             ("d0 12 bits nonuniform (2.5, 10, 40, 160, 640 um)", 0, lambda x, u: q_pw(x, [2.5, 2.5, 2.5, 10, 40, 160, 640], u))]
    res = {"K": K, "cases": {}}
    for en in keep:
        e = est[en]
        out = {}
        for name, j, fq in cases:
            row = {}
            for sn, m in sels.items():
                mm = m & np.isfinite(e[:, j])
                c0, w0 = P.widths(P.resid(e[mm], T[mm], j))
                cr, wr = [], []
                for u in U:
                    eq = e[mm].copy()
                    eq[:, j] = fq(e[mm, j], u)
                    c, w = P.widths(P.resid(eq, T[mm], j))
                    cr.append(c / c0 - 1)
                    wr.append(w / w0 - 1)
                row[sn] = {"n": int(mm.sum()), "core_rel": float(np.mean(cr)), "core_sd": float(np.std(cr)),
                           "w95_rel": float(np.mean(wr)), "w95_sd": float(np.std(wr))}
            out[name] = row
        res["cases"][en] = out
        print("done", en, flush=True)
    json.dump(res, open(os.path.join(P.OUT, "params3.json"), "w"), indent=1)
    for en, out in res["cases"].items():
        print("##", en)
        for name, row in out.items():
            print(f"  {name:52s}", " | ".join(f"{sn[:24]} {x['core_rel'] * 100:+.2f}±{x['core_sd'] * 100:.2f} / {x['w95_rel'] * 100:+.2f}"
                                             for sn, x in row.items()))


if __name__ == "__main__":
    main()
