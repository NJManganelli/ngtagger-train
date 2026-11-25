"""ACTUAL residual distributions (pred - true, degrees; angle = atan(cot), 0 = normal incidence) by |eta| range of the TP,
barrel IL2-IL4 (IL1 3D sensors excluded: separate problem). Barrel test events, TP-linked, pT >= 0.25, helix-consistent.
CNN per layer vs the SmartPixels payload (all IL2-4). Log-y, normalised to unit area. Core RMS (3-sigma clip, about 0) quoted."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); PRED = "/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds"
cols = ["split", "linkClass", "shN", "tpPt", "tpCharge", "tpEta", "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk", "hxDist", "layer"]
meta = pd.read_parquet(os.path.join(HERE, "data/meta.parquet"), columns=cols)
mi = meta.iloc[np.where((meta.split == 2) | ((meta.linkClass == 1) & (meta.shN > 0)))[0]].reset_index(drop=True)
P = pd.read_parquet(os.path.join(PRED, "predictions_test.parquet"), columns=["base_cotA", "base_cotB", "payload_cotA", "payload_cotB"])
sel = ((mi.split == 2) & (mi.linkClass == 2) & (mi.tpPt >= 0.25) & (mi.tpCharge != 0) & (mi.tpLocalCotAlpha > -900)
       & (mi.hxOk == 1) & (mi.hxDist < 1.0) & mi.layer.isin([2, 3, 4])).values
deg = lambda c: np.degrees(np.arctan(c))
def core_rms(r):
    k = np.ones(len(r), bool)
    for _ in range(20):
        mu, sd = r[k].mean(), r[k].std(); k2 = np.abs(r - mu) < 3 * sd
        if (k2 == k).all(): break
        k = k2
    return np.sqrt(np.mean(r[k] ** 2)), 1 - k.mean()
ETA = [(0, 0.5), (0.5, 1.0), (1.0, 1.3), (1.3, 1.6), (1.6, 2.5)]
C = {"payload": "#1b1b1b", 2: "#e8742c", 3: "#1f9e76", 4: "#b04a9c"}
ae = np.abs(mi.tpEta.values)
fig, axes = plt.subplots(2, len(ETA), figsize=(4.0 * len(ETA), 8.2), constrained_layout=True, sharey="row")
rows = []
for r_, ang in enumerate(("alpha", "beta")):
    k = "A" if ang == "alpha" else "B"; t = mi[f"tpLocalCot{'Alpha' if ang == 'alpha' else 'Beta'}"].values
    lim = 40 if ang == "alpha" else 90; bins = np.linspace(-lim, lim, 161)
    for c_, (lo, hi) in enumerate(ETA):
        ax = axes[r_, c_]; m0 = sel & (ae >= lo) & (ae < hi); txt = []
        for key in ["payload", 2, 3, 4]:
            m = m0 & (np.isfinite(P[f"payload_cot{k}"].values) if key == "payload" else (mi.layer.values == key))
            if m.sum() < 200: continue
            res = deg(P[f"{'payload' if key == 'payload' else 'base'}_cot{k}"].values[m]) - deg(t[m])
            res = res[np.isfinite(res)]
            h, _ = np.histogram(np.clip(res, -lim + 1e-6, lim - 1e-6), bins=bins, density=True)
            lab = "SmartPixels payload (IL2-4)" if key == "payload" else f"CNN IL{key}"
            ax.step(0.5 * (bins[1:] + bins[:-1]), h, where="mid", color=C[key], lw=2 if key == "payload" else 1.3, label=lab)
            cr, tail = core_rms(res); rows.append(dict(angle=ang, eta=f"{lo}-{hi}", model=lab, n=len(res), core_rms=cr, tail=tail,
                                                       rms=float(np.sqrt(np.mean(res ** 2))), bias=float(np.median(res))))
            txt.append(f"{lab.split(' (')[0]}: core RMS {cr:.1f}°, full RMS {np.sqrt(np.mean(res**2)):.1f}°")
        ax.set_yscale("log"); ax.set_ylim(1e-5, 3); ax.axvline(0, color="#9e9e9e", lw=0.6)
        ax.set_title(f"cot{ang}, |η| {lo}–{hi}", fontsize=9); ax.set_xlabel("pred − true [deg] (ends = overflow)", fontsize=8)
        ax.text(0.02, 0.98, "\n".join(txt), transform=ax.transAxes, va="top", fontsize=6.5, color="#1b1b1b")
        if c_ == 0: ax.set_ylabel("normalised density (log)", fontsize=8)
        ax.grid(True, color="#eeeeee", lw=0.5); ax.tick_params(labelsize=7)
axes[0, -1].legend(fontsize=7, loc="upper right")
fig.suptitle("Residual distributions by TP |η|, barrel IL2–IL4, CNN (production base) vs SmartPixels payload. "
             "Test events, TP-linked, pT≥0.25, helix-consistent.", fontsize=10)
fig.savefig(os.path.join(HERE, "figs/residuals_by_eta_IL234.pdf"), dpi=140)
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "results/residuals_by_eta_IL234.csv"), index=False)
pd.set_option("display.width", 200); print(R.round(2).to_string(index=False))
