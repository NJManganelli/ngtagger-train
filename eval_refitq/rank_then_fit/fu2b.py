"""Follow-up 2, steps (1b), (2), (3): the broken-line coefficients as fixed tables per bin; with the two-step
ranker's choices; and the statistical leave-out rule in the inner 3 x 3 case.

  python -B fu2b.py [--short] [--boot 200]
Frozen: score threshold 0.1, leave-out price 100 (regression-fitted chi2). Statistical rule, fixed before the run:
lowest chi2 + 9.21 x (surfaces left empty), 9.21 = the 99 % point of a chi2 with 2 degrees of freedom.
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
from partb import INNER, PRICE, THR

PT4 = np.array([2.0, 3.0, 5.0, 10.0])
PT8 = np.array([2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 10.0, 20.0])
PEN = 9.21


class Table:
    """Broken-line coefficient and precision matrices averaged per (|eta| bin of 0.1, pT bin, surface pattern)."""

    def __init__(self, edges):
        self.edges, self.sum, self.used, self.missed = edges, {}, 0, 0

    def keys(self, ids):
        eb = np.minimum((np.abs(ids[:, 4]) / 0.1).astype(int), 25)
        pb = np.clip(np.searchsorted(self.edges, ids[:, 3], side="right") - 1, 0, len(self.edges) - 1)
        return eb, pb, np.where(ids[:, 4] < 0, -1.0, 1.0)

    @staticmethod
    def flips(S, sg):
        fin = np.concatenate([[np.ones_like(sg), sg if s < 4 else np.ones_like(sg)] for s in S]).T     # [n, m]
        fout = np.column_stack([np.ones_like(sg), sg, np.ones_like(sg), np.ones_like(sg), sg])
        return fin, fout

    def add(self, ids, S, K, Pinv):
        eb, pb, sg = self.keys(ids)
        fin, fout = self.flips(S, sg)
        Km = K * fout[:, :, None] * fin[:, None, :]
        Pm = Pinv * fin[:, :, None] * fin[:, None, :]
        pat = sum(1 << s for s in S)
        for e, p_ in set(zip(eb.tolist(), pb.tolist())):
            k = (eb == e) & (pb == p_)
            for key in ((e, p_, pat), (e, -1, pat)):
                a = self.sum.setdefault(key, [0, 0.0, 0.0])
                a[0] += int(k.sum())
                a[1] = a[1] + Km[k].sum(0)
                a[2] = a[2] + Pm[k].sum(0)

    def __call__(self, ids, pat, S, K, Pinv):
        eb, pb, sg = self.keys(ids)
        fin, fout = self.flips(S, sg)
        K, Pinv = K.copy(), Pinv.copy()
        for e, p_ in set(zip(eb.tolist(), pb.tolist())):
            k = (eb == e) & (pb == p_)
            a = self.sum.get((e, p_, pat))
            if a is None or a[0] < 20:
                a = self.sum.get((e, -1, pat))
            if a is None or a[0] < 20:
                self.missed += int(k.sum())
                continue
            self.used += int(k.sum())
            K[k] = (a[1] / a[0])[None] * fout[k][:, :, None] * fin[k][:, None, :]
            Pinv[k] = (a[2] / a[0])[None] * fin[k][:, :, None] * fin[k][:, None, :]
        return K, Pinv


def options(estfn, D, name, nopt, penalty):
    """Inner 2 x 2 (nopt = 2) or 3 x 3 with empty (nopt = 3) on the track's two innermost used inner surfaces."""
    U1, V1, R1, Z1, O1 = (D[f"{name}|{k}"].copy() for k in "UVRZO")
    U2, V2, R2, Z2, O2 = (D[f"{name}|2|{k}"] for k in "UVRZO")
    drop = ~(D[name + "|s1"] >= THR)
    for A in (U1, V1, R1, Z1):
        A[drop] = np.nan
    O1[drop] = False
    if nopt == 1:
        d, chi2, nc = estfn(U1, V1, R1, Z1)
        return d, O1, np.isfinite(U1)
    n = len(U1)
    rows = np.arange(n)
    used = np.isfinite(U1[:, INNER])
    order = np.argsort(~used, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(used, order, 1)
    surf = np.array(INNER)[order]
    best = None
    for oa in range(nopt):
        for ob in range(nopt):
            U, V, R, Z, O = U1.copy(), V1.copy(), R1.copy(), Z1.copy(), O1.copy()
            nskip = np.zeros(n)
            for j, opt in ((0, oa), (1, ob)):
                sj = surf[:, j]
                if opt == 1:
                    w = has[:, j] & np.isfinite(U2[rows, sj])
                    for T, T2 in ((U, U2), (V, V2), (R, R2), (Z, Z2), (O, O2)):
                        T[rows[w], sj[w]] = T2[rows[w], sj[w]]
                elif opt == 2:
                    w = has[:, j]
                    for T in (U, V, R, Z):
                        T[rows[w], sj[w]] = np.nan
                    O[rows[w], sj[w]] = False
                    nskip += w
            d, chi2, nc = estfn(U, V, R, Z)
            cost = np.where(np.isfinite(chi2), chi2, 0.0) + penalty * nskip
            un = np.isfinite(U)
            if best is None:
                best = [d, O, cost, un]
            else:
                b = cost < best[2]
                for i_, x in enumerate((d, O, cost, un)):
                    best[i_][b] = x[b]
    return best[0], best[1], best[3]


def rates(D, O, used, name):
    from check_slots import classes
    m = D["truth"][:, 0] > 0
    dis = classes(D["truth"])["displaced (production radius > 1 mm)"]
    h = D["has_own"]
    out = {}
    for si, nm in ((0, "IL1"), (1, "IL2")):
        a = m & h[:, si]
        offered = np.isfinite(D[f"{name}|U"][:, si]) & (D[f"{name}|s1"][:, si] >= THR)
        b = m & ~h[:, si] & offered
        out[f"own_kept_{nm}"] = float(O[a, si].mean())
        out[f"wrong_offer_left_empty_{nm}"] = float((~used[b, si]).mean())
        out[f"n_wrong_offer_{nm}"] = int(b.sum())
        bd = b & dis
        out[f"wrong_offer_left_empty_{nm}_displaced"] = float((~used[bd, si]).mean()) if bd.sum() else float("nan")
        out[f"n_wrong_offer_{nm}_displaced"] = int(bd.sum())
        own_top = a & D[f"{name}|O"][:, si] & offered
        out[f"own_top_choice_dropped_{nm}"] = float((~used[own_top, si]).mean())
        out[f"cluster_used_is_not_own_{nm}"] = float((used[m, si] & ~O[m, si]).sum() / max(used[m, si].sum(), 1))
    every = m & h.any(1)
    out["own_on_every_surface"] = float((O | ~h)[every].all(1).mean())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    disk_guard()
    t0 = time.time()
    tr = fu2.load(drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    F = fitc.LinFit().fit(tr)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    T4, T8 = Table(PT4), Table(PT8)
    mt = tr["truth"][:, 0] > 0
    trm = {k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}

    def cb(ids, S, K, Pinv):
        T4.add(ids, S, K, Pinv)
        T8.add(ids, S, K, Pinv)
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=cb)
    print("coefficient sets: 4 pT bins", sum(1 for k, v in T4.sum.items() if k[1] >= 0 and v[0] >= 20), "| 8 pT bins",
          sum(1 for k, v in T8.sum.items() if k[1] >= 0 and v[0] >= 20), "| pT-pooled", sum(1 for k, v in T4.sum.items() if k[1] < 0 and v[0] >= 20),
          flush=True)
    del tr, trm
    out = {}
    for r in (("rk_out_d4_n50c",) if a.short else ("rk_out_d3_n20c", "rk_out_d4_n50c")):
        D = fu2.load(drb.SPLIT["test"], [r])
        Zc = np.load(os.path.join(drb.OUT, "eval", f"partb_choice_{r}_slots8-4-8-4.npz"))
        for k in "UVRO":
            D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
        D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
        reg = lambda U, V, R, Z: (lambda o: (o[1], o[2], o[3]))(F.predict(D, U, V, R))          # noqa: E731
        gbl = lambda U, V, R, Z: M.estimate(D, U, V, R, Z)                                       # noqa: E731
        g8 = lambda U, V, R, Z: M.estimate(D, U, V, R, Z, table=T8)                              # noqa: E731
        g4 = lambda U, V, R, Z: M.estimate(D, U, V, R, Z, table=T4)                              # noqa: E731
        est = {"OT track": D["ot"].copy(), "seedlessRefit": D["refit"][:, :5].copy()}
        inf, pairs = {}, []
        tU = [D[f"truth|{k}"] for k in "UVRZ"]
        ref_t = "TRUTH-ONLY: regression-fitted (Part C ceiling)"
        est[ref_t] = D["ot"] + reg(*tU)[0]
        for nm, fn in (("TRUTH-ONLY: broken-line, coefficients per track", gbl),
                       ("TRUTH-ONLY: broken-line, fixed coefficients, 8 pT bins", g8),
                       ("TRUTH-ONLY: broken-line, fixed coefficients, 4 pT bins", g4)):
            est[nm] = D["ot"] + fn(*tU)[0]
            pairs.append((nm, ref_t))
        ref1 = "top choice: regression-fitted (Part B, N = 1)"
        for nm, fn, nopt, pen, ref in (
                (ref1, reg, 1, 0, None),
                ("top choice: broken-line, coefficients per track", gbl, 1, 0, ref1),
                ("top choice: broken-line, fixed coefficients, 8 pT bins", g8, 1, 0, ref1),
                ("inner 2 x 2: regression-fitted", reg, 2, 0, ref1),
                ("inner 2 x 2: broken-line per track", gbl, 2, 0, "top choice: broken-line, coefficients per track"),
                ("inner 3 x 3: regression-fitted, price 100", reg, 3, PRICE, ref1),
                ("inner 3 x 3: broken-line per track, price 100", gbl, 3, PRICE, "inner 3 x 3: regression-fitted, price 100"),
                ("inner 3 x 3: broken-line per track, chi2 + 9.21 per empty surface", gbl, 3, PEN,
                 "inner 3 x 3: regression-fitted, price 100"),
                ("inner 3 x 3: broken-line fixed coefficients (8 pT bins), chi2 + 9.21 per empty surface", g8, 3, PEN,
                 "inner 3 x 3: regression-fitted, price 100")):
            d, O, used = options(fn, D, "B", nopt, pen)
            est[nm] = D["ot"] + d
            inf[nm] = rates(D, O, used, "B")
            if ref:
                pairs.append((nm, ref))
        res = fitc.evaluate(D, est, 3 if a.short else a.boot, pairs=pairs)
        out[r] = {"results": res, "info": inf}
        hf, pr, dk = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
        print("#####", r)
        for n in est:
            d, z = res["d0"][n], res["z0"][n]
            x = d[hf]
            vs = (f" | d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[pr]['core_minus_vs']:+.1f}±"
                  f"{z[pr]['core_minus_vs_err']:.1f} displ {d[dk]['core_minus_vs']:+.0f}±{d[dk]['core_minus_vs_err']:.0f}") if "vs" in x else ""
            i = inf.get(n, {})
            ex = (f" | IL1 own {i['own_kept_IL1']:.3f} wrong-offer emptied {i['wrong_offer_left_empty_IL1']:.3f} "
                  f"(displ {i['wrong_offer_left_empty_IL1_displaced']:.3f}) own dropped {i['own_top_choice_dropped_IL1']:.4f} "
                  f"all {i['own_on_every_surface']:.3f}") if i else ""
            print(f"{n:86s} {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) displ {d[dk]['core']:4.0f}±{d[dk]['core_err']:2.0f} "
                  f"z0 {z[pr]['core']:5.1f}±{z[pr]['core_err']:3.1f} ({z[pr]['w95']:4.0f}){ex}{vs}")
    out["tables"] = {"sets_4_pt_bins": sum(1 for k, v in T4.sum.items() if k[1] >= 0 and v[0] >= 20),
                     "sets_8_pt_bins": sum(1 for k, v in T8.sum.items() if k[1] >= 0 and v[0] >= 20),
                     "sets_pt_pooled": sum(1 for k, v in T4.sum.items() if k[1] < 0 and v[0] >= 20),
                     "tracks_on_fixed_coefficients_8": T8.used, "tracks_on_per_track_fallback_8": T8.missed}
    print(out["tables"])
    json.dump(out, open(os.path.join(drb.OUT, "eval", "fu2b_results_dry.json" if a.short else "fu2b_results.json"), "w"), indent=1)
    print("seconds", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
