"""Paired event-bootstrap of 50 x 3 minus 20 x 3 on one group (the plan's forest-size rule): python -B size_cmp.py val"""
import json
import os
import sys

import numpy as np

import otcommon as C
import evaluate as E

g = sys.argv[1]
P, R, nev = E.load_group(g, [50, 20])
rng = np.random.default_rng(13)
base = {k: E.summarize(P, R[k], nev, np.ones(nev), 1.0)[0] for k in ("n50", "n20")}
d = []
for b in range(200):
    w = np.bincount(rng.integers(0, nev, nev), minlength=nev).astype(float)
    s = {k: E.summarize(P, R[k], nev, w, 1.0)[0] for k in ("n50", "n20")}
    d.append([s["n50"][m] - s["n20"][m] for m in ("eff", "fakes_per_event", "dups_per_event")])
d = np.array(d)
out = {m: [base["n50"][m] - base["n20"][m], float(d[:, i].std())] for i, m in enumerate(("eff", "fakes_per_event", "dups_per_event"))}
print(g, out)
json.dump(out, open(os.path.join(C.OUT, f"size_cmp{C.T}_{g}.json"), "w"), indent=1)
