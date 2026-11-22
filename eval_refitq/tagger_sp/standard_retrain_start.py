"""The start-radius MVA as the seventh track MVA (physicist, 2026-11-22: "on equal footing" with the six track-quality
MVAs): the same input list (standard_retrain's final list, its angle variants and sentinel), events, folds, trials and
reports; its own target and loss (spixbits/start_radius.py: the cumulative form "produced beyond radius R?" with ln R
as an input and the model falling with it, and the quantile form at 16 / 50 / 84 %), its own tree shape.

  TAGGER_SP_COLLECTION=prompt python standard_retrain_start.py train --models M ... [--trials 20]
  TAGGER_SP_COLLECTION=prompt python standard_retrain_start.py report --out DIR

Models:
  start_present_<scen>          the baseline: its present inputs (the 38, |d0|, |d0| / sigma(d0), six per-surface slots
                                from the inside, and in the cumulative form the R-relative inputs of
                                displacement.threshold_inputs), retrained like for like
  start_final_<variant>_<scen>  the common final list; in the cumulative form plus ln R only
  start_pooled_final_scen[_3x]  one model for all six scenarios (both angles), eight surface-exists flags
  start_pooled_final_all        all six scenarios x four variants, the flags and the two angle-delivered flags
  "_3x": depth 5 and 218 rounds (31 x 218 = 3.0 x the 15 x 150 split nodes)
Recipe (start_radius.py's): XGBoost hist, depth 4, learning rate 0.1, 150 rounds; trial 0 deterministic, trials 1-19
row and column subsampling 0.8 with seed = trial; cumulative training rows: every track with a particle at each of
its thresholds, tracks produced inside 0.01 cm thinned to a quarter with weight 4 (seed 1000 + trial); the best trial
by validation loss. Events and split: standard_retrain's (canon_v5 TTbar 1, 2, 3, 5, 7-10, H->tautau 1-3).
Test metrics (report): the test loss of each form (the cumulative form's log-loss per threshold row, the quantile
form's pinball loss per track), and start_radius's figures; paired event bootstrap (200), the same resamples for every
model of a scenario.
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
sys.path.insert(1, str(HERE.parent / "spixbits"))
import common as C                  # noqa: E402
import joint_heads as J             # noqa: E402
import standard_retrain as SR       # noqa: E402
import displacement as D            # noqa: E402

OUT = SR.ROOT / os.environ.get("START_RETRAIN_DIR", "start_models")
SCRATCH = Path.home() / "smartpixels/scratch_local/spixbits"
XGB = {"tree_method": "hist", "max_depth": 4, "eta": 0.1}
ROUNDS = 150
SHAPE_3X = (5, 218)
PROMPT_KEEP = 4
N_BOOT = 200
FORMS = ("cumulative", "quantiles")
Q = np.array(D.QUANTILES)
SLOT_COLS = len(D.input_names("start"))          # the per-surface slot inputs (six slots), before the four summaries


def spix_root(mask):
    return SR.B2 / "spixbits" if mask in C.TWO_LAYER_MASKS else SCRATCH


def load(mask):
    """standard_retrain.load plus the start radius (truth: the target only), the present inputs and the thresholds."""
    T = SR.load(mask)
    C.OUT = str(SR.cache_root(mask))
    man = json.load(open(C.manifest_path(mask)))
    ex, st = [], []
    for smp in man["samples"]:
        for s2, n, _ in man["files"]:
            if s2 == smp and n in SR.FILES[smp]:
                tag = C.tag(smp, mask, n)
                ex.append(dict(np.load(spix_root(mask) / "displacement_heads" / "prompt" / "cache" / f"{tag}.npz")))
                st.append(dict(np.load(spix_root(mask) / "start_radius" / "prompt" / "cache" / f"{tag}.npz")))
    E = {k: np.concatenate([e[k] for e in ex]) for k in ("pt", "r_prod", "k0s", "sig_d0")}
    if not np.array_equal(E["pt"], T["b_pt"].astype(E["pt"].dtype)):
        raise RuntimeError(f"{mask}: the start-radius truth is not aligned with the track cache")
    slots = np.concatenate([x["slots"] for x in st]).astype(np.float32)
    radii = np.concatenate([x["radii"] for x in st]).astype(np.float64)
    assert len(slots) == len(E["pt"])
    d0 = np.abs(T["r_d0"])
    T["x_r_prod"], T["x_k0s"], T["x_absd0"] = E["r_prod"].astype(np.float64), E["k0s"], d0
    T["x_sig"] = d0 / np.maximum(E["sig_d0"], 1e-6)
    T["x_present_track"] = np.column_stack([J.features(T, "refit"), d0, T["x_sig"]]).astype(np.float32)
    T["x_slots"], T["x_radii"] = slots, radii
    T["x_t"] = np.log(np.maximum(T["x_r_prod"], D.R_FLOOR))                      # NaN without a particle
    T["x_R"] = D.start_thresholds(radii, mask)
    T["x_r1"] = np.where(np.isfinite(radii[:, 0]), radii[:, 0], np.nan)
    return T


class Inputs:
    """One block's inputs: "present" (the start-radius MVA's own) or "final" (the common list of one variant)."""

    def __init__(self, T, kind, variant=None, union=False, flags=None):
        self.kind, self.radii = kind, T["x_radii"]
        if kind == "present":
            self.track, self.slots = T["x_present_track"], T["x_slots"]
            self.names = J.feature_names(T, "refit") + ["abs_d0", "abs_d0_over_sigma_d0"] + D.input_names("start") + \
                [f"summary_{x}" for x in D.SUMMARY_NAMES]
        else:
            self.track, self.names = SR.new_features(T, variant, union=union, flags=flags, final=True)
            self.slots = None
            # its own list (physicist, 2026-11-22): the common list plus |d0| and |d0| / sigma(d0), the only difference
            # from the other six MVAs; "final_d0abs": |d0| alone beside the final d0 variance already in the list
            extra = {"final_d0": ["x_absd0", "x_sig"], "final_d0abs": ["x_absd0"]}.get(kind, [])
            if extra:
                self.track = np.column_stack([self.track] + [T[k] for k in extra]).astype(np.float32)
                self.names = self.names + [{"x_absd0": "abs_d0", "x_sig": "abs_d0_over_sigma_d0"}[k] for k in extra]

    def quantile_X(self, idx):
        return self.track[idx] if self.slots is None else np.column_stack([self.track[idx], self.slots[idx]]).astype(np.float32)

    def threshold_X(self, idx, R):
        if self.slots is None:
            return np.column_stack([self.track[idx], np.log(R)]).astype(np.float32)
        return D.threshold_inputs(self.track[idx], self.slots[idx], self.radii[idx], R, "start")

    def threshold_names(self):
        if self.slots is None:
            return self.names + ["ln_R"]
        return self.names + [f"s{j + 1}_ln_radius_over_R" for j in range(D.N_SLOTS)] + \
            ["ln_R", "crossed_inside_R", "crossed_inside_R_without_hit", "hits_inside_R", "hits_outside_R"]

    def mono_index(self, ncol):
        return ncol - 1 if self.slots is None else ncol - 5          # ln R: last (final) / first of the last five (present)


def blocks_of(model):
    base = model[:-3] if model.endswith("_3x") else model
    shape = SHAPE_3X if model.endswith("_3x") else (XGB["max_depth"], ROUNDS)
    if base.startswith("start_present_"):
        s = base[len("start_present_"):]
        return [(s, "present", lambda T: Inputs(T, "present"))], shape
    for prefix, kind in (("start_finald0abs_", "final_d0abs"), ("start_finald0_", "final_d0")):
        if base.startswith(prefix):
            v, s = base[len(prefix):].rsplit("_", 1)
            return [(s, v, lambda T, v=v, kind=kind: Inputs(T, kind, v))], shape
    if base.startswith("start_final_"):
        v, s = base[len("start_final_"):].rsplit("_", 1)
        return [(s, v, lambda T, v=v: Inputs(T, "final", v))], shape
    if base in ("start_pooled_final_scen", "start_pooled_final_all"):
        out = []
        for s in SR.SCENS:
            for v, ang in (SR.VARIANTS.items() if base.endswith("_all") else [("alpha_beta", SR.VARIANTS["alpha_beta"])]):
                fl = {f"{x}_exists": e for x, e in zip(SR.SURFS, SR.exists_flags(s))}
                if base.endswith("_all"):
                    fl.update(alpha_delivered=float("alpha" in ang), beta_delivered=float("beta" in ang))
                out.append((s, v, lambda T, v=v, fl=fl, u=base.endswith("_all"): Inputs(T, "final", v, union=u, flags=fl)))
        return out, shape
    raise ValueError(model)


KEEP = ("x_t", "x_R", "x_r1", "x_radii", "x_r_prod", "x_k0s", "x_absd0", "x_sig", "_test", "_val", "_key", "b_eta")


def prune(T):
    """Keep only what training and evaluation read once the inputs are built (the pooled forms hold six scenarios)."""
    for k in [k for k in T if k not in KEEP]:
        del T[k]


def thinned(T, idx, thin_seed):
    w = np.ones(len(idx))
    if thin_seed is not None:
        prompt = T["x_r_prod"][idx] < D.R_FLOOR
        keep = ~prompt | (np.random.default_rng(thin_seed).integers(0, PROMPT_KEEP, len(idx)) == 0)
        idx, w = idx[keep], np.where(prompt[keep], float(PROMPT_KEEP), 1.0)
    return idx, w


def cum_rows_multi(parts, thin_seed=None):
    """(X, y, weight, track) of the cumulative form, over blocks [(T, inputs, track indices)], each block's tracks at
    each of their thresholds; filled in place, so that one copy of the rows is in memory (the pooled forms)."""
    plan, n, ncol = [], 0, None
    for T, inp, idx in parts:
        idx, w = thinned(T, idx, thin_seed)
        oks = [np.isfinite(T["x_R"][idx, j]) for j in range(T["x_R"].shape[1])]
        plan.append((T, inp, idx, w, oks))
        n += int(sum(o.sum() for o in oks))
    X, lo = None, 0
    y, W, I = np.empty(n, np.float32), np.empty(n), np.empty(n, np.int64)
    for T, inp, idx, w, oks in plan:
        for j, ok in enumerate(oks):
            k = idx[ok]
            if not len(k):
                continue
            xb = inp.threshold_X(k, T["x_R"][k, j])
            if X is None:
                X = np.empty((n, xb.shape[1]), np.float32)
            sl = slice(lo, lo + len(k))
            X[sl], y[sl], W[sl], I[sl] = xb, T["x_r_prod"][k] > T["x_R"][k, j], w[ok], k
            lo += len(k)
    return X, y, W, I


def cum_rows(T, inp, idx, thin_seed=None):
    """(X, y, weight, track) of the cumulative form for tracks idx at each of their thresholds."""
    return cum_rows_multi([(T, inp, idx)], thin_seed)


def cum_predict(b, T, inp, idx):
    """S (n, thresholds) = P(r > R) at the track's thresholds and S1 = P(r > r1) (0 without a crossed surface)."""
    import xgboost as xgb
    S = np.full((len(idx), T["x_R"].shape[1]), np.nan)
    for j in range(S.shape[1]):
        ok = np.isfinite(T["x_R"][idx, j])
        k = idx[ok]
        if len(k):
            S[ok, j] = b.predict(xgb.DMatrix(inp.threshold_X(k, T["x_R"][k, j])))
    r1 = np.where(np.isfinite(T["x_r1"][idx]), T["x_r1"][idx], D.R_MAX)
    S1 = b.predict(xgb.DMatrix(inp.threshold_X(idx, r1)))
    return S, np.where(np.isfinite(T["x_r1"][idx]), S1, 0.0)


def track_loss(form, T, idx, pred):
    """Per track (NaN without a particle): the cumulative form's summed row log-loss and its number of rows, or the
    quantile form's mean pinball loss (rows 1)."""
    t = T["x_t"][idx]
    has = np.isfinite(t)
    if form == "quantiles":
        d = t[:, None] - pred
        l = np.mean(np.maximum(Q * d, (Q - 1) * d), 1)
        return np.where(has, l, np.nan), has.astype(float)
    S = np.clip(pred, 1e-7, 1 - 1e-7)
    R = T["x_R"][idx]
    lab = T["x_r_prod"][idx][:, None] > R
    ok = np.isfinite(R) & has[:, None]
    ll = np.where(ok, -(lab * np.log(S) + (1 - lab) * np.log(1 - S)), 0.0)
    return np.where(has, ll.sum(1), np.nan), ok.sum(1).astype(float)


def nodes(b):
    import re
    d = b.get_dump(dump_format="text")
    return {"trees": len(d), "split_nodes": int(sum(len(re.findall(r"\[f\d+<", t)) for t in d)),
            "max_depth": int(max(max((len(x) - len(x.lstrip("\t")) for x in t.splitlines()), default=0) for t in d))}


def train(model, trials):
    import xgboost as xgb
    out = OUT / model
    if (out / "record.json").exists():
        print(model, "done already", flush=True)
        return
    out.mkdir(parents=True, exist_ok=True)
    blocks, (depth, rounds) = blocks_of(model)
    data, cur = [], None
    for s, v, fb in blocks:
        if s != cur:
            if cur is not None:
                prune(T)
            T, cur = load(s), s
        inp = fb(T)
        ok = np.isfinite(T["x_t"])
        data.append({"s": s, "v": v, "T": T, "inp": inp, "tr": np.flatnonzero(ok & ~T["_test"] & ~T["_val"]),
                     "va": np.flatnonzero(ok & T["_val"]), "te": np.flatnonzero(T["_test"])})
    prune(T)
    rec = {"model": model, "depth": depth, "rounds": rounds, "trials": trials, "blocks": [[d["s"], d["v"]] for d in data],
           "n_track_inputs": int(data[0]["inp"].track.shape[1]), "forms": {}}
    nth = int(os.environ.get("NTHREAD", 3))
    for form in FORMS:
        e = {"trials": {}}
        best, best_loss = None, np.inf
        for t in range(trials):
            t0 = time.time()
            par = dict(XGB, max_depth=depth, seed=t, nthread=nth, **({"subsample": 0.8, "colsample_bynode": 0.8} if t else {}))
            if form == "quantiles":
                X = np.concatenate([d["inp"].quantile_X(d["tr"]) for d in data])
                y = np.concatenate([d["T"]["x_t"][d["tr"]] for d in data])
                par.update(objective="reg:quantileerror", quantile_alpha=list(D.QUANTILES))
                b = xgb.train(par, xgb.QuantileDMatrix(X, label=y), num_boost_round=rounds)
                del X
                vl = np.concatenate([track_loss(form, d["T"], d["va"], np.sort(b.predict(xgb.DMatrix(d["inp"].quantile_X(d["va"]))), 1))[0]
                                     for d in data])
                vloss = float(np.nanmean(vl))
            else:
                X, yy, ww, _ = cum_rows_multi([(d["T"], d["inp"], d["tr"]) for d in data], thin_seed=1000 + t)
                mono = ["0"] * X.shape[1]
                mono[data[0]["inp"].mono_index(X.shape[1])] = "-1"
                par.update(objective="binary:logistic", monotone_constraints="(" + ",".join(mono) + ")")
                dm = xgb.QuantileDMatrix(X, label=yy, weight=ww)        # the same trees as DMatrix (checked), no float copy
                del X, yy, ww
                b = xgb.train(par, dm, num_boost_round=rounds)
                del dm
                tot = cnt = 0.0
                for d in data:
                    S, _ = cum_predict(b, d["T"], d["inp"], d["va"])
                    l, c = track_loss(form, d["T"], d["va"], S)
                    tot, cnt = tot + np.nansum(l), cnt + c.sum()
                vloss = float(tot / cnt)
            tl = {}                               # every trial's test loss per block (the seed spread)
            preds = {}
            for d in data:
                if form == "quantiles":
                    P_ = np.sort(b.predict(xgb.DMatrix(d["inp"].quantile_X(d["te"]))), 1)
                    l, c = track_loss(form, d["T"], d["te"], P_)
                    preds[(d["s"], d["v"])] = {"Q": P_}
                else:
                    S, S1 = cum_predict(b, d["T"], d["inp"], d["te"])
                    l, c = track_loss(form, d["T"], d["te"], S)
                    preds[(d["s"], d["v"])] = {"S": S, "S1": S1}
                tl[f"{d['s']}/{d['v']}"] = float(np.nansum(l) / max(c[np.isfinite(l)].sum(), 1))
            e["trials"][str(t)] = {"val_loss": vloss, "test_loss": tl, "fit_s": round(time.time() - t0, 1)}
            if vloss < best_loss:
                best, best_loss = t, vloss
                b.save_model(str(out / f"booster_{form}.json"))
                for (s, v), p in preds.items():
                    for k, a in p.items():
                        np.save(out / f"test_{s}_{v}_{form}_{k}.npy", a.astype(np.float32))
            print(time.strftime("%H:%M:%S"), model, form, f"trial {t:2d} val {vloss:.5f} {time.time() - t0:.0f} s", flush=True)
        bb = xgb.Booster()
        bb.load_model(str(out / f"booster_{form}.json"))
        names = data[0]["inp"].threshold_names() if form == "cumulative" else data[0]["inp"].names
        g = bb.get_score(importance_type="total_gain")
        e.update(best_trial=best, best_val_loss=best_loss, nodes=nodes(bb),
                 gains={names[int(f[1:])]: float(x) for f, x in g.items()})
        rec["forms"][form] = e
    json.dump(rec, open(out / "record.json.tmp", "w"), indent=1)
    os.replace(out / "record.json.tmp", out / "record.json")
    print(model, "done", flush=True)


# ---------------------------------------------------------------- report
KEY_FIGURES = ("1|all|between 0.1 cm and the first surface|head|0.1", "1|all|prompt (inside 0.01 cm) with fitted |d0| > 0.02 cm|head|0.1",
               "1|all|no matched particle|head|0.1", "1|all|between 0.1 cm and the first surface|head|0.01",
               "3|0.1-1 cm against inside 0.01 cm|all|head", "3|beyond the first surface against 0.1 cm to the first surface|all|head",
               "2|0.01-0.1 cm|half_width_68", "2|0.1-1 cm|half_width_68", "2|1 cm to the first surface|half_width_68",
               "2|0.1-1 cm|truth_inside_low_high")


def report(a):
    import start_radius as SRH                      # spixbits: the figures of the start-radius MVA's own report
    os.makedirs(a.out, exist_ok=True)
    recs = {p.name: json.load(open(p / "record.json")) for p in sorted(OUT.iterdir()) if (p / "record.json").exists()}
    res = {"models": {}, "comparisons": {}, "nodes": {}, "gains": {}, "seed_sd": {}}
    M = {}
    for s in SR.SCENS:
        T = load(s)
        te = np.flatnonzero(T["_test"])
        ev, inv = np.unique(T["_key"][te], return_inverse=True)
        rng = np.random.default_rng(20261122)
        Wt = np.vstack([np.ones(len(ev))] + [rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev))) for _ in range(N_BOOT)]).astype(float)
        tw = Wt[:, inv]
        base = {"r": np.nan_to_num(T["x_r_prod"][te], nan=-1.0), "has": np.isfinite(T["x_r_prod"][te]), "t": T["x_t"][te],
                "r1": np.where(np.isfinite(T["x_r1"][te]), T["x_r1"][te], D.R_MAX), "absd0": T["x_absd0"][te], "sig": T["x_sig"][te],
                "k0s": T["x_k0s"][te], "eta": T["b_eta"][te]}
        for mname, rec in recs.items():
            for bs, v in rec["blocks"]:
                if bs != s:
                    continue
                for form in FORMS:
                    d = OUT / mname
                    if form == "quantiles":
                        Qp = np.load(d / f"test_{s}_{v}_{form}_Q.npy").astype(np.float64)
                        l, c = track_loss(form, T, te, Qp)
                        s1 = Qp[:, 1]
                    else:
                        S = np.load(d / f"test_{s}_{v}_{form}_S.npy").astype(np.float64)
                        s1 = np.load(d / f"test_{s}_{v}_{form}_S1.npy").astype(np.float64)
                        l, c = track_loss(form, T, te, S)
                        Qp = D.start_quantiles(S, T["x_R"][te])
                    ok = np.isfinite(l)
                    evl = np.bincount(inv, weights=np.where(ok, l, 0), minlength=len(ev))
                    evc = np.bincount(inv, weights=np.where(ok, c, 0), minlength=len(ev))
                    m = {"loss": (Wt @ evl) / (Wt @ evc)}
                    P = dict(base, Q=Qp, s1=s1)
                    figs = [SRH.figures(P, w) for w in tw]
                    for kf in KEY_FIGURES:
                        m[kf] = np.array([f.get(kf, np.nan) for f in figs])
                    m["_l"], m["_c"] = np.where(ok, l, 0.0), np.where(ok, c, 0.0)
                    M[(mname, s, v, form)] = m
                    ti = [tt["test_loss"][f"{s}/{v}"] for tt in rec["forms"][form]["trials"].values()]
                    res["seed_sd"][f"{mname}|{s}|{v}|{form}"] = float(np.std(ti))
        print(time.strftime("%H:%M:%S"), "report", s, flush=True)
        del T
    ve = lambda x: (float(x[0]), float(np.nanstd(x[1:])))           # noqa: E731
    for k, m in M.items():
        res["models"]["|".join(k)] = {kk: ve(x) for kk, x in m.items() if not kk.startswith("_")}

    def compare(name, A, B):
        if A in M and B in M:
            d = {k: ve(M[B][k] - M[A][k]) for k in M[A] if not k.startswith("_")}
            dl = M[A]["_l"] - M[B]["_l"]                               # positive: B better
            top = int(np.argmax(np.abs(dl)))
            tot = dl.sum()
            d["loss/top_track_share"] = float(dl[top] / tot) if tot else 0.0
            d["loss/without_top_track"] = float(-(tot - dl[top]) / max(M[A]["_c"].sum() - M[A]["_c"][top], 1))
            res["comparisons"].setdefault(name, {})["|".join(B) + " - " + "|".join(A)] = d

    for s in SR.SCENS:
        for form in FORMS:
            for v in SR.VARIANTS:
                compare("final_vs_present", (f"start_present_{s}", s, "present", form), (f"start_final_{v}_{s}", s, v, form))
                compare("final_variant_vs_none", (f"start_final_none_{s}", s, "none", form), (f"start_final_{v}_{s}", s, v, form))
                compare("pooled_final_all_vs_final", (f"start_final_{v}_{s}", s, v, form), ("start_pooled_final_all", s, v, form))
            for v in SR.VARIANTS:                 # its own list: the common list plus the d0 pair
                compare("own_vs_present", (f"start_present_{s}", s, "present", form), (f"start_finald0_{v}_{s}", s, v, form))
                compare("own_vs_common", (f"start_final_{v}_{s}", s, v, form), (f"start_finald0_{v}_{s}", s, v, form))
                compare("own_variant_vs_none", (f"start_finald0_none_{s}", s, "none", form), (f"start_finald0_{v}_{s}", s, v, form))
            compare("d0abs_and_variance_vs_pair", (f"start_finald0_alpha_beta_{s}", s, "alpha_beta", form),
                    (f"start_finald0abs_alpha_beta_{s}", s, "alpha_beta", form))
            ab = (f"start_final_alpha_beta_{s}", s, "alpha_beta", form)
            compare("pooled_final_scen_vs_final", ab, ("start_pooled_final_scen", s, "alpha_beta", form))
            compare("pooled_final_scen_3x_vs_final", ab, ("start_pooled_final_scen_3x", s, "alpha_beta", form))
            compare("final_3x_vs_final", ab, (f"start_final_alpha_beta_{s}_3x", s, "alpha_beta", form))
    for mname, rec in recs.items():
        for form, e in rec["forms"].items():
            res["nodes"][f"{mname}|{form}"] = dict(e["nodes"], depth=rec["depth"], rounds=rec["rounds"],
                                                   inputs=rec["n_track_inputs"] + (1 if form == "cumulative" and not mname.startswith("start_present") else 0))
            tot = sum(e["gains"].values())
            res["gains"][f"{mname}|{form}"] = {k: v / tot for k, v in sorted(e["gains"].items(), key=lambda x: -x[1])[:25]}
    json.dump(res, open(Path(a.out) / "start_results.json", "w"), indent=1)
    tables(res, Path(a.out) / "start_tables.md")
    print("start models", len(recs), "evaluations", len(M))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "report"])
    ap.add_argument("--models", nargs="+")
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "train":
        for m in a.models:
            train(m, a.trials)
    else:
        report(a)


# ---------------------------------------------------------------- tables
FIG_SHORT = {"1|all|between 0.1 cm and the first surface|head|0.1": "eff. beyond 1st surface at 10 % (bkg 0.1 cm - 1st surface)",
             "1|all|prompt (inside 0.01 cm) with fitted |d0| > 0.02 cm|head|0.1": "eff. at 10 % (bkg prompt, |d0| > 0.02 cm)",
             "1|all|no matched particle|head|0.1": "eff. at 10 % (bkg no particle)",
             "3|0.1-1 cm against inside 0.01 cm|all|head": "AUC 0.1-1 cm vs inside 0.01 cm",
             "2|0.1-1 cm|half_width_68": "half width 68 % (0.1-1 cm)"}


def tables(res, path):
    Cm, N = res["comparisons"], res["nodes"]
    ve = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}" + (" *" if abs(x[0]) > 2 * x[1] else "")      # noqa: E731
    gain = lambda x: (-x[0], x[1])                                                                     # noqa: E731
    L = ["## The start-radius MVA: final list (both angles) minus its present inputs", "",
         "Test-loss gain (present minus final; positive: the final list is better), paired event bootstrap; * beyond 2 "
         "errors. Figures: final minus present.", "",
         "| scenario | form | loss gain | " + " | ".join(FIG_SHORT.values()) + " | inputs | depth | trees | comparators |",
         "|" + "---|" * (len(FIG_SHORT) + 7)]
    for s in SR.SCENS:
        for form in FORMS:
            c = Cm.get("final_vs_present", {}).get(f"start_final_alpha_beta_{s}|{s}|alpha_beta|{form} - start_present_{s}|{s}|present|{form}")
            n = N.get(f"start_final_alpha_beta_{s}|{form}")
            if c and n:
                L.append(f"| {s} | {form} | {ve(gain(c['loss']), 4)} | " + " | ".join(ve(c[k]) for k in FIG_SHORT)
                         + f" | {n['inputs']} | {n['depth']} | {n['trees']} | {n['split_nodes']} |")
    for name, title in (("own_vs_present", "Its own list (common list + |d0|, |d0| / sigma(d0)) minus its present inputs"),
                        ("own_vs_common", "Its own list minus the common list alone"),
                        ("d0abs_and_variance_vs_pair", "|d0| beside the final d0 variance minus the d0 pair"),
                        ("own_variant_vs_none", "Its own list: angle variants minus no angles"),
                        ("final_variant_vs_none", "Angle variants minus no angles"),
                        ("final_3x_vs_final", "Dedicated at 3x minus 1x"),
                        ("pooled_final_scen_vs_final", "One model for all six scenarios minus the dedicated ones"),
                        ("pooled_final_scen_3x_vs_final", "The same at 3x minus the dedicated ones at 1x"),
                        ("pooled_final_all_vs_final", "One model for all scenarios and angle variants minus the dedicated ones")):
        if name not in Cm:
            continue
        L += ["", f"## Start-radius MVA: {title} (test-loss gain; * beyond 2 paired errors)", "",
              "| comparison | form | loss gain | " + " | ".join(FIG_SHORT.values()) + " |", "|" + "---|" * (len(FIG_SHORT) + 3)]
        for k, c in Cm[name].items():
            b = k.split(" - ")[0].split("|")
            L.append(f"| {b[1]} {b[2]} | {b[3]} | {ve(gain(c['loss']), 4)} | " + " | ".join(ve(c[kk]) for kk in FIG_SHORT) + " |")
    L += ["", "## Start-radius MVA: tree sizes", "", "| model | form | inputs | depth | rounds | trees | comparators | deepest |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in N.items():
        m, form = k.split("|")
        L.append(f"| {m} | {form} | {v['inputs']} | {v['depth']} | {v['rounds']} | {v['trees']} | {v['split_nodes']} | {v['max_depth']} |")
    open(path, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
