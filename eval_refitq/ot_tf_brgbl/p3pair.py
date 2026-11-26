"""Phase 3: paired comparison of two full chain lines (final record sets) on the same events: efficiency, fakes,
duplicates, and the core / 95 % widths of 1/R, phi0, tan lambda, z0 on the prompt particles both lines find;
paired event bootstrap (200 draws).
  python -B p3pair.py <group> <final prefix A> <final prefix B>    (prefix e.g. final_p2c_cap8 -> <prefix>_n50_<s>_fNN)
      -> out/pair_<B>_vs_<A>_<group>.json
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import otcommon as C
import evaluate as EV

PAR = ("rinv", "phi0", "tanl", "z0")
SCALE = (1e5, 1e3, 1e3, 10.0)


def load(group, prefix):
    P, recs, off = [], [], 0
    for s, f in C.ROLES[group]:
        d = dict(np.load(os.path.join(C.OUT, f"{prefix}_n50_{s}_f{f:02d}.npz"), allow_pickle=True))
        nev = int(d["nev"][0])
        pk = d["p_key"]
        P.append({"ev": d["p_ev"].astype(np.int64) + off, "idx": (pk & 0xffffffff).astype(np.int64), "pt": d["p_pt"],
                  "eta": d["p_eta"], "phi0": d["p_phi0"], "z0": d["p_z0"], "q": d["p_charge"], "prompt": d["p_prompt"],
                  "prompt_nostub": d["p_prompt_nostub"]})
        recs.append({"ev": d["n50_ev"].astype(np.int64) + off, "tp": d["n50_tp"], "par": d["n50_params"],
                     "nstub": d["n50_nstub"], "chi": d["n50_chi2ndf"]})
        off += nev
    cat = lambda L: {k: np.concatenate([x[k] for x in L]) for k in L[0]}
    return cat(P), cat(recs), off


def main():
    group, pa, pb = sys.argv[1], sys.argv[2], sys.argv[3]
    P, RA, nev = load(group, pa)
    P2, RB, nev2 = load(group, pb)
    assert nev == nev2
    rng = np.random.default_rng(13)
    sA, bmA = EV.summarize(P, RA, nev, np.ones(nev), 1.0)
    sB, bmB = EV.summarize(P, RB, nev, np.ones(nev), 1.0)
    sg = {}
    for k, R, bm in (("A", RA, bmA), ("B", RB, bmB)):
        m = (bm >= 0) & P["prompt"]
        sg[k] = float(np.sign(np.median(R["par"][bm[m], 0] * P["q"][m])))
    both = P["prompt"] & (bmA >= 0) & (bmB >= 0)
    rA = EV.residuals(RA, P, both, bmA[both], sg["A"])
    rB = EV.residuals(RB, P, both, bmB[both], sg["B"])
    evb = P["ev"][both]
    base = {"A": [EV.weighted_widths(rA[:, i], np.ones(len(evb))) for i in range(4)],
            "B": [EV.weighted_widths(rB[:, i], np.ones(len(evb))) for i in range(4)]}
    cols = ("eff", "fakes_per_event", "dups_per_event", "tracks_per_event")
    boot = []
    for _ in range(200):
        w = np.bincount(rng.integers(0, nev, nev), minlength=nev).astype(float)
        a, _ = EV.summarize(P, RA, nev, w, 1.0)
        b, _ = EV.summarize(P, RB, nev, w, 1.0)
        wa = [EV.weighted_widths(rA[:, i], w[evb]) for i in range(4)]
        wb = [EV.weighted_widths(rB[:, i], w[evb]) for i in range(4)]
        boot.append(({c: b[c] - a[c] for c in cols}, [(wb[i][0] - wa[i][0], wb[i][1] - wa[i][1]) for i in range(4)]))
    out = {"A": pa, "B": pb, "group": group, "n_both": int(both.sum())}
    for c in cols:
        out[c] = {"A": sA[c], "B": sB[c], "B_minus_A": [sB[c] - sA[c], float(np.std([x[0][c] for x in boot]))]}
    for i, p in enumerate(PAR):
        for j, wn in enumerate(("core", "w95")):
            out[f"{p}_{wn}"] = {"A": base["A"][i][j] * SCALE[i], "B": base["B"][i][j] * SCALE[i],
                                "B_minus_A": [(base["B"][i][j] - base["A"][i][j]) * SCALE[i],
                                              float(np.std([x[1][i][j] for x in boot]) * SCALE[i])]}
    name = f"pair_{pb}_vs_{pa}_{group}.json"
    json.dump(out, open(os.path.join(C.OUT, name), "w"), indent=1)
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"{k:16s} A {v['A']:.4g}  B {v['B']:.4g}  B-A {v['B_minus_A'][0]:+.4g} ± {v['B_minus_A'][1]:.3g}")


if __name__ == "__main__":
    main()
