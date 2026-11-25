"""Fit review, step 1: dump the fitted ingredients of the reported chain's tables pickle (read only).
Measurement errors per surface and |eta| bin of 0.4, prior widths, set counts per key family.
  python -B r01_model_dump.py
"""
import os
import pickle
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402

import drb  # noqa: E402,F401

TPKL = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/eval/cmb_AAAA_OT_BRGBL_tables.pkl"
tb = pickle.load(open(TPKL, "rb"))
M, T, T1 = tb["M"], tb["T"], tb["T1"]
names = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
print("measurement error sigma [um] (u, v) per |eta| bin of 0.4 (0-0.4 ... 2.4+):")
for s in range(8):
    print(f"  {names[s]} u", (M.sig[s, :, 0] * 1e4).round(1), " v", (M.sig[s, :, 1] * 1e4).round(1))
A, B = M.AB
print("prior sigma (d0 um, z0 um, 1/R 1e-5/cm, phi0 mrad, tanL 1e-3) at pT 2, 5, 20 GeV per |eta| bin of 0.1:")
sc = np.array([1e4, 1e4, 1e5, 1e3, 1e3])
for e in range(26):
    row = []
    for pt in (2.0, 5.0, 20.0):
        C = A[e] + B[e] / pt ** 2
        row.append((np.sqrt(np.diag(C)) * sc).round(1).tolist())
    print(f"  |eta| {e/10:.1f}", row)
print("calib (median sigma_bin / sigma_track) per |eta| bin:")
print(np.array(M.calib).round(2))
print("material planes:")
for p in M.mat.planes:
    print("  ", p)
# set counts: training sets vs model sets
for nm, TT in (("final", T), ("step1", T1)):
    ntr = sum(1 for k, v in TT.sum.items() if k[1] >= 0 and v[0] >= 20 and len(v) == 3)
    nmod = sum(1 for k, v in TT.sum.items() if len(v) > 3)
    nsmall = sum(1 for k, v in TT.sum.items() if k[1] >= 0 and v[0] < 20 and len(v) == 3)
    print(nm, "training sets >= 20:", ntr, "| model-made in pickle:", nmod, "| keys < 20 tracks:", nsmall)
# IL3-containing training keys at |eta| 1.6-2.0
print("final-table keys with IL3 at |eta| bins 16-19 (n tracks, pattern, ladder code, pT bin):")
rows = []
for k, v in T.sum.items():
    e, p_, pat = k
    eb, code = e % 100, e // 100
    if 16 <= eb <= 19 and (pat >> 2) & 1 and p_ >= 0:
        rows.append((eb, p_, pat, code, v[0] if len(v) == 3 else -1))
rows.sort()
for r in rows:
    pats = "+".join(names[s] for s in range(8) if r[2] >> s & 1)
    print(f"   eta bin {r[0]} pT bin {r[1]} pattern {pats:28s} code {r[3]:2d} n {r[4]}")
