"""Vertexing pilot: E2E NNVtx with vs without the per-track resolution-quality
MVAs, and a PV transverse-position (x, y) head, on the CNN-angle nanos.

  --study z    z0 PV + association: arms stock / +mva / +raw, both collections
  --study xy   PV (x, y) head (refit collection): arms {stock, +d0mva} x {lam learned, lam 0}
  (numpy baselines and the summary: analyze.py)

5-fold event-level cross-validation (same folds as track_mvas.py): every event
is predicted exactly once, by models that never saw it (MVA scores included,
nested cross-fitting). Seeds vary initialisation AND the early-stopping split.
"""
from __future__ import annotations

import argparse
import copy
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)
from track_mvas import N_FOLDS, SCRATCH, event_folds, features, load  # noqa: E402

MAXT = 300
PT_CAP = 128.0
D0_GATE = 0.1  # cm, prompt gate for every transverse solve (NN and numpy alike)


# --------------------------------------------------------------------- data
class Coll:
    """Padded (event, track) view of one collection, tracks sorted by pt desc."""

    def __init__(self, T, E, coll, scores):
        self.coll = coll
        p = "r_" if coll == "refit" else "b_"
        n_ev = len(E["evt"])
        order = np.lexsort((-T[p + "pt"], T["evt"]))
        ev_sorted = T["evt"][order]
        start = np.searchsorted(ev_sorted, np.arange(n_ev))
        rank = np.arange(len(order)) - start[ev_sorted]
        keep = rank < MAXT
        self.idx = np.full((n_ev, MAXT), -1, np.int64)
        self.idx[ev_sorted[keep], rank[keep]] = order[keep]
        self.mask = (self.idx >= 0).astype(np.float32)
        self.n_clipped = int((~keep).sum())
        self.T, self.E, self.p = T, E, p
        self.scores = scores  # (N_FOLDS, n_tracks, 5)

    def subset(self, ev):
        """View restricted to the events ev (e.g. the test-eligible ones)."""
        c = copy.copy(self)
        c.idx, c.mask = self.idx[ev], self.mask[ev]
        return c

    def g(self, arr, fill=0.0):
        out = np.where(self.idx >= 0, arr[np.maximum(self.idx, 0)], fill)
        return out.astype(np.float64)

    def col(self, name):
        return self.g(self.T[self.p + name])

    def stock_feats(self):
        T = self.T
        return np.stack([self.g(np.minimum(T[self.p + "pt"], PT_CAP)), self.g(T["b_trkMVA1"]),
                         self.g(np.abs(T[self.p + "eta"]))], -1)

    def mva_feats(self, k):
        return np.stack([self.g(self.scores[k, :, j]) for j in range(5)], -1)

    def raw_feats(self):
        F = features(self.T, self.coll)
        return np.stack([self.g(np.nan_to_num(v, nan=0.0, posinf=0.0, neginf=0.0)) for v in F.values()], -1)


def standardize(X, mask, tr_ev):
    m = mask[tr_ev] > 0
    mu = X[tr_ev][m].mean(0)
    sd = X[tr_ev][m].std(0) + 1e-6
    return ((X - mu) / sd * mask[..., None]).astype(np.float32)


# ------------------------------------------------------------------ metrics
def mad(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


def zmetrics(zp, gz):
    r = (np.asarray(zp) - gz) * 1e4  # um
    return {"sigma_mad_um": mad(r), "rms_um": float(np.sqrt(np.mean(r ** 2))),
            "core_rms_um": float(np.sqrt(np.mean(r[np.abs(r) < 1000] ** 2))),
            "tail_frac_gt1mm": float(np.mean(np.abs(r) > 1000)),
            "eff_0p5mm": float(np.mean(np.abs(r) < 500)), "eff_1mm": float(np.mean(np.abs(r) < 1000))}


def assoc_auc(score, y, mask):
    from sklearn.metrics import roc_auc_score
    m = mask > 0
    return float(roc_auc_score(y[m], score[m]))


def xymetrics(xp, yp, gx, gy, nbin=None):
    rx, ry = (xp - gx) * 1e4, (yp - gy) * 1e4
    out = {"x_sigma_mad_um": mad(rx), "y_sigma_mad_um": mad(ry),
           "x_rms_um": float(np.sqrt(np.nanmean(rx ** 2))), "y_rms_um": float(np.sqrt(np.nanmean(ry ** 2))),
           "r_rms_um": float(np.sqrt(np.nanmean(rx ** 2 + ry ** 2)))}
    if nbin is not None:
        out["by_nHS"] = {}
        for lo, hi in ((0, 15), (15, 25), (25, 40), (40, 1000)):
            s = (nbin >= lo) & (nbin < hi)
            out["by_nHS"][f"{lo}-{hi}"] = {"n_ev": int(s.sum()), "x_mad": mad(rx[s]), "y_mad": mad(ry[s]),
                                           "r_rms": float(np.sqrt(np.nanmean(rx[s] ** 2 + ry[s] ** 2)))}
    return out


def downstream(C, xp, yp, gx, gy):
    """Effect on the per-track d0-wrt-PV (the tagger quantity), HS TP-matched genuine tracks."""
    T = C.T
    s, c = np.sin(C.col("phi")), np.cos(C.col("phi"))
    hs = (C.g(T["b_tpFromHardInteraction"]) > 0) & (C.g(T["b_genuine"]) > 0) & (C.mask > 0)
    pv_err = ((xp - gx)[:, None] * s - (yp - gy)[:, None] * c) * 1e4
    d0 = C.col("d0")
    tpd0 = C.g(T["b_tp_d0"])
    true_wrt_pv = tpd0 - (gx[:, None] * s - gy[:, None] * c)
    est_wrt_pv = d0 - (xp[:, None] * s - yp[:, None] * c)
    r = (est_wrt_pv - true_wrt_pv)[hs] * 1e4
    q = np.percentile(r, [15.865, 84.135])
    return {"pv_induced_d0_err_rms_um": float(np.sqrt(np.mean(pv_err[hs] ** 2))),
            "d0_wrt_pv_sigma68_um": float(0.5 * (q[1] - q[0])), "n_tracks": int(hs.sum())}


# ------------------------------------------------------------ numpy baselines
def lsq_xy(d0, phi, w, lam=(0.0, 0.0), robust=False):
    """Weighted LSQ PV (x, y) [cm] per event; d0 = x sin - y cos (TTTrack).
    lam: beamspot pseudo-measurement weights (same units as w) toward (0, 0)."""
    s, c = np.sin(phi), np.cos(phi)

    def solve(w):
        Sss = (w * s * s).sum(1) + lam[0]; Scc = (w * c * c).sum(1) + lam[1]
        Ssc = (w * s * c).sum(1); bs = (w * d0 * s).sum(1); bc = (w * d0 * c).sum(1)
        det = Sss * Scc - Ssc ** 2
        with np.errstate(divide="ignore", invalid="ignore"):
            x = (Scc * bs - Ssc * bc) / det
            y = (Ssc * bs - Sss * bc) / det
        return x, y

    x, y = solve(w)
    if robust:
        r2 = (d0 - (x[:, None] * s - y[:, None] * c)) ** 2 * w
        r2 = np.where(w > 0, r2, np.nan)
        with np.errstate(all="ignore"):
            scale = np.nanmedian(r2, axis=1) / 0.455
        w = np.where(r2 <= 9 * scale[:, None], w, 0.0)
        x, y = solve(w)
    n = (w > 0).sum(1)
    bad = ~np.isfinite(x) | ~np.isfinite(y) | ((n < 3) & (lam[0] == 0))
    return np.where(bad, 0.0, x), np.where(bad, 0.0, y), float(bad.mean())


# ------------------------------------------------------------------ training
def tf_setup():
    os.environ.setdefault("KERAS_BACKEND", "tensorflow")
    import tensorflow as tf
    tf.config.set_visible_devices([], "GPU")  # CPU only (tensorflow-metal is installed)
    tf.config.threading.set_intra_op_parallelism_threads(4)
    tf.config.threading.set_inter_op_parallelism_threads(1)


def warm_bias(model, b=1.0):
    """Start the ReLU track-weight output at a positive bias. With the default
    zero bias, 2/3 seeds of the stock builder collapsed on the baseline tracks
    (every track weight driven to 0 = dead ReLU, PV z stuck at a constant).
    An initialisation change only: the architecture is untouched."""
    lay = model.get_layer("weight_out")
    lay.bias.assign(np.full(lay.bias.shape, b, dtype="float32"))


def split_val(tr_ev, seed):
    rng = np.random.default_rng(1000 + seed)
    p = rng.permutation(tr_ev)
    nv = int(round(0.15 * len(p)))
    return np.sort(p[nv:]), np.sort(p[:nv])


def fit(model, inputs, targets, tr, va, loss, loss_w, epochs, log):
    import keras
    model.compile(optimizer=keras.optimizers.Adam(1e-3), loss=loss, loss_weights=loss_w)
    sub = lambda d, ix: [a[ix] for a in d]
    h = model.fit(sub(inputs, tr), sub(targets, tr), validation_data=(sub(inputs, va), sub(targets, va)),
                  epochs=epochs, batch_size=32, verbose=0,
                  callbacks=[keras.callbacks.EarlyStopping(patience=40, restore_best_weights=True)])
    return len(h.history["loss"]), float(np.min(h.history["val_loss"]))


def run_z(C, arms, seeds, epochs, log):
    import keras
    from ngtagger.train.nnvtx import build_e2e_model
    E = C.E
    folds = event_folds(E)
    z0 = C.col("z0").astype(np.float32)
    y = (C.g(C.T["b_tpFromHardInteraction"]) > 0).astype(np.float32)
    gz = E["gen_z"].astype(np.float32).reshape(-1, 1)
    out = {}
    for arm in arms:
        for seed in seeds:
            zp = np.zeros(len(gz)); ap = np.zeros_like(C.mask)
            t0 = time.perf_counter(); ep = []
            for k in range(N_FOLDS):
                te = np.flatnonzero(folds == k)
                tr, va = split_val(np.flatnonzero(folds != k), seed)
                X = C.stock_feats()
                if arm == "mva":
                    X = np.concatenate([X, C.mva_feats(k)], -1)
                elif arm == "raw":
                    X = np.concatenate([X, C.raw_feats()], -1)
                X = standardize(X, C.mask, np.concatenate([tr, va]))
                keras.utils.set_random_seed(seed * 100 + k)
                m = build_e2e_model(X.shape[-1], 0, max_tracks=MAXT)
                warm_bias(m)
                n_ep, _ = fit(m, [z0, X, C.mask], [gz, y], tr, va,
                              [keras.losses.Huber(delta=0.5), keras.losses.BinaryCrossentropy()], [1.0, 5.0],
                              epochs, log)
                ep.append(n_ep)
                pz, pa = m.predict([z0[te], X[te], C.mask[te]], verbose=0, batch_size=64)
                zp[te] = pz[:, 0]; ap[te] = pa
            out[(arm, seed)] = (zp, ap)
            ev = folds >= 0  # train-only events are never predicted
            zm = zmetrics(zp[ev], E["gen_z"][ev])
            log(f"[z/{C.coll}/{arm}/s{seed}] {time.perf_counter() - t0:.0f}s epochs {ep} "
                f"mad {zm['sigma_mad_um']:.0f} tail {zm['tail_frac_gt1mm']:.3f} "
                f"auc {assoc_auc(ap[ev], y[ev], C.mask[ev]):.4f}")
    return out


def run_xy(C, arms, seeds, epochs, log):
    import keras
    from e2e_xy import XY_SCALE, build_e2e_xy
    E = C.E
    folds = event_folds(E)
    z0 = C.col("z0").astype(np.float32)
    y = (C.g(C.T["b_tpFromHardInteraction"]) > 0).astype(np.float32)
    gz = E["gen_z"].astype(np.float32).reshape(-1, 1)
    d0, phi = C.col("d0"), C.col("phi")
    gate = ((np.abs(d0) < D0_GATE) & (C.mask > 0)).astype(np.float32)
    out = {}
    for arm, lam_mode in arms:
        for seed in seeds:
            xyp = np.zeros((len(gz), 2)); t0 = time.perf_counter(); ep = []; lams = []
            for k in range(N_FOLDS):
                te = np.flatnonzero(folds == k)
                trall = np.flatnonzero(folds != k)
                tr, va = split_val(trall, seed)
                bsx, bsy = E["gen_x"][trall].mean(), E["gen_y"][trall].mean()   # beamspot centre
                d0c = ((d0 - (bsx * np.sin(phi) - bsy * np.cos(phi))) * XY_SCALE * C.mask).astype(np.float32)
                gxy = (np.stack([E["gen_x"] - bsx, E["gen_y"] - bsy], -1) * XY_SCALE).astype(np.float32)
                X = standardize(C.stock_feats(), C.mask, trall)
                XY = np.concatenate([C.stock_feats(), np.log1p(np.abs(d0) * 1e4)[..., None]], -1)
                if arm == "d0mva":
                    XY = np.concatenate([XY, C.mva_feats(k)[..., [0, 1, 3]]], -1)  # clean, d0acc, log sd0
                XY = standardize(XY, C.mask, trall)
                keras.utils.set_random_seed(seed * 100 + k)
                m = build_e2e_xy(X.shape[-1], XY.shape[-1], MAXT, lam_mode=lam_mode)
                warm_bias(m)
                ins = [z0, X, C.mask, d0c, phi.astype(np.float32), gate, XY]
                n_ep, _ = fit(m, ins, [gz, y, gxy], tr, va,
                              [keras.losses.Huber(delta=0.5), keras.losses.BinaryCrossentropy(),
                               keras.losses.Huber(delta=2.0)], [1.0, 5.0, 1.0], epochs, log)
                ep.append(n_ep)
                lams.append(float(np.log1p(np.exp(m.get_layer("pv_xy").raw.numpy()))) if lam_mode == "learn" else 0.0)
                _, _, pxy = m.predict([a[te] for a in ins], verbose=0, batch_size=64)
                xyp[te] = pxy / XY_SCALE + np.array([bsx, bsy])
            out[(arm, lam_mode, seed)] = xyp
            ev = folds >= 0
            xm = xymetrics(xyp[ev, 0], xyp[ev, 1], E["gen_x"][ev], E["gen_y"][ev])
            log(f"[xy/{C.coll}/{arm}/{lam_mode}/s{seed}] {time.perf_counter() - t0:.0f}s epochs {ep} lam {np.round(lams, 3)} "
                f"x_mad {xm['x_sigma_mad_um']:.1f} y_mad {xm['y_sigma_mad_um']:.1f} r_rms {xm['r_rms_um']:.1f}")
    return out


# ---------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", choices=["z", "xy"], required=True)
    ap.add_argument("--colls", default="base,refit")
    ap.add_argument("--arms", default=None)
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--epochs", type=int, default=400)
    ap.add_argument("--tag", default="cnn10")
    a = ap.parse_args()
    a.data, a.scores = f"{SCRATCH}/vtx_dataset_{a.tag}.npz", f"{SCRATCH}/track_mva_scores_{a.tag}.npz"
    tf_setup()
    T, E = load(a.data)
    S = np.load(a.scores)
    seeds = [int(s) for s in a.seeds.split(",")]
    log = lambda s: print(s, flush=True)
    for coll in a.colls.split(","):
        C = Coll(T, E, coll, S[f"{coll}_scores"])
        log(f"{coll}: {C.n_clipped} tracks clipped at MAXT={MAXT}")
        if a.study == "z":
            arms = (a.arms or "stock,mva,raw").split(",")
            res = run_z(C, arms, seeds, a.epochs, log)
            np.savez_compressed(f"{SCRATCH}/pred_z_{a.tag}_{coll}.npz",
                                **{f"{arm}_s{s}_z": v[0] for (arm, s), v in res.items()},
                                **{f"{arm}_s{s}_assoc": v[1].astype(np.float32) for (arm, s), v in res.items()})
        else:
            arms = [tuple(x.split(":")) for x in (a.arms or "stock:learn,d0mva:learn,stock:zero,d0mva:zero").split(",")]
            res = run_xy(C, arms, seeds, a.epochs, log)
            np.savez_compressed(f"{SCRATCH}/pred_xy_{a.tag}_{coll}.npz",
                                **{f"{arm}_{lm}_s{s}": v for (arm, lm, s), v in res.items()})


if __name__ == "__main__":
    main()
