"""Phase 3, deviation 28: a field-corrected table <src> with its correction refitted by the median estimators on the
same training tracks (out/fit_calib_p3<calib tag>.npz), optionally with the charge fallback, saved as <dst>.
  python -B mkfield2.py <src tag> <calib tag> <dst tag> [qfall] [qavg=4,5]   (e.g. _m2f _m2f _m2f2; _qm2f _m2f _qfm2f2 qfall)"""
import os
import pickle
import sys

import numpy as np

import otcommon as C
import fittables as FT

src, ctag, dst = sys.argv[1:4]
d = pickle.load(open(os.path.join(C.OUT, f"fittab{C.T}{src}.pkl"), "rb"))
assert d.get("fcorr") is not None, "not a field-corrected table"
cal = dict(np.load(os.path.join(C.OUT, f"fit_calib_p3{ctag}.npz")))
fc, fn = FT.fit_field(cal, "median")
print("b [%] L1L2:", np.round(fc[0, :, 0] * 100, 2))
print("a [cm] L1L2:", np.round(fc[0, :, 1], 3))
d["fcorr"], d["field_method"], d["field_from"] = fc, "median", f"fit_calib_p3{ctag}.npz"
if "qfall" in sys.argv[4:]:
    assert d.get("qbit")
    d["qfall"] = True
for x in sys.argv[4:]:                       # qavg=4,5: seed types whose sets average the two charges (deviation 29)
    if x.startswith("qavg="):
        assert d.get("qbit")
        d["qavg_seeds"] = [int(v) for v in x[5:].split(",")]
pickle.dump(d, open(os.path.join(C.OUT, f"fittab{C.T}{dst}.pkl"), "wb"))
print("wrote", dst)
