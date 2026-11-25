"""LEGACY (2026-09-28): built for cnn_nano_v2, whose angles come from the REJECTED factorised CNN (and its sign-fold treatment); kept only to reproduce the interim CNN-era results. Not repointed to the emu nanos: redo study 20 / the refit calibration on the emulator nanos with run_study20.sh after the user's sign-off.

Shared loader for the CNN-nano calibration records (extract_cnn.py output).

Concatenates the per-file npz with GLOBAL track/event ids (the per-file extract restarts them),
keeps the file number (f01/f02 hold the CNN training events), sets refit_calibration_fit.IT_R,
and adds the truth-consistency labels used throughout:

  primary     the target-TP cluster nearest the true crossing on that (track, layer)
              (refit_calibration_fit.primary_mask, as for v3)
  consistent  the TP production helix passes within 1 cm of the cluster (the cluster-CNN
              study's criterion: beyond it the cluster is a delta ray / looper pass whose
              tpLocalCot* is not its direction)
  clean       primary & consistent
"""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import refit_calibration_fit as F   # noqa: E402

NPZ = "/Volumes/WDMac/smartpixels_scratch/refit_cal_cnn/calib_perfect_cnn_f{:02d}.npz"
NANO = "/Volumes/WDMac/smartpixels_scratch/cnn_nano_v2/itot_cnn_f{:02d}_100ev.root"
TRAIN_FILES = (1, 2)            # cluster-CNN training events (in-sample)
CLEAN_FILES = tuple(range(3, 11))
CONSISTENT_CM = 1.0


def file_counts(i):
    """(events, L1TTrack rows) of nano file i: the extract's track index is a row of the
    file's flattened L1TTrack table, so global ids offset by the file's full track count."""
    import uproot
    with uproot.open(NANO.format(i)) as f:
        n = f["Events"]["nL1TTrack"].array(library="np")
    return len(n), int(n.sum())


def load(files=range(1, 11)):
    """Global 'track' = row in the concatenation (in the given file order) of the files'
    L1TTrack tables; 'track_local' = row within its own file."""
    parts, toff, eoff = [], 0, 0
    for i in files:
        d = dict(np.load(NPZ.format(i)))
        n = len(d["layer"])
        d["file"] = np.full(n, i, np.int8)
        d["track_local"] = d["track"].copy()
        d["track"] = d["track"] + toff
        d["event"] = d["event"] + eoff
        ne, nt = file_counts(i)
        toff += nt
        eoff += ne
        parts.append(d)
    D = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    F.IT_R = {L: float(np.median(D["r_mod"][D["layer"] == L])) for L in (1, 2, 3, 4)}
    D["primary"] = F.primary_mask(D)
    dh = np.hypot(D["meas"][:, 0] - D["truth"][:, 0], D["meas"][:, 1] - D["truth"][:, 1])
    D["dhelix_cm"] = dh
    D["consistent"] = dh < CONSISTENT_CM
    D["clean"] = D["primary"] & D["consistent"]
    return D


def rs(x):
    """(MAD-sigma, RMS, n) about the median."""
    return F.rs(np.asarray(x, np.float64))
