"""Study 20 with a SIGN-FOLDED CNN angle measurement (calibrated model only) -- a research option
the v3 calibration file format cannot express, run WITHOUT editing any existing module: this
wrapper patches ot_refit_projection in memory, then runs the omnibus main() with the given argv.

Why: the CNN angle sign is unreliable (IL1 alpha and beta at chance, 3D sensor; IL2-4 beta
mirrored for 6-10% of clusters at |cotBeta| > 0.6, 8-19 sigma away), while the track PREDICTS the
sign essentially exactly (its angle error is ~0.001-0.004 against a LUT sigma >= 0.05). So the
measurement is taken as m' = sign(prediction) * |m| -- the CNN's magnitude, the track's sign --
with sigma = the folded residual's width per layer x |cot| (angle_fold_v4_cnn.json, MAD of
sign(true)|m| - true on clean targets; override with env ANGLE_FOLD_JSON). Applied identically in the ranking (the candidate's
angle residual) and in the Kalman update. The sign stops being a discriminant (as for the discs,
user decision 7: the sign is not meant to be a discriminating feature).

The study rows' dcotA/dcotB (plots) stay UNFOLDED. Only calibrated runs are folded.
usage: omnibus_signfold.py <omnibus args...>   (must include --refit-calibration)
"""
import json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
COMB = HERE.parents[1]
sys.path.insert(0, str(COMB))
import ot_refit_projection as RPJ   # noqa: E402

import os
FS = json.load(open(os.environ.get("ANGLE_FOLD_JSON", HERE / "angle_fold_v4_cnn.json")))
TAB = {2: np.asarray(FS["alpha"]), 3: np.asarray(FS["beta"])}
EDG = {2: np.asarray(FS["edges_alpha"]), 3: np.asarray(FS["edges_beta"])}


def _fold_sigma(k, layer, cot_pred):
    b = np.clip(np.searchsorted(EDG[k], np.abs(cot_pred), side="right") - 1, 0, len(EDG[k]) - 2)
    return TAB[k][np.clip(np.asarray(layer, int), 1, 4) - 1, b]


_orig_candidates = RPJ._candidates


def _candidates_fold(ev, K, use_angles, cal=None):
    c = _orig_candidates(ev, K, use_angles, cal)
    if cal is None:
        return c
    L = int(ev["proj"]["layer"][0])
    for k, d, p, s, h in ((2, "dcA", "cotA_pred", "sigA", "hasA"), (3, "dcB", "cotB_pred", "sigB", "hasB")):
        m = c[d] + c[p]
        c[d] = np.where(c[h], np.sign(c[p]) * np.abs(m) - c[p], np.nan)
        c[s] = _fold_sigma(k, np.full(len(m), L), c[p])
    c["_fold"] = np.ones(len(c["t"]), bool)       # an array: choose() slices every entry
    return c


def _update_on_fold(a, C, sel_c, c, ev, K, geo, state, L):
    """ot_refit_projection.update_on with the angle measurement folded to the predicted sign."""
    if "_fold" not in c:
        return _orig_update_on(a, C, sel_c, c, ev, K, geo, state, L)
    if not len(sel_c):
        return 0
    t = c["t"][sel_c]
    p = c["pair"][sel_c]
    pj, pm = ev["pj"], ev["pm"]
    h0 = np.stack([pj["u"][p], pj["v"][p], pj["cotA"][p], pj["cotB"][p]], 1)
    ok = (np.abs(h0[:, 2]) <= RPJ.PRED_ANGLE_MAX_ABS) & (np.abs(h0[:, 3]) <= RPJ.PRED_ANGLE_MAX_ABS)
    t, p, h0, sel_c = t[ok], p[ok], h0[ok], sel_c[ok]
    ci = c["ci"][sel_c]
    meas = np.stack([K["localX"][ci], K["localY"][ci], K["localCotAlpha"][ci], K["localCotBeta"][ci]], 1).astype(np.float64)
    meas[:, 2] = np.sign(h0[:, 2]) * np.abs(meas[:, 2])
    meas[:, 3] = np.sign(h0[:, 3]) * np.abs(meas[:, 3])
    sig = np.stack([c["sigX"][sel_c], c["sigY"][sel_c], c["sigA"][sel_c], c["sigB"][sel_c]], 1)
    gated = RPJ.kalman_update(a, C, t, pj["J"][p], h0, meas, sig, c["use_dim"][sel_c])
    g = geo["origin"][pm[p]] + pj["u"][p][:, None] * geo["ex"][pm[p]] + pj["v"][p][:, None] * geo["ey"][pm[p]]
    state["prevR"][t] = np.hypot(g[:, 0], g[:, 1])
    state["nUpd"][t] += 1
    state["prevL"][t] = L
    return gated


_orig_update_on = RPJ.update_on
RPJ._candidates = _candidates_fold
RPJ.update_on = _update_on_fold

if __name__ == "__main__":
    assert "--refit-calibration" in sys.argv, "sign folding applies to the calibrated model only"
    sys.argv = [str(COMB / "spix_combinatorics_omnibus.py")] + sys.argv[1:]
    sys.path.insert(0, str(COMB))
    import spix_combinatorics_omnibus as OMNI
    OMNI.main()
