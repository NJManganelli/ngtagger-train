"""Seed spread of the 20-trial track-quality head trainings (doc-archive/two-layer-track-heads/results/seed_spread.md),
from the trainings that exist (no new training): per detector scenario, collection and window, every trial's
information (nats per track over the constant) per head on the validation events (stored) and on the test events
(computed here from the stored boosters), the event-bootstrap error of the test information, the deterministic trial 0's
place, best-of-20 (chosen on validation, scored on test) and the best-3 ensemble (mean margin of the three best on
validation) against trial 0.

  [TAGGER_SP_COLLECTION=prompt] python seed_spread.py --out X.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C          # noqa: E402
import joint_heads as J     # noqa: E402
import twolayer_eval as E   # noqa: E402

N_BOOT = 200
REG = slice(1, 6)


def run(mask):
    import xgboost as xgb
    from ngtagger.train import trackmva as tm
    root, booster = E.sources("retrained", mask)
    C.OUT = str(root)
    trials = json.load(open(Path(str(booster("prompt" if mask != "IIII" else "all"))).parents[3] / "trials.json"))
    coll = J.coll_of(mask)
    T = E.load(mask)
    y, R, _ = J.targets(T, coll)
    X = J.features(T, coll)
    out = {}
    for w, sel in tm.windows(T, coll).items():
        rec = trials[f"{mask}/{w}"]
        tr = np.flatnonzero(sel & ~T["_test"] & ~T["_val"] & ~T["_left_out"])
        te = np.flatnonzero(sel & T["_test"] & ~T["_left_out"])
        P = J.Problem(y, R, tr)
        fits = Path(str(booster(w))).parent
        F, val = {}, {}
        for t, v in rec["trials"].items():
            if v["failed"]:
                continue
            b = xgb.Booster()
            b.load_model(str(fits / f"trial_{int(t):02d}.json"))
            F[int(t)] = J.predict(b, X[te])
            val[int(t)] = np.array(v["info_val"])
        ts = sorted(F)
        test = {t: P.info(F[t], te) for t in ts}
        score_val = {t: val[t][REG].sum() for t in ts}
        order = sorted(ts, key=lambda t: -score_val[t])
        best, top3 = order[0], order[:3]
        Fens = np.mean([F[t] for t in top3], axis=0)
        # event bootstrap of the test information of one model (trial 0) and of the differences to it
        ev, inv = np.unique(T["_key"][te], return_inverse=True)
        L0, Lc = P.track_losses(F[0], te), P.track_losses(np.tile(P.base, (len(te), 1)), te)
        Lb, Le = P.track_losses(F[best], te), P.track_losses(Fens, te)
        sums = {k: np.stack([np.bincount(inv, weights=np.nan_to_num(L[:, j]), minlength=len(ev)) for j in range(L.shape[1])], 1)
                for k, L in (("t0", L0), ("const", Lc), ("best", Lb), ("ens", Le))}
        cnt = np.stack([np.bincount(inv, weights=np.isfinite(L0[:, j]).astype(float), minlength=len(ev)) for j in range(L0.shape[1])], 1)
        rng = np.random.default_rng(20261121)
        reps = {"info_t0": [], "gain_best": [], "gain_ens": []}
        for _ in range(N_BOOT):
            wgt = rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev)))[:, None]
            m = lambda k: (wgt * sums[k]).sum(0) / np.maximum((wgt * cnt).sum(0), 1)          # noqa: E731
            reps["info_t0"].append(m("const") - m("t0"))
            reps["gain_best"].append(m("t0") - m("best"))
            reps["gain_ens"].append(m("t0") - m("ens"))
        info_ens = P.info(Fens, te)
        heads = [h[0] for h in P.heads]
        e = {"n_trials": len(ts), "n_train": int(len(tr)), "n_test_tracks": int(len(te)), "n_test_events": int(len(ev)),
             "best_trial": int(best), "top3": [int(t) for t in top3], "heads": {}}
        for j, h in enumerate(heads):
            vv = np.array([val[t][j] for t in ts])
            tt = np.array([test[t][j] for t in ts])
            e["heads"][h] = {
                "val": {"mean": float(vv.mean()), "sd": float(vv.std(ddof=1)), "min": float(vv.min()), "max": float(vv.max()),
                        "trial0": float(val[0][j]), "trial0_rank": int((vv > val[0][j]).sum()) + 1},
                "test": {"mean": float(tt.mean()), "sd": float(tt.std(ddof=1)), "min": float(tt.min()), "max": float(tt.max()),
                         "trial0": float(test[0][j]), "trial0_rank": int((tt > test[0][j]).sum()) + 1,
                         "trial0_boot_sd": float(np.std([r[j] for r in reps["info_t0"]]))},
                "best_of_20_minus_trial0_test": float(test[best][j] - test[0][j]),
                "best_of_20_minus_trial0_boot_sd": float(np.std([r[j] for r in reps["gain_best"]])),
                "best3_ensemble_minus_trial0_test": float(info_ens[j] - test[0][j]),
                "best3_ensemble_minus_trial0_boot_sd": float(np.std([r[j] for r in reps["gain_ens"]]))}
        out[w] = e
        print(mask, w, "best", best, "top3", top3, flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masks", nargs="+", default=["AAAA", "AAAI", "IAAA", "IIAA"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    json.dump({"collection": C.COLLECTION, "masks": {m: run(m) for m in a.masks}}, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
