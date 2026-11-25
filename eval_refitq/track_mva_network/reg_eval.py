"""Evaluation of the track-parameter regression: fit alone against fit + correction, per track category, with
event-bootstrap errors (paired), and the trial choice of the pre-declared rule.

  python -B reg_eval.py -> OUTR/reg_eval.json, OUTR/reg_tables.md

Per configuration and stage (float, qat8): trials with a non-finite validation loss are failed, trials more than THR
above the median of the configuration's validation losses are outlying; both are discarded; of the rest the best by
the validation loss counts (reg_train.py: the regression loss; reg_joint.py: the joint training loss). The test tracks
are never used for a choice.
Metrics of (estimate - truth), the BR-GBL study's definitions (drb.core / drb.w95, fitc.evaluate): core = half the 16-84 %
interval, 95 % width = half the 2.5-97.5 % interval, full RMS = sqrt(mean square) of all tracks of the category (no
cap), and the median. Categories (check_slots.classes): prompt (production radius <= 1 mm), b/c-hadron daughters,
displaced (production radius > 1 mm), all matched. Units: d0, z0 um; 1/R 1e-5/cm; phi0 mrad; tanL 1e-3.
Bootstrap: 200 resamples of the test events (seed 7, as fitc.evaluate), the same resamples for both estimates, so the
differences are paired. Also the pull toward zero of displaced d0: median of (estimate - true) x sign(true d0).
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import numpy as np

import reg_data as RD

NBOOT = 200
THR = {"sep": 0.02, "frozen": 0.02, "ksep": 0.02, "joint": 0.05}
CATS = ("prompt", "b/c daughters", "displaced", "all matched")
PN = ("d0", "z0", "1/R", "φ0", "tanL")


def classes(truth):
    m = truth[:, 0] > 0
    r = np.nan_to_num(truth[:, 9], nan=0)
    return {"prompt": m & (r <= 0.1), "b/c daughters": m & (truth[:, 8] > 0), "displaced": m & (r > 0.1), "all matched": m}


def choose(runs, stage, thr):
    recs = [json.load(open(os.path.join(r, "record.json"))) for r in runs]
    vals = np.array([r["stages"][stage]["val"] for r in recs], float)
    ok = np.isfinite(vals)
    keep = ok & (vals <= np.median(vals[ok]) + thr)
    i = int(np.flatnonzero(keep)[np.argmin(vals[keep])])
    return runs[i], recs[i], vals.tolist(), keep.tolist()


def draws(ev, nboot=NBOOT, seed=7):
    uev, inv = np.unique(ev, return_inverse=True)
    oix = np.argsort(inv, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(seed)
    return [np.arange(len(ev))] + [np.concatenate([oix[bounds[e]:bounds[e + 1]] for e in rng.integers(0, len(uev), len(uev))])
                                   for _ in range(nboot)]


def stats(R):
    """R (n, k): per column core, 95 % width, RMS, median."""
    if len(R) < 40:
        return np.full((4, R.shape[1]), np.nan)
    Q = np.quantile(R, (0.16, 0.84, 0.025, 0.975, 0.5), axis=0)
    return np.stack([(Q[1] - Q[0]) / 2, (Q[3] - Q[2]) / 2, np.sqrt(np.mean(R * R, axis=0)), Q[4]])


def resid(est, truth):
    r = (est - truth[:, list(RD.TR_COL)]) * RD.UNIT
    r[:, 3] = RD.wrap(est[:, 3] - truth[:, 5]) * RD.UNIT[3]
    return r


def compare(ests, truth, ev, names):
    """ests: name -> (n, 5) estimates on the same tracks. -> per category, parameter, metric: value, error, and every
    estimate minus the first (paired)."""
    cls = classes(truth)
    R = np.stack([resid(ests[n], truth) for n in names], axis=2)            # (n, 5, k)
    D = draws(ev)
    out = {}
    for c in CATS:
        m = cls[c]
        A = []
        for d in D:
            Rd = R[d][m[d]]
            A.append([stats(Rd[:, j, :]) for j in range(5)])
        A = np.array(A)                                                    # (1 + B, 5, 4, k)
        o = {"n": int(m.sum())}
        for j, p in enumerate(PN):
            op = {}
            for mi, mn in enumerate(("core", "w95", "rms", "median")):
                v = A[:, j, mi, :]
                e = {names[k]: (float(v[0, k]), float(np.nanstd(v[1:, k]))) for k in range(len(names))}
                for k in range(1, len(names)):
                    dlt = v[:, k] - v[:, 0]
                    e[f"{names[k]} minus {names[0]}"] = (float(dlt[0]), float(np.nanstd(dlt[1:])))
                op[mn] = e
            o[p] = op
        if c == "displaced":
            pz = {}
            for k, n in enumerate(names):
                v = [float(np.median(R[d][m[d]][:, 0, k] * np.sign(truth[d][m[d], 2]))) for d in D]
                pz[n] = (v[0], float(np.std(v[1:])))
            o["d0 pull toward zero (median of residual x sign(true d0))"] = pz
        out[c] = o
    return out


def verdict(cmp, a, b):
    """Per parameter: categories where b minus a in the core is beyond 2 paired errors (better / worse), and the RMS and
    95 % width there. 'improved' = better in at least one category, the core worse in none, and in each better category
    neither the RMS nor the 95 % width worse beyond 2 errors."""
    out = {}
    key = f"{b} minus {a}"
    for p in PN:
        better, worse, tails_bad = [], [], []
        for c in ("prompt", "b/c daughters", "displaced"):
            v, e = cmp[c][p]["core"][key]
            if v < -2 * e:
                better.append(c)
                for mn in ("rms", "w95"):
                    v2, e2 = cmp[c][p][mn][key]
                    if v2 > 2 * e2:
                        tails_bad.append(f"{c} {mn}")
            elif v > 2 * e:
                worse.append(c)
        out[p] = {"better": better, "worse": worse, "tails_worse_where_better": tails_bad,
                  "improved": bool(better) and not worse and not tails_bad}
    return out


def runs_of(prefix):
    return sorted(r for r in glob.glob(os.path.join(RD.OUTR, "models", prefix + "_seed*")) if not r.endswith("_dry")
                  and os.path.exists(os.path.join(r, "record.json")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", default="")
    a = ap.parse_args()
    B = RD.load_brgbl(("ids", "sample", "truth", "fit", "refit", "_role"))
    rows = np.load(os.path.join(RD.OUTR, "join_AAAA.npz"))["brgbl_row"]
    import snet
    Cz = np.load(snet.cache_path("AAAA"))
    key, te_ = Cz["_key"], Cz["_test"].astype(bool)
    smp, fno = (key // 10 ** 13) // 100, (key // 10 ** 13) % 100
    ev_b = (B["sample"].astype(np.int64) * 100 + B["ids"][:, 0].astype(np.int64)) * 10 ** 6 + B["ids"][:, 1].astype(np.int64)
    cfgs = sorted({os.path.basename(r).rsplit("_seed", 1)[0] for r in glob.glob(os.path.join(RD.OUTR, "models", "*_seed*"))
                   if not r.endswith("_dry")})
    cfgs = [c for c in cfgs if c.endswith("_A") and "_hub2_" not in c and "_hub8_" not in c]   # the amended form, delta 1
    if a.configs:
        cfgs = [c for c in cfgs if c in a.configs.split(",")]
    res = {"configs": {}}
    common_te = np.flatnonzero(te_ & (smp == 0) & np.isin(fno, (9, 10)))     # cache tracks: the shared 52 test events
    common = {"fit (BR-GBL top choice)": B["fit"][rows[common_te]], "seedlessRefit (Kalman)": B["refit"][rows[common_te], :5]}
    for cfg in cfgs:
        mode = ("joint" if cfg.startswith("kalman_joint") else "ksep" if cfg.startswith("kalman_ksep")
                else ("frozen" if "_frozen_" in cfg else "sep"))
        runs = runs_of(cfg)
        if not runs:
            continue
        rc = {"mode": mode, "trials": len(runs), "stages": {}}
        for st in ("float", "qat8"):
            run, rec, vals, keep = choose(runs, st, THR[mode])
            P = np.load(os.path.join(run, "preds.npz"))
            if mode == "sep":
                te = P["te"]
                fit, truth, ev = B["fit"][te], B["truth"][te], ev_b[te]
                cor = fit + P[f"{st}_te"] / RD.UNIT
                parts = {"TTbar 9, 10": B["sample"][te] == 0, "H->tautau 5": B["sample"][te] == 1, "combined": np.ones(len(te), bool)}
                pos = {int(r): i for i, r in enumerate(te)}
                common[f"{cfg} {st}"] = fit[[pos[int(r)] for r in rows[common_te]]] + P[f"{st}_te"][[pos[int(r)] for r in rows[common_te]]] / RD.UNIT
            elif mode == "frozen":
                te = P["te"]
                br = rows[te]
                fit, truth, ev = B["fit"][br], B["truth"][br], key[te]
                cor = fit + P[f"{st}_te"] / RD.UNIT
                parts = {"TTbar 9, 10 (the shared network's test events there)": np.ones(len(te), bool)}
                assert np.array_equal(te, common_te)
                common[f"{cfg} {st}"] = cor
            else:
                te = P["te"]
                br = rows[te]
                fit, truth, ev = B["refit"][br, :5], B["truth"][br], key[te]
                cor = fit + (P[f"{st}_REG"] if mode == "joint" else P[f"{st}_te"]) / RD.UNIT
                parts = {"TTbar (the shared network's test events)": smp[te] == 0, "H->tautau": smp[te] == 1,
                         "combined": np.ones(len(te), bool)}
                pos = {int(r): i for i, r in enumerate(te)}
                common[f"{cfg} {st}"] = cor[[pos[int(r)] for r in common_te]]
            base = "fit alone"
            out = {"trial": os.path.basename(run), "trial_vals": vals, "kept": keep, "mults": rec["mults"], "parts": {}}
            for pn, pm in parts.items():
                cmpd = compare({base: fit[pm], "corrected": cor[pm]}, truth[pm], ev[pm], [base, "corrected"])
                out["parts"][pn] = {"metrics": cmpd, "verdict": verdict(cmpd, base, "corrected")}
            # seed spread: the core difference of every kept trial on the first part (sample values, no bootstrap)
            pn0 = list(parts)[0]
            pm0 = parts[pn0]
            per = []
            for r_, k_ in zip(runs, keep):
                if not k_:
                    continue
                P2 = np.load(os.path.join(r_, "preds.npz"))
                assert np.array_equal(P2["te"], P["te"])
                key2 = f"{st}_REG" if mode == "joint" else f"{st}_te"
                cor2 = fit + P2[key2] / RD.UNIT
                cl = classes(truth[pm0])
                rf, rc2 = resid(fit[pm0], truth[pm0]), resid(cor2[pm0], truth[pm0])
                per.append({c: [float(stats(rc2[cl[c]][:, j:j + 1])[0, 0] - stats(rf[cl[c]][:, j:j + 1])[0, 0]) for j in range(5)]
                            for c in ("prompt", "b/c daughters", "displaced")})
            out["seed_spread"] = {"part": pn0, "kept_trials": len(per),
                                  "core difference SD over kept trials": {c: np.std([q[c] for q in per], axis=0).tolist() for c in per[0]},
                                  "core difference mean over kept trials": {c: np.mean([q[c] for q in per], axis=0).tolist() for c in per[0]}}
            rc["stages"][st] = out
            print(cfg, st, os.path.basename(run), {pn: {p: v["improved"] for p, v in o["verdict"].items()} for pn, o in out["parts"].items()}, flush=True)
        res["configs"][cfg] = rc
    names = list(common)
    tcm = B["truth"][rows[common_te]]
    res["common_52_events"] = {"names": names, "n_tracks": int(len(common_te)), "metrics": compare(common, tcm, key[common_te], names)}
    json.dump(res, open(os.path.join(RD.OUTR, "reg_eval.json"), "w"), indent=1)
    print("written", os.path.join(RD.OUTR, "reg_eval.json"))


if __name__ == "__main__":
    main()
