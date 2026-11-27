"""The per-stage closure reference of the line "port" for the CMSSW port (doc-archive/br-gbl/CMSSW_PORT_PLAN.md, section
4c), and the check of the exported conifer forests against XGBoost.

  python -B portdump.py [--file ttbar:5]

Runs stage 1 again from the nano with the candidates kept, checks it against the line's fetch cache, runs stages 3-8 as
fixchain.run_file does (its keep hook) and writes, outside any repository,
/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref/<sample>_f<NN>_port.npz:
  per track (axis 0 in the line's order): run, lumi, event, entry, track index in the event, the OT parameters (d0, z0,
    1/R, phi0, tanL), pT, eta, the z0 class; stage 1: cross, nwin, chosen outer cluster (oC, oS), pair type and score;
    stages 3-4: step-1 correction, chi2, outer clusters, the 2 removal chi2, fired, removed surface, projection
    correction, its chi2 and outer clusters; stage 5: cross2, nwin2; stage 7: the 27 combinations' chi2, skips and
    corrections, the winner, the final correction and chi2, the kept clusters' cluster-table indices;
  per candidate (flat, with its track): stage 1 outer slots (IL3 5, IL4 3, ID3 4, ID4 4) and the slot-0 cluster of every
    surface (cluster-table index, rank, u, v, dct, dph, r, z, single-scorer score); the pair ranker's rows (members as
    cluster-table indices, -1 none, -2 not crossed) and scores; stage 5-6 inner slots (cluster-table index, rank, u, v,
    dct, dph against the projection, u, v against the OT helix, r, z, inner score).
The forest check (export/brgbl/v1/.../*.json against the boosters on this file's rows) goes to eval/forest_check.json:
conifer's C++ evaluation at float (BDT<float, float>: float32 thresholds and leaves, accumulated in float32 in tree
order) against XGBoost's margin, reported: the largest differences and the decisions that flip at the thresholds.
Truth is not read beyond what the line's stage-1 already carries for its own labels.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/br_gbl_port"))
import export_cmssw as EX         # noqa: E402  (fixchain and the line's tables)

import numpy as np                # noqa: E402
import xgboost as xgb             # noqa: E402

FX, AC, drb, partb = EX.FX, EX.AC, EX.drb, EX.partb
FP, rank = FX.FP, FX.rank
OUTD = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref"
EVALD = os.path.join(EX.BASE, "eval")


def conifer_margin(model, X):
    """conifer.h at BDT<float, float>: float32 compare x < threshold (splitting_convention '<'), float32 leaves summed in
    tree order from the float32 init."""
    X = np.asarray(X, np.float32)
    acc = np.full(len(X), np.float32(model["init_predict"][0]), np.float32)
    rows = np.arange(len(X))
    for t in model["trees"]:
        t = t[0]
        f, th = np.array(t["feature"]), np.array(t["threshold"], np.float32)
        val, L, R = np.array(t["value"], np.float32), np.array(t["children_left"]), np.array(t["children_right"])
        node = np.zeros(len(X), np.int64)
        for _ in range(model["max_depth"] + 1):
            ff = f[node]
            leaf = ff < 0
            go = X[rows, np.maximum(ff, 0)] < th[node]
            node = np.where(leaf, node, np.where(go, L[node], R[node]))
        acc = (acc + val[node]).astype(np.float32)
    return acc


def check_forest(name, model_path, X, thr):
    m = json.load(open(os.path.join(EX.OUT, f"{EX.PREFIX}_{name}.json")))
    bst = xgb.Booster(model_file=model_path)
    bst.set_param({"nthread": 3})
    ref = bst.predict(xgb.DMatrix(X), output_margin=True).astype(np.float64)
    got = conifer_margin(m, X).astype(np.float64)
    d = np.abs(got - ref)
    lt = np.log(thr / (1 - thr))
    flips = int(((got >= lt) != (ref >= lt)).sum())
    near = int((np.abs(ref - lt) < 1e-5).sum())
    return {"rows": int(len(X)), "max_abs": float(d.max()) if len(d) else 0.0,
            "max_rel_1e-5_form": float((d / np.maximum(1.0, np.abs(ref))).max()) if len(d) else 0.0,
            "decision flips at the threshold": flips, "rows within 1e-5 of the threshold": near,
            "pass": bool(len(d) == 0 or (d / np.maximum(1.0, np.abs(ref))).max() <= 1e-5)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="ttbar:5")
    a = ap.parse_args()
    FX.guard_disk()
    sample, f = a.file.split(":")
    f = int(f)
    assert not FX.BC.forbidden(sample, f)
    cfg, S = EX.load_line()
    M, T, T1 = S["T"].M, S["T"], S["T1"]
    W0, Wn, models = FX._new99()
    pair_path, _ = FX.pair_files("4x4")
    pair = FX.pair_model("4x4")
    pbst = pair[0]
    out1, c = FX.fetch_file(sample, f, models, W0, FX.OCAP_FINAL, 0.99, keep_c=True, Wout=Wn, pair=pair, read=FX.READ_FINAL)
    cache = np.load(os.path.join(FX.CACHE, f"fetch_{cfg['fetch']}_{FX.tagf(sample, f)}.npz"))
    same = {k: bool(np.array_equal(out1[k], cache[k], equal_nan=True)) for k in ("cross", "nwin", "oU", "oV", "oS", "oC", "pair_score")}
    assert all(same.values()), same
    # stages 3-8 as the line runs them
    imodels = FX.inner_models()
    partb.SUF = "_g"
    W = json.load(open(EX.NARROWED))
    K = {}
    out, _, info = FX.run_file(sample, f, cfg, M, T, T1, imodels, W, keep=K)
    ref = np.load(os.path.join(EX.LINE_DIR, f"{FX.tagf(sample, f)}.npz"))
    same_line = {k: bool(np.array_equal(out[k], ref[k], equal_nan=True)) for k in ("fit", "kept_comb", "cidx", "U", "V")}
    assert all(same_line.values()), same_line
    D, X, Ic, st4 = K["D"], K["X"], K["Ic"], K["stage4"]
    n = len(D["ot"])
    # stage-1 candidates: outer kept-nearest slots and every surface's slot 0
    keep1 = c["rank"] == 0
    for si, kk in ((2, FX.OCAP_FINAL[2]), (3, FX.OCAP_FINAL[3]), (6, FX.PAIR_KINDS["4x4"][6]), (7, FX.PAIR_KINDS["4x4"][7])):
        keep1 |= (c["sidx"] == si) & (c["rank"] < kk)
    R, ptype, _ = FP.pair_rows_k(c, FX.PAIR_KINDS["4x4"], (1,))
    pscore = pbst.inplace_predict(FP.pair_features(c, R)) if len(R["trk"]) else np.zeros(0, np.float32)
    mem = lambda x: np.where(x >= 0, c["cidx"][np.maximum(x, 0)], x).astype(np.int32)      # noqa: E731
    zcls = S["zc"](D)
    dump = {
        "run": out["run"], "lumi": out["lumi"], "event": out["event"], "entry": D["ids"][:, 1].astype(np.int64),
        "track": D["ids"][:, 2].astype(np.int32), "ot": D["ot"], "pt": D["ids"][:, 3], "eta": D["ids"][:, 4], "z0_class": zcls.astype(np.int8),
        "cross": out1["cross"], "nwin": out1["nwin"], "oC": out1["oC"], "oS": out1["oS"], "pair_type": out1["pair_type"],
        "pair_score": out1["pair_score"],
        "s1_trk": c["trk"][keep1], "s1_sidx": c["sidx"][keep1], "s1_rank": c["rank"][keep1], "s1_cidx": c["cidx"][keep1],
        "s1_feat": c["feat"][keep1], "s1_rz": c["rz"][keep1], "s1_score": c["score"][keep1],
        "pr_trk": R["trk"].astype(np.int32), "pr_a": mem(R["a"]), "pr_b": mem(R["b"]), "pr_score": pscore,
        "st1_d": st4["d1"], "st1_chi2": st4["chi1"], "st1_nouter": st4["nout"], "st4_removal_chi2": st4["stat"],
        "st4_fired": st4["fired"], "st4_surface": st4["surf"], "proj_d": st4["sub"]["d"], "proj_chi2": st4["sub"]["chi"],
        "proj_nouter": st4["sub"]["n"],
        "s5_trk": X["trk"], "s5_sidx": X["sidx"], "s5_rank": X["rank"], "s5_cidx": X["cidx"], "s5_feat": X["feat"],
        "s5_fot": X["fot"], "s5_rz": X["rz"], "s5_score": X["score"], "cross2": X["cross2"], "nwin2": X["nwin2"],
        "s6_top_cidx": Ic["1"]["C"], "s6_top_score": Ic["1"]["S"], "s6_second_cidx": Ic["2"]["C"], "s6_second_score": Ic["2"]["S"],
        "s7_chi2_all": K["allc"][0], "s7_nskip_all": K["allc"][1], "s7_d_all": K["allc"][2], "s7_best": K["best"],
        "final_d": K["d"], "final_chi2": K["chi"], "kept_cidx": out["cidx"], "fit": out["fit"],
    }
    os.makedirs(OUTD, exist_ok=True)
    path = os.path.join(OUTD, f"{FX.tagf(sample, f)}_port.npz")
    np.savez_compressed(path, **dump)
    # the forests
    chk = {}
    for si, nm in ((2, "IL3"), (3, "IL4")):
        k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < FX.OCAP_FINAL[si]))
        chk[f"rank_{nm}"] = check_forest(f"rank_{nm}", os.path.join(FX.CACHE, f"wide99new_{nm}.ubj"), rank.features(c, "out", k), FX.THR)
    chk["pair_ID3ID4"] = check_forest("pair_ID3ID4", pair_path, FP.pair_features(c, R), json.load(open(FX.pair_files("4x4")[1]))["threshold"])
    for si in FX.INNER:
        nm = drb.NAME[drb.SURF[si]]
        k = np.flatnonzero(X["sidx"] == si)
        chk[f"rank_{nm}"] = check_forest(f"rank_{nm}", EX.INNER_MODEL.format(nm), partb.feats2(X, k), FX.THR)
    res = {"file": a.file, "tracks": int(n), "stage-1 equal to the line's fetch cache": same,
           "stages 3-8 equal to the line's output": same_line, "dump": path, "dump bytes": os.path.getsize(path),
           "candidates": {"stage 1": int(keep1.sum()), "pair rows": int(len(R["trk"])), "stage 5": int(len(X["trk"]))},
           "forests": chk, "run_file": info, "made": time.strftime("%Y-%m-%d %H:%M %Z")}
    os.makedirs(EVALD, exist_ok=True)
    json.dump(res, open(os.path.join(EVALD, "forest_check.json"), "w"), indent=1, default=str)
    print(json.dumps(res, default=str), flush=True)


if __name__ == "__main__":
    main()
