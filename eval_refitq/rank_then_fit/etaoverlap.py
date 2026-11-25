"""Clusters reached by both eta halves (OT track eta < 0 and >= 0) per event and surface: the clusters in the 98 %
OT-only windows (the slots of the one-step candidate lists), TTbar test files 9, 10.   python -B etaoverlap.py"""
import json
import os

import numpy as np

import drb
from build_table import disk_guard

disk_guard()
res = {s: [0, 0, 0] for s in range(8)}          # clusters reached by eta<0 only, by both, by eta>=0 only
for f in (9, 10):
    c = np.load(os.path.join(drb.OUT, "tables", f"cand_ttbar_f{f:02d}.npz"))
    ids = np.load(drb.table_path("ttbar", f))["ids"]
    ev = ids[c["trk"], 1].astype(np.int64)
    neg = ids[c["trk"], 4] < 0
    key = (ev << 40) + (c["sidx"].astype(np.int64) << 36) + (np.round(c["rz"][:, 0] * 1e3).astype(np.int64) << 18) \
        + (np.round(c["rz"][:, 1] * 1e2).astype(np.int64) + 100000)
    for s in range(8):
        m = c["sidx"] == s
        a, b = set(key[m & neg].tolist()), set(key[m & ~neg].tolist())
        both = len(a & b)
        res[s][0] += len(a) - both; res[s][1] += both; res[s][2] += len(b) - both
tot = [sum(v) for v in res.values()]
out = {drb.NAME[drb.SURF[s]]: {"eta<0 only": v[0], "both": v[1], "eta>=0 only": v[2], "both share": v[1] / max(sum(v), 1)} for s, v in res.items()}
allv = [sum(res[s][i] for s in res) for i in range(3)]
out["all surfaces"] = {"eta<0 only": allv[0], "both": allv[1], "eta>=0 only": allv[2], "both share": allv[1] / sum(allv)}
json.dump(out, open(os.path.join(drb.OUT, "eval", "eta_overlap.json"), "w"), indent=1)
for k, v in out.items():
    print(f"{k:13s} both {v['both']:7d} of {v['eta<0 only'] + v['both'] + v['eta>=0 only']:7d} reached: {100 * v['both share']:.1f} %")
