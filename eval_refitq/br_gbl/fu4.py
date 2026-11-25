"""Mixed retraining with H->tautau files: final fits, ejection-price rules on the mixed validation set, and the test
samples (TTbar 9, 10; H->tautau 5; combined), next to the previous (TTbar-only rankers) chain on the TTbar test
tracks.     DRB_SPLIT=mixed python -B fu4.py [--short]

Roles: training TTbar 1, 2, 3, 5, 7 + H->tautau 1, 2, 3; validation TTbar 8 + H->tautau 4; test TTbar 9, 10 +
H->tautau 5. H->tautau 7 and 8 are not opened. Every model here (prior, errors, regression-fitted and broken-line
tables) is derived from the training files only.
Rules fixed before the run (TRAINING_STUDY.md): rule 1 = smallest sum of the three normalised core widths among the
prices 12-75; rule 2 = the lowest price at which prompt z0 and b/c-daughter d0 are each within one paired error of
their values at price 100; both on the mixed validation set.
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
from check_slots import classes
from fu2b import PT4, rates
from fu2c import SPLIT_R, with_code
from fu3 import DI, HF, PR, PRICES, FullTable, all_options, choose, cores
from partb import THR

assert drb.PREFIX == "rkmx", "run with DRB_SPLIT=mixed"
OLD_TRAIN = [("ttbar", f) for f in (1, 2, 3, 5, 7)] + [("htt", f) for f in (1, 2, 3, 4, 5)]


def build(files):
    tr = fu2.load(files)
    F = fitc.LinFit().fit(tr)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])] for s in range(4)])
    T = FullTable(PT4, M, rmed, True)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}, tr["truth|R"][mt],
                    tr["truth|Z"][mt])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    n = {"tracks": int(mt.sum()), "tracks_htt": int((mt & (tr["sample"] == 1)).sum()),
         "sets_from_training": sum(1 for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20)}
    return F, M, T, n


def get(files, r, suffix):
    D = fu2.load(files, [r])
    Zc = np.load(os.path.join(drb.OUT, "eval", f"partb_choice_{r}_slots8-4-8-4{suffix}.npz"))
    for k in "UVRO":
        D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
    D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
    return D


def cat(A, B):
    return {k: np.concatenate([A[k], B[k]]) for k in A if isinstance(A[k], np.ndarray) and k in B}


def population(D, r, files):
    m = D["truth"][:, 0] > 0
    c = classes(D["truth"])
    ev = np.unique(D["sample"] * 10 ** 6 + D["ids"][:, 0] * 1000 + D["ids"][:, 1])
    pt = D["ids"][m, 3]
    nout = np.concatenate([np.load(os.path.join(drb.OUT, "eval", f"step1_{r}_{s}_f{f:02d}.npz"))["nouter"] for s, f in files])
    return {"events": int(len(ev)), "tracks_per_event": float(len(m) / len(ev)), "matched_share": float(m.mean()),
            "pt_median": float(np.median(pt)), "pt_above_5": float((pt > 5).mean()), "pt_above_10": float((pt > 10).mean()),
            "abs_eta_above_1p3": float((np.abs(D["ids"][m, 4]) > 1.3).mean()),
            "displaced_share": float(c[DI].sum() / m.sum()), "bc_daughter_share": float(c[HF].sum() / m.sum()),
            "hard_interaction_share": float((D["truth"][m, 10] > 0).mean()),
            "n_bc": int(c[HF].sum()), "n_prompt": int(c[PR].sum()), "n_displaced": int(c[DI].sum()),
            "own_cluster_on_IL1_share_of_matched": float(D["has_own"][m, 0].mean()),
            "step1_class_0_1_2": [float((np.minimum(nout[m], 2) == k).mean()) for k in range(3)],
            "seedlessRefit_core": [float(drb.core((D["refit"][:, 0] - D["truth"][:, 2])[c[HF]]) * 1e4),
                                   float(drb.core((D["refit"][:, 1] - D["truth"][:, 3])[c[PR]]) * 1e4),
                                   float(drb.core((D["refit"][:, 0] - D["truth"][:, 2])[c[DI]]) * 1e4)]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--ranker", default="rkmx_out_d4_n50c")
    ap.add_argument("--previous", action="store_true", help="only the previous chain on the TTbar test tracks")
    a = ap.parse_args()
    disk_guard()
    t0 = time.time()
    nb = 3 if a.short else 200
    if a.previous:
        return previous(nb)
    F, M, T, ninfo = build(drb.SPLIT["train"][:1] + drb.SPLIT["train_htt"][:1] if a.short else drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    print("mixed training:", ninfo, flush=True)
    out = {"training": ninfo}
    fixm = lambda Dx: (lambda U, V, R, Z: M.estimate(with_code(Dx, R), U, V, R, Z, table=T))       # noqa: E731
    for r in (a.ranker,):
        res_r = {}
        # ------------------------------------------------ validation: curves per sample and combined, the two picks
        Dv = {"TTbar": get(drb.SPLIT["val"], r, "_val"), "H->tautau": get(drb.SPLIT["val_htt"], r, "_val_htt")}
        Dv["combined"] = cat(Dv["TTbar"], Dv["H->tautau"])
        cmb = all_options(fixm(Dv["combined"]), Dv["combined"], "B")
        n1 = len(Dv["TTbar"]["ot"])
        part = {"TTbar": slice(0, n1), "H->tautau": slice(n1, None), "combined": slice(None)}
        curves = {}
        est = {"seedlessRefit": Dv["combined"]["refit"][:, :5].copy()}
        for pr_ in PRICES:
            d, O, used = choose(cmb, pr_, 3)
            est[f"{pr_:g}"] = Dv["combined"]["ot"] + d
            for lab, sl in part.items():
                Ds = Dv[lab]
                c3 = cores(Ds, d[sl])
                cl = classes(Ds["truth"])
                ref = (drb.core((Ds["refit"][:, 0] - Ds["truth"][:, 2])[cl[HF]]) * 1e4, drb.core((Ds["refit"][:, 1] - Ds["truth"][:, 3])[cl[PR]]) * 1e4,
                       drb.core((Ds["refit"][:, 0] - Ds["truth"][:, 2])[cl[DI]]) * 1e4)
                rt = rates(Ds, O[sl], used[sl], "B")
                curves.setdefault(lab, {})[f"{pr_:g}"] = {
                    "bc_d0": c3[0], "prompt_z0": c3[1], "displaced_d0": c3[2], "score": float(sum(x / y for x, y in zip(c3, ref))),
                    "seedlessRefit": [float(x) for x in ref], "wrong_IL1_offer_left_out": rt["wrong_offer_left_empty_IL1"],
                    "own_IL1_top_choice_dropped": rt["own_top_choice_dropped_IL1"], "n_wrong_offer_IL1": rt["n_wrong_offer_IL1"]}
        pick1 = min((k for k in PRICES if 9.21 < k < 100.0), key=lambda k: curves["combined"][f"{k:g}"]["score"])
        ev = fitc.evaluate(Dv["combined"], est, nb, pairs=[(f"{k:g}", "100") for k in PRICES if k != 100.0])
        paired = {}
        pick2 = 100.0
        for k in sorted(PRICES):
            if k >= 100.0:
                break
            z, d0 = ev["z0"][f"{k:g}"][PR], ev["d0"][f"{k:g}"][HF]
            paired[f"{k:g}"] = {"z0_minus_100": z["core_minus_vs"], "z0_err": z["core_minus_vs_err"],
                                "d0_minus_100": d0["core_minus_vs"], "d0_err": d0["core_minus_vs_err"]}
        for k in sorted(PRICES):
            if k < 100.0 and paired[f"{k:g}"]["z0_minus_100"] <= paired[f"{k:g}"]["z0_err"] and \
                    paired[f"{k:g}"]["d0_minus_100"] <= paired[f"{k:g}"]["d0_err"]:
                pick2 = k
                break
        res_r["validation_curves"], res_r["validation_paired_vs_100"] = curves, paired
        res_r["pick_rule1"], res_r["pick_rule2"] = pick1, pick2
        print("#####", r, "| rule 1 pick", pick1, "| rule 2 pick", pick2)
        for lab in part:
            print("  validation", lab, "(price: b/c d0, prompt z0, displaced d0 | wrong IL1 offers left out, own dropped | score)")
            for k, v in curves[lab].items():
                pz = paired.get(k, {})
                ex = f" | vs 100: z0 {pz['z0_minus_100']:+.1f}±{pz['z0_err']:.1f} d0 {pz['d0_minus_100']:+.1f}±{pz['d0_err']:.1f}" if (pz and lab == "combined") else ""
                print(f"    {k:>5}: {v['bc_d0']:5.1f} {v['prompt_z0']:6.1f} {v['displaced_d0']:5.0f} | {v['wrong_IL1_offer_left_out']:.3f} "
                      f"{v['own_IL1_top_choice_dropped']:.4f} | {v['score']:.3f}{ex}")
        del Dv, cmb, est
        # ------------------------------------------------ test: per sample and combined
        Dt = {"TTbar": get(drb.SPLIT["test"], r, ""), "H->tautau": get(drb.SPLIT["test_htt"], r, "_test_htt")}
        Dt["combined"] = cat(Dt["TTbar"], Dt["H->tautau"])
        res_r["population"] = {"TTbar": population(Dt["TTbar"], r, drb.SPLIT["test"]),
                               "H->tautau": population(Dt["H->tautau"], r, drb.SPLIT["test_htt"])}
        cmb = all_options(fixm(Dt["combined"]), Dt["combined"], "B")
        n1 = len(Dt["TTbar"]["ot"])
        part = {"TTbar": slice(0, n1), "H->tautau": slice(n1, None), "combined": slice(None)}
        variants = [("ladder-bit tables, top choice", 1, 0.0), ("ladder-bit tables, inner 2 x 2", 2, 0.0),
                    ("ladder-bit tables, inner 3 x 3, price 100", 3, 100.0), ("ladder-bit tables, inner 3 x 3, 9.21", 3, 9.21),
                    (f"ladder-bit tables, inner 3 x 3, rule 1 pick ({pick1:g})", 3, pick1),
                    (f"ladder-bit tables, inner 3 x 3, rule 2 pick ({pick2:g})", 3, pick2)]
        chosen = {nm: choose(cmb, pr_, nopt) for nm, nopt, pr_ in variants}
        dreg = fitc.combos(F, Dt["combined"], "B", 0, THR)[0]
        tU = [Dt["combined"][f"truth|{k}"] for k in "UVRZ"]
        dtruth = fixm(Dt["combined"])(*tU)[0]
        res_r["test"] = {}
        for lab, sl in part.items():
            Ds = Dt[lab]
            est = {"OT track": Ds["ot"].copy(), "seedlessRefit": Ds["refit"][:, :5].copy(),
                   "regression-fitted, top choice": Ds["ot"] + dreg[sl],
                   "TRUTH-ONLY: ladder-bit tables, true own clusters": Ds["ot"] + dtruth[sl]}
            inf, pairs = {}, []
            for nm, (d, O, used) in chosen.items():
                est[nm] = Ds["ot"] + d[sl]
                inf[nm] = rates(Ds, O[sl], used[sl], "B")
                pairs.append((nm, "regression-fitted, top choice"))
            if lab == "TTbar" and not a.short:
                np.savez(os.path.join(drb.OUT, "eval", f"fu4_ttbar_test_estimates_{r}.npz"),
                         top=est["ladder-bit tables, top choice"], p100=est["ladder-bit tables, inner 3 x 3, price 100"])
            res_r["test"][lab] = {"results": fitc.evaluate(Ds, est, nb, pairs=pairs), "info": inf}
            print("  test", lab)
            R_ = res_r["test"][lab]["results"]
            for n in est:
                dd, z = R_["d0"][n], R_["z0"][n]
                i = inf.get(n, {})
                ex = (f" | IL1 own {i['own_kept_IL1']:.3f} wrong left out {i['wrong_offer_left_empty_IL1']:.3f} own dropped "
                      f"{i['own_top_choice_dropped_IL1']:.4f}") if i else ""
                print(f"    {n:58s} {dd[HF]['core']:5.1f}±{dd[HF]['core_err']:3.1f} ({dd[HF]['w95']:4.0f}) displ {dd[DI]['core']:4.0f}±{dd[DI]['core_err']:2.0f} "
                      f"({dd[DI]['w95']:5.0f}) z0 {z[PR]['core']:5.1f}±{z[PR]['core_err']:3.1f} ({z[PR]['w95']:4.0f}){ex}")
        out[r] = res_r
        del Dt, cmb
    out["sets_model_computed_mixed"] = T.n_synth
    json.dump(out, open(os.path.join(drb.OUT, "eval", f"fu4_results_{a.ranker}{'_dry' if a.short else ''}.json"), "w"), indent=1)
    print("model-computed sets", T.n_synth, "| seconds", round(time.time() - t0, 1), flush=True)


def previous(nb):
    """The previous chain (TTbar-only rankers; tables from TTbar + H->tautau 1-5) on the TTbar test tracks, paired
    with the mixed chain's stored estimates."""
    out = {}
    FA, MA, TA, nA = build(OLD_TRAIN)
    out["previous_chain_training"] = nA
    for r_old, r_new in (("rk_out_d3_n20c", "rkmx_out_d3_n20c"), ("rk_out_d4_n50c", "rkmx_out_d4_n50c")):
        D = get(drb.SPLIT["test"], r_old, "")
        K = np.load(os.path.join(drb.OUT, "eval", f"fu4_ttbar_test_estimates_{r_new}.npz"))
        fixa = lambda U, V, R, Z: MA.estimate(with_code(D, R), U, V, R, Z, table=TA)             # noqa: E731
        cmb = all_options(fixa, D, "B")
        est = {"seedlessRefit": D["refit"][:, :5].copy()}
        pairs = []
        for nm, nopt, pr_, key in (("top choice", 1, 0.0, "top"), ("inner 3 x 3, price 100", 3, 100.0, "p100")):
            d, O, used = choose(cmb, pr_, nopt)
            est[f"previous chain: {nm}"] = D["ot"] + d
            est[f"mixed training: {nm}"] = K[key]
            pairs.append((f"mixed training: {nm}", f"previous chain: {nm}"))
        ev = fitc.evaluate(D, est, nb, pairs=pairs)
        out[r_new] = ev
        print("#####", r_new, "TTbar test: mixed training against the previous chain (paired)")
        for n in est:
            dd, z = ev["d0"][n], ev["z0"][n]
            x = dd[HF]
            vs = (f" | d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[PR]['core_minus_vs']:+.1f}±{z[PR]['core_minus_vs_err']:.1f} "
                  f"displ {dd[DI]['core_minus_vs']:+.0f}±{dd[DI]['core_minus_vs_err']:.0f}") if "vs" in x else ""
            print(f"    {n:40s} {x['core']:5.1f}±{x['core_err']:3.1f} displ {dd[DI]['core']:4.0f}±{dd[DI]['core_err']:2.0f} z0 {z[PR]['core']:5.1f}±{z[PR]['core_err']:3.1f}{vs}")
        del D, cmb
    json.dump(out, open(os.path.join(drb.OUT, "eval", "fu4_previous_chain.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
