"""Matched-track counts in the slim tagger tier (SD card, read-only; no L1TTP there, so no efficiency denominators).

Per detector scenario: prompt (L1TTrack) and extended (L1TExtTrack) tracks with a matched particle, split by particle
type, pT, |eta|, production radius (from the track's tp_vx / tp_vy copies), hard interaction vs pileup.
Output: stats/slim_counts.json.
"""
import glob
import json
import os
import sys
from collections import defaultdict

import numpy as np
import uproot

D = "/Volumes/NJM256GBSD/smartpixels/slimtaggertier/RelValTTbar_14TeV"
HERE = os.path.dirname(os.path.abspath(__file__))
R_BINS = [0, 0.05, 0.5, 2, 5, 10, 20, 40, 1e9]


def main(dets):
    out = {}
    for det in dets:
        files = sorted(glob.glob(f"{D}/*SP{det}_*/*/0000/*.root"))
        acc = defaultdict(int)
        nev = 0
        for fn in files:
            try:
                t = uproot.open(fn)["Events"]
            except Exception as e:  # unreadable file: skip, count it
                acc["unreadable_files"] += 1
                print("skip", fn, e)
                continue
            nev += t.num_entries
            for tab in ("L1TTrack", "L1TExtTrack"):
                a = t.arrays([f"{tab}_tpIdx", f"{tab}_tp_pt", f"{tab}_tp_eta", f"{tab}_tp_vx", f"{tab}_tp_vy",
                              f"{tab}_tpPdgId", f"{tab}_tpFromHardInteraction"], library="np")
                ti = np.concatenate(a[f"{tab}_tpIdx"])
                pt = np.concatenate(a[f"{tab}_tp_pt"])
                eta = np.abs(np.concatenate(a[f"{tab}_tp_eta"]))
                r = np.hypot(np.concatenate(a[f"{tab}_tp_vx"]), np.concatenate(a[f"{tab}_tp_vy"]))
                pdg = np.abs(np.concatenate(a[f"{tab}_tpPdgId"]))
                hard = np.concatenate(a[f"{tab}_tpFromHardInteraction"]).astype(bool)
                acc[f"{tab}: tracks"] += len(ti)
                m = (ti >= 0) & (pt > 2) & (eta < 2.4)
                acc[f"{tab}: matched, particle pT>2 |eta|<2.4"] += int(m.sum())
                acc[f"{tab}: matched, hard interaction"] += int((m & hard).sum())
                for v, nme in ((211, "pion"), (321, "kaon"), (2212, "proton"), (11, "electron"), (13, "muon")):
                    acc[f"{tab}: matched {nme}"] += int((m & (pdg == v)).sum())
                    if nme in ("pion", "muon"):
                        acc[f"{tab}: matched {nme}, hard interaction"] += int((m & (pdg == v) & hard).sum())
                for lo, hi in zip(R_BINS[:-1], R_BINS[1:]):
                    acc[f"{tab}: matched, r_prod {lo}-{hi if hi < 1e8 else 'inf'} cm"] += int(
                        (m & (r >= lo) & (r < hi)).sum())
                    acc[f"{tab}: matched pion, r_prod {lo}-{hi if hi < 1e8 else 'inf'} cm"] += int(
                        (m & (r >= lo) & (r < hi) & (pdg == 211)).sum())
        out[det] = {"files": len(files), "events": nev, **acc}
        print(det, nev, "events", flush=True)
    os.makedirs(os.path.join(HERE, "stats"), exist_ok=True)
    with open(os.path.join(HERE, "stats", "slim_counts.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:] or ["AAAA", "IIII"])
