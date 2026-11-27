"""The validity of every exported coefficient set (P positive definite; the set covariance's variances positive) and
the tracks of the 13 role files whose fits address an invalid set (step 1, the base fits, the kept pattern).
  python -B setcheck.py [--json out.json]
Reads the export's full set tables and the port line's per-file outputs; no truth.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import uproot

EXP = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1"
PREFIX = "AAAA_notruncfloat_both-angles_"
LINE = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_port")
FILES = [("ttbar", f) for f in (1, 2, 3, 5, 7, 8, 9, 10)] + [("htt", f) for f in (1, 2, 3, 4, 5)]
PT4 = np.array([2.0, 3.0, 5.0, 10.0])
OUTER, INNER = [2, 3, 6, 7], [0, 1, 4, 5]
THR = 0.1


def upper(u, m):
    P = np.zeros((m, m))
    P[np.triu_indices(m)] = u
    return P + np.triu(P, 1).T


def invalid_sets(kind):
    t = uproot.open(os.path.join(EXP, f"{PREFIX}coef_{kind}.root"))["sets"].arrays(library="np")
    bad = {}
    for i in range(len(t["pattern"])):
        m = int(t["m"][i])
        P = upper(np.asarray(t["P"][i], float), m)
        why = []
        if np.linalg.eigvalsh(P).min() <= 0:
            why.append("P not positive definite")
        if kind == "final":
            C = upper(np.asarray(t["cov"][i], float), 5)
            neg = [n for n, v in zip(("d0", "z0", "1/R", "phi0", "tanL"), np.diag(C)) if v <= 0]
            if neg:
                why.append("non-positive variance " + ",".join(neg))
        if why:
            key = (int(t["eta_bin"][i]), int(t["code"][i]), int(t["pt_bin"][i]), int(t["pattern"][i]))
            bad[key] = {"why": why, "kind": int(t["kind"][i])}
    return bad


def keys(eb, code, pb, pattern):
    return set(zip(eb.tolist(), code.tolist(), pb.tolist(), pattern.tolist()))


EDGES = np.array(json.load(open(os.path.join(EXP, PREFIX + "model.json")))["z0_class"]["edges"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    bad_f, bad_1 = invalid_sets("final"), invalid_sets("step1")
    res = {"invalid final sets": {str(k): v for k, v in bad_f.items()},
           "invalid step-1 sets": {str(k): v for k, v in bad_1.items()}, "files": {}}
    total = {"tracks": 0, "kept": 0, "base": 0, "step1": 0, "any": 0}
    for s, f in FILES:
        z = np.load(os.path.join(LINE, f"{s}_f{f:02d}.npz"))
        n = len(z["ids"])
        eb = np.minimum((np.abs(z["ids"][:, 4]) / 0.1).astype(int), 25)
        pb = np.clip(np.searchsorted(PT4, z["ids"][:, 3], side="right") - 1, 0, 3)
        bits = 1 << np.arange(8)
        used = np.isfinite(z["U"])
        kept_pat = (used * bits).sum(1)
        top_in = np.zeros((n, 8), bool)
        top_in[:, INNER] = np.nan_to_num(z["s1"][:, INNER], nan=-1) >= THR
        base_used = top_in | z["otop_used"]
        base_pat = (base_used * bits).sum(1)
        out_pat = ((z["otop_used"] & np.isin(np.arange(8), OUTER)[None]) * bits).sum(1)
        w = z["ot"][:, 1] * np.where(z["ids"][:, 4] < 0, -1.0, 1.0)
        z0code = 16 * (np.searchsorted(EDGES, w, side="right") + 1)
        code_k = z["code"].astype(int)
        hit_k = np.array([k in bad_f for k in zip(eb.tolist(), code_k.tolist(), pb.tolist(), kept_pat.tolist())])
        # base and step-1 keys: only disc-only patterns can be invalid here (the invalid sets have no barrel surface)
        def match(pat, bad):
            out = np.zeros(n, bool)
            disc_only = (pat & 0xF) == 0
            for i in np.flatnonzero(disc_only & (pat > 0)):
                out[i] = (int(eb[i]), int(z0code[i]), int(pb[i]), int(pat[i])) in bad
            return out
        hit_b = match(base_pat, bad_f)
        hit_1 = match(out_pat, bad_1)
        anyh = hit_k | hit_b | hit_1
        res["files"][f"{s}_f{f:02d}"] = {"tracks": int(n), "kept": int(hit_k.sum()), "base": int(hit_b.sum()),
                                         "step1": int(hit_1.sum()), "any": int(anyh.sum())}
        for k, v in (("tracks", n), ("kept", hit_k.sum()), ("base", hit_b.sum()), ("step1", hit_1.sum()), ("any", anyh.sum())):
            total[k] += int(v)
    res["total"] = total
    print(json.dumps(res, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
