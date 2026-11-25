"""Outer slot counts for the 99 % window, with and without the disc pair ranker (TRAINING_STUDY.md, section "Outer slot
counts for the 99 % window, with and without the disc pair ranker"; declaration 2026-11-25 17:20 CST). Today's
geometry (before the fix package). Outputs: outer_windows_pair/slots_*. Truth only for labels and evaluation.

  DRB_SPLIT=mixed python -B owslots.py curve        # own cluster beyond the nearest k, k = 1-24; the rule's counts
  DRB_SPLIT=mixed python -B owslots.py singles      # the single-scorer layouts' selections (retraining where needed)
  DRB_SPLIT=mixed python -B owslots.py pairpoint --k3 6 --k4 4 [--everywhere]   # one pair ranker grid point
  DRB_SPLIT=mixed python -B owslots.py pairs        # the choice of (k3, k4) over the grid
  DRB_SPLIT=mixed python -B owslots.py pooled       # the pooled single-scorer forest (declared extra line)
  DRB_SPLIT=mixed python -B owslots.py layoutsel    # the selection files of the pair layouts, for the chain
  DRB_SPLIT=mixed python -B owslots.py quality      # ranking quality per layout, event bootstrap
  DRB_SPLIT=mixed python -B owslots.py scells --set val|test   # the chain lines (after owpr.py wchain)
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import drb
import owpr as OW
import rank
from build_table import disk_guard
from partb import OUTER, THR

OD = OW.OD
T99 = 0.99
J99 = OW.TARGETS.index(T99)
SNAME = OW.SNAME
KMAX = 24
TRAINED = {2: 16, 3: 4, 6: 16, 7: 8}            # slots the 99 % forests (wide0.99) were trained on
REF_CAPS = {2: 8, 3: 4, 6: 16, 7: 8}            # the 99 % line at 8 / 4 / 16 / 8
GRID = [(4, 4), (6, 4), (6, 6), (8, 4), (8, 6), (8, 8)]
PTH = [0.1, 0.2, 0.3, 0.4, 0.5]
PAR = {"tree_method": "hist", "max_depth": 3, "eta": 0.3, "nthread": 3, "max_bin": 256, "min_child_weight": 20,
       "subsample": 0.8, "objective": "binary:logistic", "seed": 1}


def rule_counts():
    p = os.path.join(OD, "slots_curve.json")
    return {int(k): v for k, v in json.load(open(p))["rule counts"].items()} if os.path.exists(p) else None


RULE = rule_counts()
if RULE:                                         # the merged candidates hold every slot any layout here uses (the grid's
    OW.STOREC = {si: max(OW.STOREC[si], RULE[si]) for si in OUTER}   # largest, 8, is inside the default store)


def tables(set_):
    A = {k: [] for k in ("cross", "has_own", "truth", "ids", "ownin", "ownrank", "nwin", "sample")}
    for sample, f in OW.FILES[set_]:
        d = np.load(drb.table_path(sample, f))
        w = OW.load_wide(sample, f)
        A["cross"].append(d["cross"]), A["has_own"].append(d["has_own"]), A["truth"].append(d["truth"]), A["ids"].append(d["ids"])
        A["ownin"].append(w["ownin_t"][:, :, J99]), A["ownrank"].append(w["ownrank_t"][:, :, J99]), A["nwin"].append(w["nwin_t"][:, :, J99])
        A["sample"].append(np.full(len(d["truth"]), 0 if sample == "ttbar" else 1))
    return {k: np.concatenate(v) for k, v in A.items()}


def curve(a):
    res = {}
    for set_ in ("val", "test"):
        A = tables(set_)
        m = A["truth"][:, 0] > 0
        q = {}
        for si in OUTER:
            cr = A["cross"][:, si] & m
            n = int(cr.sum())
            ho = cr & A["has_own"][:, si]
            inw = ho & A["ownin"][:, si]
            q[SNAME[si]] = {"crossings": n, "own outside the window": int((ho & ~A["ownin"][:, si]).sum()),
                            "own beyond the nearest k": [int((inw & (A["ownrank"][:, si] >= k)).sum()) for k in range(1, KMAX + 1)],
                            "window count quantiles 50 / 90 / 99 / 99.9 %": [float(np.quantile(A["nwin"][cr, si], x)) for x in (0.5, 0.9, 0.99, 0.999)],
                            "window count max": int(A["nwin"][cr, si].max())}
        # crossing patterns of the outer surfaces (matched tracks crossing at least one)
        pat = np.array([" + ".join(SNAME[si] for si in OUTER if A["cross"][t, si]) for t in range(len(m))])
        has = m & A["cross"][:, OUTER].any(1)
        u, c = np.unique(pat[has], return_counts=True)
        q["crossing patterns"] = {str(k): int(v) for k, v in zip(u, c)}
        res[set_] = q
    rule = {}
    for si in OUTER:
        e = res["val"][SNAME[si]]
        ks = [k for k in range(1, KMAX + 1) if e["own beyond the nearest k"][k - 1] <= 0.001 * e["crossings"]]
        rule[si] = ks[0] if ks else KMAX
    res["rule counts"] = rule
    json.dump(res, open(os.path.join(OD, "slots_curve.json"), "w"), indent=1)
    print(json.dumps({SNAME[k]: v for k, v in rule.items()}), json.dumps(res["val"]["crossing patterns"]), json.dumps(res["test"]["crossing patterns"]))


# ==================================================================================================== single scorers
def single_features(c, rows, pooled=False):
    F = rank.features(c, "out", rows)
    if pooled:
        F = np.column_stack([F, c["sidx"][rows].astype(np.float32)])
    return F


def train_forest(sis, k, name, pooled=False, trees=50):
    """A forest on the 99 % candidates of the surfaces sis, nearest k[si] slots, matched tracks (training files)."""
    import xgboost as xgb
    rng = np.random.default_rng(3)
    X, Y = [], []
    for sample, f in OW.FILES["train"]:
        c = OW.merged_cand(sample, f, T99)
        sel = np.zeros(len(c["trk"]), bool)
        for si in sis:
            sel |= (c["sidx"] == si) & (c["rank"] < k[si])
        r = np.flatnonzero(sel & (c["t_truth"][c["trk"], 0] > 0))
        X.append(single_features(c, r, pooled)), Y.append(c["own"][r])
        del c
    x, y = np.concatenate(X), np.concatenate(Y).astype(np.float32)
    if len(y) > 1_200_000:
        keep = rng.random(len(y)) < 1_200_000 / len(y)
        x, y = x[keep], y[keep]
    dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
    par = dict(PAR, eta=0.3 if trees <= 50 else 0.1)
    bst = xgb.train(par, dm, trees)
    bst.save_model(os.path.join(OD, f"{name}.ubj"))
    df = bst.trees_to_dataframe()
    return bst, {"rows": int(len(y)), "own share": float(y.mean()), "split nodes": int((df.Feature != "Leaf").sum())}


def write_sel(name, caps, models, pooled=False):
    """Selections (top choice and score per outer surface) on every file, with the slot counts caps."""
    for set_ in ("train", "val", "test"):
        for sample, f in OW.FILES[set_]:
            c = OW.merged_cand(sample, f, T99)
            score = np.full(len(c["trk"]), -1.0, np.float32)
            for si in OUTER:
                k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < caps[si]))
                if len(k):
                    score[k] = models[si].inplace_predict(single_features(c, k, pooled))
            sc = np.where(np.isin(c["sidx"], OUTER) & (score >= 0), score, -1.0)
            i1, i2, s1, s2 = rank.top2(c, sc)
            bad = ~(s1 >= 0)
            i1[bad], s1[bad] = -1, np.nan
            bad = ~(s2 >= 0)
            i2[bad], s2[bad] = -1, np.nan
            np.savez_compressed(os.path.join(OD, f"sel_{name}_{sample}_f{f:02d}.npz"), i1=i1, i2=i2, s1=s1, s2=s2)


def singles(a):
    """The 99 % line at 8 / 4 / 16 / 8 and the single-scorer layout at the rule's counts (retraining a surface only where
    its count exceeds the slots its forest was trained on)."""
    import xgboost as xgb
    disk_guard()
    info = {"rule counts": {SNAME[s]: RULE[s] for s in OUTER}, "store": {SNAME[s]: OW.STOREC[s] for s in OUTER}}
    base = {si: xgb.Booster(model_file=os.path.join(OD, f"wide0.99_{SNAME[si]}.ubj")) for si in OUTER}
    for b in base.values():
        b.set_param({"nthread": 3})
    write_sel("slots_ref99", REF_CAPS, base)
    models, retrained = dict(base), {}
    for si in OUTER:
        if RULE[si] > TRAINED[si]:
            bst, inf = train_forest([si], {si: RULE[si]}, f"slots_single_{SNAME[si]}_k{RULE[si]}")
            bst.set_param({"nthread": 3})
            models[si] = bst
            retrained[SNAME[si]] = inf
    info["retrained"] = retrained
    write_sel("slots_a", RULE, models)
    json.dump(info, open(os.path.join(OD, "slots_singles.json"), "w"), indent=1)
    print(json.dumps(info), flush=True)


def pooled(a):
    """One forest for the four outer surfaces (the surface an input), at the rule's counts."""
    disk_guard()
    out = {}
    for trees in (50, 100):
        name = f"slots_pooled_n{trees}"
        bst, inf = train_forest(OUTER, RULE, name, pooled=True, trees=trees)
        bst.set_param({"nthread": 3})
        write_sel(name, RULE, {si: bst for si in OUTER}, pooled=True)
        out[name] = inf
    json.dump(out, open(os.path.join(OD, "slots_pooled.json"), "w"), indent=1)
    print(json.dumps(out), flush=True)


# ==================================================================================================== the pair ranker
def pair_rows_k(c, kmap, ptypes):
    """As owpr.pair_rows, with the nearest kmap[si] slots per surface and only the pair types ptypes."""
    nt = len(c["t_ot"])
    cross = c["t_cross"]
    first = np.full(nt, -1)
    for si in (7, 6, 3, 2):
        first = np.where(cross[:, si], si, first)
    ptype = np.where(np.isin(first, (2, 3)), 0, np.where(np.isin(first, (6, 7)), 1, -1))
    slots = {}
    for si in OUTER:
        kk = kmap[si]
        k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < kk))
        lst = np.full((nt, kk), -1, np.int64)
        lst[c["trk"][k], c["rank"][k].astype(int)] = k
        slots[si] = lst
    rows = {"trk": [], "ptype": [], "a": [], "b": []}
    for p, (s1, s2) in enumerate(OW.PAIRS.values()):
        if p not in ptypes:
            continue
        tt = np.flatnonzero(ptype == p)
        if not len(tt):
            continue
        opts = []
        for si in (s1, s2):
            kk = kmap[si]
            o = np.full((len(tt), kk + 1), -9, np.int64)
            cr = cross[tt, si]
            o[:, 0] = np.where(cr, -1, -2)
            o[:, 1:] = np.where(cr[:, None] & (slots[si][tt] >= 0), slots[si][tt], -9)
            opts.append(o)
        for ia in range(opts[0].shape[1]):
            for ib in range(opts[1].shape[1]):
                ca, cb = opts[0][:, ia], opts[1][:, ib]
                ok = (ca != -9) & (cb != -9) & ((ca >= 0) | (cb >= 0))
                rows["trk"].append(tt[ok]), rows["ptype"].append(np.full(ok.sum(), p, np.int8))
                rows["a"].append(ca[ok]), rows["b"].append(cb[ok])
    R = {k: np.concatenate(v) if v else np.zeros(0, np.int64) for k, v in rows.items()}
    od = np.lexsort((R["b"], R["a"], R["trk"]))
    return {k: v[od] for k, v in R.items()}, ptype, slots


def train_pair(name, kmap, ptypes, target_rows=1_000_000):
    import xgboost as xgb
    rng = np.random.default_rng(3)
    files = OW.FILES["train"]
    c = OW.merged_cand(*files[0], T99)
    R, _, _ = pair_rows_k(c, kmap, ptypes)
    keep = min(1.0, target_rows / max(len(R["trk"]) * len(files), 1))
    X, Y = [], []
    for sample, f in files:
        c = OW.merged_cand(sample, f, T99)
        R, ptype, slots = pair_rows_k(c, kmap, ptypes)
        keep_t = rng.random(len(c["t_ot"])) < keep
        k = np.flatnonzero((c["t_truth"][R["trk"], 0] > 0) & keep_t[R["trk"]])
        R = {kk: v[k] for kk, v in R.items()}
        ra, rb = OW.pair_labels(c, R, slots)
        X.append(OW.pair_features(c, R)), Y.append(ra & rb)
        del c
    x, y = np.concatenate(X), np.concatenate(Y).astype(np.float32)
    dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
    bst = xgb.train(PAR, dm, 50)
    bst.save_model(os.path.join(OD, f"{name}.ubj"))
    df = bst.trees_to_dataframe()
    return bst, {"rows": int(len(y)), "track share used": keep, "right share": float(y.mean()), "split nodes": int((df.Feature != "Leaf").sum())}


def pair_choice_k(bst, kmap, ptypes, set_):
    """Per track: the best candidate (a, b) and its score; tracks not of ptypes get -3 (not handled)."""
    out = {k: [] for k in ("ptype", "a", "b", "s", "n")}
    for sample, f in OW.FILES[set_]:
        c = OW.merged_cand(sample, f, T99)
        R, ptype, _ = pair_rows_k(c, kmap, ptypes)
        nt = len(c["t_ot"])
        ba, bb, bs = np.full(nt, -3), np.full(nt, -3), np.full(nt, np.nan, np.float32)
        if len(R["trk"]):
            sc = bst.inplace_predict(OW.pair_features(c, R))
            od = np.lexsort((-sc, R["trk"]))
            tr_ = R["trk"][od]
            st = np.r_[0, np.flatnonzero(np.diff(tr_)) + 1]
            best = od[st]
            ba[R["trk"][best]], bb[R["trk"][best]], bs[R["trk"][best]] = R["a"][best], R["b"][best], sc[best]
        out["ptype"].append(ptype), out["a"].append(ba), out["b"].append(bb), out["s"].append(bs)
        out["n"].append(np.bincount(R["trk"], minlength=nt) if len(R["trk"]) else np.zeros(nt, int))
    return {k: np.concatenate(v) for k, v in out.items()}


def pair_member_arrays(Pc, thr, set_):
    """Per track and outer surface: a cluster chosen, the chosen cluster's own flag, from a pair choice at thr."""
    own_c, any_c = [], []
    i0 = 0
    for sample, f in OW.FILES[set_]:
        c = OW.merged_cand(sample, f, T99)
        nt = len(c["t_ot"])
        sl = slice(i0, i0 + nt)
        oc, ac = np.zeros((nt, 8), bool), np.zeros((nt, 8), bool)
        take = Pc["s"][sl] >= thr
        for p, (s1, s2) in enumerate(OW.PAIRS.values()):
            mp = (Pc["ptype"][sl] == p) & take
            for si, x in ((s1, Pc["a"][sl]), (s2, Pc["b"][sl])):
                ch = mp & (x >= 0)
                ac[ch, si] = True
                oc[ch, si] = c["own"][np.maximum(x[ch], 0)]
        own_c.append(oc), any_c.append(ac)
        i0 += nt
    return np.concatenate(own_c), np.concatenate(any_c)


def disc_right(own_c, any_c, A, mask):
    """Right pair on the disc pair (ID3 and ID4 members right) over the masked tracks."""
    r = np.ones(len(own_c), bool)
    for si in (6, 7):
        cr = A["cross"][:, si]
        r &= np.where(cr, np.where(any_c[:, si], own_c[:, si], ~A["has_own"][:, si]), True)
    return float(r[mask].mean()), float(np.sqrt(r[mask].mean() * (1 - r[mask].mean()) / max(mask.sum(), 1)))


def get_pair(name, kmap, ptypes):
    """The pair forest: loaded if it was trained already (nothing is overwritten), else trained."""
    import xgboost as xgb
    p_ = os.path.join(OD, f"{name}.ubj")
    if os.path.exists(p_):
        bst = xgb.Booster(model_file=p_)
        df = bst.trees_to_dataframe()
        inf = {"split nodes": int((df.Feature != "Leaf").sum()), "loaded": True}
    else:
        bst, inf = train_pair(name, kmap, ptypes)
    bst.set_param({"nthread": 3})
    return bst, inf


def pairpoint(a):
    """One point of the disc pair ranker grid (or, with --everywhere, the pair ranker on both pairs at 4 x 4): the
    threshold scan on validation. One process per point (memory)."""
    disk_guard()
    Av = tables("val")
    mval = Av["truth"][:, 0] > 0
    if a.everywhere:
        kmap, ptypes, name = {2: 4, 3: 4, 6: 4, 7: 4}, (0, 1), "slots_pair_all_4x4"
    else:
        kmap, ptypes, name = {2: 4, 3: 4, 6: a.k3, 7: a.k4}, (1,), f"slots_pair_disc_{a.k3}x{a.k4}"
    bst, inf = get_pair(name, kmap, ptypes)
    Pv = pair_choice_k(bst, kmap, ptypes, "val")
    scan = {}
    for th in PTH:
        oc, ac = pair_member_arrays(Pv, th, "val")
        if a.everywhere:
            r = np.ones(len(oc), bool)
            for si in OUTER:
                cr = Av["cross"][:, si]
                r &= np.where(cr, np.where(ac[:, si], oc[:, si], ~Av["has_own"][:, si]), True)
            mm = mval & (Pv["ptype"] >= 0)
            scan[th] = [float(r[mm].mean()), float(np.sqrt(r[mm].mean() * (1 - r[mm].mean()) / mm.sum()))]
        else:
            scan[th] = list(disc_right(oc, ac, Av, mval & (Pv["ptype"] == 1)))
    th = max(PTH, key=lambda x: scan[x][0])
    out = {"forest": inf, "candidates": (kmap[6] + 1) * (kmap[7] + 1) - 1, "threshold scan (validation)": scan, "threshold": th,
           "right pair, validation": scan[th]}
    json.dump(out, open(os.path.join(OD, f"{name}.json"), "w"), indent=1)
    print(time.strftime("%H:%M:%S"), name, json.dumps(out), flush=True)


def pairs(a):
    """The choice of (k3, k4): the smallest candidate count within one binomial error of the grid's best (validation)."""
    grid = list(GRID)
    if (RULE[6], RULE[7]) not in grid:
        grid.append((RULE[6], RULE[7]))
    res = {"grid": {f"{k3}x{k4}": json.load(open(os.path.join(OD, f"slots_pair_disc_{k3}x{k4}.json"))) for k3, k4 in grid}}
    bk = max(res["grid"], key=lambda x: res["grid"][x]["right pair, validation"][0])
    best, err = res["grid"][bk]["right pair, validation"]
    ok = [k for k, v in res["grid"].items() if v["right pair, validation"][0] >= best - err]
    res["chosen (k3 x k4)"] = min(ok, key=lambda k: (res["grid"][k]["candidates"], k))
    res["everywhere"] = json.load(open(os.path.join(OD, "slots_pair_all_4x4.json")))
    json.dump(res, open(os.path.join(OD, "slots_pairs.json"), "w"), indent=1)
    print(json.dumps({k: {kk: vv["right pair, validation"] for kk, vv in v.items()} if k == "grid" else v for k, v in res.items()}), flush=True)


def layoutsel(a):
    """Selection files for the chain: the disc pair layout (singles of the rule on IL3 / IL4, the chosen disc pair
    ranker on ID3 / ID4) and the pair ranker everywhere; chosen members get score 1, none gets no choice."""
    import xgboost as xgb
    P_ = json.load(open(os.path.join(OD, "slots_pairs.json")))
    k3, k4 = (int(x) for x in P_["chosen (k3 x k4)"].split("x"))
    lines = {"slots_b": ({2: 4, 3: 4, 6: k3, 7: k4}, (1,), f"slots_pair_disc_{k3}x{k4}", P_["grid"][f"{k3}x{k4}"]["threshold"]),
             "slots_pairall": ({2: 4, 3: 4, 6: 4, 7: 4}, (0, 1), "slots_pair_all_4x4", P_["everywhere"]["threshold"]),
             "slots_b44": ({2: 4, 3: 4, 6: 4, 7: 4}, (1,), "slots_pair_disc_4x4", P_["grid"]["4x4"]["threshold"])}
    for nm, (kmap, ptypes, mod, thr) in lines.items():
        if os.path.exists(os.path.join(OD, f"sel_{nm}_htt_f05.npz")):
            continue
        bst = xgb.Booster(model_file=os.path.join(OD, f"{mod}.ubj"))
        bst.set_param({"nthread": 3})
        for set_ in ("val", "test"):
            Pc = pair_choice_k(bst, kmap, ptypes, set_)
            i0 = 0
            for sample, f in OW.FILES[set_]:
                S = dict(np.load(os.path.join(OD, f"sel_slots_a_{sample}_f{f:02d}.npz")))
                nt = len(S["i1"])
                sl = slice(i0, i0 + nt)
                take = Pc["s"][sl] >= thr
                for p, (s1, s2) in enumerate(OW.PAIRS.values()):
                    if p not in ptypes:
                        continue
                    for si, x in ((s1, Pc["a"][sl]), (s2, Pc["b"][sl])):
                        mp = Pc["ptype"][sl] == p
                        ch = mp & take & (x >= 0)
                        S["i1"][mp, si], S["s1"][mp, si] = -1, np.nan
                        S["i2"][mp, si], S["s2"][mp, si] = -1, np.nan
                        S["i1"][ch, si], S["s1"][ch, si] = x[ch], 1.0
                    # a track of this pair type has no choice on the other pair's surfaces (not crossed)
                np.savez_compressed(os.path.join(OD, f"sel_{nm}_{sample}_f{f:02d}.npz"), **S)
                i0 += nt
        print(time.strftime("%H:%M:%S"), "layout selections", nm, kmap, thr, flush=True)


# ==================================================================================================== ranking quality
def sel_member_arrays(name, set_, today=False):
    own_c, any_c = [], []
    for sample, f in OW.FILES[set_]:
        if today:
            c = rank.load_file(sample, f)
            S = np.load(os.path.join(drb.OUT, "eval", f"sel_{OW.R0SEL}_{sample}_f{f:02d}.npz"))
        else:
            c = OW.merged_cand(sample, f, T99)
            S = np.load(os.path.join(OD, f"sel_{name}_{sample}_f{f:02d}.npz"))
        ch = (S["i1"] >= 0) & (S["s1"] >= THR)
        oc = ch & c["own"][np.maximum(S["i1"], 0)]
        ch[:, [0, 1, 4, 5]] = False
        oc[:, [0, 1, 4, 5]] = False
        own_c.append(oc), any_c.append(ch)
    return np.concatenate(own_c), np.concatenate(any_c)


def quality(a):
    """Per layout: member right and own kept per surface; right outer choice per pair type and over all tracks; at |eta|
    1.6-2.0 and above 2.4; paired differences against today, event bootstrap (200 draws)."""
    res = {}
    for set_ in ("val", "test"):
        A = tables(set_)
        m = A["truth"][:, 0] > 0
        nt = len(m)
        cross = A["cross"]
        first = np.full(nt, -1)
        for si in (7, 6, 3, 2):
            first = np.where(cross[:, si], si, first)
        ptype = np.where(np.isin(first, (2, 3)), 0, np.where(np.isin(first, (6, 7)), 1, -1))
        L = {"today (98 %, 8 / 4 / 8 / 4)": sel_member_arrays(None, set_, today=True),
             "99 % at 8 / 4 / 16 / 8": sel_member_arrays("slots_ref99", set_),
             "single scorers at the rule's counts": sel_member_arrays("slots_a", set_),
             "single scorers on IL3 / IL4, disc pair ranker on ID3 + ID4": sel_member_arrays("slots_b", set_),
             "single scorers on IL3 / IL4, disc pair ranker 4 x 4 (alternative)": sel_member_arrays("slots_b44", set_),
             "pair ranker everywhere (4 x 4)": sel_member_arrays("slots_pairall", set_)}
        for n_ in ("slots_pooled_n50", "slots_pooled_n100"):
            if os.path.exists(os.path.join(OD, f"sel_{n_}_htt_f05.npz")):
                L[f"pooled forest, {n_.split('_n')[1]} trees"] = sel_member_arrays(n_, set_)
        ev = (A["sample"] * 10 ** 6 + A["ids"][:, 0] * 1000 + A["ids"][:, 1]).astype(np.int64)
        uev, inv = np.unique(ev, return_inverse=True)
        oix = np.argsort(inv, kind="stable")
        bounds = np.r_[0, np.cumsum(np.bincount(inv))]
        rng = np.random.default_rng(7)
        draws = [np.concatenate([oix[bounds[e]:bounds[e + 1]] for e in rng.integers(0, len(uev), len(uev))]) for _ in range(200)]
        ae = np.abs(A["ids"][:, 4])
        regions = {"all": m, "|η| 1.6-2.0": m & (ae >= 1.6) & (ae < 2.0), "|η| above 2.4": m & (ae >= 2.4)}
        metr = {}
        for nm, (oc, ac) in L.items():
            right = np.where(cross, np.where(ac, oc, ~A["has_own"]), True)
            mt = {}
            for rn, mr in regions.items():
                for pn, pm in (("barrel pair", ptype == 0), ("disc pair", ptype == 1), ("all tracks", ptype >= 0)):
                    mm = mr & pm
                    mt[f"{rn} | {pn} | right outer choice"] = (right[:, OUTER].all(1), mm)
                for si in OUTER:
                    mm = mr & cross[:, si]
                    mt[f"{rn} | {SNAME[si]} | own kept"] = (oc[:, si], mm)
                    mt[f"{rn} | {SNAME[si]} | member right"] = (right[:, si], mm)
            metr[nm] = mt
        ref = "today (98 %, 8 / 4 / 8 / 4)"
        out = {}
        for nm, mt in metr.items():
            q = {}
            for key, (v, mm) in mt.items():
                n = int(mm.sum())
                p_ = float(v[mm].mean()) if n else float("nan")
                e = {"value": p_, "error": float(np.sqrt(p_ * (1 - p_) / n)) if n else float("nan"), "n": n}
                if nm != ref and n:
                    v0 = metr[ref][key][0]
                    dif = v.astype(float) - v0.astype(float)
                    e["vs today"] = float(dif[mm].mean())
                    bs = [dif[d][mm[d]].mean() for d in draws]
                    e["vs today error"] = float(np.std(bs))
                q[key] = e
            out[nm] = q
        res[set_] = out
    json.dump(res, open(os.path.join(OD, "slots_quality.json"), "w"), indent=1)
    for nm, q in res["test"].items():
        print(nm, {k: (round(100 * v["value"], 2), round(100 * v.get("vs today", np.nan), 2), round(100 * v.get("vs today error", np.nan), 2))
                   for k, v in q.items() if k.startswith("all |") and "choice" in k})


# ==================================================================================================== the chain lines
def scells(a):
    """Today's 27-fit form, the 99 % line at 8 / 4 / 16 / 8, and the two resized layouts in the 27-fit form (pre-fix),
    paired against today's 27-fit form and against the 99 % line."""
    import combi
    import fitc
    set_ = a.set
    D = fitc.load_role(combi.set_files(set_), [])
    ids = D["ids"][:, :3].astype(np.int32)
    F, fids, _ = combi.load_fs(set_)
    assert np.array_equal(fids, ids)
    REF = "today's 27-fit form"
    est = {"seedlessRefit": D["refit"][:, :5], REF: D["ot"] + combi.pick_keys(F, OW.CH_OUT, combi.FS_IN, combi.PHI)[2]["d"].astype(np.float64)}
    lab = {"wide0.99": "99 % at 8 / 4 / 16 / 8", "slots_a": "single scorers at the rule's counts",
           "slots_b": "single scorers on IL3 / IL4, disc pair ranker on ID3 + ID4", "slots_pairall": "pair ranker everywhere (4 x 4)",
           "slots_b44": "single scorers on IL3 / IL4, disc pair ranker 4 x 4 (alternative)"}
    for tag in a.names:
        V, vids = OW.load_chain(os.path.join(OD, f"wchain_{tag}_{set_}.npz"), OW.CH_OUT)
        assert np.array_equal(vids, ids)
        est[lab[tag]] = D["ot"] + combi.pick_keys(V, OW.CH_OUT, combi.FS_IN, combi.PHI)[2]["d"].astype(np.float64)
    pairs = [(lab[t], lab["wide0.99"]) for t in a.names if t != "wide0.99"]
    n1 = int((D["sample"] == 0).sum())
    res = {}
    for lb, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Ds = {k: v[sl] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(D["ot"])}
        res[lb] = combi.evaluate2(Ds, {n: e[sl] for n, e in est.items()}, REF, a.nboot, pairs)
    json.dump(res, open(os.path.join(OD, f"slots_cells_{set_}.json"), "w"), indent=1)
    W = res["combined"]
    for n in est:
        w = W[n]
        v = w["prompt z0"].get("vs today")
        s_ = (f" | vs 27-fit today: bc {w['b/c d0']['vs today']['core']:+.2f}±{w['b/c d0']['vs today']['core_err']:.2f} z0 {v['core']:+.2f}±{v['core_err']:.2f} "
              f"w95 {v['w95']:+.0f}±{v['w95_err']:.0f} displ {w['displaced d0']['vs today']['core']:+.0f}±{w['displaced d0']['vs today']['core_err']:.0f} "
              f"pd0 {w['prompt d0']['vs today']['core']:+.2f}±{w['prompt d0']['vs today']['core_err']:.2f}") if v else ""
        print(f"  {n:62s} bc {w['b/c d0']['core']:5.1f} z0 {w['prompt z0']['core']:6.1f} ({w['prompt z0']['w95']:5.0f}) displ {w['displaced d0']['core']:5.0f} pd0 {w['prompt d0']['core']:5.1f}{s_}")


# ==================================================================================================== tables
LUT_PER_INSTANCE = 4000                          # 12 LUTs per trained node at about 330 nodes
VP_LUT, VU_LUT, VP_DSP = 3_360_896, 1_728_000, 14_352


def lines_cost():
    """[E] per layout: forest instances per pipeline, pair candidates (2 multiplications each), the deepest choice."""
    P_ = json.load(open(os.path.join(OD, "slots_pairs.json")))
    k3, k4 = (int(x) for x in P_["chosen (k3 x k4)"].split("x"))
    lev = lambda n: int(np.ceil(np.log2(max(n, 1))))                                  # noqa: E731
    R_ = RULE
    rows = [("today (98 %, 8 / 4 / 8 / 4)", 24, 0, max(lev(8), lev(4)), "per surface: 8 / 4 / 8 / 4"),
            ("99 % at 8 / 4 / 16 / 8", 36, 0, lev(16), "per surface: 8 / 4 / 16 / 8"),
            ("single scorers at the rule's counts", sum(R_.values()), 0, max(lev(R_[s]) for s in OUTER),
             f"per surface: {R_[2]} / {R_[3]} / {R_[6]} / {R_[7]}"),
            (f"single scorers on IL3 / IL4, disc pair ranker {k3} x {k4} (chosen)", R_[2] + R_[3] + (k3 + 1) * (k4 + 1) - 1, (k3 + 1) * (k4 + 1) - 1,
             max(lev(R_[2]), lev(R_[3]), lev((k3 + 1) * (k4 + 1) - 1)), f"IL3 {R_[2]}, IL4 {R_[3]}, disc pairs {(k3 + 1) * (k4 + 1) - 1}"),
            ("single scorers on IL3 / IL4, disc pair ranker 4 x 4 (alternative)", R_[2] + R_[3] + 24, 24, max(lev(R_[2]), lev(R_[3]), lev(24)), f"IL3 {R_[2]}, IL4 {R_[3]}, disc pairs 24"),
            ("pair ranker everywhere (4 x 4, reference)", 24, 24, lev(24), "24 pair candidates, shared by both pair types"),
            ("pooled single-scorer forest at the rule's counts", max(R_[2] + R_[3], R_[6] + R_[7]), 0, max(lev(R_[s]) for s in OUTER),
             f"a pool of max({R_[2]} + {R_[3]}, {R_[6]} + {R_[7]}) instances")]
    out = []
    for nm, inst, pc, lv, how in rows:
        unit = 2 * inst * LUT_PER_INSTANCE
        out.append({"line": nm, "instances per pipeline": inst, "layout": how, "LUTs per unit": unit, "VP1802 %": 100 * unit / VP_LUT,
                    "VU13P %": 100 * unit / VU_LUT, "pair-input DSPs per unit": 2 * 2 * pc, "choice levels": lv, "levels against today": lv - 3,
                    "board, 3 units on 4 pipelines: LUT points added": 100 * (inst - 24) * 4 * LUT_PER_INSTANCE / VP_LUT})
    return out


def sreport(a):
    J = lambda n: json.load(open(os.path.join(OD, n)))                                # noqa: E731
    C, Pq, Q = J("slots_curve.json"), J("slots_pairs.json"), J("slots_quality.json")
    L = ["# Outer slot counts for the 99 % window: tables", "",
         "Companion of `TRAINING_STUDY.md`, section \"Outer slot counts for the 99 % window, with and without the disc pair ranker\". Today's geometry",
         "(before the fix package). Matched tracks; validation = TTbar 8 + H→ττ 4, test = TTbar 9, 10 + H→ττ 5. [M] unless marked [E].", ""]
    for set_ in ("val", "test"):
        L += [f"## 1. Own cluster in the 99 % window but beyond the nearest k slots, % of crossings ({'validation' if set_ == 'val' else 'test'})", "",
              "| surface | crossings | outside the window | " + " | ".join(f"k = {k}" for k in range(1, 17)) + " | k = 20 | k = 24 |", "|---|---|---|" + "---|" * 18]
        for si in OUTER:
            e = C[set_][SNAME[si]]
            n = e["crossings"]
            ks = list(range(1, 17)) + [20, 24]
            cells_ = []
            for k in ks:
                v = f"{100 * e['own beyond the nearest k'][k - 1] / n:.2f}"
                cells_.append(f"**{v}**" if k == RULE[si] else v)
            L.append(f"| {SNAME[si]} | {n:,} | {100 * e['own outside the window'] / n:.2f} | " + " | ".join(cells_) + " |")
        L += ["", "Clusters in the window, 50 / 90 / 99 / 99.9 % points and the largest: " + "; ".join(
            f"{SNAME[si]} " + " / ".join(f"{x:.0f}" for x in C[set_][SNAME[si]]["window count quantiles 50 / 90 / 99 / 99.9 %"]) + f", {C[set_][SNAME[si]]['window count max']}" for si in OUTER) + ".", "",
            "Crossing patterns of the outer surfaces (matched tracks crossing at least one): " + "; ".join(f"{k} {v:,}" for k, v in C[set_]["crossing patterns"].items()) + ".", ""]
    L += [f"**The rule's counts (validation, own beyond the slots ≤ 0.1 % of crossings):** IL3 {RULE[2]}, IL4 {RULE[3]}, ID3 {RULE[6]}, ID4 {RULE[7]} (bold above).", "",
          "## 2. The disc pair ranker grid (validation; right pair on all disc-pair tracks)", "", "| nearest k3 × k4 | candidates | threshold | right pair | split nodes |", "|---|---|---|---|---|"]
    for k, v in Pq["grid"].items():
        L.append(f"| {k.replace('x', ' × ')}{' (chosen)' if k == Pq['chosen (k3 x k4)'] else ''} | {v['candidates']} | {v['threshold']} | {100 * v['right pair, validation'][0]:.2f} ± {100 * v['right pair, validation'][1]:.2f} % | {v['forest']['split nodes']} |")
    ev = Pq["everywhere"]
    L += ["", f"The pair ranker everywhere (4 × 4, both pairs, shared forest): threshold {ev['threshold']}, right outer choice {100 * ev['right pair, validation'][0]:.2f} ± {100 * ev['right pair, validation'][1]:.2f} % (validation, all tracks).", ""]
    keys = [("all | barrel pair | right outer choice", "right, barrel pair"), ("all | disc pair | right outer choice", "right, disc pair"), ("all | all tracks | right outer choice", "right, all tracks"),
            ("|η| 1.6-2.0 | all tracks | right outer choice", "right, \\|η\\| 1.6-2.0"), ("|η| above 2.4 | all tracks | right outer choice", "right, \\|η\\| above 2.4")]
    keys2 = [(f"all | {SNAME[si]} | own kept", f"own kept {SNAME[si]}") for si in OUTER] + [(f"all | {SNAME[si]} | member right", f"member right {SNAME[si]}") for si in OUTER]
    for set_ in ("test", "val"):
        for kk, title in ((keys, "right outer choice"), (keys2, "own kept and member right per surface")):
            L += [f"## 3. Ranking quality per layout, {title} ({'test' if set_ == 'test' else 'validation'}; %, change against today ± event-bootstrap paired error)", "",
                  "| layout | " + " | ".join(t for _, t in kk) + " |", "|---|" + "---|" * len(kk)]
            for nm, q in Q[set_].items():
                L.append(f"| {nm} | " + " | ".join(f"{100 * q[k]['value']:.2f}" + (f" ({100 * q[k]['vs today']:+.2f} ± {100 * q[k]['vs today error']:.2f})" if "vs today" in q[k] else "") for k, _ in kk) + " |")
            L.append("")
    L += ["## 4. Cost per layout [E]", "", "4k LUTs per forest instance (12 LUTs per trained node at about 330 nodes); two multiplications per pair candidate; about one clock per comparator level.", "",
          "| line | slots / candidates | instances per pipeline | LUTs per unit (2 pipelines) | % VP1802 per unit | % VU13P per unit | pair-input DSPs per unit | deepest choice (levels; today 3) | VP1802 board, 3 units on 4 pipelines: LUT points against today |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in lines_cost():
        L.append(f"| {r['line']} | {r['layout']} | {r['instances per pipeline']} | {r['LUTs per unit'] / 1000:.0f}k | {r['VP1802 %']:.1f} % | {r['VU13P %']:.1f} % | {r['pair-input DSPs per unit']} | "
                 f"{r['choice levels']} ({r['levels against today']:+d}) | {r['board, 3 units on 4 pipelines: LUT points added']:+.1f} |")
    for set_ in ("test", "val"):
        p_ = os.path.join(OD, f"slots_cells_{set_}.json")
        if not os.path.exists(p_):
            continue
        Wc = J(f"slots_cells_{set_}.json")["combined"]
        L += ["", f"## 5. The chain, pre-fix ({'test' if set_ == 'test' else 'validation'}, combined): the 27-fit form; value, change against today's 27-fit form, and against the 99 % line at 8 / 4 / 16 / 8 (± paired error, µm)", "",
              "| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |", "|---|---|---|---|---|---|"]
        for nm, e in Wc.items():
            def cell(m, k="core", d=1):
                v = e[m][k]
                if not np.isfinite(v):
                    return "—"
                t_ = e[m].get("vs today")
                r_ = e[m].get("vs 99 % at 8 / 4 / 16 / 8")
                s_ = f"{v:.{d}f}"
                if t_ and np.isfinite(t_[k]):
                    s_ += f" ({t_[k]:+.{d}f} ± {t_[k + '_err']:.{d}f}"
                    s_ += (f"; {r_[k]:+.{d}f} ± {r_[k + '_err']:.{d}f})" if r_ and np.isfinite(r_[k]) else ")")
                return s_
            L.append(f"| {nm} | {cell('b/c d0')} | {cell('prompt z0')} | {cell('prompt z0', 'w95', 0)} | {cell('prompt d0')} | {cell('displaced d0', 'core', 0)} |")
    txt = "\n".join(L) + "\n"
    open(os.path.expanduser("~/smartpixels/doc-archive/br-gbl/tables_outer_slots.md"), "w").write(txt)
    json.dump(lines_cost(), open(os.path.join(OD, "slots_cost.json"), "w"), indent=1)
    print(txt[-4000:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["curve", "singles", "pairpoint", "pairs", "pooled", "layoutsel", "quality", "scells", "sreport"])
    ap.add_argument("--k3", type=int, default=4)
    ap.add_argument("--k4", type=int, default=4)
    ap.add_argument("--everywhere", action="store_true")
    ap.add_argument("--set", default="val", choices=["val", "test"])
    ap.add_argument("--names", nargs="*", default=[])
    ap.add_argument("--nboot", type=int, default=200)
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx", "run with DRB_SPLIT=mixed"
    if a.cmd != "curve" and RULE is None:
        raise SystemExit("run curve first")
    globals()[a.cmd](a)


if __name__ == "__main__":
    main()
