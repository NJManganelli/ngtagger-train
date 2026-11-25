"""Step 1 of the slot-network study: reproduce the tree rankers' evaluation before training anything new.

  python -B repro.py build          # the downstream chain's tables, exactly as fu3.main (pickled)
  python -B repro.py check [--boot 200]
check: (a) recompute the 3 x 20 and 4 x 50 tree scores from the tree study's saved forests on this study's input
caches and compare with the tree study's stored choices (step 1: sel_<r>c, step 2: partb_choice_<r>c);
(b) own-cluster top-1 / top-2 rates per surface and |eta| benchmark (test files) from the stored choices;
(c) the downstream chain (top choice, inner 2 x 2, inner 3 x 3 at price 100) on the stored choices.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import xgboost as xgb

import snr
import chain
from snr import drb


def tree_scores(r, step, rows):
    sc = np.zeros(len(rows["y"]), np.float32)
    for si in (snr.OUTER if step == 1 else snr.INNER):
        f = (f"{r}_{snr.SN[si]}.ubj" if step == 1 else f"step2_{r}c_slots8-4-8-4_{snr.SN[si]}.ubj")
        b = xgb.Booster(model_file=os.path.join(snr.TREE, "models", f))
        b.set_param({"nthread": 3})
        k = np.flatnonzero(rows["sidx"] == si)
        sc[k] = b.inplace_predict(rows["X"][k])
    return sc


def check(a):
    snr.disk_guard()
    t0 = time.time()
    out = {"plumbing": {}, "rates": {}, "chain": {}}
    T = {role: snr.track_info(role) for role in ("val", "test")}
    for key, r in snr.TREE_RANKER.items():
        for role in ("val", "test"):
            ref = chain.tree_choice(r + "c", role)
            n = T[role]["matched"].shape[0]
            rows1 = dict(np.load(snr.cpath("cache", f"step1_{role}_eval.npz")))
            if key == "4x50":
                rows2 = dict(np.load(snr.cpath("cache", f"step2_{role}_eval_t4x50.npz")))
            else:
                rows2 = snr.concat_files([snr.step2_file(s, f, False, ranker=r + "c") for s, f in snr.ROLES[role]])
            A = None
            for step, rows, surf in ((1, rows1, snr.OUTER), (2, rows2, snr.INNER)):
                sc = tree_scores(r, step, rows)
                i1, i2, s1, s2 = snr.top2(rows, sc, n)
                A = snr.choice_arrays(rows, i1, i2, s1, s2, n, surf, A)
            agree = {}
            for si in range(8):
                a1, b1 = A["U"][:, si], ref["U"][:, si]
                same = (np.isnan(a1) & np.isnan(b1)) | (a1 == b1)
                ss = (np.isnan(A["s1"][:, si]) & np.isnan(ref["s1"][:, si])) | (np.abs(A["s1"][:, si] - ref["s1"][:, si]) < 1e-6)
                same2 = (np.isnan(A["2U"][:, si]) & np.isnan(ref["2U"][:, si])) | (A["2U"][:, si] == ref["2U"][:, si])
                agree[snr.SN[si]] = [float(same.mean()), float(ss.mean()), float(same2.mean())]
            out["plumbing"][f"{key}|{role}"] = agree
            print(key, role, "recomputed vs stored (top-1 cluster, top score, second cluster) agreement:", agree, flush=True)
            if role == "test":
                rt = snr.rate_table(T[role], ref["O"], ref["O"] | ref["2O"], range(8))
                out["rates"][key] = rt
    for k in ("IL1", "IL2", "ID1", "ID2", "IL3", "IL4", "ID3", "ID4"):
        print(k, {key: [round(out["rates"][key][f"{k}|{e}"]["top1"], 3) for e in ["all"] + [x[0] for x in drb.ETA_BENCH]
                        if f"{k}|{e}" in out["rates"][key]] for key in snr.TREE_RANKER})
    # downstream chain on the stored choices
    Tb = chain.load_tables()
    D = chain.load_D("test")
    est = {"OT track": D["ot"].copy(), "seedlessRefit": D["refit"][:, :5].copy()}
    info = {}
    for key, r in snr.TREE_RANKER.items():
        D = chain.attach(D, chain.tree_choice(r + "c"), "B")
        for nm, (e, rt) in chain.lines(Tb, D, "B", regression=True).items():
            est[f"{key} trees, {nm}"] = e
            info[f"{key} trees, {nm}"] = rt
    res = fitc_eval(D, est, a.boot)
    for n in est:
        s = chain.summary(res, n)
        out["chain"][n] = s | {"rates": info.get(n, {})}
        print(f"{n:55s} b/c d0 {s['bc_d0'][0]:5.1f}±{s['bc_d0'][1]:.1f} ({s['bc_d0'][2]:4.0f})  prompt z0 {s['prompt_z0'][0]:6.1f}±"
              f"{s['prompt_z0'][1]:.1f} ({s['prompt_z0'][2]:4.0f})  displaced d0 {s['displaced_d0'][0]:5.0f}±{s['displaced_d0'][1]:.0f}", flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(snr.cpath("eval", "repro_trees.json"), "w"), indent=1)
    print("seconds", out["seconds"])


def fitc_eval(D, est, nboot, pairs=()):
    import fitc
    return fitc.evaluate(D, est, nboot, pairs=list(pairs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "check"])
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    if a.cmd == "build":
        snr.disk_guard()
        t0 = time.time()
        T = chain.build_tables()
        print("sets from training tracks", T["n_train_sets"], "ladder radii", T["rmed"].round(2).tolist(),
              "seconds", round(time.time() - t0, 1))
    else:
        check(a)


if __name__ == "__main__":
    main()
