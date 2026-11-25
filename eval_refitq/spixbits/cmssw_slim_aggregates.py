"""PLAN.md section 4, head level, slim aggregates (M): the ten aggregate columns of each slim set (job with
@SPQuantTrackSetsSlim) against ngtagger trackmva.hit_aggregates and the left-to-right float32 sum of the three chi2
increments, on the refit-hit table of the @SPQuantTrackSetsFull job of the same events: 100 % identical in float32.
  python cmssw_slim_aggregates.py <slim study nano> <full study nano>
"""
import argparse
import json
import sys

import awkward as ak
import numpy as np
import uproot
from ngtagger.train import trackmva as TM

Q = ("Truncfloat", "Trunc4744", "Trunc4444")
AGG = {"spixHitNAngle": "h_nangle", "spixHitChi2AnglePerCl": "h_chi2_angle_per_cl",
       "spixHitChi2PosPerHit": "h_chi2_pos_per_hit", "spixHitMeanWindowMult": "h_mean_wmult",
       "spixHitMaxAnglePull": "h_max_angle_pull", "spixHitSecondAnglePull": "h_second_angle_pull",
       "spixHitMaxPosPull": "h_max_pos_pull"}
TOT = {"spixChi2IncXTotHitSum": "chi2IncX", "spixChi2IncYTotHitSum": "chi2IncY",
       "spixChi2IncAlphaTotHitSum": "chi2IncAlpha"}
HIT = ("trackIdx", "hitAccepted", "hasAlpha", "chi2IncX", "chi2IncY", "chi2IncAlpha", "windowMult", "pullX", "pullY",
       "pullAlpha")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slim")
    ap.add_argument("full")
    a = ap.parse_args()
    ts, tf = uproot.open(a.slim)["Events"], uproot.open(a.full)["Events"]
    es, ef = (np.column_stack([t[k].array(library="np") for k in ("run", "luminosityBlock", "event")]) for t in (ts, tf))
    # pair the events by (run, lumi, event): multithreaded jobs write them in different orders
    where = {tuple(k): i for i, k in enumerate(ef.tolist())}
    assert len(es) == len(ef) == len(where) and all(tuple(k) in where for k in es.tolist()), \
        "the two jobs hold different events"
    perm = np.array([where[tuple(k)] for k in es.tolist()])
    res, ok = {}, True
    for q in Q:
        name, hname = f"L1TSmartPixelsTrack{q}", f"L1TSmartPixelsRefitHit{q}"
        S = ts.arrays([f"{name}_{c}" for c in list(AGG) + list(TOT)] + [f"{name}_pt"])
        H = tf.arrays([f"{hname}_{c}" for c in HIT])[perm]
        ntrk = ak.to_numpy(ak.num(S[f"{name}_pt"]))
        assert np.array_equal(ntrk, ak.to_numpy(tf[f"n{name}"].array())[perm]), f"{q}: track counts differ between the jobs"
        off = np.concatenate([[0], np.cumsum(ntrk)])[:-1]
        nh = ak.to_numpy(ak.num(H[f"{hname}_trackIdx"]))
        hits = {c: ak.to_numpy(ak.flatten(H[f"{hname}_{c}"])) for c in HIT if c != "trackIdx"}
        g = ak.to_numpy(ak.flatten(H[f"{hname}_trackIdx"])).astype(np.int64) + np.repeat(off, nh)
        # in float64, as trackmva.tracks_from_batch reads the hit columns
        want = TM.hit_aggregates({c: v.astype(np.float64) for c, v in hits.items()}, g, int(ntrk.sum()))
        # the hitsum totals: float32, left to right in the hit table's (visit) order
        acc = hits["hitAccepted"] > 0
        for col, c in TOT.items():
            tot = np.zeros(int(ntrk.sum()), np.float32)
            for i in np.flatnonzero(acc):
                tot[g[i]] = np.float32(tot[g[i]] + hits[c][i])
            want[col] = tot
        r = {}
        for col in list(AGG) + list(TOT):
            got = ak.to_numpy(ak.flatten(S[f"{name}_{col}"])).astype(np.float32)
            w = np.asarray(want[AGG.get(col, col)]).astype(np.float32)
            bad = np.flatnonzero(got != w)
            r[col] = {"tracks": int(len(got)), "differing": int(len(bad)),
                      "examples": [{"track": int(i), "slim": float(got[i]), "python": float(w[i])} for i in bad[:5]]}
            ok &= not len(bad)
        res[q] = r
    res["verdict"] = "PASS (100 % identical in float32)" if ok else "FAIL"
    print(json.dumps(res, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
