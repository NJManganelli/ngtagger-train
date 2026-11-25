"""Ranking form, step 2: a fixed-coefficient linear fit from the chosen clusters to the five track parameters, and the
variant with N combinations fitted in parallel and one kept by the lowest fit chi2.

  python -B fitc.py [--short] [--boot 200]

Fit inputs: per surface with a chosen cluster, its two position differences against the OT-only projection (u, v);
no angles, no OT parameters as regressors (so nothing can cancel the OT d0). Output: truth minus OT of d0, z0, 1/R,
phi0, tan(lambda).
Coefficients: ordinary least squares per (|eta| bin of 0.1, pT bin 2-3-5-10-inf GeV, pattern of surfaces with a
cluster), on the TRUE own clusters of the training tracks (TTbar 1, 2, 3, 5, 7 and H->tautau 1-5; TRUTH as label and
target). Fallbacks: the same |eta| bin with all pT pooled; then the largest sub-pattern that has coefficients; then
the OT track unchanged. z -> -z mirror: for eta < 0 the barrel dz differences and the z0, tan(lambda) corrections
change sign, so that one coefficient set serves both sides.
  one-pass : parameters = c + A x
  two-pass : pass 1 as above gives a first phi0 and tan(lambda) correction; pass 2 is a second fixed-coefficient fit
             on [x, dr_s * dphi0_1, dr_s * dtanl_1], with dr_s the chosen cluster's radius minus the surface's
             median radius in that bin (the clusters of one surface sit at radii that differ by up to 30 %).
Fit chi2: (x - mean)^T C^-1 (x - mean) with C the covariance of the own-cluster difference vector in that bin and
pattern (training tracks, trimmed once at the 98 % point): a fixed-coefficient quadratic form.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import drb
import rank
from build_table import disk_guard
from check_slots import classes

NS = 8
PT_EDGES = np.array([2.0, 3.0, 5.0, 10.0])
N_ETA = 26
P = {"d0": 0, "z0": 1, "rInv": 2, "phi": 3, "tanL": 4}
OT_COL = [drb.OT_FEAT.index("ot_" + p) for p in drb.PARAMS]
TR_COL = [2, 3, 4, 5, 6]
SCALE = np.array([1e4, 1e4, 1e5, 1e3, 1e3])
RANKERS = ["rk_base_d3_n20", "rk_out_d3_n20", "rk_base_d4_n50", "rk_out_d4_n50", "rk_out_d6_n200", "rk_out_ang0_d4_n50"]


# ------------------------------------------------------------------------------------------------ data
def gather(c, idx):
    ok = idx >= 0
    j = np.maximum(idx, 0)
    U = np.where(ok, c["feat"][j, 0], np.nan)
    V = np.where(ok, c["feat"][j, 1], np.nan)
    R = np.where(ok, c["rz"][j, 0], np.nan)
    O = ok & c["own"][j]
    return U.astype(np.float64), V.astype(np.float64), R.astype(np.float64), O


def load_role(files, rankers):
    out = {}
    for sample, f in files:
        c = rank.load_file(sample, f)
        nt = len(c["t_ot"])
        rec = {"ot": c["t_ot"][:, OT_COL].astype(np.float64), "truth": c["t_truth"], "ids": c["t_ids"],
               "refit": c["t_refit"], "has_own": c["t_has_own"] & c["t_cross"],
               "sample": np.full(nt, 0 if sample == "ttbar" else 1)}
        first_own = np.full((nt, NS), -1, np.int32)
        k = np.flatnonzero(c["own"])[::-1]                                  # reversed: the lowest slot wins
        first_own[c["trk"][k], c["sidx"][k]] = k
        near = np.full((nt, NS), -1, np.int32)
        k = np.flatnonzero(c["rank"] == 0)
        near[c["trk"][k], c["sidx"][k]] = k
        sels = {"truth": first_own, "nearest": near}
        for n in rankers:
            s = np.load(os.path.join(drb.OUT, "eval", f"sel_{n}_{sample}_f{f:02d}.npz"))
            sels[n], sels[n + "|2"] = s["i1"], s["i2"]
            rec[n + "|s1"], rec[n + "|s2"] = s["s1"], s["s2"]
        for n, idx in sels.items():
            rec[n + "|U"], rec[n + "|V"], rec[n + "|R"], rec[n + "|O"] = gather(c, idx)
        for k_, v in rec.items():
            out.setdefault(k_, []).append(v)
        del c
    return {k: np.concatenate(v) for k, v in out.items()}


def bins(D):
    eta, pt = D["ids"][:, 4], D["ids"][:, 3]
    eb = np.minimum((np.abs(eta) / 0.1).astype(int), N_ETA - 1)
    pb = np.searchsorted(PT_EDGES, pt, side="right") - 1
    return eb, np.clip(pb, 0, 3), np.where(eta < 0, -1.0, 1.0)


def mirrored(U, V, sg):
    V = V.copy()
    V[:, :4] *= sg[:, None]
    return U, V


# ------------------------------------------------------------------------------------------------ fit
def ols(X, Y):
    """Per target: least squares with one trimming pass (4 x the core width of the residual)."""
    A = np.column_stack([np.ones(len(X)), X])
    C = np.zeros((A.shape[1], Y.shape[1]))
    for j in range(Y.shape[1]):
        c = np.linalg.lstsq(A, Y[:, j], rcond=None)[0]
        r = Y[:, j] - A @ c
        q = np.quantile(r, [0.16, 0.84])
        keep = np.abs(r - np.median(r)) < 4 * max((q[1] - q[0]) / 2, 1e-12)
        if keep.sum() > 2 * A.shape[1]:
            c = np.linalg.lstsq(A[keep], Y[keep, j], rcond=None)[0]
        C[:, j] = c
    return C


class LinFit:
    def __init__(self):
        self.models = {}      # (eb, pb or -1, pattern) -> dict
        self.cache = {}

    def fit(self, D):
        eb, pb, sg = bins(D)
        U, V = mirrored(D["truth|U"], D["truth|V"], sg)
        R = D["truth|R"]
        Y = (D["truth"][:, TR_COL] - D["ot"])
        Y[:, P["phi"]] = drb.FC.wrap(Y[:, P["phi"]])
        Y[:, [P["z0"], P["tanL"]]] *= sg[:, None]
        m = (D["truth"][:, 0] > 0)
        pat = (np.isfinite(U) * (1 << np.arange(NS))).sum(1)
        for pooled in (False, True):
            key = eb * 100000 + (0 if pooled else (pb + 1) * 1000) + pat
            sel = np.flatnonzero(m & (pat > 0))
            od = sel[np.argsort(key[sel], kind="stable")]
            ks = key[od]
            start = np.r_[0, np.flatnonzero(np.diff(ks)) + 1, len(ks)]
            for a, b in zip(start[:-1], start[1:]):
                i = od[a:b]
                pt_ = int(pat[i[0]])
                S = [s for s in range(NS) if pt_ >> s & 1]
                nreg = 4 * len(S) + 1
                if len(i) < max(60, 6 * nreg):
                    continue
                X = np.column_stack([U[i][:, S], V[i][:, S]])
                rnom = np.median(R[i][:, S], axis=0)
                dr = R[i][:, S] - rnom
                C1 = ols(X, Y[i])
                d1 = np.column_stack([np.ones(len(X)), X]) @ C1
                Z = np.column_stack([X, dr * d1[:, [P["phi"]]], dr * d1[:, [P["tanL"]]]])
                C2 = ols(Z, Y[i])
                mu = np.median(X, axis=0)
                Xc = X - mu
                cov = np.cov(Xc.T) + 1e-10 * np.eye(X.shape[1])
                md = np.einsum("ij,jk,ik->i", Xc, np.linalg.inv(cov), Xc)
                keep = md < np.quantile(md, 0.98)
                cov = np.cov(Xc[keep].T) + 1e-10 * np.eye(X.shape[1])
                self.models[(int(eb[i[0]]), -1 if pooled else int(pb[i[0]]), pt_)] = {
                    "S": S, "C1": C1, "C2": C2, "rnom": rnom, "mu": mu, "Cinv": np.linalg.inv(cov), "n": len(i)}
        return self

    def lookup(self, e, p, pat):
        k = (e, p, pat)
        if k in self.cache:
            return self.cache[k]
        mdl = self.models.get((e, p, pat)) or self.models.get((e, -1, pat))
        if mdl is None:
            best = None
            for (e2, p2, q), m2 in self.models.items():
                if e2 == e and p2 in (p, -1) and q & ~pat == 0:
                    rk = (len(m2["S"]), p2 == p, m2["n"])
                    if best is None or rk > best[0]:
                        best = (rk, m2)
            mdl = best[1] if best else None
        self.cache[k] = mdl
        return mdl

    def predict(self, D, U, V, R):
        """-> corrections one-pass [n, 5], two-pass [n, 5], chi2 [n], coordinates used [n] (0 = OT unchanged)."""
        eb, pb, sg = bins(D)
        U, V = mirrored(U, V, sg)
        n = len(eb)
        d1, d2 = np.zeros((n, 5)), np.zeros((n, 5))
        chi2, ncoord = np.full(n, np.nan), np.zeros(n, int)
        pat = (np.isfinite(U) * (1 << np.arange(NS))).sum(1)
        key = eb * 100000 + (pb + 1) * 1000 + pat
        od = np.argsort(key, kind="stable")
        ks = key[od]
        start = np.r_[0, np.flatnonzero(np.diff(ks)) + 1, len(ks)]
        for a, b in zip(start[:-1], start[1:]):
            i = od[a:b]
            if pat[i[0]] == 0:
                continue
            mdl = self.lookup(int(eb[i[0]]), int(pb[i[0]]), int(pat[i[0]]))
            if mdl is None:
                continue
            S = mdl["S"]
            X = np.column_stack([U[i][:, S], V[i][:, S]])
            a1 = np.column_stack([np.ones(len(X)), X]) @ mdl["C1"]
            dr = R[i][:, S] - mdl["rnom"]
            Z = np.column_stack([np.ones(len(X)), X, dr * a1[:, [P["phi"]]], dr * a1[:, [P["tanL"]]]])
            d1[i], d2[i] = a1, Z @ mdl["C2"]
            Xc = X - mdl["mu"]
            chi2[i] = np.einsum("ij,jk,ik->i", Xc, mdl["Cinv"], Xc)
            ncoord[i] = X.shape[1]
        for d in (d1, d2):
            d[:, [P["z0"], P["tanL"]]] *= sg[:, None]
        return d1, d2, chi2, ncoord


def combos(F, D, name, nvar, thr=0.0):
    """Up to 2^nvar combinations: the top-2 varied on the nvar surfaces with the smallest score margin, the
    top-ranked cluster elsewhere; keep the lowest chi2. -> correction (two-pass), own flags of the kept choice,
    chi2, coordinates."""
    U1, V1, R1, O1 = (D[f"{name}|{k}"].copy() for k in "UVRO")
    U2, V2, R2, O2 = (D[f"{name}|2|{k}"] for k in "UVRO")
    s1, s2 = D[name + "|s1"], D[name + "|s2"]
    drop = ~(s1 >= thr)
    for A in (U1, V1, R1):
        A[drop] = np.nan
    O1[drop] = False
    if nvar == 0:
        _, d2, chi2, nc = F.predict(D, U1, V1, R1)
        return d2, O1, chi2, nc
    margin = np.where(np.isfinite(U1) & np.isfinite(U2), s1 - s2, np.inf)
    order = np.argsort(margin, axis=1)[:, :nvar]                      # the surfaces varied, closest margin first
    can = np.take_along_axis(margin, order, 1) < np.inf
    best = None
    rows = np.arange(len(U1))
    for cmb in range(2 ** nvar):
        U, V, R, O = U1.copy(), V1.copy(), R1.copy(), O1.copy()
        for j in range(nvar):
            if cmb >> j & 1:
                w = can[:, j]
                sj = order[w, j]
                U[rows[w], sj], V[rows[w], sj] = U2[rows[w], sj], V2[rows[w], sj]
                R[rows[w], sj], O[rows[w], sj] = R2[rows[w], sj], O2[rows[w], sj]
        _, d2, chi2, nc = F.predict(D, U, V, R)
        if best is None:
            best = [d2, O, chi2, nc]
        else:
            b = chi2 < best[2]
            best[0][b], best[1][b], best[2][b] = d2[b], O[b], chi2[b]
    return tuple(best)


def combos_skip(F, D, name, thr, price):
    """Up to 9 combinations: on two surfaces (the one with the lowest top score, and the one with the smallest score
    margin among the others) the options are top-ranked, second-ranked, or no cluster; the top-ranked cluster
    elsewhere. Keep the lowest (chi2 + price x number of surfaces left out)."""
    U1, V1, R1, O1 = (D[f"{name}|{k}"].copy() for k in "UVRO")
    U2, V2, R2, O2 = (D[f"{name}|2|{k}"] for k in "UVRO")
    s1, s2 = D[name + "|s1"], D[name + "|s2"]
    drop = ~(s1 >= thr)
    for A in (U1, V1, R1):
        A[drop] = np.nan
    O1[drop] = False
    used = np.isfinite(U1)
    rows = np.arange(len(U1))
    a_s = np.argmin(np.where(used, s1, np.inf), axis=1)
    margin = np.where(used & np.isfinite(U2), s1 - s2, np.where(used, 1e6, np.inf))
    margin[rows, a_s] = np.inf
    b_s = np.argmin(margin, axis=1)
    has_a, has_b = used[rows, a_s], np.isfinite(margin[rows, b_s])
    best = None
    for oa in range(3):
        for ob in range(3):
            U, V, R, O = U1.copy(), V1.copy(), R1.copy(), O1.copy()
            nskip = np.zeros(len(U))
            for sj, opt, has in ((a_s, oa, has_a), (b_s, ob, has_b)):
                if opt == 1:
                    w = has & np.isfinite(U2[rows, sj])
                    U[rows[w], sj[w]], V[rows[w], sj[w]] = U2[rows[w], sj[w]], V2[rows[w], sj[w]]
                    R[rows[w], sj[w]], O[rows[w], sj[w]] = R2[rows[w], sj[w]], O2[rows[w], sj[w]]
                elif opt == 2:
                    w = has
                    U[rows[w], sj[w]] = V[rows[w], sj[w]] = R[rows[w], sj[w]] = np.nan
                    O[rows[w], sj[w]] = False
                    nskip += w
            _, d2, chi2, nc = F.predict(D, U, V, R)
            cost = np.where(np.isfinite(chi2), chi2, 0.0) + price * nskip
            if best is None:
                best = [d2, O, cost, nc]
            else:
                b = cost < best[2]
                best[0][b], best[1][b], best[2][b], best[3][b] = d2[b], O[b], cost[b], nc[b]
    return tuple(best)


# ------------------------------------------------------------------------------------------------ evaluation
def widths(R):
    if len(R) < 40:
        return np.full(R.shape[1], np.nan), np.full(R.shape[1], np.nan)
    Q = np.quantile(R, (0.16, 0.84, 0.025, 0.975), axis=0)
    return (Q[1] - Q[0]) / 2, (Q[3] - Q[2]) / 2


def evaluate(D, est, nboot, ref="seedlessRefit", pairs=()):
    """est: name -> estimate [n, 5]. -> results[param][name][selection] = core, w95 with errors (param units)."""
    cls = classes(D["truth"])
    aeta = np.abs(D["ids"][:, 4])
    sels = dict(cls)
    for cname in ("prompt (production radius <= 1 mm)", "b/c-hadron daughters"):
        for ename, lo, hi in drb.ETA_BENCH:
            sels[f"{cname} @ {ename}"] = cls[cname] & (aeta >= lo) & (aeta < hi)
    ev = (D["sample"] * 10 ** 6 + D["ids"][:, 0] * 1000 + D["ids"][:, 1]).astype(int)
    uev, inv = np.unique(ev, return_inverse=True)
    oix = np.argsort(inv, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(7)
    draws = [np.concatenate([oix[bounds[e]:bounds[e + 1]] for e in rng.integers(0, len(uev), len(uev))])
             for _ in range(nboot)]
    names = list(est)
    res = {}
    for p, j in P.items():
        Rm = np.column_stack([est[n][:, j] - D["truth"][:, TR_COL[j]] for n in names])
        if p == "phi":
            Rm = drb.FC.wrap(Rm)
        Rm = (Rm * SCALE[j]).astype(np.float32)
        out = {n: {} for n in names}
        for s, m in sels.items():
            if p not in ("d0", "z0") and "@" in s:
                continue
            c, w = widths(Rm[m])
            B = [widths(Rm[d][m[d]]) for d in draws]
            C, Wd = np.array([b[0] for b in B]), np.array([b[1] for b in B])
            iref = names.index(ref)
            for i, n in enumerate(names):
                o = {"n": int(m.sum()), "core": float(c[i]), "w95": float(w[i]), "core_err": float(np.nanstd(C[:, i])),
                     "w95_err": float(np.nanstd(Wd[:, i])),
                     "core_minus_refit_err": float(np.nanstd(C[:, i] - C[:, iref]))}
                for a, b in pairs:
                    if n == a and b in names:
                        k = names.index(b)
                        o["vs"] = b
                        o["core_minus_vs"], o["core_minus_vs_err"] = float(c[i] - c[k]), float(np.nanstd(C[:, i] - C[:, k]))
                        o["w95_minus_vs"], o["w95_minus_vs_err"] = float(w[i] - w[k]), float(np.nanstd(Wd[:, i] - Wd[:, k]))
                out[n][s] = o
        res[p] = out
    return res


def own_rates(D, O, used):
    """Share of matched tracks whose kept choice has the own cluster on IL1 / on every surface that has one."""
    m = D["truth"][:, 0] > 0
    h = D["has_own"]
    il1 = m & h[:, 0]
    every = m & h.any(1)
    return {"own_on_IL1": float(O[il1, 0].mean()), "n_IL1": int(il1.sum()),
            "own_on_every_surface": float((O | ~h)[every].all(1).mean()), "n_every": int(every.sum()),
            "surfaces_used_mean": float(used[m].mean())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    disk_guard()
    t0 = time.time()
    rk = [r for r in RANKERS if os.path.exists(os.path.join(drb.OUT, "eval", f"sel_{r}_ttbar_f09.npz"))]
    if a.short:
        tr = load_role(drb.SPLIT["train"][:1], [])
        va = te = load_role(drb.SPLIT["val"], rk)
    else:
        tr = load_role(drb.SPLIT["train"] + drb.SPLIT["train_htt"], [])
        va, te = load_role(drb.SPLIT["val"], rk), load_role(drb.SPLIT["test"], rk)
    F = LinFit().fit(tr)
    print("coefficient sets", len(F.models), "from", int((tr["truth"][:, 0] > 0).sum()), "training tracks", flush=True)
    del tr
    # score threshold per ranker, chosen on the validation file (N = 1): sum of the two headline widths in units of
    # seedlessRefit's
    cv = classes(va["truth"])
    hf, pr = cv["b/c-hadron daughters"], cv["prompt (production radius <= 1 mm)"]

    def headline(D, corr, hf, pr):
        e = D["ot"] + corr
        return (drb.core((e[:, 0] - D["truth"][:, 2])[hf]) * 1e4, drb.core((e[:, 1] - D["truth"][:, 3])[pr]) * 1e4)
    ref_v = (drb.core((va["refit"][:, 0] - va["truth"][:, 2])[hf]) * 1e4,
             drb.core((va["refit"][:, 1] - va["truth"][:, 3])[pr]) * 1e4)
    thr, thr_scan = {}, {}
    for r in rk:
        sc = {}
        for t in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5):
            h = headline(va, combos(F, va, r, 0, t)[0], hf, pr)
            sc[t] = (h[0] / ref_v[0] + h[1] / ref_v[1], h)
        thr[r] = min(sc, key=lambda t: sc[t][0])
        thr_scan[r] = {str(t): [round(x, 1) for x in v[1]] for t, v in sc.items()}
        print(r, "validation: threshold -> (b/c d0, prompt z0) core um", thr_scan[r], "chosen", thr[r], flush=True)
    dv = cv["displaced (production radius > 1 mm)"]
    ref_d = drb.core((va["refit"][:, 0] - va["truth"][:, 2])[dv]) * 1e4
    price, price_scan = {}, {}
    for r in rk:
        sc = {}
        for pr_ in (9.0, 16.0, 25.0, 50.0, 100.0, 200.0):
            corr = combos_skip(F, va, r, thr[r], pr_)[0]
            h = headline(va, corr, hf, pr)
            hd = drb.core((va["ot"][:, 0] + corr[:, 0] - va["truth"][:, 2])[dv]) * 1e4
            sc[pr_] = (h[0] / ref_v[0] + h[1] / ref_v[1] + hd / ref_d, (h[0], h[1], hd))
        price[r] = min(sc, key=lambda t: sc[t][0])
        price_scan[r] = {str(t): [round(x, 1) for x in v[1]] for t, v in sc.items()}
        print(r, "validation: skip price -> (b/c d0, prompt z0, displaced d0) core um", price_scan[r], "chosen", price[r],
              flush=True)
    # estimators on the test files
    est, info = {}, {}
    est["OT track"] = te["ot"].copy()
    est["seedlessRefit"] = te["refit"][:, :5].copy()
    for base in ("truth", "nearest"):
        d1, d2, chi2, nc = F.predict(te, te[base + "|U"], te[base + "|V"], te[base + "|R"])
        lab = "TRUTH-ONLY ceiling: true own clusters" if base == "truth" else "nearest cluster on every surface"
        est[f"{lab}, one-pass fit"], est[f"{lab}, two-pass fit"] = te["ot"] + d1, te["ot"] + d2
        info[f"{lab}, two-pass fit"] = own_rates(te, te[base + "|O"], nc // 2) | {
            "coords_mean": float(nc.mean()), "coords_max": int(nc.max()), "ot_unchanged": float((nc == 0).mean())}
    pairs = []
    for r in rk:
        for nvar, N in ((0, 1), (3, 8), (4, 16)):
            d2, O, chi2, nc = combos(F, te, r, nvar, thr[r])
            nm = f"{r}, N = {N}"
            est[nm] = te["ot"] + d2
            info[nm] = own_rates(te, O, nc // 2) | {"coords_mean": float(nc.mean()), "coords_max": int(nc.max()),
                                                    "ot_unchanged": float((nc == 0).mean()), "threshold": thr[r]}
            if N > 1:
                pairs.append((nm, f"{r}, N = 1"))
        d2, O, cost, nc = combos_skip(F, te, r, thr[r], price[r])
        nm = f"{r}, N = 9 with the option of no cluster"
        est[nm] = te["ot"] + d2
        info[nm] = own_rates(te, O, nc // 2) | {"coords_mean": float(nc.mean()), "coords_max": int(nc.max()),
                                                "ot_unchanged": float((nc == 0).mean()), "threshold": thr[r],
                                                "skip_price": price[r]}
        pairs.append((nm, f"{r}, N = 1"))
        d2, O, chi2, nc = combos(F, te, r, 0, 0.0)
        est[f"{r}, N = 1, no score threshold"] = te["ot"] + d2
    res = evaluate(te, est, 3 if a.short else a.boot, pairs=pairs)
    dt = classes(te["truth"])["displaced (production radius > 1 mm)"]
    diag = {"displaced_tracks": int(dt.sum()),
            "displaced_share_with_own_cluster_on_IL1": float(te["has_own"][dt, 0].mean()),
            "displaced_share_with_no_own_cluster_on_any_surface": float((~te["has_own"][dt].any(1)).mean()),
            "prompt_share_with_own_cluster_on_IL1": float(te["has_own"][classes(te["truth"])["prompt (production radius <= 1 mm)"], 0].mean())}
    print(diag)
    json.dump({"results": res, "info": info, "thresholds": thr, "threshold_scan_validation": thr_scan, "diag": diag,
               "skip_price": price, "skip_price_scan_validation": price_scan,
               "n_coefficient_sets": len(F.models),
               "coefficient_sets_pt_pooled": sum(k[1] == -1 for k in F.models)},
              open(os.path.join(drb.OUT, "eval", "partc_results_dry.json" if a.short else "partc_results.json"), "w"), indent=1)
    hfk, prk, dk = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
    print(f"{'estimator':62s} b/c d0      displ d0    prompt z0   | own IL1  own all")
    for n in est:
        o, z = res["d0"][n], res["z0"][n]
        i = info.get(n, {})
        print(f"{n:62s} {o[hfk]['core']:6.1f}±{o[hfk]['core_err']:4.1f} {o[dk]['core']:6.0f}±{o[dk]['core_err']:3.0f} "
              f"{z[prk]['core']:6.1f}±{z[prk]['core_err']:4.1f} | {i.get('own_on_IL1', float('nan')):.3f} "
              f"{i.get('own_on_every_surface', float('nan')):.3f}")
    print("seconds", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
