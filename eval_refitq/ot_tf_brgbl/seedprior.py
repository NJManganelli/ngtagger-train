"""Phase 3, P2.6: the independent empirical seed prior (PLAN.md phase-3 addendum).

The covariance of (truth - seed) of the 4 prompt helix parameters, per (seed type, |eta| bin of 0.2, pT class), on
the position-genuine seeds of prompt particles of the training files (TTbar 1, 2, 3, 5, 7). Robust: each component
clipped at its 1 / 99 % points of the bin before the covariance; the bin's mean is removed (the bias of the seed, the
field-map scale of 1/R). Bins with fewer than 200 seeds take the |eta| neighbours, then the pT neighbours.
  python -B seedprior.py   -> out/seedprior.npz (cov [8, 12, 4, 4, 4], n [8, 12, 4])
"""
from __future__ import annotations

import os

import numpy as np

import otcommon as C
import geom as G
import fittables as FT

NETA2, NPT = 12, 4


def main():
    rows = []
    for s, f in C.ROLES["train"]:
        sd = np.load(os.path.join(C.OUT, f"seeds_{s}_f{f:02d}.npz"))
        o = np.load(os.path.join(C.OUT, f"own3_{s}_f{f:02d}.npz"))
        pg = np.zeros(len(sd["s_ev"]), bool)
        pg[o["o_seed_idx"][o["o_posgen"].astype(bool)]] = True
        pk = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
        prompt = (sd["p_bx"] == 0) & (sd["p_pt"] > 2) & (np.abs(sd["p_eta"]) < 2.4) & (np.abs(sd["p_z0"]) < 15) & \
                 (np.abs(sd["p_d0"]) < 1.0)
        sel = np.flatnonzero(pg & (sd["s_tp"] >= 0))
        key = (sd["s_ev"][sel].astype(np.int64) << 32) | sd["s_tp"][sel].astype(np.int64)
        o2 = np.argsort(pk)
        j = o2[np.minimum(np.searchsorted(pk[o2], key), len(o2) - 1)]
        ok = (pk[j] == key) & prompt[j]
        sel, j = sel[ok], j[ok]
        p_seed = np.column_stack([sd["s_rinv"][sel], sd["s_phi0"][sel], sd["s_t"][sel], sd["s_z0"][sel]])
        sg = np.sign(np.median(p_seed[:, 0] * sd["p_charge"][j]))
        tru = np.column_stack([sg * sd["p_charge"][j] * G.C_B / sd["p_pt"][j], sd["p_phi0"][j], np.sinh(sd["p_eta"][j]),
                               sd["p_z0"][j]])
        d = tru - p_seed
        d[:, 1] = G.wrap(d[:, 1])
        neg = p_seed[:, 2] < 0
        d[neg, 2] *= -1                     # the eta > 0 frame of the tables
        d[neg, 3] *= -1
        eb = np.minimum((np.abs(np.arcsinh(p_seed[:, 2])) / 0.2).astype(np.int64), NETA2 - 1)
        pb = np.clip(np.searchsorted(FT.PT_EDGES, G.C_B / np.maximum(np.abs(p_seed[:, 0]), 1e-9), side="right") - 1, 0, 3)
        rows.append(np.column_stack([sd["s_seed"][sel], eb, pb, d]))
    A = np.concatenate(rows)
    cov = np.zeros((8, NETA2, NPT, 4, 4))
    n = np.zeros((8, NETA2, NPT), int)
    for s in range(8):
        for e in range(NETA2):
            for p in range(NPT):
                sel = None
                for de in range(NETA2):
                    for dp in range(NPT):
                        m = (A[:, 0] == s) & (np.abs(A[:, 1] - e) <= de) & (np.abs(A[:, 2] - p) <= dp)
                        if m.sum() >= 200:
                            sel = m
                            break
                    if sel is not None:
                        break
                if sel is None:
                    sel = A[:, 0] == s
                d = A[sel, 3:]
                lo, hi = np.quantile(d, [0.01, 0.99], axis=0)
                d = np.clip(d, lo, hi)
                cov[s, e, p] = np.cov((d - d.mean(0)).T)
                n[s, e, p] = int(sel.sum())
    np.savez(os.path.join(C.OUT, "seedprior.npz"), cov=cov, n=n)
    print("seed prior: sigma (1/R, phi0, tan lambda, z0) of L1L2, eta bin 0, pT class 0:",
          np.sqrt(np.diag(cov[0, 0, 0])), "from", n[0, 0, 0], flush=True)


if __name__ == "__main__":
    main()
