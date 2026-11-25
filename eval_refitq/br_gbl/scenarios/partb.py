"""SCENARIO COPY (scenarios/, doc-archive/br-gbl/ANGLE_QUANT_PLAN.md): the nano clusters pass through sclus.Hook (the
angle and quantization scenario); step 2's forests take the seed from the ranker name ("outs2" -> seed 2; "out" -> 1);
the broken-line step-1 model is cached per table folder (it depends only on the training files' true clusters); step 2
stops after writing its choices (DRB_STEP2_FULL=1 restores the Part C comparison).

Two-step form (coordinator's form): step 1 = the Part C ranker + fixed-coefficient fit on IL3, IL4, ID3, ID4;
its estimate is projected to IL1, IL2, ID1, ID2; a narrowed 98 % window there; step 2 = ranker on the clusters of
that window + the fit over all surfaces.

  python -B partb.py step1  --ranker rk_out_d4_n50
  python -B partb.py pairs  --ranker rk_out_d4_n50 [--nev 5]
  python -B partb.py window --ranker rk_out_d4_n50
  python -B partb.py cands  --ranker rk_out_d4_n50 [--nev 5]
  python -B partb.py occ    --ranker rk_out_d4_n50
  python -B partb.py step2  --ranker rk_out_d4_n50 --slots 8,4,8,4 [--short]

Fixed settings (not retuned in Part B): score threshold 0.1, leave-out price 100, step 1 uses the top-ranked cluster.
TRUTH: own-cluster labels (window sizing on the training files, ranker labels, evaluation) and targets only.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import awkward as ak
import numpy as np
import uproot
import xgboost as xgb

import drb
import sclus
import fitc
import rank
from drb import FC
import window_occupancy as WO
from build_table import CL_IN, HIT, disk_guard, np_

THR, PRICE = 0.1, 100.0
INNER = [0, 1, 4, 5]                       # surface indices of IL1, IL2, ID1, ID2
OUTER = [2, 3, 6, 7]
N_ETA2, PT_CL = 13, np.array([3.0, 5.0])   # |eta| bins of 0.2; pT classes < 3, 3-5, >= 5 GeV
Q_DIR = 0.991                              # per-direction quantile: the 2 % miss budget split, plus a margin
MIN_PAIRS = 300
ALLF = [f for role in ("train", "val", "test", "train_htt", "val_htt", "test_htt") for f in drb.SPLIT[role]]


SUF = ""        # "_g" when step 1 is the broken-line fit (set in main from --s1); keeps the earlier outputs untouched


def p(name, sample, f, ranker, tag=""):
    return os.path.join(drb.OUT, "tables" if name.startswith("cand2") else "eval", f"{name}_{ranker}{SUF}_{sample}_f{f:02d}{tag}.npz")


# ---------------------------------------------------------------------------------------------------- step 1
def mask_inner(D, name):
    E = dict(D)
    for k in "UVR":
        A = D[f"{name}|{k}"].copy()
        A[:, INNER] = np.nan
        E[f"{name}|{k}"] = A
    return E


def fit_outer():
    tr = fitc.load_role(drb.SPLIT["train"] + drb.SPLIT["train_htt"], [])
    F1 = fitc.LinFit().fit(mask_inner(tr, "truth"))
    return F1


def step1_gbl(a):
    """Step 1 as the broken-line fit on fixed ladder-bit tables: the OT track as the seed with its prior, up to two
    outer clusters (the ranker's top choice above the threshold), one table lookup, one pass."""
    import fu2
    from fu2b import PT4
    from fu2c import SPLIT_R, with_code
    from fu3 import FullTable
    disk_guard()
    import pickle
    cache = os.path.join(drb.TABLES, "model_step1.pkl")
    if os.path.exists(cache):
        M, T, n_train_sets = pickle.load(open(cache, "rb"))
    else:
        tr = fu2.load(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
        AB = fu2.fit_prior(tr)
        M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
        mt = tr["truth"][:, 0] > 0
        Rt = tr["truth|R"][mt][:, :4]
        rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])] for s in range(4)])
        T = FullTable(PT4, M, rmed, True)
        trm = {k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}
        for k in "UVRZ":
            A = trm[f"truth|{k}"].copy()
            A[:, INNER] = np.nan
            trm[f"truth|{k}"] = A
        trm = with_code(trm, trm["truth|R"], trm["truth|Z"])
        M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
        n_train_sets = sum(1 for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20)
        del tr, trm
        pickle.dump((M, T, n_train_sets), open(cache, "wb"))
    test_parts = []
    for sample, f in ALLF:
        D = fu2.load([(sample, f)], [a.ranker])
        c = rank.load_file(sample, f)
        s_ = np.load(os.path.join(drb.OUT, "eval", f"sel_{a.ranker}_{sample}_f{f:02d}.npz"))
        U, V, R = (D[f"{a.ranker}|{k}"].copy() for k in "UVR")
        Z = np.where(s_["i1"] >= 0, c["rz"][np.maximum(s_["i1"], 0), 1], np.nan).astype(np.float64)
        drop = ~(D[a.ranker + "|s1"] >= THR)
        drop[:, INNER] = True
        for A in (U, V, R, Z):
            A[drop] = np.nan
        d, chi2, nc = M.estimate(with_code(D, R, Z), U, V, R, Z, table=T)
        par = D["ot"] + d
        tU = [D[f"truth|{k}"].copy() for k in "UVRZ"]
        for A in tU:
            A[:, INNER] = np.nan
        dt = M.estimate(with_code(D, tU[2], tU[3]), *tU, table=T)[0]
        np.savez_compressed(p("step1", sample, f, a.ranker), par=par, nouter=(nc // 2).astype(np.int8),
                            chi2=np.nan_to_num(chi2, nan=-1.0).astype(np.float32), par_truth=D["ot"] + dt)
        if (sample, f) in drb.SPLIT["test"]:
            test_parts.append((D["ot"], D["refit"][:, :5], par, D["ot"] + dt, D["truth"], (nc // 2)))
        del D, c
    from check_slots import classes
    ot, rf, par, part, truth, nout = (np.concatenate([x[i] for x in test_parts]) for i in range(6))
    pr = classes(truth)["prompt (production radius <= 1 mm)"]
    out = {"sets_from_training": n_train_sets, "sets_model_computed": T.n_synth,
           "share_of_matched_tracks_by_outer_surfaces_used": {str(k): float((nout[truth[:, 0] > 0] == k).mean()) for k in range(5)}}
    for lab, e in (("OT track", ot), ("seedlessRefit", rf), ("step 1", par), ("step 1 with the true outer clusters (TRUTH-ONLY)", part)):
        out[lab] = {q: float(drb.core(((e[:, j] - truth[:, fitc.TR_COL[j]]) * fitc.SCALE[j])[pr])) for q, j in fitc.P.items()}
        out[lab + " | step-1 class >= 1"] = {
            q: float(drb.core(((e[:, j] - truth[:, fitc.TR_COL[j]]) * fitc.SCALE[j])[pr & (nout >= 1)])) for q, j in fitc.P.items()}
    json.dump(out, open(os.path.join(drb.OUT, "eval", f"partb_step1_{a.ranker}{SUF}.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


def step1(a):
    if SUF in ("_g", "_gz"):
        return step1_gbl(a)
    disk_guard()
    F1 = fit_outer()
    print("step-1 coefficient sets", len(F1.models), flush=True)
    for sample, f in ALLF:
        D = fitc.load_role([(sample, f)], [a.ranker])
        E = mask_inner(D, a.ranker)
        U, V, R = (E[f"{a.ranker}|{k}"].copy() for k in "UVR")
        drop = ~(D[a.ranker + "|s1"] >= THR)
        for A in (U, V, R):
            A[drop] = np.nan
        _, d2, chi2, nc = F1.predict(D, U, V, R)
        par = D["ot"] + d2
        # the same with the TRUE own clusters of the outer surfaces (TRUTH-ONLY ceiling of step 1)
        T = mask_inner(D, "truth")
        _, dt, _, _ = F1.predict(D, T["truth|U"], T["truth|V"], T["truth|R"])
        np.savez_compressed(p("step1", sample, f, a.ranker), par=par, nouter=(nc // 2).astype(np.int8),
                            chi2=np.nan_to_num(chi2, nan=-1.0).astype(np.float32), par_truth=D["ot"] + dt)
    # step-1 resolution on the test files
    D = fitc.load_role(drb.SPLIT["test"], [])
    S = [np.load(p("step1", s_, f_, a.ranker)) for s_, f_ in drb.SPLIT["test"]]
    par, part = np.concatenate([s["par"] for s in S]), np.concatenate([s["par_truth"] for s in S])
    nout = np.concatenate([s["nouter"] for s in S])
    from check_slots import classes
    pr = classes(D["truth"])["prompt (production radius <= 1 mm)"]
    out = {"share_of_matched_tracks_by_outer_surfaces_used": {str(k): float((nout[D["truth"][:, 0] > 0] == k).mean())
                                                              for k in range(5)}}
    for lab, e in (("OT track", D["ot"]), ("seedlessRefit", D["refit"][:, :5]), ("step 1", par),
                   ("step 1 with the true outer clusters (TRUTH-ONLY)", part)):
        out[lab] = {q: float(drb.core(((e[:, j] - D["truth"][:, fitc.TR_COL[j]]) * fitc.SCALE[j])[pr]))
                    for q, j in fitc.P.items()}
        out[lab + " | step-1 class >= 1"] = {
            q: float(drb.core(((e[:, j] - D["truth"][:, fitc.TR_COL[j]]) * fitc.SCALE[j])[pr & (nout >= 1)]))
            for q, j in fitc.P.items()}
    json.dump(out, open(os.path.join(drb.OUT, "eval", f"partb_step1_{a.ranker}{SUF}.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------------- nano scans
def events(sample, f, nev):
    t = uproot.open(FC.nano_path(sample, "AAAA", f))["Events"]
    hook = sclus.Hook(sample, f)
    XB = sclus.extra_branches()
    tr_in = ["pt", "phi", "z0", "d0", "rInv", "tanL"]
    in_br = ["L1TSmartPixelsCluster_" + c for c in CL_IN + XB] + ["L1TTrack_" + c for c in tr_in]
    FC.guard_inputs(t, in_br)
    lab = ["L1TSmartPixelsCluster_tpIdx", "L1TTrack_tpIdx"] + ["L1TSmartPixelsRefitHit_" + c for c in HIT]
    ent = 0
    for A in t.iterate(in_br + lab, step_size=10, entry_stop=nev):
        for e in range(len(A)):
            cl = hook.apply({c: np_(A["L1TSmartPixelsCluster_" + c][e]) for c in CL_IN + ["tpIdx"] + XB}, ent)
            ent += 1
            tr = {c: np_(A["L1TTrack_" + c][e]).astype(np.float64) for c in tr_in}
            yield cl, tr, np_(A["L1TTrack_tpIdx"][e]), {c: np_(A["L1TSmartPixelsRefitHit_" + c][e]) for c in HIT}


def helix1(tr, par):
    """The step-1 track as a dict for the helix functions (pT kept from the OT track for the window lookup)."""
    return {"pt": tr["pt"], "d0": par[:, 0], "z0": par[:, 1], "rInv": par[:, 2], "phi": par[:, 3], "tanL": par[:, 4]}


def per_file(a, cmd):
    """SCENARIO COPY: run `cmd` once per role file in its own process (the scenario hook's extra cluster columns make
    one process over all 13 files pass 1.4 GB); returns the files."""
    import subprocess
    import sys
    for sample, f in ALLF:
        args = [sys.executable, "-B", os.path.abspath(__file__), cmd, "--ranker", a.ranker, "--s1", a.s1, "--onefile", f"{sample}:{f}"]
        r = subprocess.run(args)
        if r.returncode:
            raise SystemExit(f"{cmd} failed on {sample} {f}")
    return ALLF


def pairs(a):
    disk_guard()
    if not a.nev and not a.onefile:
        parts = []
        for sample, f in per_file(a, "pairs"):
            fp = os.path.join(drb.OUT, "eval", f"partb_pairs_{a.ranker}{SUF}_part_{sample}{f}.npz")
            parts.append(np.load(fp)["P"])
            os.remove(fp)
        P = np.concatenate(parts)
        np.savez_compressed(os.path.join(drb.OUT, "eval", f"partb_pairs_{a.ranker}{SUF}.npz"), P=P)
        print("own pairs", len(P), flush=True)
        return
    rows = []
    one = [(a.onefile.split(":")[0], int(a.onefile.split(":")[1]))] if a.onefile else None
    for sample, f in ([("ttbar", 1)] if a.nev else one):
        S = np.load(p("step1", sample, f, a.ranker))
        n0 = 0
        for cl, tr, ttp, _ in events(sample, f, a.nev):
            nt = len(ttp)
            t1 = helix1(tr, S["par"][n0:n0 + nt])
            nout = S["nouter"][n0:n0 + nt]
            aeta = np.abs(WO.eta_of(tr))
            for si in INNER:
                s = drb.SURF[si]
                ok, _ = WO.crossing(s, t1)
                m = (cl["surface"] == s) & (cl["tpIdx"] >= 0)
                if not m.any():
                    continue
                ci_all = np.flatnonzero(m)
                o = np.argsort(cl["tpIdx"][ci_all], kind="stable")
                ctp = cl["tpIdx"][ci_all][o]
                tt = np.flatnonzero(ok & (ttp >= 0))
                lo, hi = np.searchsorted(ctp, ttp[tt]), np.searchsorted(ctp, ttp[tt] + 1)
                n = hi - lo
                if n.sum() == 0:
                    continue
                ti = np.repeat(tt, n)
                ci = ci_all[o[np.concatenate([np.arange(x, y) for x, y in zip(lo, hi)])]]
                u, v = WO.residuals(s, cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci], t1, ti)
                d = (u / 0.05) ** 2 + np.nan_to_num((v / 0.5) ** 2, nan=1e18)
                best = {}
                for k in np.argsort(d):
                    best.setdefault(ti[k], k)
                k = np.array(list(best.values()), int)
                rows.append(np.column_stack([np.full(len(k), si), tr["pt"][ti[k]], aeta[ti[k]], u[k], v[k],
                                             nout[ti[k]], np.full(len(k), f), np.full(len(k), sample == "htt")]))
            n0 += nt
    P = np.concatenate(rows) if rows else np.zeros((0, 8))
    tail = "_dry" if a.nev else f"_part_{sample}{f}"
    np.savez_compressed(os.path.join(drb.OUT, "eval", f"partb_pairs_{a.ranker}{SUF}{tail}.npz"), P=P)
    print("own pairs", len(P), flush=True)


def window_fit(a):
    disk_guard()
    P = np.load(os.path.join(drb.OUT, "eval", f"partb_pairs_{a.ranker}{SUF}.npz"))["P"]
    trainf = [f for s_, f in drb.SPLIT["train"]]
    keep = (P[:, 7] == 0) & np.isin(P[:, 6], trainf)
    if drb.PREFIX == "rkmx":                                      # mixed assignment: the H->tautau training files too
        keep |= (P[:, 7] == 1) & np.isin(P[:, 6], [f for s_, f in drb.SPLIT["train_htt"]])
    P = P[keep]
    W = {"q_dir": Q_DIR, "eta_bin": 0.2, "pt_classes": PT_CL.tolist(), "surfaces": {}}
    summ = {}
    for si in INNER:
        name = drb.NAME[drb.SURF[si]]
        tab = np.full((3, N_ETA2, 3, 2), np.nan)
        for c in range(3):
            Q = P[(P[:, 0] == si) & (np.minimum(P[:, 5], 2) == c)]
            eb = np.minimum((Q[:, 2] / 0.2).astype(int), N_ETA2 - 1)
            pb = np.searchsorted(PT_CL, Q[:, 1], side="right")
            au, av = np.abs(Q[:, 3]), np.nan_to_num(np.abs(Q[:, 4]), nan=np.inf)
            for e in range(N_ETA2):
                for k in range(3):
                    lo = hi = e
                    m = (eb == e) & (pb == k)
                    if m.sum() < MIN_PAIRS:
                        m = eb == e                                  # pool pT
                    while m.sum() < MIN_PAIRS and (lo > 0 or hi < N_ETA2 - 1):
                        lo, hi = max(lo - 1, 0), min(hi + 1, N_ETA2 - 1)
                        m = (eb >= lo) & (eb <= hi)
                    if m.sum() >= 50:
                        # smallest-area rectangle holding 98.25 % of the own clusters, in units of the 68 % widths
                        su, sv = np.quantile(au[m], 0.68), np.quantile(av[m][np.isfinite(av[m])], 0.68)
                        fu, fv = WO.min_area_factors(au[m] / su, av[m] / sv, 0.9825)
                        tab[c, e, k] = [fu * su, fv * sv]
            if len(Q) >= 50:
                summ[f"{name}|class {c}"] = {"pairs": int(len(Q)), "u_core_um": float(drb.core(Q[:, 3]) * 1e4),
                                             "v_core_um": float(drb.core(Q[:, 4][np.isfinite(Q[:, 4])]) * 1e4),
                                             "u_98_um": float(np.quantile(au, 0.98) * 1e4),
                                             "v_98_um": float(np.quantile(av[np.isfinite(av)], 0.98) * 1e4)}
        W["surfaces"][name] = tab.tolist()
    W["summary"] = summ
    json.dump(W, open(os.path.join(drb.OUT, "eval", f"partb_windows_{a.ranker}{SUF}.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))


WOT = json.load(open(drb.WINDOWS))


def win(W, name, pt, aeta, cls):
    """Narrowed window for tracks whose step 1 used at least one outer cluster; the OT-only 98 % window of the
    occupancy study for the others (their step-1 estimate is the OT track)."""
    tab = np.array(W["surfaces"][name])
    eb = np.minimum((aeta / 0.2).astype(int), N_ETA2 - 1)
    pb = np.searchsorted(PT_CL, pt, side="right")
    w = tab[np.minimum(cls, 2), eb, pb]
    s = [k for k, v in drb.NAME.items() if v == name][0]
    wu0, wv0 = WO.window(WOT, s, pt, aeta, 0.98)
    return np.where(cls == 0, wu0, w[:, 0]), np.where(cls == 0, wv0, w[:, 1])


def cands(a):
    disk_guard()
    if not a.nev and not a.onefile:
        per_file(a, "cands")
        return
    W = json.load(open(os.path.join(drb.OUT, "eval", f"partb_windows_{a.ranker}{SUF}.json")))
    one = [(a.onefile.split(":")[0], int(a.onefile.split(":")[1]))] if a.onefile else None
    for sample, f in ([("ttbar", 1)] if a.nev else one):
        S = np.load(p("step1", sample, f, a.ranker))
        O = {k: [] for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own", "refit")}
        n0 = 0
        T = {k: [] for k in ("cross2", "nwin2", "has_own2", "own_in2")}
        for cl, tr, ttp, hit in events(sample, f, a.nev):
            nt = len(ttp)
            par = S["par"][n0:n0 + nt]
            t1 = helix1(tr, par)
            nout = S["nouter"][n0:n0 + nt].astype(int)
            aeta = np.abs(WO.eta_of(tr))
            cross2, nwin2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), np.int16)
            has_own2, own_in2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), bool)
            for si in INNER:
                s = drb.SURF[si]
                ok, rref = WO.crossing(s, t1)
                Wu, Wv = win(W, drb.NAME[s], tr["pt"], aeta, nout)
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
                uo, vo = WO.residuals(s, r, phc, z, tr, ti)                       # against the OT-only helix (fit inputs)
                dct = np.clip(cl["globalClusterCotTheta"][ci] - t1["tanL"][ti], -50, 50)
                dph = FC.wrap(cl["globalClusterPhi"][ci] - FC.dir_phi_at_r(r, t1["phi"][ti], t1["rInv"][ti]))
                own = (ttp[ti] >= 0) & (cl["tpIdx"][ci] == ttp[ti])
                own_in2[ti[own], si] = True
                od = np.lexsort((np.hypot(u / Wu[ti], v / Wv[ti]), ti))
                tio = ti[od]
                start = np.r_[0, np.flatnonzero(np.diff(tio)) + 1]
                rk = np.arange(len(tio)) - np.repeat(start, np.diff(np.r_[start, len(tio)]))
                sel = np.full(nt, -1)
                hm = (hit["layer"] == s) & hit["hitAccepted"] & (hit["selClusterIdx"] >= 0)
                sel[hit["trackIdx"][hm]] = hit["selClusterIdx"][hm]
                O["trk"].append((tio + n0).astype(np.int32))
                O["sidx"].append(np.full(len(tio), si, np.int8))
                O["rank"].append(rk.astype(np.int16))
                O["feat"].append(np.column_stack([u[od], v[od], dct[od], dph[od]]).astype(np.float32))
                O["fot"].append(np.column_stack([uo[od], vo[od]]).astype(np.float32))
                O["rz"].append(np.column_stack([r[od], z[od]]).astype(np.float32))
                O["own"].append(own[od])
                O["refit"].append(sel[tio] == ci[od])
            for k_, v_ in (("cross2", cross2), ("nwin2", nwin2), ("has_own2", has_own2), ("own_in2", own_in2)):
                T[k_].append(v_)
            n0 += nt
        out = {k: np.concatenate(v) for k, v in O.items()}
        od = np.lexsort((out["rank"], out["sidx"], out["trk"]))
        out = {k: v[od] for k, v in out.items()}
        out.update({k: np.concatenate(v) for k, v in T.items()})
        np.savez_compressed(p("cand2", sample, f, a.ranker, "_dry" if a.nev else ""), **out)
        print(sample, f, "tracks", n0, "candidates", len(out["trk"]), flush=True)


# ---------------------------------------------------------------------------------------------------- occupancy
def occ(a):
    disk_guard()
    rec = {}
    for role in ("train", "val", "test"):
        for sample, f in drb.SPLIT[role]:
            c = np.load(p("cand2", sample, f, a.ranker))
            d = np.load(drb.table_path(sample, f))
            S = np.load(p("step1", sample, f, a.ranker))
            r = {"held": np.full(len(d["truth"]), role != "train"), "aeta": np.abs(d["ids"][:, 4]),
                 "matched": d["truth"][:, 0] > 0, "nout": S["nouter"], "cross2": c["cross2"], "nwin2": c["nwin2"],
                 "has_own2": c["has_own2"], "own_in2": c["own_in2"], "cross": d["cross"], "nwin": d["nwin"]}
            for k, v in r.items():
                rec.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in rec.items()}
    L = [f"## Narrowed window after step 1 (ranker {a.ranker}): clusters per crossing, next to the OT-only 98 % window "
         "(measured, TTbar 1, 2, 3, 5, 7, 8, 9, 10)", "",
         "Every cluster of the surface inside the window, the own cluster included, for every OT track whose (step-1 or "
         "OT-only) helix crosses the surface. Containment: share of crossings of matched tracks with an own cluster on "
         "the surface that have it inside the narrowed window, on the files not used to size it (TTbar 8, 9, 10).", "",
         "| surface | \\|η\\| | crossings | narrowed: mean | 90 % | 99 % | fit in 2 / 4 / 8 / 16 slots | containment (held out) | "
         "OT-only: mean | 90 % | 99 % | fit in 2 / 4 / 8 / 16 slots |", "|" + "---|" * 12]
    res = {}
    for si in INNER:
        for ename, lo, hi in [("all", 0, 99)] + drb.ETA_BENCH:
            e = (R["aeta"] >= lo) & (R["aeta"] < hi)
            m2, m1 = R["cross2"][:, si] & e, R["cross"][:, si] & e
            if m2.sum() < 200:
                continue
            n2, n1 = R["nwin2"][m2, si], R["nwin"][m1, si]
            h = m2 & R["held"] & R["matched"] & R["has_own2"][:, si]
            fit = lambda n: " / ".join(f"{(n <= k).mean():.3f}" for k in (2, 4, 8, 16))      # noqa: E731
            L.append(f"| {drb.NAME[drb.SURF[si]]} | {ename.replace('|eta|', chr(92) + '|η' + chr(92) + '|')} | {m2.sum():,} | "
                     f"{n2.mean():.2f} | {np.quantile(n2, 0.9):.0f} | {np.quantile(n2, 0.99):.0f} | {fit(n2)} | "
                     f"{R['own_in2'][h, si].mean():.4f} ({h.sum():,}) | {n1.mean():.2f} | {np.quantile(n1, 0.9):.0f} | "
                     f"{np.quantile(n1, 0.99):.0f} | {fit(n1)} |")
            res[f"{drb.NAME[drb.SURF[si]]}|{ename}"] = {
                "crossings": int(m2.sum()), "mean": float(n2.mean()), "q90": float(np.quantile(n2, 0.9)),
                "q99": float(np.quantile(n2, 0.99)), "fit": [float((n2 <= k).mean()) for k in (1, 2, 4, 8, 16, 32)],
                "containment_held_out": float(R["own_in2"][h, si].mean()), "ot_mean": float(n1.mean()),
                "ot_q90": float(np.quantile(n1, 0.9)), "ot_q99": float(np.quantile(n1, 0.99)),
                "ot_fit": [float((n1 <= k).mean()) for k in (1, 2, 4, 8, 16, 32)]}
    L += ["", "### By step-1 class (number of outer surfaces with a cluster used in step 1), all |η|", "",
          "| surface | step-1 class | share of crossings | mean | 90 % | 99 % | fit in 2 / 4 / 8 / 16 slots | containment (held out) |",
          "|---|---|---|---|---|---|---|---|"]
    for si in INNER:
        for c in range(3):
            m2 = R["cross2"][:, si] & (np.minimum(R["nout"], 2) == c)
            if m2.sum() < 100:
                continue
            n2 = R["nwin2"][m2, si]
            h = m2 & R["held"] & R["matched"] & R["has_own2"][:, si]
            L.append(f"| {drb.NAME[drb.SURF[si]]} | {c if c < 2 else '2 or more'} | {m2.sum() / R['cross2'][:, si].sum():.3f} | "
                     f"{n2.mean():.2f} | {np.quantile(n2, 0.9):.0f} | {np.quantile(n2, 0.99):.0f} | "
                     + " / ".join(f"{(n2 <= k).mean():.3f}" for k in (2, 4, 8, 16)) + f" | {R['own_in2'][h, si].mean():.4f} |")
            res[f"{drb.NAME[drb.SURF[si]]}|class {c}"] = {"share": float(m2.sum() / R["cross2"][:, si].sum()),
                                                          "mean": float(n2.mean()), "q99": float(np.quantile(n2, 0.99))}
    open(os.path.join(drb.OUT, "eval", f"partb_occupancy_{a.ranker}{SUF}.md"), "w").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(drb.OUT, "eval", f"partb_occupancy_{a.ranker}{SUF}.json"), "w"), indent=1)
    print("\n".join(L))


# ---------------------------------------------------------------------------------------------------- step 2
def load2(sample, f, ranker, slots):
    c = dict(np.load(p("cand2", sample, f, ranker)))
    d = np.load(drb.table_path(sample, f))
    S = np.load(p("step1", sample, f, ranker))
    keep = c["rank"] < np.array([slots.get(int(s), 0) for s in range(8)])[c["sidx"]]
    for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own", "refit"):
        c[k] = c[k][keep]
    c["t_ot"] = d["ot"]
    c["t_truth"] = d["truth"]
    c["t_step"] = np.column_stack([S["par"] - d["ot"][:, fitc.OT_COL], S["nouter"], S["chi2"]]).astype(np.float32)
    return c


def feats2(c, rows=None):
    rows = np.arange(len(c["trk"])) if rows is None else rows
    trk, si, feat = c["trk"][rows], c["sidx"][rows], c["feat"][rows]
    nt = len(c["t_ot"])
    U0, V0 = np.full((nt, 8), np.nan, np.float32), np.full((nt, 8), np.nan, np.float32)
    m = c["rank"] == 0
    U0[c["trk"][m], c["sidx"][m]], V0[c["trk"][m], c["sidx"][m]] = c["feat"][m, 0], c["feat"][m, 1]
    nxt = np.full((nt, 8), -1, np.int8)
    order = INNER                                                            # chain IL1 -> IL2 -> ID1 -> ID2
    for j in range(len(order) - 2, -1, -1):
        s, sn = order[j], order[j + 1]
        nxt[:, s] = np.where(np.isfinite(U0[:, sn]), sn, nxt[:, sn])
    n = nxt[trk, si]
    ok = n >= 0
    nn = np.where(ok, n, 0)
    uo, vo = U0[trk, nn], V0[trk, nn]
    s_ = np.float32(drb.SENTINEL)
    outw = np.column_stack([np.where(ok, uo, s_), np.where(ok, vo, s_), np.where(ok, feat[:, 0] - uo, s_),
                            np.where(ok, feat[:, 1] - vo, s_), n.astype(np.float32)]).astype(np.float32)
    return np.concatenate([feat, c["t_ot"][trk], c["t_step"][trk], c["nwin2"][trk, si].astype(np.float32)[:, None], outw],
                          axis=1, dtype=np.float32)


def step2(a):
    disk_guard()
    t0 = time.time()
    slots = dict(zip(INNER, [int(x) for x in a.slots.split(",")]))
    depth, trees = int(a.ranker.split("_d")[1].split("_")[0]), int(a.ranker.split("_n")[1].rstrip("c"))
    tag = f"{a.ranker}{SUF}_slots{a.slots.replace(',', '-')}" + ("_dry" if a.short else "")
    files = drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + (drb.SPLIT["train_htt"] if drb.PREFIX == "rkmx" else [])
    models, info = {}, {"slots": {drb.NAME[drb.SURF[s]]: n for s, n in slots.items()}, "surfaces": {}}
    for si in INNER:
        X, Y = [], []
        for sample, f in files:
            c = load2(sample, f, a.ranker, slots)
            k = (c["t_truth"][c["trk"], 0] > 0) & (c["sidx"] == si)
            if k.sum() * len(files) > rank.MAX_ROWS:                  # thin a full surface at random
                k &= np.random.default_rng(si + 10 * f).random(len(k)) < rank.MAX_ROWS / (k.sum() * len(files))
            k = np.flatnonzero(k)
            X.append(feats2(c, k))
            Y.append(c["own"][k])
        x, y = np.concatenate(X), np.concatenate(Y).astype(np.float32)
        dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
        del x, X
        var = a.ranker.split("_", 1)[1].split("_d")[0]
        seed = int(var.split("s")[-1]) if var.startswith("out") and var[3:4] == "s" else 1
        par = {"tree_method": "hist", "max_depth": depth, "eta": 0.3 if trees <= 50 else 0.1, "nthread": 3,
               "max_bin": 256, "min_child_weight": 20, "subsample": 0.8, "objective": "binary:logistic", "seed": seed}
        bst = xgb.train(par, dm, 5 if a.short else trees)
        bst.save_model(os.path.join(drb.OUT, "models", f"step2_{tag}_{drb.NAME[drb.SURF[si]]}.ubj"))
        df = bst.trees_to_dataframe()
        info["surfaces"][drb.NAME[drb.SURF[si]]] = {"n_train": int(len(y)), "own_share": float(y.mean()),
                                                    "split_nodes": int((df.Feature != "Leaf").sum())}
        models[si] = bst
        del dm
    # Part C fit over all surfaces (the same coefficient sets as Part C)
    LEAN = os.environ.get("DRB_STEP2_FULL") != "1"
    F = None if LEAN else fitc.LinFit().fit(fitc.load_role(drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + drb.SPLIT["train_htt"], []))
    tf = drb.SPLIT["val"] if a.short else drb.SPLIT[a.on]
    if a.on != "test" and not a.short:
        tag += "_" + a.on
    D = fitc.load_role(tf, [a.ranker])
    B = {k: D[f"{a.ranker}|{k}"].copy() for k in "UVRO"}
    B2 = {k: D[f"{a.ranker}|2|{k}"].copy() for k in "UVRO"}
    s1, s2 = D[a.ranker + "|s1"].copy(), D[a.ranker + "|s2"].copy()
    rates = {"base": [], "aeta": [], "top1": [], "top2": [], "refit": [], "inwin": []}
    BZ, BZ2 = np.full(B["U"].shape, np.nan), np.full(B["U"].shape, np.nan)       # z of the chosen clusters
    off = 0
    for sample, f in tf:
        c = load2(sample, f, a.ranker, slots)
        nt = len(c["t_ot"])
        score = np.zeros(len(c["trk"]), np.float32)
        for si in INNER:
            k = np.flatnonzero(c["sidx"] == si)
            if len(k):
                score[k] = models[si].inplace_predict(feats2(c, k))
        cc = {"trk": c["trk"], "sidx": c["sidx"], "t_ot": c["t_ot"]}
        i1, i2, q1, q2 = rank.top2(cc, score)
        sl = slice(off, off + nt)
        for idx, T, q, Q in ((i1, B, q1, s1), (i2, B2, q2, s2)):
            okc = idx >= 0
            j = np.maximum(idx, 0)
            for si in INNER:
                T["U"][sl, si] = np.where(okc[:, si], c["fot"][j[:, si], 0], np.nan)
                T["V"][sl, si] = np.where(okc[:, si], c["fot"][j[:, si], 1], np.nan)
                T["R"][sl, si] = np.where(okc[:, si], c["rz"][j[:, si], 0], np.nan)
                T["O"][sl, si] = okc[:, si] & c["own"][j[:, si]]
                Q[sl, si] = q[:, si]
        for idx, Zt in ((i1, BZ), (i2, BZ2)):
            for si in INNER:
                Zt[sl, si] = np.where(idx[:, si] >= 0, c["rz"][np.maximum(idx[:, si], 0), 1], np.nan)
        c1 = rank.load_file(sample, f)
        s_ = np.load(os.path.join(drb.OUT, "eval", f"sel_{a.ranker}_{sample}_f{f:02d}.npz"))
        for idx, Zt in ((s_["i1"], BZ), (s_["i2"], BZ2)):
            for si in OUTER:
                Zt[sl, si] = np.where(idx[:, si] >= 0, c1["rz"][np.maximum(idx[:, si], 0), 1], np.nan)
        del c1
        d = np.load(drb.table_path(sample, f))
        own_any = np.zeros((nt, 8), bool)
        own_any[c["trk"][c["own"]], c["sidx"][c["own"]]] = True
        rates["base"].append((d["truth"][:, 0] > 0)[:, None] & d["cross"] & d["has_own"])
        rates["aeta"].append(np.abs(d["ids"][:, 4]))
        rates["top1"].append(B["O"][sl].copy())
        rates["top2"].append(B["O"][sl] | B2["O"][sl])
        rates["refit"].append(d["refit_sel"] == 1)
        rates["inwin"].append(own_any)
        off += nt
    for k in "UVRO":
        D[f"B|{k}"], D[f"B|2|{k}"] = B[k], B2[k]
    D["B|s1"], D["B|s2"] = s1, s2
    np.savez_compressed(os.path.join(drb.OUT, "eval", f"partb_choice_{tag}.npz"), s1=s1, s2=s2, Z=BZ, Z2=BZ2,
                        **{k: B[k] for k in "UVRO"}, **{"2" + k: B2[k] for k in "UVRO"})
    if LEAN:
        json.dump({"ranker": info, "seconds": round(time.time() - t0, 1)}, open(os.path.join(drb.OUT, "eval", f"partb_step2info_{tag}.json"), "w"), indent=1)
        print("step-2 forests: split nodes", {k: v["split_nodes"] for k, v in info["surfaces"].items()}, "| seconds", round(time.time() - t0, 1), flush=True)
        return
    R = {k: np.concatenate(v) for k, v in rates.items()}
    rate_tab = {}
    for si in (0, 1, 4, 5):
        for ename, lo, hi in [("all", 0, 99)] + drb.ETA_BENCH:
            m = R["base"][:, si] & (R["aeta"] >= lo) & (R["aeta"] < hi)
            if m.sum() >= 200:
                rate_tab[f"{drb.NAME[drb.SURF[si]]}|{ename}"] = {
                    "n": int(m.sum()), "own_in_step2_slots": float(R["inwin"][m, si].mean()),
                    "top1": float(R["top1"][m, si].mean()), "top2": float(R["top2"][m, si].mean()),
                    "refit": float(R["refit"][m, si].mean())}
    est, inf, prs = {"OT track": D["ot"].copy(), "seedlessRefit": D["refit"][:, :5].copy()}, {}, []
    for nm, name in (("Part C (one stage)", a.ranker), ("two-step", "B")):
        for nvar, N in ((0, 1), (3, 8)):
            d2, O, chi2, nc = fitc.combos(F, D, name, nvar, THR)
            key = f"{nm}, N = {N}"
            est[key] = D["ot"] + d2
            inf[key] = fitc.own_rates(D, O, nc // 2) | {"coords_mean": float(nc.mean())}
        d2, O, cost, nc = fitc.combos_skip(F, D, name, THR, PRICE)
        key = f"{nm}, 9 combinations with leave-out"
        est[key] = D["ot"] + d2
        inf[key] = fitc.own_rates(D, O, nc // 2) | {"coords_mean": float(nc.mean())}
    for k in ("N = 1", "N = 8", "9 combinations with leave-out"):
        prs.append((f"two-step, {k}", f"Part C (one stage), {k}"))
    res = fitc.evaluate(D, est, 3 if a.short else 200, pairs=prs)
    info["seconds"] = round(time.time() - t0, 1)
    json.dump({"results": res, "info": inf, "rates": rate_tab, "ranker": info},
              open(os.path.join(drb.OUT, "eval", f"partb_results_{tag}.json"), "w"), indent=1)
    hf, pr, dk = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
    print("step-2 forests: split nodes", {k: v["split_nodes"] for k, v in info["surfaces"].items()})
    for n in est:
        o, z = res["d0"][n], res["z0"][n]
        x = o[hf]
        vs = f" | vs Part C: d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f}, z0 {z[pr]['core_minus_vs']:+.1f}±{z[pr]['core_minus_vs_err']:.1f}" if "vs" in x else ""
        print(f"{n:50s} b/c d0 {x['core']:6.1f}±{x['core_err']:4.1f}  displ {o[dk]['core']:6.0f}±{o[dk]['core_err']:3.0f}  "
              f"prompt z0 {z[pr]['core']:6.1f}±{z[pr]['core_err']:4.1f} | own IL1 {inf.get(n, {}).get('own_on_IL1', float('nan')):.3f}{vs}")
    for k, v in rate_tab.items():
        if k.startswith(("IL1", "IL2")):
            print(k, v)
    print("seconds", info["seconds"], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["step1", "pairs", "window", "cands", "occ", "step2"])
    ap.add_argument("--ranker", default="rk_out_d4_n50")
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--slots", default="8,4,8,4")
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--on", default="test", choices=["test", "val", "test_htt", "val_htt"])
    ap.add_argument("--s1", default="reg", choices=["reg", "gbl"], help="step-1 fit: regression-fitted or broken-line tables")
    ap.add_argument("--onefile", default="", help="SCENARIO COPY: sample:fnum, one file in this process")
    a = ap.parse_args()
    global SUF
    SUF = "_g" if a.s1 == "gbl" else ""
    if SUF and os.environ.get("DRB_DISC_BITS") == "1":
        SUF = "_gz"
    {"step1": step1, "pairs": pairs, "window": window_fit, "cands": cands, "occ": occ, "step2": step2}[a.cmd](a)


if __name__ == "__main__":
    main()
