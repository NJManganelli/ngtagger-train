"""Parity of the CMSSW track heads of a tagger-tier file against the trained boosters, on that file's own tracks
(doc-archive/two-layer-track-heads/README.md): the features are recomputed from the file's stored columns as in
training (joint_heads.features, the -999 rule), each window's booster gives the margins, and they are compared with the
file's head columns (the clean head as P(clean)). Expected: equal to float rounding, except tracks with a feature within
the nano's 12-bit rounding of a split threshold (heads_cmssw/SPEC.md section 5).

  PYTHONPATH=src python twolayer_parity.py --nano <tagger tier> --mask IIAA --fits <joint_heads/fits root> [--out o.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import joint_heads as J  # noqa: E402

HEADS = ("clean", "d0", "z0", "tanl", "rinv", "phi")


def main():
    import xgboost as xgb

    from ngtagger.train import trackmva as tm
    ap = argparse.ArgumentParser()
    ap.add_argument("--nano", required=True)
    ap.add_argument("--mask", required=True)
    ap.add_argument("--fits", required=True, help="the folder holding <mask>/<window>/ref_0.json")
    ap.add_argument("--prefix", default="head_")
    ap.add_argument("--out")
    a = ap.parse_args()
    t = uproot.open(a.nano)["Events"]
    tm.refuse_truth_inputs(t, C.FAMILY, "")
    br = tm.nano_branches(t.keys(), C.FAMILY, "", with_truth=False, with_event_id=True)
    A = t.arrays(br)
    T, ntrk = tm.tracks_from_batch(A, C.FAMILY, "", with_truth=False)
    X = J.features(T, "refit")
    got = np.column_stack([ak.to_numpy(ak.flatten(t[f"{C.TRACK_TABLE}_{a.prefix}{h}"].array())).astype(np.float64)
                           for h in HEADS])
    want = np.full_like(got, np.nan)
    for w, m in tm.windows(T, "refit").items():
        b = xgb.Booster()
        b.load_model(os.path.join(a.fits, a.mask, w, "ref_0.json"))
        if m.any():
            want[m] = b.predict(xgb.DMatrix(X[m]), output_margin=True)
    want[:, 0] = 1 / (1 + np.exp(-want[:, 0]))                        # the clean head is stored as P(clean)
    d = np.abs(got - want)
    res = {"nano": a.nano, "mask": a.mask, "tracks": int(len(X)), "events": int(len(ntrk)),
           "max_abs_diff (clean: P, others: margin)": dict(zip(HEADS, d.max(0).tolist())),
           "tracks_beyond_1e-4": dict(zip(HEADS, (d > 1e-4).sum(0).tolist())),
           "tracks_beyond_1e-2": dict(zip(HEADS, (d > 1e-2).sum(0).tolist()))}
    print(json.dumps(res, indent=1))
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
