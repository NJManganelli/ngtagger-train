"""Write the input matrix of each table file as a plain float32 array (OT inputs + slots), per fill order, so that
training reads it memory-mapped in chunks:  tables/X_<order>_<sample>_fNN.npy

  python -B cache_x.py [--tag _dry]
"""
import argparse
import os

import numpy as np

import drb
from build_table import disk_guard

ap = argparse.ArgumentParser()
ap.add_argument("--tag", default="")
a = ap.parse_args()
files = [("ttbar", 1)] if a.tag else [f for r in drb.SPLIT.values() for f in r]
for sample, f in files:
    disk_guard()
    d = np.load(drb.table_path(sample, f, a.tag))
    ot = d["ot"]
    for order in ("near", "arr"):
        p = os.path.join(drb.OUT, "tables", f"X_{order}_{sample}_f{f:02d}{a.tag}.npy")
        X = np.lib.format.open_memmap(p, mode="w+", dtype=np.float32, shape=(len(ot), ot.shape[1] + d[order].shape[1]))
        X[:, :ot.shape[1]] = ot
        X[:, ot.shape[1]:] = d[order]
        X.flush()
        del X
    print(sample, f, len(ot), flush=True)
