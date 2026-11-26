"""Stage 3: per-surface ranking forests on the window candidates (PLAN.md section 4).

  python -B rankers.py train <ntrees>             -> out/rk_n<ntrees>_S<surface>.json, out/rk_n<ntrees>_nodes.json
  python -B rankers.py score <sample> <fnum> <ntrees>  -> out/score_n<ntrees>_<sample>_fNN.npy (per candidate)
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
from cands import Tables

FEATS = C.refuse_truth_inputs(["u", "vw", "un", "vwn", "dist", "rank", "nwin", "dbend", "ps", "tilt", "r", "absz",
                               "seed_rinv", "seed_t", "seed_z0", "seed_phirel", "seed_type", "seed_db_in",
                               "seed_db_out"])
CAP = 800_000


def features(sample, fnum, T=None, cd=None, sd=None):
    """(X [n, len(FEATS)], surface [n], label [n] (TRUTH, never an input), crossing index [n], rank [n])."""
    T = T or Tables()
    sd = sd if sd is not None else dict(np.load(os.path.join(C.OUT, f"{C.SEEDS}_{sample}_f{fnum:02d}.npz")))
    cd = cd if cd is not None else dict(np.load(os.path.join(C.OUT, f"{C.CANDS}_{sample}_f{fnum:02d}.npz")))
    xi = cd["c_x_idx"]
    si = cd["x_seed_idx"][xi]
    S = cd["x_surf"][xi].astype(np.int64)
    seed = sd["s_seed"][si]
    rinv, t = sd["s_rinv"][si], sd["s_t"][si]
    eta, pt = np.arcsinh(t), G.C_B / np.maximum(np.abs(rinv), 1e-9)
    ps = cd["c_ps"].astype(bool)
    wu, wv = T.win(seed, S, eta, pt, ps)
    vw = np.where(ps, cd["c_v"], cd["c_w"])
    phirel = G.wrap(sd["s_phi0"][si] - 2 * np.pi * sd["s_sector"][si] / 9)
    X = np.column_stack([cd["c_u"], vw, cd["c_u"] / wu, vw / wv, cd["c_d"], cd["c_rank"], cd["x_nwin"][xi], cd["c_db"],
                         ps, cd["c_tilt"], cd["c_r"], cd["c_absz"], rinv, t, sd["s_z0"][si], phirel, seed,
                         cd["s_bendres"][si, 0], cd["s_bendres"][si, 1]]).astype(np.float32)
    return X, S, cd["lab_own"].astype(np.int8), xi, cd["c_rank"]


def train(ntrees):
    import xgboost as xgb
    rng = np.random.default_rng(1)
    T = Tables()
    parts = {S: ([], []) for S in range(1, 12)}
    files = C.ROLES["train"]
    for sample, f in files:
        X, S, y, _, _ = features(sample, f, T)
        for s in range(1, 12):
            m = np.flatnonzero(S == s)
            k = min(len(m), CAP // len(files))
            pick = rng.choice(m, k, replace=False) if k < len(m) else m
            parts[s][0].append(X[pick]); parts[s][1].append(y[pick])
        print(f"features {sample} f{f:02d}: {len(y)} candidates", flush=True)
    nodes = {}
    for s in range(1, 12):
        X, y = np.concatenate(parts[s][0]), np.concatenate(parts[s][1])
        if len(y) < 100 or y.sum() < 10:
            print(f"surface {s}: too few ({len(y)}, {y.sum()} own) - no forest", flush=True)
            continue
        clf = xgb.XGBClassifier(n_estimators=ntrees, max_depth=3, learning_rate=0.3, min_child_weight=20,
                                subsample=0.8, tree_method="hist", max_bin=256, objective="binary:logistic",
                                random_state=1, n_jobs=3)
        t0 = time.time()
        clf.fit(X, y)
        path = os.path.join(C.OUT, f"rk_n{ntrees}_S{s}.json")
        clf.save_model(path)
        dump = clf.get_booster().get_dump()
        nsplit = sum(d.count("[f") for d in dump)
        nodes[s] = nsplit
        print(f"surface {s}: {len(y)} candidates, own {y.mean():.3f}, split nodes {nsplit}, "
              f"{time.time() - t0:.0f} s", flush=True)
    json.dump(nodes, open(os.path.join(C.OUT, f"rk_n{ntrees}_nodes.json"), "w"))


def score_arrays(X, S, ntrees):
    import xgboost as xgb
    out = np.full(len(S), -1.0, np.float32)
    for s in range(1, 12):
        path = os.path.join(C.OUT, f"rk_n{ntrees}_S{s}.json")
        m = S == s
        if not m.any() or not os.path.exists(path):
            continue
        clf = xgb.XGBClassifier()
        clf.load_model(path)
        clf.set_params(n_jobs=3)
        out[m] = clf.predict_proba(X[m])[:, 1]
    return out


def score(sample, fnum, ntrees):
    import xgboost as xgb
    X, S, y, _, _ = features(sample, fnum)
    out = np.full(len(y), -1.0, np.float32)
    for s in range(1, 12):
        path = os.path.join(C.OUT, f"rk_n{ntrees}_S{s}.json")
        m = S == s
        if not m.any() or not os.path.exists(path):
            continue
        clf = xgb.XGBClassifier()
        clf.load_model(path)
        clf.set_params(n_jobs=3)
        out[m] = clf.predict_proba(X[m])[:, 1]
    p = os.path.join(C.OUT, f"{C.SCORE}_n{ntrees}_{sample}_f{fnum:02d}.npy")
    np.save(p, out)
    print("wrote", p, len(out), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "train":
        train(int(sys.argv[2]))
    elif sys.argv[1] == "score":
        score(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
