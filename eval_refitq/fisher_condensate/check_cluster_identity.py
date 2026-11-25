"""Check that every L1TSmartPixelsCluster column (44) is identical in the AAAA, AAAI and IAAA files of each file number,
on the first two events (by AAAA order) of every study file, paired by (run, lumi, event)."""
import os
import sys

import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

nbad, ncmp = 0, 0
for sample, fnum in C.all_files():
    t0 = uproot.open(C.nano_path(sample, "AAAA", fnum))["Events"]
    cols = [k for k in t0.keys() if k.startswith("L1TSmartPixelsCluster_")]
    ids0 = t0.arrays(C.EVENT_ID, library="np")
    keys = [(int(ids0["run"][i]), int(ids0["luminosityBlock"][i]), int(ids0["event"][i])) for i in range(2)]
    ref = t0.arrays(cols, entry_stop=2, library="np")
    for scen in ("AAAI", "IAAA"):
        t = uproot.open(C.nano_path(sample, scen, fnum))["Events"]
        ids = t.arrays(C.EVENT_ID, library="np")
        d = {(int(r), int(l), int(e)): i for i, (r, l, e) in enumerate(zip(ids["run"], ids["luminosityBlock"], ids["event"]))}
        for i, k in enumerate(keys):
            j = d[k]
            A = t.arrays(cols, entry_start=j, entry_stop=j + 1, library="np")
            for c in cols:
                ncmp += 1
                if not np.array_equal(ref[c][i], A[c][0]):
                    nbad += 1
                    print("differs", sample, fnum, scen, k, c)
print("column comparisons", ncmp, "differing", nbad, "columns", len(cols))
