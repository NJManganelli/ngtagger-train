"""Is z -> -z (eta reflection) a symmetry of the training data, and which inputs are odd under it? Measured, not assumed.

  python symcheck.py --scen AAAA -> OUT/symcheck_<scen>.json

1. Per input (valid values only): two-sample KS distance between x | tanL > 0 and x | tanL < 0 (the even hypothesis) and
   between x | tanL > 0 and -x | tanL < 0 (the odd hypothesis). The parity is the hypothesis with the smaller distance;
   it is "consistent" if that distance is below the 99.9 % KS critical value. Inputs that fit neither hypothesis (or
   both, e.g. identically 0) are reported.
   phi: no input carries phi (no phi0, no sector or module index), so a phi rotation leaves every input unchanged; it is
   not tested here because it is an identity on the network's inputs.
2. Joint check: a gradient-boosted classifier separates tanL > 0 tracks from reflected tanL < 0 tracks (training events,
   AUC on the test events), with the targets (clean label, |residuals|, window, start-radius truth) as extra features. An
   AUC within ~2 errors of 0.5 means the reflection maps the joint (inputs, targets) distribution onto itself.
   The control: the same classifier with the reflection NOT applied (it must find the sign of tanL: AUC ~ 1).
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import snet

ALWAYS_ODD = ("tanL", "r_tanL")          # by definition; still measured


def ks(a, b):
    a, b = np.sort(a), np.sort(b)
    v = np.concatenate([a, b])
    return float(np.max(np.abs(np.searchsorted(a, v, side="right") / len(a) - np.searchsorted(b, v, side="right") / len(b))))


def ks_crit(n1, n2, alpha_c=1.95):       # 1.95: the 99.9 % coefficient
    return alpha_c * np.sqrt((n1 + n2) / (n1 * n2))


def reflect(X, names, odd):
    """Raw-space reflection: negate the odd inputs (sentinels kept)."""
    Y = X.copy()
    for j, n in enumerate(names):
        if n in odd:
            ok = Y[:, j] > -1e8
            Y[ok, j] = -Y[ok, j]
    return Y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--variant", default="alpha_beta")
    a = ap.parse_args()
    C, J, SR, SRS, D = snet.tree_modules()
    T = snet.load_cache(a.scen, a.variant)
    names = [str(x) for x in T[f"names_{a.variant}"]]
    X = T[f"X_{a.variant}"].astype(np.float64)
    t = X[:, names.index("tanL")]
    pos, neg = t > 0, t < 0
    per = {}
    odd = []
    for j, n in enumerate(names):
        x = X[:, j]
        ok = x > -1e8
        xp, xn = x[pos & ok], x[neg & ok]
        de, do = ks(xp, xn), ks(xp, -xn)
        crit = ks_crit(len(xp), len(xn))
        trivially = bool(np.all(x[ok] == 0)) or bool(np.all(x[ok] >= 0)) and do > 0.5
        par = "odd" if do < de else "even"
        dmin = min(de, do)
        per[n] = {"ks_even": de, "ks_odd": do, "crit_999": crit, "parity": par, "consistent": bool(dmin < crit),
                  "nonneg": bool(np.all(x[ok] >= 0)), "mean_pos": float(xp.mean()), "mean_neg": float(xn.mean())}
        if par == "odd" and not per[n]["nonneg"]:
            odd.append(n)
        snet.log(f"{n:24s} even {de:.4f} odd {do:.4f} crit {crit:.4f} -> {par}{'' if dmin < crit else '  INCONSISTENT'}")
    snet.log("odd inputs:", odd)
    for n in ALWAYS_ODD:
        assert n in odd, f"{n} measured even?"
    # ---- joint check
    import xgboost as xgb
    y, R, _, W, P = SR.scenario_problem(T)
    tgt = np.column_stack([y, np.nan_to_num(np.abs(R), nan=-1.0), W["displaced"].astype(float),
                           np.nan_to_num(T["x_r_prod"], nan=-1.0)])
    Xr = reflect(X, names, set(odd))
    sel = pos | neg
    te = T["_test"].astype(bool)
    out = {"per_input": per, "odd": odd, "n_pos": int(pos.sum()), "n_neg": int(neg.sum()), "joint": {}}
    for label, Xn in (("reflected", Xr), ("control_not_reflected", X)):
        F = np.where(pos[:, None], X, Xn)
        F = np.column_stack([np.where(F > -1e8, F, np.nan), tgt])
        lab = pos.astype(float)
        tr_ = sel & ~te
        te_ = sel & te
        dtr = xgb.DMatrix(F[tr_], label=lab[tr_], missing=np.nan)
        dte = xgb.DMatrix(F[te_], label=lab[te_], missing=np.nan)
        b = xgb.train({"max_depth": 4, "eta": 0.1, "objective": "binary:logistic", "nthread": 3, "subsample": 0.8,
                       "tree_method": "hist"}, dtr, 200)
        p = b.predict(dte)
        lt = lab[te_]
        # AUC and its bootstrap error over test events
        from sklearn.metrics import roc_auc_score
        auc = float(roc_auc_score(lt, p))
        ev, inv = np.unique(T["_key"][te_], return_inverse=True)
        rng = np.random.default_rng(1)
        boots = []
        for _ in range(100):
            w = rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev)))[inv]
            boots.append(roc_auc_score(lt, p, sample_weight=w))
        out["joint"][label] = {"auc": auc, "err": float(np.std(boots)), "n_test": int(te_.sum())}
        if label == "reflected":
            imp = b.get_score(importance_type="gain")
            fn = names + ["t_clean", "t_absres_d0", "t_absres_z0", "t_absres_tanl", "t_absres_rinv", "t_absres_phi",
                          "t_displaced_window", "t_r_prod"]
            out["joint"][label]["top_gain"] = sorted(((fn[int(k[1:])], v) for k, v in imp.items()), key=lambda z: -z[1])[:10]
        snet.log("joint", label, out["joint"][label])
    json.dump(out, open(snet.OUT / f"symcheck_{a.scen}.json", "w"), indent=1)
    snet.log("written")


if __name__ == "__main__":
    main()
