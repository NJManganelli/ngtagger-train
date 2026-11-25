"""Check of an angle scenario's step-1 candidates against the reference's, TRAINING file TTbar 1, own candidates only
(truth as a label): the angle inputs that should be unchanged, close, or removed.
  python -B scenarios/probe_cands.py <scenario folder name>"""
import json
import sys

import numpy as np

R = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios"
ref = np.load(f"{R}/BRGBL_AAAA_both-angles_notruncfloat/tables/cand_ttbar_f01.npz")
sc = np.load(f"{R}/{sys.argv[1]}/tables/cand_ttbar_f01.npz")
out = {"same_candidates": bool(len(ref["trk"]) == len(sc["trk"]) and np.array_equal(ref["trk"], sc["trk"]) and np.array_equal(ref["sidx"], sc["sidx"]))}
if out["same_candidates"]:
    own = ref["own"]
    for nm, m in (("barrel", own & (ref["sidx"] < 4)), ("disc", own & (ref["sidx"] >= 4))):
        for j, f in ((2, "dct"), (3, "dph")):
            a, b = ref["feat"][m, j].astype(np.float64), sc["feat"][m, j].astype(np.float64)
            d = b - a
            out[f"{nm} {f}"] = {"n": int(m.sum()), "nan_share": float(np.isnan(b).mean()),
                                "abs_diff_q50_q90_q99": [float(x) for x in np.nanquantile(np.abs(d), [0.5, 0.9, 0.99])] if np.isfinite(d).any() else None,
                                "ref_core": float(np.nanquantile(np.abs(a), 0.68))}
else:
    out["n_ref"], out["n_scen"] = int(len(ref["trk"])), int(len(sc["trk"]))
    for nm, Z in (("ref", ref), ("scen", sc)):
        own = Z["own"]
        for j, f in ((2, "dct"), (3, "dph")):
            out[f"{nm} own {f} |x| q68"] = float(np.nanquantile(np.abs(Z["feat"][own, j]), 0.68)) if np.isfinite(Z["feat"][own, j]).any() else None
        out[f"{nm} own candidates"] = int(own.sum())
print(json.dumps(out, indent=1))
