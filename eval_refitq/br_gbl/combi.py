"""What the inner 3 x 3 catches, and the full matrix of outer x inner choices (the physicist's question of 2026-11-25).
Plan (pre-declared): doc-archive/br-gbl/COMBINATORICS_PLAN.md. Scenario AAAA, input tracks _OT, output tracks _BRGBL;
outputs eval/cmb_AAAA_OT_BRGBL_*. Prompt rankers 50 trees x depth 3 (rkmx_out_d3_n50c), displaced inner ranker
20 trees x depth 3 (seed 1). Nothing is retrained. Truth only for labels, the TRUTH-ONLY ceilings and evaluation.

  DRB_SPLIT=mixed python -B combi.py diag    --set test|val      # Part 1: what the 3 x 3 catches (existing outputs)
  DRB_SPLIT=mixed python -B combi.py tables                      # step-1 and final fit tables -> pickle
  DRB_SPLIT=mixed python -B combi.py recheck --set test|val      # rebuilt inner candidates vs the stored ones
  DRB_SPLIT=mixed python -B combi.py variant --set S --outer AB  # one outer combination (AB in 0-2 x 0-2, or T)
  DRB_SPLIT=mixed python -B combi.py cells   --set test|val      # the matrix: picks and evaluation
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import time

import numpy as np
from scipy.stats import chi2 as CHI2

import drb
import fitc
import partb
import rank
from build_table import disk_guard
from check_slots import classes
from partb import INNER, OUTER, THR
from pricecond import DI, EV, HF, PHI, PR, SETS, SLOTS, SUF, choose_general, draws_of, heavy_lane_free, load_combos

partb.SUF = SUF        # the reported broken-line chain's files (cand2_*_g, step1_*_g) for partb.load2; without this
                        # load2 reads the regression-fitted step-1 chain (found 2026-11-25; see TRAINING_STUDY.md)
R0 = "rkmx_out_d3_n50c"
SIZE = "d3n20"
TDF = 0.3                                   # the displaced ranker's frozen threshold (chains A and B of the follow-up)
P = "cmb_AAAA_OT_BRGBL"
SLOTD = dict(zip(INNER, [int(x) for x in SLOTS.split("-")]))
OCAP = {2: 8, 3: 4, 6: 8, 7: 4}             # step-1 outer slots IL3, IL4, ID3, ID4
DCLS = "displaced, not b/c"
RBINS = (("1-5 mm", 0.1, 0.5), ("5-20 mm", 0.5, 2.0), ("2-5 cm", 2.0, 5.0), ("beyond 5 cm", 5.0, 1e9))


def dclass(truth):
    r = np.nan_to_num(truth[:, 9], nan=0.0)
    return (truth[:, 0] > 0) & (r > 0.1) & ~(truth[:, 8] > 0)


def class_masks(truth):
    cl = classes(truth)
    m = {"prompt": cl[PR], "b/c daughters": cl[HF], DCLS: dclass(truth)}
    r = np.nan_to_num(truth[:, 9], nan=0.0)
    for nm, lo, hi in RBINS:
        m[f"{DCLS}, {nm}"] = m[DCLS] & (r > lo) & (r <= hi)
    return m


def widths(x):
    return fitc.widths(x[:, None])


# ==================================================================================================== Part 1
def prompt_scores_and_truth(set_):
    """Per track and inner surface (set order: TTbar files, then H->tautau): the rank of the own cluster among the slot
    candidates by the prompt step-2 score (0 = 1st), and the window flags; and the table ids for the alignment check."""
    import xgboost as xgb
    mods = {}
    for si in INNER:
        b = xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{R0}{SUF}_slots{SLOTS}_{drb.NAME[drb.SURF[si]]}.ubj"))
        b.set_param({"nthread": 3})
        mods[si] = b
    parts = []
    for role in [r for _, r in SETS[set_]]:
        for sample, f in drb.SPLIT[role]:
            c = partb.load2(sample, f, R0, SLOTD)
            nt = len(c["t_ot"])
            score = np.zeros(len(c["trk"]), np.float32)
            for si in INNER:
                k = np.flatnonzero(c["sidx"] == si)
                if len(k):
                    score[k] = mods[si].inplace_predict(partb.feats2(c, k))
            key = c["trk"].astype(np.int64) * 8 + c["sidx"]
            od = np.lexsort((-score, key))
            ko = key[od]
            start = np.r_[0, np.flatnonzero(np.diff(ko)) + 1]
            pos = np.arange(len(ko)) - np.repeat(start, np.diff(np.r_[start, len(ko)]))
            srank = np.empty(len(ko), np.int32)
            srank[od] = pos
            own_rank = np.full((nt, 8), -1, np.int32)
            o = np.flatnonzero(c["own"])
            own_rank[c["trk"][o], c["sidx"][o]] = srank[o]
            d = np.load(drb.table_path(sample, f))
            parts.append({"own_rank": own_rank, "own_in2": c["own_in2"], "has_own2": c["has_own2"], "cross2": c["cross2"],
                          "ids": d["ids"][:, :3].astype(np.int32)})
            del c
    return {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}


TRUTH_CATS = ["own 1st by score", "own 2nd", "own 3rd or lower", "own in the window, not in a slot", "own outside the window",
              "no own cluster on the surface", "surface not varied"]


def truth_cat(T, surf, has):
    rows = np.arange(len(surf))
    r_ = T["own_rank"][rows, surf]
    inw = T["own_in2"][rows, surf]
    hown = T["has_own2"][rows, surf]
    cat = np.select([~has, ~hown, hown & ~inw, inw & (r_ < 0), r_ == 0, r_ == 1], [6, 5, 4, 3, 0, 1], default=2)
    return cat


def diag(a):
    """Part 1 (diagnosis; no choice is made from it): the inner 3 x 3 (chain 2) against the prompt 2 x 2, chain A and
    chain B, outer top-only, on the existing outputs."""
    set_ = a.set
    D, _, _, _, n1 = load_combos(R0, set_)
    # the fits of the outer top-only variant (rebuilt candidates = the stored broken-line ones; displaced candidates on
    # the same fetched candidates, as declared, unlike the earlier studies' regression-chain displaced candidates)
    V0 = dict(np.load(os.path.join(EV, f"{P}_{set_}_o00.npz")))
    assert np.array_equal(V0["ids"], D["ids"][:, :3].astype(np.int32))

    def mk(fi):
        return {"d": V0[f"{fi}_d"].astype(np.float64), "chi2": V0[f"{fi}_chi2"].astype(np.float64), "nskip": V0[f"{fi}_nsk"].astype(np.float64),
                "nc": V0[f"{fi}_nc"], "O": V0[f"{fi}_O"], "used": V0[f"{fi}_used"]}
    cands = [dict(mk(f"p{x}{y}"), tag=(x, y)) for x in range(3) for y in range(3)]
    two = [c for c in cands if c["tag"][0] < 2 and c["tag"][1] < 2]
    T = prompt_scores_and_truth(set_)
    assert np.array_equal(T["ids"], D["ids"][:, :3].astype(np.int32)), "truth categories not aligned"
    k2, d2, *_ = choose_general(cands, PHI)
    others = {"prompt 2 x 2": choose_general(two, PHI), "chain A (2 x 2 + displaced top)": choose_general(two + [mk("d00")], PHI),
              "chain B (2 x 2 + displaced 2 x 2)": choose_general(two + [mk(f"d{x}{y}") for x in range(2) for y in range(2)], PHI)}
    U1 = D["B|U"].copy()
    U1[~(D["B|s1"] >= THR)] = np.nan
    used = np.isfinite(U1[:, INNER])
    order = np.argsort(~used, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(used, order, 1)
    surf = np.array(INNER)[order]
    tags = np.array([c["tag"] for c in cands])[k2]                       # (oa, ob) the 3 x 3 kept
    cats = [truth_cat(T, surf[:, j], has[:, j]) for j in range(2)]
    tru = D["truth"]
    est2 = D["ot"] + d2
    M = class_masks(tru)
    out = {"set": set_, "n_tracks": int(len(tru)), "comparisons": {}}
    kept_name = lambda oa, ob: ("top" if (oa, ob) == (0, 0) else ("an empty surface" if 2 in (oa, ob) else "a second, no empty"))  # noqa: E731
    for xn, kx in others.items():
        estx = D["ot"] + kx[1]
        diff = np.any(est2 != estx, axis=1)
        res = {}
        for cn, m in M.items():
            md = m & diff
            r = {"tracks": int(m.sum()), "differ": int(md.sum()), "differ_share": float(md.sum() / max(m.sum(), 1))}
            # what the 3 x 3 kept on the differing tracks
            r["3x3 kept"] = {}
            for oa in range(3):
                for ob in range(3):
                    n = int((md & (tags[:, 0] == oa) & (tags[:, 1] == ob)).sum())
                    if n:
                        r["3x3 kept"][f"{['best', 'second', 'empty'][oa]} / {['best', 'second', 'empty'][ob]}"] = n
            # truth on the two varied surfaces
            r["truth"] = {f"surface {j + 1}": {TRUTH_CATS[q]: int((md & (cats[j] == q)).sum()) for q in range(7)} for j in range(2)}
            # truth on the surface the 3 x 3 left empty / put a second on
            for lab, opt in (("left empty", 2), ("second", 1)):
                cnt = np.zeros(7, int)
                for j in range(2):
                    w = md & (tags[:, j] == opt)
                    cnt += np.bincount(cats[j][w], minlength=7)
                r[f"truth where the 3x3 {lab}"] = {TRUTH_CATS[q]: int(cnt[q]) for q in range(7)}
            res[cn] = r
        # fixes / breaks and width contributions
        fb = {}
        for cn, col, m in (("prompt z0", 1, M["prompt"]), ("b/c-daughter d0", 0, M["b/c daughters"]), ("displaced d0", 0, classes(tru)[DI]),
                           (f"{DCLS} d0", 0, M[DCLS])):
            tcol = fitc.TR_COL[col]
            r2 = (est2[:, col] - tru[:, tcol]) * 1e4
            rx = (estx[:, col] - tru[:, tcol]) * 1e4
            md = m & diff
            fix = md & (np.abs(r2) < np.abs(rx))
            brk = md & (np.abs(r2) > np.abs(rx))
            c2, w2 = widths(r2[m])
            cx, wx = widths(rx[m])

            def swapped(g):
                y = rx.copy()
                y[g] = r2[g]
                return widths(y[m])
            cf, wf = swapped(fix)
            cb, wb = swapped(brk)
            g = {"n": int(m.sum()), "differ": int(md.sum()), "fixes": int(fix.sum()), "breaks": int(brk.sum()),
                 "core: 3x3 minus other": float(c2[0] - cx[0]), "core: from the fixes": float(cf[0] - cx[0]), "core: from the breaks": float(cb[0] - cx[0]),
                 "w95: 3x3 minus other": float(w2[0] - wx[0]), "w95: from the fixes": float(wf[0] - wx[0]), "w95: from the breaks": float(wb[0] - wx[0])}
            # by what the 3 x 3 kept (for the 95 % width question)
            for kn in ("top", "a second, no empty", "an empty surface"):
                grp = md & np.array([kept_name(x, y) == kn for x, y in tags])
                cg, wg = swapped(grp)
                g[f"kept {kn}: tracks"] = int(grp.sum())
                g[f"kept {kn}: core"] = float(cg[0] - cx[0])
                g[f"kept {kn}: w95"] = float(wg[0] - wx[0])
            fb[cn] = g
        out["comparisons"][xn] = {"classes": res, "fixes_breaks": fb}
    json.dump(out, open(os.path.join(EV, f"{P}_diag_{set_}.json"), "w"), indent=1)
    for xn, v in out["comparisons"].items():
        print(f"##### {set_}: inner 3 x 3 against {xn}")
        for cn, r in v["classes"].items():
            print(f"  {cn:40s} tracks {r['tracks']:6d} differ {r['differ']:5d} ({100 * r['differ_share']:.1f} %) | 3x3 kept {r['3x3 kept']}")
            if not cn.startswith(DCLS + ","):
                print(f"      truth where 3x3 left empty: {r['truth where the 3x3 left empty']}")
                print(f"      truth where 3x3 used a second: {r['truth where the 3x3 second']}")
        for cn, g in v["fixes_breaks"].items():
            print(f"  {cn}: {json.dumps({k: (round(x, 2) if isinstance(x, float) else x) for k, x in g.items()})}")


# ==================================================================================================== Part 2: machinery
TPKL = os.path.join(EV, f"{P}_tables.pkl")


def tables(a):
    """The step-1 broken-line table (outer surfaces only, as partb.step1_gbl) and the final ladder-bit table (as
    dranker.build_MT), from the training files only; pickled so that each matrix job stays small."""
    import fu2
    from fu2b import PT4
    from fu2c import SPLIT_R, with_code
    from fu3 import FullTable
    tr = fu2.load(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])] for s in range(4)])
    trm = {k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}
    del tr
    T = FullTable(PT4, M, rmed, True)
    E = with_code(trm, trm["truth|R"], trm["truth|Z"])
    M.estimate(E, *(E[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    del E
    T1 = FullTable(PT4, M, rmed, True)
    for k in "UVRZ":
        A_ = trm[f"truth|{k}"].copy()
        A_[:, INNER] = np.nan
        trm[f"truth|{k}"] = A_
    E = with_code(trm, trm["truth|R"], trm["truth|Z"])
    M.estimate(E, *(E[f"truth|{k}"] for k in "UVRZ"), cb=T1.add)
    pickle.dump({"M": M, "T": T, "T1": T1}, open(TPKL, "wb"))
    print("tables written", os.path.getsize(TPKL) / 1e6, "MB", flush=True)


def set_files(set_):
    return [f for _, role in SETS[set_] for f in drb.SPLIT[role]]


def recand(sample, f, par, nouter, chi2s, W, t_ot, t_truth):
    """The inner candidates of partb.cands for the step-1 track `par` (one file), rebuilt exactly as partb.cands does
    (nano clusters, the narrowed-window table by step-1 class, slots 8 / 4 / 8 / 4 nearest first), in memory. Returns
    a dict shaped like partb.load2, with nwin2 / cross2 / own_in2 / has_own2 per track."""
    import window_occupancy as WO
    from drb import FC
    O = {k: [] for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own")}
    T = {k: [] for k in ("cross2", "nwin2", "has_own2", "own_in2")}
    n0 = 0
    for cl, tr, ttp, hit in partb.events(sample, f, None):
        nt = len(ttp)
        t1 = partb.helix1(tr, par[n0:n0 + nt])
        nout = nouter[n0:n0 + nt].astype(int)
        aeta = np.abs(WO.eta_of(tr))
        cross2, nwin2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), np.int16)
        has_own2, own_in2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), bool)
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
            keep = rk < SLOTD[si]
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


def windows():
    return json.load(open(os.path.join(drb.OUT, "eval", f"partb_windows_{R0}{SUF}.json")))


def recheck(a):
    """The rebuilt candidates for the stored top-only step 1 against the stored ones (partb.load2), per file."""
    W = windows()
    out = {}
    for sample, f in set_files(a.set):
        c = rank.load_file(sample, f)
        S = np.load(os.path.join(EV, f"step1_{R0}{SUF}_{sample}_f{f:02d}.npz"))
        X = recand(sample, f, S["par"], S["nouter"].astype(int), S["chi2"], W, c["t_ot"], c["t_truth"])
        Y = partb.load2(sample, f, R0, SLOTD)
        nt = len(c["t_ot"])
        keyx = X["trk"].astype(np.int64) * 8 + X["sidx"]
        keyy = Y["trk"].astype(np.int64) * 8 + Y["sidx"]
        ux, cx = np.unique(keyx, return_counts=True)
        uy, cy = np.unique(keyy, return_counts=True)
        allk = np.union1d(ux, uy)

        def lists(key, rz, rk):
            dct_ = {}
            for kk, a_, b_ in zip(key.tolist(), rz[:, 0].tolist(), rz[:, 1].tolist()):
                dct_.setdefault(kk, []).append((round(a_, 4), round(b_, 4)))
            return dct_
        lx, ly = lists(keyx, X["rz"], X["rank"]), lists(keyy, Y["rz"], Y["rank"])
        same = sum(1 for kk in allk.tolist() if lx.get(kk) == ly.get(kk))
        same_set = sum(1 for kk in allk.tolist() if sorted(lx.get(kk, [])) == sorted(ly.get(kk, [])))
        out[f"{sample}{f}"] = {"tracks": nt, "track-surfaces with candidates": int(len(allk)),
                               "identical slot lists (order)": same / len(allk), "identical slot sets": same_set / len(allk),
                               "nwin2 identical": float((X["nwin2"][:, INNER] == Y["nwin2"][:, INNER]).mean()),
                               "cross2 identical": float((X["cross2"][:, INNER] == Y["cross2"][:, INNER]).mean()),
                               "candidate rows rebuilt / stored": len(keyx) / len(keyy)}
        print(sample, f, out[f"{sample}{f}"], flush=True)
    json.dump(out, open(os.path.join(EV, f"{P}_recheck_{a.set}.json"), "w"), indent=1)


def outer_arrays(D, c, s_, choice):
    """Outer clusters (U, V vs the OT helix, R, Z, own) for one outer combination; NaN on the inner surfaces.
    choice: (oa, ob) with 0 best / 1 second / 2 empty on the two innermost used outer surfaces of the top choice
    (order IL3, IL4, ID3, ID4), or 'T' (TRUTH-ONLY: the own cluster in the outer slots, else empty).
    -> U, V, R, Z, O [n, 8], surfaces left empty by choice [n]."""
    nt = len(D["ot"])
    U, V, R_, Z = (np.full((nt, 8), np.nan) for _ in range(4))
    O = np.zeros((nt, 8), bool)
    rows_ = np.arange(nt)

    def put(idx, si, w):
        j = np.maximum(idx, 0)
        U[w, si], V[w, si] = c["feat"][j[w], 0], c["feat"][j[w], 1]
        R_[w, si], Z[w, si] = c["rz"][j[w], 0], c["rz"][j[w], 1]
        O[w, si] = c["own"][j[w]]

    if choice == "T":
        for si in OUTER:
            k = np.flatnonzero((c["sidx"] == si) & c["own"] & (c["rank"] < OCAP[si]))
            first = np.full(nt, -1)
            first[c["trk"][k[::-1]]] = k[::-1]
            put(first, si, first >= 0)
        return U, V, R_, Z, O, np.zeros(nt, np.int8)
    i1, i2, q1 = s_["i1"], s_["i2"], s_["s1"]
    for si in OUTER:
        put(i1[:, si], si, (i1[:, si] >= 0) & (q1[:, si] >= THR))
    used = np.isfinite(U[:, OUTER])
    order = np.argsort(~used, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(used, order, 1)
    surf = np.array(OUTER)[order]
    nskip = np.zeros(nt, np.int8)
    for j, opt in ((0, choice[0]), (1, choice[1])):
        sj = surf[:, j]
        if opt == 1:
            w = has[:, j] & (i2[rows_, sj] >= 0)
            for si in OUTER:
                put(i2[:, si], si, w & (sj == si))
        elif opt == 2:
            w = has[:, j]
            for A_ in (U, V, R_, Z):
                A_[rows_[w], sj[w]] = np.nan
            O[rows_[w], sj[w]] = False
            nskip += w
    return U, V, R_, Z, O, nskip


def variant(a):
    """One outer combination on one set: step-1 refit, rebuilt inner candidates, prompt and displaced scores, and the 14
    inner fits (the 9 of the inner 3 x 3, the TRUTH-ONLY inner, the displaced top and 3 more displaced 2 x 2)."""
    import fu2
    import xgboost as xgb
    from fu2c import with_code
    from dranker import MOD, tag_of
    tb = pickle.load(open(TPKL, "rb"))
    M, T, T1 = tb["M"], tb["T"], tb["T1"]
    choice = "T" if a.outer == "T" else (int(a.outer[0]), int(a.outer[1]))
    W = windows()
    pm, dm = {}, {}
    for si in INNER:
        nm = drb.NAME[drb.SURF[si]]
        pm[si] = xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{R0}{SUF}_slots{SLOTS}_{nm}.ubj"))
        dm[si] = xgb.Booster(model_file=os.path.join(MOD, f"{tag_of(R0, 3, 20, 1)}_{nm}.ubj"))
        pm[si].set_param({"nthread": 3})
        dm[si].set_param({"nthread": 3})
    parts, info = [], {}
    for sample, f in set_files(a.set):
        D = fu2.load([(sample, f)], [R0])
        c = rank.load_file(sample, f)
        s_ = np.load(os.path.join(EV, f"sel_{R0}_{sample}_f{f:02d}.npz"))
        Uo, Vo, Ro, Zo, Oo, nsk_o = outer_arrays(D, c, s_, choice)
        d1, chi1, nc1 = M.estimate(with_code(D, Ro, Zo), Uo, Vo, Ro, Zo, table=T1)
        par = D["ot"] + d1
        nouter = (nc1 // 2).astype(int)
        chi1 = np.nan_to_num(chi1, nan=-1.0)
        if choice == (0, 0):
            S = np.load(os.path.join(EV, f"step1_{R0}{SUF}_{sample}_f{f:02d}.npz"))
            info[f"{sample}{f}: step-1 equals the stored one, largest |par| difference"] = float(np.abs(S["par"] - par).max())
        X = recand(sample, f, par, nouter, chi1, W, c["t_ot"], c["t_truth"])
        del c
        nt = len(D["ot"])
        sp = np.full(len(X["trk"]), -1.0, np.float32)
        sd = np.full(len(X["trk"]), -1.0, np.float32)
        for si in INNER:
            k = np.flatnonzero(X["sidx"] == si)
            if len(k):
                F = partb.feats2(X, k)
                sp[k], sd[k] = pm[si].inplace_predict(F), dm[si].inplace_predict(F)
        cc = {"trk": X["trk"], "sidx": X["sidx"], "t_ot": X["t_ot"]}
        tops = {"p": rank.top2(cc, sp), "d": rank.top2(cc, sd)}
        o = {"Uo": Uo, "Vo": Vo, "Ro": Ro, "Zo": Zo, "Oo": Oo, "nsk_o": nsk_o, "nouter": nouter.astype(np.int8)}
        for side, (i1, i2, q1, q2) in tops.items():
            for pre, idx, q in (("1", i1, q1), ("2", i2, q2)):
                ok = idx >= 0
                j = np.maximum(idx, 0)
                for key, arr in (("U", X["fot"][:, 0]), ("V", X["fot"][:, 1]), ("R", X["rz"][:, 0]), ("Z", X["rz"][:, 1])):
                    A_ = np.full((nt, 8), np.nan)
                    A_[:, INNER] = np.where(ok[:, INNER], arr[j[:, INNER]], np.nan)
                    o[f"{side}{pre}{key}"] = A_
                Oa = np.zeros((nt, 8), bool)
                Oa[:, INNER] = ok[:, INNER] & X["own"][j[:, INNER]]
                o[f"{side}{pre}O"] = Oa
                qq = np.full((nt, 8), np.nan)
                qq[:, INNER] = np.where(ok[:, INNER], q[:, INNER], np.nan)
                o[f"{side}{pre}q"] = qq
        # TRUTH-ONLY inner: the own cluster among the rebuilt slot candidates
        first = np.full((nt, 8), -1)
        k = np.flatnonzero(X["own"])[::-1]
        first[X["trk"][k], X["sidx"][k]] = k
        ok = first >= 0
        j = np.maximum(first, 0)
        for key, arr in (("U", X["fot"][:, 0]), ("V", X["fot"][:, 1]), ("R", X["rz"][:, 0]), ("Z", X["rz"][:, 1])):
            A_ = np.full((nt, 8), np.nan)
            A_[:, INNER] = np.where(ok[:, INNER], arr[j[:, INNER]], np.nan)
            o[f"t{key}"] = A_
        Ot = np.zeros((nt, 8), bool)
        Ot[:, INNER] = ok[:, INNER]
        o["tO"] = Ot
        o["Dids"] = D["ids"]
        parts.append(o)
        del X, D
    G = {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}
    del parts
    Dall = fu2.load(set_files(a.set), [R0])
    assert np.array_equal(Dall["ids"], G["Dids"]), "not aligned"
    ests = lambda U, V, R_, Z: M.estimate(with_code(Dall, R_, Z), U, V, R_, Z, table=T)        # noqa: E731
    n = len(Dall["ot"])
    rows_ = np.arange(n)

    def merge(src):                       # outer part of this variant + inner part from `src` prefix (or masks)
        U, V, R_, Z, Oa = (G[f"{k}o"].copy() for k in "UVRZO")
        for k_, A_ in (("U", U), ("V", V), ("R", R_), ("Z", Z)):
            A_[:, INNER] = src[k_][:, INNER]
        Oa[:, INNER] = src["O"][:, INNER]
        return U, V, R_, Z, Oa

    fits = {}
    # the prompt inner top choice (0.1) and its two innermost used surfaces
    top = {k: G[f"p1{k}"].copy() for k in "UVRZO"}
    drop = ~(G["p1q"] >= THR)
    for k in "UVRZ":
        top[k][drop] = np.nan
    top["O"][drop] = False
    top_inner = np.isfinite(top["U"][:, INNER])
    order = np.argsort(~top_inner, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(top_inner, order, 1)
    surf = np.array(INNER)[order]
    sec = {k: G[f"p2{k}"] for k in "UVRZO"}
    for oa in range(3):
        for ob in range(3):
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
            fits[f"p{oa}{ob}"] = (merge(src), nsk)
    fits["truth"] = (merge({k: G[f"t{k}"] for k in "UVRZO"}), np.zeros(n, np.int8))
    # displaced top and displaced 2 x 2 (t_d frozen; per-surface empty rule of the follow-up)
    db = {k: G[f"d1{k}"].copy() for k in "UVRZO"}
    kd = G["d1q"] >= TDF
    for k in "UVRZ":
        db[k][~kd] = np.nan
    db["O"][~kd] = False
    used_b = np.isfinite(db["U"][:, INNER])
    order_d = np.argsort(~used_b, axis=1, kind="stable")[:, :2]
    has_d = np.take_along_axis(used_b, order_d, 1)
    surf_d = np.array(INNER)[order_d]
    dsec = {k: G[f"d2{k}"] for k in "UVRZO"}
    for oa in range(2):
        for ob in range(2):
            src = {k: v.copy() for k, v in db.items()}
            for jj, opt in ((0, oa), (1, ob)):
                if opt == 1:
                    sj = surf_d[:, jj]
                    w = has_d[:, jj] & np.isfinite(dsec["U"][rows_, sj])
                    for k in "UVRZO":
                        src[k][rows_[w], sj[w]] = dsec[k][rows_[w], sj[w]]
            nsk = (top_inner & ~np.isfinite(src["U"][:, INNER])).sum(1).astype(np.int8)
            fits[f"d{oa}{ob}"] = (merge(src), nsk)
    out = {"nsk_o": G["nsk_o"], "nouter": G["nouter"], "ids": Dall["ids"][:, :3].astype(np.int32)}
    for nm, ((U, V, R_, Z, Oa), nsk) in fits.items():
        d, chi2, nc = ests(U, V, R_, Z)
        out[f"{nm}_d"] = d.astype(np.float32)
        out[f"{nm}_chi2"] = np.where(np.isfinite(chi2), chi2, 0.0).astype(np.float32)
        out[f"{nm}_nc"] = nc.astype(np.int8)
        out[f"{nm}_nsk"] = nsk
        out[f"{nm}_O"] = Oa
        out[f"{nm}_used"] = np.isfinite(U)
    # check against the stored nine combinations for the top-only outer combination
    if choice == (0, 0):
        Zc = np.load(os.path.join(EV, f"pcond_combos_{R0}{SUF}_{a.set}.npz"))
        assert np.array_equal(Zc["ids"][:, :3].astype(np.int32), out["ids"])
        for oa in range(3):
            for ob in range(3):
                dd = np.abs(Zc[f"c{oa}{ob}_d"][:, :2] - out[f"p{oa}{ob}_d"][:, :2]) * 1e4
                info[f"inner {oa}{ob}: share of tracks with |d0| or |z0| differing by > 0.01 um from the stored candidates"] = float((dd.max(1) > 0.01).mean())
    out["info"] = np.array(json.dumps(info))
    np.savez_compressed(os.path.join(EV, f"{P}_{a.set}_o{a.outer}.npz"), **out)
    print("variant", a.set, a.outer, "tracks", n, json.dumps(info), flush=True)


# ==================================================================================================== Part 2: cells
OUTS = [f"{x}{y}" for x in range(3) for y in range(3)] + ["T"]
# Plain names (the physicist, 2026-11-25): each option by what each surface of the pair may take.
TS, TSS, TRU = "top or skip", "top, second or skip", "true own clusters"
DT, DTS = "top or second, plus the displaced ranker's top", "top or second, plus the displaced ranker's top or second"
ROWS = {"top": ["00"], "top or second": ["00", "01", "10", "11"], TS: ["00", "02", "20", "22"], TSS: OUTS[:9], TRU: ["T"]}
P2 = ["p00", "p01", "p10", "p11"]
COLS = {"top": ["p00"], "top or second": P2, TS: ["p00", "p02", "p20", "p22"], TSS: [f"p{x}{y}" for x in range(3) for y in range(3)],
        TRU: ["truth"], DT: P2 + ["d00"], DTS: P2 + ["d00", "d01", "d10", "d11"]}
TODAY = ("top", TSS)
PRICES = [30.0, 50.0, 100.0, 200.0]
FK = ("d", "chi2", "nc", "O", "used")
MET2 = {"b/c d0": (0, "hf"), "prompt d0": (0, "pr"), "displaced d0": (0, "di"), "prompt z0": (1, "pr"), "prompt 1/R": (2, "pr"),
        "prompt phi0": (3, "pr"), "prompt tanL": (4, "pr"), "displaced not b/c d0": (0, "dnb")}


def load_variants(set_):
    return {o: dict(np.load(os.path.join(EV, f"{P}_{set_}_o{o}.npz"))) for o in OUTS}


def pick(V, row, col, price):
    """Lowest chi2 + price x (outer + inner surfaces left empty) over the cell's outer x inner combinations; ties to the
    earlier one. -> kept outer index, kept inner index, and the kept fit's d, chi2, nc, O, used."""
    keys = [(o, fi) for o in ROWS[row] for fi in COLS[col]]
    cost = np.stack([V[o][f"{fi}_chi2"].astype(np.float64) + price * (V[o]["nsk_o"] + V[o][f"{fi}_nsk"]) for o, fi in keys])
    k = np.argmin(cost, axis=0)
    del cost
    out = {}
    for key in FK:
        ref = V[keys[0][0]][f"{keys[0][1]}_{key}"]
        arr = np.empty_like(ref)
        for i, (o, fi) in enumerate(keys):
            m = k == i
            arr[m] = V[o][f"{fi}_{key}"][m]
        out[key] = arr
    oi = np.array([ROWS[row].index(o) for o, _ in keys])[k]
    ii = np.array([COLS[col].index(fi) for _, fi in keys])[k]
    return oi, ii, out


def evaluate2(D, est, ref, nboot, pairs=()):
    """Core and 95 % widths with event-bootstrap errors and paired differences against `ref` ("vs today") and for the
    extra (name, other) pairs ("vs <other>"), for MET2."""
    tru = D["truth"]
    cl = classes(tru)
    sel = {"hf": cl[HF], "pr": cl[PR], "di": cl[DI], "dnb": dclass(tru)}
    draws = draws_of(D, nboot)
    names = list(est)
    out = {n: {} for n in names}
    for met, (j, cn) in MET2.items():
        m = sel[cn]
        res = np.column_stack([est[n][:, j] - tru[:, fitc.TR_COL[j]] for n in names])
        if j == 3:
            from drb import FC
            res = FC.wrap(res)
        Rm = (res * fitc.SCALE[j]).astype(np.float32)
        c, w = fitc.widths(Rm[m])
        Bs = [fitc.widths(Rm[d][m[d]]) for d in draws]
        C, Wd = np.array([b[0] for b in Bs]), np.array([b[1] for b in Bs])
        k = names.index(ref) if ref in names else None
        for i, n in enumerate(names):
            o = {"n": int(m.sum()), "core": float(c[i]), "core_err": float(np.nanstd(C[:, i])), "w95": float(w[i]), "w95_err": float(np.nanstd(Wd[:, i]))}
            if k is not None and n != ref:
                o["vs today"] = {"core": float(c[i] - c[k]), "core_err": float(np.nanstd(C[:, i] - C[:, k])),
                                 "w95": float(w[i] - w[k]), "w95_err": float(np.nanstd(Wd[:, i] - Wd[:, k]))}
            for n1_, n2_ in pairs:
                if n1_ == n and n2_ in names:
                    q = names.index(n2_)
                    o[f"vs {n2_}"] = {"core": float(c[i] - c[q]), "core_err": float(np.nanstd(C[:, i] - C[:, q])),
                                      "w95": float(w[i] - w[q]), "w95_err": float(np.nanstd(Wd[:, i] - Wd[:, q]))}
            out[n][met] = o
    return out


def cell_extras(D, kept, oi, ii):
    m = D["truth"][:, 0] > 0
    hown = D["has_own"] & m[:, None]
    O, used = kept["O"], kept["used"]
    r = {}
    for nm, S in (("outer", OUTER), ("inner", INNER)):
        h = hown[:, S]
        r[f"own kept, {nm}"] = float(O[:, S][h].sum() / max(h.sum(), 1))
        u = used[:, S] & m[:, None]
        r[f"kept cluster not own, {nm}"] = float((u & ~O[:, S]).sum() / max(u.sum(), 1))
    nc = kept["nc"].astype(int)
    mm = m & (nc > 0)
    r["chi2 tail share"] = float((CHI2.sf(kept["chi2"][mm].astype(np.float64), nc[mm]) < 0.01).mean())
    cl = class_masks(D["truth"])
    r["kept outer combination not the top, by class"] = {cn: float((oi[mk] > 0).mean()) for cn, mk in cl.items() if mk.sum() and not cn.startswith(DCLS + ",")}
    r["kept inner combination not the first, by class"] = {cn: float((ii[mk] > 0).mean()) for cn, mk in cl.items() if mk.sum() and not cn.startswith(DCLS + ",")}
    return r


def cells(a):
    from dranker import load_d22, load_dcand, with_price
    set_ = a.set
    D = fitc.load_role(set_files(set_), [])
    V = load_variants(set_)
    ids = D["ids"][:, :3].astype(np.int32)
    for o in OUTS:
        assert np.array_equal(V[o]["ids"], ids), f"variant {o} not aligned"
    n1 = int((D["sample"] == 0).sum())
    est, kepts = {"seedlessRefit": D["refit"][:, :5]}, {}
    for row in ROWS:
        for col in COLS:
            oi, ii, kept = pick(V, row, col, PHI)
            nm = f"{row} | {col}"
            est[nm] = D["ot"] + kept["d"].astype(np.float64)
            kepts[nm] = (kept, oi, ii)
    # references on the same tracks: today's cell from the stored candidates; chains A and B as reported earlier
    # (their displaced candidates came from the regression-fitted step-1 chain's candidate tables)
    Dc, cands, _, _, _ = load_combos(R0, set_)
    assert np.array_equal(Dc["ids"][:, :3].astype(np.int32), ids)
    two = [c for c in cands if c["tag"][0] < 2 and c["tag"][1] < 2]
    _, dcs = load_dcand(R0, SIZE, set_)
    _, d22, _ = load_d22(R0, SIZE, set_)
    dtop = [x for x in dcs if abs(x["td"] - TDF) < 1e-9][0]
    est["today, stored candidates"] = D["ot"] + choose_general(cands, PHI)[1]
    est[f"inner {DT}: as reported earlier"] = D["ot"] + choose_general(two + [with_price(dtop, PHI)], PHI)[1]
    est[f"inner {DTS}: as reported earlier"] = D["ot"] + choose_general(two + [with_price(x, PHI) for x in d22[TDF]], PHI)[1]
    est["inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): as reported earlier"] = D["ot"] + choose_general(cands[:1] + [with_price(dtop, 30.0)], PHI)[1]
    v0 = V["00"]
    c4 = [{"d": v0["p00_d"].astype(np.float64), "chi2": v0["p00_chi2"].astype(np.float64), "nskip": v0["p00_nsk"].astype(np.float64),
           "nc": v0["p00_nc"], "O": v0["p00_O"], "used": v0["p00_used"]},
          {"d": v0["d00_d"].astype(np.float64), "chi2": v0["d00_chi2"].astype(np.float64), "nskip": v0["d00_nsk"].astype(np.float64),
           "nc": v0["d00_nc"], "O": v0["d00_O"], "used": v0["d00_used"], "offset": (30.0 - PHI) * v0["d00_nsk"].astype(np.float64)}]
    est["inner top, plus the displaced ranker's top (t_d 0.3, P_d 30): displaced on the broken-line candidates"] = D["ot"] + choose_general(c4, PHI)[1]
    del c4, v0
    del Dc, cands, two, dcs, d22, dtop
    # secondary: one price per cell (cells with an empty option), tuned on validation only
    multi = [(r, c) for r in ROWS for c in COLS if r in (TS, TSS) or c in (TS, TSS, DT, DTS)]
    sec_file = os.path.join(EV, f"{P}_secondary_picks.json")
    if set_ == "val":
        for r, c in multi:
            for pr_ in PRICES:
                if pr_ != PHI:
                    est[f"{r} | {c} | price {pr_:g}"] = D["ot"] + pick(V, r, c, pr_)[2]["d"].astype(np.float64)
    else:
        sp = json.load(open(sec_file))
        for r, c in multi:
            pr_ = sp[f"{r} | {c}"]["price"]
            if pr_ != PHI:
                est[f"{r} | {c} | price {pr_:g} (secondary)"] = D["ot"] + pick(V, r, c, pr_)[2]["d"].astype(np.float64)
    today = " | ".join(TODAY)
    res = {}
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Ds = {k: v[sl] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(D["ot"])}
        pairs = [(f"top | {c}", f"{r} | {c}") for c in COLS for r in ("top or second", TS, TSS, TRU)] + [(f"top | {TS}", "top | top")]
        res[lab] = {"widths": evaluate2(Ds, {n: e[sl] for n, e in est.items()}, today, a.nboot, pairs),
                    "extras": {n: cell_extras(Ds, {k: v[sl] for k, v in kk.items()}, oi[sl], ii[sl]) for n, (kk, oi, ii) in kepts.items()}}
    if set_ == "val":
        W = res["combined"]["widths"]
        picks = {}
        for r, c in multi:
            base = f"{r} | {c}"
            pts = [(PHI, base)] + [(pr_, f"{base} | price {pr_:g}") for pr_ in PRICES if pr_ != PHI]
            adm = []
            for pr_, nm in pts:
                if pr_ == PHI:
                    adm.append((pr_, nm))
                    continue
                dz = W[nm]["prompt z0"]["core"] - W[base]["prompt z0"]["core"]
                db = W[nm]["b/c d0"]["core"] - W[base]["b/c d0"]["core"]
                rw = W[nm]["prompt z0"]["w95"] / W[base]["prompt z0"]["w95"]
                if dz <= 0.1 and db <= 0.1 and rw <= 1.05:
                    adm.append((pr_, nm))
            dmin = min(W[nm]["displaced d0"]["core"] for _, nm in adm)
            best = max([x for x in adm if W[x[1]]["displaced d0"]["core"] <= dmin + 15.0], key=lambda x: x[0])
            picks[base] = {"price": best[0], "admissible": [x[0] for x in adm]}
        json.dump(picks, open(sec_file, "w"), indent=1)
    out = {"set": set_, "results": res, "rows": ROWS, "cols": COLS, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "variant info": {o: json.loads(str(V[o]["info"])) for o in OUTS if "info" in V[o]}}
    json.dump(out, open(os.path.join(EV, f"{P}_cells_{set_}.json"), "w"), indent=1)
    W = res["combined"]["widths"]
    print(f"##### {set_} combined (core; prompt z0 95 % in brackets; vs today)")
    for n in est:
        w = W[n]
        v = w["prompt z0"].get("vs today")
        s = (f" | vs today: bc {w['b/c d0']['vs today']['core']:+.2f}±{w['b/c d0']['vs today']['core_err']:.2f} z0 {v['core']:+.2f}±{v['core_err']:.2f} "
             f"w95 {v['w95']:+.0f}±{v['w95_err']:.0f} displ {w['displaced d0']['vs today']['core']:+.0f}±{w['displaced d0']['vs today']['core_err']:.0f}") if v else ""
        print(f"  {n:62s} bc {w['b/c d0']['core']:5.1f} z0 {w['prompt z0']['core']:6.1f} ({w['prompt z0']['w95']:5.0f}) displ {w['displaced d0']['core']:5.0f} "
              f"pd0 {w['prompt d0']['core']:5.1f}{s}")


# ==================================================================================================== report
LBL = {"top": "top (1)", "top or second": "top or second (4)", TS: "top or skip (4)", TSS: "top, second or skip (9)",
       TRU: "true own clusters", DT: DT + " (5)", DTS: DTS + " (8)"}
NOUT = {"top": 1, "top or second": 4, TS: 4, TSS: 9, TRU: 1}
# inner fits and chi2 per outer combination, per pipeline, at the largest pattern [E]: (alone in the pairing, with rivals)
INNER_DSP = {"top": (80, 352), "top or second": (348, 348), TS: (990, 990), TSS: (1110, 1110), DT: (700, 700), DTS: (696, 696)}
NFIT = {"top": 1, "top or second": 4, TS: 4, TSS: 9, DT: 5, DTS: 8}
FITLUT = {"top": 5, "top or second": 8, TS: 8, TSS: 10, DT: 12, DTS: 12}


def cost(row, col):
    """[E] per unit (2 pipelines), at the largest pattern (k = 8): every outer combination is its own step-1 fit (20
    DSPs per pipeline), projection update (40), fetch and keep-nearest (60k LUTs per unit), step-2 forests (196k per unit,
    50 trees x depth 3) and, with the displaced ranker, displaced forests (72k); its inner fits share nothing with the
    other outer combinations' (different step-1 tracks, different candidates). A lone fit in the pairing needs no chi2.
    'top or skip' inner: the same four surface patterns as 'top, second or skip' (fits 4 x 10 k, an outer block of chi2
    per pattern), without the second-choice candidates' own terms: about 990 per pipeline (four fully separate
    patterns, n^2 + n each: 1,128)."""
    no = NOUT[row]
    single, multi = INNER_DSP[col]
    inner = single if (no == 1 and col == "top") else multi
    dsp = 2 * no * (20 + 40 + inner)
    lut = no * (60 + 196 + (72 if col in (DT, DTS) else 0)) + no * FITLUT[col]
    nc = no * NFIT[col]
    lev = int(np.ceil(np.log2(max(nc, 1))))
    return {"fits": nc, "DSPs": dsp, "LUTs (k)": lut, "final-choice levels": lev, "store copies": no}


def report(a):
    T = json.load(open(os.path.join(EV, f"{P}_cells_test.json")))
    sp = json.load(open(os.path.join(EV, f"{P}_secondary_picks.json")))
    L = []
    pm = lambda w, m, k="core": (f"{w[m][k]:.1f} ± {w[m][k + '_err']:.1f}" if np.isfinite(w[m][k]) else "—")  # noqa: E731
    pd_ = lambda w, m, k="core", f=1, ref="vs today": (f"{w[m][ref][k]:+.{f}f} ± {w[m][ref][k + '_err']:.{f}f}" if ref in w[m] and np.isfinite(w[m][ref][k]) else "—")  # noqa: E731
    W = T["results"]["combined"]["widths"]
    today = " | ".join(TODAY)
    for met, k, f, title in (("prompt z0", "core", 1, "prompt z0 core"), ("prompt z0", "w95", 0, "prompt z0 95 % width"),
                             ("b/c d0", "core", 1, "b/c-daughter d0 core"), ("prompt d0", "core", 1, "prompt d0 core"),
                             ("displaced d0", "core", 0, "displaced d0 core"), ("displaced not b/c d0", "core", 0, "displaced, not b/c, d0 core")):
        L += [f"\n**{title}, combined test: value, and change against today's pairing (outer top × inner top, second or skip) ± paired error, µm**\n",
              "| outer option \\ inner option | " + " | ".join(LBL[c] for c in COLS) + " |", "|---|" + "---|" * len(COLS)]
        for r in ROWS:
            cells_ = []
            for c in COLS:
                w = W[f"{r} | {c}"]
                v = f"{w[met][k]:.{f}f}"
                cells_.append(f"**{v}** (today)" if (r, c) == TODAY else f"{v} ({pd_(w, met, k, f)})")
            L.append(f"| {LBL[r]} | " + " | ".join(cells_) + " |")
    # what the skip option keeps (outer top)
    L += ["\n**Outer top × inner top or skip, against today's pairing and against inner top** (combined test; µm; the share kept = (inner top − inner top or skip) / (inner top − inner top, second or skip))\n",
          "| column | inner top | inner top or skip | inner top, second or skip (today) | top or skip minus today | share of today's gain over inner top kept |", "|---|---|---|---|---|---|"]
    for met, k, f in (("prompt z0", "core", 1), ("prompt z0", "w95", 0), ("prompt d0", "core", 1), ("b/c d0", "core", 1),
                      ("displaced d0", "core", 0), ("displaced not b/c d0", "core", 0)):
        a_, b_, c_ = W["top | top"][met][k], W[f"top | {TS}"][met][k], W[today][met][k]
        sh = (a_ - b_) / (a_ - c_) if abs(a_ - c_) > 1e-9 else float("nan")
        L.append(f"| {met} {'95 %' if k == 'w95' else 'core'} | {a_:.{f}f} | {b_:.{f}f} | {c_:.{f}f} | {pd_(W[f'top | {TS}'], met, k, f)} | {100 * sh:.0f} % |")
    for lab in ("TTbar", "H->tautau", "combined"):
        Wl, Xl = T["results"][lab]["widths"], T["results"][lab]["extras"]
        sname = lab.replace("H->tautau", "H→ττ")
        note = " (the b/c-daughter column is empty: 25 b/c daughters, fewer than the 40 a width needs; prompt d0 has its own column)" if lab == "H->tautau" else ""
        L += [f"\n**All pairings, {sname} test**{note} (core ± error, µm; 1/R in 1e-5 /cm, φ0 in mrad, tan λ in 1e-3; prompt tracks for 1/R, φ0, tan λ)\n",
              "| outer option \\| inner option | b/c d0 | prompt z0 (95 %) | displaced d0 | prompt d0 | displaced not b/c d0 | 1/R | φ0 | tan λ | own kept outer / inner | kept not own outer / inner | χ² tail |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        names = [n for n in Wl if n != "seedlessRefit"]
        for n in ["seedlessRefit"] + names:
            w = Wl[n]
            x = Xl.get(n)
            ex = (f"{x['own kept, outer']:.3f} / {x['own kept, inner']:.3f} | {x['kept cluster not own, outer']:.3f} / {x['kept cluster not own, inner']:.3f} | "
                  f"{100 * x['chi2 tail share']:.1f} %") if x else " | | "
            nm = n.replace(" | ", " \\| ")
            L.append(f"| {nm} | {pm(w, 'b/c d0')} | {w['prompt z0']['core']:.1f} ± {w['prompt z0']['core_err']:.1f} ({w['prompt z0']['w95']:.0f}) | "
                     f"{w['displaced d0']['core']:.0f} ± {w['displaced d0']['core_err']:.0f} | {pm(w, 'prompt d0')} | {w['displaced not b/c d0']['core']:.0f} ± {w['displaced not b/c d0']['core_err']:.0f} | "
                     f"{pm(w, 'prompt 1/R')} | {pm(w, 'prompt phi0', 'core')} | {pm(w, 'prompt tanL')} | {ex} |")
        L += [f"\n**Changes against today's pairing, {sname} test, paired errors** (b/c d0 / prompt z0 core / prompt z0 95 % / displaced d0 / prompt d0 / 1/R / φ0 / tan λ)\n",
              "| outer option \\| inner option | change |", "|---|---|"]
        for n in names:
            w = Wl[n]
            if "vs today" not in w["prompt z0"]:
                continue
            L.append(f"| {n.replace(' | ', ' \\| ')} | {pd_(w, 'b/c d0')} / {pd_(w, 'prompt z0')} / {pd_(w, 'prompt z0', 'w95', 0)} / {pd_(w, 'displaced d0', 'core', 0)} / "
                     f"{pd_(w, 'prompt d0')} / {pd_(w, 'prompt 1/R')} / {pd_(w, 'prompt phi0', 'core', 2)} / {pd_(w, 'prompt tanL', 'core', 2)} |")
    L += ["\n**The loss from the outer top choice, combined test** (outer top minus the other outer option, same inner option; ± paired error; positive = outer top is worse), µm\n",
          "| inner option | outer option compared | prompt z0 core | prompt z0 95 % | prompt d0 | b/c d0 | displaced d0 | displaced not b/c d0 |", "|---|---|---|---|---|---|---|---|"]
    for c in COLS:
        w = W[f"top | {c}"]
        for r in (TRU, "top or second", TS, TSS):
            ref = f"vs {r} | {c}"
            L.append(f"| {LBL[c]} | {LBL[r]} | {pd_(w, 'prompt z0', 'core', 1, ref)} | {pd_(w, 'prompt z0', 'w95', 0, ref)} | {pd_(w, 'prompt d0', 'core', 1, ref)} | "
                     f"{pd_(w, 'b/c d0', 'core', 1, ref)} | {pd_(w, 'displaced d0', 'core', 0, ref)} | {pd_(w, 'displaced not b/c d0', 'core', 0, ref)} |")
    L += ["\n**The declared rule** (combined test): better than today's pairing on one of b/c d0, prompt z0 core, prompt z0 95 %, displaced d0, prompt d0 by more than 2 paired errors, and not worse by more than 2 on any of them (true-own-cluster ceilings excluded)\n",
          "| outer option \\| inner option | better beyond 2 errors | worse beyond 2 errors | changes the recommendation |", "|---|---|---|---|"]
    keys = (("b/c d0", "core"), ("prompt z0", "core"), ("prompt z0", "w95"), ("displaced d0", "core"), ("prompt d0", "core"))
    nt = 0
    for r in ROWS:
        for c in COLS:
            if r == TRU or c == TRU or (r, c) == TODAY:
                continue
            nt += 1
            w = W[f"{r} | {c}"]
            better = [f"{m} {'95 %' if k == 'w95' else 'core'}" for m, k in keys if w[m]["vs today"][k] < -2 * w[m]["vs today"][k + "_err"]]
            worse = [f"{m} {'95 %' if k == 'w95' else 'core'}" for m, k in keys if w[m]["vs today"][k] > 2 * w[m]["vs today"][k + "_err"]]
            L.append(f"| {r} \\| {c} | {', '.join(better) or '—'} | {', '.join(worse) or '—'} | {'**yes**' if better and not worse else 'no'} |")
    L.append(f"\n({nt} pairings × 5 columns = {5 * nt} tests.)")
    L += ["\n**Secondary (declared): one price per pairing tuned on validation** (grid 30 / 50 / 100 / 200; admissible within +0.1 µm and 1.05 × of the same pairing at 100)\n",
          "| outer option \\| inner option | picked price (admissible) | test: change against the same pairing at 100: b/c d0 / prompt z0 / 95 % / displaced d0 |", "|---|---|---|"]
    for base, v in sp.items():
        nm = f"{base} | price {v['price']:g} (secondary)"
        if nm in W:
            w, w0 = W[nm], W[base]
            L.append(f"| {base.replace(' | ', ' \\| ')} | {v['price']:g} ({', '.join(f'{x:g}' for x in v['admissible'])}) | "
                     f"{w['b/c d0']['core'] - w0['b/c d0']['core']:+.1f} / {w['prompt z0']['core'] - w0['prompt z0']['core']:+.1f} / "
                     f"{w['prompt z0']['w95'] - w0['prompt z0']['w95']:+.0f} / {w['displaced d0']['core'] - w0['displaced d0']['core']:+.0f} |")
        else:
            L.append(f"| {base.replace(' | ', ' \\| ')} | 100 ({', '.join(f'{x:g}' for x in v['admissible'])}) | (the primary) |")
    L += ["\n**Cost per unit (2 pipelines) [E]** (largest pattern k = 8; every outer combination its own step-1 fit, projection, fetch, step-2 forests and inner fits)\n",
          "| outer option \\| inner option | fits per track | DSPs (step-1 + projection + final fits and χ²) | LUTs (fetch + forests + fit logic) | final-choice levels | cluster-store read copies |",
          "|---|---|---|---|---|---|"]
    for r in ("top", "top or second", TS, TSS):
        for c in COLS:
            if c == TRU:
                continue
            q = cost(r, c)
            L.append(f"| {r} \\| {c} | {q['fits']} | {q['DSPs']:,} | {q['LUTs (k)']:,}k | {q['final-choice levels']} | {q['store copies']} |")
    refs = [n for n in W if "as reported earlier" in n or "broken-line candidates" in n or n == "today, stored candidates"]
    L.append("\nReferences on the same tracks (b/c d0 / prompt z0 / 95 % / displaced d0): " + "; ".join(
        f"{n}: {W[n]['b/c d0']['core']:.1f} / {W[n]['prompt z0']['core']:.1f} / {W[n]['prompt z0']['w95']:.0f} / {W[n]['displaced d0']['core']:.0f}" for n in refs))
    txt = "\n".join(L) + "\n"
    open(os.path.join(EV, f"{P}_report.md"), "w").write(txt)
    print(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["diag", "tables", "recheck", "variant", "cells", "report"])
    ap.add_argument("--set", default="test", choices=["val", "test"])
    ap.add_argument("--outer", default="00")
    ap.add_argument("--nboot", type=int, default=200)
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx", "run with DRB_SPLIT=mixed"
    if not heavy_lane_free():
        raise SystemExit("the heavy-lane lock is held by a live process: not starting")
    disk_guard()
    globals()[a.cmd](a)


if __name__ == "__main__":
    main()
