"""Diagnostic (no truth): which r-phi residual definition carries the fit's own d0?

  python -B diag_u.py -> out/diag_u.json

Per surface, on training tracks: the slope and correlation of u against d0_fit, for
  exact   u = r (phi_s - phi0 + asin(r rinv / 2) + d0 / r)        (features.py's definition)
  linear  u = r (phi_s - phi0 + r rinv / 2 + d0 / r)              (the hybrid KF's model, TMTT KFParamsComb)
and the R^2 of a linear least-squares prediction of d0_fit from the 11 u values (absent = 0) + present bits.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402
import features as FE  # noqa: E402


def main():
    D, nm = FE.load_raw()
    S = D["S"]
    pres = S[..., 0] > 0
    tr = D["role"] == 0
    rinv, phi0, d0 = (FE.col(D, nm, "T", c) for c in ("rInv", "phi", "d0"))
    r, ph = S[..., 1].astype(np.float64), S[..., 2].astype(np.float64)
    rr = np.where(pres, r, 1.0)
    x = np.clip(r * rinv[:, None] / 2, -1, 1)
    # exact circle geometry with d0: centre C = (d0 + 1/rho)(sin phi0, -cos phi0), phi(r) = phi_C + sign(rho) alpha,
    # cos alpha = (r^2 + D^2 - R^2) / (2 r D), D = |d0 + 1/rho|, R = 1/|rho|
    with np.errstate(divide="ignore", invalid="ignore"):
        rho = np.where(np.abs(rinv) < 1e-9, 1e-9, rinv)
        cx, cy = (d0 + 1 / rho) * np.sin(phi0), -(d0 + 1 / rho) * np.cos(phi0)
        Dc, Rc, phc = np.hypot(cx, cy), 1 / np.abs(rho), np.arctan2(cy, cx)
        ca = np.clip((r ** 2 + Dc[:, None] ** 2 - Rc[:, None] ** 2) / (2 * rr * Dc[:, None]), -1, 1)
        phig = phc[:, None] + np.sign(rho)[:, None] * np.arccos(ca)
    var = {"geometric": np.where(pres, r * C.wrap(ph - phig), 0.0),
           "exact": np.where(pres, r * C.wrap(ph - (phi0[:, None] - np.arcsin(x) - d0[:, None] / rr)), 0.0),
           "linear": np.where(pres, r * C.wrap(ph - (phi0[:, None] - x - d0[:, None] / rr)), 0.0)}
    out = {}
    y = np.clip(d0 * 1e4, -5000, 5000)
    for vn, U in var.items():
        e = {"per_surface": {}}
        for j, sn in enumerate(C.SURF):
            m = tr & pres[:, j] & (np.abs(U[:, j]) < 2)
            if m.sum() < 100:
                continue
            A = np.column_stack([d0[m], np.ones(m.sum())])
            sl = np.linalg.lstsq(A, U[m, j], rcond=None)[0][0]
            e["per_surface"][sn] = {"slope_u_on_d0": float(sl), "corr": float(np.corrcoef(U[m, j], d0[m])[0, 1]),
                                    "u_core_cm": C.core(U[m, j])}
        Xl = np.column_stack([np.clip(U, -2, 2), pres.astype(float), np.ones(len(U))])
        va = D["role"] == 1
        coef = np.linalg.lstsq(Xl[tr], y[tr], rcond=None)[0]
        p = Xl[va] @ coef
        e["R2_linear_d0fit_from_u_val"] = float(1 - np.mean((p - y[va]) ** 2) / np.var(y[va]))
        out[vn] = e
        C.log(vn, json.dumps(e)[:1500])
    json.dump(out, open(os.path.join(C.OUT, "diag_u.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
