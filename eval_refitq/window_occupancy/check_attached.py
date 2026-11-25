"""How "attached" is established per track, checked on a sample (doc-archive/track-mvas-unattached-clusters/PLAN.md).

Attached = the clusters the refit accepted into its Kalman fit, read from the refit's own record in the study tier:
  A: the link table <Track>Cluster (trackIdx, clusterIdx), "the hits accepted into the refit";
  B: the per-crossing record <Track>RefitHit rows with hitAccepted = 1, their selClusterIdx (exact link to the cluster row).
Checked per event: A == B as sets of (track, cluster); per track, |A| == spixNAcceptedHits and the surfaces of A ==
spixLayerHitMask; the cluster's surface == the crossing's layer. Reported: selected-but-rejected hits, accepted clusters
outside the crossing's nearest module, clusters attached to two or more tracks. No truth column is read.

  python -I check_attached.py FILE ... > out.json
"""
import json
import sys

import awkward as ak
import numpy as np
import uproot

COLL = {"prompt": "L1TSmartPixels", "extended": "L1TSmartPixelsExt"}
BIT = {1: 0, 2: 1, 3: 2, 4: 3, 11: 4, 12: 5, 13: 6, 14: 7}


def flat(a):
    """Flattened values and their event index."""
    return ak.to_numpy(ak.flatten(a)), np.repeat(np.arange(len(a)), ak.to_numpy(ak.num(a)))


def check(path, coll):
    p = COLL[coll]
    t = uproot.open(path)["Events"]
    br = [f"{p}TrackCluster_trackIdx", f"{p}TrackCluster_clusterIdx", f"{p}RefitHit_trackIdx", f"{p}RefitHit_selClusterIdx",
          f"{p}RefitHit_hitAccepted", f"{p}RefitHit_layer", f"{p}RefitHit_detId", f"{p}Track_spixNAcceptedHits",
          f"{p}Track_spixLayerHitMask", f"{p}Track_spixNCrossings", "L1TSmartPixelsCluster_surface", "L1TSmartPixelsCluster_detId"]
    A = t.arrays(br)
    ne = len(A)
    nt = ak.to_numpy(ak.num(A[f"{p}Track_spixNAcceptedHits"]))
    nc = ak.to_numpy(ak.num(A["L1TSmartPixelsCluster_surface"]))
    toff, coff = np.concatenate([[0], np.cumsum(nt)[:-1]]), np.concatenate([[0], np.cumsum(nc)[:-1]])
    lt, et = flat(A[f"{p}TrackCluster_trackIdx"])
    lc, _ = flat(A[f"{p}TrackCluster_clusterIdx"])
    ht, eh = flat(A[f"{p}RefitHit_trackIdx"])
    hc, _ = flat(A[f"{p}RefitHit_selClusterIdx"])
    ha, _ = flat(A[f"{p}RefitHit_hitAccepted"])
    hl, _ = flat(A[f"{p}RefitHit_layer"])
    hd, _ = flat(A[f"{p}RefitHit_detId"])
    csurf, cdet = ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_surface"])), ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_detId"]))
    gtrk = lambda e, i: toff[e] + i.astype(np.int64)                                     # noqa: E731
    gcl = lambda e, i: coff[e] + i.astype(np.int64)                                       # noqa: E731
    a_set = set(zip(gtrk(et, lt).tolist(), gcl(et, lc).tolist()))
    acc = (ha.astype(bool)) & (hc >= 0)
    b_set = set(zip(gtrk(eh[acc], ht[acc]).tolist(), gcl(eh[acc], hc[acc]).tolist()))
    ntr = int(nt.sum())
    # per track: count and surface mask of the link table's clusters
    ga = gtrk(et, lt)
    cnt = np.bincount(ga, minlength=ntr)
    mask = np.zeros(ntr, np.int64)
    np.bitwise_or.at(mask, ga, np.left_shift(1, np.vectorize(BIT.get)(csurf[gcl(et, lc)])) if len(ga) else 0)
    nacc = ak.to_numpy(ak.flatten(A[f"{p}Track_spixNAcceptedHits"])).astype(np.int64)
    lmask = ak.to_numpy(ak.flatten(A[f"{p}Track_spixLayerHitMask"])).astype(np.int64)
    ncross = ak.to_numpy(ak.flatten(A[f"{p}Track_spixNCrossings"])).astype(np.int64)
    rows_per_track = np.bincount(gtrk(eh, ht), minlength=ntr)
    sel = hc >= 0
    gsel = gcl(eh[sel], hc[sel])
    shared = np.bincount(gcl(et, lc), minlength=int(nc.sum()))
    return {"file": path, "collection": coll, "events": ne, "tracks": ntr, "crossing_records": int(len(ht)),
            "attached_link_table": len(a_set), "attached_crossing_record": len(b_set),
            "link_minus_record": len(a_set - b_set), "record_minus_link": len(b_set - a_set),
            "tracks_count_mismatch": int((cnt != nacc).sum()), "tracks_mask_mismatch": int((mask != lmask).sum()),
            "tracks_crossings_mismatch": int((rows_per_track != ncross).sum()),
            "crossings_with_a_selected_cluster": int(sel.sum()), "selected_not_accepted": int((sel & ~ha.astype(bool)).sum()),
            "selected_surface_ne_crossing_layer": int((csurf[gsel] != hl[sel]).sum()),
            "selected_outside_crossing_module": int((cdet[gsel] != hd[sel]).sum()),
            "clusters_attached_to_2plus_tracks": int((shared >= 2).sum()),
            "attached_per_track_mean": float(cnt.mean()) if ntr else 0.0}


if __name__ == "__main__":
    out = [check(f, c) for f in sys.argv[1:] for c in ("prompt", "extended")]
    json.dump(out, sys.stdout, indent=1)
