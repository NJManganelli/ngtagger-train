"""Diagnostic (does not change the common list): the six track-quality MVAs on the final list (both angles) with and
without the two d0 quantities the start-radius MVA reads today, |d0| of the refit and |d0| / sigma(d0) with the refit's
final sigma(d0); 5 trials each (the deterministic fit and seeds 1-4), the best by validation information. Reports per
scenario and window the change of every MVA's test information and the clean MVA's efficiency for clean tracks by the
particle's |d0| at the 10 % non-clean working point (the displaced-track check), paired.

  TAGGER_SP_COLLECTION=prompt python standard_retrain_d0pair_diag.py AAAA AAAI ...   -> <ROOT>/d0pair_diagnosis.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joint_heads as J                   # noqa: E402
import standard_retrain as SR             # noqa: E402
import standard_retrain_report as RP      # noqa: E402

TRIALS = 5


def best_fit(X, P, tr, va, te):
    base = dict(J.XGB)
    best, bs, Fb = None, -np.inf, None
    for t in range(TRIALS):
        J.XGB.clear()
        J.XGB.update(base, seed=t, nthread=3, **({"subsample": 0.8, "colsample_bynode": 0.8} if t else {}))
        b = J.fit(X, P, tr, "A", 0.0)
        sc = float(P.info(J.predict(b, X[va]), va)[1:].sum())
        if sc > bs:
            best, bs, Fb = t, sc, J.predict(b, X[te])
    J.XGB.clear()
    J.XGB.update(base)
    return Fb


def main():
    out = {}
    for s in sys.argv[1:]:
        T = SR.load(s)
        y, R, _, W, P = SR.scenario_problem(T)
        Sc = RP.Scenario(s)
        X0, n0 = SR.new_features(T, "alpha_beta", final=True)
        ad = np.abs(T["r_d0"])
        sig = np.sqrt(np.where(T["n_final_var"][:, 4] > 0, T["n_final_var"][:, 4], np.nan))
        X1 = np.hstack([X0, np.column_stack([ad, np.where(np.isfinite(sig), ad / np.maximum(sig, 1e-6), SR.SENTINEL)]).astype(np.float32)])
        for wn, m in W.items():
            tr, va = np.flatnonzero(m & ~T["_test"] & ~T["_val"]), np.flatnonzero(m & T["_val"])
            te = Sc.ite[wn]
            M0 = Sc.metrics(wn, best_fit(X0, P[wn], tr, va, te).astype(np.float64))
            M1 = Sc.metrics(wn, best_fit(X1, P[wn], tr, va, te).astype(np.float64))
            d = {k: RP.val_err(M1[k] - M0[k]) for k in M0 if not k.startswith("_")}
            d["n_clean_by_d0"] = M0["_n_clean_by_d0"]
            out[f"{s}|{wn}"] = d
            print(s, wn, {k: tuple(round(x, 4) for x in v) for k, v in d.items() if k.endswith("/info") or k.startswith("clean/eff10")}, flush=True)
        json.dump(out, open(SR.ROOT / "d0pair_diagnosis.json", "w"), indent=1)
        del T, Sc


if __name__ == "__main__":
    main()
