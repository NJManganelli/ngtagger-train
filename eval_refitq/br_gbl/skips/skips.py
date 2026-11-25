"""Skips inside the BR-GBL fit: closed-form removals of surfaces from the full fit (Part A), and how much of the outer-skip
gain needs step 1 rerun (Part B). Plan (pre-declared): doc-archive/br-gbl/SKIPS_IN_THE_FIT.md. Detector scenario AAAA,
input tracks _OT, output tracks _BRGBL. Reads the combinatorics study's files (eval/cmb_AAAA_OT_BRGBL_*) and imports its
code (combi.py); writes only under /Volumes/WDMac/smartpixels_scratch/br_gbl_skips. Truth only for labels, evaluation
and the mechanism breakdown.

  python -B skips.py base   --set val|test            # today's step 1 and candidates, four base fits, closed-form removals
  python -B skips.py step1  --set S --outer 00|02|20|22  # that outer combination's step 1, candidates, own-cluster status
  python -B skips.py evala  --set val, then test      # Part A forms and Part B1 (and the remedy trigger on validation)
  python -B skips.py mech   --set S                   # Part B2 mechanisms
  python -B skips.py wide   --set S                   # remedy 3's widened candidates
  python -B skips.py remedy --set S                   # Part B3 remedies (all grid points on validation, picks on test)
  python -B skips.py evalr  --set val, then test      # Part B3 evaluation and the validation picks
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import pickle
import sys
import time

os.environ.setdefault("DRB_SPLIT", "mixed")
SRC = os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt")
sys.path.insert(0, SRC)

import numpy as np  # noqa: E402

import combi  # noqa: E402
import drb  # noqa: E402
import fitc  # noqa: E402
import fu2  # noqa: E402
import partb  # noqa: E402
import rank  # noqa: E402
from check_slots import classes  # noqa: E402
from combi import FS_IN, R0, TPKL  # noqa: E402
from fu2c import with_code  # noqa: E402
from partb import INNER, OUTER, THR  # noqa: E402
from pricecond import DI, EV, HF, PR, SLOTS, SUF, draws_of  # noqa: E402

OUTD = "/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval"
P = "skips_AAAA_OT_BRGBL"
PC = "cmb_AAAA_OT_BRGBL"
FS4 = ["00", "02", "20", "22"]                 # outer top or skip: a = first pair surface, b = second; 0 top, 2 skip
TS_FI = ["p00", "p02", "p20", "p22"]           # inner top or skip
BASES = ["p00", "p01", "p10", "p11"]           # the four fits without skips (inner top or second)
PRICE = 100.0
GRID = [9.21, 13.8, 25.0, 50.0]
DEC = ["b/c d0", "prompt z0", "prompt z0 95 %", "displaced d0", "prompt d0"]   # the five decision columns
SNAME = {s: drb.NAME[drb.SURF[s]] for s in range(8)}


ORIG_SET_FILES = combi.set_files


def parse_files(spec):
    return [(x.split(":")[0], int(x.split(":")[1])) for x in spec.split(",")]


def part_tag(files):
    return "_".join(f"{s}{f}" for s, f in files)


def out_path(name):
    return os.path.join(OUTD, f"{P}_{name}")


def wd_guard():
    free = os.statvfs("/Volumes/WDMac")
    gb = free.f_bavail * free.f_frsize / 1e9
    if gb < 5.0:
        raise SystemExit(f"WDMac free {gb:.1f} GB < 5 GB: not starting")


def pairs_of(S):
    """The outer pair (two innermost used outer surfaces, order IL3, IL4, ID3, ID4) and the inner pair (IL1, IL2, ID1,
    ID2) of a pattern; -1 where absent. In the base fits (outer top, inner top or second) the pattern's surfaces are
    exactly the top choices at or above 0.1, so the pairs follow from the pattern."""
    so = [s for s in OUTER if s in S][:2]
    si = [s for s in INNER if s in S][:2]
    return (so + [-1, -1])[:2] + (si + [-1, -1])[:2]


def removal_surfaces(pr, mask):
    """Bits: 1 first outer pair surface, 2 second outer, 4 first inner, 8 second inner."""
    return [pr[b] for b in range(4) if mask >> b & 1 and pr[b] >= 0]


def mask_of(o, fi):
    return (o[0] == "2") * 1 + (o[1] == "2") * 2 + (fi[1] == "2") * 4 + (fi[2] == "2") * 8


def base_of(fi):
    return "p" + fi[1].replace("2", "0") + fi[2].replace("2", "0")


class Rec:
    """Wraps a coefficient table: returns the table's K and P unchanged and records, per track, the closed-form removal
    of every subset of the pair surfaces: dchi [n, 16] and dd [n, 16, 5] from the table's (K, P); for the code check
    also from the model's per-track (K, P) for the masks in `mcheck`. ids carry the track index in column 6."""

    def __init__(self, T, U, V, n, masks=range(1, 16), mcheck=()):
        self.T, self.U, self.V, self.masks, self.mcheck = T, U, V, list(masks), list(mcheck)
        self.dchi = np.zeros((n, 16))
        self.dd = np.zeros((n, 16, 5))
        self.pair = np.full((n, 4), -1, np.int8)
        self.code = np.full(n, -1, np.int64)
        self.d_m, self.chi_m = np.zeros((n, 5)), np.zeros(n)
        self.dchi_m, self.dd_m = np.zeros((n, 16)), np.zeros((n, 16, 5))

    @staticmethod
    def removals(K, P, x, pos, pr, masks, dchi, dd, rows):
        z = np.einsum("nij,nj->ni", P, x)
        for mask in masks:
            surf = removal_surfaces(pr, mask)
            if not surf:
                continue
            idx = [2 * pos[s] + c for s in surf for c in (0, 1)]
            zR = z[:, idx]
            w = np.linalg.solve(P[:, idx][:, :, idx], zR[..., None])[..., 0]       # deletion residual of R
            dchi[rows, mask] = (zR * w).sum(1)
            dd[rows, mask] = np.einsum("nim,nm->ni", K[:, :, idx], w)
        return z

    def __call__(self, ids, pat, S, K, Pinv):
        Kt, Pt = (K, Pinv) if self.T is None else self.T(ids, pat, S, K, Pinv)
        rows = ids[:, 6].astype(np.int64)
        x = np.column_stack([np.nan_to_num(A[rows, s]) for s in S for A in (self.U, self.V)])
        pr = pairs_of(S)
        pos = {s: i for i, s in enumerate(S)}
        self.pair[rows] = pr
        self.code[rows] = ids[:, 5]
        self.removals(Kt, Pt, x, pos, pr, self.masks, self.dchi, self.dd, rows)
        if self.mcheck:
            z = self.removals(K, Pinv, x, pos, pr, self.mcheck, self.dchi_m, self.dd_m, rows)
            self.d_m[rows] = np.einsum("nim,nm->ni", K, x)
            self.chi_m[rows] = (x * z).sum(1)
        return Kt, Pt


def fit_rec(M, Dall, U, V, R_, Z, table, **kw):
    n = len(U)
    E = with_code(Dall, R_, Z)
    E["ids"] = np.column_stack([E["ids"], np.arange(n)])
    rec = Rec(table, U, V, n, **kw)
    d, chi2, nc = M.estimate(E, U, V, R_, Z, table=rec)
    return d, np.where(np.isfinite(chi2), chi2, 0.0), nc, rec


# ==================================================================================================== base
def base(a):
    """One part of a set (--files) at a time, for memory; `merge` joins the parts in set order."""
    wd_guard()
    files = parse_files(a.files)
    assert all(f in ORIG_SET_FILES(a.set) for f in files), "files not in the set"
    combi.set_files = lambda set_: files          # gather and its loaders then read only this part
    tb = pickle.load(open(TPKL, "rb"))
    M, T, T1 = tb["M"], tb["T"], tb["T1"]
    G, Dall, info = combi.gather(a.set, (0, 0), tb, extra=[(0, 2), (2, 0), (2, 2)])
    n = len(Dall["ot"])
    srcs = combi.inner_sources(G, BASES + ["p20", "p22"])
    out = {"ids": Dall["ids"][:, :3].astype(np.int32)}
    for b in BASES:
        src, nsk = srcs[b]
        U, V, R_, Z, Oa = combi.merged(G, src)
        mc = (2, 4, 15) if b == "p00" else ()
        d, chi2, nc, rec = fit_rec(M, Dall, U, V, R_, Z, T, mcheck=mc)
        out[f"{b}_d"], out[f"{b}_chi2"], out[f"{b}_nc"] = d, chi2, nc.astype(np.int8)
        out[f"{b}_dchi"], out[f"{b}_dd"] = rec.dchi.astype(np.float32), rec.dd.astype(np.float32)
        out[f"{b}_pair"], out[f"{b}_code"] = rec.pair, rec.code
        if b == "p00":
            # code check: the model's per-track sets, closed form against explicit fits without the table
            for mask, (o, fi) in ((2, ("02", "p00")), (4, ("00", "p20")), (15, ("22", "p22"))):
                s2, _ = srcs[fi]
                U2, V2, R2, Z2, _ = combi.merged(G, s2, "" if o == "00" else o)
                d2, c2, nc2 = M.estimate(with_code(Dall, R2, Z2), U2, V2, R2, Z2)
                c2 = np.where(np.isfinite(c2), c2, 0.0)
                dc = rec.d_m - rec.dd_m[:, mask]
                cc = rec.chi_m - rec.dchi_m[:, mask]
                ok = nc2 > 0
                rel_d = np.abs(dc - d2)[ok].max(0) / np.maximum(np.abs(d2[ok]).max(0), 1e-30)
                rel_c = float(np.abs(cc - c2)[ok].max() / max(np.abs(c2[ok]).max(), 1e-30))
                info[f"code check, mask {mask} ({o} {fi}): largest |difference| / largest |value|, d0 z0 1/R phi0 tanL, chi2"] = [float(x) for x in rel_d] + [rel_c]
                info[f"code check, mask {mask}: tracks"] = int(ok.sum())
                del U2, V2, R2, Z2, d2, c2
        del U, V, R_, Z, Oa, rec
        print(time.strftime("%H:%M:%S"), "base", b, "done", flush=True)
    # outer arrays of the four outer combinations (today's outer clusters; the same in every form)
    for o in FS4:
        tag = "" if o == "00" else o
        for k in "UVRZ":
            out[f"o{o}_{k}"] = G[f"{k}o{tag}"]
        out[f"o{o}_O"] = G[f"Oo{tag}"]
        out[f"o{o}_nsk_o"] = G[f"nsk_o{tag}"] if o != "00" else G["nsk_o"]
    # step-1 statistics for the remedies: removal chi2 of each outer pair surface from today's step-1 fit (remedy 2), and
    # each outer pair surface's top cluster alone against the OT track (remedy 1)
    Uo, Vo, Ro, Zo = (G[f"{k}o"] for k in "UVRZ")
    d1, c1, nc1, r1 = fit_rec(M, Dall, Uo, Vo, Ro, Zo, T1, masks=(1, 2))
    out["step1_d"], out["step1_chi2"], out["step1_nouter"] = d1, c1, (nc1 // 2).astype(np.int8)
    out["step1_pair"] = r1.pair[:, :2]
    out["stat2"] = np.where(r1.pair[:, :2] >= 0, r1.dchi[:, 1:3], -1.0)
    stat1 = np.full((n, 2), -1.0)
    rows_ = np.arange(n)
    for j in range(2):
        sj = r1.pair[:, j].astype(int)
        w = sj >= 0
        A = {k: np.full((n, 8), np.nan) for k in "UVRZ"}
        for k, src_ in zip("UVRZ", (Uo, Vo, Ro, Zo)):
            A[k][rows_[w], sj[w]] = src_[rows_[w], sj[w]]
        _, cj, ncj = M.estimate(with_code(Dall, A["R"], A["Z"]), A["U"], A["V"], A["R"], A["Z"], table=T1)
        stat1[:, j] = np.where(ncj > 0, np.nan_to_num(cj, nan=-1.0), -1.0)
    out["stat1"] = stat1
    out["info"] = np.array(json.dumps(info))
    np.savez(out_path(f"{a.set}_base_{part_tag(files)}.npz"), **out)
    print("base", a.set, part_tag(files), "tracks", n, json.dumps(info, indent=0), flush=True)


def merge(a):
    """The base parts joined in set order, checked against the final-fit file's ids, stored fits and nouter."""
    parts = [dict(np.load(out_path(f"{a.set}_base_{part_tag([f])}.npz"))) for f in ORIG_SET_FILES(a.set)]
    info = {}
    for f, p_ in zip(ORIG_SET_FILES(a.set), parts):
        info.update({f"{part_tag([f])}: {k}": v for k, v in json.loads(str(p_["info"])).items()})
    out = {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0] if k != "info"}
    F, fids, _ = combi.load_fs(a.set)
    assert np.array_equal(fids, out["ids"]), "final-fit file not aligned"
    S1 = np.load(os.path.join(EV, f"{PC}_{a.set}_o00.npz"))
    info["step-1 nouter equal to the stored combination file's"] = bool(np.array_equal(out["step1_nouter"], S1["nouter"]))
    for b in BASES:
        info[f"base {b}: largest |d| difference against the stored explicit fit (cm; stored in float32)"] = float(np.abs(out[f"{b}_d"] - F["00"][f"{b}_d"]).max())
        info[f"base {b}: largest |d0| or |z0| difference against the stored explicit fit (um)"] = float(np.abs(out[f"{b}_d"][:, :2] - F["00"][f"{b}_d"][:, :2]).max() * 1e4)
        rel = np.abs(out[f"{b}_chi2"] - F["00"][f"{b}_chi2"]) / np.maximum(np.abs(out[f"{b}_chi2"]), 1.0)
        info[f"base {b}: largest |chi2| difference / max(chi2, 1) against the stored explicit fit"] = float(rel.max())
    out["info"] = np.array(json.dumps(info))
    np.savez(out_path(f"{a.set}_base.npz"), **out)
    print("merge", a.set, json.dumps(info, indent=0), flush=True)


# ==================================================================================================== step 1 per outer combination
def build_candidates(set_, choice, tb, wide=None):
    """Like combi.gather, for one outer combination, with the prompt ranker only, and keeping the own-cluster status per
    (track, inner surface): own on the surface, in the narrowed window, in a slot, its rank by score. wide: remedy 3
    (today's step 1; windows widened per track by the shift to the alternative projection)."""
    import xgboost as xgb
    M, T1 = tb["M"], tb["T1"]
    W = combi.windows()
    pm = {}
    for si in INNER:
        pm[si] = xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{R0}{SUF}_slots{SLOTS}_{drb.NAME[drb.SURF[si]]}.ubj"))
        pm[si].set_param({"nthread": 3})
    parts = []
    n0 = 0
    for sample, f in combi.set_files(set_):
        D = fu2.load([(sample, f)], [R0])
        c = rank.load_file(sample, f)
        s_ = np.load(os.path.join(EV, f"sel_{R0}_{sample}_f{f:02d}.npz"))
        Uo, Vo, Ro, Zo, Oo, nsk_o = combi.outer_arrays(D, c, s_, choice)
        d1, chi1, nc1 = M.estimate(with_code(D, Ro, Zo), Uo, Vo, Ro, Zo, table=T1)
        par = D["ot"] + d1
        nouter = (nc1 // 2).astype(int)
        chi1 = np.nan_to_num(chi1, nan=-1.0)
        nt = len(D["ot"])
        if wide is None:
            X = combi.recand(sample, f, par, nouter, chi1, W, c["t_ot"], c["t_truth"])
        else:
            sl = slice(n0, n0 + nt)
            X = recand_wide(sample, f, par, D["ot"] + wide["alt"][sl], wide["mask"][sl], nouter, chi1, W, c["t_ot"], c["t_truth"])
        del c
        sp = np.full(len(X["trk"]), -1.0, np.float32)
        for si in INNER:
            k = np.flatnonzero(X["sidx"] == si)
            if len(k):
                sp[k] = pm[si].inplace_predict(partb.feats2(X, k))
        cc = {"trk": X["trk"], "sidx": X["sidx"], "t_ot": X["t_ot"]}
        i1, i2, q1, q2 = rank.top2(cc, sp)
        o = {"par": par, "nouter": nouter.astype(np.int8), "chi1": chi1}
        for pre, idx, q in (("1", i1, q1), ("2", i2, q2)):
            ok = idx >= 0
            j = np.maximum(idx, 0)
            for key, arr in (("U", X["fot"][:, 0]), ("V", X["fot"][:, 1]), ("R", X["rz"][:, 0]), ("Z", X["rz"][:, 1])):
                A_ = np.full((nt, 8), np.nan)
                A_[:, INNER] = np.where(ok[:, INNER], arr[j[:, INNER]], np.nan)
                o[f"p{pre}{key}"] = A_
            Oa = np.zeros((nt, 8), bool)
            Oa[:, INNER] = ok[:, INNER] & X["own"][j[:, INNER]]
            o[f"p{pre}O"] = Oa
            qq = np.full((nt, 8), np.nan)
            qq[:, INNER] = np.where(ok[:, INNER], q[:, INNER], np.nan)
            o[f"p{pre}q"] = qq
        key = X["trk"].astype(np.int64) * 8 + X["sidx"]
        od = np.lexsort((-sp, key))
        ko = key[od]
        start = np.r_[0, np.flatnonzero(np.diff(ko)) + 1]
        pos = np.arange(len(ko)) - np.repeat(start, np.diff(np.r_[start, len(ko)]))
        srank = np.empty(len(ko), np.int32)
        srank[od] = pos
        own_rank = np.full((nt, 8), -1, np.int16)
        ow = np.flatnonzero(X["own"])
        own_rank[X["trk"][ow], X["sidx"][ow]] = srank[ow]
        o.update(own_rank=own_rank, own_in2=X["own_in2"], has_own2=X["has_own2"], cross2=X["cross2"], nwin2=X["nwin2"])
        parts.append(o)
        n0 += nt
        del X, D
    return {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}


def recand_wide(sample, f, par, par_alt, wmask, nouter, chi2s, W, t_ot, t_truth):
    """combi.recand with, for tracks in wmask, each inner window's half widths increased by the shift between the step-1
    projection `par` and the alternative projection `par_alt` at that surface; centre, slot order (nearest first within
    the widened window) and ranker inputs stay those of `par`."""
    import window_occupancy as WO
    from drb import FC
    O = {k: [] for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own")}
    T = {k: [] for k in ("cross2", "nwin2", "has_own2", "own_in2")}
    n0 = 0
    for cl, tr, ttp, hit in partb.events(sample, f, None):
        nt = len(ttp)
        t1 = partb.helix1(tr, par[n0:n0 + nt])
        ta = partb.helix1(tr, par_alt[n0:n0 + nt])
        wm = wmask[n0:n0 + nt]
        nout = nouter[n0:n0 + nt].astype(int)
        aeta = np.abs(WO.eta_of(tr))
        cross2, nwin2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), np.int16)
        has_own2, own_in2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), bool)
        for si in INNER:
            s = drb.SURF[si]
            ok, rref = WO.crossing(s, t1)
            Wu, Wv = partb.win(W, drb.NAME[s], tr["pt"], aeta, nout)
            ok = ok & np.isfinite(Wu) & np.isfinite(Wv)
            # the alternative projection's crossing point, as a residual against the step-1 projection
            oka, ra = WO.crossing(s, ta)
            alln = np.arange(nt)
            pha = FC.phi_at_r(ra, ta["phi"], ta["d0"], ta["rInv"])
            za = FC.z_at_r(ra, ta["z0"], ta["tanL"], ta["rInv"]) if s < 10 else np.sign(ta["tanL"]) * WO.DISC_Z[s]
            du, dv = WO.residuals(s, ra, pha, za, t1, alln)
            grow = wm & oka & np.isfinite(du) & np.isfinite(dv)
            Wu = np.where(grow, Wu + np.abs(np.nan_to_num(du)), Wu)
            Wv = np.where(grow, Wv + np.abs(np.nan_to_num(dv)), Wv)
            tt = np.flatnonzero(ok)
            cross2[tt, si] = True
            cm = np.flatnonzero(cl["surface"] == s)
            if not len(tt) or not len(cm):
                continue
            ctp = cl["tpIdx"][cm]
            has_own2[tt, si] = np.isin(ttp[tt], ctp[ctp >= 0]) & (ttp[tt] >= 0)
            o = np.argsort(cl["globalPhi"][cm])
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
            own = (ttp[ti] >= 0) & (cl["tpIdx"][ci] == ttp[ti])
            own_in2[ti[own], si] = True
            od = np.lexsort((np.hypot(u / Wu[ti], v / Wv[ti]), ti))
            tio = ti[od]
            start = np.r_[0, np.flatnonzero(np.diff(tio)) + 1]
            rk = np.arange(len(tio)) - np.repeat(start, np.diff(np.r_[start, len(tio)]))
            keep = rk < combi.SLOTD[si]
            od, tio, rk = od[keep], tio[keep], rk[keep]
            O["trk"].append((tio + n0).astype(np.int32))
            O["sidx"].append(np.full(len(tio), si, np.int8))
            O["rank"].append(rk.astype(np.int16))
            O["feat"].append(np.column_stack([u[od], v[od], dct[od], dph[od]]).astype(np.float32))
            O["fot"].append(np.column_stack([uo[od], vo[od]]).astype(np.float32))
            O["rz"].append(np.column_stack([r[od], z[od]]).astype(np.float32))
            O["own"].append(own[od])
        for k_, v_ in (("cross2", cross2), ("nwin2", nwin2), ("has_own2", has_own2), ("own_in2", own_in2)):
            T[k_].append(v_)
        n0 += nt
    out = {k: np.concatenate(v) for k, v in O.items()}
    od = np.lexsort((out["rank"], out["sidx"], out["trk"]))
    out = {k: v[od] for k, v in out.items()}
    out.update({k: np.concatenate(v) for k, v in T.items()})
    out.update(t_ot=t_ot, t_truth=t_truth,
               t_step=np.column_stack([par - t_ot[:, fitc.OT_COL], nouter, chi2s]).astype(np.float32))
    return out


CAND_KEYS = [f"p{i}{k}" for i in "12" for k in "UVRZOq"]


def save_cands(name, C, extra=None):
    out = {k: (C[k].astype(np.float32) if C[k].dtype == np.float64 and k != "par" else C[k]) for k in C}
    if extra:
        out.update(extra)
    np.savez(out_path(name), **out)


def step1(a):
    wd_guard()
    tb = pickle.load(open(TPKL, "rb"))
    choice = (int(a.outer[0]), int(a.outer[1]))
    C = build_candidates(a.set, choice, tb)
    # check: this combination's inner top fit against the other agent's stored one (same step 1, rebuilt candidates)
    B = np.load(out_path(f"{a.set}_base.npz"))
    V = np.load(os.path.join(EV, f"{PC}_{a.set}_o{a.outer}.npz"))
    Dall = fu2.load(combi.set_files(a.set), [R0])
    src, _ = inner_p(C, ["p00"])["p00"]
    U, Vv, R_, Z = (B[f"o{a.outer}_{k}"].copy() for k in "UVRZ")
    for k_, A_ in (("U", U), ("V", Vv), ("R", R_), ("Z", Z)):
        A_[:, INNER] = src[k_][:, INNER]
    d, _, _ = tb["M"].estimate(with_code(Dall, R_, Z), U, Vv, R_, Z, table=tb["T"])
    dd = np.abs(V["p00_d"][:, :2] - d[:, :2]) * 1e4
    info = {f"outer {a.outer}, inner p00: share of tracks with |d0| or |z0| differing by > 0.01 um from the stored combination file": float((dd.max(1) > 0.01).mean()),
            "nouter equal to the stored combination file's": bool(np.array_equal(C["nouter"], V["nouter"]))}
    save_cands(f"{a.set}_step1_o{a.outer}.npz", C, {"info": np.array(json.dumps(info))})
    print("step1", a.set, a.outer, json.dumps(info), flush=True)


def inner_p(G, names):
    """The inner part of the inner "top, second or skip" combinations p<oa><ob> on the candidates in G, exactly as
    combi.inner_sources (prompt part only). -> {name: (U, V, R, Z, O dict, inner surfaces skipped by choice)}."""
    n = len(G["p1U"])
    rows_ = np.arange(n)
    top = {k: G[f"p1{k}"].astype(np.float64) if k != "O" else G["p1O"].copy() for k in "UVRZO"}
    drop = ~(G["p1q"] >= THR)
    for k in "UVRZ":
        top[k][drop] = np.nan
    top["O"][drop] = False
    top_inner = np.isfinite(top["U"][:, INNER])
    order = np.argsort(~top_inner, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(top_inner, order, 1)
    surf = np.array(INNER)[order]
    sec = {k: G[f"p2{k}"] for k in "UVRZO"}
    srcs = {}
    for nm in names:
        oa, ob = int(nm[1]), int(nm[2])
        src = {k: v.copy() for k, v in top.items()}
        nsk = np.zeros(n, np.int8)
        for jj, opt in ((0, oa), (1, ob)):
            sj = surf[:, jj]
            if opt == 1:
                w = has[:, jj] & np.isfinite(sec["U"][rows_, sj])
                for k in "UVRZO":
                    src[k][rows_[w], sj[w]] = sec[k][rows_[w], sj[w]]
            elif opt == 2:
                w = has[:, jj]
                for k in "UVRZ":
                    src[k][rows_[w], sj[w]] = np.nan
                src["O"][rows_[w], sj[w]] = False
                nsk += w
        srcs[nm] = (src, nsk)
    return srcs


# ==================================================================================================== Part A and B1
LBL = {"today": "today: outer top × inner top, second or skip",
       "fs36": "outer top or skip in the final fit only × inner top, second or skip",
       "fs16": "outer top or skip in the final fit only × inner top or skip",
       "fs27": "outer top or skip, never both, in the final fit only × inner top, second or skip",
       "rr36": "outer top or skip with step 1 rerun × inner top, second or skip",
       "rr16": "outer top or skip with step 1 rerun × inner top or skip"}
FORMS = {"x": "explicit fits", "c": "closed-form removals", "ce": "closed-form choice, explicit estimate",
         "s": "sum of the one-surface removals"}
OPTS = {"today": (["00"], FS_IN), "fs36": (FS4, FS_IN), "fs16": (FS4, TS_FI), "fs27": (["00", "02", "20"], FS_IN)}


def closed_forms(F, B):
    """Forms 2 (closed form) and 4 (sum of one-surface removals) in the final-fit file's layout."""
    out = {}
    for form in ("c", "s"):
        V = {}
        for o in FS4:
            V[o] = {"nsk_o": F[o]["nsk_o"]}
            for fi in FS_IN:
                b, mask = base_of(fi), mask_of(o, fi)
                if form == "c" or mask in (0, 1, 2, 4, 8):
                    dchi, dd = B[f"{b}_dchi"][:, mask], B[f"{b}_dd"][:, mask]
                else:
                    bits = [1 << k for k in range(4) if mask >> k & 1]
                    dchi = sum(B[f"{b}_dchi"][:, m] for m in bits)
                    dd = sum(B[f"{b}_dd"][:, m] for m in bits)
                V[o][f"{fi}_d"] = B[f"{b}_d"] - dd
                V[o][f"{fi}_chi2"] = B[f"{b}_chi2"] - dchi
                for k in ("nc", "O", "used", "nsk"):
                    V[o][f"{fi}_{k}"] = F[o][f"{fi}_{k}"]
        out[form] = V
    return out


def kept_est(V, outs, fis, oi, ii):
    d = np.empty_like(V[outs[0]][f"{fis[0]}_d"])
    for x, o in enumerate(outs):
        for y, fi in enumerate(fis):
            m = (oi == x) & (ii == y)
            d[m] = V[o][f"{fi}_d"][m]
    return d


def removal_stats(F, Fc, B, aeta):
    """Form 2 against form 1 over every fit with a removal: by removal class and number of surfaces removed; and (the
    addendum's extra line) IL3 left out alone, |eta| 1.6-2.0 against elsewhere."""
    il3 = drb.SURF.index(3)
    end = (aeta >= 1.6) & (aeta < 2.0)
    groups = {}
    for o in FS4:
        for fi in FS_IN:
            mask = mask_of(o, fi)
            if not mask:
                continue
            pr = B[f"{base_of(fi)}_pair"]
            bits = np.array([(mask >> k & 1) for k in range(4)], bool)
            present = (pr >= 0) & bits[None]
            r = present.sum(1)
            nout, nin = present[:, :2].sum(1), present[:, 2:].sum(1)
            cls = np.where(nin == 0, "outer", np.where(nout == 0, "inner", "outer and inner"))
            dd = np.abs(Fc[o][f"{fi}_d"] - F[o][f"{fi}_d"]) * fitc.SCALE[None]
            dc = np.abs(Fc[o][f"{fi}_chi2"].astype(np.float64) - F[o][f"{fi}_chi2"])
            mod = F[o][f"{fi}_model"]
            empty = F[o][f"{fi}_nc"] == 0
            compete = F[o][f"{fi}_chi2"] < 100.0
            alone = (r == 1) & (nout == 1) & (np.where(present[:, :2], pr[:, :2], -1) == il3).any(1)
            for reg, wr in (("|η| 1.6-2.0", alone & end), ("|η| elsewhere", alone & ~end)):
                for ms, wm in (("all", wr), ("explicit fit on a model-computed set", wr & mod & ~empty), ("explicit fit on a training-track set", wr & ~mod & ~empty)):
                    g = groups.setdefault((f"IL3 alone, {reg}", 1, ms), {"dd": [], "dc": []})
                    g["dd"].append(dd[wm].astype(np.float32))
                    g["dc"].append(dc[wm].astype(np.float32))
            for c_ in ("outer", "inner", "outer and inner"):
                for rr in range(1, 5):
                    w = (cls == c_) & (r == rr)
                    if not w.any():
                        continue
                    for ms, wm in (("all", w), ("explicit fit on a model-computed set", w & mod & ~empty),
                                   ("explicit fit on a training-track set", w & ~mod & ~empty), ("no coordinate left", w & empty),
                                   ("explicit χ² below 100", w & compete & ~empty)):
                        g = groups.setdefault((c_, rr, ms), {"dd": [], "dc": []})
                        g["dd"].append(dd[wm].astype(np.float32))
                        g["dc"].append(dc[wm].astype(np.float32))
    res = []
    for (c_, rr, ms), g in groups.items():
        dd, dc = np.concatenate(g["dd"]), np.concatenate(g["dc"])
        if not len(dc):
            continue
        q = lambda x: [float(v) for v in np.quantile(x, (0.5, 0.95, 0.99))]   # noqa: E731
        res.append({"class": c_, "surfaces removed": rr, "sets": ms, "fits": int(len(dc)),
                    "d": {p_: q(dd[:, j]) for j, p_ in enumerate(("d0", "z0", "1/R", "phi0", "tanL"))},
                    "chi2": q(dc), "share |dchi2| > 10": float((dc > 10).mean())})
    return res


def col_widths(D, est, nboot):
    """Per decision column and draw: widths of each estimate (for ratio errors). -> {col: (value[n_est], draws[nboot, n_est])}."""
    tru = D["truth"]
    cl = classes(tru)
    sel = {"hf": cl[HF], "pr": cl[PR], "di": cl[DI], "dnb": combi.dclass(tru)}
    draws = draws_of(D, nboot)
    names = list(est)
    out = {}
    cols = {"b/c d0": (0, "hf", 0), "prompt z0": (1, "pr", 0), "prompt z0 95 %": (1, "pr", 1), "displaced d0": (0, "di", 0),
            "prompt d0": (0, "pr", 0), "displaced not b/c d0": (0, "dnb", 0)}
    for col, (j, cn, wi) in cols.items():
        m = sel[cn]
        if m.sum() < 40:
            continue
        Rm = (np.column_stack([est[n][:, j] - tru[:, fitc.TR_COL[j]] for n in names]) * fitc.SCALE[j]).astype(np.float32)
        v = fitc.widths(Rm[m])[wi]
        Bd = np.array([fitc.widths(Rm[d][m[d]])[wi] for d in draws])
        out[col] = (v, Bd)
    return names, out


def shares(names, cw, today, forms, ref):
    """(today - form) / (today - ref) per column with its draw error; quoted where today - ref is beyond 2 errors."""
    it, ir = names.index(today), names.index(ref)
    res = {}
    for f_ in forms:
        i_ = names.index(f_)
        r = {}
        for col, (v, Bd) in cw.items():
            g, gd = v[it] - v[ir], Bd[:, it] - Bd[:, ir]
            sh, shd = (v[it] - v[i_]) / g, (Bd[:, it] - Bd[:, i_]) / gd
            r[col] = {"ref gain": float(g), "ref gain err": float(np.nanstd(gd)), "share": float(sh),
                      "share err": float(np.nanstd(shd)), "quoted": bool(abs(g) > 2 * np.nanstd(gd))}
        res[f_] = r
    return res


def evala(a):
    set_ = a.set
    D = fitc.load_role(combi.set_files(set_), [])
    ids = D["ids"][:, :3].astype(np.int32)
    F, fids, _ = combi.load_fs(set_)
    B = dict(np.load(out_path(f"{set_}_base.npz")))
    V = {o: dict(np.load(os.path.join(EV, f"{PC}_{set_}_o{o}.npz"))) for o in FS4}
    for arr in [fids, B["ids"]] + [V[o]["ids"] for o in FS4]:
        assert np.array_equal(arr, ids), "not aligned"
    info = json.loads(str(B["info"]))
    # consistency: the used surfaces of every explicit combination equal its base's minus the removed surfaces
    bad = 0
    for o in FS4:
        for fi in FS_IN:
            b, mask = base_of(fi), mask_of(o, fi)
            U0 = F["00"][f"{b}_used"].copy()
            pr = B[f"{b}_pair"]
            for k in range(4):
                if mask >> k & 1:
                    w = pr[:, k] >= 0
                    U0[np.flatnonzero(w), pr[w, k]] = False
            bad += int((U0 != F[o][f"{fi}_used"]).any(1).sum())
    info["fits whose surfaces differ from base minus removed (should be 0)"] = bad
    lad = (B["p01_code"] != B["p00_code"]) | (B["p10_code"] != B["p00_code"]) | (B["p11_code"] != B["p00_code"])
    info["share of tracks whose four base fits do not share one ladder code"] = float(lad.mean())
    Cf = closed_forms(F, B)
    stats = removal_stats(F, Cf["c"], B, np.abs(np.arcsinh(D["ot"][:, 4])))
    est = {"seedlessRefit": D["refit"][:, :5]}
    picks, choice_changes = {}, {}
    for op, (outs, fis) in OPTS.items():
        oi, ii, kx = combi.pick_keys(F, outs, fis, PRICE)
        est[f"{op}|x"] = D["ot"] + kx["d"].astype(np.float64)
        oc, ic, kc = combi.pick_keys(Cf["c"], outs, fis, PRICE)
        est[f"{op}|c"] = D["ot"] + kc["d"].astype(np.float64)
        est[f"{op}|ce"] = D["ot"] + kept_est(F, outs, fis, oc, ic).astype(np.float64)
        os_, is_, ks = combi.pick_keys(Cf["s"], outs, fis, PRICE)
        est[f"{op}|s"] = D["ot"] + ks["d"].astype(np.float64)
        cls = combi.class_masks(D["truth"])
        chg = (oc != oi) | (ic != ii)
        chs = (os_ != oi) | (is_ != ii)
        choice_changes[op] = {"closed form": {"all tracks": float(chg.mean()), **{cn: float(chg[m].mean()) for cn, m in cls.items() if m.sum()}},
                              "sum of one-surface removals": {"all tracks": float(chs.mean()), **{cn: float(chs[m].mean()) for cn, m in cls.items() if m.sum()}}}
        picks[op] = {"x": (oi, ii), "c": (oc, ic)}
        if op == "fs27":
            # the matrix agent's flag (an extra line): IL3 left out at |eta| 1.6-2.0 when IL3 is an outer pair surface
            aeta = np.abs(np.arcsinh(D["ot"][:, 4]))
            il3 = drb.SURF.index(3)
            has = (B["step1_pair"] == il3).any(1) & (D["truth"][:, 0] > 0)
            own = B["o00_O"][:, il3]
            for reg, wr in (("|η| 1.6-2.0", has & (aeta >= 1.6) & (aeta < 2.0)), ("|η| elsewhere", has & ~((aeta >= 1.6) & (aeta < 2.0)))):
                for fm, kk in (("explicit", kx), ("closed form", kc)):
                    sk = wr & ~kk["used"][:, il3]
                    info[f"IL3 left out, {LBL[op]}, {reg}, {fm}: tracks, share left out, own share of the left-out clusters"] = [
                        int(wr.sum()), float(sk.sum() / max(wr.sum(), 1)), float(own[sk].mean()) if sk.any() else None]
    for op, (outs, fis) in (("rr36", (FS4, FS_IN)), ("rr16", (FS4, TS_FI))):
        est[f"{op}|x"] = D["ot"] + combi.pick_keys(V, outs, fis, PRICE)[2]["d"].astype(np.float64)
    pairs = []
    for op in OPTS:
        for fm in ("c", "ce", "s"):
            pairs.append((f"{op}|{fm}", f"{op}|x"))
    pairs += [("rr36|x", "fs36|x"), ("fs36|c", "rr36|x"), ("rr16|x", "fs16|x"), ("fs16|c", "rr16|x"), ("fs27|c", "rr36|x"),
              ("fs27|x", "rr36|x")]
    n1 = int((D["sample"] == 0).sum())
    res = {}
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Ds = {k: v[sl] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(D["ot"])}
        es = {n: e[sl] for n, e in est.items()}
        r = {"widths": combi.evaluate2(Ds, es, "today|x", a.nboot, pairs)}
        names, cw = col_widths(Ds, es, a.nboot)
        r["shares"] = {"36": shares(names, cw, "today|x", ["fs36|x", "fs36|c"], "rr36|x"),
                       "27": shares(names, cw, "today|x", ["fs27|x", "fs27|c"], "rr36|x"),
                       "16": shares(names, cw, "today|x", ["fs16|x", "fs16|c"], "rr16|x")}
        res[lab] = r
    # the remedy trigger (declared; validation only): the step-1-rerun form beats the final-fit-only form with explicit fits
    # (both x inner top, second or skip) beyond 2 paired errors on at least one decision column
    W = res["combined"]["widths"]["rr36|x"]
    trig = {}
    for col in DEC:
        met, k = ("prompt z0", "w95") if col == "prompt z0 95 %" else (col, "core")
        v = W[met]["vs fs36|x"]
        trig[col] = {"diff": v[k], "err": v[f"{k}_err"], "beyond 2 (rerun better)": bool(v[k] < -2 * v[f"{k}_err"])}
    trigger = {"columns": trig, "triggered": any(t["beyond 2 (rerun better)"] for t in trig.values())} if set_ == "val" else None
    out = {"set": set_, "info": info, "removal stats": stats, "choice changes": choice_changes, "results": res,
           "remedy trigger (validation)": trigger, "labels": LBL, "forms": FORMS, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(out_path(f"evala_{set_}.json"), "w"), indent=1)
    np.savez(out_path(f"{set_}_picks.npz"), **{f"{op}_{fm}_{w}": picks[op][fm][k] for op in picks for fm in ("x", "c") for k, w in enumerate(("oi", "ii"))})
    print("##### evala", set_, json.dumps(info))
    Wc = res["combined"]["widths"]
    for n in est:
        w = Wc[n]
        print(f"  {n:14s} bc {w['b/c d0']['core']:5.2f} z0 {w['prompt z0']['core']:6.2f} ({w['prompt z0']['w95']:5.0f}) displ {w['displaced d0']['core']:5.0f} "
              f"pd0 {w['prompt d0']['core']:5.2f} dnb {w['displaced not b/c d0']['core']:5.0f}")
    if trigger:
        print("trigger", json.dumps(trigger))


# ==================================================================================================== Part B2
def offered(C, si_cols=INNER):
    """Per (track, inner surface): the own cluster is offered to the final fit (the top choice at or above 0.1, or on an
    inner pair surface the second), is in a slot, is in the narrowed window, exists on the surface."""
    q1 = C["p1q"]
    top_ok = q1 >= THR
    top_inner = top_ok[:, INNER]
    order = np.argsort(~top_inner, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(top_inner, order, 1)
    n = len(q1)
    pair = np.zeros((n, 8), bool)
    rows_ = np.arange(n)
    for j in range(2):
        pair[rows_[has[:, j]], np.array(INNER)[order[has[:, j], j]]] = True
    off = (C["p1O"] & top_ok) | (C["p2O"] & pair)
    slot = C["own_rank"] >= 0
    return off, slot, C["own_in2"], C["has_own2"]


MECH = ["window or slots: own outside the narrowed window", "window or slots: own in the window, not in a slot",
        "ranking: own in a slot, not offered", "offered but not chosen",
        "other way round: own outside the rerun's window or slots", "other way round: own in a slot, not offered",
        "other way round: offered but not chosen", "other: the same own inner clusters kept"]


def mech(a):
    set_ = a.set
    D = fitc.load_role(combi.set_files(set_), [])
    ids = D["ids"][:, :3].astype(np.int32)
    F, fids, _ = combi.load_fs(set_)
    V = {o: dict(np.load(os.path.join(EV, f"{PC}_{set_}_o{o}.npz"))) for o in FS4}
    C = {o: dict(np.load(out_path(f"{set_}_step1_o{o}.npz"))) for o in FS4}
    B = np.load(out_path(f"{set_}_base.npz"))
    for arr in [fids, B["ids"]] + [V[o]["ids"] for o in FS4]:
        assert np.array_equal(arr, ids), "not aligned"
    n = len(ids)
    rows_ = np.arange(n)
    st = {o: offered(C[o]) for o in FS4}
    oi_f, ii_f, kf = combi.pick_keys(F, FS4, FS_IN, PRICE)
    oi_r, ii_r, kr = combi.pick_keys(V, FS4, FS_IN, PRICE)
    est_f, est_r = D["ot"] + kf["d"].astype(np.float64), D["ot"] + kr["d"].astype(np.float64)
    differ = np.abs(kf["d"] - kr["d"]).max(1) > 1e-9
    Of, Or = kf["O"], kr["O"]
    grp = np.full(n, -1, np.int8)
    off0, slot0, win0, _ = st["00"]
    offr = np.stack([st[o][0] for o in FS4])[oi_r, rows_]
    slotr = np.stack([st[o][1] for o in FS4])[oi_r, rows_]
    gain = Or & ~Of
    lose = Of & ~Or
    gain[:, OUTER] = False
    lose[:, OUTER] = False
    anyg, anyl = gain.any(1), lose.any(1)
    # first match, over the surfaces where the rerun keeps an own cluster the final-fit-only form does not
    g_out = (gain & ~slot0 & ~win0).any(1)
    g_win = (gain & ~slot0 & win0).any(1)
    g_rank = (gain & slot0 & ~off0).any(1)
    l_slot = (lose & ~slotr).any(1)
    l_rank = (lose & slotr & ~offr).any(1)
    for k, w in enumerate([g_out, g_win, g_rank, anyg, l_slot, l_rank, anyl, np.ones(n, bool)]):
        grp[differ & (grp < 0) & w] = k
    tru = D["truth"]
    cl = classes(tru)
    sel = {"prompt z0": (1, cl[PR]), "b/c d0": (0, cl[HF]), "displaced d0": (0, cl[DI]), "prompt d0": (0, cl[PR]),
           "displaced not b/c d0": (0, combi.dclass(tru))}
    n1 = int((D["sample"] == 0).sum())
    res = {}
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        r = {"tracks whose kept estimates differ": int(differ[sl].sum()), "groups": {}}
        for k, nm in enumerate(MECH):
            g = (grp == k)[sl]
            e = {"tracks": int(g.sum())}
            for col, (j, m) in sel.items():
                ms = m[sl]
                if ms.sum() < 40:
                    continue
                rf = (est_f[sl][:, j] - tru[sl][:, fitc.TR_COL[j]]) * fitc.SCALE[j]
                rr = (est_r[sl][:, j] - tru[sl][:, fitc.TR_COL[j]]) * fitc.SCALE[j]
                dc, dw = combi.swap_widths(rr, rf, ms, g)
                e[col] = {"tracks in class": int((g & ms).sum()), "core": dc, "95 %": dw}
            r["groups"][nm] = e
        tot = {}
        for col, (j, m) in sel.items():
            ms = m[sl]
            if ms.sum() < 40:
                continue
            rf = (est_f[sl][:, j] - tru[sl][:, fitc.TR_COL[j]]) * fitc.SCALE[j]
            rr = (est_r[sl][:, j] - tru[sl][:, fitc.TR_COL[j]]) * fitc.SCALE[j]
            dc, dw = combi.swap_widths(rr, rf, ms, differ[sl])
            tot[col] = {"core": dc, "95 %": dw}
        r["all differing tracks"] = tot
        res[lab] = r
    # the direct rate: own inner clusters offered under today's step 1 and under the step 1 without an outer pair surface,
    # split by whether that surface's top cluster is the track's own
    direct = {}
    Oo = B["o00_O"]
    pr = B["step1_pair"]
    matched = tru[:, 0] > 0
    for j, alt in ((0, "20"), (1, "02")):
        sj = pr[:, j].astype(int)
        w = (sj >= 0) & matched
        own_top = np.zeros(n, bool)
        own_top[w] = Oo[rows_[w], sj[w]]
        for nm, m in (("outer top cluster own", w & own_top), ("outer top cluster not own", w & ~own_top)):
            hown = st["00"][3][m][:, INNER]
            e = {"tracks": int(m.sum()), "(track, inner surface) pairs with an own cluster": int(hown.sum())}
            for o in ("00", alt):
                offx, slotx = st[o][0][m][:, INNER], st[o][1][m][:, INNER]
                e[f"offered, step 1 {'today' if o == '00' else 'without that surface'}"] = float(offx[hown].mean()) if hown.sum() else None
                e[f"in a slot, step 1 {'today' if o == '00' else 'without that surface'}"] = float(slotx[hown].mean()) if hown.sum() else None
            direct[f"{'first' if j == 0 else 'second'} outer pair surface, {nm}"] = e
    kept = {"rerun keeps an outer skip": float((oi_r > 0).mean()), "final fit only keeps an outer skip": float((oi_f > 0).mean())}
    out = {"set": set_, "mechanism groups": MECH, "results": res, "direct": direct, "kept": kept,
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(out_path(f"mech_{set_}.json"), "w"), indent=1)
    print("##### mech", set_, json.dumps(res["combined"], indent=0)[:3000])
    print(json.dumps(direct, indent=0))


# ==================================================================================================== Part B3 remedies
def wide(a):
    """Remedy 3's candidates: today's step 1; for tracks whose larger step-1 removal chi2 exceeds the smallest grid value,
    the windows are widened by the shift to the step-1 track without that outer surface."""
    wd_guard()
    tb = pickle.load(open(TPKL, "rb"))
    B = np.load(out_path(f"{a.set}_base.npz"))
    s2 = B["stat2"]
    jw = np.argmax(s2, axis=1)
    mask = s2.max(1) > min(GRID)
    alt = np.where((jw == 0)[:, None], np.load(out_path(f"{a.set}_step1_o20.npz"))["par"],
                   np.load(out_path(f"{a.set}_step1_o02.npz"))["par"])
    D0 = fu2.load(combi.set_files(a.set), [R0])
    C = build_candidates(a.set, (0, 0), tb, wide={"alt": alt - D0["ot"], "mask": mask})
    save_cands(f"{a.set}_wide.npz", C, {"wmask": mask})
    print("wide", a.set, "tracks widened", int(mask.sum()), flush=True)


def projection_choice(B, which, c):
    """Per track: the outer combination whose step-1 track gives the projection ('00' today)."""
    n = len(B["ids"])
    q = np.full(n, "00", dtype="<U2")
    if which == 1:
        s1 = B["stat1"]
        a_, b_ = s1[:, 0] > c, s1[:, 1] > c
        q[a_ & ~b_], q[~a_ & b_], q[a_ & b_] = "20", "02", "22"
    else:
        s2 = B["stat2"]
        big = s2.max(1) > c
        j = np.argmax(s2, axis=1)
        q[big & (j == 0)], q[big & (j == 1)] = "20", "02"
    return q


def remedy_fits(M, T, Dall, B, F, Fc, Cs, q, which):
    """The 36 final fits (outer top or skip x inner top, second or skip) on the chosen projection's candidates, explicit
    (V) and by closed-form removal from the four base fits (Vc); tracks on today's projection keep the final-fit-only
    form's fits (the stored explicit ones, and the closed form from this study's base fits)."""
    V = {o: {k: v.copy() for k, v in F[o].items()} for o in FS4}
    Vc = {o: {k: v.copy() for k, v in Fc[o].items()} for o in FS4}
    ch = np.flatnonzero(q != "00")
    if not len(ch):
        return V, Vc, 0
    Gs = {k: np.full((len(ch), 8), np.nan) for k in CAND_KEYS}
    for k in ("p1O", "p2O"):
        Gs[k] = np.zeros((len(ch), 8), bool)
    for o in (["wide"] if which == 3 else ["02", "20", "22"]):
        w = q[ch] != "00" if which == 3 else q[ch] == o
        if not w.any():
            continue
        for k in CAND_KEYS:
            Gs[k][w] = Cs[o][k][ch[w]]
    srcs = inner_p(Gs, FS_IN)
    Ds = {k: Dall[k][ch] for k in ("ot", "ids", "truth", "covdiag") if k in Dall}
    for o in FS4:
        for fi in FS_IN:
            src, nsk = srcs[fi]
            U, Vv, R_, Z = (B[f"o{o}_{k}"][ch].copy() for k in "UVRZ")
            Oa = B[f"o{o}_O"][ch].copy()
            for k_, A_ in (("U", U), ("V", Vv), ("R", R_), ("Z", Z)):
                A_[:, INNER] = src[k_][:, INNER]
            Oa[:, INNER] = src["O"][:, INNER]
            d, chi2, nc = M.estimate(with_code(Ds, R_, Z), U, Vv, R_, Z, table=T)
            V[o][f"{fi}_d"][ch] = d
            V[o][f"{fi}_chi2"][ch] = np.where(np.isfinite(chi2), chi2, 0.0)
            V[o][f"{fi}_nc"][ch] = nc
            V[o][f"{fi}_nsk"][ch] = nsk
            V[o][f"{fi}_O"][ch] = Oa
            V[o][f"{fi}_used"][ch] = np.isfinite(U)
    for b in BASES:
        src, _ = srcs[b]
        U, Vv, R_, Z = (B[f"o00_{k}"][ch].copy() for k in "UVRZ")
        for k_, A_ in (("U", U), ("V", Vv), ("R", R_), ("Z", Z)):
            A_[:, INNER] = src[k_][:, INNER]
        d, chi2, _, rec = fit_rec(M, Ds, U, Vv, R_, Z, T)
        for o in FS4:
            for fi in FS_IN:
                if base_of(fi) != b:
                    continue
                mask = mask_of(o, fi)
                Vc[o][f"{fi}_d"][ch] = d - rec.dd[:, mask]
                Vc[o][f"{fi}_chi2"][ch] = chi2 - rec.dchi[:, mask]
                for k in ("nc", "O", "used", "nsk"):
                    Vc[o][f"{fi}_{k}"][ch] = V[o][f"{fi}_{k}"][ch]
    return V, Vc, len(ch)


def remedy(a):
    wd_guard()
    tb = pickle.load(open(TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    B = dict(np.load(out_path(f"{a.set}_base.npz")))
    F, fids, _ = combi.load_fs(a.set)
    F = {o: F[o] for o in FS4}
    Dall = fu2.load(combi.set_files(a.set), [R0])
    assert np.array_equal(fids, Dall["ids"][:, :3].astype(np.int32))
    Cs = {}
    for o, nm in (("02", "step1_o02"), ("20", "step1_o20"), ("22", "step1_o22"), ("wide", "wide")):
        Z_ = np.load(out_path(f"{a.set}_{nm}.npz"))
        Cs[o] = {k: Z_[k] for k in CAND_KEYS}
    Fc = closed_forms(F, B)["c"]
    for k in [k for k in B if k.endswith("_dd") or k.endswith("_dchi")]:
        del B[k]
    if a.set == "val":
        points = [(w, c) for w in (1, 2, 3) for c in GRID]
    else:
        pk = json.load(open(out_path("remedy_picks.json")))
        points = [(int(w), p_["c"]) for w, p_ in pk["per remedy"].items() if p_["c"] is not None]
    out, info = {}, {}
    for which, c in points:
        q = projection_choice(B, 1 if which == 1 else 2, c)
        V, Vc, nch = remedy_fits(M, T, Dall, B, F, Fc, Cs, q, which)
        oi, ii, kept = combi.pick_keys(V, FS4, FS_IN, PRICE)
        out[f"r{which}_c{c:g}_d"] = kept["d"].astype(np.float32)
        out[f"r{which}_c{c:g}_O"] = kept["O"]
        out[f"r{which}_c{c:g}_cf_d"] = combi.pick_keys(Vc, FS4, FS_IN, PRICE)[2]["d"].astype(np.float32)
        # extra lines (not declared, no choice): the same remedy with the final fit of outer top or skip, never both (27)
        out[f"r{which}_c{c:g}_n27_d"] = combi.pick_keys(V, FS4[:3], FS_IN, PRICE)[2]["d"].astype(np.float32)
        out[f"r{which}_c{c:g}_n27cf_d"] = combi.pick_keys(Vc, FS4[:3], FS_IN, PRICE)[2]["d"].astype(np.float32)
        info[f"remedy {which}, c {c:g}: tracks on another projection"] = nch
        print(time.strftime("%H:%M:%S"), "remedy", which, "c", c, "tracks moved", nch, flush=True)
        del V, Vc
        gc.collect()
    out["ids"] = Dall["ids"][:, :3].astype(np.int32)
    out["info"] = np.array(json.dumps(info))
    np.savez(out_path(f"{a.set}_remedy.npz"), **out)


RLBL = {1: "outer cluster checked against the OT-only projection before step 1",
        2: "step-1 projection without the worst outer surface",
        3: "narrowed window widened to cover both projections"}


def evalr(a):
    set_ = a.set
    D = fitc.load_role(combi.set_files(set_), [])
    ids = D["ids"][:, :3].astype(np.int32)
    F, fids, _ = combi.load_fs(set_)
    V = {o: dict(np.load(os.path.join(EV, f"{PC}_{set_}_o{o}.npz"))) for o in FS4}
    Rm = dict(np.load(out_path(f"{set_}_remedy.npz")))
    for arr in [fids, Rm["ids"]] + [V[o]["ids"] for o in FS4]:
        assert np.array_equal(arr, ids), "not aligned"
    est = {"today|x": D["ot"] + combi.pick_keys(F, ["00"], FS_IN, PRICE)[2]["d"].astype(np.float64),
           "fs36|x": D["ot"] + combi.pick_keys(F, FS4, FS_IN, PRICE)[2]["d"].astype(np.float64),
           "fs27|x": D["ot"] + combi.pick_keys(F, FS4[:3], FS_IN, PRICE)[2]["d"].astype(np.float64),
           "rr36|x": D["ot"] + combi.pick_keys(V, FS4, FS_IN, PRICE)[2]["d"].astype(np.float64)}
    rnames = sorted(k[:-2] for k in Rm if k.endswith("_d"))
    for r in rnames:
        est[r] = D["ot"] + Rm[f"{r}_d"].astype(np.float64)
    pairs = [(r, "fs36|x") for r in rnames] + [(r, "rr36|x") for r in rnames] + [(r, "fs27|x") for r in rnames if "_n27" in r]
    n1 = int((D["sample"] == 0).sum())
    res = {}
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Ds = {k: v[sl] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(D["ot"])}
        es = {n: e[sl] for n, e in est.items()}
        names, cw = col_widths(Ds, es, a.nboot)
        res[lab] = {"widths": combi.evaluate2(Ds, es, "today|x", a.nboot, pairs),
                    "shares": shares(names, cw, "today|x", ["fs36|x"] + rnames, "rr36|x")}
    W = res["combined"]["widths"]

    def colv(n, col):
        met, k = ("prompt z0", "w95") if col == "prompt z0 95 %" else (col, "core")
        return W[n][met][k], W[n][met].get("vs fs36|x", {}).get(k), W[n][met].get("vs fs36|x", {}).get(f"{k}_err")
    out = {"set": set_, "results": res, "labels": RLBL, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    if set_ == "val":
        per = {}
        for w in (1, 2, 3):
            cand = []
            for c in GRID:
                nm = f"r{w}_c{c:g}"
                vals = [colv(nm, col) for col in DEC]
                adm = all(dv is None or dv <= 2 * de for _, dv, de in vals)
                score = float(np.mean([v / colv("fs36|x", col)[0] for (v, _, _), col in zip(vals, DEC)]))
                cand.append({"c": c, "admissible": adm, "mean ratio to the final-fit-only form": score})
            ok = [x for x in cand if x["admissible"]]
            best = min(ok, key=lambda x: x["mean ratio to the final-fit-only form"]) if ok else None
            per[str(w)] = {"grid": cand, "c": best["c"] if best else None,
                           "mean ratio": best["mean ratio to the final-fit-only form"] if best else None}
        valid = {w: p for w, p in per.items() if p["c"] is not None}
        overall = min(valid, key=lambda w: valid[w]["mean ratio"]) if valid else None
        out["picks"] = {"per remedy": per, "overall": overall}
        json.dump(out["picks"], open(out_path("remedy_picks.json"), "w"), indent=1)
    json.dump(out, open(out_path(f"evalr_{set_}.json"), "w"), indent=1)
    print("##### evalr", set_)
    for n in est:
        w = W[n]
        v = w["prompt z0"].get("vs fs36|x")
        s = f" | vs fs36: z0 {v['core']:+.2f}±{v['core_err']:.2f} bc {w['b/c d0']['vs fs36|x']['core']:+.2f}±{w['b/c d0']['vs fs36|x']['core_err']:.2f}" if v else ""
        print(f"  {n:14s} bc {w['b/c d0']['core']:5.2f} z0 {w['prompt z0']['core']:6.2f} ({w['prompt z0']['w95']:5.0f}) displ {w['displaced d0']['core']:5.0f} "
              f"pd0 {w['prompt d0']['core']:5.2f}{s}")
    if set_ == "val":
        print(json.dumps(out["picks"], indent=0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["base", "merge", "step1", "evala", "mech", "wide", "remedy", "evalr"])
    ap.add_argument("--set", choices=["val", "test"], required=True)
    ap.add_argument("--outer", default="00")
    ap.add_argument("--files", default="")
    ap.add_argument("--nboot", type=int, default=200)
    a = ap.parse_args()
    os.makedirs(OUTD, exist_ok=True)
    {"base": base, "merge": merge, "step1": step1, "evala": evala, "mech": mech, "wide": wide, "remedy": remedy, "evalr": evalr}[a.cmd](a)


if __name__ == "__main__":
    main()
