"""Paired event bootstrap of the angle switch (AAAA): fit-free network with angles off minus with angles on."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, eval_track as E, eval_oof as O  # noqa: E401,E402

raw, ev = E.file_tables()
r1, o1, l1 = O.oof("fc", "AAAA")
r2, o2, l2 = O.oof("fcnoang", "AAAA")
assert np.array_equal(r1, r2)
P1, P2 = E.decode(o1, l1), E.decode(o2, l1)
sel = np.ones(len(r1), bool)
evr = ev[r1]
ue, inv = np.unique(evr, return_inverse=True)
groups = np.split(np.argsort(inv, kind="stable"), np.cumsum(np.bincount(inv))[:-1])
rng = np.random.default_rng(0)
base = {k: O.get(E.metrics(P2, l1), k) - O.get(E.metrics(P1, l1), k) for k in O.KEYS}
ds = {k: [] for k in O.KEYS}
for _ in range(50):
    ix = np.concatenate([groups[i] for i in rng.integers(0, len(ue), len(ue))])
    a, b = O.lean(P1, l1, ix, sel), O.lean(P2, l1, ix, sel)
    for k in O.KEYS:
        ds[k].append(b[k] - a[k])
out = {f"{k[0]} {k[1]}": [base[k], float(np.nanstd(ds[k]))] for k in O.KEYS}
json.dump(out, open(os.path.join(C.OUT, "angle_switch_diff.json"), "w"), indent=1)
for k, v in out.items():
    print(f"angles off - on : {k}: {v[0]:+.4g} ± {v[1]:.2g}")
