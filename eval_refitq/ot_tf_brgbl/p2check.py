"""Phase 3, deviation 24: is the rebuilt phase-2 table (fittab_p2c_p2rebuild.pkl, the phase-2 settings) the phase-2
table (fittab_p2c.pkl)? Same keys, same counts, same K and P sums; then the rebuilt chain's validation records against
phase 2's (final_p2c_cap8_n50_ttbar_f08.npz).
  python -B p2check.py table | records"""
import os
import pickle
import sys

import numpy as np

import otcommon as C

if sys.argv[1] == "table":
    a = pickle.load(open(os.path.join(C.OUT, "fittab_p2c.pkl"), "rb"))
    b = pickle.load(open(os.path.join(C.OUT, "fittab_p2c_p2rebuild.pkl"), "rb"))
    ka, kb = set(a["sums"]), set(b["sums"])
    print("keys phase 2", len(ka), "rebuilt", len(kb), "common", len(ka & kb))
    dk = max((float(np.max(np.abs(a["sums"][k][0] - b["sums"][k][0]))) for k in ka & kb), default=np.nan)
    dp = max((float(np.max(np.abs(a["sums"][k][1] - b["sums"][k][1]))) for k in ka & kb), default=np.nan)
    dn = sum(a["sums"][k][2] != b["sums"][k][2] for k in ka & kb)
    same = ka == kb and dk == 0 and dp == 0 and dn == 0 and a["alpha_sign"] == b["alpha_sign"] and \
        a["rinv_sign"] == b["rinv_sign"] and a["scale"] == b["scale"]
    print("max |dK sum|", dk, "max |dP sum|", dp, "count mismatches", dn, "scale", a["scale"], b["scale"])
    print("IDENTICAL" if same else "DIFFERENT")
    sys.exit(0 if same else 3)
a = np.load(os.path.join(C.OUT, "final_p2c_cap8_n50_ttbar_f08.npz"), allow_pickle=True)
b = np.load(os.path.join(C.OUT, "final_p2c_cap8_p2rebuild_n50_ttbar_f08.npz"), allow_pickle=True)
bad = [k for k in a.files if k not in b.files or a[k].shape != b[k].shape or
       not np.array_equal(a[k], b[k], equal_nan=a[k].dtype.kind == "f")]
print("arrays", len(a.files), "differing", bad)
sys.exit(0 if not bad else 3)
