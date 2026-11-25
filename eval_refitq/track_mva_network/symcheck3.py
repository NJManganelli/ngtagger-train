"""symcheck.py's joint test with trkMVA1 left out (inputs and targets; the reflection with the measured odd list)
-> OUT/symcheck3_<scen>.json"""
import json, sys
import numpy as np
import snet, symcheck as SC
from sklearn.metrics import roc_auc_score
import xgboost as xgb
s = sys.argv[1] if len(sys.argv) > 1 else "AAAA"
C, J, SR, SRS, D = snet.tree_modules()
T = snet.load_cache(s, "alpha_beta")
names = [str(x) for x in T["names_alpha_beta"]]
X = T["X_alpha_beta"].astype(np.float64)
odd = set(json.load(open(snet.OUT / f"symcheck_{s}.json"))["odd"])
t = X[:, names.index("tanL")]; pos, neg = t > 0, t < 0
y, R, _, W, P = SR.scenario_problem(T)
tgt = np.column_stack([y, np.nan_to_num(np.abs(R), nan=-1.0), W["displaced"].astype(float), np.nan_to_num(T["x_r_prod"], nan=-1.0)])
keep = [j for j, n in enumerate(names) if n != "trkMVA1"]
te = T["_test"].astype(bool); sel = pos | neg
ev, inv = np.unique(T["_key"][sel & te], return_inverse=True)
rng = np.random.default_rng(1)
Wb = [rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev)))[inv] for _ in range(50)]
out = {}
for label, use_odd in (("reflected_measured_odd", odd), ("reflected_tanL_only", {"tanL", "r_tanL"})):
    Xr = SC.reflect(X, names, use_odd)
    F = np.where(pos[:, None], X, Xr)[:, keep]
    F = np.column_stack([np.where(F > -1e8, F, np.nan), tgt])
    lab = pos.astype(float)
    b = xgb.train({"max_depth": 4, "eta": 0.1, "objective": "binary:logistic", "nthread": 3, "subsample": 0.8, "tree_method": "hist"},
                  xgb.DMatrix(F[sel & ~te], label=lab[sel & ~te], missing=np.nan), 200)
    p = b.predict(xgb.DMatrix(F[sel & te], missing=np.nan)); yy = lab[sel & te]
    out[label] = (float(roc_auc_score(yy, p)), float(np.std([roc_auc_score(yy, p, sample_weight=w) for w in Wb])))
    fn = [names[j] for j in keep] + ["t%d" % i for i in range(8)]
    out[label + "_top"] = sorted(((fn[int(k[1:])], v) for k, v in b.get_score(importance_type="gain").items()), key=lambda z: -z[1])[:6]
    snet.log(label, out[label], out[label + "_top"])
json.dump(out, open(snet.OUT / f"symcheck3_{s}.json", "w"), indent=1)
