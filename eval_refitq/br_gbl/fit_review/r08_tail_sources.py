"""Fit review, step 8: where the chi2 tails of the per-track model come from, on the true own clusters (r02 arrays).
For each true own cluster with a large removal chi2: is the cluster itself an outlier against the true helix
(|pull| > 4 in u or v), is the OT track an outlier against its prior (|e / sigma| > 4 in any parameter), or neither?
  python -B r08_tail_sources.py
"""
import json
import os

import numpy as np

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
NAMES = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]


def share(k, n):
    return [round(100 * k / max(n, 1), 1), round(100 * np.sqrt(max(k, 0.5) / max(n, 1) * (1 - k / max(n, 1)) / max(n, 1)), 1)]


def main():
    A = np.load(os.path.join(OUT, "r02_test_arrays.npz"))
    pull, rem, e, sbin, ids, m, Z = A["pull"], A["rem_pt"], A["e"], A["sbin"], A["ids"], A["matched"], A["Z"]
    aeta = np.abs(ids[:, 4])
    # e is OT - truth (not mirrored); |e/sigma| is mirror-invariant
    pp = np.abs(e / sbin)
    prior_out = (pp > 4).any(1)
    clu_out = (np.abs(pull) > 4).any(2)                  # [n, 8]
    any_clu_out = np.nan_to_num(clu_out, nan=0).astype(bool)
    res = {}
    for thr in (25.0, 100.0):
        tab = {}
        for s in range(8):
            for lo, hi in ((0, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 9)):
                k = m & np.isfinite(rem[:, s]) & (aeta >= lo) & (aeta < hi)
                big = k & (rem[:, s] > thr)
                nb = int(big.sum())
                if k.sum() < 150 or nb < 5:
                    continue
                own_out = big & any_clu_out[:, s]
                oth = big & ~any_clu_out[:, s] & (any_clu_out & np.isfinite(rem)).any(1)
                pri = big & ~any_clu_out[:, s] & ~oth & prior_out
                tab[f"{NAMES[s]} |eta| {lo}-{hi}"] = {
                    "true own clusters": int(k.sum()), f"removal chi2 > {thr:g}": share(nb, k.sum()),
                    "of those: the cluster itself beyond 4 sigma of the true helix": share(own_out.sum(), nb),
                    "another cluster of the fit beyond 4 sigma (not this one)": share(oth.sum(), nb),
                    "no cluster beyond 4 sigma, the OT track beyond 4 sigma of its prior": share(pri.sum(), nb),
                    "none of these": share(nb - own_out.sum() - oth.sum() - pri.sum(), nb)}
        res[f"removal chi2 > {thr:g}"] = tab
    # base rates
    k = m & np.isfinite(rem).any(1)
    res["base rates over matched tracks with a fit"] = {
        "OT track beyond 4 sigma of the prior in any parameter (%)": share((prior_out & k).sum(), k.sum()),
        "at least one own cluster beyond 4 sigma of the true helix (%)": share((any_clu_out & np.isfinite(rem)).any(1)[k].sum(), k.sum())}
    # IL3 barrel end, per-track outliers
    s = 2
    k = m & np.isfinite(rem[:, s]) & (aeta >= 1.6) & (aeta < 2.0)
    big = k & (rem[:, s] > 25)
    res["IL3 |eta| 1.6-2.0, removal chi2 > 25 (per-track model)"] = {
        "n": int(big.sum()), "of": int(k.sum()),
        "IL3 |z| of the cluster": np.abs(Z[big, s]).round(2).tolist(),
        "IL3 pull u, v": pull[big, s].round(1).tolist(),
        "largest |e/sigma| of the OT track": pp[big].max(1).round(1).tolist(),
        "IL3 |z| quantiles of all": np.quantile(np.abs(Z[k, s]), [0.1, 0.5, 0.9]).round(2).tolist()}
    json.dump(res, open(os.path.join(OUT, "r08_test.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
