"""Output track word study, part 1b: the quantization scan with the grid offset averaged, the range options, and
nonuniform d0 codes.     OMP_NUM_THREADS=3 python -B params2.py   -> OUT/params2.json

Why the offset average: in a class of about 1,500 tracks (b/c-hadron daughters) one fixed quantization grid moves the
16 % / 84 % order statistics by an amount that depends on where the grid happens to fall; averaged over K grid
offsets (the grid shifted by u * LSB, u uniform in [0, 1)) the mean change is the expected degradation and the spread
over offsets is the noise floor of the measurement. Same tracks, same estimates as params.py.
"""
from __future__ import annotations

import json
import os

import numpy as np

import params as P

K = 8


def qoff(x, nbits, half, u, clamp=True):
    lsb = 2 * half / 2 ** nbits
    k = np.floor(x / lsb - u)
    if clamp:
        k = np.clip(k, -2 ** (nbits - 1), 2 ** (nbits - 1) - 1)
    return (k + 0.5 + u) * lsb


def main():
    print("internal disk free MB:", P.disk_free(), flush=True)
    D, est = P.load()
    T = D["truth"]
    cls = P.classes(T)
    aeta, pt = np.abs(D["ids"][:, 4]), D["ids"][:, 3]
    rng = np.random.default_rng(5)
    U = rng.random(K)
    keep = ["seedlessRefit as stored", "rank-then-fit, recommended: 50x3 ranker, inner 3x3 (regression-fitted step 1)",
            "rank-then-fit, best: 50x4 ranker, inner 3x3 (broken-line chain)"]
    sels = {}
    for cn in ("prompt", "b/c-hadron daughters", "displaced"):
        sels[cn] = cls[cn]
    for cn in ("prompt", "b/c-hadron daughters"):
        for lo, hi in ((0.0, 0.8), (0.8, 1.6), (1.6, 2.4)):
            sels[f"{cn}|eta {lo}-{hi}"] = cls[cn] & (aeta >= lo) & (aeta < hi)
        sels[f"{cn}|pT >= 10"] = cls[cn] & (pt >= 10)
        sels[f"{cn}|pT >= 10, eta < 0.8"] = cls[cn] & (pt >= 10) & (aeta < 0.8)
    res = {"K": K, "scan": {}, "rinv_range": {}, "d0_codes": {}, "rinv_share": {}}
    # 1. offset-averaged scan; rInv also with the range doubled (+-0.012, one more bit at the same LSB)
    for en in keep:
        e = est[en]
        res["scan"][en] = {}
        for j, p in enumerate(P.PARAMS):
            for half_tag, half in (("word", P.WORD[p][1]),) + ((("x2", 2 * P.WORD[p][1]),) if p == "rInv" else ()):
                nb0 = P.WORD[p][0] + (1 if half_tag == "x2" else 0)
                ref = {}
                for sn, m in sels.items():
                    mm = m & np.isfinite(e[:, j])
                    ref[sn] = (mm, P.widths(P.resid(e[mm], T[mm], j)))
                S = {}
                for nb in range(nb0 - 7, nb0 + 5):
                    row = {}
                    for sn, (mm, (c0, w0)) in ref.items():
                        if mm.sum() < 200:
                            continue
                        cr, wr = [], []
                        for u in U:
                            x = qoff(e[mm, j], nb, half, u, clamp=(p != "phi"))
                            eq = e[mm].copy()
                            eq[:, j] = x
                            c, w = P.widths(P.resid(eq, T[mm], j))
                            cr.append(c / c0 - 1)
                            wr.append(w / w0 - 1)
                        row[sn] = {"core_rel": float(np.mean(cr)), "core_sd": float(np.std(cr)), "w95_rel": float(np.mean(wr)),
                                   "w95_sd": float(np.std(wr)), "core0": c0, "w950": w0, "n": int(mm.sum())}
                    S[nb] = {"lsb": 2 * half / 2 ** nb * P.SCALE[j], "sel": row}
                res["scan"][en][p + ("" if half_tag == "word" else "|range x2")] = S
        print("scan done:", en, flush=True)
    # 2. rInv: the share of tracks beyond candidate ranges, and the unquantized effect of the clamp alone
    for en, e in est.items():
        res["rinv_share"][en] = {str(x): float((np.abs(e[:, 2]) > x).mean()) for x in (0.0057, 0.006, 0.0064, 0.0072, 0.008, 0.009, 0.012)}
    for en in keep:
        e = est[en]
        o = {}
        for half in (0.006, 0.0064, 0.0072, 0.008, 0.012):
            eq = e.copy()
            eq[:, 2] = np.clip(e[:, 2], -half, half)
            row = {}
            for cn in ("prompt", "b/c-hadron daughters", "displaced"):
                mm = cls[cn]
                c0, w0 = P.widths(P.resid(e[mm], T[mm], 2))
                c, w = P.widths(P.resid(eq[mm], T[mm], 2))
                row[cn] = {"core_rel": float(c / c0 - 1), "w95_rel": float(w / w0 - 1)}
            o[str(half)] = row
        res["rinv_range"][en] = o
    # 3. nonuniform d0 codes (steps per |d0| region), offset-averaged, against the uniform word at 15, 16, 17 bits
    edges = [0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 16.0]
    codes = {"uniform 15 bits (LSB 9.8 um)": None, "uniform 16 bits (LSB 4.9 um)": None, "uniform 17 bits (LSB 2.4 um)": None,
             "A: 5 um to 1 mm, 10 to 3 mm, 20 to 1 cm, 80 to 3 cm, 160 to 16 cm": [5, 5, 5, 10, 20, 80, 160],
             "D: 5 um to 3 mm, 40 to 1 cm, 160 to 3 cm, 640 to 16 cm": [5, 5, 5, 5, 40, 160, 640],
             "E: 2.5 um to 1 mm, 10 to 3 mm, 40 to 1 cm, 160 to 3 cm, 640 to 16 cm": [2.5, 2.5, 2.5, 10, 40, 160, 640],
             "F: 5 um to 1 mm, 20 to 3 mm, 80 to 1 cm, 320 to 3 cm, 1280 to 16 cm": [5, 5, 5, 20, 80, 320, 1280]}
    dsel = {k: sels[k] for k in ("prompt", "b/c-hadron daughters", "displaced", "prompt|pT >= 10", "b/c-hadron daughters|pT >= 10",
                                 "b/c-hadron daughters|eta 0.0-0.8")}
    for en in keep:
        e = est[en]
        out = {}
        for name, lsb_um in codes.items():
            if lsb_um is None:
                nb = int(name.split()[1])
                n_codes, bits = 2 ** (nb - 1), nb
            else:
                lsbs = [x * 1e-4 for x in lsb_um]
                n_codes = sum((hi - lo) / l for lo, hi, l in zip(edges[:-1], edges[1:], lsbs))
                bits = int(1 + np.ceil(np.log2(n_codes)))
            row = {"codes_per_sign": float(n_codes), "bits": bits}
            for sn, m in dsel.items():
                mm = m & np.isfinite(e[:, 0])
                c0, w0 = P.widths(P.resid(e[mm], T[mm], 0))
                cr, wr = [], []
                for u in U:
                    eq = e[mm].copy()
                    if lsb_um is None:
                        eq[:, 0] = qoff(e[mm, 0], nb, 16.0, u)
                    else:
                        a, s = np.minimum(np.abs(e[mm, 0]), 16.0 * (1 - 1e-12)), np.sign(e[mm, 0])
                        v = np.empty_like(a)
                        for lo, hi, l in zip(edges[:-1], edges[1:], lsbs):
                            q = (a >= lo) & (a < hi)
                            v[q] = lo + (np.clip(np.floor((a[q] - lo) / l - u), -1, None) + 0.5 + u) * l
                        eq[:, 0] = s * v
                    c, w = P.widths(P.resid(eq, T[mm], 0))
                    cr.append(c / c0 - 1)
                    wr.append(w / w0 - 1)
                row[sn] = {"core_rel": float(np.mean(cr)), "core_sd": float(np.std(cr)), "w95_rel": float(np.mean(wr)), "n": int(mm.sum())}
            out[name] = row
        res["d0_codes"][en] = out
    json.dump(res, open(os.path.join(P.OUT, "params2.json"), "w"), indent=1, default=float)
    print("written", os.path.join(P.OUT, "params2.json"))


if __name__ == "__main__":
    main()
