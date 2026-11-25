"""Fit review, step 11: report of r10 chain variants (A table, B per-track, B2 per-track with the cumulative Highland
log term and regressed measurement errors, B3 = B2 with the global scattering scale).
  python -B r11_errors_report.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402
from scipy.stats import chi2 as CH  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
PARTS = ["ttbar9", "ttbar10", "htt5"]
NAMES = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
VARS = ["A", "B", "B2", "B3"]
rng = np.random.default_rng(2)


def core(x):
    q = np.quantile(x, [0.16, 0.84])
    return (q[1] - q[0]) / 2


def w95(x):
    q = np.quantile(x, [0.025, 0.975])
    return (q[1] - q[0]) / 2


def main():
    Z_ = [dict(np.load(os.path.join(OUT, f"r10_test_{p}.npz"))) for p in PARTS]
    D = {k: np.concatenate([z[k] for z in Z_]) if np.ndim(Z_[0][k]) else Z_[0][k] for k in Z_[0]}
    n = len(D["ot"])
    tru = D["truth"].astype(np.float64)
    m = tru[:, 0] > 0
    aeta, pt = np.abs(D["ids"][:, 4]), D["ids"][:, 3]
    res = {"global k used in B3": float(D["kg"])}
    # truth-cluster pulls by surface, |eta| and pT class: core of the pull
    pulls = {}
    for s in range(8):
        for lo, hi in ((0, 0.8), (0.8, 1.6), (1.6, 2.4)):
            for plab, plo, phi_ in (("pT 2-3", 0, 3), ("pT 4-10", 4, 10), ("pT > 10", 10, 1e9)):
                row = {}
                for v in ("B", "B2", "B3"):
                    P = D[f"{v}_truth_pull"][:, s]
                    k = m & np.isfinite(P[:, 0]) & (aeta >= lo) & (aeta < hi) & (pt >= plo) & (pt < phi_)
                    if k.sum() < 80:
                        continue
                    row[v] = [round(float(core(P[k, 0])), 2), round(float(core(P[k, 1])), 2), int(k.sum())]
                if row:
                    pulls[f"{NAMES[s]} |eta| {lo}-{hi} {plab}"] = row
    res["truth-cluster pull cores (u, v, n)"] = pulls
    chi = {}
    for v in ("B", "B2", "B3"):
        c, nc = D[f"{v}_truth_chi2"], D[f"{v}_truth_nc"]
        k = m & (nc > 0)
        p = CH.sf(c[k], nc[k])
        chi[v] = {"p<0.001": round(float(np.mean(p < 1e-3)), 4), "p<0.01": round(float(np.mean(p < 0.01)), 4),
                  "median chi2/ndf": round(float(np.median(c[k] / nc[k])), 3),
                  "median chi2/ndf pT > 10": round(float(np.median((c[k] / nc[k])[pt[k] > 10])), 3)}
    res["truth-cluster chi2"] = chi
    # IL3 barrel end and skip shares
    pair = D["A_p00_pair"]
    il3 = 2
    for reg, lo, hi in (("|eta| 1.6-2.0", 1.6, 2.0), ("|eta| below 1.6", 0, 1.6)):
        has = m & (pair[:, :2] == il3).any(1) & (aeta >= lo) & (aeta < hi)
        d = {"tracks": int(has.sum())}
        for v in VARS:
            bit = np.where(pair[:, 0] == il3, 1, 2)
            left = has & (((D[f"{v}_mask"] & bit) > 0))
            d[v] = [round(float(left.sum() / max(has.sum(), 1)), 4), int(left.sum())]
        res[f"IL3 left out, {reg}"] = d
    # resolution
    from check_slots import classes
    import combi
    cl = classes(tru)
    sel = {"b/c d0": (0, cl["b/c-hadron daughters"]), "prompt d0": (0, cl["prompt (production radius <= 1 mm)"]),
           "prompt z0": (1, cl["prompt (production radius <= 1 mm)"]), "displaced d0": (0, cl["displaced (production radius > 1 mm)"]),
           "displaced not b/c d0": (0, combi.dclass(tru))}
    W = {}
    for reg, wr in (("all |eta|", np.ones(n, bool)), ("|eta| below 1.2", aeta < 1.2), ("|eta| 1.2-2.0", (aeta >= 1.2) & (aeta < 2.0)),
                    ("|eta| 2.0 and above", aeta >= 2.0)):
        for col, (j, msk) in sel.items():
            k = np.flatnonzero(msk & wr)
            if len(k) < 100:
                continue
            E = {v: (D[f"{v}_d"][k, j] + D["ot"][k, j] - tru[k, 2 + j]) * 1e4 for v in VARS}
            bs = []
            for _ in range(200):
                b = rng.integers(0, len(k), len(k))
                bs.append([core(E[v][b]) for v in VARS] + [w95(E[v][b]) for v in VARS])
            bs = np.array(bs)
            row = {"n": int(len(k))}
            for i, v in enumerate(VARS):
                row[v] = round(float(core(E[v])), 2)
            for i, v in enumerate(VARS[1:], start=1):
                row[f"{v} - A"] = [round(float(core(E[v]) - core(E["A"])), 2), round(float(np.std(bs[:, i] - bs[:, 0])), 2)]
                row[f"{v} - B"] = [round(float(core(E[v]) - core(E["B"])), 2), round(float(np.std(bs[:, i] - bs[:, 1])), 2)]
                row[f"w95 {v} - B"] = [round(float(w95(E[v]) - w95(E["B"])), 1), round(float(np.std(bs[:, 4 + i] - bs[:, 5])), 1)]
            W[f"{reg} | {col}"] = row
    res["resolution, um"] = W
    json.dump(res, open(os.path.join(OUT, "r11_test.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "truth-cluster pull cores (u, v, n)"}, indent=1))


if __name__ == "__main__":
    main()
