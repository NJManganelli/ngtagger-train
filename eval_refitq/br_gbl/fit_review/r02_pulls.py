"""Fit review, step 2 (diagnostic only; TRUTH for evaluation): on the true own clusters of matched tracks,
  (1) residuals against the true helix (linearised: x - D e) per surface, |eta| bin of 0.4 and coordinate, normalised by
      the model's sigma = sqrt(measurement error^2 + model scattering variance): bias, core, tails;
  (2) the OT prior: e = OT - truth over the fixed-table sigma and over the per-track OT covariance diagonal;
  (3) chi2 and per-surface removal chi2 of the fit on the true own clusters, per-track model vs the fixed table.
  python -B r02_pulls.py --set test|val
Writes /Volumes/WDMac/smartpixels_scratch/fit_review/r02_<set>.json and r02_<set>_arrays.npz (small).
"""
import argparse
import json
import os
import pickle
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402

import drb  # noqa: E402
import fu2  # noqa: E402
from fu2b import PT4  # noqa: E402
from fu2c import with_code  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
TPKL = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/eval/cmb_AAAA_OT_BRGBL_tables.pkl"
SETS = {"test": drb.SPLIT["test"] + drb.SPLIT["test_htt"], "val": drb.SPLIT["val"] + drb.SPLIT["val_htt"]}
NAMES = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
EB4 = [(0.0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4), (2.4, 9.0)]


def core(x):
    x = x[np.isfinite(x)]
    if len(x) < 20:
        return float("nan")
    q = np.quantile(x, [0.16, 0.84])
    return float(q[1] - q[0]) / 2


def stats(x):
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 20:
        return {"n": n}
    med = float(np.median(x))
    c = core(x)
    # error of the median ~ 1.2533 c / sqrt(n) for a Gaussian core; of the core ~ 0.75 c / sqrt(n) (bootstrap-like rule)
    return {"n": n, "median": med, "median_err": 1.2533 * c / np.sqrt(n), "core": c, "core_err": 0.75 * c / np.sqrt(n),
            "rms_trim10": float(np.sqrt(np.mean(np.clip(x, -10 * c, 10 * c) ** 2))) if c > 0 else float("nan"),
            "frac_gt3core": float(np.mean(np.abs(x - med) > 3 * c)), "frac_gt5core": float(np.mean(np.abs(x - med) > 5 * c))}


class Rec:
    """Wraps the fixed table: records per track the table's K, P (and whether the set is model-computed)."""

    def __init__(self, T, n):
        self.T, self.n = T, n
        self.store = {}

    def __call__(self, ids, pat, S, K, Pinv):
        K2, P2 = self.T(ids, pat, S, K, Pinv)
        eb = np.minimum((np.abs(ids[:, 4]) / 0.1).astype(int), 25)
        pb = np.clip(np.searchsorted(PT4, ids[:, 3], side="right") - 1, 0, 3)
        code = ids[:, 5].astype(int)
        model = np.array([len(self.T.sum.get((int(e) + 100 * int(c), int(p_), pat), [0, 0, 0])) > 3
                          for e, p_, c in zip(eb, pb, code)])
        self.store[pat] = self.store.get(pat, []) + [(ids[:, 6].astype(int), S, K, Pinv, K2, P2, model)]
        return K2, P2


def removal(P, x, S):
    """Per track: chi2, and per surface in S the removal chi2 (2 coordinates)."""
    z = np.einsum("nij,nj->ni", P, x)
    chi2 = np.einsum("ni,ni->n", x, z)
    rem = {}
    for j, s in enumerate(S):
        a = [2 * j, 2 * j + 1]
        Pa = P[:, a][:, :, a]
        za = z[:, a]
        rem[s] = np.einsum("ni,nij,nj->n", za, np.linalg.inv(Pa), za)
    return chi2, rem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="test")
    a = ap.parse_args()
    tb = pickle.load(open(TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    D = fu2.load(SETS[a.set])
    n = len(D["ot"])
    m = D["truth"][:, 0] > 0
    U, V, R, Z = (D[f"truth|{k}"] for k in "UVRZ")
    aeta = np.abs(D["ids"][:, 4])
    pt = D["ids"][:, 3]
    sg = np.where(D["ids"][:, 4] < 0, -1.0, 1.0)
    charge = np.sign(D["truth"][:, 4])
    e = fu2.err_true(D)
    res = {"set": a.set, "n_tracks": int(n), "n_matched": int(m.sum())}
    # ---------------------------------------------------------------- (1) residuals against the true helix
    xt = np.full((n, 8, 2), np.nan)
    ms = np.full((n, 8, 2), np.nan)
    for i in fu2.chunks(n):
        E = fu2.sub(D, i)
        Dm, Sin = M.parts(E, U[i], V[i], R[i], Z[i])
        X = np.stack([U[i], V[i]], axis=2)
        xt[i] = X - np.einsum("nsci,ni->nsc", Dm[:, :, :2], fu2.err_true(E))
        ms[i] = np.einsum("nsci,nsij,nscj->nsc", Dm[:, :, :2], Sin, Dm[:, :, :2])
    b4 = np.minimum((aeta / 0.4).astype(int), 6)
    sig = M.sig[np.arange(8)[None, :], b4[:, None], :2]                     # [n, 8, 2]
    smod = np.sqrt(sig ** 2 + ms)
    pull = xt / smod
    out1 = {}
    for s in range(8):
        for bi, (lo, hi) in enumerate(EB4):
            for ptlab, plo, phi_ in (("all pT", 0, 1e9), ("pT > 4", 4, 1e9), ("pT 2-3", 0, 3), ("pT > 10", 10, 1e9)):
                k = m & np.isfinite(U[:, s]) & (aeta >= lo) & (aeta < hi) & (pt >= plo) & (pt < phi_)
                if k.sum() < 30:
                    continue
                d = {}
                for c, cn in ((0, "u"), (1, "v")):
                    mir = sg if (c == 1 and s < 4) else np.ones(n)
                    d[cn + "_resid_um"] = stats(xt[k, s, c] * mir[k] * 1e4)
                    d[cn + "_resid_um_charge_signed"] = stats(xt[k, s, c] * charge[k] * 1e4) if c == 0 else None
                    d[cn + "_pull"] = stats(pull[k, s, c] * mir[k])
                    d[cn + "_model_meas_um"] = float(M.sig[s, bi, c] * 1e4)
                    d[cn + "_model_scat_rms_um"] = float(np.sqrt(np.mean(ms[k, s, c])) * 1e4)
                    d[cn + "_model_scat_median_um"] = float(np.sqrt(np.median(ms[k, s, c])) * 1e4)
                out1[f"{NAMES[s]} |eta| {lo}-{hi} {ptlab}"] = d
    res["residuals_vs_true_helix"] = out1
    # IL3 / IL4 barrel end: by |z| of the cluster and by ladder
    out1b = {}
    for s in (2, 3):
        split = [3.1, 6.25, 10.6, 14.75][s]
        for zlo, zhi in ((0, 10), (10, 15), (15, 18), (18, 19.5), (19.5, 25)):
            for lad, lsel in (("inner ladder", R[:, s] <= split), ("outer ladder", R[:, s] > split)):
                k = m & np.isfinite(U[:, s]) & (np.abs(Z[:, s]) >= zlo) & (np.abs(Z[:, s]) < zhi) & lsel & (pt > 4)
                if k.sum() < 30:
                    continue
                out1b[f"{NAMES[s]} |z| {zlo}-{zhi} {lad} pT>4"] = {
                    "v_resid_um_mirrored": stats(xt[k, s, 1] * sg[k] * 1e4), "u_resid_um": stats(xt[k, s, 0] * 1e4),
                    "v_pull": stats(pull[k, s, 1] * sg[k]), "u_pull": stats(pull[k, s, 0]),
                    "median_abs_eta": float(np.median(aeta[k])), "v_model_scat_rms_um": float(np.sqrt(np.mean(ms[k, s, 1])) * 1e4)}
    res["barrel_end"] = out1b
    # geometry of the own clusters actually used (true own, in the stored slots)
    geo = {}
    for s in range(8):
        k = m & np.isfinite(U[:, s])
        if s < 4:
            geo[NAMES[s]] = {"abs_z_quantiles_50_90_99_999_max": np.quantile(np.abs(Z[k, s]), [0.5, 0.9, 0.99, 0.999, 1.0]).round(3).tolist(),
                             "r_quantiles_1_50_99": np.quantile(R[k, s], [0.01, 0.5, 0.99]).round(3).tolist()}
        else:
            geo[NAMES[s]] = {"abs_z_quantiles_0_1_50_99_100": np.quantile(np.abs(Z[k, s]), [0, 0.01, 0.5, 0.99, 1.0]).round(3).tolist(),
                             "r_quantiles_0_1_50_99_100": np.quantile(R[k, s], [0, 0.01, 0.5, 0.99, 1.0]).round(3).tolist()}
    res["own_cluster_geometry"] = geo
    # ---------------------------------------------------------------- (2) the prior
    A, B = M.AB
    eb = np.minimum((aeta / 0.1).astype(int), 25)
    C = A[eb] + B[eb] / pt[:, None, None] ** 2
    sbin = np.sqrt(np.einsum("nii->ni", C))
    em = e * fu2.flip(D)
    strk = np.sqrt(np.maximum(D["covdiag"], 1e-30))
    okc = (D["covdiag"] > 0).all(1)
    pr = {}
    pnames = ["d0", "z0", "1/R", "phi0", "tanL"]
    for lab, lo, hi in (("all", 0, 9), ("|eta| < 0.8", 0, 0.8), ("0.8-1.6", 0.8, 1.6), ("1.6-2.0", 1.6, 2.0), ("> 2.0", 2.0, 9)):
        k = m & (aeta >= lo) & (aeta < hi)
        d = {"n": int(k.sum()), "share_with_cov": float(okc[k].mean())}
        for j, pn in enumerate(pnames):
            g = em[k, j] / sbin[k, j]
            d[pn] = {"pull_core": core(g), "frac_gt3": float(np.mean(np.abs(g) > 3)), "frac_gt5": float(np.mean(np.abs(g) > 5)),
                     "pull_rms_trim10": float(np.sqrt(np.mean(np.clip(g, -10, 10) ** 2)))}
            kk = k & okc
            if kk.sum() > 200:
                rr = strk[kk, j] * M.calib[eb[kk], j] / sbin[kk, j]       # per-track sigma relative to the bin's
                g2 = em[kk, j] / sbin[kk, j]
                qs = np.quantile(rr, [0.25, 0.5, 0.75])
                qi = np.searchsorted(qs, rr)
                d[pn]["bin_pull_core_by_quartile_of_track_sigma"] = [core(g2[qi == q]) for q in range(4)]
                d[pn]["track_sigma_rel_quartile_medians"] = [float(np.median(rr[qi == q])) for q in range(4)]
                gt = em[kk, j] / (strk[kk, j] * M.calib[eb[kk], j])
                d[pn]["per_track_pull_core"] = core(gt)
                d[pn]["per_track_frac_gt3"] = float(np.mean(np.abs(gt) > 3))
                d[pn]["per_track_frac_gt5"] = float(np.mean(np.abs(gt) > 5))
                # raw OT covariance (uncalibrated) pull
                graw = em[kk, j] / strk[kk, j]
                d[pn]["raw_ot_cov_pull_core"] = core(graw)
        pr[lab] = d
    res["prior"] = pr
    # ---------------------------------------------------------------- (3) chi2 on the true own clusters
    Dc = with_code(D, R, Z)
    Dc["ids"] = np.column_stack([Dc["ids"], np.arange(n)])
    rec = Rec(T, n)
    pt_cb = {}

    def cb(ids, S, K, Pinv):
        pt_cb.setdefault(tuple(S), []).append((ids[:, 6].astype(int), K, Pinv))
    Dsub = {k: (Dc[k][m] if isinstance(Dc[k], np.ndarray) and len(Dc[k]) == n else Dc[k]) for k in Dc}
    M.estimate(Dsub, U[m], V[m], R[m], Z[m], cb=None, table=rec)
    # per-track model: from the recorded (K, Pinv) before the table replaced them
    X2 = np.stack([U, V], axis=2)
    chi_pt, chi_fx = np.full(n, np.nan), np.full(n, np.nan)
    rem_pt, rem_fx = np.full((n, 8), np.nan), np.full((n, 8), np.nan)
    on_model = np.zeros(n, bool)
    nc = np.zeros(n, int)
    for pat, lst in rec.store.items():
        for idx, S, K, Pp, K2, P2, model in lst:
            x = np.concatenate([X2[idx][:, s, :] for s in S], axis=1)
            c1, r1 = removal(Pp, x, S)
            c2, r2 = removal(P2, x, S)
            chi_pt[idx], chi_fx[idx] = c1, c2
            for s in S:
                rem_pt[idx, s], rem_fx[idx, s] = r1[s], r2[s]
            on_model[idx] = model
            nc[idx] = 2 * len(S)
    out3 = {}
    from scipy.stats import chi2 as CH
    for lab, ch in (("per-track model", chi_pt), ("fixed table", chi_fx)):
        k = m & (nc > 0)
        pv = CH.sf(ch[k], nc[k])
        out3[lab] = {"n": int(k.sum()), "p<0.001": float(np.mean(pv < 1e-3)), "p<0.01": float(np.mean(pv < 0.01)),
                     "median chi2/ndf": float(np.median(ch[k] / nc[k]))}
    out3["share of truth fits on model-computed sets"] = float(on_model[m & (nc > 0)].mean())
    rr = {}
    for s in range(8):
        for bi, (lo, hi) in enumerate(EB4):
            k = m & np.isfinite(rem_pt[:, s]) & (aeta >= lo) & (aeta < hi)
            if k.sum() < 30:
                continue
            d = {"n": int(k.sum()), "share on model sets": float(on_model[k].mean())}
            for lab, rm in (("per-track", rem_pt), ("fixed", rem_fx)):
                x = rm[k, s]
                d[lab] = {"median": float(np.median(x)), "frac>9.21": float(np.mean(x > 9.21)), "frac>25": float(np.mean(x > 25)),
                          "frac>100": float(np.mean(x > 100))}
            rr[f"{NAMES[s]} |eta| {lo}-{hi}"] = d
    out3["removal_chi2_true_own"] = rr
    res["chi2_true_own"] = out3
    json.dump(res, open(os.path.join(OUT, f"r02_{a.set}.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(OUT, f"r02_{a.set}_arrays.npz"), xt=xt.astype(np.float32), ms=ms.astype(np.float32),
                        pull=pull.astype(np.float32), rem_pt=rem_pt.astype(np.float32), rem_fx=rem_fx.astype(np.float32),
                        chi_pt=chi_pt.astype(np.float32), chi_fx=chi_fx.astype(np.float32), nc=nc.astype(np.int8),
                        on_model=on_model, ids=D["ids"][:, :5].astype(np.float32), R=R.astype(np.float32), Z=Z.astype(np.float32),
                        matched=m, e=e.astype(np.float32), sbin=sbin.astype(np.float32), strk=strk.astype(np.float32))
    print("written", os.path.join(OUT, f"r02_{a.set}.json"), flush=True)


if __name__ == "__main__":
    main()
