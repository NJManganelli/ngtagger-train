"""Evaluate every network of a scenario against the trees (and against each other) with the tree study's metrics.

  python evaluate.py --scen AAAA [--only PREFIX] -> OUT/eval_<scen>.json

Per configuration (a run name without its seed) and stage (float, ptq8, qat8, ptq6, qat6):
- the trials: failed (non-finite validation objective) and outlying (validation objective > the median of the
  configuration's trials + 0.05 nats per track) are discarded; the best of the rest by that stage's validation
  objective is the configuration's network for the stage (the pre-declared rule);
- point test metrics of every trial (the seed spread): information per MVA and window, start-radius test loss;
- full metrics of the chosen trial with the paired bootstrap, and its differences to the trees (and to other
  configurations: see COMPARE).
Trees: final_<variant>_<scen> (six, per window) and start_final_<variant>_<scen> (cumulative form); start_present_<scen>
(the start-radius MVA's own former inputs, with the d0 pair) for the d0 question.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

import evalcore as EC
import snet

STAGES = ("float", "ptq8", "qat8", "ptq6", "qat6")
OUTLIER_NATS = 0.05
SIX_KEYS = [f"{h}/info" for h in snet.HEADS] + ["clean/auc", "clean/eff_at_10pct_fake", "clean/eff10_d0_0.0_0.01",
                                                 "clean/eff10_d0_0.01_0.1", "clean/eff10_d0_0.1_inf"]


def config_of(name):
    return re.sub(r"_seed\d+$", "", name)


def tree_metrics(E, s, variant, cache):
    k = ("tree", variant)
    if k not in cache:
        C, J, SR, SRS, D = snet.tree_modules()
        M = {}
        for wn in snet.WINDOWS:
            F = np.load(snet.TREES / "models" / f"final_{variant}_{s}" / f"test_{s}_{variant}_{wn}.npy")
            M[wn] = E.six_metrics(wn, F)
        d = snet.TREES / "start_models" / f"start_final_{variant}_{s}"
        M["start"] = E.start_metrics(np.load(d / f"test_{s}_{variant}_cumulative_S.npy"), np.load(d / f"test_{s}_{variant}_cumulative_S1.npy"))
        cache[k] = M
    return cache[k]


def present_metrics(E, s, cache):
    if "present" not in cache:
        d = snet.TREES / "start_models" / f"start_present_{s}"
        cache["present"] = E.start_metrics(np.load(d / f"test_{s}_present_cumulative_S.npy"), np.load(d / f"test_{s}_present_cumulative_S1.npy"))
    return cache["present"]


def net_split(E, P, stage):
    """The stage's predictions of a run, split into the windows' test tracks (the order the metrics expect)."""
    te = P["te"]
    pos = {wn: np.searchsorted(te, E.window_test(wn)) for wn in snet.WINDOWS}
    F6 = P[f"{stage}_F6"].astype(np.float64)
    out = {wn: F6[pos[wn]] for wn in snet.WINDOWS}
    if f"{stage}_S" in P:
        out["S"], out["S1"] = P[f"{stage}_S"].astype(np.float64), P[f"{stage}_S1"].astype(np.float64)
    return out


def point(E, Fs):
    """Sample values only (no bootstrap): information per MVA and window, start-radius loss."""
    out = {}
    for wn in snet.WINDOWS:
        Pw = E.six.P[wn]
        out[wn] = Pw.info(Fs[wn], E.window_test(wn)).tolist()
    if "S" in Fs:
        SRS = E.SRS
        l, c = SRS.track_loss("cumulative", E.T, E.s_te, Fs["S"])
        out["start_loss"] = float(np.nansum(l) / c[np.isfinite(l)].sum())
    return out


def full(E, Fs, heads):
    M = {}
    for wn in snet.WINDOWS:
        M[wn] = E.six_metrics(wn, Fs[wn])
    if "S" in Fs and "start" in heads:
        M["start"] = E.start_metrics(Fs["S"], Fs["S1"])
    return M


def compare(MA, MB, heads_b):
    """B - A (paired), the six per window and the start-radius loss and figures."""
    out = {}
    for wn in snet.WINDOWS:
        d = EC.diff(MA[wn], MB[wn], SIX_KEYS)
        for j, h in enumerate(snet.HEADS):
            d[f"{h}/top_track_share"], d[f"{h}/info_without_top_track"] = EC.top_track(MA[wn], MB[wn], j)
        out[wn] = d
    if "start" in MA and "start" in MB:
        d = EC.diff(MA["start"], MB["start"])
        d["loss_gain"] = (-d["loss"][0], d["loss"][1])                 # positive: B better
        out["start"] = d
    return out


def summary(M):
    out = {}
    for wn in snet.WINDOWS:
        out[wn] = {k: EC.val_err(M[wn][k]) for k in SIX_KEYS}
        out[wn]["n_clean_by_d0"] = M[wn]["_n_clean_by_d0"]
    if "start" in M:
        out["start"] = {k: EC.val_err(v) for k, v in M["start"].items() if not k.startswith("_")}
    return out


def verdict(cmp, has_start=True):
    """The pre-declared criterion on one network-minus-trees comparison: counts of worse / better beyond 2 errors."""
    worse, better = [], []
    for wn in snet.WINDOWS:
        for h in snet.HEADS:
            v, e = cmp[wn][f"{h}/info"]
            if v < -2 * e:
                worse.append(f"{h} {wn}")
            elif v > 2 * e:
                better.append(f"{h} {wn}")
    if has_start:
        v, e = cmp["start"]["loss_gain"]
        if v < -2 * e:
            worse.append("start")
        elif v > 2 * e:
            better.append("start")
    return {"worse": worse, "better": better, "not_worse": not worse, "better_verdict": (not worse) and bool(better)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    s = a.scen
    E = EC.Eval(s)
    runs = {}
    for p in sorted(snet.MODELS.iterdir()):
        if p.name.startswith(s + "_") and not p.name.endswith("_dry") and (p / "record.json").exists() and p.name.startswith(a.only or s):
            runs.setdefault(config_of(p.name), []).append(p)
    cache, res = {}, {"configs": {}, "trees": {}}
    for v in sorted({json.load(open(ps[0] / "record.json"))["args"]["variant"] for ps in runs.values()}):
        res["trees"][v] = summary(tree_metrics(E, s, v, cache))
    res["present"] = {"start": {k: EC.val_err(x) for k, x in present_metrics(E, s, cache).items() if not k.startswith("_")}}
    chosen_M = {}
    for cfg, paths in sorted(runs.items()):
        recs = [json.load(open(p / "record.json")) for p in paths]
        heads = recs[0]["heads"]
        variant = recs[0]["args"]["variant"]
        C = {"n_trials": len(recs), "mults": recs[0]["mults"], "trunk": recs[0]["trunk"], "start_hidden": recs[0]["start_hidden"],
             "heads": heads, "args": {k: recs[0]["args"][k] for k in ("form", "variant", "d0", "heads", "size")}, "stages": {}}
        preds = [np.load(p / "preds.npz") for p in paths]
        single = len(heads) == 1                                   # one MVA of the seven separate networks
        main_cfg = bool(re.match(rf"{s}_alpha_beta_sets_s\d+_d0none_hall_r2$", cfg))
        for st in STAGES:
            if st not in recs[0]["stages"] or (st.startswith("ptq") and not main_cfg):
                continue
            vals = np.array([r["stages"][st]["val"] for r in recs], float)
            ok = np.isfinite(vals)
            med = np.median(vals[ok]) if ok.any() else np.nan
            keep = ok & (vals <= med + OUTLIER_NATS)
            pts = []
            for i, P in enumerate(preds):
                pts.append(point(E, net_split(E, P, st)) if keep[i] else None)
            kept = [x for x in pts if x is not None]
            spread = {wn: np.std([x[wn] for x in kept], 0).tolist() for wn in snet.WINDOWS}
            if kept and "start_loss" in kept[0]:
                spread["start_loss"] = float(np.std([x["start_loss"] for x in kept]))
            best = int(np.flatnonzero(keep)[np.argmin(vals[keep])])
            if single:
                C["stages"][st] = {"val": vals.tolist(), "kept": keep.tolist(), "best_trial": paths[best].name, "point": pts}
                chosen_M[(cfg, st)] = None
                continue
            Fs = net_split(E, preds[best], st)
            M = full(E, Fs, heads)
            chosen_M[(cfg, st)] = M
            entry = {"val": vals.tolist(), "kept": keep.tolist(), "best_trial": paths[best].name, "point": pts, "seed_sd": spread,
                     "summary": summary(M)}
            if set(heads) >= set(snet.HEADS):
                Tm = tree_metrics(E, s, variant, cache)
                entry["minus_trees"] = compare(Tm, M, heads)
                entry["verdict"] = verdict(entry["minus_trees"], "start" in heads)
            if "start" in M:
                Pm = {"start": present_metrics(E, s, cache)}
                d = EC.diff(Pm["start"], M["start"])
                d["loss_gain"] = (-d["loss"][0], d["loss"][1])
                entry["start_minus_present_inputs"] = d
                if "minus_trees" in entry and "_d0late" in cfg:
                    mb = dict(entry["minus_trees"], start=d)          # the ruling's baseline (2026-11-22)
                    entry["verdict_baseline"] = verdict(mb)
            C["stages"][st] = entry
            snet.log(cfg, st, "best", paths[best].name, entry.get("verdict", ""))
        res["configs"][cfg] = C
    # seven separate networks (one per MVA, tag "<scen>_sep_<budget>_<mva>_r2"): each MVA's own chosen trial, assembled
    seps = sorted({m.group(1) for c in res["configs"] if (m := re.match(rf"{s}_sep_([^_]+)_", c))})
    res["separate"] = {}
    for B in seps:
        names = {h: f"{s}_sep_{B}_{h}_r2" for h in list(snet.HEADS) + ["start"]}
        if not all(n in res["configs"] for n in names.values()):
            continue
        for st in STAGES:
            if not all((n, st) in chosen_M for n in names.values()):
                continue
            Fs = {}
            for wn in snet.WINDOWS:
                cols = []
                for j, h in enumerate(snet.HEADS):
                    p = snet.MODELS / res["configs"][names[h]]["stages"][st]["best_trial"]
                    cols.append(net_split(E, np.load(p / "preds.npz"), st)[wn][:, j])
                Fs[wn] = np.column_stack(cols)
            p = snet.MODELS / res["configs"][names["start"]]["stages"][st]["best_trial"]
            sp = net_split(E, np.load(p / "preds.npz"), st)
            Fs["S"], Fs["S1"] = sp["S"], sp["S1"]
            M = full(E, Fs, ["start"])
            Tm = tree_metrics(E, s, "alpha_beta", cache)
            mults = sum(res["configs"][n]["mults"]["dense"] for n in names.values())
            e = {"mults_total": mults, "summary": summary(M), "minus_trees": compare(Tm, M, ["start"])}
            e["verdict"] = verdict(e["minus_trees"])
            for cfg2, st2 in chosen_M:
                if st2 == st and re.match(rf"{s}_alpha_beta_sets_s\d+_d0none_hall_r2$", cfg2):
                    e.setdefault("minus_shared", {})[cfg2] = compare(chosen_M[(cfg2, st)], M, ["start"])
            res["separate"][f"{B}|{st}"] = e
            snet.log("separate", B, st, mults, e["verdict"])
    res["startsub"] = {}
    for sub in ("small", "large"):
        sc = f"{s}_startsub_{sub}_r2"
        if sc not in res["configs"]:
            continue
        for size in (1500, 3000, 6000, 12000):
            six = f"{s}_alpha_beta_sets_s{size}_d0none_hsix_r2"
            late = f"{s}_alpha_beta_sets_s{size}_d0late_hall_r2"
            for st in STAGES:
                if chosen_M.get((six, st)) is None or (sc, st) not in chosen_M:
                    continue
                Fs = net_split(E, np.load(snet.MODELS / res["configs"][six]["stages"][st]["best_trial"] / "preds.npz"), st)
                sp = net_split(E, np.load(snet.MODELS / res["configs"][sc]["stages"][st]["best_trial"] / "preds.npz"), st)
                Fs["S"], Fs["S1"] = sp["S"], sp["S1"]
                M = full(E, Fs, ["start"])
                Tm = tree_metrics(E, s, "alpha_beta", cache)
                mt = compare(Tm, M, ["start"])
                dp = EC.diff(present_metrics(E, s, cache), M["start"])
                dp["loss_gain"] = (-dp["loss"][0], dp["loss"][1])
                e = {"mults_total": res["configs"][six]["mults"]["dense"] + res["configs"][sc]["mults"]["dense"],
                     "mults_dsp": res["configs"][six]["mults"]["dsp"] + res["configs"][sc]["mults"]["dsp"],
                     "minus_trees": mt, "start_minus_present_inputs": dp, "verdict_baseline": verdict(dict(mt, start=dp))}
                if chosen_M.get((late, st)) is not None:
                    e["minus_shared_late"] = compare(chosen_M[(late, st)], M, ["start"])
                res["startsub"][f"{sub}|{size}|{st}"] = e
                snet.log("startsub", sub, size, st, e["verdict_baseline"])
    # network-against-network comparisons (same stage): late d0 vs none, six-only vs all, variants vs none
    pairs = {}
    for (cfg, st) in chosen_M:
        if "_d0late_" in cfg:
            pairs.setdefault("d0late_minus_none", []).append((cfg.replace("_d0late_", "_d0none_"), cfg, st))
        if "_d0latevar_" in cfg:
            pairs.setdefault("latevar_minus_late", []).append((cfg.replace("_d0latevar_", "_d0late_"), cfg, st))
        if cfg.endswith("_det_r2") and "_d0late_" in cfg:
            pairs.setdefault("detach_minus_late", []).append((cfg.replace("_det_r2", "_r2"), cfg, st))
        if "_hsix_" in cfg or cfg.endswith("_hsix"):
            pairs.setdefault("all_minus_six_only", []).append((cfg, cfg.replace("_hsix", "_hall"), st))
        m = re.match(rf"{s}_(alpha_beta|alpha|beta|none)_(sets_.*)", cfg)
        if m and m.group(1) != "none":
            pairs.setdefault("variant_minus_none", []).append((f"{s}_none_{m.group(2)}", cfg, st))
    res["net_vs_net"] = {}
    for name, lst in pairs.items():
        for A, B, st in lst:
            if chosen_M.get((A, st)) is not None and chosen_M.get((B, st)) is not None:
                res["net_vs_net"].setdefault(name, {})[f"{B} - {A} | {st}"] = compare(chosen_M[(A, st)], chosen_M[(B, st)], ["start"])
    # the trees' own variants against none (step 6 reference)
    for v in ("alpha", "beta", "alpha_beta"):
        if ("tree", v) in cache and ("tree", "none") in cache:
            res.setdefault("trees_variant_minus_none", {})[v] = compare(cache[("tree", "none")], cache[("tree", v)], ["start"])
    tree_sd = json.load(open(snet.TREES / "report_final" / "results.json"))["seed_sd"]
    st_sd = json.load(open(snet.TREES / "start_report_final" / "start_results.json"))["seed_sd"]
    res["trees_seed_sd"] = {v: {wn: tree_sd.get(f"final_{v}_{s}|{s}|{v}|{wn}") for wn in snet.WINDOWS} | {"start_loss": st_sd.get(f"start_final_{v}_{s}|{s}|{v}|cumulative")}
                            for v in res["trees"]}
    out = snet.OUT / f"eval_{s}{('_' + a.only) if a.only else ''}.json"
    json.dump(res, open(out, "w"), indent=1)
    snet.log("written", out)


if __name__ == "__main__":
    main()
