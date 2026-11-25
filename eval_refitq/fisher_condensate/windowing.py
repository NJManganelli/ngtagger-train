"""Clusters in a window around the OT-only extrapolation of every OT track (vectorised per event and surface).

Window: |u| < K_U * w_u(surface, pT) and |v| < K_V * w_v(surface, pT), with u = r dphi (position azimuth residual times
the cluster radius), v = dz on the barrel and dr on the discs, and w = the 68 % half-width of truth-matched residuals
measured on TTbar files 1-2 (out/windows.json; truth used only to size the windows).
"""
from __future__ import annotations

import json
import os

import numpy as np

import common as C

DISC_Z = {11: 25.65, 12: 32.65, 13: 41.57, 14: 52.97}
DISC_R = (3.0, 16.0)
BARREL_R = {1: 2.85, 2: 5.95, 3: 10.33, 4: 14.50}
BARREL_ZMAX = 20.5

_W = None


def widths():
    global _W
    if _W is None:
        with open(os.path.join(C.OUT, "windows.json")) as f:
            W = json.load(f)
        edges = np.array(W["pt_edges"], float)
        wu, wv = {}, {}
        for s in C.SURFACES:
            rows = W["surfaces"][C.SURF_NAME[s]]
            wu[s] = np.array([r["abs_u_q"][0] for r in rows])
            wv[s] = np.array([r["abs_v_q"][0] for r in rows])
        _W = (edges, wu, wv)
    return _W


def track_widths(s, pt):
    edges, wu, wv = widths()
    b = np.clip(np.searchsorted(edges, pt, side="right") - 1, 0, len(wu[s]) - 1)
    return wu[s][b], wv[s][b]


def ragged_ranges(lo, hi):
    n = np.maximum(hi - lo, 0)
    owner = np.repeat(np.arange(len(lo)), n)
    start = np.repeat(lo, n)
    offs = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    return owner, start + offs


def candidates(tr: dict, cl: dict, surfaces, k_u=4.0, k_v=4.0, width_fn=None):
    """All (track, cluster) pairs inside the window on the given surfaces.

    tr: arrays pt, phi, z0, d0, rInv, tanL (n_tracks); cl: arrays globalR, globalPhi, globalZ, surface (n_clusters).
    Returns dict of arrays: ti (track), ci (cluster), u, v, wu, wv (window widths of the pair's track), surf.
    Also returns per (track, surface) whether the track's extrapolation crosses the surface ('crosses', n_tracks x 8).
    """
    nt = len(tr["pt"])
    out = {k: [] for k in ("ti", "ci", "u", "v", "wu", "wv", "surf")}
    crosses = np.zeros((nt, len(C.SURFACES)), bool)
    for si, s in enumerate(C.SURFACES):
        if s not in surfaces:
            continue
        cm = np.where(cl["surface"] == s)[0]
        if len(cm) == 0 or nt == 0:
            continue
        # widths per track: the truth-sized table (default), or width_fn(surface) -> (w_u, w_v) arrays per track
        wu, wv = track_widths(s, tr["pt"]) if width_fn is None else width_fn(s)
        if s < 10:
            rref = np.full(nt, BARREL_R[s])
            zref = C.z_at_r(rref, tr["z0"], tr["tanL"], tr["rInv"])
            ok = np.abs(zref) < BARREL_ZMAX + k_v * wv
        else:
            zs = np.sign(tr["tanL"]) * DISC_Z[s]
            rref = C.r_at_z(zs, tr["z0"], tr["tanL"], tr["rInv"])
            ok = np.isfinite(rref) & (rref > DISC_R[0] - 1) & (rref < DISC_R[1] + 1)
            rref = np.where(ok, rref, 5.0)
        crosses[:, si] = ok
        phiref = C.phi_at_r(rref, tr["phi"], tr["d0"], tr["rInv"])
        # azimuth half-window: u window over the radius, plus slack for the module radius / disc z spread
        dphi = (k_u * wu) / np.maximum(rref, 1.0) + 0.02
        o = np.argsort(cl["globalPhi"][cm])
        idx = cm[o]
        ph = cl["globalPhi"][idx]
        ph3 = np.concatenate([ph - 2 * np.pi, ph, ph + 2 * np.pi])
        idx3 = np.concatenate([idx, idx, idx])
        tt = np.where(ok)[0]
        lo = np.searchsorted(ph3, phiref[tt] - dphi[tt])
        hi = np.searchsorted(ph3, phiref[tt] + dphi[tt])
        own, pos = ragged_ranges(lo, hi)
        ti = tt[own]
        ci = idx3[pos]
        r, z, phc = cl["globalR"][ci], cl["globalZ"][ci], cl["globalPhi"][ci]
        pt_phi, d0, rinv, z0, tanl = tr["phi"][ti], tr["d0"][ti], tr["rInv"][ti], tr["z0"][ti], tr["tanL"][ti]
        u = r * C.wrap(phc - C.phi_at_r(r, pt_phi, d0, rinv))
        if s < 10:
            v = z - C.z_at_r(r, z0, tanl, rinv)
        else:
            v = r - C.r_at_z(z, z0, tanl, rinv)
        keep = (np.abs(u) < k_u * wu[ti]) & (np.abs(v) < k_v * wv[ti])
        for k, a in (("ti", ti), ("ci", ci), ("u", u), ("v", v), ("wu", wu[ti]), ("wv", wv[ti]),
                     ("surf", np.full(len(ti), s))):
            out[k].append(a[keep])
    res = {k: (np.concatenate(v) if v else np.zeros(0)) for k, v in out.items()}
    res["ti"] = res["ti"].astype(np.int64)
    res["ci"] = res["ci"].astype(np.int64)
    res["surf"] = res["surf"].astype(np.int64)
    return res, crosses
