"""Phase 3: a table variant from an existing table's training sums, without a rebuild (deviations 25, 28, 29, 31):
  python -B mktable.py <src tag> <dst tag> [qfall] [qavg=4,5] [field=<calib tag>]
qfall / qavg as mkqfall.py; field=<calib tag>: the field correction by the median estimators (deviation 28) from
out/fit_calib_p3<calib tag>.npz (a build with OTF_FIT_FIELD=1 and the same model switches as <src>)."""
import os
import pickle
import sys

import numpy as np

import otcommon as C
import fittables as FT

src, dst = sys.argv[1:3]
d = pickle.load(open(os.path.join(C.OUT, f"fittab{C.T}{src}.pkl"), "rb"))
d["made_from"] = f"fittab{C.T}{src}.pkl"
for x in sys.argv[3:]:
    if x == "qfall":
        assert d.get("qbit")
        d["qfall"] = True
    elif x.startswith("qavg="):
        assert d.get("qbit")
        d["qavg_seeds"] = [int(v) for v in x[5:].split(",")]
    elif x.startswith("field="):
        ctag = x[6:]
        cal = dict(np.load(os.path.join(C.OUT, f"fit_calib_p3{ctag}.npz")))
        fc, _ = FT.fit_field(cal, "median")
        d["fcorr"], d["field_method"], d["field_from"] = fc, "median", f"fit_calib_p3{ctag}.npz"
        print("b [%] L1L2:", np.round(fc[0, :, 0] * 100, 2))
    else:
        raise SystemExit(f"unknown option {x}")
pickle.dump(d, open(os.path.join(C.OUT, f"fittab{C.T}{dst}.pkl"), "wb"))
print("wrote", dst, {k: d.get(k) for k in ("qbit", "qfall", "qavg_seeds", "disc_rc", "field_method")})
