"""Fit review, step 5: read r03's outputs (fixed table A against the per-track model B), print the IL3 barrel-end
numbers, the skip rates per surface and the resolution difference with bootstrap errors.
  python -B r05_chain_report.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
PARTS = ["ttbar9", "ttbar10", "htt5"]
NAMES = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
rng = np.random.default_rng(1)


def load():
    Z = [dict(np.load(os.path.join(OUT, f"r03_test_{p}.npz"))) for p in PARTS]
    return {k: np.concatenate([z[k] for z in Z]) for k in Z[0]}


def core(x):
    q = np.quantile(x, [0.16, 0.84])
    return (q[1] - q[0]) / 2


def w95(x):
    q = np.quantile(x, [0.025, 0.975])
    return (q[1] - q[0]) / 2


def binom(k, n):
    p = k / max(n, 1)
    return p, np.sqrt(p * (1 - p) / max(n, 1))


def main():
    D = load()
    n = len(D["ot"])
    tru = D["truth"].astype(np.float64)
    m = tru[:, 0] > 0
    aeta = np.abs(D["ids"][:, 4])
    res = {}
    # ---- reproduction of the stored chain fit
    B = np.load("/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval/skips_AAAA_OT_BRGBL_test_base.npz")
    assert np.array_equal(B["ids"], D["ids"][:, :3].astype(np.int32))
    rel = np.abs(B["p00_chi2"] - D["A_p00_chi2"]) / np.maximum(np.abs(B["p00_chi2"]), 1.0)
    res["reproduction: largest |chi2 - stored| / max(chi2, 1), base p00"] = float(rel.max())
    res["reproduction: largest |dchi mask 1 - stored|"] = float(np.abs(B["p00_dchi"][:, 1] - D["A_p00_dchi"][:, 1]).max())
    # ---- which surfaces each winner left out by choice
    pair = D["A_p00_pair"]
    out_left = {}
    for var in ("A", "B"):
        mk = D[f"{var}_mask"]
        left = np.zeros((n, 8), bool)
        for b in range(4):
            w = ((mk >> b) & 1).astype(bool) & (pair[:, b] >= 0)
            left[np.flatnonzero(w), pair[w, b]] = True
        out_left[var] = left
    # own flag of the cluster in the winner's base (outer from o00_O; inner from the base's O)
    O_base = np.stack([D[f"{b}_O"] for b in ("p00", "p01", "p10", "p11")])
    used_base = np.stack([D[f"{b}_used"] for b in ("p00", "p01", "p10", "p11")])
    # ---- IL3 at the barrel end
    il3 = 2
    for reg, (lo, hi) in (("|eta| 1.6-2.0", (1.6, 2.0)), ("|eta| 1.2-1.6", (1.2, 1.6)), ("|eta| below 1.2", (0.0, 1.2))):
        has = m & (pair[:, :2] == il3).any(1) & (aeta >= lo) & (aeta < hi)
        d = {"tracks with IL3 on the outer pair": int(has.sum()), "IL3 cluster own share": float(D["o00_O"][has, il3].mean())}
        for var in ("A", "B"):
            sk = has & out_left[var][:, il3]
            p, pe = binom(sk.sum(), has.sum())
            own = D["o00_O"][sk, il3]
            dW, dK = D[f"{var}_d"], D[f"{var}_d_outer_kept"]
            e_skip = dW[sk] + D["ot"][sk] - tru[sk][:, [2, 3, 4, 5, 6]]
            e_keep = dK[sk] + D["ot"][sk] - tru[sk][:, [2, 3, 4, 5, 6]]
            closer_z0 = np.abs(e_skip[:, 1]) < np.abs(e_keep[:, 1])
            closer_d0 = np.abs(e_skip[:, 0]) < np.abs(e_keep[:, 0])
            d[var] = {"left out share": p, "err": pe, "own share of left out": float(own.mean()) if sk.any() else None,
                      "left out brings z0 closer to truth": float(closer_z0.mean()) if sk.any() else None,
                      "left out brings d0 closer to truth": float(closer_d0.mean()) if sk.any() else None,
                      "IL3 removal chi2 in base p00: median": float(np.median(np.where(pair[has, 0] == il3, D[f"{var}_p00_dchi"][has, 1], D[f"{var}_p00_dchi"][has, 2]))),
                      "share on model-computed sets (base p00)": float(D["A_p00_model"][has].mean())}
        res[f"IL3 {reg}"] = d
    # ---- own clusters left out by choice, per surface and |eta|, A vs B
    rates = {}
    for s in range(8):
        for lo, hi in ((0, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 9)):
            pres = m & used_base[0][:, s] & O_base[0][:, s] & (aeta >= lo) & (aeta < hi) & (pair == s).any(1)
            if pres.sum() < 100:
                continue
            r = {"n": int(pres.sum())}
            for var in ("A", "B"):
                k = (out_left[var][:, s] & pres).sum()
                p, pe = binom(k, pres.sum())
                r[var] = [round(100 * p, 2), round(100 * pe, 2)]
            rates[f"{NAMES[s]} |eta| {lo}-{hi}"] = r
    res["own top cluster on a pair surface left out by choice (%)"] = rates
    # ---- resolution, A vs B (winner of the 27), bootstrap
    from check_slots import classes
    cl = classes(tru)
    import combi
    sel = {"b/c d0": (0, cl["b/c-hadron daughters"]), "prompt d0": (0, cl["prompt (production radius <= 1 mm)"]),
           "prompt z0": (1, cl["prompt (production radius <= 1 mm)"]), "displaced d0": (0, cl["displaced (production radius > 1 mm)"]),
           "displaced not b/c d0": (0, combi.dclass(tru))}
    sc = [1e4, 1e4]
    widths = {}
    for reg, wr in (("all |eta|", np.ones(n, bool)), ("|eta| 1.2-2.0", (aeta >= 1.2) & (aeta < 2.0)), ("|eta| below 1.2", aeta < 1.2),
                    ("|eta| 2.0 and above", aeta >= 2.0)):
        for col, (j, msk) in sel.items():
            k = np.flatnonzero(msk & wr)
            if len(k) < 100:
                continue
            ea = (D["A_d"][k, j] + D["ot"][k, j] - tru[k, 2 + j]) * sc[j]
            eb = (D["B_d"][k, j] + D["ot"][k, j] - tru[k, 2 + j]) * sc[j]
            eo = (D["ot"][k, j] - tru[k, 2 + j]) * sc[j]
            boot = []
            for _ in range(200):
                b = rng.integers(0, len(k), len(k))
                boot.append([core(ea[b]), core(eb[b]), w95(ea[b]), w95(eb[b])])
            boot = np.array(boot)
            widths[f"{reg} | {col}"] = {"n": int(len(k)), "OT core": float(core(eo)),
                                        "A core": float(core(ea)), "B core": float(core(eb)),
                                        "B - A core": float(core(eb) - core(ea)), "err": float(np.std(boot[:, 1] - boot[:, 0])),
                                        "A w95": float(w95(ea)), "B w95": float(w95(eb)),
                                        "B - A w95": float(w95(eb) - w95(ea)), "err w95": float(np.std(boot[:, 3] - boot[:, 2]))}
    res["resolution, um (27-combination winner)"] = widths
    # ---- any skip by choice
    for var in ("A", "B"):
        res[f"{var}: share of matched tracks with at least one skip by choice"] = float((out_left[var][m]).any(1).mean())
    json.dump(res, open(os.path.join(OUT, "r05_test.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
