"""The clean MVA alone as smaller trees on the common list: the tree study's recipe, sizes scanned downward.

  python cleantrees.py --scen AAAA [--dry] -> OUT/cleantrees_<scen>/{record.json, test_<shape>_<window>.npy}

Recipe (standard_retrain / retrain_heads, clean output only): XGBoost hist, learning rate 0.1, the clean logistic
objective of joint_heads (gradient p - y, Hessian max(p (1 - p), 0.01)), base margin the window's constant; per window
(|refit d0| <= / > 0.02 cm); 20 trials: trial 0 deterministic, trials 1-19 subsample 0.8 and colsample_bynode 0.8 with
seed = trial; the best trial by validation information of the clean output. Shapes: 100, 50, 25 trees at depth 3 and 2.
Check: 100 trees of depth 3, trial 0, must give the tree study's own trial-0 validation information of its clean head
(the joint fit at lambda = 0 is the independent fit, joint_heads' identity).
"""
from __future__ import annotations

import argparse
import json
import os
import re

import numpy as np

import snet

SHAPES = [(100, 3), (50, 3), (25, 3), (100, 2), (50, 2), (25, 2)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--eta-scaled", action="store_true", help="learning rate 0.1 x 100 / trees (a smaller model trained to the same total step)")
    ap.add_argument("--shapes", default="", help="trees x depth list, e.g. 200x3,100x4 (default: the downward scan)")
    ap.add_argument("--extra", default="", help="npz (netfeatures.py) whose 'X' columns are added to the inputs (stacking)")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    import xgboost as xgb
    C, J, SR, SRS, D = snet.tree_modules()
    s = a.scen
    T = snet.load_cache(s)
    X = T["X_alpha_beta"]
    if a.extra:                                  # stacking: the network's outputs / hidden layer as extra inputs
        Xe = np.load(a.extra)
        assert Xe["X"].shape[0] == len(X)
        X = np.column_stack([X, Xe["X"]]).astype(np.float32)
    y, R, _, W, P = SR.scenario_problem(T)
    out = snet.OUT / f"cleantrees_{s}{'_eta' if a.eta_scaled else ''}{('_' + a.tag) if a.tag else ''}{'_dry' if a.dry else ''}"
    out.mkdir(parents=True, exist_ok=True)
    rec_tree = json.load(open(snet.TREES / "models" / f"final_alpha_beta_{s}" / "record.json"))
    shapes = SHAPES[:1] if a.dry else ([x for x in SHAPES if x[0] < 100] if a.eta_scaled else SHAPES)
    if a.shapes:
        shapes = [tuple(int(v) for v in x.split("x")) for x in a.shapes.split(",")]
        shapes = shapes[:1] if a.dry else shapes
    trials = 2 if a.dry else a.trials
    rec = {"recipe": "clean output alone; tree study recipe", "extra": a.extra, "n_inputs": int(X.shape[1]), "shapes": {}}
    for rounds, depth in shapes:
        key = f"t{rounds}_d{depth}"
        rec["shapes"][key] = {}
        for wn in snet.WINDOWS:
            Pw = P[wn]
            itr = np.flatnonzero(W[wn] & ~T["_test"] & ~T["_val"])
            iva = np.flatnonzero(W[wn] & T["_val"])
            ite = np.flatnonzero(W[wn] & T["_test"])
            yt = y[itr]
            dm = xgb.DMatrix(X[itr], label=yt, base_margin=np.full(len(itr), Pw.base[0]))

            def obj(pred, _d):
                p = 1.0 / (1.0 + np.exp(-pred))
                return p - yt, np.maximum(p * (1 - p), J.CLEAN_H_FLOOR)
            best, bscore, ttrials = None, -np.inf, {}
            for t in range(trials):
                par = {"tree_method": "hist", "max_depth": depth, "eta": 0.1 * (100 / rounds if a.eta_scaled else 1), "nthread": 3, "seed": t,
                       **({"subsample": 0.8, "colsample_bynode": 0.8} if t else {})}
                b = xgb.train(par, dm, num_boost_round=rounds, obj=obj)
                fv = b.predict(xgb.DMatrix(X[iva], base_margin=np.full(len(iva), Pw.base[0])), output_margin=True)
                F = np.tile(Pw.base, (len(iva), 1))
                F[:, 0] = fv
                iv = float(Pw.info(F, iva)[0])
                ttrials[t] = iv
                if iv > bscore:
                    best, bscore = t, iv
                    ft = b.predict(xgb.DMatrix(X[ite], base_margin=np.full(len(ite), Pw.base[0])), output_margin=True)
                    np.save(out / f"test_{key}_{wn}.npy", ft.astype(np.float32))
                    d = b.get_dump(dump_format="text")
                    nodes = {"trees": len(d), "comparators": int(sum(len(re.findall(r"\[f\d+<", x)) for x in d))}
            e = {"best_trial": best, "val_info": bscore, "trials_val_info": ttrials, **nodes}
            if (rounds, depth) == (100, 3):
                e["tree_study_trial0_val_info"] = rec_tree["windows"][wn]["trials"]["0"]["info_val"][0]
                e["this_trial0_val_info"] = ttrials[0]
            rec["shapes"][key][wn] = e
            snet.log(s, key, wn, "best", best, f"val {bscore:.5f}", nodes, {k: v for k, v in e.items() if "trial0" in k})
    json.dump(rec, open(out / "record.json.tmp", "w"), indent=1)
    os.replace(out / "record.json.tmp", out / "record.json")


if __name__ == "__main__":
    main()
