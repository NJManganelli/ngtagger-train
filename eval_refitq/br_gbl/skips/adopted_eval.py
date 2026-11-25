"""Evaluation of the adopted chain (SKIPS_IN_THE_FIT.md, section BUILD): the full adopted chain against today's chain, and
the open check (stage 4 by subtraction against the explicit step-1 refit), on the five decision columns; validation
primary, test for reporting. Reads the chain folders and the check files; writes eval/adopted_<set>.json.

  python -B adopted_eval.py --set val|test
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

os.environ.setdefault("DRB_SPLIT", "mixed")
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/br_gbl_skips"))

import numpy as np  # noqa: E402

import combi  # noqa: E402
import drb  # noqa: E402
import fitc  # noqa: E402
import skips  # noqa: E402

CH = "/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl/chain"
ADOPT = os.path.join(CH, "AAAA_none_rkmx_out_d3_n50c_adopted")
TODAY = os.path.join(CH, "AAAA_none_rkmx_out_d3_n50c")
CHECKD = "/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/build"
OUTE = "/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval"
COLS = [("b/c d0", "core"), ("prompt z0", "core"), ("prompt z0", "w95"), ("displaced d0", "core"), ("prompt d0", "core"),
        ("displaced not b/c d0", "core")]
DEC = COLS[:5]
NAMES = {"today": "today: outer top × inner top, second or skip (9, separate sets)",
         "adopted": "adopted: outer check by subtraction + 27 combinations by subtraction",
         "explicit": "adopted, with the outer check by the explicit step-1 refit (the open check)",
         "fs27": "27 combinations by subtraction, no outer check (this study's earlier form)",
         "seedlessRefit": "seedlessRefit"}


def q(x):
    x = x[np.isfinite(x)]
    return [float(v) for v in np.quantile(x, (0.5, 0.95, 0.99))] if len(x) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["val", "test"], required=True)
    ap.add_argument("--nboot", type=int, default=200)
    a = ap.parse_args()
    files = combi.set_files(a.set)
    A = {k: [] for k in ("fit", "truth", "ids", "sample", "ot", "refit", "check_fired", "nouter_proj", "kept_comb", "nskip")}
    Tf, Ef, C = [], [], []
    for s, f in files:
        z = np.load(os.path.join(ADOPT, f"{s}_f{f:02d}.npz"))
        t = np.load(os.path.join(TODAY, f"{s}_f{f:02d}.npz"))
        c = dict(np.load(os.path.join(CHECKD, f"check_{s}_f{f:02d}.npz")))
        assert np.array_equal(z["ids"], t["ids"]), "chains not aligned"
        for k in A:
            A[k].append(z[k])
        Tf.append(t["fit"])
        Ef.append(c["fit_exp"])
        C.append(c)
    A = {k: np.concatenate(v) for k, v in A.items()}
    D = {"truth": A["truth"], "sample": A["sample"].astype(np.int64), "ids": A["ids"], "ot": A["ot"]}
    est = {"today": np.concatenate(Tf), "adopted": A["fit"], "explicit": np.concatenate(Ef), "seedlessRefit": A["refit"][:, :5]}
    # the earlier 27-combination subtraction form (no outer check), for the unfired-track check
    F, fids, _ = combi.load_fs(a.set)
    B = dict(np.load(skips.out_path(f"{a.set}_base.npz")))
    assert np.array_equal(fids, A["ids"][:, :3].astype(np.int32)), "final-fit file not aligned"
    Fc = skips.closed_forms(F, B)["c"]
    est["fs27"] = A["ot"] + combi.pick_keys(Fc, ["00", "02", "20"], combi.FS_IN, 100.0)[2]["d"].astype(np.float64)
    del F, B, Fc
    unf = ~A["check_fired"]
    dd = np.abs(est["adopted"] - est["fs27"])[unf][:, :2] * 1e4
    info = {"tracks": int(len(unf)), "check fired: share of tracks": float(A["check_fired"].mean()),
            "check fired, 2 -> 1 / 1 -> 0 (share of tracks)": [float((A["check_fired"] & (A["nouter_proj"] == 1)).mean()),
                                                                float((A["check_fired"] & (A["nouter_proj"] == 0)).mean())],
            "check not fired: adopted estimate vs the earlier 27-combination subtraction form, share with |d0| or |z0| "
            "differing by > 0.01 um": float((dd.max(1) > 0.01).mean()),
            "check fired: share of tracks whose adopted estimate differs from the explicit-refit form (> 0.01 um in d0 or z0)":
                float((np.abs(est["adopted"] - est["explicit"])[A["check_fired"]][:, :2].max(1) * 1e4 > 0.01).mean())}
    # the open check: projection, candidates, scores (fired tracks)
    pd_ = np.concatenate([c["proj_sub"] - c["proj_exp"] for c in C])
    chk = {"fired tracks": int(len(pd_)),
           "projection |subtraction - explicit|: median / 95 % / 99 %": {nm: q(np.abs(pd_[:, j]) * fitc.SCALE[j]) for j, nm in
                                                                       enumerate(("d0 um", "z0 um", "1/R 1e-5/cm", "phi0 mrad", "tanL 1e-3"))},
           "step-1 chi2 input |difference|: median / 95 % / 99 %": q(np.abs(np.concatenate([c["chi_sub"] - c["chi_exp"] for c in C]))),
           "number of outer clusters equal": float(np.mean(np.concatenate([c["n_sub"] == c["n_exp"] for c in C]))),
           "(track, inner surface) slot lists identical": float(np.mean(np.concatenate([c["lists_identical"] for c in C]))),
           "window counts identical (fired tracks x inner surfaces)": float(np.mean(np.concatenate([c["nwin_identical"].ravel() for c in C]))),
           "crossing decisions identical": float(np.mean(np.concatenate([c["cross_identical"].ravel() for c in C]))),
           "top choice identical": float(np.mean(np.concatenate([c["top_identical"].ravel() for c in C]))),
           "second identical": float(np.mean(np.concatenate([c["second_identical"].ravel() for c in C]))),
           "top-choice |score difference|: median / 95 % / 99 %": q(np.concatenate([c["top_score_absdiff"].ravel() for c in C]))}
    pairs = [("adopted", "explicit"), ("adopted", "fs27")]
    n1 = int((A["sample"] == 0).sum())
    res = {}
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Ds = {k: v[sl] for k, v in D.items()}
        es = {n: e[sl] for n, e in est.items()}
        res[lab] = combi.evaluate2(Ds, es, "today", a.nboot, pairs)
    W = res["combined"]

    def rule(name, ref_key):
        better, worse = [], []
        for met, k in DEC:
            v = W[name][met][ref_key]
            nm = f"{met} {'95 %' if k == 'w95' else 'core'}"
            if v[k] < -2 * v[f"{k}_err"]:
                better.append(nm)
            elif v[k] > 2 * v[f"{k}_err"]:
                worse.append(nm)
        return {"better beyond 2": better, "worse beyond 2": worse}
    verdict = {"adopted against today": rule("adopted", "vs today"),
               "open check (subtraction minus explicit refit)": rule("adopted", "vs explicit")}
    verdict["open check equivalent (none beyond 2)"] = not (verdict["open check (subtraction minus explicit refit)"]["better beyond 2"]
                                                          or verdict["open check (subtraction minus explicit refit)"]["worse beyond 2"])
    out = {"set": a.set, "names": NAMES, "info": info, "open check": chk, "results": res, "verdict": verdict,
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(OUTE, f"adopted_{a.set}.json"), "w"), indent=1)
    print("#####", a.set, json.dumps(info), "\n", json.dumps(chk, indent=0), "\n", json.dumps(verdict))
    for n in est:
        w = W[n]
        s = ""
        if "vs today" in w["prompt z0"]:
            s = " | vs today: " + " ".join(f"{met[:10]} {w[met]['vs today'][k]:+.2f}±{w[met]['vs today'][k + '_err']:.2f}" for met, k in COLS)
        print(f"  {n:13s} " + " ".join(f"{w[met][k]:7.2f}" for met, k in COLS) + s)
    v = W["adopted"]
    print("  adopted - explicit: " + " ".join(f"{met[:10]} {v[met]['vs explicit'][k]:+.2f}±{v[met]['vs explicit'][k + '_err']:.2f}" for met, k in COLS))


if __name__ == "__main__":
    main()
