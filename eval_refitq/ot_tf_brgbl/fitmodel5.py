"""Phase 2, B4: the broken-line model with 5 parameters (1/R, phi0, d0, tan lambda, z0) for triplet seeds.

The same construction as fitmodel.py (the seed's error and the projected residuals written as linear functions of the
same noise and kink sources, K = Cov(target, x) Cov(x, x)^-1), with:
- the seed = the exact three-point helix of TrackletCalculatorDisplaced (dispseeds.exact_triplet), its Jacobian with
  respect to the three seed stubs' (u, v) by central differences;
- the helix with d0 (geom.*_d0) for residuals, arc lengths and crossings;
- inner material only beyond |d0| (a displaced particle is produced at least |d0| from the beam line).
"""
from __future__ import annotations

import numpy as np

import geom as G
import fitmodel as FM
from dispseeds import exact_triplet

EPS_P5 = np.array([1e-7, 1e-6, 1e-4, 1e-5, 1e-3])


def scatterers5(mat, p, pt):
    """Crossed scatterers of the helix p = (rinv, phi0, d0, t, z0): (s, theta0^2, sec)."""
    rinv, _, d0, t, z0 = p
    S, th2, sec = mat.scatterers(np.array([rinv, 0.0, t, z0]), pt)
    # positions along the d0 helix: the d0 = 0 scatterer list is a good approximation of the crossing order; drop the
    # material inside |d0| and re-express the arc lengths with d0
    rad = np.abs(S)                      # for small curvature s ~ r
    keep = rad > abs(d0) + 0.5
    s5 = G.s_at_r_d0(rad[keep], rinv, d0)
    return s5, th2[keep], sec


def seed_jacobian3(st, take3):
    """d p_seed / d (u1, v1, u2, v2, u3, v3) [5, 6] for the triplet stubs (radius order: inner, middle, outer)."""
    r = np.tile(st["r"].astype(float), (12, 1))
    z = np.tile(st["z"].astype(float), (12, 1))
    ph = np.tile(st["phi"].astype(float), (12, 1))
    t = st["t"]
    for j in range(6):
        k, c = divmod(j, 2)
        for sgn, row in ((1, 2 * j), (-1, 2 * j + 1)):
            e = sgn * FM.EPS_UV[c]
            if c == 0:
                ph[row, k] += e / r[row, k]
            elif st["surf"][k] <= 6:
                z[row, k] += e
            else:
                dr = -e / t
                r[row, k] += dr
                if FM.SEED_ALPHA and "alpha" in st:      # phase 3, M1: the disc seed stub moves along its strip
                    ph[row, k] += FM.ALPHA_SIGN * st["alpha"][k] * dr / r[row, k]
    out = np.array(exact_triplet(r[:, 0], z[:, 0], ph[:, 0], r[:, 1], z[:, 1], ph[:, 1], r[:, 2], z[:, 2], ph[:, 2],
                                 bool(take3)))                              # [5, 12]: rinv, phi0, d0, t, z0
    d = out[:, 0::2] - out[:, 1::2]
    d[1] = G.wrap(d[1])
    eps = np.repeat(FM.EPS_UV[None, :], 3, 0).ravel()
    return d / (2 * eps[None, :])


def seed_coords3(st):
    out = []
    for k in range(3):
        S, ps = int(st["surf"][k]), bool(st["ps"][k])
        out.append((k, 0, FM.SIG_U_PS if ps else FM.SIG_U_2S))
        if S <= 6:
            sz = FM.SIG_Z_PS if ps else FM.SIG_L_2S
            if ps and st["tilt"][k]:
                sz *= 0.886454 * abs(st["z"][k]) / st["r"][k] + 0.504148
        else:
            sz = (FM.SIG_Z_PS if ps else FM.SIG_L_2S) * abs(st["t"])
        out.append((k, 1, sz))
    return out


def x_of5(pj, p):
    pc = FM.coords_of(pj)
    n = len(pj["surf"])
    u, v, _ = G.residuals_d0(pj["surf"], pj["ps"], pj["x"], pj["y"], pj["z"], pj["r"], pj["phi"], pj["strip"],
                             pj["flip"], np.full(n, p[0]), np.full(n, p[1]), np.full(n, p[3]), np.full(n, p[4]),
                             np.full(n, p[2]))
    return np.array([u[k] if c == 0 else v[k] for k, c, _ in pc]), pc


def H_of5(pj, p, pc):
    n = len(pj["surf"])
    P10 = np.tile(p, (10, 1))
    for i in range(5):
        P10[2 * i, i] += EPS_P5[i]
        P10[2 * i + 1, i] -= EPS_P5[i]
    rep = lambda a: np.tile(a, 10)
    u, v, _ = G.residuals_d0(rep(pj["surf"]), rep(pj["ps"]), rep(pj["x"]), rep(pj["y"]), rep(pj["z"]), rep(pj["r"]),
                             rep(pj["phi"]), rep(pj["strip"]), rep(pj["flip"]), np.repeat(P10[:, 0], n),
                             np.repeat(P10[:, 1], n), np.repeat(P10[:, 3], n), np.repeat(P10[:, 4], n),
                             np.repeat(P10[:, 2], n))
    u, v = u.reshape(10, n), v.reshape(10, n)
    ks = np.array([k for k, _, _ in pc])
    cs = np.array([c for _, c, _ in pc])
    X = np.where(cs[None, :] == 0, u[:, ks], v[:, ks])
    return -((X[0::2] - X[1::2]) / (2 * EPS_P5[:, None])).T


def model_KP5(p, pt, seed_st, proj_st, mat, take3):
    """K [5, m], P [m, m] for a triplet seed p = (rinv, phi0, d0, t, z0) and the projected stubs proj_st."""
    pc = FM.coords_of(proj_st)
    sc = seed_coords3(seed_st)
    m = len(pc)
    S_sc, th2, sec = scatterers5(mat, p, pt)
    nsc = len(S_sc)
    nsrc = 6 + m + 2 * nsc
    sig2 = np.r_[(np.array([c[2] for c in sc]) * FM.SCALE["noise"]) ** 2,
                 (np.array([c[2] for c in pc]) * FM.SCALE["noise"]) ** 2, th2, th2]
    rinv, d0 = p[0], p[2]
    s_seed = G.s_at_r_d0(seed_st["r"], rinv, d0)
    s_proj = G.s_at_r_d0(proj_st["r"], rinv, d0)

    def dev_rows(coords, s_arr, noise_off):
        ks = np.array([k for k, _, _ in coords])
        cs = np.array([c for _, c, _ in coords])
        R = np.zeros((len(coords), nsrc))
        R[np.arange(len(coords)), noise_off + np.arange(len(coords))] = 1.0
        sk = s_arr[ks][:, None]
        lever = np.where(S_sc[None, :] < sk - 1e-6, sk - S_sc[None, :], 0.0)
        R[:, 6 + m: 6 + m + nsc] = np.where(cs[:, None] == 0, lever * sec, 0.0)
        R[:, 6 + m + nsc:] = np.where(cs[:, None] == 1, lever * sec * sec, 0.0)
        return R

    Ds = dev_rows(sc, s_seed, 0)
    Dp = dev_rows(pc, s_proj, 6)
    if FM.DISC_RC:                           # phase 3, M2 (fitmodel.disc_rc_coeffs, on the d0 = 0 residuals)
        for iu, iv, cc in FM.disc_rc_coeffs(proj_st, np.array([p[0], p[1], p[3], p[4]]), pc, 1.0):
            Dp[iu, 6 + iv] += cc
    A = -seed_jacobian3(seed_st, take3) @ Ds
    H = H_of5(proj_st, p, pc)
    B = H @ A + Dp
    Cxx = (B * sig2) @ B.T
    Cdx = (A * sig2) @ B.T
    P = np.linalg.inv(Cxx)
    K = Cdx @ P
    return K, P, pc
