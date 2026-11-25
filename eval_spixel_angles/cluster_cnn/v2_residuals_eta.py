"""ACTUAL residual distributions (pred - true, deg, angle = atan(cot)) by TP |eta|, barrel IL2-IL4, per v2 variant, with the
SmartPixels payload overlaid (as residuals_by_eta.py). Log-y, unit area, ends = overflow. Quoted: robust core RMS
(v2_common.core_fit, mode-seeded) and FULL RMS. Test events, TP-linked, pT >= 0.25, helix-consistent.
usage: v2_residuals_eta.py tag1 [tag2 ...]  ('prod' = production base CNN) -> figs/v2_residuals_eta_<tag>.png,
       results/v2_residuals_eta.csv (appended per tag)"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from v2_common import V2, HERE, D_ALL, good, deg, core_fit

A = os.path.join(V2, "arrays")
m = pd.read_parquet(os.path.join(A, "barrel_test_meta.parquet"), columns=["row", "layer", "subdet", "linkClass", "tpPt", "tpCharge",
                    "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk", "hxDist", "pCotAlpha", "pCotBeta", "pHasAlpha", "pHasBeta"])
eta = pd.read_parquet(os.path.join(D_ALL, "meta.parquet"), columns=["row", "tpEta"], filters=[("split", "==", 2), ("subdet", "==", 1)]).set_index("row")
m["tpEta"] = eta.tpEta.reindex(m.row.values).values
m = m[good(m) & m.layer.isin([2, 3, 4]).values].reset_index(drop=True)
ETA = [(0, 0.5), (0.5, 1.0), (1.0, 1.3), (1.3, 1.6), (1.6, 2.5)]
C = {"payload": "#1b1b1b", 2: "#e8742c", 3: "#1f9e76", 4: "#b04a9c"}
ae = np.abs(m.tpEta.values)
out_csv = os.path.join(HERE, "results", "v2_residuals_eta.csv")
allrows = [pd.read_csv(out_csv)] if os.path.exists(out_csv) else []
for tag in sys.argv[1:]:
    if tag == "prod":
        o = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds/predictions_test_all.parquet",
                            columns=["row", "base_cotA", "base_cotB"]).set_index("row").reindex(m.row.values)
        pa, pb = o.base_cotA.values, o.base_cotB.values
    else:
        o = pd.read_parquet(os.path.join(V2, "preds", f"{tag}.parquet")).set_index("row").reindex(m.row.values)
        pa, pb = o.cotA.values, o.cotB.values
    PRED = {"A": pa, "B": pb}
    PL = {"A": np.where(m.pHasAlpha == 1, m.pCotAlpha, np.nan), "B": np.where(m.pHasBeta == 1, m.pCotBeta, np.nan)}
    fig, axes = plt.subplots(2, len(ETA), figsize=(4.0 * len(ETA), 8.2), constrained_layout=True, sharey="row")
    rows = []
    for r_, ang in enumerate("AB"):
        t = m[f"tpLocalCot{'Alpha' if ang == 'A' else 'Beta'}"].values
        lim = 40 if ang == "A" else 90; bins = np.linspace(-lim, lim, 161)
        for c_, (lo, hi) in enumerate(ETA):
            ax = axes[r_, c_]; m0 = (ae >= lo) & (ae < hi); txt = []
            for key in ["payload", 2, 3, 4]:
                s = m0 & (np.isfinite(PL[ang]) if key == "payload" else (m.layer.values == key))
                p = PL[ang] if key == "payload" else PRED[ang]
                if s.sum() < 200:
                    continue
                res = deg(p[s]) - deg(t[s]); res = res[np.isfinite(res)]
                h, _ = np.histogram(np.clip(res, -lim + 1e-6, lim - 1e-6), bins=bins, density=True)
                lab = "SmartPixels payload (IL2-4)" if key == "payload" else f"CNN IL{key}"
                ax.step(0.5 * (bins[1:] + bins[:-1]), h, where="mid", color=C[key], lw=2 if key == "payload" else 1.3, label=lab)
                cr, mu, sg, tail = core_fit(res); fr = float(np.sqrt(np.mean(res ** 2)))
                rows.append(dict(tag=tag, angle=ang, eta=f"{lo}-{hi}", model=lab, n=len(res), core_rms=cr, core_mu=mu, core_sigma=sg,
                                 tail=tail, full_rms=fr, frac_gt10=float(np.mean(np.abs(res) > 10)),
                                 opp_sign_true_gt10=float(np.mean((np.sign(p[s]) != np.sign(t[s]))[np.abs(deg(t[s])) > 10])) if (np.abs(deg(t[s])) > 10).any() else np.nan))
                txt.append(f"{lab.split(' (')[0]}: core {cr:.2f}°, full {fr:.1f}°, >10° {100*np.mean(np.abs(res) > 10):.0f}%")
            ax.set_yscale("log"); ax.set_ylim(1e-5, 3); ax.axvline(0, color="#9e9e9e", lw=0.6)
            ax.set_title(f"cot{'Alpha' if ang == 'A' else 'Beta'}, |η| {lo}–{hi}", fontsize=9)
            ax.set_xlabel("pred − true [deg] (ends = overflow)", fontsize=8)
            ax.text(0.02, 0.98, "\n".join(txt), transform=ax.transAxes, va="top", fontsize=6.3, color="#1b1b1b")
            if c_ == 0:
                ax.set_ylabel("normalised density (log)", fontsize=8)
            ax.grid(True, color="#eeeeee", lw=0.5); ax.tick_params(labelsize=7)
    axes[0, -1].legend(fontsize=7, loc="upper right")
    fig.suptitle(f"Residuals by TP |η|, barrel IL2–IL4: CNN [{tag}] vs SmartPixels payload. Test events, TP-linked, pT≥0.25, "
                 "helix-consistent. Core = robust mode-seeded Gaussian core, RMS about 0.", fontsize=10)
    fig.savefig(os.path.join(HERE, "figs", f"v2_residuals_eta_{tag}.pdf"), dpi=120); plt.close(fig)
    allrows.append(pd.DataFrame(rows))
    print(tag, "\n", pd.DataFrame(rows).pivot_table(index=["angle", "model"], columns="eta", values=["core_rms", "full_rms"]).round(2).to_string(), flush=True)
R = pd.concat(allrows, ignore_index=True).drop_duplicates(["tag", "angle", "eta", "model"], keep="last")
R.to_csv(out_csv, index=False)
