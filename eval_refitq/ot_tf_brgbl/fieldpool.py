"""Phase 3, D2 (deviation 27): the field correction for the displaced fit, taken from the prompt table build's training
tracks (TTbar 1, 2, 3, 5, 7) pooled over the prompt seed types per |eta| bin of 0.1 (the field effect is the path's,
not the seed's).  python -B fieldpool.py <prompt variant tag with the field inputs, e.g. _m2f>
    -> out/field_pooled<tag>.npz (fcorr [8, 24, 2], every index the same table). The medians of deviation 28 (the
    first post-hoc screen, from _m2f, used the least-squares estimators; deviation 32)."""
import os
import sys

import numpy as np

import otcommon as C
import fittables as FT

tag = sys.argv[1]
cal = dict(np.load(os.path.join(C.OUT, f"fit_calib_p3{tag}.npz")))
assert "tru0" in cal, "built without the field inputs"
cal["seed"] = np.zeros(len(cal["eta"]), np.int64)
fc, fn = FT.fit_field(cal, "median")            # deviation 28's estimators (deviation 32)
fc[1:] = fc[0]
np.savez(os.path.join(C.OUT, f"field_pooled{tag}.npz"), fcorr=fc, n=fn[0])
print("pooled b [%]:", np.round(fc[0, :, 0] * 100, 2))
print("pooled a [cm]:", np.round(fc[0, :, 1], 3))

