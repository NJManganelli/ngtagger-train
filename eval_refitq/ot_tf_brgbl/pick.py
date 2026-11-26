"""Apply the declared validation rule (PLAN.md 9) to a scan: the highest prompt efficiency with fake tracks per event
no more than the hybrid's on the same file; ties (within 0.0005) to fewer duplicates.

  python -B pick.py <ntrees> [sample fnum]  -> prints the choice and the efficiency-fake frontier
"""
import json
import os
import sys

import otcommon as C

nt = int(sys.argv[1])
sample, f = (sys.argv[2], int(sys.argv[3])) if len(sys.argv) > 3 else ("ttbar", 8)
FIT_TAG = os.environ.get("OTF_FIT_TAG", "")           # phase 3: a variant table's scan (chain.scan's naming)
d = json.load(open(os.path.join(C.OUT, f"scan_n{nt}{C.T}{FIT_TAG}{C.FINALTAG}_{sample}_f{f:02d}.json")))
h = d["hybrid"]
# Phase 2, the physicist's answers (2026-11-26): the working point is the declared rule restricted to price 50, at
# the fake rate of the emulated 4-parameter hybrid on the same file (OTF_PICK_REF=hyb4: out/hyb4_<sample>_fNN.npz);
# the unrestricted rule against the nano's hybrid is kept as "declared".
def rule(limit, price=None):
    ok = [g for g in d["grid"] if g["fakes_per_event"] <= limit and (price is None or g["price"] == price)]
    return max(ok, key=lambda g: (round(g["eff"] / 0.0005), -g["dups_per_event"])) if ok else None
declared = rule(h["fakes_per_event"])
best, ref = declared, {"name": "hyb", "fakes_per_event": h["fakes_per_event"]}
if os.environ.get("OTF_PICK_REF") == "hyb4":
    import numpy as np
    h4 = np.load(os.path.join(C.OUT, f"hyb4_{sample}_f{f:02d}.npz"))
    ref = {"name": "hyb4", "fakes_per_event": round(float(np.sum(h4["tp"] < 0)) / int(h4["nev"][0]), 2)}
    best = rule(ref["fakes_per_event"], float(os.environ.get("OTF_PICK_PRICE", 50)))
print("hybrid", h, "reference", ref)
print("declared rule", declared)
print("chosen", best)
# frontier: best efficiency at each fake level
for g in sorted(d["grid"], key=lambda g: g["fakes_per_event"]):
    pass
front = []
for g in sorted(d["grid"], key=lambda g: (g["fakes_per_event"], -g["eff"])):
    if not front or g["eff"] > front[-1]["eff"]:
        front.append(g)
for g in front:
    print(f"  fakes {g['fakes_per_event']:.2f} eff {g['eff']:.4f} dups {g['dups_per_event']:.2f} tracks {g['tracks_per_event']:.1f}"
          f"  tau {g['tau']} price {g['price']} C {g['C']}")
json.dump({"hybrid": h, "reference": ref, "declared": declared, "chosen": best, "frontier": front},
          open(os.path.join(C.OUT, f"pick_n{nt}{C.T}{FIT_TAG}{C.FINALTAG}_{sample}_f{f:02d}.json"), "w"), indent=1)
