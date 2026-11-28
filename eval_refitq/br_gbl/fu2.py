"""Follow-up 2, step (1): first-principles broken-line coefficients against the regression-fitted ones, on the TRUE
own clusters (TRUTH-ONLY ceiling).

  python -B fu2.py [--short] [--boot 200]

Model (linear, Gaussian; the least-squares solution with the scattering kinks as parameters = General Broken Lines =
the conditional mean):
  e      = p_OT - p_true (5 parameters at the point of closest approach; order d0, z0, 1/R, phi0, tan lambda)
  x_s    = D_s e - D_s sum_{scatterers j inside s} G_j theta_j + noise_s     (differences of a cluster on surface s
           against the OT-only projection; D_s = d x_s / d p, by finite differences of the same helix functions that
           made the differences, at the cluster's own radius / z)
  target = -e
  => estimate = K x with K = Cov(target, x) Cov(x, x)^-1,
     Cov(x_s, x_t) = D_s (C_e - S_inside(outer of s, t)) D_t^T + noise,  Cov(target, x_s) = -(C_e - S_inside(s)) D_s^T,
     S_inside(m) = sum over the material planes inside m of theta_j^2 (G_T G_T^T + G_L G_L^T).
  chi2 = x^T Cov(x, x)^-1 x with as many degrees of freedom as coordinates.
Ingredients:
  material      the refit's payload (read-only): L1Trigger/Phase3SmartPixels/data/refit_v3/v1/material.json, planes
                "disc_going_planes" + beam pipe, Highland formula and scales as in SmartPixelsRefitV3.cc
                (highlandTheta2, addKink: phi0 += theta sec, tan lambda += theta sec^2, d0 / z0 by the lever arm)
  C_e           covariance of (OT - truth) FITTED on the training tracks per |eta| bin of 0.1 as A + B / pT^2 (robust,
                trimmed); "per track": its variances rescaled by the OT track's own covariance diagonal
  noise         per surface and |eta| bin of 0.4, FITTED on the training tracks: core width of the own-cluster
                differences against the true helix above 4 GeV, minus the model's scattering term
                (the refit's own errors depend on the cluster size, which is not allowed as an input here)
TRUTH is used to fit C_e and the noise (training files), as the own-cluster label, and to evaluate.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import drb
import fitc
import rank
from drb import FC
from build_table import disk_guard

# The frozen copy of CMSSW's refit_v3/v1 material.json (sha256 92efa39a...), independent of the CMSSW work areas.
MATERIAL = "/Volumes/WDMac/smartpixels_scratch/br_gbl_freeze/data/material.json"
NS = 8
STEP = np.array([1e-4, 1e-4, 1e-7, 1e-5, 1e-5])
PT_FIT = np.array([2, 2.5, 3, 4, 5, 7, 10, 20, 1e9])
N_ETA = 26
OT_DIAG = [drb.OT_FEAT.index(c) for c in ("ot_cov_d0", "ot_cov_z0", "ot_cov_rInv", "ot_cov_phi", "ot_cov_tanL")]


# ------------------------------------------------------------------------------------------------ geometry
def pred(disc, r, z, P):
    """Predicted (phi at the cluster radius, z at that radius [barrel] or radius at the cluster z [disc],
    direction azimuth at that radius) of the helix P [n, 5] = d0, z0, 1/R, phi0, tan lambda."""
    d0, z0, rho, phi0, tl = (P[:, i] for i in range(5))
    ph = FC.phi_at_r(r, phi0, d0, rho)
    w = np.where(disc, FC.r_at_z(z, z0, tl, rho), FC.z_at_r(r, z0, tl, rho))
    return ph, w, FC.dir_phi_at_r(r, phi0, rho)


def jac(disc, r, z, P):
    """D [n, 4, 5]: d(u, v, dct, dph)/dp with u = r (phi_cl - phi_h), v = cl - helix, dct = cot_cl - tanL,
    dph = dir_cl - dir_h."""
    n = len(r)
    D = np.zeros((n, 4, 5))
    for i in range(5):
        Pp, Pm = P.copy(), P.copy()
        Pp[:, i] += STEP[i]
        Pm[:, i] -= STEP[i]
        a, b = pred(disc, r, z, Pp), pred(disc, r, z, Pm)
        D[:, 0, i] = -r * FC.wrap(a[0] - b[0]) / (2 * STEP[i])
        D[:, 1, i] = -(a[1] - b[1]) / (2 * STEP[i])
        D[:, 3, i] = -FC.wrap(a[2] - b[2]) / (2 * STEP[i])
    D[:, 2, 4] = -1.0
    return np.nan_to_num(D)


class Material:
    def __init__(self):
        j = json.load(open(MATERIAL))
        self.c0, self.c1 = j["highland"]["c0"], j["highland"]["c1"]
        self.planes = [{"disc": False, "r": j["beam_pipe"]["r"], "half_z": 1e9, "xx0": j["beam_pipe"]["xx0"], "surf": -1}]
        for p in j["disc_going_planes"]:
            if p["kind"] == "cyl":
                surf = {3.0: 0, 6.2: 1, 10.5: 2, 14.7: 3}.get(round(p["r"], 1), -1) if "module" in p["what"] else -1
                self.planes.append({"disc": False, "r": p["r"], "half_z": p["half_z"],
                                    "xx0": p["xx0"] * j["cylinder_material_scale"], "surf": surf})
            else:
                self.planes.append({"disc": True, "z": p["z"], "r_ext": p["r_ext"],
                                    "xx0": p["xx0"] * j["disc_material_scale"],
                                    "surf": 3 + p["disk"] if p["disk"] <= 4 else -1})

    def kinks(self, P, pt):
        """Per track and plane: crossed, radius at the crossing, theta^2, G_T [5], G_L [5]."""
        n = len(P)
        tl = P[:, 4]
        sec2 = 1 + tl ** 2
        sec = np.sqrt(sec2)
        p = pt * sec
        npl = len(self.planes)
        on, rad, th2 = np.zeros((n, npl), bool), np.zeros((n, npl)), np.zeros((n, npl))
        GT, GL = np.zeros((n, npl, 5)), np.zeros((n, npl, 5))
        for k, pl in enumerate(self.planes):
            if pl["disc"]:
                z = np.sign(tl) * pl["z"]
                r = FC.r_at_z(z, P[:, 1], tl, P[:, 2])
                ok = np.isfinite(r) & (r >= pl["r_ext"][0]) & (r <= pl["r_ext"][1])
                r = np.where(ok, r, 5.0)
                path = 1.0 / np.maximum(np.abs(tl), 1e-6)
                disc = np.ones(n, bool)
            else:
                r = np.full(n, pl["r"])
                z = FC.z_at_r(r, P[:, 1], tl, P[:, 2])
                ok = np.abs(z) <= pl["half_z"]
                path = 1.0
                disc = np.zeros(n, bool)
            X = np.maximum(pl["xx0"] * path * sec, 1e-12)
            th = self.c0 / p * np.sqrt(X) * (1 + self.c1 * np.log(X))
            D = jac(disc, r, np.where(np.isfinite(z), z, 0.0), P)
            on[:, k], rad[:, k], th2[:, k] = ok, r, np.where(th > 0, th ** 2, 0.0)
            GT[:, k, 3] = sec
            GT[:, k, 0] = -sec * D[:, 0, 3] / np.where(np.abs(D[:, 0, 0]) > 1e-9, D[:, 0, 0], 1.0)
            GL[:, k, 4] = sec2
            GL[:, k, 1] = -sec2 * D[:, 1, 4] / np.where(np.abs(D[:, 1, 1]) > 1e-9, D[:, 1, 1], 1.0)
        return on, rad, th2, GT, GL


# ------------------------------------------------------------------------------------------------ data
def load(files, rankers=()):
    D = fitc.load_role(files, list(rankers))
    Z, A, B = [], [], []
    for sample, f in files:
        c = rank.load_file(sample, f)
        nt = len(c["t_ot"])
        first = np.full((nt, NS), -1, np.int32)
        k = np.flatnonzero(c["own"])[::-1]
        first[c["trk"][k], c["sidx"][k]] = k
        ok, j = first >= 0, np.maximum(first, 0)
        Z.append(np.where(ok, c["rz"][j, 1], np.nan))
        A.append(np.where(ok, c["feat"][j, 2], np.nan))
        B.append(np.where(ok, c["feat"][j, 3], np.nan))
        D.setdefault("covdiag", []).append(c["t_ot"][:, OT_DIAG].astype(np.float64))
    D["truth|Z"], D["truth|A"], D["truth|B"] = (np.concatenate(x).astype(np.float64) for x in (Z, A, B))
    D["covdiag"] = np.concatenate(D["covdiag"])
    return D


def err_true(D):
    e = D["ot"] - D["truth"][:, fitc.TR_COL]
    e[:, 3] = FC.wrap(e[:, 3])
    return e


def flip(D):
    sg = np.where(D["ids"][:, 4] < 0, -1.0, 1.0)
    return np.column_stack([np.ones_like(sg), sg, np.ones_like(sg), np.ones_like(sg), sg])


# ------------------------------------------------------------------------------------------------ fitted ingredients
def robust_cov(E):
    C = np.cov(E.T)
    for _ in range(3):
        md = np.einsum("ij,jk,ik->i", E, np.linalg.inv(C), E)
        keep = md < np.quantile(md, 0.9)
        C = np.cov(E[keep].T) / 0.6535          # variance of a 5-dim Gaussian truncated at its 90 % point
    return C


def psd(C):
    w, v = np.linalg.eigh((C + C.T) / 2)
    return (v * np.maximum(w, 1e-18)) @ v.T


def fit_prior(D):
    """C_e(|eta| bin, pT) = A + B / pT^2 on mirrored errors; A, B [N_ETA, 5, 5]."""
    m = D["truth"][:, 0] > 0
    E = (err_true(D) * flip(D))[m]
    eb = np.minimum((np.abs(D["ids"][m, 4]) / 0.1).astype(int), N_ETA - 1)
    pt = D["ids"][m, 3]
    A, B = np.zeros((N_ETA, 5, 5)), np.zeros((N_ETA, 5, 5))
    for e in range(N_ETA):
        xs, Cs, ws = [], [], []
        for lo, hi in zip(PT_FIT[:-1], PT_FIT[1:]):
            k = (eb == e) & (pt >= lo) & (pt < hi)
            if k.sum() < 60:
                continue
            xs.append(np.mean(1 / pt[k] ** 2)), Cs.append(robust_cov(E[k])), ws.append(k.sum())
        if len(xs) < 2:
            A[e] = robust_cov(E[eb == e]) if (eb == e).sum() > 60 else A[e - 1]
            B[e] = 0 if (eb == e).sum() > 60 else B[e - 1]
            continue
        X = np.column_stack([np.ones(len(xs)), xs]) * np.sqrt(ws)[:, None]
        Y = np.array(Cs).reshape(len(xs), 25) * np.sqrt(ws)[:, None]
        co = np.linalg.lstsq(X, Y, rcond=None)[0]
        A[e], B[e] = psd(co[0].reshape(5, 5)), psd(co[1].reshape(5, 5))
    return A, B


def prior(D, AB, per_track=False, calib=None):
    A, B = AB
    eb = np.minimum((np.abs(D["ids"][:, 4]) / 0.1).astype(int), N_ETA - 1)
    C = A[eb] + B[eb] / D["ids"][:, 3][:, None, None] ** 2
    if per_track:
        s_bin = np.sqrt(np.einsum("nii->ni", C))
        s_trk = np.sqrt(np.maximum(D["covdiag"], 1e-30)) * calib[eb]
        ok = np.isfinite(s_trk).all(1) & (D["covdiag"] > 0).all(1)
        f = np.where(ok[:, None], s_trk / s_bin, 1.0)
        C = C * f[:, :, None] * f[:, None, :]
    fl = flip(D)
    return C * fl[:, :, None] * fl[:, None, :]


def fit_calib(D, AB):
    """Per |eta| bin and parameter: factor that brings the OT track's own sigma to the fitted prior's on average."""
    A, B = AB
    eb = np.minimum((np.abs(D["ids"][:, 4]) / 0.1).astype(int), N_ETA - 1)
    C = A[eb] + B[eb] / D["ids"][:, 3][:, None, None] ** 2
    s_bin = np.sqrt(np.einsum("nii->ni", C))
    s_trk = np.sqrt(np.maximum(D["covdiag"], 1e-30))
    cal = np.ones((N_ETA, 5))
    for e in range(N_ETA):
        k = (eb == e) & (D["covdiag"] > 0).all(1)
        if k.sum() > 100:
            cal[e] = np.median(s_bin[k] / s_trk[k], axis=0)
    return cal


def chunks(n, size=15000):
    return [np.arange(j, min(j + size, n)) for j in range(0, n, size)]


def sub(D, i):
    return {k: v[i] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) >= i[-1] + 1 and k in
            ("ot", "ids", "truth", "covdiag", "truth|U", "truth|V", "truth|R", "truth|Z", "truth|A", "truth|B")}


class Model:
    def __init__(self, mat, AB, calib):
        self.mat, self.AB, self.calib = mat, AB, calib
        self.sig = None                       # [NS, 7 eta bins, 4] u, v, dct, dph

    def parts(self, D, U, V, R, Z):
        """Per track: D matrices [n, NS, 4, 5] and the inside-scattering sums [n, NS, 5, 5]."""
        P, pt = D["ot"], D["ids"][:, 3]
        n = len(P)
        on, rad, th2, GT, GL = self.mat.kinks(P, pt)
        Dm = np.zeros((n, NS, 4, 5))
        Sin = np.zeros((n, NS, 5, 5))
        own = np.array([pl["surf"] for pl in self.mat.planes])
        for s in range(NS):
            ok = np.isfinite(U[:, s])
            r = np.where(ok, R[:, s], 5.0)
            z = np.where(ok, Z[:, s], 0.0)
            Dm[:, s] = jac(np.full(n, s >= 4), r, z, P) * ok[:, None, None]
            w = on & (rad < r[:, None]) & (own[None, :] != s)
            wt = w * th2
            Sin[:, s] = np.einsum("nk,nki,nkj->nij", wt, GT, GT) + np.einsum("nk,nki,nkj->nij", wt, GL, GL)
        return Dm, Sin

    def fit_noise(self, D):
        m = D["truth"][:, 0] > 0
        U = D["truth|U"]
        xt, ms = [], []
        for i in chunks(len(U)):
            E = sub(D, i)
            Ui, Vi, Ri, Zi = (E[f"truth|{k}"] for k in "UVRZ")
            Dm, Sin = self.parts(E, Ui, Vi, Ri, Zi)
            X = np.stack([Ui, Vi, E["truth|A"], E["truth|B"]], axis=2)               # [n, NS, 4]
            xt.append((X - np.einsum("nsci,ni->nsc", Dm, err_true(E))).astype(np.float32))   # against the true helix
            ms.append(np.einsum("nsci,nsij,nscj->nsc", Dm, Sin, Dm).astype(np.float32))      # model scattering variance
        xt, ms = np.concatenate(xt), np.concatenate(ms)
        aeta = np.abs(D["ids"][:, 4])
        self.sig = np.zeros((NS, 7, 4))
        for s in range(NS):
            for b in range(7):
                k = m & np.isfinite(U[:, s]) & (D["ids"][:, 3] > 4) & (np.minimum((aeta / 0.4).astype(int), 6) == b)
                if k.sum() < 100:
                    k = m & np.isfinite(U[:, s]) & (D["ids"][:, 3] > 4)
                for c in range(4):
                    v = xt[k, s, c]
                    v = v[np.isfinite(v)]
                    core = drb.core(v) if len(v) > 20 else 0.01
                    self.sig[s, b, c] = np.sqrt(max(core ** 2 - float(np.mean(ms[k, s, c])), (5e-4) ** 2 if c < 2 else 1e-8))
        return self

    def estimate(self, D, U, V, R, Z, A=None, B=None, per_track=False, coords=(0, 1), cb=None, table=None):
        """-> correction [n, 5] (p_true - p_OT estimate), chi2 [n], number of coordinates [n]. Chunked.
        cb(ids, S, K, Pinv): called per pattern group with the per-track coefficient and precision matrices.
        table: {(eta bin, pT bin, pattern): (K [5, m], Pinv [m, m])} fixed coefficients; used where present."""
        outs = []
        for i in chunks(len(U)):
            outs.append(self._estimate(sub(D, i), U[i], V[i], R[i], Z[i], None if A is None else A[i],
                                       None if B is None else B[i], per_track, coords, cb, table))
        return tuple(np.concatenate([o[k] for o in outs]) for k in range(3))

    def _estimate(self, D, U, V, R, Z, A, B, per_track, coords, cb=None, table=None):
        n = len(U)
        Ce = prior(D, self.AB, per_track, self.calib)
        Dm, Sin = self.parts(D, U, V, R, Z)
        X = np.stack([U, V, A if A is not None else np.zeros_like(U), B if B is not None else np.zeros_like(U)], axis=2)
        b = np.minimum((np.abs(D["ids"][:, 4]) / 0.4).astype(int), 6)
        rad = np.where(np.isfinite(U), R, np.inf)
        used = np.isfinite(U)
        pat = (used * (1 << np.arange(NS))).sum(1)
        out, chi2, nc = np.zeros((n, 5)), np.full(n, np.nan), np.zeros(n, int)
        for p_ in np.unique(pat):
            if p_ == 0:
                continue
            i = np.flatnonzero(pat == p_)
            S = [s for s in range(NS) if p_ >> s & 1]
            rows = [(s, c) for s in S for c in coords]
            m = len(rows)
            Cxx = np.zeros((len(i), m, m))
            Cpx = np.zeros((len(i), 5, m))
            x = np.zeros((len(i), m))
            for a_, (s, c) in enumerate(rows):
                Ds = Dm[i, s, c]                                                     # [ni, 5]
                Cpx[:, :, a_] = -np.einsum("nij,nj->ni", Ce[i] - Sin[i, s], Ds)
                x[:, a_] = np.nan_to_num(X[i, s, c])
                for b_, (t, c2) in enumerate(rows):
                    if b_ < a_:
                        continue
                    outer = np.where(rad[i, s] >= rad[i, t], s, t)
                    Sm = Sin[i, outer]
                    val = np.einsum("ni,nij,nj->n", Ds, Ce[i] - Sm, Dm[i, t, c2])
                    if a_ == b_:
                        val = val + self.sig[s, b[i], c] ** 2
                    Cxx[:, a_, b_] = Cxx[:, b_, a_] = val
            Pinv = np.linalg.inv(Cxx)
            K = np.einsum("nim,nmk->nik", Cpx, Pinv)
            if cb is not None:
                cb(D["ids"][i], S, K, Pinv)
            if table is not None:
                K, Pinv = table(D["ids"][i], int(p_), S, K, Pinv)
            out[i] = np.einsum("nim,nm->ni", K, x)
            chi2[i] = np.einsum("nm,nmk,nk->n", x, Pinv, x)
            nc[i] = m
        return out, chi2, nc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    disk_guard()
    t0 = time.time()
    tr = load(drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    F = fitc.LinFit().fit(tr)
    AB = fit_prior(tr)
    M = Model(Material(), AB, fit_calib(tr, AB)).fit_noise(tr)
    np.savez(os.path.join(drb.OUT, "eval", "fu2_model_dry.npz" if a.short else "fu2_model.npz"), A=AB[0], B=AB[1],
             calib=M.calib, sig=M.sig)
    print("noise [um / 1e-3]: surface x (u, v, dct, dph), |eta| bin 0 and the widest:")
    for s in range(NS):
        print(" ", drb.NAME[drb.SURF[s]], (M.sig[s, 0] * [1e4, 1e4, 1e3, 1e3]).round(1), (M.sig[s].max(0) * [1e4, 1e4, 1e3, 1e3]).round(1))
    print("prior sigma at |eta| 0.4, pT 2 / 10 GeV [um, um, 1e-5/cm, mrad, 1e-3]:",
          (np.sqrt(np.diag(AB[0][4] + AB[1][4] / 4)) * fitc.SCALE).round(1), (np.sqrt(np.diag(AB[0][4] + AB[1][4] / 100)) * fitc.SCALE).round(1))
    del tr
    te = load(drb.SPLIT["val"] if a.short else drb.SPLIT["test"])
    U, V, R, Z, A, B = (te[f"truth|{k}"] for k in "UVRZAB")
    est = {"OT track": te["ot"].copy(), "seedlessRefit": te["refit"][:, :5].copy()}
    d1, d2, _, _ = F.predict(te, U, V, R)
    ref = "TRUTH-ONLY: regression-fitted coefficients, two-pass (Part C ceiling)"
    est[ref] = te["ot"] + d2
    est["TRUTH-ONLY: regression-fitted coefficients, one-pass"] = te["ot"] + d1
    variants = [("TRUTH-ONLY: broken-line, positions, fitted prior A + B/pT^2", dict()),
                ("TRUTH-ONLY: broken-line, positions, per-track OT covariance diagonal", dict(per_track=True)),
                ("TRUTH-ONLY: broken-line, positions + angles, fitted prior", dict(A=A, B=B, coords=(0, 1, 2, 3))),
                ("TRUTH-ONLY: broken-line, positions + angles, per-track OT covariance diagonal",
                 dict(A=A, B=B, coords=(0, 1, 2, 3), per_track=True))]
    pulls = {}
    for nm, kw in variants:
        d, chi2, nc = M.estimate(te, U, V, R, Z, **kw)
        est[nm] = te["ot"] + d
        ok = (te["truth"][:, 0] > 0) & (nc > 0)
        pulls[nm] = {"chi2_per_coordinate_median": float(np.median((chi2 / np.maximum(nc, 1))[ok])),
                     "chi2_per_coordinate_mean_trimmed": float(np.mean(np.sort((chi2 / np.maximum(nc, 1))[ok])[:int(0.95 * ok.sum())]))}
    pairs = [(nm, ref) for nm, _ in variants] + [("TRUTH-ONLY: regression-fitted coefficients, one-pass", ref)]
    res = fitc.evaluate(te, est, 3 if a.short else a.boot, pairs=pairs)
    json.dump({"results": res, "chi2": pulls}, open(os.path.join(drb.OUT, "eval", "fu2_ceiling_dry.json" if a.short else "fu2_ceiling.json"), "w"), indent=1)
    hf, pr, dk = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
    for n in est:
        d, z = res["d0"][n], res["z0"][n]
        x = d[hf]
        vs = (f" | vs regression: d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[pr]['core_minus_vs']:+.1f}±"
              f"{z[pr]['core_minus_vs_err']:.1f} displ {d[dk]['core_minus_vs']:+.0f}±{d[dk]['core_minus_vs_err']:.0f}") if "vs" in x else ""
        print(f"{n:82s} b/c d0 {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) prompt d0 {d[pr]['core']:5.1f} displ {d[dk]['core']:4.0f}±"
              f"{d[dk]['core_err']:2.0f} z0 {z[pr]['core']:5.1f}±{z[pr]['core_err']:3.1f} ({z[pr]['w95']:4.0f}) tanL {res['tanL'][n][pr]['core']:.2f} phi {res['phi'][n][pr]['core']:.2f}{vs}")
    print(json.dumps(pulls, indent=1))
    print("seconds", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
