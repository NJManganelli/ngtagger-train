"""Phase 3, costs per line [E] (PLAN.md phase-3 addendum, "Costs per line"): the coefficient sets each line's chain
addressed on validation TTbar 8 (from training tracks / computed at bin centres) [M], UltraRAM per copy at 2.2 kb per
set and 288 kb per UltraRAM (the phase-2 basis), one copy per pipeline, 5 pipelines per Apollo at 360 MHz; the field
correction's table (384 entries x 2 words of 18 bits: one block RAM per copy), DSPs and clocks.
  python -B p3cost.py <line tag> [<line tag> ...]     (tag "" = the baseline final_p2c_cap8)   -> out/p3cost.json
"""
import json
import math
import os
import pickle
import sys

import numpy as np

import otcommon as C

KB_PER_SET, KB_PER_URAM, PIPES, APOLLO_URAM, APOLLO_BRAM, APOLLO_DSP = 2.2, 288.0, 5, 2 * 1280, 2 * 2688, 2 * 12288
out = {}
for tag in sys.argv[1:]:
    d = np.load(os.path.join(C.OUT, f"final_p2c_cap8{tag}_n50_ttbar_f08.npz"), allow_pickle=True)
    nt, nm = (int(x) for x in d["n50_sets_table"])
    tabf = os.path.join(C.OUT, f"fittab_p2c{tag}.pkl" if tag else "fittab_p2c.pkl")
    cfg = pickle.load(open(tabf, "rb"))
    field = cfg.get("fcorr") is not None
    uram = math.ceil((nt + nm) * KB_PER_SET / KB_PER_URAM)
    r = {"sets_from_training": nt, "sets_at_bin_centres": nm, "sets": nt + nm, "URAM_per_copy": uram,
         "URAM_per_Apollo": PIPES * uram, "URAM_per_Apollo_share": PIPES * uram / APOLLO_URAM,
         "address_bits_added": int(bool(cfg.get("qbit"))) + 8 * int(bool(cfg.get("rbits"))),
         "field_BRAM36_per_copy": 1 if field else 0, "field_BRAM36_per_Apollo": PIPES if field else 0,
         "field_DSP_per_pipeline": 2 if field else 0, "field_DSP_per_Apollo": 2 * PIPES if field else 0,
         "field_clocks": 4 if field else 0}
    out[tag or "baseline"] = r
    print(tag or "baseline", r)
json.dump(out, open(os.path.join(C.OUT, "p3cost.json"), "w"), indent=1)
