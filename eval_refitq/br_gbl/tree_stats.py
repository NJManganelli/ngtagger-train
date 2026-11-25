"""Node counts and sparsity of the trained forests, per model and tree count (the first n trees).

  python -B tree_stats.py [--pattern d0_near_ang1] [--dry]
Writes eval/tree_stats.json: per (model name, n): split nodes, share of a full tree, distinct thresholds, share of
split nodes per input group, LUT estimates (12 LUTs per node) and the latency class (depth + ceil(log2 trees) + 2).
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re

import numpy as np
import xgboost as xgb

import drb
import train
from build_table import disk_guard

SLOT_BINS = [(0, 1), (1, 2), (2, 4), (4, 8), (8, 16), (16, 32), (32, 64), (64, 128)]


def groups(names):
    surf, diff, slot = [], [], []
    for n in names:
        if n.startswith("ot_"):
            surf.append("OT"), diff.append("OT"), slot.append(-1)
        else:
            s, k, d = n.split("_")
            surf.append(s), diff.append(d), slot.append(int(k[4:]))
    return np.array(surf), np.array(diff), np.array(slot)


def stats(model_path, checks):
    name = os.path.basename(model_path)[:-4]
    log = json.load(open(os.path.join(drb.OUT, "logs", name + ".json")))
    a = log["args"]
    cols = train.column_mask(bool(a["angles"]), a["surfaces"].split(",") if a["surfaces"] else None)
    names = np.array(train.feature_names())[cols]
    surf, diff, slot = groups(names)
    bst = xgb.Booster(model_file=model_path)
    J = json.loads(bst.save_raw("json"))["learner"]["gradient_booster"]["model"]["trees"]
    del bst
    feats, thrs, tree = [], [], []
    for i, t in enumerate(J):
        left = np.array(t["left_children"])
        m = left != -1
        feats.append(np.array(t["split_indices"])[m])
        thrs.append(np.array(t["split_conditions"], np.float32)[m])
        tree.append(np.full(m.sum(), i))
    feats, thrs, tree = map(np.concatenate, (feats, thrs, tree))
    depth = a["depth"]
    out = {}
    for n in checks:
        if n > len(J):
            continue
        k = tree < n
        f, th = feats[k], thrs[k]
        nodes = int(k.sum())
        pairs = np.unique(np.column_stack([f.astype(np.float64), th.astype(np.float64)]), axis=0)
        per_input = np.bincount(pairs[:, 0].astype(int), minlength=len(names))
        sh = lambda mask: float(mask.sum() / max(nodes, 1))                           # noqa: E731
        rec = {"depth": depth, "trees": n, "split_nodes": nodes, "leaves": nodes + n,
               "share_of_full_tree": nodes / (n * (2 ** depth - 1)),
               "distinct_input_threshold_pairs": int(len(pairs)),
               "inputs_used": int((per_input > 0).sum()), "inputs_available": int(len(names)),
               "thresholds_per_used_input_mean": float(per_input[per_input > 0].mean()) if nodes else 0.0,
               "thresholds_per_input_max": int(per_input.max()),
               "input_with_most_thresholds": str(names[per_input.argmax()]),
               "share_nodes_by_surface": {g: sh(surf[f] == g) for g in ["OT"] + [drb.NAME[s] for s in drb.SURF]},
               "share_nodes_by_difference": {g: sh(diff[f] == g) for g in ["OT"] + drb.DIFF},
               "share_nodes_by_slot_position": {f"{lo}" if hi == lo + 1 else f"{lo}-{hi - 1}":
                                                sh((slot[f] >= lo) & (slot[f] < hi)) for lo, hi in SLOT_BINS},
               "top_inputs": [(str(names[i]), int(c)) for i, c in
                              sorted(enumerate(np.bincount(f, minlength=len(names))), key=lambda x: -x[1])[:8]],
               "luts_12_per_trained_node_one_forest": 12 * nodes,
               "luts_12_per_full_tree_node_one_forest": 12 * (2 ** depth) * n,
               "latency_clocks": depth + math.ceil(math.log2(n)) + 2}
        out[n] = rec
    return name, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pattern", default="")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    disk_guard()
    p = os.path.join(drb.OUT, "eval", "tree_stats_dry.json" if a.dry else "tree_stats.json")
    res = json.load(open(p)) if os.path.exists(p) else {}
    for mp in sorted(glob.glob(os.path.join(drb.OUT, "models", "*.ubj"))):
        name = os.path.basename(mp)[:-4]
        is_dry = bool(re.search(r"_dry|_onefile", name))
        if is_dry != a.dry or a.pattern not in name or name in res:
            continue
        name, out = stats(mp, train.CHECK + ([5] if a.dry else []))
        res[name] = out
        last = out[max(out)]
        print(name, "| trees", last["trees"], "nodes", last["split_nodes"], "full share",
              round(last["share_of_full_tree"], 3), "pairs", last["distinct_input_threshold_pairs"], flush=True)
        json.dump(res, open(p, "w"), indent=1)


if __name__ == "__main__":
    main()
