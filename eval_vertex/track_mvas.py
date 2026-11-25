"""Per-track resolution-quality MVAs (docs/track-resolution-quality-study.md)
re-trained on NANO tracks, for use as vertexing inputs.

The census-trained taggers (eval_refitq/combinatorics/quality_taggers.py,
resolution_mva.py) cannot be applied here: they were fitted in-memory on census
EMULATED joint IT+OT tracks (no persisted models) and on census-only features
(rank_score, chi2_rphi_it/ot, n_ot ...) that the nano refit does not carry.
So the SAME targets are RETRAINED on nano tracks with nano-available features.

Heads (per collection; the refit collection additionally split into the two
variant windows by FITTED |d0| <= / > 200 um, as the doc mandates):
  clean   P(track clean): base = genuine; refit = genuine AND no wrong IT hit
  d0acc   |d0 - d0_TP| below the clean-population 68.3 pct   (no d0 features)
  z0acc   |z0 - z0_TP| below the clean-population 68.3 pct
  sd0     sigma_hat(d0) = (q84.1 - q15.9)/2, quantile-pair HGB  -- "the d0 MVA"
  sz0     sigma_hat(z0), same
d0-derived features (d0, |d0|, d0/sigma, sigma_KF(d0), refit-base d0 shift) are
withheld from EVERY head (the doc's trap: they buy AUC by penalising displaced
tracks; cleanliness drops them for free). The z0 VALUE is also withheld (a
vertexing input must not encode where the track sits). A separate
"d0acc_withd0" ablation is trained only to report the trap on nano tracks.

Nested event-level cross-fitting so that every score a vertex model sees is out
of sample: for outer fold k, fold-k tracks are scored by a model trained on the
other four folds; for each other fold j, fold-j tracks are scored by a model
trained on the three folds not in {k, j}. Result: scores[k] (n_tracks x n_out).
Events of the cluster-CNN training files (TRAIN_ONLY, fold -1) are in every
training set, are scored by a model trained on the test-eligible folds != k, and
are never evaluated.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

SCRATCH = "/Volumes/WDMac/smartpixels_scratch/vtx_study"
N_FOLDS = 5
D0_SPLIT = 0.02  # cm, on the FITTED d0
OUTPUTS = ["clean", "d0acc", "z0acc", "log_sd0", "log_sz0"]


# Files whose events were used to TRAIN the cluster-angle CNN: their IT angles
# are in-sample, so their events are kept in every training set and never tested.
TRAIN_ONLY = ("_f01_", "_f02_")


def load(path):
    d = np.load(path)
    T = {k[2:]: d[k] for k in d.files if k.startswith("T_")}
    E = {k[2:]: d[k] for k in d.files if k.startswith("E_")}
    E["files"] = d["files"]
    return T, E


def event_folds(E, seed=0, train_only=TRAIN_ONLY):
    """Event -> fold in 0..N_FOLDS-1, or -1 = training-only (CNN-training files)."""
    names = [os.path.basename(str(f)) for f in E["files"]]
    to = np.array([any(t in n for t in train_only) for n in names])[E["file"]]
    f = np.full(len(E["evt"]), -1)
    idx = np.flatnonzero(~to)
    rng = np.random.default_rng(seed)
    f[idx[rng.permutation(len(idx))]] = np.arange(len(idx)) % N_FOLDS
    return f


def _nan_sentinel(x):
    x = np.asarray(x, float).copy()
    x[x <= -998] = np.nan
    return x


def features(T, coll):
    """Online-available per-track features (no truth, no d0, no z0 value)."""
    F = {
        "inv_pt": 1.0 / np.maximum(T["b_pt"], 1e-3), "tanL": T["b_tanL"], "abs_eta": np.abs(T["b_eta"]),
        "nStubs": T["b_nStubs"], "nmiss_interior": T["b_nmiss_interior"],
        "chi2XYRed": T["b_chi2XYRed"], "chi2ZRed": T["b_chi2ZRed"], "chi2BendRed": T["b_chi2BendRed"],
        "trkMVA1": T["b_trkMVA1"],
        "sig_kf_rinv": np.sqrt(np.abs(T["b_cov_rInv_rInv"])), "sig_kf_phi": np.sqrt(np.abs(T["b_cov_phi_phi"])),
        "sig_kf_tanl": np.sqrt(np.abs(T["b_cov_tanL_tanL"])), "sig_kf_z0": np.sqrt(np.abs(T["b_cov_z0_z0"])),
    }
    if coll == "refit":
        F.update({
            "r_inv_pt": 1.0 / np.maximum(T["r_pt"], 1e-3), "r_tanL": T["r_tanL"],
            "dz0_refit": np.abs(T["r_z0"] - T["b_z0"]), "dtanl_refit": np.abs(T["r_tanL"] - T["b_tanL"]),
            "dinvpt_refit": 1.0 / np.maximum(T["r_pt"], 1e-3) - 1.0 / np.maximum(T["b_pt"], 1e-3),
        })
        for c in ["spixRefitPerformed", "spixAnyWindowTruncated", "spixNCrossings", "spixNAcceptedHits",
                  "spixLayerHitMask", "spixMaxWindowMult", "spixChi2IncXTot", "spixChi2IncYTot",
                  "spixChi2IncAlphaTot", "spixChi2ITAtSeed", "spixChi2ITAtRefit", "spixShiftChi2",
                  "spixLogDetRatio"]:
            F[c] = _nan_sentinel(T["r_" + c])
        for c in ["h_nangle", "h_chi2_angle_per_cl", "h_chi2_pos_per_hit", "h_mean_wmult",
                  "h_max_angle_pull", "h_second_angle_pull", "h_max_pos_pull"]:
            F[c] = T[c]
    return F


def d0_features(T, coll):
    """The withheld d0-derived features (ablation only)."""
    p = "r_" if coll == "refit" else "b_"
    sk = np.sqrt(np.abs(T["b_cov_d0_d0"]))
    G = {"abs_d0": np.abs(T[p + "d0"]), "sig_kf_d0": sk, "d0_over_sigma": np.abs(T[p + "d0"]) / sk}
    if coll == "refit":
        G["dd0_refit"] = np.abs(T["r_d0"] - T["b_d0"])
    return G


def truth(T, coll):
    p = "r_" if coll == "refit" else "b_"
    matched = T["b_tp_pt"] > 0
    clean = (T["b_genuine"] > 0) & ((T["t_n_it_wrong"] == 0) if coll == "refit" else True)
    rd0 = np.where(matched, T[p + "d0"] - T["b_tp_d0"], np.nan) * 1e4   # um
    rz0 = np.where(matched, T[p + "z0"] - T["b_tp_z0"], np.nan) * 1e4   # um
    return matched, clean, rd0, rz0


def windows(T, coll):
    if coll == "base":  # 580 um d0 resolution: a 200 um split on the fitted d0 is meaningless
        return {"all": np.ones(len(T["evt"]), bool)}
    ad = np.abs(T["r_d0"])
    return {"prompt": ad <= D0_SPLIT, "displaced": ad > D0_SPLIT}


def _hgb_cls(X, y, seed):
    from sklearn.ensemble import HistGradientBoostingClassifier as GB
    return GB(max_iter=200, learning_rate=0.1, random_state=seed).fit(X, y)


def _hgb_q(X, y, q, seed):
    from sklearn.ensemble import HistGradientBoostingRegressor as GB
    return GB(loss="quantile", quantile=q, max_iter=200, learning_rate=0.1, random_state=seed).fit(X, y)


def fit_predict(X, lab, tr, sc, seed=1):
    """Train all heads on rows tr, predict rows sc. lab: dict of labels/masks.
    Returns (len(sc), 5 + 3) array: OUTPUTS + [q16_d0, q50_d0, q84_d0] for eval."""
    out = np.full((len(sc), 8), np.nan)
    matched, clean, rd0, rz0 = lab
    trm = tr[matched[tr]]
    cl_m = trm[clean[trm]]
    g = _hgb_cls(X[tr], clean[tr], seed)
    out[:, 0] = g.predict_proba(X[sc])[:, 1]
    for j, r in ((1, rd0), (2, rz0)):
        thr = np.percentile(np.abs(r[cl_m]), 68.3)
        y = np.abs(r[trm]) <= thr
        out[:, j] = _hgb_cls(X[trm], y, seed).predict_proba(X[sc])[:, 1]
    for j, r in ((3, rd0), (4, rz0)):
        qs = {q: _hgb_q(X[trm], r[trm], q, seed).predict(X[sc]) for q in (0.15865, 0.5, 0.84135)}
        s = np.maximum(0.5 * (qs[0.84135] - qs[0.15865]), 1.0)
        out[:, j] = np.log(s)
        if j == 3:
            out[:, 5], out[:, 6], out[:, 7] = qs[0.15865], qs[0.5], qs[0.84135]
    return out


def crossfit(T, E, coll, folds_ev, log):
    F = features(T, coll)
    names = list(F)
    X = np.column_stack([F[n] for n in names]).astype(np.float64)
    lab = truth(T, coll)
    tf = folds_ev[T["evt"]]
    W = windows(T, coll)
    scores = np.full((N_FOLDS, len(tf), 8), np.nan)
    for k in range(N_FOLDS):
        t0 = time.perf_counter()
        for wname, win in W.items():
            # outer: train on all folds != k, score fold k
            tr = np.flatnonzero(win & (tf != k))
            sc = np.flatnonzero(win & (tf == k))
            scores[k, sc] = fit_predict(X, lab, tr, sc)
            # training-only events: scored by a model trained on the test-eligible folds != k
            tr = np.flatnonzero(win & (tf >= 0) & (tf != k))
            sc = np.flatnonzero(win & (tf == -1))
            if len(sc):
                scores[k, sc] = fit_predict(X, lab, tr, sc)
            for j in range(N_FOLDS):
                if j == k:
                    continue
                tr = np.flatnonzero(win & (tf != k) & (tf != j))
                sc = np.flatnonzero(win & (tf == j))
                scores[k, sc] = fit_predict(X, lab, tr, sc)
        log(f"[{coll}] outer fold {k} done ({time.perf_counter() - t0:.0f}s)")
    return scores, names


# ------------------------------------------------------------------ evaluation
def sig68(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 30:
        return float("nan")
    q = np.percentile(x, [15.865, 84.135])
    return float(0.5 * (q[1] - q[0]))


def evaluate(T, coll, outer, folds_ev):
    """Per-track performance from the OUTER (fully out-of-sample) scores."""
    from sklearn.metrics import roc_auc_score
    matched, clean, rd0, rz0 = truth(T, coll)
    tested = folds_ev[T["evt"]] >= 0
    W = {k: w & tested for k, w in windows(T, coll).items()}
    tp_d0 = np.abs(T["b_tp_d0"]) * 1e4
    res = {}
    for wname, win in W.items():
        R = {"n_tracks": int(win.sum()), "n_matched": int((win & matched).sum()),
             "clean_frac": float(clean[win].mean())}
        R["auc_clean"] = float(roc_auc_score(clean[win], outer[win, 0]))
        m = win & matched
        cl = m & clean
        for j, name, r in ((1, "d0acc", rd0), (2, "z0acc", rz0)):
            thr = np.percentile(np.abs(r[cl]), 68.3)
            y = np.abs(r[m]) <= thr
            R[f"auc_{name}"] = float(roc_auc_score(y, outer[m, j]))
            R[f"{name}_target_um"] = float(thr)
            ops = {}
            for f in (1.0, 0.5, 0.2, 0.1):
                s = outer[m, j]
                ops[str(f)] = sig68(r[m][s >= np.percentile(s, 100 * (1 - f))])
            R[f"{name}_sigma68_at_keep"] = ops
        # d0 width head
        s = np.exp(outer[m, 3])
        rr = rd0[m]
        q16, q50, q84 = outer[m, 5], outer[m, 6], outer[m, 7]
        R["sd0_coverage_68"] = float(np.mean((rr >= q16) & (rr <= q84)))
        pull_c = (rr - q50) / s
        dec = np.percentile(s, np.linspace(0, 100, 11))
        R["sd0_pull68_by_decile"] = [sig68(pull_c[(s >= dec[i]) & (s <= dec[i + 1])]) for i in range(10)]
        R["sd0_pred_p10_p50_p90_um"] = [float(v) for v in np.percentile(s, [10, 50, 90])]
        R["sd0_rank_sigma68_best_frac"] = {str(f): sig68(rr[s <= np.percentile(s, 100 * f)])
                                           for f in (0.1, 0.2, 0.5, 1.0)}
        R["spearman_sd0_absres"] = float(_spearman(s, np.abs(rr - q50)))
        # NLL (centred) against one global sigma and against sigma_KF (baseline cov, known optimistic)
        glob_s = sig68(rr - q50)
        R["nll_sd0"] = _nll(rr - q50, s)
        R["nll_global"] = _nll(rr - q50, np.full_like(s, glob_s))
        if coll == "base":
            R["nll_kf"] = _nll(rr - q50, np.sqrt(np.abs(T["b_cov_d0_d0"][m])) * 1e4)
        # z0 width
        sz = np.exp(outer[m, 4])
        R["sz0_rank_sigma68_best_frac"] = {str(f): sig68(rz0[m][sz <= np.percentile(sz, 100 * f)])
                                           for f in (0.1, 0.2, 0.5, 1.0)}
        # good-track retention by TRUE |d0| at a cut keeping 80% (d0acc), clean & good tracks
        s1 = outer[m, 1]
        keep = s1 >= np.percentile(s1, 20)
        good = clean[m]
        bands = [(0, 50), (50, 200), (200, 1000), (1000, 1e9)]
        R["d0acc_keep80_retention_by_true_d0"] = {
            f"{lo}-{hi if hi < 1e9 else 'inf'}um": [float(keep[good & (tp_d0[m] >= lo) & (tp_d0[m] < hi)].mean())
                                                    if (good & (tp_d0[m] >= lo) & (tp_d0[m] < hi)).sum() else None,
                                                    int((good & (tp_d0[m] >= lo) & (tp_d0[m] < hi)).sum())]
            for lo, hi in bands}
        res[wname] = R
    return res


def trap_ablation(T, coll, folds_ev, log):
    """d0acc with vs without the d0-derived features, 5-fold out-of-sample."""
    from sklearn.metrics import roc_auc_score
    matched, clean, rd0, _ = truth(T, coll)
    F = features(T, coll)
    G = d0_features(T, coll)
    X0 = np.column_stack(list(F.values()))
    X1 = np.column_stack(list(F.values()) + list(G.values()))
    tf = folds_ev[T["evt"]]
    W = {k: w & (tf >= 0) for k, w in windows(T, coll).items()}
    tp_d0 = np.abs(T["b_tp_d0"]) * 1e4
    out = {}
    for wname, win in W.items():
        m = win & matched
        s0 = np.full(len(tf), np.nan); s1 = np.full(len(tf), np.nan)
        for k in range(N_FOLDS):
            trw = windows(T, coll)[wname] & matched
            tr = np.flatnonzero(trw & (tf != k)); te = np.flatnonzero(m & (tf == k))
            thr = np.percentile(np.abs(rd0[tr][clean[tr]]), 68.3)
            y = np.abs(rd0[tr]) <= thr
            s0[te] = _hgb_cls(X0[tr], y, 1).predict_proba(X0[te])[:, 1]
            s1[te] = _hgb_cls(X1[tr], y, 1).predict_proba(X1[te])[:, 1]
        thr = np.percentile(np.abs(rd0[m & clean]), 68.3)
        y = np.abs(rd0[m]) <= thr
        rec = {}
        for nm, s in (("without_d0", s0[m]), ("with_d0", s1[m])):
            keep = s >= np.percentile(s, 20)
            good = clean[m]
            rec[nm] = {"auc": float(roc_auc_score(y, s)),
                       "keep80_good_retention_true_d0_gt200um": float(keep[good & (tp_d0[m] > 200)].mean())
                       if (good & (tp_d0[m] > 200)).sum() else None,
                       "n_good_true_d0_gt200um": int((good & (tp_d0[m] > 200)).sum())}
        out[wname] = rec
        log(f"[{coll}/{wname}] trap ablation: {rec}")
    return out


def _nll(r, s):
    s = np.maximum(s, 1e-6)
    return float(np.mean(0.5 * np.log(2 * np.pi * s ** 2) + 0.5 * (r / s) ** 2))


def _spearman(a, b):
    from scipy.stats import spearmanr
    return spearmanr(a, b).statistic


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="cnn10")
    a = ap.parse_args()
    a.data = f"{SCRATCH}/vtx_dataset_{a.tag}.npz"
    a.out = f"{SCRATCH}/track_mva_scores_{a.tag}.npz"
    a.json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", f"track_mvas_{a.tag}.json")
    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    T, E = load(a.data)
    folds_ev = event_folds(E)
    log = lambda s: print(s, flush=True)
    J = {"data": a.data, "n_events": int(len(E["evt"])), "n_tracks": int(len(T["evt"])), "folds": N_FOLDS,
         "n_test_events": int((folds_ev >= 0).sum()), "train_only_files": list(TRAIN_ONLY)}
    save = {"folds_ev": folds_ev, "outputs": np.array(OUTPUTS)}
    for coll in ("base", "refit"):
        scores, names = crossfit(T, E, coll, folds_ev, log)
        outer = np.full(scores.shape[1:], np.nan)
        tf = folds_ev[T["evt"]]
        for k in range(N_FOLDS):
            outer[tf == k] = scores[k, tf == k]
        J[coll] = {"features": names, "perf": evaluate(T, coll, outer, folds_ev),
                   "trap_ablation": trap_ablation(T, coll, folds_ev, log)}
        save[f"{coll}_scores"] = scores[:, :, :5].astype(np.float32)
        save[f"{coll}_outer_eval"] = outer.astype(np.float32)
        log(json.dumps(J[coll]["perf"], indent=1))
    np.savez_compressed(a.out, **save)
    json.dump(J, open(a.json, "w"), indent=1)
    log(f"wrote {a.out} and {a.json}")


if __name__ == "__main__":
    main()
