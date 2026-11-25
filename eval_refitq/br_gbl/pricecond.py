"""Displacement-dependent leave-out price (and top-choice inner score threshold) for the BR-GBL chain, 2026-11-24.

The inner 3 x 3 keeps the combination with the lowest chi2 + price x (surfaces left empty). Here the price depends on
how displaced the track looks after the FIRST-STAGE fit (OT seed + outer clusters, broken-line step 1): a low price
when |d0_step1| / sigma_step1 >= cut, else 100. The same condition raises the inner score threshold of the
top-choice form. Only first-stage quantities enter the condition: no truth, no track-MVA output.
Plan (pre-declared): doc-archive/br-gbl/PRICE_CONDITION_PLAN.md. Reported chain: broken-line step 1 and final fit,
slots 8/4/8/4, threshold 0.1, high price 100, mixed training (DRB_SPLIT=mixed).

  DRB_SPLIT=mixed python -B pricecond.py s1var   --ranker R            # first-stage d0, sigma, chi2 for every role file
  DRB_SPLIT=mixed python -B pricecond.py choice  --ranker R --on SET    # step-2 choice from the SAVED step-2 forests
  DRB_SPLIT=mixed python -B pricecond.py explore --ranker R            # training files only: what separates displaced
  DRB_SPLIT=mixed python -B pricecond.py combos  --ranker R --set val|test   # 9 inner combinations + top choice at
                                                                             # raised inner thresholds (estimates only)
  DRB_SPLIT=mixed python -B pricecond.py tune    --ranker R            # validation only: grid, pick (frozen JSON)
  DRB_SPLIT=mixed python -B pricecond.py test    --ranker R            # test files, once, with the frozen pick
Outputs: /Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/eval/pcond_*.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
from scipy.stats import chi2 as CHI2

import drb
import fitc
import partb
import rank
from build_table import disk_guard
from check_slots import classes
from partb import INNER, THR

HF, PR, DI = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
SUF = "_g"                                            # the reported chain: broken-line step 1
SLOTS = "8-4-8-4"
EV = os.path.join(drb.OUT, "eval")
HEAVY_LOCK = os.path.expanduser("~/smartpixels/heavy_lane/heavy.lock")
SETS = {"val": [("TTbar", "val"), ("H->tautau", "val_htt")], "test": [("TTbar", "test"), ("H->tautau", "test_htt")]}
TLIST = [0.2, 0.3, 0.5, 0.7, 0.9, np.inf]            # raised inner score thresholds of the top-choice form (inf = no inner)
CUTS = [2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0]      # |d0_step1| / sigma_step1 cuts
PLO = [0.0, 4.0, 9.21, 16.0, 30.0, 50.0]               # low prices (the high price stays 100)
PHI = 100.0
PLAN = os.path.join(drb.DOC, "PRICE_CONDITION_PLAN.md")


def heavy_lane_free():
    """The machine's heavy-lane lock: refuse to start while a live process holds it."""
    if not os.path.exists(HEAVY_LOCK):
        return True
    try:
        pid = int(json.load(open(HEAVY_LOCK)).get("pid", 0))
    except (ValueError, json.JSONDecodeError):
        return True
    if not pid:
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return False


def key_of(ids):
    return ids[:, 1].astype(np.int64) * 100000 + ids[:, 2].astype(np.int64)


# ---------------------------------------------------------------------------------------------------- first stage
def s1var(a):
    """Recompute the broken-line step 1 exactly as partb.step1_gbl and keep, per track, what the condition may use:
    the first-stage d0, its uncertainty from the model (per track) and as a table entry, the first-stage chi2 and its
    number of coordinates, the OT seed's own d0, pT and eta. The step-1 estimate is checked against the stored one."""
    import fu2
    from fu2b import PT4, PT8
    from fu2c import SPLIT_R, with_code
    from fu3 import FullTable
    R = a.ranker
    tr = fu2.load(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])] for s in range(4)])
    T = FullTable(PT4, M, rmed, True)
    trm = {k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}
    for k in "UVRZ":
        A_ = trm[f"truth|{k}"].copy()
        A_[:, INNER] = np.nan
        trm[f"truth|{k}"] = A_
    trm = with_code(trm, trm["truth|R"], trm["truth|Z"])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    del tr, trm
    A, B = AB

    def one(sample, f):
        D = fu2.load([(sample, f)], [R])
        c = rank.load_file(sample, f)
        s_ = np.load(os.path.join(EV, f"sel_{R}_{sample}_f{f:02d}.npz"))
        U, V, Rr = (D[f"{R}|{k}"].copy() for k in "UVR")
        Z = np.where(s_["i1"] >= 0, c["rz"][np.maximum(s_["i1"], 0), 1], np.nan).astype(np.float64)
        drop = ~(D[R + "|s1"] >= THR)
        drop[:, INNER] = True
        for A_ in (U, V, Rr, Z):
            A_[drop] = np.nan
        E = with_code(D, Rr, Z)
        kt = key_of(E["ids"])
        assert len(np.unique(kt)) == len(kt)
        order = np.argsort(kt)
        red = np.zeros(len(kt))

        def cb(ids, S, K, Pinv):
            pos = order[np.searchsorted(kt[order], key_of(ids))]
            red[pos] = np.einsum("ni,nij,nj->n", K[:, 0, :], np.linalg.inv(Pinv), K[:, 0, :])

        d, chi2, nc = M.estimate(E, U, V, Rr, Z, table=T, cb=cb)
        eb = np.minimum((np.abs(D["ids"][:, 4]) / 0.1).astype(int), fu2.N_ETA - 1)
        pt = D["ids"][:, 3]
        var_prior = A[eb, 0, 0] + B[eb, 0, 0] / pt ** 2
        var = var_prior - red
        pat = (np.isfinite(U) * (1 << np.arange(8))).sum(1)
        stored = np.load(os.path.join(EV, f"step1_{R}{SUF}_{sample}_f{f:02d}.npz"))
        diff = float(np.abs(D["ot"] + d - stored["par"]).max())
        return {"ids": D["ids"][:, :3].astype(np.int32), "sample": D["sample"].astype(np.int8), "pt": pt, "eta": D["ids"][:, 4],
                "d0_s1": (D["ot"] + d)[:, 0], "z0_s1": (D["ot"] + d)[:, 1], "d0_ot": D["ot"][:, 0], "nc": nc.astype(np.int8),
                "chi2": np.where(nc > 0, chi2, np.nan), "var_model": var, "var_prior": var_prior, "pat": pat.astype(np.int16),
                "code": E["ids"][:, 5].astype(np.int16), "eb": eb.astype(np.int8),
                "pb4": np.clip(np.searchsorted(PT4, pt, side="right") - 1, 0, 3).astype(np.int8),
                "pb8": np.clip(np.searchsorted(PT8, pt, side="right") - 1, 0, 7).astype(np.int8)}, diff

    # pass 1: the sigma tables from the training files (model variance averaged per key; no truth)
    tab = {4: {}, 8: {}}
    for sample, f in drb.SPLIT["train"] + drb.SPLIT["train_htt"]:
        o, _ = one(sample, f)
        for nb in (4, 8):
            kk = np.column_stack([o["eb"], o[f"pb{nb}"], o["pat"], o["code"]]).astype(np.int64)
            u, inv = np.unique(kk, axis=0, return_inverse=True)
            s1 = np.bincount(inv.ravel(), weights=o["var_model"])
            n1 = np.bincount(inv.ravel())
            for row, sv, nv in zip(map(tuple, u.tolist()), s1, n1):
                a_ = tab[nb].setdefault(row, [0.0, 0])
                a_[0] += sv
                a_[1] += int(nv)
    info = {"sigma_table_keys": {str(nb): sum(1 for v in tab[nb].values() if v[1] >= 20) for nb in (4, 8)}, "files": {}}
    # pass 2: every role file
    for sample, f in partb.ALLF:
        o, diff = one(sample, f)
        for nb in (4, 8):
            kk = np.column_stack([o["eb"], o[f"pb{nb}"], o["pat"], o["code"]]).astype(np.int64)
            v = np.array([(tab[nb].get(tuple(r), [0.0, 0])) for r in kk.tolist()], dtype=object)
            cnt = np.array([x[1] for x in v])
            mean = np.array([x[0] / x[1] if x[1] else np.nan for x in v], dtype=np.float64)
            fb = cnt < 20
            o[f"sig_t{nb}"] = np.sqrt(np.where(fb, o["var_model"], mean))
            o[f"fb_t{nb}"] = fb
        o["sig_model"] = np.sqrt(o["var_model"])
        np.savez_compressed(os.path.join(EV, f"pcond_s1_{R}{SUF}_{sample}_f{f:02d}.npz"), **o)
        info["files"][f"{sample}{f}"] = {"tracks": int(len(o["pt"])), "max_abs_diff_step1_par_cm": diff,
                                         "fallback_t4": float(o["fb_t4"].mean()), "fallback_t8": float(o["fb_t8"].mean()),
                                         "var_nonpositive": int((o["var_model"] <= 0).sum())}
        print(sample, f, info["files"][f"{sample}{f}"], flush=True)
    json.dump(info, open(os.path.join(EV, f"pcond_s1_{R}{SUF}.json"), "w"), indent=1)


def load_s1(R, files):
    parts = [dict(np.load(os.path.join(EV, f"pcond_s1_{R}{SUF}_{s}_f{f:02d}.npz"))) for s, f in files]
    return {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}


# ---------------------------------------------------------------------------------------------------- step 2 (predict only)
def choice(a):
    """partb.step2's choice part with the forests read from models/ (nothing retrained, nothing overwritten)."""
    import xgboost as xgb
    partb.SUF = SUF
    R = a.ranker
    slots = dict(zip(INNER, [int(x) for x in SLOTS.split("-")]))
    tag = f"{R}{SUF}_slots{SLOTS}"
    models = {}
    for si in INNER:
        b = xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{tag}_{drb.NAME[drb.SURF[si]]}.ubj"))
        b.set_param({"nthread": 3})
        models[si] = b
    tf = drb.SPLIT[a.on]
    D = fitc.load_role(tf, [R])
    Bk = {k: D[f"{R}|{k}"].copy() for k in "UVRO"}
    B2 = {k: D[f"{R}|2|{k}"].copy() for k in "UVRO"}
    s1, s2 = D[R + "|s1"].copy(), D[R + "|s2"].copy()
    BZ, BZ2 = np.full(Bk["U"].shape, np.nan), np.full(Bk["U"].shape, np.nan)
    off = 0
    for sample, f in tf:
        c = partb.load2(sample, f, R, slots)
        nt = len(c["t_ot"])
        score = np.zeros(len(c["trk"]), np.float32)
        for si in INNER:
            k = np.flatnonzero(c["sidx"] == si)
            if len(k):
                score[k] = models[si].inplace_predict(partb.feats2(c, k))
        i1, i2, q1, q2 = rank.top2({"trk": c["trk"], "sidx": c["sidx"], "t_ot": c["t_ot"]}, score)
        sl = slice(off, off + nt)
        for idx, Tt, q, Q in ((i1, Bk, q1, s1), (i2, B2, q2, s2)):
            okc = idx >= 0
            j = np.maximum(idx, 0)
            for si in INNER:
                Tt["U"][sl, si] = np.where(okc[:, si], c["fot"][j[:, si], 0], np.nan)
                Tt["V"][sl, si] = np.where(okc[:, si], c["fot"][j[:, si], 1], np.nan)
                Tt["R"][sl, si] = np.where(okc[:, si], c["rz"][j[:, si], 0], np.nan)
                Tt["O"][sl, si] = okc[:, si] & c["own"][j[:, si]]
                Q[sl, si] = q[:, si]
        for idx, Zt in ((i1, BZ), (i2, BZ2)):
            for si in INNER:
                Zt[sl, si] = np.where(idx[:, si] >= 0, c["rz"][np.maximum(idx[:, si], 0), 1], np.nan)
        c1 = rank.load_file(sample, f)
        s_ = np.load(os.path.join(EV, f"sel_{R}_{sample}_f{f:02d}.npz"))
        for idx, Zt in ((s_["i1"], BZ), (s_["i2"], BZ2)):
            for si in partb.OUTER:
                Zt[sl, si] = np.where(idx[:, si] >= 0, c1["rz"][np.maximum(idx[:, si], 0), 1], np.nan)
        del c1, c
        off += nt
    out = dict(s1=s1, s2=s2, Z=BZ, Z2=BZ2, ids=D["ids"][:, :3].astype(np.int32), **{k: Bk[k] for k in "UVRO"},
               **{"2" + k: B2[k] for k in "UVRO"})
    np.savez_compressed(os.path.join(EV, f"pcond_choice_{tag}_{a.on}.npz"), **out)
    # check against partb's own choice file for the same set, where one exists (equality of arrays only)
    ref = os.path.join(EV, f"partb_choice_{tag}{'' if a.on == 'test' else '_' + a.on}.npz")
    if os.path.exists(ref):
        Zr = np.load(ref)
        same = {k: bool(np.array_equal(np.nan_to_num(out[k], nan=-7.0), np.nan_to_num(Zr[k], nan=-7.0))) for k in Zr.files}
        print("check against", os.path.basename(ref), same, flush=True)
        json.dump(same, open(os.path.join(EV, f"pcond_choice_{tag}_{a.on}_check.json"), "w"))
    print("choice", R, a.on, "tracks", off, flush=True)


# ---------------------------------------------------------------------------------------------------- the choice
def choose_general(cands, price):
    """Final choice among candidate combinations: cost = chi2 + price x (surfaces left empty) + offset.
    cands: list of dicts with d [n, 5], chi2 [n], nc [n], O [n, 8], used [n, 8], nskip [n]; optional "offset" [n]
    (added to the cost, default 0) and "ok" [n] (tracks for which the candidate exists, default all).
    price: scalar or [n] (per track, e.g. set by the first-stage condition).
    Ties go to the earlier candidate (as fu3.choose). A further candidate, for example the top choice of a second,
    displaced-trained inner ranker, is one more dict in the list: its fit, its chi2, its surfaces left empty and an
    optional offset; nothing else changes.
    -> index of the kept candidate per track, d, chi2, nc, O, used of the kept one."""
    n = len(cands[0]["chi2"])
    price = np.broadcast_to(np.asarray(price, dtype=np.float64), (n,))
    cost = np.full((len(cands), n), np.inf)
    for i, c in enumerate(cands):
        v = c["chi2"] + price * c["nskip"] + c.get("offset", 0.0)
        cost[i] = np.where(c.get("ok", True), v, np.inf)
    k = np.argmin(cost, axis=0)
    rows = np.arange(n)
    pick = lambda key: np.stack([c[key] for c in cands])[k, rows]           # noqa: E731
    return k, pick("d"), pick("chi2"), pick("nc"), pick("O"), pick("used")


def get_set(R, role):
    import fu2
    D = fu2.load(drb.SPLIT[role], [R])
    Zc = np.load(os.path.join(EV, f"pcond_choice_{R}{SUF}_slots{SLOTS}_{role}.npz"))
    assert np.array_equal(Zc["ids"], D["ids"][:, :3].astype(np.int32)), "choice and tables are not aligned"
    for k in "UVRO":
        D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
    D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
    return D


def combos(a):
    """The 9 inner combinations (fu3.all_options, as in fu5) and the top choice with raised inner score thresholds,
    on the combined set (TTbar first, then H->tautau). Estimates and bookkeeping only; nothing is evaluated here."""
    from fu2c import with_code
    from fu3 import all_options
    from fu4 import build, cat
    R = a.ranker
    F, M, T, ninfo = build(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    del F
    Dt = [get_set(R, role) for _, role in SETS[a.set]]
    n1 = len(Dt[0]["ot"])
    Dc = cat(Dt[0], Dt[1])
    del Dt
    estfn = lambda U, V, R_, Z: M.estimate(with_code(Dc, R_, Z), U, V, R_, Z, table=T)        # noqa: E731
    out = {"n1": n1}
    for k in ("ot", "truth", "ids", "has_own", "sample", "B|U", "B|s1", "B|O"):
        out[k] = Dc[k]
    out["refit"] = Dc["refit"][:, :5]
    for d, chi2, O, used, nskip, (oa, ob) in all_options(estfn, Dc, "B"):
        t = f"c{oa}{ob}"
        out[t + "_d"], out[t + "_chi2"], out[t + "_O"], out[t + "_used"], out[t + "_nskip"] = d, chi2, O, used, nskip.astype(np.int8)
    # top choice with inner threshold t (outer surfaces and every surface keep the 0.1 threshold as before)
    U1, V1, R1, Z1, O1 = (Dc[f"B|{k}"].copy() for k in "UVRZO")
    s1 = Dc["B|s1"]
    base = ~(s1 >= THR)
    for A_ in (U1, V1, R1, Z1):
        A_[base] = np.nan
    O1[base] = False
    for i, thr in enumerate(TLIST):
        U, V, R_, Z, O = U1.copy(), V1.copy(), R1.copy(), Z1.copy(), O1.copy()
        dr = np.zeros_like(base)
        dr[:, INNER] = ~(s1[:, INNER] >= thr)
        for A_ in (U, V, R_, Z):
            A_[dr] = np.nan
        O[dr] = False
        d, chi2, nc = estfn(U, V, R_, Z)
        t = f"t{i}"
        out[t + "_d"], out[t + "_chi2"], out[t + "_O"], out[t + "_used"] = d, np.where(np.isfinite(chi2), chi2, 0.0), O, np.isfinite(U)
        out[t + "_nskip"] = (np.isfinite(U1[:, INNER]) & ~np.isfinite(U[:, INNER])).sum(1).astype(np.int8)
    out["tlist"] = np.array(TLIST)
    np.savez_compressed(os.path.join(EV, f"pcond_combos_{R}{SUF}_{a.set}.npz"), **out)
    print("combos", R, a.set, "tracks", len(Dc["ot"]), "TTbar", n1, flush=True)


def load_combos(R, set_):
    Z = dict(np.load(os.path.join(EV, f"pcond_combos_{R}{SUF}_{set_}.npz")))
    cands = []
    for oa in range(3):
        for ob in range(3):
            t = f"c{oa}{ob}"
            cands.append({"d": Z[t + "_d"], "chi2": Z[t + "_chi2"], "O": Z[t + "_O"], "used": Z[t + "_used"],
                          "nskip": Z[t + "_nskip"].astype(np.float64), "nc": 2 * Z[t + "_used"].sum(1), "tag": (oa, ob)})
    tops = []
    for i, thr in enumerate(Z["tlist"]):
        t = f"t{i}"
        tops.append({"d": Z[t + "_d"], "chi2": Z[t + "_chi2"], "O": Z[t + "_O"], "used": Z[t + "_used"],
                     "nskip": Z[t + "_nskip"].astype(np.float64), "nc": 2 * Z[t + "_used"].sum(1), "thr": float(thr)})
    files = [f for _, role in SETS[set_] for f in drb.SPLIT[role]]
    S1 = load_s1(R, files)
    assert np.array_equal(S1["ids"], Z["ids"][:, :3].astype(np.int32)) and np.array_equal(S1["sample"], Z["sample"]), "s1 not aligned"
    D = {k: Z[k] for k in ("ot", "truth", "ids", "has_own", "sample", "B|U", "B|s1", "B|O", "refit")}
    return D, cands, tops, S1, int(Z["n1"])


def displacement(S1, sig="sig_t4"):
    return np.abs(S1["d0_s1"]) / S1[sig]


# ---------------------------------------------------------------------------------------------------- evaluation
MET = {"bc_d0": (0, HF), "prompt_d0": (0, PR), "displaced_d0": (0, DI), "prompt_z0": (1, PR)}


def draws_of(D, nboot):
    """The event bootstrap of fitc.evaluate (same event key, same seed): identical draws."""
    ev = (D["sample"] * 10 ** 6 + D["ids"][:, 0] * 1000 + D["ids"][:, 1]).astype(int)
    uev, inv = np.unique(ev, return_inverse=True)
    oix = np.argsort(inv, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(7)
    return [np.concatenate([oix[bounds[e]:bounds[e + 1]] for e in rng.integers(0, len(uev), len(uev))]) for _ in range(nboot)]


def evaluate(D, est, refs=(), nboot=200):
    cls = classes(D["truth"])
    draws = draws_of(D, nboot)
    names = list(est)
    out = {n: {} for n in names}
    for met, (j, cname) in MET.items():
        m = cls[cname]
        Rm = (np.column_stack([est[n][:, j] - D["truth"][:, fitc.TR_COL[j]] for n in names]) * 1e4).astype(np.float32)
        c, w = fitc.widths(Rm[m])
        Bs = [fitc.widths(Rm[d][m[d]]) for d in draws]
        C, W = np.array([b[0] for b in Bs]), np.array([b[1] for b in Bs])
        for i, n in enumerate(names):
            o = {"n": int(m.sum()), "core": float(c[i]), "core_err": float(np.nanstd(C[:, i])), "w95": float(w[i]),
                 "w95_err": float(np.nanstd(W[:, i]))}
            for r in refs:
                if r in names and r != n:
                    k = names.index(r)
                    o[f"vs {r}"] = {"core": float(c[i] - c[k]), "core_err": float(np.nanstd(C[:, i] - C[:, k])),
                                    "w95": float(w[i] - w[k]), "w95_err": float(np.nanstd(W[:, i] - W[:, k]))}
            out[n][met] = o
    return out


def extras(D, kept, cls=None):
    """Leave-out rates (fu2b.rates), chi2 tail share of the kept combination, surfaces used."""
    from fu2b import rates
    k, d, chi2, nc, O, used = kept
    r = rates(D, O, used, "B")
    m = (D["truth"][:, 0] > 0) & (nc > 0)
    pv = CHI2.sf(chi2, np.maximum(nc, 1))
    r["chi2_tail_share_p_below_0.01"] = float((pv[m] < 0.01).mean())
    r["surfaces_used_mean"] = float(used[D["truth"][:, 0] > 0].sum(1).mean())
    return r


def part(D, sl):
    return {k: v[sl] for k, v in D.items()}


def kept_part(kept, sl):
    return tuple(x[sl] for x in kept)


# ---------------------------------------------------------------------------------------------------- training-file look
def explore(a):
    """TRAINING files only: how well the first-stage quantities separate displaced from prompt tracks, and how the
    tabulated sigma compares with the per-track model sigma. Truth used for the labels only."""
    R = a.ranker
    files = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
    S1 = load_s1(R, files)
    truth = np.concatenate([np.load(drb.table_path(s, f))["truth"] for s, f in files])
    cl = classes(truth)
    out = {}
    pr, di, hf = cl[PR], cl[DI], cl[HF]
    out["n"] = {"prompt": int(pr.sum()), "displaced": int(di.sum()), "bc": int(hf.sum())}
    for sig in ("sig_model", "sig_t4", "sig_t8"):
        ratio = S1[sig] / S1["sig_model"]
        out[f"{sig}_over_model_quantiles_5_50_95"] = np.quantile(ratio, [0.05, 0.5, 0.95]).tolist()
    pv = np.where(S1["nc"] > 0, CHI2.sf(np.nan_to_num(S1["chi2"], nan=0.0), np.maximum(S1["nc"], 1)), 1.0)
    var = {"|d0_s1|/sig_t8": displacement(S1, "sig_t8"), "|d0_s1|/sig_t4": displacement(S1, "sig_t4"),
           "|d0_s1|/sig_model": displacement(S1, "sig_model"), "|d0_s1| [um]": np.abs(S1["d0_s1"]) * 1e4,
           "|d0_OT|/sig_prior": np.abs(S1["d0_ot"]) / np.sqrt(S1["var_prior"]),
           "-log10 p(chi2_s1)": -np.log10(np.maximum(pv, 1e-300))}
    res = {}
    for nm, x in var.items():
        qs = {}
        for cut in ([2, 3, 4, 5, 6, 8, 10, 15] if "um" not in nm else [200, 300, 500, 800, 1200, 2000]):
            qs[str(cut)] = {"prompt": float((x[pr] >= cut).mean()), "displaced": float((x[di] >= cut).mean()),
                            "bc": float((x[hf] >= cut).mean())}
        res[nm] = qs
    out["share_flagged"] = res
    # displaced tracks by production radius and by whether any own SmartPixels cluster exists
    rprod = np.nan_to_num(truth[:, 9], nan=0.0)
    z = displacement(S1, "sig_t8")
    by_r = {}
    for lo, hi in ((0.1, 0.5), (0.5, 2.0), (2.0, 5.0), (5.0, 1e9)):
        m = di & (rprod > lo) & (rprod <= hi)
        by_r[f"{lo}-{hi} cm"] = {"n": int(m.sum()), **{f">= {c}": float((z[m] >= c).mean()) for c in (3, 5, 8)}}
    out["displaced_by_production_radius_flagged_t8"] = by_r
    # first-stage chi2 among displaced tracks that |d0|/sigma does not flag
    lowz = z < 5
    out["chi2_p_below_0.01_given_z_below_5"] = {"prompt": float((pv[pr & lowz] < 0.01).mean()), "displaced": float((pv[di & lowz] < 0.01).mean())}
    out["by_nouter_class"] = {str(k): {"prompt_flag_z5": float((z[pr & (S1["nc"] // 2 == k)] >= 5).mean()),
                                       "displaced_flag_z5": float((z[di & (S1["nc"] // 2 == k)] >= 5).mean()),
                                       "share_prompt": float((S1["nc"][pr] // 2 == k).mean()),
                                       "share_displaced": float((S1["nc"][di] // 2 == k).mean())} for k in range(3)}
    json.dump(out, open(os.path.join(EV, f"pcond_explore_{R}{SUF}.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------------- validation
def rows_for(D, n1):
    return {"TTbar": slice(0, n1), "H->tautau": slice(n1, None), "combined": slice(None)}


def tune(a):
    assert os.path.exists(PLAN), "the plan must be written before tuning"
    R = a.ranker
    global CUTS
    if a.cuts:                                     # the plan's one-step grid-edge extension (validation only)
        CUTS = [float(x) for x in a.cuts.split(",")]
    D, cands, tops, S1, n1 = load_combos(R, "val")
    z = displacement(S1, a.sig)
    est, kept = {"seedlessRefit": D["refit"]}, {}
    # sanity: the general chooser with an extra candidate that copies the first one changes nothing (ties -> first)
    k0 = choose_general(cands, PHI)
    k1 = choose_general(cands + [dict(cands[0])], PHI)
    assert np.array_equal(k0[1], k1[1]) and (k1[0] < 9).all()
    for p_ in (PHI, 16.0):
        kept[f"price {p_:g}"] = choose_general(cands, p_)
    for c in CUTS:
        for pl in PLO:
            kept[f"cond c{c:g} P{pl:g}"] = choose_general(cands, np.where(z >= c, pl, PHI))
    kept["top 0.1"] = choose_general(cands[:1], 0.0)
    for tp in tops:
        kept[f"top uniform t{tp['thr']:g}"] = (np.zeros(len(z), int), tp["d"], tp["chi2"], tp["nc"], tp["O"], tp["used"])
    for c in CUTS:
        for tp in tops:
            fl = z >= c
            sel = lambda x, y: np.where(fl.reshape(-1, *([1] * (x.ndim - 1))), y, x)            # noqa: E731
            base = cands[0]
            kept[f"topcond c{c:g} t{tp['thr']:g}"] = (fl.astype(int), sel(base["d"], tp["d"]), sel(base["chi2"], tp["chi2"]),
                                                     sel(base["nc"], tp["nc"]), sel(base["O"], tp["O"]), sel(base["used"], tp["used"]))
    for n, kk in kept.items():
        est[n] = D["ot"] + kk[1]
    res = {}
    for lab, sl in rows_for(D, n1).items():
        Ds = part(D, sl)
        es = {n: e[sl] for n, e in est.items()}
        res[lab] = {"widths": evaluate(Ds, es, refs=("price 100", "price 16", "top 0.1"), nboot=a.nboot),
                    "extras": {n: extras(Ds, kept_part(kk, sl)) for n, kk in kept.items()},
                    "flag_share": {str(c): {cn: float((z[sl] >= c)[m].mean()) for cn, m in classes(Ds["truth"]).items()} for c in CUTS}}
    W = res["combined"]["widths"]

    def admissible(n, ref):
        ok = True
        for met in ("prompt_z0", "bc_d0"):
            v = W[n][met][f"vs {ref}"]
            ok &= v["core"] <= v["core_err"]
        return bool(ok)

    picks = {}
    for form, ref, names in (("inner 3 x 3, conditional price", "price 100", [n for n in kept if n.startswith("cond ")]),
                             ("top choice, conditional inner threshold", "top 0.1", [n for n in kept if n.startswith("topcond ")])):
        adm = [n for n in names if admissible(n, ref)]
        best = min(adm, key=lambda n: (W[n]["displaced_d0"]["core"], -float(n.split(" c")[1].split(" ")[0]))) if adm else None
        edge = None
        if best is not None:
            c = float(best.split(" c")[1].split(" ")[0])
            edge = "cut at the grid edge" if c in (CUTS[0], CUTS[-1]) else None
        picks[form] = {"pick": best, "admissible": adm, "n_grid": len(names), "edge": edge}
    out = {"ranker": R, "sigma": a.sig, "picks": picks, "results": res, "grid": {"cuts": CUTS, "low_prices": PLO, "thresholds": [float(t) for t in TLIST]},
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"pcond_tune_{R}{SUF}.json"), "w"), indent=1)
    # print the validation curves
    print("#####", R, "validation (combined TTbar 8 + H->tautau 4); sigma:", a.sig)
    for n in kept:
        w = W[n]
        ex = res["combined"]["extras"][n]
        vs = w["prompt_z0"].get("vs price 100" if not n.startswith(("top", "topcond")) else "vs top 0.1")
        vb = w["bc_d0"].get("vs price 100" if not n.startswith(("top", "topcond")) else "vs top 0.1")
        vd = w["displaced_d0"].get("vs price 100" if not n.startswith(("top", "topcond")) else "vs top 0.1")
        s = (f" | vs ref: z0 {vs['core']:+.1f}±{vs['core_err']:.1f} bc {vb['core']:+.1f}±{vb['core_err']:.1f} displ {vd['core']:+.0f}±{vd['core_err']:.0f}") if vs else ""
        print(f"  {n:28s} bc {w['bc_d0']['core']:5.1f} z0 {w['prompt_z0']['core']:6.1f} ({w['prompt_z0']['w95']:5.0f}) displ {w['displaced_d0']['core']:5.0f} "
              f"pd0 {w['prompt_d0']['core']:5.1f} | left out {ex['wrong_offer_left_empty_IL1']:.3f} dropped {ex['own_top_choice_dropped_IL1']:.4f} "
              f"chi2tail {ex['chi2_tail_share_p_below_0.01']:.3f}{s}")
    print("picks:", json.dumps({k: (v["pick"], v["edge"], len(v["admissible"])) for k, v in picks.items()}))


# ---------------------------------------------------------------------------------------------------- the extra line
def extra_picks(T):
    """The plan's addendum (21:51, not pre-declared): admissible = prompt z0 core within +0.5 um of the uniform
    reference and b/c-daughter d0 within +1 paired error on the combined validation set; pick = smallest displaced d0
    core; ties to the larger cut. Read from the frozen validation JSON; nothing is re-tuned."""
    W = T["results"]["combined"]["widths"]
    out = {}
    for form, ref, pre in (("inner 3 x 3, conditional price", "price 100", "cond "),
                           ("top choice, conditional inner threshold", "top 0.1", "topcond ")):
        names = [n for n in W if n.startswith(pre)]
        adm = [n for n in names if W[n]["prompt_z0"][f"vs {ref}"]["core"] <= 0.5
               and W[n]["bc_d0"][f"vs {ref}"]["core"] <= W[n]["bc_d0"][f"vs {ref}"]["core_err"]]
        best = min(adm, key=lambda n: (W[n]["displaced_d0"]["core"], -float(n.split(" c")[1].split(" ")[0]))) if adm else None
        out[form] = {"pick": best, "admissible": adm, "n_grid": len(names)}
    return out


def parse(name):
    c = float(name.split(" c")[1].split(" ")[0])
    return (c, float(name.split(" P")[1])) if name.startswith("cond ") else (c, float(name.rsplit(" t", 1)[1]))


# ---------------------------------------------------------------------------------------------------- test (once)
def test(a):
    R = a.ranker
    T = json.load(open(os.path.join(EV, f"pcond_tune_{R}{SUF}.json")))
    D, cands, tops, S1, n1 = load_combos(R, "test")
    z = displacement(S1, T["sigma"])
    kept = {"price 100": choose_general(cands, PHI), "price 16": choose_general(cands, 16.0), "top 0.1": choose_general(cands[:1], 0.0)}
    T["picks_extra"] = extra_picks(T)
    lines = []                                       # (label, form, tune-name)
    for key, lab in (("picks", "declared"), ("picks_extra", "extra line, not pre-declared")):
        for form in ("inner 3 x 3, conditional price", "top choice, conditional inner threshold"):
            nm = T[key][form]["pick"]
            if nm and not any(x[2] == nm for x in lines):
                lines.append((lab, form, nm))
    for lab, form, nm in lines:
        c, v = parse(nm)
        if nm.startswith("cond "):
            kept[f"conditional price (cut {c:g}, low price {v:g}) [{lab}]"] = choose_general(cands, np.where(z >= c, v, PHI))
        else:
            tp = [x for x in tops if (np.isinf(x["thr"]) and np.isinf(v)) or x["thr"] == v][0]
            fl = z >= c
            sel = lambda x, y: np.where(fl.reshape(-1, *([1] * (x.ndim - 1))), y, x)               # noqa: E731
            b = cands[0]
            kept[f"top choice, conditional threshold (cut {c:g}, threshold {v:g}) [{lab}]"] = (
                fl.astype(int), sel(b["d"], tp["d"]), sel(b["chi2"], tp["chi2"]), sel(b["nc"], tp["nc"]), sel(b["O"], tp["O"]), sel(b["used"], tp["used"]))
            if f"top choice, uniform threshold {v:g}" not in kept:
                kept[f"top choice, uniform threshold {v:g}"] = (np.zeros(len(z), int), tp["d"], tp["chi2"], tp["nc"], tp["O"], tp["used"])
    est = {"seedlessRefit": D["refit"]}
    for n, kk in kept.items():
        est[n] = D["ot"] + kk[1]
    # check against the reported chain's stored estimates (fu5 config 1, DRB_FU5_FULL) where they exist
    chk = {}
    ref_f = os.path.join(EV, f"fu5_est_{R}_1full.npz")
    if os.path.exists(ref_f):
        Zr = np.load(ref_f)
        chk = {"price 100 equals fu5 p100": float(np.abs(Zr["p100"] - est["price 100"]).max()),
               "top 0.1 equals fu5 top": float(np.abs(Zr["top"] - est["top 0.1"]).max())}
    res = {}
    refs = ("price 100", "price 16", "top 0.1") + tuple(n for n in kept if n.startswith("top choice, uniform"))
    cuts = {f"{lab}: {nm}": parse(nm)[0] for lab, form, nm in lines}
    for lab, sl in rows_for(D, n1).items():
        Ds = part(D, sl)
        es = {n: e[sl] for n, e in est.items()}
        res[lab] = {"widths": evaluate(Ds, es, refs=refs, nboot=a.nboot),
                    "extras": {n: extras(Ds, kept_part(kk, sl)) for n, kk in kept.items()},
                    "flag_share": {f: {cn: float((z[sl] >= c)[m].mean()) for cn, m in classes(Ds["truth"]).items()} for f, c in cuts.items()}}
    out = {"ranker": R, "frozen_from": f"pcond_tune_{R}{SUF}.json", "picks": T["picks"], "picks_extra": T["picks_extra"],
           "check_against_fu5": chk, "results": res,
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"pcond_test_{R}{SUF}.json"), "w"), indent=1)
    print("#####", R, "TEST, frozen picks:", lines, "| check:", chk)
    for lab in res:
        print("  ", lab)
        W = res[lab]["widths"]
        for n in est:
            w = W[n]
            ex = res[lab]["extras"].get(n, {})
            s = ""
            for ref in refs:
                v = w["prompt_z0"].get(f"vs {ref}")
                if v:
                    s += (f" | vs {ref}: z0 {v['core']:+.1f}±{v['core_err']:.1f} bc {w['bc_d0'][f'vs {ref}']['core']:+.1f}±{w['bc_d0'][f'vs {ref}']['core_err']:.1f}"
                          f" displ {w['displaced_d0'][f'vs {ref}']['core']:+.0f}±{w['displaced_d0'][f'vs {ref}']['core_err']:.0f}")
            e = (f" | own {ex['own_kept_IL1']:.3f} left out {ex['wrong_offer_left_empty_IL1']:.3f} dropped {ex['own_top_choice_dropped_IL1']:.4f} "
                 f"chi2tail {ex['chi2_tail_share_p_below_0.01']:.3f}") if ex else ""
            print(f"    {n:58s} bc {w['bc_d0']['core']:5.1f}±{w['bc_d0']['core_err']:.1f} z0 {w['prompt_z0']['core']:6.1f}±{w['prompt_z0']['core_err']:.1f} "
                  f"({w['prompt_z0']['w95']:5.0f}) displ {w['displaced_d0']['core']:5.0f}±{w['displaced_d0']['core_err']:.0f} pd0 {w['prompt_d0']['core']:5.1f}{e}{s}")


def verdict(W, name, ref, ref_lo):
    """The plan's success criterion for one line. W: widths per sample; ref: the uniform reference (price 100 or the
    top choice at 0.1); ref_lo: the uniform low setting (price 16 or the uniform raised threshold)."""
    t, h, c = W["TTbar"][name], W["H->tautau"][name], W["combined"][name]
    z, b, zh = t["prompt_z0"][f"vs {ref}"], t["bc_d0"][f"vs {ref}"], h["prompt_z0"][f"vs {ref}"]
    d = c["displaced_d0"][f"vs {ref}"]
    d16 = W["combined"][ref_lo]["displaced_d0"][f"vs {ref}"]["core"]
    P = {"TTbar prompt z0 <= 2 err": z["core"] <= 2 * z["core_err"], "TTbar prompt z0 <= 1.0 um": z["core"] <= 1.0,
         "TTbar b/c d0 <= 2 err": b["core"] <= 2 * b["core_err"], "H->tautau prompt z0 <= 2 err": zh["core"] <= 2 * zh["core_err"]}
    D = {"combined displaced d0 < -2 err": d["core"] < -2 * d["core_err"],
         "at least half of the uniform low setting's gain": (d["core"] <= 0.5 * d16) if d16 < 0 else True}
    return {"prompt protected": P, "displaced gain": D, "met": all(P.values()) and all(D.values()),
            "numbers": {"TTbar dz0": [z["core"], z["core_err"]], "TTbar dbc": [b["core"], b["core_err"]], "Htt dz0": [zh["core"], zh["core_err"]],
                        "combined ddispl": [d["core"], d["core_err"]], "combined ddispl of the uniform low setting": d16}}


def report(a):
    """Markdown tables and the criterion verdicts from the frozen tune and test JSONs (nothing recomputed)."""
    R = a.ranker
    T = json.load(open(os.path.join(EV, f"pcond_test_{R}{SUF}.json")))
    W = {lab: T["results"][lab]["widths"] for lab in T["results"]}
    X = {lab: T["results"][lab]["extras"] for lab in T["results"]}
    names = [n for n in W["TTbar"] if n != "seedlessRefit"]
    print(f"### {R}")
    for lab in ("TTbar", "H->tautau", "combined"):
        print(f"\n{lab}\n")
        print("| line | b/c d0 (prompt d0) | prompt z0 (95 %) | displaced d0 | prompt d0 | own IL1 kept | wrong IL1 left out | own IL1 dropped | chi2 tail | vs price 100: z0 / b/c d0 / displaced d0 | vs price 16: z0 / b/c d0 / displaced d0 |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for n in ["seedlessRefit"] + names:
            w, x = W[lab][n], X[lab].get(n, {})
            bc = w["bc_d0"] if lab != "H->tautau" else w["prompt_d0"]
            f = lambda m, r: (f"{w[m][f'vs {r}']['core']:+.1f} ± {w[m][f'vs {r}']['core_err']:.1f}" if f"vs {r}" in w[m] else "")  # noqa: E731
            g = lambda m, r: (f"{w[m][f'vs {r}']['core']:+.0f} ± {w[m][f'vs {r}']['core_err']:.0f}" if f"vs {r}" in w[m] else "")  # noqa: E731
            bm = "bc_d0" if lab != "H->tautau" else "prompt_d0"
            vs100 = f"{f('prompt_z0', 'price 100')} / {f(bm, 'price 100')} / {g('displaced_d0', 'price 100')}" if "vs price 100" in w["prompt_z0"] else ""
            vs16 = f"{f('prompt_z0', 'price 16')} / {f(bm, 'price 16')} / {g('displaced_d0', 'price 16')}" if "vs price 16" in w["prompt_z0"] else ""
            ex = (f"{x['own_kept_IL1']:.3f} | {100 * x['wrong_offer_left_empty_IL1']:.1f} % | {100 * x['own_top_choice_dropped_IL1']:.1f} % | "
                  f"{100 * x['chi2_tail_share_p_below_0.01']:.1f} %") if x else " | | | "
            print(f"| {n} | {bc['core']:.1f} ± {bc['core_err']:.1f} | {w['prompt_z0']['core']:.1f} ± {w['prompt_z0']['core_err']:.1f} ({w['prompt_z0']['w95']:.0f}) | "
                  f"{w['displaced_d0']['core']:.0f} ± {w['displaced_d0']['core_err']:.0f} | {w['prompt_d0']['core']:.1f} | {ex} | {vs100} | {vs16} |")
    print("\nflagged shares (test):", json.dumps({lab: T["results"][lab]["flag_share"] for lab in T["results"]}, indent=0))
    out = {}
    for n in names:
        if n.startswith("conditional price"):
            out[n] = verdict(W, n, "price 100", "price 16")
        elif n.startswith("top choice, conditional"):
            th = n.rsplit("threshold ", 1)[1].split(")")[0]
            out[n] = verdict(W, n, "top 0.1", f"top choice, uniform threshold {th}")
    print("\nverdicts:", json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(EV, f"pcond_verdict_{R}{SUF}.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["s1var", "choice", "explore", "combos", "tune", "picks", "test", "report"])
    ap.add_argument("--ranker", default="rkmx_out_d4_n50c")
    ap.add_argument("--on", default="val", choices=["val", "val_htt", "test", "test_htt"])
    ap.add_argument("--set", default="val", choices=["val", "test"])
    ap.add_argument("--sig", default="sig_t4", choices=["sig_t8", "sig_t4", "sig_model"])
    ap.add_argument("--nboot", type=int, default=200)
    ap.add_argument("--cuts", default="", help="tune: replace the cut grid (the plan's one-step edge extension)")
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx", "run with DRB_SPLIT=mixed"
    if not heavy_lane_free():
        raise SystemExit("the heavy-lane lock is held by a live process: not starting")
    disk_guard()
    if a.cmd == "picks":
        T = json.load(open(os.path.join(EV, f"pcond_tune_{a.ranker}{SUF}.json")))
        print(json.dumps({"declared": {k: v["pick"] for k, v in T["picks"].items()},
                          "extra line": {k: v["pick"] for k, v in extra_picks(T).items()}}, indent=1))
        return
    {"s1var": s1var, "choice": choice, "explore": explore, "combos": combos, "tune": tune, "test": test, "report": report}[a.cmd](a)


if __name__ == "__main__":
    main()
