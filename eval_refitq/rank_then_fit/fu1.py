"""Follow-up 1: a second-best option on the two innermost layers of the two-step form (slots 8 / 4 / 8 / 4).

  python -B fu1.py [--boot 200]
Frozen settings: score threshold 0.1, leave-out price 100 (not retuned).
"Two innermost layers" of a track = the first two of IL1, IL2, ID1, ID2 (in that order along the track) on which
step 2 has a cluster above the threshold: IL1 + IL2 for barrel tracks, ID1 + ID2 for disc tracks, and e.g.
IL1 + ID1 for a track that crosses IL1 and then the discs. Any further inner surface keeps its top-ranked cluster.
  inner 2 x 2 : top-ranked or second-ranked on each of the two -> 4 fits, lowest chi2 kept
  inner 3 x 3 : top-ranked, second-ranked or no cluster on each -> 9 fits, lowest chi2 + 100 x (surfaces left empty)
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

import drb
import fitc
from build_table import disk_guard
from partb import INNER, PRICE, THR


def inner_combos(F, D, name, nopt):
    U1, V1, R1, O1 = (D[f"{name}|{k}"].copy() for k in "UVRO")
    U2, V2, R2, O2 = (D[f"{name}|2|{k}"] for k in "UVRO")
    s1 = D[name + "|s1"]
    drop = ~(s1 >= THR)
    for A in (U1, V1, R1):
        A[drop] = np.nan
    O1[drop] = False
    n = len(U1)
    rows = np.arange(n)
    used = np.isfinite(U1[:, INNER])                                   # [n, 4] in chain order
    order = np.argsort(~used, axis=1, kind="stable")[:, :2]            # the first two used inner surfaces
    has = np.take_along_axis(used, order, 1)
    surf = np.array(INNER)[order]                                      # [n, 2] surface indices
    best = None
    for oa in range(nopt):
        for ob in range(nopt):
            U, V, R, O = U1.copy(), V1.copy(), R1.copy(), O1.copy()
            nskip = np.zeros(n)
            for j, opt in ((0, oa), (1, ob)):
                sj = surf[:, j]
                if opt == 1:
                    w = has[:, j] & np.isfinite(U2[rows, sj])
                    U[rows[w], sj[w]], V[rows[w], sj[w]] = U2[rows[w], sj[w]], V2[rows[w], sj[w]]
                    R[rows[w], sj[w]], O[rows[w], sj[w]] = R2[rows[w], sj[w]], O2[rows[w], sj[w]]
                elif opt == 2:
                    w = has[:, j]
                    U[rows[w], sj[w]] = V[rows[w], sj[w]] = R[rows[w], sj[w]] = np.nan
                    O[rows[w], sj[w]] = False
                    nskip += w
            _, d2, chi2, nc = F.predict(D, U, V, R)
            cost = np.where(np.isfinite(chi2), chi2, 0.0) + PRICE * nskip
            used_now = np.isfinite(U)
            if best is None:
                best = [d2, O, cost, nc, used_now]
            else:
                b = cost < best[2]
                for i_, x in enumerate((d2, O, cost, nc, used_now)):
                    best[i_][b] = x[b]
    return tuple(best)


def rates(D, O, used):
    m = D["truth"][:, 0] > 0
    h = D["has_own"]
    out = {}
    for si, nm in ((0, "IL1"), (1, "IL2"), (4, "ID1"), (5, "ID2")):
        a = m & h[:, si]
        out[f"own_on_{nm}"] = float(O[a, si].mean())
        b = m & ~h[:, si] & np.isfinite(D["B|U"][:, si]) & (D["B|s1"][:, si] >= THR)   # a cluster offered, none is own
        out[f"left_empty_when_no_own_{nm}"] = float((~used[b, si]).mean()) if b.sum() else float("nan")
        out[f"n_no_own_{nm}"] = int(b.sum())
        c = a & O[:, si] | (a & D["B|O"][:, si])
        out[f"own_dropped_{nm}"] = float((D["B|O"][a, si] & ~used[a, si]).mean())
    every = m & h.any(1)
    out["own_on_every_surface"] = float((O | ~h)[every].all(1).mean())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=200)
    ap.add_argument("--short", action="store_true")
    a = ap.parse_args()
    disk_guard()
    F = fitc.LinFit().fit(fitc.load_role(drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + drb.SPLIT["train_htt"], []))
    res = {}
    for r in ("rk_out_d3_n20c", "rk_out_d4_n50c"):
        D = fitc.load_role(drb.SPLIT["test"], [r])
        Z = np.load(os.path.join(drb.OUT, "eval", f"partb_choice_{r}_slots8-4-8-4.npz"))
        for k in "UVRO":
            D[f"B|{k}"], D[f"B|2|{k}"] = Z[k], Z["2" + k]
        D["B|s1"], D["B|s2"] = Z["s1"], Z["s2"]
        est = {"OT track": D["ot"].copy(), "seedlessRefit": D["refit"][:, :5].copy()}
        inf, pairs = {}, []
        d2, O, chi2, nc = fitc.combos(F, D, "B", 0, THR)
        est["top choice only (N = 1)"] = D["ot"] + d2
        u1 = np.isfinite(D["B|U"]) & (D["B|s1"] >= THR)
        inf["top choice only (N = 1)"] = rates(D, O, u1)
        d2, O, chi2, nc = fitc.combos(F, D, "B", 3, THR)
        est["N = 8 (closest margins on any 3 surfaces)"] = D["ot"] + d2
        inf["N = 8 (closest margins on any 3 surfaces)"] = rates(D, O, u1)
        d2, O, cost, nc = fitc.combos_skip(F, D, "B", THR, PRICE)
        est["9 with leave-out (Part C rule)"] = D["ot"] + d2
        for nopt, lab in ((2, "inner 2 x 2 (4 fits)"), (3, "inner 3 x 3 with empty (9 fits)")):
            d2, O, cost, nc, used = inner_combos(F, D, "B", nopt)
            for ref in ("top choice only (N = 1)", "N = 8 (closest margins on any 3 surfaces)"):
                nm = f"{lab} | vs {ref.split(' (')[0]}"
                est[nm] = D["ot"] + d2
                inf[nm] = rates(D, O, used)
                pairs.append((nm, ref))
        res[r] = {"results": fitc.evaluate(D, est, 3 if a.short else a.boot, pairs=pairs), "info": inf}
        hf, pr, dk = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
        print("#####", r)
        for n in est:
            d, z = res[r]["results"]["d0"][n], res[r]["results"]["z0"][n]
            x = d[hf]
            vs = (f" | d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[pr]['core_minus_vs']:+.1f}±"
                  f"{z[pr]['core_minus_vs_err']:.1f} displ {d[dk]['core_minus_vs']:+.0f}±{d[dk]['core_minus_vs_err']:.0f}") if "vs" in x else ""
            i = inf.get(n, {})
            print(f"{n:52s} {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) displ {d[dk]['core']:4.0f}±{d[dk]['core_err']:2.0f} "
                  f"z0 {z[pr]['core']:5.1f}±{z[pr]['core_err']:3.1f} ({z[pr]['w95']:4.0f}) | IL1 {i.get('own_on_IL1', float('nan')):.3f} "
                  f"IL2 {i.get('own_on_IL2', float('nan')):.3f} all {i.get('own_on_every_surface', float('nan')):.3f} | empty-if-no-own IL1 "
                  f"{i.get('left_empty_when_no_own_IL1', float('nan')):.3f} own dropped IL1 {i.get('own_dropped_IL1', float('nan')):.4f}{vs}")
    json.dump(res, open(os.path.join(drb.OUT, "eval", "fu1_results_dry.json" if a.short else "fu1_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
