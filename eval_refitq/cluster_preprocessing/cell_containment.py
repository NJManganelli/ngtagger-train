"""Share of the tracks' own clusters (TRUTH-ONLY label, used only to count) that lie inside the nearest 2 x 2 or
3 x 3 grid cells around the OT-only projection, for the grids of cluster_flow.py. Reads only
/Volumes/WDMac/smartpixels_scratch/window_occupancy/own_pairs.npz (own-cluster residuals of TTbar files 1, 2, 3, 5).
The cell phase (where the projection falls inside its cell) is averaged over 16 x 16 positions.
"""
import json, numpy as np
P = "/Volumes/WDMac/smartpixels_scratch/window_occupancy/own_pairs.npz"
OUT = "/Volumes/WDMac/smartpixels_scratch/cluster_preprocessing/cell_containment.json"
NAME = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}
DISC_Z = {11: 25.65, 12: 32.65, 13: 41.57, 14: 52.97}
GRIDS = [(0.1, 0.2), (0.2, 0.4), (0.2, 0.8), (0.4, 0.8), (0.4, 1.6), (0.8, 3.2)]
z = np.load(P)
print(z.files)
a = z[z.files[0]]
print(a.shape)
s, pt, eta, u, v = a[:, 0].astype(int), a[:, 1], a[:, 2], a[:, 3], a[:, 4]
F = (np.arange(16) + 0.5) / 16


def inside(x, c, n):
    """fraction of cell phases for which residual x is inside the n nearest cells (n = 2 or 3) of size c."""
    x, c = x[:, None], (c[:, None] if np.ndim(c) else c)
    f = F[None, :]
    if n == 3:
        lo, hi = -(1 + f) * c, (2 - f) * c
    else:
        lo = np.where(f < 0.5, -(1 + f) * c, -f * c)
        hi = np.where(f < 0.5, (1 - f) * c, (2 - f) * c)
    return ((x >= lo) & (x < hi)).mean(axis=1)


out = {}
for k in NAME:
    m = (s == k) & np.isfinite(u) & np.isfinite(v)
    for g in GRIDS:
        cu = g[0]
        if k > 10:                                   # disc phi cells are fixed in angle: width g[0] at r = 8 cm
            r = np.clip(DISC_Z[k] / np.sinh(np.maximum(eta[m], 0.3)), 3.0, 16.0)
            cu = g[0] * r / 8.0
        rec = {"pairs": int(m.sum())}
        for n in (2, 3):
            rec[f"{n}x{n}"] = float((inside(u[m], cu, n) * inside(v[m], g[1], n)).mean())
        out[f"{NAME[k]}_{g[0]*10:g}x{g[1]*10:g}mm"] = rec
        print(f"{NAME[k]} {g[0]*10:g}x{g[1]*10:g}mm pairs={rec['pairs']} 2x2={rec['2x2']:.4f} 3x3={rec['3x3']:.4f}")
json.dump(out, open(OUT, "w"), indent=1)
