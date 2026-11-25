"""The pre-declared recipe check (validation tracks only): Huber delta 1 and 8 against 2, separate network (32, 16),
seed 1, float. Score = sum over the five parameters and the three categories of core(corrected) / core(fit) on the
validation tracks (TTbar 8 + H->tautau 4). A delta is adopted only if it lowers the score by more than 1 %.

  python -B reg_recipe.py -> OUTR/recipe_check_A.json (the amended form; the first check, before the amendments: recipe_check.json)
"""
from __future__ import annotations

import json
import os

import numpy as np

import reg_data as RD
from reg_eval import classes, resid


def main():
    B = RD.load_brgbl(("fit", "truth", "_role"))
    out = {}
    for hb in ("2", "1", "8"):
        P = np.load(os.path.join(RD.OUTR, "models", f"brgbl_sep_h32x16_ang1_hub{hb}_A_seed1", "preds.npz"))
        va = P["va"]
        assert (B["_role"][va] == "val").all()
        fit, truth = B["fit"][va], B["truth"][va]
        cls = classes(truth)
        rf, rc = resid(fit, truth), resid(fit + P["float_va"] / RD.UNIT, truth)
        ratio = {}
        for c in ("prompt", "b/c daughters", "displaced"):
            m = cls[c]
            q = lambda r: (np.quantile(r, 0.84, axis=0) - np.quantile(r, 0.16, axis=0)) / 2     # noqa: E731
            ratio[c] = (q(rc[m]) / q(rf[m])).tolist()
        out[f"delta {hb}"] = {"score": float(sum(sum(v) for v in ratio.values())), "core ratio per category (d0, z0, 1/R, phi0, tanL)": ratio}
    s2 = out["delta 2"]["score"]
    best = min(out, key=lambda k: out[k]["score"])
    out["adopted"] = best if out[best]["score"] < s2 * 0.99 else "delta 2"
    json.dump(out, open(os.path.join(RD.OUTR, "recipe_check_A.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
