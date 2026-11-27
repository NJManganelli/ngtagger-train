"""The fit review's fix package in the adopted chain (plan: doc-archive/br-gbl/FIX_PACKAGE.md). Detector scenario AAAA,
input tracks _OT, output tracks _BRGBL. Every fix is a switch of a line (LINES); one line per process (the fixes patch
module functions).

  python -B fixchain.py fetch --cross old|new --files ttbar:9,...      # stage 1 from the nano (+ checks for 'old')
  python -B fixchain.py line --line NAME [--files ...] [--thr X]       # tables from the training cache, then the files
Outputs (internal disk): cache/fetch_<cross>_<file>.npz, chain/AAAA_none_rkmx_out_d3_n50c_<line>/<file>.npz
(tracks_BRGBL keys + otop_used, otop_own, and for validation side/<line>_<file>.npz with the 27 combinations).
Truth: labels, the tables' true clusters, the error fits (training files) and evaluation only.
"""
from __future__ import annotations

import argparse
import gc
import json
import multiprocessing as mp
import os
import pickle
import resource
import sys
import threading
import time

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/br_gbl_skips"))
import adopted_chain as AC     # noqa: E402  (imports brgbl_chain: DRB_SPLIT=mixed, threads, the study path)
import brgbl_chain as BC       # noqa: E402

import numpy as np             # noqa: E402
import psutil                  # noqa: E402
import xgboost as xgb          # noqa: E402

import drb                     # noqa: E402
import fitc                    # noqa: E402
import fu2                     # noqa: E402
import fu2c                    # noqa: E402
import fu3                     # noqa: E402
import partb                   # noqa: E402
import rank                    # noqa: E402
import window_occupancy as WO  # noqa: E402
import fixpair as FP           # noqa: E402  (the disc pair ranker's rows, labels and inputs, copied from the matrix agent)
from drb import FC             # noqa: E402
import fu2b                    # noqa: E402
from fu2b import PT4           # noqa: E402

sys.path.insert(1, os.path.expanduser("~/smartpixels/scratch_local/fit_review"))
sys.path.insert(1, os.path.expanduser("~/smartpixels/scratch_local/ot_covariance_bits"))
import r10_errors as R10       # noqa: E402  (CumMaterial, residuals, regress: the reviewer's error regression)
import ocb                     # noqa: E402  (the covariance study's calibration, for the 1/R levelling)

BASE = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes")
CACHE, CHAIN, EVAL, SIDE = (os.path.join(BASE, d) for d in ("cache", "chain", "eval", "side"))
RF = "rkmx_out_d3_n50"                         # the outer forests (rank.py); the chain ranks 8 / 4 / 8 / 4 of their slots
INNER, OUTER, THR = partb.INNER, partb.OUTER, partb.THR
OCAP98 = {2: 8, 3: 4, 6: 8, 7: 4}
STORE = drb.SLOTS                               # stored nearest per surface (64/32/16/4/64/32/16/8), as build_cand
HALF_Z = {1: 19.94, 2: 20.07, 3: 20.07, 4: 20.07}
DISC_RMAX = {"old": 16.0, "new": 16.5}
LADDER_R = np.array([[2.7778, 3.3035], [5.9134, 6.4188], [10.2325, 10.7496], [14.4232, 14.9306]])   # training medians
KAPPA = 0.6535 / 0.8487                          # the prior's trimming factor, variance
TRAIN = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
VAL = drb.SPLIT["val"] + drb.SPLIT["val_htt"]
TEST = drb.SPLIT["test"] + drb.SPLIT["test_htt"]
ALL = BC.ALL

LINES = {
    "rebuild": dict(zbits=None, zfix=False, zrule="model", cross="old", dz=False, err=False, price=100.0, thr=25.0),
    "fix1": dict(zbits=2, zfix=True, zrule="model", cross="old", dz=False, err=False, price=100.0, thr=25.0),
    "fix12": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=False, err=False, price=100.0, thr=25.0),
    "fix123": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=False, price=100.0, thr=25.0),
    "fix1234": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=True, price=100.0, thr=25.0),
    "fix12345": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune"),
    "bits0": dict(zbits=0, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune"),
    "bits3": dict(zbits=3, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune"),
    "bits4": dict(zbits=4, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune"),
    "bits2c": dict(zbits=2, zfix=True, zrule="copy", cross="new", dz=True, err=True, price="retune", thr="retune"),
    "bits3c": dict(zbits=3, zfix=True, zrule="copy", cross="new", dz=True, err=True, price="retune", thr="retune"),
    "bits4c": dict(zbits=4, zfix=True, zrule="copy", cross="new", dz=True, err=True, price="retune", thr="retune"),
    "bits2r": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", disc_only=True),
    "bits3r": dict(zbits=3, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", disc_only=True),
    "bits4r": dict(zbits=4, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", disc_only=True),
    "win99": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", fetch="new99"),
    "pair99": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", fetch="new99p"),
    "final": dict(zbits=3, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", fetch="new99qs53",
                  disc_only=True),
    "final2r": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", fetch="new99qs53",
                    disc_only=True),
    "final2": dict(zbits=2, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", fetch="new99qs53"),
    "final84": dict(zbits=3, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", fetch="new99q",
                    disc_only=True),
    "pair99b3r": dict(zbits=3, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune", fetch="new99p",
                      disc_only=True),
    # the CMSSW port's reference (CMSSW_PORT_PLAN.md, package 1): the final line with the stable phi sort (ties in
    # cluster-table order) and the hardware read widths on the outer surfaces
    "port": dict(zbits=3, zfix=True, zrule="model", cross="new", dz=True, err=True, price="retune", thr="retune",
                 fetch="new99qs53str", disc_only=True, phi_sort="stable", avoid_invalid=True),
}
RETUNE = os.path.join(EVAL, "retune_pick.json")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def guard_disk():
    if BC.disk_free_mb() < 12288:
        raise SystemExit("internal disk below 12 GB free: not starting")
    st = os.statvfs("/Volumes/WDMac")
    if st.f_bavail * st.f_frsize / 1e9 < 5.0:
        raise SystemExit("WDMac below 5 GB free: not starting")


def tagf(s, f):
    return f"{s}_f{f:02d}"


# ---------------------------------------------------------------------------------------------- the switches (patches)
_CROSS0, _PRED0, _PRIOR0, _WITHCODE0 = WO.crossing, fu2.pred, fu2.prior, fu2c.with_code
_FLIPS0 = fu2b.Table.flips


def flips_dz(S, sg):
    """The mirror for the tables when the disc difference is dz: a z-type coordinate on every surface, so v flips sign
    for eta < 0 on discs as on the barrel (fu2b.Table.flips does it for the barrel only)."""
    fin = np.concatenate([[np.ones_like(sg), sg] for s in S]).T
    fout = np.column_stack([np.ones_like(sg), sg, np.ones_like(sg), np.ones_like(sg), sg])
    return fin, fout
STATE = {"cross": "old", "zc": None, "level": None, "phi_sort": "quicksort"}


def crossing(s, tr):
    """The crossing rule of the line: 'old' = today's; 'new' = the module ends at either ladder radius (barrel) and
    3.0-16.5 cm (discs)."""
    if STATE["cross"] == "old":
        return _CROSS0(s, tr)
    if s < 10:
        rref = np.full(len(tr["pt"]), WO.BARREL_R[s])
        ok = np.zeros(len(rref), bool)
        for r in LADDER_R[s - 1]:
            ok |= np.abs(FC.z_at_r(np.full(len(rref), r), tr["z0"], tr["tanL"], tr["rInv"])) < HALF_Z[s]
        return ok, rref
    zs = np.sign(tr["tanL"]) * WO.DISC_Z[s]
    rref = FC.r_at_z(zs, tr["z0"], tr["tanL"], tr["rInv"])
    ok = np.isfinite(rref) & (rref > WO.DISC_R[0]) & (rref < DISC_RMAX["new"])
    return ok, np.where(ok, rref, 5.0)


def pred_dz(disc, r, z, P):
    """Disc difference as dz at the cluster's radius: the barrel form for every surface."""
    return _PRED0(np.zeros_like(np.asarray(disc), dtype=bool), r, z, P)


def prior_fixed(D, AB, per_track=False, calib=None):
    C = _PRIOR0(D, AB, per_track, calib)
    L = STATE["level"]
    if L is not None:
        pt = D["ids"][:, 3]
        hi = pt >= 10.0
        if hi.any():
            eb = np.minimum((np.abs(D["ids"][:, 4]) / 0.1).astype(int), ocb.N_ETA - 1)
            g = ocb.track_group(L["gid"], L["keys"], eb, np.full(len(eb), 3))
            f = np.where(hi, L["f"][g], 1.0)
            C = C.copy()
            C[:, 2, :] *= f[:, None]
            C[:, :, 2] *= f[:, None]
    return C


def with_code(D, R, Z=None):
    E = _WITHCODE0(D, R, Z)
    zc = STATE["zc"]
    if zc is not None:
        cls = zc(D) + 1                                   # 0 = no class
        if zc.disc_only:                                  # the class only on patterns with a disc cluster
            cls = np.where(np.isfinite(R[:, 4:8]).any(1), cls, 0)
        E["ids"] = E["ids"].copy()
        E["ids"][:, 5] = E["ids"][:, 5] + 16 * cls
    return E


def apply(cfg):
    STATE["cross"] = cfg["cross"]
    STATE["phi_sort"] = AC.PHI_SORT = cfg.get("phi_sort", "quicksort")
    WO.crossing = crossing
    fu2.pred = pred_dz if cfg["dz"] else _PRED0
    fu2b.Table.flips = staticmethod(flips_dz) if cfg["dz"] else staticmethod(_FLIPS0)
    fu2.prior = prior_fixed
    AC.with_code = with_code
    fu2c.with_code = with_code


class ZClass:
    """w = z0 x sign(eta) of the OT track; equal-population classes on the matched training tracks; each class's
    model-set z0 = the median w of its training tracks."""

    def __init__(self, w, bits, disc_only=False):
        nq = 2 ** bits
        self.bits, self.n, self.disc_only = bits, nq, disc_only
        self.rep_none = float(np.median(w))
        self.edges = np.quantile(w, np.arange(1, nq) / nq) if nq > 1 else np.array([])
        c = np.searchsorted(self.edges, w, side="right")
        self.rep = np.array([float(np.median(w[c == k])) for k in range(nq)])

    def __call__(self, D):
        w = D["ot"][:, 1] * np.where(D["ids"][:, 4] < 0, -1.0, 1.0)
        return np.searchsorted(self.edges, w, side="right")


# ---------------------------------------------------------------------------------------------- coefficient tables
class ZFull(fu3.FullTable):
    """fu3.FullTable; with a z0 class (the address above the 4 ladder bits): model-computed sets at the class's z0 and
    the disc's mean sub-plane z; 'copy' rule: a sparse key takes the 0-bit training set of its bin."""

    def __init__(self, edges, M, rmed, zc=None, zdisc=None, fallback=None):
        super().__init__(edges, M, rmed, True)
        self.zc, self.zdisc, self.fallback, self.n_copy = zc, zdisc, fallback, 0

    def copy_of(self, e, p_, pat):
        if self.fallback is None:
            return None
        e0 = e % 100 + 100 * ((e // 100) % 16)
        a0 = self.fallback.sum.get((e0, p_, pat))
        if a0 is not None and a0[0] >= 20 and len(a0) <= 3:
            return e0, a0
        return None

    def make(self, e, p_, pat):
        if self.zc is None:
            return super().make(e, p_, pat)
        cp = self.copy_of(e, p_, pat)
        if cp is not None:
            self.n_copy += 1
            return [cp[1][0], cp[1][1].copy(), cp[1][2].copy(), "copy"]
        code = e // 100
        ladder, cls = code % 16, code // 16
        eta = (e % 100 + 0.5) * 0.1
        tl, pt = np.sinh(eta), fu3.PT_REP[p_]
        z0 = self.zc.rep_none if cls == 0 else self.zc.rep[min(cls - 1, self.zc.n - 1)]
        S = [s for s in range(8) if pat >> s & 1]
        Ks, Ps = [], []
        for q in (1.0, -1.0):
            P = np.array([[0.0, z0, q * 0.0114257 / pt, 0.0, tl]])
            U = np.full((1, 8), np.nan)
            R, Z = np.full((1, 8), np.nan), np.full((1, 8), np.nan)
            for s in S:
                if s < 4:
                    R[0, s] = self.rmed[s, ladder >> s & 1]
                    Z[0, s] = FC.z_at_r(R[0, s], z0, tl, P[0, 2])
                else:
                    Z[0, s] = self.zdisc[s]
                    r = FC.r_at_z(Z[0, s], z0, tl, P[0, 2])
                    R[0, s] = r if np.isfinite(r) else 8.0
                U[0, s] = 0.0
            D = {"ot": P, "ids": np.array([[0, 0, 0, pt, eta, code]])}
            got = []
            self.M._estimate(D, U, U.copy(), R, Z, None, None, False, (0, 1), cb=lambda ids, S_, K, Pinv: got.append((K[0], Pinv[0])))
            Ks.append(got[0][0]), Ps.append(got[0][1])
        self.n_synth += 1
        return [1000, 1000 * (Ks[0] + Ks[1]) / 2, 1000 * (Ps[0] + Ps[1]) / 2]


class ZCov(BC.CovTable, ZFull):
    """The final table: brgbl_chain.CovTable (the sets' model covariance for the outputs) with ZFull's address."""

    def __init__(self, edges, M, rmed, zc=None, zdisc=None, fallback=None):
        BC.CovTable.__init__(self, edges, M, rmed, True)
        self.zc, self.zdisc, self.fallback, self.n_copy = zc, zdisc, fallback, 0

    def make(self, e, p_, pat):
        if self.zc is not None:
            cp = self.copy_of(e, p_, pat)
            if cp is not None:
                self.n_copy += 1
                self.fix[(e, p_, pat)] = self.fallback.fix[(cp[0], p_, pat)]
                return [cp[1][0], cp[1][1].copy(), cp[1][2].copy(), "copy"]
        return BC.CovTable.make(self, e, p_, pat)


# ---------------------------------------------------------------------------------------------- stage 1 (fetch)
def fetch_file(sample, f, models, W=None, ocap=None, target_out=0.98, keep_c=False, Wout=None, pair=None, read=None):
    """Stage 1 from the nano, as build_cand / build_table (the window, the 68 %-width distance, the stored slots), with
    the current crossing rule; then the outer forests on the outer slots (caps `ocap`), and with pair = (forest,
    threshold, nearest k per surface) the disc pair ranker on ID3 + ID4 in place of their single scorers. With read
    ({surface index: width}), only the first `width` window clusters in phi order from the window's lower phi edge are
    read on that surface before keep-nearest (the board's read width); the window count stays uncapped. Returns the
    per-track arrays (and the candidate dict, with the single scorers' scores, when keep_c)."""
    W = W or json.load(open(drb.WINDOWS))
    ocap = ocap or OCAP98
    tab = np.load(drb.table_path(sample, f))
    N = len(tab["truth"])
    O = {k: [] for k in ("trk", "sidx", "rank", "feat", "rz", "own", "cidx")}
    cross, nwin, has_own = np.zeros((N, 8), bool), np.zeros((N, 8), np.int16), np.zeros((N, 8), bool)
    n0 = 0
    for cl, tr, ttp, hit in partb.events(sample, f, None):
        nt = len(ttp)
        eta, pt = WO.eta_of(tr), tr["pt"]
        aeta = np.abs(eta)
        for si, s in enumerate(drb.SURF):
            ok, rref = WO.crossing(s, tr)
            tgt = target_out if si in OUTER else 0.98
            Ws = Wout if (si in OUTER and Wout is not None) else W
            Wu, Wv = WO.window(Ws, s, pt, aeta, tgt)
            ok = ok & np.isfinite(Wu) & np.isfinite(Wv)
            tt = np.flatnonzero(ok)
            cross[n0 + tt, si] = True
            cm = np.flatnonzero(cl["surface"] == s)
            if not len(tt) or not len(cm):
                continue
            ctp = cl["tpIdx"][cm]
            has_own[n0 + tt, si] = np.isin(ttp[tt], ctp[ctp >= 0]) & (ttp[tt] >= 0)
            o = np.argsort(cl["globalPhi"][cm], kind=STATE["phi_sort"])
            idx = cm[o]
            ph = cl["globalPhi"][idx]
            ph3, idx3 = np.concatenate([ph - 2 * np.pi, ph, ph + 2 * np.pi]), np.concatenate([idx, idx, idx])
            phiref = FC.phi_at_r(rref[tt], tr["phi"][tt], tr["d0"][tt], tr["rInv"][tt])
            dphi = Wu[tt] / np.maximum(rref[tt] - 1.0, 1.0) + 0.02
            lo, hi = np.searchsorted(ph3, phiref - dphi), np.searchsorted(ph3, phiref + dphi)
            n = hi - lo
            k = np.repeat(np.arange(len(tt)), n)
            pos = np.repeat(lo, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
            ci, ti = idx3[pos], tt[k]
            u, v = WO.residuals(s, cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci], tr, ti)
            inside = (np.abs(u) < Wu[ti]) & (np.abs(v) < Wv[ti])
            ci, ti, u, v = ci[inside], ti[inside], u[inside], v[inside]
            if not len(ci):
                continue
            np.add.at(nwin[n0:n0 + nt, si], ti, 1)
            if read is not None and si in read:                    # ti is grouped by track, each group in phi order
                st = np.r_[0, np.flatnonzero(np.diff(ti)) + 1]
                rp = np.arange(len(ti)) - np.repeat(st, np.diff(np.r_[st, len(ti)]))
                rd = rp < read[si]
                ci, ti, u, v = ci[rd], ti[rd], u[rd], v[rd]
            r = cl["globalR"][ci]
            dct = np.clip(cl["globalClusterCotTheta"][ci] - tr["tanL"][ti], -50, 50)
            dph = FC.wrap(cl["globalClusterPhi"][ci] - FC.dir_phi_at_r(r, tr["phi"][ti], tr["rInv"][ti]))
            su = rows_w68(Ws, s, "u", pt[ti], aeta[ti])
            sv = rows_w68(Ws, s, "v", pt[ti], aeta[ti])
            od = np.lexsort((np.hypot(u / su, v / sv), ti))
            tio = ti[od]
            start = np.r_[0, np.flatnonzero(np.diff(tio)) + 1]
            rk = np.arange(len(tio)) - np.repeat(start, np.diff(np.r_[start, len(tio)]))
            keep = rk < STORE[s]
            od, tio, rk = od[keep], tio[keep], rk[keep]
            cio = ci[od]
            O["trk"].append((tio + n0).astype(np.int32))
            O["sidx"].append(np.full(len(tio), si, np.int8))
            O["rank"].append(rk.astype(np.int16))
            O["feat"].append(np.column_stack([u[od], v[od], dct[od], dph[od]]).astype(np.float32))
            O["rz"].append(np.column_stack([r[od], cl["globalZ"][cio]]).astype(np.float32))
            O["own"].append((ttp[tio] >= 0) & (cl["tpIdx"][cio] == ttp[tio]))
            O["cidx"].append(cio.astype(np.int32))
        n0 += nt
    assert n0 == N
    c = {k: np.concatenate(v) for k, v in O.items()}
    od = np.lexsort((c["rank"], c["sidx"], c["trk"]))
    c = {k: v[od] for k, v in c.items()}
    c.update(t_ot=tab["ot"], t_nwin=nwin, t_cross=cross)
    # the outer forests on the outer slots (caps as rank.py resel), top and second
    score = np.full(len(c["trk"]), -1.0, np.float32)
    for si in OUTER:
        k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < ocap[si]))
        for j in range(0, len(k), 200_000):
            score[k[j:j + 200_000]] = models[si].inplace_predict(rank.features(c, "out", k[j:j + 200_000]))
    c["score"] = score
    i1, i2, s1, s2 = rank.top2(c, score)
    i2[s2 < 0], s2[s2 < 0] = -1, np.nan
    out = {"ids": tab["ids"], "ot_feat": tab["ot"].astype(np.float32), "truth": tab["truth"], "refit": tab["refit"],
           "cross": cross, "nwin": nwin, "has_own": has_own}
    if pair is not None:
        # the discs from the pair ranker only: for disc-pair tracks the best-scored pair's members if its score reaches
        # the threshold, else neither disc; no second choice on the discs (the matrix agent's selections for the chain,
        # owslots.layoutsel). Any other track keeps no disc choice either.
        ptype, ba, bb, bs = pair_choice(c, pair[0], pair[2])
        mp, take = ptype == 1, bs >= pair[1]
        for si, x in ((6, ba), (7, bb)):
            i1[:, si], s1[:, si], i2[:, si], s2[:, si] = -1, np.nan, -1, np.nan
            ch = mp & take & (x >= 0)
            i1[ch, si], s1[ch, si] = x[ch], 1.0
        out["pair_score"], out["pair_type"] = bs, ptype.astype(np.int8)
    for pre, idx, sc in (("o", i1, s1), ("o2", i2, s2)):
        ok = idx >= 0
        j = np.maximum(idx, 0)
        A = {key: np.full((N, 8), np.nan, np.float32) for key in "UVRZS"}
        G = np.full((N, 8, 2), np.nan, np.float32)
        Oo = np.zeros((N, 8), bool)
        Cc = np.full((N, 8), -1, np.int32)
        for si in OUTER:
            w = ok[:, si]
            Cc[:, si] = np.where(w, c["cidx"][j[:, si]], -1)
            A["U"][:, si] = np.where(w, c["feat"][j[:, si], 0], np.nan)
            A["V"][:, si] = np.where(w, c["feat"][j[:, si], 1], np.nan)
            A["R"][:, si] = np.where(w, c["rz"][j[:, si], 0], np.nan)
            A["Z"][:, si] = np.where(w, c["rz"][j[:, si], 1], np.nan)
            A["S"][:, si] = np.where(w, sc[:, si], np.nan)
            G[:, si] = np.where(w[:, None], c["feat"][j[:, si], 2:4], np.nan)
            Oo[:, si] = w & c["own"][j[:, si]]
        for key in "UVRZS":
            out[f"{pre}{key}"] = A[key]
        out[f"{pre}G"], out[f"{pre}O"], out[f"{pre}C"] = G, Oo, Cc
    # the first own cluster per surface in the stored slots (the tables' true clusters, as fu2.load)
    first = np.full((N, 8), -1, np.int64)
    k = np.flatnonzero(c["own"])[::-1]
    first[c["trk"][k], c["sidx"][k]] = k
    ok, j = first >= 0, np.maximum(first, 0)
    for key, arr in (("U", c["feat"][:, 0]), ("V", c["feat"][:, 1]), ("R", c["rz"][:, 0]), ("Z", c["rz"][:, 1]),
                     ("A", c["feat"][:, 2]), ("B", c["feat"][:, 3])):
        out[f"t{key}"] = np.where(ok, arr[j], np.nan).astype(np.float32)
    return (out, c) if keep_c else out


PAIR_KINDS = {"6x4": {2: 4, 3: 4, 6: 6, 7: 4},       # nearest 6 on ID3 x nearest 4 on ID4 (the matrix agent's rule pick)
              "4x4": {2: 4, 3: 4, 6: 4, 7: 4}}       # nearest 4 x nearest 4 (the physicist's final choice)
PAIR_TH = [0.1, 0.2, 0.3, 0.4, 0.5]
PAIR_ROWS = 1_000_000


def pair_files(kind):
    return os.path.join(CACHE, f"pairdisc_{kind}_new.ubj"), os.path.join(CACHE, f"pairdisc_{kind}_new.json")


def pair_choice(c, bst, kmap):
    """Per track: pair type, the best-scored candidate's members (index into c, -1 none, -2 not crossed; -3 not a
    disc-pair track) and its score."""
    R, ptype, _ = FP.pair_rows_k(c, kmap, (1,))
    nt = len(c["t_ot"])
    ba, bb, bs = np.full(nt, -3), np.full(nt, -3), np.full(nt, np.nan, np.float32)
    if len(R["trk"]):
        sc = bst.inplace_predict(FP.pair_features(c, R))
        od = np.lexsort((-sc, R["trk"]))
        st = np.r_[0, np.flatnonzero(np.diff(R["trk"][od])) + 1]
        best = od[st]
        ba[R["trk"][best]], bb[R["trk"][best]], bs[R["trk"][best]] = R["a"][best], R["b"][best], sc[best]
    return ptype, ba, bb, bs


def _new99():
    STATE["cross"] = "new"
    WO.crossing = crossing
    return json.load(open(drb.WINDOWS)), json.load(open(WIN_NEW)), outer_models("wide99")


def pair_rows_file(sample, f, kind):
    """Child process: the disc pair ranker's training rows of one file (matched tracks; inputs, label, track)."""
    threading.Thread(target=BC.watchdog, daemon=True).start()
    W0, Wn, models = _new99()
    _, c = fetch_file(sample, f, models, W0, OCAP99, 0.99, keep_c=True, Wout=Wn)
    tru = np.load(drb.table_path(sample, f))["truth"]
    R, _, slots = FP.pair_rows_k(c, PAIR_KINDS[kind], (1,))
    n_all = len(R["trk"])
    k = np.flatnonzero(tru[R["trk"], 0] > 0)
    R = {kk: v[k] for kk, v in R.items()}
    ra, rb = FP.pair_labels(c, R, slots)
    return FP.pair_features(c, R), (ra & rb), R["trk"], len(tru), n_all


def pair_eval_file(sample, f, model_path, kind):
    """Child process: per track the pair choice, the chosen members' own flags, and the disc crossings and own-cluster
    flags (evaluation)."""
    threading.Thread(target=BC.watchdog, daemon=True).start()
    W0, Wn, models = _new99()
    bst = xgb.Booster(model_file=model_path)
    bst.set_param({"nthread": 3})
    out, c = fetch_file(sample, f, models, W0, OCAP99, 0.99, keep_c=True, Wout=Wn)
    ptype, ba, bb, bs = pair_choice(c, bst, PAIR_KINDS[kind])
    own = {si: (x >= 0) & c["own"][np.maximum(x, 0)] for si, x in ((6, ba), (7, bb))}
    # the rank of the first own cluster in the stored slots of each outer surface (-1: none stored), for the slot curve
    N = len(out["ids"])
    orank = np.full((N, 8), -1, np.int16)
    k = np.flatnonzero(c["own"])[::-1]
    orank[c["trk"][k], c["sidx"][k]] = c["rank"][k]
    return {"ptype": ptype, "a": ba, "b": bb, "s": bs, "own6": own[6], "own7": own[7], "cross": out["cross"][:, 6:8],
            "cross_all": out["cross"], "has_own_all": out["has_own"], "own_rank": orank,
            "has_own": out["has_own"][:, 6:8], "matched": out["truth"][:, 0] > 0,
            "single_any": np.isfinite(out["oS"][:, 6:8]) & (out["oS"][:, 6:8] >= THR), "single_own": out["oO"][:, 6:8]}


def disc_right(any_c, own_c, cross, has_own):
    """Right pair on the disc pair: each crossed disc has its own cluster chosen, or nothing chosen where the track has
    no own cluster on it (owslots.disc_right)."""
    r = np.ones(len(cross), bool)
    for j in range(2):
        r &= np.where(cross[:, j], np.where(any_c[:, j], own_c[:, j], ~has_own[:, j]), True)
    return r


def trainpair(a):
    """The disc pair ranker under the new crossing rule on the refit 99 % window: the matrix agent's recipe (50 trees x
    depth 3, about 1M rows of matched tracks), then the threshold by its validation rule (the best right-pair share on
    disc-pair tracks over 0.1-0.5). One child process per file (memory)."""
    guard_disk()
    threading.Thread(target=BC.watchdog, daemon=True).start()
    kind = a.pairk
    model_path, info_path = pair_files(kind)
    assert not os.path.exists(model_path), "trained already; nothing is overwritten"
    rng = np.random.default_rng(3)
    X, Y, keep = [], [], None
    ctx = mp.get_context("spawn")
    with ctx.Pool(1, maxtasksperchild=1) as pool:
        for s_, f in TRAIN:
            x, y, trk, nt, n_all = pool.apply(pair_rows_file, (s_, f, kind))
            if keep is None:                              # from the first file's candidate count, as owslots.train_pair
                keep = min(1.0, PAIR_ROWS / max(n_all * len(TRAIN), 1))
            kt = rng.random(nt) < keep
            X.append(x[kt[trk]]), Y.append(y[kt[trk]])
            del x, y, trk
            log("trainpair rows", s_, f, "resident GB", rss())
    x, y = np.concatenate(X), np.concatenate(Y).astype(np.float32)
    del X, Y
    par = {"tree_method": "hist", "max_depth": 3, "eta": 0.3, "nthread": 3, "max_bin": 256, "min_child_weight": 20,
           "subsample": 0.8, "objective": "binary:logistic", "seed": 1}
    dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
    bst = xgb.train(par, dm, 50)
    bst.save_model(model_path)
    df = bst.trees_to_dataframe()
    info = {"rows": int(len(y)), "track share used": keep, "right share": float(y.mean()), "split nodes": int((df.Feature != "Leaf").sum()),
            "nearest k (ID3, ID4)": [PAIR_KINDS[kind][6], PAIR_KINDS[kind][7]]}
    del dm, x, y
    with ctx.Pool(1, maxtasksperchild=1) as pool:
        V = [pool.apply(pair_eval_file, (s_, f, model_path, kind)) for s_, f in VAL]
    V = {k: np.concatenate([v[k] for v in V]) for k in V[0]}
    m = V["matched"] & (V["ptype"] == 1)
    scan = {}
    for th in PAIR_TH:
        take = V["s"] >= th
        any_c = np.column_stack([take & (V["a"] >= 0), take & (V["b"] >= 0)])
        own_c = np.column_stack([take & V["own6"], take & V["own7"]])
        r = disc_right(any_c, own_c, V["cross"], V["has_own"])[m]
        scan[th] = [float(r.mean()), float(np.sqrt(r.mean() * (1 - r.mean()) / len(r)))]
    th = max(PAIR_TH, key=lambda x_: scan[x_][0])
    # the slot curve on the refit 99 % window under the new crossing (validation, matched crossings with an own cluster
    # on the surface): own cluster beyond the nearest k of the stored slots, % of crossings
    curve = {}
    for si in OUTER:
        cr = V["cross_all"][:, si] & V["matched"]
        ho = cr & V["has_own_all"][:, si]
        rk = V["own_rank"][:, si]
        curve[drb.NAME[drb.SURF[si]]] = {"crossings": int(cr.sum()), "own not in the stored slots": round(100 * float((ho & (rk < 0)).sum()) / cr.sum(), 3),
                                          "own beyond the nearest k, k = 1..stored": [round(100 * float((ho & (rk >= kk)).sum()) / cr.sum(), 3)
                                                                                      for kk in range(1, STORE[drb.SURF[si]] + 1)]}
    info["slot curve on the new window (validation, %)"] = curve
    rs = disc_right(V["single_any"], V["single_any"] & V["single_own"], V["cross"], V["has_own"])[m]
    info.update({"disc-pair tracks (validation, matched)": int(m.sum()), "threshold scan (validation, right pair)": scan,
                 "threshold": th, "single scorers at 16 / 8, the same tracks": [float(rs.mean()), float(np.sqrt(rs.mean() * (1 - rs.mean()) / len(rs)))]})
    json.dump(info, open(info_path, "w"), indent=1)
    log("trainpair", kind, json.dumps(info))


def rows_w68(W, s, comp, pt, aeta):
    rows = W["surfaces"][WO.NAME[s]]
    cc = np.minimum((aeta / WO.ETA_CELL).astype(int), WO.N_CELL - 1)
    a = np.array([r[comp][0] if r else np.nan for r in rows])[cc]
    b = np.array([r[comp][1] if r else np.nan for r in rows])[cc]
    return np.sqrt(a ** 2 + (b / pt) ** 2)


def outer_models(kind="today"):
    ms = {}
    for si in OUTER:
        path = os.path.join(drb.OUT, "models", f"{RF}_{drb.NAME[drb.SURF[si]]}.ubj") if kind == "today" else \
            os.path.join(CACHE, f"wide99new_{drb.NAME[drb.SURF[si]]}.ubj")
        ms[si] = xgb.Booster(model_file=path)
        ms[si].set_param({"nthread": 3})
    return ms


def inner_models():
    """The inner rankers (step 2)."""
    ms = {}
    for si in INNER:
        path = os.path.join(drb.OUT, "models", f"step2_rkmx_out_d3_n50c_g_slots8-4-8-4_{drb.NAME[drb.SURF[si]]}.ubj")
        ms[si] = xgb.Booster(model_file=path)
        ms[si].set_param({"nthread": 3})
    return ms


def pair_model(kind):
    """(forest, threshold, nearest k) of the disc pair ranker."""
    mpath, ipath = pair_files(kind)
    th = json.load(open(ipath))["threshold"]
    b = xgb.Booster(model_file=mpath)
    b.set_param({"nthread": 3})
    return b, th, PAIR_KINDS[kind]


WIN_NEW = os.path.join(CACHE, "windows_new.json")
OCAP99 = {2: 8, 3: 4, 6: 16, 7: 8}
OCAP_FINAL = {2: 5, 3: 3, 6: 16, 7: 8}              # the physicist's IL3 5 and IL4 3 (the discs go to the pair ranker)
READ_FINAL = {2: 32, 3: 16, 6: 48, 7: 32}           # the board's read widths IL3, IL4, ID3, ID4 (ALGORITHM.md stage 1)
TCAP99 = {2: 16, 3: 4, 6: 16, 7: 8}                 # training rows, as the matrix agent's recipe at 99 %


def pairs99(a):
    """The own pairs of today's window fit (TTbar 1, 2, 3, 5) under the new crossing rule, and today's fit procedure
    at 98 % and 99 % (owpr.windows, copied), into cache/windows_new.json. With --check-old: the same under today's
    rule into cache/windows_check_old.json, with the largest parameter difference from today's file."""
    guard_disk()
    STATE["cross"] = "old" if a.check_old else "new"
    WO.crossing = crossing
    P = np.concatenate([WO.own_pairs(f) for f in (1, 2, 3, 5)])
    old = json.load(open(drb.WINDOWS))
    res = dict(old)
    res["targets"] = [0.98, 0.99]
    res["surfaces"] = {}
    info = {"own pairs": int(len(P)), "own pairs per surface": {WO.NAME[s_]: int((P[:, 0] == s_).sum()) for s_ in WO.SURF}}
    for s_ in WO.SURF:
        Q = P[P[:, 0] == s_]
        cell = np.minimum((Q[:, 2] / WO.ETA_CELL).astype(int), WO.N_CELL - 1)
        groups = WO.cell_groups(np.bincount(cell, minlength=WO.N_CELL))
        class_groups = []
        for k, plo in enumerate(WO.PT_CLASSES):
            phi_ = WO.PT_CLASSES[k + 1] if k + 1 < len(WO.PT_CLASSES) else 1e9
            mk = (Q[:, 1] >= plo) & (Q[:, 1] < phi_)
            class_groups.append(WO.cell_groups(np.bincount(cell[mk], minlength=WO.N_CELL)))
        rows = []
        for c, (lo, hi) in enumerate(groups):
            m = (cell >= lo) & (cell <= hi)
            if m.sum() < 50:
                rows.append(None)
                continue
            row = {"cells_pooled": [lo, hi], "n_pairs": int(m.sum()), "u": WO.fit_w68(Q[m, 1], Q[m, 3]),
                   "v": WO.fit_w68(Q[m, 1], Q[m, 4]), "shape": {}, "f": {}}
            for t in (0.98, 0.99):
                qd = 1 - (1 - t) / 2
                su, sv = WO.fit_w68(Q[m, 1], Q[m, 3], qd), WO.fit_w68(Q[m, 1], Q[m, 4], qd)
                row["shape"][str(t)] = {"u": su, "v": sv}
                row["f"][str(t)] = []
                base = None
                for k, plo in enumerate(WO.PT_CLASSES):
                    phi_ = WO.PT_CLASSES[k + 1] if k + 1 < len(WO.PT_CLASSES) else 1e9
                    glo, ghi = class_groups[k][c]
                    mm = (cell >= glo) & (cell <= ghi) & (Q[:, 1] >= plo) & (Q[:, 1] < phi_)
                    zu = np.abs(Q[mm, 3]) / WO.w68(su, Q[mm, 1])
                    zv = np.nan_to_num(np.abs(Q[mm, 4]) / WO.w68(sv, Q[mm, 1]), nan=np.inf)
                    tt = min(t + WO.MARGIN + min(np.sqrt(t * (1 - t) / max(mm.sum(), 1)), WO.MARGIN), 0.9995)
                    if k == 0:
                        base = WO.min_area_factors(zu, zv, tt) if mm.sum() >= 50 else None
                        row["f"][str(t)].append(base)
                    elif base is None or mm.sum() < 50:
                        row["f"][str(t)].append(base)
                    else:
                        qd2 = 1 - (1 - tt) / 2
                        row["f"][str(t)].append([float(np.quantile(zu, qd2)) * (1 + 1e-9),
                                                 float(np.quantile(zv[np.isfinite(zv)], qd2)) * (1 + 1e-9)])
            rows.append(row)
        res["surfaces"][WO.NAME[s_]] = rows
        info[f"{WO.NAME[s_]}: |eta| cells with a window (today / new)"] = [sum(1 for r in old["surfaces"][WO.NAME[s_]] if r), sum(1 for r in rows if r)]
        for t in ("0.98", "0.99"):                   # against today's file (owpr.windows' check)
            dif = 0.0
            for r_new, r_old in zip(rows, old["surfaces"][WO.NAME[s_]]):
                if r_new is None or r_old is None:
                    dif = np.inf if (r_new is None) != (r_old is None) else dif
                    continue
                a_ = np.array(list(r_new["shape"][t]["u"]) + list(r_new["shape"][t]["v"]) + [x for f_ in r_new["f"][t] if f_ for x in f_])
                b_ = np.array(list(r_old["shape"][t]["u"]) + list(r_old["shape"][t]["v"]) + [x for f_ in r_old["f"][t] if f_ for x in f_])
                dif = max(dif, float(np.max(np.abs(a_ - b_))) if len(a_) == len(b_) else np.inf)
            info[f"{WO.NAME[s_]} {t}: largest parameter difference from today's file"] = dif
    tag = "check_old" if a.check_old else "new"
    json.dump(res, open(os.path.join(CACHE, "windows_check_old.json") if a.check_old else WIN_NEW, "w"), indent=1)
    json.dump(info, open(os.path.join(CACHE, f"windows_{tag}_info.json"), "w"), indent=1)
    log("pairs99", json.dumps(info))


def train99(a):
    """The outer forests on the refit 99 % window under the new crossing rule (the matrix agent's recipe: 50 trees x
    depth 3, today's inputs and parameters, rows of matched tracks on the nearest 16 / 4 / 16 / 8)."""
    guard_disk()
    threading.Thread(target=BC.watchdog, daemon=True).start()
    STATE["cross"] = "new"
    WO.crossing = crossing
    W0, Wn = json.load(open(drb.WINDOWS)), json.load(open(WIN_NEW))
    today = outer_models()
    X = {si: [] for si in OUTER}
    Y = {si: [] for si in OUTER}
    rng = np.random.default_rng(3)
    for s_, f in TRAIN:
        _, c = fetch_file(s_, f, today, W0, OCAP99, 0.99, keep_c=True, Wout=Wn)
        tru = np.load(drb.table_path(s_, f))["truth"]
        c["t_truth"] = tru
        for si in OUTER:
            k = np.flatnonzero((tru[c["trk"], 0] > 0) & (c["sidx"] == si) & (c["rank"] < TCAP99[si]))
            if len(k) * len(TRAIN) > rank.MAX_ROWS:
                k = k[rng.random(len(k)) < rank.MAX_ROWS / (len(k) * len(TRAIN))]
            X[si].append(rank.features(c, "out", k))
            Y[si].append(c["own"][k])
        del c
        gc.collect()
        log("train99 rows", s_, f)
    info = {}
    for si in OUTER:
        x, y = np.concatenate(X[si]), np.concatenate(Y[si]).astype(np.float32)
        X[si] = Y[si] = None
        dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
        par = {"tree_method": "hist", "max_depth": 3, "eta": 0.3, "nthread": 3, "max_bin": 256, "min_child_weight": 20,
               "subsample": 0.8, "objective": "binary:logistic", "seed": 1}
        bst = xgb.train(par, dm, 50)
        bst.save_model(os.path.join(CACHE, f"wide99new_{drb.NAME[drb.SURF[si]]}.ubj"))
        info[drb.NAME[drb.SURF[si]]] = {"rows": int(len(y)), "own share": float(y.mean())}
        del dm, x, y
    json.dump(info, open(os.path.join(CACHE, "wide99new_info.json"), "w"), indent=1)
    log("train99", json.dumps(info))


def fetch(a):
    guard_disk()
    STATE["cross"] = a.cross
    WO.crossing = crossing
    W0 = json.load(open(drb.WINDOWS))
    Wn = json.load(open(WIN_NEW)) if a.win99 else None
    tagc = a.cross + ("99" if a.win99 else "") + ({"6x4": "p", "4x4": "q"}[a.pairk] if a.pair else "") + ("s53" if a.slots53 else "") \
        + ("st" if a.stable else "") + ("r" if a.read else "")
    STATE["phi_sort"] = "stable" if a.stable else "quicksort"
    models = outer_models("wide99" if a.win99 else "today")
    pair = None
    if a.pair:
        assert a.win99 and a.cross == "new"
        pair = pair_model(a.pairk)
    ocap = OCAP_FINAL if a.slots53 else (OCAP99 if a.win99 else OCAP98)
    files = [(s, int(f)) for s, f in (x.split(":") for x in a.files.split(","))] if a.files else ALL
    for s, f in files:
        assert not BC.forbidden(s, f)
        out = fetch_file(s, f, models, W0, ocap, 0.99 if a.win99 else 0.98, Wout=Wn, pair=pair,
                         read=READ_FINAL if a.read else None)
        info = {"tracks": int(len(out["ids"]))}
        if a.pair:
            info["barrel-pair tracks with a disc crossing (no disc choice)"] = int(((out["pair_type"] == 0) & out["cross"][:, 6:8].any(1)).sum())
            info["tracks of no pair type with a disc crossing"] = int(((out["pair_type"] < 0) & out["cross"][:, 6:8].any(1)).sum())
            info["ID3 crossings with more than 48 clusters in the window"] = int((out["cross"][:, 6] & (out["nwin"][:, 6] > 48)).sum())
            info["ID3 crossings"] = int(out["cross"][:, 6].sum())
        if a.cross == "old" and not a.win99:           # checks against today's stored tables and selection
            tab = np.load(drb.table_path(s, f))
            info["cross equal to the stored table"] = float((out["cross"] == tab["cross"]).mean())
            info["window count equal to the stored table"] = float((out["nwin"] == tab["nwin"]).mean())
            info["own-on-surface equal to the stored table"] = float((out["has_own"] == tab["has_own"]).mean())
            cst = rank.load_file(s, f)
            sel = np.load(os.path.join(drb.OUT, "eval", f"sel_{RF}c_{s}_f{f:02d}.npz"))
            for si in OUTER:
                w = sel["i1"][:, si] >= 0
                j = np.maximum(sel["i1"][:, si], 0)
                rz_ref = np.where(w[:, None], cst["rz"][j], np.nan)
                same = (np.isnan(out["oR"][:, si]) & ~w) | ((out["oR"][:, si] == rz_ref[:, 0]) & (out["oZ"][:, si] == rz_ref[:, 1]))
                info[f"outer top equal to the stored selection, {drb.NAME[drb.SURF[si]]}"] = float(same.mean())
                ds = np.abs(np.nan_to_num(out["oS"][:, si], nan=-9) - np.nan_to_num(sel["s1"][:, si], nan=-9))
                info[f"outer top score largest difference, {drb.NAME[drb.SURF[si]]}"] = float(ds.max())
            first = np.full((len(out["ids"]), 8), -1, np.int64)
            k = np.flatnonzero(cst["own"])[::-1]
            first[cst["trk"][k], cst["sidx"][k]] = k
            okf = first >= 0
            tu = np.where(okf, cst["feat"][np.maximum(first, 0), 0], np.nan)
            info["true clusters equal to the stored tables (U)"] = float(np.mean(np.isclose(np.nan_to_num(tu, nan=-9), np.nan_to_num(out["tU"], nan=-9))))
            del cst, tab
        else:
            ref = os.path.join(CACHE, f"fetch_old_{tagf(s, f)}.npz")
            if os.path.exists(ref):
                z = np.load(ref)
                info["crossings added against today's rule, per surface"] = ((out["cross"] & ~z["cross"]).sum(0)).tolist()
                info["crossings removed, per surface"] = ((~out["cross"] & z["cross"]).sum(0)).tolist()
        np.savez_compressed(os.path.join(CACHE, f"fetch_{tagc}_{tagf(s, f)}.npz"), **out)
        log("fetch", tagc, s, f, json.dumps(info), "peak GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3))
        json.dump(info, open(os.path.join(CACHE, f"fetch_{tagc}_{tagf(s, f)}.json"), "w"), indent=1)
        del out
        gc.collect()


# ---------------------------------------------------------------------------------------------- D from the cache
def load_D(cross, files, dz):
    parts = []
    for s, f in files:
        z = dict(np.load(os.path.join(CACHE, f"fetch_{cross}_{tagf(s, f)}.npz")))
        z["sample"] = np.full(len(z["ids"]), 0 if s == "ttbar" else 1)
        parts.append(z)
    Z = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    ot5 = Z["ot_feat"][:, fitc.OT_COL].astype(np.float64)
    D = {"ot": ot5, "ids": Z["ids"].astype(np.float64), "truth": Z["truth"].astype(np.float64), "refit": Z["refit"],
         "has_own": Z["has_own"] & Z["cross"], "sample": Z["sample"],
         "covdiag": Z["ot_feat"][:, [drb.OT_FEAT.index(c) for c in ("ot_cov_d0", "ot_cov_z0", "ot_cov_rInv", "ot_cov_phi", "ot_cov_tanL")]].astype(np.float64)}
    for key in "UVRZAB":
        D[f"truth|{key}"] = Z[f"t{key}"].astype(np.float64)
    if dz:
        D["truth|V"] = to_dz(D["truth|V"], D["truth|R"], D["truth|Z"], ot5)
    return D, Z


def to_dz(V, R, Z, ot):
    """The disc difference as dz at the cluster's radius against the OT helix (fix 3); barrel columns unchanged."""
    V = V.copy()
    for s in (4, 5, 6, 7):
        ok = np.isfinite(V[:, s])
        V[ok, s] = Z[ok, s] - FC.z_at_r(R[ok, s], ot[ok, 1], ot[ok, 4], ot[ok, 2])
    return V


# ---------------------------------------------------------------------------------------------- model and tables
def build(cfg):
    """The model, the final table (with its covariance pass) and the step-1 table of the line, from the training
    cache (matched tracks' true own clusters)."""
    D, _ = load_D(cfg.get("fetch", cfg["cross"]), TRAIN, cfg["dz"])
    mt = D["truth"][:, 0] > 0
    info = {}
    STATE["zc"] = None
    STATE["level"] = None
    AB = fu2.fit_prior(D)
    if cfg["err"]:
        AB = (AB[0] * KAPPA, AB[1] * KAPPA)
        cal = pickle.load(open(ocb.CAL, "rb"))
        med = np.median(cal.base[:, 2])
        STATE["level"] = {"gid": cal.gid, "keys": cal.keys, "f": cal.base[:, 2] / med}
        info["1/R levelling factors at pT >= 10 GeV (5/50/95 %)"] = np.quantile(STATE["level"]["f"], [0.05, 0.5, 0.95]).tolist()
    calib = fu2.fit_calib(D, AB)
    if cfg["err"]:
        M1 = fu2.Model(R10.CumMaterial(1.0), AB, calib)
        xt, ms = R10.residuals(M1, D)
        _, _, inf_free = R10.regress(D, xt, ms)
        dom = [v["k"] for v in inf_free.values() if v["scat_rms_um_by_pT"] and v["scat_rms_um_by_pT"][0] > 3 * v["sigma_m_um"] and not v["pooled"]]
        kg = float(np.median(dom))
        sig, _, _ = R10.regress(D, xt, ms, kfix=kg)
        del xt, ms
        M = fu2.Model(R10.CumMaterial(kg), AB, calib).fit_noise(D)
        M.sig[:, :, :2] = sig
        info["scattering variance scale (global, cumulative log term)"] = kg
        info["measurement errors, u / v um, smallest and largest"] = [float(sig[:, :, 0].min() * 1e4), float(sig[:, :, 0].max() * 1e4),
                                                                      float(sig[:, :, 1].min() * 1e4), float(sig[:, :, 1].max() * 1e4)]
    else:
        M = fu2.Model(fu2.Material(), AB, calib).fit_noise(D)
    Rt = D["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= fu2c.SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > fu2c.SPLIT_R[s]])] for s in range(4)])
    zdisc = dict(fu3.DISC_Z)
    if cfg["zfix"]:
        for s in (4, 5, 6, 7):
            zz = np.abs(D["truth|Z"][mt][:, s])
            zdisc[s] = float(np.nanmean(zz))
    info["disc z of the model-computed sets"] = zdisc
    zc = None
    if cfg["zbits"] is not None:
        w = (D["ot"][:, 1] * np.where(D["ids"][:, 4] < 0, -1.0, 1.0))[mt]
        zc = ZClass(w, cfg["zbits"], cfg.get("disc_only", False))
        info["z0 class boundaries (cm, z0 x sign(eta))"] = zc.edges.tolist()
        info["z0 class model-set z0 (cm)"] = zc.rep.tolist()
    trm = {k: v[mt] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}
    del D
    gc.collect()

    def tables(zc_, fb=None, fb1=None):
        STATE["zc"] = zc_
        T = ZCov(PT4, M, rmed, zc_ if cfg["zfix"] else None, zdisc, fb)
        E = with_code(trm, trm["truth|R"], trm["truth|Z"])
        M.estimate(E, *(E[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
        M.estimate(E, *(E[f"truth|{k}"] for k in "UVRZ"), cb=T.add_fix)
        A = {k: trm[f"truth|{k}"].copy() for k in "UVRZ"}
        for k in A:
            A[k][:, INNER] = np.nan
        T1 = ZFull(PT4, M, rmed, zc_ if cfg["zfix"] else None, zdisc, fb1)
        E1 = with_code(trm, A["R"], A["Z"])
        M.estimate(E1, A["U"], A["V"], A["R"], A["Z"], cb=T1.add)
        del E, E1, A
        return T, T1
    T0 = T10 = None
    if cfg["zrule"] == "copy":
        T0, T10 = tables(None)                                             # the 0-bit tables (address without a class)
    T, T1 = tables(zc, T0, T10)
    STATE["zc"] = zc
    info["final sets from training tracks"] = sum(1 for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20 and len(v) <= 3)
    info["step-1 sets from training tracks"] = sum(1 for k, v in T1.sum.items() if k[1] >= 0 and v[0] >= 20 and len(v) <= 3)
    info["ladder radii"] = rmed.tolist()
    return M, T, T1, rmed, info


class Logged:
    """Counts the final-table sets the base fits address, and which are model-computed or copies."""

    def __init__(self, T):
        self.T, self.keys, self.files, self.fi = T, set(), {}, 0

    def __call__(self, ids, pat, S, K, Pinv):
        res = self.T(ids, pat, S, K, Pinv)
        for code in np.unique(ids[:, 5]):
            kc = np.flatnonzero(ids[:, 5] == code)
            self.T._code = int(code)
            eb, pb, _ = self.T.keys(ids[kc])
            for e, p_ in set(zip(eb.tolist(), pb.tolist())):
                k = (int(e), int(p_), int(pat))
                self.keys.add(k)
                self.files[k] = self.files.get(k, 0) | (1 << self.fi)      # the files that address the set
        return res


# ---------------------------------------------------------------------------------------------- per file
def set_valid(T, e, p_, pat, cache):
    """The invalid-set rule (CMSSW_PORT_PLAN.md 4, ruled 2026-11-27): a set is valid when its P is positive definite
    and, for the final table, its variances are positive. The set is made first if the table would make it."""
    key = (e, p_, pat)
    if key not in cache:
        a = T.sum.get(key)
        if a is None or a[0] < 20:
            a = T.sum[key] = T.make(e, p_, pat)
            T.sum[key].append("model")
        ok = np.linalg.eigvalsh(a[2] / a[0]).min() > 0
        if ok and hasattr(T, "entry_var"):
            ok = bool(np.all(np.asarray(T.entry_var(e, p_, pat)) > 0))
        cache[key] = bool(ok)
    return cache[key]


def valid_tracks(T, D, A, cache):
    """Per track: the set addressed by the clusters of A (U, R, Z) is valid; a track without clusters needs none."""
    E = AC.with_code(D, A["R"], A["Z"])
    eb, pb, _ = fu2b.Table.keys(T, E["ids"])
    e = eb + 100 * E["ids"][:, 5].astype(int)
    pat = (np.isfinite(A["U"]) * (1 << np.arange(8))).sum(1)
    ok = np.ones(len(pat), bool)
    for k in np.unique(np.c_[e, pb, pat][pat > 0], axis=0):
        w = (e == k[0]) & (pb == k[1]) & (pat == k[2])
        ok[w] = set_valid(T, int(k[0]), int(k[1]), int(k[2]), cache)
    return ok


def final_fit_all(M, T, D, C, price, avoid_invalid=False):
    """AC.final_fit, also returning every combination's chi2, skips and correction (for the retune)."""
    n = C.n
    base = {}
    for fi in AC.BASES:
        A = C.arrays("00", fi)
        d, chi2, nc, rec = AC.fit_rec(M, D, A["U"], A["V"], A["R"], A["Z"], T)
        base[fi] = (d, np.where(np.isfinite(chi2), chi2, 0.0), rec.dchi, rec.dd)
        del A, rec
    K = len(C.list)
    chi_all, nsk_all = np.zeros((n, K), np.float32), np.zeros((n, K), np.int8)
    d_all = np.zeros((n, K, 5), np.float32)
    for k, (o, fi) in enumerate(C.list):
        d, chi2, dchi, dd = base[AC.base_of(fi)]
        m_ = AC.mask_of(o, fi)
        nsk_o, nsk_i = C.skips(o, fi)
        chi_all[:, k] = chi2 - dchi[:, m_]
        nsk_all[:, k] = nsk_o + nsk_i
        d_all[:, k] = d - dd[:, m_]
    cost = chi_all.astype(np.float64) + price * nsk_all
    none = np.zeros(n, bool)
    if avoid_invalid:                                    # a combination with an invalid base or own set is unavailable
        cache = {}
        base_ok = {fi: valid_tracks(T, D, C.arrays("00", fi), cache) for fi in AC.BASES}
        for k, (o, fi) in enumerate(C.list):
            ok = base_ok[AC.base_of(fi)] & valid_tracks(T, D, C.arrays(o, fi), cache)
            cost[~ok, k] = np.inf
        none = ~np.isfinite(cost).any(1)
    best = np.argmin(cost, axis=1)                       # the first minimum: ties to the earlier combination
    rows = np.arange(n)
    d_k = np.zeros((n, 5))
    for k, (o, fi) in enumerate(C.list):
        w = best == k
        if w.any():
            d, chi2, dchi, dd = base[AC.base_of(fi)]
            d_k[w] = d[w] - dd[w, AC.mask_of(o, fi)]
    chi_k = chi_all[rows, best].astype(np.float64)
    kept = {key: np.empty_like(v) for key, v in C.top.items()}
    for k, (o, fi) in enumerate(C.list):
        w = np.flatnonzero(best == k)
        if len(w):
            A = C.arrays(o, fi, w)
            for key in kept:
                kept[key][w] = A[key]
    nsk = nsk_all[rows, best]
    if none.any():                                       # no combination available: the OT track
        d_k[none], chi_k[none], nsk[none] = 0.0, 0.0, 0
        for key in kept:
            kept[key][none] = False if key == "O" else np.nan
    return d_k, chi_k, best.astype(np.int16), kept, nsk, (chi_all, nsk_all, d_all), none


def rss():
    return round(psutil.Process().memory_info().rss / 1e9, 3)


def run_file(sample, f, cfg, M, T, T1, models, W, side=False, LT=None, LT1=None, keep=None):
    """Stages 3-8 of one file; with keep (a dict), the intermediate arrays of every stage are put there (the CMSSW
    port's per-stage closure reference, br_gbl_port/portdump.py)."""
    mem = {"start": rss()}
    D, Z = load_D(cfg.get("fetch", cfg["cross"]), [(sample, f)], False)
    n = len(D["ot"])
    Oc = {key: np.where(Z["oS"] >= THR, Z[f"o{key}"], np.nan).astype(np.float64) for key in "UVRZS"}
    Oc["O"] = Z["oO"] & (Z["oS"] >= THR)
    Oc["G"] = np.where((Z["oS"] >= THR)[:, :, None], Z["oG"], np.nan)
    if "oC" in Z:                                          # fetch caches from the line "port" on carry the cluster index
        Oc["C"] = np.where((Z["oS"] >= THR) & (Z["oC"] >= 0), Z["oC"], np.nan)
    if cfg["dz"]:
        Oc["V"] = to_dz(Oc["V"], Oc["R"], Oc["Z"], D["ot"])
    AC.OUTER_CUT, AC.PRICE = cfg["thr"], cfg["price"]
    mem["loaded"] = rss()
    Oc1 = Oc
    step1_invalid = np.zeros(n, bool)
    if cfg.get("avoid_invalid"):                           # step 1 with an invalid set is empty: n = 0, chi2 -1
        step1_invalid = ~valid_tracks(LT1 or T1, D, Oc, {})
        Oc1 = {k: (np.where(step1_invalid[:, None], np.nan, v) if k in "UVRZ" else v) for k, v in Oc.items()}
    d1, chi1, nout, stat, fired, surf, sub, exp = AC.stage4(M, LT1 or T1, D, Oc1)
    mem["step 1 and check"] = rss()
    par = D["ot"] + sub["d"]
    X = AC.recand(sample, f, par, sub["n"], sub["chi"], W, Z["ot_feat"])
    mem["narrowed window"] = rss()
    Ic = AC.inner_choices(X, models, n)
    cross2, nwin2 = X["cross2"], X["nwin2"]
    if keep is not None:
        keep.update(D=D, Z=Z, Oc=Oc, stage4=dict(d1=d1, chi1=chi1, nout=nout, stat=stat, fired=fired, surf=surf, sub=sub),
                    X=X, Ic=Ic)
    del X
    if cfg["dz"]:
        for pre in ("1", "2"):
            Ic[pre]["V"] = to_dz(Ic[pre]["V"], Ic[pre]["R"], Ic[pre]["Z"], D["ot"])
    C = AC.Combinations(Oc, Ic)
    mem["inner ranking"] = rss()
    d, chi, best, kept, nsk, allc, no_comb = final_fit_all(M, LT or T, D, C, cfg["price"], cfg.get("avoid_invalid", False))
    mem["final fit"] = rss()
    otop_used, otop_own = np.isfinite(Oc["U"]), Oc["O"]
    del C
    v = {"par": par, "Ic": Ic, "d": d, "chi": chi, "best": best, "kept": kept, "nsk": nsk, "cross2": cross2, "nwin2": nwin2}
    s1a, s2a = np.full((n, 8), np.nan), np.full((n, 8), np.nan)
    s1a[:, OUTER], s2a[:, OUTER] = Z["oS"][:, OUTER], Z["o2S"][:, OUTER]
    s1a[:, INNER], s2a[:, INNER] = Ic["1"]["S"][:, INNER], Ic["2"]["S"][:, INNER]
    tab = {"cross": Z["cross"], "nwin": Z["nwin"], "ot": Z["ot_feat"]}
    extra = {"check_fired": fired, "check_surface": surf, "nouter_proj": sub["n"].astype(np.int8),
             "chi2_proj": sub["chi"].astype(np.float32), "otop_used": otop_used, "otop_own": otop_own}
    if cfg.get("avoid_invalid"):
        extra["invalid_avoided"] = step1_invalid | no_comb
    out = AC.outputs(sample, f, M, T, D, tab, v, s1a, s2a, "AAAA", extra)
    sd = {"chi_all": allc[0], "nsk_all": allc[1], "d_all": allc[2]} if side else None
    if keep is not None:
        keep.update(allc=allc, best=best, d=d, chi=chi, out=out)
    mem["outputs"] = rss()
    return out, sd, {"tracks": n, "check fired": int(fired.sum()), "resident GB by stage": mem}


def build_child(line_name, thr):
    """The line's build in its own process (the training data and the allocator's retained memory stay there); returns
    the model, both tables and the address state."""
    threading.Thread(target=BC.watchdog, daemon=True).start()
    cfg = resolve(LINES[line_name], argparse.Namespace(thr=thr))
    apply(cfg)
    M, T, T1, rmed, info = build(cfg)
    return M, T, T1, rmed, info, STATE["zc"], STATE["level"]


def resolve(cfg, a):
    cfg = dict(cfg)
    if cfg["price"] == "retune" or cfg["thr"] == "retune":
        pk = json.load(open(RETUNE))
        cfg["price"], cfg["thr"] = float(pk["price"]), float(pk["thr"])
    if a.thr is not None:
        cfg["thr"] = a.thr
    return cfg


def line(a):
    guard_disk()
    threading.Thread(target=BC.watchdog, daemon=True).start()
    cfg = resolve(LINES[a.line], a)
    apply(cfg)
    name = a.line + (f"_thr{a.thr:g}" if a.thr is not None else "") + (f"_{a.tag}" if a.tag else "")
    od = os.path.join(CHAIN, f"AAAA_none_rkmx_out_d3_n50c_{name}")
    os.makedirs(od, exist_ok=True)
    os.makedirs(SIDE, exist_ok=True)
    t0 = time.time()
    with mp.get_context("spawn").Pool(1) as pool:
        M, T, T1, rmed, info, STATE["zc"], STATE["level"] = pool.apply(build_child, (a.line, a.thr))
    log("built", a.line, json.dumps({k: v for k, v in info.items() if "ladder" not in k}), "resident GB", rss(),
        "peak GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3))
    models = inner_models()
    partb.SUF = "_g"
    W = json.load(open(os.path.join(drb.OUT, "eval", "partb_windows_rkmx_out_d3_n50c_g.json")))
    np.savez(os.path.join(od, "model_constants.npz"), sig_noise=M.sig, rmed=rmed)
    if a.save_tables:                                      # the built model and tables, for the CMSSW exporter (br_gbl_port)
        with open(os.path.join(od, "tables.pkl"), "wb") as fh:
            pickle.dump({"M": M, "T": T, "T1": T1, "rmed": rmed, "info": info, "zc": STATE["zc"], "level": STATE["level"],
                         "cfg": cfg}, fh)
    files = [(s, int(f)) for s, f in (x.split(":") for x in a.files.split(","))] if a.files else VAL + TEST
    per = {}
    LT, LT1 = Logged(T), Logged(T1)
    for i, (s, f) in enumerate(files):
        LT.fi = LT1.fi = i
        # the 27 combinations' side file only where the retune reads it (the line fixes 1-4 and its threshold runs)
        out, sd, inf = run_file(s, f, cfg, M, T, T1, models, W, side=(s, f) in VAL and a.line == "fix1234", LT=LT, LT1=LT1)
        p_ = os.path.join(od, f"{tagf(s, f)}.npz")
        np.savez_compressed(p_ + ".tmp.npz", **out)
        os.replace(p_ + ".tmp.npz", p_)
        if sd is not None:
            np.savez_compressed(os.path.join(SIDE, f"{name}_{tagf(s, f)}.npz"), **sd)
        per[tagf(s, f)] = inf
        log(a.line, s, f, json.dumps(inf), "peak GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3))
        del out, sd
        gc.collect()
    # every set made from the model during this run, base fits and the kept patterns' own sets (the coverage check
    # of the CMSSW port's exporter); the training sets are all in the table anyway
    for nm, T_ in (("final", T), ("step1", T1)):
        made = [k for k, v in T_.sum.items() if len(v) > 3]
        np.save(os.path.join(od, f"inventory_made_{nm}_{'_'.join(tagf(s, f) for s, f in files) if a.files else 'valtest'}.npy"),
                np.array(made, np.int64).reshape(-1, 3))
    # the sets the base fits and step 1 address (memory), on the files of this run
    kind = lambda v: "copy" if len(v) > 3 and v[3] == "copy" else ("model" if len(v) > 3 else "training")   # noqa: E731
    for nm, L_, T_ in (("final (base fits)", LT, T), ("step-1", LT1, T1)):
        ks = L_.keys
        info[f"{nm} sets addressed"] = len(ks)
        for kd in ("training", "model", "copy"):
            info[f"{nm} sets addressed: {kd}"] = sum(1 for k in ks if kind(T_.sum[k]) == kd)
        info[f"{nm} largest pattern addressed (surfaces)"] = int(max(bin(k[2]).count("1") for k in ks)) if ks else 0
        nf = np.array([bin(L_.files[k]).count("1") for k in ks])
        q1, q2 = int((nf == 1).sum()), int((nf == 2).sum())
        info[f"{nm} sets addressed by exactly 1 / 2 of the files"] = [q1, q2]
        # the incidence-based estimate of all the sets such files would address (Chao2, bias-corrected form)
        m_ = len(files)
        info[f"{nm} sets, estimate of the complete table (Chao2)"] = round(len(ks) + (m_ - 1) / m_ * q1 * (q1 - 1) / (2 * (q2 + 1)), 1)
    info["final sets made from the model"] = int(T.n_synth)
    info["final sets copied (copy rule)"] = int(getattr(T, "n_copy", 0))
    meta = {"line": a.line, "config": cfg, "build": info, "per file": per, "seconds": round(time.time() - t0, 1),
            "peak_rss_GB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3), "made": time.strftime("%Y-%m-%d %H:%M %Z")}
    tg = "_".join(tagf(s, f) for s, f in files) if a.files else "valtest"
    json.dump(meta, open(os.path.join(od, f"meta_{tg}.json"), "w"), indent=1, default=str)
    # the per-key set inventory, for the memory estimate (keys: (|eta| bin + 100 x code, pT bin, pattern), the kind,
    # and the files that address it as a bit mask in the order of the run)
    for nm, L_, T_ in (("final", LT, T), ("step1", LT1, T1)):
        inv = [(k[0], k[1], k[2], int(kind(T_.sum[k]) == "model"), int(kind(T_.sum[k]) == "copy"), L_.files[k]) for k in sorted(L_.keys)]
        np.save(os.path.join(od, f"inventory_{nm}_{tg}.npy"), np.array(inv, np.int64).reshape(-1, 6))
    log("done", a.line, round(time.time() - t0), "s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "line", "pairs99", "train99", "trainpair"])
    ap.add_argument("--win99", action="store_true")
    ap.add_argument("--pair", action="store_true")
    ap.add_argument("--pairk", default="6x4", choices=["6x4", "4x4"])
    ap.add_argument("--slots53", action="store_true")
    ap.add_argument("--check-old", action="store_true")
    ap.add_argument("--cross", default="old")
    ap.add_argument("--line", default="rebuild")
    ap.add_argument("--files", default="")
    ap.add_argument("--thr", type=float, default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--stable", action="store_true")
    ap.add_argument("--read", action="store_true")
    ap.add_argument("--save-tables", action="store_true")
    a = ap.parse_args()
    for d in (CACHE, CHAIN, EVAL, SIDE):
        os.makedirs(d, exist_ok=True)
    {"fetch": fetch, "line": line, "pairs99": pairs99, "train99": train99, "trainpair": trainpair}[a.cmd](a)


if __name__ == "__main__":
    import fixchain               # run from the module, so the classes the build process returns resolve here
    fixchain.main()
