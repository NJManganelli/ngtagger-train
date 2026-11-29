"""Fit review, step 10: a test of the proposed measurement-error and scattering fixes (diagnostic only; the chain's
tables are not rebuilt; truth used to fit the error model on the TRAINING files, as fu2.Model.fit_noise does, and to
evaluate on the test files).

  python -B r10_errors.py fit                         # training files: the error regression, two materials
  python -B r10_errors.py chain --files ttbar:9      # test file: the chain's clusters refitted per track with A, B, B2, B3

Error regression: per surface, |eta| bin of 0.4 and coordinate, in pT bins (2, 2.5, 3, 4, 5, 7, 10, 20, inf GeV), the
core width^2 of the own-cluster differences against the true helix = sigma_m^2 + k * (mean model scattering variance),
weighted least squares (weights n / core^4); sigma_m floored at 2 um. Pooled over |eta| when fewer than 3 pT bins have
30 tracks.
Materials: 'orig' (fu2.Material: Highland per plane) and 'cum' (the Highland variance taken as the increment of
theta^2(X_cumulative) along the track, planes ordered by crossing radius, so that the log term sees the material
crossed so far).
Variants in 'chain': A fixed table (as built), B per-track model (as built), B2 per-track with 'cum' and the regressed
sigma_m at k = 1, B3 = B2 with the scattering variance scaled by the global k fitted under 'cum'.
"""
import argparse
import json
import os
import pickle
import sys
import time

os.environ.setdefault("DRB_SPLIT", "mixed")
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/fit_review"))
import numpy as np  # noqa: E402

import drb  # noqa: E402
import fu2  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
TPKL = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/eval/cmb_AAAA_OT_BRGBL_tables.pkl"
PTB = np.array([2, 2.5, 3, 4, 5, 7, 10, 20, 1e9])
NAMES = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]


class CumMaterial(fu2.Material):
    """Highland with the log term on the cumulative thickness: theta_j^2 = f(X_<=j) - f(X_<j), f(X) = (c0/p)^2 X (1 + c1 ln X)^2."""

    def __init__(self, k2=1.0):
        super().__init__()
        self.k2 = k2

    def kinks(self, P, pt):
        on, rad, th2, GT, GL = super().kinks(P, pt)
        n, npl = on.shape
        tl = P[:, 4]
        sec = np.sqrt(1 + tl ** 2)
        p = pt * sec
        X = np.zeros((n, npl))
        for k, pl in enumerate(self.planes):
            path = 1.0 / np.maximum(np.abs(tl), 1e-6) if pl["disc"] else 1.0
            X[:, k] = np.maximum(pl["xx0"] * path * sec, 1e-12)
        X = np.where(on, X, 0.0)
        order = np.argsort(np.where(on, rad, np.inf), axis=1)
        Xs = np.take_along_axis(X, order, 1)
        cum = np.cumsum(Xs, axis=1)
        f = lambda x: np.where(x > 0, (self.c0 / p[:, None]) ** 2 * x * (1 + self.c1 * np.log(np.maximum(x, 1e-12))) ** 2, 0.0)  # noqa: E731
        inc = f(cum) - f(cum - Xs)
        th2n = np.zeros_like(th2)
        np.put_along_axis(th2n, order, np.maximum(inc, 0.0), 1)
        return on, rad, self.k2 * np.where(on, th2n, 0.0), GT, GL


def residuals(M, D):
    U = D["truth|U"]
    xt, ms = [], []
    for i in fu2.chunks(len(U)):
        E = fu2.sub(D, i)
        Ui, Vi, Ri, Zi = (E[f"truth|{k}"] for k in "UVRZ")
        Dm, Sin = M.parts(E, Ui, Vi, Ri, Zi)
        X = np.stack([Ui, Vi], axis=2)
        xt.append((X - np.einsum("nsci,ni->nsc", Dm[:, :, :2], fu2.err_true(E))).astype(np.float32))
        ms.append(np.einsum("nsci,nsij,nscj->nsc", Dm[:, :, :2], Sin, Dm[:, :, :2]).astype(np.float32))
    return np.concatenate(xt), np.concatenate(ms)


def regress(D, xt, ms, kfix=None):
    m = D["truth"][:, 0] > 0
    aeta, pt = np.abs(D["ids"][:, 4]), D["ids"][:, 3]
    sig, kk, info = np.zeros((8, 7, 2)), np.zeros((8, 7, 2)), {}
    for s in range(8):
        for b in range(7):
            for c in range(2):
                for pooled in (False, True):
                    sel = m & np.isfinite(D["truth|U"][:, s]) & (pooled | (np.minimum((aeta / 0.4).astype(int), 6) == b))
                    rows = []
                    for lo, hi in zip(PTB[:-1], PTB[1:]):
                        k = sel & (pt >= lo) & (pt < hi)
                        if k.sum() < 30:
                            continue
                        v = xt[k, s, c]
                        q = np.quantile(v, [0.16, 0.84])
                        core = (q[1] - q[0]) / 2
                        rows.append((core ** 2, float(np.mean(ms[k, s, c])), k.sum()))
                    if len(rows) >= 3:
                        break
                if len(rows) < 2:
                    sig[s, b, c], kk[s, b, c] = 5e-4, 1.0
                    continue
                y, x, w = (np.array(t, float) for t in zip(*rows))
                W = w / y ** 2
                A = np.column_stack([np.ones_like(x), x]) * np.sqrt(W)[:, None]
                if kfix is None:
                    a0, k1 = np.linalg.lstsq(A, y * np.sqrt(W), rcond=None)[0]
                else:                       # scattering scale fixed: sigma_m^2 = weighted mean of core^2 - k ms
                    k1 = kfix
                    a0 = float(np.sum(W * (y - k1 * x)) / np.sum(W))
                if kfix is None and a0 < (2e-4) ** 2:
                    a0 = (2e-4) ** 2
                    k1 = float(np.sum(W * x * (y - a0)) / np.sum(W * x * x))
                a0 = max(a0, (2e-4) ** 2)
                sig[s, b, c], kk[s, b, c] = np.sqrt(a0), k1
                info[f"{NAMES[s]} |eta| bin {b} {'uv'[c]}"] = {"sigma_m_um": round(float(np.sqrt(a0) * 1e4), 2), "k": round(float(k1), 3),
                                                               "pooled": pooled, "pT bins": len(rows),
                                                               "core_um_by_pT": [round(float(np.sqrt(t)) * 1e4, 1) for t in y],
                                                               "scat_rms_um_by_pT": [round(float(np.sqrt(t)) * 1e4, 1) for t in x]}
    return sig, kk, info


def fit(a):
    tb = pickle.load(open(TPKL, "rb"))
    M = tb["M"]
    tr = fu2.load(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    res, arrs = {}, {}
    for lab, mat in (("orig", M.mat), ("cum", CumMaterial())):
        Mx = fu2.Model(mat, M.AB, M.calib)
        xt, ms = residuals(Mx, tr)
        sig, kk, info = regress(tr, xt, ms)
        arrs[f"sig_{lab}"], arrs[f"k_{lab}"] = sig, kk
        # global k: median over the bins where scattering dominates at pT 2-3 GeV (scattering rms > 3 x sigma_m)
        dom = [v["k"] for v in info.values() if v["scat_rms_um_by_pT"] and v["scat_rms_um_by_pT"][0] > 3 * v["sigma_m_um"] and not v["pooled"]]
        res[lab] = {"bins": info, "global k (median over scattering-dominated bins)": float(np.median(dom)) if dom else None,
                    "k quartiles": np.quantile(dom, [0.25, 0.5, 0.75]).round(3).tolist() if dom else None, "n dominated bins": len(dom)}
        if lab == "cum":
            kg = res[lab]["global k (median over scattering-dominated bins)"]
            for tag, kf in (("k1", 1.0), ("kg", kg)):
                sf, _, inf2 = regress(tr, xt, ms, kfix=kf)
                arrs[f"sig_cum_{tag}"] = sf
                res[f"cum, k fixed at {kf:.3f}"] = {"bins": inf2}
        del xt, ms
        print(time.strftime("%H:%M:%S"), lab, "done", res[lab]["global k (median over scattering-dominated bins)"], flush=True)
    arrs["sig_old"] = M.sig
    np.savez(os.path.join(OUT, "r10_errors.npz"), **arrs)
    json.dump(res, open(os.path.join(OUT, "r10_errors.json"), "w"), indent=1)
    for lab in ("orig", "cum"):
        print(lab, "global k", res[lab]["global k (median over scattering-dominated bins)"], "quartiles", res[lab]["k quartiles"])
        for s in range(8):
            print("  ", NAMES[s], "u", (arrs[f"sig_{lab}"][s, :, 0] * 1e4).round(1), "v", (arrs[f"sig_{lab}"][s, :, 1] * 1e4).round(1),
                  "k u", arrs[f"k_{lab}"][s, :, 0].round(2), "k v", arrs[f"k_{lab}"][s, :, 1].round(2))
    for tag in ("k1", "kg"):
        print("cum, k fixed", tag)
        for s in range(8):
            print("  ", NAMES[s], "u", (arrs[f"sig_cum_{tag}"][s, :, 0] * 1e4).round(1), "v", (arrs[f"sig_cum_{tag}"][s, :, 1] * 1e4).round(1))


def models(tb):
    M = tb["M"]
    E = np.load(os.path.join(OUT, "r10_errors.npz"))
    J = json.load(open(os.path.join(OUT, "r10_errors.json")))
    kg = J["cum"]["global k (median over scattering-dominated bins)"]
    out = {}
    for lab, mat, sig in (("B2", CumMaterial(1.0), E["sig_cum_k1"]), ("B3", CumMaterial(kg), E["sig_cum_kg"])):
        Mx = fu2.Model(mat, M.AB, M.calib)
        s_ = M.sig.copy()
        s_[:, :, :2] = sig
        Mx.sig = s_
        out[lab] = Mx
    return out, kg


def chain(a):
    import combi
    from combi import TPKL as TP
    import r03_chain_variants as R3
    files = [(x.split(":")[0], int(x.split(":")[1])) for x in a.files.split(",")]
    combi.set_files = lambda set_: files
    tb = pickle.load(open(TP, "rb"))
    M, T = tb["M"], tb["T"]
    Ms, kg = models(tb)
    G, Dall, info = combi.gather("test", (0, 0), tb)
    n = len(Dall["ot"])
    srcs = combi.inner_sources(G, R3.BASES)
    out = {"ids": Dall["ids"][:, :5].astype(np.float32), "truth": Dall["truth"].astype(np.float32), "ot": Dall["ot"],
           "o00_O": G["Oo"], "kg": np.array(kg)}
    for var, Mx, table in (("A", M, T), ("B", M, None), ("B2", Ms["B2"], None), ("B3", Ms["B3"], None)):
        recs = {}
        for b in R3.BASES:
            src, nsk = srcs[b]
            U, V, R_, Z, Oa = combi.merged(G, src)
            recs[b] = R3.fit(Mx, Dall, U, V, R_, Z, table)
            if var == "A":
                out[f"{b}_O"], out[f"{b}_used"] = Oa, np.isfinite(U)
        ch = R3.choose(recs, n)
        for k_, v_ in ch.items():
            out[f"{var}_{k_}"] = v_
        out[f"{var}_p00_dchi"] = recs["p00"].dchi.astype(np.float32)
        out[f"{var}_p00_chi2"] = recs["p00"].chi.astype(np.float32)
        out[f"{var}_p00_nc"] = (2 * np.isfinite(combi.merged(G, srcs["p00"][0])[0]).sum(1)).astype(np.int8)
        if var == "A":
            out["A_p00_pair"], out["A_p00_model"] = recs["p00"].pair, recs["p00"].model
        # truth-cluster chi2 of this model (per track), for the p-value check
        tU = [Dall[f"truth|{k}"] for k in "UVRZ"]
        if table is None:
            _, ct, nct = Mx.estimate(Dall, *tU)
            out[f"{var}_truth_chi2"], out[f"{var}_truth_nc"] = np.nan_to_num(ct, nan=0).astype(np.float32), nct.astype(np.int8)
            xt, ms = residuals(Mx, Dall)
            b4 = np.minimum((np.abs(Dall["ids"][:, 4]) / 0.4).astype(int), 6)
            sg = Mx.sig[np.arange(8)[None, :], b4[:, None], :2]
            out[f"{var}_truth_pull"] = (xt / np.sqrt(sg ** 2 + ms)).astype(np.float32)
        print(time.strftime("%H:%M:%S"), "variant", var, "done", flush=True)
    tag = "_".join(f"{s}{f}" for s, f in files)
    np.savez_compressed(os.path.join(OUT, f"r10_test_{tag}.npz"), **out)
    print("written", tag, n, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fit", "chain"])
    ap.add_argument("--files", default="")
    a = ap.parse_args()
    fit(a) if a.cmd == "fit" else chain(a)


if __name__ == "__main__":
    main()
