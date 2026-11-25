"""Output track word study, part 4: which per-track width predictor matches the actual residual widths best.

  OMP_NUM_THREADS=3 python -B cov.py   -> OUT/cov.json

Tracks and residuals: the shared-network study's test tracks and its residual definition (seedlessRefit as stored
minus truth, winsorised at the window's 99.5 % training cap, matched tracks; the units of joint_heads.UNIT: d0, z0 um;
tanL 1e-5; 1/R 1e-6 / cm; phi urad). These are the residuals the stored network outputs were trained to predict; the
rank-then-fit chain has no stored per-track covariance or per-track network outputs, so it cannot be compared here.

Predictors of the residual width sigma, per track:
  network       exp(log sigma_hat): the ruled network's output (chosen trial, 8 bits), its own window
  per-track     sqrt of the refit's final covariance diagonal, as stored (the per-track Kalman solve of seedlessRefit)
  bin model     the per-track variance averaged over the training tracks of the same bin: |eta| of 0.1, pT 2-3-5-10-inf
                GeV, the pattern of inner surfaces with an attached cluster (the key of the fixed-coefficient tables
                without the ladder bits, which the cache does not hold); fewer than 20 training tracks -> the same
                |eta| and pT bin over all patterns. This stands in for the fit's bin-averaged model covariance.
  bin empirical the mean squared training residual in the same bin (the best constant per bin, Gaussian sense)
  per-track, scaled / bin model, scaled: the same times one factor per head and window fitted on the training tracks
Metrics on the test tracks: information against the window's constant width (nats per track; the tree report's loss,
F = ln sigma), with the event bootstrap and paired differences against the network; and pull widths (core = half of
16-84 %, and half of 2.5-97.5 %) of residual / sigma in quintiles of each predictor's sigma, beside the actual core
width of the residuals and the median predicted sigma in that quintile.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/nmangane/smartpixels/scratch_local/track_mva_shared_network")
import evalcore as EC  # noqa: E402
import snet  # noqa: E402

from mva import disk_free  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/output_format"
HEADS = ["d0", "z0", "tanl", "rinv", "phi"]
VAR = {"d0": "final_var_d0", "z0": "final_var_z0", "tanl": "final_var_tanL", "rinv": "final_var_rInv", "phi": "final_var_phi"}
UNIT = {"d0": 1e4, "z0": 1e4, "tanl": 1e5, "rinv": 1e6, "phi": 1e6}
PT = np.array([2.0, 3.0, 5.0, 10.0])


def widths(x):
    q = np.quantile(x, [0.16, 0.84, 0.025, 0.975])
    return float((q[1] - q[0]) / 2), float((q[3] - q[2]) / 2)


def main():
    print("internal disk free MB:", disk_free(), flush=True)
    E = EC.Eval("AAAA")
    T, S = E.T, E.six
    names = [str(x) for x in T["names_alpha_beta"]]
    X = T["X_alpha_beta"]
    col = {n: i for i, n in enumerate(names)}
    NO = np.load(snet.CACHE / "AAAA_netout_qat8.npz")
    XN = NO["X"].astype(np.float64)
    tr = ~T["_test"] & ~T["_val"]
    eb = np.minimum((np.abs(T["b_eta"]) / 0.1).astype(int), 25)
    pb = np.clip(np.searchsorted(PT, T["b_pt"], side="right") - 1, 0, 3)
    att = np.zeros(len(eb), np.int64)
    for i, s in enumerate(("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")):
        att += (X[:, col[f"{s}_attached"]] > 0.5).astype(np.int64) << i
    key_full = (eb * 4 + pb) * 256 + att
    key_coarse = eb * 4 + pb
    res = {"note": "seedlessRefit residuals on the shared-network study's test tracks", "heads": {}}
    for wn in snet.WINDOWS:
        P, ite, inv, Wt = S.P[wn], S.ite[wn], S.inv[wn], S.w[wn]
        win = np.zeros(len(eb), bool)
        win[S.ite[wn]] = True
        wmask = (np.abs(T["r_d0"]) > 0.02) if wn == "displaced" else (np.abs(T["r_d0"]) <= 0.02)
        trw = tr & wmask
        for k, h in enumerate(HEADS):
            j = P.pidx[h]
            R = P.R[:, j]
            var = X[:, col[VAR[h]]].astype(np.float64)
            okv = np.isfinite(var) & (var > 0)
            sig_trk = np.where(okv, np.sqrt(np.where(okv, var, 1.0)) * UNIT[h], np.nan)
            # bin predictors from the training tracks of this window (matched, with a valid per-track variance)
            m_tr = trw & np.isfinite(R) & okv
            preds = {"network": np.exp(XN[:, k]), "per-track": sig_trk}
            for nm, vals in (("bin model", sig_trk ** 2), ("bin empirical", R ** 2)):
                out = np.full(len(eb), np.nan)
                for key, nmin in ((key_coarse, 1), (key_full, 20)):
                    u, invk, cnt = np.unique(key[m_tr], return_inverse=True, return_counts=True)
                    mean = np.bincount(invk, weights=vals[m_tr]) / cnt
                    good = cnt >= nmin
                    pos = np.searchsorted(u, key)
                    pos = np.minimum(pos, len(u) - 1)
                    hit = (u[pos] == key) & good[pos]
                    out = np.where(hit, np.sqrt(mean[pos]), out)
                preds[nm] = out
            # the same with one scale factor per head and window fitted on the training tracks (Gaussian MLE of the
            # scale: sqrt(mean(R^2 / sigma^2))): tests how well each predictor orders the tracks, apart from its overall scale
            for nm in ("per-track", "bin model"):
                p = preds[nm]
                mm = m_tr & np.isfinite(p) & (p > 0)
                a = float(np.sqrt(np.mean(R[mm] ** 2 / p[mm] ** 2)))
                preds[nm + ", scaled"] = p * a
                res.setdefault("scales", {})[f"{wn}|{h}|{nm}"] = a
            Rt = R[ite]
            mt = np.isfinite(Rt)
            ok_all = mt & np.all([np.isfinite(p[ite]) & (p[ite] > 0) for p in preds.values()], axis=0)
            ne = Wt.shape[1]
            es = lambda x: np.bincount(inv, weights=np.where(ok_all, x, 0.0), minlength=ne)          # noqa: E731
            c = Wt @ es(np.ones(len(ite)))
            L0 = P.base[k + 1] + 0.5 * Rt ** 2 * np.exp(-2 * P.base[k + 1])
            out = {"n_test_used": int(ok_all.sum()), "n_test_matched": int(mt.sum()), "predictors": {}}
            infos = {}
            for nm, p in preds.items():
                F = np.log(p[ite])
                L = F + 0.5 * Rt ** 2 * np.exp(-2 * F)
                infos[nm] = (Wt @ es(np.nan_to_num(L0 - L))) / c
            for nm, p in preds.items():
                s = p[ite][ok_all]
                r = Rt[ok_all]
                q = np.quantile(s, [0.2, 0.4, 0.6, 0.8])
                qb = np.searchsorted(q, s)
                quint = []
                for b in range(5):
                    mm = qb == b
                    cr, wr = widths(r[mm])
                    cp, wp = widths(r[mm] / s[mm])
                    quint.append({"median_sigma": float(np.median(s[mm])), "core_resid": cr, "w95_resid": wr,
                                  "pull_core": cp, "pull_w95": wp, "n": int(mm.sum())})
                d = infos[nm] - infos["network"]
                cp, wp = widths(r / s)
                out["predictors"][nm] = {"info": [float(infos[nm][0]), float(np.std(infos[nm][1:]))],
                                         "minus_network": [float(d[0]), float(np.std(d[1:]))],
                                         "pull_core_all": cp, "pull_w95_all": wp, "quintiles": quint}
            res["heads"][f"{wn}|{h}"] = out
            print(wn, h, {nm: round(v["info"][0], 4) for nm, v in out["predictors"].items()}, flush=True)
    json.dump(res, open(os.path.join(OUT, "cov.json"), "w"), indent=1)
    print("written", os.path.join(OUT, "cov.json"))


if __name__ == "__main__":
    main()
