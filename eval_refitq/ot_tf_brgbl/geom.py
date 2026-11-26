"""OT surfaces, crossings, helix and residual definitions (PLAN.md section 3).

Surface codes as the copied hybrid chain: 1-6 barrel L1-L6, 7-11 discs D1-D5 (nano layer 11-15).
Helix with d0 = 0 (the seed's): phi(r) = phi0 - asin(r rinv / 2); s(r) = 2 asin(r rinv / 2) / rinv;
z(r) = z0 + t s(r); r(z): s = (z - z0) / t, r = 2 sin(rinv s / 2) / rinv.
All extents below are read from the stub positions (no truth).
"""
from __future__ import annotations

import numpy as np

NSURF = 11
NAME = {1: "L1", 2: "L2", 3: "L3", 4: "L4", 5: "L5", 6: "L6", 7: "D1", 8: "D2", 9: "D3", 10: "D4", 11: "D5"}
BARREL = (1, 2, 3, 4, 5, 6)
DISCS = (7, 8, 9, 10, 11)
# barrel |z| extent of the stubs; disc mean |z| and stub radius range; disc PS / 2S boundary radius
ZMAX = {1: 119.9, 2: 119.9, 3: 119.9, 4: 115.2, 5: 115.2, 6: 115.2}
DISC_Z = {7: 131.2, 8: 155.0, 9: 185.5, 10: 221.7, 11: 265.1}
DISC_R = {7: (23.7, 104.95), 8: (23.7, 104.95), 9: (33.2, 104.95), 10: (33.2, 104.95), 11: (33.2, 104.95)}
DISC_PS_RMAX = {7: 66.0, 8: 66.0, 9: 63.3, 10: 63.3, 11: 63.3}
BARREL_RREF = {1: 24.8, 2: 37.2, 3: 52.4, 4: 68.7, 5: 86.0, 6: 108.3}
C_B = 0.01 * 0.299792458 * 3.8112      # rinv [1/cm] = C_B / pT [GeV]


def surface_of_layer(nano_layer):
    nano_layer = np.asarray(nano_layer, np.int64)
    return np.where(nano_layer <= 6, nano_layer, nano_layer - 4)


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def s_at_r(r, rinv):
    x = np.clip(rinv * r / 2, -1, 1)
    small = np.abs(rinv) < 1e-9
    return np.where(small, r, 2 * np.arcsin(x) / np.where(small, 1, rinv))


def phi_at_r(r, phi0, rinv):
    return phi0 - np.arcsin(np.clip(r * rinv / 2, -1, 1))


def z_at_r(r, z0, t, rinv):
    return z0 + t * s_at_r(r, rinv)


def r_at_z(z, z0, t, rinv):
    """Helix radius at global z (NaN if the helix goes the other way or curls)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        s = (z - z0) / np.where(np.abs(t) < 1e-6, np.nan, t)
    s = np.where(s > 0, s, np.nan)
    small = np.abs(rinv) < 1e-9
    a = np.clip(rinv * s / 2, -np.pi / 2, np.pi / 2)
    r = np.where(small, s, 2 * np.sin(a) / np.where(small, 1, rinv))
    return np.where(np.abs(rinv * s) < np.pi, np.abs(r), np.nan)


class RTable:
    """Median stub radius per barrel layer in |z| bins of 2 cm (tilted rings), from stub positions."""

    def __init__(self, layer, r, z, nb=62):
        self.edges = np.arange(0, 2 * nb + 0.1, 2.0)
        self.tab = np.zeros((7, nb))
        for L in BARREL:
            m = layer == L
            idx = np.clip(np.digitize(np.abs(z[m]), self.edges) - 1, 0, nb - 1)
            for b in range(nb):
                sel = idx == b
                self.tab[L, b] = np.median(r[m][sel]) if sel.sum() > 5 else np.nan
            v = self.tab[L]
            good = np.isfinite(v)
            self.tab[L] = np.interp(np.arange(nb), np.flatnonzero(good), v[good])

    def r(self, L, absz):
        idx = np.clip((np.asarray(absz) / 2.0).astype(np.int64), 0, self.tab.shape[1] - 1)
        return self.tab[L, idx]


def crossings(rt, rinv, phi0, t, z0):
    """Per seed and surface (columns 1..11): crossed flag and the crossing point (r, z, phi)."""
    n = len(rinv)
    cr = np.zeros((n, NSURF + 1), bool)
    R = np.full((n, NSURF + 1), np.nan)
    Z = np.full((n, NSURF + 1), np.nan)
    for L in BARREL:
        r = np.full(n, BARREL_RREF[L])
        for _ in range(2):
            ok = np.abs(rinv * r / 2) < 1
            z = z_at_r(r, z0, t, rinv)
            r = rt.r(L, np.abs(z))
        z = z_at_r(r, z0, t, rinv)
        cr[:, L] = ok & (np.abs(z) <= ZMAX[L]) & (np.abs(rinv * r / 2) < 1)
        R[:, L], Z[:, L] = r, z
    side = np.sign(t)
    for D in DISCS:
        z = side * DISC_Z[D]
        r = r_at_z(z, z0, t, rinv)
        lo, hi = DISC_R[D]
        cr[:, D] = np.isfinite(r) & (r >= lo) & (r <= hi)
        R[:, D], Z[:, D] = r, z
    P = phi_at_r(np.nan_to_num(R, nan=1.0), phi0[:, None], rinv[:, None])
    return cr, R, Z, P


def strip_alpha(strip, flipped, x, y, z):
    """The 2S disc strip angle relative to radial, as the hybrid KF's L1TStub::alpha times r:
    +-((int)strip - 509.5) * 0.009 * flip / r, sign by z and the flip flag."""
    r = np.hypot(x, y)
    flip = np.where(flipped, -1.0, 1.0)
    a = (np.floor(strip) - 509.5) * 0.009 * flip / r
    return np.where(z > 0, a, -a)


def residuals(surf, ps, x, y, z, r, phi, strip, flipped, rinv, phi0, t, z0, alpha_sign=1.0):
    """Residuals (u, v, w) of stubs against seed helices (arrays aligned per candidate):
    u: r-phi [cm]; v: z difference at the stub radius (barrel; disc PS), NaN where not measured (2S);
    w: the coarse coordinate for ranking: z difference (barrel 2S) or radial difference r_s - r_T (discs)."""
    disc = surf >= 7
    with np.errstate(invalid="ignore"):
        zh = z_at_r(r, z0, t, rinv)
        rT = r_at_z(z, z0, t, rinv)
        ph_s = phi_at_r(r, phi0, rinv)
        u = r * wrap(phi - ph_s)
        d2s = disc & ~ps
        if d2s.any():
            ph_T = phi_at_r(np.nan_to_num(rT, nan=1.0), phi0, rinv)
            a = strip_alpha(strip, flipped, x, y, z)
            u2 = r * wrap(phi - ph_T) + alpha_sign * a * (np.nan_to_num(rT, nan=r) - r)
            u = np.where(d2s, u2, u)
        v = np.where(ps, z - zh, np.nan)
        w = np.where(disc, r - rT, z - zh)
    return u, v, w


# ---- displaced helix (d0 free), for the triplet seeds (phase 2 B) -------------------------------------------------
def phi_at_r_d0(r, phi0, rinv, d0):
    """Azimuth of the helix at radius r with impact parameter d0 (TMTT / CMSSW sign: phi(r) = phi0 - asin(...))."""
    arg = (d0 + rinv * (r * r + d0 * d0) / 2) / (r * (1 + rinv * d0))
    return phi0 - np.arcsin(np.clip(arg, -1, 1))


def s_at_r_d0(r, rinv, d0):
    """Transverse arc length from the point of closest approach to radius r (chord from the PCA, then the arc)."""
    L = np.sqrt(np.maximum((r * r - d0 * d0) / np.maximum(1 + rinv * d0, 1e-6), 0.0))
    x = np.clip(rinv * L / 2, -1, 1)
    small = np.abs(rinv) < 1e-9
    return np.where(small, L, 2 * np.arcsin(x) / np.where(small, 1, rinv))


def z_at_r_d0(r, z0, t, rinv, d0):
    return z0 + t * s_at_r_d0(r, rinv, d0)


def r_at_z_d0(z, z0, t, rinv, d0, iters=3):
    """Helix radius at global z, d0 free (iterated from the d0 = 0 solution)."""
    r = r_at_z(z, z0, t, rinv)
    for _ in range(iters):
        zz = z_at_r_d0(np.nan_to_num(r, nan=50.0), z0, t, rinv, d0)
        with np.errstate(invalid="ignore", divide="ignore"):
            dzdr = t * np.where(np.abs(r) > 1, r / np.sqrt(np.maximum(r * r - d0 * d0, 1e-6)), 1.0)
            r = r + (z - zz) / np.where(np.abs(dzdr) < 1e-6, np.nan, dzdr)
    return r


def residuals_d0(surf, ps, x, y, z, r, phi, strip, flipped, rinv, phi0, t, z0, d0, alpha_sign=-1.0):
    """residuals() for a helix with d0 (same coordinate definitions)."""
    disc = surf >= 7
    with np.errstate(invalid="ignore"):
        zh = z_at_r_d0(r, z0, t, rinv, d0)
        rT = r_at_z_d0(z, z0, t, rinv, d0)
        ph_s = phi_at_r_d0(r, phi0, rinv, d0)
        u = r * wrap(phi - ph_s)
        d2s = disc & ~ps
        if np.any(d2s):
            ph_T = phi_at_r_d0(np.nan_to_num(rT, nan=1.0), phi0, rinv, d0)
            a = strip_alpha(strip, flipped, x, y, z)
            u2 = r * wrap(phi - ph_T) + alpha_sign * a * (np.nan_to_num(rT, nan=r) - r)
            u = np.where(d2s, u2, u)
        v = np.where(ps, z - zh, np.nan)
        w = np.where(disc, r - rT, z - zh)
    return u, v, w


def crossings_d0(rt, rinv, phi0, t, z0, d0):
    """crossings() for helices with d0."""
    n = len(rinv)
    cr = np.zeros((n, NSURF + 1), bool)
    R = np.full((n, NSURF + 1), np.nan)
    Z = np.full((n, NSURF + 1), np.nan)
    for L in BARREL:
        r = np.full(n, BARREL_RREF[L])
        for _ in range(2):
            z = z_at_r_d0(r, z0, t, rinv, d0)
            r = rt.r(L, np.abs(z))
        z = z_at_r_d0(r, z0, t, rinv, d0)
        arg = (d0 + rinv * (r * r + d0 * d0) / 2) / (r * (1 + rinv * d0))
        cr[:, L] = (np.abs(arg) < 1) & (np.abs(z) <= ZMAX[L]) & (r > np.abs(d0))
        R[:, L], Z[:, L] = r, z
    side = np.sign(t)
    for D in DISCS:
        z = side * DISC_Z[D]
        r = r_at_z_d0(z, z0, t, rinv, d0)
        lo, hi = DISC_R[D]
        cr[:, D] = np.isfinite(r) & (r >= lo) & (r <= hi)
        R[:, D], Z[:, D] = r, z
    P = phi_at_r_d0(np.nan_to_num(R, nan=1.0), phi0[:, None], rinv[:, None], d0[:, None])
    return cr, R, Z, P
