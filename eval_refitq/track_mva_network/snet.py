"""Shared definitions of the shared-network study (one network with shared layers for the seven track MVAs).

The tree study is imported, never modified (ngtagger-train-brgbl on BR-GBLv1, which contains twolayer-heads; eval_refitq/tagger_sp: standard_retrain,
standard_retrain_start, standard_retrain_report, joint_heads, common; spixbits: displacement). Its environment is set
here, before those modules are imported: the prompt collection and the tagger study's split reference, exactly as
standard_retrain.sh exports them.

Paths:
  CODE  ~/smartpixels/scratch_local/track_mva_shared_network      (code)
  OUT   /Volumes/WDMac/smartpixels_scratch/track_mva_shared_network (caches, models, predictions, logs)
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

TWOLAYER = Path("/Users/nmangane/smartpixels/ngtagger-train-brgbl")
os.environ.setdefault("TAGGER_SP_COLLECTION", "prompt")
os.environ.setdefault("TAGGER_SP_SPLIT_REFERENCE", "/Volumes/WDMac/smartpixels_scratch/two_layer_heads/split_reference_canon_v5.json")
assert os.environ["TAGGER_SP_COLLECTION"] == "prompt"
for p in (TWOLAYER / "src", TWOLAYER / "eval_refitq" / "tagger_sp", TWOLAYER / "eval_refitq" / "spixbits"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

CODE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("SHARED_NET_OUT", "/Volumes/WDMac/smartpixels_scratch/track_mva_shared_network"))
CACHE = OUT / "cache"
MODELS = OUT / "models"
LOGS = OUT / "logs"
TREES = Path("/Volumes/WDMac/smartpixels_scratch/standard_retrain")       # the tree study (read only)
FORBIDDEN = {"ttbar": (4, 6), "htt": (7, 8)}                               # never read
WINDOWS = ("prompt", "displaced")
HEADS = ("clean", "d0", "z0", "tanl", "rinv", "phi")
SENTINEL = -1.0e9


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def tree_modules():
    """The tree study's modules (imported lazily: they read the environment at import)."""
    import common as C                    # noqa: F401
    import joint_heads as J
    import standard_retrain as SR
    import standard_retrain_start as SRS
    import displacement as D
    assert J.head_list()[0][0] == "clean" and tuple(h for h, _, _ in J.head_list()) == HEADS
    return C, J, SR, SRS, D


# ------------------------------------------------------------------------------------------ the slim scenario load
# The columns the tree study's targets, windows, splits, bootstrap and start-radius loss read (truth only for those).
TARGET_KEYS = ("b_tp_pt", "b_genuine", "t_n_it_wrong_ot", "r_d0", "b_tp_d0", "r_z0", "b_tp_z0", "b_tp_charge",
               "r_rInv", "b_tp_tanL", "r_tanL", "r_phi", "b_tp_phi0", "b_pt", "b_eta", "_test", "_val", "_key")


def load_slim(mask, variants=("none", "alpha", "beta", "alpha_beta"), extras=False):
    """standard_retrain.load + standard_retrain_start.load, one file at a time (the same files, joins and checks), keeping
    only: the final-list inputs per angle variant (standard_retrain.new_features(..., final=True)), the d0 pair the
    start-radius MVA reads today (|d0|, |d0| / sigma(d0)), the target columns and the start-radius target columns."""
    import build as BD
    C, J, SR, SRS, D = tree_modules()
    C.OUT = str(SR.cache_root(mask))
    man = json.load(open(C.manifest_path(mask)))
    parts = []
    for si, s in enumerate(man["samples"]):
        fs = [(n, p) for s2, n, p in man["files"] if s2 == s and n in SR.FILES[s]]
        assert sorted(n for n, _ in fs) == sorted(SR.FILES[s]), (mask, s, fs)
        assert not any(n in FORBIDDEN[s] for n, _ in fs)
        tpath = {n: os.path.join(C.cache_dir("tracks"), C.tag(s, mask, n) + ".npz") for n, _ in fs}
        evids = {n: np.load(tpath[n])["evid"] for n, _ in fs}
        test = C.split_table(s, evids)
        val = C.val_table(s, evids, test)
        for n, p in fs:
            T, ntrk, evid = BD.load_tracks(tpath[n])
            assert np.array_equal(evid, evids[n])
            ex = J.extra_path(s, mask, n)
            assert os.path.exists(ex), ex                   # never (re)built here
            T.update(dict(np.load(ex)))
            ent = np.repeat(np.arange(len(ntrk)), ntrk)
            T["_test"], T["_val"] = test[n][ent], val[n][ent]
            T["_key"] = C.event_key(si, n, evid[ent])
            fname = f"{mask}_f{n + (100 if s == 'htt' else 0):03d}.npz"
            N = dict(np.load(SR.INPUTS / fname))
            trk = np.arange(len(ent)) - np.repeat(np.cumsum(ntrk) - ntrk, ntrk)
            ok = (len(N["run"]) == len(ent) and np.array_equal(N["run"], evid[ent, 0]) and np.array_equal(N["lumi"], evid[ent, 1])
                  and np.array_equal(N["event"], evid[ent, 2]) and np.array_equal(N["track"], trk)
                  and np.array_equal(N["nano_d0"].astype(np.float32), T["r_d0"].astype(np.float32)))
            if not ok:
                raise RuntimeError(f"{mask} {s} {n}: the new inputs are not aligned with the track cache")
            fc = SR.FINALCOV / fname
            assert fc.exists(), fc
            Fc = np.load(fc)
            if not np.array_equal(Fc["d0"].astype(np.float32), T["r_d0"].astype(np.float32)):
                raise RuntimeError(f"{mask} {s} {n}: the final covariance is not aligned with the track cache")
            T["n_final_var"] = Fc["var"]
            for k in ("ps_cross", "ps_att", "ps_schi2", "tot", "lnsv_dim", "replay_d0", "replay_refit", "replay_natt",
                      "nano_natt", "nano_refit", "nano_link", "nano_ncross", "nano_nacc", "nano_ncross_tot"):
                T["n_" + k] = N[k]
            # the start-radius MVA's columns (standard_retrain_start.load)
            tag = C.tag(s, mask, n)
            E = dict(np.load(SRS.spix_root(mask) / "displacement_heads" / "prompt" / "cache" / f"{tag}.npz"))
            St = dict(np.load(SRS.spix_root(mask) / "start_radius" / "prompt" / "cache" / f"{tag}.npz"))
            if not np.array_equal(E["pt"], T["b_pt"].astype(E["pt"].dtype)):
                raise RuntimeError(f"{mask} {s} {n}: the start-radius truth is not aligned with the track cache")
            out = {k: np.asarray(T[k]) for k in TARGET_KEYS}
            for v in variants:
                X, names = SR.new_features(T, v, final=True)
                out[f"X_{v}"] = X
                out[f"names_{v}"] = np.array(names)
            d0 = np.abs(T["r_d0"])
            out["x_absd0"] = d0
            out["x_sig"] = d0 / np.maximum(E["sig_d0"], 1e-6)
            out["x_r_prod"] = E["r_prod"].astype(np.float64)
            out["x_k0s"] = E["k0s"]
            out["x_radii"] = St["radii"].astype(np.float64)
            out["refit_performed"] = np.asarray(T["n_nano_refit"], bool)
            if extras:                  # the start-radius MVA's former inputs (its trees as a teacher): the 38, the slots
                out["X38"] = J.features(T, "refit").astype(np.float32)
                out["slots"] = St["slots"].astype(np.float32)
            parts.append(out)
            del T, N, E, St
    keys = [k for k in parts[0] if not k.startswith("names_")]
    T = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    for v in variants:
        assert all(np.array_equal(p[f"names_{v}"], parts[0][f"names_{v}"]) for p in parts)
        T[f"names_{v}"] = parts[0][f"names_{v}"]
    T["x_t"] = np.log(np.maximum(T["x_r_prod"], D.R_FLOOR))
    T["x_R"] = D.start_thresholds(T["x_radii"], mask)
    T["x_r1"] = np.where(np.isfinite(T["x_radii"][:, 0]), T["x_radii"][:, 0], np.nan)
    T["_mask"] = mask
    return T


def cache_path(mask):
    return CACHE / f"{mask}.npz"


def load_cache(mask, variant="alpha_beta", keep_all_variants=False):
    """The slim cache of one scenario (build_cache.py), as the dict the tree study's functions read."""
    d = np.load(cache_path(mask), allow_pickle=False)
    T = {}
    for k in d.files:
        if k.startswith("X_") and not keep_all_variants and k != f"X_{variant}":
            continue
        T[k] = d[k]
    T["_mask"] = mask
    for k in ("_test", "_val", "x_k0s", "refit_performed"):
        T[k] = T[k].astype(bool)
    return T


def truth_screen(names):
    """No input name may look like truth (the tree study's own screen, repeated on every input list used here)."""
    bad = [x for x in names if any(t in str(x).lower() for t in ("tp_", "truth", "gen", "match", "genuine", "r_prod"))]
    assert not bad, f"truth-like input names: {bad}"
