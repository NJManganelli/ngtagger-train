"""trees_BRGBL: the tree study's recipes, retrained on tracks_BRGBL (BRGBL_MVA_PLAN.md, section 4).

  python -B brgbl_trees.py --what six   [--detector AAAA] [--quant none] [--variant alpha_beta] [--trials 20]
  python -B brgbl_trees.py --what start [...]
six    joint_heads at lambda = 0 (XGBoost hist, depth 3, 100 rounds, the six heads jointly), per window (|fit d0| <= /
       > 0.02 cm); trial 0 deterministic, trials 1.. subsample and colsample_bynode 0.8 with seed = trial; the best by
       the validation information summed over the five width heads (standard_retrain.train's rule). Its clean output is
       the clean-track trees_BRGBL (100 x 3 per window), its widths the width teachers_BRGBL.
start  the cumulative form (standard_retrain_start's recipe: depth 4, learning rate 0.1, 150 rounds, ln R monotone
       falling, rows = every track with a particle at each threshold, tracks produced inside 0.01 cm thinned to a
       quarter with weight 4 at seed 1000 + trial); inputs = the common list_BRGBL + |d0| + |d0| / sigma_tab(d0) + ln R;
       the best trial by validation loss. The start-radius forest_BRGBL (the teacher of the start-radius output).
Outputs: OUTB/trees/<name>_BRGBL/ (boosters, record.json, and the best trial's outputs on EVERY track: six.npz with F
(n, 6), the margins of each track's own window; start.npz with S (n, thresholds) and S1). Roles by file.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import brgbl_inputs as BI
import snet

OUTB = BI.OUTB


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


class StartInputs:
    def __init__(self, track):
        self.track = track

    def threshold_X(self, idx, R):
        return np.column_stack([self.track[idx], np.log(R)]).astype(np.float32)

    def mono_index(self, ncol):
        return ncol - 1


def name_of(a, what):
    return f"{what}_{a.variant}_{a.detector}_{a.quant}_{a.ranker}_BRGBL"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", required=True, choices=["six", "start"])
    ap.add_argument("--detector", default="AAAA")
    ap.add_argument("--quant", default="none")
    ap.add_argument("--ranker", default="rkmx_out_d3_n50c")
    ap.add_argument("--variant", default="alpha_beta")
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    import xgboost as xgb
    C, J, SR, SRS, D = snet.tree_modules()
    Z = np.load(BI.cache_path(a.detector, a.quant, a.ranker))
    X = Z[f"X_{a.variant}"]
    names = list(Z[f"names_{a.variant}"])
    snet.truth_screen(names)
    role = Z["role"]
    tr, va = role == "train", role == "val"
    out = os.path.join(OUTB, "trees", name_of(a, a.what) + a.tag)
    if os.path.exists(os.path.join(out, "record.json")):
        log(out, "done already")
        return
    os.makedirs(out, exist_ok=True)
    nth = int(os.environ.get("SHARED_NET_THREADS", 3))
    rec = {"tracks": "BRGBL", "what": a.what, "inputs": names, "trials": a.trials, "variant": a.variant, "windows": {}}
    t00 = time.time()
    if a.what == "six":
        y, R, win = Z["y_clean"].astype(np.float64), Z["R"], Z["win"].astype(bool)
        base_xgb = dict(J.XGB)
        F_all = np.full((len(y), 6), np.nan, np.float32)
        for wname, wm in (("prompt", ~win), ("displaced", win)):
            itr, iva = np.flatnonzero(wm & tr), np.flatnonzero(wm & va)
            P = J.Problem(y, R, itr)
            e = {"n_train": int(len(itr)), "n_val": int(len(iva)), "trials": {}}
            best, best_score, best_b = None, -np.inf, None
            for t in range(a.trials):
                J.XGB.clear()
                J.XGB.update(base_xgb, seed=t, max_depth=3, nthread=nth, **({"subsample": 0.8, "colsample_bynode": 0.8} if t else {}))
                t0 = time.time()
                b = J.fit(X, P, itr, "A", 0.0, rounds=J.ROUNDS)
                Fv = J.predict(b, X[iva])
                iv, lv = P.info(Fv, iva), P.losses(Fv, iva)
                ok = bool(np.isfinite(lv).all() and np.isfinite(Fv).all())
                score = float(iv[1:6].sum()) if ok else None
                e["trials"][str(t)] = {"info_val": iv.tolist(), "failed": not ok, "score": score, "fit_s": round(time.time() - t0, 1)}
                if ok and score > best_score:
                    best, best_score, best_b = t, score, b
                log(a.what, wname, f"trial {t:2d}", f"val {score}", f"{time.time() - t0:.0f} s")
            J.XGB.clear()
            J.XGB.update(base_xgb)
            best_b.save_model(os.path.join(out, f"booster_{wname}.json"))
            F_all[wm] = J.predict(best_b, X[wm]).astype(np.float32)
            e.update(best_trial=best, best_score=best_score, nodes=SR.nodes(best_b), cap=P.cap.tolist(), base=P.base.tolist())
            rec["windows"][wname] = e
        np.savez_compressed(os.path.join(out, "six.npz"), F=F_all)
    else:
        T = {k: Z[k] for k in ("x_R", "x_r1", "x_r_prod", "x_t")}
        track = np.column_stack([X, Z["x_absd0"], Z["x_sig"]]).astype(np.float32)
        rec["inputs"] = names + ["abs_d0", "abs_d0_over_sigma_d0", "ln_R"]
        inp = StartInputs(track)
        ok = np.isfinite(T["x_t"])
        itr, iva = np.flatnonzero(ok & tr), np.flatnonzero(ok & va)
        e = {"trials": {}}
        best, best_loss = None, np.inf
        for t in range(a.trials):
            t0 = time.time()
            par = dict(SRS.XGB, max_depth=4, seed=t, nthread=nth, **({"subsample": 0.8, "colsample_bynode": 0.8} if t else {}))
            Xr, yy, ww, _ = SRS.cum_rows(T, inp, itr, thin_seed=1000 + t)
            mono = ["0"] * Xr.shape[1]
            mono[inp.mono_index(Xr.shape[1])] = "-1"
            par.update(objective="binary:logistic", monotone_constraints="(" + ",".join(mono) + ")")
            dm = xgb.QuantileDMatrix(Xr, label=yy, weight=ww)
            n_rows = len(yy)
            del Xr, yy, ww
            b = xgb.train(par, dm, num_boost_round=SRS.ROUNDS)
            del dm
            S, _ = SRS.cum_predict(b, T, inp, iva)
            l, c = SRS.track_loss("cumulative", T, iva, S)
            vloss = float(np.nansum(l) / c[np.isfinite(l)].sum())
            e["trials"][str(t)] = {"val_loss": vloss, "rows": n_rows, "fit_s": round(time.time() - t0, 1)}
            if vloss < best_loss:
                best, best_loss = t, vloss
                b.save_model(os.path.join(out, "booster_cumulative.json"))
            log(a.what, f"trial {t:2d} val {vloss:.5f} {time.time() - t0:.0f} s")
        bb = xgb.Booster()
        bb.load_model(os.path.join(out, "booster_cumulative.json"))
        S, S1 = SRS.cum_predict(bb, T, inp, np.arange(len(track)))
        np.savez_compressed(os.path.join(out, "start.npz"), S=S.astype(np.float32), S1=S1.astype(np.float32))
        e.update(best_trial=best, best_val_loss=best_loss, nodes=SRS.nodes(bb))
        rec["windows"]["all"] = e
    rec["wall_s"] = round(time.time() - t00, 1)
    json.dump(rec, open(os.path.join(out, "record.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(out, "record.json.tmp"), os.path.join(out, "record.json"))
    log(out, "done", rec["wall_s"], "s")


if __name__ == "__main__":
    main()
