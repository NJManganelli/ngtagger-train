"""Stages 3-5 put together: top / second choice per surface, the broken-line fit from coefficient sets, the options
by subtraction and the choice, acceptance, the nonant rule, duplicate removal, and the metrics against the
hybrid's L1TTrack on the same events (PLAN.md sections 4-7, 9).

  python -B chain.py scan  <sample> <fnum> <ntrees>          -> out/scan_n<nt>_<sample>_fNN.json  (validation grid)
  python -B chain.py final <sample> <fnum> <ntrees> <tau> <price> <C> [--inmem]
                                                              -> out/final_n<nt>_<sample>_fNN.npz (records for errors)
--inmem: candidates and scores are built in memory (test files; nothing large is stored).
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import fittables as FT
from fittables import key_parts, pattern_layout

TAUS = (0.05, 0.1, 0.2, 0.3, 0.5)
PRICES = (25.0, 50.0, 100.0, 200.0)
CGRID = (2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 1e9)
SLOTCAP = None            # phase 1: every stored candidate (rank < 12) could be chosen
if C.T:                   # phase 2: the widened validation grid, and the slot caps applied in the chain
    TAUS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
    PRICES = (5.0, 10.0, 15.0, 25.0, 50.0, 100.0)
    CGRID = (6.0, 10.0, 15.0, 20.0, 30.0, 50.0, 1e9)
    _sl = json.load(open(os.path.join(C.OUT, f"slots{C.T}.json")))
    _nm = ["L1", "L2", "L3", "L4", "L5", "L6", "D1", "D2", "D3", "D4", "D5"]
    SLOTCAP = np.array([0] + [_sl[n]["slots"] for n in _nm])
    # a measurement only (coordinator, 2026-11-26): OTF_SLOTCAP_OVERRIDE="D2:8,D4:8" caps those surfaces
    for _kv in filter(None, os.environ.get("OTF_SLOTCAP_OVERRIDE", "").split(",")):
        _k, _v = _kv.split(":")
        SLOTCAP[_nm.index(_k) + 1] = int(_v)
    # phase 3: the working-point re-pick scans price 50 only (the rule is restricted to it): OTF_SCAN_PRICES="50"
    if os.environ.get("OTF_SCAN_PRICES"):
        PRICES = tuple(float(x) for x in os.environ["OTF_SCAN_PRICES"].split(","))
SEED_RANK = np.array([1, 5, 2, 7, 4, 3, 8, 6])        # PurgeDuplicate static rank by seed type (lower preferred)
MIN_SHARE = 3
NS = 12          # surfaces 1..11 (index 0 unused)


# ------------------------------------------------------------------------------------------- choices per surface
def per_surface(sd, cd, score):
    """Per seed and surface: top and second candidate (index into the candidate arrays, -1 none)."""
    n = len(sd["s_ev"])
    xi = cd["c_x_idx"]
    order = np.lexsort((cd["c_rank"], -score, xi))
    if SLOTCAP is not None:      # only the candidates inside the surface's slots
        cap = SLOTCAP[cd["x_surf"][xi].astype(np.int64)]
        order = order[(cd["c_rank"][order] < cap[order])]
    xs = xi[order]
    first = np.r_[True, xs[1:] != xs[:-1]]
    pos = np.arange(len(xs)) - np.maximum.accumulate(np.where(first, np.arange(len(xs)), 0))
    top_c = order[pos == 0]
    sec_c = order[pos == 1]
    TOP = np.full((n, NS), -1, np.int64)
    SEC = np.full((n, NS), -1, np.int64)
    sx = cd["x_seed_idx"]
    surf = cd["x_surf"].astype(np.int64)
    TOP[sx[xi[top_c]], surf[xi[top_c]]] = top_c
    SEC[sx[xi[sec_c]], surf[xi[sec_c]]] = sec_c
    return TOP, SEC


def stub_coords(cd, cidx):
    """u, v (NaN where 2S), ps of candidates cidx (-1 -> NaN)."""
    ok = cidx >= 0
    j = np.where(ok, cidx, 0)
    u = np.where(ok, cd["c_u"][j], np.nan)
    ps = np.where(ok, cd["c_ps"][j], False)
    v = np.where(ok & ps, cd["c_v"][j], np.nan)
    return u, v, ps


# ------------------------------------------------------------------------------------------- fit + options
def radius_bits_chain(sd, cd, USE, SEC, sstar, rt):
    """fittables.radius_bits for every seed: seed stubs (from sd) and the used barrel candidates (USE [n, 12], with the
    second choice on sstar when SEC is given)."""
    n = len(sd["s_ev"])
    bits = np.zeros(n, np.int64)
    ss = SEED_SURF_ARR[sd["s_seed"].astype(np.int64)]
    for k, nm in ((0, "in"), (1, "out")):
        S = ss[:, k]
        r, z = sd[f"s_r_{nm}"].astype(float), np.abs(sd[f"s_z_{nm}"].astype(float))
        rm = np.array([rt.r(int(Si), zi) if Si <= 6 else np.inf for Si, zi in zip(S, z)])
        bits |= ((S <= 6) & (r > rm)).astype(np.int64) << k
    U = USE.copy()
    if SEC is not None:
        rows = np.flatnonzero(sstar >= 0)
        U[rows, sstar[rows]] = SEC[rows, sstar[rows]]
    for S in range(1, 7):
        c = U[:, S]
        ok = c >= 0
        r = cd["c_r"][np.maximum(c, 0)].astype(float)
        z = cd["c_absz"][np.maximum(c, 0)].astype(float)
        rm = rt.r(S, z)
        bits |= (ok & (r > rm)).astype(np.int64) << (1 + S)
    return bits


SEED_SURF_ARR = np.array([[1, 2], [2, 3], [3, 4], [5, 6], [7, 8], [9, 10], [1, 7], [2, 7]])


def fit_options(sd, cd, score, TOP, SEC, tau, tab):
    """For every seed: the base fits (A: tops; B: the second on the least certain surface) with every single-surface
    skip, by subtraction. Returns dict of arrays [n, n_opt] (opt 0 = A, 1..11 = A skip surface S, 12 = B, 13..23 =
    B skip S): chi2, ndf, d [n, n_opt, 4]; plus kept / sstar."""
    n = len(sd["s_ev"])
    tsc = np.where(TOP >= 0, score[np.maximum(TOP, 0)], -1.0)
    ssc = np.where(SEC >= 0, score[np.maximum(SEC, 0)], -1.0)
    kept = tsc >= tau
    nk = kept.sum(1)
    TU, TV, TPS = stub_coords(cd, np.where(kept, TOP, -1))
    TU, TV = TU.astype(np.float32), TV.astype(np.float32)
    marg = np.where(kept & (SEC >= 0), tsc - ssc, np.inf)
    sstar = np.where(np.isfinite(marg).any(1), np.argmin(marg, 1), -1)
    NOPT = 24
    CHI = np.full((n, NOPT), np.inf, np.float32)
    NDF = np.zeros((n, NOPT), np.int16)
    D = np.zeros((n, NOPT, 4), np.float32)
    seed, t, rinv, z0 = sd["s_seed"], sd["s_t"], sd["s_rinv"], sd["s_z0"]
    w3 = 3 ** np.arange(NS)
    for base in (0, 1):
        U, V, PS = TU.copy(), TV.copy(), TPS.copy()
        valid = nk >= 2
        if base == 1:
            has = sstar >= 0
            valid &= has
            rows = np.flatnonzero(has)
            su, sv, sps = stub_coords(cd, SEC[rows, sstar[rows]])
            U[rows, sstar[rows]], V[rows, sstar[rows]], PS[rows, sstar[rows]] = su, sv, sps
        code = np.where(kept, 1 + PS.astype(np.int64), 0)
        pattern = (code * w3[None, :]).sum(1)
        del code
        if FT.RBITS:
            rbits = radius_bits_chain(sd, cd, np.where(kept, TOP, -1), SEC if base == 1 else None, sstar, tab.rt)
        _, _, eb, pb, zb = FT.key_parts(seed, t, rinv, z0, pattern)      # the table's binning (phase 3)
        idx = np.flatnonzero(valid)
        keys = np.stack([seed[idx], pattern[idx], eb[idx], pb[idx], zb[idx]] + ([rbits[idx]] if FT.RBITS else [])
                        + ([np.where(rinv[idx] > 0, 1, -1)] if FT.QBIT else []), 1)
        uk, inv = np.unique(keys, axis=0, return_inverse=True)
        inv = inv.ravel()
        neg = t[idx] < 0
        for g in range(len(uk)):
            members = idx[inv == g]
            key = tuple(int(v) for v in uk[g])
            K, P, _ = tab.get(key)
            lay, vpos, m = pattern_layout(key[1])
            cols = []
            for S, hv in lay:
                cols.append(U[members, S])
                if hv:
                    cols.append(V[members, S])
            X = np.stack(cols, 1)
            ng = neg[inv == g]
            X[np.ix_(ng, vpos)] *= -1                       # into the eta > 0 frame
            Z = X @ P
            chi2 = np.einsum("ij,ij->i", X, Z)
            Dm = X @ K.T
            off = 0 if base == 0 else 12
            CHI[members, off] = chi2
            NDF[members, off] = m
            D[members, off] = Dm
            # single-surface removals
            if m >= 3:
                pos = 0
                for S, hv in lay:
                    ids = [pos, pos + 1] if hv else [pos]
                    pos += len(ids)
                    if len(lay) < 3:            # at least 2 projected stubs must remain
                        continue
                    Pinv = np.linalg.inv(P[np.ix_(ids, ids)])
                    zr = Z[:, ids]
                    dchi = np.einsum("ij,jk,ik->i", zr, Pinv, zr)
                    corr = zr @ Pinv @ K[:, ids].T
                    CHI[members, off + S] = chi2 - dchi
                    NDF[members, off + S] = m - len(ids)
                    D[members, off + S] = Dm - corr
    # back to the track's frame: the tan lambda and z0 corrections flip for eta < 0
    negall = t < 0
    D[negall, :, 2] *= -1
    D[negall, :, 3] *= -1
    # B skipping s* is the same stubs as A skipping s*: disallow
    rows = np.flatnonzero(sstar >= 0)
    CHI[rows, 12 + sstar[rows]] = np.inf
    return {"chi2": CHI, "ndf": NDF, "d": D, "kept": kept, "sstar": sstar, "nk": nk}


def choose(F, price):
    """Lowest chi2 + price x skips (ties to the earlier option). Returns option index (-1: none)."""
    cost = F["chi2"].copy()
    skip = np.zeros(cost.shape[1])
    skip[1:12] = 1
    skip[13:24] = 1
    cost = cost + price * skip[None, :]
    best = np.argmin(cost, 1)
    ok = np.isfinite(cost[np.arange(len(best)), best])
    return np.where(ok, best, -1)


def track_stubs(sd, cd, TOP, SEC, F, opt):
    """Stub rows [n, 13] of the chosen option (seed inner, outer, then surfaces 1..11; -1 none), and n projected."""
    n = len(opt)
    R = np.full((n, 13), -1, np.int64)
    R[:, 0], R[:, 1] = sd["s_inner"], sd["s_outer"]
    kept = F["kept"]
    use = np.where(kept, TOP, -1)
    base_b = opt >= 12
    rows = np.flatnonzero(base_b & (F["sstar"] >= 0))
    use[rows, F["sstar"][rows]] = SEC[rows, F["sstar"][rows]]
    skip_s = np.where(opt >= 12, opt - 12, opt)
    rr = np.flatnonzero((skip_s >= 1) & (skip_s <= 11))
    use[rr, skip_s[rr]] = -1
    use[opt < 0] = -1
    ok = use >= 0
    R[:, 2:] = np.where(ok[:, 1:], cd["c_row"][np.maximum(use[:, 1:], 0)], -1)
    return R, ok[:, 1:].sum(1)


# ------------------------------------------------------------------------------------------- truth and metrics
class Truth:
    """Per event: stub credits; prompt particles; the hybrid's tracks with their particle."""

    def __init__(self, sample, fnum, sd, hybrid_params=False):
        import uproot
        t = uproot.open(C.nano_path(sample, fnum))["Events"]
        br = ["L1TOTStub_tpIdxInner", "L1TOTStub_tpIdxOuter"]
        if hybrid_params:
            br += ["L1TTrack_rInv", "L1TTrack_phi", "L1TTrack_tanL", "L1TTrack_z0", "L1TTrack_nStubs"]
        a = t.arrays(br, library="np")
        self.ci = [np.asarray(x, np.int64) for x in a["L1TOTStub_tpIdxInner"]]
        self.co = [np.asarray(x, np.int64) for x in a["L1TOTStub_tpIdxOuter"]]
        if hybrid_params:
            self.hp = [np.column_stack([a["L1TTrack_rInv"][i], a["L1TTrack_phi"][i], a["L1TTrack_tanL"][i],
                                        a["L1TTrack_z0"][i]]) for i in range(len(self.ci))]
        self.nev = len(self.ci)
        from seeds_report import prompt_mask
        pm = prompt_mask(sd, True)
        self.pm_nostub = prompt_mask(sd, False)
        self.pm = pm
        self.pkey = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
        self.sd = sd
        hk = (sd["h_ev"].astype(np.int64) << 32) | np.where(sd["h_tp"] >= 0, sd["h_tp"], 0).astype(np.int64)
        self.h_key = np.where(sd["h_tp"] >= 0, hk, -1)


def match(T, ev, R):
    """Particle of each track (stub rows R [n, 13], -1 padded), nano-only associator."""
    out = np.full(len(R), -1, np.int64)
    for i in range(len(R)):
        rows = R[i][R[i] >= 0]
        out[i] = C.track_tp(T.ci[ev[i]], T.co[ev[i]], rows)
    return out


def dr_and_sector(sd, R, ok, params, chi2ndf, nstub):
    """Nonant rule (phi at r = 55 cm inside the nonant +- pi/9) then greedy duplicate removal per nonant-event:
    sorted by seed rank, more stubs, lower chi2/ndf; dropped if sharing >= 3 stubs with a kept track."""
    sec = sd["s_sector"]
    phi55 = G.phi_at_r(55.0, params[:, 1], params[:, 0])
    insec = np.abs(G.wrap(phi55 - 2 * np.pi * sec / 9)) <= np.pi / 9
    cand = np.flatnonzero(ok & insec)
    keep = np.zeros(len(ok), bool)
    ne = sd["s_ev"][cand].astype(np.int64) * 9 + sec[cand]
    order = np.lexsort((chi2ndf[cand], -nstub[cand], SEED_RANK[sd["s_seed"][cand]], ne))
    cand, ne = cand[order], ne[order]
    starts = np.r_[0, np.flatnonzero(ne[1:] != ne[:-1]) + 1, len(cand)]
    for a, b in zip(starts[:-1], starts[1:]):
        idx = cand[a:b]
        rows = R[idx]
        kept_rows = []
        for i, rw in zip(idx, rows):
            s = set(int(x) for x in rw if x >= 0)
            if any(len(s & k) >= MIN_SHARE for k in kept_rows):
                continue
            kept_rows.append(s)
            keep[i] = True
    return keep


def metrics(T, sd, ev, tp_of, nev):
    """Efficiency (prompt particles found), fakes and duplicates per event, for one set of output tracks."""
    pk = T.pkey[T.pm]
    found = np.unique((ev[tp_of >= 0].astype(np.int64) << 32) | tp_of[tp_of >= 0])
    eff = float(np.isin(pk, found).mean())
    fakes = float(np.sum(tp_of < 0) / nev)
    keys = (ev[tp_of >= 0].astype(np.int64) << 32) | tp_of[tp_of >= 0]
    _, cnt = np.unique(keys, return_counts=True)
    dups = float(np.sum(cnt - 1) / nev)
    return {"eff": eff, "fakes_per_event": fakes, "dups_per_event": dups, "tracks_per_event": len(tp_of) / nev}


def hybrid_metrics(T, sd, nev):
    hk = T.h_key
    ht = np.where(hk >= 0, sd["h_tp"], -1)
    return metrics(T, sd, sd["h_ev"], ht, nev)


# ------------------------------------------------------------------------------------------- drivers
def load_inputs(sample, fnum, ntrees, inmem):
    sd = dict(np.load(os.path.join(C.OUT, f"{C.SEEDS}_{sample}_f{fnum:02d}.npz")))
    if inmem:
        import cands as CA
        import rankers as RK
        cd = CA.build(sample, fnum)
        X, S, _, _, _ = RK.features(sample, fnum, cd=cd, sd=sd)
        scores = {nt: RK.score_arrays(X, S, nt) for nt in (ntrees if isinstance(ntrees, tuple) else (ntrees,))}
        del X
    else:
        cd = dict(np.load(os.path.join(C.OUT, f"{C.CANDS}_{sample}_f{fnum:02d}.npz")))
        nts = ntrees if isinstance(ntrees, tuple) else (ntrees,)
        scores = {nt: np.load(os.path.join(C.OUT, f"{C.SCORE}_n{nt}_{sample}_f{fnum:02d}.npy")) for nt in nts}
    if os.environ.get("OTF_FIT_RBITS") == "1" or "_rb" in os.environ.get("OTF_FIT_TAG", ""):
        # phase 3, deviation 20: the seed stubs' radius and |z| for the radius bits of the coefficient key
        import uproot
        t = uproot.open(C.nano_path(sample, fnum))["Events"]
        a = t.arrays(["L1TOTStub_r", "L1TOTStub_z"], library="np")
        ev = sd["s_ev"].astype(np.int64)
        for nm, rowk in (("in", "s_inner"), ("out", "s_outer")):
            sd[f"s_r_{nm}"] = np.array([a["L1TOTStub_r"][e][q] for e, q in zip(ev, sd[rowk])], np.float32)
            sd[f"s_z_{nm}"] = np.array([a["L1TOTStub_z"][e][q] for e, q in zip(ev, sd[rowk])], np.float32)
    return sd, cd, scores


def run_config(sd, cd, score, TOP, SEC, tau, price, tab, F=None):
    F = F if F is not None else fit_options(sd, cd, score, TOP, SEC, tau, tab)
    opt = choose(F, price)
    R, nproj = track_stubs(sd, cd, TOP, SEC, F, opt)
    n = len(opt)
    o = np.maximum(opt, 0)
    chi2 = F["chi2"][np.arange(n), o]
    ndf = F["ndf"][np.arange(n), o]
    d = F["d"][np.arange(n), o]
    p0 = np.column_stack([sd["s_rinv"], sd["s_phi0"], sd["s_t"], sd["s_z0"]])
    params = p0 + d
    params[:, 1] = G.wrap(params[:, 1])
    params = FT.field_correct(params, sd["s_seed"].astype(np.int64), tab.fcorr)     # phase 3, M3 (None: unchanged)
    ok = (opt >= 0) & (nproj >= 2)
    return F, opt, R, nproj, chi2, ndf, params, ok


def scan(sample, fnum, ntrees):
    sd, cd, scores = load_inputs(sample, fnum, ntrees, False)
    tab = FT.Table()
    T = Truth(sample, fnum, sd)
    nev = T.nev
    res = {"hybrid": hybrid_metrics(T, sd, nev), "grid": []}
    print("hybrid", res["hybrid"], flush=True)
    score = scores[ntrees]
    TOP, SEC = per_surface(sd, cd, score)
    t0 = time.time()
    import gc
    F = None
    for tau in TAUS:
        F = None                        # free the previous threshold's options first (memory under the guard)
        gc.collect()
        F = fit_options(sd, cd, score, TOP, SEC, tau, tab)
        for price in PRICES:
            F, opt, R, nproj, chi2, ndf, params, ok = run_config(sd, cd, score, TOP, SEC, tau, price, tab, F)
            cn = chi2 / np.maximum(ndf, 1)
            nst = nproj + 2
            for Cc in CGRID:
                acc = ok & (cn < Cc)
                keep = dr_and_sector(sd, R, acc, params, cn, nst)
                idx = np.flatnonzero(keep)
                tp_of = match(T, sd["s_ev"][idx], R[idx])
                m = metrics(T, sd, sd["s_ev"][idx], tp_of, nev)
                m.update(tau=tau, price=price, C=Cc)
                res["grid"].append(m)
                print(f"tau {tau} price {price} C {Cc}: {m}  ({time.time() - t0:.0f} s; table sets "
                      f"{tab.n_table}, model sets {tab.n_model})", flush=True)
    # phase 3: a variant table's scan is named by its table and final tags (both empty for phases 1-2)
    json.dump(res, open(os.path.join(C.OUT, f"scan_n{ntrees}{C.T}{FT.FIT_TAG}{C.FINALTAG}_{sample}_f{fnum:02d}.json"),
                        "w"), indent=1)


def final(sample, fnum, ntrees, tau, price, Cc, inmem):
    sd, cd, scores = load_inputs(sample, fnum, ntrees, inmem)
    tab = FT.Table()
    T = Truth(sample, fnum, sd, hybrid_params=True)
    nev = T.nev
    out = {}
    for nt, score in scores.items():
        TOP, SEC = per_surface(sd, cd, score)
        F, opt, R, nproj, chi2, ndf, params, ok = run_config(sd, cd, score, TOP, SEC, tau, price, tab)
        cn = chi2 / np.maximum(ndf, 1)
        acc = ok & (cn < Cc)
        keep = dr_and_sector(sd, R, acc, params, cn, nproj + 2)
        idx = np.flatnonzero(keep)
        tp_of = match(T, sd["s_ev"][idx], R[idx])
        m = metrics(T, sd, sd["s_ev"][idx], tp_of, nev)
        print(f"n{nt}: {m}", flush=True)
        out[f"n{nt}_ev"] = sd["s_ev"][idx]
        out[f"n{nt}_tp"] = tp_of
        out[f"n{nt}_params"] = params[idx]
        out[f"n{nt}_seed"] = sd["s_seed"][idx]
        out[f"n{nt}_seedparams"] = np.column_stack([sd["s_rinv"], sd["s_phi0"], sd["s_t"], sd["s_z0"]])[idx]
        out[f"n{nt}_nstub"] = nproj[idx] + 2
        out[f"n{nt}_chi2ndf"] = cn[idx]
        out[f"n{nt}_opt"] = opt[idx]
        # stage-level counts for the hardware estimate
        out[f"n{nt}_n_seeds_with_track_before_dr"] = np.array([acc.sum()])
        valid = F["nk"] >= 2
        out[f"n{nt}_ndf_hist"] = np.bincount(F["ndf"][valid, 0], minlength=24)
        out[f"n{nt}_nk_hist"] = np.bincount(F["nk"], minlength=12)
        ne = sd["s_ev"].astype(np.int64) * 9 + sd["s_sector"]
        out[f"n{nt}_acc_per_nonant"] = np.bincount(ne[acc], minlength=nev * 9)
        out[f"n{nt}_out_per_nonant"] = np.bincount(ne[keep], minlength=nev * 9)
        out[f"n{nt}_valid_per_nonant"] = np.bincount(ne[valid], minlength=nev * 9)
        out[f"n{nt}_sets_table"] = np.array([tab.n_table, tab.n_model])
    # hybrid tracks
    hp = np.concatenate([T.hp[e] for e in range(nev)])
    hev = np.concatenate([np.full(len(T.hp[e]), e) for e in range(nev)])
    out["h_ev"], out["h_params"] = hev, hp
    out["h_tp"] = np.where(T.h_key >= 0, sd["h_tp"], -1) if len(sd["h_ev"]) == len(hev) else None
    if out["h_tp"] is None:
        raise RuntimeError("hybrid track count mismatch between stage 1 and the nano")
    out["p_key"], out["p_prompt"], out["p_prompt_nostub"] = T.pkey, T.pm, T.pm_nostub
    for k in ("p_pt", "p_eta", "p_phi0", "p_z0", "p_charge", "p_evt", "p_ev"):
        out[k] = sd[k]
    out["nev"] = np.array([nev])
    out["cfg"] = np.array([tau, price, Cc])
    tag = "_".join(f"n{nt}" for nt in scores)
    p = os.path.join(C.OUT, f"{C.FINAL}_{tag}_{sample}_f{fnum:02d}.npz")
    np.savez_compressed(p, **out)
    print("wrote", p, os.path.getsize(p) / 1e6, "MB", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "scan":
        scan(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif mode == "final":
        nts = tuple(int(x) for x in sys.argv[4].split(","))
        final(sys.argv[2], int(sys.argv[3]), nts, float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]),
              "--inmem" in sys.argv)
