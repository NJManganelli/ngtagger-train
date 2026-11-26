"""Stage 4: the broken-line fit model for a seeded OT track (PLAN.md section 5).

Parameters p = (1/R, phi0, tan lambda, z0), d0 = 0. Coordinates of a stub (geom.residuals): u (r-phi, every stub),
v (z difference at the stub's radius: barrel PS, disc PS). The seed is the exact two-stub helix through its stubs and
the beamline, so the seed's error and the projected residuals are linear in the SAME sources:
    sources xi = (measurement noise of every coordinate of the 2 seed stubs and the projected stubs,
                  two kink angles per scatterer crossed)
    seed stub deviations  dev_seed = N_seed xi        (noise + scattering displacement)
    delta = p_true - p_seed = -J_S dev_seed            (J_S = d p_seed / d (u1, v1, u2, v2))
    x = H delta + dev_proj                             (H = d h / d p at the seed)
K = Cov(delta, x) Cov(x, x)^-1, P = Cov(x, x)^-1: the conditional mean = the broken-line least-squares solution.
Kink displacement at arc length s_k from a kink at s_j < s_k: u: (s_k - s_j) sec(lambda) theta_T;
v (a z difference at fixed radius, barrel and disc alike): (s_k - s_j) sec^2(lambda) theta_L.
"""
from __future__ import annotations

import json
import os

import numpy as np

import geom as G

MATERIAL = ("/Users/nmangane/smartpixels/cmssw/work/arm/CMSSW_17_0_0_pre4/src/L1Trigger/Phase3SmartPixels/data/"
            "refit_v3/v1/material.json")
# OT module material per crossing (x/X0, normal-equivalent; PLAN.md 5)
OT_XX0 = {1: 0.0449, 2: 0.0430, 3: 0.0422, 4: 0.0189, 5: 0.0189, 6: 0.0189}
DISC_XX0_PS, DISC_XX0_2S = 0.045, 0.019
FLAT_ZMAX = {1: 15.2, 2: 24.7, 3: 33.9}
# measurement errors [cm]
SIG_U_PS, SIG_U_2S = 0.0100 / np.sqrt(12), 0.0090 / np.sqrt(12)
SIG_Z_PS, SIG_L_2S = 0.1467 / np.sqrt(12), 5.025 / np.sqrt(12)
# scales per part (calibrated on training files, calib.py; 1.0 = nominal); material scales multiply x/X0
SCALE = {"inner": 1.0, "ot": 1.0, "noise": 1.0}


class Material:
    def __init__(self, rt):
        j = json.load(open(MATERIAL))
        self.c0, self.c1 = j["highland"]["c0"], j["highland"]["c1"]
        cyl = [(j["beam_pipe"]["r"], 1e9, j["beam_pipe"]["xx0"])]
        dsc = []
        for p in j["disc_going_planes"]:
            if p["kind"] == "cyl":
                cyl.append((p["r"], p["half_z"], p["xx0"] * j["cylinder_material_scale"]))
            else:
                dsc.append((p["z"], p["r_ext"][0], p["r_ext"][1], p["xx0"] * j["disc_material_scale"]))
        self.cyl = np.array(cyl)
        self.dsc = np.array(dsc)
        self.rt = rt
        self.bl = np.array(G.BARREL)
        self.bxx0 = np.array([OT_XX0[L] for L in G.BARREL])
        self.bflat = np.array([FLAT_ZMAX.get(L, 1e9) for L in G.BARREL])
        self.bzmax = np.array([G.ZMAX[L] for L in G.BARREL])
        self.brref = np.array([G.BARREL_RREF[L] for L in G.BARREL])
        self.dz = np.array([G.DISC_Z[D] for D in G.DISCS])
        self.dlo = np.array([G.DISC_R[D][0] for D in G.DISCS])
        self.dhi = np.array([G.DISC_R[D][1] for D in G.DISCS])
        self.dps = np.array([G.DISC_PS_RMAX[D] for D in G.DISCS])

    def scatterers(self, p, pt):
        """Crossed scatterers of the helix p = (rinv, phi0, t, z0): (s, theta0^2 per angle, sec lambda)."""
        rinv, _, t, z0 = p
        sec = np.sqrt(1 + t * t)
        pmom = pt * sec
        at = max(abs(t), 1e-6)
        # inner cylinders
        r = self.cyl[:, 0]
        ok = np.abs(rinv * r / 2) < 1
        z = G.z_at_r(r, z0, t, rinv)
        ok &= np.abs(z) <= self.cyl[:, 1]
        S = [G.s_at_r(r[ok], rinv)]
        X = [self.cyl[ok, 2] * sec * SCALE["inner"]]
        # inner discs
        zz = np.sign(t) * self.dsc[:, 0]
        rr = G.r_at_z(zz, z0, t, rinv)
        ok = np.isfinite(rr) & (rr >= self.dsc[:, 1]) & (rr <= self.dsc[:, 2])
        S.append(G.s_at_r(rr[ok], rinv)); X.append(self.dsc[ok, 3] * sec / at * SCALE["inner"])
        # OT barrel
        r = self.brref.copy()
        for _ in range(2):
            z = G.z_at_r(r, z0, t, rinv)
            r = np.array([self.rt.r(int(L), abs(float(v))) for L, v in zip(self.bl, z)])
        z = G.z_at_r(r, z0, t, rinv)
        ok = (np.abs(rinv * r / 2) < 1) & (np.abs(z) <= self.bzmax)
        tilted = np.abs(z) > self.bflat
        S.append(G.s_at_r(r[ok], rinv)); X.append(self.bxx0[ok] * np.where(tilted[ok], 1.0, sec) * SCALE["ot"])
        # OT discs
        zz = np.sign(t) * self.dz
        rr = G.r_at_z(zz, z0, t, rinv)
        ok = np.isfinite(rr) & (rr >= self.dlo) & (rr <= self.dhi)
        xx0 = np.where(rr < self.dps, DISC_XX0_PS, DISC_XX0_2S)
        S.append(G.s_at_r(rr[ok], rinv)); X.append(xx0[ok] * sec / at * SCALE["ot"])
        S, X = np.concatenate(S), np.concatenate(X)
        o = np.argsort(S)
        S, X = S[o], X[o]
        cum = np.cumsum(X)
        tot = (self.c0 / pmom) ** 2 * cum * (1 + self.c1 * np.log(np.maximum(cum, 1e-12))) ** 2
        th2 = np.diff(np.r_[0.0, tot])
        return S, np.maximum(th2, 0.0), sec


def exact_seed(r1, z1, phi1, r2, z2, phi2):
    """TrackletCalculatorBase::exacttracklet with a global phi0 (array-capable): (rinv, phi0, t, z0)."""
    dphi = G.wrap(phi1 - phi2)
    dist = np.sqrt(r2 * r2 + r1 * r1 - 2 * r1 * r2 * np.cos(dphi))
    rinv = 2 * np.sin(dphi) / dist
    rinv = np.where(r1 > r2, -rinv, rinv)
    phi0 = G.wrap(phi1 + np.arcsin(0.5 * r1 * rinv))
    rp1 = 2 * np.arcsin(0.5 * r1 * rinv) / rinv
    rp2 = 2 * np.arcsin(0.5 * r2 * rinv) / rinv
    t = (z1 - z2) / (rp1 - rp2)
    z0 = z1 - t * rp1
    return np.array([rinv, phi0, t, z0])


EPS_UV = np.array([1e-4, 1e-3])
# Phase 3, M1 (PLAN.md phase-3 addendum): a disc seed stub's coarse coordinate moves along its strip, which is not
# radial: a shift dr comes with r dphi = alpha_sign x alpha x dr (the strip angle alpha, geom.strip_alpha; the 2S
# disc residual's form). OTF_FIT_SEEDALPHA=1 switches it on in the seed Jacobian; model sets use the rms angle.
SEED_ALPHA = os.environ.get("OTF_FIT_SEEDALPHA", "") == "1"
ALPHA_SIGN = -1.0
ALPHA_RMS_CM = 4.6 / np.sqrt(3)            # rms strip offset from the module centre, 1016 strips x 90 um / 2
# Phase 3, P2.6: OTF_FIT_PRIOR=emp replaces the modelled seed error (shared noise and scattering with the residuals)
# by an independent empirical prior (seedprior.py: the covariance of truth - seed per seed type, |eta| 0.2, pT class)
# Phase 3, M2: a projected PS disc stub's r is measured (sigma_r = 1.467 mm / sqrt 12), and its r error enters the
# u residual too (u = r (phi - phi_helix(r)) at the measured r), correlated with v; the model treated u's noise as
# independent. OTF_FIT_DISCRC=1 adds du/dr / dv/dr times the v noise to the u coordinate of each such stub.
DISC_RC = os.environ.get("OTF_FIT_DISCRC", "") == "1"


def disc_rc_coeffs(pj, p, pc, alpha_sign):
    """[(u index, v index, coefficient)] for the projected PS disc stubs: du/dr / dv/dr at the measured phi and z."""
    out = []
    idx = {(k, c): i for i, (k, c, _) in enumerate(pc)}
    for k in range(len(pj["surf"])):
        if pj["surf"][k] < 7 or not pj["ps"][k] or (k, 1) not in idx:
            continue
        eps = 0.01
        rr = np.array([pj["r"][k] + eps, pj["r"][k] - eps])
        sc = rr / pj["r"][k]
        u, v, _ = G.residuals(np.full(2, pj["surf"][k]), np.full(2, True), pj["x"][k] * sc, pj["y"][k] * sc,
                              np.full(2, pj["z"][k]), rr, np.full(2, pj["phi"][k]), np.full(2, pj["strip"][k]),
                              np.full(2, pj["flip"][k]), np.full(2, p[0]), np.full(2, p[1]), np.full(2, p[2]),
                              np.full(2, p[3]), alpha_sign=alpha_sign)
        dv = v[0] - v[1]
        if abs(dv) < 1e-9:
            continue
        out.append((idx[(k, 0)], idx[(k, 1)], (u[0] - u[1]) / dv))
    return out


PRIOR = os.environ.get("OTF_FIT_PRIOR", "model")
PRIOR_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "seedprior.npz")
_PRIOR_COV = None


def prior_cov(seed, p):
    """The empirical prior's 4 x 4 covariance for seed type `seed` at seed parameters p (actual frame)."""
    global _PRIOR_COV
    if _PRIOR_COV is None:
        _PRIOR_COV = np.load(PRIOR_FILE)["cov"]
    eb = min(int(abs(np.arcsinh(p[2])) / 0.2), _PRIOR_COV.shape[1] - 1)
    pt = G.C_B / max(abs(p[0]), 1e-9)
    pb = int(np.clip(np.searchsorted(np.array([0.0, 3.0, 5.0, 10.0, 1e9]), pt, side="right") - 1, 0, 3))
    c = _PRIOR_COV[int(seed), eb, pb].copy()
    if p[2] < 0:                              # the table frame is eta > 0: tan lambda and z0 flip
        sgn = np.array([1.0, 1.0, -1.0, -1.0])
        c = c * np.outer(sgn, sgn)
    return c
EPS_P = np.array([1e-7, 1e-6, 1e-5, 1e-3])


def seed_jacobian(st):
    """d p_seed / d (u1, v1, u2, v2), central differences, all 8 perturbations at once."""
    r = np.tile(st["r"].astype(float), (8, 1))
    z = np.tile(st["z"].astype(float), (8, 1))
    ph = np.tile(st["phi"].astype(float), (8, 1))
    t = st["t"]
    for j in range(4):
        k, c = divmod(j, 2)
        for sgn, row in ((1, 2 * j), (-1, 2 * j + 1)):
            e = sgn * EPS_UV[c]
            if c == 0:
                ph[row, k] += e / r[row, k]
            elif st["surf"][k] <= 6:
                z[row, k] += e
            else:
                dr = -e / t
                r[row, k] += dr
                if SEED_ALPHA and "alpha" in st:
                    ph[row, k] += ALPHA_SIGN * st["alpha"][k] * dr / r[row, k]
    out = exact_seed(r[:, 0], z[:, 0], ph[:, 0], r[:, 1], z[:, 1], ph[:, 1])   # [4, 8]
    d = out[:, 0::2] - out[:, 1::2]
    d[1] = G.wrap(d[1])
    return d / (2 * np.repeat(EPS_UV[None, :], 2, 0).ravel()[None, :])


def coords_of(st):
    """Coordinates of fitted stubs: (stub index, 0 = u / 1 = v, noise sigma)."""
    out = []
    for k in range(len(st["surf"])):
        S, ps = int(st["surf"][k]), bool(st["ps"][k])
        out.append((k, 0, SIG_U_PS if ps else SIG_U_2S))
        if ps:
            if S <= 6:
                sz = SIG_Z_PS * ((0.886454 * abs(st["z"][k]) / st["r"][k] + 0.504148) if st["tilt"][k] else 1.0)
            else:
                sz = SIG_Z_PS * abs(st["t"])
            out.append((k, 1, sz))
    return out


def seed_coords(st):
    """The 4 seed coordinates (u1, v1, u2, v2) and their noise sigma (2S v: strip length; disc v from r)."""
    out = []
    for k in range(2):
        S, ps = int(st["surf"][k]), bool(st["ps"][k])
        out.append((k, 0, SIG_U_PS if ps else SIG_U_2S))
        if S <= 6:
            sz = SIG_Z_PS if ps else SIG_L_2S
            if ps and st["tilt"][k]:
                sz *= 0.886454 * abs(st["z"][k]) / st["r"][k] + 0.504148
        else:
            sz = (SIG_Z_PS if ps else SIG_L_2S) * abs(st["t"])
        out.append((k, 1, sz))
    return out


def x_of(pj, p, alpha_sign):
    """Stacked residuals (u, then v where measured, per stub) of the fitted stubs against helix p."""
    pc = coords_of(pj)
    u, v, _ = G.residuals(pj["surf"], pj["ps"], pj["x"], pj["y"], pj["z"], pj["r"], pj["phi"], pj["strip"],
                          pj["flip"], np.full(len(pj["surf"]), p[0]), np.full(len(pj["surf"]), p[1]),
                          np.full(len(pj["surf"]), p[2]), np.full(len(pj["surf"]), p[3]), alpha_sign=alpha_sign)
    return np.array([u[k] if c == 0 else v[k] for k, c, _ in pc]), pc


def H_of(pj, p, pc, alpha_sign):
    """d h / d p (= -d x / d p_seed) [m, 4], all 8 perturbations in one residual call."""
    n = len(pj["surf"])
    P8 = np.tile(p, (8, 1))
    for i in range(4):
        P8[2 * i, i] += EPS_P[i]
        P8[2 * i + 1, i] -= EPS_P[i]
    rep = lambda a: np.tile(a, 8)
    u, v, _ = G.residuals(rep(pj["surf"]), rep(pj["ps"]), rep(pj["x"]), rep(pj["y"]), rep(pj["z"]), rep(pj["r"]),
                          rep(pj["phi"]), rep(pj["strip"]), rep(pj["flip"]), np.repeat(P8[:, 0], n),
                          np.repeat(P8[:, 1], n), np.repeat(P8[:, 2], n), np.repeat(P8[:, 3], n),
                          alpha_sign=alpha_sign)
    u, v = u.reshape(8, n), v.reshape(8, n)
    ks = np.array([k for k, _, _ in pc])
    cs = np.array([c for _, c, _ in pc])
    X = np.where(cs[None, :] == 0, u[:, ks], v[:, ks])          # [8, m]
    return -((X[0::2] - X[1::2]) / (2 * EPS_P[:, None])).T


def model_KP(p, pt, seed_st, proj_st, mat, alpha_sign, want_v=False):
    """Per-track K [4, m], P [m, m] for the projected stubs proj_st (all in the fit), given seed p."""
    pc = coords_of(proj_st)
    sc = seed_coords(seed_st)
    m = len(pc)
    S_sc, th2, sec = mat.scatterers(p, pt)
    nsc = len(S_sc)
    nsrc = 4 + m + 2 * nsc
    sig2 = np.r_[np.array([c[2] for c in sc]) ** 2, (np.array([c[2] for c in pc]) * SCALE["noise"]) ** 2, th2, th2]
    sig2[:4] *= SCALE["noise"] ** 2
    rinv = p[0]
    s_seed = G.s_at_r(seed_st["r"], rinv)
    s_proj = G.s_at_r(proj_st["r"], rinv)

    def dev_rows(coords, s_arr, noise_off):
        ks = np.array([k for k, _, _ in coords])
        cs = np.array([c for _, c, _ in coords])
        R = np.zeros((len(coords), nsrc))
        R[np.arange(len(coords)), noise_off + np.arange(len(coords))] = 1.0
        sk = s_arr[ks][:, None]
        lever = np.where(S_sc[None, :] < sk - 1e-6, sk - S_sc[None, :], 0.0)
        R[:, 4 + m: 4 + m + nsc] = np.where(cs[:, None] == 0, lever * sec, 0.0)
        R[:, 4 + m + nsc:] = np.where(cs[:, None] == 1, lever * sec * sec, 0.0)
        return R

    Ds = dev_rows(sc, s_seed, 0)
    Dp = dev_rows(pc, s_proj, 4)
    if DISC_RC:
        for iu, iv, cc in disc_rc_coeffs(proj_st, p, pc, alpha_sign):
            Dp[iu, 4 + iv] += cc
    H = H_of(proj_st, p, pc, alpha_sign)
    if PRIOR == "emp" and "seed" in seed_st:
        Ce = prior_cov(seed_st["seed"], p)
        Cxx = H @ Ce @ H.T + (Dp * sig2) @ Dp.T
        Cdx = Ce @ H.T
        P = np.linalg.inv(Cxx)
        K = Cdx @ P
        if want_v:
            return K, P, pc, Ce - K @ Cdx.T
        return K, P, pc
    A = -seed_jacobian(seed_st) @ Ds
    B = H @ A + Dp
    Cxx = (B * sig2) @ B.T
    Cdx = (A * sig2) @ B.T
    P = np.linalg.inv(Cxx)
    K = Cdx @ P
    if want_v:
        V = (A * sig2) @ A.T - K @ Cdx.T
        return K, P, pc, V
    return K, P, pc
