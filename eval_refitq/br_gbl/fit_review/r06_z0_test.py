"""Fit review, step 6 (diagnostic only): is the IL3 barrel-end skip caused by the model-computed sets being made at
z0 = 0? For the tracks with IL3 on the outer pair at |eta| 1.6-2.0 (and, as a control, |eta| 1.2-1.6), the removal chi2
of IL3 in the chain's base fit (outer top, inner top) is recomputed with a set made exactly as fu3.FullTable.make does
(|eta| bin centre, the bin's representative pT, ladder median radii, nominal disc z, both charges averaged), once at
z0 = 0 (the table) and once at the track's own OT z0; against the per-track model (r03 variant B).
  python -B r06_z0_test.py
"""
import json
import os
import pickle
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402

from drb import FC  # noqa: E402
from fu2b import PT4  # noqa: E402
from fu3 import DISC_Z, PT_REP  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
TPKL = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/eval/cmb_AAAA_OT_BRGBL_tables.pkl"
PARTS = ["ttbar9", "ttbar10", "htt5"]


def model_set(M, rmed, eb, pb, pat, code, z0m, eta_override=None):
    eta = (eb + 0.5) * 0.1 if eta_override is None else eta_override
    tl, pt = np.sinh(eta), PT_REP[pb]
    S = [s for s in range(8) if pat >> s & 1]
    Ps = []
    for q in (1.0, -1.0):
        P = np.array([[0.0, z0m, q * 0.0114257 / pt, 0.0, tl]])
        U = np.full((1, 8), np.nan)
        R, Z = np.full((1, 8), np.nan), np.full((1, 8), np.nan)
        for s in S:
            if s < 4:
                R[0, s] = rmed[s, code >> s & 1]
                Z[0, s] = FC.z_at_r(R[0, s], z0m, tl, P[0, 2])
            else:
                Z[0, s] = DISC_Z[s]
                r = FC.r_at_z(Z[0, s], z0m, tl, P[0, 2])
                R[0, s] = r if np.isfinite(r) else 8.0
            U[0, s] = 0.0
        D = {"ot": P, "ids": np.array([[0, 0, 0, pt, eta, code]])}
        got = []
        M._estimate(D, U, U.copy(), R, Z, None, None, False, (0, 1), cb=lambda ids, S_, K, Pinv: got.append(Pinv[0]))
        Ps.append(got[0])
    return S, (Ps[0] + Ps[1]) / 2


def rem(P, x, j):
    z = P @ x
    a = [2 * j, 2 * j + 1]
    return float(z[a] @ np.linalg.solve(P[np.ix_(a, a)], z[a]))


def main():
    tb = pickle.load(open(TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    rmed = T.rmed
    Z_ = [dict(np.load(os.path.join(OUT, f"r03_test_{p}.npz"))) for p in PARTS]
    D = {k: np.concatenate([z[k] for z in Z_]) for k in Z_[0]}
    aeta = np.abs(D["ids"][:, 4])
    sg = np.where(D["ids"][:, 4] < 0, -1.0, 1.0)
    m = D["truth"][:, 0] > 0
    pair = D["A_p00_pair"]
    res = {}
    for reg, lo, hi in (("|eta| 1.6-2.0", 1.6, 2.0), ("|eta| 1.2-1.6", 1.2, 1.6)):
        sel = np.flatnonzero(m & (pair[:, :2] == 2).any(1) & (aeta >= lo) & (aeta < hi))
        if reg == "|eta| 1.2-1.6":
            sel = sel[::4]
        r0, rz, ra, rB, rA, z0s, onm = [], [], [], [], [], [], []
        for i in sel:
            used = np.isfinite(D["p00_U"][i])
            pat = int((used * (1 << np.arange(8))).sum())
            S = [s for s in range(8) if pat >> s & 1]
            j = S.index(2)
            x = np.concatenate([[D["p00_U"][i, s], D["p00_V"][i, s] * (sg[i] if s < 4 else 1.0)] for s in S])
            eb = min(int(aeta[i] / 0.1), 25)
            pb = int(np.clip(np.searchsorted(PT4, D["ids"][i, 3], side="right") - 1, 0, 3))
            code = int(D["A_p00_code"][i])
            z0m = float(D["ot"][i, 1] * sg[i])
            _, P0 = model_set(M, rmed, eb, pb, pat, code, 0.0)
            _, Pz = model_set(M, rmed, eb, pb, pat, code, z0m)
            _, Pa = model_set(M, rmed, eb, pb, pat, code, z0m, eta_override=float(aeta[i]))
            r0.append(rem(P0, x, j))
            rz.append(rem(Pz, x, j))
            ra.append(rem(Pa, x, j))
            bit = 1 if pair[i, 0] == 2 else 2
            rB.append(float(D["B_p00_dchi"][i, bit]))
            rA.append(float(D["A_p00_dchi"][i, bit]))
            z0s.append(z0m)
            onm.append(bool(D["A_p00_model"][i]))
        r0, rz, ra, rB, rA, z0s, onm = map(np.array, (r0, rz, ra, rB, rA, z0s, onm))
        q = lambda x: {"median": float(np.median(x)), "share > 25": float(np.mean(x > 25)), "share > 100": float(np.mean(x > 100))}  # noqa: E731
        res[reg] = {"tracks": int(len(sel)), "share on model-computed sets": float(onm.mean()),
                    "OT z0 x sign(eta) quantiles 10/50/90 [cm]": np.quantile(z0s, [0.1, 0.5, 0.9]).round(2).tolist(),
                    "table as used (A)": q(rA), "model set at z0 = 0 (as the table makes it)": q(r0),
                    "model set at the track's z0": q(rz), "model set at the track's z0 and |eta|": q(ra),
                    "per-track model (B)": q(rB),
                    "on model sets only: A": q(rA[onm]) if onm.any() else None,
                    "on model sets only: z0 = 0 set": q(r0[onm]) if onm.any() else None,
                    "on training-track sets only: A": q(rA[~onm]) if (~onm).any() else None}
    # broad control: tracks whose base fit (outer top, inner top) holds only own clusters and at least one disc,
    # |eta| 1.2-2.4; total chi2 probability with the four forms
    from scipy.stats import chi2 as CH
    allown = np.ones(len(m), bool)
    used0 = D["p00_used"]
    for s in range(8):
        allown &= ~used0[:, s] | np.where(s in (2, 3, 6, 7), D["o00_O"][:, s], D["p00_O"][:, s])
    disc = used0[:, 4:].any(1)
    sel = np.flatnonzero(m & allown & disc & (aeta >= 1.2) & (aeta < 2.4) & (used0.sum(1) >= 2))
    sel = sel[np.random.default_rng(1).permutation(len(sel))[:2500]]
    pv = {k: [] for k in ("A", "z0 = 0 set", "track z0 set", "B")}
    nsurf = []
    for i in sel:
        used = used0[i]
        pat = int((used * (1 << np.arange(8))).sum())
        S = [s for s in range(8) if pat >> s & 1]
        x = np.concatenate([[D["p00_U"][i, s], D["p00_V"][i, s] * (sg[i] if s < 4 else 1.0)] for s in S])
        eb = min(int(aeta[i] / 0.1), 25)
        pb = int(np.clip(np.searchsorted(PT4, D["ids"][i, 3], side="right") - 1, 0, 3))
        code = int(D["A_p00_code"][i])
        z0m = float(D["ot"][i, 1] * sg[i])
        _, P0 = model_set(M, rmed, eb, pb, pat, code, 0.0)
        _, Pz = model_set(M, rmed, eb, pb, pat, code, z0m)
        ndf = len(x)
        pv["z0 = 0 set"].append(CH.sf(x @ P0 @ x, ndf))
        pv["track z0 set"].append(CH.sf(x @ Pz @ x, ndf))
        pv["A"].append(CH.sf(D["A_p00_chi2"][i], ndf))
        pv["B"].append(CH.sf(D["B_p00_chi2"][i], ndf))
        nsurf.append(len(S))
    nsurf = np.array(nsurf)
    onm = D["A_p00_model"][sel]
    br = {"tracks": int(len(sel)), "share on model sets": float(onm.mean())}
    for k, v in pv.items():
        v = np.array(v)
        br[k] = {"p < 0.001": float(np.mean(v < 1e-3)), "p < 0.01": float(np.mean(v < 0.01)),
                 "p < 0.001, 5-6 surfaces": float(np.mean(v[nsurf >= 5] < 1e-3)) if (nsurf >= 5).any() else None,
                 "p < 0.001, on training-track sets": float(np.mean(v[~onm] < 1e-3)) if (~onm).any() else None}
    res["broad control: base fits with own clusters only, a disc, |eta| 1.2-2.4"] = br
    json.dump(res, open(os.path.join(OUT, "r06_test.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
