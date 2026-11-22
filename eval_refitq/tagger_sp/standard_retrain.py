"""The standard track MVAs (the six track-quality heads) retrained with the physicist's confirmed input list, against the
current 38 inputs, per detector scenario, in four angle variants, and in two parametrized (pooled) forms
(doc-archive/track-mvas-unattached-clusters/PLAN.md, "Standard track MVAs: retraining with the confirmed inputs").

  TAGGER_SP_COLLECTION=prompt python standard_retrain.py check                 the join of the new inputs to the caches
  TAGGER_SP_COLLECTION=prompt python standard_retrain.py train --models M ...   [--trials 20]
  TAGGER_SP_COLLECTION=prompt python standard_retrain.py list                  the model names

Recipe (retrain_heads.py's, for every model alike): joint_heads at lambda = 0 (XGBoost hist, depth 3, 100 rounds, six
heads jointly), per window (|d0| of the refit <= / > 0.02 cm); trial 0 deterministic, trials 1-19 subsample 0.8 and
colsample_bynode 0.8 with seed = trial; the best trial by validation information summed over the five width heads.
Events: canon_v5 TTbar files 1, 2, 3, 5, 7-10 and H->tautau files 1-3, the files all six detector scenarios have (TTbar
4 and 6 never read); the tagger study's split by event identity (TAGGER_SP_SPLIT_REFERENCE), so the test events are
the same in every scenario. Targets: joint_heads.targets on the track caches.
Inputs:
  old38   joint_heads.features (the deployed 38, missing at -999, spixChi2ITAtOT held at -999)
  new     the confirmed list, missing at SENTINEL: OT track (13), refitted track (5), refit performed, any window
          truncated, crossings, attached clusters, largest window, chi2 totals x / y [/ alpha] [/ beta], the running sum
          of ln(Sv / sigma^2) over x, y and the variant's angles; per surface IL1-IL4, ID1-ID4: crossed, attached, signed
          chi2 x / y [/ alpha] [/ beta] (SENTINEL without an attached cluster; 0, the refit's own increment, for a
          dimension the refit did not apply: the per-hit angle flag feeds no input). Variants none (58), alpha (67),
          beta (67), alpha_beta (76).
  pooled  "pooled_scen": one model on all six scenarios, alpha_beta, plus the eight surface-exists flags (84);
          "pooled_all": one model on all six scenarios x four variants, the 76 with the undelivered angle inputs at
          SENTINEL, plus the eight surface-exists flags and the two angle-delivered flags (86).
  geo     "geo_<variant>_<scenario>": the new list with the second version of the crossed flags (AAAA, IIAA).
  final   "final_<variant>_<scenario>": the FINAL list (physicist, 2026-11-22): the new list plus the five variances of the
          refitted track's final covariance (1/R, phi, tanL, z0, d0; 81 inputs with both angles); "final_nod0var_...":
          the same without the final d0 variance (the d0 check); "pooled_final_scen" / "pooled_final_all": the pooled
          forms on the final list.
  "_3x" suffix: depth 4 and 141 rounds (15 x 141 = 3.02 x the 7 x 100 split nodes).
Every model is evaluated per detector scenario (and variant) on that scenario's test tracks with that scenario's own
Problem (constant and winsorisation from its training tracks), so all models are compared on one footing.
Outputs: ROOT/models/<model>/record.json, test_<scen>_<variant>_<window>.npy (best-trial margins on the test tracks),
booster_<window>.json.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C          # noqa: E402
import joint_heads as J     # noqa: E402

ROOT = Path(os.environ.get("STANDARD_RETRAIN_ROOT", "/Volumes/WDMac/smartpixels_scratch/standard_retrain"))
INPUTS = ROOT / "inputs"
GEO = ROOT / "inputs_geocross"          # the same inputs with the replay's geometric crossings (AAAA, IIAA)
B2 = Path("/Volumes/WDMac/smartpixels_scratch/two_layer_heads")
FINALCOV = ROOT / "inputs_finalcov"     # the refit's final covariance diagonal per study-tier file (nano track table)
STUDY_TIER = {"AAAA": "/Volumes/WDMac/smartpixels_scratch/canon_v5", "AAAI": "/Volumes/WDMac/smartpixels_scratch/canon_v5",
              "IAAA": "/Volumes/WDMac/smartpixels_scratch/canon_v5", "AAII": str(B2 / "study_tier_v2"),
              "IAAI": str(B2 / "study_tier_v2"), "IIAA": str(B2 / "study_tier")}   # the files standard_inputs.sh read
FINAL_VARS = ("rInv", "phi", "tanL", "z0", "d0")
SCENS = ("AAAA", "AAAI", "IAAA", "AAII", "IAAI", "IIAA")
FILES = {"ttbar": (1, 2, 3, 5, 7, 8, 9, 10), "htt": (1, 2, 3)}
SENTINEL = -1.0e9
VARIANTS = {"none": (), "alpha": ("alpha",), "beta": ("beta",), "alpha_beta": ("alpha", "beta")}
SURFS = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")
KEPT_REFIT = ("r_inv_pt", "r_tanL", "dz0_refit", "dtanl_refit", "dinvpt_refit", "spixRefitPerformed",
              "spixAnyWindowTruncated", "spixNCrossings", "spixNAcceptedHits", "spixMaxWindowMult",
              "spixChi2IncXTot", "spixChi2IncYTot")
REG = slice(1, 6)
D0_SPLIT = 0.02


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def cache_root(mask):
    if mask in C.TWO_LAYER_MASKS:
        return B2 / "tracks_prompt"
    return Path("/Volumes/WDMac/smartpixels_scratch/tagger_v5_prompt/heads_input")


def load(mask):
    """The scenario's cache tracks of the common files, the new inputs joined (same file, same track order)."""
    import build as BD
    assert C.COLLECTION == "prompt"
    C.OUT = str(cache_root(mask))
    man = json.load(open(C.manifest_path(mask)))
    parts = []
    for si, s in enumerate(man["samples"]):
        fs = [(n, p) for s2, n, p in man["files"] if s2 == s and n in FILES[s]]
        assert sorted(n for n, _ in fs) == sorted(FILES[s]), (mask, s, fs)
        loaded = {n: BD.load_tracks(os.path.join(C.cache_dir("tracks"), C.tag(s, mask, n) + ".npz")) for n, _ in fs}
        evids = {n: loaded[n][2] for n, _ in fs}
        test = C.split_table(s, evids)
        val = C.val_table(s, evids, test)
        for n, p in fs:
            T, ntrk, evid = loaded[n]
            T.update(dict(np.load(J.build_extra(s, mask, n, p))))
            ent = np.repeat(np.arange(len(ntrk)), ntrk)
            T["_test"], T["_val"] = test[n][ent], val[n][ent]
            T["_key"] = C.event_key(si, n, evid[ent])
            fname = f"{mask}_f{n + (100 if s == 'htt' else 0):03d}.npz"
            N = dict(np.load(INPUTS / fname))
            trk = np.arange(len(ent)) - np.repeat(np.cumsum(ntrk) - ntrk, ntrk)
            ok = (len(N["run"]) == len(ent) and np.array_equal(N["run"], evid[ent, 0]) and np.array_equal(N["lumi"], evid[ent, 1])
                  and np.array_equal(N["event"], evid[ent, 2]) and np.array_equal(N["track"], trk)
                  and np.array_equal(N["nano_d0"].astype(np.float32), T["r_d0"].astype(np.float32)))
            if not ok:
                raise RuntimeError(f"{mask} {s} {n}: the new inputs are not aligned with the track cache")
            if (GEO / fname).exists():         # second version of the crossed flags: geometric, for tracks without an attached cluster
                G = np.load(GEO / fname)
                if not all(np.array_equal(G[k], N[k]) for k in ("run", "lumi", "event", "track", "ps_cross", "ps_att", "ps_schi2")):
                    raise RuntimeError(f"{mask} {s} {n}: the geometric-crossing inputs differ from the main ones")
                none = ~N["ps_att"].any(1)
                T["n_ps_cross_geo"] = np.where(none[:, None], G["replay_cross"], N["ps_cross"])
                T["n_geo_agree_attached"] = (G["replay_cross"] == N["ps_cross"]).all(1) | none
                T["n_lnsv_rerun_equal"] = np.isclose(G["lnsv_dim"], N["lnsv_dim"], rtol=0, atol=1e-9).all(1)
            Fc = final_cov(mask, s, n)
            if not np.array_equal(Fc["d0"].astype(np.float32), T["r_d0"].astype(np.float32)):
                raise RuntimeError(f"{mask} {s} {n}: the final covariance is not aligned with the track cache")
            T["n_final_var"] = Fc["var"]
            for k in ("ps_cross", "ps_att", "ps_schi2", "tot", "lnsv_dim", "replay_d0", "replay_refit", "replay_natt",
                      "nano_natt", "nano_refit", "nano_link", "nano_ncross", "nano_nacc", "nano_ncross_tot"):
                T["n_" + k] = N[k]
            parts.append(T)
    keys = set.intersection(*(set(p) for p in parts))
    T = {k: np.concatenate([p[k] for p in parts]) for k in sorted(keys)}
    T["_mask"] = mask
    return T


def final_cov(mask, sample, n):
    """The five variances of the refitted track's final covariance (1/R, phi, tanL, z0, d0) from the nano track table,
    cached per study-tier file; all-zero (not provided) at SENTINEL."""
    p = FINALCOV / f"{mask}_f{n + (100 if sample == 'htt' else 0):03d}.npz"
    if not p.exists():
        import awkward as ak
        import uproot
        from ngtagger.train import trackmva as tm
        f = (Path(STUDY_TIER[mask]) / "htt" / f"spstudy_{mask}_htt_f{n:02d}.root" if sample == "htt"
             else Path(STUDY_TIER[mask]) / f"spstudy_{mask}_f{n:02d}_100ev.root")
        assert not (sample == "ttbar" and n in (4, 6))
        t = uproot.open(str(f))["Events"]
        br = [f"L1TSmartPixelsTrack_cov_{v}_{v}" for v in FINAL_VARS] + ["L1TSmartPixelsTrack_d0"]
        marked = [b for b in br if tm.TRUTH_MARK in (t[b].title or "")]
        if marked:
            raise ValueError(f"{f}: columns marked {tm.TRUTH_MARK!r}: {marked}")
        A = t.arrays(br)
        var = np.stack([ak.to_numpy(ak.flatten(A[b])).astype(np.float64) for b in br[:5]], 1)
        var = np.where((var == 0).all(1)[:, None], SENTINEL, var)
        FINALCOV.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(str(p) + ".tmp.npz", var=var, d0=ak.to_numpy(ak.flatten(A[br[5]])).astype(np.float64), source=str(f))
        os.replace(str(p) + ".tmp.npz", p)
    return np.load(p)


def exists_flags(mask):
    return np.array([c == "A" for c in mask] * 2, float)          # IL1-IL4, then ID1-ID4 (letter k: layer and disc k+1)


def new_features(T, variant, union=False, flags=None, geo=False, final=False, final_vars=FINAL_VARS):
    """The confirmed list for one angle variant; union: all 76 with the undelivered angle inputs at SENTINEL.
    flags: extra constant columns {name: value} (surface exists, angle delivered). geo: the crossed flags of tracks
    without an attached cluster from the replay's geometric crossings (the nano has no record for them). final: the
    final list, i.e. plus the variances `final_vars` of the refitted track's final covariance (physicist, 2026-11-22)."""
    from ngtagger.train import trackmva as tm
    X38, names = tm.feature_matrix(T, "refit")
    X38 = np.where(np.isnan(X38), SENTINEL, X38)
    ang = VARIANTS[variant]
    n = len(X38)
    sent = np.full(n, SENTINEL)
    cols, nm = [X38[:, i] for i in range(13)], names[:13]

    def add(name, v, angle=None):
        if angle is None or angle in ang:
            cols.append(v), nm.append(name)
        elif union:
            cols.append(sent), nm.append(name)

    for c in KEPT_REFIT:
        add(c, X38[:, names.index(c)])
    add("spixChi2IncAlphaTot", X38[:, names.index("spixChi2IncAlphaTot")], "alpha")
    add("spixChi2IncBetaTot", T["n_tot"][:, 3], "beta")
    dims = [0, 1] + [2 + i for i, a in enumerate(("alpha", "beta")) if a in ang]
    add("lnSvSigma2Sum", T["n_lnsv_dim"][:, dims].sum(1))
    for k, s in enumerate(SURFS):
        att = T["n_ps_att"][:, k]
        # an attached cluster's dimension the refit did not apply: 0, the refit's own increment (the per-hit angle
        # flag feeds no input); SENTINEL only where nothing is attached
        sc = lambda d, att=att, k=k: np.where(att & (T["n_ps_schi2"][:, k, d] == SENTINEL), 0.0, T["n_ps_schi2"][:, k, d])  # noqa: E731
        add(f"{s}_crossed", T["n_ps_cross_geo" if geo else "n_ps_cross"][:, k].astype(float))
        add(f"{s}_attached", att.astype(float))
        add(f"{s}_schi2X", sc(0))
        add(f"{s}_schi2Y", sc(1))
        add(f"{s}_schi2Alpha", sc(2), "alpha")
        add(f"{s}_schi2Beta", sc(3), "beta")
    if final:
        for v in final_vars:
            add(f"final_var_{v}", T["n_final_var"][:, FINAL_VARS.index(v)])
    for name, v in (flags or {}).items():
        cols.append(np.full(n, float(v))), nm.append(name)
    bad = [x for x in nm if any(t in x.lower() for t in ("tp_", "truth", "gen", "match", "genuine"))]
    assert not bad, f"truth-like input names: {bad}"
    return np.column_stack(cols).astype(np.float32), nm


def blocks_of(model):
    """[(scenario, variant, feature builder)] of a model, and its XGBoost shape (depth, rounds)."""
    base = model[:-3] if model.endswith("_3x") else model
    shape = (4, 141) if model.endswith("_3x") else (3, J.ROUNDS)
    if base.startswith("old38_"):
        s = base[6:]
        return [(s, "old38", lambda T: (J.features(T, "refit").astype(np.float32), J.feature_names(T, "refit")))], shape
    if base.startswith("new_"):
        v, s = base[4:].rsplit("_", 1)
        return [(s, v, lambda T, v=v: new_features(T, v))], shape
    if base.startswith("final_nod0var_"):        # the final list without the final d0 variance (the d0 check)
        v, s = base[14:].rsplit("_", 1)
        return [(s, v, lambda T, v=v: new_features(T, v, final=True, final_vars=FINAL_VARS[:4]))], shape
    if base.startswith("final_"):
        v, s = base[6:].rsplit("_", 1)
        return [(s, v, lambda T, v=v: new_features(T, v, final=True))], shape
    if base in ("pooled_final_scen", "pooled_final_all"):
        out = []
        for s in SCENS:
            for v, ang in (VARIANTS.items() if base == "pooled_final_all" else [("alpha_beta", VARIANTS["alpha_beta"])]):
                fl = {f"{x}_exists": e for x, e in zip(SURFS, exists_flags(s))}
                if base == "pooled_final_all":
                    fl.update(alpha_delivered=float("alpha" in ang), beta_delivered=float("beta" in ang))
                out.append((s, v, lambda T, v=v, fl=fl, u=(base == "pooled_final_all"): new_features(T, v, union=u, flags=fl, final=True)))
        return out, shape
    if base.startswith("geo_"):
        v, s = base[4:].rsplit("_", 1)
        return [(s, v, lambda T, v=v: new_features(T, v, geo=True))], shape
    if base == "pooled_scen":
        return [(s, "alpha_beta", lambda T, s=s: new_features(T, "alpha_beta", flags={f"{x}_exists": e for x, e in
                                                                                       zip(SURFS, exists_flags(s))}))
                for s in SCENS], shape
    if base == "pooled_all":
        out = []
        for s in SCENS:
            for v, ang in VARIANTS.items():
                fl = {f"{x}_exists": e for x, e in zip(SURFS, exists_flags(s))}
                fl.update(alpha_delivered=float("alpha" in ang), beta_delivered=float("beta" in ang))
                out.append((s, v, lambda T, v=v, fl=fl: new_features(T, v, union=True, flags=fl)))
        return out, shape
    raise ValueError(model)


def all_models():
    return ([f"old38_{s}" for s in SCENS] + [f"new_{v}_{s}" for s in SCENS for v in VARIANTS]
            + [f"final_{v}_{s}" for s in SCENS for v in VARIANTS] + [f"final_nod0var_alpha_beta_{s}" for s in SCENS]
            + [f"final_alpha_beta_{s}_3x" for s in SCENS] + ["pooled_final_scen", "pooled_final_scen_3x", "pooled_final_all"])


def scenario_problem(T):
    """Targets, windows and each window's evaluation Problem of one scenario (its own training tracks)."""
    y, R, k_bend = J.targets(T, "refit")
    ad = np.abs(T["r_d0"])
    W = {"prompt": ad <= D0_SPLIT, "displaced": ad > D0_SPLIT}
    P = {w: J.Problem(y, R, np.flatnonzero(m & ~T["_test"] & ~T["_val"])) for w, m in W.items()}
    return y, R, k_bend, W, P


def gains(b, names):
    """Per head, the total gain per input of a booster (one_output_per_tree: the trees of output k)."""
    out = {}
    for k, (h, _, _) in enumerate(J.head_list()):
        g = J.split_booster(b, k).get_score(importance_type="total_gain")
        out[h] = {names[int(f[1:])]: float(v) for f, v in g.items()}
    return out


def nodes(b):
    """Split nodes and the deepest tree of a booster."""
    import re
    d = b.get_dump(dump_format="text")
    n_split = sum(len(re.findall(r"\[f\d+<", t)) for t in d)
    depth = max(max((len(line) - len(line.lstrip("\t")) for line in t.splitlines()), default=0) for t in d)
    return {"trees": len(d), "split_nodes": int(n_split), "max_depth": int(depth)}


def train(model, trials):
    out = ROOT / "models" / model
    if (out / "record.json").exists():
        log(model, "done already")
        return
    out.mkdir(parents=True, exist_ok=True)
    blocks, (depth, rounds) = blocks_of(model)
    # filled in place, one scenario's cache in memory at a time (the pooled forms hold 4M rows)
    rows_of = {sc: sum(len(np.load(INPUTS / f"{sc}_f{n + (100 if smp == 'htt' else 0):03d}.npz")["run"])
                       for smp, ns in FILES.items() for n in ns) for sc in dict.fromkeys(b[0] for b in blocks)}
    N = sum(rows_of[sc] for sc, _, _ in blocks)
    X, y, R, owner = None, np.empty(N), np.empty((N, 5)), np.empty(N, np.int64)
    tr, va, win = np.empty(N, bool), np.empty(N, bool), np.empty(N, bool)
    scen_data, names, lo, cur = {}, None, 0, None
    for bi, (s, v, fb) in enumerate(blocks):
        if s != cur:
            T = load(s)
            ys, Rs, _, Ws, Ps = scenario_problem(T)
            scen_data[s] = ({"_test": T["_test"], "_val": T["_val"]}, Ws, Ps)
            cur = s
        Xb, nb = fb(T)
        assert names is None or nb == names, (model, s, v)
        assert len(Xb) == rows_of[s]
        names = nb
        if X is None:
            X = np.empty((N, Xb.shape[1]), np.float32)
        sl = slice(lo, lo + len(Xb))
        X[sl], y[sl], R[sl], owner[sl] = Xb, ys, Rs, bi
        tr[sl], va[sl], win[sl] = ~T["_test"] & ~T["_val"], T["_val"], Ws["prompt"]
        lo += len(Xb)
        del Xb
    del T
    log(model, f"{len(blocks)} blocks, {len(y)} rows, {X.shape[1]} inputs, depth {depth}, {rounds} rounds")
    base_xgb = dict(J.XGB)
    rec = {"model": model, "inputs": names, "n_inputs": len(names), "depth": depth, "rounds": rounds, "trials": trials,
           "blocks": [[s, v] for s, v, _ in blocks], "windows": {}}
    for wname, wm in (("prompt", win), ("displaced", ~win)):
        itr, iva = np.flatnonzero(wm & tr), np.flatnonzero(wm & va)
        P = J.Problem(y, R, itr)
        e = {"n_train": int(len(itr)), "n_val": int(len(iva)), "trials": {}}
        best, best_score, best_b = None, -np.inf, None
        for t in range(trials):
            J.XGB.clear()
            J.XGB.update(base_xgb, seed=t, max_depth=depth, nthread=int(os.environ.get("NTHREAD", 4)),
                         **({"subsample": 0.8, "colsample_bynode": 0.8} if t else {}))
            t0 = time.time()
            b = J.fit(X, P, itr, "A", 0.0, rounds=rounds)
            Fv = J.predict(b, X[iva])
            iv, lv = P.info(Fv, iva), P.losses(Fv, iva)
            ok = bool(np.isfinite(lv).all() and np.isfinite(Fv).all())
            score = float(iv[REG].sum()) if ok else None
            tinfo, Ftest = {}, {}           # every trial on every block's test tracks, with that scenario's own Problem
            for bi, (s, v, _) in enumerate(blocks):
                T, Ws, Ps = scen_data[s]
                lo = np.flatnonzero(owner == bi)[0]
                ite = np.flatnonzero(Ws[wname] & T["_test"])
                Ftest[(s, v)] = J.predict(b, X[lo + ite])
                tinfo[f"{s}/{v}"] = Ps[wname].info(Ftest[(s, v)], ite).tolist()
            e["trials"][str(t)] = {"info_val": iv.tolist(), "failed": not ok, "score": score, "info_test": tinfo,
                                   "fit_s": round(time.time() - t0, 1)}
            if ok and score > best_score:
                best, best_score, best_b = t, score, b
                for (s, v), F in Ftest.items():
                    np.save(out / f"test_{s}_{v}_{wname}.npy", F.astype(np.float32))
            log(model, wname, f"trial {t:2d}", f"val {score}", f"{time.time() - t0:.0f} s")
        J.XGB.clear()
        J.XGB.update(base_xgb)
        best_b.save_model(str(out / f"booster_{wname}.json"))
        e.update(best_trial=best, best_score=best_score, gains=gains(best_b, names), nodes=nodes(best_b))
        rec["windows"][wname] = e
    json.dump(rec, open(out / "record.json.tmp", "w"), indent=1)
    os.replace(out / "record.json.tmp", out / "record.json")
    log(model, "done")


def check():
    """Per scenario: the join, the nano's per-surface sums against the totals, the replay's closure (on all files)."""
    res = {}
    for s in SCENS:
        T = load(s)
        from ngtagger.train import trackmva as tm
        X38, names = tm.feature_matrix(T, "refit")
        r = T["n_nano_refit"]
        ps = T["n_ps_schi2"]
        psum = np.where(ps > SENTINEL / 2, np.abs(ps), 0).sum(1)
        tot = T["n_tot"]
        rel = np.abs(psum - tot) / np.maximum(np.abs(tot), 1e-30)
        okt = (rel <= 2.0 ** -13 * 1.0001) | ((tot == 0) & (psum == 0))
        a_tot = np.array_equal(T["n_tot"][:, 2].astype(np.float32), X38[:, names.index("spixChi2IncAlphaTot")].astype(np.float32))
        res[s] = {"tracks": int(len(r)), "refit": int(r.sum()), "events_test": int(len(np.unique(T["_key"][T["_test"]]))),
                  "surface_sums_eq_totals_within_storage": [float(okt[:, d].mean()) for d in range(4)],
                  "surface_sums_rel_max": [float(rel[:, d][tot[:, d] > 0].max()) for d in range(4)],
                  "alpha_total_eq_cache": bool(a_tot),
                  "replay_d0_closure": float(((np.abs(T["n_replay_d0"] - T["r_d0"]) < 1e-4) & (T["n_replay_refit"] == r)).mean()),
                  "replay_same_attached_surfaces": float((T["n_replay_natt"] == T["n_nano_natt"]).all(1).mean()),
                  "nonexistent_surface_crossings": int(T["n_ps_cross"][:, exists_flags(s) == 0].sum()),
                  "attached_eq_links": float(((T["n_nano_natt"] > 0) == (T["n_nano_link"] > 0)).all(1).mean()),
                  "max_records_per_surface": int(T["n_nano_ncross"].max()),
                  "n_attached_eq_spixNAcceptedHits": float((T["n_nano_natt"].sum(1) == T["n_nano_nacc"]).mean()),
                  "n_crossed_eq_spixNCrossings": float((T["n_nano_ncross"].sum(1) == T["n_nano_ncross_tot"]).mean()),
                  "crossings_of_non_refit_tracks": int(T["n_nano_ncross"][~r].sum()),
                  "lnsv_angle_share_median": float(np.median((T["n_lnsv_dim"][:, 2:].sum(1) / np.maximum(T["n_lnsv_dim"].sum(1), 1e-30))[r])),
                  "signed_chi2_min": float(ps[ps > SENTINEL / 2].min()),
                  "attached_dimension_not_applied": [float((T["n_ps_att"] & (ps[:, :, d] == SENTINEL)).sum() / max(T["n_ps_att"].sum(), 1))
                                                     for d in range(4)]}
        log(s, res[s])
    json.dump(res, open(ROOT / "check.json", "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "train", "list"])
    ap.add_argument("--models", nargs="+")
    ap.add_argument("--trials", type=int, default=20)
    a = ap.parse_args()
    if a.cmd == "list":
        print(" ".join(all_models()))
    elif a.cmd == "check":
        check()
    else:
        for m in a.models:
            train(m, a.trials)


if __name__ == "__main__":
    main()
