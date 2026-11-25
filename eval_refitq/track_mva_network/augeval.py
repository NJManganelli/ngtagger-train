"""Evaluate the augmentation / network-teacher configurations (evaluate.py's rule and metrics, imported) without
rewriting eval_<scen>.json.

  python augeval.py --scen AAAA [--match REGEX] [--teacher-file AAAA_nnT...] -> OUT/augeval_<scen>.json

Per configuration matching REGEX (default: names with _aug or _T in them) and stage:
- the trial choice of evaluate.py (failed / outlying trials dropped, best by the stage's validation objective);
- the seed spread of the kept trials (point test metrics);
- minus the trees (13 comparisons, the ruled baseline: start-radius against its trees with the former inputs), verdict;
- minus its reference configuration (the same name without the _aug / _T tags: the r2 network of that size), paired,
  and the validation objectives of both (medians over trials; the validation targets are the truth for _aug runs; for
  network-teacher runs they are the mixed targets, so the comparison there is on validation information instead).
Also scores a teacher ensemble's own test predictions (--teacher-file) against the trees.
"""
from __future__ import annotations

import argparse
import json
import re

import numpy as np

import evalcore as EC
import evaluate as EV
import snet

STAGES = ("float", "qat8", "qat6")


def reference_of(cfg):
    """The same configuration without the augmentation and network-teacher tags (for a network-teacher student of the
    six-output form this is the tree-teacher run with the same share)."""
    r = re.sub(r"_T[^_]+", "", cfg)
    r = re.sub(r"_aug[RN0-9.]+", "", r)
    return r


def reference_no_kd(cfg):
    """The same configuration trained on the truth only: the r2 network (all outputs), or the share-0 run (six-output)."""
    r = reference_of(cfg)
    return re.sub(r"_kd[0-9.]+c", "", r) if "_hall_" in r else re.sub(r"_kd[0-9.]+c", "_kd0c", r)


def choose(paths, st):
    recs = [json.load(open(p / "record.json")) for p in paths]
    if st not in recs[0]["stages"]:
        return None
    vals = np.array([r["stages"][st]["val"] for r in recs], float)
    ok = np.isfinite(vals)
    med = np.median(vals[ok])
    keep = ok & (vals <= med + EV.OUTLIER_NATS)
    best = int(np.flatnonzero(keep)[np.argmin(vals[keep])])
    vinfo = [r["stages"][st].get("val_metrics") for r in recs]
    return {"recs": recs, "vals": vals, "keep": keep, "best": best, "val_median": float(np.median(vals[keep])),
            "val_sd": float(np.std(vals[keep])), "val_metrics": vinfo}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--match", default=r"(_aug|_T)")
    ap.add_argument("--teacher-file", default="")
    a = ap.parse_args()
    s = a.scen
    E = EC.Eval(s)
    runs = {}
    for p in sorted(snet.MODELS.iterdir()):
        if p.name.startswith(s + "_") and not p.name.endswith("_dry") and (p / "record.json").exists():
            runs.setdefault(EV.config_of(p.name), []).append(p)
    cache = {}
    Tm = EV.tree_metrics(E, s, "alpha_beta", cache)
    Pm = EV.present_metrics(E, s, cache)
    out = {"configs": {}, "teacher": {}}
    todo = sorted(c for c in runs if re.search(a.match, c))
    for cfg in todo:
        ref = reference_of(cfg)
        e = {"reference": ref if ref in runs and ref != cfg else None, "stages": {}}
        ref0 = reference_no_kd(cfg)
        e["reference_no_kd"] = ref0 if ref0 in runs and ref0 not in (cfg, e["reference"]) else None
        for st in STAGES:
            ch = choose(runs[cfg], st)
            if ch is None:
                continue
            heads = ch["recs"][0]["heads"]
            P = np.load(runs[cfg][ch["best"]] / "preds.npz")
            M = EV.full(E, EV.net_split(E, P, st), heads)
            pts = [EV.point(E, EV.net_split(E, np.load(runs[cfg][i] / "preds.npz"), st)) for i in np.flatnonzero(ch["keep"])]
            d = {"best_trial": runs[cfg][ch["best"]].name, "val": ch["vals"].tolist(), "kept": ch["keep"].tolist(),
                 "val_median": ch["val_median"], "val_sd": ch["val_sd"], "mults": ch["recs"][0]["mults"],
                 "point": pts, "summary": EV.summary(M)}
            mt = EV.compare(Tm, M, heads)
            d["minus_trees"] = mt
            if "start" in M:
                dp = EC.diff(Pm, M["start"])
                dp["loss_gain"] = (-dp["loss"][0], dp["loss"][1])
                d["start_minus_present_inputs"] = dp
                d["verdict_baseline"] = EV.verdict(dict(mt, start=dp))
            else:
                d["verdict_baseline"] = EV.verdict(mt, has_start=False)
            if e["reference"]:
                chr_ = choose(runs[ref], st)
                if chr_ is not None:
                    Pr = np.load(runs[ref][chr_["best"]] / "preds.npz")
                    Mr = EV.full(E, EV.net_split(E, Pr, st), chr_["recs"][0]["heads"])
                    d["minus_reference"] = EV.compare(Mr, M, heads)
                    d["reference_val_median"], d["reference_val_sd"] = chr_["val_median"], chr_["val_sd"]
                    d["reference_point"] = [EV.point(E, EV.net_split(E, np.load(runs[ref][i] / "preds.npz"), st))
                                            for i in np.flatnonzero(chr_["keep"])]
                    d["reference_val_metrics"] = chr_["val_metrics"]
            if e["reference_no_kd"]:
                ch0 = choose(runs[ref0], st)
                if ch0 is not None:
                    P0 = np.load(runs[ref0][ch0["best"]] / "preds.npz")
                    M0 = EV.full(E, EV.net_split(E, P0, st), ch0["recs"][0]["heads"])
                    d["minus_no_kd"] = EV.compare(M0, M, heads)
            d["val_metrics"] = ch["val_metrics"]
            e["stages"][st] = d
            snet.log(cfg, st, "val", f"{ch['val_median']:.4f}", "ref", f"{d.get('reference_val_median', float('nan')):.4f}",
                     d["verdict_baseline"])
        out["configs"][cfg] = e
    if a.teacher_file:
        P = dict(np.load(snet.CACHE / f"{a.teacher_file}_test.npz"))
        M = EV.full(E, EV.net_split(E, P, "float"), ["start"])
        mt = EV.compare(Tm, M, ["start"])
        dp = EC.diff(Pm, M["start"])
        dp["loss_gain"] = (-dp["loss"][0], dp["loss"][1])
        out["teacher"][a.teacher_file] = {"summary": EV.summary(M), "minus_trees": mt, "start_minus_present_inputs": dp,
                                          "verdict_baseline": EV.verdict(dict(mt, start=dp))}
        snet.log("teacher", a.teacher_file, out["teacher"][a.teacher_file]["verdict_baseline"])
    tag = re.sub(r"[^A-Za-z0-9]+", "", a.match)[:20]
    p = snet.OUT / f"augeval_{s}_{tag}.json"
    json.dump(out, open(p, "w"), indent=1)
    snet.log("written", p)


if __name__ == "__main__":
    main()
