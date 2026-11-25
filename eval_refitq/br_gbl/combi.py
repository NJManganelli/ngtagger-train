"""What the inner 3 x 3 catches, and the full matrix of outer x inner choices (the physicist's question of 2026-11-25).
Plan (pre-declared): doc-archive/br-gbl/COMBINATORICS_PLAN.md. Scenario AAAA, input tracks _OT, output tracks _BRGBL;
outputs eval/cmb_AAAA_OT_BRGBL_*. Prompt rankers 50 trees x depth 3 (rkmx_out_d3_n50c), displaced inner ranker
20 trees x depth 3 (seed 1). Nothing is retrained. Truth only for labels, the TRUTH-ONLY ceilings and evaluation.

  DRB_SPLIT=mixed python -B combi.py diag    --set test|val      # Part 1: what the 3 x 3 catches (existing outputs)
  DRB_SPLIT=mixed python -B combi.py tables                      # step-1 and final fit tables -> pickle
  DRB_SPLIT=mixed python -B combi.py recheck --set test|val      # rebuilt inner candidates vs the stored ones
  DRB_SPLIT=mixed python -B combi.py variant --set S --outer AB  # one outer combination (AB in 0-2 x 0-2, or T)
  DRB_SPLIT=mixed python -B combi.py cells   --set test|val      # the matrix: picks and evaluation
  DRB_SPLIT=mixed python -B combi.py finalskip --set test|val    # second addendum: the outer skip in the final fit only
  DRB_SPLIT=mixed python -B combi.py fscells   --set val, then test  # its picks, evaluation and mechanism check
  DRB_SPLIT=mixed python -B combi.py fsreport                    # its report
  DRB_SPLIT=mixed python -B combi.py dropfits --set test|val     # third addendum: top / true clusters without each surface
  DRB_SPLIT=mixed python -B combi.py dropped  --set test|val     # which clusters get dropped
  DRB_SPLIT=mixed python -B combi.py dropreport                  # its report
  DRB_SPLIT=mixed python -B combi.py outerown --set test|val     # where the own outer cluster ends up (descriptive)
  DRB_SPLIT=mixed python -B combi.py ooreport                    # its tables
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


def gather(set_, choice, tb, extra=(), cand=None, sel=None):
    """One outer combination on one set: step-1 refit, rebuilt inner candidates, prompt and displaced scores, per-file;
    concatenated. extra: further outer combinations whose outer clusters (not their step 1) are kept beside, as
    '<k>o<oa><ob>' and 'nsk_o<oa><ob>' (the outer skip in the final fit only). cand(sample, f) / sel(sample, f): the
    outer candidates and the step-1 selection (default: today's). -> G, Dall, info."""
    import fu2
    import xgboost as xgb
    from fu2c import with_code
    from dranker import MOD, tag_of
    M, T1 = tb["M"], tb["T1"]
    W = windows()
    pm, dm = {}, {}
    for si in INNER:
        nm = drb.NAME[drb.SURF[si]]
        pm[si] = xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{R0}{SUF}_slots{SLOTS}_{nm}.ubj"))
        dm[si] = xgb.Booster(model_file=os.path.join(MOD, f"{tag_of(R0, 3, 20, 1)}_{nm}.ubj"))
        pm[si].set_param({"nthread": 3})
        dm[si].set_param({"nthread": 3})
    parts, info = [], {}
    for sample, f in set_files(set_):
        D = fu2.load([(sample, f)], [R0])
        c = rank.load_file(sample, f) if cand is None else cand(sample, f)
        s_ = np.load(os.path.join(EV, f"sel_{R0}_{sample}_f{f:02d}.npz")) if sel is None else sel(sample, f)
        Uo, Vo, Ro, Zo, Oo, nsk_o = outer_arrays(D, c, s_, choice)
        ext = {}
        for ch in extra:
            tag = f"{ch[0]}{ch[1]}"
            for k_, A_ in zip(("Uo", "Vo", "Ro", "Zo", "Oo", "nsk_o"), outer_arrays(D, c, s_, ch)):
                ext[f"{k_}{tag}"] = A_
        d1, chi1, nc1 = M.estimate(with_code(D, Ro, Zo), Uo, Vo, Ro, Zo, table=T1)
        par = D["ot"] + d1
        nouter = (nc1 // 2).astype(int)
        chi1 = np.nan_to_num(chi1, nan=-1.0)
        if choice == (0, 0) and sel is None:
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
        o = {"Uo": Uo, "Vo": Vo, "Ro": Ro, "Zo": Zo, "Oo": Oo, "nsk_o": nsk_o, "nouter": nouter.astype(np.int8), **ext}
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
    Dall = fu2.load(set_files(set_), [R0])
    assert np.array_equal(Dall["ids"], G["Dids"]), "not aligned"
    return G, Dall, info


def inner_sources(G, names=None):
    """The inner part of each inner fit, on the inner candidates in G: the 9 of inner "top, second or skip" (p<oa><ob>),
    the true own clusters (truth) and the displaced ranker's top and its 3 other top-or-second combinations (d<oa><ob>).
    -> {name: (inner U, V, R, Z, O dict, inner surfaces skipped by choice)}; names: only these."""
    n = len(G["nouter"])
    rows_ = np.arange(n)
    want = (lambda nm: True) if names is None else (lambda nm: nm in names)   # noqa: E731
    srcs = {}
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
            if not want(f"p{oa}{ob}"):
                continue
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
            srcs[f"p{oa}{ob}"] = (src, nsk)
    if want("truth"):
        srcs["truth"] = ({k: G[f"t{k}"] for k in "UVRZO"}, np.zeros(n, np.int8))
    # displaced top and displaced top or second (t_d frozen; per-surface empty rule of the follow-up)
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
            if not want(f"d{oa}{ob}"):
                continue
            src = {k: v.copy() for k, v in db.items()}
            for jj, opt in ((0, oa), (1, ob)):
                if opt == 1:
                    sj = surf_d[:, jj]
                    w = has_d[:, jj] & np.isfinite(dsec["U"][rows_, sj])
                    for k in "UVRZO":
                        src[k][rows_[w], sj[w]] = dsec[k][rows_[w], sj[w]]
            nsk = (top_inner & ~np.isfinite(src["U"][:, INNER])).sum(1).astype(np.int8)
            srcs[f"d{oa}{ob}"] = (src, nsk)
    return srcs


def merged(G, src, tag=""):
    """Outer part of the outer combination `tag` ('' = the one step 1 ran on) + inner part from `src`."""
    U, V, R_, Z, Oa = (G[f"{k}o{tag}"].copy() for k in "UVRZO")
    for k_, A_ in (("U", U), ("V", V), ("R", R_), ("Z", Z)):
        A_[:, INNER] = src[k_][:, INNER]
    Oa[:, INNER] = src["O"][:, INNER]
    return U, V, R_, Z, Oa


def fit_fields(out, nm, d, chi2, nc, nsk, Oa, U):
    out[f"{nm}_d"] = d.astype(np.float32)
    out[f"{nm}_chi2"] = np.where(np.isfinite(chi2), chi2, 0.0).astype(np.float32)
    out[f"{nm}_nc"] = nc.astype(np.int8)
    out[f"{nm}_nsk"] = nsk
    out[f"{nm}_O"] = Oa
    out[f"{nm}_used"] = np.isfinite(U)


def variant(a):
    """One outer combination on one set: step-1 refit, rebuilt inner candidates, prompt and displaced scores, and the 14
    inner fits (the 9 of inner "top, second or skip", the true own clusters, the displaced ranker's top and its 3 other
    top-or-second combinations)."""
    from fu2c import with_code
    tb = pickle.load(open(TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    choice = "T" if a.outer == "T" else (int(a.outer[0]), int(a.outer[1]))
    G, Dall, info = gather(a.set, choice, tb)
    out = {"nsk_o": G["nsk_o"], "nouter": G["nouter"], "ids": Dall["ids"][:, :3].astype(np.int32)}
    for nm, (src, nsk) in inner_sources(G).items():
        U, V, R_, Z, Oa = merged(G, src)
        d, chi2, nc = M.estimate(with_code(Dall, R_, Z), U, V, R_, Z, table=T)
        fit_fields(out, nm, d, chi2, nc, nsk, Oa, U)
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
    print("variant", a.set, a.outer, "tracks", len(Dall["ot"]), json.dumps(info), flush=True)


# ==================================================================================================== the outer skip in the final fit only
# Second addendum of the plan (2026-11-25 09:55 CST): step 1, the inner candidates and step 2 as today (outer top); only
# the final fit may leave out an outer surface of the outer pair. Outer final-fit combinations: "top or skip" (00, 02,
# 20, 22) and, as a diagnostic, "top or second" (00, 01, 10, 11).
FS_OUT = ["00", "02", "20", "22", "01", "10", "11"]
FS_IN = [f"p{x}{y}" for x in range(3) for y in range(3)]
STATE = {"0": "kept", "1": "kept", "2": "skipped"}          # what a combination does to a surface's presence


def nwords(k):
    """72-bit words of one coefficient set at k surfaces: 10 k fit and k (2 k + 1) chi2 numbers of 18 bits."""
    return int(np.ceil((10 * k + k * (2 * k + 1)) * 18 / 72))


class LoggedTable:
    """The fixed table, recording which sets (bin, pattern) a fit addresses and which tracks sit on a model-computed
    set; the fit's ids carry the track index in column 6."""

    def __init__(self, T, n):
        self.T, self.n = T, n
        self.reset()

    def reset(self):
        self.keys, self.model = set(), np.zeros(self.n, bool)

    def __call__(self, ids, pat, S, K, Pinv):
        res = self.T(ids, pat, S, K, Pinv)
        for code in np.unique(ids[:, 5]):
            kc = np.flatnonzero(ids[:, 5] == code)
            self.T._code = int(code)
            eb, pb, _ = self.T.keys(ids[kc])
            for e, p_ in set(zip(eb.tolist(), pb.tolist())):
                key = (int(e), int(p_), int(pat))
                self.keys.add(key)
                if len(self.T.sum[key]) > 3:
                    self.model[ids[kc[(eb == e) & (pb == p_)], 6].astype(np.int64)] = True
        return res


def finalskip(a):
    """Today's step 1 and inner candidates (outer top), and the final fit for each outer final-fit combination of FS_OUT
    x the 9 inner combinations: 63 final fits. Also which coefficient sets each fit addresses."""
    from fu2c import with_code
    tb = pickle.load(open(TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    G, Dall, info = gather(a.set, (0, 0), tb, extra=[(int(o[0]), int(o[1])) for o in FS_OUT])
    srcs = inner_sources(G, FS_IN)
    n = len(Dall["ot"])
    LT = LoggedTable(T, n)
    V0 = np.load(os.path.join(EV, f"{P}_{a.set}_o00.npz"))
    out = {"ids": Dall["ids"][:, :3].astype(np.int32)}
    tabs = {}
    for o in FS_OUT:
        out[f"o{o}_nsk_o"] = G[f"nsk_o{o}"]
        for fi in FS_IN:
            src, nsk = srcs[fi]
            U, V, R_, Z, Oa = merged(G, src, o)
            LT.reset()
            ns0 = T.n_synth
            E = with_code(Dall, R_, Z)
            E["ids"] = np.column_stack([E["ids"], np.arange(n)])
            d, chi2, nc = M.estimate(E, U, V, R_, Z, table=LT)
            del E
            fit_fields(out, f"o{o}_{fi}", d, chi2, nc, nsk, Oa, U)
            out[f"o{o}_{fi}_model"] = LT.model.copy()
            tabs[f"{o} {fi}"] = {"sets addressed": len(LT.keys),
                                 "model-computed sets addressed": sum(1 for k in LT.keys if len(T.sum[k]) > 3),
                                 "model-computed sets made in this fit": T.n_synth - ns0,
                                 "share of tracks on model-computed sets": float(LT.model.mean()),
                                 "share of tracks fitted (some surface)": float((nc > 0).mean()),
                                 "keys": sorted(LT.keys), "model keys": sorted(k for k in LT.keys if len(T.sum[k]) > 3)}
            if o == "00":
                dd = np.abs(V0[f"{fi}_d"][:, :2] - out[f"o00_{fi}_d"][:, :2]) * 1e4
                info[f"outer 00, inner {fi}: share of tracks with |d0| or |z0| differing by > 0.01 um from the stored combination"] = float((dd.max(1) > 0.01).mean())
            del U, V, R_, Z, Oa, d, chi2, nc
        print(time.strftime("%H:%M:%S"), "final-fit outer", o, "done", flush=True)
    out["info"] = np.array(json.dumps(info))
    np.savez_compressed(os.path.join(EV, f"{P}_{a.set}_finalskip.npz"), **out)
    json.dump({"tracks": n, "fits": tabs, "model-computed sets made in the job": T.n_synth}, open(os.path.join(EV, f"{P}_finalskip_tables_{a.set}.json"), "w"))
    print("finalskip", a.set, "tracks", n, json.dumps(info), flush=True)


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
    return pick_keys(V, ROWS[row], COLS[col], price)


def pick_keys(V, outs, fis, price):
    """Lowest chi2 + price x (outer + inner surfaces left empty) over the pairing's outer x inner combinations; ties to
    the earlier one. -> kept outer index, kept inner index, and the kept fit's d, chi2, nc, O, used."""
    keys = [(o, fi) for o in outs for fi in fis]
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
    oi = np.array([outs.index(o) for o, _ in keys])[k]
    ii = np.array([fis.index(fi) for _, fi in keys])[k]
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


# ==================================================================================================== final fit only: picks, report
FTS = "outer top or skip in the final fit only"
FTSN = "outer top or skip, never both, in the final fit only"
FTOS = "outer top or second in the final fit only (diagnostic)"
RTS, RTOS = "outer top or skip with step 1 rerun", "outer top or second with step 1 rerun"
TS_FI = ["p00", "p02", "p20", "p22"]
FS_TODAY = f"today: outer top × inner {TSS}"
FS_OPTS = {f"{FTS} × inner {TSS}": ("fs", ["00", "02", "20", "22"], FS_IN),
           f"{FTS} × inner {TS}": ("fs", ["00", "02", "20", "22"], TS_FI),
           f"{FTSN} × inner {TSS}": ("fs", ["00", "02", "20"], FS_IN),
           f"{FTOS} × inner {TSS}": ("fs", ["00", "01", "10", "11"], FS_IN),
           f"{RTS} × inner {TSS}": ("v", ROWS[TS], COLS[TSS]),
           f"{RTS} × inner {TS}": ("v", ROWS[TS], COLS[TS]),
           f"{RTOS} × inner {TSS}": ("v", ROWS["top or second"], COLS[TSS])}
FS_DECL = list(FS_OPTS)[:3]
FS_REF = {FS_DECL[0]: f"{RTS} × inner {TSS}", FS_DECL[1]: f"{RTS} × inner {TS}", FS_DECL[2]: f"{RTS} × inner {TSS}",
          f"{FTOS} × inner {TSS}": f"{RTOS} × inner {TSS}"}
FS_V = ["00", "01", "10", "11", "02", "20", "22"]              # step-1-rerun combination files needed


def load_fs(set_):
    Z = np.load(os.path.join(EV, f"{P}_{set_}_finalskip.npz"))
    V = {o: {"nsk_o": Z[f"o{o}_nsk_o"]} for o in FS_OUT}
    for o in FS_OUT:
        for fi in FS_IN:
            for k in FK + ("nsk", "model"):
                V[o][f"{fi}_{k}"] = Z[f"o{o}_{fi}_{k}"]
    return V, Z["ids"], json.loads(str(Z["info"]))


def swap_widths(r_new, r_ref, m, g):
    y = r_ref.copy()
    y[g] = r_new[g]
    c0, w0 = widths(r_ref[m])
    c1, w1 = widths(y[m])
    return float(c1[0] - c0[0]), float(w1[0] - w0[0])


def mechanism(Ds, today, kepts, est, V):
    """Truth for evaluation only. Per option: outer skips kept, by class, and whether the skipped cluster was own; the
    fixes / breaks against today; for the outer top-or-second forms, the own share of the kept outer second and the
    inner own shares on those tracks."""
    tru = Ds["truth"]
    matched = tru[:, 0] > 0
    M = class_masks(tru)
    M["displaced (all)"] = classes(tru)[DI]
    M["all matched tracks"] = matched
    k0 = kepts[today][0]
    t_used, t_O = k0["used"][:, OUTER], k0["O"][:, OUTER]
    order = np.argsort(~t_used, axis=1, kind="stable")[:, :2]
    pair_has = np.take_along_axis(t_used, order, 1)
    pair_own = np.take_along_axis(t_O, order, 1)
    hown_in = Ds["has_own"][:, INNER] & matched[:, None]
    rows_ = np.arange(len(tru))
    out = {}
    est0 = est[today]
    for nm, (kept, oi, ii, src, outs) in kepts.items():
        if nm == today:
            continue
        r = {}
        ko = np.array(outs)[oi]
        nsko = np.zeros(len(tru), np.int8)
        for j, o in enumerate(outs):
            nsko[oi == j] = src[o]["nsk_o"][oi == j]
        skipped = t_used & ~kept["used"][:, OUTER]
        sk_tr = skipped.any(1)
        r["outer skip kept"] = {}
        for cn, m in M.items():
            if not m.sum():
                continue
            base_n = (pair_has & m[:, None]).sum()
            r["outer skip kept"][cn] = {
                "tracks": int(m.sum()), "share with an outer skip kept": float(sk_tr[m].mean()),
                "skipped outer clusters": int(skipped[m].sum()),
                "own share of the skipped clusters": float(t_O[m][skipped[m]].mean()) if skipped[m].sum() else float("nan"),
                "own share of the top outer clusters on the pair (all tracks of the class)": float(pair_own[m][pair_has[m]].mean()) if base_n else float("nan"),
                "kept outer combination not the top": float((oi[m] > 0).mean()),
                "share with an outer skip counted by choice": float((nsko[m] > 0).mean())}
        own_sk = (skipped & t_O).any(1)
        notown_sk = (skipped & ~t_O).any(1) & ~own_sk
        nosk = ~sk_tr
        diff = np.any(est[nm] != est0, axis=1)
        fb = {}
        for cn, col, m in (("prompt z0", 1, M["prompt"]), ("b/c-daughter d0", 0, M["b/c daughters"]), ("displaced d0", 0, M["displaced (all)"]),
                           (f"{DCLS} d0", 0, M[DCLS])):
            tcol = fitc.TR_COL[col]
            r1 = (est[nm][:, col] - tru[:, tcol]) * 1e4
            r0 = (est0[:, col] - tru[:, tcol]) * 1e4
            md = m & diff
            fix = md & (np.abs(r1) < np.abs(r0))
            brk = md & (np.abs(r1) > np.abs(r0))
            g = {"tracks": int(m.sum()), "differ": int(md.sum()), "fixes": int(fix.sum()), "breaks": int(brk.sum())}
            g["core: option minus today"], g["w95: option minus today"] = swap_widths(r1, r0, m, md)
            g["core: from the fixes"], g["w95: from the fixes"] = swap_widths(r1, r0, m, fix)
            g["core: from the breaks"], g["w95: from the breaks"] = swap_widths(r1, r0, m, brk)
            for gn, gm in (("own outer cluster skipped", own_sk), ("only not-own outer clusters skipped", notown_sk), ("no outer skip (inner change only)", nosk)):
                gg = md & gm
                g[f"{gn}: tracks"] = int(gg.sum())
                g[f"{gn}: fixes"] = int((gg & fix).sum())
                g[f"{gn}: breaks"] = int((gg & brk).sum())
                g[f"{gn}: core"], g[f"{gn}: w95"] = swap_widths(r1, r0, m, gg)
            fb[cn] = g
        r["fixes and breaks against today"] = fb
        if "01" in outs:                                        # the outer top-or-second forms: the drag check
            sec = np.zeros((len(tru), 2), bool)                  # pair side j carries the second in the kept combination
            for j in range(2):
                sec[:, j] = np.array([o[j] == "1" for o in outs])[oi] & pair_has[:, j]
            surf = np.array(OUTER)[order]
            kO = kept["O"]
            has_sec = sec.any(1) & np.any(kept["d"] != k0["d"], axis=1)
            dr = {}
            for cn in ("prompt", "b/c daughters", "displaced (all)", "all matched tracks"):
                m = M[cn] & has_sec
                if not m.sum():
                    continue
                own2 = np.concatenate([kO[rows_[m & sec[:, j]], surf[m & sec[:, j], j]] for j in range(2)])
                own1 = np.concatenate([k0["O"][rows_[m & sec[:, j]], surf[m & sec[:, j], j]] for j in range(2)])
                h = hown_in[m]
                q = {"tracks with an outer second kept": int(m.sum()), "share of the class": float(m.sum() / max(M[cn].sum(), 1)),
                     "own share of the kept outer second": float(own2.mean()), "own share of today's top on those surfaces": float(own1.mean()),
                     "inner own kept, this form (on surfaces with an own cluster)": float(kept["O"][:, INNER][m][h].mean()) if h.sum() else float("nan"),
                     "inner own kept, today": float(k0["O"][:, INNER][m][h].mean()) if h.sum() else float("nan")}
                if src is V:                                      # the inner top candidates after the moved step 1
                    ptop = np.zeros((len(tru), len(INNER)), bool)
                    for o in outs:
                        w = ko == o
                        ptop[w] = V[o]["p00_O"][:, INNER][w]
                    q["inner top candidate own, after this form's step 1"] = float(ptop[m][h].mean()) if h.sum() else float("nan")
                    q["inner top candidate own, today's step 1"] = float(V["00"]["p00_O"][:, INNER][m][h].mean()) if h.sum() else float("nan")
                if cn == "prompt":
                    r1 = (est[nm][:, 1] - tru[:, fitc.TR_COL[1]]) * 1e4
                    r0 = (est0[:, 1] - tru[:, fitc.TR_COL[1]]) * 1e4
                    q["prompt z0: core change from these tracks"], q["prompt z0: w95 change from these tracks"] = swap_widths(r1, r0, M["prompt"], m)
                dr[cn] = q
            r["outer second kept"] = dr
        if "model" in kept:
            r["share of tracks whose kept fit uses a model-computed coefficient set"] = float(kept["model"][matched].mean())
        out[nm] = r
    out["today: share of tracks whose kept fit uses a model-computed coefficient set"] = float(k0["model"][matched].mean())
    return out


def fscells(a):
    set_ = a.set
    D = fitc.load_role(set_files(set_), [])
    ids = D["ids"][:, :3].astype(np.int32)
    F, fids, info = load_fs(set_)
    assert np.array_equal(fids, ids), "final-fit file not aligned"
    V = {o: dict(np.load(os.path.join(EV, f"{P}_{set_}_o{o}.npz"))) for o in FS_V}
    for o in FS_V:
        assert np.array_equal(V[o]["ids"], ids), f"combination {o} not aligned"
    srcs = {"fs": F, "v": V}
    n1 = int((D["sample"] == 0).sum())
    est, kepts = {"seedlessRefit": D["refit"][:, :5]}, {}

    def pk(src, outs, fis, price):
        if src is F:
            oi, ii, kept = pick_keys(F, outs, fis, price)
            kept["model"] = np.zeros(len(oi), bool)
            for x, o in enumerate(outs):
                for y, fi in enumerate(fis):
                    w = (oi == x) & (ii == y)
                    kept["model"][w] = F[o][f"{fi}_model"][w]
            return oi, ii, kept
        return pick_keys(src, outs, fis, price)
    oi0, ii0, k0 = pk(F, ["00"], FS_IN, PHI)
    est[FS_TODAY] = D["ot"] + k0["d"].astype(np.float64)
    kepts[FS_TODAY] = (k0, oi0, ii0, F, ["00"])
    kv = pick_keys(V, ["00"], COLS[TSS], PHI)[2]
    info["today: largest |d| difference, final-fit file against the combination file (cm)"] = float(np.abs(kv["d"] - k0["d"]).max())
    for nm, (sk, outs, fis) in FS_OPTS.items():
        oi, ii, kept = pk(srcs[sk], outs, fis, PHI)
        est[nm] = D["ot"] + kept["d"].astype(np.float64)
        kepts[nm] = (kept, oi, ii, srcs[sk], outs)
    sec_file = os.path.join(EV, f"{P}_finalskip_secondary_picks.json")
    if set_ == "val":
        for nm in FS_DECL:
            _, outs, fis = FS_OPTS[nm]
            for pr_ in PRICES:
                if pr_ != PHI:
                    est[f"{nm} | price {pr_:g}"] = D["ot"] + pick_keys(F, outs, fis, pr_)[2]["d"].astype(np.float64)
    else:
        sp = json.load(open(sec_file))
        for nm in FS_DECL:
            _, outs, fis = FS_OPTS[nm]
            pr_ = sp[nm]["price"]
            if pr_ != PHI:
                est[f"{nm} | price {pr_:g} (secondary)"] = D["ot"] + pick_keys(F, outs, fis, pr_)[2]["d"].astype(np.float64)
    pairs = list(FS_REF.items()) + [(FS_DECL[2], FS_DECL[0]), (FS_DECL[1], FS_DECL[0])]
    res = {}
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Ds = {k: v[sl] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(D["ot"])}
        es = {n: e[sl] for n, e in est.items()}
        ks = {n: ({k: v[sl] for k, v in kk.items()}, oi[sl], ii[sl], src, outs) for n, (kk, oi, ii, src, outs) in kepts.items()}
        Fs = {o: {k: v[sl] for k, v in F[o].items()} for o in F}
        Vs = {o: {k: v[sl] for k, v in V[o].items() if isinstance(v, np.ndarray) and v.ndim and len(v) == len(D["ot"])} for o in V}
        ks = {n: (kk, oi, ii, Fs if src is F else Vs, outs) for n, (kk, oi, ii, src, outs) in ks.items()}
        res[lab] = {"widths": evaluate2(Ds, es, FS_TODAY, a.nboot, pairs),
                    "extras": {n: cell_extras(Ds, kk, oi, ii) for n, (kk, oi, ii, _, _) in ks.items()},
                    "mechanism": mechanism(Ds, FS_TODAY, ks, es, Vs)}
        del Fs, Vs, ks
    if set_ == "val":
        W = res["combined"]["widths"]
        picks = {}
        for base in FS_DECL:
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
    out = {"set": set_, "results": res, "options": {k: list(v[1:]) for k, v in FS_OPTS.items()}, "info": info,
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"{P}_finalskip_cells_{set_}.json"), "w"), indent=1)
    W = res["combined"]["widths"]
    print(f"##### {set_} combined (core; prompt z0 95 % in brackets; vs today)", json.dumps(info))
    for n in est:
        w = W[n]
        v = w["prompt z0"].get("vs today")
        s = (f" | vs today: bc {w['b/c d0']['vs today']['core']:+.2f}±{w['b/c d0']['vs today']['core_err']:.2f} z0 {v['core']:+.2f}±{v['core_err']:.2f} "
             f"w95 {v['w95']:+.0f}±{v['w95_err']:.0f} displ {w['displaced d0']['vs today']['core']:+.0f}±{w['displaced d0']['vs today']['core_err']:.0f} "
             f"pd0 {w['prompt d0']['vs today']['core']:+.2f}±{w['prompt d0']['vs today']['core_err']:.2f}") if v else ""
        print(f"  {n:90s} bc {w['b/c d0']['core']:5.1f} z0 {w['prompt z0']['core']:6.1f} ({w['prompt z0']['w95']:5.0f}) displ {w['displaced d0']['core']:5.0f} "
              f"pd0 {w['prompt d0']['core']:5.1f}{s}")


# cost basis [E] (final tables; per pipeline; largest pattern k = 8): an inner "top, second or skip" block on an outer
# pattern with s outer surfaces left out: k = 8 - s, fits 40 k, chi2 4 n_o^2 + 12 n_o + 72 with n_o = 2 (k - 2);
# a lone combination per pattern (inner "top or skip"): 10 k + (2 k)^2 + 2 k.
FS_COST = {FS_DECL[0]: ([0, 1, 1, 2], TSS, 36, 6), FS_DECL[1]: ([0, 1, 1, 2], TS, 16, 4), FS_DECL[2]: ([0, 1, 1], TSS, 27, 5)}


def fs_dsp(outer_skips, inner):
    tot = 0
    for so in outer_skips:
        if inner == TSS:
            k = 8 - so
            no = 2 * (k - 2)
            tot += 40 * k + 4 * no * no + 12 * no + 72
        else:
            for si in (0, 1, 1, 2):
                k = 8 - so - si
                tot += 10 * k + 4 * k * k + 2 * k
    return tot


def fit_class(o, fi):
    return (STATE[o[0]], STATE[o[1]]), (STATE[fi[1]], STATE[fi[2]])


def table_classes(outs, fis):
    """Sets addressed (validation and test together) per surface-pattern class of the option's fits."""
    cls = {}
    for set_ in ("val", "test"):
        tj = json.load(open(os.path.join(EV, f"{P}_finalskip_tables_{set_}.json")))["fits"]
        for o in outs:
            for fi in fis:
                c = fit_class(o, fi)
                e = cls.setdefault(c, {"keys": set(), "model": set()})
                e["keys"].update(tuple(k) for k in tj[f"{o} {fi}"]["keys"])
                e["model"].update(tuple(k) for k in tj[f"{o} {fi}"]["model keys"])
    rows = []
    union, umodel = set(), set()
    for c, e in cls.items():
        ks = e["keys"]
        kk = [bin(k[2]).count("1") for k in ks]
        bits = sum((10 * k + k * (2 * k + 1)) * 18 for k in kk)
        kmax = max(kk) if kk else 0
        rows.append({"class": c, "sets": len(ks), "model-computed": len(e["model"] & ks), "Mbit": bits / 1e6,
                     "largest k": kmax, "UltraRAM": nwords(kmax) * int(np.ceil(len(ks) / 4096))})
        union |= ks
        umodel |= e["model"] & ks
    ubits = sum((10 * bin(k[2]).count("1") + bin(k[2]).count("1") * (2 * bin(k[2]).count("1") + 1)) * 18 for k in union)
    return rows, {"sets": len(union), "model-computed": len(umodel), "Mbit": ubits / 1e6}


def fsreport(a):
    T = json.load(open(os.path.join(EV, f"{P}_finalskip_cells_test.json")))
    sp = json.load(open(os.path.join(EV, f"{P}_finalskip_secondary_picks.json")))
    L = []
    pd_ = lambda w, m, k="core", f=1, ref="vs today": (f"{w[m][ref][k]:+.{f}f} ± {w[m][ref][k + '_err']:.{f}f}" if ref in w[m] and np.isfinite(w[m][ref][k]) else "—")  # noqa: E731
    cols = (("prompt z0", "core", 1, "prompt z0 core"), ("prompt z0", "w95", 0, "prompt z0 95 %"), ("b/c d0", "core", 1, "b/c d0"),
            ("prompt d0", "core", 1, "prompt d0"), ("displaced d0", "core", 0, "displaced d0"), ("displaced not b/c d0", "core", 0, "displaced, not b/c, d0"))
    names = [FS_TODAY] + list(FS_OPTS) + ["seedlessRefit"]
    for lab in ("combined", "TTbar", "H->tautau"):
        W = T["results"][lab]["widths"]
        L += [f"\n**{lab.replace('H->tautau', 'H→ττ')} test: value, and change against today ± paired error, µm**\n",
              "| pairing | " + " | ".join(c[3] for c in cols) + " |", "|---|" + "---|" * len(cols)]
        for n in names + [x for x in W if "(secondary)" in x]:
            w = W[n]
            L.append(f"| {n} | " + " | ".join(f"{w[m][k]:.{f}f}" + ("" if n in (FS_TODAY, "seedlessRefit") else f" ({pd_(w, m, k, f)})") for m, k, f, _ in cols) + " |")
    W = T["results"]["combined"]["widths"]
    L += ["\n**Against the step-1-rerun form with the same inner option, combined test** (option minus that form ± paired error, µm; share kept = (today − option) / (today − step-1-rerun form), where that form's gain is beyond 2 paired errors)\n",
          "| pairing | compared with | " + " | ".join(c[3] for c in cols) + " |", "|---|---|" + "---|" * len(cols)]
    for n, ref in FS_REF.items():
        cells_ = []
        for m, k, f, _ in cols:
            g_o = -W[n][m]["vs today"][k]
            g_r, e_r = -W[ref][m]["vs today"][k], W[ref][m]["vs today"][k + "_err"]
            sh = f"; kept {100 * g_o / g_r:.0f} %" if abs(g_r) > 2 * e_r else ""
            cells_.append(f"{pd_(W[n], m, k, f, 'vs ' + ref)}{sh}")
        L.append(f"| {n} | {ref} | " + " | ".join(cells_) + " |")
    for n, ref in ((FS_DECL[2], FS_DECL[0]), (FS_DECL[1], FS_DECL[0])):
        L.append(f"| {n} | {ref} | " + " | ".join(pd_(W[n], m, k, f, 'vs ' + ref) for m, k, f, _ in cols) + " |")
    keys = (("b/c d0", "core"), ("prompt z0", "core"), ("prompt z0", "w95"), ("displaced d0", "core"), ("prompt d0", "core"))
    L += ["\n**The declared rule** (combined test; better than today beyond 2 paired errors on one column, worse beyond 2 on none)\n",
          "| pairing | better beyond 2 errors | worse beyond 2 errors | changes the recommendation |", "|---|---|---|---|"]
    for n in FS_DECL + [f"{FTOS} × inner {TSS}"] + [FS_REF[FS_DECL[0]], FS_REF[FS_DECL[1]]]:
        w = W[n]
        better = [f"{m} {'95 %' if k == 'w95' else 'core'}" for m, k in keys if w[m]["vs today"][k] < -2 * w[m]["vs today"][k + "_err"]]
        worse = [f"{m} {'95 %' if k == 'w95' else 'core'}" for m, k in keys if w[m]["vs today"][k] > 2 * w[m]["vs today"][k + "_err"]]
        tag = "(diagnostic)" if n not in FS_DECL else ("**yes**" if better and not worse else "no")
        L.append(f"| {n} | {', '.join(better) or '—'} | {', '.join(worse) or '—'} | {tag} |")
    L += ["\n**Secondary (declared): one price per option tuned on validation** (test: change against the same option at 100: b/c d0 / prompt z0 / 95 % / displaced d0)\n",
          "| pairing | picked price (admissible) | test change |", "|---|---|---|"]
    for base, v in sp.items():
        nm = f"{base} | price {v['price']:g} (secondary)"
        if nm in W:
            w, w0 = W[nm], W[base]
            ch = (f"{w['b/c d0']['core'] - w0['b/c d0']['core']:+.1f} / {w['prompt z0']['core'] - w0['prompt z0']['core']:+.1f} / "
                  f"{w['prompt z0']['w95'] - w0['prompt z0']['w95']:+.0f} / {w['displaced d0']['core'] - w0['displaced d0']['core']:+.0f}")
        else:
            ch = "(the primary)"
        L.append(f"| {base} | {v['price']:g} ({', '.join(f'{x:g}' for x in v['admissible'])}) | {ch} |")
    # mechanism
    Mc = T["results"]["combined"]["mechanism"]
    L += ["\n**How often an outer skip is kept, and whether the skipped cluster was own** (combined test; truth for evaluation only)\n",
          "| pairing | class | tracks | share with an outer skip kept | skipped outer clusters | own share of the skipped | own share of the top outer clusters on the pair (whole class) |",
          "|---|---|---|---|---|---|---|"]
    for n in FS_DECL + [FS_REF[FS_DECL[0]]]:
        for cn, q in Mc[n]["outer skip kept"].items():
            L.append(f"| {n} | {cn} | {q['tracks']} | {100 * q['share with an outer skip kept']:.1f} % | {q['skipped outer clusters']} | "
                     f"{100 * q['own share of the skipped clusters']:.1f} % | {100 * q['own share of the top outer clusters on the pair (all tracks of the class)']:.1f} % |")
    L += ["\n**Fixes and breaks against today** (tracks whose estimate differs; a fix is closer to the truth; contributions = the change in today's width when only those tracks take the option's estimate, µm)\n",
          "| pairing | column | differ | fixes / breaks | core: all / fixes / breaks | 95 %: all / fixes / breaks | own outer skipped: tracks, fixes / breaks, core, 95 % | only not-own outer skipped: the same | no outer skip: the same |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n in FS_DECL + [FS_REF[FS_DECL[0]]]:
        for cn, g in Mc[n]["fixes and breaks against today"].items():
            grp = " | ".join(f"{g[f'{x}: tracks']}, {g[f'{x}: fixes']} / {g[f'{x}: breaks']}, {g[f'{x}: core']:+.2f}, {g[f'{x}: w95']:+.0f}"
                             for x in ("own outer cluster skipped", "only not-own outer clusters skipped", "no outer skip (inner change only)"))
            L.append(f"| {n} | {cn} | {g['differ']} of {g['tracks']} | {g['fixes']} / {g['breaks']} | {g['core: option minus today']:+.2f} / {g['core: from the fixes']:+.2f} / "
                     f"{g['core: from the breaks']:+.2f} | {g['w95: option minus today']:+.0f} / {g['w95: from the fixes']:+.0f} / {g['w95: from the breaks']:+.0f} | {grp} |")
    L += ["\n**The drag check: tracks on which an outer second is kept** (combined test)\n",
          "| form | class | tracks (share of class) | own share: kept outer second / today's top there | inner own kept: this form / today | inner top candidate own: after this form's step 1 / today's | prompt z0 core, 95 % from these tracks |",
          "|---|---|---|---|---|---|---|"]
    for n in (f"{RTOS} × inner {TSS}", f"{FTOS} × inner {TSS}"):
        for cn, q in Mc[n].get("outer second kept", {}).items():
            ta, tb_ = "inner top candidate own, after this form's step 1", "inner top candidate own, today's step 1"
            it = f"{100 * q[ta]:.1f} / {100 * q[tb_]:.1f} %" if tb_ in q else "today's candidates"
            pz = ""
            if "prompt z0: core change from these tracks" in q:
                pz = f"{q['prompt z0: core change from these tracks']:+.2f}, {q['prompt z0: w95 change from these tracks']:+.0f}"
            o2, o1 = q["own share of the kept outer second"], q["own share of today's top on those surfaces"]
            i2, i1 = q["inner own kept, this form (on surfaces with an own cluster)"], q["inner own kept, today"]
            L.append(f"| {n} | {cn} | {q['tracks with an outer second kept']} ({100 * q['share of the class']:.1f} %) | {100 * o2:.1f} / {100 * o1:.1f} % | "
                     f"{100 * i2:.1f} / {100 * i1:.1f} % | {it} | {pz} |")
    # coefficient tables
    L += ["\n**Coefficient sets** (validation and test together; a set is per |η| 0.1, pT bin, ladder bits and surface pattern; model-computed = fewer than 20 training tracks, computed from the model at the bin centre)\n",
          "| pairing | tracks whose kept fit uses a model-computed set (test) | pattern classes | sets addressed, per-class memories summed (model-computed) | as one memory: sets (model-computed), Mbit | UltraRAM per pair of pipelines, one memory per class [E] |",
          "|---|---|---|---|---|---|"]
    tabrows = {}
    for n, (outs, fis) in ((FS_TODAY, (["00"], FS_IN)), *[(x, tuple(FS_OPTS[x][1:])) for x in FS_DECL]):
        rows, u = table_classes(outs, fis)
        tabrows[n] = (rows, u)
        sh = Mc["today: share of tracks whose kept fit uses a model-computed coefficient set"] if n == FS_TODAY else Mc[n]["share of tracks whose kept fit uses a model-computed coefficient set"]
        L.append(f"| {n} | {100 * sh:.1f} % | {len(rows)} | {sum(r['sets'] for r in rows):,} ({sum(r['model-computed'] for r in rows):,}) | "
                 f"{u['sets']:,} ({u['model-computed']:,}), {u['Mbit']:.1f} | {sum(r['UltraRAM'] for r in rows)} |")
    # costs
    d0 = fs_dsp([0], TSS)
    L += [f"\n**Cost [E]** (final tables' basis; per pipeline the final fits and χ² of today's pairing are {d0:,} on this formula, 1,110 as carried; step 1 and the projection unchanged; no extra forests, fetch or store copies)\n",
          "| pairing | final fits per track | surface patterns | final fits and χ², per pipeline | DSPs per unit (with step 1 and projection) | added DSPs per unit | fit-logic LUTs per unit | final-choice levels | final fit and choice, clocks at 360 MHz |",
          "|---|---|---|---|---|---|---|---|---|"]
    L.append(f"| {FS_TODAY} | 9 | 4 | {d0:,} | {2 * (d0 + 60):,} | — | 10k | 4 | 33-41 |")
    for n, (osk, inn, nf, lev) in FS_COST.items():
        x = fs_dsp(osk, inn)
        clk = {6: "35-43", 5: "34-42", 4: "32-40 (no second-best selection)"}[lev]
        L.append(f"| {n} | {nf} | {len(osk) * 4} | {x:,} | {2 * (x + 60):,} | {2 * (x - d0):+,} | {10 * nf / 9:.0f}k | {lev} | {clk} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(EV, f"{P}_finalskip_report.md"), "w").write(txt)
    print(txt)
    print(json.dumps({n: [{"class": str(r["class"]), **{k: v for k, v in r.items() if k != "class"}} for r in rows] for n, (rows, _) in tabrows.items()}, indent=0)[:6000])


# ==================================================================================================== which clusters get dropped
# Third addendum of the plan (2026-11-25 10:15 CST); truth for evaluation only, no choice is made from it.
SNAME = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]           # surface index order of the arrays
WHAT = ["own cluster", "another particle's, own in the slots", "another particle's, own on the surface but not in the slots",
        "no own cluster on the surface"]
WSHORT = ["own", "other, own in slots", "other, own not in slots", "no own"]
ETAB = [(0.0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4), (2.4, 9.0)]
PTB = [("below 3 GeV", 0.0, 3.0), ("3-10 GeV", 3.0, 10.0), ("above 10 GeV", 10.0, 1e9)]
DROP_SEL = {FS_TODAY: ("fs", ["00"], FS_IN),
            f"{RTS} × inner {TSS}": ("v", ROWS[TS], COLS[TSS]),
            f"{RTS} × inner {TS}": ("v", ROWS[TS], COLS[TS]),
            FS_DECL[0]: ("fs", ["00", "02", "20", "22"], FS_IN),
            FS_DECL[1]: ("fs", ["00", "02", "20", "22"], TS_FI),
            FS_DECL[2]: ("fs", ["00", "02", "20"], FS_IN)}
TOPALL = "outer top × inner top (top on every surface)"
TOS_IN = "outer top × inner top or second"
DROP_RANK = [(FS_DECL[1], TOPALL), (FS_DECL[0], FS_TODAY), (FS_TODAY, TOS_IN)]


def dropfits(a):
    """The top choice on every surface (outer top x inner top) and the true own clusters on every surface, each also
    refitted without each one surface: 18 fits."""
    from fu2c import with_code
    tb = pickle.load(open(TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    G, Dall, info = gather(a.set, (0, 0), tb)
    src, _ = inner_sources(G, ["p00"])["p00"]
    top = merged(G, src)
    tru = tuple(Dall[f"truth|{k}"].astype(np.float64) for k in "UVRZ")
    out = {"ids": Dall["ids"][:, :3].astype(np.int32), "top_used": np.isfinite(top[0]), "top_O": top[4], "true_used": np.isfinite(tru[0])}
    for nm, arrs in (("top", top[:4]), ("true", tru)):
        for s in [None] + list(range(8)):
            U, V, R_, Z = (A_.copy() for A_ in arrs)
            if s is not None:
                for A_ in (U, V, R_, Z):
                    A_[:, s] = np.nan
            d, chi2, nc = M.estimate(with_code(Dall, R_, Z), U, V, R_, Z, table=T)
            key = nm if s is None else f"{nm}_no{SNAME[s]}"
            out[f"{key}_d"], out[f"{key}_nc"] = d.astype(np.float32), nc.astype(np.int8)
    V0 = np.load(os.path.join(EV, f"{P}_{a.set}_o00.npz"))
    info["top: largest |d0|, |z0| difference from the stored outer 00 x inner p00 fit (um)"] = float(np.abs(V0["p00_d"][:, :2] - out["top_d"][:, :2]).max() * 1e4)
    out["info"] = np.array(json.dumps(info))
    np.savez_compressed(os.path.join(EV, f"{P}_{a.set}_dropfits.npz"), **out)
    print("dropfits", a.set, json.dumps(info), flush=True)


def kept_of(srcs, sel):
    sk, outs, fis = sel
    src = srcs[sk]
    oi, ii, kept = pick_keys(src, outs, fis, PHI)
    return kept, np.array(outs)[oi], src


def split_masks(D):
    tru = D["truth"]
    m = tru[:, 0] > 0
    S = {"class": {}, "|η|": {}, "pT": {}}
    cm = class_masks(tru)
    S["class"]["all matched tracks"] = m
    S["class"]["prompt"] = cm["prompt"]
    S["class"]["b/c daughters"] = cm["b/c daughters"]
    for nm, _, _ in RBINS:
        S["class"][f"displaced, not b/c, {nm}"] = cm[f"{DCLS}, {nm}"]
    ae = np.abs(D["ids"][:, 4])
    for lo, hi in ETAB:
        S["|η|"][f"{lo:.1f}-{hi:.1f}" if hi < 9 else f"above {lo:.1f}"] = m & (ae >= lo) & (ae < hi)
    for nm, lo, hi in PTB:
        S["pT"][nm] = m & (D["ids"][:, 3] >= lo) & (D["ids"][:, 3] < hi)
    return S


def dropped(a):
    set_ = a.set
    D = fitc.load_role(set_files(set_), [])
    ids = D["ids"][:, :3].astype(np.int32)
    F, fids, _ = load_fs(set_)
    V = {o: dict(np.load(os.path.join(EV, f"{P}_{set_}_o{o}.npz"))) for o in ["00", "02", "20", "22", "T"]}
    X = dict(np.load(os.path.join(EV, f"{P}_{set_}_dropfits.npz")))
    for arr in [fids, X["ids"]] + [V[o]["ids"] for o in V]:
        assert np.array_equal(arr, ids), "not aligned"
    srcs = {"fs": F, "v": V}
    tru = D["truth"]
    n = len(tru)
    matched = tru[:, 0] > 0
    has_own = D["has_own"] & matched[:, None]
    own_out_slots = V["T"]["p00_used"][:, OUTER]
    S = split_masks(D)
    rows_ = np.arange(n)
    res = {"set": set_, "selections": {}, "truth view": {}, "rankings": {}}
    ests, skips, cats = {}, {}, {}
    for nm, sel in DROP_SEL.items():
        kept, ko, src = kept_of(srcs, sel)
        top_used = np.zeros((n, 8), bool)
        top_O = np.zeros((n, 8), bool)
        in_slots = np.zeros((n, 8), bool)
        top_used[:, OUTER], top_O[:, OUTER], in_slots[:, OUTER] = F["00"]["p00_used"][:, OUTER], F["00"]["p00_O"][:, OUTER], own_out_slots
        for o in np.unique(ko):
            w = ko == o
            s_in = src[o] if sel[0] == "v" else F["00"]
            top_used[np.ix_(w, INNER)] = s_in["p00_used"][w][:, INNER]
            top_O[np.ix_(w, INNER)] = s_in["p00_O"][w][:, INNER]
            in_slots[np.ix_(w, INNER)] = V[o if sel[0] == "v" else "00"]["truth_used"][w][:, INNER]
        skip = top_used & ~kept["used"]
        cat = np.select([top_O, in_slots, has_own], [0, 1, 2], default=3)
        ests[nm], skips[nm], cats[nm] = D["ot"] + kept["d"].astype(np.float64), skip, cat
        r = {}
        for sv, bins in S.items():
            r[sv] = {}
            for bn, m in bins.items():
                q = {}
                for s in range(8):
                    den = top_used[:, s] & m
                    sk = skip[:, s] & m
                    q[SNAME[s]] = {"top choices": int(den.sum()), "skips": int(sk.sum()), "share": float(sk.sum() / max(den.sum(), 1)),
                                   "what": {WHAT[c]: int((sk & (cat[:, s] == c)).sum()) for c in range(4)}}
                r[sv][bn] = q
        r["tracks with any skip (matched)"] = float(skip[matched].any(1).mean())
        res["selections"][nm] = r
    # truth view (selection independent): top choice on every surface, and the true own clusters, without each surface
    col = np.where(S["class"]["prompt"], 1, 0)
    tcol = np.array(fitc.TR_COL)[col]

    def absres(d):
        return np.abs((D["ot"][rows_, col] + d.astype(np.float64)[rows_, col] - tru[rows_, tcol]) * 1e4)
    r_top, r_true = absres(X["top_d"]), absres(X["true_d"])
    top_used, top_O = X["top_used"], X["top_O"]
    in_slots0 = np.zeros((n, 8), bool)
    in_slots0[:, OUTER], in_slots0[:, INNER] = own_out_slots, V["00"]["truth_used"][:, INNER]
    cat0 = np.select([top_O, in_slots0, has_own], [0, 1, 2], default=3)
    tv = {}
    for cn in ["all matched tracks", "prompt", "b/c daughters"] + [f"displaced, not b/c, {nm}" for nm, _, _ in RBINS]:
        m = S["class"][cn]
        q = {}
        for s in range(8):
            nm_ = SNAME[s]
            den = top_used[:, s] & m
            dr = absres(X[f"top_no{nm_}_d"]) - r_top
            ok = den & (X[f"top_no{nm_}_nc"] > 0)
            dt = absres(X[f"true_no{nm_}_d"]) - r_true
            okt = X["true_used"][:, s] & m & (X[f"true_no{nm_}_nc"] > 0)
            e = {"top choices": int(den.sum()), "top choice not own": float((~top_O[:, s])[den].mean()) if den.sum() else float("nan"),
                 "leaving the top choice out is closer to the truth": float((dr[ok] < 0).mean()) if ok.sum() else float("nan"),
                 "median change of |residual| leaving it out (um)": float(np.median(dr[ok])) if ok.sum() else float("nan"),
                 "by what the top choice was": {WHAT[c]: {"n": int((ok & (cat0[:, s] == c)).sum()),
                                                          "closer without it": float((dr[ok & (cat0[:, s] == c)] < 0).mean()) if (ok & (cat0[:, s] == c)).sum() else float("nan"),
                                                          "median change (um)": float(np.median(dr[ok & (cat0[:, s] == c)])) if (ok & (cat0[:, s] == c)).sum() else float("nan")}
                                                for c in range(4)},
                 "true own clusters: tracks with one here": int(okt.sum()),
                 "true own clusters: closer without it": float((dt[okt] < 0).mean()) if okt.sum() else float("nan"),
                 "true own clusters: median change (um)": float(np.median(dt[okt])) if okt.sum() else float("nan")}
            q[nm_] = e
        tv[cn] = q
    res["truth view"] = tv
    # the same by |eta| bin of the OT track, per surface (prompt tracks: z0; all matched: the class column)
    tve = {}
    ae = np.abs(D["ids"][:, 4])
    for cn in ("all matched tracks", "prompt"):
        tve[cn] = {}
        for lo, hi in ETAB:
            bn = f"{lo:.1f}-{hi:.1f}" if hi < 9 else f"above {lo:.1f}"
            m = S["class"][cn] & (ae >= lo) & (ae < hi)
            q = {}
            for s in range(8):
                nm_ = SNAME[s]
                ok = top_used[:, s] & m & (X[f"top_no{nm_}_nc"] > 0)
                dr = absres(X[f"top_no{nm_}_d"]) - r_top
                okt = X["true_used"][:, s] & m & (X[f"true_no{nm_}_nc"] > 0)
                dt = absres(X[f"true_no{nm_}_d"]) - r_true
                q[nm_] = {"top choices": int(ok.sum()), "top choice not own": float((~top_O[:, s])[ok].mean()) if ok.sum() else float("nan"),
                          "top choice left out: closer": float((dr[ok] < 0).mean()) if ok.sum() else float("nan"),
                          "top choice left out: median change (um)": float(np.median(dr[ok])) if ok.sum() else float("nan"),
                          "true own clusters: tracks": int(okt.sum()),
                          "true own clusters: closer without it": float((dt[okt] < 0).mean()) if okt.sum() else float("nan"),
                          "true own clusters: median change (um)": float(np.median(dt[okt])) if okt.sum() else float("nan")}
            tve[cn][bn] = q
    res["truth view by |eta|"] = tve
    # rankings: which skipped surfaces and situations carry the gain
    ests[TOPALL] = D["ot"] + F["00"]["p00_d"].astype(np.float64)
    skips[TOPALL] = np.zeros((n, 8), bool)
    k_tos = pick_keys(F, ["00"], P2, PHI)[2]
    ests[TOS_IN] = D["ot"] + k_tos["d"].astype(np.float64)
    skips[TOS_IN] = np.zeros((n, 8), bool)
    etab = np.digitize(np.abs(D["ids"][:, 4]), [b[1] for b in ETAB[:-1]])
    ename = [f"|η| {lo:.1f}-{hi:.1f}" if hi < 9 else f"|η| above {lo:.1f}" for lo, hi in ETAB]
    CM = class_masks(tru)
    cols_ = (("prompt z0 core", 1, CM["prompt"], "core"), ("prompt z0 95 %", 1, CM["prompt"], "w95"),
             ("b/c d0 core", 0, CM["b/c daughters"], "core"), ("displaced d0 core", 0, classes(tru)[DI], "core"))
    for opt, ref in DROP_RANK:
        new = skips[opt] & ~skips[ref]
        cat = cats[opt]
        diff = np.any(ests[opt] != ests[ref], axis=1)
        labels = np.full(n, "", dtype=object)
        for t in np.flatnonzero(diff & matched):
            ss = np.flatnonzero(new[t])
            labels[t] = " + ".join(f"{SNAME[s]} ({WSHORT[cat[t, s]]})" for s in ss) if len(ss) else "no new skip (another change)"
        out_r = {}
        for fine in (False, True):
            key = np.where(labels != "", labels + (np.array([", " + ename[e] for e in etab], dtype=object) if fine else ""), "")
            groups = [g for g in np.unique(key[key != ""])]
            rows = []
            for g in groups:
                gm = key == g
                row = {"group": str(g), "tracks": int(gm.sum())}
                for cname, c_, mc, kk in cols_:
                    r1 = (ests[opt][:, c_] - tru[:, fitc.TR_COL[c_]]) * 1e4
                    r0 = (ests[ref][:, c_] - tru[:, fitc.TR_COL[c_]]) * 1e4
                    cc, ww = swap_widths(r1, r0, mc, gm & mc)
                    row[cname] = cc if kk == "core" else ww
                    row[f"{cname}: tracks"] = int((gm & mc).sum())
                rows.append(row)
            out_r["with |η| bins" if fine else "surface and situation"] = rows
        tot = {}
        for cname, c_, mc, kk in cols_:
            r1 = (ests[opt][:, c_] - tru[:, fitc.TR_COL[c_]]) * 1e4
            r0 = (ests[ref][:, c_] - tru[:, fitc.TR_COL[c_]]) * 1e4
            cc, ww = swap_widths(r1, r0, mc, mc)
            tot[cname] = cc if kk == "core" else ww
        out_r["total"] = tot
        res["rankings"][f"{opt} against {ref}"] = out_r
    json.dump(res, open(os.path.join(EV, f"{P}_dropped_{set_}.json"), "w"), indent=1)
    print("dropped", set_, "written", flush=True)


def dropreport(a):
    R = json.load(open(os.path.join(EV, f"{P}_dropped_test.json")))
    L = []
    sels = list(R["selections"])
    pc = lambda x: f"{100 * x:.1f} %"   # noqa: E731
    L += ["\n**Skip share per surface, all matched tracks, test** (skips / tracks whose top choice has a cluster there)\n",
          "| selection | tracks with any skip | " + " | ".join(SNAME) + " |", "|---|---|" + "---|" * 8]
    for nm in sels:
        q = R["selections"][nm]["class"]["all matched tracks"]
        L.append(f"| {nm} | {pc(R['selections'][nm]['tracks with any skip (matched)'])} | " + " | ".join(f"{pc(q[s]['share'])} ({q[s]['skips']})" for s in SNAME) + " |")
    for sv in ("class", "|η|", "pT"):
        for nm in (FS_TODAY, FS_DECL[0], FS_DECL[1], f"{RTS} × inner {TSS}"):
            L += [f"\n**Skip share per surface by {sv}: {nm}** (test; share, skips in brackets)\n",
                  f"| {sv} | " + " | ".join(SNAME) + " |", "|---|" + "---|" * 8]
            for bn, q in R["selections"][nm][sv].items():
                L.append(f"| {bn} | " + " | ".join((f"{pc(q[s]['share'])} ({q[s]['skips']})" if q[s]["top choices"] else "—") for s in SNAME) + " |")
    L += ["\n**What the skipped top choices were** (test, all matched tracks; counts: " + " / ".join(WSHORT) + ")\n",
          "| selection | " + " | ".join(SNAME) + " |", "|---|" + "---|" * 8]
    for nm in sels:
        q = R["selections"][nm]["class"]["all matched tracks"]
        L.append(f"| {nm} | " + " | ".join(" / ".join(str(q[s]["what"][w]) for w in WHAT) for s in SNAME) + " |")
    for cn in ("all matched tracks", "prompt", "b/c daughters", "displaced, not b/c, beyond 5 cm"):
        tv = R["truth view"][cn]
        L += [f"\n**Truth view, {cn}, test** (top choice on every surface; class column: z0 for prompt, d0 otherwise)\n",
              "| surface | top choices | top choice not own | top choice left out: closer to the truth (median change of the residual, µm) | the same, by what the top choice was: " + " / ".join(WSHORT) + " | true own clusters: closer without this one (median change, µm) |",
              "|---|---|---|---|---|---|"]
        for s in SNAME:
            e = tv[s]
            by = " / ".join((f"{pc(e['by what the top choice was'][w]['closer without it'])} of {e['by what the top choice was'][w]['n']}" if e["by what the top choice was"][w]["n"] else "—") for w in WHAT)
            L.append(f"| {s} | {e['top choices']} | {pc(e['top choice not own'])} | {pc(e['leaving the top choice out is closer to the truth'])} ({e['median change of |residual| leaving it out (um)']:+.1f}) | {by} | "
                     f"{pc(e['true own clusters: closer without it'])} of {e['true own clusters: tracks with one here']} ({e['true own clusters: median change (um)']:+.1f}) |")
    for cn, tb_ in R["truth view by |eta|"].items():
        L += [f"\n**Truth view by |η|, {cn}, test** (per surface: top choices; top choice not own; top choice left out closer / true own cluster left out closer)\n",
              "| |η| | " + " | ".join(SNAME) + " |", "|---|" + "---|" * 8]
        for bn, q in tb_.items():
            L.append(f"| {bn} | " + " | ".join((f"{q[s]['top choices']}; {pc(q[s]['top choice not own'])}; {pc(q[s]['top choice left out: closer'])} / {pc(q[s]['true own clusters: closer without it'])}"
                                                 if q[s]["top choices"] else "—") for s in SNAME) + " |")
    for key, rr in R["rankings"].items():
        tot = rr["total"]
        L.append(f"\n**Ranking: {key}** (test; contribution = the change of the reference's width when only the group's tracks take the option's estimate, µm; all differing tracks together: "
                 + ", ".join(f"{k} {v:+.2f}" if "95" not in k else f"{k} {v:+.0f}" for k, v in tot.items()) + ")\n")
        for gran in ("surface and situation", "with |η| bins"):
            rows = rr[gran]
            for cname in ("prompt z0 core", "prompt z0 95 %", "displaced d0 core"):
                top = sorted(rows, key=lambda x: x[cname])[:8]
                L += [f"\n{gran}, ranked by {cname}:\n", "| group | tracks (in the ranked column's class) | prompt z0 core | prompt z0 95 % | b/c d0 core | displaced d0 core |",
                      "|---|---|---|---|---|---|"]
                for x in top:
                    L.append(f"| {x['group']} | {x['tracks']} ({x[cname + ': tracks']}) | {x['prompt z0 core']:+.2f} | {x['prompt z0 95 %']:+.0f} | {x['b/c d0 core']:+.2f} | {x['displaced d0 core']:+.1f} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(EV, f"{P}_dropped_report.md"), "w").write(txt)
    print(txt[:3000])


# ==================================================================================================== where the own outer cluster ends up
# Section "Where the track's own cluster ends up on the outer surfaces under today's step 1" (2026-11-25 13:57 CST):
# descriptive only, no training, fits or selection; truth for evaluation only.
R0_MODEL = "rkmx_out_d3_n50"            # the forests of today's step-1 ranker; R0 is its re-selection with OCAP slots
OO_CATS = ["(a) no own cluster on the surface", "(b) own outside the OT-only window", "(c) own in the window, beyond the slots",
           "(d) own ranked 1st, score ≥ 0.1 (kept)", "(e) own ranked 1st, score below 0.1 (surface left empty)",
           "(f) own ranked 2nd", "(g) own ranked 3rd or 4th", "(h) own ranked 5th or lower"]
OO_PT = [("pT below 3 GeV", 0.0, 3.0), ("pT 3-5 GeV", 3.0, 5.0), ("pT above 5 GeV", 5.0, 1e9)]
KT = "kept top is another particle's"


def outerown(a):
    """Per crossing of an outer surface: where the own cluster sits (window, slots, score rank), today's top choice and its
    score; per surface the window and slot counts. Scores recomputed with today's step-1 forests on the OCAP slots and
    checked against the stored selection."""
    import xgboost as xgb
    models = {}
    for si in OUTER:
        models[si] = xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"{R0_MODEL}_{drb.NAME[drb.SURF[si]]}.ubj"))
        models[si].set_param({"nthread": 3})
    cap = np.zeros(8, np.int64)
    for si, k in OCAP.items():
        cap[si] = k
    parts, info = [], {}
    for sample, f in set_files(a.set):
        c = rank.load_file(sample, f)
        nt = len(c["t_ot"])
        d = np.load(drb.table_path(sample, f))
        score = np.full(len(c["trk"]), np.nan, np.float32)
        for si in OUTER:
            k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < cap[si]))
            for j in range(0, len(k), 200_000):
                score[k[j:j + 200_000]] = models[si].inplace_predict(rank.features(c, "out", k[j:j + 200_000]))
        sel = np.flatnonzero(np.isfinite(score))
        key = c["trk"][sel].astype(np.int64) * 8 + c["sidx"][sel]
        od = np.lexsort((-score[sel], key))
        ko = key[od]
        start = np.r_[0, np.flatnonzero(np.diff(ko)) + 1]
        pos = np.arange(len(ko)) - np.repeat(start, np.diff(np.r_[start, len(ko)]))
        srank = np.full(len(c["trk"]), -1, np.int32)
        srank[sel[od]] = pos
        own_srank = np.full((nt, 8), -1, np.int32)          # score rank of the nearest own cluster in the slots
        o = np.flatnonzero(c["own"] & (srank >= 0))[::-1]
        own_srank[c["trk"][o], c["sidx"][o]] = srank[o]
        own_best = np.full((nt, 8), 10_000, np.int32)       # best score rank among the own clusters in the slots
        np.minimum.at(own_best, (c["trk"][o], c["sidx"][o]), srank[o])
        own_best[own_best == 10_000] = -1
        n_own = np.zeros((nt, 8), np.int16)                 # own clusters in the slots
        np.add.at(n_own, (c["trk"][o], c["sidx"][o]), 1)
        top = np.full((nt, 8), -1, np.int64)
        t = np.flatnonzero(srank == 0)
        top[c["trk"][t], c["sidx"][t]] = t
        s1 = np.where(top >= 0, score[np.maximum(top, 0)], np.nan)
        top_own = (top >= 0) & c["own"][np.maximum(top, 0)]
        S = np.load(os.path.join(EV, f"sel_{R0}_{sample}_f{f:02d}.npz"))
        info[f"{sample}{f}: top choice equal to the stored selection (outer surfaces)"] = float((S["i1"][:, OUTER] == top[:, OUTER]).mean())
        info[f"{sample}{f}: largest top-score difference from the stored selection"] = float(np.nanmax(np.abs(S["s1"][:, OUTER] - s1[:, OUTER])))
        c2 = np.load(partb.p("cand2", sample, f, R0))
        parts.append({"cross": d["cross"], "has_own": d["has_own"], "orn": d["own_rank_near"], "nwin": d["nwin"],
                      "own_srank": own_srank, "own_best": own_best, "n_own": n_own, "top_own": top_own, "s1": s1.astype(np.float32), "cross2": c2["cross2"], "nwin2": c2["nwin2"],
                      "truth": d["truth"], "ids": d["ids"]})
        del c, c2
        print(time.strftime("%H:%M:%S"), sample, f, "done", flush=True)
    out = {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}
    out["info"] = np.array(json.dumps(info))
    np.savez_compressed(os.path.join(EV, f"{P}_outerown_{a.set}.npz"), **out)
    print("outerown", a.set, json.dumps(info), flush=True)


def oo_arrays(set_):
    Z = dict(np.load(os.path.join(EV, f"{P}_outerown_{set_}.npz")))
    tru = Z["truth"]
    m = tru[:, 0] > 0
    cap = np.zeros(8, np.int64)
    for si, k in OCAP.items():
        cap[si] = k
    orn, osr = Z["orn"].astype(np.int64), Z["own_best"]
    cat = np.select([~Z["has_own"], orn < 0, orn >= cap[None, :], (osr == 0) & (Z["s1"] >= THR), osr == 0, osr == 1, osr <= 3],
                    [0, 1, 2, 3, 4, 5, 6], default=7)
    cm = class_masks(tru)
    cls = {"all matched tracks": m, "prompt": cm["prompt"], "b/c daughters": cm["b/c daughters"],
           "displaced (not b/c), produced beyond 5 cm": cm[f"{DCLS}, beyond 5 cm"]}
    ae, pt = np.abs(Z["ids"][:, 4]), Z["ids"][:, 3]
    eta = {(f"|η| {lo:.1f}-{hi:.1f}" if hi < 9 else f"|η| above {lo:.1f}"): m & (ae >= lo) & (ae < hi) for lo, hi in ETAB}
    ptb = {nm: m & (pt >= lo) & (pt < hi) for nm, lo, hi in OO_PT}
    return Z, m, cap, cat, {"class": cls, "|η|": eta, "pT": ptb}


def binom(k, n):
    p_ = k / n if n else float("nan")
    return p_, (np.sqrt(p_ * (1 - p_) / n) if n else float("nan"))


def oo_stats(set_):
    """All shares of the declaration, per surface and split bin: {key: (k, n)}."""
    Z, m, cap, cat, SP = oo_arrays(set_)
    cross = Z["cross"] & m[:, None]
    hown = cross & Z["has_own"]
    osr, orn = Z["own_best"], Z["orn"].astype(np.int64)
    kept = Z["s1"] >= THR
    other_top = kept & ~Z["top_own"]
    insl = (orn >= 0) & (orn < cap[None, :])
    cov = {"top 2 by score": insl & (osr >= 0) & (osr < 2), "top 4 by score": insl & (osr >= 0) & (osr < 4),
           "nearest 4 slots": (orn >= 0) & (orn < 4) & (orn < cap[None, :]), "all slots": insl}
    R = {}
    for sv, bins in SP.items():
        for bn, mb in bins.items():
            for si in OUTER:
                s = SNAME[si]
                cr = cross[:, si] & mb
                n = int(cr.sum())
                for ci, cname in enumerate(OO_CATS):
                    R[(sv, bn, s, "where", cname)] = (int((cr & (cat[:, si] == ci)).sum()), n)
                for ci in (0, 1, 2, 5, 6, 7):
                    R[(sv, bn, s, KT, OO_CATS[ci])] = (int((cr & other_top[:, si] & (cat[:, si] == ci)).sum()), n)
                R[(sv, bn, s, KT, "all")] = (int((cr & other_top[:, si]).sum()), n)
                h = hown[:, si] & mb
                for k_, v_ in cov.items():
                    R[(sv, bn, s, "coverage", k_)] = (int((h & v_[:, si]).sum()), int(h.sum()))
                ins = cr & insl[:, si]
                R[(sv, bn, s, "own clusters in the slots", "two or more")] = (int((ins & (Z["n_own"][:, si] >= 2)).sum()), int(ins.sum()))
                R[(sv, bn, s, "own clusters in the slots", "nearest own not the best-ranked own")] = (int((ins & (Z["own_srank"][:, si] != osr[:, si])).sum()), int(ins.sum()))
            # the pair: the two innermost outer surfaces crossed
            crO = cross[:, OUTER]
            order = np.argsort(~crO, axis=1, kind="stable")[:, :2]
            two = np.take_along_axis(crO, order, 1).all(1)
            surf = np.array(OUTER)[order]
            rows_ = np.arange(len(m))
            both = two & hown[rows_, surf[:, 0]] & hown[rows_, surf[:, 1]] & mb
            ptype = np.array([f"{SNAME[x]} + {SNAME[y]}" for x, y in surf])
            tests = {"kept top × kept top (today)": (osr == 0) & kept, "top 2 × top 2 by score": cov["top 2 by score"],
                     "top 4 × top 4 by score": cov["top 4 by score"], "nearest 4 × nearest 4": cov["nearest 4 slots"],
                     "all slots × all slots": cov["all slots"]}
            if sv == "|η|":
                nO = crO.sum(1)
                R[(sv, bn, "outer surfaces crossed", "count", "exactly one")] = (int((mb & (nO == 1)).sum()), int((mb & (nO >= 1)).sum()))
            for pt_ in ["all pairs"] + sorted(set(ptype[both].tolist())):
                pm = both & ((ptype == pt_) if pt_ != "all pairs" else True)
                n = int(pm.sum())
                for tn, tv in tests.items():
                    ok = tv[rows_, surf[:, 0]] & tv[rows_, surf[:, 1]]
                    R[(sv, bn, pt_, "pair", tn)] = (int((pm & ok).sum()), n)
                if sv == "class" and bn == "all matched tracks":
                    R[(sv, bn, pt_, "pair", "tracks crossing the pair (any own)")] = (int((two & mb & ((ptype == pt_) if pt_ != "all pairs" else True)).sum()), 0)
    # slot counts and overflow (all matched crossings)
    for si in range(8):
        s = SNAME[si]
        cr = cross[:, si]
        stored = drb.SLOTS[drb.SURF[si]]
        R[("slots", s, "OT-only window, candidate tables", stored)] = (int((cr & (Z["nwin"][:, si] > stored)).sum()), int(cr.sum()))
        if si in OUTER:
            R[("slots", s, "OT-only window, today's step 1", int(cap[si]))] = (int((cr & (Z["nwin"][:, si] > cap[si])).sum()), int(cr.sum()))
        else:
            c2 = Z["cross2"][:, si] & m
            k2 = SLOTD[si]
            R[("slots", s, "narrowed window, today's step 2", k2)] = (int((c2 & (Z["nwin2"][:, si] > k2)).sum()), int(c2.sum()))
    return R


def ooreport(a):
    T, V = oo_stats("test"), oo_stats("val")
    info = json.loads(str(np.load(os.path.join(EV, f"{P}_outerown_test.npz"))["info"]))
    info_v = json.loads(str(np.load(os.path.join(EV, f"{P}_outerown_val.npz"))["info"]))
    L = []
    f_ = lambda key, d=1: (lambda p_, e: f"{100 * p_:.{d}f} ± {100 * e:.{d}f}" if np.isfinite(p_) else "—")(*binom(*T[key]))  # noqa: E731
    # agreement with validation: largest |test - val| in units of the combined error, over the per-surface shares
    pulls = []
    for key, (k, n) in T.items():
        if key[0] == "slots" or key not in V or not n or not V[key][1] or n < 200 or V[key][1] < 200:
            continue
        p1, e1 = binom(k, n)
        p2, e2 = binom(*V[key])
        if e1 + e2 > 0:
            pulls.append(((p1 - p2) / np.hypot(e1, e2), key))
    pz = np.array([x for x, _ in pulls])
    L.append(f"Agreement with validation (TTbar 8 + H→ττ 4), over {len(pz)} shares with at least 200 crossings in both: |test − validation| / combined error: "
             f"median {np.median(np.abs(pz)):.2f}, {100 * (np.abs(pz) > 2).mean():.1f} % beyond 2, largest {np.abs(pz).max():.1f} ({max(pulls, key=lambda x: abs(x[0]))[1]}).")
    L.append(f"Scores recomputed with today's step-1 forests: top choice equal to the stored selection on {min(v for k, v in info.items() if 'equal' in k) * 100:.3f} % or more of the outer (track, surface) entries per file (test), "
             f"{min(v for k, v in info_v.items() if 'equal' in k) * 100:.3f} % (validation).")
    sv0, bn0 = "class", "all matched tracks"
    L += ["\n### 1. Where the own cluster ends up, per surface (combined test, all matched crossings; % ± binomial error)\n",
          "| surface | crossings | " + " | ".join(OO_CATS) + " |", "|---|---|" + "---|" * len(OO_CATS)]
    for si in OUTER:
        s = SNAME[si]
        L.append(f"| {s} | {T[(sv0, bn0, s, 'where', OO_CATS[0])][1]:,} | " + " | ".join(f_((sv0, bn0, s, "where", c)) for c in OO_CATS) + " |")
    L += ["\n**The kept top cluster belongs to another particle** (share of all crossings, split by where the own cluster sits)\n",
          "| surface | all | " + " | ".join(OO_CATS[i] for i in (0, 1, 2, 5, 6, 7)) + " |", "|---|---|" + "---|" * 6]
    for si in OUTER:
        s = SNAME[si]
        L.append(f"| {s} | {f_((sv0, bn0, s, KT, 'all'))} | " + " | ".join(f_((sv0, bn0, s, KT, OO_CATS[i])) for i in (0, 1, 2, 5, 6, 7)) + " |")
    L += ["\n**Several own clusters** (crossings with an own cluster in the slots; % ± error)\n",
          "| surface | crossings with an own cluster in the slots | two or more own clusters in the slots | the nearest own cluster is not the best-ranked own one |", "|---|---|---|---|"]
    for si in OUTER:
        s = SNAME[si]
        L.append(f"| {s} | {T[(sv0, bn0, s, 'own clusters in the slots', 'two or more')][1]:,} | {f_((sv0, bn0, s, 'own clusters in the slots', 'two or more'))} | "
                 f"{f_((sv0, bn0, s, 'own clusters in the slots', 'nearest own not the best-ranked own'))} |")
    for sv in ("|η|", "pT", "class"):
        for si in OUTER:
            s = SNAME[si]
            L += [f"\n**{s}, by {sv}** (where the own cluster ends up; % ± error)\n", f"| {sv} | crossings | " + " | ".join(c.split(" ")[0] for c in OO_CATS) + " | kept top another particle's |",
                  "|---|---|" + "---|" * (len(OO_CATS) + 1)]
            bins = [k[1] for k in T if k[0] == sv and k[2] == s and k[3] == "where" and k[4] == OO_CATS[0]]
            for bn in bins:
                n = T[(sv, bn, s, "where", OO_CATS[0])][1]
                if n < 50:
                    continue
                L.append(f"| {bn} | {n:,} | " + " | ".join(f_((sv, bn, s, "where", c)) for c in OO_CATS) + f" | {f_((sv, bn, s, KT, 'all'))} |")
    L += ["\n### 2. Coverage of a pre-selection, per surface (combined test; crossings with an own cluster on the surface; % ± error)\n",
          "| surface | crossings with an own cluster | top 2 by score | top 4 by score | nearest 4 slots | all slots | slots |", "|---|---|---|---|---|---|---|"]
    for si in OUTER:
        s = SNAME[si]
        L.append(f"| {s} | {T[(sv0, bn0, s, 'coverage', 'all slots')][1]:,} | " + " | ".join(f_((sv0, bn0, s, "coverage", k_)) for k_ in ("top 2 by score", "top 4 by score", "nearest 4 slots", "all slots"))
                 + f" | {OCAP[si]} |")
    for sv in ("|η|", "pT", "class"):
        bins = [k[1] for k in T if k[0] == sv and k[2] == "IL3" and k[3] == "coverage" and k[4] == "all slots"]
        L += [f"\n**Coverage by {sv}** (per surface: top 2 / top 4 by score / nearest 4 / all slots, %; crossings with an own cluster in brackets)\n",
              f"| {sv} | " + " | ".join(SNAME[si] for si in OUTER) + " |", "|---|" + "---|" * 4]
        for bn in bins:
            cells_ = []
            for si in OUTER:
                s = SNAME[si]
                n = T[(sv, bn, s, "coverage", "all slots")][1]
                cells_.append("—" if n < 50 else " / ".join(f"{100 * binom(*T[(sv, bn, s, 'coverage', k_)])[0]:.1f}" for k_ in ("top 2 by score", "top 4 by score", "nearest 4 slots", "all slots")) + f" ({n:,})")
            L.append(f"| {bn} | " + " | ".join(cells_) + " |")
    tests = ["kept top × kept top (today)", "top 2 × top 2 by score", "top 4 × top 4 by score", "nearest 4 × nearest 4", "all slots × all slots"]
    L += ["\n### 3. The pair (the two innermost outer surfaces crossed; tracks with an own cluster on both; combined test; % ± error)\n",
          "| pair | tracks crossing both | with an own cluster on both | " + " | ".join(tests) + " |", "|---|---|---|" + "---|" * len(tests)]
    pts = [k[2] for k in T if k[0] == sv0 and k[1] == bn0 and k[3] == "pair" and k[4] == tests[0]]
    for pt_ in pts:
        n = T[(sv0, bn0, pt_, "pair", tests[0])][1]
        if n < 50:
            continue
        L.append(f"| {pt_} | {T[(sv0, bn0, pt_, 'pair', 'tracks crossing the pair (any own)')][0]:,} | {n:,} | " + " | ".join(f_((sv0, bn0, pt_, "pair", tn)) for tn in tests) + " |")
    L += ["\n**Tracks crossing only one outer surface** (matched tracks crossing at least one; no pair is possible)\n", "| |η| | tracks crossing an outer surface | exactly one |", "|---|---|---|"]
    for key in [k for k in T if k[2] == "outer surfaces crossed"]:
        L.append(f"| {key[1]} | {T[key][1]:,} | {f_(key)} |")
    for sv in ("|η|", "pT", "class"):
        bins = [k[1] for k in T if k[0] == sv and k[2] == "all pairs" and k[3] == "pair" and k[4] == tests[0]]
        L += [f"\n**The pair by {sv}** (all pair types together)\n", f"| {sv} | tracks with an own cluster on both | " + " | ".join(tests) + " |", "|---|---|" + "---|" * len(tests)]
        for bn in bins:
            n = T[(sv, bn, "all pairs", "pair", tests[0])][1]
            if n < 50:
                continue
            L.append(f"| {bn} | {n:,} | " + " | ".join(f_((sv, bn, "all pairs", "pair", tn)) for tn in tests) + " |")
    L += ["\n### 4. Slot counts and overflow (combined test, all matched crossings: the share with more clusters in the window than slots)\n",
          "| surface | window | slots | crossings | overflow |", "|---|---|---|---|---|"]
    for key in [k for k in T if k[0] == "slots"]:
        _, s, w, k_ = key
        L.append(f"| {s} | {w} | {k_} | {T[key][1]:,} | {f_(key, 2)} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(EV, f"{P}_outerown_report.md"), "w").write(txt)
    json.dump({" | ".join(map(str, k)): v for k, v in T.items()}, open(os.path.join(EV, f"{P}_outerown_counts_test.json"), "w"))
    json.dump({" | ".join(map(str, k)): v for k, v in V.items()}, open(os.path.join(EV, f"{P}_outerown_counts_val.json"), "w"))
    print(txt[:4000])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["diag", "tables", "recheck", "variant", "cells", "report", "finalskip", "fscells", "fsreport", "dropfits", "dropped", "dropreport", "outerown", "ooreport"])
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
