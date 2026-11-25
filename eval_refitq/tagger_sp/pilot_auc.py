"""The pilot tagger driver's last step (pilot_cmssw.sh auc), PLAN.md section 5 item 2: finite outputs and a b-against-light AUC above 0.6 on the test jets, per trial (the path only:
the heads are in-sample on these events).
  python pilot_auc.py <preds folder> <number of trials>
"""
import glob
import json
import sys

import numpy as np
from sklearn.metrics import roc_auc_score

res = {}
for f in sorted(glob.glob(f"{sys.argv[1]}/AAAA_candmva_s*.npz")):
    d = np.load(f)
    cls = [str(c) for c in d["classes"]]
    p, y = d["prob"], d["label"]
    b, light = cls.index("b"), [cls.index("light")]
    sel = np.isin(y, [b] + light)
    score = p[sel, b] / np.maximum(p[sel, b] + p[sel][:, light].sum(1), 1e-12)
    res[f.rsplit("/", 1)[-1]] = {"finite": bool(np.isfinite(p).all()), "n_test_jets": int(len(y)),
                                 "auc_b_vs_light": float(roc_auc_score(y[sel] == b, score))}
ok = len(res) == int(sys.argv[2]) and all(r["finite"] and r["auc_b_vs_light"] > 0.6 for r in res.values())
print(json.dumps({"trials": res, "verdict": "PASS" if ok else "FAIL"}, indent=1))
sys.exit(0 if ok else 1)
