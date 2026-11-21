"""The START-RADIUS head (third version of the displacement head), step 1 of
doc-archive/spix-bits-refit-study/results/displacement/PROPOSAL_start_radius_head.md (the specification): where along
its helix did the track's charged particle begin? (d0 / sigma(d0) asks another question: the closest approach of the
projected helix to the beam line.)

  [TAGGER_SP_COLLECTION=prompt TAGGER_SP_OUT=/Volumes/WDMac/smartpixels_scratch/tagger_v5_prompt/heads_input] \\
      python start_radius.py train | report | oof  [--masks IIII AAAA AAAI IAAA] [--trials 5]
  (without the two variables: the extended collection)

Study tier, stored columns only, "implemented now"; the heads' sample (canon_v5 TTbar files 1-3, 5, 7-10 and seven
H->tautau files; files 4 and 6 enter no fit and no number), its split by event identity.
Target: t = ln(max(r, 0.01 cm)), r = the transverse radius at which the track's particle was produced. A track without
a matched particle has no start radius: left out of the training, counted as a background in the rates.
Two forms, the same inputs, one model per detector scenario and collection (no split in d0 windows):
  quantiles    the baseline: regression of t at the 16 %, 50 % and 84 % quantiles (one model with three outputs)
  cumulative   the main form: one binary model "produced beyond radius R?" with R among its inputs, trained on every
               track at its own thresholds (displacement.start_thresholds: 0.01 (the floor), 0.03, 0.1, 0.3, 1 cm and the track's crossing
               radii of the active surfaces; IIII: the nominal barrel radii); the curve over the thresholds is made to
               fall with R (the model is constrained to fall with ln R at fixed other inputs, and the read-out takes a
               running minimum) and read at its 16 / 50 / 84 % points (displacement.start_quantiles)
Inputs: the 38 inputs of the track-quality heads (13 for IIII), fitted |d0| and |d0| / sigma(d0); per crossed active
surface from the inside (six slots): crossing radius, barrel or disc, hit accepted, absolute pulls in x and y and of
the two angles, the hit's chi2 increment, the margin to the runner-up cluster, the price of skipping the hit, the
projection uncertainty in x and y (displacement.SLOT_SETS["start"]; no truth column: refuse_truth_columns); for the
cumulative form in addition, relative to the threshold: displacement.threshold_inputs. IIII has no per-surface inputs.
Trials: `--trials` fits per model (trial 0 deterministic, the others with row and column subsampling 0.8); the best by
validation loss is the model; the spread of the trials is the training spread of the errors.
Cumulative training rows: every track with a particle at each of its thresholds; tracks produced inside 0.01 cm (nine
tenths of the sample, label 0 at every threshold) are thinned to a quarter with weight 4.
Outputs under ~/smartpixels/scratch_local/spixbits/start_radius/<collection>/.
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
import displacement as D             # noqa: E402
import displacement_heads as DH      # noqa: E402  (tagger_sp modules; the truth cache of the earlier versions)
from displacement_heads import C, J, RH   # noqa: E402

OUT = RH.ROOT / "start_radius" / C.COLLECTION
MASKS = ["IIII", "AAAA", "AAAI", "IAAA"]
XGB = {"tree_method": "hist", "max_depth": 4, "eta": 0.1, "nthread": 2}
ROUNDS = 150
RISES = []                          # per cumulative prediction: (tracks, raw curves rising somewhere by > 1e-6, > 0.01, > 0.1)
SLOT_KIND = "start"                 # the per-surface input list (the slim tier's training sets "start_ot")
PROMPT_KEEP = 4                     # tracks produced inside R_FLOOR: one in four kept in the cumulative training, weight 4
N_BOOT = 200
BANDS = [("0.01-0.1 cm", 0.01, 0.1), ("0.1-1 cm", 0.1, 1.0), ("1 cm to the first surface", 1.0, None), ("beyond the first surface", None, None)]
SIG_SLICES = [0, 1, 2, 4, 8, 1e9]                                   # slices of |d0| / sigma(d0)
MED_SLICES = [np.log(0.01), np.log(0.02), np.log(0.1), np.log(1.0), np.log(60.0)]     # slices of the quoted median ln r
ETA = [("|eta| < 1.1", 0, 1.1), ("1.1-1.8", 1.1, 1.8), ("1.8-2.4", 1.8, 2.5)]
# SPIXBITS_EVAL_EXCLUDE: files whose test tracks the report leaves out, "sample:number ..." (e.g. "htt:4 htt:5"), so that
# detector scenarios with different file sets are compared on the same test events
EVAL_EXCLUDE = {(t.split(":")[0], int(t.split(":")[1])) for t in os.environ.get("SPIXBITS_EVAL_EXCLUDE", "").split()}


def event_key(evid):
    return (evid[:, 0].astype(np.int64) * 1000003 + evid[:, 1].astype(np.int64)) * 1000003 + evid[:, 2].astype(np.int64)


def surface_inputs(sample, mask, n, fn):
    """Per track of a SmartPixels detector scenario, in the track cache's order: displacement.slot_inputs with the
    "start" list, and the track's crossing radii."""
    import awkward as ak
    import uproot
    out = OUT / "cache" / (C.tag(sample, mask, n) + ".npz")
    if out.exists():
        return out
    sp, ot = C.TRACK_TABLE, C.OT_TABLE
    hit = D.hit_table(sp)
    t = uproot.open(fn)["Events"]
    D.refuse_truth_columns(t, hit, D.START_HIT_COLUMNS)
    A = t.arrays([f"{hit}_{c}" for c in D.START_HIT_COLUMNS + ["layer", "trackIdx"]] + [f"{sp}_{c}" for c in ("tanL", "z0", "l1TrackIdx")] + [f"{ot}_pt"])
    ntrk = ak.to_numpy(ak.num(A[f"{sp}_tanL"]))
    if not np.array_equal(ak.to_numpy(ak.flatten(A[f"{sp}_l1TrackIdx"])), np.concatenate([np.arange(k) for k in ntrk])):
        raise RuntimeError(f"{fn}: {sp} is not in the order of {ot}")
    f = lambda c: ak.to_numpy(ak.flatten(A[c]))
    first = np.repeat(np.cumsum(ntrk) - ntrk, ak.to_numpy(ak.num(A[f"{hit}_layer"])))
    X, radii = D.slot_inputs(mask, f(f"{sp}_tanL"), f(f"{sp}_z0"), first + f(f"{hit}_trackIdx"), f(f"{hit}_layer"),
                             D.hits_from_table({c: f(f"{hit}_{c}") for c in D.START_HIT_COLUMNS}, "start"), "start")
    tc = np.load(os.path.join(C.cache_dir("tracks"), C.tag(sample, mask, n) + ".npz"))
    if not np.array_equal(f(f"{ot}_pt"), tc["T_b_pt"].astype(np.float32)):
        raise RuntimeError(f"{fn}: not aligned with the track cache")
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(str(out) + ".tmp.npz", slots=X, radii=radii.astype(np.float32))
    os.replace(str(out) + ".tmp.npz", out)
    return out


def load(mask):
    """The heads' tracks of the detector scenario with the start radius, the inputs of both forms and the event key.
    Files 4 and 6 are flagged (_left_out); their per-surface inputs are not built."""
    import build as B
    T, man = RH.load(mask)
    coll = J.coll_of(mask)
    ex = [dict(np.load(DH.extra(s, mask, n, p))) for s, n, p in man["files"]]
    for k in ("r_prod", "k0s", "sig_d0"):
        T["x_" + k] = np.concatenate([e[k] for e in ex])
    key, slots, radii, excl = [], [], [], []
    for s, n, p in man["files"]:
        _, ntrk, evid = B.load_tracks(os.path.join(C.cache_dir("tracks"), C.tag(s, mask, n) + ".npz"))
        key.append(np.repeat(event_key(np.asarray(evid)), ntrk))
        excl.append(np.full(int(ntrk.sum()), (s, n) in EVAL_EXCLUDE))
        if coll == "refit" and (s, n) not in RH.LEFT_OUT:
            h = np.load(surface_inputs(s, mask, n, p))
            slots.append(h["slots"]), radii.append(h["radii"])
        else:                                   # IIII: no SmartPixels surface; a left-out file: never read
            m = int(ntrk.sum())
            slots.append(np.full((m, len(D.input_names("start")) if coll == "refit" else 0), np.nan, np.float32))
            radii.append(np.full((m, D.N_SLOTS), np.nan, np.float32))
    T["x_key"], T["x_slots"], T["x_radii"] = np.concatenate(key), np.concatenate(slots), np.concatenate(radii).astype(np.float64)
    T["x_eval_excluded"] = np.concatenate(excl)
    d0 = np.abs(T["r_d0"] if coll == "refit" else T["b_d0"])
    T["x_absd0"], T["x_sig"] = d0, d0 / np.maximum(T["x_sig_d0"], 1e-6)
    T["x_track"] = np.column_stack([J.features(T, coll), d0, T["x_sig"]]).astype(np.float32)
    T["x_t"] = np.log(np.maximum(T["x_r_prod"], D.R_FLOOR))                     # NaN without a particle
    T["x_R"] = D.start_thresholds(T["x_radii"], mask)
    # the first crossed active surface of the track's own trajectory (IIII: barrel layer 1's nominal radius, as a stand-in)
    T["x_r1"] = np.where(np.isfinite(T["x_radii"][:, 0]), T["x_radii"][:, 0], np.nan) if coll == "refit" else np.full(len(d0), D.R_BARREL[0])
    return T


def quantile_inputs(T):
    return np.column_stack([T["x_track"], T["x_slots"]]).astype(np.float32)


def cumulative_rows(T, sel, thin_seed=None):
    """(X, y, weight, track index) of the cumulative model for the tracks `sel` at each of their thresholds."""
    idx = np.flatnonzero(sel)
    w = np.ones(len(idx))
    if thin_seed is not None:
        prompt = T["x_r_prod"][idx] < D.R_FLOOR
        keep = ~prompt | (np.random.default_rng(thin_seed).integers(0, PROMPT_KEEP, len(idx)) == 0)
        idx, w = idx[keep], np.where(prompt[keep], float(PROMPT_KEEP), 1.0)
    X, y, W, I = [], [], [], []
    for j in range(T["x_R"].shape[1]):
        ok = np.isfinite(T["x_R"][idx, j])
        k = idx[ok]
        X.append(D.threshold_inputs(T["x_track"][k], T["x_slots"][k], T["x_radii"][k], T["x_R"][k, j], SLOT_KIND))
        y.append(T["x_r_prod"][k] > T["x_R"][k, j]), W.append(w[ok]), I.append(k)
    return np.concatenate(X), np.concatenate(y).astype(np.float32), np.concatenate(W), np.concatenate(I)


def fit(form, T, tr, va, trial):
    import xgboost as xgb
    par = dict(XGB, seed=trial, **({"subsample": 0.8, "colsample_bynode": 0.8} if trial else {}))
    if form == "quantiles":
        X = quantile_inputs(T)
        par.update(objective="reg:quantileerror", quantile_alpha=list(D.QUANTILES))
        b = xgb.train(par, xgb.DMatrix(X[tr], label=T["x_t"][tr]), num_boost_round=ROUNDS)
        p, t = b.predict(xgb.DMatrix(X[va])), T["x_t"][va][:, None]
        loss = float(np.mean(np.maximum(np.array(D.QUANTILES) * (t - p), (np.array(D.QUANTILES) - 1) * (t - p))))
    else:
        sel = np.zeros(len(T["x_t"]), bool)
        sel[tr] = True
        X, y, w, _ = cumulative_rows(T, sel, thin_seed=1000 + trial)
        mono = ["0"] * X.shape[1]
        mono[-5] = "-1"                         # ln R (displacement.threshold_inputs: the first of its last five columns)
        mono = "(" + ",".join(mono) + ")"
        par.update(objective="binary:logistic", monotone_constraints=mono)
        b = xgb.train(par, xgb.DMatrix(X, label=y, weight=w), num_boost_round=ROUNDS)
        sel[:] = False
        sel[va] = True
        Xv, yv, _, _ = cumulative_rows(T, sel)
        p = np.clip(b.predict(xgb.DMatrix(Xv)), 1e-7, 1 - 1e-7)
        loss = float(-np.mean(yv * np.log(p) + (1 - yv) * np.log(1 - p)))
    return b, loss


def model_path(mask, form, trial):
    return OUT / "models" / mask / f"{form}_trial{trial}.json"


def train(a):
    rec_path = OUT / "trials.json"
    rec = json.load(open(rec_path)) if rec_path.exists() else {}
    for mask in a.masks:
        T = None
        for form in ("quantiles", "cumulative"):
            key = f"{mask}/{form}"
            if key in rec and all(model_path(mask, form, t).exists() for t in range(a.trials)):
                continue
            if T is None:
                T = load(mask)
            ok = np.isfinite(T["x_t"]) & ~T["_left_out"]
            tr, va = np.flatnonzero(ok & ~T["_test"] & ~T["_val"]), np.flatnonzero(ok & T["_val"])
            t0, losses = time.time(), {}
            model_path(mask, form, 0).parent.mkdir(parents=True, exist_ok=True)
            for t in range(a.trials):
                b, losses[t] = fit(form, T, tr, va, t)
                b.save_model(str(model_path(mask, form, t)))
            best = min(losses, key=losses.get)
            rec[key] = {"n_train_tracks": int(len(tr)), "n_val_tracks": int(len(va)), "n_track_inputs": int(T["x_track"].shape[1]),
                        "n_surface_inputs": int(T["x_slots"].shape[1]), "val_loss_trials": losses, "best_trial": int(best),
                        "val_loss_sd": float(np.std(list(losses.values())))}
            OUT.mkdir(parents=True, exist_ok=True)
            json.dump(rec, open(rec_path, "w"), indent=1)
            print(f"{C.COLLECTION} {key}: best trial {best} loss {losses[best]:.4f} (sd {rec[key]['val_loss_sd']:.4f}) {time.time() - t0:.0f} s", flush=True)


def predict(mask, form, trial, T, sel):
    """predict_with for a stored trial."""
    import xgboost as xgb
    b = xgb.Booster()
    b.load_model(str(model_path(mask, form, trial)))
    return predict_with(b, form, T, sel)


def predict_with(b, form, T, sel):
    """For the tracks `sel`: (Q (n, 3) low / median / high ln r, S1 = the score for "beyond the first crossed surface":
    the cumulative form's P(r > r1); for the quantile form the median itself)."""
    import xgboost as xgb
    idx = np.flatnonzero(sel)
    if form == "quantiles":
        Q = np.sort(b.predict(xgb.DMatrix(quantile_inputs(T)[idx])), 1)
        return Q, Q[:, 1]
    S = np.full((len(idx), T["x_R"].shape[1]), np.nan)
    for j in range(S.shape[1]):
        ok = np.isfinite(T["x_R"][idx, j])
        k = idx[ok]
        S[ok, j] = b.predict(xgb.DMatrix(D.threshold_inputs(T["x_track"][k], T["x_slots"][k], T["x_radii"][k], T["x_R"][k, j], SLOT_KIND)))
    rise = np.nanmax(np.diff(np.where(np.isfinite(S), S, np.nan), axis=1), axis=1, initial=0.0)      # the largest rise of the raw curve
    RISES.append((len(idx), int((rise > 1e-6).sum()), int((rise > 0.01).sum()), int((rise > 0.1).sum())))
    r1 = np.where(np.isfinite(T["x_r1"][idx]), T["x_r1"][idx], D.R_MAX)
    S1 = b.predict(xgb.DMatrix(D.threshold_inputs(T["x_track"][idx], T["x_slots"][idx], T["x_radii"][idx], r1, SLOT_KIND)))
    return D.start_quantiles(S, T["x_R"][idx]), np.where(np.isfinite(T["x_r1"][idx]), S1, 0.0)


def wauc(s, y, w):
    """Weighted area under the curve of score s for the boolean y."""
    o = np.argsort(s, kind="stable")
    s, y, w = s[o], y[o], w[o]
    _, first, inv = np.unique(s, return_index=True, return_inverse=True)
    cw = np.cumsum(w * ~y)
    below = np.r_[0.0, cw][first][inv]                       # background weight strictly below
    tie = np.bincount(inv, weights=w * ~y)[inv]
    wp, wn = np.sum(w * y), np.sum(w * ~y)
    return float(np.sum(w * y * (below + 0.5 * tie)) / max(wp * wn, 1e-12)) if wp > 0 and wn > 0 else float("nan")


def weff(s, sig, bkg, w, rate):
    """Weighted signal efficiency at the given background rate (the threshold is the background's weighted quantile)."""
    if w[sig].sum() <= 0 or w[bkg].sum() <= 0:
        return float("nan")
    o = np.argsort(-s[bkg], kind="stable")
    cw = np.cumsum(w[bkg][o])
    thr = s[bkg][o][min(np.searchsorted(cw, rate * cw[-1]), len(o) - 1)]
    return float(np.sum(w[sig] * (s[sig] > thr)) / w[sig].sum())


def figures(P, w):
    """Every quoted number for one set of scores P (a dict of arrays over the test tracks) with track weights w."""
    r, r1, has = P["r"], P["r1"], P["has"]
    out = {}
    beyond = has & (r > r1)
    bk = {"between 0.1 cm and the first surface": has & (r >= 0.1) & (r <= r1), "prompt (inside 0.01 cm) with fitted |d0| > 0.02 cm": has & (r < D.R_FLOOR) & (P["absd0"] > 0.02),
          "no matched particle": ~has}
    for who, extra in (("all", np.ones(len(r), bool)), ("K0S pions", P["k0s"])) + tuple((n, (np.abs(P["eta"]) >= lo) & (np.abs(P["eta"]) < hi)) for n, lo, hi in ETA):
        for bname, b in bk.items():
            for sname in ("head", "|d0|/sigma"):
                for rate in (0.10, 0.01):
                    out[f"1|{who}|{bname}|{sname}|{rate:g}"] = weff(P["s1"] if sname == "head" else P["sig"], beyond & extra, b & (extra if who in [e[0] for e in ETA] else True), w, rate)
    t, Q = P["t"], P["Q"]
    for name, lo, hi in BANDS:
        m = has & ((r > r1) if lo is None else (r >= lo) & (r < (hi if hi is not None else np.inf)) & ((r <= r1) if hi is None else True)) & (w > 0)
        if m.sum() < 20:
            continue
        d, ww = (Q[m, 1] - t[m]), w[m]
        o = np.argsort(d)
        cq = np.cumsum(ww[o]) / ww.sum()
        q = lambda x: d[o][min(np.searchsorted(cq, x), len(o) - 1)]
        out[f"2|{name}|median_minus_truth_q50"] = float(q(0.5))
        out[f"2|{name}|half_width_68"] = float((q(0.84) - q(0.16)) / 2)
        out[f"2|{name}|truth_inside_low_high"] = float(np.sum(ww * ((t[m] >= Q[m, 0]) & (t[m] <= Q[m, 2]))) / ww.sum())
        out[f"2|{name}|n"] = float(ww.sum())
    for i in range(len(MED_SLICES) - 1):                      # coverage split by the quoted median
        m = has & (Q[:, 1] >= MED_SLICES[i]) & (Q[:, 1] < MED_SLICES[i + 1] + (1e-9 if i == len(MED_SLICES) - 2 else 0)) & (w > 0)
        if m.sum() >= 20:
            name = f"quoted median {np.exp(MED_SLICES[i]):g}-{np.exp(MED_SLICES[i + 1]):g} cm"
            out[f"2c|{name}|truth_inside_low_high"] = float(np.sum(w[m] * ((t[m] >= Q[m, 0]) & (t[m] <= Q[m, 2]))) / w[m].sum())
            out[f"2c|{name}|truth_below_median"] = float(np.sum(w[m] * (t[m] < Q[m, 1])) / w[m].sum())
            out[f"2c|{name}|n"] = float(w[m].sum())
    pairs = {"0.1-1 cm against inside 0.01 cm": (has & (r >= 0.1) & (r < 1), has & (r < D.R_FLOOR)),
             "beyond the first surface against 0.1 cm to the first surface": (beyond, has & (r >= 0.1) & (r <= r1))}
    for pname, (sg, bg) in pairs.items():
        m = (sg | bg) & (w > 0)
        out[f"3|{pname}|all|head"] = wauc(Q[m, 1], sg[m], w[m])
        out[f"3|{pname}|all|head_high"] = wauc(Q[m, 2], sg[m], w[m])
        out[f"3|{pname}|all|sig"] = wauc(P["sig"][m], sg[m], w[m])
        for i in range(len(SIG_SLICES) - 1):                   # the head inside slices of |d0| / sigma
            k = m & (P["sig"] >= SIG_SLICES[i]) & (P["sig"] < SIG_SLICES[i + 1])
            if sg[k].sum() >= 20 and bg[k].sum() >= 20:
                out[f"3|{pname}|d0/sigma {SIG_SLICES[i]:g}-{SIG_SLICES[i + 1]:g}|head"] = wauc(Q[k, 1], sg[k], w[k])
                out[f"3|{pname}|d0/sigma {SIG_SLICES[i]:g}-{SIG_SLICES[i + 1]:g}|head_high"] = wauc(Q[k, 2], sg[k], w[k])
                out[f"3|{pname}|d0/sigma {SIG_SLICES[i]:g}-{SIG_SLICES[i + 1]:g}|n_signal"] = float(w[k & sg].sum())
        for i in range(len(MED_SLICES) - 1):                   # the reverse: |d0| / sigma inside slices of the head's median
            k = m & (Q[:, 1] >= MED_SLICES[i]) & (Q[:, 1] < MED_SLICES[i + 1] + (1e-9 if i == len(MED_SLICES) - 2 else 0))
            if sg[k].sum() >= 20 and bg[k].sum() >= 20:
                name = f"quoted median {np.exp(MED_SLICES[i]):g}-{np.exp(MED_SLICES[i + 1]):g} cm"
                out[f"3|{pname}|{name}|sig"] = wauc(P["sig"][k], sg[k], w[k])
                out[f"3|{pname}|{name}|n_signal"] = float(w[k & sg].sum())
    return out


def oof(a):
    """Out-of-fold outputs of the cumulative form for every track of the files in use (five folds by event identity,
    trial 0): for the pair finder's figure, where every event must be scored by a model that did not see it."""
    for mask in [m for m in a.masks if m != "IIII"]:
        T = load(mask)
        use, ok = ~T["_left_out"], np.isfinite(T["x_t"])
        fold = (T["x_key"] % 1000003) % 5
        Q, S1 = np.full((len(ok), 3), np.nan), np.full(len(ok), np.nan)
        for f in range(5):
            b, _ = fit("cumulative", T, np.flatnonzero(use & ok & (fold != f)), np.flatnonzero(use & ok & (fold == f))[::10], 0)
            te = use & (fold == f)
            Q[te], S1[te] = predict_with(b, "cumulative", T, te)
        np.savez_compressed(OUT / f"oof_{mask}.npz", Q=Q.astype(np.float32), beyond_first=S1.astype(np.float32))
        print(C.COLLECTION, mask, "out-of-fold outputs written", flush=True)


def report(a):
    res = {}
    for mask in a.masks:
        T = load(mask)
        trials = json.load(open(OUT / "trials.json"))
        te = T["_test"] & ~T["_left_out"] & ~T["x_eval_excluded"]
        idx = np.flatnonzero(te)
        ev, inv = np.unique(T["x_key"][idx], return_inverse=True)
        rng = np.random.default_rng(5)
        W = [np.ones(len(idx))] + [np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev))[inv].astype(float) for _ in range(N_BOOT)]
        base = {"r": np.nan_to_num(T["x_r_prod"][idx], nan=-1.0), "has": np.isfinite(T["x_r_prod"][idx]), "t": T["x_t"][idx],
                "r1": np.where(np.isfinite(T["x_r1"][idx]), T["x_r1"][idx], D.R_MAX), "absd0": T["x_absd0"][idx], "sig": T["x_sig"][idx],
                "k0s": T["x_k0s"][idx], "eta": T["b_eta"][idx]}
        out = {"n_test_tracks": int(len(idx)), "n_test_events": int(len(ev)), "n_without_particle": int((~base["has"]).sum()),
               "n_beyond_first_surface": int((base["has"] & (base["r"] > base["r1"])).sum()),
               "n_by_band": {n: int((base["has"] & ((base["r"] > base["r1"]) if lo is None else (base["r"] >= lo) & (base["r"] < (hi if hi is not None else np.inf))
                                                    & ((base["r"] <= base["r1"]) if hi is None else True))).sum()) for n, lo, hi in BANDS}, "forms": {}}
        for form in ("quantiles", "cumulative"):
            best = trials[f"{mask}/{form}"]["best_trial"]
            per_trial = []
            for t in range(len(trials[f"{mask}/{form}"]["val_loss_trials"])):
                Q, s1 = predict(mask, form, t, T, te)
                P = dict(base, Q=Q, s1=s1)
                if t == best:
                    reps = [figures(P, w) for w in W]
                per_trial.append(figures(P, W[0]))
            e = {}
            for k in reps[0]:
                v = np.array([x.get(k, np.nan) for x in reps])
                tr_sd = float(np.nanstd([x.get(k, np.nan) for x in per_trial]))
                bo = float(np.nanstd(v[1:]))
                e[k] = {"value": float(v[0]), "boot_sd": bo, "trial_sd": tr_sd, "sd": float(np.hypot(bo, tr_sd))}
            out["forms"][form] = e
        res[mask] = out
        print(C.COLLECTION, mask, "done", flush=True)
    json.dump({"collection": C.COLLECTION, "errors": "event bootstrap (200) of the test events (+) spread over the trials",
               "test_files_left_out": sorted(f"{s}:{n}" for s, n in EVAL_EXCLUDE), "masks": res},
              open(OUT / "report.json", "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("train", "report", "oof"))
    ap.add_argument("--masks", nargs="+", default=MASKS)
    ap.add_argument("--trials", type=int, default=5)
    a = ap.parse_args()
    {"train": train, "report": report, "oof": oof}[a.cmd](a)


if __name__ == "__main__":
    main()
