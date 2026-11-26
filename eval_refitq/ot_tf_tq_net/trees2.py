"""(trees2.py: trees.py with the start-radius validation loss computed one threshold at a time, for memory; the
 same trials, settings and choice. Written 2026-11-26 for the _OTBRGBL shared layout.)

trees_OT: one forest per head on the common list_OT (PLAN.md section 4), 20 trials, the best by validation loss.

  python -B trees.py <head> [--trials 20] [--depth D] [--rounds N] [--inputs all|hw7] [--tag NAME]
heads: clean | width_<p> | start | corr_<p>   with p in d0 z0 tanl rinv phi
  -> out/trees/<name>/{best.json (booster), pred.npz (F on every track), record.json}

Recipes (the SmartPixels tree recipes):
  clean    logistic, 100 x depth 3 (or --depth 4), eta 0.1, hist
  width    Gaussian likelihood of the winsorised residual (99.5 % |r| on training tracks), F = log sigma_hat, Fisher
           scoring (grad 1 - r^2 exp(-2F), hess 2), base = log of the training spread; matched tracks; 100 x 3
  start    cumulative form: rows (track, threshold), inputs + ln R with a falling monotone constraint, label r_prod > R,
           tracks with a particle; prompt tracks (r_prod < 0.01 cm) thinned to a quarter with weight 4; depth 4, 150
  corr     Huber (delta 1) of (f - t) / sigma_track, t = truth - fit in the width units, sigma_track = the KF's own
           sqrt(cov) (a weight only), t / sigma clipped to +-20; matched tracks; 100 x 3
Trials: trial 0 deterministic; trials 1..19 subsample and colsample_bynode 0.8, seed = trial (start: thinning seed
1000 + trial). The choice uses validation tracks only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402

PARAMS = ("d0", "z0", "tanl", "rinv", "phi")
WINSOR = 99.5
SIGD0_PROMPT = 0.0         # _OTBRGBL deviation 7(a); set by --sigd0-prompt


def load():
    z = np.load(os.path.join(C.OUT, C.FEAT))
    return {k: z[k] for k in z.files}


def problem(Z, head):
    """(rows' X, label/target, weight, track index, kind, extra) for the training-style rows of all tracks."""
    tr = Z["role"] == 0
    if head == "clean":
        return {"kind": "clean", "y": Z["y"].astype(np.float64)}
    if head.startswith("width_"):
        k = PARAMS.index(head[6:])
        Rk = Z["R"][:, k]
        cap = float(np.nanpercentile(np.abs(Rk[tr]), WINSOR))
        Rw = np.clip(Rk, -cap, cap)
        base = float(np.log(np.nanstd(Rw[tr & np.isfinite(Rw)])))
        return {"kind": "width", "r": Rw, "cap": cap, "base": base, "m": np.isfinite(Rk)}
    if head == "widthc_d0":                 # the d0 width around the d0 correction forest's estimate (fit + output)
        Rk = Z["R"][:, 0]
        Fc = np.load(os.path.join(C.OUT, "trees", "corr_d0_d3_n100" + ("_s500" if SIGD0_PROMPT else "") + "_" + C.TAG,
                                  "pred.npz"))["F"]
        Rc = Rk + Fc
        cap = float(np.nanpercentile(np.abs(Rc[tr]), WINSOR))
        Rw = np.clip(Rc, -cap, cap)
        base = float(np.log(np.nanstd(Rw[tr & np.isfinite(Rw)])))
        return {"kind": "width", "r": Rw, "cap": cap, "base": base, "m": np.isfinite(Rk)}
    if head.startswith("corr_"):
        k = PARAMS.index(head[5:])
        t = -Z["R"][:, k]                              # truth - fit
        s = Z["sig"][:, k]
        if SIGD0_PROMPT and k == 0:                    # _OTBRGBL deviation 7(a): the prompt chain's d0 unit
            s = np.where(Z["chain"] == 0, SIGD0_PROMPT, s)
        ok = np.isfinite(t) & (s > 0)
        tn = np.clip(np.where(ok, t / np.where(ok, s, 1), 0.0), -20, 20)
        return {"kind": "corr", "t": np.where(ok, tn * np.where(ok, s, 1), 0.0), "s": np.where(ok, s, 1.0), "m": ok}
    if head == "start":
        return {"kind": "start"}
    raise ValueError(head)


def width_obj(r, base):
    def obj(pred, dm):
        F = pred + base
        rr = r[dm.idx]
        return 1 - rr * rr * np.exp(-2 * F), np.full_like(F, 2.0)
    return obj


def corr_obj(t, s, c2, w=None):
    """Huber of (f - t) / s, times the constant c2 = median(s)^2 so that a typical track's Hessian is ~1 (the Newton
    step is unchanged; min_child_weight then counts tracks, as for the other heads)."""
    def obj(pred, dm):
        i = dm.idx
        z = (pred - t[i]) / s[i]
        inside = np.abs(z) <= 1
        ww = 1.0 if w is None else w[i]
        return ww * c2 * np.clip(z, -1, 1) / s[i], ww * c2 * np.where(inside, 1.0, 0.05) / s[i] ** 2
    return obj


def width_loss(F, r):
    return F + 0.5 * r * r * np.exp(-2 * F)


def huber(z):
    a = np.abs(z)
    return np.where(a <= 1, 0.5 * z * z, a - 0.5)


def start_rows(Z, X, idx, thin_seed=None):
    """Rows (track, threshold): the inputs X of the track and ln R (last column)."""
    R = Z["thresholds"]
    rp = Z["r_prod"]
    idx = idx[np.isfinite(rp[idx])]
    w = np.ones(len(idx))
    if thin_seed is not None:
        prompt = rp[idx] < 0.01
        keep = ~prompt | (np.random.default_rng(thin_seed).integers(0, 4, len(idx)) == 0)
        idx, w = idx[keep], np.where(prompt[keep], 4.0, 1.0)
    n, m = len(idx), X.shape[1]
    Xr = np.empty((n * len(R), m + 1), np.float32)
    for k, Rk in enumerate(R):
        Xr[k * n:(k + 1) * n, :m] = X[idx]
        Xr[k * n:(k + 1) * n, m] = np.log(Rk)
    X = Xr
    y = np.concatenate([(rp[idx] > Rk).astype(np.float32) for Rk in R])
    W = np.tile(w, len(R))
    I = np.tile(idx, len(R))
    return X, y, W, I


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("head")
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--depth", type=int, default=None)
    ap.add_argument("--rounds", type=int, default=None)
    ap.add_argument("--inputs", default="all")
    ap.add_argument("--tag", default="")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--trial-range", default="", help="a:b -- train only trials a..b-1, save each (memory: one process "
                    "per chunk of trials)")
    ap.add_argument("--collect", action="store_true", help="choose the best of the saved trials, predict, write the record")
    ap.add_argument("--sigd0-prompt", type=float, default=0.0, help="_OTBRGBL deviation 7(a): prompt-chain d0 unit [um]")
    ap.add_argument("--flat", action="store_true", help="diagnostic (corr heads): loss weighted flat in |true d0| (0-1 mm)")
    a = ap.parse_args()
    global SIGD0_PROMPT
    SIGD0_PROMPT = a.sigd0_prompt
    import xgboost as xgb
    Z = load()
    names = list(Z["names"])
    cols = list(range(len(names))) if a.inputs == "all" else [names.index(n) for n in Z["hw7"]]
    C.refuse_truth_inputs([names[j] for j in cols])
    X = Z["X"][:, cols]
    P = problem(Z, a.head)
    kind = P["kind"]
    extra = []
    if kind == "start":            # the start-radius MVA's own extra input, as the network's late input: |d0|
        X = np.column_stack([X, Z["absd0"].astype(np.float32)]).astype(np.float32)
        extra = ["abs_d0"]
        C.refuse_truth_inputs(extra)
    depth = a.depth or (4 if kind == "start" else 3)
    rounds = a.rounds or (150 if kind == "start" else 100)
    name = a.tag or f"{a.head}_d{depth}_n{rounds}{'' if a.inputs == 'all' else '_' + a.inputs}{'_flat' if a.flat else ''}{'_s500' if a.sigd0_prompt else ''}_{C.TAG}"
    if a.dry:
        name += "_dry"
        a.trials = 2
    out = os.path.join(C.OUT, "trees", name)
    if os.path.exists(os.path.join(out, "record.json")):
        C.log(name, "done already")
        return
    trials = range(a.trials)
    if a.trial_range:
        lo, hi = (int(x) for x in a.trial_range.split(":"))
        trials = range(lo, hi)
    if a.collect:
        trials = range(0)
    os.makedirs(out, exist_ok=True)
    role = Z["role"]
    tr, va = np.flatnonzero(role == 0), np.flatnonzero(role == 1)
    if a.dry:
        tr = np.random.default_rng(0).choice(tr, 20000, replace=False)
    base = {"tree_method": "hist", "max_depth": depth, "eta": 0.1, "nthread": 3, "max_bin": 256}
    rec = {"name": name, "head": a.head, "kind": kind, "depth": depth, "rounds": rounds, "inputs": [names[j] for j in cols] + extra,
           "trials": [], "tracks": "OT"}
    best = (np.inf, None, -1)
    t0 = time.time()
    if kind == "start" and len(trials):
        vah = va[np.isfinite(Z["r_prod"][va])]
        Xv = np.column_stack([X[vah], np.zeros(len(vah), np.float32)]).astype(np.float32)
        yvas = [(Z["r_prod"][vah] > Rk).astype(np.float32) for Rk in Z["thresholds"]]
    for trial in trials:
        par = dict(base, seed=trial, **({"subsample": 0.8, "colsample_bynode": 0.8} if trial else {}))
        if kind == "clean":
            par.update(objective="binary:logistic", eval_metric="logloss")
            b = xgb.train(par, xgb.DMatrix(X[tr], label=P["y"][tr]), num_boost_round=rounds)
            p = np.clip(b.predict(xgb.DMatrix(X[va])), 1e-7, 1 - 1e-7)
            yv = P["y"][va]
            vloss = float(-np.mean(yv * np.log(p) + (1 - yv) * np.log(1 - p)))
        elif kind == "width":
            trm = tr[P["m"][tr]]
            dm = xgb.DMatrix(X[trm])
            dm.idx = trm
            par.update(base_score=0.0, disable_default_eval_metric=1)
            b = xgb.train(par, dm, num_boost_round=rounds, obj=width_obj(P["r"], P["base"]))
            vam = va[P["m"][va]]
            F = b.predict(xgb.DMatrix(X[vam]), output_margin=True) + P["base"]
            vloss = float(np.mean(width_loss(F, P["r"][vam])))
        elif kind == "corr":
            trm = tr[P["m"][tr]]
            dm = xgb.DMatrix(X[trm])
            dm.idx = trm
            par.update(base_score=0.0, disable_default_eval_metric=1)
            c2 = float(np.median(P["s"][trm]) ** 2)
            rec["loss_scale"] = c2
            wflat = None
            if a.flat:
                import net as NT
                wflat = NT.flat_weights(np.abs(Z["truth"][:, 0]), np.isin(np.arange(len(role)), trm))
            b = xgb.train(par, dm, num_boost_round=rounds, obj=corr_obj(P["t"], P["s"], c2, wflat))
            vam = va[P["m"][va]]
            f = b.predict(xgb.DMatrix(X[vam]), output_margin=True)
            vloss = float(np.mean(huber((f - P["t"][vam]) / P["s"][vam])))
        else:
            Xs, ys, Ws, Is = start_rows(Z, X, tr, thin_seed=1000 + trial)
            mono = "(" + ",".join(["0"] * X.shape[1] + ["-1"]) + ")"
            par.update(objective="binary:logistic", eval_metric="logloss", monotone_constraints=mono)
            dtr = xgb.QuantileDMatrix(Xs, label=ys, weight=Ws, max_bin=256)
            del Xs
            b = xgb.train(par, dtr, num_boost_round=rounds)
            del dtr
            ls = []
            for Rk, yvk in zip(Z["thresholds"], yvas):
                Xv[:, -1] = np.log(Rk)
                p = np.clip(b.predict(xgb.DMatrix(Xv)), 1e-7, 1 - 1e-7)
                ls.append(-(yvk * np.log(p) + (1 - yvk) * np.log(1 - p)))
            vloss = float(np.mean(np.concatenate(ls)))
        rec["trials"].append({"trial": trial, "val_loss": vloss})
        C.log(name, f"trial {trial}: val {vloss:.6f} ({time.time() - t0:.0f} s)")
        if a.trial_range:
            b.save_model(os.path.join(out, f"trial_{trial}.json"))
            json.dump({"trial": trial, "val_loss": vloss}, open(os.path.join(out, f"trial_{trial}.loss.json"), "w"))
            del b
            continue
        if vloss < best[0]:
            best = (vloss, b, trial)
    if a.trial_range:
        return
    if a.collect:
        for k in range(a.trials):
            r = json.load(open(os.path.join(out, f"trial_{k}.loss.json")))
            rec["trials"].append(r)
            if r["val_loss"] < best[0]:
                best = (r["val_loss"], None, k)
        bb = xgb.Booster()
        bb.load_model(os.path.join(out, f"trial_{best[2]}.json"))
        best = (best[0], bb, best[2])
    vloss, b, trial = best
    rec["best_trial"], rec["best_val_loss"] = trial, vloss
    b.save_model(os.path.join(out, "best.json"))
    # predictions on every track (margins; width: + base)
    n = len(role)
    if kind == "start":
        F = np.full((n, len(Z["thresholds"])), np.nan, np.float32)
        for k, Rk in enumerate(Z["thresholds"]):
            for i0 in range(0, n, 50000):
                j = np.arange(i0, min(i0 + 50000, n))
                F[j, k] = b.predict(xgb.DMatrix(np.column_stack([X[j], np.full(len(j), np.log(Rk), np.float32)])))
        np.savez_compressed(os.path.join(out, "pred.npz"), S=F)
    else:
        F = np.concatenate([b.predict(xgb.DMatrix(X[i0:i0 + 50000]), output_margin=True) for i0 in range(0, n, 50000)])
        if kind == "width":
            F = F + P["base"]
            rec["base"], rec["cap"] = P["base"], P["cap"]
        np.savez_compressed(os.path.join(out, "pred.npz"), F=F.astype(np.float64))
    rec["wall_s"] = round(time.time() - t0, 1)
    rec["split_nodes"] = int(sum(len([1 for line in t.split("\n") if "[" in line]) for t in b.get_dump()))
    json.dump(rec, open(os.path.join(out, "record.json"), "w"), indent=1)
    C.log(name, "best trial", trial, "val", vloss, "split nodes", rec["split_nodes"], f"{rec['wall_s']} s")


if __name__ == "__main__":
    main()
