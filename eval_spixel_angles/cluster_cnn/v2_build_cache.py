"""Cache images + meta (with derived orientation/position features) for the v2 trainings, on WDMac cluster_cnn_v2/arrays/.

  {barrel,disc}_{train,val}: truth-consistent labels only (good()), train capped at NTRAIN, val at 200k
  {barrel,disc}_test:        ALL clusters of test events (linked + unlinked), for evaluation / leak / hybrid
disc = TFPX disks 1-4 (ID1-ID4, the smart-pixel-instrumented discs), both sides.
"""
import os, numpy as np, pandas as pd
from v2_common import load, good, V2, D_ALL

A = os.path.join(V2, "arrays"); os.makedirs(A, exist_ok=True)
imgs = np.load(os.path.join(D_ALL, "images.npy"), mmap_mode="r")
rng = np.random.default_rng(7)
NTRAIN = {"barrel": 10_000_000, "disc": 3_000_000}
for reg, flt in [("barrel", [("subdet", "==", 1)]), ("disc", [("subdet", "==", 2), ("disk", "<=", 4)])]:
    for split, sp in [("test", 2), ("val", 1), ("train", 0)]:
        m = load(flt + [("split", "==", sp)])
        if split != "test":
            m = m[good(m)]
            cap = NTRAIN[reg] if split == "train" else 200_000
            if len(m) > cap:
                m = m.iloc[np.sort(rng.choice(len(m), cap, replace=False))]
            m = m.reset_index(drop=True)
        rows = m.row.values
        assert (np.diff(rows) > 0).all()
        out = np.lib.format.open_memmap(os.path.join(A, f"{reg}_{split}_img.npy"), mode="w+", dtype=np.uint8, shape=(len(m),) + imgs.shape[1:])
        for i in range(0, len(m), 1_000_000):
            out[i:i + 1_000_000] = imgs[rows[i:i + 1_000_000]]
        out.flush(); del out
        m.to_parquet(os.path.join(A, f"{reg}_{split}_meta.parquet"))
        print(reg, split, len(m), flush=True)
