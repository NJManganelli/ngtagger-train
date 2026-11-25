"""Can the pileup interaction of a track be recovered without the tracking-particle table (slim tier)?

On a study-tier file, group the matched prompt OT tracks by their particle's stored production vertex z (the tp_vz copy
on the track table, also present in the slim tier) and compare with the true interaction index (L1TTP_evt). Primaries
of one interaction share their production vertex exactly; secondaries do not.

usage: python interaction_grouping.py <study-tier file> [<slim-tier file>]
"""
import json
import sys

import awkward as ak
import numpy as np
import uproot

fn = sys.argv[1]
t = uproot.open(fn)["Events"]
A = t.arrays(["L1TTrack_tpIdx", "L1TTrack_tp_vz", "L1TTrack_tp_vx", "L1TTrack_tp_vy", "L1TTP_evt", "L1TTP_bx"],
             library="ak")
pure, n_trk_groups, n_true_inter, n_prim, n_all, n_split = 0, 0, 0, 0, 0, 0
for i in range(len(A)):
    a = A[i]
    tpi = ak.to_numpy(a["L1TTrack_tpIdx"]).astype(np.int64)
    ok = tpi >= 0
    vz = ak.to_numpy(a["L1TTrack_tp_vz"])[ok]
    r = np.hypot(ak.to_numpy(a["L1TTrack_tp_vx"])[ok], ak.to_numpy(a["L1TTrack_tp_vy"])[ok])
    evt = ak.to_numpy(a["L1TTP_evt"]).astype(np.int64)[tpi[ok]]
    n_all += ok.sum()
    prim = r < 0.05  # production radius below 0.5 mm: primaries (and very short-lived decays)
    n_prim += prim.sum()
    # group primaries by exact vz
    u, inv = np.unique(vz[prim], return_inverse=True)
    n_trk_groups += len(u)
    n_true_inter += len(np.unique(evt[prim]))
    for g in range(len(u)):
        e = evt[prim][inv == g]
        pure += np.bincount(e).max()
    # interactions split over several vz groups
    for e in np.unique(evt[prim]):
        n_split += len(np.unique(vz[prim][evt[prim] == e])) > 1
res = {"file": fn, "matched_tracks": int(n_all), "primary_share": float(n_prim / n_all),
       "vz_groups": int(n_trk_groups), "true_interactions_with_primary_tracks": int(n_true_inter),
       "track_purity_of_vz_groups": float(pure / n_prim), "interactions_split_over_groups": int(n_split)}
print(json.dumps(res, indent=1))
if len(sys.argv) > 2:
    s = uproot.open(sys.argv[2])["Events"]
    B = s.arrays(["L1TTrack_tpIdx", "L1TTrack_tp_vz", "L1TTrack_tpFromHardInteraction"], library="ak")
    ng = []
    for i in range(len(B)):
        ok = ak.to_numpy(B[i]["L1TTrack_tpIdx"]) >= 0
        ng.append(len(np.unique(ak.to_numpy(B[i]["L1TTrack_tp_vz"])[ok])))
    print("slim tier: distinct tp_vz among matched tracks per event, mean", float(np.mean(ng)))
