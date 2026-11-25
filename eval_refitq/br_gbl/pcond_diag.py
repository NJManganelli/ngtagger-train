"""Diagnostic after the test quote (no choice is made from it): what the conditional price does to b/c-hadron
daughters and to displaced tracks, on the validation and the test sets.   DRB_SPLIT=mixed python -B pcond_diag.py
"""
import json
import os

import numpy as np

import drb
from check_slots import classes
from pricecond import EV, PHI, SUF, choose_general, displacement, load_combos

HF, PR, DI = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
LINES = {"rkmx_out_d4_n50c": [(10.0, 4.0), (5.0, 9.21)], "rkmx_out_d3_n50c": [(8.0, 4.0), (6.0, 4.0)]}
out = {}
for R, lines in LINES.items():
    for set_ in ("val", "test"):
        D, cands, tops, S1, n1 = load_combos(R, set_)
        z = displacement(S1)
        cl = classes(D["truth"])
        rprod = np.nan_to_num(D["truth"][:, 9], nan=0.0)
        own1 = D["has_own"][:, 0] & D["B|O"][:, 0] & (D["B|s1"][:, 0] >= 0.1)      # own cluster offered as the IL1 top choice
        res = {}
        ref = choose_general(cands, PHI)
        for lab, pr in [("price 100", PHI), ("price 16", 16.0)] + [(f"cut {c:g}, low price {p:g}", np.where(z >= c, p, PHI)) for c, p in lines]:
            k, d, chi2, nc, O, used = choose_general(cands, pr)
            e = (D["ot"] + d)[:, 0] - D["truth"][:, 2]
            r = {}
            for cn, m in (("b/c", cl[HF]), ("displaced", cl[DI]), ("prompt", cl[PR])):
                r[cn] = {"n": int(m.sum()),
                         "own IL1 top choice dropped": float((~used[m & own1, 0]).mean()),
                         "d0 core um": float(drb.core(e[m]) * 1e4),
                         "changed choice vs price 100": float((k[m] != ref[0][m]).mean())}
            r["b/c with production radius > 1 mm (share)"] = float((cl[HF] & (rprod > 0.1)).sum() / cl[HF].sum())
            res[lab] = r
        res["flagged share at the first cut"] = {cn: float((z >= lines[0][0])[m].mean()) for cn, m in (("b/c", cl[HF]), ("displaced", cl[DI]), ("prompt", cl[PR]))}
        out[f"{R} | {set_}"] = res
        print("#####", R, set_, json.dumps(res["flagged share at the first cut"]))
        for lab, r in res.items():
            if lab.startswith("flagged"):
                continue
            print(f"  {lab:28s}", " | ".join(f"{cn}: own IL1 dropped {v['own IL1 top choice dropped']:.3f}, d0 core {v['d0 core um']:.1f}, changed {v['changed choice vs price 100']:.3f}"
                                            for cn, v in r.items() if isinstance(v, dict)), "| b/c with r > 1 mm", round(r["b/c with production radius > 1 mm (share)"], 3))
json.dump(out, open(os.path.join(EV, f"pcond_diag{SUF}.json"), "w"), indent=1)
