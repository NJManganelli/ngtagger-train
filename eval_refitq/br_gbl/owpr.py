"""Wider outer windows, a pair ranker beside today's outer scorers, and the region question.
Plan (pre-declared): doc-archive/br-gbl/OUTER_WINDOWS_AND_PAIR_RANKER_PLAN.md. Scenario AAAA, input tracks _OT, output
tracks _BRGBL. Outputs on the internal disk: scratch_local/direct_regression_bdt/outer_windows_pair/.
Truth only for labels, window sizing (today's own-cluster pairs of TTbar 1, 2, 3, 5) and evaluation.

  DRB_SPLIT=mixed python -B owpr.py windows                         # window refit at 98 / 99 / 99.5 / 99.8 %
  DRB_SPLIT=mixed python -B owpr.py widecand --sample ttbar --fnum 1 # outer candidates of the widest window
  DRB_SPLIT=mixed python -B owpr.py widecands                       # the same for every missing file, one job
  DRB_SPLIT=mixed python -B owpr.py wstudy                          # availability, counts, overflow per target
  DRB_SPLIT=mixed python -B owpr.py wtrain --target 0.995 [--region] # outer forests on a window; selections
  DRB_SPLIT=mixed python -B owpr.py region                          # the region question (C)
  DRB_SPLIT=mixed python -B owpr.py ptrain --target T [--sep] [--trees 50]  # the pair ranker
  DRB_SPLIT=mixed python -B owpr.py peval --target T --tag NAME     # its ranking-level numbers
  DRB_SPLIT=mixed python -B owpr.py wchain --set val|test --target T --tag NAME  # the chain with a new step 1
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import drb
import rank
import window_occupancy as WO
from build_table import disk_guard, w68
from check_slots import classes
from drb import FC
from partb import INNER, OUTER, THR
from pricecond import HF, PR

OD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outer_windows_pair")
TARGETS = (0.98, 0.99, 0.995, 0.998)
WIDE = max(TARGETS)
STORE = 48                                         # nearest clusters stored per outer surface (of the widest window)
OCAPS = {2: 8, 3: 4, 6: 8, 7: 4}                   # the chain's step-1 slots on IL3, IL4, ID3, ID4
GROWN = {2: 16, 3: 8, 6: 16, 7: 8}
STOREC = {2: 16, 3: 8, 6: 16, 7: 8}               # outer candidates held in the merged dict (indices of the selections)
SNAME = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
FILES = {"train": drb.SPLIT["train"] + drb.SPLIT["train_htt"], "val": drb.SPLIT["val"] + drb.SPLIT["val_htt"],
         "test": drb.SPLIT["test"] + drb.SPLIT["test_htt"]}
ETAB = [(0.0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4), (2.4, 9.0)]
PTB = [("pT below 3 GeV", 0.0, 3.0), ("pT 3-5 GeV", 3.0, 5.0), ("pT above 5 GeV", 5.0, 1e9)]
REGIONS = ["barrel only", "disc only", "transition"]


def tkey(t):
    return f"{t:g}"


# ==================================================================================================== A: windows
def windows(a):
    """today's fit procedure (window_occupancy.fit) at four targets, into a file of my own."""
    P = np.load(os.path.join(WO.OUT, "own_pairs.npz"))["P"]
    old = json.load(open(drb.WINDOWS))
    res = dict(old)
    res["targets"] = list(TARGETS)
    res["surfaces"] = {}
    check = {}
    for s in WO.SURF:
        Q = P[P[:, 0] == s]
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
            for t in TARGETS:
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
        res["surfaces"][WO.NAME[s]] = rows
        # reproduction of today's file at 0.98 and 0.99
        for t in ("0.98", "0.99"):
            dif = 0.0
            for r_new, r_old in zip(rows, old["surfaces"][WO.NAME[s]]):
                if r_new is None or r_old is None:
                    if (r_new is None) != (r_old is None):
                        dif = np.inf
                    continue
                a_ = np.array(list(r_new["shape"][t]["u"]) + list(r_new["shape"][t]["v"]) + [x for f_ in r_new["f"][t] if f_ for x in f_])
                b_ = np.array(list(r_old["shape"][t]["u"]) + list(r_old["shape"][t]["v"]) + [x for f_ in r_old["f"][t] if f_ for x in f_])
                dif = max(dif, float(np.max(np.abs(a_ - b_))) if len(a_) == len(b_) else np.inf)
            check[f"{WO.NAME[s]} {t}: largest parameter difference from today's file"] = dif
    os.makedirs(OD, exist_ok=True)
    json.dump(res, open(os.path.join(OD, "windows_wide.json"), "w"), indent=1)
    json.dump(check, open(os.path.join(OD, "windows_wide_check.json"), "w"), indent=1)
    print(json.dumps(check, indent=0))


def wide_windows():
    W = json.load(open(os.path.join(OD, "windows_wide.json")))
    for t in TARGETS:                              # WO.window keys the targets by str(float)
        assert all((r is None) or (str(t) in r["shape"]) for rr in W["surfaces"].values() for r in rr)
    return W


def widecand(a):
    """Outer surfaces only: every cluster inside the widest window, nearest first (today's distance), the STORE
    nearest kept, with per target: inside the window, the window count, the own cluster inside (uncapped)."""
    import uproot
    from build_table import CL_IN, CL_LABEL, np_
    W0 = json.load(open(drb.WINDOWS))
    W = wide_windows()
    t_ = uproot.open(FC.nano_path(a.sample, "AAAA", a.fnum))["Events"]
    tr_in = ["pt", "phi", "z0", "d0", "rInv", "tanL"]
    in_br = ["L1TSmartPixelsCluster_" + c for c in CL_IN] + ["L1TTrack_" + c for c in tr_in]
    FC.guard_inputs(t_, in_br)
    lab_br = ["L1TSmartPixelsCluster_tpIdx", "L1TTrack_tpIdx"]
    O = {k: [] for k in ("trk", "sidx", "rank", "feat", "rz", "own", "inw")}
    NW, OWN, ORK = [], [], []
    n0 = 0
    nT = len(TARGETS)
    for A in t_.iterate(in_br + lab_br, step_size=10):
        for e in range(len(A)):
            cl = {c: np_(A["L1TSmartPixelsCluster_" + c][e]) for c in CL_IN + CL_LABEL}
            tr = {c: np_(A["L1TTrack_" + c][e]).astype(np.float64) for c in tr_in}
            ttp = np_(A["L1TTrack_tpIdx"][e])
            nt = len(tr["pt"])
            nw = np.zeros((nt, 8, nT), np.int16)
            ownin = np.zeros((nt, 8, nT), bool)
            ork = np.full((nt, 8, nT), -1, np.int16)
            aeta, pt = np.abs(WO.eta_of(tr)), tr["pt"]
            for si in OUTER:
                s = drb.SURF[si]
                ok, rref = WO.crossing(s, tr)
                Wt = [WO.window(W, s, pt, aeta, t) for t in TARGETS]
                Wu, Wv = Wt[-1]
                ok = ok & np.isfinite(Wu) & np.isfinite(Wv)
                tt = np.flatnonzero(ok)
                cm = np.flatnonzero(cl["surface"] == s)
                if not len(tt) or not len(cm):
                    continue
                o = np.argsort(cl["globalPhi"][cm])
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
                inw = np.column_stack([(np.abs(u) < Wt[j][0][ti]) & (np.abs(v) < Wt[j][1][ti]) for j in range(nT)])
                r = cl["globalR"][ci]
                dct = np.clip(cl["globalClusterCotTheta"][ci] - tr["tanL"][ti], -50, 50)
                dph = FC.wrap(cl["globalClusterPhi"][ci] - FC.dir_phi_at_r(r, tr["phi"][ti], tr["rInv"][ti]))
                su = w68(W0["surfaces"][drb.NAME[s]], "u", pt[ti], aeta[ti])
                sv = w68(W0["surfaces"][drb.NAME[s]], "v", pt[ti], aeta[ti])
                own = (ttp[ti] >= 0) & (cl["tpIdx"][ci] == ttp[ti])
                od = np.lexsort((np.hypot(u / su, v / sv), ti))
                tio = ti[od]
                start = np.r_[0, np.flatnonzero(np.diff(tio)) + 1]
                rk = np.arange(len(tio)) - np.repeat(start, np.diff(np.r_[start, len(tio)]))
                for j in range(nT):
                    np.add.at(nw[:, si, j], tio, inw[od, j].astype(np.int16))
                    # the rank of each cluster within window j (nearest first), and of the first own one
                    wj = inw[od, j]
                    cs = np.cumsum(wj) - 1
                    base_ = np.repeat(np.r_[0, np.cumsum(wj)[start[1:] - 1]] if len(start) > 1 else np.array([0]), np.diff(np.r_[start, len(tio)]))
                    rj = np.where(wj, cs - base_, -1)
                    oo = wj & own[od]
                    if oo.any():
                        first = {}
                        for a_, b_ in zip(tio[oo][::-1], rj[oo][::-1]):
                            first[a_] = b_
                        kk = np.fromiter(first.keys(), int)
                        ork[kk, si, j] = np.fromiter(first.values(), int)
                        ownin[kk, si, j] = True
                keep = rk < STORE
                od, tio, rk = od[keep], tio[keep], rk[keep]
                cio = ci[od]
                O["trk"].append((tio + n0).astype(np.int32))
                O["sidx"].append(np.full(len(tio), si, np.int8))
                O["rank"].append(rk.astype(np.int16))
                O["feat"].append(np.column_stack([u[od], v[od], dct[od], dph[od]]).astype(np.float32))
                O["rz"].append(np.column_stack([r[od], cl["globalZ"][cio]]).astype(np.float32))
                O["own"].append(own[od])
                O["inw"].append(inw[od])
            NW.append(nw)
            OWN.append(ownin)
            ORK.append(ork)
            n0 += nt
    out = {k: np.concatenate(v) for k, v in O.items()}
    od = np.lexsort((out["rank"], out["sidx"], out["trk"]))
    out = {k: v[od] for k, v in out.items()}
    out["nwin_t"], out["ownin_t"], out["ownrank_t"] = np.concatenate(NW), np.concatenate(OWN), np.concatenate(ORK)
    out["targets"] = np.array(TARGETS)
    d = np.load(drb.table_path(a.sample, a.fnum))
    assert len(d["truth"]) == n0, "track count differs from the input table"
    # check: at 98 % the outer candidates equal today's candidate tables (same order, same differences)
    c0 = rank.load_file(a.sample, a.fnum)
    j98 = TARGETS.index(0.98)
    info = {}
    for si in OUTER:
        k0 = np.flatnonzero(c0["sidx"] == si)
        k1 = np.flatnonzero((out["sidx"] == si) & out["inw"][:, j98])
        r1 = np.zeros(len(k1), int)
        if len(k1):
            t1 = out["trk"][k1]
            st = np.r_[0, np.flatnonzero(np.diff(t1)) + 1]
            r1 = np.arange(len(t1)) - np.repeat(st, np.diff(np.r_[st, len(t1)]))
        k1 = k1[r1 < drb.SLOTS[drb.SURF[si]]]
        same = len(k0) == len(k1) and np.array_equal(c0["trk"][k0], out["trk"][k1]) and np.allclose(c0["feat"][k0], out["feat"][k1], atol=1e-5)
        info[f"{SNAME[si]}: 98 % candidates equal today's"] = bool(same)
        info[f"{SNAME[si]}: window count at 98 % equal today's"] = float((d["nwin"][:, si] == out["nwin_t"][:, si, j98]).mean())
    out["info"] = np.array(json.dumps(info))
    os.makedirs(OD, exist_ok=True)
    p = os.path.join(OD, f"widecand_{a.sample}_f{a.fnum:02d}.npz")
    np.savez_compressed(p, **out)
    print(time.strftime("%H:%M:%S"), "widecand", a.sample, a.fnum, "tracks", n0, "rows", len(out["trk"]), "MB", round(os.path.getsize(p) / 1e6, 1), json.dumps(info), flush=True)


def widecands(a):
    """widecand for every file of the three roles whose output is missing, in one job (fewer waits for the lane)."""
    for set_ in ("train", "val", "test"):
        for sample, f in FILES[set_]:
            if not os.path.exists(os.path.join(OD, f"widecand_{sample}_f{f:02d}.npz")):
                widecand(argparse.Namespace(sample=sample, fnum=f))


def load_wide(sample, f):
    return dict(np.load(os.path.join(OD, f"widecand_{sample}_f{f:02d}.npz")))


def merged_cand(sample, f, target, store_caps=None):
    """Today's candidate dict (rank.load_file) with the outer surfaces replaced by the clusters of window `target`,
    nearest first, up to store_caps per surface (default: the candidate tables' 16 / 4 / 16 / 8); t_nwin of the outer
    surfaces = the window count at the target."""
    c = rank.load_file(sample, f)
    w = load_wide(sample, f)
    j = TARGETS.index(target)
    caps = store_caps or STOREC
    keep_in = ~np.isin(c["sidx"], OUTER)
    sel = w["inw"][:, j]
    t1, s1 = w["trk"][sel], w["sidx"][sel]
    key = t1.astype(np.int64) * 8 + s1
    st = np.r_[0, np.flatnonzero(np.diff(key)) + 1] if len(key) else np.array([], int)
    rk = np.arange(len(key)) - np.repeat(st, np.diff(np.r_[st, len(key)])) if len(key) else np.array([], int)
    capv = np.zeros(8, int)
    for si, k in caps.items():
        capv[si] = k
    ok = rk < capv[s1]
    idx = np.flatnonzero(sel)[ok]
    out = {}
    for k in ("trk", "sidx", "rank", "feat", "rz", "own"):
        a_ = c[k][keep_in]
        b_ = (rk[ok].astype(a_.dtype) if k == "rank" else w[k][idx].astype(a_.dtype))
        out[k] = np.concatenate([a_, b_])
    out["refit"] = np.concatenate([c["refit"][keep_in], np.zeros(len(idx), bool)])
    od = np.lexsort((out["rank"], out["sidx"], out["trk"]))
    out = {k: v[od] for k, v in out.items()}
    for k, v in c.items():
        if k.startswith("t_"):
            out[k] = v
    nw = c["t_nwin"].copy()
    nw[:, OUTER] = w["nwin_t"][:, OUTER, j]
    out["t_nwin"] = nw
    out["ownin_t"], out["ownrank_t"] = w["ownin_t"][:, :, j], w["ownrank_t"][:, :, j]
    return out


def region_of(cross):
    b = cross[:, :4].any(1)
    dsc = cross[:, 4:].any(1)
    return np.where(b & dsc, 2, np.where(dsc, 1, 0))


def wstudy(a):
    """Per target, validation and test: own cluster outside the window, window counts, overflow, own beyond the
    slots (today's and grown), on matched crossings."""
    res = {}
    for set_ in ("val", "test"):
        A = {k: [] for k in ("cross", "has_own", "truth", "nwin", "ownin", "ownrank")}
        for sample, f in FILES[set_]:
            d = np.load(drb.table_path(sample, f))
            w = load_wide(sample, f)
            A["cross"].append(d["cross"]), A["has_own"].append(d["has_own"]), A["truth"].append(d["truth"])
            A["nwin"].append(w["nwin_t"]), A["ownin"].append(w["ownin_t"]), A["ownrank"].append(w["ownrank_t"])
        A = {k: np.concatenate(v) for k, v in A.items()}
        m = A["truth"][:, 0] > 0
        r = {}
        for j, t in enumerate(TARGETS):
            q = {}
            tot_in, tot_n = 0, 0
            for si in OUTER:
                cr = A["cross"][:, si] & m
                n = int(cr.sum())
                ho = cr & A["has_own"][:, si]
                nwj = A["nwin"][:, si, j][cr]
                e = {"crossings": n, "no own cluster": int((cr & ~A["has_own"][:, si]).sum()),
                     "own outside the window": int((ho & ~A["ownin"][:, si, j]).sum()),
                     "window count mean": float(nwj.mean()), "window count 95 %": float(np.quantile(nwj, 0.95)),
                     "window count 99 %": float(np.quantile(nwj, 0.99))}
                for lab, caps in (("today's slots", OCAPS), ("grown slots", GROWN)):
                    k_ = caps[si]
                    e[f"overflow beyond {lab} ({k_})"] = int((cr & (A["nwin"][:, si, j] > k_)).sum())
                    e[f"own beyond {lab} ({k_})"] = int((ho & A["ownin"][:, si, j] & (A["ownrank"][:, si, j] >= k_)).sum())
                    e[f"own in {lab} ({k_})"] = int((ho & A["ownin"][:, si, j] & (A["ownrank"][:, si, j] < k_)).sum())
                tot_in += e["own in today's slots (%d)" % OCAPS[si]]
                tot_n += n
                q[SNAME[si]] = e
            q["own in today's slots, all four surfaces"] = (tot_in, tot_n)
            r[tkey(t)] = q
        res[set_] = r
    # the choice (validation): slots grow where the own beyond them exceeds 0.2 % of crossings; then the most own
    # clusters in the slots, ties within one binomial error to the narrower window
    V = res["val"]
    best = None
    choice = {}
    for t in TARGETS:
        q = V[tkey(t)]
        caps = {}
        own_in, n_all = 0, 0
        for si in OUTER:
            e = q[SNAME[si]]
            grow = e[f"own beyond today's slots ({OCAPS[si]})"] > 0.002 * e["crossings"]
            caps[SNAME[si]] = GROWN[si] if grow else OCAPS[si]
            own_in += e[f"own in grown slots ({GROWN[si]})"] if grow else e[f"own in today's slots ({OCAPS[si]})"]
            n_all += e["crossings"]
        p_ = own_in / n_all
        err = np.sqrt(p_ * (1 - p_) / n_all)
        choice[tkey(t)] = {"slots": caps, "own in the slots": p_, "error": err}
    for t in TARGETS:
        c_ = choice[tkey(t)]
        if best is None or c_["own in the slots"] > choice[tkey(best)]["own in the slots"] + choice[tkey(best)]["error"]:
            best = t
    res["choice"] = {"per target": choice, "chosen": best}
    json.dump(res, open(os.path.join(OD, "wstudy.json"), "w"), indent=1)
    print(json.dumps(res["choice"], indent=1))


# ==================================================================================================== A / C: retraining
def wfeatures(c, rows, region):
    F = rank.features(c, "out", rows)
    if region:
        F = np.column_stack([F, region_of(c["t_cross"])[c["trk"][rows]].astype(np.float32)])
    return F


def wtrain(a):
    """The outer forests (50 trees x depth 3, today's parameters) on window a.target; with --region one more input."""
    import xgboost as xgb
    disk_guard()
    t = a.target
    name = f"wide{tkey(t)}" + ("_region" if a.region else "")
    caps = json.load(open(os.path.join(OD, "wstudy.json")))["choice"]["per target"][tkey(t)]["slots"] if a.caps == "rule" else \
        {SNAME[si]: OCAPS[si] for si in OUTER}
    files = FILES["train"]
    info = {"name": name, "target": t, "caps": caps, "surfaces": {}}
    models = {}
    tcap = {si: (GROWN[si] if caps[SNAME[si]] > OCAPS[si] else drb.SLOTS[drb.SURF[si]]) for si in OUTER}   # training rows as today
    info["training slots"] = {SNAME[si]: tcap[si] for si in OUTER}
    for si in OUTER:
        X, Y = [], []
        for sample, f in files:
            c = merged_cand(sample, f, t)
            k = np.flatnonzero((c["t_truth"][c["trk"], 0] > 0) & (c["sidx"] == si) & (c["rank"] < tcap[si]))
            X.append(wfeatures(c, k, a.region))
            Y.append(c["own"][k])
            del c
        x, y = np.concatenate(X), np.concatenate(Y).astype(np.float32)
        del X, Y
        dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
        par = {"tree_method": "hist", "max_depth": 3, "eta": 0.3, "nthread": 3, "max_bin": 256, "min_child_weight": 20,
               "subsample": 0.8, "objective": "binary:logistic", "seed": 1}
        bst = xgb.train(par, dm, 50)
        bst.save_model(os.path.join(OD, f"{name}_{SNAME[si]}.ubj"))
        df = bst.trees_to_dataframe()
        info["surfaces"][SNAME[si]] = {"n_train": int(len(y)), "own_share": float(y.mean()), "split_nodes": int((df.Feature != "Leaf").sum())}
        models[si] = bst
        del dm, x, y
    for set_ in ("train", "val", "test"):
        for sample, f in FILES[set_]:
            c = merged_cand(sample, f, t)
            score = np.full(len(c["trk"]), -1.0, np.float32)
            for si in OUTER:
                k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < caps[SNAME[si]]))
                if len(k):
                    score[k] = models[si].inplace_predict(wfeatures(c, k, a.region))
            sc = np.where(np.isin(c["sidx"], OUTER) & (score >= 0), score, np.nan)
            i1, i2, s1, s2 = rank.top2(c, np.nan_to_num(sc, nan=-1.0))
            bad = ~(s1 >= 0)
            i1[bad], s1[bad] = -1, np.nan
            bad2 = ~(s2 >= 0)
            i2[bad2], s2[bad2] = -1, np.nan
            np.savez_compressed(os.path.join(OD, f"sel_{name}_{sample}_f{f:02d}.npz"), i1=i1, i2=i2, s1=s1, s2=s2)
    json.dump(info, open(os.path.join(OD, f"{name}.json"), "w"), indent=1)
    print(time.strftime("%H:%M:%S"), name, json.dumps(info), flush=True)


def wtrains(a):
    """The chosen window with and without the region input, and 99 % (reported, not chosen), in one job."""
    chosen = json.load(open(os.path.join(OD, "wstudy.json")))["choice"]["chosen"]
    for t, reg in ((chosen, False), (chosen, True), (0.99, False)):
        if not os.path.exists(os.path.join(OD, f"wide{tkey(t)}" + ("_region" if reg else "") + ".json")):
            wtrain(argparse.Namespace(target=t, region=reg, caps="rule"))


def single_arrays(set_, t, name):
    """Per track and outer surface on a set: crossing, own in the window, own among the slots (and its count), the
    kept top's own flag; for today's step 1 (name None, window 98 %) or a retrained one."""
    A = {k: [] for k in ("cross", "has_own", "truth", "ids", "kept", "kept_own", "own_in_slots", "own_in_win", "own_near4", "nwin")}
    for sample, f in FILES[set_]:
        c = merged_cand(sample, f, t)
        s = np.load(os.path.join(drb.OUT, "eval", f"sel_{R0SEL}_{sample}_f{f:02d}.npz")) if name is None else \
            np.load(os.path.join(OD, f"sel_{name}_{sample}_f{f:02d}.npz"))
        nt = len(c["t_ot"])
        i1, s1 = s["i1"], s["s1"]
        kept = (i1 >= 0) & (s1 >= THR)
        kept[:, INNER] = False
        ko = kept & c["own"][np.maximum(i1, 0)] if name is not None else kept & rank.load_file(sample, f)["own"][np.maximum(i1, 0)]
        caps = {si: OCAPS[si] for si in OUTER}
        if name is not None:
            js = json.load(open(os.path.join(OD, f"{name}.json")))["caps"]
            caps = {si: js[SNAME[si]] for si in OUTER}
        ins = np.zeros((nt, 8), bool)
        near4 = np.zeros((nt, 8), bool)
        for si in OUTER:
            m = (c["sidx"] == si) & c["own"]
            ins[c["trk"][m & (c["rank"] < caps[si])], si] = True
            near4[c["trk"][m & (c["rank"] < 4)], si] = True
        A["cross"].append(c["t_cross"]), A["has_own"].append(c["t_has_own"]), A["truth"].append(c["t_truth"]), A["ids"].append(c["t_ids"])
        A["kept"].append(kept), A["kept_own"].append(ko), A["own_in_slots"].append(ins), A["own_in_win"].append(c["ownin_t"])
        A["own_near4"].append(near4), A["nwin"].append(c["t_nwin"])
    return {k: np.concatenate(v) for k, v in A.items()}


R0SEL = "rkmx_out_d3_n50c"


def splits(truth, ids, cross):
    m = truth[:, 0] > 0
    cl = classes(truth)
    r = np.nan_to_num(truth[:, 9], nan=0.0)
    S = {"class": {"all matched tracks": m, "prompt": cl[PR], "b/c daughters": cl[HF],
                   "displaced (not b/c), produced beyond 5 cm": m & (r > 5.0) & ~(truth[:, 8] > 0)}}
    ae, pt = np.abs(ids[:, 4]), ids[:, 3]
    S["|η|"] = {(f"{lo:.1f}-{hi:.1f}" if hi < 9 else f"above {lo:.1f}"): m & (ae >= lo) & (ae < hi) for lo, hi in ETAB}
    S["pT"] = {nm: m & (pt >= lo) & (pt < hi) for nm, lo, hi in PTB}
    reg = region_of(cross)
    S["region"] = {nm: m & (reg == j) for j, nm in enumerate(REGIONS)}
    return S


def binom(k, n):
    p_ = k / n if n else float("nan")
    return [p_, float(np.sqrt(p_ * (1 - p_) / n)) if n else float("nan"), int(n)]


def single_report(set_, t, name):
    A = single_arrays(set_, t, name)
    S = splits(A["truth"], A["ids"], A["cross"])
    out = {}
    for sv, bins in S.items():
        out[sv] = {}
        for bn, mb in bins.items():
            q = {}
            for si in OUTER:
                cr = A["cross"][:, si] & mb
                ho = cr & A["has_own"][:, si]
                # member right: the kept top is own, or nothing kept while no own cluster is among the slots
                right = (A["kept_own"][:, si] | (~A["kept"][:, si] & ~A["own_in_slots"][:, si])) & cr
                q[SNAME[si]] = {"own kept": binom(int((cr & A["kept_own"][:, si]).sum()), int(cr.sum())),
                                "own outside the window": binom(int((ho & ~A["own_in_win"][:, si]).sum()), int(cr.sum())),
                                "own in the window, beyond the slots": binom(int((ho & A["own_in_win"][:, si] & ~A["own_in_slots"][:, si]).sum()), int(cr.sum())),
                                "kept top another particle's": binom(int((cr & A["kept"][:, si] & ~A["kept_own"][:, si]).sum()), int(cr.sum())),
                                "member right": binom(int(right.sum()), int(cr.sum()))}
            out[sv][bn] = q
    return out


def region(a):
    """C: today's own cluster kept per outer surface and region; training rows per surface and region; and, when the
    retrained forests exist, the same with and without the region input."""
    res = {"today": {s_: single_report(s_, 0.98, None) for s_ in ("val", "test")}, "training rows": {}}
    for sample, f in FILES["train"]:
        c = rank.load_file(sample, f)
        reg = region_of(c["t_cross"])[c["trk"]]
        mt = c["t_truth"][c["trk"], 0] > 0
        for si in OUTER:
            for j, nm in enumerate(REGIONS):
                k = f"{SNAME[si]} | {nm}"
                res["training rows"][k] = res["training rows"].get(k, 0) + int(((c["sidx"] == si) & mt & (reg == j)).sum())
        del c
    for nm in a.names:
        if os.path.exists(os.path.join(OD, f"{nm}.json")):
            t = json.load(open(os.path.join(OD, f"{nm}.json")))["target"]
            res[nm] = {s_: single_report(s_, t, nm) for s_ in ("val", "test")}
    json.dump(res, open(os.path.join(OD, "region.json"), "w"), indent=1)
    print(json.dumps(res["training rows"], indent=0))


# ==================================================================================================== B: the pair ranker
PAIRS = {"barrel pair": (2, 3), "disc pair": (6, 7)}
NNEAR = 4


def pair_rows(c):
    """Per track: its pair type (from the innermost crossed outer surface, order IL3, IL4, ID3, ID4) and the candidate
    pairs (slot or none on the first surface) x (slot or none on the second) of the NNEAR nearest slots, without the
    pair of two empty members. Member codes: candidate index into c, -1 none (crossed surface), -2 not crossed."""
    nt = len(c["t_ot"])
    cross = c["t_cross"]
    first = np.full(nt, -1)
    for si in (7, 6, 3, 2):
        first = np.where(cross[:, si], si, first)
    ptype = np.where(np.isin(first, (2, 3)), 0, np.where(np.isin(first, (6, 7)), 1, -1))
    slots = {}
    for si in OUTER:
        k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < NNEAR))
        lst = np.full((nt, NNEAR), -1, np.int64)
        lst[c["trk"][k], c["rank"][k].astype(int)] = k
        slots[si] = lst
    rows = {"trk": [], "ptype": [], "a": [], "b": []}
    for p, (s1, s2) in enumerate(PAIRS.values()):
        tt = np.flatnonzero(ptype == p)
        if not len(tt):
            continue
        opts = []
        for si in (s1, s2):
            o = np.full((len(tt), NNEAR + 1), -9, np.int64)          # -9: no such option
            cr = cross[tt, si]
            o[:, 0] = np.where(cr, -1, -2)
            o[:, 1:] = np.where(cr[:, None] & (slots[si][tt] >= 0), slots[si][tt], -9)
            opts.append(o)
        for ia in range(NNEAR + 1):
            for ib in range(NNEAR + 1):
                ca, cb = opts[0][:, ia], opts[1][:, ib]
                ok = (ca != -9) & (cb != -9) & ((ca >= 0) | (cb >= 0))
                rows["trk"].append(tt[ok]), rows["ptype"].append(np.full(ok.sum(), p, np.int8))
                rows["a"].append(ca[ok]), rows["b"].append(cb[ok])
    R = {k: np.concatenate(v) for k, v in rows.items()}
    od = np.lexsort((R["b"], R["a"], R["trk"]))
    return {k: v[od] for k, v in R.items()}, ptype, slots


def pair_labels(c, R, slots):
    """Member right: own cluster; or none on a crossed surface with no own cluster among the candidate slots; or not
    crossed."""
    nt = len(c["t_ot"])
    own_any = {si: np.zeros(nt, bool) for si in OUTER}
    for si in OUTER:
        lst = slots[si]
        ok = lst >= 0
        own_any[si] = (ok & c["own"][np.maximum(lst, 0)]).any(1)
    ra, rb = np.zeros(len(R["trk"]), bool), np.zeros(len(R["trk"]), bool)
    for p, (s1, s2) in enumerate(PAIRS.values()):
        m = R["ptype"] == p
        for member, si, rr in (("a", s1, ra), ("b", s2, rb)):
            x = R[member][m]
            t_ = R["trk"][m]
            rr[m] = np.where(x >= 0, c["own"][np.maximum(x, 0)], np.where(x == -2, True, ~own_any[si][t_]))
    return ra, rb


def pair_features(c, R):
    """No truth. Per member: u, v, dct, dph, slot index, present / none / not crossed, window count; the OT inputs; pair
    consistency; the pair type; the region."""
    S_ = np.float32(drb.SENTINEL)
    cols = []
    mem = {}
    for member in ("a", "b"):
        x = R[member]
        ok = x >= 0
        j = np.maximum(x, 0)
        f = np.where(ok[:, None], c["feat"][j], S_)
        rz = np.where(ok[:, None], c["rz"][j], np.nan)
        slot = np.where(ok, c["rank"][j], -1).astype(np.float32)
        flag = np.where(ok, 1.0, np.where(x == -2, -1.0, 0.0)).astype(np.float32)
        si = np.where(R["ptype"] == 0, 2, 6) + (1 if member == "b" else 0)
        nw = c["t_nwin"][R["trk"], si].astype(np.float32)
        cols += [f, slot[:, None], flag[:, None], nw[:, None]]
        mem[member] = (ok, f, rz)
    oka, fa, rza = mem["a"]
    okb, fb, rzb = mem["b"]
    both = oka & okb
    du = np.where(both, fb[:, 0] - fa[:, 0], S_)
    dv = np.where(both, fb[:, 1] - fa[:, 1], S_)
    dr = np.where(both, rzb[:, 0] - rza[:, 0], np.nan)
    dz = np.where(both, rzb[:, 1] - rza[:, 1], np.nan)
    drs = np.where(np.abs(dr) > 0.05, dr, np.sign(dr + 1e-12) * 0.05)
    tanl = c["t_ot"][R["trk"], drb.OT_FEAT.index("ot_tanL")]
    slope_rphi = np.where(both, du / drs, S_)                      # the chord against the OT direction in r-phi
    cot_chord = dz / drs
    slope_rz = np.where(both, cot_chord - tanl, S_)                # the chord's cot theta against the OT tan lambda
    ang = []
    for f in (fa, fb):
        ang.append(np.where(both, f[:, 3] - slope_rphi, S_))     # measured phi direction against the chord
        ang.append(np.where(both, (f[:, 2] + tanl) - cot_chord, S_))  # measured cot theta against the chord
    cols += [c["t_ot"][R["trk"]], np.column_stack([du, dv, slope_rphi, slope_rz] + ang).astype(np.float32),
             R["ptype"].astype(np.float32)[:, None], region_of(c["t_cross"])[R["trk"]].astype(np.float32)[:, None]]
    return np.concatenate(cols, axis=1, dtype=np.float32)


PAIR_FEATS = (sum(([f"{m}_u", f"{m}_v", f"{m}_dct", f"{m}_dph", f"{m}_slot", f"{m}_flag", f"{m}_nwin"] for m in ("first", "second")), [])
              + list(drb.OT_FEAT) + ["du", "dv", "chord_rphi", "chord_rz", "first_dphi_vs_chord", "first_cot_vs_chord",
                                     "second_dphi_vs_chord", "second_cot_vs_chord", "pair_type", "region"])


def ptrain(a):
    import xgboost as xgb
    disk_guard()
    t = a.target
    name = f"pair{tkey(t)}_n{a.trees}" + ("_sep" if a.sep else "")
    rng = np.random.default_rng(3)
    X, Y, P_ = [], [], []
    nrow = 0
    for sample, f in FILES["train"]:
        c = merged_cand(sample, f, t)
        R, ptype, slots = pair_rows(c)
        mt = c["t_truth"][R["trk"], 0] > 0
        keep_t = rng.random(len(c["t_ot"])) < a.keep
        k = np.flatnonzero(mt & keep_t[R["trk"]])
        R = {kk: v[k] for kk, v in R.items()}
        ra, rb = pair_labels(c, R, slots)
        X.append(pair_features(c, R)), Y.append(ra & rb), P_.append(R["ptype"])
        nrow += len(k)
        del c
    x, y, pt_ = np.concatenate(X), np.concatenate(Y).astype(np.float32), np.concatenate(P_)
    del X, Y, P_
    info = {"name": name, "rows": int(len(y)), "right share": float(y.mean()), "features": PAIR_FEATS}
    par = {"tree_method": "hist", "max_depth": 3, "eta": 0.3 if a.trees <= 50 else 0.1, "nthread": 3, "max_bin": 256,
           "min_child_weight": 20, "subsample": 0.8, "objective": "binary:logistic", "seed": 1}
    groups = {"shared": np.ones(len(y), bool)} if not a.sep else {"barrel pair": pt_ == 0, "disc pair": pt_ == 1}
    info["forests"] = {}
    for g, m in groups.items():
        dm = xgb.QuantileDMatrix(x[m], label=y[m], max_bin=256, nthread=3)
        bst = xgb.train(par, dm, a.trees)
        bst.save_model(os.path.join(OD, f"{name}_{g.replace(' ', '_')}.ubj"))
        df = bst.trees_to_dataframe()
        info["forests"][g] = {"rows": int(m.sum()), "split_nodes": int((df.Feature != "Leaf").sum())}
        del dm
    json.dump(info, open(os.path.join(OD, f"{name}.json"), "w"), indent=1)
    print(time.strftime("%H:%M:%S"), name, json.dumps({k: v for k, v in info.items() if k != "features"}), flush=True)


PTHR = [0.02, 0.05, 0.1, 0.2, 0.3]


def pair_choice(set_, t, name):
    """Per track: the pair ranker's best candidate and its score; the member-right flags of the best candidate under
    the evaluation (pair_right)."""
    import xgboost as xgb
    info = json.load(open(os.path.join(OD, f"{name}.json")))
    models = {g: xgb.Booster(model_file=os.path.join(OD, f"{name}_{g.replace(' ', '_')}.ubj")) for g in info["forests"]}
    for b in models.values():
        b.set_param({"nthread": 3})
    out = {k: [] for k in ("ptype", "best_a", "best_b", "best_s", "own_a", "own_b", "cross_a", "cross_b", "truth", "ids", "cross",
                           "has_own_a", "has_own_b", "n_cand")}
    for sample, f in FILES[set_]:
        c = merged_cand(sample, f, t)
        R, ptype, slots = pair_rows(c)
        F = pair_features(c, R)
        sc = np.zeros(len(R["trk"]), np.float32)
        if "shared" in models:
            sc[:] = models["shared"].inplace_predict(F)
        else:
            for p, g in enumerate(("barrel pair", "disc pair")):
                m = R["ptype"] == p
                if m.any():
                    sc[m] = models[g].inplace_predict(F[m])
        nt = len(c["t_ot"])
        od = np.lexsort((-sc, R["trk"]))
        tr_ = R["trk"][od]
        st = np.r_[0, np.flatnonzero(np.diff(tr_)) + 1]
        best = od[st]
        ba, bb, bs = np.full(nt, -3), np.full(nt, -3), np.full(nt, np.nan, np.float32)
        ba[R["trk"][best]], bb[R["trk"][best]], bs[R["trk"][best]] = R["a"][best], R["b"][best], sc[best]
        ncand = np.bincount(R["trk"], minlength=nt)
        s1v = np.where(ptype == 1, 6, 2)
        s2v = s1v + 1
        rows_ = np.arange(nt)
        own_a = (ba >= 0) & c["own"][np.maximum(ba, 0)]
        own_b = (bb >= 0) & c["own"][np.maximum(bb, 0)]
        out["ptype"].append(ptype), out["best_a"].append(ba), out["best_b"].append(bb), out["best_s"].append(bs)
        out["own_a"].append(own_a), out["own_b"].append(own_b)
        out["cross_a"].append(c["t_cross"][rows_, s1v] & (ptype >= 0)), out["cross_b"].append(c["t_cross"][rows_, s2v] & (ptype >= 0))
        out["has_own_a"].append(c["t_has_own"][rows_, s1v]), out["has_own_b"].append(c["t_has_own"][rows_, s2v])
        out["truth"].append(c["t_truth"]), out["ids"].append(c["t_ids"]), out["cross"].append(c["t_cross"]), out["n_cand"].append(ncand)
        del c, R, F
    return {k: np.concatenate(v) for k, v in out.items()}


def pair_right(Pc, thr):
    """Member-right flags of the chosen pair at threshold thr (below it: none, none). Right: an own cluster chosen, or
    nothing chosen on a surface where the track has no own cluster at all (the same for every window and slot count),
    or the surface not crossed."""
    take = Pc["best_s"] >= thr
    ra = np.where(~Pc["cross_a"], True, np.where(take & (Pc["best_a"] >= 0), Pc["own_a"], ~Pc["has_own_a"]))
    rb = np.where(~Pc["cross_b"], True, np.where(take & (Pc["best_b"] >= 0), Pc["own_b"], ~Pc["has_own_b"]))
    return ra, rb


def peval(a):
    t = a.target
    res = {"name": a.tag, "window": t}
    Pv = pair_choice("val", t, a.tag)
    m = (Pv["truth"][:, 0] > 0) & (Pv["ptype"] >= 0)
    rates = {}
    for thr in PTHR:
        ra, rb = pair_right(Pv, thr)
        rates[thr] = float((ra & rb)[m].mean())
    thr = max(PTHR, key=lambda x: (rates[x], -abs(x - 0.1)))
    res["threshold scan (validation, right pairs over all tracks crossing an outer surface)"] = rates
    res["threshold"] = thr
    # diagnostic, declared after the first numbers (the declared scan's best sat at its edge): a wider grid and one
    # threshold per pair type, validation only; not used for the declared numbers
    DG = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    diag = {}
    for th in DG:
        ra, rb = pair_right(Pv, th)
        diag[th] = {pn: float((ra & rb)[m & (Pv["ptype"] == p)].mean()) for p, pn in enumerate(PAIRS)}
    tper = {pn: max(DG, key=lambda x: diag[x][pn]) for pn in PAIRS}
    res["diagnostic: wider threshold scan per pair type (validation)"] = diag
    res["diagnostic: threshold per pair type"] = tper
    Pt = pair_choice("test", t, a.tag)
    for set_, Pc in (("val", Pv), ("test", Pt)):
        ra = np.zeros(len(Pc["ptype"]), bool)
        rb = np.zeros(len(Pc["ptype"]), bool)
        for p, pn in enumerate(PAIRS):
            x, y = pair_right(Pc, tper[pn])
            ra = np.where(Pc["ptype"] == p, x, ra)
            rb = np.where(Pc["ptype"] == p, y, rb)
        mm = (Pc["truth"][:, 0] > 0) & (Pc["ptype"] >= 0)
        res[f"diagnostic: {set_}, right pairs at the per-pair-type thresholds"] = {pn: binom(int((ra & rb & mm & (Pc["ptype"] == p)).sum()), int((mm & (Pc["ptype"] == p)).sum())) for p, pn in enumerate(PAIRS)}
    for set_, Pc in (("val", Pv), ("test", Pt)):
        ra, rb = pair_right(Pc, thr)
        S = splits(Pc["truth"], Pc["ids"], Pc["cross"])
        q = {}
        for sv, bins in S.items():
            q[sv] = {}
            for bn, mb in bins.items():
                e = {}
                for p, pn in enumerate(PAIRS):
                    mp = mb & (Pc["ptype"] == p)
                    both_own = mp & Pc["cross_a"] & Pc["cross_b"] & Pc["has_own_a"] & Pc["has_own_b"]
                    take = Pc["best_s"] >= thr
                    e[pn] = {"right pair, all tracks of the pair type": binom(int((ra & rb & mp).sum()), int(mp.sum())),
                             "both own chosen, tracks with an own cluster on both": binom(int((both_own & take & Pc["own_a"] & Pc["own_b"]).sum()), int(both_own.sum())),
                             "first member right (crossed)": binom(int((ra & mp & Pc["cross_a"]).sum()), int((mp & Pc["cross_a"]).sum())),
                             "second member right (crossed)": binom(int((rb & mp & Pc["cross_b"]).sum()), int((mp & Pc["cross_b"]).sum())),
                             "single-surface tracks: right": binom(int((ra & rb & mp & (Pc["cross_a"] ^ Pc["cross_b"])).sum()), int((mp & (Pc["cross_a"] ^ Pc["cross_b"])).sum()))}
                mall = mb & (Pc["ptype"] >= 0)
                e["all"] = {"right pair, all tracks": binom(int((ra & rb & mall).sum()), int(mall.sum()))}
                q[sv][bn] = e
        res[set_] = q
        res[f"{set_}: candidates per track (mean, max)"] = [float(Pc["n_cand"][Pc["ptype"] >= 0].mean()), int(Pc["n_cand"].max())]
    json.dump(res, open(os.path.join(OD, f"peval_{a.tag}.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("val", "test")}, indent=1))
    print(json.dumps(res["test"]["class"]["all matched tracks"], indent=1))


def single_pair_right(set_, t, name):
    """Today's (name None, window 98 %) or a retrained single scorer, judged as a pair with the same definition."""
    A = single_arrays(set_, t, name)
    nt = len(A["truth"])
    cross = A["cross"]
    first = np.full(nt, -1)
    for si in (7, 6, 3, 2):
        first = np.where(cross[:, si], si, first)
    ptype = np.where(np.isin(first, (2, 3)), 0, np.where(np.isin(first, (6, 7)), 1, -1))
    s1v = np.where(ptype == 1, 6, 2)
    rows_ = np.arange(nt)
    R = {}
    for member, sv_ in (("a", s1v), ("b", s1v + 1)):
        cr = cross[rows_, sv_] & (ptype >= 0)
        kept, ko, ho = A["kept"][rows_, sv_], A["kept_own"][rows_, sv_], A["has_own"][rows_, sv_]
        R[member] = np.where(~cr, True, np.where(kept, ko, ~ho))
        R["cross_" + member] = cr
        R["both_" + member] = cr & ho
        R["ko_" + member] = ko
        R["near4_" + member] = A["own_near4"][rows_, sv_]
        R["slots_" + member] = A["own_in_slots"][rows_, sv_]
    return A, ptype, R


def pcompare(a):
    """The pair ranker against today's single scorers and the retrained ones, per pair type and split; and the
    ceilings (nearest 4 x nearest 4, all slots x all slots) on tracks with an own cluster on both in the slots."""
    t = a.target
    res = {}
    for set_ in ("val", "test"):
        tab = {}
        for lab, (tt, nm) in (("today's single scorers (98 % window)", (0.98, None)), (f"single scorers retrained on the {tkey(t)} window", (t, a.single))):
            if lab.startswith("single scorers retrained") and (nm is None or not os.path.exists(os.path.join(OD, f"{nm}.json"))):
                continue
            A, ptype, R = single_pair_right(set_, tt, nm)
            S = splits(A["truth"], A["ids"], A["cross"])
            q = {}
            for sv, bins in S.items():
                q[sv] = {}
                for bn, mb in bins.items():
                    e = {}
                    for p, pn in enumerate(PAIRS):
                        mp = mb & (ptype == p)
                        bo = mp & R["both_a"] & R["both_b"]
                        e[pn] = {"right pair, all tracks of the pair type": binom(int((R["a"] & R["b"] & mp).sum()), int(mp.sum())),
                                 "both own chosen, tracks with an own cluster on both": binom(int((bo & R["ko_a"] & R["ko_b"]).sum()), int(bo.sum())),
                                 "single-surface tracks: right": binom(int((R["a"] & R["b"] & mp & (R["cross_a"] ^ R["cross_b"])).sum()), int((mp & (R["cross_a"] ^ R["cross_b"])).sum())),
                                 "ceiling: nearest 4 x nearest 4": binom(int((bo & R["near4_a"] & R["near4_b"]).sum()), int(bo.sum())),
                                 "ceiling: all slots x all slots": binom(int((bo & R["slots_a"] & R["slots_b"]).sum()), int(bo.sum()))}
                    mall = mb & (ptype >= 0)
                    e["all"] = {"right pair, all tracks": binom(int((R["a"] & R["b"] & mall).sum()), int(mall.sum()))}
                    q[sv][bn] = e
            tab[lab] = q
        res[set_] = tab
    json.dump(res, open(os.path.join(OD, f"pcompare_{tkey(t)}.json"), "w"), indent=1)
    print(json.dumps({k: {lab: v[lab]["class"]["all matched tracks"] for lab in v} for k, v in res.items()}, indent=1))


# ==================================================================================================== the chain with a new step 1
CH_OUT = ["00", "02", "20"]                 # outer "top or skip, never both" in the final fit only


def wchain(a):
    """Step 1 from a new outer selection (window a.target, selections a.tag), then today's step-1 fit, inner candidates,
    step 2 and the final fits of the 27-fit final-fit-only form (outer 00, 02, 20 x the 9 inner combinations)."""
    import pickle
    import combi
    from fu2c import with_code
    tb = pickle.load(open(combi.TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    t = a.target
    cand = lambda sample, f: merged_cand(sample, f, t)                                       # noqa: E731
    sel = lambda sample, f: np.load(os.path.join(OD, f"sel_{a.tag}_{sample}_f{f:02d}.npz"))   # noqa: E731
    G, Dall, info = combi.gather(a.set, (0, 0), tb, extra=[(int(o[0]), int(o[1])) for o in CH_OUT], cand=cand, sel=sel)
    srcs = combi.inner_sources(G, combi.FS_IN)
    out = {"ids": Dall["ids"][:, :3].astype(np.int32)}
    for o in CH_OUT:
        out[f"o{o}_nsk_o"] = G[f"nsk_o{o}"]
        for fi in combi.FS_IN:
            src, nsk = srcs[fi]
            U, V, R_, Z, Oa = combi.merged(G, src, o)
            d, chi2, nc = M.estimate(with_code(Dall, R_, Z), U, V, R_, Z, table=T)
            combi.fit_fields(out, f"o{o}_{fi}", d, chi2, nc, nsk, Oa, U)
    out["info"] = np.array(json.dumps(info))
    np.savez_compressed(os.path.join(OD, f"wchain_{a.tag}_{a.set}.npz"), **out)
    print("wchain", a.tag, a.set, len(Dall["ot"]), flush=True)


def load_chain(path, outs):
    Z = np.load(path)
    import combi
    V = {o: {"nsk_o": Z[f"o{o}_nsk_o"]} for o in outs}
    for o in outs:
        for fi in combi.FS_IN:
            for k in combi.FK + ("nsk",):
                V[o][f"{fi}_{k}"] = Z[f"o{o}_{fi}_{k}"]
    return V, Z["ids"]


def wcells(a):
    """The new chain's 27-fit form against today's 27-fit form and today's pairing; paired event-bootstrap errors."""
    import combi
    import fitc
    set_ = a.set
    D = fitc.load_role(combi.set_files(set_), [])
    ids = D["ids"][:, :3].astype(np.int32)
    F, fids, _ = combi.load_fs(set_)
    assert np.array_equal(fids, ids)
    est = {"seedlessRefit": D["refit"][:, :5]}
    est["today: outer top × inner top, second or skip"] = D["ot"] + combi.pick_keys(F, ["00"], combi.FS_IN, combi.PHI)[2]["d"].astype(np.float64)
    REF = "today's 27-fit form (outer top or skip, never both, final fit only)"
    est[REF] = D["ot"] + combi.pick_keys(F, CH_OUT, combi.FS_IN, combi.PHI)[2]["d"].astype(np.float64)
    for tag in a.names:
        V, vids = load_chain(os.path.join(OD, f"wchain_{tag}_{set_}.npz"), CH_OUT)
        assert np.array_equal(vids, ids)
        est[f"{tag}: 27-fit form"] = D["ot"] + combi.pick_keys(V, CH_OUT, combi.FS_IN, combi.PHI)[2]["d"].astype(np.float64)
        est[f"{tag}: outer top × inner top, second or skip"] = D["ot"] + combi.pick_keys(V, ["00"], combi.FS_IN, combi.PHI)[2]["d"].astype(np.float64)
    n1 = int((D["sample"] == 0).sum())
    res = {}
    pairs = [(f"{tag}: outer top × inner top, second or skip", "today: outer top × inner top, second or skip") for tag in a.names]
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Ds = {k: v[sl] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(D["ot"])}
        res[lab] = combi.evaluate2(Ds, {n: e[sl] for n, e in est.items()}, REF, a.nboot, pairs)
    json.dump(res, open(os.path.join(OD, f"wcells_{'_'.join(a.names)}_{set_}.json"), "w"), indent=1)
    W = res["combined"]
    for n in est:
        w = W[n]
        v = w["prompt z0"].get("vs today")
        s_ = (f" | vs 27-fit today: bc {w['b/c d0']['vs today']['core']:+.2f}±{w['b/c d0']['vs today']['core_err']:.2f} z0 {v['core']:+.2f}±{v['core_err']:.2f} "
              f"w95 {v['w95']:+.0f}±{v['w95_err']:.0f} displ {w['displaced d0']['vs today']['core']:+.0f}±{w['displaced d0']['vs today']['core_err']:.0f} "
              f"pd0 {w['prompt d0']['vs today']['core']:+.2f}±{w['prompt d0']['vs today']['core_err']:.2f}") if v else ""
        print(f"  {n:70s} bc {w['b/c d0']['core']:5.1f} z0 {w['prompt z0']['core']:6.1f} ({w['prompt z0']['w95']:5.0f}) displ {w['displaced d0']['core']:5.0f} pd0 {w['prompt d0']['core']:5.1f}{s_}")


def geomiss(a):
    """The fit review's two crossing findings (FIT_MODEL_REVIEW.md, finding 2), measured on my tables, not fixed:
    barrel outer crossings without an own cluster whose TRUE helix lies beyond the module ends (|z| > 20.07 cm at the
    nominal radius, and at the nominal radius + 1 cm); disc crossings missed by the r < 16 cm rule (the OT helix at
    16-16.5 cm), as a share of today's crossings."""
    res = {}
    OTI = {k: drb.OT_FEAT.index(f"ot_{k}") for k in ("rInv", "tanL", "z0", "d0", "phi")}
    for set_ in ("val", "test"):
        A = {k: [] for k in ("cross", "has_own", "truth", "ot", "ids")}
        for sample, f in FILES[set_]:
            d = np.load(drb.table_path(sample, f))
            for k in A:
                A[k].append(d[k])
        A = {k: np.concatenate(v) for k, v in A.items()}
        tru, m = A["truth"], A["truth"][:, 0] > 0
        ae = np.abs(A["ids"][:, 4])
        r_ = {}
        for si, rn in ((2, WO.BARREL_R[3]), (3, WO.BARREL_R[4])):
            cr = A["cross"][:, si] & m
            no = cr & ~A["has_own"][:, si]
            q = {"crossings": int(cr.sum()), "no own cluster": int(no.sum())}
            for dr_, lab in ((0.0, "nominal radius"), (1.0, "nominal radius + 1 cm")):
                zt = np.abs(FC.z_at_r(np.full(len(tru), rn + dr_), tru[:, 3], tru[:, 6], tru[:, 4]))
                q[f"no own cluster, true helix beyond |z| 20.07 cm at the {lab}"] = int((no & (zt > 20.07)).sum())
            for lo, hi in ETAB:
                bn = f"{lo:.1f}-{hi:.1f}" if hi < 9 else f"above {lo:.1f}"
                mb = (ae >= lo) & (ae < hi)
                zt = np.abs(FC.z_at_r(np.full(len(tru), rn), tru[:, 3], tru[:, 6], tru[:, 4]))
                q[f"|η| {bn}"] = [int((cr & mb).sum()), int((no & mb).sum()), int((no & mb & (zt > 20.07)).sum())]
            r_[SNAME[si]] = q
        for si, s in ((6, 13), (7, 14)):
            zs = np.sign(A["ot"][:, OTI["tanL"]]) * WO.DISC_Z[s]
            rr = FC.r_at_z(zs, A["ot"][:, OTI["z0"]], A["ot"][:, OTI["tanL"]], A["ot"][:, OTI["rInv"]])
            band = m & np.isfinite(rr) & (rr >= 16.0) & (rr < 16.5)
            cr = A["cross"][:, si] & m
            q = {"crossings": int(cr.sum()), "OT helix at 16-16.5 cm (not searched)": int(band.sum())}
            for lo, hi in ETAB:
                bn = f"{lo:.1f}-{hi:.1f}" if hi < 9 else f"above {lo:.1f}"
                mb = (ae >= lo) & (ae < hi)
                q[f"|η| {bn}"] = [int((cr & mb).sum()), int((band & mb).sum())]
            r_[SNAME[si]] = q
        res[set_] = r_
    json.dump(res, open(os.path.join(OD, "geomiss.json"), "w"), indent=1)
    print(json.dumps(res["test"], indent=0))


def owreport(a):
    """The tables file of the study (doc-archive/br-gbl/tables_outer_windows_pair_ranker.md)."""
    J = lambda n: json.load(open(os.path.join(OD, n)))       # noqa: E731
    pc = lambda x, d=1: (f"{100 * x[0]:.{d}f} ± {100 * x[1]:.{d}f}" if x[2] else "—")   # noqa: E731
    L = ["# Wider outer windows, a pair ranker and the region question: tables", "",
         "Companion of `TRAINING_STUDY.md`, section \"Wider outer windows, a pair ranker beside today's outer scorers, and the region question\";",
         "plan `OUTER_WINDOWS_AND_PAIR_RANKER_PLAN.md`. Matched tracks; % ± binomial error unless said otherwise. Test = TTbar 9, 10 + H→ττ 5;",
         "validation = TTbar 8 + H→ττ 4. A member is right when an own cluster is chosen, or nothing is chosen on a surface where the track",
         "has no own cluster at all, or the surface is not crossed.", ""]
    W = J("wstudy.json")
    for set_ in ("val", "test"):
        L += [f"## A1. Window targets, {'validation' if set_ == 'val' else 'test'}", "",
              "| target | surface | crossings | own outside the window | window count mean / 95 % / 99 % | overflow beyond 8 / 4 / 8 / 4 | overflow beyond 16 / 8 / 16 / 8 | own beyond 8 / 4 / 8 / 4 | own beyond 16 / 8 / 16 / 8 |",
              "|---|---|---|---|---|---|---|---|---|"]
        for t, q in W[set_].items():
            for si in OUTER:
                e = q[SNAME[si]]
                n = e["crossings"]
                g = lambda key: next(v for k, v in e.items() if k.startswith(key))      # noqa: E731
                L.append(f"| {float(t) * 100:g} % | {SNAME[si]} | {n:,} | {pc(binom(e['own outside the window'], n), 2)} | {e['window count mean']:.1f} / {e['window count 95 %']:.0f} / {e['window count 99 %']:.0f} | "
                         f"{pc(binom(g('overflow beyond today'), n))} | {pc(binom(g('overflow beyond grown'), n))} | {pc(binom(g('own beyond today'), n), 2)} | {pc(binom(g('own beyond grown'), n), 2)} |")
        L.append("")
    ch = W["choice"]
    L += ["**The choice (validation):** slots grow where the own cluster beyond today's slots exceeds 0.2 % of crossings; then the most own clusters in the slots (ties within one error to the narrower window).", "",
          "| target | slots IL3 / IL4 / ID3 / ID4 | own in the slots, four surfaces (validation) |", "|---|---|---|"]
    for t, c_ in ch["per target"].items():
        L.append(f"| {float(t) * 100:g} % | {' / '.join(str(c_['slots'][x]) for x in ('IL3', 'IL4', 'ID3', 'ID4'))} | {100 * c_['own in the slots']:.2f} ± {100 * c_['error']:.2f} % |")
    L += ["", f"Chosen: **{float(ch['chosen']) * 100:g} %**.", ""]
    R = J("region.json")
    rows = [("today (98 %, 8 / 4 / 8 / 4)", "today")] + [(n_, n_) for n_ in ("wide0.99", "wide0.995", "wide0.995_region") if n_ in R]
    lab = {"today": "today (98 %, slots 8 / 4 / 8 / 4)", "wide0.99": "retrained, 99 % (slots 8 / 4 / 16 / 8)", "wide0.995": "retrained, 99.5 % (slots 16 / 8 / 16 / 8)",
           "wide0.995_region": "retrained, 99.5 %, with a region input"}
    for set_ in ("test", "val"):
        L += [f"## A2. Outer scorers, {'test' if set_ == 'test' else 'validation'}: per surface (all matched crossings)", "",
              "| scorer | surface | own kept | own outside the window | own beyond the slots | kept top another particle's | member right |", "|---|---|---|---|---|---|---|"]
        for _, k_ in rows:
            q = R[k_][set_]["class"]["all matched tracks"]
            for si in OUTER:
                e = q[SNAME[si]]
                L.append(f"| {lab[k_]} | {SNAME[si]} | {pc(e['own kept'])} | {pc(e['own outside the window'], 2)} | {pc(e['own in the window, beyond the slots'], 2)} | {pc(e["kept top another particle's"])} | {pc(e['member right'])} |")
        L.append("")
    for sv in ("|η|", "pT", "class", "region"):
        L += [f"**Outer scorers by {sv}, test** (own kept / member right, %)", "", f"| {sv.replace('|', chr(92) + '|')} | surface | " + " | ".join(lab[k_] for _, k_ in rows) + " |", "|---|---|" + "---|" * len(rows)]
        for bn in R["today"]["test"][sv]:
            for si in OUTER:
                if R["today"]["test"][sv][bn][SNAME[si]]["own kept"][2] < 50:
                    continue
                L.append(f"| {bn} | {SNAME[si]} | " + " | ".join(f"{100 * R[k_]['test'][sv][bn][SNAME[si]]['own kept'][0]:.1f} / {100 * R[k_]['test'][sv][bn][SNAME[si]]['member right'][0]:.1f}" for _, k_ in rows) + " |")
        L.append("")
    for set_ in ("test", "val"):
        Wc = J(f"wcells_wide0.995_wide0.99_{set_}.json")
        for lab_s in ("combined", "TTbar", "H->tautau"):
            w_ = Wc[lab_s]
            L += [f"## A3. The chain, {'test' if set_ == 'test' else 'validation'}, {lab_s.replace('H->tautau', 'H→ττ')}: value, and change against today's 27-fit form ± paired error, µm", "",
                  "Today's 27-fit form: outer top or skip, never both, in the final fit only × inner top, second or skip, price 100; the same form with the new step 1 (retrained outer forests on the wider window).", "",
                  "| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |", "|---|---|---|---|---|---|"]
            for nm, e in w_.items():
                def cell(m, k="core", d=1):
                    v = e[m][k]
                    if not np.isfinite(v):
                        return "—"
                    t_ = e[m].get("vs today")
                    return f"{v:.{d}f}" + (f" ({t_[k]:+.{d}f} ± {t_[k + '_err']:.{d}f})" if t_ and np.isfinite(t_[k]) else "")
                L.append(f"| {nm.replace('wide0.995', 'retrained, 99.5 % window').replace('wide0.99', 'retrained, 99 % window')} | {cell('b/c d0')} | {cell('prompt z0')} | {cell('prompt z0', 'w95', 0)} | {cell('prompt d0')} | {cell('displaced d0', 'core', 0)} |")
            L.append("")
    L += ["## C. The region question", "", "**Training rows (candidates of matched tracks) per surface and region, today's outer scorers**", "", "| surface | barrel only | disc only | transition |", "|---|---|---|---|"]
    for si in OUTER:
        tot = sum(R["training rows"][f"{SNAME[si]} | {r}"] for r in REGIONS)
        L.append(f"| {SNAME[si]} | " + " | ".join(f"{R['training rows'][f'{SNAME[si]} | {r}']:,} ({100 * R['training rows'][f'{SNAME[si]} | {r}'] / max(tot, 1):.0f} %)" for r in REGIONS) + " |")
    L.append("")
    # pair ranker
    for tag, title in (("pair0.995_n50", "declared: shared forest, 50 trees × depth 3, 99.5 % window"), ("pair0.995_n50_sep", "declared secondary: one forest per pair type"),
                       ("pair0.995_n100", "declared larger size: shared forest, 100 trees × depth 3, 99.5 % window"),
                       ("pair0.98_n50", "reported, not chosen: shared forest, 50 trees × depth 3, on today's 98 % window"),
                       ("pair0.98_n100", "reported, not chosen: shared forest, 100 trees × depth 3, on today's 98 % window")):
        if not os.path.exists(os.path.join(OD, f"peval_{tag}.json")):
            continue
        E = J(f"peval_{tag}.json")
        C = J(f"pcompare_{tkey(E['window'])}.json")
        L += [f"## B. Pair ranker, {title}", "", f"Threshold (validation, declared grid): {E['threshold']}; scan: " + ", ".join(f"{k}: {100 * v:.2f} %" for k, v in E["threshold scan (validation, right pairs over all tracks crossing an outer surface)"].items()) + ".",
              f"Diagnostic (declared after the first numbers, validation): per pair type {E['diagnostic: threshold per pair type']}; test right pairs there: " +
              "; ".join(f"{k} {pc(v)}" for k, v in E["diagnostic: test, right pairs at the per-pair-type thresholds"].items()) + ".", ""]
        for sv in ("class", "|η|", "pT", "region"):
            L += [f"**{sv}, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**", "",
                  f"| {sv.replace('|', chr(92) + '|')} | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |", "|---|---|---|---|---|---|---|"]
            for bn in E["test"][sv]:
                for pn in PAIRS:
                    e = E["test"][sv][bn][pn]
                    if e["right pair, all tracks of the pair type"][2] < 50:
                        continue
                    t0 = C["test"]["today's single scorers (98 % window)"][sv][bn][pn]
                    k1 = [k for k in C["test"] if k.startswith("single scorers retrained")] if E["window"] != 0.98 else []
                    t1 = C["test"][k1[0]][sv][bn][pn] if k1 else None
                    cmp_ = lambda x: f"{pc(x['right pair, all tracks of the pair type'])} / {pc(x['both own chosen, tracks with an own cluster on both'])}"   # noqa: E731
                    ceil = t1 if t1 else t0
                    L.append(f"| {bn} | {pn} | {cmp_(e)} | {cmp_(t0)} | {cmp_(t1) if t1 else '—'} | {pc(ceil['ceiling: nearest 4 x nearest 4'])} | {pc(ceil['ceiling: all slots x all slots'])} |")
            L.append("")
    if os.path.exists(os.path.join(OD, "geomiss.json")):
        G = J("geomiss.json")["test"]
        L += ["## The fit review's crossing findings, measured on these tables (test)", "", "| surface | crossings | no own cluster | of which the true helix is beyond \\|z\\| 20.07 cm (nominal radius / + 1 cm) |", "|---|---|---|---|"]
        for s_ in ("IL3", "IL4"):
            q = G[s_]
            L.append(f"| {s_} | {q['crossings']:,} | {q['no own cluster']:,} | {q['no own cluster, true helix beyond |z| 20.07 cm at the nominal radius']:,} / {q['no own cluster, true helix beyond |z| 20.07 cm at the nominal radius + 1 cm']:,} |")
        L += ["", "| surface | crossings | OT helix at 16-16.5 cm, not searched (share of crossings) |", "|---|---|---|"]
        for s_ in ("ID3", "ID4"):
            q = G[s_]
            L.append(f"| {s_} | {q['crossings']:,} | {q['OT helix at 16-16.5 cm (not searched)']:,} ({100 * q['OT helix at 16-16.5 cm (not searched)'] / q['crossings']:.1f} %) |")
        L += ["", "**By |η| (barrel: crossings / no own cluster / true helix beyond the module end; discs: crossings / OT helix in the band)**", "", "| \\|η\\| | IL3 | IL4 | ID3 | ID4 |", "|---|---|---|---|---|"]
        for lo, hi in ETAB:
            bn = f"|η| {lo:.1f}-{hi:.1f}" if hi < 9 else f"|η| above {lo:.1f}"
            L.append(f"| {bn.replace('|η|', '').strip()} | " + " | ".join(" / ".join(f"{x:,}" for x in G[s_][bn]) for s_ in ("IL3", "IL4", "ID3", "ID4")) + " |")
        L.append("")
    txt = "\n".join(L) + "\n"
    p_ = os.path.expanduser("~/smartpixels/doc-archive/br-gbl/tables_outer_windows_pair_ranker.md")
    open(p_, "w").write(txt)
    print(txt[:3000])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["windows", "widecand", "widecands", "wstudy", "wtrain", "wtrains", "region", "ptrain", "peval", "pcompare", "wchain", "wcells", "geomiss", "owreport"])
    ap.add_argument("--sample", default="ttbar")
    ap.add_argument("--fnum", type=int, default=1)
    ap.add_argument("--target", type=float, default=0.98)
    ap.add_argument("--region", action="store_true")
    ap.add_argument("--caps", default="rule")
    ap.add_argument("--names", nargs="*", default=[])
    ap.add_argument("--sep", action="store_true")
    ap.add_argument("--trees", type=int, default=50)
    ap.add_argument("--keep", type=float, default=0.5)
    ap.add_argument("--tag", default="")
    ap.add_argument("--single", default=None)
    ap.add_argument("--set", default="val", choices=["val", "test"])
    ap.add_argument("--nboot", type=int, default=200)
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx", "run with DRB_SPLIT=mixed"
    disk_guard()
    globals()[a.cmd](a)


if __name__ == "__main__":
    main()
