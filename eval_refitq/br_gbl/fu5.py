"""Board-budget step, item 1: step 1 as the broken-line fit, the narrowed windows re-derived from it, and fewer inner
slots. Mixed-training chain, price 100 frozen.     DRB_SPLIT=mixed python -B fu5.py --ranker rkmx_out_d4_n50c
                                                    DRB_SPLIT=mixed python -B fu5.py --seqcheck

Configurations compared on the same test tracks (TTbar 9, 10; H->tautau 5; combined):
  step 1 regression-fitted, inner slots 8/4/8/4   (the mixed chain as reported)
  step 1 broken-line,       inner slots 8/4/8/4, 4/4/4/4, 4/2/4/2
Final fit in every case: broken-line fixed ladder-bit tables over all chosen clusters from the OT seed.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import drb
import fitc
import fu2
from build_table import disk_guard
from fu2b import rates
from fu2c import with_code
from fu3 import DI, HF, PR, all_options, choose
from fu4 import build, cat

FULL = os.environ.get("DRB_FU5_FULL") == "1"      # also the inner 2 x 2; outputs carry "full" in their names
BE = os.environ.get("DRB_FU5_BE") == "1"          # also inner {best, empty} x {best, empty}; outputs carry "fullbe"


def choose_set(combos, price, allowed):
    """Lowest chi2 + price x (surfaces left empty) among the combinations whose options are all in `allowed`
    (0 = top-ranked, 1 = second-ranked, 2 = empty) on the two innermost used inner surfaces."""
    best = None
    for d, chi2, O, used, nskip, (oa, ob) in combos:
        if oa not in allowed or ob not in allowed:
            continue
        cost = chi2 + price * nskip
        if best is None:
            best = [d.copy(), O.copy(), cost.copy(), used.copy()]
        else:
            b = cost < best[2]
            for i_, x in enumerate((d, O, cost, used)):
                best[i_][b] = x[b]
    return best[0], best[1], best[3]

CONFIGS = [("step 1 regression-fitted, inner slots 8/4/8/4", "", "8-4-8-4"), ("step 1 broken-line, inner slots 8/4/8/4", "_g", "8-4-8-4"),
           ("step 1 broken-line, inner slots 4/4/4/4", "_g", "4-4-4-4"), ("step 1 broken-line, inner slots 4/2/4/2", "_g", "4-2-4-2")]


def get(files, r, suf, slots, on):
    D = fu2.load(files, [r])
    Zc = np.load(os.path.join(drb.OUT, "eval", f"partb_choice_{r}{suf}_slots{slots}{on}.npz"))
    for k in "UVRO":
        D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
    D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
    return D


def seqcheck():
    """The final fit over all clusters from the OT seed against a second update on top of the step-1 update:
    per-track model matrices, true clusters of 3,000 test tracks that have outer and inner clusters."""
    F, M, T, n = build(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    D = fu2.load(drb.SPLIT["test"][:1])
    m = (D["truth"][:, 0] > 0) & np.isfinite(D["truth|U"][:, [2, 3, 6, 7]]).any(1) & np.isfinite(D["truth|U"][:, [0, 1, 4, 5]]).any(1)
    i = np.flatnonzero(m)[:3000]
    E = {k: v[i] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(m)}
    got = []
    d_joint = M.estimate(E, *(E[f"truth|{k}"] for k in "UVRZ"), cb=lambda ids, S, K, Pinv: got.append((ids[:, :3].copy(), S, K, Pinv)))[0]
    key = lambda x: (x[:, 0] * 1e7 + x[:, 1] * 1e4 + x[:, 2]).astype(np.int64)                    # noqa: E731
    pos = {k: j for j, k in enumerate(key(E["ids"]))}
    U, V = E["truth|U"], E["truth|V"]
    worst, worst_rel, ntr = 0.0, 0.0, 0
    for ids, S, K, Pinv in got:
        o = [a for a, s in enumerate(S) if s in (2, 3, 6, 7)]
        inn = [a for a, s in enumerate(S) if s in (0, 1, 4, 5)]
        if not o or not inn:
            continue
        rows = np.array([pos[k] for k in key(ids)])
        x = np.concatenate([np.column_stack([U[rows, s], V[rows, s]]) for s in S], axis=1)
        io = [2 * a + c for a in o for c in (0, 1)]
        ii = [2 * a + c for a in inn for c in (0, 1)]
        Cxx = np.linalg.inv(Pinv)
        Cpx = np.einsum("nim,nmk->nik", K, Cxx)
        Coo_i = np.linalg.inv(Cxx[:, io][:, :, io])
        d1 = np.einsum("nim,nmk,nk->ni", Cpx[:, :, io], Coo_i, x[:, io])                       # step-1 update
        r_ = x[:, ii] - np.einsum("nim,nmk,nk->ni", Cxx[:, ii][:, :, io], Coo_i, x[:, io])      # inner innovation
        Sinn = Cxx[:, ii][:, :, ii] - np.einsum("nim,nmk,nkj->nij", Cxx[:, ii][:, :, io], Coo_i, Cxx[:, io][:, :, ii])
        G = Cpx[:, :, ii] - np.einsum("nim,nmk,nkj->nij", Cpx[:, :, io], Coo_i, Cxx[:, io][:, :, ii])
        d2 = d1 + np.einsum("nij,njk,nk->ni", G, np.linalg.inv(Sinn), r_)
        dj = np.einsum("nim,nm->ni", K, x)
        worst = max(worst, float(np.abs((d2 - dj)[:, :2]).max()) * 1e4)
        worst_rel = max(worst_rel, float((np.abs(d2 - dj) / (np.abs(dj) + 1e-12)).max()))
        ntr += len(rows)
    print(f"sequential (step-1 update, then a second update with the inner clusters) against the one fit over all clusters: "
          f"{ntr} tracks, largest difference in d0 or z0 {worst:.2e} um, largest relative difference {worst_rel:.1e}")


def one_config(r, ci):
    """Estimates of one configuration on the combined test tracks -> eval/fu5_est_<ranker>_<config index>.npz"""
    lab, suf, slots = CONFIGS[ci]
    from fu2c import DISC_BITS
    zt = ""
    if DISC_BITS:                       # the one test with disc group bits: broken-line step 1, inner slots 8/4/8/4
        lab, suf, slots, zt = "step 1 broken-line with disc z bits, inner slots 8/4/8/4", "_gz", "8-4-8-4", "z"
    F, M, T, ninfo = build(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    del F
    Dt = {"TTbar": get(drb.SPLIT["test"], r, suf, slots, ""), "H->tautau": get(drb.SPLIT["test_htt"], r, suf, slots, "_test_htt")}
    Dc = cat(Dt["TTbar"], Dt["H->tautau"])
    n1 = len(Dt["TTbar"]["ot"])
    part = {"TTbar": slice(0, n1), "H->tautau": slice(n1, None), "combined": slice(None)}
    cmb = all_options(lambda U, V, R, Z: M.estimate(with_code(Dc, R, Z), U, V, R, Z, table=T), Dc, "B")
    out, inf = {}, {}
    variants = [("top choice", "top", 1, 0.0), ("inner 3 x 3, price 100", "p100", 3, 100.0)]
    if FULL:
        variants.insert(1, ("inner 2 x 2", "x22", 2, 0.0))
        zt = "full"
    if FULL and BE:
        variants.append(("inner best/empty 2 x 2, price 100", "be", None, 100.0))
        zt = "fullbe"
    for vn, key, nopt, pr_ in variants:
        d, O, used = choose(cmb, pr_, nopt) if nopt is not None else choose_set(cmb, pr_, (0, 2))
        out[key] = Dc["ot"] + d
        for s_, sl in part.items():
            Ds = Dc if s_ == "combined" else Dt[s_]
            inf[f"{s_}|{vn}"] = rates(Ds, O[sl], used[sl], "B")
    np.savez(os.path.join(drb.OUT, "eval", f"fu5_est_{r}_{ci}{zt}.npz"), n1=n1, **out)
    json.dump(inf, open(os.path.join(drb.OUT, "eval", f"fu5_info_{r}_{ci}{zt}.json"), "w"), indent=1)
    print("config", ci, lab, "done", flush=True)


def collect(r):
    D = {"TTbar": fitc.load_role(drb.SPLIT["test"], []), "H->tautau": fitc.load_role(drb.SPLIT["test_htt"], [])}
    D["combined"] = cat(D["TTbar"], D["H->tautau"])
    n1 = len(D["TTbar"]["ot"])
    part = {"TTbar": slice(0, n1), "H->tautau": slice(n1, None), "combined": slice(None)}
    out = {}
    for s_, sl in part.items():
        est = {"OT track": D[s_]["ot"].copy(), "seedlessRefit": D[s_]["refit"][:, :5].copy()}
        inf, pairs = {}, []
        cfgs = [(ci, lab, "") for ci, (lab, suf, slots) in enumerate(CONFIGS)]
        if os.path.exists(os.path.join(drb.OUT, "eval", f"fu5_est_{r}_0z.npz")):
            cfgs.append((0, "step 1 broken-line with disc z bits, inner slots 8/4/8/4", "z"))
        for ci, lab, zt in cfgs:
            Z = np.load(os.path.join(drb.OUT, "eval", f"fu5_est_{r}_{ci}{zt}.npz"))
            I = json.load(open(os.path.join(drb.OUT, "eval", f"fu5_info_{r}_{ci}{zt}.json")))
            for vn, key in (("top choice", "top"), ("inner 3 x 3, price 100", "p100")):
                est[f"{lab}: {vn}"] = Z[key][sl]
                inf[f"{lab}: {vn}"] = I[f"{s_}|{vn}"]
                if ci or zt:
                    pairs.append((f"{lab}: {vn}", f"{CONFIGS[0][0]}: {vn}"))
        res = fitc.evaluate(D[s_], est, 200, pairs=pairs)
        out[s_] = {"results": res, "info": inf}
        print("#####", r, s_)
        for n in est:
            dd, z = res["d0"][n], res["z0"][n]
            x = dd[HF]
            i = inf.get(n, {})
            vs = (f" | d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[PR]['core_minus_vs']:+.1f}±{z[PR]['core_minus_vs_err']:.1f} "
                  f"displ {dd[DI]['core_minus_vs']:+.0f}±{dd[DI]['core_minus_vs_err']:.0f}") if "vs" in x else ""
            ex = f" | IL1 own {i['own_kept_IL1']:.3f}" if i else ""
            print(f"  {n:72s} {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) displ {dd[DI]['core']:4.0f}±{dd[DI]['core_err']:3.0f} "
                  f"z0 {z[PR]['core']:5.1f}±{z[PR]['core_err']:3.1f} ({z[PR]['w95']:4.0f}) prompt d0 {dd[PR]['core']:5.1f}{ex}{vs}")
    from fu2c import DISC_BITS
    json.dump(out, open(os.path.join(drb.OUT, "eval", f"fu5_results_{r}{'_withz' if DISC_BITS else ''}.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ranker", default="rkmx_out_d4_n50c")
    ap.add_argument("--seqcheck", action="store_true")
    ap.add_argument("--config", type=int, default=-1)
    ap.add_argument("--collect", action="store_true")
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx"
    disk_guard()
    if a.seqcheck:
        return seqcheck()
    if a.collect:
        return collect(a.ranker)
    return one_config(a.ranker, a.config)


if __name__ == "__main__":
    main()
