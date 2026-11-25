"""A second step-2 (inner-surface) ranker trained on displaced tracks, 2026-11-24 (the physicist's go of 2026-11-24).

It runs beside the prompt step-2 ranker on the SAME fetched candidates (the cand2 tables of the prompt chain: same
step-1 fit, same projection, same window, same slots 8/4/8/4) and sees the same inputs (partb.feats2: the cluster's
differences, the OT track, the step-1 fit, the window count, the next-surface differences). Its top choice per inner
surface (or empty, below its own score threshold) is ONE more candidate combination for the final choice
(pricecond.choose_general). Truth enters only as labels (own cluster), classes and evaluation.
Plan (pre-declared): doc-archive/br-gbl/DISPLACED_RANKER_PLAN.md.

  DRB_SPLIT=mixed python -B dranker.py look   --ranker R                      # training files: classes, candidates
  DRB_SPLIT=mixed python -B dranker.py train  --ranker R --depth D --trees N --seed S   # training files; val log-loss
  DRB_SPLIT=mixed python -B dranker.py select --ranker R --depth D --trees N  # trial choice by validation log-loss
  DRB_SPLIT=mixed python -B dranker.py cand   --ranker R --size dDnN --set val|test   # the candidate fits, per t_d
  DRB_SPLIT=mixed python -B dranker.py tune   --ranker R --size dDnN          # validation only: frozen picks
  DRB_SPLIT=mixed python -B dranker.py test   --ranker R --size dDnN          # test files, once, frozen picks
  DRB_SPLIT=mixed python -B dranker.py report --ranker R --size dDnN          # tables and verdicts from the JSONs
Outputs: /Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/{models,eval}/dr_*.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import drb
import partb
import rank
from build_table import disk_guard
from check_slots import classes
from partb import INNER, THR
from pricecond import (DI, EV, HF, PHI, PR, SETS, SLOTS, SUF, choose_general, evaluate, extras, heavy_lane_free,
                       load_combos, part, rows_for)

partb.SUF = SUF        # the reported broken-line chain's files (cand2_*_g, step1_*_g) for partb.load2; without this
                        # load2 reads the regression-fitted step-1 chain (found 2026-11-25; see TRAINING_STUDY.md)
MOD = os.path.join(drb.OUT, "models")
SLOTD = dict(zip(INNER, [int(x) for x in SLOTS.split("-")]))
PLAN = os.path.join(drb.DOC, "DISPLACED_RANKER_PLAN.md")
TD = [0.1, 0.2, 0.3, 0.5, 0.7]                     # the displaced ranker's own score thresholds (inner surfaces)
PD = [0.0, 4.0, 9.21, 16.0, 30.0, 50.0, 100.0]     # the displaced candidate's own price per surface left empty
SEEDS = (1, 2, 3)
SURFN = {si: drb.NAME[drb.SURF[si]] for si in INNER}


def dclass(truth):
    """The displaced ranker's training class: matched, production radius > 1 mm, NOT a b/c-hadron daughter."""
    r = np.nan_to_num(truth[:, 9], nan=0.0)
    return (truth[:, 0] > 0) & (r > 0.1) & ~(truth[:, 8] > 0)


def tag_of(R, depth, trees, seed=None):
    return f"dr_{R}{SUF}_slots{SLOTS}_d{depth}n{trees}" + ("" if seed is None else f"s{seed}")


def size_of(s):
    d, n = s[1:].split("n")
    return int(d), int(n)


# ---------------------------------------------------------------------------------------------------- training look
def look(a):
    """TRAINING files only: class composition, own clusters, candidates (truth for labels and classes only)."""
    R = a.ranker
    files = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
    acc = {}
    for sample, f in files:
        c = partb.load2(sample, f, R, SLOTD)
        tru = c["t_truth"]
        cl = classes(tru)
        cl["displaced, not b/c (the training class)"] = dclass(tru)
        cl["b/c daughters with production radius > 1 mm"] = cl[HF] & cl[DI]
        own_slot = np.zeros((len(tru), 8), bool)
        own_slot[c["trk"][c["own"]], c["sidx"][c["own"]]] = True
        ncand = np.zeros((len(tru), 8), np.int32)
        np.add.at(ncand, (c["trk"], c["sidx"]), 1)
        d = np.load(drb.table_path(sample, f))
        hown = d["has_own"] & d["cross"]
        r = np.nan_to_num(tru[:, 9], nan=0.0)
        for cn, m in cl.items():
            A = acc.setdefault(f"{sample}|{cn}", {"n": 0, "own_IL1": 0, "own_IL1_in_slots": 0, "cand_IL1": 0, "cand_inner": 0,
                                                  "no_own_inner": 0, "r_1_5mm": 0, "r_5_20mm": 0, "r_2_5cm": 0, "r_gt_5cm": 0})
            A["n"] += int(m.sum())
            A["own_IL1"] += int(hown[m, 0].sum())
            A["own_IL1_in_slots"] += int(own_slot[m, 0].sum())
            A["cand_IL1"] += int(ncand[m, 0].sum())
            A["cand_inner"] += int(ncand[m][:, INNER].sum())
            A["no_own_inner"] += int((~hown[m][:, INNER].any(1)).sum())
            for k, lo, hi in (("r_1_5mm", 0.1, 0.5), ("r_5_20mm", 0.5, 2.0), ("r_2_5cm", 2.0, 5.0), ("r_gt_5cm", 5.0, 1e9)):
                A[k] += int((m & (r > lo) & (r <= hi)).sum())
        del c, d
    out = {}
    for k, A in acc.items():
        n = max(A["n"], 1)
        out[k] = {"n": A["n"], "own_IL1_share": A["own_IL1"] / n, "own_IL1_in_slots_share": A["own_IL1_in_slots"] / n,
                  "candidates_IL1_per_track": A["cand_IL1"] / n, "candidates_inner_per_track": A["cand_inner"] / n,
                  "no_own_inner_cluster_share": A["no_own_inner"] / n,
                  **{f"share_{x}": A[x] / n for x in ("r_1_5mm", "r_5_20mm", "r_2_5cm", "r_gt_5cm")}}
    json.dump(out, open(os.path.join(EV, f"dr_look_{R}{SUF}.json"), "w"), indent=1)
    for k, v in out.items():
        print(f"{k:60s} " + " ".join(f"{x} {y:.3f}" if isinstance(y, float) else f"{x} {y}" for x, y in v.items()))


# ---------------------------------------------------------------------------------------------------- training
def rows(c, si, which):
    """Candidate positions of surface si for the tracks of a class ('disp' = the training class)."""
    tru = c["t_truth"]
    m = dclass(tru) if which == "disp" else (tru[:, 0] > 0)
    return np.flatnonzero(m[c["trk"]] & (c["sidx"] == si))


def logloss(p, y):
    p = np.clip(p.astype(np.float64), 1e-7, 1 - 1e-7)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).sum())


def train(a):
    import xgboost as xgb
    R, D_, N_, S_ = a.ranker, a.depth, a.trees, a.seed
    tag = tag_of(R, D_, N_, S_)
    t0 = time.time()
    files = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
    vfiles = drb.SPLIT["val"] + drb.SPLIT["val_htt"]
    info = {"ranker": R, "depth": D_, "trees": N_, "seed": S_, "surfaces": {}, "written": None}
    prompt = {}
    for si in INNER:
        b = xgb.Booster(model_file=os.path.join(MOD, f"step2_{R}{SUF}_slots{SLOTS}_{SURFN[si]}.ubj"))
        b.set_param({"nthread": 3})
        prompt[si] = b
    tot = {"val_logloss_displaced": 0.0, "val_logloss_prompt_ranker": 0.0, "val_rows": 0}
    for si in INNER:
        X, Y = [], []
        for sample, f in files:
            c = partb.load2(sample, f, R, SLOTD)
            k = rows(c, si, "disp")
            if len(k) * len(files) > rank.MAX_ROWS:                 # thin as partb.step2 does (not reached here)
                k = k[np.random.default_rng(si + 10 * f).random(len(k)) < rank.MAX_ROWS / (len(k) * len(files))]
            X.append(partb.feats2(c, k))
            Y.append(c["own"][k])
            del c
        x, y = np.concatenate(X), np.concatenate(Y).astype(np.float32)
        del X
        dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
        n_train, own_share = int(len(y)), float(y.mean())
        del x
        par = {"tree_method": "hist", "max_depth": D_, "eta": 0.3 if N_ <= 50 else 0.1, "nthread": 3, "max_bin": 256,
               "min_child_weight": 20, "subsample": 0.8, "objective": "binary:logistic", "seed": S_}
        bst = xgb.train(par, dm, N_)
        del dm
        bst.save_model(os.path.join(MOD, f"{tag}_{SURFN[si]}.ubj"))
        df = bst.trees_to_dataframe()
        # validation (TTbar 8 + H->tautau 4): log-loss on the training class's candidates; top-1 own rate
        ll, llp, nv, top_d, top_p, nown = 0.0, 0.0, 0, 0, 0, 0
        for sample, f in vfiles:
            c = partb.load2(sample, f, R, SLOTD)
            k = rows(c, si, "disp")
            if len(k):
                xv = partb.feats2(c, k)
                yv = c["own"][k].astype(np.float64)
                pd_, pp_ = bst.inplace_predict(xv), prompt[si].inplace_predict(xv)
                if not np.isfinite(pd_).all():
                    raise SystemExit("training failed: non-finite validation prediction")
                ll += logloss(pd_, yv)
                llp += logloss(pp_, yv)
                nv += len(k)
                # top-1 own share among class tracks with an own cluster in this surface's slots
                for p_, nm in ((pd_, "d"), (pp_, "p")):
                    sc = np.full(len(c["trk"]), -1.0, np.float32)
                    sc[k] = p_
                    i1, _, _, _ = rank.top2({"trk": c["trk"], "sidx": c["sidx"], "t_ot": c["t_ot"]}, sc)
                    has = np.zeros(len(c["t_ot"]), bool)
                    has[c["trk"][k][c["own"][k]]] = True
                    j = i1[:, si]
                    ok = has & (j >= 0)
                    hit = int(c["own"][j[ok]].sum())
                    if nm == "d":
                        top_d += hit
                        nown += int(has.sum())
                    else:
                        top_p += hit
            del c
        info["surfaces"][SURFN[si]] = {"n_train": n_train, "own_share": own_share, "split_nodes": int((df.Feature != "Leaf").sum()),
                                       "val_rows": nv, "val_logloss_displaced": ll / max(nv, 1), "val_logloss_prompt_ranker": llp / max(nv, 1),
                                       "val_top1_own_displaced": top_d / max(nown, 1), "val_top1_own_prompt_ranker": top_p / max(nown, 1),
                                       "val_tracks_with_own_in_slots": nown}
        tot["val_logloss_displaced"] += ll
        tot["val_logloss_prompt_ranker"] += llp
        tot["val_rows"] += nv
        print(SURFN[si], info["surfaces"][SURFN[si]], flush=True)
    info["val_logloss_displaced"] = tot["val_logloss_displaced"] / tot["val_rows"]
    info["val_logloss_prompt_ranker"] = tot["val_logloss_prompt_ranker"] / tot["val_rows"]
    info["seconds"] = round(time.time() - t0, 1)
    info["written"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    json.dump(info, open(os.path.join(EV, f"{tag}_train.json"), "w"), indent=1)
    print("pooled validation log-loss: displaced ranker", round(info["val_logloss_displaced"], 5), "prompt ranker",
          round(info["val_logloss_prompt_ranker"], 5), "seconds", info["seconds"], flush=True)


def select(a):
    """The plan's trial rule: a trial is discarded if it failed or if its pooled validation log-loss is more than
    1 % above the median of its configuration's trials; the trial with the lowest validation log-loss is deployed."""
    R = a.ranker
    T = {}
    for s in SEEDS:
        fn = os.path.join(EV, f"{tag_of(R, a.depth, a.trees, s)}_train.json")
        T[s] = json.load(open(fn)) if os.path.exists(fn) else None
    ll = {s: t["val_logloss_displaced"] for s, t in T.items() if t is not None and np.isfinite(t["val_logloss_displaced"])}
    med = float(np.median(list(ll.values())))
    kept = {s: v for s, v in ll.items() if v <= 1.01 * med}
    best = min(kept, key=lambda s: (kept[s], s))
    out = {"ranker": R, "depth": a.depth, "trees": a.trees, "trials": {str(s): (None if t is None else t["val_logloss_displaced"]) for s, t in T.items()},
           "median": med, "discarded": [s for s in T if s not in kept], "deployed_seed": best,
           "prompt_ranker_val_logloss": next(t["val_logloss_prompt_ranker"] for t in T.values() if t is not None),
           "split_nodes": T[best]["surfaces"] and {k: v["split_nodes"] for k, v in T[best]["surfaces"].items()},
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"{tag_of(R, a.depth, a.trees)}_deployed.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------------- candidates
def build_MT(files):
    """The fit model and the fixed broken-line ladder-bit tables (as fu4.build, without the regression fit)."""
    import fu2
    from fu2b import PT4
    from fu2c import SPLIT_R, with_code
    from fu3 import FullTable
    tr = fu2.load(files)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])] for s in range(4)])
    T = FullTable(PT4, M, rmed, True)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}, tr["truth|R"][mt],
                    tr["truth|Z"][mt])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    return M, T


def dchoice(R, size, files, seed):
    """The displaced ranker's top choice per inner surface on the prompt chain's candidates, for the given files:
    U, V (against the OT-only helix, the fit inputs), R, Z, own, score; and the ids for the alignment check."""
    import xgboost as xgb
    depth, trees = size_of(size)
    tag = tag_of(R, depth, trees, seed)
    mods = {}
    for si in INNER:
        b = xgb.Booster(model_file=os.path.join(MOD, f"{tag}_{SURFN[si]}.ubj"))
        b.set_param({"nthread": 3})
        mods[si] = b
    parts = []
    for sample, f in files:
        c = partb.load2(sample, f, R, SLOTD)
        nt = len(c["t_ot"])
        score = np.full(len(c["trk"]), -1.0, np.float32)
        for si in INNER:
            k = np.flatnonzero(c["sidx"] == si)
            if len(k):
                score[k] = mods[si].inplace_predict(partb.feats2(c, k))
        i1, _, q1, _ = rank.top2({"trk": c["trk"], "sidx": c["sidx"], "t_ot": c["t_ot"]}, score)
        o = {k: np.full((nt, 8), np.nan) for k in ("U", "V", "R", "Z", "q")}
        o["O"] = np.zeros((nt, 8), bool)
        for si in INNER:
            ok = i1[:, si] >= 0
            j = np.maximum(i1[:, si], 0)
            o["U"][:, si] = np.where(ok, c["fot"][j, 0], np.nan)
            o["V"][:, si] = np.where(ok, c["fot"][j, 1], np.nan)
            o["R"][:, si] = np.where(ok, c["rz"][j, 0], np.nan)
            o["Z"][:, si] = np.where(ok, c["rz"][j, 1], np.nan)
            o["O"][:, si] = ok & c["own"][j]
            o["q"][:, si] = np.where(ok, q1[:, si], np.nan)
        d = np.load(drb.table_path(sample, f))
        o["ids"] = d["ids"][:, :3].astype(np.int32)
        parts.append(o)
        del c, d
    return {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}


def cand(a):
    """The displaced candidate combination on the combined set (TTbar first, then H->tautau, as pcond_combos), one
    fit per threshold t_d: outer surfaces = the top choice's (step 1, threshold 0.1); every inner surface = the
    displaced ranker's top choice if its score >= t_d, else empty. Surfaces left empty = inner surfaces on which the
    prompt top choice (threshold 0.1) has a cluster and the displaced candidate has none."""
    from fu2c import with_code
    from fu4 import cat
    from pricecond import get_set
    R, size = a.ranker, a.size
    dep = json.load(open(os.path.join(EV, f"{tag_of(R, *size_of(size))}_deployed.json")))
    seed = int(dep["deployed_seed"])
    M, T = build_MT(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    roles = [role for _, role in SETS[a.set]]
    Dt = [get_set(R, role) for role in roles]
    Dc = cat(Dt[0], Dt[1])
    del Dt
    files = [f for role in roles for f in drb.SPLIT[role]]
    X = dchoice(R, size, files, seed)
    assert np.array_equal(X["ids"], Dc["ids"][:, :3].astype(np.int32)), "displaced choice and tables are not aligned"
    Zc = np.load(os.path.join(EV, f"pcond_combos_{R}{SUF}_{a.set}.npz"))
    assert np.array_equal(Zc["ids"][:, :3].astype(np.int32), X["ids"]), "displaced choice and the nine combinations are not aligned"
    estfn = lambda U, V, R_, Z: M.estimate(with_code(Dc, R_, Z), U, V, R_, Z, table=T)        # noqa: E731
    U1, V1, R1, Z1, O1 = (Dc[f"B|{k}"].copy() for k in "UVRZO")
    base = ~(Dc["B|s1"] >= THR)
    for A_ in (U1, V1, R1, Z1):
        A_[base] = np.nan
    O1[base] = False
    out = {"ids": X["ids"], "q": X["q"].astype(np.float32), "dO": X["O"], "seed": seed, "td": np.array(TD)}
    top_inner = np.isfinite(U1[:, INNER])
    for i, td in enumerate(TD):
        U, V, R_, Z, O = U1.copy(), V1.copy(), R1.copy(), Z1.copy(), O1.copy()
        for si in INNER:
            keep = X["q"][:, si] >= td
            U[:, si] = np.where(keep, X["U"][:, si], np.nan)
            V[:, si] = np.where(keep, X["V"][:, si], np.nan)
            R_[:, si] = np.where(keep, X["R"][:, si], np.nan)
            Z[:, si] = np.where(keep, X["Z"][:, si], np.nan)
            O[:, si] = keep & X["O"][:, si]
        d, chi2, nc = estfn(U, V, R_, Z)
        used = np.isfinite(U)
        same = np.all((used[:, INNER] == top_inner) & ((~used[:, INNER]) | (U[:, INNER] == U1[:, INNER])), axis=1)
        t = f"t{i}"
        out[t + "_d"], out[t + "_chi2"], out[t + "_O"], out[t + "_used"] = d, np.where(np.isfinite(chi2), chi2, 0.0), O, used
        out[t + "_nskip"] = (top_inner & ~used[:, INNER]).sum(1).astype(np.int8)
        out[t + "_same"] = same
        print(f"t_d {td}: same as the top choice {same.mean():.3f}, mean surfaces left empty {out[t + '_nskip'].mean():.3f}", flush=True)
    np.savez_compressed(os.path.join(EV, f"dr_cand_{R}{SUF}_{size}_{a.set}.npz"), **out)
    print("cand", R, size, a.set, "seed", seed, "tracks", len(X["ids"]), flush=True)


def load_dcand(R, size, set_):
    Z = dict(np.load(os.path.join(EV, f"dr_cand_{R}{SUF}_{size}_{set_}.npz")))
    out = []
    for i, td in enumerate(Z["td"]):
        t = f"t{i}"
        out.append({"d": Z[t + "_d"], "chi2": Z[t + "_chi2"], "O": Z[t + "_O"], "used": Z[t + "_used"],
                    "nskip": Z[t + "_nskip"].astype(np.float64), "nc": 2 * Z[t + "_used"].sum(1), "same": Z[t + "_same"], "td": float(td)})
    return Z["ids"], out


# ---------------------------------------------------------------------------------------------------- the four chains
def with_price(dc, pd_):
    """The displaced candidate with its own price per surface left empty: cost = chi2 + pd x nskip, written as an
    offset on top of the common price (choose_general adds price x nskip to every candidate)."""
    c = dict(dc)
    c["offset"] = (pd_ - PHI) * dc["nskip"]
    return c


def chains(cands, dc=None, pd_=PHI):
    """chain 1: top choice; chain 2: inner 3 x 3 at price 100; chain 3: 3 x 3 + the displaced candidate; chain 4: the
    top choice + the displaced candidate. The same rule throughout: lowest chi2 + price x (surfaces left empty)."""
    out = {"chain 1": choose_general(cands[:1], 0.0), "chain 2": choose_general(cands, PHI)}
    if dc is not None:
        x = with_price(dc, pd_)
        out["chain 3"] = choose_general(cands + [x], PHI)
        out["chain 4"] = choose_general(cands[:1] + [x], PHI)
    return out


def win_shares(D, k, idx):
    cl = classes(D["truth"])
    cl["displaced, not b/c"] = dclass(D["truth"])
    return {cn: float((k[m] == idx).mean()) for cn, m in cl.items()}


def more_extras(D, kept):
    """Own IL1 top choice replaced by another cluster (not left empty) and own IL1 top choice not kept at all."""
    k, d, chi2, nc, O, used = kept
    m = D["truth"][:, 0] > 0
    a_ = m & D["has_own"][:, 0]
    offered = np.isfinite(D["B|U"][:, 0]) & (D["B|s1"][:, 0] >= THR)
    own_top = a_ & D["B|O"][:, 0] & offered
    return {"own_top_choice_replaced_IL1": float((used[own_top, 0] & ~O[own_top, 0]).mean()),
            "own_top_choice_not_kept_IL1": float((~O[own_top, 0]).mean())}


def evaluate_x(D, est, refs, nboot):
    """pricecond.evaluate plus one extra line: the d0 core of the training class (displaced, not b/c), with the same
    event-bootstrap draws."""
    import fitc
    from pricecond import draws_of
    out = evaluate(D, est, refs=refs, nboot=nboot)
    m = dclass(D["truth"])
    names = list(est)
    Rm = (np.column_stack([est[n][:, 0] - D["truth"][:, fitc.TR_COL[0]] for n in names]) * 1e4).astype(np.float32)
    c, w = fitc.widths(Rm[m])
    Bs = [fitc.widths(Rm[d][m[d]]) for d in draws_of(D, nboot)]
    C = np.array([b[0] for b in Bs])
    for i, n in enumerate(names):
        o = {"n": int(m.sum()), "core": float(c[i]), "core_err": float(np.nanstd(C[:, i])), "w95": float(w[i])}
        for r in refs:
            if r in names and r != n:
                k = names.index(r)
                o[f"vs {r}"] = {"core": float(c[i] - c[k]), "core_err": float(np.nanstd(C[:, i] - C[:, k]))}
        out[n]["displaced_not_bc_d0"] = o
    return out


def tune(a):
    assert os.path.exists(PLAN), "the plan must be written before tuning"
    R, size = a.ranker, a.size
    D, cands, _, _, n1 = load_combos(R, "val")
    ids, dcs = load_dcand(R, size, "val")
    assert np.array_equal(ids, D["ids"][:, :3].astype(np.int32)), "not aligned"
    # sanity: a displaced candidate identical to the top choice changes nothing (ties go to the earlier candidate)
    cp = dict(cands[0])
    k0, k1 = choose_general(cands, PHI), choose_general(cands + [cp], PHI)
    assert np.array_equal(k0[1], k1[1]) and (k1[0] < 9).all()
    est = {"seedlessRefit": D["refit"][:, :2]}
    SL = rows_for(D, n1)
    res = {lab: {"extras": {}, "wins": {}} for lab in SL}

    def keep(nm, kk):                    # estimates (d0, z0) kept; rates and win shares computed at once
        est[nm] = (D["ot"] + kk[1])[:, :2]
        for lab, sl in SL.items():
            Ds = part(D, sl)
            res[lab]["extras"][nm] = extras(Ds, tuple(x[sl] for x in kk))
            if nm.startswith(("chain 3", "chain 4")):
                res[lab]["wins"][nm] = win_shares(Ds, kk[0][sl], 9 if nm.startswith("chain 3") else 1)

    for n, kk in chains(cands).items():
        keep(n, kk)
    for dc in dcs:
        for pd_ in PD:
            for n, kk in chains(cands, dc, pd_).items():
                if n in ("chain 3", "chain 4"):
                    keep(f"{n} t{dc['td']:g} P{pd_:g}", kk)
    for lab, sl in SL.items():
        Ds = part(D, sl)
        res[lab]["widths"] = evaluate_x(Ds, {n: e[sl] for n, e in est.items()}, refs=("chain 1", "chain 2"), nboot=a.nboot)
    W = res["combined"]["widths"]
    picks = {}
    for ch, ref in (("chain 3", "chain 2"), ("chain 4", "chain 1")):
        names = [n for n in W if n.startswith(ch + " ")]
        adm = [n for n in names if W[n]["prompt_z0"][f"vs {ref}"]["core"] <= 0.3 and W[n]["bc_d0"][f"vs {ref}"]["core"] <= 0.3]
        # pick: the smallest displaced d0 core; ties to the larger own price, then the larger threshold
        key = lambda n: (W[n]["displaced_d0"]["core"], -float(n.rsplit(" P", 1)[1]), -float(n.split(" t")[1].split(" ")[0]))  # noqa: E731
        best = min(adm, key=key) if adm else None
        picks[ch] = {"pick": best, "reference": ref, "admissible": adm, "n_grid": len(names)}
    out = {"ranker": R, "size": size, "picks": picks, "results": res, "grid": {"td": [dc["td"] for dc in dcs], "pd": PD},
           "seed": int(np.load(os.path.join(EV, f"dr_cand_{R}{SUF}_{size}_val.npz"))["seed"]),
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"dr_tune_{R}{SUF}_{size}.json"), "w"), indent=1)
    print("#####", R, size, "validation (combined TTbar 8 + H->tautau 4)")
    for n in est:
        w = W[n]
        ex = res["combined"]["extras"].get(n, {})
        ref = "chain 2" if n.startswith("chain 3") else "chain 1"
        s = ""
        if f"vs {ref}" in w["prompt_z0"]:
            s = (f" | vs {ref}: z0 {w['prompt_z0'][f'vs {ref}']['core']:+.1f}±{w['prompt_z0'][f'vs {ref}']['core_err']:.1f} "
                 f"bc {w['bc_d0'][f'vs {ref}']['core']:+.1f}±{w['bc_d0'][f'vs {ref}']['core_err']:.1f} "
                 f"displ {w['displaced_d0'][f'vs {ref}']['core']:+.0f}±{w['displaced_d0'][f'vs {ref}']['core_err']:.0f}")
        wn = res["combined"]["wins"].get(n)
        wtxt = f" | wins prompt {wn[PR]:.3f} bc {wn[HF]:.3f} displ {wn[DI]:.3f}" if wn else ""
        e = f" | own {ex['own_kept_IL1']:.3f} left out {ex['wrong_offer_left_empty_IL1']:.3f} dropped {ex['own_top_choice_dropped_IL1']:.4f} chi2tail {ex['chi2_tail_share_p_below_0.01']:.3f}" if ex else ""
        print(f"  {n:24s} bc {w['bc_d0']['core']:5.1f} z0 {w['prompt_z0']['core']:6.1f} ({w['prompt_z0']['w95']:5.0f}) displ {w['displaced_d0']['core']:5.0f} "
              f"pd0 {w['prompt_d0']['core']:5.1f}{e}{wtxt}{s}")
    print("picks:", json.dumps({k: (v["pick"], len(v["admissible"])) for k, v in picks.items()}))


def parse(nm):
    return float(nm.split(" t")[1].split(" ")[0]), float(nm.rsplit(" P", 1)[1])


# ---------------------------------------------------------------------------------------------------- test (once)
def test(a):
    R, size = a.ranker, a.size
    Tn = json.load(open(os.path.join(EV, f"dr_tune_{R}{SUF}_{size}.json")))
    D, cands, _, _, n1 = load_combos(R, "test")
    ids, dcs = load_dcand(R, size, "test")
    assert np.array_equal(ids, D["ids"][:, :3].astype(np.int32)), "not aligned"
    kept = chains(cands)
    lines = {}
    for ch in ("chain 3", "chain 4"):
        nm = Tn["picks"][ch]["pick"]
        if nm is None:
            continue
        td, pd_ = parse(nm)
        dc = [x for x in dcs if abs(x["td"] - td) < 1e-9][0]
        kept[ch] = chains(cands, dc, pd_)[ch]
        lines[ch] = {"t_d": td, "P_d": pd_}
    est = {"seedlessRefit": D["refit"][:, :2]}
    for n, kk in kept.items():
        est[n] = (D["ot"] + kk[1])[:, :2]
    chk = {}
    ref_f = os.path.join(EV, f"fu5_est_{R}_1full.npz")
    if os.path.exists(ref_f):
        Zr = np.load(ref_f)
        chk = {"chain 2 equals fu5 p100": float(np.abs(Zr["p100"][:, :2] - est["chain 2"]).max()),
               "chain 1 equals fu5 top": float(np.abs(Zr["top"][:, :2] - est["chain 1"]).max())}
    res = {}
    for lab, sl in rows_for(D, n1).items():
        Ds = part(D, sl)
        es = {n: e[sl] for n, e in est.items()}
        res[lab] = {"widths": evaluate_x(Ds, es, refs=("chain 1", "chain 2"), nboot=a.nboot),
                    "extras": {n: {**extras(Ds, tuple(x[sl] for x in kk)), **more_extras(Ds, tuple(x[sl] for x in kk))} for n, kk in kept.items()},
                    "wins": {n: win_shares(Ds, kk[0][sl], 9 if n == "chain 3" else 1) for n, kk in kept.items() if n in ("chain 3", "chain 4")}}
    out = {"ranker": R, "size": size, "frozen_from": f"dr_tune_{R}{SUF}_{size}.json", "picks": Tn["picks"], "lines": lines,
           "seed": Tn["seed"], "check_against_fu5": chk, "results": res, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"dr_test_{R}{SUF}_{size}.json"), "w"), indent=1)
    print("#####", R, size, "TEST, frozen picks:", lines, "| check:", chk)
    for lab in res:
        print("  ", lab)
        W = res[lab]["widths"]
        for n in est:
            w = W[n]
            ex = res[lab]["extras"].get(n, {})
            s = ""
            for ref in ("chain 1", "chain 2"):
                v = w["prompt_z0"].get(f"vs {ref}")
                if v:
                    s += (f" | vs {ref}: z0 {v['core']:+.1f}±{v['core_err']:.1f} bc {w['bc_d0'][f'vs {ref}']['core']:+.1f}±{w['bc_d0'][f'vs {ref}']['core_err']:.1f}"
                          f" displ {w['displaced_d0'][f'vs {ref}']['core']:+.0f}±{w['displaced_d0'][f'vs {ref}']['core_err']:.0f}")
            e = (f" | own {ex['own_kept_IL1']:.3f} left out {ex['wrong_offer_left_empty_IL1']:.3f} dropped {ex['own_top_choice_dropped_IL1']:.4f} "
                 f"chi2tail {ex['chi2_tail_share_p_below_0.01']:.3f}") if ex else ""
            print(f"    {n:14s} bc {w['bc_d0']['core']:5.1f}±{w['bc_d0']['core_err']:.1f} z0 {w['prompt_z0']['core']:6.1f}±{w['prompt_z0']['core_err']:.1f} "
                  f"({w['prompt_z0']['w95']:5.0f}) displ {w['displaced_d0']['core']:5.0f}±{w['displaced_d0']['core_err']:.0f} pd0 {w['prompt_d0']['core']:5.1f}{e}{s}")


# ---------------------------------------------------------------------------------------------------- verdicts
def verdict(W, ch):
    """The plan's success criteria (test files)."""
    t, h, c = W["TTbar"][ch], W["H->tautau"][ch], W["combined"][ch]
    out = {}

    def addon(ref):
        z, b, zh, d = t["prompt_z0"][f"vs {ref}"], t["bc_d0"][f"vs {ref}"], h["prompt_z0"][f"vs {ref}"], c["displaced_d0"][f"vs {ref}"]
        P = {"TTbar b/c d0 <= +2 err": b["core"] <= 2 * b["core_err"], "TTbar b/c d0 <= +0.5 um": b["core"] <= 0.5,
             "TTbar prompt z0 <= +2 err": z["core"] <= 2 * z["core_err"], "TTbar prompt z0 <= +0.5 um": z["core"] <= 0.5,
             "H->tautau prompt z0 <= +2 err": zh["core"] <= 2 * zh["core_err"]}
        G = {"combined displaced d0 < -2 err": d["core"] < -2 * d["core_err"]}
        return {"protected": P, "gain": G, "met": all(P.values()) and all(G.values()),
                "numbers": {"TTbar dbc": [b["core"], b["core_err"]], "TTbar dz0": [z["core"], z["core_err"]],
                            "Htt dz0": [zh["core"], zh["core_err"]], "combined ddispl": [d["core"], d["core_err"]]}}

    if ch == "chain 3":
        out["add-on to chain 2"] = addon("chain 2")
    if ch == "chain 4":
        out["upgrade of chain 1"] = addon("chain 1")
        r = "chain 2"
        z, b, zh, d = t["prompt_z0"][f"vs {r}"], t["bc_d0"][f"vs {r}"], h["prompt_z0"][f"vs {r}"], c["displaced_d0"][f"vs {r}"]
        w95 = t["prompt_z0"]["w95"] / W["TTbar"][r]["prompt_z0"]["w95"]
        P = {"TTbar b/c d0 <= +1.0 um": b["core"] <= 1.0, "TTbar prompt z0 <= +1.0 um": z["core"] <= 1.0,
             "H->tautau prompt z0 <= +1.0 um": zh["core"] <= 1.0, "TTbar prompt z0 95 % width <= 1.10 x chain 2": w95 <= 1.10}
        G = {"combined displaced d0 <= +2 err": d["core"] <= 2 * d["core_err"]}
        out["replacement of chain 2"] = {"protected": P, "displaced not worse": G, "met": all(P.values()) and all(G.values()),
                                         "numbers": {"TTbar dbc": [b["core"], b["core_err"]], "TTbar dz0": [z["core"], z["core_err"]],
                                                     "Htt dz0": [zh["core"], zh["core_err"]], "combined ddispl": [d["core"], d["core_err"]],
                                                     "TTbar z0 w95 ratio": w95}}
    return out


def report(a):
    R, size = a.ranker, a.size
    T = json.load(open(os.path.join(EV, f"dr_test_{R}{SUF}_{size}.json")))
    W = {lab: T["results"][lab]["widths"] for lab in T["results"]}
    X = {lab: T["results"][lab]["extras"] for lab in T["results"]}
    Wn = {lab: T["results"][lab]["wins"] for lab in T["results"]}
    print(f"### {R}, displaced ranker {size} (seed {T['seed']}); picks {T['lines']}")
    for lab in ("TTbar", "H->tautau", "combined"):
        print(f"\n{lab}\n")
        print("| chain | b/c d0 (H→ττ: prompt d0) | prompt z0 (95 %) | displaced d0 | prompt d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | own IL1 replaced | χ² tail | displaced candidate wins: prompt / b/c / displaced (not b/c) | vs chain 2: b/c d0 / prompt z0 / displaced d0 / prompt d0 |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for n in ["seedlessRefit", "chain 1", "chain 2", "chain 3", "chain 4"]:
            if n not in W[lab]:
                continue
            w, x = W[lab][n], X[lab].get(n, {})
            bm = "bc_d0" if lab != "H->tautau" else "prompt_d0"
            bc = w[bm]
            r = "vs chain 2"
            vs = (f"{w[bm][r]['core']:+.1f} ± {w[bm][r]['core_err']:.1f} / {w['prompt_z0'][r]['core']:+.1f} ± {w['prompt_z0'][r]['core_err']:.1f} / "
                  f"{w['displaced_d0'][r]['core']:+.0f} ± {w['displaced_d0'][r]['core_err']:.0f} / {w['prompt_d0'][r]['core']:+.1f} ± {w['prompt_d0'][r]['core_err']:.1f}") if r in w["prompt_z0"] else ""
            ex = (f"{x['own_kept_IL1']:.3f} | {100 * x['wrong_offer_left_empty_IL1']:.1f} % | {100 * x['own_top_choice_dropped_IL1']:.1f} % | "
                  f"{100 * x['own_top_choice_replaced_IL1']:.1f} % | {100 * x['chi2_tail_share_p_below_0.01']:.1f} %") if x else " | | | | "
            wn = Wn[lab].get(n)
            wt = f"{100 * wn[PR]:.1f} / {100 * wn[HF]:.1f} / {100 * wn[DI]:.1f} ({100 * wn['displaced, not b/c']:.1f}) %" if wn else ""
            print(f"| {n} | {bc['core']:.1f} ± {bc['core_err']:.1f} | {w['prompt_z0']['core']:.1f} ± {w['prompt_z0']['core_err']:.1f} ({w['prompt_z0']['w95']:.0f}) | "
                  f"{w['displaced_d0']['core']:.0f} ± {w['displaced_d0']['core_err']:.0f} | {w['prompt_d0']['core']:.1f} ± {w['prompt_d0']['core_err']:.1f} | {ex} | {wt} | {vs} |")
    out = {ch: verdict(W, ch) for ch in ("chain 3", "chain 4") if ch in W["TTbar"]}
    print("\nverdicts:", json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(EV, f"dr_verdict_{R}{SUF}_{size}.json"), "w"), indent=1)


def extra(a):
    """DIAGNOSTIC, NOT PRE-DECLARED, VALIDATION ONLY (written after the test quote; no choice is made from it): the
    inner 2 x 2 (best / second on the two innermost used inner surfaces, no empty option) alone and with the displaced
    candidate at chain 4's frozen (t_d, P_d). Question: does the second-best option bring back the prompt gain that
    chain 4 lacks?"""
    R, size = a.ranker, a.size
    Tn = json.load(open(os.path.join(EV, f"dr_tune_{R}{SUF}_{size}.json")))
    td, pd_ = parse(Tn["picks"]["chain 4"]["pick"])
    D, cands, _, _, n1 = load_combos(R, "val")
    ids, dcs = load_dcand(R, size, "val")
    assert np.array_equal(ids, D["ids"][:, :3].astype(np.int32)), "not aligned"
    dc = [x for x in dcs if abs(x["td"] - td) < 1e-9][0]
    two = [c for c in cands if c["tag"][0] < 2 and c["tag"][1] < 2]
    kept = chains(cands, dc, pd_)
    kept["2 x 2"] = choose_general(two, PHI)
    kept["2 x 2 + displaced"] = choose_general(two + [with_price(dc, pd_)], PHI)
    est = {n: (D["ot"] + kk[1])[:, :2] for n, kk in kept.items()}
    res = {}
    for lab, sl in rows_for(D, n1).items():
        Ds = part(D, sl)
        res[lab] = {"widths": evaluate_x(Ds, {n: e[sl] for n, e in est.items()}, refs=("chain 1", "chain 2"), nboot=a.nboot),
                    "extras": {n: extras(Ds, tuple(x[sl] for x in kk)) for n, kk in kept.items()}}
    json.dump({"ranker": R, "size": size, "t_d": td, "P_d": pd_, "label": "diagnostic, not pre-declared, validation only",
               "results": res, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")},
              open(os.path.join(EV, f"dr_extra22_{R}{SUF}_{size}_val.json"), "w"), indent=1)
    W = res["combined"]["widths"]
    print("#####", R, size, f"VALIDATION (combined), diagnostic, not pre-declared; t_d {td:g}, P_d {pd_:g}")
    for n in est:
        w = W[n]
        v = w["prompt_z0"].get("vs chain 2")
        s = (f" | vs chain 2: z0 {v['core']:+.1f}±{v['core_err']:.1f} bc {w['bc_d0']['vs chain 2']['core']:+.1f}±{w['bc_d0']['vs chain 2']['core_err']:.1f} "
             f"displ {w['displaced_d0']['vs chain 2']['core']:+.0f}±{w['displaced_d0']['vs chain 2']['core_err']:.0f}") if v else ""
        print(f"  {n:20s} bc {w['bc_d0']['core']:5.1f} z0 {w['prompt_z0']['core']:6.1f} ({w['prompt_z0']['w95']:5.0f}) displ {w['displaced_d0']['core']:5.0f} "
              f"pd0 {w['prompt_d0']['core']:5.1f}{s}")


# ==================================================================================================== 2 x 2 follow-up
# The physicist's follow-up of 2026-11-24: chain A = prompt inner 2 x 2 + the displaced top choice (5 fits); chain B =
# prompt inner 2 x 2 + a displaced 2 x 2 (8 fits). Plan (pre-declared): doc-archive/br-gbl/DISPLACED_2X2_PLAN.md.
# Scenario AAAA, input tracks _OT, output tracks _BRGBL: outputs eval/dr22_AAAA_OT_BRGBL_*. Nothing is retrained.
TD22 = [0.2, 0.3, 0.5]
PD22 = [16.0, 30.0, 50.0, 100.0]
P22 = "dr22_AAAA_OT_BRGBL"


def dchoice2(R, size, files, seed):
    """As dchoice, plus the displaced ranker's SECOND choice per inner surface (keys with prefix '2')."""
    import xgboost as xgb
    depth, trees = size_of(size)
    tag = tag_of(R, depth, trees, seed)
    mods = {}
    for si in INNER:
        b = xgb.Booster(model_file=os.path.join(MOD, f"{tag}_{SURFN[si]}.ubj"))
        b.set_param({"nthread": 3})
        mods[si] = b
    parts = []
    for sample, f in files:
        c = partb.load2(sample, f, R, SLOTD)
        nt = len(c["t_ot"])
        score = np.full(len(c["trk"]), -1.0, np.float32)
        for si in INNER:
            k = np.flatnonzero(c["sidx"] == si)
            if len(k):
                score[k] = mods[si].inplace_predict(partb.feats2(c, k))
        i1, i2, q1, q2 = rank.top2({"trk": c["trk"], "sidx": c["sidx"], "t_ot": c["t_ot"]}, score)
        o = {}
        for pre, idx, q in (("", i1, q1), ("2", i2, q2)):
            for k_ in ("U", "V", "R", "Z", "q"):
                o[pre + k_] = np.full((nt, 8), np.nan)
            o[pre + "O"] = np.zeros((nt, 8), bool)
            for si in INNER:
                ok = idx[:, si] >= 0
                j = np.maximum(idx[:, si], 0)
                o[pre + "U"][:, si] = np.where(ok, c["fot"][j, 0], np.nan)
                o[pre + "V"][:, si] = np.where(ok, c["fot"][j, 1], np.nan)
                o[pre + "R"][:, si] = np.where(ok, c["rz"][j, 0], np.nan)
                o[pre + "Z"][:, si] = np.where(ok, c["rz"][j, 1], np.nan)
                o[pre + "O"][:, si] = ok & c["own"][j]
                o[pre + "q"][:, si] = np.where(ok, q[:, si], np.nan)
        d = np.load(drb.table_path(sample, f))
        o["ids"] = d["ids"][:, :3].astype(np.int32)
        parts.append(o)
        del c, d
    return {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}


def cand22(a):
    """The displaced 2 x 2 per t_d (plan): on the two innermost inner surfaces where the displaced best is kept
    (score >= t_d), the displaced best or second (the second whatever its score; the best where no second exists);
    every other inner surface as the displaced top; a surface whose best is below t_d is empty in all four. Outer
    surfaces as the top choice. Surfaces left empty counted against the prompt top choice (threshold 0.1)."""
    from fu2c import with_code
    from fu4 import cat
    from pricecond import get_set
    R, size = a.ranker, a.size
    seed = int(json.load(open(os.path.join(EV, f"{tag_of(R, *size_of(size))}_deployed.json")))["deployed_seed"])
    M, T = build_MT(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    roles = [role for _, role in SETS[a.set]]
    Dt = [get_set(R, role) for role in roles]
    Dc = cat(Dt[0], Dt[1])
    del Dt
    X = dchoice2(R, size, [f for role in roles for f in drb.SPLIT[role]], seed)
    assert np.array_equal(X["ids"], Dc["ids"][:, :3].astype(np.int32)), "displaced choice and tables are not aligned"
    Zc = np.load(os.path.join(EV, f"pcond_combos_{R}{SUF}_{a.set}.npz"))
    assert np.array_equal(Zc["ids"][:, :3].astype(np.int32), X["ids"]), "displaced choice and the nine combinations are not aligned"
    estfn = lambda U, V, R_, Z: M.estimate(with_code(Dc, R_, Z), U, V, R_, Z, table=T)        # noqa: E731
    U1, V1, R1, Z1, O1 = (Dc[f"B|{k}"].copy() for k in "UVRZO")
    base = ~(Dc["B|s1"] >= THR)
    for A_ in (U1, V1, R1, Z1):
        A_[base] = np.nan
    O1[base] = False
    top_inner = np.isfinite(U1[:, INNER])
    n = len(U1)
    rows_ = np.arange(n)
    ref = np.load(os.path.join(EV, f"dr_cand_{R}{SUF}_{size}_{a.set}.npz"))
    out = {"ids": X["ids"], "seed": seed, "td": np.array(TD22)}
    chk = {}
    for i, td in enumerate(TD22):
        Ub, Vb, Rb, Zb, Ob = U1.copy(), V1.copy(), R1.copy(), Z1.copy(), O1.copy()
        for si in INNER:
            keep = X["q"][:, si] >= td
            Ub[:, si] = np.where(keep, X["U"][:, si], np.nan)
            Vb[:, si] = np.where(keep, X["V"][:, si], np.nan)
            Rb[:, si] = np.where(keep, X["R"][:, si], np.nan)
            Zb[:, si] = np.where(keep, X["Z"][:, si], np.nan)
            Ob[:, si] = keep & X["O"][:, si]
        used_b = np.isfinite(Ub[:, INNER])
        order = np.argsort(~used_b, axis=1, kind="stable")[:, :2]
        has = np.take_along_axis(used_b, order, 1)
        surf = np.array(INNER)[order]
        for oa in range(2):
            for ob in range(2):
                U, V, R_, Z, O = Ub.copy(), Vb.copy(), Rb.copy(), Zb.copy(), Ob.copy()
                for j, opt in ((0, oa), (1, ob)):
                    if opt == 1:
                        sj = surf[:, j]
                        w = has[:, j] & np.isfinite(X["2U"][rows_, sj])
                        for Tt, k_ in ((U, "U"), (V, "V"), (R_, "R"), (Z, "Z"), (O, "O")):
                            Tt[rows_[w], sj[w]] = X["2" + k_][rows_[w], sj[w]]
                d, chi2, nc = estfn(U, V, R_, Z)
                used = np.isfinite(U)
                t = f"t{i}_{oa}{ob}"
                out[t + "_d"], out[t + "_chi2"], out[t + "_O"], out[t + "_used"] = d, np.where(np.isfinite(chi2), chi2, 0.0), O, used
                out[t + "_nskip"] = (top_inner & ~used[:, INNER]).sum(1).astype(np.int8)
        # the (best, best) combination must equal the displaced top of the previous study at the same t_d
        j = [k for k, x in enumerate(ref["td"]) if abs(x - td) < 1e-9][0]
        chk[f"t_d {td:g}: (best, best) equals the displaced top, largest |d| difference"] = float(np.abs(out[f"t{i}_00_d"] - ref[f"t{j}_d"]).max())
        print(f"t_d {td}: second placed on surface 1 / 2: {(has[:, 0] & np.isfinite(X['2U'][rows_, surf[:, 0]])).mean():.3f} / "
              f"{(has[:, 1] & np.isfinite(X['2U'][rows_, surf[:, 1]])).mean():.3f}", flush=True)
    out["check"] = np.array(json.dumps(chk))
    np.savez_compressed(os.path.join(EV, f"{P22}_{R}{SUF}_{size}_cand_{a.set}.npz"), **out)
    print("cand22", R, size, a.set, "seed", seed, "tracks", n, "check", chk, flush=True)


def load_d22(R, size, set_):
    Z = dict(np.load(os.path.join(EV, f"{P22}_{R}{SUF}_{size}_cand_{set_}.npz")))
    out = {}
    for i, td in enumerate(Z["td"]):
        lst = []
        for oa in range(2):
            for ob in range(2):
                t = f"t{i}_{oa}{ob}"
                lst.append({"d": Z[t + "_d"], "chi2": Z[t + "_chi2"], "O": Z[t + "_O"], "used": Z[t + "_used"],
                            "nskip": Z[t + "_nskip"].astype(np.float64), "nc": 2 * Z[t + "_used"].sum(1)})
        out[float(td)] = lst
    return Z["ids"], out, json.loads(str(Z["check"]))


def group_wins(D, k, groups):
    cl = classes(D["truth"])
    cl["displaced, not b/c"] = dclass(D["truth"])
    return {g: {cn: float(np.isin(k[m], idx).mean()) for cn, m in cl.items()} for g, idx in groups.items()}


G9 = {"top": [0], "with a second, no empty": [1, 3, 4], "with an empty surface": [2, 5, 6, 7, 8]}
G2 = {"top": [0], "with a second": [1, 2, 3]}


def all_chains(R, size, set_, D, cands, picks22=None):
    """Every chain of the follow-up on one set: references (chains 1-4 at the previous study's frozen picks, the
    prompt 2 x 2) and, with picks22 = {chain: (t_d, P_d)}, chains A and B; without, the full A / B grid."""
    two = [c for c in cands if c["tag"][0] < 2 and c["tag"][1] < 2]
    ids, dcs = load_dcand(R, size, set_)
    ids2, d22, chk = load_d22(R, size, set_)
    assert np.array_equal(ids, D["ids"][:, :3].astype(np.int32)) and np.array_equal(ids2, ids), "not aligned"
    Tp = json.load(open(os.path.join(EV, f"dr_tune_{R}{SUF}_{size}.json")))["picks"]
    out, groups = {}, {}
    out["chain 1"], groups["chain 1"] = choose_general(cands[:1], 0.0), {"top": [0]}
    out["chain 2"], groups["chain 2"] = choose_general(cands, PHI), G9
    out["prompt 2 x 2"], groups["prompt 2 x 2"] = choose_general(two, PHI), G2
    for ch in ("chain 3", "chain 4"):
        td, pd_ = parse(Tp[ch]["pick"])
        dc = [x for x in dcs if abs(x["td"] - td) < 1e-9][0]
        out[ch] = chains(cands, dc, pd_)[ch]
        groups[ch] = {**G9, "displaced top": [9]} if ch == "chain 3" else {"top": [0], "displaced top": [1]}
    grid = [(td, pd_) for td in TD22 for pd_ in PD22] if picks22 is None else None
    for ch in ("chain A", "chain B"):
        pts = grid if picks22 is None else [picks22[ch]]
        for td, pd_ in pts:
            nm = ch if picks22 is not None else f"{ch} t{td:g} P{pd_:g}"
            if ch == "chain A":
                dc = [x for x in dcs if abs(x["td"] - td) < 1e-9][0]
                out[nm] = choose_general(two + [with_price(dc, pd_)], PHI)
                groups[nm] = {**G2, "displaced top": [4]}
            else:
                out[nm] = choose_general(two + [with_price(x, pd_) for x in d22[td]], PHI)
                groups[nm] = {**G2, "displaced top": [4], "displaced with a second": [5, 6, 7]}
    return out, groups, chk


def tune22(a):
    assert os.path.exists(os.path.join(drb.DOC, "DISPLACED_2X2_PLAN.md")), "the plan must be written before tuning"
    R, size = a.ranker, a.size
    D, cands, _, _, n1 = load_combos(R, "val")
    kept, groups, chk = all_chains(R, size, "val", D, cands)
    est = {"seedlessRefit": D["refit"][:, :2], **{n: (D["ot"] + kk[1])[:, :2] for n, kk in kept.items()}}
    res = {}
    for lab, sl in rows_for(D, n1).items():
        Ds = part(D, sl)
        res[lab] = {"widths": evaluate_x(Ds, {n: e[sl] for n, e in est.items()}, refs=("chain 1", "chain 2"), nboot=a.nboot),
                    "extras": {n: extras(Ds, tuple(x[sl] for x in kk)) for n, kk in kept.items()},
                    "wins": {n: group_wins(Ds, kk[0][sl], groups[n]) for n, kk in kept.items()}}
    W = res["combined"]["widths"]
    w2 = W["chain 2"]["prompt_z0"]["w95"]
    picks = {}
    for ch in ("chain A", "chain B"):
        names = [n for n in W if n.startswith(ch + " ")]
        adm = [n for n in names if W[n]["prompt_z0"]["vs chain 2"]["core"] <= 0.1 and W[n]["bc_d0"]["vs chain 2"]["core"] <= 0.1
               and W[n]["prompt_z0"]["w95"] <= 1.05 * w2]
        if adm:
            dmin = min(W[n]["displaced_d0"]["core"] for n in adm)
            tied = [n for n in adm if W[n]["displaced_d0"]["core"] <= dmin + 15.0]
            best = max(tied, key=lambda n: (parse(n)[1], parse(n)[0]))
            label = "admissible"
        else:
            zmin = min(W[n]["prompt_z0"]["core"] for n in names)
            best = max([n for n in names if W[n]["prompt_z0"]["core"] <= zmin], key=lambda n: (parse(n)[1], parse(n)[0]))
            label = "no admissible point"
        td, pd_ = parse(best)
        picks[ch] = {"pick": best, "t_d": td, "P_d": pd_, "label": label, "admissible": adm, "n_grid": len(names)}
    out = {"ranker": R, "size": size, "picks": picks, "results": res, "grid": {"td": TD22, "pd": PD22}, "check": chk,
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"{P22}_{R}{SUF}_{size}_tune.json"), "w"), indent=1)
    print("#####", R, size, "validation (combined TTbar 8 + H->tautau 4); check", chk)
    for n in est:
        w = W[n]
        ex = res["combined"]["extras"].get(n, {})
        v = w["prompt_z0"].get("vs chain 2")
        s = (f" | vs chain 2: z0 {v['core']:+.2f}±{v['core_err']:.2f} bc {w['bc_d0']['vs chain 2']['core']:+.2f}±{w['bc_d0']['vs chain 2']['core_err']:.2f} "
             f"displ {w['displaced_d0']['vs chain 2']['core']:+.0f}±{w['displaced_d0']['vs chain 2']['core_err']:.0f} w95 x{w['prompt_z0']['w95'] / w2:.3f}") if v else ""
        e = f" | left out {ex['wrong_offer_left_empty_IL1']:.3f} dropped {ex['own_top_choice_dropped_IL1']:.4f}" if ex else ""
        print(f"  {n:22s} bc {w['bc_d0']['core']:5.1f} z0 {w['prompt_z0']['core']:6.1f} ({w['prompt_z0']['w95']:5.0f}) displ {w['displaced_d0']['core']:5.0f}{e}{s}")
    print("picks:", json.dumps({k: (v["pick"], v["label"], len(v["admissible"])) for k, v in picks.items()}))


def test22(a):
    R, size = a.ranker, a.size
    Tn = json.load(open(os.path.join(EV, f"{P22}_{R}{SUF}_{size}_tune.json")))
    D, cands, _, _, n1 = load_combos(R, "test")
    picks = {ch: (Tn["picks"][ch]["t_d"], Tn["picks"][ch]["P_d"]) for ch in ("chain A", "chain B")}
    kept, groups, chk = all_chains(R, size, "test", D, cands, picks22=picks)
    est = {"seedlessRefit": D["refit"][:, :2], **{n: (D["ot"] + kk[1])[:, :2] for n, kk in kept.items()}}
    Zr = os.path.join(EV, f"dr_test_{R}{SUF}_{size}.json")
    res = {}
    for lab, sl in rows_for(D, n1).items():
        Ds = part(D, sl)
        res[lab] = {"widths": evaluate_x(Ds, {n: e[sl] for n, e in est.items()}, refs=("chain 1", "chain 2"), nboot=a.nboot),
                    "extras": {n: {**extras(Ds, tuple(x[sl] for x in kk)), **more_extras(Ds, tuple(x[sl] for x in kk))} for n, kk in kept.items()},
                    "wins": {n: group_wins(Ds, kk[0][sl], groups[n]) for n, kk in kept.items()}}
    prev = json.load(open(Zr))["results"]["combined"]["widths"] if os.path.exists(Zr) else {}
    chk2 = {f"{n} equals the previous study (combined displaced d0 core)": abs(res["combined"]["widths"][n]["displaced_d0"]["core"] - prev[n]["displaced_d0"]["core"])
            for n in ("chain 1", "chain 2", "chain 3", "chain 4") if n in prev}
    out = {"ranker": R, "size": size, "frozen_from": f"{P22}_{R}{SUF}_{size}_tune.json", "picks": Tn["picks"], "check": {**chk, **chk2},
           "results": res, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"{P22}_{R}{SUF}_{size}_test.json"), "w"), indent=1)
    print("#####", R, size, "TEST, frozen picks:", picks, "| check:", out["check"])
    for lab in res:
        print("  ", lab)
        W = res[lab]["widths"]
        for n in est:
            w = W[n]
            v = w["prompt_z0"].get("vs chain 2")
            s = (f" | vs chain 2: z0 {v['core']:+.2f}±{v['core_err']:.2f} bc {w['bc_d0']['vs chain 2']['core']:+.2f}±{w['bc_d0']['vs chain 2']['core_err']:.2f} "
                 f"displ {w['displaced_d0']['vs chain 2']['core']:+.0f}±{w['displaced_d0']['vs chain 2']['core_err']:.0f}") if v else ""
            print(f"    {n:14s} bc {w['bc_d0']['core']:5.1f} z0 {w['prompt_z0']['core']:6.1f} ({w['prompt_z0']['w95']:5.0f}) displ {w['displaced_d0']['core']:5.0f} pd0 {w['prompt_d0']['core']:5.1f}{s}")


def verdict22(W, ch):
    t, h, c = W["TTbar"][ch], W["H->tautau"][ch], W["combined"][ch]
    r = "vs chain 2"
    z, b, zh, d = t["prompt_z0"][r], t["bc_d0"][r], h["prompt_z0"][r], c["displaced_d0"][r]
    w95 = t["prompt_z0"]["w95"] / W["TTbar"]["chain 2"]["prompt_z0"]["w95"]
    P = {"TTbar b/c d0 <= +2 err": b["core"] <= 2 * b["core_err"], "TTbar b/c d0 <= +0.5 um": b["core"] <= 0.5,
         "TTbar prompt z0 <= +2 err": z["core"] <= 2 * z["core_err"], "TTbar prompt z0 <= +0.5 um": z["core"] <= 0.5,
         "H->tautau prompt z0 <= +2 err": zh["core"] <= 2 * zh["core_err"], "TTbar prompt z0 95 % width <= 1.10 x chain 2": w95 <= 1.10}
    G = {"combined displaced d0 < -2 err": d["core"] < -2 * d["core_err"]}
    E = {"combined displaced d0 <= +2 err": d["core"] <= 2 * d["core_err"]}
    return {"protected": P, "gain": G, "met": all(P.values()) and all(G.values()),
            "equivalent at fewer DSPs (second reading)": all(P.values()) and all(E.values()),
            "numbers": {"TTbar dbc": [b["core"], b["core_err"]], "TTbar dz0": [z["core"], z["core_err"]], "Htt dz0": [zh["core"], zh["core_err"]],
                        "combined ddispl": [d["core"], d["core_err"]], "TTbar z0 w95 ratio": w95}}


def report22(a):
    R, size = a.ranker, a.size
    T = json.load(open(os.path.join(EV, f"{P22}_{R}{SUF}_{size}_test.json")))
    W = {lab: T["results"][lab]["widths"] for lab in T["results"]}
    out = {ch: verdict22(W, ch) for ch in ("chain A", "chain B")}
    json.dump(out, open(os.path.join(EV, f"{P22}_{R}{SUF}_{size}_verdict.json"), "w"), indent=1)
    print(json.dumps({"picks": {k: (v["t_d"], v["P_d"], v["label"]) for k, v in T["picks"].items()}, "check": T["check"]}, indent=1))
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["look", "train", "select", "cand", "tune", "test", "report", "extra", "cand22", "tune22", "test22", "report22"])
    ap.add_argument("--ranker", default="rkmx_out_d3_n50c")
    ap.add_argument("--depth", type=int, default=3)
    ap.add_argument("--trees", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--size", default="d3n20")
    ap.add_argument("--set", default="val", choices=["val", "test"])
    ap.add_argument("--nboot", type=int, default=200)
    ap.add_argument("--td", default="", help="cand: replace the t_d grid (the plan's one-step grid-edge extension)")
    a = ap.parse_args()
    if a.td:
        global TD
        TD = [float(x) for x in a.td.split(",")]
    assert drb.PREFIX == "rkmx", "run with DRB_SPLIT=mixed"
    if not heavy_lane_free():
        raise SystemExit("the heavy-lane lock is held by a live process: not starting")
    disk_guard()
    {"look": look, "train": train, "select": select, "cand": cand, "tune": tune, "test": test, "report": report, "extra": extra, "cand22": cand22, "tune22": tune22, "test22": test22, "report22": report22}[a.cmd](a)


if __name__ == "__main__":
    main()
