"""Summary of the quantised-input vertexing rerun -> results/quant_summary_<tag>.json
(+ printed tables). PRELIMINARY / exploratory: 800 test events, 3 seeds.

  codecs   per d0 encoding: local LSB at |d0| = 0 / 100 um / 1 mm / 1 cm, reach,
           rms / max reconstruction error on the test-event prompt tracks
  z        numpy FastHisto (pt, pt x P(clean) [float and 3-bit]) per scheme; NN
           arms from quant_study.py (mean +- std over seeds, paired seed deltas
           vs float, 68% event-bootstrap interval of the seed-averaged delta)
  xy       numpy LSQ (pilot configurations) per d0 scheme; NN xy-head arms; the
           d0-wrt-PV uses the QUANTISED d0 (what a downstream tagger would see)
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)
from analyze import SIG_HAT_FLOOR_UM, agg, boot_delta, fh, lsq_xy_ev, lut_sigma, outer_scores  # noqa: E402
from quant_formats import QuantileLUT, codec_properties, d0_codec, scheme_tracks, scores_2feat  # noqa: E402
from quant_study import OUT, SEEDS, XY_SCHEMES  # noqa: E402
from track_mvas import N_FOLDS, SCRATCH, event_folds, load  # noqa: E402
from vertex_study import D0_GATE, Coll, assoc_auc, downstream, xymetrics, zmetrics  # noqa: E402

Z_KEYS = ("sigma_mad_um", "rms_um", "core_rms_um", "tail_frac_gt1mm", "eff_0p5mm", "assoc_auc")
XY_KEYS = ("x_sigma_mad_um", "y_sigma_mad_um", "r_rms_um", "d0_wrt_pv_sigma68_um", "pv_induced_d0_err_rms_um")


def fold_beamspot(E, folds, ev):
    out = [np.zeros(len(folds)) for _ in range(4)]
    for k in range(N_FOLDS):
        tr, te = folds != k, folds == k
        out[0][te], out[1][te] = E["gen_x"][tr].mean(), E["gen_y"][tr].mean()
        out[2][te], out[3][te] = E["gen_x"][tr].std(), E["gen_y"][tr].std()
    return [o[ev] for o in out]


def nn_block(study, coll, scheme, sm, arm):
    fs = [f"{OUT}/pred_{study}_{coll}_{scheme}_{sm}_{arm}_s{s}.npz" for s in SEEDS]
    have = [(s, f) for s, f in zip(SEEDS, fs) if os.path.exists(f)]
    return {s: np.load(f) for s, f in have}


def main(tag="cnn10"):
    T0, E = load(f"{SCRATCH}/vtx_dataset_{tag}.npz")
    S = np.load(f"{SCRATCH}/track_mva_scores_{tag}.npz")
    folds = event_folds(E)
    ev = folds >= 0
    gz, gx, gy = E["gen_z"][ev], E["gen_x"][ev], E["gen_y"][ev]
    J = {"n_test_events": int(ev.sum()), "seeds": list(SEEDS), "codecs": {}, "z": {}, "xy": {}}
    te_trk = folds[T0["evt"]] >= 0

    # ------------------------------------------------------------ codecs
    for coll, p in (("refit", "r_"), ("base", "b_")):
        d = T0[p + "d0"]
        lut = QuantileLUT(d[~te_trk])
        J["codecs"][coll] = {}
        for name in ("lin", "r0.05", "r0.1", "r0.2", "r0.4", "mulaw", "sqrt", "quantile"):
            f = d0_codec(name, lut)
            pr = codec_properties(f, d[te_trk & (np.abs(d) < D0_GATE)])
            pr["rms_err_lt200um_um"] = codec_properties(f, d[te_trk & (np.abs(d) < 0.02)])["rms_err_prompt_um"]
            J["codecs"][coll][name] = pr

    # ------------------------------------------------------------ z
    for coll in ("refit", "base"):
        Z = J["z"][coll] = {}
        for scheme in ("float", "word_lin", "word_lin_tqfloat"):
            T, _ = scheme_tracks(T0, E, scheme, coll, folds)
            C = Coll(T, E, coll, S[f"{coll}_scores"]).subset(ev)
            y = (C.g(T["b_tpFromHardInteraction"]) > 0).astype(float)
            z0 = C.col("z0")
            if scheme != "word_lin_tqfloat":
                O = outer_scores(Coll(T, E, coll, S[f"{coll}_scores"]), folds)[ev]
                O3 = outer_scores(Coll(T, E, coll, scores_2feat(S[f"{coll}_scores"], T0, folds, True)), folds)[ev]
                for wn, we in (("pt", None), ("ptxPclean", O[..., 0]), ("ptxPclean3b", O3[..., 0])):
                    zfh, _ = fh(C, w_extra=we)
                    Z[f"fasthisto_{wn}_{scheme}"] = {**zmetrics(zfh, gz),
                                                     "assoc_auc": assoc_auc(-np.abs(z0 - zfh[:, None]), y, C.mask)}
            for sm in ("full", "2f", "2q3"):
                for arm in ("stock", "mva"):
                    P = nn_block("z", coll, scheme, sm, arm)
                    if not P:
                        continue
                    per = {s: {**zmetrics(P[s]["z"][ev], gz), "assoc_auc": assoc_auc(P[s]["assoc"][ev], y, C.mask)}
                           for s in P}
                    key = f"e2e_{arm}_{scheme}_{sm}"
                    Z[key] = {"seeds": sorted(P), **agg([per[s] for s in sorted(P)])}
                    Z[key]["_per"] = per
                    Z[key]["_pred"] = {s: (P[s]["z"][ev], P[s]["assoc"][ev]) for s in P}
                    Z[key]["_y"] = (y, C.mask)
        # paired deltas vs float (same arm, same seeds)
        for key in [k for k in Z if k.startswith("e2e_")]:
            arm = key.split("_")[1]
            ref = f"e2e_{arm}_float_full"
            if key == ref or ref not in Z:
                continue
            seeds = [s for s in Z[key]["_per"] if s in Z[ref]["_per"]]
            d = {}
            for k in Z_KEYS:
                dl = [Z[key]["_per"][s][k] - Z[ref]["_per"][s][k] for s in seeds]
                d[k] = [float(np.mean(dl)), float(np.std(dl))]
            za = [Z[key]["_pred"][s][0] for s in seeds]; zr = [Z[ref]["_pred"][s][0] for s in seeds]
            d["boot68_sigma_mad_um"] = boot_delta(lambda z, ix: zmetrics(z[ix], gz[ix])["sigma_mad_um"], za, zr, 200)
            # the padded track slots are pt-ordered, and the word changes pt: each arm
            # carries its own (label, mask) layout
            aa = [(Z[key]["_pred"][s][1], *Z[key]["_y"]) for s in seeds]
            ar = [(Z[ref]["_pred"][s][1], *Z[ref]["_y"]) for s in seeds]
            d["boot68_assoc_auc"] = boot_delta(lambda t, ix: assoc_auc(t[0][ix], t[1][ix], t[2][ix]), aa, ar, 50)
            Z[key]["delta_vs_float"] = d
        for key in list(Z):
            if isinstance(Z[key], dict):
                for k in ("_per", "_pred", "_y"):
                    Z[key].pop(k, None)

    # ------------------------------------------------------------ xy (refit)
    coll = "refit"
    X = J["xy"][coll] = {}
    bsx, bsy, sbx, sby = fold_beamspot(E, folds, ev)
    lam_bs = (1.0 / sbx[:, None] ** 2, 1.0 / sby[:, None] ** 2)
    per_all, pred_all = {}, {}
    for scheme in XY_SCHEMES:
        T, _ = scheme_tracks(T0, E, scheme, coll, folds)
        Cf = Coll(T, E, coll, S[f"{coll}_scores"])
        C = Cf.subset(ev)
        y = (C.g(T["b_tpFromHardInteraction"]) > 0).astype(float)
        O = outer_scores(Cf, folds)[ev]
        O3 = outer_scores(Coll(T, E, coll, scores_2feat(S[f"{coll}_scores"], T0, folds, True)), folds)[ev]
        sig_lut = lut_sigma(Cf, folds)[ev]
        d0, phi = C.col("d0"), C.col("phi")
        gate = (np.abs(d0) < D0_GATE) & (C.mask > 0)
        d0c = d0 - (bsx[:, None] * np.sin(phi) - bsy[:, None] * np.cos(phi))
        _, win = fh(C)
        sel = win & gate
        sh = np.maximum(np.exp(O[..., 3]), SIG_HAT_FLOOR_UM) * 1e-4
        sh3 = np.maximum(np.exp(O3[..., 3]), SIG_HAT_FLOOR_UM) * 1e-4
        cfgs = {"lsq_unit_robust": (np.ones_like(d0), (0.0, 0.0)),
                "lsq_lut_robust_bsprior": (1.0 / sig_lut ** 2, lam_bs),
                "lsq_mvasd0_robust_bsprior": (1.0 / sh ** 2, lam_bs),
                "lsq_mvapcleansd0_robust_bsprior": (O[..., 0] / sh ** 2, lam_bs),
                "lsq_mvasd0_3b_robust_bsprior": (1.0 / sh3 ** 2, lam_bs),
                "lsq_mvapcleansd0_3b_robust_bsprior": (O3[..., 0] / sh3 ** 2, lam_bs)}
        if scheme == "float":
            X["beamspot_centre"] = {**xymetrics(bsx, bsy, gx, gy), **downstream(C, bsx, bsy, gx, gy)}
        X.setdefault("n_fhwin_gated_median", {})[scheme] = float(np.median(sel.sum(1)))
        for name, (w, lv) in cfgs.items():
            x, y_, fail = lsq_xy_ev(d0c, phi, np.where(sel, w, 0.0), lv, True)
            X[f"{name}_{scheme}"] = {**xymetrics(x + bsx, y_ + bsy, gx, gy), **downstream(C, x + bsx, y_ + bsy, gx, gy),
                                     "fallback_frac": fail}
        # beamspot centre as the PV: isolates the per-track d0 quantisation in the d0-wrt-PV
        X[f"beamspot_centre_{scheme}"] = downstream(C, bsx, bsy, gx, gy)
        for sm in ("full", "2f", "2q3"):
            for arm in ("stock", "d0mva"):
                P = nn_block("xy", coll, scheme, sm, arm)
                if not P:
                    continue
                key = f"e2e_{arm}_{scheme}_{sm}"
                per_all[key] = {s: {**xymetrics(P[s]["xy"][ev, 0], P[s]["xy"][ev, 1], gx, gy),
                                    **downstream(C, P[s]["xy"][ev, 0], P[s]["xy"][ev, 1], gx, gy)} for s in P}
                pred_all[key] = {s: P[s]["xy"][ev] for s in P}
                X[key] = {"seeds": sorted(P), **agg([per_all[key][s] for s in sorted(P)])}
    for key in per_all:
        arm = key.split("_")[1]
        ref = f"e2e_{arm}_float_full"
        if key == ref or ref not in per_all:
            continue
        seeds = [s for s in per_all[key] if s in per_all[ref]]
        d = {}
        for k in XY_KEYS:
            dl = [per_all[key][s][k] - per_all[ref][s][k] for s in seeds]
            d[k] = [float(np.mean(dl)), float(np.std(dl))]
        d["boot68_r_rms_um"] = boot_delta(
            lambda v, ix: float(np.sqrt(np.mean(((v[ix, 0] - gx[ix]) ** 2 + (v[ix, 1] - gy[ix]) ** 2)))) * 1e4,
            [pred_all[key][s] for s in seeds], [pred_all[ref][s] for s in seeds], 500)
        d["boot68_x_sigma_mad_um"] = boot_delta(
            lambda v, ix: 1.4826 * float(np.median(np.abs((v[ix, 0] - gx[ix]) - np.median(v[ix, 0] - gx[ix])))) * 1e4,
            [pred_all[key][s] for s in seeds], [pred_all[ref][s] for s in seeds], 500)
        X[key]["delta_vs_float"] = d

    out = os.path.join(HERE, "results", f"quant_summary_{tag}.json")
    json.dump(J, open(out, "w"), indent=1, default=float)
    print(f"wrote {out}")
    report(J)


def pm(v, f="{:.1f}"):
    return (f + " ± " + f).format(*v) if isinstance(v, list) else f.format(v)


def report(J):
    print("\n== d0 codecs (refit; prompt = test tracks |d0| < 1 mm)")
    for n, p in J["codecs"]["refit"].items():
        print(f"{n:9s} LSB@0 {p['lsb_at_0um_um']:.3g}  @100um {p['lsb_at_100um_um']:.3g}  @1mm {p['lsb_at_1000um_um']:.3g}"
              f"  @1cm {p['lsb_at_10000um_um']:.3g} um  reach {p['reach_cm']:.2f} cm  rms err <1mm "
              f"{p['rms_err_prompt_um']:.2f} (<200um {p['rms_err_lt200um_um']:.2f}) max {p['max_abs_err_prompt_um']:.1f} um")
    for coll, Z in J["z"].items():
        print(f"\n== z / association ({coll})")
        for k, v in Z.items():
            if k.startswith("fasthisto"):
                print(f"{k:42s} mad {v['sigma_mad_um']:.0f}  tail {v['tail_frac_gt1mm']:.3f}  auc {v['assoc_auc']:.4f}")
        for k, v in Z.items():
            if k.startswith("e2e"):
                s = (f"{k:42s} mad {pm(v['sigma_mad_um'], '{:.0f}')}  tail {pm(v['tail_frac_gt1mm'], '{:.3f}')}"
                     f"  auc {pm(v['assoc_auc'], '{:.4f}')}")
                if "delta_vs_float" in v:
                    d = v["delta_vs_float"]
                    s += (f" | d mad {pm(d['sigma_mad_um'], '{:+.0f}')} boot{np.round(d['boot68_sigma_mad_um'], 0)}"
                          f" d auc {pm(d['assoc_auc'], '{:+.4f}')} boot{np.round(d['boot68_assoc_auc'], 4)}")
                print(s)
    X = J["xy"]["refit"]
    print("\n== xy (refit)")
    for k, v in X.items():
        if k.startswith(("lsq", "beamspot_centre")) and "x_sigma_mad_um" in v:
            print(f"{k:52s} x {v['x_sigma_mad_um']:.1f} y {v['y_sigma_mad_um']:.1f} r_rms {v['r_rms_um']:.1f}"
                  f" d0wrtPV {v['d0_wrt_pv_sigma68_um']:.1f}")
        elif k.startswith("beamspot_centre_"):
            print(f"{k:52s} d0wrtPV {v['d0_wrt_pv_sigma68_um']:.2f}")
    for k, v in X.items():
        if k.startswith("e2e"):
            s = (f"{k:36s} x {pm(v['x_sigma_mad_um'], '{:.2f}')} y {pm(v['y_sigma_mad_um'], '{:.2f}')}"
                 f" r_rms {pm(v['r_rms_um'], '{:.2f}')} d0wrtPV {pm(v['d0_wrt_pv_sigma68_um'], '{:.2f}')}")
            if "delta_vs_float" in v:
                d = v["delta_vs_float"]
                s += (f" | d r_rms {pm(d['r_rms_um'], '{:+.2f}')} boot{np.round(d['boot68_r_rms_um'], 2)}"
                      f" d x_mad {pm(d['x_sigma_mad_um'], '{:+.2f}')} d d0wrtPV {pm(d['d0_wrt_pv_sigma68_um'], '{:+.2f}')}")
            print(s)


if __name__ == "__main__":
    main(*(sys.argv[1:]))
