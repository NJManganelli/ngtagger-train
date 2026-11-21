"""Learning curve of the six track-quality heads, and the same at about 3x the tree complexity
(doc-archive/two-layer-track-heads/results/learning_curve.md).

The deterministic recipe (retrain_heads.py's trial 0: joint_heads.fit at lambda 0, XGBoost hist depth 3, 100 rounds,
learning rate 0.1, no subsampling) on nested subsets of the TRAINING EVENTS: fractions FRACS, REPEATS random event
orders, each nested over the fractions. Validation and test events fixed; TTbar files 4 and 6 out of training and
evaluation, as in the recipe. Each subset model is trained with its own Problem (winsorisation cap and constants from
its own training tracks), as the recipe would be at that sample size; every model is scored on the same test events
with the full sample's Problem, so every point has one metric: per head the information over the constant (nats per
track, as seed_spread.md), the width heads' effective width W = exp(L - 1/2) and 1-sigma coverage, the clean head's AUC.

Capacity shapes at about BUDGET x the comparators of today's model (internal nodes summed over every tree of the six
outputs), fixed at the full sample on the validation events only (learning rate from a small grid by the recipe's
rule, the five width heads' validation information; rounds from the node budget), then trained unchanged at every
subset.

  [TAGGER_SP_COLLECTION=prompt] python learning_curve.py run --mask AAAA [--no-shapes] --out DIR
  SPIXBITS_Q_VERSION=p2x python learning_curve.py run --quant AAAA:alloc_4444 [--no-shapes] --out DIR
  python learning_curve.py fit --out DIR
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FRACS = (0.125, 0.25, 0.5, 0.75, 1.0)
REPEATS = 5
BUDGET = 3.0
SHAPES = {"d3_300": (3, (0.02, 0.033, 0.05, 0.1)), "d4": (4, (0.03, 0.05, 0.1, 0.2)), "d5": (5, (0.03, 0.05, 0.1, 0.2))}
REG = slice(1, 6)
N_BOOT = 200
SCALES = (2, 3, 5)
CGRID = np.arange(0.1, 2.0001, 0.02)


def log(*a):
    print(time.strftime("%F %T"), *a, flush=True)


# ---------------------------------------------------------------- the datasets
def nano_dataset(mask):
    """The retrained recipe's inputs (notruncfloat: the nano columns) of one detector scenario and collection."""
    sys.path.insert(0, str(HERE))
    import uproot
    import build as BD
    import common as C
    import joint_heads as J
    import twolayer_eval as E
    from ngtagger.train import trackmva as tm
    root, _ = E.sources("retrained", mask)
    C.OUT = str(root)
    coll = J.coll_of(mask)
    man = json.load(open(C.manifest_path(mask)))
    with uproot.open(man["files"][0][2]) as f:                     # the inputs' titles screened again for truth
        tm.refuse_truth_inputs(f["Events"], C.FAMILY, "", BD.base_only(mask))
    T = E.load(mask)
    y, R, k_bend = J.targets(T, coll)
    return J, {"name": f"{mask}_{C.COLLECTION}", "X": J.features(T, coll), "y": y, "R": R, "test": T["_test"],
               "val": T["_val"], "left_out": T["_left_out"], "key": T["_key"], "windows": tm.windows(T, coll),
               "k_bend": k_bend, "inputs": "nano columns (notruncfloat)", "collection": C.COLLECTION}


def quant_dataset(scen, name):
    """The per-quantization-scenario recipe's inputs (the replay's tracks, enlarged prompt sample) of one scenario."""
    sys.path.insert(0, str(HERE.parent / "spixbits"))
    import retrain_heads_q as RQ
    import ext_scan as XS                                # the replay first, as retrain_heads_q.one
    import study as ST                                   # noqa: F401
    import heads as HD
    XS.VERSION = RQ.VERSION
    D = RQ.problem_data(*RQ.load_tracks(XS.out_root(), scen, RQ.files(), name),
                        dict(np.load(RQ.ROOT / "event_split.npz")))
    HD.expect_collection(XS.COLLECTIONS[RQ.VERSION])          # the scan's collection, declared as ext_scan does
    HD.refuse_truth(f"/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_{scen}_f05_100ev.root")
    J = importlib.import_module("joint_heads")
    win = {"prompt": np.abs(D["d0"]) <= 0.02, "displaced": np.abs(D["d0"]) > 0.02}
    return J, {"name": f"{scen}_{RQ.VERSION}_{name}", "X": D["X"], "y": D["y"], "R": D["R"], "test": D["test"],
               "val": D["val"], "left_out": np.zeros(len(D["y"]), bool), "key": D["key"], "windows": win,
               "k_bend": D["k_bend"], "inputs": f"replay, {name}, scan {RQ.VERSION}", "collection": "prompt"}


# ---------------------------------------------------------------- training and scoring
def predict(b, X, rounds=None):
    import xgboost as xgb
    kw = {} if rounds is None else {"iteration_range": (0, rounds)}
    return b.predict(xgb.DMatrix(X), output_margin=True, **kw)


def node_counts(b, K):
    """Internal nodes (comparators) per round, summed over the round's K single-output trees."""
    d = b.get_dump()
    assert len(d) % K == 0
    return np.array([t.count("<") for t in d]).reshape(-1, K).sum(1)


def set_xgb(J, base, depth, eta):
    J.XGB.clear()
    J.XGB.update(base, max_depth=depth, eta=eta)


def run(a):
    if a.quant:
        J, D = quant_dataset(*a.quant.split(":"))
    else:
        J, D = nano_dataset(a.mask)
    out = Path(a.out) / D["name"]
    out.mkdir(parents=True, exist_ok=True)
    base = dict(J.XGB, nthread=int(os.environ.get("NTHREAD", "4")))
    K = len(J.head_list())
    X, y, R, key = D["X"], D["y"], D["R"], D["key"]
    for w, sel in D["windows"].items():
        if (out / f"{w}.json").exists():
            continue
        t_w = time.time()
        tr_full = np.flatnonzero(sel & ~D["test"] & ~D["val"] & ~D["left_out"])
        va = np.flatnonzero(sel & D["val"] & ~D["left_out"])
        te = np.flatnonzero(sel & D["test"] & ~D["left_out"])
        Pf = J.Problem(y, R, tr_full)
        heads = [h[0] for h in Pf.heads]
        ev_te, inv = np.unique(key[te], return_inverse=True)
        Lc = Pf.track_losses(np.tile(Pf.base, (len(te), 1)), te)
        per_event = lambda L: np.stack([np.bincount(inv, weights=np.nan_to_num(L[:, k]), minlength=len(ev_te))  # noqa: E731
                                        for k in range(K)], 1)
        cnt = per_event(np.isfinite(Lc).astype(float))
        ev_tr = np.unique(key[tr_full])
        orders = [np.random.default_rng(20261121 + r).permutation(ev_tr) for r in range(REPEATS)]
        rec = {"dataset": D["name"], "inputs": D["inputs"], "collection": D["collection"], "window": w, "heads": heads,
               "k_bend": D["k_bend"], "n_train_tracks": int(len(tr_full)), "n_train_events": int(len(ev_tr)),
               "n_val_tracks": int(len(va)), "n_test_tracks": int(len(te)), "n_test_events": int(len(ev_te)),
               "fracs": FRACS, "repeats": REPEATS, "models": [], "shapes": {}}
        arrays = {"S": [], "COV": [], "clean": []}

        def score(b, tr, shape, frac, rep, rounds, t0):
            Ft, Fv = predict(b, X[te], rounds), predict(b, X[va], rounds)
            L = Pf.track_losses(Ft, te)
            cov = np.zeros_like(L)
            mt = Pf.matched[te]
            for j, (_, kind, prm) in enumerate(Pf.heads):
                if kind == "width":
                    cov[:, j] = mt & (np.abs(Pf.resid(Ft, te, prm)) < np.exp(Ft[:, j]))
            arrays["S"].append(per_event(L))
            arrays["COV"].append(per_event(cov))
            arrays["clean"].append(Ft[:, 0].astype(np.float32))
            nodes = node_counts(b, K)[:rounds].sum() if rounds else node_counts(b, K).sum()
            rec["models"].append({"shape": shape, "frac": frac, "repeat": rep, "n_train_tracks": int(len(tr)),
                                  "n_train_events": int(len(np.unique(key[tr]))), "nodes": int(nodes),
                                  "info_val": Pf.info(Fv, va).tolist(), "fit_s": round(time.time() - t0, 2)})

        # today's model at the full sample, then the capacity shapes fixed on the validation events
        set_xgb(J, base, 3, 0.1)
        P = J.Problem(y, R, tr_full)
        b0 = J.fit(X, P, tr_full, "A", 0.0)
        base_nodes = int(node_counts(b0, K).sum())
        rec["base_nodes"] = base_nodes
        shapes = {"base": (3, 0.1, J.ROUNDS)}
        for name, (depth, etas) in ({} if a.no_shapes else SHAPES).items():
            cands = []
            rmax = 300 if name == "d3_300" else int(np.ceil(1.3 * BUDGET * base_nodes / (K * (2 ** depth - 1))))
            for eta in etas:
                set_xgb(J, base, depth, eta)
                t0 = time.time()
                b = J.fit(X, P, tr_full, "A", 0.0, rounds=rmax)
                cum = np.cumsum(node_counts(b, K))
                r = rmax if name == "d3_300" else int(np.argmin(np.abs(cum - BUDGET * base_nodes))) + 1
                iv = Pf.info(predict(b, X[va], r), va)
                cands.append({"eta": eta, "rounds": r, "nodes": int(cum[r - 1]), "info_val": iv.tolist(),
                              "score": float(iv[REG].sum()), "fit_s": round(time.time() - t0, 1)})
            best = max(cands, key=lambda c: c["score"])
            shapes[name] = (depth, best["eta"], best["rounds"])
            rec["shapes"][name] = {"depth": depth, "eta": best["eta"], "rounds": best["rounds"], "candidates": cands}
            log(D["name"], w, name, "eta", best["eta"], "rounds", best["rounds"], "nodes", best["nodes"],
                f"= {best['nodes'] / base_nodes:.2f} x")
        rec["shapes"]["base"] = {"depth": 3, "eta": 0.1, "rounds": J.ROUNDS, "nodes": base_nodes}
        for frac in FRACS:
            for rep in range(REPEATS if frac < 1 else 1):
                n_ev = int(np.ceil(frac * len(ev_tr)))
                tr = tr_full[np.isin(key[tr_full], orders[rep][:n_ev])] if frac < 1 else tr_full
                P = J.Problem(y, R, tr)
                for name, (depth, eta, rounds) in shapes.items():
                    t0 = time.time()
                    if name == "base" and frac == 1:
                        b = b0
                    else:
                        set_xgb(J, base, depth, eta)
                        b = J.fit(X, P, tr, "A", 0.0, rounds=rounds)
                    score(b, tr, name, frac, rep, rounds, t0)
            log(D["name"], w, "fraction", frac, "done")
        np.savez_compressed(out / f"{w}.npz", S=np.stack(arrays["S"]), COV=np.stack(arrays["COV"]),
                            clean=np.stack(arrays["clean"]), Sc=per_event(Lc), cnt=cnt, inv=inv, y=y[te].astype(np.int8))
        rec["seconds"] = round(time.time() - t_w, 1)
        json.dump(rec, open(out / f"{w}.json.tmp", "w"), indent=1)
        os.replace(out / f"{w}.json.tmp", out / f"{w}.json")
        log(D["name"], w, f"window done in {rec['seconds']:.0f} s")
    J.XGB.clear()
    J.XGB.update(base)


# ---------------------------------------------------------------- the curves
def wauc(order, ys, w):
    """AUC with per-track weights w, the tracks sorted by score (order) once (continuous scores: no ties)."""
    ws = w[order]
    pos, neg = ws * ys, ws * (1 - ys)
    below = np.cumsum(neg) - neg
    return float((pos * below).sum() / (pos.sum() * neg.sum()))


def powfit(x, v):
    """v = v_inf - beta * x^-c (beta >= 0; c on CGRID, v_inf and beta by least squares): (c, v_inf, beta)."""
    u = -x[None, :] ** -CGRID[:, None]                        # (n_c, n)
    um, vm = u.mean(1), v.mean()
    beta = ((u - um[:, None]) * (v - vm)).sum(1) / ((u - um[:, None]) ** 2).sum(1)
    beta = np.maximum(beta, 0.0)
    vi = vm - beta * um
    sse = ((vi[:, None] + beta[:, None] * u - v) ** 2).sum(1)
    k = int(np.argmin(sse))
    return float(CGRID[k]), float(vi[k]), float(beta[k])


def curve(x, v):
    """Fit, the gains at SCALES over the current sample (x = 1), and the leave-last-out check (fit on x < 1, the
    prediction at x = 1 against the measured point)."""
    c, vi, beta = powfit(x, v)
    m = x < 1
    _, vi2, b2 = powfit(x[m], v[m])
    return {"c": c, "v_inf": vi, "beta": beta, "gains": np.array([beta * (1 - sc ** -c) for sc in SCALES]),
            "llo_residual": float(v[~m].mean() - (vi2 - b2)), "v_full": float(v[~m].mean())}


# the readouts: (name, column of the readout arrays, sign that makes higher better, fitted?)
def quantities(heads):
    width = range(1, len(heads))
    return ([(f"{h}|info", ("info", j), 1, True) for j, h in enumerate(heads)] + [("clean|auc", ("auc", 0), 1, True)]
            + [(f"{heads[j]}|logW", ("logW", j), -1, True) for j in width]
            + [(f"{heads[j]}|coverage", ("coverage", j), 1, False) for j in width])


def fit_window(rec, Z):
    models = rec["models"]
    shp = np.array([m["shape"] for m in models])
    frac = np.array([m["frac"] for m in models])
    rep = np.array([m["repeat"] for m in models])
    x = np.array([m["n_train_events"] for m in models], float) / rec["n_train_events"]
    S, COV, Sc, cnt, clean, inv = Z["S"], Z["COV"], Z["Sc"], Z["cnt"], Z["clean"], Z["inv"]
    yte = Z["y"].astype(float)
    orders = [np.argsort(c) for c in clean]
    ys = [yte[o] for o in orders]
    n_ev = len(Sc)

    def readouts(wev):
        n = wev @ cnt
        Lm = np.einsum("e,mek->mk", wev, S) / n
        return {"info": (wev @ Sc) / n - Lm, "logW": Lm - 0.5, "coverage": np.einsum("e,mek->mk", wev, COV) / n,
                "auc": np.array([[wauc(o, y_, wev[inv])] for o, y_ in zip(orders, ys)])}

    shapes = list(dict.fromkeys(shp.tolist()))
    idx = {s: np.flatnonzero(shp == s) for s in shapes}
    full = {s: idx[s][frac[idx[s]] == 1][0] for s in shapes}

    def points(s, v, draw=None):
        ii = []
        for f in FRACS:
            jj = idx[s][frac[idx[s]] == f]
            ii.append(jj if f == 1 or draw is None else np.array([jj[rep[jj] == r][0] for r in draw[f]]))
        ii = np.concatenate(ii)
        return x[ii], v[ii]

    rng = np.random.default_rng(7)
    reps = []
    for _ in range(N_BOOT):
        wev = rng.multinomial(n_ev, np.full(n_ev, 1 / n_ev)).astype(float)
        reps.append((readouts(wev), {f: rng.integers(0, REPEATS, REPEATS) for f in FRACS if f < 1}))
    nominal = readouts(np.ones(n_ev))
    out = {"heads": rec["heads"], "shapes": {s: {"nodes_full": int(models[full[s]]["nodes"]), "q": {}} for s in shapes}}
    for name, (arr, j), sign, fitted in quantities(rec["heads"]):
        pred = {}                                             # (shape) -> (N_BOOT, len(SCALES)) predicted readout
        for s in shapes:
            v = sign * nominal[arr][:, j]
            show = np.exp(sign * v) if arr == "logW" else sign * v          # W itself for the width readout
            r = {"per_frac": {str(f): {"x": float(x[idx[s][frac[idx[s]] == f]].mean()),
                                       "mean": float(show[idx[s][frac[idx[s]] == f]].mean()),
                                       "sd": float(show[idx[s][frac[idx[s]] == f]].std(ddof=1)) if f < 1 else 0.0}
                                  for f in FRACS},
                 "full": float(show[full[s]]),
                 "full_test_sd": float(np.std([(np.exp(R[arr][full[s], j]) if arr == "logW" else R[arr][full[s], j])
                                               for R, _ in reps]))}
            if s != "base":
                d = [(R[arr][full[s], j] - R[arr][full["base"], j]) for R, _ in reps]
                r["vs_base_full"] = float(nominal[arr][full[s], j] - nominal[arr][full["base"], j])
                r["vs_base_full_sd"] = float(np.std(d))
            if fitted:
                cur = curve(*points(s, v))
                boot = [curve(*points(s, sign * R[arr][:, j], draw)) for R, draw in reps]
                g = np.array([b["gains"] for b in boot])
                pred[s] = np.array([b["v_full"] + b["gains"] for b in boot])
                r.update(fit={k: cur[k] for k in ("c", "v_inf", "beta")},
                         gains=dict(zip(map(str, SCALES), cur["gains"].tolist())),
                         gains_sd=dict(zip(map(str, SCALES), g.std(0).tolist())),
                         gains_p16_p84=dict(zip(map(str, SCALES), np.percentile(g, [16, 84], axis=0).T.tolist())),
                         llo_residual=cur["llo_residual"], llo_residual_sd=float(np.std([b["llo_residual"] for b in boot])),
                         pred_at={str(sc): cur["v_full"] + cur["gains"][k] for k, sc in enumerate(SCALES)})
            out["shapes"][s]["q"][name] = r
        if fitted:                                            # capacity against today's model at 2x, 3x, 5x the sample
            for s in shapes:
                if s == "base":
                    continue
                r, rb = out["shapes"][s]["q"][name], out["shapes"]["base"]["q"][name]
                dd = pred[s] - pred["base"]
                r["vs_base_at"] = {str(sc): r["pred_at"][str(sc)] - rb["pred_at"][str(sc)] for sc in SCALES}
                r["vs_base_at_sd"] = dict(zip(map(str, SCALES), dd.std(0).tolist()))
    return out


def fit(a):
    res = {}
    for d in sorted(Path(a.out).iterdir()):
        if not d.is_dir():
            continue
        for js in sorted(d.glob("*.json")):
            rec = json.load(open(js))
            Z = dict(np.load(js.with_suffix(".npz")))
            log("fit", d.name, js.stem)
            res[f"{d.name}/{js.stem}"] = {"record": {k: v for k, v in rec.items() if k != "models"},
                                          "curves": fit_window(rec, Z)}
    json.dump(res, open(Path(a.out) / "curves.json", "w"), indent=1, default=float)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--mask")
    g.add_argument("--quant", help="detector scenario:quantization scenario, e.g. AAAA:alloc_4444")
    r.add_argument("--no-shapes", action="store_true", help="today's model only (no capacity shapes)")
    r.add_argument("--out", required=True)
    f = sub.add_parser("fit")
    f.add_argument("--out", required=True)
    a = ap.parse_args()
    {"run": run, "fit": fit}[a.cmd](a)


if __name__ == "__main__":
    main()
