"""Aggregate out/census/*.npz into out/census_summary.json + markdown tables + census figures (PNG + SVG)."""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import plotstyle as PS  # noqa: E402

PT_BINS = [2, 3, 5, 10, 1e9]


def load(sample):
    fs = sorted(glob.glob(os.path.join(C.OUT, "census", f"{sample}_f*.npz")))
    ds = [dict(np.load(f)) for f in fs]
    out = {}
    for k in ds[0]:
        if k in ("tlink", "union_in_window", "union_hard"):
            out[k] = sum(d[k] for d in ds)
        elif ds[0][k].ndim == 0:
            out[k] = np.array([d[k] for d in ds])
        else:
            out[k] = np.concatenate([d[k] for d in ds if d[k].size], axis=0)
    out["n_files"] = len(fs)
    return out


def q(x, p):
    return float(np.quantile(x, p)) if len(x) else float("nan")


def res_stats(r, unit=1e4):
    r = r[np.isfinite(r) & (np.abs(r) < 900)]
    c = C.core_width(r)
    return {"n": int(len(r)), "core_um": c * unit, "rms_um": C.full_rms(r) * unit,
            "rms5core_um": C.full_rms(r, 5 * c) * unit, "frac_beyond_5core": float((np.abs(r) > 5 * c).mean())}


def summarise(d):
    S = {"events": int(len(d["per_event__n_clusters"]))}
    nc = d["per_event__n_clusters"]
    S["clusters_per_event"] = {"mean": float(nc.mean()), "q16": q(nc, .16), "q84": q(nc, .84)}
    pes = d["per_event_surf"]
    S["clusters_per_surface"] = {C.SURF_NAME[s]: {"mean": float(pes[:, i].mean()), "q16": q(pes[:, i], .16),
                                                  "q84": q(pes[:, i], .84)} for i, s in enumerate(C.SURFACES)}
    S["pileup_mean"] = float(d["per_event__n_pu"].mean())
    S["tracks_per_event"] = float(d["per_event__n_tracks"].mean())
    # truth links: [n, stored, <=-3, -1, hard, out-of-time, HF, pT>=2]
    T = d["tlink"]
    S["truth_link"] = {C.SURF_NAME[s]: {"stored_tp": T[i, 1] / T[i, 0], "not_matched": T[i, 3] / T[i, 0],
                                        "tp_not_stored": T[i, 2] / T[i, 0], "hard_interaction": T[i, 4] / T[i, 0],
                                        "out_of_time": T[i, 5] / T[i, 0], "heavy_flavour": T[i, 6] / T[i, 0],
                                        "tp_pt_ge_2": T[i, 7] / T[i, 0]} for i, s in enumerate(C.SURFACES)}
    tot = T.sum(0)
    S["truth_link_all"] = {"stored_tp": tot[1] / tot[0], "not_matched": tot[3] / tot[0], "hard_interaction": tot[4] / tot[0],
                           "out_of_time": tot[5] / tot[0], "heavy_flavour": tot[6] / tot[0], "tp_pt_ge_2": tot[7] / tot[0]}
    # windows: win columns [surface index, pt, n in window, own in window, has own on surface, track matched]
    w = d["win"]
    S["windows"] = {}
    for i, s in enumerate(C.SURFACES):
        m = w[:, 0] == i
        row = {"tracks_crossing_per_event": float(m.sum() / S["events"]),
               "mean_candidates": float(w[m, 2].mean()), "median_candidates": q(w[m, 2], .5),
               "q90_candidates": q(w[m, 2], .9),
               "own_in_window_eff": float((w[m & (w[:, 4] > 0), 3] > 0).mean()),
               "frac_windows_empty": float((w[m, 2] == 0).mean()),
               "fraction_of_clusters_in_some_window": d["union_in_window"][i, 1] / d["union_in_window"][i, 0],
               "fraction_of_hard_clusters_in_some_window": d["union_hard"][i, 1] / max(d["union_hard"][i, 0], 1)}
        for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
            mm = m & (w[:, 1] >= lo) & (w[:, 1] < hi)
            row[f"mean_candidates_pt{lo}-{hi:g}"] = float(w[mm, 2].mean())
        S["windows"][C.SURF_NAME[s]] = row
    # PV
    pvdz = d["per_event__pv_dz"]
    S["pv"] = {"core_um": C.core_width(pvdz) * 1e4, "frac_lt_1mm": float((np.abs(pvdz) < 0.1).mean()),
               "frac_lt_5mm": float((np.abs(pvdz) < 0.5).mean()), "frac_gt_1cm": float((np.abs(pvdz) > 1).mean()),
               "n": int(len(pvdz))}
    # pointing: pv columns [surface, zpt - pvz, sigma, hard, stored, z - pvz]   (5 % subsample)
    p = d["pv"]
    S["pointing"] = {}
    for s in C.SURFACES:
        m = p[:, 0] == s
        dz, sig, hard = p[m, 1], p[m, 2], p[m, 3] > 0
        n3 = np.abs(dz) < 3 * sig
        n1 = np.abs(dz) < 1.0
        S["pointing"][C.SURF_NAME[s]] = {"frac_within_3sigma": float(n3.mean()), "frac_within_1cm": float(n1.mean()),
                                         "median_sigma_cm": q(sig, .5),
                                         "hard_share_all": float(hard.mean()),
                                         "hard_share_within_1cm": float(hard[n1].mean()) if n1.any() else None,
                                         "hard_kept_within_1cm": float(n1[hard].mean()) if hard.any() else None}
    # jets: [pt, eta, flav, partonflav, n hard in cone, n HF in cone, n per surface x 8]
    J = d["jets"]
    S["jets"] = {"per_event_in_acceptance": float(len(J) / S["events"])}
    flav = J[:, 2]
    light = (flav == 0) & (np.abs(J[:, 3]) <= 3) & (J[:, 3] != 0)
    for name, m in (("b", flav == 5), ("c", flav == 4), ("light_quark", light), ("gluon", (flav == 0) & (J[:, 3] == 21)),
                    ("unmatched", flav == -1)):
        tot = J[m, 6:].sum(1)
        S["jets"][name] = {"n": int(m.sum()), "mean_clusters_in_cone": float(tot.mean()) if m.any() else None,
                           "mean_hard_clusters_in_cone": float(J[m, 4].mean()) if m.any() else None,
                           "mean_hf_clusters_in_cone": float(J[m, 5].mean()) if m.any() else None,
                           "per_surface": {C.SURF_NAME[s]: float(J[m, 6 + i].mean()) for i, s in enumerate(C.SURFACES)}
                           if m.any() else None}
    for ptcut in (30,):
        m = (J[:, 0] > ptcut)
        S["jets"][f"b_pt{ptcut}"] = int((m & (flav == 5)).sum())
        S["jets"][f"light_pt{ptcut}"] = int((m & light).sum())
    # condensation objects [n obj, pt>=1, pt>=2, clusters in obj, n clusters, hard obj]
    O = d["obj"]
    S["condensation"] = {"objects_per_event": float(O[:, 0].mean()), "objects_pt_ge_1": float(O[:, 1].mean()),
                         "objects_pt_ge_2": float(O[:, 2].mean()), "hard_objects": float(O[:, 5].mean()),
                         "fraction_of_clusters_in_objects": float(O[:, 3].sum() / O[:, 4].sum())}
    # OT tracks: [pt, eta, matched, genuine, HF, hard, r_prod, d0 res, z0 res, sig d0, sig z0, z0 - pvz, tp_z0 - genvz]
    Tr = d["tracks"]
    mt = Tr[:, 2] > 0
    S["ot_tracks"] = {"per_event": float(len(Tr) / S["events"]), "matched_frac": float(mt.mean()),
                      "genuine_frac": float((Tr[:, 3] > 0).mean()),
                      "d0": res_stats(Tr[mt, 7]), "z0": res_stats(Tr[mt, 8]),
                      "median_reported_sigma_d0_um": q(Tr[mt, 9], .5) * 1e4,
                      "median_reported_sigma_z0_um": q(Tr[mt, 10], .5) * 1e4}
    S["ot_tracks"]["d0_by_pt"] = {}
    for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
        m = mt & (Tr[:, 0] >= lo) & (Tr[:, 0] < hi)
        S["ot_tracks"]["d0_by_pt"][f"{lo}-{hi:g}"] = res_stats(Tr[m, 7])
    hard = mt & (Tr[:, 5] > 0)
    S["ot_tracks"]["hard_interaction_frac_of_matched"] = float(hard.sum() / mt.sum())
    S["ot_tracks"]["z0_minus_pv_hard_core_um"] = C.core_width(Tr[hard, 11]) * 1e4
    S["ot_tracks"]["frac_hard_within_1cm_of_pv"] = float((np.abs(Tr[hard, 11]) < 1).mean())
    S["ot_tracks"]["frac_pileup_within_1cm_of_pv"] = float((np.abs(Tr[mt & (Tr[:, 5] == 0), 11]) < 1).mean())
    # refit per scenario
    S["refit"] = {}
    for scen in C.SCENARIOS:
        r = {"d0": res_stats(d[f"refit_{scen}_d0_res"]), "z0": res_stats(d[f"refit_{scen}_z0_res"]),
             "performed_frac": float((d[f"refit_{scen}_performed"] > 0).mean())}
        S["refit"][scen] = r
    # labels
    rp = Tr[:, 6]
    S["labels"] = {"ot_tracks": int(len(Tr)), "ot_tracks_matched": int(mt.sum()),
                   "hf_daughter_tracks": int((mt & (Tr[:, 4] > 0)).sum()),
                   "tracks_r_prod_gt_0p1cm": int((mt & (rp > 0.1)).sum()),
                   "tracks_r_prod_gt_2p75cm": int((mt & (rp > 2.75)).sum()),
                   "hard_interaction_tracks": int(hard.sum())}
    return S


def figures(dt, dh, St, Sh):
    PS.setup()
    import matplotlib.pyplot as plt
    # 1. clusters per event per surface
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = np.arange(len(C.SURFACES))
    for k, (S, lab, col, off) in enumerate([(St, "TTbar", PS.C1, -0.2), (Sh, "H→ττ", PS.C2, 0.2)]):
        m = [S["clusters_per_surface"][C.SURF_NAME[s]]["mean"] / 1e3 for s in C.SURFACES]
        ax.bar(x + off, m, width=0.38, color=col, label=lab, edgecolor=PS.SURF, linewidth=1)
    ax.set_xticks(x, [C.SURF_NAME[s] for s in C.SURFACES])
    ax.set_ylabel("clusters per event [thousands]")
    ax.set_title("SmartPixels clusters per event and surface, 200 pileup (discs: both sides)", loc="left")
    ax.legend(frameon=False)
    PS.finish(fig, ax, "census_clusters_per_surface")
    # 2. candidates per OT-track window vs pT
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    cols = [PS.C1, PS.C2, PS.C3, PS.C4]
    labs = ["pT 2-3", "3-5", "5-10", "> 10 GeV"]
    keys = ["2-3", "3-5", "5-10", "10-1e+09"]
    for c, lab, k in zip(cols, labs, keys):
        y = [St["windows"][C.SURF_NAME[s]][f"mean_candidates_pt{k}"] for s in C.SURFACES]
        ax.plot(x[:4], y[:4], "-o", color=c, label=lab, lw=2, ms=6)      # barrel and discs drawn apart
        ax.plot(x[4:], y[4:], "-o", color=c, lw=2, ms=6)
    ax.set_yscale("log")
    ax.set_xticks(x, [C.SURF_NAME[s] for s in C.SURFACES])
    ax.set_ylabel("clusters in the window (mean)")
    ax.set_title("Clusters inside the ±4×(68 % width) window of the OT-only extrapolation (TTbar)", loc="left")
    ax.legend(frameon=False, ncol=4)
    PS.finish(fig, ax, "census_window_candidates")
    # 3. d0 residuals: OT only vs refit
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    bins = np.linspace(-0.3, 0.3, 121)
    Tr = dt["tracks"]
    mt = Tr[:, 2] > 0
    ax.hist(Tr[mt, 7], bins=bins, histtype="step", lw=2, color=PS.C2, label="OT only (L1TTrack)", density=True)
    for scen, col in (("AAAA", PS.C1), ("IAAA", PS.C3)):
        ax.hist(dt[f"refit_{scen}_d0_res"], bins=bins, histtype="step", lw=2, color=col,
                label=f"SmartPixels refit {scen}", density=True)
    ax.set_yscale("log")
    ax.set_xlabel("d0 (track) − d0 (truth) [cm]")
    ax.set_ylabel("tracks (normalised)")
    ax.set_title("Transverse impact parameter residual, matched prompt-collection tracks (TTbar)", loc="left")
    ax.legend(frameon=False)
    PS.finish(fig, ax, "census_d0_residuals")


def main():
    dt, dh = load("ttbar"), load("htt")
    St, Sh = summarise(dt), summarise(dh)
    with open(os.path.join(C.OUT, "census_summary.json"), "w") as f:
        json.dump({"ttbar": St, "htt": Sh}, f, indent=1, default=float)
    figures(dt, dh, St, Sh)
    print(json.dumps({"ttbar": St, "htt": Sh}, indent=1, default=lambda v: round(float(v), 4))[:30000])


if __name__ == "__main__":
    main()
