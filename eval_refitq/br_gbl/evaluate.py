"""Evaluate every trained size on the test files (TTbar 9, 10) next to the OT track and seedlessRefit as stored.

  python -B evaluate.py [--boot 200]
For each (target, fill order, angle inputs, depth, trees): the learning rate is chosen on the validation file (TTbar 8)
by the core width of all matched tracks. Then on the test tracks: core width (half the 16-84 % interval) and 95 %
width (half the 2.5-97.5 % interval) of (estimate - truth) per class of track, with event-bootstrap errors, and paired
errors of differences. TRUTH is used here only to evaluate. Writes eval/results.json.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re

import numpy as np

import drb
import train
from build_table import disk_guard
from check_slots import classes, load

SCALE = {"d0": 1e4, "z0": 1e4, "rInv": 1e5, "phi": 1e3, "tanL": 1e3}          # micrometres; 1e-5/cm; mrad; 1e-3
STD_SLOPE = {"d0": 3.0, "z0": 10.0, "rInv": 0.0, "phi": 0.0, "tanL": 0.0}
REFIT_COL = {"d0": 0, "z0": 1, "rInv": 2, "phi": 3, "tanL": 4}


def widths(R, q=(0.16, 0.84, 0.025, 0.975)):
    """R [n, k] -> core [k], w95 [k]."""
    if len(R) < 40:
        return np.full(R.shape[1], np.nan), np.full(R.shape[1], np.nan)
    Q = np.quantile(R, q, axis=0)
    return (Q[1] - Q[0]) / 2, (Q[3] - Q[2]) / 2


def residual(target, est, truth):
    d = est - truth[:, train.TRUTH_COL[target]]
    if target == "phi":
        d = drb.FC.wrap(d)
    return d * SCALE[target]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    disk_guard()
    logs = {}
    for p in sorted(glob.glob(os.path.join(drb.OUT, "logs", "*.json"))):
        n = os.path.basename(p)[:-5]
        if re.search(r"_dry|_onefile|_memtest", n):
            continue
        logs[n] = json.load(open(p))
    V = load(["truth", "ot", "ids"], roles=("val",))
    T = load(["truth", "ot", "ids", "refit", "cross"], roles=("test",))
    vm = V["truth"][:, 0] > 0
    cls = classes(T["truth"])
    aeta = np.abs(T["ids"][:, 4])
    # group the trainings into configurations
    conf = {}
    for n, L in logs.items():
        g = L["args"]
        std = (g["loss"] == "huber" and abs(g.get("slope", 0.0) - STD_SLOPE[g["target"]]) < 1e-9 and g.get("empty", "sentinel") == "sentinel"
               and not g["surfaces"] and not g["name_tag"] and not g.get("weight", ""))
        fam = "scan" if std else "other"
        P = np.load(os.path.join(drb.OUT, "eval", "pred_" + n + ".npz"))
        otv = V["ot"][:, drb.OT_FEAT.index("ot_" + g["target"])].astype(np.float64)
        for k in P.files:
            if not k.startswith("val_pred_n"):
                continue
            nt = int(k[10:])
            vc = drb.core(residual(g["target"], otv + P[k], V["truth"])[vm])
            key = (fam, g["target"], g["order"], g["angles"], g["depth"], nt, g["frac"], bool(g["htt"]),
                   "" if std else n)
            conf.setdefault(key, []).append((vc, g["lr"], n, L))
    res = {"estimators": {}, "choices": {}}
    est = {t: {} for t in SCALE}                 # target -> name -> residual array on all test tracks
    for t in SCALE:
        ot = T["ot"][:, drb.OT_FEAT.index("ot_" + t)].astype(np.float64)
        est[t]["OT track"] = residual(t, ot, T["truth"])
        est[t]["seedlessRefit"] = residual(t, T["refit"][:, REFIT_COL[t]], T["truth"])
    for key, cands in sorted(conf.items()):
        fam, t, order, ang, depth, nt, frac, htt, extra = key
        vc, lr, n, L = min(cands, key=lambda c: c[0])
        P = np.load(os.path.join(drb.OUT, "eval", "pred_" + n + ".npz"))
        assert np.array_equal(P["test_ids"][:, 1:], T["ids"][:, :3]), "test track order differs"
        ot = T["ot"][:, drb.OT_FEAT.index("ot_" + t)].astype(np.float64)
        name = (f"{t}|{order}|ang{ang}|d{depth}|n{nt}" + (f"|frac{frac:g}" if frac < 1 else "")
                + ("|htt" if htt else "") + (f"|{extra}" if extra else ""))
        est[t][name] = residual(t, ot + P[f"test_pred_n{nt}"], T["truth"])
        res["choices"][name] = {"family": fam, "target": t, "order": order, "angles": ang, "depth": depth, "trees": nt,
                                "frac": frac, "htt": htt, "lr": lr, "model": n, "val_core_all_matched": vc,
                                "candidates": [(c[1], c[0], c[2]) for c in cands], "n_train": L["n_train"],
                                "seconds_train": L["seconds_train"], "peak_rss_GB": L["peak_rss_GB"]}
    # bootstrap over events
    ev = (T["ids"][:, 0] * 1000 + T["ids"][:, 1]).astype(int)
    uev, inv = np.unique(ev, return_inverse=True)
    order_ix = np.argsort(inv, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(7)
    draws = [rng.integers(0, len(uev), len(uev)) for _ in range(a.boot)]
    sels = dict(cls)
    eta_sel = {}
    for cname in ("all matched", "prompt (production radius <= 1 mm)", "b/c-hadron daughters"):
        for ename, lo, hi in drb.ETA_BENCH:
            eta_sel[f"{cname} @ {ename}"] = cls[cname] & (aeta >= lo) & (aeta < hi)
    sels.update(eta_sel)
    for t in SCALE:
        names = list(est[t])
        R = np.column_stack([est[t][n] for n in names]).astype(np.float32)
        out = {n: {} for n in names}
        boot = {s: [] for s in sels}
        for s, m in sels.items():
            c, w = widths(R[m])
            for i, n in enumerate(names):
                out[n][s] = {"n": int(m.sum()), "core": float(c[i]), "w95": float(w[i])}
        for d in draws:
            idx = np.concatenate([order_ix[bounds[e]:bounds[e + 1]] for e in d])
            Rb = R[idx]
            for s, m in sels.items():
                mb = m[idx]
                if mb.sum() < 40:
                    boot[s].append((np.full(len(names), np.nan),) * 2)
                    continue
                boot[s].append(widths(Rb[mb]))
        iref = names.index("seedlessRefit")
        for s in sels:
            C = np.array([b[0] for b in boot[s]])
            Wd = np.array([b[1] for b in boot[s]])
            for i, n in enumerate(names):
                o = out[n][s]
                o["core_err"], o["w95_err"] = float(np.nanstd(C[:, i])), float(np.nanstd(Wd[:, i]))
                o["core_minus_refit_err"] = float(np.nanstd(C[:, i] - C[:, iref]))
                o["w95_minus_refit_err"] = float(np.nanstd(Wd[:, i] - Wd[:, iref]))
                # paired with the same size in the other fill order / without angles
                for tag, other in (("arr", n.replace("|near|", "|arr|")), ("ang0", n.replace("|ang1|", "|ang0|"))):
                    if other != n and other in names:
                        j = names.index(other)
                        o[f"core_{tag}_minus_this"] = float(out[other][s]["core"] - o["core"])
                        o[f"core_{tag}_minus_this_err"] = float(np.nanstd(C[:, j] - C[:, i]))
                        o[f"w95_{tag}_minus_this"] = float(out[other][s]["w95"] - o["w95"])
                        o[f"w95_{tag}_minus_this_err"] = float(np.nanstd(Wd[:, j] - Wd[:, i]))
        res["estimators"][t] = out
        print(t, "estimators", len(names), flush=True)
    res["n_test_events"] = int(len(uev))
    res["units"] = {"d0": "micrometres", "z0": "micrometres", "rInv": "1e-5 / cm", "phi": "mrad", "tanL": "1e-3"}
    json.dump(res, open(os.path.join(drb.OUT, "eval", "results.json"), "w"), indent=1)
    for t in ("d0", "z0"):
        s = "b/c-hadron daughters" if t == "d0" else "prompt (production radius <= 1 mm)"
        print(f"--- {t}, {s}: core +- err (95 % width)")
        for n, o in res["estimators"][t].items():
            print(f"  {n:38s} {o[s]['core']:8.1f} +- {o[s]['core_err']:5.1f}   ({o[s]['w95']:8.0f})")


if __name__ == "__main__":
    main()
