"""Headline tables of the reported chain after the physicist's ruling of 2026-11-24: plain broken-line step 1 and
broken-line final fit (ladder-bit tables, no disc bits), slots 8/4/8/4, threshold 0.1, price 100; the
regression-fitted step 1 as the comparison line.     DRB_SPLIT=mixed python -B fu7.py
Reads eval/fu5_est_<ranker>_1full.npz (top choice, inner 2 x 2, inner 3 x 3) and eval/fu5_est_<ranker>_0.npz.
"""
import json
import os

import numpy as np

import drb
import fitc
from build_table import disk_guard
from fu3 import DI, HF, PR
from fu4 import cat

disk_guard()
D = {"TTbar": fitc.load_role(drb.SPLIT["test"], []), "H->tautau": fitc.load_role(drb.SPLIT["test_htt"], [])}
D["combined"] = cat(D["TTbar"], D["H->tautau"])
n1 = len(D["TTbar"]["ot"])
part = {"TTbar": slice(0, n1), "H->tautau": slice(n1, None), "combined": slice(None)}
out = {}
for s_, sl in part.items():
    est = {"seedlessRefit": D[s_]["refit"][:, :5].copy()}
    pairs = []
    for r in ("rkmx_out_d3_n20c", "rkmx_out_d4_n50c"):
        Z = np.load(os.path.join(drb.OUT, "eval", f"fu5_est_{r}_1full.npz"))
        Z0 = np.load(os.path.join(drb.OUT, "eval", f"fu5_est_{r}_0.npz"))
        for vn, key in (("top choice", "top"), ("inner 2 x 2", "x22"), ("inner 3 x 3, price 100", "p100")):
            est[f"{r} | broken-line step 1 | {vn}"] = Z[key][sl]
        for vn, key in (("top choice", "top"), ("inner 3 x 3, price 100", "p100")):
            est[f"{r} | regression-fitted step 1 (comparison) | {vn}"] = Z0[key][sl]
            pairs.append((f"{r} | broken-line step 1 | {vn}", f"{r} | regression-fitted step 1 (comparison) | {vn}"))
    res = fitc.evaluate(D[s_], est, 200, pairs=pairs)
    out[s_] = res
    print("#####", s_)
    for n in est:
        d, z = res["d0"][n], res["z0"][n]
        x = d[HF]
        vs = (f" | d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[PR]['core_minus_vs']:+.1f}±{z[PR]['core_minus_vs_err']:.1f} "
              f"displ {d[DI]['core_minus_vs']:+.0f}±{d[DI]['core_minus_vs_err']:.0f}") if "vs" in x else ""
        print(f"  {n:70s} {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) z0 {z[PR]['core']:5.1f}±{z[PR]['core_err']:3.1f} ({z[PR]['w95']:4.0f}) "
              f"displ {d[DI]['core']:4.0f}±{d[DI]['core_err']:3.0f} ({d[DI]['w95']:5.0f}) pd0 {d[PR]['core']:4.1f}±{d[PR]['core_err']:.1f}{vs}")
json.dump(out, open(os.path.join(drb.OUT, "eval", "fu7_reported_chain.json"), "w"), indent=1)
