"""Numpy baselines + aggregation of the NN predictions into results/vertex_summary_<tag>.json.

z0:  FastHisto numpy reference (pt weight, and pt x P(clean) weight) per collection,
     stock L1Vertex (CMSSW emulator on L1TTrack), E2E arms (mean +- std over seeds,
     paired deltas vs stock, event-bootstrap 68% CI of the seed-averaged delta).
xy:  beamspot centre; LSQ solves in the FastHisto window (prompt gate |d0| < 1 mm)
     with weights {unit, pt, 1/sigma_KF^2 (base only: the refit table has no
     covariance), 1/sigma_LUT^2 (static (n_hits, pT) table), 1/sigma_hat^2 (d0 MVA),
     P(clean)/sigma_hat^2}, +- robust 3-sigma clip, +- beamspot pseudo-measurement;
     truth-selected (oracle) solves; E2E xy head arms.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)
from track_mvas import N_FOLDS, SCRATCH, event_folds, load  # noqa: E402
from vertex_study import D0_GATE, Coll, assoc_auc, downstream, lsq_xy, xymetrics, zmetrics  # noqa: E402

rng = np.random.default_rng(7)
SIG_HAT_FLOOR_UM = 10.0
D0_WORD_LSB = 3.90625e-3  # cm: 32 cm / 2^13


def fh(C, w_extra=None):
    from ngtagger.train.nnvtx import HISTO_MAX, HISTO_MIN, N_BINS, _select_window, make_kernel
    z0, pt = C.col("z0"), C.col("pt")
    w = np.minimum(pt, 50.0) * C.mask * (1.0 if w_extra is None else w_extra)
    edges = np.linspace(HISTO_MIN, HISTO_MAX, N_BINS + 1)
    kern = make_kernel("flat", 3)
    zfh = np.zeros(len(z0)); win = np.zeros_like(C.mask, bool)
    for i in range(len(z0)):
        h, _ = np.histogram(z0[i], bins=edges, weights=w[i])
        lo = _select_window(h, kern, 3)
        sel = (z0[i] >= edges[lo]) & (z0[i] < edges[lo + 3]) & (w[i] > 0)
        zfh[i] = np.average(z0[i][sel], weights=w[i][sel]) if sel.any() else 0.5 * (edges[lo] + edges[lo + 3])
        win[i] = sel & (C.mask[i] > 0)
    return zfh, win


def outer_scores(C, folds):
    """(n_ev, MAXT, 5) out-of-sample MVA scores: fold-k events scored by scores[k]."""
    o = np.zeros(C.mask.shape + (5,))
    for k in range(N_FOLDS):
        ev = folds == k
        o[ev] = C.mva_feats(k)[ev]
    return o


def lut_sigma(C, folds):
    """Static sigma(d0) table keyed on online quantities: (n_hits, pT bin),
    n_hits = accepted IT hits (refit) or OT stubs (base); measured per fold on
    the other folds' TP-matched tracks (sigma68 of d0 - d0_TP)."""
    T = C.T
    nh = C.g(T["r_spixNAcceptedHits"] if C.coll == "refit" else T["b_nStubs"])
    ptb = np.digitize(C.col("pt"), [3, 5, 10])
    key = nh * 10 + ptb
    matched = (C.g(T["b_tp_pt"]) > 0) & (C.mask > 0)
    r = (C.col("d0") - C.g(T["b_tp_d0"]))
    out = np.full(C.mask.shape, np.nan)
    for k in range(N_FOLDS):
        tr = (folds != k)[:, None] & matched
        te = (folds == k)[:, None] & (C.mask > 0)
        glob = np.subtract(*np.percentile(r[tr], [84.135, 15.865])) / 2
        for kk in np.unique(key[te]):
            s = tr & (key == kk)
            v = np.subtract(*np.percentile(r[s], [84.135, 15.865])) / 2 if s.sum() >= 50 else glob
            out[te & (key == kk)] = v
    return out


def boot_delta(f, a_list, b_list, n=1000):
    """68% event-bootstrap interval of f(mean_seed a) - f(mean_seed b), f on index sets."""
    n_ev = len(a_list[0])
    vals = []
    for _ in range(n):
        ix = rng.integers(0, n_ev, n_ev)
        vals.append(np.mean([f(a, ix) for a in a_list]) - np.mean([f(b, ix) for b in b_list]))
    return [float(np.percentile(vals, 16)), float(np.percentile(vals, 84))]


def agg(per_seed):
    keys = per_seed[0].keys()
    return {k: [float(np.mean([p[k] for p in per_seed])), float(np.std([p[k] for p in per_seed]))]
            for k in keys if isinstance(per_seed[0][k], (int, float))}


def main(tag="cnn10"):
    T, E = load(f"{SCRATCH}/vtx_dataset_{tag}.npz")
    S = np.load(f"{SCRATCH}/track_mva_scores_{tag}.npz")
    folds = event_folds(E)
    ev = folds >= 0                      # test-eligible events (not cluster-CNN training files)
    gz, gx, gy = E["gen_z"][ev], E["gen_x"][ev], E["gen_y"][ev]
    J = {"n_events": int(len(E["evt"])), "n_test_events": int(ev.sum()), "n_tracks": int(len(T["evt"])),
         "truth_all_events": {"pv_x_mean_um": float(E["gen_x"].mean() * 1e4), "pv_x_std_um": float(E["gen_x"].std() * 1e4),
                              "pv_y_mean_um": float(E["gen_y"].mean() * 1e4), "pv_y_std_um": float(E["gen_y"].std() * 1e4),
                              "pv_z_std_cm": float(E["gen_z"].std()), "corr_xy": float(np.corrcoef(E["gen_x"], E["gen_y"])[0, 1])},
         "z": {}, "xy": {}}
    J["z"]["L1Vertex_stock_on_L1TTrack"] = zmetrics(E["l1vtx_z0"][ev], gz)
    for coll in ("base", "refit"):
        Cf = Coll(T, E, coll, S[f"{coll}_scores"])
        # per-fold quantities need every event (training folds include the train-only files)
        O = outer_scores(Cf, folds)[ev]
        sig_lut = lut_sigma(Cf, folds)[ev]
        bsx, bsy, sbx, sby = (np.zeros(len(folds)) for _ in range(4))
        for k in range(N_FOLDS):
            tr, te = folds != k, folds == k
            bsx[te], bsy[te] = E["gen_x"][tr].mean(), E["gen_y"][tr].mean()
            sbx[te], sby[te] = E["gen_x"][tr].std(), E["gen_y"][tr].std()
        bsx, bsy, sbx, sby = bsx[ev], bsy[ev], sbx[ev], sby[ev]
        C = Cf.subset(ev)
        y = (C.g(T["b_tpFromHardInteraction"]) > 0).astype(float)
        nHS = (y * C.mask).sum(1)
        z0 = C.col("z0")
        Z = J["z"][coll] = {}
        zfh, win = fh(C)
        Z["fasthisto_numpy"] = {**zmetrics(zfh, gz), "assoc_auc_negdz": assoc_auc(-np.abs(z0 - zfh[:, None]), y, C.mask)}
        zfh2, _ = fh(C, w_extra=O[..., 0])
        Z["fasthisto_numpy_ptxPclean"] = {**zmetrics(zfh2, gz),
                                          "assoc_auc_negdz": assoc_auc(-np.abs(z0 - zfh2[:, None]), y, C.mask)}
        if coll == "base":
            Z["L1Vertex_assoc_auc_negdz"] = assoc_auc(-np.abs(z0 - E["l1vtx_z0"][ev][:, None]), y, C.mask)
        # ---- NN z arms
        pz = f"{SCRATCH}/pred_z_{tag}_{coll}.npz"
        if os.path.exists(pz):
            P = np.load(pz)
            arms = sorted({k.split("_s")[0] for k in P.files})
            seeds = sorted({int(k.split("_s")[1].split("_")[0]) for k in P.files})
            Pz = {(arm, s_): P[f"{arm}_s{s_}_z"][ev] for arm in arms for s_ in seeds}
            Pa = {(arm, s_): P[f"{arm}_s{s_}_assoc"][ev] for arm in arms for s_ in seeds}
            per = {}
            for arm in arms:
                per[arm] = [{**zmetrics(Pz[arm, s_], gz), "assoc_auc": assoc_auc(Pa[arm, s_], y, C.mask)} for s_ in seeds]
                Z[f"e2e_{arm}"] = {"seeds": seeds, **agg(per[arm])}
            for arm in arms:
                if arm == "stock":
                    continue
                d = {}
                for key in ("sigma_mad_um", "rms_um", "tail_frac_gt1mm", "eff_0p5mm", "eff_1mm", "assoc_auc"):
                    dl = [per[arm][i][key] - per["stock"][i][key] for i in range(len(seeds))]
                    d[key] = [float(np.mean(dl)), float(np.std(dl))]
                za = [Pz[arm, s_] for s_ in seeds]; zs = [Pz["stock", s_] for s_ in seeds]
                d["boot68_sigma_mad_um"] = boot_delta(lambda z, ix: zmetrics(z[ix], gz[ix])["sigma_mad_um"], za, zs, 300)
                d["boot68_tail_frac"] = boot_delta(lambda z, ix: float(np.mean(np.abs(z[ix] - gz[ix]) > 0.1)), za, zs, 1000)
                aa = [Pa[arm, s_] for s_ in seeds]; as_ = [Pa["stock", s_] for s_ in seeds]
                d["boot68_assoc_auc"] = boot_delta(lambda a_, ix: assoc_auc(a_[ix], y[ix], C.mask[ix]), aa, as_, 100)
                Z[f"delta_{arm}_minus_stock"] = d
        # ---- xy baselines
        X = J["xy"][coll] = {}
        d0, phi = C.col("d0"), C.col("phi")
        gate = (np.abs(d0) < D0_GATE) & (C.mask > 0)
        d0c = d0 - (bsx[:, None] * np.sin(phi) - bsy[:, None] * np.cos(phi))   # beamspot-centred

        def record(name, x, y_, fail=0.0):
            X[name] = {**xymetrics(x, y_, gx, gy, nHS), **downstream(C, x, y_, gx, gy), "fallback_frac": fail}

        record("beamspot_centre", bsx, bsy)
        record("origin", np.zeros_like(bsx), np.zeros_like(bsy))
        # floor: crossed / collapsed quantile pairs (q84 <= q16) are clipped to 1 um in
        # track_mvas; a handful of such tracks would carry ~1e4x the weight of a normal
        # one and single-handedly set the solve. 10 um ~ the prompt-window p2 of sigma_hat.
        sig_hat = np.maximum(np.exp(O[..., 3]), SIG_HAT_FLOOR_UM) * 1e-4  # cm
        weights = {"unit": np.ones_like(d0), "pt": np.minimum(C.col("pt"), 50.0),
                   "lut": 1.0 / sig_lut ** 2, "mva_sd0": 1.0 / sig_hat ** 2,
                   "mva_pclean_sd0": O[..., 0] / sig_hat ** 2}
        if coll == "base":
            weights["kf"] = 1.0 / np.maximum(C.g(T["b_cov_d0_d0"]), 1e-12)
        sels = {"fhwin": win & gate, "oracleHS": (y > 0) & gate & (C.g(T["b_genuine"]) > 0)}
        for sname, sel in sels.items():
            for wname, w in weights.items():
                for robust in (False, True):
                    lams = [None, "bs"] if wname in ("lut", "mva_sd0", "mva_pclean_sd0", "kf") else [None]
                    for lam in lams:
                        lv = (1.0 / sbx[:, None] ** 2, 1.0 / sby[:, None] ** 2) if lam == "bs" else (0.0, 0.0)
                        x, y_, fail = lsq_xy_ev(d0c, phi, np.where(sel, w, 0.0), lv, robust)
                        name = f"lsq_{sname}_{wname}{'_robust' if robust else ''}{'_bsprior' if lam else ''}"
                        record(name, x + bsx, y_ + bsy, fail)
        # hardware word: TTTrack_TrackWord d0 is 13 bits, LSB = 3.9e-3 cm (39 um; measured as
        # d0/hwD0 on these nanos). Re-solve the best configurations with word-quantised d0.
        d0q = np.round(d0 / D0_WORD_LSB) * D0_WORD_LSB
        d0qc = d0q - (bsx[:, None] * np.sin(phi) - bsy[:, None] * np.cos(phi))
        for wname in ("unit", "lut", "mva_sd0"):
            lv = (1.0 / sbx[:, None] ** 2, 1.0 / sby[:, None] ** 2) if wname != "unit" else (0.0, 0.0)
            x, y_, fail = lsq_xy_ev(d0qc, phi, np.where(sels["fhwin"], weights[wname], 0.0), lv, True)
            record(f"lsq_fhwin_{wname}_robust{'_bsprior' if wname != 'unit' else ''}_d0word", x + bsx, y_ + bsy, fail)
        X["n_fhwin_gated_tracks_median"] = float(np.median((win & gate).sum(1)))
        X["nHS_median"] = float(np.median(nHS))
        # ---- NN xy arms
        pxy = f"{SCRATCH}/pred_xy_{tag}_{coll}.npz"
        if os.path.exists(pxy):
            P = np.load(pxy)
            arms = sorted({k.rsplit("_s", 1)[0] for k in P.files})
            per = {}
            for arm in arms:
                seeds = sorted(int(k.rsplit("_s", 1)[1]) for k in P.files if k.rsplit("_s", 1)[0] == arm)
                V = [P[f"{arm}_s{s_}"][ev] for s_ in seeds]
                per[arm] = [{**xymetrics(v[:, 0], v[:, 1], gx, gy), **downstream(C, v[:, 0], v[:, 1], gx, gy)} for v in V]
                vm = np.mean(V, 0)
                X[f"e2e_{arm}"] = {"seeds": seeds, **agg(per[arm]),
                                   "by_nHS_seedavg": xymetrics(vm[:, 0], vm[:, 1], gx, gy, nHS)["by_nHS"]}
            for base_arm in [a_ for a_ in arms if a_.startswith("stock")]:
                mva_arm = base_arm.replace("stock", "d0mva")
                if mva_arm in per:
                    d = {}
                    for key in ("x_rms_um", "y_rms_um", "r_rms_um", "x_sigma_mad_um", "y_sigma_mad_um"):
                        dl = [per[mva_arm][i][key] - per[base_arm][i][key] for i in range(len(per[base_arm]))]
                        d[key] = [float(np.mean(dl)), float(np.std(dl))]
                    X[f"delta_{mva_arm}_minus_{base_arm}"] = d
    out = os.path.join(HERE, "results", f"vertex_summary_{tag}.json")
    json.dump(J, open(out, "w"), indent=1)
    print(f"wrote {out}")


def lsq_xy_ev(d0, phi, w, lam, robust):
    """lsq_xy with per-event lam arrays."""
    lx, ly = lam
    if np.isscalar(lx):
        return lsq_xy(d0, phi, w, (lx, ly), robust)
    s, c = np.sin(phi), np.cos(phi)

    def solve(w):
        Sss = (w * s * s).sum(1) + lx[:, 0]; Scc = (w * c * c).sum(1) + ly[:, 0]
        Ssc = (w * s * c).sum(1); bs = (w * d0 * s).sum(1); bc = (w * d0 * c).sum(1)
        det = Sss * Scc - Ssc ** 2
        return (Scc * bs - Ssc * bc) / det, (Ssc * bs - Sss * bc) / det

    x, y = solve(w)
    if robust:
        r2 = (d0 - (x[:, None] * s - y[:, None] * c)) ** 2 * w
        r2 = np.where(w > 0, r2, np.nan)
        with np.errstate(all="ignore"):
            scale = np.nanmedian(r2, axis=1) / 0.455
        w = np.where(r2 <= 9 * scale[:, None], w, 0.0)
        x, y = solve(w)
    bad = ~np.isfinite(x) | ~np.isfinite(y)
    return np.where(bad, 0.0, x), np.where(bad, 0.0, y), float(bad.mean())


if __name__ == "__main__":
    main(*(sys.argv[1:]))
