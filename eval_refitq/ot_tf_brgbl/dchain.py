"""Phase 2, B4-B5: the ranking + broken-line chain on the displaced (triplet) seeds (PLAN.md phase-2 addendum B).

  python -B dchain.py own <sample> <fnum>        own-stub residuals of genuine triplet seeds -> out/down_<..>.npz
  python -B dchain.py windows                     windows by the A2 rectangle rule -> out/windows_d.npz
  python -B dchain.py sample <sample> <fnum>      training candidates (all genuine-seed + 20 % of fake-seed candidates)
  python -B dchain.py train <ntrees>              forests per surface -> out/rkd_n<nt>_S<s>.json; slots -> slots_d.json
  python -B dchain.py run <sample> <fnum>         validation / test: candidates, scores, choices, 5-parameter fit
                                                  options, grid configs, streaming per 10 events -> out/dtracks_<..>.npz
Truth only for labels, window sizing and evaluation.
"""
from __future__ import annotations

import json
import os
import pickle
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import windows as W
import fitmodel as FM
import fitmodel5 as F5
import fittables as FT
from own_resid import stub_arrays, build_rtable
from dispseeds import SEEDS as DSEEDS

CHUNK = 10
SEED_SURF_D = {sd: (li, lm, lo) for sd, (li, lm, lo, _) in DSEEDS.items()}
TAKE3 = {sd: bool(v[3]) for sd, v in DSEEDS.items()}
D0_EDGES = np.array([0.0, 1.0, 3.0, 1e9])
NDB = 3
CAPD = 20
FEATS_D = C.refuse_truth_inputs(["u", "vw", "un", "vwn", "dist", "rank", "nwin", "dbend", "ps", "tilt", "r", "absz",
                                 "seed_rinv", "seed_t", "seed_z0", "seed_d0", "seed_phirel", "seed_type",
                                 "seed_db_i", "seed_db_m", "seed_db_o"])
# grid (reduced for the displaced chain: deviation 11): score threshold, price, chi2/ndf cut
TAUS_D = (0.6, 0.8, 0.9)
PRICES_D = (50.0,)                  # the physicist's working price (2026-11-26), as for prompt
CGRID_D = (6.0, 10.0, 20.0)
# phase 3, D3: the working-point grid widened by the environment (OTF_D_TAUS, OTF_D_CGRID: comma lists)
if os.environ.get("OTF_D_TAUS"):
    TAUS_D = tuple(float(x) for x in os.environ["OTF_D_TAUS"].split(","))
if os.environ.get("OTF_D_CGRID"):
    CGRID_D = tuple(float(x) for x in os.environ["OTF_D_CGRID"].split(","))
PT_EDGES = W.PT_EDGES
Z0_EDGES5 = np.array([-1e9, -10.0, 0.0, 10.0, 1e9])
Z0_REP5 = (-17.0, -5.0, 5.0, 17.0)
D0_REP = (0.5, 2.0, 6.0)


def dbin(d0):
    return np.clip(np.searchsorted(D0_EDGES, np.abs(d0), side="right") - 1, 0, NDB - 1)


# the triplet seeds: "dseeds" (B3, the upper side) or "dseedsP" (the ported hybrid front end, deviation 16)
DSEEDS = os.environ.get("OTF_DSEEDS", "dseeds")


def load_dseeds(sample, f):
    return dict(np.load(os.path.join(C.OUT, f"{DSEEDS}_{sample}_f{f:02d}.npz")))


# the seed filter before projection (PLAN.md, "the physicist's answers"): OTF_DFILT = "n50" (default), "n20", "none"
DFILT = os.environ.get("OTF_DFILT", "n50")


def surviving(sample, f, n):
    """Seeds passing the frozen validation threshold of the seed filter."""
    if DFILT == "none":
        return np.ones(n, bool)
    thr = json.load(open(os.path.join(C.OUT, f"dfilter_report_{DSEEDS}.json")))[DFILT]["chosen"]["threshold"]
    sc = np.load(os.path.join(C.OUT, f"dfilt_score_{DSEEDS}_{sample}_f{f:02d}.npz"))[DFILT].astype(np.float32)
    assert len(sc) == n
    return sc >= thr


def position_genuine(sd, ci):
    """Triplet seeds whose three stubs' inner clusters all come from the seed's particle (the (c) rule)."""
    tp = sd["s_tp"]
    return (tp >= 0) & (ci[sd["s_si"]] == tp) & (ci[sd["s_sm"]] == tp) & (ci[sd["s_so"]] == tp)


def particle_table(sample, f):
    return dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))


def loose_particle(sd_p):
    """Particles for window sizing: in time, pT > 2, |eta| < 2.4, |z0| < 30 cm, |d0| < 10 cm."""
    return ((sd_p["p_bx"] == 0) & (sd_p["p_pt"] > 2) & (np.abs(sd_p["p_eta"]) < 2.4) & (np.abs(sd_p["p_z0"]) < 30)
            & (np.abs(sd_p["p_d0"]) < 10) & (sd_p["p_charge"] != 0))


def displaced_particle(sd_p, findable=True):
    """The declared displaced particle (PLAN.md phase-2 addendum B2)."""
    rv = np.hypot(sd_p["p_vx"], sd_p["p_vy"])
    m = (loose_particle(sd_p) & (np.abs(sd_p["p_d0"]) >= 0.1) & (rv < 20))
    if findable:
        m &= (sd_p["p_nstub"] >= 4) & (sd_p["p_nlay"] >= 4)
    return m


# ------------------------------------------------------------------------------------------------- tables
class WinD:
    def __init__(self):
        w = np.load(os.path.join(C.OUT, "windows_d.npz"))
        self.WU, self.WV, self.WV2 = w["WU"], w["WV"], w["WV2"]
        self.slope = np.load(os.path.join(C.OUT, "bendtab2.npz"))["slope"]

    def win(self, seed, S, eta, pt, d0, ps):
        k = (seed - 8, S, W.eta_bin(eta), W.pt_bin(pt), dbin(d0))
        wu = self.WU[k]
        wv = np.where(ps | (S <= 6), self.WV[k], self.WV2[k])
        return wu, wv

    def bend_pred(self, surf, ps, tilt, r, absz, rinv, d0):
        """bend per unit 1/R x (1/R + 2 d0 / r^2): the local crossing angle of a displaced helix."""
        return self.slope[W.bend_class(surf, ps, tilt, r, absz)] * (rinv + 2 * d0 / np.maximum(r * r, 1.0))


# ------------------------------------------------------------------------------------------------- candidates
def event_candidates(a, sd, m, sec_rows, rt, T, want_own_records=False, tp_mask=None):
    """Candidates of the triplet seeds m (indices into sd) in one event. sec_rows[sector] = stub rows delivered to it.
    Returns crossings X (seed idx, surface, nwin, own_avail, own_rank) and candidates Cc (x idx, rank, row, u, v, w, d,
    db, ps, tilt, r, absz, lab)."""
    ci = a["ci"]
    X = {k: [] for k in ("seed_idx", "surf", "nwin", "own_avail", "own_rank")}
    Cc = {k: [] for k in ("x_idx", "rank", "row", "u", "v", "w", "d", "db", "ps", "tilt", "r", "absz", "lab")}
    OWN = {k: [] for k in ("seed", "surf", "eta", "pt", "d0", "ps", "u", "v", "w")}
    nx = 0
    for sec in range(9):
        mm = m[sd["s_sector"][m] == sec]
        if not len(mm):
            continue
        rows_sec = sec_rows[sec]
        rinv, phi0, d0, t, z0 = (sd[f"s_{k}"][mm].astype(np.float64) for k in ("rinv", "phi0", "d0", "t", "z0"))
        seed = sd["s_seed"][mm].astype(np.int64)
        tp = sd["s_tp"][mm]
        eta, pt = np.arcsinh(t), G.C_B / np.maximum(np.abs(rinv), 1e-9)
        cr, Rc, Zc, Pc = G.crossings_d0(rt, rinv, phi0, t, z0, d0)
        phic = 2 * np.pi * sec / 9
        ss = np.array([SEED_SURF_D[int(s)] for s in seed]).reshape(-1, 3)
        for S in range(1, 12):
            k_cross = np.flatnonzero(cr[:, S] & (ss[:, 0] != S) & (ss[:, 1] != S) & (ss[:, 2] != S))
            if not len(k_cross):
                continue
            st_rows = rows_sec[a["surf"][rows_sec] == S]
            base = nx
            nx += len(k_cross)
            X["seed_idx"].append(mm[k_cross]); X["surf"].append(np.full(len(k_cross), S, np.int8))
            own_av = np.zeros(len(k_cross), bool)
            nwin = np.zeros(len(k_cross), np.int16)
            own_rank = np.full(len(k_cross), -1, np.int16)
            if len(st_rows):
                if S >= 7:
                    pass
                own_av = (tp[k_cross] >= 0) & np.isin(tp[k_cross], ci[st_rows])
                wu_k, wvps_k = T.win(seed[k_cross], S, eta[k_cross], pt[k_cross], d0[k_cross], np.ones(len(k_cross), bool))
                _, wv2s_k = T.win(seed[k_cross], S, eta[k_cross], pt[k_cross], d0[k_cross], np.zeros(len(k_cross), bool))
                sphi = G.wrap(a["phi"][st_rows] - phic)
                o = np.argsort(sphi)
                srows, sphi = st_rows[o], sphi[o]
                pc = G.wrap(Pc[k_cross, S] - phic)
                rc = np.where(np.isfinite(Rc[k_cross, S]), Rc[k_cross, S], 50.0)
                dphi = wu_k / rc + 3 * np.abs(rinv[k_cross]) + 0.02 + np.abs(d0[k_cross]) * 4.0 / rc ** 2
                lo = np.searchsorted(sphi, pc - dphi)
                hi = np.searchsorted(sphi, pc + dphi)
                cnt = hi - lo
                if cnt.sum():
                    ki = np.repeat(np.arange(len(k_cross)), cnt)
                    off = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
                    rr = srows[np.repeat(lo, cnt) + off]
                    kg = k_cross[ki]
                    if S >= 7:
                        ok = np.sign(a["z"][rr]) == np.sign(t[kg])
                        ki, rr, kg = ki[ok], rr[ok], kg[ok]
                    u, v, w = G.residuals_d0(np.full(len(rr), S), a["ps"][rr], a["x"][rr], a["y"][rr], a["z"][rr],
                                             a["r"][rr], a["phi"][rr], a["strip"][rr], a["flip"][rr], rinv[kg],
                                             phi0[kg], t[kg], z0[kg], d0[kg])
                    lab = (tp[kg] >= 0) & (ci[rr] == tp[kg])
                    if want_own_records:
                        # nearest own stub per crossing, before the window
                        lo_ = np.flatnonzero(lab)
                        if len(lo_):
                            key = ki[lo_]
                            o2 = np.lexsort((np.abs(u[lo_]), key))
                            first = np.r_[True, key[o2][1:] != key[o2][:-1]]
                            sel = lo_[o2][first]
                            kk = kg[sel]
                            good = tp_mask(kk) if tp_mask is not None else np.ones(len(kk), bool)
                            sel, kk = sel[good], kk[good]
                            for name, val in (("seed", seed[kk]), ("surf", np.full(len(sel), S)), ("eta", eta[kk]),
                                              ("pt", pt[kk]), ("d0", d0[kk]), ("ps", a["ps"][rr[sel]]), ("u", u[sel]),
                                              ("v", v[sel]), ("w", w[sel])):
                                OWN[name].append(val)
                        continue
                    vv = np.where(a["ps"][rr], v, w)
                    wv_c = np.where(a["ps"][rr] | (S <= 6), wvps_k[ki], wv2s_k[ki])
                    ok = (np.abs(u) < wu_k[ki]) & (np.abs(vv) < wv_c) & np.isfinite(u) & np.isfinite(vv)
                    ki, rr, kg, u, v, w, vv, wv_c, lab = (x[ok] for x in (ki, rr, kg, u, v, w, vv, wv_c, lab))
                    d = np.sqrt((u / wu_k[ki]) ** 2 + (vv / wv_c) ** 2)
                    o = np.lexsort((d, ki))
                    ki, rr, kg, u, v, w, d, lab = (x[o] for x in (ki, rr, kg, u, v, w, d, lab))
                    cnt2 = np.bincount(ki, minlength=len(k_cross))
                    nwin = cnt2.astype(np.int16)
                    rank = np.arange(len(ki)) - (np.cumsum(cnt2) - cnt2)[ki]
                    own_r = np.where(lab, rank, 9999)
                    mn = np.full(len(k_cross), 9999)
                    np.minimum.at(mn, ki, own_r)
                    own_rank = np.where(mn < 9999, mn, -1).astype(np.int16)
                    keep = rank < CAPD
                    ki, rr, kg, u, v, w, d, rank, lab = (x[keep] for x in (ki, rr, kg, u, v, w, d, rank, lab))
                    db = a["bend"][rr] - T.bend_pred(np.full(len(rr), S), a["ps"][rr], a["tilt"][rr], a["r"][rr],
                                                     np.abs(a["z"][rr]), rinv[kg], d0[kg])
                    for name, val in (("x_idx", (base + ki).astype(np.int32)), ("rank", rank.astype(np.int8)),
                                      ("row", rr.astype(np.int32)), ("u", u.astype(np.float32)),
                                      ("v", v.astype(np.float32)), ("w", w.astype(np.float32)),
                                      ("d", d.astype(np.float32)), ("db", db.astype(np.float32)),
                                      ("ps", a["ps"][rr]), ("tilt", a["tilt"][rr]), ("r", a["r"][rr].astype(np.float32)),
                                      ("absz", np.abs(a["z"][rr]).astype(np.float32)), ("lab", lab)):
                        Cc[name].append(val)
            X["nwin"].append(nwin); X["own_avail"].append(own_av); X["own_rank"].append(own_rank)
    cat = lambda D: {k: (np.concatenate(v) if v else np.zeros(0)) for k, v in D.items()}
    return cat(X), cat(Cc), cat(OWN)


def features_d(X, Cc, sd, a, T):
    xi = Cc["x_idx"].astype(np.int64)
    si = X["seed_idx"][xi].astype(np.int64)
    S = X["surf"][xi].astype(np.int64)
    seed = sd["s_seed"][si].astype(np.int64)
    rinv, t, d0 = sd["s_rinv"][si], sd["s_t"][si], sd["s_d0"][si]
    ps = Cc["ps"].astype(bool)
    wu, wv = T.win(seed, S, np.arcsinh(t), G.C_B / np.maximum(np.abs(rinv), 1e-9), d0, ps)
    vw = np.where(ps, Cc["v"], Cc["w"])
    # the seed stubs' bend residuals
    dbs = []
    for key in ("s_si", "s_sm", "s_so"):
        rr = sd[key][si]
        dbs.append(a["bend"][rr] - T.bend_pred(a["surf"][rr], a["ps"][rr], a["tilt"][rr], a["r"][rr], np.abs(a["z"][rr]),
                                               rinv, d0))
    cols = [Cc["u"], vw, Cc["u"] / wu, vw / wv, Cc["d"], Cc["rank"], X["nwin"][xi], Cc["db"], ps, Cc["tilt"], Cc["r"],
            Cc["absz"], rinv, t, sd["s_z0"][si], d0, G.wrap(sd["s_phi0"][si] - 2 * np.pi * sd["s_sector"][si] / 9),
            seed] + dbs
    Xf = np.empty((len(xi), len(FEATS_D)), np.float32)
    for k, c in enumerate(cols):
        Xf[:, k] = c
    return Xf, S


def sec_rows_of(ev):
    reg = np.asarray(ev["dtc"]["region"], np.int64)
    row = np.asarray(ev["dtc"]["otStubIdx"], np.int64)
    return [np.unique(row[reg == s]) for s in range(9)]


# ------------------------------------------------------------------------------------------------- passes
def cmd_own(sample, f):
    sd = load_dseeds(sample, f)
    P = particle_table(sample, f)
    pk = (P["p_ev"].astype(np.int64) << 32) | P["p_idx"].astype(np.int64)
    good = set(pk[loose_particle(P)].tolist())
    rt = build_rtable()

    class Big:   # windows not needed for the own pass: an effectively unbounded window
        def win(self, seed, S, eta, pt, d0, ps):
            return np.full(len(seed), 1e9), np.full(len(seed), 1e9)

        def bend_pred(self, *a):
            return 0.0
    nev = len(sd["counts"])
    alive = surviving(sample, f, len(sd["s_ev"]))
    OWN = {}
    t0 = time.time()
    for e0 in range(0, nev, CHUNK):
        evs = C.read_events(sample, f, e0, min(e0 + CHUNK, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            m = np.flatnonzero((sd["s_ev"] == e) & alive)
            m = m[position_genuine({k: sd[k][m] for k in ("s_tp", "s_si", "s_sm", "s_so")}, a["ci"])]
            if not len(m):
                continue
            mask = lambda kk, e=e, m=m: np.array([((e << 32) | int(x)) in good for x in sd["s_tp"][m][kk]], bool)
            _, _, own = event_candidates(a, sd, m, sec_rows_of(ev), rt, Big(), want_own_records=True, tp_mask=mask)
            for k, v in own.items():
                OWN.setdefault(k, []).append(v)
        print(f"own {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
    res = {k: np.concatenate(v) for k, v in OWN.items()}
    np.savez_compressed(os.path.join(C.OUT, f"down_{sample}_f{f:02d}.npz"), **res)


def cmd_windows():
    import windows_p2 as WP
    D = {}
    for sample, f in C.ROLES["train"]:
        d = np.load(os.path.join(C.OUT, f"down_{sample}_f{f:02d}.npz"))
        for k in d.files:
            D.setdefault(k, []).append(d[k])
    D = {k: np.concatenate(v) for k, v in D.items()}
    seed, S = D["seed"].astype(int), D["surf"].astype(int)
    ps = D["ps"].astype(bool)
    U, V = D["u"], np.where(ps, D["v"], D["w"])
    eb, pb, db = W.eta_bin(D["eta"]), W.pt_bin(D["pt"]), dbin(D["d0"])
    shape = (4, 12, W.NETA, W.NPT, NDB)
    WU, WV, WV2 = np.full(shape, np.nan), np.full(shape, np.nan), np.full(shape, np.nan)
    for sd in range(4):
        for s in range(1, 12):
            for kind in ("main", "disc2s"):
                if kind == "main":
                    m = (seed == sd + 8) & (S == s) & (ps | (S <= 6))
                else:
                    m = (seed == sd + 8) & (S == s) & (S >= 7) & ~ps
                ok = m & np.isfinite(U) & np.isfinite(V)
                if ok.sum() < 20:
                    continue
                u, v, e, p, dd = U[ok], V[ok], eb[ok], pb[ok], db[ok]
                for i in range(W.NETA):
                    for j in range(W.NPT):
                        for k in range(NDB):
                            sel = None
                            for de in range(W.NETA):
                                for ddd in range(NDB):
                                    for dp in range(W.NPT):
                                        mm = (np.abs(e - i) <= de) & (np.abs(p - j) <= dp) & (np.abs(dd - k) <= ddd)
                                        if mm.sum() >= WP.NMIN:
                                            sel = mm
                                            break
                                    if sel is not None:
                                        break
                                if sel is not None:
                                    break
                            if sel is None:
                                sel = np.ones(len(u), bool)
                            wu, wv = WP.min_area(u[sel], v[sel], 0.995)
                            if kind == "main":
                                WU[sd, s, i, j, k], WV[sd, s, i, j, k] = wu, wv
                            else:
                                WV2[sd, s, i, j, k] = wv
                                WU[sd, s, i, j, k] = np.nanmax([WU[sd, s, i, j, k], wu])
    for s in range(1, 12):
        for arr in (WU, WV, WV2):
            col = arr[:, s]
            fill = np.nanmax(col, axis=0) if np.isfinite(col).any() else np.full(col.shape[1:], np.nan)
            for sd in range(4):
                arr[sd, s] = np.where(np.isfinite(arr[sd, s]), arr[sd, s], fill)
    np.savez(os.path.join(C.OUT, "windows_d.npz"), WU=WU, WV=WV, WV2=WV2)
    print("displaced windows from", len(U), "own stubs", flush=True)


def cmd_sample(sample, f):
    """Training candidates and the own ranks for the slot rule (truth labels)."""
    rng = np.random.default_rng(7 + f)
    sd = load_dseeds(sample, f)
    T = WinD()
    rt = build_rtable()
    nev = len(sd["counts"])
    alive = surviving(sample, f, len(sd["s_ev"]))
    keepX, keepS, keepY, ranks = [], [], [], []
    t0 = time.time()
    for e0 in range(0, nev, CHUNK):
        evs = C.read_events(sample, f, e0, min(e0 + CHUNK, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            m = np.flatnonzero((sd["s_ev"] == e) & alive)
            genuine = sd["s_tp"][m] >= 0
            m = m[genuine | (rng.random(len(m)) < 0.2)]
            if not len(m):
                continue
            X, Cc, _ = event_candidates(a, sd, m, sec_rows_of(ev), rt, T)
            if not len(Cc["row"]):
                continue
            Xf, S = features_d(X, Cc, sd, a, T)
            keepX.append(Xf); keepS.append(S.astype(np.int8)); keepY.append(Cc["lab"].astype(np.int8))
            g = X["own_avail"]
            ranks.append(np.c_[X["surf"][g], X["own_rank"][g]])
        print(f"sample {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
    X, S, y = np.concatenate(keepX), np.concatenate(keepS), np.concatenate(keepY)
    if len(y) > 1_200_000:             # at most 1.2M candidates per file stored (random), float16 features
        pick = np.sort(rng.choice(len(y), 1_200_000, replace=False))
        X, S, y = X[pick], S[pick], y[pick]
    np.savez_compressed(os.path.join(C.OUT, f"dsample_{sample}_f{f:02d}.npz"), X=X.astype(np.float16), S=S, y=y,
                        ranks=np.concatenate(ranks))


def cmd_train(nt, surfaces):
    import xgboost as xgb
    rng = np.random.default_rng(1)
    parts = {s: ([], []) for s in surfaces}
    ranks = []
    for sample, f in C.ROLES["train"]:
        d = np.load(os.path.join(C.OUT, f"dsample_{sample}_f{f:02d}.npz"))
        X, S, y = d["X"].astype(np.float32), d["S"], d["y"]
        for s in surfaces:
            m = np.flatnonzero(S == s)
            k = min(len(m), 800_000 // 5)
            pick = np.sort(rng.choice(m, k, replace=False)) if k < len(m) else m
            parts[s][0].append(X[pick]); parts[s][1].append(y[pick])
        ranks.append(d["ranks"])
        del X, S, y
    npath = os.path.join(C.OUT, f"rkd_n{nt}_nodes.json")
    nodes = json.load(open(npath)) if os.path.exists(npath) else {}
    for s in surfaces:
        X, y = np.concatenate(parts[s][0]), np.concatenate(parts[s][1])
        parts[s] = None
        if len(y) < 100 or y.sum() < 10:
            continue
        clf = xgb.XGBClassifier(n_estimators=nt, max_depth=3, learning_rate=0.3, min_child_weight=20, subsample=0.8,
                                tree_method="hist", max_bin=256, objective="binary:logistic", random_state=1, n_jobs=3)
        clf.fit(X, y)
        clf.save_model(os.path.join(C.OUT, f"rkd_n{nt}_S{s}.json"))
        nodes[str(s)] = sum(dd.count("[f") for dd in clf.get_booster().get_dump())
        print(f"displaced forest n{nt} surface {s}: {len(y)} candidates, own {y.mean():.3f}, nodes {nodes[str(s)]}",
              flush=True)
    json.dump(nodes, open(npath, "w"))
    # slots: smallest k with <= 0.1 % of own stubs (available, prompt or displaced particle) beyond the k nearest
    R = np.concatenate(ranks)
    slots = {}
    for s in range(1, 12):
        r = R[R[:, 0] == s, 1]
        if not len(r):
            slots[str(s)] = 1
            continue
        k = 1
        while k < CAPD and np.mean(r >= k) > 0.001:
            k += 1
        slots[str(s)] = k
    json.dump({"slots": slots, "containment_train": {str(s): float(np.mean(R[R[:, 0] == s, 1] >= 0))
                                                     for s in range(1, 12) if (R[:, 0] == s).any()}},
              open(os.path.join(C.OUT, "slots_d.json"), "w"), indent=1)


# ---- the 5-parameter fit by coefficient sets computed by the model at the key centre ---------------------------
# phase 3, D2 (PLAN.md): displaced fit variants by environment
#   OTF_DFIT_TAG  name suffix of the coefficient cache (fittab_d<tag>.pkl)
#   OTF_D_SCALE   "calib": the calibrated noise / material scales of calib.json (the phase-2 sets used 1, 1, 1)
#   OTF_D_FITD0   "fine": 7 classes of |d0| for the fit's key (the windows keep theirs), sets at the class value
#   OTF_FIT_SEEDALPHA=1: M1 in the triplet seed (fitmodel5.seed_jacobian3)
DFIT_TAG = os.environ.get("OTF_DFIT_TAG", "")
FIT_D0_FINE = os.environ.get("OTF_D_FITD0", "") == "fine"
FIT_D0_EDGES = np.array([0.0, 0.3, 0.6, 1.0, 1.6, 2.5, 4.0, 1e9]) if FIT_D0_FINE else D0_EDGES
FIT_D0_REP = (0.15, 0.45, 0.8, 1.3, 2.0, 3.2, 6.0) if FIT_D0_FINE else D0_REP


def fit_dbin(d0):
    return np.clip(np.searchsorted(FIT_D0_EDGES, np.abs(d0), side="right") - 1, 0, len(FIT_D0_REP) - 1)


class Table5:
    def __init__(self):
        self.path = os.path.join(C.OUT, f"fittab_d{DFIT_TAG}.pkl")
        self.cache = pickle.load(open(self.path, "rb")) if os.path.exists(self.path) else {}
        self.rt = build_rtable()
        self.mat = FM.Material(self.rt)
        self.new = 0
        if os.environ.get("OTF_D_SCALE") == "calib":
            b = json.load(open(os.path.join(C.OUT, "calib.json")))["best"]
            FM.SCALE.update(noise=b["noise"], ot=b["ot"], inner=b["inner"])
        if FM.SEED_ALPHA:
            FM.ALPHA_SIGN = float(np.load(os.path.join(C.OUT, "windows5.npz"))["alpha_sign"]) if os.path.exists(
                os.path.join(C.OUT, "windows5.npz")) else -1.0

    def save(self):
        pickle.dump(self.cache, open(self.path, "wb"))

    def get(self, key):
        if key in self.cache:
            return self.cache[key]
        seed, pattern, eb, pb, zb, dbk = key
        eta = (eb + 0.5) * 0.1
        t = float(np.sinh(eta))
        pt = (2.4, 3.8, 6.8, 15.0)[pb]
        z0 = Z0_REP5[zb]
        sgn = 1 if dbk >= 0 else -1
        d0m = FIT_D0_REP[abs(dbk) - 1] if dbk != 0 else 0.5
        lay = []
        for S in range(1, 12):
            c = (pattern // 3 ** S) % 3
            if c:
                lay.append((S, c == 2))
        Ks, Ps = [], []
        for q in (1, -1):
            rinv = q * G.C_B / pt
            d0 = sgn * d0m * q          # the class is the sign of d0 x charge
            p = np.array([rinv, 0.0, d0, t, z0])
            sst = [self.synth(S, p, S <= 3 or S >= 7) for S in SEED_SURF_D[seed]]
            for st in sst:                   # M1: the rms strip angle of a disc seed stub
                st["alpha"] = FM.ALPHA_RMS_CM / st["r"] if st["surf"] >= 7 else 0.0
            pst = [self.synth(S, p, hv) for S, hv in lay]
            try:
                K, P, _ = F5.model_KP5(p, pt, stackd(sst, t), stackd(pst, t), self.mat, TAKE3[seed])
            except np.linalg.LinAlgError:
                continue
            Ks.append(K); Ps.append(P)
        v = (np.mean(Ks, 0), np.mean(Ps, 0)) if Ks else None
        self.cache[key] = v
        self.new += 1
        return v

    def synth(self, S, p, ps):
        rinv, phi0, d0, t, z0 = p
        if S <= 6:
            r = G.BARREL_RREF[S]
            for _ in range(2):
                z = float(np.clip(G.z_at_r_d0(r, z0, t, rinv, d0), -G.ZMAX[S] + 0.5, G.ZMAX[S] - 0.5))
                r = float(self.rt.r(S, abs(z)))
            tilt = S in FM.FLAT_ZMAX and abs(z) > FM.FLAT_ZMAX[S]
            ps = S <= 3
        else:
            z = float(np.sign(t) * G.DISC_Z[S])
            lo, hi = G.DISC_R[S]
            r = float(np.clip(np.nan_to_num(G.r_at_z_d0(np.array([z]), z0, t, rinv, d0)[0], nan=(lo + hi) / 2),
                              lo + 0.5, hi - 0.5))
            tilt = False
        r = max(r, abs(d0) + 1.0)
        ph = float(G.phi_at_r_d0(r, phi0, rinv, d0))
        return dict(surf=S, ps=bool(ps), tilt=tilt, r=r, z=z, phi=ph, x=r * np.cos(ph), y=r * np.sin(ph), strip=509.5,
                    flip=False)


def stackd(stubs, t):
    out = {k: np.array([s[k] for s in stubs]) for k in stubs[0]}
    out["t"] = t
    return out


def key_parts5(seed, t, rinv, z0, d0, pattern):
    eb = np.minimum((np.abs(np.arcsinh(t)) / 0.1).astype(np.int64), 23)
    pb = np.clip(np.searchsorted(PT_EDGES, G.C_B / np.maximum(np.abs(rinv), 1e-9), side="right") - 1, 0, 3)
    zb = np.clip(np.searchsorted(Z0_EDGES5, z0 * np.sign(t), side="right") - 1, 0, 3)
    dbk = (fit_dbin(d0) + 1) * np.where(d0 * rinv >= 0, 1, -1)
    return seed, pattern, eb, pb, zb, dbk


def fit_options5(sd, si_all, X, Cc, score, slots, tau, tab):
    """As chain.fit_options with 5 parameters, for the seeds si_all of one chunk (local crossing / candidate arrays)."""
    import chain as CH
    n = len(si_all)
    loc = {int(s): i for i, s in enumerate(si_all)}
    xi = Cc["x_idx"].astype(np.int64)
    surf_c = X["surf"][xi].astype(np.int64)
    cap = np.array([0] + [slots[str(s)] for s in range(1, 12)])
    order = np.lexsort((Cc["rank"], -score, xi))
    order = order[Cc["rank"][order] < cap[surf_c[order]]]
    xs = xi[order]
    first = np.r_[True, xs[1:] != xs[:-1]] if len(xs) else np.zeros(0, bool)
    pos = np.arange(len(xs)) - np.maximum.accumulate(np.where(first, np.arange(len(xs)), 0)) if len(xs) else xs
    top_c, sec_c = order[pos == 0], order[pos == 1]
    seedloc = np.array([loc[int(s)] for s in X["seed_idx"]], np.int64) if len(X["seed_idx"]) else np.zeros(0, np.int64)
    TOP = np.full((n, 12), -1, np.int64)
    SEC = np.full((n, 12), -1, np.int64)
    TOP[seedloc[xi[top_c]], surf_c[top_c]] = top_c
    SEC[seedloc[xi[sec_c]], surf_c[sec_c]] = sec_c
    tsc = np.where(TOP >= 0, score[np.maximum(TOP, 0)], -1.0)
    ssc = np.where(SEC >= 0, score[np.maximum(SEC, 0)], -1.0)
    kept = tsc >= tau
    nk = kept.sum(1)
    cdl = {"c_u": Cc["u"], "c_v": Cc["v"], "c_ps": Cc["ps"]}
    TU, TV, TPS = CH.stub_coords(cdl, np.where(kept, TOP, -1))
    marg = np.where(kept & (SEC >= 0), tsc - ssc, np.inf)
    sstar = np.where(np.isfinite(marg).any(1), np.argmin(marg, 1), -1)
    NOPT = 24
    CHI = np.full((n, NOPT), np.inf, np.float32)
    NDF = np.zeros((n, NOPT), np.int16)
    D = np.zeros((n, NOPT, 5), np.float32)
    seed = sd["s_seed"][si_all].astype(np.int64)
    t, rinv, z0, d0 = (sd[f"s_{k}"][si_all].astype(np.float64) for k in ("t", "rinv", "z0", "d0"))
    w3 = 3 ** np.arange(12)
    for base in (0, 1):
        U, V, PS = TU.copy(), TV.copy(), TPS.copy()
        valid = nk >= 1
        if base == 1:
            has = sstar >= 0
            valid &= has
            rows = np.flatnonzero(has)
            su, sv, sps = CH.stub_coords(cdl, SEC[rows, sstar[rows]])
            U[rows, sstar[rows]], V[rows, sstar[rows]], PS[rows, sstar[rows]] = su, sv, sps
        code = np.where(kept, 1 + PS.astype(np.int64), 0)
        pattern = (code * w3[None, :]).sum(1)
        idx = np.flatnonzero(valid)
        if not len(idx):
            continue
        kp = key_parts5(seed[idx], t[idx], rinv[idx], z0[idx], d0[idx], pattern[idx])
        keys = np.stack(kp, 1)
        uk, inv = np.unique(keys, axis=0, return_inverse=True)
        inv = inv.ravel()
        neg = t[idx] < 0
        for g in range(len(uk)):
            members = idx[inv == g]
            key = tuple(int(v) for v in uk[g])
            v = tab.get(key)
            if v is None:
                continue
            K, P = v
            lay, vpos, m = FM_layout(key[1])
            cols = []
            for S, hv in lay:
                cols.append(U[members, S])
                if hv:
                    cols.append(V[members, S])
            Xm = np.stack(cols, 1)
            ng = neg[inv == g]
            Xm[np.ix_(ng, vpos)] *= -1
            Z = Xm @ P
            chi2 = np.einsum("ij,ij->i", Xm, Z)
            Dm = Xm @ K.T
            off = 0 if base == 0 else 12
            CHI[members, off] = chi2
            NDF[members, off] = m
            D[members, off] = Dm
            if len(lay) >= 2:
                p_ = 0
                for S, hv in lay:
                    ids = [p_, p_ + 1] if hv else [p_]
                    p_ += len(ids)
                    Pinv = np.linalg.inv(P[np.ix_(ids, ids)])
                    zr = Z[:, ids]
                    CHI[members, off + S] = chi2 - np.einsum("ij,jk,ik->i", zr, Pinv, zr)
                    NDF[members, off + S] = m - len(ids)
                    D[members, off + S] = Dm - zr @ Pinv @ K[:, ids].T
    negall = t < 0
    D[negall, :, 3] *= -1
    D[negall, :, 4] *= -1
    rows = np.flatnonzero(sstar >= 0)
    CHI[rows, 12 + sstar[rows]] = np.inf
    return {"chi2": CHI, "ndf": NDF, "d": D, "kept": kept, "sstar": sstar, "nk": nk, "TOP": TOP, "SEC": SEC}


def FM_layout(pattern):
    from fittables import pattern_layout
    return pattern_layout(pattern)


FIELD5 = np.load(os.environ["OTF_D_FIELD"])["fcorr"] if os.environ.get("OTF_D_FIELD") else None
# phase 4: OTF_DREC_EXT=1 keeps, per accepted track, the per-surface choice details for the track-MVA records
# (ranking scores, the fit's input residuals, bend residuals, second-choice / skip flags, chi2, ndf, option, the
# parameters before the field correction); nothing else changes
EXT = os.environ.get("OTF_DREC_EXT") == "1"


def chi2_split5(sd, m, F, Cc, opt, tab, chi2):
    """Phase 4 (EXT): each track's chi2 of the chosen option split into r-phi and r-z (rec_common.option_terms with
    the track's base set, the skip by the Schur complement); checked against the option's chi2."""
    import chain as CH
    import rec_common as RC
    w3 = 3 ** np.arange(12)
    cdl = {"c_u": Cc["u"], "c_v": Cc["v"], "c_ps": Cc["ps"]}
    n = len(opt)
    rphi, rz = np.zeros(n, np.float32), np.zeros(n, np.float32)
    for i in np.flatnonzero(opt >= 0):
        s_ = int(m[i])
        cidx = np.where(F["kept"][i], F["TOP"][i], -1)
        if opt[i] >= 12:
            cidx[F["sstar"][i]] = F["SEC"][i, F["sstar"][i]]
        u_, v_, ps_ = CH.stub_coords(cdl, cidx)
        pattern = int((np.where(F["kept"][i], 1 + ps_.astype(np.int64), 0) * w3).sum())
        kp = key_parts5(np.array([sd["s_seed"][s_]]), np.array([sd["s_t"][s_]]), np.array([sd["s_rinv"][s_]]),
                        np.array([sd["s_z0"][s_]]), np.array([sd["s_d0"][s_]]), np.array([pattern]))
        v = tab.get(tuple(int(np.asarray(x).ravel()[0]) for x in kp))
        sk = int(opt[i] - 12 if opt[i] >= 12 else opt[i])
        a_, b_, tot = RC.option_terms(u_, v_, FM_layout(pattern), v[1], sd["s_t"][s_] < 0, sk if 1 <= sk <= 11 else -1)
        assert abs(tot - chi2[i]) <= 1e-3 * max(abs(chi2[i]), 1.0), (tot, chi2[i])
        rphi[i], rz[i] = a_, b_
    return rphi, rz


def cmd_run(sample, f, nts=(50, 20), only=None):
    """Per chunk: candidates, scores, the grid configs (or the one config `only` = (nt, tau, price, C)); every accepted
    track per config (before duplicate removal) with its stub rows; then, in this process, the evaluation
    (dchain_eval.evaluate_file): metrics for every config -> out/drun_<sample>_fNN.json; with `only`, the records of
    that config -> out/drec_<sample>_fNN.npz."""
    import xgboost as xgb
    import chain as CH
    sd = load_dseeds(sample, f)
    T = WinD()
    rt = build_rtable()
    tab = Table5()
    slots = json.load(open(os.path.join(C.OUT, "slots_d.json")))["slots"]
    if only is not None:
        nts = (int(only[0]),)
    elif os.environ.get("OTF_D_NTS"):              # phase 3, D3: the grid of one forest size only
        nts = tuple(int(x) for x in os.environ["OTF_D_NTS"].split(","))
    models = {}
    for nt in nts:
        for s in range(1, 12):
            pth = os.path.join(C.OUT, f"rkd_n{nt}_S{s}.json")
            if os.path.exists(pth):
                clf = xgb.XGBClassifier()
                clf.load_model(pth)
                clf.set_params(n_jobs=3)
                models[(nt, s)] = clf
    nev = len(sd["counts"])
    alive = surviving(sample, f, len(sd["s_ev"]))
    REC = {}
    t0 = time.time()
    for e0 in range(0, nev, CHUNK):
        evs = C.read_events(sample, f, e0, min(e0 + CHUNK, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            m = np.flatnonzero((sd["s_ev"] == e) & alive)
            if not len(m):
                continue
            X, Cc, _ = event_candidates(a, sd, m, sec_rows_of(ev), rt, T)
            if not len(Cc["row"]):
                continue
            Xf, S = features_d(X, Cc, sd, a, T)
            for nt in nts:
                score = np.full(len(S), -1.0, np.float32)
                for s in range(1, 12):
                    mm = S == s
                    if mm.any() and (nt, s) in models:
                        score[mm] = models[(nt, s)].predict_proba(Xf[mm])[:, 1]
                for tau in (TAUS_D if only is None else (only[1],)):
                    F = fit_options5(sd, m, X, Cc, score, slots, tau, tab)
                    for price in (PRICES_D if only is None else (only[2],)):
                        opt = CH.choose(F, price)
                        nn = len(opt)
                        o = np.maximum(opt, 0)
                        chi2 = F["chi2"][np.arange(nn), o]
                        ndf = F["ndf"][np.arange(nn), o]
                        d = F["d"][np.arange(nn), o]
                        # stub rows of the chosen option
                        use = np.where(F["kept"], F["TOP"], -1)
                        bb = np.flatnonzero((opt >= 12) & (F["sstar"] >= 0))
                        use[bb, F["sstar"][bb]] = F["SEC"][bb, F["sstar"][bb]]
                        sk = np.where(opt >= 12, opt - 12, opt)
                        rr = np.flatnonzero((sk >= 1) & (sk <= 11))
                        use[rr, sk[rr]] = -1
                        use[opt < 0] = -1
                        nproj = (use[:, 1:] >= 0).sum(1)
                        rows = np.where(use[:, 1:] >= 0, Cc["row"][np.maximum(use[:, 1:], 0)], -1)
                        p0 = np.column_stack([sd["s_rinv"][m], sd["s_phi0"][m], sd["s_d0"][m], sd["s_t"][m], sd["s_z0"][m]])
                        par = p0 + d
                        par[:, 1] = G.wrap(par[:, 1])
                        if EXT:
                            ux = np.maximum(use, 0)
                            secf = np.zeros(use.shape, bool)
                            secf[bb, F["sstar"][bb]] = True
                            skf = np.zeros(use.shape, bool)
                            skf[rr, sk[rr]] = F["kept"][rr, sk[rr]]
                            secf &= use >= 0
                            skf[opt < 0] = False
                            psu = (use >= 0) & Cc["ps"][ux].astype(bool)
                            ext = {"ext_score": np.where(use >= 0, score[ux], -1.0)[:, 1:].astype(np.float32),
                                   "ext_best": np.where(F["TOP"] >= 0, score[np.maximum(F["TOP"], 0)], -1.0)[:, 1:].astype(np.float32),
                                   "ext_useed": np.where(use >= 0, Cc["u"][ux], np.nan)[:, 1:].astype(np.float32),
                                   "ext_vseed": np.where(psu, Cc["v"][ux], np.nan)[:, 1:].astype(np.float32),
                                   "ext_db": np.where(use >= 0, Cc["db"][ux], np.nan)[:, 1:].astype(np.float32),
                                   "ext_second": secf[:, 1:], "ext_skip": skf[:, 1:],
                                   "ext_chi2": chi2.astype(np.float32), "ext_ndf": ndf.astype(np.int16),
                                   "ext_opt": opt.astype(np.int8), "ext_par_nofield": par.astype(np.float32)}
                            ext["ext_chi2_rphi"], ext["ext_chi2_rz"] = chi2_split5(sd, m, F, Cc, opt, tab, chi2)
                        if FIELD5 is not None:          # phase 3, deviation 27: the pooled prompt field correction
                            p4 = FT.field_correct(par[:, [0, 1, 3, 4]], np.zeros(len(par), np.int64), FIELD5)
                            par[:, 0], par[:, 1] = p4[:, 0], p4[:, 1]
                        cn = chi2 / np.maximum(ndf, 1)
                        for Cc_ in (CGRID_D if only is None else (only[3],)):
                            acc = np.flatnonzero((opt >= 0) & (nproj >= 1) & (cn < Cc_))
                            key = (nt, tau, price, Cc_)
                            R = REC.setdefault(key, {k: [] for k in ("seed_idx", "rows", "par", "cn", "nst")})
                            R["seed_idx"].append(m[acc]); R["rows"].append(rows[acc].astype(np.int16))
                            R["par"].append(par[acc].astype(np.float32)); R["cn"].append(cn[acc].astype(np.float16))
                            R["nst"].append((nproj[acc] + 3).astype(np.int8))
                            if EXT:
                                for k_, v_ in ext.items():
                                    R.setdefault(k_, []).append(v_[acc])
        print(f"run {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s, new sets {tab.new}", flush=True)
        tab.save()
    dt = {}
    for i, (key, R) in enumerate(sorted(REC.items())):
        for k, v in R.items():
            dt[f"c{i}_{k}"] = np.concatenate(v) if v else np.zeros(0)
        dt[f"c{i}_cfg"] = np.array(key, float)
    dt["ncfg"] = np.array([len(REC)])
    del REC
    # phase 3: free the forests and the candidate arrays before the evaluation loads the prompt chain (memory guard)
    import gc
    del models
    gc.collect()
    import dchain_eval as DE
    res, rec, _ = DE.evaluate_file(sample, f, 0 if only is not None else None, dt=dt)
    tag = f"n{int(only[0])}_" if only is not None else ""
    json.dump(res, open(os.path.join(C.OUT, f"drun{os.environ.get('OTF_DREC_TAG', '')}_{tag}{sample}_f{f:02d}.json"),
                        "w"), indent=1)
    if only is not None:
        # phase 3: OTF_DREC_TAG names a new record set (the phase-2 records stay as they are)
        np.savez_compressed(os.path.join(C.OUT, f"drec{os.environ.get('OTF_DREC_TAG', '')}_{tag}{sample}_f{f:02d}.npz"),
                            **rec)
    print("evaluated", sample, f, flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "own":
        cmd_own(sys.argv[2], int(sys.argv[3]))
    elif cmd == "windows":
        cmd_windows()
    elif cmd == "sample":
        cmd_sample(sys.argv[2], int(sys.argv[3]))
    elif cmd == "train":
        cmd_train(int(sys.argv[2]), tuple(int(x) for x in sys.argv[3].split(",")))
    elif cmd == "run":
        only = tuple(float(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 else None
        cmd_run(sys.argv[2], int(sys.argv[3]), only=only)
