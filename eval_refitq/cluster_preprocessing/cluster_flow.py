"""Cluster data flow for the cluster-preprocessing desk study (doc-archive/direct-regression-bdt/CLUSTER_PREPROCESSING.md).
Read-only on the study-tier TTbar files 1, 2, 3, 5, 7, 8, 9, 10 (never 4 or 6). Reconstruction columns only.

  python -I cluster_flow.py [--nev N] [--files ...]
Outputs: /Volumes/WDMac/smartpixels_scratch/cluster_preprocessing/cluster_flow.json
"""
import argparse, json, os, time
import numpy as np, awkward as ak, uproot

V5 = "/Volumes/WDMac/smartpixels_scratch/canon_v5"
OUT = "/Volumes/WDMac/smartpixels_scratch/cluster_preprocessing"
FILES = [1, 2, 3, 5, 7, 8, 9, 10]
SURF = [1, 2, 3, 4, 11, 12, 13, 14]
NAME = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}
BARREL_R = {1: 2.85, 2: 5.95, 3: 10.33, 4: 14.50}
CL = ["surface", "globalR", "globalPhi", "globalZ", "detId", "localX", "localY", "side"]
NSEC = 9
SECW = 2 * np.pi / NSEC
MARGINS = [0.0, 0.05, 0.15]                      # extra phi on each side of a sector [rad]
# grids: (r-phi cell [cm] at the reference radius, z cell [cm] (barrel) or r cell [cm] (discs))
GRIDS = [(0.1, 0.2), (0.2, 0.4), (0.2, 0.8), (0.4, 0.8), (0.4, 1.6), (0.8, 3.2)]
DISC_RREF = 8.0                                   # disc phi cells are fixed in angle; width quoted at r = 8 cm
ZMAX, RMIN, RMAX = 20.5, 2.5, 16.5
CAPS = [1, 2, 4, 8, 16]


def q(a, ps=(50, 90, 99, 99.9)):
    a = np.asarray(a, float)
    return {"mean": float(a.mean()), **{f"q{p}": float(np.percentile(a, p)) for p in ps}, "max": float(a.max()), "n": int(a.size)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--files", type=int, nargs="+", default=FILES)
    a = ap.parse_args()
    assert not ({4, 6} & set(a.files))
    per_sec = {m: {s: [] for s in SURF + ["all"]} for m in MARGINS}
    per_evt = {s: [] for s in SURF + ["all"]}
    mods = {s: set() for s in SURF}
    per_mod_max = {s: [] for s in SURF}            # per event: the fullest module of the surface
    per_mod_cnt = {s: [] for s in SURF}            # per (event, hit module) counts
    lx = {s: [1e9, -1e9, 1e9, -1e9] for s in SURF}
    rspan = {s: [1e9, -1e9] for s in SURF}
    zspan = {s: [1e9, -1e9] for s in SURF}
    grid = {(s, g): {"hist": np.zeros(4097, np.int64), "nbins": None} for s in SURF for g in GRIDS}
    nev = 0
    t0 = time.time()
    for f in a.files:
        t = uproot.open(f"{V5}/spstudy_AAAA_f{f:02d}_100ev.root")["Events"]
        for A in t.iterate(["L1TSmartPixelsCluster_" + c for c in CL], step_size=10, entry_stop=a.nev):
            for e in range(len(A)):
                c = {k: ak.to_numpy(A["L1TSmartPixelsCluster_" + k][e]) for k in CL}
                nev += 1
                ph = np.mod(c["globalPhi"], 2 * np.pi)
                per_evt["all"].append(len(ph))
                for m in MARGINS:
                    tot = np.zeros(NSEC, int)
                    for s in SURF:
                        p = ph[c["surface"] == s]
                        n = np.zeros(NSEC, int)
                        for k in range(NSEC):
                            d = np.mod(p - (k + 0.5) * SECW + np.pi, 2 * np.pi) - np.pi
                            n[k] = np.count_nonzero(np.abs(d) < SECW / 2 + m)
                        per_sec[m][s].extend(n.tolist())
                        tot += n
                    per_sec[m]["all"].extend(tot.tolist())
                for s in SURF:
                    sel = c["surface"] == s
                    per_evt[s].append(int(sel.sum()))
                    d = c["detId"][sel]
                    u, cnt = np.unique(d, return_counts=True)
                    mods[s].update(u.tolist())
                    per_mod_max[s].append(int(cnt.max()) if len(cnt) else 0)
                    per_mod_cnt[s].append(cnt)
                    x, y, r, z, p = c["localX"][sel], c["localY"][sel], c["globalR"][sel], c["globalZ"][sel], ph[sel]
                    L = lx[s]
                    L[0], L[1], L[2], L[3] = min(L[0], x.min()), max(L[1], x.max()), min(L[2], y.min()), max(L[3], y.max())
                    rspan[s] = [min(rspan[s][0], r.min()), max(rspan[s][1], r.max())]
                    zspan[s] = [min(zspan[s][0], z.min()), max(zspan[s][1], z.max())]
                    for g in GRIDS:
                        rref = BARREL_R[s] if s < 10 else DISC_RREF
                        nphi = int(round(2 * np.pi * rref / g[0]))
                        ip = np.minimum((p / (2 * np.pi) * nphi).astype(np.int64), nphi - 1)
                        if s < 10:
                            nv = int(np.ceil(2 * ZMAX / g[1]))
                            iv = np.clip(((z + ZMAX) / g[1]).astype(np.int64), 0, nv - 1)
                        else:
                            nv1 = int(np.ceil((RMAX - RMIN) / g[1]))
                            iv = np.clip(((r - RMIN) / g[1]).astype(np.int64), 0, nv1 - 1) + nv1 * (z > 0)
                            nv = 2 * nv1
                        _, cnt = np.unique(ip * nv + iv, return_counts=True)
                        G = grid[(s, g)]
                        G["nbins"] = nphi * nv
                        G["hist"] += np.bincount(np.minimum(cnt, 4096), minlength=4097)
        print(time.strftime("%H:%M:%S"), "file", f, "events", nev, f"{time.time() - t0:.0f}s", flush=True)

    out = {"events": nev, "files": a.files, "per_event": {NAME.get(s, s): q(per_evt[s]) for s in per_evt},
           "per_sector": {str(m): {NAME.get(s, s): q(per_sec[m][s]) for s in per_sec[m]} for m in MARGINS},
           "modules": {}, "grid": {}}
    for s in SURF:
        cnt = np.concatenate(per_mod_cnt[s])
        out["modules"][NAME[s]] = {"distinct_modules_seen": len(mods[s]), "clusters_per_hit_module": q(cnt),
                                   "fullest_module_per_event": q(per_mod_max[s]),
                                   "localX_range_cm": lx[s][:2], "localY_range_cm": lx[s][2:],
                                   "globalR_range_cm": rspan[s], "globalZ_range_cm": zspan[s]}
        for g in GRIDS:
            G = grid[(s, g)]
            h = G["hist"].astype(float)
            k = np.arange(len(h))
            ncl = (h * k).sum()
            nb_total = G["nbins"] * nev               # all cells of the grid, including those outside the active area
            occ = h.copy(); occ[0] = nb_total - h.sum()
            cum = np.cumsum(h) / h.sum()              # among non-empty cells
            rec = {"cells_whole_surface": G["nbins"], "cells_per_sector": G["nbins"] / NSEC,
                   "nonempty_cells_per_event": h.sum() / nev, "mean_clusters_per_nonempty_cell": ncl / h.sum(),
                   "mean_clusters_per_cell_all": ncl / nb_total,
                   "q99_nonempty": int(np.searchsorted(cum, 0.99)), "q999_nonempty": int(np.searchsorted(cum, 0.999)),
                   "max": int(np.flatnonzero(h)[-1])}
            for cap in CAPS:
                rec[f"clusters_lost_cap{cap}"] = float((h * np.maximum(k - cap, 0)).sum() / ncl)
                rec[f"cells_over_cap{cap}_per_event"] = float(h[k > cap].sum() / nev)
            out["grid"][f"{NAME[s]}_{g[0]*10:g}x{g[1]*10:g}mm"] = rec
    os.makedirs(OUT, exist_ok=True)
    fn = f"{OUT}/cluster_flow{'_dry' if a.nev else ''}.json"
    json.dump(out, open(fn, "w"), indent=1, default=float)
    print("wrote", fn)


if __name__ == "__main__":
    main()
