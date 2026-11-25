"""Refit hit choice on the same tracks (diagnostic for target 3): per surface, the share of ACCEPTED refit hits on
matched OT tracks whose selected cluster (selClusterIdx) belongs to the track's own particle (the cluster's TRUTH-ONLY
tpIdx, read as a label only). Output out/refit_hit_purity.json."""
import json
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

res = {}
for scen in C.SCENARIOS:
    acc_own = {s: [0, 0] for s in C.SURFACES}
    for sample, fnum in C.all_files():
        t = uproot.open(C.nano_path(sample, scen, fnum))["Events"]
        A = t.arrays(["L1TSmartPixelsRefitHit_" + c for c in ("trackIdx", "hitAccepted", "selClusterIdx", "layer")] +
                     ["L1TTrack_tpIdx", "L1TSmartPixelsCluster_tpIdx"])
        ti = A.L1TSmartPixelsRefitHit_trackIdx
        ttp = A.L1TTrack_tpIdx[ti]
        acc = A.L1TSmartPixelsRefitHit_hitAccepted > 0
        sc = A.L1TSmartPixelsRefitHit_selClusterIdx
        ctp = A.L1TSmartPixelsCluster_tpIdx[ak.where(sc >= 0, sc, 0)]
        own = (sc >= 0) & (ctp == ttp) & (ttp >= 0)
        lay = ak.to_numpy(ak.flatten(A.L1TSmartPixelsRefitHit_layer))
        a, o, m = (ak.to_numpy(ak.flatten(x)) for x in (acc, own, ttp >= 0))
        for s in C.SURFACES:
            k = (lay == s) & a & m
            acc_own[s][0] += int(k.sum())
            acc_own[s][1] += int((k & o).sum())
    res[scen] = {C.SURF_NAME[s]: {"accepted_hits_matched_tracks": v[0], "own_share": v[1] / max(v[0], 1)}
                 for s, v in acc_own.items()}
    print(scen, {k: round(v["own_share"], 3) for k, v in res[scen].items()})
json.dump(res, open(os.path.join(C.OUT, "refit_hit_purity.json"), "w"), indent=1)
