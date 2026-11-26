"""Phase 2, the displaced (triplet) seed filter before projection (PLAN.md, "the physicist's answers").

  python -B dfilter.py features <sample> <fnum>   -> out/dfeat_<sample>_fNN.npz (float16 features, labels; training
                                                     files keep all genuine and 5 % of the fake seeds)
  python -B dfilter.py train <ntrees>              -> out/dfilt_n<nt>.json (+ nodes)
  python -B dfilter.py score <sample> <fnum>       -> out/dfilt_score_<sample>_fNN.npz (both sizes, every seed)
  python -B dfilter.py pick                        -> out/dfilter_report.json (validation pick, curve, rates, test)
Truth only for the label and the evaluation.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import windows as W
from own_resid import stub_arrays
from dispseeds import SEEDS as DSEEDS
import dchain as DC

FEATS = C.refuse_truth_inputs(
    [f"{s}_{q}" for s in ("in", "mid", "out") for q in ("r", "z", "phirel", "bend", "ps", "tilt", "dbend")]
    + ["rinv", "phi0rel", "d0", "tanl", "z0", "seed_type", "rz_resid"])
FAKE_KEEP, FAKE_W = 0.05, 20.0
TARGETS = (0.95, 0.96, 0.97, 0.98, 0.99, 0.995)


def slope_table():
    return np.load(os.path.join(C.OUT, "bendtab2.npz"))["slope"]


def seed_features(sd, m, a, slope):
    """Features [len(m), len(FEATS)] for the seeds m (indices into the dseeds arrays) of one event."""
    sec = sd["s_sector"][m].astype(np.int64)
    phic = 2 * np.pi * sec / 9
    rinv, phi0, d0, t, z0 = (sd[f"s_{k}"][m].astype(np.float64) for k in ("rinv", "phi0", "d0", "t", "z0"))
    cols = []
    rows = [sd[k][m].astype(np.int64) for k in ("s_si", "s_sm", "s_so")]
    for rr in rows:
        r, z = a["r"][rr], a["z"][rr]
        pred = slope[W.bend_class(a["surf"][rr], a["ps"][rr], a["tilt"][rr], r, np.abs(z))] * \
            (rinv + 2 * d0 / np.maximum(r * r, 1.0))
        cols += [r, z, G.wrap(a["phi"][rr] - phic), a["bend"][rr], a["ps"][rr], a["tilt"][rr], a["bend"][rr] - pred]
    seed = sd["s_seed"][m].astype(np.int64)
    take3 = np.array([DSEEDS[int(s)][3] for s in seed], bool)
    # r-z consistency: the stub not on the triplet's r-z line (the middle one for take3 seeds, else the outer one)
    rc = np.where(take3, rows[1], rows[2])
    r_c, z_c = a["r"][rc], a["z"][rc]
    disc = a["surf"][rc] >= 7
    zres = z_c - G.z_at_r_d0(r_c, z0, t, rinv, d0)
    rres = r_c - G.r_at_z_d0(z_c, z0, t, rinv, d0)
    rz = np.where(disc, rres, zres)
    cols += [rinv, G.wrap(phi0 - phic), d0, t, z0, seed, np.nan_to_num(rz, nan=99.0)]
    X = np.empty((len(m), len(FEATS)), np.float32)
    for k, c in enumerate(cols):
        X[:, k] = c
    return X


def disp_key_set(sample, f):
    P = DC.particle_table(sample, f)
    pm = DC.displaced_particle(P, True)
    return set(((P["p_ev"][pm].astype(np.int64) << 32) | P["p_idx"][pm].astype(np.int64)).tolist())


def cmd_features(sample, f):
    sd = DC.load_dseeds(sample, f)
    slope = slope_table()
    train = (sample, f) in C.ROLES["train"]
    rng = np.random.default_rng(100 + f)
    dk = disp_key_set(sample, f)
    nev = len(sd["counts"])
    Xs, ys, ds, idx = [], [], [], []
    order = np.argsort(sd["s_ev"], kind="stable")
    ev_sorted = sd["s_ev"][order]
    t0 = time.time()
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            lo, hi = np.searchsorted(ev_sorted, [e, e + 1])
            m = order[lo:hi]
            if not len(m):
                continue
            gen = sd["s_tp"][m] >= 0
            if train:
                m = m[gen | (rng.random(len(m)) < FAKE_KEEP)]
                gen = sd["s_tp"][m] >= 0
            a = stub_arrays(ev["stub"])
            Xs.append(seed_features(sd, m, a, slope))
            ys.append(gen)
            keys = (np.int64(e) << 32) | np.maximum(sd["s_tp"][m], 0).astype(np.int64)
            ds.append(gen & np.isin(keys, np.fromiter(dk, np.int64, len(dk))) if dk else np.zeros(len(m), bool))
            idx.append(m.astype(np.int32))
        print(f"features {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
    np.savez_compressed(os.path.join(C.OUT, f"dfeat_{DC.DSEEDS}_{sample}_f{f:02d}.npz"), X=np.concatenate(Xs).astype(np.float16),
                        y=np.concatenate(ys), disp=np.concatenate(ds), idx=np.concatenate(idx), train=np.array([train]))


def cmd_train(nt):
    import xgboost as xgb
    X, y = [], []
    for s, f in C.ROLES["train"]:
        d = np.load(os.path.join(C.OUT, f"dfeat_{DC.DSEEDS}_{s}_f{f:02d}.npz"))
        X.append(d["X"].astype(np.float32)); y.append(d["y"])
    X, y = np.concatenate(X), np.concatenate(y)
    w = np.where(y, 1.0, FAKE_W)
    clf = xgb.XGBClassifier(n_estimators=nt, max_depth=3, learning_rate=0.3, min_child_weight=20, subsample=0.8,
                            tree_method="hist", max_bin=256, objective="binary:logistic", random_state=1, n_jobs=3)
    clf.fit(X, y, sample_weight=w)
    clf.save_model(os.path.join(C.OUT, f"dfilt_{DC.DSEEDS}_n{nt}.json"))
    nodes = sum(dd.count("[f") for dd in clf.get_booster().get_dump())
    json.dump({"nodes": nodes, "train_seeds": int(len(y)), "train_genuine": int(y.sum())},
              open(os.path.join(C.OUT, f"dfilt_{DC.DSEEDS}_n{nt}_info.json"), "w"))
    print(f"seed filter n{nt}: {len(y)} seeds ({y.sum()} genuine), {nodes} split nodes", flush=True)


def cmd_score(sample, f):
    """Scores of every seed of the file (features rebuilt per event; nothing but the scores is stored)."""
    import xgboost as xgb
    models = {}
    for nt in (50, 20):
        clf = xgb.XGBClassifier()
        clf.load_model(os.path.join(C.OUT, f"dfilt_{DC.DSEEDS}_n{nt}.json"))
        clf.set_params(n_jobs=3)
        models[nt] = clf
    sd = DC.load_dseeds(sample, f)
    slope = slope_table()
    nev = len(sd["counts"])
    out = {nt: np.zeros(len(sd["s_ev"]), np.float16) for nt in models}
    order = np.argsort(sd["s_ev"], kind="stable")
    ev_sorted = sd["s_ev"][order]
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            lo, hi = np.searchsorted(ev_sorted, [e, e + 1])
            m = order[lo:hi]
            if not len(m):
                continue
            X = seed_features(sd, m, stub_arrays(ev["stub"]), slope)
            for nt, clf in models.items():
                out[nt][m] = clf.predict_proba(X)[:, 1]
    dk = disp_key_set(sample, f)
    keys = (sd["s_ev"].astype(np.int64) << 32) | np.maximum(sd["s_tp"], 0).astype(np.int64)
    disp = (sd["s_tp"] >= 0) & np.isin(keys, np.fromiter(dk, np.int64, len(dk)))
    np.savez_compressed(os.path.join(C.OUT, f"dfilt_score_{DC.DSEEDS}_{sample}_f{f:02d}.npz"), n50=out[50], n20=out[20], disp=disp)
    print("scored", sample, f, flush=True)


def rates(sd, keep):
    """Seeds per nonant-event kept: mean, 99 %, 99.9 %, largest."""
    nev = len(sd["counts"])
    c = np.zeros(nev * 9, np.int64)
    np.add.at(c, sd["s_ev"][keep].astype(np.int64) * 9 + sd["s_sector"][keep].astype(np.int64), 1)
    return {"mean": round(float(c.mean()), 1), "q99": round(float(np.quantile(c, 0.99)), 1),
            "q999": round(float(np.quantile(c, 0.999)), 1), "max": int(c.max())}


def particle_retention(sd, keep, disp):
    """Displaced particles with >= 1 genuine seed: the share that keeps >= 1 after the filter."""
    k_all = np.unique((sd["s_ev"][disp].astype(np.int64) << 32) | sd["s_tp"][disp].astype(np.int64))
    k_keep = np.unique((sd["s_ev"][disp & keep].astype(np.int64) << 32) | sd["s_tp"][disp & keep].astype(np.int64))
    return float(len(k_keep) / max(len(k_all), 1)), int(len(k_all))


def cmd_pick():
    rep = {}
    sdv = DC.load_dseeds("ttbar", 8)
    sv = np.load(os.path.join(C.OUT, f"dfilt_score_{DC.DSEEDS}_ttbar_f08.npz"))
    for nt in (50, 20):
        score, disp = sv[f"n{nt}"].astype(np.float32), sv["disp"]
        gen = sdv["s_tp"] >= 0
        curve = []
        for tgt in TARGETS:
            thr = float(np.quantile(score[disp], 1 - tgt))     # keeps tgt of the displaced particles' genuine seeds
            keep = score >= thr
            pr, npart = particle_retention(sdv, keep, disp)
            curve.append({"retention_disp_genuine_seeds": tgt, "threshold": thr, "rate": rates(sdv, keep),
                          "kept_share_all_seeds": float(keep.mean()), "kept_share_genuine": float(keep[gen].mean()),
                          "disp_particles_with_kept_genuine_seed": pr, "disp_particles_with_genuine_seed": npart})
        chosen = [c for c in curve if c["retention_disp_genuine_seeds"] == 0.98][0]
        info = json.load(open(os.path.join(C.OUT, f"dfilt_{DC.DSEEDS}_n{nt}_info.json")))
        res = {"validation_curve": curve, "chosen": chosen, "raw_rate_validation": rates(sdv, np.ones(len(score), bool)),
               "nodes": info["nodes"]}
        # test files at the frozen threshold
        tests = {}
        for s, f in C.ROLES["test"] + C.ROLES["test_htt"]:
            p = os.path.join(C.OUT, f"dfilt_score_{DC.DSEEDS}_{s}_f{f:02d}.npz")
            if not os.path.exists(p):
                continue
            sd = DC.load_dseeds(s, f)
            st = np.load(p)
            keep = st[f"n{nt}"].astype(np.float32) >= chosen["threshold"]
            d = st["disp"]
            pr, npart = particle_retention(sd, keep, d)
            tests[f"{s}_f{f:02d}"] = {"raw": rates(sd, np.ones(len(keep), bool)), "kept": rates(sd, keep),
                                      "retention_disp_genuine_seeds": float(keep[d].mean()) if d.any() else None,
                                      "n_disp_genuine_seeds": int(d.sum()), "disp_particle_retention": pr,
                                      "n_disp_particles": npart}
        res["test"] = tests
        # pipelines and the filter's own cost [E]
        q999 = chosen["rate"]["q999"]
        res["pipelines_after_filter"] = {"240MHz": math.ceil(q999 / 108), "360MHz": math.ceil(q999 / 162)}
        raw999 = res["raw_rate_validation"]["q999"]
        inst = math.ceil(raw999 / 162)
        res["filter_cost_360MHz"] = {
            "instances": inst, "luts_per_forest_high": 12 * info["nodes"],
            "luts_per_forest_low": 1.5 * info["nodes"] + 20 * nt,
            "luts_total_high": inst * 12 * info["nodes"], "luts_total_low": inst * (1.5 * info["nodes"] + 20 * nt),
            "feature_dsps_per_instance": 8, "clocks": "about 3 (features) + 3 (tree levels) + 6-7 (sum of the trees) + 1"}
        rep[f"n{nt}"] = res
    json.dump(rep, open(os.path.join(C.OUT, f"dfilter_report_{DC.DSEEDS}.json"), "w"), indent=1)
    print(json.dumps({k: {"chosen": v["chosen"], "pipelines": v["pipelines_after_filter"], "cost": v["filter_cost_360MHz"],
                          "test": v["test"]} for k, v in rep.items()}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "features":
        cmd_features(sys.argv[2], int(sys.argv[3]))
    elif cmd == "train":
        cmd_train(int(sys.argv[2]))
    elif cmd == "score":
        cmd_score(sys.argv[2], int(sys.argv[3]))
    elif cmd == "pick":
        cmd_pick()
