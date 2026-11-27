"""The 192-bit output word's layout (doc-archive/br-gbl/OUTPUT_FORMAT.md section 1, the 192 column) as a payload file,
added to the manifest.
  python -B export_word.py
The MVA fields take their ranges from the six-output network's 'output_ranges' (0.1 / 99.9 % of the training tracks);
the fit chi2 bins are not set yet (OUTPUT_FORMAT.md: "bins to be set on the chain's chi2") and are marked TEST.
The set number has two reserved codes (review of the CMSSW port, Material 6): all ones for a track without a fit, all
ones - 1 for a fitted track whose set has no number below that code (a set made on the fly included). Its width is a
setting of the CMSSW producers (setNumberBits, default 16, which numbers every reachable set of brgbl_v1); the width
written here is that default, and the reserved field takes what the others leave of 192.
"""
from __future__ import annotations

import hashlib
import json
import math
import os

OUT = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1"
NAME = "common_word192.json"

FIELDS = [
    {"name": "valid", "bits": 1, "kind": "flag"},
    {"name": "rInv", "bits": 15, "kind": "signed", "range": 0.0072},
    {"name": "phi0", "bits": 14, "kind": "signed", "range": math.pi / 4, "note": "local to the OT track's phi sector"},
    {"name": "tanL", "bits": 17, "kind": "signed", "range": 8.0},
    {"name": "z0", "bits": 16, "kind": "signed", "range": 20.47},
    {"name": "d0", "bits": 17, "kind": "signed", "range": 16.0},
    {"name": "clean", "bits": 6, "kind": "range", "range_from": "clean"},
    {"name": "logsig_d0", "bits": 7, "kind": "range", "range_from": "logsig_d0"},
    {"name": "logsig_z0", "bits": 6, "kind": "range", "range_from": "logsig_z0"},
    {"name": "logsig_tanL", "bits": 6, "kind": "range", "range_from": "logsig_tanL"},
    {"name": "logsig_rInv", "bits": 7, "kind": "range", "range_from": "logsig_rInv"},
    {"name": "logsig_phi0", "bits": 7, "kind": "range", "range_from": "logsig_phi0"},
    {"name": "start_0p01", "bits": 5, "kind": "range", "range_from": "start_0p01"},
    {"name": "start_0p1", "bits": 5, "kind": "range", "range_from": "start_0p1"},
    {"name": "start_first", "bits": 5, "kind": "range", "range_from": "start_first"},
    {"name": "pattern", "bits": 8, "kind": "raw"},
    {"name": "otChi2RPhi", "bits": 4, "kind": "raw"},
    {"name": "otChi2RZ", "bits": 4, "kind": "raw"},
    {"name": "otBendChi2", "bits": 3, "kind": "raw"},
    {"name": "otHitPattern", "bits": 7, "kind": "raw"},
    {"name": "fitChi2", "bits": 4, "kind": "bins", "note": "TEST bins of chi2 per coordinate",
     "edges": [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 10.0, 15.0, 25.0]},
    {"name": "setNumber", "bits": 16, "kind": "set",
     "note": ("the kept set's number in the payload's reachable list; reserved codes: all ones = no set (no fit), "
              "all ones - 1 = out of range (a fitted track whose set has no number below that code, a set made on the "
              "fly included); the width is the producers' setNumberBits")},
    {"name": "crossed", "bits": 8, "kind": "raw"},
    {"name": "skipsByChoice", "bits": 2, "kind": "raw"},
    {"name": "reserved", "bits": 2, "kind": "zero", "note": "takes whatever the other fields leave of 192"},
]


def digest(p, kind):
    h = hashlib.new(kind)
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    assert sum(f["bits"] for f in FIELDS) == 192
    p = os.path.join(OUT, NAME)
    json.dump({"schema": "brgbl-word-1", "total_bits": 192, "order": "fields from bit 0 of word[0] upward",
               "fields": FIELDS}, open(p, "w"), indent=1)
    man_p = os.path.join(OUT, "manifest.json")
    man = json.load(open(man_p))
    man["files"][NAME] = {"md5": digest(p, "md5"), "sha256": digest(p, "sha256"), "bytes": os.path.getsize(p),
                          "role": "payload"}
    man["source_sha256"][os.path.abspath(__file__)] = digest(os.path.abspath(__file__), "sha256")
    json.dump(man, open(man_p + ".tmp", "w"), indent=1)
    os.replace(man_p + ".tmp", man_p)
    print("wrote", p)


if __name__ == "__main__":
    main()
