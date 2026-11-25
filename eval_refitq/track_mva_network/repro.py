"""Step 1: reproduce the tree baselines' evaluation exactly, from the stored models, before training anything.

  python repro.py --scen AAAA          -> OUT/repro_<scen>.json

Six track-quality MVAs (final list, four angle variants): re-predict the stored boosters (booster_<window>.json) on this
study's own inputs and compare with the stored test margins; then the tree report's metrics from the stored margins,
compared with report_final/results.json (every metric, value and bootstrap error).
Start-radius MVA (cumulative form; the final list's four variants and the present inputs): re-predict the stored
booster at the test tracks' thresholds (final list only: the present inputs are not rebuilt here) and compare with the
stored curves; the test loss and key figures from the stored curves, compared with start_report_final.
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import evalcore as EC
import snet

VARIANTS = ("none", "alpha", "beta", "alpha_beta")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--variants", default="none,alpha,beta,alpha_beta")
    a = ap.parse_args()
    s = a.scen
    import xgboost as xgb
    T = snet.load_cache(s, keep_all_variants=True)
    E = EC.Eval(s, T)
    rep = json.load(open(snet.TREES / "report_final" / "results.json"))["models"]
    srep = json.load(open(snet.TREES / "start_report_final" / "start_results.json"))["models"]
    out = {"six": {}, "start": {}}
    worst_metric = 0.0
    variants = tuple(a.variants.split(","))
    for v in variants:
        m = f"final_{v}_{s}"
        X = T[f"X_{v}"]
        rec = json.load(open(snet.TREES / "models" / m / "record.json"))
        assert rec["inputs"] == list(T[f"names_{v}"]), "input names differ from the tree model's"
        for wn in snet.WINDOWS:
            ite = E.window_test(wn)
            b = xgb.Booster()
            b.load_model(str(snet.TREES / "models" / m / f"booster_{wn}.json"))
            Fnew = b.predict(xgb.DMatrix(X[ite]), output_margin=True)
            Fst = np.load(snet.TREES / "models" / m / f"test_{s}_{v}_{wn}.npy")
            d_pred = float(np.max(np.abs(Fnew.astype(np.float32) - Fst)))
            M = E.six_metrics(wn, Fst)
            ref = rep[f"{m}|{s}|{v}|{wn}"]
            dm = {k: [abs(EC.val_err(M[k])[0] - ref[k][0]), abs(EC.val_err(M[k])[1] - ref[k][1])]
                  for k in ref if k != "n_clean_by_d0"}
            worst = max(max(x) for x in dm.values())
            worst_metric = max(worst_metric, worst)
            out["six"][f"{m}|{wn}"] = {"max_abs_margin_diff_repredicted_vs_stored": d_pred, "n_test": int(len(ite)),
                                       "max_abs_metric_diff_vs_report": worst,
                                       "info": {h: EC.val_err(M[f"{h}/info"]) for h in snet.HEADS},
                                       "auc": EC.val_err(M["clean/auc"]), "eff10": EC.val_err(M["clean/eff_at_10pct_fake"])}
            snet.log(m, wn, f"re-predicted vs stored margins {d_pred:.2e}", f"metrics vs report {worst:.2e}")
    import standard_retrain_start as SRS
    for m, v in [(f"start_final_{v}_{s}", v) for v in variants] + [(f"start_present_{s}", "present")]:
        d = snet.TREES / "start_models" / m
        S = np.load(d / f"test_{s}_{v}_cumulative_S.npy")
        S1 = np.load(d / f"test_{s}_{v}_cumulative_S1.npy")
        e = {}
        if v != "present":
            b = xgb.Booster()
            b.load_model(str(d / "booster_cumulative.json"))

            class Inp:                                  # standard_retrain_start.Inputs, final list
                track, slots, radii = T[f"X_{v}"], None, T["x_radii"]
                threshold_X = SRS.Inputs.threshold_X
            Snew, S1new = SRS.cum_predict(b, T, Inp(), E.s_te)
            e["max_abs_curve_diff_repredicted_vs_stored"] = float(np.nanmax(np.abs(Snew.astype(np.float32) - S)))
            e["max_abs_S1_diff"] = float(np.max(np.abs(S1new.astype(np.float32) - S1)))
        M = E.start_metrics(S, S1)
        ref = srep[f"{m}|{s}|{v}|cumulative"]
        e["max_abs_metric_diff_vs_report"] = max(max(abs(EC.val_err(M[k])[0] - ref[k][0]), abs(EC.val_err(M[k])[1] - ref[k][1]))
                                                 for k in ref)
        e["loss"] = EC.val_err(M["loss"])
        worst_metric = max(worst_metric, e["max_abs_metric_diff_vs_report"])
        out["start"][m] = e
        snet.log(m, e)
    out["worst_metric_diff"] = worst_metric
    json.dump(out, open(snet.OUT / f"repro_{s}.json", "w"), indent=1)
    snet.log("worst metric difference against the tree reports", worst_metric)


if __name__ == "__main__":
    main()
