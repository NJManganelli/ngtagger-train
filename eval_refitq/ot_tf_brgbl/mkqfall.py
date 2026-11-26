"""Phase 3, deviation 25: the charge-bit table <src> with the charge fallback switched on, saved as <dst> (the sums are
the same; the fallback acts when the table is read).
  python -B mkqfall.py <src tag> <dst tag> [qavg=4,5]   (e.g. _qm2 _qfm2: out/fittab_p2c_qm2.pkl -> _qfm2.pkl;
  qavg: seed types whose sets average the two charges, deviation 29)"""
import os
import pickle
import sys

import otcommon as C

src, dst = (os.path.join(C.OUT, f"fittab{C.T}{t}.pkl") for t in sys.argv[1:3])
d = pickle.load(open(src, "rb"))
assert d.get("qbit"), "not a charge-bit table"
d["qfall"] = True
d["qfall_from"] = os.path.basename(src)
for x in sys.argv[3:]:
    if x.startswith("qavg="):
        d["qavg_seeds"] = [int(v) for v in x[5:].split(",")]
pickle.dump(d, open(dst, "wb"))
print("wrote", dst)
