"""Clusters inside a naive search window around each outer-tracker track's extrapolation, per inner surface
(doc-archive/track-mvas-unattached-clusters/window_occupancy/README.md).

Tracks: every L1TTrack of the TTbar 200-pileup study-tier events (canon_v5, the AAAA files, whose L1TTrack and cluster
tables equal the other scenarios'), no selection. TTbar files 4 and 6 are never read.
Projection: the OT-only helix at each cluster's own radius (barrel) or z (discs); no update from any inner cluster.
Window: a rectangle |u| < W_u, |v| < W_v with u = r dphi and v = dz (barrel) or dr (discs). Per surface, |eta| cell
and target T (98 %, 99 %): the shape s_d(pT) = sqrt(A_d^2 + (B_d / pT)^2) per direction d, fitted (pT bins weighted by
their counts) to the per-direction (1 - (1 - T)/2) quantile of the own-cluster residuals in pT bins, then
W_d = k_d * s_d(pT): for pT < 5 GeV (k_u, k_v) is the smallest-area pair whose rectangle holds T + MARGIN of the own
clusters of that cell; for 5-10 and >= 10 GeV, per direction the 1 - (1 - T - MARGIN)/2 quantile of z_d over that class
(a class's cells pooled until it has MIN_PAIRS; 1-D quantiles stay stable on small samples, where the 2-D search does not).
pT and eta are the OT track's (reconstruction).
TRUTH-ONLY: the own cluster (cluster tpIdx == track tpIdx) is used ONLY to size the windows (files 1, 2, 3, 5) and to
check containment (all files; held out: 7, 8, 9, 10).

  python -I window_occupancy.py pairs --files 1 2 3 5 [--nev N]
  python -I window_occupancy.py fit
  python -I window_occupancy.py count --files 1 2 3 5 7 8 9 10 [--nev N]
  python -I window_occupancy.py report
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/fisher_condensate"))
import common as FC  # noqa: E402  (helix functions; nano_path refuses TTbar files 4 and 6)

OUT = "/Volumes/WDMac/smartpixels_scratch/window_occupancy"
DOC = os.path.expanduser("~/smartpixels/doc-archive/track-mvas-unattached-clusters/window_occupancy")
SURF = [1, 2, 3, 4, 11, 12, 13, 14]
NAME = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}
BARREL_R = {1: 2.85, 2: 5.95, 3: 10.33, 4: 14.50}       # nominal radii [cm] (the background study's windowing.py)
BARREL_ZMAX = 20.5
DISC_Z = {11: 25.65, 12: 32.65, 13: 41.57, 14: 52.97}
DISC_R = (3.0, 16.0)
ETA_CELL = 0.1
N_CELL = 26                                              # |eta| 0 - 2.6
PT_EDGES = np.array([2, 2.5, 3, 4, 5, 7, 10, 20, 1e9])
TARGETS = (0.98, 0.99)
PT_CLASSES = (0.0, 5.0, 10.0)                            # the joint factors per pT class (< 5, 5-10, >= 10 GeV)
MARGIN = 0.0025                                          # sized at T + 0.25 % + one binomial error of the class's sample (at most
                                                         # 0.25 %), so that held-out files reach T (the smallest-area search is
                                                         # optimistic; an uncapped error pushes small classes into the far tail)
MIN_PAIRS = 300                                          # own pairs per (surface, eta cell) for a fit; else neighbours merged
CL = ["globalR", "globalPhi", "globalZ", "surface", "tpIdx"]
TR = ["pt", "phi", "z0", "d0", "rInv", "tanL", "tpIdx"]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def events(fnum, nev=None):
    t = uproot.open(FC.nano_path("ttbar", "AAAA", fnum))["Events"]
    br = ["L1TSmartPixelsCluster_" + c for c in CL] + ["L1TTrack_" + c for c in TR]
    for A in t.iterate(br, step_size=10, entry_stop=nev):
        for e in range(len(A)):
            yield ({k: ak.to_numpy(A["L1TSmartPixelsCluster_" + k][e]) for k in CL},
                   {k: ak.to_numpy(A["L1TTrack_" + k][e]) for k in TR})


def residuals(s, r, ph, z, tr, ti):
    """u = r dphi, v = dz (barrel) or dr (discs) of clusters (r, ph, z) against the OT helix of tracks ti."""
    u = r * FC.wrap(ph - FC.phi_at_r(r, tr["phi"][ti], tr["d0"][ti], tr["rInv"][ti]))
    if s < 10:
        v = z - FC.z_at_r(r, tr["z0"][ti], tr["tanL"][ti], tr["rInv"][ti])
    else:
        v = r - FC.r_at_z(z, tr["z0"][ti], tr["tanL"][ti], tr["rInv"][ti])
    return u, v


def crossing(s, tr):
    """(crosses the surface's active area, reference radius) from the nominal geometry, OT helix only."""
    if s < 10:
        rref = np.full(len(tr["pt"]), BARREL_R[s])
        return np.abs(FC.z_at_r(rref, tr["z0"], tr["tanL"], tr["rInv"])) < BARREL_ZMAX, rref
    zs = np.sign(tr["tanL"]) * DISC_Z[s]
    rref = FC.r_at_z(zs, tr["z0"], tr["tanL"], tr["rInv"])
    ok = np.isfinite(rref) & (rref > DISC_R[0]) & (rref < DISC_R[1])
    return ok, np.where(ok, rref, 5.0)


def eta_of(tr):
    return np.arcsinh(tr["tanL"])


# ---------------------------------------------------------------------------------------------------------- pairs
def own_pairs(fnum, nev=None):
    """Per (matched track, crossed surface): the residual of the nearest own cluster (TRUTH-ONLY match)."""
    rows = []
    for cl, tr in events(fnum, nev):
        eta, pt = eta_of(tr), tr["pt"]
        for s in SURF:
            ok, _ = crossing(s, tr)
            m = (cl["surface"] == s) & (cl["tpIdx"] >= 0)
            if not m.any():
                continue
            ci_all = np.flatnonzero(m)
            o = np.argsort(cl["tpIdx"][ci_all], kind="stable")
            ctp = cl["tpIdx"][ci_all][o]
            tt = np.flatnonzero(ok & (tr["tpIdx"] >= 0))
            lo, hi = np.searchsorted(ctp, tr["tpIdx"][tt]), np.searchsorted(ctp, tr["tpIdx"][tt] + 1)
            n = hi - lo
            if n.sum() == 0:
                continue
            ti = np.repeat(tt, n)
            ci = ci_all[o[np.concatenate([np.arange(a, b) for a, b in zip(lo, hi)])]]
            u, v = residuals(s, cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci], tr, ti)
            d = (u / 0.05) ** 2 + np.nan_to_num((v / 0.5) ** 2, nan=1e18)   # nearest own cluster (rough scales)
            best = {}
            for k in np.argsort(d):
                best.setdefault(ti[k], k)
            k = np.array(list(best.values()), int)
            rows.append(np.column_stack([np.full(len(k), s), pt[ti[k]], np.abs(eta[ti[k]]), u[k], v[k],
                                         np.full(len(k), fnum)]))
    return np.concatenate(rows)


# ---------------------------------------------------------------------------------------------------------- fit
def cell_groups(cnt):
    """Merge |eta| cells with fewer than MIN_PAIRS pairs into their neighbours: per cell, the list of cells pooled."""
    groups = []
    for c in range(N_CELL):
        lo = hi = c
        while cnt[lo:hi + 1].sum() < MIN_PAIRS and (lo > 0 or hi < N_CELL - 1):
            lo, hi = max(lo - 1, 0), min(hi + 1, N_CELL - 1)
        groups.append((lo, hi))
    return groups


def fit_w68(pt, x, qtl=0.68, equal=False):
    """sqrt(a^2 + (b/pT)^2) fitted to the qtl quantile of |x| in pT bins (least squares in w^2 against 1/pT^2);
    the bins weighted by their counts, or equally (equal=True: the tail fits, so the few fast tracks count as much)."""
    xs, ys, ws = [], [], []
    for lo, hi in zip(PT_EDGES[:-1], PT_EDGES[1:]):
        m = (pt >= lo) & (pt < hi) & np.isfinite(x)
        if m.sum() < 30:
            continue
        xs.append(np.mean(1 / pt[m] ** 2)), ys.append(np.quantile(np.abs(x[m]), qtl) ** 2), ws.append(1 if equal else m.sum())
    xs, ys, ws = map(np.array, (xs, ys, ws))
    if len(xs) == 1:
        return float(np.sqrt(ys[0])), 0.0
    A = np.column_stack([np.ones_like(xs), xs]) * np.sqrt(ws)[:, None]
    a2, b2 = np.linalg.lstsq(A, ys * np.sqrt(ws), rcond=None)[0]
    if b2 < 0:
        a2, b2 = np.average(ys, weights=ws), 0.0
    if a2 < 0:
        a2, b2 = 0.0, np.average(ys / xs, weights=ws)
    return float(np.sqrt(a2)), float(np.sqrt(b2))


def min_area_factors(zu, zv, target):
    """(f_u, f_v) with the smallest product whose rectangle |zu| < f_u, |zv| < f_v holds the target share."""
    n = len(zu)
    k = int(np.ceil(target * n))
    best = None
    for fu in np.quantile(zu, np.linspace(min(target, 0.999), 1.0, 80)) * (1 + 1e-9):
        inside = np.sort(zv[zu < fu])
        if len(inside) < k:
            continue
        fv = inside[k - 1] * (1 + 1e-9)
        if np.isfinite(fv) and (best is None or fu * fv < best[0] * best[1]):
            best = (float(fu), float(fv))
    if best is None:                       # no feasible pair on the grid: one common factor (the joint quantile)
        f = float(np.quantile(np.maximum(zu, zv), target)) * (1 + 1e-9)
        best = (f, f)
    return list(best)


def w68(par, pt):
    return np.sqrt(par[0] ** 2 + (par[1] / pt) ** 2)


def fit(a):
    P = np.load(os.path.join(OUT, "own_pairs.npz"))["P"]
    res = {"eta_cell": ETA_CELL, "n_cell": N_CELL, "pt_edges_fit": PT_EDGES.tolist(), "targets": TARGETS,
           "form": "W = f * sqrt(a^2 + (b/pT)^2) per direction; a, b, f per surface and |eta| cell", "surfaces": {}}
    for s in SURF:
        Q = P[P[:, 0] == s]
        cell = np.minimum((Q[:, 2] / ETA_CELL).astype(int), N_CELL - 1)
        cnt = np.bincount(cell, minlength=N_CELL)
        groups = cell_groups(cnt)
        class_groups = []
        for k, plo in enumerate(PT_CLASSES):
            phi_ = PT_CLASSES[k + 1] if k + 1 < len(PT_CLASSES) else 1e9
            mk = (Q[:, 1] >= plo) & (Q[:, 1] < phi_)
            class_groups.append(cell_groups(np.bincount(cell[mk], minlength=N_CELL)))
        rows = []
        for c, (lo, hi) in enumerate(groups):
            m = (cell >= lo) & (cell <= hi)
            if m.sum() < 50:
                rows.append(None)
                continue
            row = {"cells_pooled": [lo, hi], "n_pairs": int(m.sum()), "u": fit_w68(Q[m, 1], Q[m, 3]),
                   "v": fit_w68(Q[m, 1], Q[m, 4]), "shape": {}, "f": {}}
            for t in TARGETS:
                qd = 1 - (1 - t) / 2
                su, sv = fit_w68(Q[m, 1], Q[m, 3], qd), fit_w68(Q[m, 1], Q[m, 4], qd)
                row["shape"][str(t)] = {"u": su, "v": sv}
                row["f"][str(t)] = []
                base = None
                for k, plo in enumerate(PT_CLASSES):
                    phi_ = PT_CLASSES[k + 1] if k + 1 < len(PT_CLASSES) else 1e9
                    glo, ghi = class_groups[k][c]
                    mm = (cell >= glo) & (cell <= ghi) & (Q[:, 1] >= plo) & (Q[:, 1] < phi_)
                    zu = np.abs(Q[mm, 3]) / w68(su, Q[mm, 1])
                    zv = np.nan_to_num(np.abs(Q[mm, 4]) / w68(sv, Q[mm, 1]), nan=np.inf)
                    tt = min(t + MARGIN + min(np.sqrt(t * (1 - t) / max(mm.sum(), 1)), MARGIN), 0.9995)
                    if k == 0:                  # the large class: the smallest-area pair
                        base = min_area_factors(zu, zv, tt) if mm.sum() >= 50 else None
                        row["f"][str(t)].append(base)
                    elif base is None or mm.sum() < 50:
                        row["f"][str(t)].append(base)
                    else:                       # the small classes: a 1-D quantile per direction, the miss budget split
                        qd2 = 1 - (1 - tt) / 2
                        row["f"][str(t)].append([float(np.quantile(zu, qd2)) * (1 + 1e-9),
                                                 float(np.quantile(zv[np.isfinite(zv)], qd2)) * (1 + 1e-9)])
            rows.append(row)
        res["surfaces"][NAME[s]] = rows
        log(NAME[s], "cells fitted", sum(r is not None for r in rows), "pairs", len(Q))
    json.dump(res, open(os.path.join(OUT, "windows.json"), "w"), indent=1)


def window(W, s, pt, aeta, target):
    """(W_u, W_v) per track; NaN where the surface has no fitted cell at that |eta|."""
    rows = W["surfaces"][NAME[s]]
    c = np.minimum((aeta / ETA_CELL).astype(int), N_CELL - 1)
    col = lambda get: np.array([get(r) if r else np.nan for r in rows])     # noqa: E731
    t = str(target)
    au, bu = col(lambda r: r["shape"][t]["u"][0]), col(lambda r: r["shape"][t]["u"][1])
    av, bv = col(lambda r: r["shape"][t]["v"][0]), col(lambda r: r["shape"][t]["v"][1])
    k = np.searchsorted(PT_CLASSES, pt, side="right") - 1
    fu = np.full(len(pt), np.nan)
    fv = np.full(len(pt), np.nan)
    for j in range(len(PT_CLASSES)):
        cu = col(lambda r: r["f"][t][j][0] if r["f"][t][j] else np.nan)
        cv = col(lambda r: r["f"][t][j][1] if r["f"][t][j] else np.nan)
        fu = np.where(k == j, cu[c], fu)
        fv = np.where(k == j, cv[c], fv)
    return fu * np.sqrt(au[c] ** 2 + (bu[c] / pt) ** 2), fv * np.sqrt(av[c] ** 2 + (bv[c] / pt) ** 2)


# ---------------------------------------------------------------------------------------------------------- count
def count_file(fnum, W, nev=None):
    out = []
    for ev, (cl, tr) in enumerate(events(fnum, nev)):
        eta, pt = eta_of(tr), tr["pt"]
        for s in SURF:
            ok, rref = crossing(s, tr)
            tt = np.flatnonzero(ok)
            if not len(tt):
                continue
            Wu, Wv = {}, {}
            for t in TARGETS:
                Wu[t], Wv[t] = window(W, s, pt[tt], np.abs(eta[tt]), t)
            wu_max = np.fmax(Wu[0.98], Wu[0.99])
            cm = np.flatnonzero(cl["surface"] == s)
            o = np.argsort(cl["globalPhi"][cm])
            idx = cm[o]
            ph = cl["globalPhi"][idx]
            ph3, idx3 = np.concatenate([ph - 2 * np.pi, ph, ph + 2 * np.pi]), np.concatenate([idx, idx, idx])
            phiref = FC.phi_at_r(rref[tt], tr["phi"][tt], tr["d0"][tt], tr["rInv"][tt])
            dphi = np.nan_to_num(wu_max, nan=0.0) / np.maximum(rref[tt] - 1.0, 1.0) + 0.02    # slack: module radius spread
            lo, hi = np.searchsorted(ph3, phiref - dphi), np.searchsorted(ph3, phiref + dphi)
            n = hi - lo
            own_k = np.repeat(np.arange(len(tt)), n)
            pos = np.repeat(lo, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
            ci = idx3[pos]
            ti = tt[own_k]
            u, v = residuals(s, cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci], tr, ti)
            rec = {"fnum": np.full(len(tt), fnum), "event": np.full(len(tt), ev), "track": tt, "surface": np.full(len(tt), s),
                   "pt": pt[tt], "abs_eta": np.abs(eta[tt])}
            own = (cl["tpIdx"][ci] >= 0) & (cl["tpIdx"][ci] == tr["tpIdx"][ti])          # TRUTH-ONLY: containment check
            has_own_any = np.zeros(len(tt), bool)
            # the own cluster anywhere on the surface (not only in the search range): from the full surface list
            if (tr["tpIdx"][tt] >= 0).any():
                csurf_tp = cl["tpIdx"][cm]
                has_own_any = np.isin(tr["tpIdx"][tt], csurf_tp[csurf_tp >= 0]) & (tr["tpIdx"][tt] >= 0)
            rec["has_own"] = has_own_any
            for t in TARGETS:
                inside = (np.abs(u) < Wu[t][own_k]) & (np.abs(v) < Wv[t][own_k])
                tag = str(int(round(t * 100)))
                rec["n" + tag] = np.bincount(own_k, weights=inside, minlength=len(tt)).astype(np.int32)
                rec["own_in" + tag] = np.bincount(own_k, weights=inside & own, minlength=len(tt)) > 0
                rec["Wu" + tag], rec["Wv" + tag] = Wu[t], Wv[t]
            out.append(rec)
    return {k: np.concatenate([r[k] for r in out]) for k in out[0]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["pairs", "fit", "count"])
    ap.add_argument("--files", nargs="+", type=int, default=[1, 2, 3, 5])
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.cmd == "pairs":
        P = np.concatenate([own_pairs(f, a.nev) for f in a.files])
        np.savez_compressed(os.path.join(OUT, f"own_pairs{a.tag}.npz"), P=P)
        log("own pairs", len(P))
    elif a.cmd == "fit":
        fit(a)
    else:
        W = json.load(open(os.path.join(OUT, "windows.json")))
        for f in a.files:
            R = count_file(f, W, a.nev)
            np.savez_compressed(os.path.join(OUT, f"counts_f{f:02d}{a.tag}.npz"), **R)
            log("file", f, "crossings", len(R["pt"]))


if __name__ == "__main__":
    main()
