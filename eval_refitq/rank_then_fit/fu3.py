"""Hardware-form line of follow-up 2: fixed broken-line tables with the ladder bit, with model-computed sets where
the training tracks do not fill a bin (no track on per-track coefficients); the inner 2 x 2 and 3 x 3 on them; a
scan of the leave-out price on the VALIDATION file; a chi2-probability diagnostic on the true clusters.

  python -B fu3.py [--short]
Price pick, fixed before the full run (2026-11-22 06:02 CST): among the scanned prices strictly between 9.21 and 100
(12, 16, 20, 30, 50, 75), the one that minimises, on the validation file (TTbar 8), the sum of the three core widths
(b/c-daughter d0, prompt z0, displaced d0) each divided by seedlessRefit's on that file. Test files are quoted once.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
from scipy.stats import chi2 as CHI2

import drb
import fitc
import fu2
from build_table import disk_guard
from check_slots import classes
from drb import FC
from fu2b import PT4, rates
from fu2c import SPLIT_R, LadderTable, with_code
from partb import INNER, THR

PRICES = [9.21, 12.0, 16.0, 20.0, 30.0, 50.0, 75.0, 100.0, 150.0, 200.0]
PT_REP = {-1: 3.0, 0: 2.4, 1: 3.8, 2: 6.8, 3: 15.0}
DISC_Z = {4: 25.65, 5: 32.65, 6: 41.57, 7: 52.97}
HF, PR, DI = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"


class FullTable(LadderTable):
    """Ladder-bit table; a bin without 20 training tracks gets a set computed from the model at the bin centre."""

    def __init__(self, edges, M, rmed, synth=True):
        super().__init__(edges)
        self.M, self.rmed, self.synth, self.n_synth, self.synth_rows = M, rmed, synth, 0, []

    def make(self, e, p_, pat):
        code = e // 100
        eta = (e % 100 + 0.5) * 0.1
        tl, pt = np.sinh(eta), PT_REP[p_]
        S = [s for s in range(8) if pat >> s & 1]
        Ks, Ps = [], []
        for q in (1.0, -1.0):
            P = np.array([[0.0, 0.0, q * 0.0114257 / pt, 0.0, tl]])
            U = np.full((1, 8), np.nan)
            R, Z = np.full((1, 8), np.nan), np.full((1, 8), np.nan)
            for s in S:
                if s < 4:
                    R[0, s] = self.rmed[s, code >> s & 1]
                    Z[0, s] = FC.z_at_r(R[0, s], 0.0, tl, P[0, 2])
                else:
                    from fu2c import DISC_BITS, ZPLANE
                    Z[0, s] = ZPLANE[s - 4][(code >> (4 + 2 * (s - 4))) & 3] if DISC_BITS else DISC_Z[s]
                    r = FC.r_at_z(Z[0, s], 0.0, tl, P[0, 2])
                    R[0, s] = r if np.isfinite(r) else 8.0
                U[0, s] = 0.0
            D = {"ot": P, "ids": np.array([[0, 0, 0, pt, eta, code]])}
            got = []
            self.M._estimate(D, U, U.copy(), R, Z, None, None, False, (0, 1), cb=lambda ids, S_, K, Pinv: got.append((K[0], Pinv[0])))
            Ks.append(got[0][0]), Ps.append(got[0][1])
        self.n_synth += 1
        return [1000, 1000 * (Ks[0] + Ks[1]) / 2, 1000 * (Ps[0] + Ps[1]) / 2]

    def __call__(self, ids, pat, S, K, Pinv):
        K, Pinv = K.copy(), Pinv.copy()
        for code in np.unique(ids[:, 5]):
            kc = np.flatnonzero(ids[:, 5] == code)
            self._code = int(code)
            eb, pb, sg = self.keys(ids[kc])
            fin, fout = self.flips(S, sg)
            for e, p_ in set(zip(eb.tolist(), pb.tolist())):
                k = (eb == e) & (pb == p_)
                a = self.sum.get((e, p_, pat))
                if a is None or a[0] < 20:
                    if not self.synth:
                        a = self.sum.get((e, -1, pat))
                        if a is None or a[0] < 20:
                            self.missed += int(k.sum())
                            self.synth_rows.append(ids[kc[k], :3])
                            continue
                    else:
                        a = self.sum[(e, p_, pat)] = self.make(e, p_, pat)
                        self.sum[(e, p_, pat)].append("model")
                    if self.synth:
                        self.synth_rows.append(ids[kc[k], :3])
                elif len(a) > 3:
                    self.synth_rows.append(ids[kc[k], :3])
                self.used += int(k.sum())
                K[kc[k]] = (a[1] / a[0])[None] * fout[k][:, :, None] * fin[k][:, None, :]
                Pinv[kc[k]] = (a[2] / a[0])[None] * fin[k][:, :, None] * fin[k][:, None, :]
        return K, Pinv


def all_options(estfn, D, name):
    """The 9 combinations on the two innermost used inner surfaces: per combination d, chi2, O, used, nskip, (oa, ob)."""
    U1, V1, R1, Z1, O1 = (D[f"{name}|{k}"].copy() for k in "UVRZO")
    U2, V2, R2, Z2, O2 = (D[f"{name}|2|{k}"] for k in "UVRZO")
    drop = ~(D[name + "|s1"] >= THR)
    for A in (U1, V1, R1, Z1):
        A[drop] = np.nan
    O1[drop] = False
    n = len(U1)
    rows = np.arange(n)
    used = np.isfinite(U1[:, INNER])
    order = np.argsort(~used, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(used, order, 1)
    surf = np.array(INNER)[order]
    out = []
    for oa in range(3):
        for ob in range(3):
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
            out.append((d, np.where(np.isfinite(chi2), chi2, 0.0), O, np.isfinite(U), nskip, (oa, ob)))
    return out


def choose(combos, price, nopt):
    best = None
    for d, chi2, O, used, nskip, (oa, ob) in combos:
        if oa >= nopt or ob >= nopt:
            continue
        cost = chi2 + price * nskip
        if best is None:
            best = [d.copy(), O.copy(), cost.copy(), used.copy()]
        else:
            b = cost < best[2]
            for i_, x in enumerate((d, O, cost, used)):
                best[i_][b] = x[b]
    return best[0], best[1], best[3]


def cores(D, d):
    c = classes(D["truth"])
    e = D["ot"] + d
    return (float(drb.core((e[:, 0] - D["truth"][:, 2])[c[HF]]) * 1e4), float(drb.core((e[:, 1] - D["truth"][:, 3])[c[PR]]) * 1e4),
            float(drb.core((e[:, 0] - D["truth"][:, 2])[c[DI]]) * 1e4))


def attach(D, r, val=False):
    Zc = np.load(os.path.join(drb.OUT, "eval", f"partb_choice_{r}_slots8-4-8-4{'_val' if val else ''}.npz"))
    for k in "UVRO":
        D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
    D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
    return D


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    a = ap.parse_args()
    disk_guard()
    t0 = time.time()
    tr = fu2.load(drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    F = fitc.LinFit().fit(tr)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])] for s in range(4)])
    TF, TP = FullTable(PT4, M, rmed, True), FullTable(PT4, M, rmed, False)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}, tr["truth|R"][mt])

    def cb(ids, S, K, Pinv):
        TF.add(ids, S, K, Pinv)
        TP.add(ids, S, K, Pinv)
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=cb)
    n_train_sets = sum(1 for k, v in TF.sum.items() if k[1] >= 0 and v[0] >= 20)
    print("ladder radii (inner, outer) [cm]", rmed.round(2).tolist(), "| sets from training tracks", n_train_sets, flush=True)
    del tr, trm
    out = {"sets_from_training": n_train_sets, "ladder_radii": rmed.tolist()}
    for r in (("rk_out_d4_n50c",) if a.short else ("rk_out_d3_n20c", "rk_out_d4_n50c")):
        res_r = {}
        fix = lambda Dx: (lambda U, V, R, Z: M.estimate(with_code(Dx, R), U, V, R, Z, table=TF))      # noqa: E731
        # ---- price scan on the validation file
        Dv = attach(fu2.load(drb.SPLIT["val"], [r]), r, val=True)
        cv = classes(Dv["truth"])
        refv = (drb.core((Dv["refit"][:, 0] - Dv["truth"][:, 2])[cv[HF]]) * 1e4, drb.core((Dv["refit"][:, 1] - Dv["truth"][:, 3])[cv[PR]]) * 1e4,
                drb.core((Dv["refit"][:, 0] - Dv["truth"][:, 2])[cv[DI]]) * 1e4)
        cmb = all_options(fix(Dv), Dv, "B")
        scan = {}
        for pr_ in PRICES:
            d, O, used = choose(cmb, pr_, 3)
            c3 = cores(Dv, d)
            rt = rates(Dv, O, used, "B")
            scan[pr_] = {"bc_d0": c3[0], "prompt_z0": c3[1], "displaced_d0": c3[2], "score": sum(x / y for x, y in zip(c3, refv)),
                         "wrong_IL1_offer_left_out": rt["wrong_offer_left_empty_IL1"], "own_IL1_top_choice_dropped": rt["own_top_choice_dropped_IL1"],
                         "own_kept_IL1": rt["own_kept_IL1"]}
        pick = min((k for k in scan if 9.21 < k < 100.0), key=lambda k: scan[k]["score"])
        res_r["validation_scan"] = {str(k): v for k, v in scan.items()}
        res_r["validation_pick"] = pick
        res_r["validation_seedlessRefit"] = refv
        print("#####", r, "validation scan (price: b/c d0, prompt z0, displaced d0 | wrong IL1 offers left out, own IL1 dropped)")
        for k, v in scan.items():
            print(f"   {k:6.2f}: {v['bc_d0']:5.1f} {v['prompt_z0']:6.1f} {v['displaced_d0']:5.0f} | {v['wrong_IL1_offer_left_out']:.3f} "
                  f"{v['own_IL1_top_choice_dropped']:.4f} | score {v['score']:.3f}" + ("  <- pick" if k == pick else ""))
        del Dv, cmb
        # ---- test files
        D = attach(fu2.load(drb.SPLIT["test"], [r]), r)
        reg = lambda U, V, R, Z: (lambda o: (o[1], o[2], o[3]))(F.predict(D, U, V, R))                 # noqa: E731
        est = {"OT track": D["ot"].copy(), "seedlessRefit": D["refit"][:, :5].copy()}
        inf, pairs = {}, []
        tU = [D[f"truth|{k}"] for k in "UVRZ"]
        dt_pt, chi_pt, nc_pt = M.estimate(D, *tU)
        TF.synth_rows, TP.synth_rows = [], []
        dt_fx, chi_fx, nc_fx = fix(D)(*tU)
        rows_model_truth = np.concatenate(TF.synth_rows) if TF.synth_rows else np.zeros((0, 3))
        est["TRUTH-ONLY: regression-fitted"] = D["ot"] + reg(*tU)[0]
        est["TRUTH-ONLY: broken-line per track"] = D["ot"] + dt_pt
        est["TRUTH-ONLY: broken-line fixed ladder-bit tables, all sets fixed"] = D["ot"] + dt_fx
        pairs.append(("TRUTH-ONLY: broken-line fixed ladder-bit tables, all sets fixed", "TRUTH-ONLY: regression-fitted"))
        # tracks on model-computed sets: their widths per track vs fixed
        key = lambda x: (x[:, 0] * 1e7 + x[:, 1] * 1e4 + x[:, 2]).astype(np.int64)                    # noqa: E731
        on_model = np.isin(key(D["ids"]), key(rows_model_truth)) & (D["truth"][:, 0] > 0)
        sub = {}
        for lab, dd in (("per track", dt_pt), ("model-computed fixed set", dt_fx)):
            e = D["ot"] + dd
            sub[lab] = {"d0_core_um": float(drb.core((e[:, 0] - D["truth"][:, 2])[on_model]) * 1e4),
                        "z0_core_um": float(drb.core((e[:, 1] - D["truth"][:, 3])[on_model]) * 1e4)}
        res_r["truth_tracks_on_model_sets"] = {"share": float(on_model.sum() / (D["truth"][:, 0] > 0).sum()), "n": int(on_model.sum()), **sub}
        # chi2 probability diagnostic on the true clusters
        m = (D["truth"][:, 0] > 0) & (nc_pt > 0)
        diag = {}
        pt = D["ids"][:, 3]
        for lab, ch, nc in (("per track", chi_pt, nc_pt), ("fixed ladder-bit tables", chi_fx, nc_fx)):
            pv = CHI2.sf(np.nan_to_num(ch, nan=0.0), np.maximum(nc, 1))
            dd = {}
            for sel_lab, sel in [("all", m)] + [(f"{k} surfaces", m & (nc == 2 * k)) for k in (1, 2, 3, 4, 5, 6)] + \
                    [("pT 2-3 GeV", m & (pt < 3)), ("pT above 10 GeV", m & (pt >= 10)),
                     ("prompt", m & classes(D["truth"])[PR]), ("displaced", m & classes(D["truth"])[DI])]:
                if sel.sum() < 100:
                    continue
                dd[sel_lab] = {"n": int(sel.sum()), "p_below_0.01": float((pv[sel] < 0.01).mean()), "p_below_0.001": float((pv[sel] < 0.001).mean()),
                               "p_below_0.5": float((pv[sel] < 0.5).mean()), "chi2_per_coord_median": float(np.median((ch / np.maximum(nc, 1))[sel]))}
            diag[lab] = dd
        res_r["chi2_probability_true_clusters"] = diag
        TF.synth_rows = []
        cmb = all_options(fix(D), D, "B")
        rows_model_top = np.concatenate(TF.synth_rows) if TF.synth_rows else np.zeros((0, 3))
        ref1 = "top choice: regression-fitted (Part B)"
        d, O, used = fitc.combos(F, D, "B", 0, THR)[0], None, None
        est[ref1] = D["ot"] + d
        for nm, nopt, pr_ in (("top choice: broken-line fixed ladder-bit tables", 1, 0.0), ("inner 2 x 2: broken-line fixed ladder-bit tables", 2, 0.0),
                              ("inner 3 x 3: fixed tables, price 100 (frozen)", 3, 100.0), ("inner 3 x 3: fixed tables, chi2 + 9.21", 3, 9.21),
                              (f"inner 3 x 3: fixed tables, price {pick:g} (CHOSEN ON THE VALIDATION FILE)", 3, pick)):
            d, O, used = choose(cmb, pr_, nopt)
            est[nm] = D["ot"] + d
            inf[nm] = rates(D, O, used, "B")
            pairs.append((nm, ref1))
        res_r["share_of_evaluations_on_model_sets_9_combinations"] = float(len(np.unique(key(rows_model_top))) / len(D["ids"]))
        res = fitc.evaluate(D, est, 3 if a.short else 200, pairs=pairs)
        res_r["results"], res_r["info"] = res, inf
        out[r] = res_r
        print("truth tracks on model-computed sets:", res_r["truth_tracks_on_model_sets"])
        for lab, dd in diag.items():
            print("chi2 probability,", lab, {k: (round(v["p_below_0.01"], 3), round(v["p_below_0.001"], 3), round(v["chi2_per_coord_median"], 2)) for k, v in dd.items()})
        for n in est:
            dd, z = res["d0"][n], res["z0"][n]
            x = dd[HF]
            vs = (f" | d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[PR]['core_minus_vs']:+.1f}±"
                  f"{z[PR]['core_minus_vs_err']:.1f} displ {dd[DI]['core_minus_vs']:+.0f}±{dd[DI]['core_minus_vs_err']:.0f}") if "vs" in x else ""
            i = inf.get(n, {})
            ex = (f" | IL1 own {i['own_kept_IL1']:.3f} wrong left out {i['wrong_offer_left_empty_IL1']:.3f} own dropped "
                  f"{i['own_top_choice_dropped_IL1']:.4f} all {i['own_on_every_surface']:.3f}") if i else ""
            print(f"{n:72s} {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) displ {dd[DI]['core']:4.0f}±{dd[DI]['core_err']:2.0f} ({dd[DI]['w95']:5.0f}) "
                  f"z0 {z[PR]['core']:5.1f}±{z[PR]['core_err']:3.1f} ({z[PR]['w95']:4.0f}){ex}{vs}")
    out["sets_model_computed"] = TF.n_synth
    print("model-computed sets added:", TF.n_synth, "| total", n_train_sets + TF.n_synth, "| seconds", round(time.time() - t0, 1), flush=True)
    json.dump(out, open(os.path.join(drb.OUT, "eval", "fu3_results_dry.json" if a.short else "fu3_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
