"""Item 1 of the final-tables step: inner {best, empty} x {best, empty} (4 fits, allows no cluster) next to the top
choice, the inner 2 x 2 and the inner 3 x 3 on the reported chain (broken-line step 1 and final fit, slots 8/4/8/4,
threshold 0.1, price 100).     DRB_SPLIT=mixed python -B fu8.py
Reads eval/fu5_est_<ranker>_1fullbe.npz and eval/fu5_info_<ranker>_1fullbe.json.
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
V = (("top choice", "top"), ("inner 2 x 2", "x22"), ("inner best/empty 2 x 2, price 100", "be"), ("inner 3 x 3, price 100", "p100"))
out = {}
for s_, sl in part.items():
    est = {"seedlessRefit": D[s_]["refit"][:, :5].copy()}
    pairs, info = [], {}
    for r in ("rkmx_out_d3_n20c", "rkmx_out_d4_n50c"):
        Z = np.load(os.path.join(drb.OUT, "eval", f"fu5_est_{r}_1fullbe.npz"))
        I = json.load(open(os.path.join(drb.OUT, "eval", f"fu5_info_{r}_1fullbe.json")))
        for vn, key in V:
            est[f"{r} | {vn}"] = Z[key][sl]
            info[f"{r} | {vn}"] = I.get(f"{s_}|{vn}", {})
        pairs += [(f"{r} | inner best/empty 2 x 2, price 100", f"{r} | top choice"),
                  (f"{r} | inner 3 x 3, price 100", f"{r} | inner best/empty 2 x 2, price 100")]
    res = fitc.evaluate(D[s_], est, 200, pairs=pairs)
    out[s_] = {"results": res, "info": info}
    print("#####", s_)
    for n in est:
        d, z = res["d0"][n], res["z0"][n]
        x = d[HF]
        i = info.get(n, {})
        vs = (f" | vs {x['vs'].split(' | ')[1][:12]}: d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[PR]['core_minus_vs']:+.1f}±"
              f"{z[PR]['core_minus_vs_err']:.1f} displ {d[DI]['core_minus_vs']:+.0f}±{d[DI]['core_minus_vs_err']:.0f}") if "vs" in x else ""
        ex = (f" | IL1 own {i.get('own_kept_IL1', float('nan')):.3f} wrong-left-out {i.get('wrong_offer_left_empty_IL1', float('nan')):.3f} "
              f"own-dropped {i.get('own_top_choice_dropped_IL1', float('nan')):.4f}") if i else ""
        print(f"  {n:52s} {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) z0 {z[PR]['core']:5.1f}±{z[PR]['core_err']:3.1f} ({z[PR]['w95']:4.0f}) "
              f"displ {d[DI]['core']:4.0f}±{d[DI]['core_err']:3.0f} pd0 {d[PR]['core']:4.1f}{ex}{vs}")
json.dump(out, open(os.path.join(drb.OUT, "eval", "fu8_best_empty.json"), "w"), indent=1)
