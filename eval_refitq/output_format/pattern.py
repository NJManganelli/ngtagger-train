"""Output track word study, part 3: the inner-tracker surface pattern of the rank-then-fit chain (top choice after the
score threshold 0.1; the 3 x 3 ejection is not stored per track).    python -B pattern.py -> OUT/pattern.json

Per test track (TTbar 9, 10, H->tautau 5) and surface (IL1-IL4, ID1-ID4): crossed (the OT-only projection, from the
direct-regression tables), attached (a cluster chosen with score >= 0.1). Entropy of the attached pattern and of the
three-state pattern (attached / crossed but empty / not crossed), and how many distinct patterns cover 99 % / 99.9 %.
"""
import json
import os

import numpy as np

DRB = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt"
OUT = "/Volumes/WDMac/smartpixels_scratch/output_format"


def H(codes):
    _, c = np.unique(codes, return_counts=True)
    p = c / c.sum()
    return float(-(p * np.log2(p)).sum()), c


def cover(c, q):
    s = np.sort(c)[::-1]
    return int(np.searchsorted(np.cumsum(s) / s.sum(), q) + 1)


res = {}
for rk in ("rkmx_out_d3_n50c", "rkmx_out_d4_n50c_g"):
    cross, A = [], []
    for tag, files in (("", [("ttbar", 9), ("ttbar", 10)]), ("_test_htt", [("htt", 5)])):
        c = np.load(os.path.join(DRB, "eval", f"partb_choice_{rk}_slots8-4-8-4{tag}.npz"))
        A.append(np.isfinite(c["U"]) & (c["s1"] >= 0.1))
        cross.append(np.concatenate([np.load(os.path.join(DRB, "tables", f"{s}_f{f:02d}.npz"))["cross"] for s, f in files]))
    A, X = np.concatenate(A), np.concatenate(cross)
    w2 = 2 ** np.arange(8)
    att = (A * w2).sum(1)
    st = np.where(A, 2, np.where(X, 1, 0))                     # 2 attached, 1 crossed but empty, 0 not crossed
    tri = (st * 3 ** np.arange(8)).sum(1)
    ha, ca = H(att)
    ht, ct = H(tri)
    res[rk] = {"n": int(len(A)), "attached_share": A.mean(0).tolist(), "crossed_share": X.mean(0).tolist(),
               "attached_not_crossed_share": (A & ~X).mean(0).tolist(), "crossed_empty_share": (X & ~A).mean(0).tolist(),
               "entropy_attached_bits": ha, "distinct_attached": int(len(ca)), "cover99_attached": cover(ca, 0.99),
               "cover999_attached": cover(ca, 0.999), "entropy_three_state_bits": ht, "distinct_three_state": int(len(ct)),
               "cover99_three_state": cover(ct, 0.99), "cover999_three_state": cover(ct, 0.999),
               "n_attached_mean": float(A.sum(1).mean()), "n_crossed_mean": float(X.sum(1).mean())}
    print(rk, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[rk].items() if not isinstance(v, list)})
json.dump(res, open(os.path.join(OUT, "pattern.json"), "w"), indent=1)
