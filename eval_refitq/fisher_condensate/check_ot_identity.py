"""Check, on every file of the study, that L1TTrack (pt, phi, z0, d0) is identical event by event (paired by run, lumi,
event) in the IIII (canon_v4) and AAAA / AAAI / IAAA (canon_v5) files: the jet PoC attaches per-track outputs by OT row."""
import os
import sys

import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

COLS = ["L1TTrack_" + c for c in ("pt", "phi", "z0", "d0")]
bad = 0
nev = 0
for sample, fnum in C.all_files():
    ref = None
    for scen in ["AAAA", "AAAI", "IAAA", "IIII"]:
        A = uproot.open(C.nano_path(sample, scen, fnum))["Events"].arrays(C.EVENT_ID + COLS, library="np")
        d = {(int(r), int(l), int(e)): i for i, (r, l, e) in enumerate(zip(A["run"], A["luminosityBlock"], A["event"]))}
        if ref is None:
            ref, refd = A, d
            continue
        assert set(d) == set(refd), (sample, fnum, scen, "event sets differ")
        for k, i in refd.items():
            j = d[k]
            nev += 1
            if not all(np.array_equal(ref[c][i], A[c][j]) for c in COLS):
                bad += 1
print("event comparisons", nev, "differing", bad)
