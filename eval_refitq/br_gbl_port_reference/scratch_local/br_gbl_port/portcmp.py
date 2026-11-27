"""The line "port" against the final line, track by track, on the 13 role files (CMSSW_PORT_PLAN.md, package 1).

  python -B portcmp.py [--a final --b port]   -> eval/<b>_vs_<a>.json

Pairs the two lines' outputs by (sample, nano entry, track) and reports, per file role and pooled: identical kept
combination, identical kept clusters (position equality per surface, since the final line has no cluster index),
identical fitted parameters, the largest parameter difference, and how many of the differing tracks have an outer
surface whose window held more clusters than the read width (the read widths' share) or none (the phi-sort share and
what follows from either). Truth is not read.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes"))
import fixchain as FX     # noqa: E402

import numpy as np        # noqa: E402

FETCH = {"final": "new99qs53", "port": FX.LINES["port"]["fetch"]}
EVALD = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_port/eval")
ROLE = {**{f: "training" for f in FX.TRAIN}, **{f: "validation" for f in FX.VAL}, **{f: "test" for f in FX.TEST}}


def same_pos(A, B):
    return np.all((np.isnan(A["R"]) & np.isnan(B["R"])) | ((A["R"] == B["R"]) & (A["Z"] == B["Z"]) & (A["U"] == B["U"])), axis=1)


def line_dir(name):
    return os.path.join(FX.CHAIN, f"AAAA_none_rkmx_out_d3_n50c_{name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="final")
    ap.add_argument("--b", default="port")
    a = ap.parse_args()
    tot = {}
    per = {}
    for (s, f), role in ROLE.items():
        tg = FX.tagf(s, f)
        A, B = (np.load(os.path.join(line_dir(k), f"{tg}.npz")) for k in (a.a, a.b))
        assert np.array_equal(A["ids"][:, :3], B["ids"][:, :3])
        fa = np.load(os.path.join(FX.CACHE, f"fetch_{FETCH[a.a]}_{tg}.npz"))
        fb = np.load(os.path.join(FX.CACHE, f"fetch_{FETCH[a.b]}_{tg}.npz"))
        over = np.zeros(len(A["ids"]), bool)
        for si, w in FX.READ_FINAL.items():
            over |= fb["cross"][:, si] & (fb["nwin"][:, si] > w)
        s1 = np.all((fa["oU"] == fb["oU"]) | (np.isnan(fa["oU"]) & np.isnan(fb["oU"])), axis=1)
        comb = A["kept_comb"] == B["kept_comb"]
        clus = same_pos(A, B)
        dfit = np.abs(A["fit"] - B["fit"]).max(1)
        fit0 = dfit == 0
        same = clus & np.isfinite(B["sig_fix"]).all(1)
        z = np.abs(A["fit"] - B["fit"])[same] / B["sig_fix"][same]
        r = {"tracks": int(len(comb)), "kept combination identical": int(comb.sum()), "kept clusters identical": int(clus.sum()),
             "fitted parameters identical": int(fit0.sum()), "largest |parameter difference|": float(dfit.max()),
             "tracks with an outer window above its read width": int(over.sum()),
             "outer choices (stage 1-2) identical": int(s1.sum()),
             "differing kept clusters: with a window above its read width": int((~clus & over).sum()),
             "differing kept clusters: without": int((~clus & ~over).sum()),
             "identical kept clusters: within 0.01 model sigma in all five": int((z.max(1) <= 0.01).sum()),
             "identical kept clusters: within 0.001 model sigma in all five": int((z.max(1) <= 0.001).sum()),
             "identical kept clusters: largest shift in model sigma": float(z.max()) if len(z) else 0.0}
        per[tg] = r
        for k in (role, "all"):
            t = tot.setdefault(k, {})
            for kk, v in r.items():
                t[kk] = max(t.get(kk, 0.0), v) if kk.startswith("largest") else t.get(kk, 0) + v
    res = {"pooled": tot, "per file": per}
    os.makedirs(EVALD, exist_ok=True)
    json.dump(res, open(os.path.join(EVALD, f"{a.b}_vs_{a.a}.json"), "w"), indent=1)
    print(json.dumps(tot), flush=True)


if __name__ == "__main__":
    main()
