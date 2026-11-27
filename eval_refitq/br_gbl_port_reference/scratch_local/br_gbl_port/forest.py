"""XGBoost binary:logistic boosters as conifer JSON for the CMSSW port (CMSSW_PORT_PLAN.md, package 1): conifer 1.7
reads splitting_convention "<" (XGBoost's: a node goes left when x < threshold); init_predict = logit(base_score).
The release's XGBoost (1.7.5) cannot read the study's 3.3 models, so this writer replaces conifer's converter.
"""
from __future__ import annotations

import hashlib
import json
import time

import numpy as np
import xgboost as xgb


def conifer_from_xgb(model_path, n_features=None, what=""):
    """An XGBoost binary:logistic booster as conifer JSON; the init margin is logit(base_score)."""
    J = json.loads(xgb.Booster(model_file=model_path).save_raw("json"))
    lp = J["learner"]["learner_model_param"]
    base = float(str(lp["base_score"]).strip("[]"))
    nf = int(lp["num_feature"])
    assert n_features is None or nf == n_features, (model_path, nf, n_features)
    trees, depth = [], 0
    for t in J["learner"]["gradient_booster"]["model"]["trees"]:
        left, right = t["left_children"], t["right_children"]
        feat, cond = t["split_indices"], t["split_conditions"]
        node = {"feature": [], "threshold": [], "value": [], "children_left": [], "children_right": []}
        for i in range(len(left)):
            leaf = left[i] == -1
            node["feature"].append(-2 if leaf else int(feat[i]))
            node["threshold"].append(-2.0 if leaf else float(np.float32(cond[i])))
            node["value"].append(float(cond[i]) if leaf else 0.0)
            node["children_left"].append(int(left[i]))
            node["children_right"].append(int(right[i]))
        trees.append([node])
        stack = [(0, 0)]
        while stack:
            i, k = stack.pop()
            depth = max(depth, k)
            if left[i] != -1:
                stack += [(left[i], k + 1), (right[i], k + 1)]
    with open(model_path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    return {"n_classes": 2, "n_features": nf, "n_trees": len(trees), "max_depth": depth,
            "init_predict": [float(np.log(base / (1.0 - base)))], "norm": 1, "library": "xgboost",
            "splitting_convention": "<", "trees": trees,
            "metadata": [{"what": what, "from": model_path, "from_sha256": sha,
                          "converted_by": "scratch_local/br_gbl_port/forest.py", "time": time.strftime("%Y-%m-%dT%H:%M:%S")}]}
