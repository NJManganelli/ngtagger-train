"""The trees' outputs on every track (the distillation targets), checked against their stored test outputs.

  python teacher.py --scen AAAA -> OUT/cache/<scen>_teacher.npz
Six track-quality MVAs: final_alpha_beta_<scen> (the common list), each track through its window's booster (margins:
logit P(clean), log sigma_hat). Start-radius MVA: start_present_<scen> (its former inputs, which include the d0 pair),
the cumulative curve at every threshold of every track and at the first crossing (standard_retrain_start.cum_predict).
"""
from __future__ import annotations

import argparse
import os

import numpy as np

import snet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    s = a.scen
    import xgboost as xgb
    C, J, SR, SRS, D = snet.tree_modules()
    T = snet.load_slim(s, variants=("alpha_beta",), extras=True)
    X = T["X_alpha_beta"]
    win = np.abs(T["r_d0"]) > SR.D0_SPLIT
    F = np.zeros((len(X), 6), np.float32)
    checks = {}
    te = np.flatnonzero(T["_test"])
    for wn, m in (("prompt", ~win), ("displaced", win)):
        b = xgb.Booster()
        b.load_model(str(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"booster_{wn}.json"))
        idx = np.flatnonzero(m)
        F[idx] = b.predict(xgb.DMatrix(X[idx]), output_margin=True)
        st = np.load(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"test_{s}_alpha_beta_{wn}.npy")
        checks[wn] = float(np.max(np.abs(F[np.flatnonzero(m & T["_test"])] - st)))
    T["x_present_track"] = np.column_stack([T["X38"], T["x_absd0"], T["x_sig"]]).astype(np.float32)   # standard_retrain_start.load
    T["x_slots"] = T["slots"]
    b = xgb.Booster()
    b.load_model(str(snet.TREES / "start_models" / f"start_present_{s}" / "booster_cumulative.json"))

    class Inp:
        track, slots, radii = T["x_present_track"], T["x_slots"], T["x_radii"]
        threshold_X = SRS.Inputs.threshold_X
    S, S1 = np.full(T["x_R"].shape, np.nan, np.float32), np.zeros(len(X), np.float32)
    for i in range(0, len(X), 20000):
        idx = np.arange(i, min(i + 20000, len(X)))
        a_, b_ = SRS.cum_predict(b, T, Inp(), idx)
        S[idx], S1[idx] = a_, b_
    st = np.load(snet.TREES / "start_models" / f"start_present_{s}" / f"test_{s}_present_cumulative_S.npy")
    checks["start_curve"] = float(np.nanmax(np.abs(S[te] - st)))
    checks["start_S1"] = float(np.max(np.abs(S1[te] - np.load(snet.TREES / "start_models" / f"start_present_{s}" / f"test_{s}_present_cumulative_S1.npy"))))
    p = snet.CACHE / f"{s}_teacher.npz"
    np.savez_compressed(str(p) + ".tmp.npz", F=F, S=S, S1=S1)
    os.replace(str(p) + ".tmp.npz", p)
    snet.log("teacher written", p, "max |teacher - stored test outputs|:", checks)


if __name__ == "__main__":
    main()
