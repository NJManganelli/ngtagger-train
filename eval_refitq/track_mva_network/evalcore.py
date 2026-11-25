"""Evaluation with the tree study's own code (imported, not modified), on the slim cache.

Six track-quality MVAs: standard_retrain_report.Scenario, with standard_retrain.load replaced by the slim cache (the
same targets, windows, per-window Problems, test tracks and bootstrap resamples: 200, seed 20261121). Every metric
array has 1 + 200 entries: the sample, then the resamples, the same for every model, so differences are paired.
Start-radius MVA (cumulative form): standard_retrain_start.track_loss on the test tracks, the bootstrap of its report
(200 resamples of the test events, seed 20261122), and start_radius.figures for its key figures.
"""
from __future__ import annotations

import numpy as np

import snet

N_BOOT = 200


class Eval:
    def __init__(self, mask, T=None):
        C, J, SR, SRS, D = snet.tree_modules()
        import standard_retrain_report as SRR
        self.SRR, self.SRS, self.D, self.J = SRR, SRS, D, J
        T = snet.load_cache(mask) if T is None else T
        self.T = T
        keep = SR.load
        SR.load = lambda m: T                         # the slim cache in place of the full scenario load
        try:
            self.six = SRR.Scenario(mask)
        finally:
            SR.load = keep
        # start-radius MVA: its report's test tracks and bootstrap
        te = np.flatnonzero(T["_test"])
        ev, inv = np.unique(T["_key"][te], return_inverse=True)
        rng = np.random.default_rng(20261122)
        self.s_te, self.s_inv = te, inv
        self.s_W = np.vstack([np.ones(len(ev))] + [rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev)))
                                                  for _ in range(N_BOOT)]).astype(float)
        self.s_base = {"r": np.nan_to_num(T["x_r_prod"][te], nan=-1.0), "has": np.isfinite(T["x_r_prod"][te]),
                       "t": T["x_t"][te], "r1": np.where(np.isfinite(T["x_r1"][te]), T["x_r1"][te], D.R_MAX),
                       "absd0": T["x_absd0"][te], "sig": T["x_sig"][te], "k0s": T["x_k0s"][te], "eta": T["b_eta"][te]}

    def window_test(self, wn):
        """Indices (into the scenario's tracks) of the window's test tracks, in the order the metrics expect."""
        return self.six.ite[wn]

    def six_metrics(self, wn, F):
        return self.six.metrics(wn, np.asarray(F, np.float64))

    def start_metrics(self, S, S1, figures=True):
        """S (n_test, thresholds) = P(r > R) at the test tracks' thresholds, S1 = P(r > r1) (0 without a crossing)."""
        import start_radius as SRH
        T, te, inv, Wt = self.T, self.s_te, self.s_inv, self.s_W
        S = np.asarray(S, np.float64)
        l, c = self.SRS.track_loss("cumulative", T, te, S)
        ok = np.isfinite(l)
        evl = np.bincount(inv, weights=np.where(ok, l, 0), minlength=Wt.shape[1])
        evc = np.bincount(inv, weights=np.where(ok, c, 0), minlength=Wt.shape[1])
        m = {"loss": (Wt @ evl) / (Wt @ evc)}
        if figures:
            Qp = self.D.start_quantiles(S, T["x_R"][te])
            P = dict(self.s_base, Q=Qp, s1=np.asarray(S1, np.float64))
            figs = [SRH.figures(P, w) for w in Wt[:, inv]]
            for kf in self.SRS.KEY_FIGURES:
                m[kf] = np.array([f.get(kf, np.nan) for f in figs])
        m["_l"], m["_c"] = np.where(ok, l, 0.0), np.where(ok, c, 0.0)
        return m


def val_err(a):
    return float(a[0]), float(np.nanstd(a[1:]))


def diff(MA, MB, keys=None):
    """B - A per metric (paired): (value, error)."""
    keys = [k for k in MA if not k.startswith("_") and k in MB] if keys is None else keys
    return {k: val_err(MB[k] - MA[k]) for k in keys}


def top_track(MA, MB, j):
    """Share of the change of head j's information carried by the single test track with the largest loss change, and the
    change without that track (the tree report's single-track robustness)."""
    dl = MA["_L"][:, j] - MB["_L"][:, j]
    dl = dl[np.isfinite(dl)]
    if not len(dl) or not dl.sum():
        return 0.0, 0.0
    top = int(np.argmax(np.abs(dl)))
    return float(dl[top] / dl.sum()), float((dl.sum() - dl[top]) / max(len(dl) - 1, 1))
