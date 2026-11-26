"""Chain + track MVAs (_OTBRGBL) against the hybrid's Kalman filter + its TrackQuality BDT (PLAN_OTBRGBL section 6).

  TQ_OUT=out_OTBRGBL python -B compare_otb.py --clean <layout> [--corr "<layout>:<net prefix>" ...] [--out NAME]
  -> out_OTBRGBL/cmp_<NAME>.json

Baseline exactly as the nano gives it (no correction): prompt L1TTrack (5-parameter KF) + trkMVA1; displaced
L1TExtTrack + trkMVA1 (today's prompt-trained BDT applied to the extended tracks). Track-to-particle: the OT study's
nano-only TTTrackAssociator emulation on both sides (build_otb.py).

1. Selection: efficiency (prompt particles / displaced particles of the OT study), fakes and duplicates per event,
   against a cut on the clean output (chain + clean forest of <layout>: separate = prompt forest on prompt tracks and
   displaced forest on displaced tracks; shared = the shared forest) and on trkMVA1 (hybrid). Curves on test for cuts
   0, 0.02, ..., 1. Points chosen on validation TTbar 8: P0 hybrid uncut; P1, P2 hybrid at the trkMVA1 cut keeping 50 %
   and 25 % of its uncut fakes; for each, the chain at the loosest clean cut whose validation fakes are at most the
   hybrid's. Displaced also: (b') the clean cut whose validation displaced efficiency is closest to the OT study's
   point (b) (82.3 %). Test (TTbar 9, 10) and H->tautau 1-5 at those cuts; paired event bootstrap (200).
   Displaced chain output = prompt end-state tracks + displaced records (PLAN_OTBRGBL deviation 5).
2. Resolution: particles both find (each side's best-matched track: most stubs, then lowest chi2), per truth class;
   core and 95 % half-width of (estimate - truth) for d0 [um], z0 [um], tanL [1e-3], 1/R [1e-5 / cm], phi0 [mrad];
   the chain's fit alone and the chain + network outputs (--corr: corrections and the d0 output of the given
   network, 8 bits); 1/R truth = sign x q x C_B / pT on both sides (the physical constant, so a scale bias counts).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evaluate as E  # noqa: E402
import tqcommon as C  # noqa: E402

C_B = 0.01 * 0.299792458 * 3.8112
GROUPS = {"val": C.ROLES["val"], "test": C.ROLES["test"], "test_htt": C.ROLES["test_htt"]}
CUTS = np.round(np.arange(0, 1.0001, 0.02), 4)
OT_POINT_B_VAL_EFF = 0.823
PN = ("d0", "z0", "tanl", "rinv", "phi")
UNITS = (1e4, 1e4, 1e3, 1e5, 1e3)


def load_group(group, scores, corr):
    """Concatenate the files of a group: particles, hybrid tracks, chain tracks (with clean scores, corrections)."""
    Z = np.load(os.path.join(C.OUT, "features_shared_OTBRGBL.npz"))
    zs, zf, zc = Z["sample"], Z["fnum"], Z["chain"]
    P, H, X, T = [], [], [], []
    ev_off = 0
    for s, f in group:
        b = np.load(os.path.join(C.OUT, f"b_{s}_f{f:02d}.npz"))
        nev = int(b["nev"][0])
        sc = 0 if s == "ttbar" else 1
        P.append({k[2:]: b[k] for k in b.files if k.startswith("p_")})
        P[-1]["ev"] = P[-1]["ev"] + ev_off
        for pre, L in (("h_", H), ("x_", X)):
            d = {k[2:]: b[k] for k in b.files if k.startswith(pre) and "check" not in k}
            d["ev"] = d["ev"] + ev_off
            L.append(d)
        rows = np.flatnonzero((zs == sc) & (zf == f))
        for ch in (0, 1):
            pre = "prompt" if ch == 0 else "displaced"
            rr = rows[zc[rows] == ch]
            assert len(rr) == len(b[f"{pre}_ev_index"])
            T.append({"ev": b[f"{pre}_ev_index"].astype(np.int64) + ev_off, "tp": b[f"{pre}_t_tp_index"].astype(np.int64),
                      "chain": np.full(len(rr), ch), "score": scores[rr], "nstub": b[f"{pre}_nstub"].astype(float),
                      "chi": b[f"{pre}_chi2ndf"].astype(float),
                      "par": np.column_stack([b[f"{pre}_d0"], b[f"{pre}_z0"], b[f"{pre}_tanl"], b[f"{pre}_rinv"], b[f"{pre}_phi0"]]).astype(float),
                      "corr": corr[rr]})
        ev_off += nev
    cat = lambda L: {k: np.concatenate([x[k] for x in L]) for k in L[0]}  # noqa: E731
    return cat(P), cat(H), cat(X), cat(T), ev_off


def sel_metrics(pm, P, tr, keep, w_ev):
    """Efficiency over particles pm, fakes and duplicates per event, of tracks `keep`, with event weights w_ev."""
    tp, ev = tr["tp"][keep], tr["ev"][keep]
    okm = tp >= 0
    key = (ev[okm] << 32) | tp[okm]
    pk = (P["ev"] << 32) | P["idx"]
    found = np.isin(pk, key)
    wp = w_ev[P["ev"]]
    eff = float(np.sum(wp * (found & pm)) / max(np.sum(wp * pm), 1))
    wt = w_ev[ev]
    nevw = max(np.sum(w_ev), 1)
    fakes = float(np.sum(wt * ~okm) / nevw)
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    dups = float(np.sum(wt[okm] * (cnt[inv] - 1) / cnt[inv]) / nevw)
    return eff, fakes, dups


def best_match(tr, keys):
    ok = tr["tp"] >= 0
    key = (tr["ev"][ok] << 32) | tr["tp"][ok]
    idx = np.flatnonzero(ok)
    o = np.lexsort((tr["chi"][idx], -tr["nstub"][idx], key))
    key, idx = key[o], idx[o]
    first = np.r_[True, key[1:] != key[:-1]]
    key, idx = key[first], idx[first]
    j = np.minimum(np.searchsorted(key, keys), max(len(key) - 1, 0))
    return np.where((len(key) > 0) & (key[j] == keys), idx[j], -1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clean", default="prompt", help="separate (per-chain forests) or shared")
    ap.add_argument("--corr", nargs="*", default=[])
    ap.add_argument("--out", default="main")
    a = ap.parse_args()
    Z = np.load(os.path.join(C.OUT, "features_shared_OTBRGBL.npz"))
    n = len(Z["role"])
    n_prompt = int((Z["chain"] == 0).sum())
    # clean scores in the shared order
    scores = np.full(n, np.nan)
    if a.clean == "shared":
        scores[:] = 1 / (1 + np.exp(-np.load(os.path.join(C.OUT, "trees", "clean_d3_n100_shared_OTBRGBL", "pred.npz"))["F"]))
    else:
        for lay, off in (("prompt", 0), ("displaced", n_prompt)):
            F = np.load(os.path.join(C.OUT, "trees", f"clean_d3_n100_{lay}_OTBRGBL", "pred.npz"))["F"]
            scores[off:off + len(F)] = 1 / (1 + np.exp(-F))
    # network outputs (8 bits) in the shared order: corrections of the five parameters (width units -> cm, rad)
    corr = np.zeros((n, 5))
    corr_from = {}
    for spec in a.corr:
        lay, pre = spec.split(":")
        ch = E.choose(f"{pre}_{lay}_OTBRGBL", "qat8")
        nn = n if lay == "shared" else int((Z["chain"] == (1 if lay == "displaced" else 0)).sum())
        off = n_prompt if lay == "displaced" else 0
        pr = E.net_preds(ch, "qat8", nn)
        if "CORR" not in pr:
            continue
        for k, p in enumerate(ch["rec"]["corrections"]):
            j = PN.index(p)
            v = np.nan_to_num(pr["CORR"][:, k]) / {"d0": 1e4, "z0": 1e4, "tanl": 1e5, "rinv": 1e6, "phi": 1e6}[p]
            corr[off:off + len(v), j] = np.where(np.isfinite(pr["CORR"][:, k]), v, 0.0)
            corr_from[p] = corr_from.get(p, []) + [os.path.basename(ch["run"])]
    res = {"clean_layout": a.clean, "corrections_from": corr_from, "selection": {}, "resolution": {}}
    G = {g: load_group(fl, scores, corr) for g, fl in GROUPS.items()}
    # ---- 1. selection
    for kind in ("prompt", "displaced"):
        hyb = "h" if kind == "prompt" else "x"
        out = {}
        Pv, Hv, Xv, Tv, nev_v = G["val"]
        hv = Hv if hyb == "h" else Xv
        tchain = (Tv["chain"] == 0) if kind == "prompt" else np.ones(len(Tv["tp"]), bool)
        pm_v = Pv["prompt"] if kind == "prompt" else Pv["displaced"]
        w1 = np.ones(nev_v)
        hcurve = [sel_metrics(pm_v, Pv, hv, hv["mva"] >= c, w1) for c in CUTS]
        ccurve = [sel_metrics(pm_v, Pv, Tv, tchain & (Tv["score"] >= c), w1) for c in CUTS]
        f0 = hcurve[0][1]
        pts = {"P0 hybrid uncut": 0.0}
        for frac, nm in ((0.5, "P1 hybrid at 50 % of its fakes"), (0.25, "P2 hybrid at 25 % of its fakes")):
            ok = [i for i, c in enumerate(hcurve) if c[1] <= frac * f0]
            pts[nm] = float(CUTS[ok[0]]) if ok else 1.0
        choice = {}
        for nm, hc in pts.items():
            hf = hcurve[int(round(hc / 0.02))][1]
            ok = [i for i, c in enumerate(ccurve) if c[1] <= hf]
            choice[nm] = (hc, float(CUTS[ok[0]]) if ok else 1.0)
        if kind == "displaced":
            i = int(np.argmin([abs(c[0] - OT_POINT_B_VAL_EFF) for c in ccurve]))
            choice["(b') chain at the OT study's point-(b) efficiency"] = (None, float(CUTS[i]))
        out["choice_on_validation"] = {k: {"hybrid_trkMVA1_cut": v[0], "chain_clean_cut": v[1]} for k, v in choice.items()}
        out["validation_curves"] = {"cuts": CUTS.tolist(), "hybrid": hcurve, "chain": ccurve}
        for g in ("test", "test_htt"):
            P_, H_, X_, T_, nev = G[g]
            h_ = H_ if hyb == "h" else X_
            tch = (T_["chain"] == 0) if kind == "prompt" else np.ones(len(T_["tp"]), bool)
            pm = P_["prompt"] if kind == "prompt" else P_["displaced"]
            rng = np.random.default_rng(7)
            draws = [np.ones(nev)] + [np.bincount(rng.integers(0, nev, nev), minlength=nev).astype(float) for _ in range(200)]
            gout = {"curves": {"cuts": CUTS.tolist(), "hybrid": [sel_metrics(pm, P_, h_, h_["mva"] >= c, draws[0]) for c in CUTS],
                               "chain": [sel_metrics(pm, P_, T_, tch & (T_["score"] >= c), draws[0]) for c in CUTS]},
                    "n_particles": int(pm.sum()), "n_events": int(nev), "points": {}}
            for nm, (hc, cc) in choice.items():
                hm = np.array([sel_metrics(pm, P_, h_, h_["mva"] >= (hc if hc is not None else 0.0), w) for w in draws])
                cm = np.array([sel_metrics(pm, P_, T_, tch & (T_["score"] >= cc), w) for w in draws])
                d = cm - hm
                gout["points"][nm] = {"hybrid": hm[0].tolist(), "chain": cm[0].tolist(),
                                      "chain_minus_hybrid": [[float(d[0, j]), float(np.std(d[1:, j]))] for j in range(3)],
                                      "cuts": {"trkMVA1": hc, "clean": cc}}
            out[g] = gout
        res["selection"][kind] = out
        C.log("selection", kind, json.dumps({g: out[g]["points"] for g in ("test",)})[:1500])
    # ---- 2b. resolution after selection (coordinator 13:00): both sides cut at the matched points of section 1
    res["resolution_after_selection"] = {}
    for kind in ("prompt", "displaced"):
        hyb = "h" if kind == "prompt" else "x"
        out = {}
        for g in ("test", "test_htt"):
            P_, H_, X_, T_, nev = G[g]
            h_ = H_ if hyb == "h" else X_
            tsel0 = (T_["chain"] == 0) if kind == "prompt" else (T_["chain"] == 1)
            pm = P_["prompt"] if kind == "prompt" else P_["displaced"]
            pk = ((P_["ev"] << 32) | P_["idx"])[pm]
            gout = {}
            for nm, v in res["selection"][kind]["choice_on_validation"].items():
                hc = v["hybrid_trkMVA1_cut"] if v["hybrid_trkMVA1_cut"] is not None else 0.0
                cc = v["chain_clean_cut"]
                tk = tsel0 & (T_["score"] >= cc)
                tsel = {k: vv[tk] for k, vv in T_.items()}
                hk = h_["mva"] >= hc
                hsel = {k: vv[hk] for k, vv in h_.items()}
                bc = best_match(tsel, pk)
                bh = best_match(hsel, pk)
                both = (bc >= 0) & (bh >= 0)
                Pm = {k: vv[pm][both] for k, vv in P_.items()}
                ic, ih = bc[both], bh[both]
                truth = np.column_stack([Pm["d0"], Pm["z0"], np.sinh(Pm["eta"]), C_B * Pm["q"] / Pm["pt"], Pm["phi0"]])
                ests = {"chain fit": tsel["par"][ic], "chain + network": tsel["par"][ic] + tsel["corr"][ic], "hybrid": hsel["par"][ih]}
                qs_c = np.sign(np.median(tsel["par"][ic, 3] * Pm["q"])) if len(ic) else 1.0
                qs_h = np.sign(np.median(hsel["par"][ih, 3] * Pm["q"])) if len(ih) else 1.0
                rr = {}
                for en, est in ests.items():
                    tt = truth.copy()
                    tt[:, 3] *= qs_h if en == "hybrid" else qs_c
                    r = est - tt
                    r[:, 4] = C.wrap(r[:, 4])
                    rr[en] = r * np.array(UNITS)
                rng = np.random.default_rng(7)
                evs = Pm["ev"]
                uev, inv = np.unique(evs, return_inverse=True) if len(evs) else (np.zeros(0), np.zeros(0, int))
                groups = [np.flatnonzero(inv == i) for i in range(len(uev))]
                draws = [np.arange(len(evs))] + [np.concatenate([groups[i] for i in rng.integers(0, len(uev), len(uev))])
                                                  for _ in range(200)] if len(uev) else [np.arange(0)]
                cls = {"prompt": Pm["rprod"] <= 0.1, "b/c daughters": Pm["bc"], "displaced": Pm["rprod"] > 0.1,
                       "all": np.ones(len(evs), bool)}
                pe = {"n_both": int(both.sum()), "cuts": {"trkMVA1": hc, "clean": cc}, "classes": {}}
                for cn, cm_ in cls.items():
                    if cm_.sum() < 20:
                        pe["classes"][cn] = {"n": int(cm_.sum())}
                        continue
                    e = {"n": int(cm_.sum())}
                    vals = {en: [] for en in rr}
                    for dr in draws:
                        ii = dr[cm_[dr]]
                        for en, r in rr.items():
                            q = np.quantile(r[ii], [0.025, 0.16, 0.84, 0.975], axis=0)
                            vals[en].append(np.stack([(q[2] - q[1]) / 2, (q[3] - q[0]) / 2]))
                    for en in vals:
                        A_ = np.array(vals[en])
                        e[en] = A_[0].tolist()
                        if en != "hybrid":
                            dd = A_ - np.array(vals["hybrid"])
                            e[en + " minus hybrid"] = [[[float(dd[0, w, j]), float(np.std(dd[1:, w, j]))] for j in range(5)] for w in range(2)]
                    pe["classes"][cn] = e
                gout[nm] = pe
            out[g] = gout
        res["resolution_after_selection"][kind] = out
    # ---- 2. resolution on particles both find
    for kind in ("prompt", "displaced"):
        hyb = "h" if kind == "prompt" else "x"
        out = {}
        for g in ("test", "test_htt"):
            P_, H_, X_, T_, nev = G[g]
            h_ = H_ if hyb == "h" else X_
            tsel = {k: v[(T_["chain"] == 0) if kind == "prompt" else (T_["chain"] == 1)] for k, v in T_.items()}
            pm = P_["prompt"] if kind == "prompt" else P_["displaced"]
            pk = ((P_["ev"] << 32) | P_["idx"])[pm]
            bc = best_match(tsel, pk)
            bh = best_match(h_, pk)
            both = (bc >= 0) & (bh >= 0)
            Pm = {k: v[pm][both] for k, v in P_.items()}
            ic, ih = bc[both], bh[both]
            qsign_c = np.sign(np.median(tsel["par"][ic, 3] * Pm["q"]))
            qsign_h = np.sign(np.median(h_["par"][ih, 3] * Pm["q"]))
            truth = np.column_stack([Pm["d0"], Pm["z0"], np.sinh(Pm["eta"]), C_B * Pm["q"] / Pm["pt"], Pm["phi0"]])
            ests = {"chain fit": tsel["par"][ic], "chain + network": tsel["par"][ic] + tsel["corr"][ic],
                    "hybrid": h_["par"][ih]}
            res_ = {}
            for nm, est in ests.items():
                tt = truth.copy()
                tt[:, 3] *= qsign_h if nm == "hybrid" else qsign_c
                r = est - tt
                r[:, 4] = C.wrap(r[:, 4])
                res_[nm] = r * np.array(UNITS)
            rng = np.random.default_rng(7)
            evs = Pm["ev"]
            cls = {"prompt": Pm["rprod"] <= 0.1, "b/c daughters": Pm["bc"], "displaced": Pm["rprod"] > 0.1, "all": np.ones(len(evs), bool)}
            gout = {"n_both": int(both.sum()), "classes": {}}
            draws = [np.arange(len(evs))]
            uev, inv = np.unique(evs, return_inverse=True)
            groups = [np.flatnonzero(inv == i) for i in range(len(uev))]
            for _ in range(200):
                pick = rng.integers(0, len(uev), len(uev))
                draws.append(np.concatenate([groups[i] for i in pick]))
            for cn, cm_ in cls.items():
                if cm_.sum() < 40:
                    continue
                e = {"n": int(cm_.sum())}
                vals = {nm: [] for nm in res_}
                for dr in draws:
                    ii = dr[cm_[dr]]
                    for nm, r in res_.items():
                        q = np.quantile(r[ii], [0.025, 0.16, 0.84, 0.975], axis=0)
                        vals[nm].append(np.stack([(q[2] - q[1]) / 2, (q[3] - q[0]) / 2]))
                for nm in vals:
                    A_ = np.array(vals[nm])
                    e[nm] = A_[0].tolist()
                    if nm != "hybrid":
                        dd = A_ - np.array(vals["hybrid"])
                        e[nm + " minus hybrid"] = [[[float(dd[0, w, j]), float(np.std(dd[1:, w, j]))] for j in range(5)] for w in range(2)]
                gout["classes"][cn] = e
            out[g] = gout
        res["resolution"][kind] = out
    p = os.path.join(C.OUT, f"cmp_{a.out}.json")
    json.dump(res, open(p, "w"), indent=1)
    C.log("wrote", p)


if __name__ == "__main__":
    main()
