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
d = json.load(open(os.path.join(C.OUT, f"scan_n{nt}_{sample}_f{f:02d}.json")))
h = d["hybrid"]
ok = [g for g in d["grid"] if g["fakes_per_event"] <= h["fakes_per_event"]]
best = max(ok, key=lambda g: (round(g["eff"] / 0.0005), -g["dups_per_event"])) if ok else None
print("hybrid", h)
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
json.dump({"hybrid": h, "chosen": best, "frontier": front},
          open(os.path.join(C.OUT, f"pick_n{nt}_{sample}_f{f:02d}.json"), "w"), indent=1)
