"""Diagnostic: is the d0 correction a measurement or a learned beam-line prior? (the parameter-regression lesson)

  python -B diag_d0.py [--net PREFIX]   -> out/diag_d0.json

1. Which inputs the d0-correction forest uses (gain).
2. Can the inputs predict the fit's own d0 value? A forest (100 x 3) regressing d0_fit [um] from the common list,
   R^2 on validation tracks; also with input blocks left out. If they can, a correction can apply the population's
   prior (shrink d0 toward 0) without a d0 input.
3. Per truth class (test TTbar 9, 10): the slope of the correction against d0_fit, and the pull toward zero: median of
   (estimate - true d0) x sign(true d0) for b/c daughters and displaced tracks with |true d0| > 100 um.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--net", default="net_low_s1500_dist0_OT")
    ap.add_argument("--stage", default="qat8")
    a = ap.parse_args()
    import xgboost as xgb
    import evaluate as E
    z = np.load(os.path.join(C.OUT, C.FEAT))
    Z = {k: z[k] for k in z.files}
    names = list(Z["names"])
    role = Z["role"]
    tr, va, te = role == 0, role == 1, role == 2
    out = {}
    b = xgb.Booster()
    b.load_model(os.path.join(C.OUT, "trees", f"corr_d0_d3_n100_{C.TAG}", "best.json"))
    g = b.get_score(importance_type="total_gain")
    tot = sum(g.values())
    out["corr_d0_forest_gain_share_top20"] = sorted(((names[int(k[1:])], v / tot) for k, v in g.items()),
                                                    key=lambda x: -x[1])[:20]
    d0fit = Z["fit"][:, 0] * 1e4
    y = np.clip(d0fit, -5000, 5000)
    blocks = {"all": names,
              "no per-surface u": [n for n in names if not n.endswith("_u")],
              "no per-surface u, v": [n for n in names if not (n.endswith("_u") or n.endswith("_v"))],
              "no per-surface u, v, bend, dbend": [n for n in names if not n.endswith(("_u", "_v", "_bend", "_dbend"))],
              "only per-surface u + present": [n for n in names if n.endswith(("_u", "_present"))],
              "only per-surface bend, dbend + present + rinv": [n for n in names if n.endswith(("_bend", "_dbend", "_present"))] + ["rinv"]}
    out["predict_d0_fit_R2_val"] = {}
    for bn, cols in blocks.items():
        J = [names.index(c) for c in cols]
        bb = xgb.train({"tree_method": "hist", "max_depth": 3, "eta": 0.1, "nthread": 3, "seed": 0},
                       xgb.DMatrix(Z["X"][tr][:, J], label=y[tr]), num_boost_round=100)
        p = bb.predict(xgb.DMatrix(Z["X"][va][:, J]))
        out["predict_d0_fit_R2_val"][bn] = float(1 - np.mean((p - y[va]) ** 2) / np.var(y[va]))
        C.log("R2", bn, out["predict_d0_fit_R2_val"][bn])
    # slopes and pulls on test
    ch = E.choose(a.net, a.stage)
    pr = E.net_preds(ch, a.stage, len(role))
    corr_net = pr["CORR"][:, ch["rec"]["corrections"].index("d0")]
    corr_tree = np.load(os.path.join(C.OUT, "trees", f"corr_d0_d3_n100_{C.TAG}", "pred.npz"))["F"]
    true = Z["truth"][:, 0] * 1e4
    cls = {"prompt": Z["cls_reg"][:, 0], "b/c daughters": Z["cls_reg"][:, 1], "displaced": Z["cls_reg"][:, 2]}
    out["test"] = {}
    for cn, cm in cls.items():
        m = te & cm & np.isfinite(true)
        e = {"n": int(m.sum())}
        for mn, cc in (("network", corr_net), ("trees", corr_tree)):
            A = np.column_stack([d0fit[m], np.ones(m.sum())])
            sl = np.linalg.lstsq(A, cc[m], rcond=None)[0]
            e[f"{mn}: slope of correction on d0_fit"] = float(sl[0])
            e[f"{mn}: corr(correction, d0_fit)"] = float(np.corrcoef(cc[m], d0fit[m])[0, 1])
        big = m & (np.abs(true) > 100)
        s = np.sign(true[big])
        e["n |true d0| > 100 um"] = int(big.sum())
        e["pull toward zero (median of (est - true) x sign(true)), fit"] = float(np.median((d0fit[big] - true[big]) * s))
        e["pull toward zero, network"] = float(np.median((d0fit[big] + corr_net[big] - true[big]) * s))
        e["pull toward zero, trees"] = float(np.median((d0fit[big] + corr_tree[big] - true[big]) * s))
        e["median |d0_fit| / median |corrected|, network"] = float(np.median(np.abs(d0fit[m])) / np.median(np.abs(d0fit[m] + corr_net[m])))
        out["test"][cn] = e
    json.dump(out, open(os.path.join(C.OUT, "diag_d0.json"), "w"), indent=1)
    C.log(json.dumps(out)[:4000])


if __name__ == "__main__":
    main()
