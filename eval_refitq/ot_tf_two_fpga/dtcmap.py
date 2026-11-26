"""The DTC-to-TFP stub routing seen in the nano (TWO_FPGA_LAYOUT.md item 1 and the input-routing question):
per DTC board of a nonant (side code x 12 + slot, from the TFP channel number), the stubs it sends, by layer / disc,
z sign and |z|, and which processing regions (own / neighbour) receive them.

  python -B dtcmap.py ttbar <fnum>     -> out/dtcmap_ttbar_fNN.json
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

OT = "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl"
sys.path.insert(0, OT)
import otcommon as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    fnum = int(sys.argv[-1])
    assert fnum in (8, 9, 10)
    import uproot
    t = uproot.open(C.nano_path("ttbar", fnum))["Events"]
    a = t.arrays(["L1TOTStub_layer", "L1TOTStub_z", "L1TOTStub_r", "L1TOTStub_isTilted", "L1TOTStub_isPS",
                  "L1TOTStubDTC_region", "L1TOTStubDTC_channel", "L1TOTStubDTC_otStubIdx"], library="np")
    nev = len(a["L1TOTStub_layer"])
    rows = []
    for e in range(nev):
        r = np.asarray(a["L1TOTStubDTC_otStubIdx"][e], np.int64)
        ch = np.asarray(a["L1TOTStubDTC_channel"][e], np.int64)
        rows.append(np.column_stack([
            np.full(len(r), e), np.asarray(a["L1TOTStubDTC_region"][e], np.int64), ch // 24, (ch % 24) // 12, ch % 12,
            np.asarray(a["L1TOTStub_layer"][e], np.int64)[r], np.asarray(a["L1TOTStub_z"][e])[r],
            np.asarray(a["L1TOTStub_r"][e])[r], np.asarray(a["L1TOTStub_isTilted"][e], np.int64)[r]]))
    X = np.concatenate(rows)
    ev, reg, nb, side, slot, lay, z, r, tilt = (X[:, i] for i in range(9))
    out = {"nev": nev, "copies_per_nonant_event": float(len(X) / (nev * 9)), "boards": {}}
    for sc in (0, 1):
        for sl in range(12):
            m = (side == sc) & (slot == sl)
            d = {"copies_per_nonant_event": float(m.sum() / (nev * 9)),
                 "neighbour_region_share": float(np.mean(nb[m] == 0)) if m.any() else 0.0}
            byl = {}
            for L in np.unique(lay[m]).astype(int):
                mm = m & (lay == L)
                zz = z[mm]
                byl[str(L)] = {"copies_per_nonant_event": float(mm.sum() / (nev * 9)),
                               "z_pos_share": float(np.mean(zz > 0)), "z_min": float(zz.min()), "z_max": float(zz.max()),
                               "absz_q01": float(np.quantile(np.abs(zz), 0.01)),
                               "tilted_share": float(np.mean(tilt[mm] > 0))}
            d["layers"] = byl
            out["boards"][f"side{sc}_slot{sl}"] = d
    # flat-barrel PS stubs: native side against z sign, by layer and |z|
    flat = {}
    for L in (1, 2, 3):
        m = (lay == L) & (tilt == 0)
        flat[str(L)] = {"copies_per_nonant_event": float(m.sum() / (nev * 9)),
                        "side0_share_zpos": float(np.mean(side[m & (z > 0)] == 0)),
                        "side0_share_zneg": float(np.mean(side[m & (z < 0)] == 0)),
                        "absz_max": float(np.abs(z[m]).max())}
    out["flat_ps"] = flat
    p = os.path.join(HERE, "out", f"dtcmap_ttbar_f{fnum:02d}.json")
    json.dump(out, open(p, "w"), indent=1)
    print("wrote", p, flush=True)


if __name__ == "__main__":
    main()
