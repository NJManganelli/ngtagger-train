"""One output of a multi-target XGBoost booster as conifer JSON (forest.py's form, for a booster forest.py does not cover).

The clean-track trees of the _BRGBL track MVAs are one six-target booster per window (joint_heads.fit:
multi_strategy one_output_per_tree, num_target 6, a custom objective, so the saved objective is reg:squarederror with
an identity link). Head k is the trees with tree_info == k; its margin is base_score[k] + the sum of their leaves
(joint_heads.with_base sets base_score to the heads' base margins). So init_predict is base_score[k] itself, NOT
logit(base_score) as in forest.py, which is for binary:logistic boosters. Splitting convention "<" (a node goes left
when x < threshold), thresholds and leaves float32, as forest.py.
"""
from __future__ import annotations

import hashlib
import json
import time

import numpy as np


def conifer_head_from_xgb(model_path, head, n_features=None, what=""):
    J = json.load(open(model_path))
    L = J["learner"]
    lp = L["learner_model_param"]
    assert L["objective"]["name"] == "reg:squarederror", L["objective"]          # identity link: the margin is the sum
    g = L["gradient_booster"]
    assert g["name"] == "gbtree" and g["model"]["gbtree_model_param"]["num_parallel_tree"] == "1", g["name"]
    nt = int(lp["num_target"])
    base = [float(x) for x in str(lp["base_score"]).strip("[]").split(",")]
    assert len(base) == nt and 0 <= head < nt, (base, head)
    nf = int(lp["num_feature"])
    assert n_features is None or nf == n_features, (model_path, nf, n_features)
    m = g["model"]
    keep = [i for i, t in enumerate(m["tree_info"]) if t == head]
    trees, depth = [], 0
    for i in keep:
        t = m["trees"][i]
        assert t["tree_param"]["size_leaf_vector"] in ("0", "1"), t["tree_param"]
        assert not any(t["split_type"]), "categorical split"
        left, right = t["left_children"], t["right_children"]
        feat, cond = t["split_indices"], t["split_conditions"]
        node = {"feature": [], "threshold": [], "value": [], "children_left": [], "children_right": []}
        for j in range(len(left)):
            leaf = left[j] == -1
            node["feature"].append(-2 if leaf else int(feat[j]))
            node["threshold"].append(-2.0 if leaf else float(np.float32(cond[j])))
            node["value"].append(float(np.float32(cond[j])) if leaf else 0.0)
            node["children_left"].append(int(left[j]))
            node["children_right"].append(int(right[j]))
        trees.append([node])
        stack = [(0, 0)]
        while stack:
            j, k = stack.pop()
            depth = max(depth, k)
            if left[j] != -1:
                stack += [(left[j], k + 1), (right[j], k + 1)]
    with open(model_path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    return {"n_classes": 2, "n_features": nf, "n_trees": len(trees), "max_depth": depth,
            "init_predict": [float(np.float32(base[head]))], "norm": 1, "library": "xgboost",
            "splitting_convention": "<", "trees": trees,
            "metadata": [{"what": what, "from": model_path, "from_sha256": sha, "head": int(head), "num_target": nt,
                          "init_predict": "base_score[head] (identity link: reg:squarederror), not a logit",
                          "output": "margin = init_predict + sum of the leaves (no transform)",
                          "missing values": "none: the inputs carry the sentinel -1e9 instead of NaN (default_left unused)",
                          "converted_by": "scratch_local/br_gbl_port/forest_head.py", "time": time.strftime("%Y-%m-%dT%H:%M:%S")}]}
