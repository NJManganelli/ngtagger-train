"""The adopted BR-GBL chain (doc-archive/br-gbl/ALGORITHM.md; build plan: SKIPS_IN_THE_FIT.md, section BUILD), as the new
reference tracks_BRGBL. Detector scenario AAAA, input tracks _OT, output tracks _BRGBL.

Stages 1-3 as the reported chain (stored outer selection; step 1 recomputed with the step-1 table and checked against
the stored step-1 files). Stage 4, the outer check, by subtraction from the step-1 fit: the larger removal chi2 of the
outer clusters strictly above 25 removes that cluster for the projection (2 -> 1: the narrowed-window values for 1;
1 -> 0: the OT track, the OT-only window, and the step-1 chi2 input -1 as trained). Stage 5: the inner candidates rebuilt
from the nano clusters with that projection. Stage 6: the stored inner forests. Stage 7: four base fits, the chi2 of
the 27 combinations (outer top or skip, never both, x inner top, second or skip) by subtraction, cost = chi2 + 100 x
(skips by choice), ties to the earlier combination, the winner's parameters by subtraction.
The open check runs beside it: stage 4 by the explicit step-1 refit without that surface (check files only).
Nothing is retrained; truth (truth, own) only for targets and evaluation.

  python -B adopted_chain.py [--files ttbar:9,htt:5]
-> OUTB/chain/AAAA_none_rkmx_out_d3_n50c_adopted/<sample>_f<NN>.npz (brgbl_chain.one_file's keys; kept_comb 0-26 =
   9 x outer combination + inner combination; nskip = outer + inner skips by choice; extra keys check_fired,
   check_surface, nouter_proj, chi2_proj), and /Volumes/WDMac/smartpixels_scratch/br_gbl_skips/build/check_<file>.npz.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import resource

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/track_mva_shared_network"))
import brgbl_chain as BC      # noqa: E402  (sets DRB_SPLIT=mixed, the thread limits and the study path)

import numpy as np            # noqa: E402
import uproot                 # noqa: E402
import xgboost as xgb         # noqa: E402

import drb                    # noqa: E402
import fitc                   # noqa: E402
import fu2                    # noqa: E402
import fu3                    # noqa: E402
import partb                  # noqa: E402
import rank                   # noqa: E402
import window_occupancy as WO  # noqa: E402
from drb import FC            # noqa: E402
from fu2b import PT4          # noqa: E402
from fu2c import SPLIT_R, with_code   # noqa: E402

R0 = "rkmx_out_d3_n50c"
TAG = R0 + "_adopted"
OD = os.path.join(BC.OUTB, "chain", f"AAAA_none_{TAG}")
CHECKD = "/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/build"
THR, PRICE, OUTER_CUT = partb.THR, 100.0, 25.0
INNER, OUTER = partb.INNER, partb.OUTER
SLOTD = dict(zip(INNER, [8, 4, 8, 4]))
OUT_COMB = ["00", "02", "20"]                                   # outer pair: (top, top), (top, skip), (skip, top)
IN_COMB = [f"p{x}{y}" for x in range(3) for y in range(3)]      # inner pair: top, second, skip on each
BASES = ["p00", "p01", "p10", "p11"]
PHI_SORT = "quicksort"                 # the cluster store's phi sort; "stable" (ties in cluster-table order) from the line "port"


# ---------------------------------------------------------------------------------------------- model and tables
def build():
    """brgbl_chain.build (model, final ladder-bit table with its covariance pass) plus the step-1 table, from the
    training files only, exactly as partb.step1_gbl and combi.tables build it."""
    files = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
    assert not any(BC.forbidden(s, f) for s, f in files)
    tr = fu2.load(files)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])]
                     for s in range(4)])
    T = BC.CovTable(PT4, M, rmed, True)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)},
                    tr["truth|R"][mt], tr["truth|Z"][mt])
    del tr
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add_fix)
    T1 = fu3.FullTable(PT4, M, rmed, True)
    A = {k: trm[f"truth|{k}"].copy() for k in "UVRZ"}
    for k in A:
        A[k][:, INNER] = np.nan
    M.estimate(with_code(trm, A["R"], A["Z"]), A["U"], A["V"], A["R"], A["Z"], cb=T1.add)
    info = {"training_files": files, "training_tracks_matched": int(mt.sum()),
            "final sets from training": sum(1 for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20),
            "step-1 sets from training": sum(1 for k, v in T1.sum.items() if k[1] >= 0 and v[0] >= 20),
            "ladder_radii_cm": rmed.tolist()}
    del trm, A
    return M, T, T1, rmed, info


# ---------------------------------------------------------------------------------------------- the subtraction
def pairs_of(S):
    so = [s for s in OUTER if s in S][:2]
    si = [s for s in INNER if s in S][:2]
    return (so + [-1, -1])[:2] + (si + [-1, -1])[:2]


class Rec:
    """Wraps a coefficient table; returns its K and P unchanged and records per track the removal by subtraction of
    every subset of the pair surfaces (bits: 1, 2 the outer pair, 4, 8 the inner pair): dchi [n, 16], dd [n, 16, 5].
    ids carry the track index in column 6."""

    def __init__(self, T, U, V, n, masks=range(1, 16)):
        self.T, self.U, self.V, self.masks = T, U, V, list(masks)
        self.dchi, self.dd = np.zeros((n, 16)), np.zeros((n, 16, 5))
        self.pair = np.full((n, 4), -1, np.int8)

    def __call__(self, ids, pat, S, K, Pinv):
        Kt, Pt = self.T(ids, pat, S, K, Pinv)
        rows = ids[:, 6].astype(np.int64)
        x = np.column_stack([np.nan_to_num(A[rows, s]) for s in S for A in (self.U, self.V)])
        pr = pairs_of(S)
        pos = {s: i for i, s in enumerate(S)}
        self.pair[rows] = pr
        z = np.einsum("nij,nj->ni", Pt, x)
        for mask in self.masks:
            surf = [pr[b] for b in range(4) if mask >> b & 1 and pr[b] >= 0]
            if not surf:
                continue
            idx = [2 * pos[s] + c for s in surf for c in (0, 1)]
            zR = z[:, idx]
            w = np.linalg.solve(Pt[:, idx][:, :, idx], zR[..., None])[..., 0]
            self.dchi[rows, mask] = (zR * w).sum(1)
            self.dd[rows, mask] = np.einsum("nim,nm->ni", Kt[:, :, idx], w)
        return Kt, Pt


def fit_rec(M, D, U, V, R_, Z, table, masks=range(1, 16)):
    n = len(U)
    E = with_code(D, R_, Z)
    E["ids"] = np.column_stack([E["ids"], np.arange(n)])
    rec = Rec(table, U, V, n, masks)
    d, chi2, nc = M.estimate(E, U, V, R_, Z, table=rec)
    return d, chi2, nc, rec


# ---------------------------------------------------------------------------------------------- stage 5: candidates
def recand(sample, f, par, nouter, chi2s, W, t_ot):
    """The inner candidates for the projection `par` (combi.recand's code): the narrowed-window table by the number of
    outer clusters (the OT-only 98 % window for 0), the nearest 8 / 4 / 8 / 4 slots, the differences against the
    projection (ranking) and against the OT helix (fit)."""
    O = {k: [] for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own", "cidx")}
    T = {k: [] for k in ("cross2", "nwin2")}
    n0 = 0
    for cl, tr, ttp, hit in partb.events(sample, f, None):
        nt = len(ttp)
        t1 = partb.helix1(tr, par[n0:n0 + nt])
        nout = nouter[n0:n0 + nt].astype(int)
        aeta = np.abs(WO.eta_of(tr))
        cross2, nwin2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), np.int16)
        for si in INNER:
            s = drb.SURF[si]
            ok, rref = WO.crossing(s, t1)
            Wu, Wv = partb.win(W, drb.NAME[s], tr["pt"], aeta, nout)
            ok = ok & np.isfinite(Wu) & np.isfinite(Wv)
            tt = np.flatnonzero(ok)
            cross2[tt, si] = True
            cm = np.flatnonzero(cl["surface"] == s)
            if not len(tt) or not len(cm):
                continue
            o = np.argsort(cl["globalPhi"][cm], kind=PHI_SORT)
            idx = cm[o]
            ph = cl["globalPhi"][idx]
            ph3, idx3 = np.concatenate([ph - 2 * np.pi, ph, ph + 2 * np.pi]), np.concatenate([idx, idx, idx])
            phiref = FC.phi_at_r(rref[tt], t1["phi"][tt], t1["d0"][tt], t1["rInv"][tt])
            dphi = Wu[tt] / np.maximum(rref[tt] - 1.0, 1.0) + 0.02
            lo, hi = np.searchsorted(ph3, phiref - dphi), np.searchsorted(ph3, phiref + dphi)
            n = hi - lo
            k = np.repeat(np.arange(len(tt)), n)
            pos = np.repeat(lo, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
            ci, ti = idx3[pos], tt[k]
            r, phc, z = cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci]
            u, v = WO.residuals(s, r, phc, z, t1, ti)
            inside = (np.abs(u) < Wu[ti]) & (np.abs(v) < Wv[ti])
            ci, ti, u, v, r, phc, z = (x[inside] for x in (ci, ti, u, v, r, phc, z))
            if not len(ci):
                continue
            np.add.at(nwin2[:, si], ti, 1)
            uo, vo = WO.residuals(s, r, phc, z, tr, ti)
            dct = np.clip(cl["globalClusterCotTheta"][ci] - t1["tanL"][ti], -50, 50)
            dph = FC.wrap(cl["globalClusterPhi"][ci] - FC.dir_phi_at_r(r, t1["phi"][ti], t1["rInv"][ti]))
            own = (ttp[ti] >= 0) & (cl["tpIdx"][ci] == ttp[ti])                    # TRUTH label, evaluation only
            od = np.lexsort((np.hypot(u / Wu[ti], v / Wv[ti]), ti))
            tio = ti[od]
            start = np.r_[0, np.flatnonzero(np.diff(tio)) + 1]
            rk = np.arange(len(tio)) - np.repeat(start, np.diff(np.r_[start, len(tio)]))
            keep = rk < SLOTD[si]
            od, tio, rk = od[keep], tio[keep], rk[keep]
            O["trk"].append((tio + n0).astype(np.int32))
            O["sidx"].append(np.full(len(tio), si, np.int8))
            O["rank"].append(rk.astype(np.int16))
            O["feat"].append(np.column_stack([u[od], v[od], dct[od], dph[od]]).astype(np.float32))
            O["fot"].append(np.column_stack([uo[od], vo[od]]).astype(np.float32))
            O["rz"].append(np.column_stack([r[od], z[od]]).astype(np.float32))
            O["own"].append(own[od])
            O["cidx"].append(ci[od].astype(np.int32))                             # cluster-table index in the event
        T["cross2"].append(cross2)
        T["nwin2"].append(nwin2)
        n0 += nt
    out = {k: np.concatenate(v) for k, v in O.items()}
    od = np.lexsort((out["rank"], out["sidx"], out["trk"]))
    out = {k: v[od] for k, v in out.items()}
    out.update({k: np.concatenate(v) for k, v in T.items()})
    out["t_ot"] = t_ot
    out["t_step"] = np.column_stack([par - t_ot[:, fitc.OT_COL], nouter, chi2s]).astype(np.float32)
    return out


def inner_choices(X, models, nt):
    """Stage 6: scores, top and second per inner surface -> per surface arrays (n, 8): U, V (against the OT helix),
    R, Z, own, angle differences (n, 8, 2; against the projection), score, cluster-table index C (NaN: none); for top
    (1) and second (2)."""
    sp = np.full(len(X["trk"]), -1.0, np.float32)
    for si in INNER:
        k = np.flatnonzero(X["sidx"] == si)
        if len(k):
            sp[k] = models[si].inplace_predict(partb.feats2(X, k))
    X["score"] = sp
    i1, i2, q1, q2 = rank.top2({"trk": X["trk"], "sidx": X["sidx"], "t_ot": X["t_ot"]}, sp)
    out = {}
    for pre, idx, q in (("1", i1, q1), ("2", i2, q2)):
        ok = idx >= 0
        j = np.maximum(idx, 0)
        A = {k: np.full((nt, 8), np.nan) for k in "UVRZC"}
        Oa = np.zeros((nt, 8), bool)
        G = np.full((nt, 8, 2), np.nan)
        S = np.full((nt, 8), np.nan)
        for si in INNER:
            w = ok[:, si]
            jj = j[:, si]
            A["U"][:, si] = np.where(w, X["fot"][jj, 0], np.nan)
            A["V"][:, si] = np.where(w, X["fot"][jj, 1], np.nan)
            A["R"][:, si] = np.where(w, X["rz"][jj, 0], np.nan)
            A["Z"][:, si] = np.where(w, X["rz"][jj, 1], np.nan)
            A["C"][:, si] = np.where(w, X["cidx"][jj], np.nan)
            Oa[:, si] = w & X["own"][jj]
            G[:, si] = np.where(w[:, None], X["feat"][jj, 2:4], np.nan)
            S[:, si] = np.where(w, q[:, si], np.nan)
        out[pre] = {**A, "O": Oa, "G": G, "S": S}
    return out


def slot_lists(X, rows):
    """{(track, surface): ((r, z), ...)} of the slot candidates, for the tracks in `rows` (the open check)."""
    sel = np.isin(X["trk"], rows)
    d = {}
    for t, s, r, z in zip(X["trk"][sel].tolist(), X["sidx"][sel].tolist(), X["rz"][sel, 0].tolist(), X["rz"][sel, 1].tolist()):
        d.setdefault((t, s), []).append((round(r, 4), round(z, 4)))
    return d


# ---------------------------------------------------------------------------------------------- stage 7
class Combinations:
    """The 27 combinations (pick order: outer 00, 02, 20 x inner p00 ... p22). Oc: today's outer arrays (U, V, R, Z, O,
    G, S; outer columns); Ic: inner top and second. Arrays are made on demand (memory)."""

    KEYS = ("U", "V", "R", "Z", "O", "G", "S", "C")                 # C (cluster-table index) where both sides carry it

    def __init__(self, Oc, Ic):
        keys = [k for k in self.KEYS if k in Oc and k in Ic["1"]]
        top = {k: Ic["1"][k].copy() for k in keys}
        drop = ~(Ic["1"]["S"] >= THR)
        for k in keys:
            if k == "O":
                top[k][drop] = False
            else:
                top[k][drop] = np.nan
        for k in keys:                                               # outer columns: today's outer top choice
            top[k][:, OUTER] = Oc[k][:, OUTER]
        self.top, self.sec, self.n = top, Ic["2"], len(top["U"])
        used_i = np.isfinite(top["U"][:, INNER])
        oi = np.argsort(~used_i, axis=1, kind="stable")[:, :2]
        self.has_i, self.surf_i = np.take_along_axis(used_i, oi, 1), np.array(INNER)[oi]
        used_o = np.isfinite(top["U"][:, OUTER])
        oo = np.argsort(~used_o, axis=1, kind="stable")[:, :2]
        self.has_o, self.surf_o = np.take_along_axis(used_o, oo, 1), np.array(OUTER)[oo]
        self.list = [(o, fi) for o in OUT_COMB for fi in IN_COMB]

    def skips(self, o, fi):
        nsk_o = sum(self.has_o[:, j].astype(np.int8) for j, opt in ((0, o[0]), (1, o[1])) if opt == "2")
        nsk_i = sum(self.has_i[:, j].astype(np.int8) for j, opt in ((0, fi[1]), (1, fi[2])) if opt == "2")
        z = np.zeros(self.n, np.int8)
        return (nsk_o if not isinstance(nsk_o, int) else z), (nsk_i if not isinstance(nsk_i, int) else z)

    def arrays(self, o, fi, rows=None):
        rows = np.arange(self.n) if rows is None else rows
        A = {k: v[rows].copy() for k, v in self.top.items()}
        loc = np.arange(len(rows))
        for jj, opt in ((0, int(fi[1])), (1, int(fi[2]))):
            sj = self.surf_i[rows, jj]
            if opt == 1:
                w = self.has_i[rows, jj] & np.isfinite(self.sec["U"][rows, sj])
                for k in A:
                    A[k][loc[w], sj[w]] = self.sec[k][rows[w], sj[w]]
            elif opt == 2:
                w = self.has_i[rows, jj]
                for k in A:
                    A[k][loc[w], sj[w]] = False if k == "O" else np.nan
        for jj, opt in ((0, int(o[0])), (1, int(o[1]))):
            if opt == 2:
                sj = self.surf_o[rows, jj]
                w = self.has_o[rows, jj]
                for k in A:
                    A[k][loc[w], sj[w]] = False if k == "O" else np.nan
        return A


def mask_of(o, fi):
    return (o[0] == "2") * 1 + (o[1] == "2") * 2 + (fi[1] == "2") * 4 + (fi[2] == "2") * 8


def base_of(fi):
    return "p" + fi[1].replace("2", "0") + fi[2].replace("2", "0")


def final_fit(M, T, D, C):
    """Four base fits through the recorder; each combination's chi2 by subtraction and its cost; the pick (strictly
    lower replaces: ties to the earlier); the winner's parameters by subtraction from its base fit."""
    n = C.n
    base = {}
    for fi in BASES:
        A = C.arrays("00", fi)
        d, chi2, nc, rec = fit_rec(M, D, A["U"], A["V"], A["R"], A["Z"], T)
        base[fi] = (d, np.where(np.isfinite(chi2), chi2, 0.0), rec.dchi, rec.dd)
        del A, rec
    best_cost = np.full(n, np.inf)
    best = np.zeros(n, np.int16)
    for k, (o, fi) in enumerate(C.list):
        d, chi2, dchi, dd = base[base_of(fi)]
        nsk_o, nsk_i = C.skips(o, fi)
        cost = chi2 - dchi[:, mask_of(o, fi)] + PRICE * (nsk_o + nsk_i)
        b = cost < best_cost
        best_cost[b], best[b] = cost[b], k
    d_k, chi_k = np.zeros((n, 5)), np.zeros(n)
    kept = {key: np.empty_like(v) for key, v in C.top.items()}
    nsk = np.zeros(n, np.int8)
    for k, (o, fi) in enumerate(C.list):
        w = np.flatnonzero(best == k)
        if not len(w):
            continue
        d, chi2, dchi, dd = base[base_of(fi)]
        m_ = mask_of(o, fi)
        d_k[w] = d[w] - dd[w, m_]                                  # the winner's parameters only
        chi_k[w] = chi2[w] - dchi[w, m_]
        A = C.arrays(o, fi, w)
        for key in kept:
            kept[key][w] = A[key]
        nsk_o, nsk_i = C.skips(o, fi)
        nsk[w] = nsk_o[w] + nsk_i[w]
    return d_k, chi_k, best, kept, nsk


# ---------------------------------------------------------------------------------------------- per file
def outer_top(D, c, s_):
    """Today's outer top choice (score at least 0.1) as per-surface arrays (outer columns only)."""
    n = len(D["ot"])
    out = {k: np.full((n, 8), np.nan) for k in ("U", "V", "R", "Z", "S")}
    out["O"] = np.zeros((n, 8), bool)
    out["G"] = np.full((n, 8, 2), np.nan)
    i1, q1 = s_["i1"], s_["s1"]
    for si in OUTER:
        w = (i1[:, si] >= 0) & (q1[:, si] >= THR)
        j = np.maximum(i1[:, si], 0)
        out["U"][:, si] = np.where(w, D[f"{R0}|U"][:, si], np.nan)
        out["V"][:, si] = np.where(w, D[f"{R0}|V"][:, si], np.nan)
        out["R"][:, si] = np.where(w, D[f"{R0}|R"][:, si], np.nan)
        out["Z"][:, si] = np.where(w, c["rz"][j, 1], np.nan)
        out["O"][:, si] = w & D[f"{R0}|O"][:, si]
        out["G"][:, si] = np.where(w[:, None], c["feat"][j, 2:4], np.nan)
        out["S"][:, si] = np.where(w, q1[:, si], np.nan)
    return out


def stage4(M, T1, D, Oc):
    """Step 1 recomputed (recorder on the step-1 set), the removal chi2 of each outer cluster, and the two projections:
    by subtraction (adopted) and by the explicit refit without that surface (the open check)."""
    U, V, R_, Z = (Oc[k].copy() for k in "UVRZ")
    d1, c1, nc1, r1 = fit_rec(M, D, U, V, R_, Z, T1, masks=(1, 2))
    nout = (nc1 // 2).astype(np.int8)
    chi1 = np.where(nc1 > 0, c1, -1.0)
    stat = np.where(r1.pair[:, :2] >= 0, r1.dchi[:, 1:3], -1.0)
    j = np.argmax(stat, axis=1)                                     # ties: the first pair surface
    fired = stat.max(1) > OUTER_CUT
    rows = np.arange(len(j))
    surf = np.where(fired, r1.pair[rows, j], -1).astype(np.int8)
    mask = 1 << j
    sub = {"d": d1.copy(), "chi": chi1.copy(), "n": nout.copy()}
    sub["d"][fired] = d1[fired] - r1.dd[rows[fired], mask[fired]]
    sub["chi"][fired] = c1[fired] - r1.dchi[rows[fired], mask[fired]]
    sub["n"][fired] = nout[fired] - 1
    zero = fired & (sub["n"] == 0)
    sub["d"][zero], sub["chi"][zero] = 0.0, -1.0                   # 1 -> 0: the OT track, chi2 input -1 (as trained)
    exp = {"d": d1.copy(), "chi": chi1.copy(), "n": nout.copy()}
    if fired.any():
        f_ = np.flatnonzero(fired)
        Ue, Ve, Re, Ze = (A[f_].copy() for A in (U, V, R_, Z))
        Ue[np.arange(len(f_)), surf[f_]] = np.nan
        for A in (Ve, Re, Ze):
            A[np.arange(len(f_)), surf[f_]] = np.nan
        Ds = {k: D[k][f_] for k in ("ot", "ids", "truth", "covdiag") if k in D}
        de, ce, nce = M.estimate(with_code(Ds, Re, Ze), Ue, Ve, Re, Ze, table=T1)
        exp["d"][f_] = de
        exp["chi"][f_] = np.where(nce > 0, np.nan_to_num(ce, nan=-1.0), -1.0)
        exp["n"][f_] = (nce // 2).astype(np.int8)
    return d1, chi1, nout, stat, fired, surf, sub, exp


def one_variant(sample, f, M, T, D, Oc, proj, models, W, tab, keep_lists=None):
    n = len(D["ot"])
    par = D["ot"] + proj["d"]
    X = recand(sample, f, par, proj["n"], proj["chi"], W, tab["ot"])
    lists = slot_lists(X, keep_lists) if keep_lists is not None else None
    Ic = inner_choices(X, models, n)
    cross2, nwin2 = X["cross2"], X["nwin2"]
    del X
    C = Combinations(Oc, Ic)
    d, chi, best, kept, nsk = final_fit(M, T, D, C)
    del C
    return {"par": par, "Ic": Ic, "d": d, "chi": chi, "best": best, "kept": kept, "nsk": nsk,
            "cross2": cross2, "nwin2": nwin2, "lists": lists}


def outputs(sample, f, M, T, D, tab, v, s1a, s2a, det, extra):
    """Today's tracks_BRGBL layout (brgbl_chain.one_file) for the adopted chain's kept combination."""
    n = len(D["ot"])
    K = v["kept"]
    U, V, Rr, Z = K["U"], K["V"], K["R"], K["Z"]
    d2 = v["d"]
    Dc = with_code(D, Rr, Z)
    Dc["ids"] = np.column_stack([Dc["ids"], np.arange(n)])
    sig_fix, var_tab, cxx_tab = np.full((n, 5), np.nan), np.full((n, 5), np.nan), np.full((n, 8, 2), np.nan)

    def rec(ids, S, Kk, Pinv):                                     # the kept pattern's own set (declared approximation)
        rows = ids[:, 6].astype(int)
        Ce, Cxx, Cpx = BC.post_cov(ids, Kk, Pinv, M.AB)
        pat = sum(1 << s_ for s_ in S)
        Kt, Pt = T(ids[:, :6], pat, S, Kk, Pinv)
        sig_fix[rows] = np.sqrt(np.clip(np.einsum("nii->ni", BC.fix_cov(Ce, Cxx, Cpx, Kt)), 0, None))
        cx = np.einsum("nii->ni", np.linalg.inv(Pt))
        for a_, s_ in enumerate(S):
            cxx_tab[rows, s_, 0], cxx_tab[rows, s_, 1] = cx[:, 2 * a_], cx[:, 2 * a_ + 1]
        eb = np.minimum((np.abs(ids[:, 4]) / 0.1).astype(int), 25)
        pb = np.clip(np.searchsorted(PT4, ids[:, 3], side="right") - 1, 0, len(PT4) - 1)
        kk = (eb + 100 * ids[:, 5].astype(int)) * 10 + pb
        for u in np.unique(kk):
            j = kk == u
            var_tab[rows[j]] = T.entry_var(int(u // 10), int(u % 10), pat)

    _, _, nc = M.estimate(Dc, U, V, Rr, Z, table=T, cb=rec)
    fit = D["ot"] + d2
    post = np.full((n, 8, 2), np.nan)
    for i in fu2.chunks(n):
        E = fu2.sub(D, i)
        Dm = M.parts(E, U[i], V[i], Rr[i], Z[i])[0]
        post[i] = np.stack([U[i], V[i]], axis=2) + np.einsum("nsci,ni->nsc", Dm[:, :, :2], d2[i])
    used = np.isfinite(U)
    pat = (used * (1 << np.arange(8))).sum(1)
    ang = np.full((n, 8, 2), np.nan)
    for s in range(8):
        ref = D["ot"] if s in OUTER else v["par"]                   # outer angles against the OT track, inner against the projection
        r = Rr[:, s]
        dct = K["G"][:, s, 0] + ref[:, 4] - fit[:, 4]
        dph = FC.wrap(K["G"][:, s, 1] + FC.dir_phi_at_r(r, ref[:, 3], ref[:, 2]) - FC.dir_phi_at_r(r, fit[:, 3], fit[:, 2]))
        ang[:, s, 0], ang[:, s, 1] = np.where(used[:, s], dct, np.nan), np.where(used[:, s], dph, np.nan)
    cross = tab["cross"].copy()
    nwin = tab["nwin"].astype(np.int16).copy()
    cross[:, INNER], nwin[:, INNER] = v["cross2"][:, INNER], v["nwin2"][:, INNER]
    hel = {"pt": D["ids"][:, 3], "z0": fit[:, 1], "tanL": fit[:, 4], "rInv": fit[:, 2]}
    rr = np.full((n, 8), np.nan)
    for si, code in enumerate(drb.SURF):
        ok, rref = WO.crossing(code, hel)
        rr[:, si] = np.where(ok, rref, np.nan)
    rr = np.sort(rr, axis=1)[:, :BC.N_RADII]
    ev = uproot.open(BC.NANO[sample].format(det=det, f=f))["Events"].arrays(["run", "luminosityBlock", "event"], library="np")
    ent = D["ids"][:, 1].astype(np.int64)
    out = {"ids": D["ids"], "sample": np.full(n, 0 if sample == "ttbar" else 1, np.int8),
           "run": ev["run"][ent].astype(np.int64), "lumi": ev["luminosityBlock"][ent].astype(np.int64),
           "event": ev["event"][ent].astype(np.int64), "ot_feat": tab["ot"], "ot": D["ot"], "truth": D["truth"],
           "refit": D["refit"], "fit": fit, "chi2": v["chi"], "ncoord": nc.astype(np.int8), "pattern": pat.astype(np.int16),
           "code": Dc["ids"][:, 5].astype(np.int16), "sig_fix": sig_fix, "var_tab": var_tab, "cxx_tab": cxx_tab,
           "U": U, "V": V, "R": Rr, "Z": Z, "post": post, "ang": ang, "score": np.where(used, K["S"], np.nan),
           "s1": s1a, "s2": s2a, "own": K["O"], "has_own": D["has_own"], "cross": cross, "nwin": nwin, "radii": rr,
           "kept_comb": v["best"].astype(np.int8), "nskip": v["nsk"].astype(np.int8)}
    if "C" in K:                                                    # the kept clusters' cluster-table indices (-1: none)
        out["cidx"] = np.where(np.isfinite(K["C"]), K["C"], -1).astype(np.int32)
    out.update(extra)
    return out


def one_file(sample, f, M, T, T1, models, W, det="AAAA"):
    assert not BC.forbidden(sample, f)
    D = fu2.load([(sample, f)], [R0])
    c = rank.load_file(sample, f)
    s_ = np.load(os.path.join(drb.OUT, "eval", f"sel_{R0}_{sample}_f{f:02d}.npz"))
    tab = np.load(drb.table_path(sample, f))
    n = len(D["ot"])
    Oc = outer_top(D, c, s_)
    del c
    d1, chi1, nout, stat, fired, surf, sub, exp = stage4(M, T1, D, Oc)
    S1 = np.load(partb.p("step1", sample, f, R0))
    info = {"tracks": n, "step-1 largest |parameter| difference against the stored step 1": float(np.abs(D["ot"] + d1 - S1["par"]).max()),
            "step-1 number of outer clusters equal to the stored": bool(np.array_equal(nout, S1["nouter"])),
            "check fired: tracks": int(fired.sum()), "check fired with 2 -> 1": int((fired & (nout == 2)).sum()),
            "check fired with 1 -> 0": int((fired & (nout == 1)).sum())}
    fr = np.flatnonzero(fired)
    va = one_variant(sample, f, M, T, D, Oc, sub, models, W, tab, fr)
    ve = one_variant(sample, f, M, T, D, Oc, exp, models, W, tab, fr)
    # the reported chain's inner choice on the stored candidates (for the unfired-track check)
    B, B2, *_ = BC.step2_choice(sample, f, models, D, R0)
    unf = ~fired
    same_top = lambda a, b: (np.isnan(a) & np.isnan(b)) | (a == b)            # noqa: E731
    for nm, X1, X2 in (("top", va["Ic"]["1"]["U"], B["U"]), ("second", va["Ic"]["2"]["U"], B2["U"])):
        eq = same_top(X1[:, INNER].astype(np.float32), X2[:, INNER].astype(np.float32)).all(1)
        info[f"check not fired: rebuilt inner {nm} choice equal to the stored chain's (share of tracks)"] = float(eq[unf].mean())
    # s1 / s2 as today: the outer ranker's scores, inner columns the inner forests'
    s1a, s2a = D[f"{R0}|s1"].copy(), D[f"{R0}|s2"].copy()
    s1a[:, INNER], s2a[:, INNER] = va["Ic"]["1"]["S"][:, INNER], va["Ic"]["2"]["S"][:, INNER]
    extra = {"check_fired": fired, "check_surface": surf, "nouter_proj": sub["n"].astype(np.int8),
             "chi2_proj": sub["chi"].astype(np.float32)}
    out = outputs(sample, f, M, T, D, tab, va, s1a, s2a, det, extra)
    # the open check, on the fired tracks
    chk = {"ids": D["ids"][:, :3].astype(np.int32), "fired": fired, "surf": surf, "nout": nout, "stat": stat.astype(np.float32),
           "proj_sub": sub["d"][fired], "proj_exp": exp["d"][fired], "chi_sub": sub["chi"][fired], "chi_exp": exp["chi"][fired],
           "n_sub": sub["n"][fired], "n_exp": exp["n"][fired], "fit_exp": D["ot"] + ve["d"], "best_exp": ve["best"].astype(np.int8),
           "fit_adopted": out["fit"]}
    keys = sorted(set(va["lists"]) | set(ve["lists"]))
    chk["lists_identical"] = np.array([va["lists"].get(k) == ve["lists"].get(k) for k in keys], bool)
    ident = {}
    for nm in ("1", "2"):
        a, b = va["Ic"][nm], ve["Ic"][nm]
        ident[nm] = np.column_stack([same_top(a["R"][fr][:, si], b["R"][fr][:, si]) & same_top(a["Z"][fr][:, si], b["Z"][fr][:, si]) for si in INNER])
    chk["top_identical"], chk["second_identical"] = ident["1"], ident["2"]
    chk["nwin_identical"] = (va["nwin2"][fr][:, INNER] == ve["nwin2"][fr][:, INNER])
    chk["cross_identical"] = (va["cross2"][fr][:, INNER] == ve["cross2"][fr][:, INNER])
    sa, sb = va["Ic"]["1"]["S"][fr][:, INNER], ve["Ic"]["1"]["S"][fr][:, INNER]
    chk["top_score_absdiff"] = np.where(np.isfinite(sa) & np.isfinite(sb), np.abs(sa - sb), np.nan).astype(np.float32)
    return out, chk, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", default="")
    a = ap.parse_args()
    threading.Thread(target=BC.watchdog, daemon=True).start()
    free0 = BC.disk_free_mb()
    if free0 < 12288:
        raise SystemExit(f"internal disk free {free0} MB < 12,288 MB: not starting")
    st = os.statvfs("/Volumes/WDMac")
    if st.f_bavail * st.f_frsize / 1e9 < 5.0:
        raise SystemExit("WDMac free below 5 GB: not starting")
    assert drb.PREFIX == "rkmx"
    partb.SUF = "_g"
    files = [(s, int(f)) for s, f in (x.split(":") for x in a.files.split(","))] if a.files else BC.ALL
    assert not any(BC.forbidden(s, f) for s, f in files)
    os.makedirs(OD, exist_ok=True)
    os.makedirs(CHECKD, exist_ok=True)
    t0 = time.time()
    M, T, T1, rmed, binfo = build()
    print(time.strftime("%H:%M:%S"), "built", {k: v for k, v in binfo.items() if k != "training_files"}, flush=True)
    models = {si: xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{R0}_g_slots8-4-8-4_{drb.NAME[drb.SURF[si]]}.ubj"))
              for si in INNER}
    for m in models.values():
        m.set_param({"nthread": 3})
    W = json.load(open(os.path.join(drb.OUT, "eval", f"partb_windows_{R0}_g.json")))
    np.savez(os.path.join(OD, "model_constants.npz"), sig_noise=M.sig, rmed=rmed)
    infos = {}
    for s, f in files:
        out, chk, info = one_file(s, f, M, T, T1, models, W)
        p_ = os.path.join(OD, f"{s}_f{f:02d}.npz")
        np.savez_compressed(p_ + ".tmp.npz", **out)
        os.replace(p_ + ".tmp.npz", p_)
        np.savez_compressed(os.path.join(CHECKD, f"check_{s}_f{f:02d}.npz"), **chk)
        infos[f"{s}{f}"] = info
        print(time.strftime("%H:%M:%S"), s, f, json.dumps(info), "peak GB",
              round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3), flush=True)
    meta = {"chain": "adopted (ALGORITHM.md, 2026-11-25): stages 1-3 as the reported chain; stage 4 the outer check by "
                     "subtraction (larger removal chi2 > 25; 2 -> 1 narrowed window for 1; 1 -> 0 OT track, OT-only window, "
                     "chi2 input -1); stages 5-6 rebuilt candidates, stored inner forests; stage 7 27 combinations "
                     "(outer top or skip, never both, x inner top, second or skip) by subtraction from 4 base fits, price 100",
            "key meanings": {"kept_comb": "9 x outer combination (0 top/top, 1 top/skip, 2 skip/top) + inner combination "
                                          "(3 x first + second; 0 top, 1 second, 2 skip)",
                             "nskip": "outer + inner skips by choice", "chi2": "chi2 of the kept combination by subtraction",
                             "sig_fix, var_tab, cxx_tab": "the kept surface pattern's own coefficient set (as today); the "
                                                          "parameters come from the subtraction on the base set",
                             "check_fired, check_surface, nouter_proj, chi2_proj": "the outer check: fired, the removed "
                                                                                   "surface index (0-7, -1), the projection's number of outer clusters and step-1 chi2 input"},
            "build": binfo, "files": files, "per file": infos, "seconds": round(time.time() - t0, 1),
            "peak_rss_GB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3),
            "made": time.strftime("%Y-%m-%d %H:%M %Z")}
    tg = "_".join(f"{s}{f}" for s, f in files) if a.files else "all"
    json.dump(meta, open(os.path.join(OD, f"meta_{tg}.json"), "w"), indent=1, default=str)
    print("done", round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()
