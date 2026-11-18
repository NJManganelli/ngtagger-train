"""The start-radius head trained on the SLIM TAGGER TIER (step 2 of PROPOSAL_start_radius_head.md), prompt collection,
"implemented now": per detector scenario, both forms of spixbits/start_radius.py, in five folds by event identity, so that
every track is scored by a model that did not see its event; the per-track outputs are what the jet tagger reads
(quant_shift.TrackOverride: the "trackstart" / "trackstartq" input sets).

  TAGGER_SP_TIER=slim TAGGER_SP_COLLECTION=prompt SLIMTIER_INVENTORY_DIR=... python start_radius_slim.py features | train | check
      [--masks IIII AAAA AAAI IAAA] [--reduced]

--reduced  the REDUCED form: no per-surface inputs (the track-quality heads' 38 inputs, |d0|, |d0| / sigma(d0); the
          thresholds are still the track's own crossing radii, which are geometry). It is the only form a quantization
          scenario can be given, because the parametrization emulates no per-surface quantities. With TAGGER_SP_QUANT set
          (and its TAGGER_SP_HEADSET / TAGGER_SP_PARAM_DIR as in the tagger run) the inputs are the ones that quantization
          scenario delivers (quant_shift.TrackOverride); without it the reference's. Cumulative form only. Outputs in
          <detector scenario>/reduced_<quantization scenario or "reference">/.

features  per usable slim-tier file: the inputs (the track-quality heads' inputs, |d0|, |d0| / sigma(d0); for a SmartPixels
          detector scenario the per-surface inputs of displacement.SLOT_SETS["start_ot"], i.e. step 1's list plus the
          projection from the outer tracker alone, which the slim tier stores), the start radius of the track's
          particle (hypot of its production vertex; NaN without a particle: the label, never an input) and the event
          identity. No truth column is an input (trackmva.refuse_truth_inputs; displacement.refuse_truth_columns).
train     fold = hash(run, lumi, event) mod 5. Per fold one model of each form (start_radius.fit, trial 0) on the other
          four folds' tracks with a particle; the fold's tracks are scored. Tracks produced inside 0.01 cm are thinned to
          one in eight (weight 8) in the cumulative training. Output per file: low / median / high ln r of both forms
          and the cumulative form's P(beyond the first crossed surface), in the track table's order.
check     head-level figures on the out-of-fold outputs (start_radius.figures; no K0S flag on this tier).
The slim tier and the study tier carry the same (run, lumi, event) numbers for DIFFERENT events: nothing here reads the
study tier or joins to it.
Outputs: /Volumes/WDMac/smartpixels_scratch/start_radius_slim/<detector scenario>/{features,outputs}/f<job>.npz.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

import awkward as ak
import numpy as np
import uproot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, os.pardir, "spixbits"))
import common as C  # noqa: E402
import displacement as D  # noqa: E402

from ngtagger.train import trackmva as tm  # noqa: E402

ROOT = os.environ.get("START_RADIUS_SLIM_DIR", "/Volumes/WDMac/smartpixels_scratch/start_radius_slim")
N_FOLDS = 5
PROMPT_KEEP = 8
KIND = "start_ot"
MISSING = -999.0


REDUCED = False                 # set by --reduced


def folder(mask):
    if not REDUCED:
        return os.path.join(ROOT, mask)
    import quant_shift
    return os.path.join(ROOT, mask, quant_shift.reduced_tag(mask, C.QUANT))


def path(mask, what, job):
    return os.path.join(folder(mask), what, f"f{job:03d}.npz")


def event_key(run, lumi, event):
    return (np.asarray(run, np.int64) * 1000003 + np.asarray(lumi, np.int64)) * 1000003 + np.asarray(event, np.int64)


def features_of(mask, fn):
    base = mask == C.BASELINE_MASK
    t = uproot.open(fn)["Events"]
    keys = t.keys()
    tm.refuse_truth_inputs(t, C.FAMILY, "", base)
    ot, sp = C.OT_TABLE, C.TRACK_TABLE
    extra = [f"{ot}_{c}" for c in ("tpIdx", "tp_vx", "tp_vy")] + ["run", "luminosityBlock", "event"]
    if not base:
        hit = D.hit_table(sp)
        hcols = D.START_HIT_COLUMNS + D.START_OT_COLUMNS
        D.refuse_truth_columns(t, hit, hcols)
        extra += [f"{hit}_{c}" for c in hcols + ["layer", "trackIdx"]] + [f"{sp}_cov_d0_d0"]
    else:
        extra += [f"{ot}_cov_d0_d0"]
    A = t.arrays(list(dict.fromkeys(tm.nano_branches(keys, C.FAMILY, "", False, base_only=base) + extra)))
    T, ntrk = tm.tracks_from_batch(A, C.FAMILY, "", False, base)
    flat = lambda b: ak.to_numpy(ak.flatten(A[b])).astype(np.float64)
    F = tm.features(T, "base" if base else "refit")
    X = np.column_stack([F[n] for n in F]).astype(np.float64)
    X[~np.isfinite(X) | (X <= -998)] = MISSING
    d0 = np.abs(T["b_d0"] if base else T["r_d0"]).astype(np.float64)
    sig = d0 / np.maximum(np.sqrt(np.abs(flat(f"{ot if base else sp}_cov_d0_d0"))), 1e-6)
    if base:
        slots, radii = np.zeros((len(d0), 0), np.float32), np.full((len(d0), D.N_SLOTS), np.nan, np.float32)
    else:
        first = np.repeat(np.cumsum(ntrk) - ntrk, ak.to_numpy(ak.num(A[f"{hit}_layer"])))
        slots, radii = D.slot_inputs(mask, T["r_tanL"], T["r_z0"], first + flat(f"{hit}_trackIdx").astype(np.int64), flat(f"{hit}_layer").astype(np.int64),
                                     D.hits_from_table({c: flat(f"{hit}_{c}") for c in hcols}, KIND), KIND)
    has = flat(f"{ot}_tpIdx") >= 0
    ev = np.repeat(np.arange(len(ntrk)), ntrk)
    return {"track": np.column_stack([X, d0, sig]).astype(np.float32), "slots": slots, "radii": radii.astype(np.float32),
            "r_prod": np.where(has, np.hypot(flat(f"{ot}_tp_vx"), flat(f"{ot}_tp_vy")), np.nan).astype(np.float32),
            "key": event_key(*(ak.to_numpy(A[c])[ev] for c in ("run", "luminosityBlock", "event"))), "eta": T["b_eta"].astype(np.float32),
            "ntrk": ntrk}


def features_reduced(mask, fn):
    """The reduced form's inputs of one file: what the (quantization scenario's) track delivers, no per-surface inputs."""
    import quant_shift as QS
    t = uproot.open(fn)["Events"]
    ot = C.OT_TABLE
    A = t.arrays([f"{ot}_{c}" for c in ("tpIdx", "tp_vx", "tp_vy", "eta")] + [f"{C.TRACK_TABLE}_pt", "run", "luminosityBlock", "event"])
    ntrk = ak.to_numpy(ak.num(A[f"{C.TRACK_TABLE}_pt"])).astype(np.int64)
    ov = QS.TrackOverride(mask)
    ov.keep_inputs = True
    ov.disp = ov.start = ov.reduced = False                  # only the head inputs are wanted here, no other head's outputs
    ov.columns([fn], ntrk)                                   # refuses truth inputs itself; applies the parametrization if there is a quantization scenario
    K = ov.kept
    flat = lambda b: ak.to_numpy(ak.flatten(A[b])).astype(np.float64)
    d0 = np.abs(K["a"][:, 4])
    radii = D.crossings(K["a"][:, 2], K["a"][:, 3], mask)[0] if "A" in mask else np.full((len(d0), D.N_SLOTS), np.nan)
    has = flat(f"{ot}_tpIdx") >= 0
    ev = np.repeat(np.arange(len(ntrk)), ntrk)
    return {"track": np.column_stack([K["X"], d0, d0 / np.maximum(K["sigma_d0"], 1e-6)]).astype(np.float32),
            "slots": np.zeros((len(d0), 0), np.float32), "radii": radii.astype(np.float32),
            "r_prod": np.where(has, np.hypot(flat(f"{ot}_tp_vx"), flat(f"{ot}_tp_vy")), np.nan).astype(np.float32),
            "key": event_key(*(ak.to_numpy(A[c])[ev] for c in ("run", "luminosityBlock", "event"))), "eta": flat(f"{ot}_eta").astype(np.float32),
            "ntrk": ntrk}


def features(a):
    for mask in a.masks:
        t0 = time.time()
        for job, fn in C.study_files("ttbar", mask):
            out = path(mask, "features", job)
            if os.path.exists(out):
                continue
            os.makedirs(os.path.dirname(out), exist_ok=True)
            np.savez(out[:-4] + ".tmp.npz", **(features_reduced(mask, fn) if REDUCED else features_of(mask, fn)))
            os.replace(out[:-4] + ".tmp.npz", out)
        print(f"{mask}: features of {len(C.study_files('ttbar', mask))} files ({time.time() - t0:.0f} s)", flush=True)


def load(mask):
    """Every track of the detector scenario as start_radius wants it, with the file and fold of each."""
    import start_radius as SR      # noqa: F401  (imported here: it needs the study tier's modules only for its own loader)
    jobs = [j for j, _ in C.study_files("ttbar", mask)]
    P = [dict(np.load(path(mask, "features", j))) for j in jobs]
    T = {"x_track": np.concatenate([p["track"] for p in P]), "x_slots": np.concatenate([p["slots"] for p in P]),
         "x_radii": np.concatenate([p["radii"] for p in P]).astype(np.float64), "x_r_prod": np.concatenate([p["r_prod"] for p in P]).astype(np.float64),
         "x_key": np.concatenate([p["key"] for p in P]), "b_eta": np.concatenate([p["eta"] for p in P]),
         "file": np.concatenate([np.full(len(p["key"]), j) for j, p in zip(jobs, P)])}
    T["x_t"] = np.log(np.maximum(T["x_r_prod"], D.R_FLOOR))
    T["x_R"] = D.start_thresholds(T["x_radii"], mask)
    T["x_r1"] = T["x_radii"][:, 0] if "A" in mask else np.full(len(T["x_t"]), D.R_BARREL[0])
    T["x_absd0"], T["x_sig"] = T["x_track"][:, -2].astype(np.float64), T["x_track"][:, -1].astype(np.float64)
    T["fold"] = ((T["x_key"] % 1000003) % N_FOLDS).astype(np.int8)
    return T, jobs


def train(a):
    import start_radius as SR
    SR.PROMPT_KEEP, SR.SLOT_KIND, SR.XGB = PROMPT_KEEP, KIND, dict(SR.XGB, nthread=a.threads)     # this tier's settings
    for mask in a.masks:
        done = os.path.join(folder(mask), "outputs.json")
        if os.path.exists(done):
            continue
        t0 = time.time()
        T, jobs = load(mask)
        n = len(T["x_t"])
        ok = np.isfinite(T["x_t"])
        forms = ("cumulative",) if REDUCED else ("quantiles", "cumulative")
        Q = {form: np.full((n, 3), np.nan) for form in forms}
        S1 = np.full(n, np.nan)
        losses = {}
        os.makedirs(os.path.join(folder(mask), "models"), exist_ok=True)
        for f in range(N_FOLDS):
            te = T["fold"] == f
            tr = np.flatnonzero(ok & ~te)
            va = np.flatnonzero(ok & te)[::10]                           # a tenth of the held-out tracks, for the logged loss only
            for form in forms:
                b, losses[f"{form}/fold{f}"] = SR.fit(form, T, tr, va, 0)
                p = os.path.join(folder(mask), "models", f"{form}_fold{f}.json")
                b.save_model(p)
                q, s1 = SR.predict_with(b, form, T, te)
                Q[form][te] = q
                if form == "cumulative":
                    S1[te] = s1
            print(f"{mask} fold {f}: {len(tr)} training tracks ({time.time() - t0:.0f} s)", flush=True)
        off = 0
        h = hashlib.sha256()
        for j in jobs:
            m = T["file"] == j
            out = path(mask, "outputs", j)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            np.savez(out[:-4] + ".tmp.npz", beyond_first=S1[m].astype(np.float32), fold=T["fold"][m],
                     **{form: Q[form][m].astype(np.float32) for form in forms})
            os.replace(out[:-4] + ".tmp.npz", out)
            h.update(Q["cumulative"][m].astype(np.float32).tobytes())
            off += int(m.sum())
        json.dump({"what": "out-of-fold start-radius outputs of the slim tagger tier (start_radius_slim.py)", "tracks": int(n), "files": len(jobs),
                   "form": "reduced (no per-surface inputs)" if REDUCED else "full", "quantization_scenario": C.QUANT or "reference",
                   "folds": N_FOLDS, "held_out_loss": losses,
                   "raw_cumulative_curves": dict(zip(("tracks", "rising_somewhere", "rising_by_more_than_0.01", "rising_by_more_than_0.1"),
                                                     np.sum(SR.RISES[-N_FOLDS:], 0).tolist())), "fingerprint": h.hexdigest()[:16], "seconds": time.time() - t0}, open(done, "w"), indent=1)
        print(f"{mask}: outputs of {len(jobs)} files written ({time.time() - t0:.0f} s)", flush=True)


def check(a):
    import start_radius as SR
    res = {}
    for mask in a.masks:
        T, jobs = load(mask)
        O = [np.load(path(mask, "outputs", j)) for j in jobs]
        base = {"r": np.nan_to_num(T["x_r_prod"], nan=-1.0), "has": np.isfinite(T["x_r_prod"]), "t": T["x_t"],
                "r1": np.where(np.isfinite(T["x_r1"]), T["x_r1"], D.R_MAX), "absd0": T["x_absd0"], "sig": T["x_sig"],
                "k0s": np.zeros(len(T["x_t"]), bool), "eta": T["b_eta"]}
        res[mask] = {"tracks": int(len(T["x_t"])), "without_particle": int((~base["has"]).sum()),
                     "beyond_first_surface": int((base["has"] & (base["r"] > base["r1"])).sum())}
        for form in (("cumulative",) if REDUCED else ("quantiles", "cumulative")):
            Q = np.concatenate([o[form] for o in O]).astype(np.float64)
            s1 = np.concatenate([o["beyond_first"] for o in O]).astype(np.float64) if form == "cumulative" else Q[:, 1]
            res[mask][form] = {k: v for k, v in SR.figures(dict(base, Q=Q, s1=s1), np.ones(len(s1))).items() if "K0S" not in k}
        print(mask, "checked", flush=True)
    name = "check.json" if not REDUCED else f"check_reduced_{C.QUANT or 'reference'}.json"
    json.dump(res, open(os.path.join(ROOT, name), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("features", "train", "check"))
    ap.add_argument("--masks", nargs="+", default=["IIII", "AAAA", "AAAI", "IAAA"])
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--reduced", action="store_true")
    a = ap.parse_args()
    global REDUCED
    REDUCED = a.reduced
    if C.QUANT and not REDUCED:
        raise SystemExit("a quantization scenario has the reduced form only: add --reduced")
    if C.TIER != "slim" or C.COLLECTION != "prompt":
        raise SystemExit("run with TAGGER_SP_TIER=slim TAGGER_SP_COLLECTION=prompt")
    {"features": features, "train": train, "check": check}[a.cmd](a)


if __name__ == "__main__":
    main()
