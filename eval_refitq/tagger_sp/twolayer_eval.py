"""Head quality of the track-quality heads per detector scenario, the deployed metrics on one footing
(doc-archive/two-layer-track-heads/README.md).

  [TAGGER_SP_COLLECTION=prompt] python twolayer_eval.py --kind cmssw|retrained --masks AAAA AAAI IAAA IIAA --out X.json

kind "cmssw": the CMSSW reference heads (export_heads.py, lambda 0; extended collection only), trained on the training
events of every canon file. kind "retrained": the per-detector-scenario heads (retrain_heads.py, best of 20 trials),
TTbar files 4 and 6 left out of training and evaluation. AAAA / AAAI / IAAA are read from their existing outputs, the
two-layer scenarios from this study's (common.TWO_LAYER_MASKS).
Per detector scenario and window, on the test events (the canon split by event identity), for two event sets: every
test event of the recipe, and the test events of the files the two-layer production has (TTbar 1-10, H->tautau 1-3):
  clean head: AUC of P(clean) for the clean label;
  width heads: effective width W = exp(L - 1/2) in the head's unit, L = the mean Gaussian loss F + r^2 exp(-2F) / 2 of
  the matched tracks (r winsorised at the training cap, as in training); 1-sigma coverage (|r| < sigma_hat) and the
  68 % point of |r| / sigma_hat;
  information (nats per track: the loss of the constant base prediction minus the head's) on the test and the
  validation tracks.
Errors: SD over 200 bootstrap resamples of the test events (the model is fixed).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "spixbits"))
import common as C          # noqa: E402
import joint_heads as J     # noqa: E402

B = Path("/Volumes/WDMac/smartpixels_scratch/two_layer_heads")
SCRATCH = Path.home() / "smartpixels/scratch_local/spixbits"
LEFT_OUT = {("ttbar", 4), ("ttbar", 6)}
COMMON = lambda s, n: s == "ttbar" or n <= 3      # noqa: E731  the files of the two-layer production
N_BOOT = 200


def sources(kind, mask):
    """(the track-cache root TAGGER_SP_OUT, the booster of a window: f(window) -> path)."""
    new = mask in C.TWO_LAYER_MASKS
    if kind == "cmssw":
        root = B / "tracks_extended" if new else Path("/Volumes/WDMac/smartpixels_scratch/heads_cmssw/work")
        return root, lambda w: root / "joint_heads" / "fits" / mask / w / "ref_0.json"
    sub = "heads_retrained" + ("_prompt" if C.COLLECTION == "prompt" else "")
    if new:
        root, fits = B / f"tracks_{C.COLLECTION}", B / "spixbits" / sub
    else:
        root = Path("/Volumes/WDMac/smartpixels_scratch/tagger_v5_prompt/heads_input" if C.COLLECTION == "prompt"
                    else "/Volumes/WDMac/smartpixels_scratch/tagger_v5")
        fits = SCRATCH / sub
    trials = json.load(open(fits / "trials.json"))
    return root, lambda w: fits / "fits" / mask / w / f"trial_{trials[f'{mask}/{w}']['best_trial']:02d}.json"


def load(mask):
    """The mask's tracks (joint_heads.load_mask_tracks' columns) with per track its sample, file and event key."""
    import build as BD
    man = json.load(open(C.manifest_path(mask)))
    parts = []
    for si, s in enumerate(man["samples"]):
        fs = [(n, p) for s2, n, p in man["files"] if s2 == s]
        loaded = {n: BD.load_tracks(os.path.join(C.cache_dir("tracks"), C.tag(s, mask, n) + ".npz")) for n, _ in fs}
        evids = {n: loaded[n][2] for n, _ in fs}
        test = C.split_table(s, evids)
        val = C.val_table(s, evids, test)
        for n, p in fs:
            T, ntrk, evid = loaded[n]
            T.update(dict(np.load(J.build_extra(s, mask, n, p))))
            ent = np.repeat(np.arange(len(ntrk)), ntrk)
            T["_test"], T["_val"] = test[n][ent], val[n][ent]
            T["_left_out"] = np.full(len(ent), (s, n) in LEFT_OUT)
            T["_common"] = np.full(len(ent), COMMON(s, n))
            T["_key"] = C.event_key(si, n, evid[ent])
            parts.append(T)
    keys = set.intersection(*(set(p) for p in parts))
    return {k: np.concatenate([p[k] for p in parts]) for k in sorted(keys)}


def metrics(P, F, idx, y):
    from sklearn.metrics import roc_auc_score
    out = {"n_tracks": int(len(idx))}
    for j, (name, kind, prm) in enumerate(P.heads):
        if kind == "logistic":
            out[name] = {"auc": float(roc_auc_score(y[idx], F[:, j]))}
            continue
        mt = P.matched[idx]
        r = P.resid(F, idx, prm)[mt]
        f = F[mt, j]
        pull = np.abs(r) / np.exp(f)
        out[name] = {"W": float(np.exp(np.mean(f + 0.5 * r * r * np.exp(-2 * f)) - 0.5)),
                     "coverage_1sigma": float(np.mean(pull < 1)), "pull_68": float(np.percentile(pull, 68.3))}
    info = P.info(F, idx)
    for j, (name, _, _) in enumerate(P.heads):
        out[name]["info"] = float(info[j])
    return out


def evaluate(kind, mask):
    import xgboost as xgb
    from ngtagger.train import trackmva as tm
    root, booster = sources(kind, mask)
    C.OUT = str(root)
    coll = J.coll_of(mask)
    T = load(mask)
    y, R, _ = J.targets(T, coll)
    X = J.features(T, coll)
    res = {}
    for w, sel in tm.windows(T, coll).items():
        train = sel & ~T["_test"] & ~T["_val"]
        test = sel & T["_test"]
        if kind == "retrained":
            train, test = train & ~T["_left_out"], test & ~T["_left_out"]
        P = J.Problem(y, R, np.flatnonzero(train))
        b = xgb.Booster()
        b.load_model(str(booster(w)))
        va = np.flatnonzero(sel & T["_val"] & (~T["_left_out"] if kind == "retrained" else True))
        e = {"booster": str(booster(w)), "n_train": int(train.sum()),
             "info_val": dict(zip([h[0] for h in P.heads], map(float, P.info(J.predict(b, X[va]), va))))}
        for name, m in (("all_test", test), ("common_test", test & T["_common"])):
            idx = np.flatnonzero(m)
            F = J.predict(b, X[idx])
            cur = metrics(P, F, idx, y)
            ev, inv = np.unique(T["_key"][idx], return_inverse=True)
            rng = np.random.default_rng(11)
            reps = []
            for _ in range(N_BOOT):
                cnt = np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev))
                rows = np.repeat(np.arange(len(idx)), cnt[inv])
                reps.append(metrics(P, F[rows], idx[rows], y))
            for h, v in cur.items():
                if isinstance(v, dict):
                    for q in list(v):
                        v[q + "_sd"] = float(np.std([r_[h][q] for r_ in reps]))
            cur["n_events"] = int(len(ev))
            e[name] = cur
        res[w] = e
        print(kind, C.COLLECTION, mask, w, {k: e["common_test"][k] for k in ("n_tracks", "n_events")}, flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["cmssw", "retrained"], required=True)
    ap.add_argument("--masks", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.kind == "cmssw" and C.COLLECTION != "extended":
        raise SystemExit("the CMSSW heads are defined on the extended collection")
    out = {"kind": a.kind, "collection": C.COLLECTION, "split_reference": C.SPLIT_REFERENCE, "masks": {}}
    for m in a.masks:
        out["masks"][m] = evaluate(a.kind, m)
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
