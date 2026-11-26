"""PREPARED, NOT RUN without the coordinator's word (option (ii) of the 4-parameter question): an approximate
4-parameter line. Each nano L1TTrack's own stubs are refitted with d0 fixed to 0 (weighted least squares, the exact
helix through the beamline: phi(r) = phi0 - asin(r rho / 2); z(r) = z0 + tanL s(r)), starting from the 5-parameter
values with d0 set to 0. Labelled approximate: not the hybrid's 4-parameter Kalman filter (no multiple-scattering
process noise, per-surface stub errors from the 5-parameter residual cores of the training files).

  python -B fit4.py   -> out/features4_OT.npz (same layout as features_OT.npz; d0 = 0 for every track)

The 84 inputs are rebuilt from the refit (residuals, chi2 terms, bend residuals with the refit 1/R); the start
output's late |d0| input does not exist for these tracks (0). Targets: as features.py, against the refit; the d0
correction's target is the true d0 itself. Loss weights: the 5-parameter KF's sqrt(cov) (a scale only).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import features as FE  # noqa: E402
import tqcommon as C  # noqa: E402


def refit4(S, rinv, phi0, tanl, z0, su, sv, iters=3):
    pres = S[..., 0] > 0
    r, ph, zz = S[..., 1].astype(np.float64), S[..., 2].astype(np.float64), S[..., 3].astype(np.float64)
    rho, p0, t, z = rinv.copy(), phi0.copy(), tanl.copy(), z0.copy()
    wphi = np.where(pres, (r / su[None, :]) ** 2, 0.0)            # 1 / sigma_phi^2, sigma_phi = sigma_u / r
    wz = np.where(pres, 1.0 / sv[None, :] ** 2, 0.0)
    for _ in range(iters):
        x = np.clip(r * rho[:, None] / 2, -0.999, 0.999)
        res = C.wrap(ph - (p0[:, None] - np.arcsin(x)))
        J0 = np.ones_like(r)
        J1 = -(r / 2) / np.sqrt(1 - x * x)
        a00, a01, a11 = (wphi * J0 * J0).sum(1), (wphi * J0 * J1).sum(1), (wphi * J1 * J1).sum(1)
        b0, b1 = (wphi * J0 * res).sum(1), (wphi * J1 * res).sum(1)
        det = a00 * a11 - a01 ** 2
        ok = np.abs(det) > 0
        dp0 = np.where(ok, (a11 * b0 - a01 * b1) / np.where(ok, det, 1), 0.0)
        drho = np.where(ok, (a00 * b1 - a01 * b0) / np.where(ok, det, 1), 0.0)
        p0, rho = p0 + dp0, rho + drho
    x = np.clip(r * rho[:, None] / 2, -0.999, 0.999)
    s = np.where(np.abs(rho[:, None]) > 1e-9, 2 * np.arcsin(x) / np.where(np.abs(rho[:, None]) > 1e-9, rho[:, None], 1), r)
    c00, c01, c11 = wz.sum(1), (wz * s).sum(1), (wz * s * s).sum(1)
    e0, e1 = (wz * zz).sum(1), (wz * s * zz).sum(1)
    det = c00 * c11 - c01 ** 2
    ok = np.abs(det) > 0
    z = np.where(ok, (c11 * e0 - c01 * e1) / np.where(ok, det, 1), z)
    t = np.where(ok, (c00 * e1 - c01 * e0) / np.where(ok, det, 1), t)
    U = np.where(pres, r * C.wrap(ph - (p0[:, None] - np.arcsin(x))), 0.0)
    V = np.where(pres, zz - (z[:, None] + t[:, None] * s), 0.0)
    n = pres.sum(1)
    chi2rphi = (np.where(pres, (U / su[None, :]) ** 2, 0)).sum(1) / np.maximum(n - 2, 1)
    chi2rz = (np.where(pres, (V / sv[None, :]) ** 2, 0)).sum(1) / np.maximum(n - 2, 1)
    return rho, p0, t, z, U, V, chi2rphi, chi2rz


def main():
    raise SystemExit("fit4.py is prepared only: run it after the coordinator chooses option (ii)")


if __name__ == "__main__":
    main()
