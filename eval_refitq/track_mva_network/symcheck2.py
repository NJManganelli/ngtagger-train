"""Follow-up of symcheck.py: is the hemisphere difference in inputs that reflection does not touch?
Classifier tanL > 0 against tanL < 0 on input subsets (training events; AUC on test events, event bootstrap):
  scalar_even: every input except tanL, r_tanL and the per-surface signed chi2 (unchanged by any parity choice);
  each scalar_even input alone (top ones); signed_surface: the 32 per-surface signed chi2 + attached/crossed, abs values.
-> OUT/symcheck2_<scen>.json"""
import json, sys
import numpy as np
import snet
from sklearn.metrics import roc_auc_score
import xgboost as xgb

s = sys.argv[1] if len(sys.argv) > 1 else "AAAA"
T = snet.load_cache(s, "alpha_beta")
names = [str(x) for x in T["names_alpha_beta"]]
X = T["X_alpha_beta"].astype(np.float64)
X = np.where(X > -1e8, X, np.nan)
t = X[:, names.index("tanL")]
sel = t != 0
lab = (t > 0).astype(float)
te = T["_test"].astype(bool)
ev, inv = np.unique(T["_key"][sel & te], return_inverse=True)
rng = np.random.default_rng(1)
W = [rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev)))[inv] for _ in range(50)]

def auc(cols, absval=False):
    F = X[:, cols]
    if absval:
        F = np.abs(F)
    b = xgb.train({"max_depth": 4, "eta": 0.1, "objective": "binary:logistic", "nthread": 3, "tree_method": "hist"},
                  xgb.DMatrix(F[sel & ~te], label=lab[sel & ~te], missing=np.nan), 150)
    p = b.predict(xgb.DMatrix(F[sel & te], missing=np.nan))
    y = lab[sel & te]
    return float(roc_auc_score(y, p)), float(np.std([roc_auc_score(y, p, sample_weight=w) for w in W]))

surf = [j for j, n in enumerate(names) if "_schi2" in n]
even = [j for j, n in enumerate(names) if j not in surf and n not in ("tanL", "r_tanL")]
out = {"scalar_even": auc(even)}
snet.log("scalar_even", out["scalar_even"])
single = {}
for j in even:
    single[names[j]] = auc([j])
out["single"] = dict(sorted(single.items(), key=lambda kv: -kv[1][0])[:12])
for k, v in out["single"].items():
    snet.log("single", k, v)
out["abs_eta_plus_counts"] = auc([names.index(n) for n in ("abs_eta", "nStubs", "nmiss_interior")])
snet.log("abs_eta+nStubs+nmiss", out["abs_eta_plus_counts"])
out["signed_surface_abs"] = auc(surf, absval=True)
snet.log("signed_surface_abs", out["signed_surface_abs"])
json.dump(out, open(snet.OUT / f"symcheck2_{s}.json", "w"), indent=1)
