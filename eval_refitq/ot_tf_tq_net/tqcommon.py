"""Shared definitions of the TrackQuality-network study (network_OT and clean trees_OT on L1TTrack).

Plan: ~/smartpixels/doc-archive/ot-track-finding-br-gbl/track-quality-network/PLAN.md.

File guard (copied from scratch_local/ot_tf_brgbl/otcommon.py): TTbar 4 and 6 and H->tautau 7 and 8 are never opened.
Truth columns are read into a separate truth array only (labels, targets, loss weights, evaluation); every model input
name is screened by `refuse_truth_inputs`, and every nano column feeding an input by its title (`screen_titles`).
"""
from __future__ import annotations

import os
import re
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V5 = "/Volumes/WDMac/smartpixels_scratch/canon_v5"
# study parameters (defaults = the finished _OT study; the _OTBRGBL study sets TQ_OUT=out_OTBRGBL, TQ_FEAT, TQ_TAG)
OUT = os.path.join(HERE, os.environ.get("TQ_OUT", "out"))
FEAT = os.environ.get("TQ_FEAT", "features_OT.npz")
TAG = os.environ.get("TQ_TAG", "OT")            # the model-name postfix, e.g. "prompt_OTBRGBL"
LOGS = os.path.join(HERE, "logs")
DOC = os.path.expanduser("~/smartpixels/doc-archive/ot-track-finding-br-gbl/track-quality-network")
PY = "/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python"

CLOSED = {"ttbar": (4, 6), "htt": (7, 8)}
ROLES = {
    "train": [("ttbar", 1), ("ttbar", 2), ("ttbar", 3), ("ttbar", 5), ("ttbar", 7)],
    "val": [("ttbar", 8)],
    "test": [("ttbar", 9), ("ttbar", 10)],
    "test_htt": [("htt", f) for f in (1, 2, 3, 4, 5)],
}
ROLE_CODE = {"train": 0, "val": 1, "test": 2, "test_htt": 3}
ALL_FILES = [(r, s, f) for r in ROLES for s, f in ROLES[r]]


def nano_path(sample: str, fnum: int) -> str:
    """AAAA only. Refuses the closed files before any path is formed."""
    if fnum in CLOSED[sample]:
        raise ValueError(f"{sample} file {fnum} is closed for this study: never opened")
    if sample == "ttbar":
        if fnum not in (1, 2, 3, 5, 7, 8, 9, 10):
            raise ValueError(f"TTbar file {fnum} not allowed")
        return f"{V5}/spstudy_AAAA_f{fnum:02d}_100ev.root"
    if sample == "htt":
        if fnum not in (1, 2, 3, 4, 5):
            raise ValueError(f"H->tautau file {fnum} not allowed")
        return f"{V5}/htt/spstudy_AAAA_htt_f{fnum:02d}.root"
    raise ValueError(sample)


TRUTH_NAME = re.compile(r"(^|_)(tp|TP|gen|genuine|looselyGenuine|combinatoric|unknown|own|label|truth)", re.I)
TRUTH_TITLE = ("TRUTH-ONLY", "TrackingParticle", "TTTrackAssociationMap")


def refuse_truth_inputs(names):
    """Raise if any model-input name looks truth-derived (tp*, TP, gen*, genuine, label, own ...)."""
    bad = [n for n in names if TRUTH_NAME.search(str(n))]
    if bad:
        raise ValueError(f"truth-like model inputs refused: {bad}")
    return list(names)


def screen_titles(tree, branches):
    """Raise if any input-feeding nano branch has a title that marks truth."""
    bad = [b for b in branches if any(m in (tree[b].title or "") for m in TRUTH_TITLE)]
    if bad:
        raise ValueError(f"input-feeding branches with truth titles: {bad}")
    return True


# --- the 11 OT surfaces --------------------------------------------------------------------------------------
SURF = ("L1", "L2", "L3", "L4", "L5", "L6", "D1", "D2", "D3", "D4", "D5")
NSURF = 11
SEEDS = ("L1L2", "L2L3", "L3L4", "L5L6", "D1D2", "D3D4", "L1D1", "L2D1")


def surface_index(nano_layer):
    """Nano layer id (barrel 1-6, disc 11-15) -> 0..10."""
    L = np.asarray(nano_layer, np.int64)
    return np.where(L <= 6, L - 1, L - 5)


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def core(x):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    if len(x) < 20:
        return np.nan
    q = np.quantile(x, [0.16, 0.84])
    return float(q[1] - q[0]) / 2


def draws(ev, nboot=200, seed=7):
    """Event-bootstrap index sets: [identity] + nboot resamples of the events (ev: per-item event key)."""
    uev, inv = np.unique(ev, return_inverse=True)
    oix = np.argsort(inv, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(seed)
    return [np.arange(len(ev))] + [np.concatenate([oix[bounds[e]:bounds[e + 1]] for e in rng.integers(0, len(uev), len(uev))])
                                   for _ in range(nboot)]
