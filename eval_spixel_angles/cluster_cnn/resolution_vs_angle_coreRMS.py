"""Continuous resolution vs TRUE incidence angle (atan(cot), 0 = normal), barrel test events, TP-linked, pT >= 0.25,
helix-consistent labels. Residual = predicted angle - true angle (degrees, signed: sign flips count in full).
Width = RMS of the Gaussian CORE (iterative 3-sigma clipping), RMS about zero so bias counts; tail = fraction clipped (SmartPixels convention: RMS); also shown: fraction of clusters with |residual| > 10 deg.
SmartPixels payload (reference) and 1.5 x payload (the "50% worse" target) vs the CNN per layer."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); PRED = "/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds"
cols = ["split", "linkClass", "shN", "tpPt", "tpCharge", "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk", "hxDist", "layer"]
meta = pd.read_parquet(os.path.join(HERE, "data/meta.parquet"), columns=cols)
mi = meta.iloc[np.where((meta.split == 2) | ((meta.linkClass == 1) & (meta.shN > 0)))[0]].reset_index(drop=True)
P = pd.read_parquet(os.path.join(PRED, "predictions_test.parquet"), columns=["base_cotA", "base_cotB", "payload_cotA", "payload_cotB"])
sel = ((mi.split == 2) & (mi.linkClass == 2) & (mi.tpPt >= 0.25) & (mi.tpCharge != 0) & (mi.tpLocalCotAlpha > -900)
       & (mi.hxOk == 1) & (mi.hxDist < 1.0)).values
deg = lambda c: np.degrees(np.arctan(c))
E = {"beta": np.arange(-85, 85.1, 2.5), "alpha": np.arange(-45, 45.1, 1.5)}
# fixed categorical order (validated default palette order), text stays in ink colours
C = {"payload": "#1b1b1b", "IL1": "#2a78d6", "IL2": "#e8742c", "IL3": "#1f9e76", "IL4": "#b04a9c"}
def prof(t, p, e, minN=200):
    r = deg(p) - deg(t); x = deg(t); c = 0.5 * (e[1:] + e[:-1]); w = np.full(len(c), np.nan); g = np.full(len(c), np.nan)
    for i in range(len(c)):
        m = (x >= e[i]) & (x < e[i + 1]) & np.isfinite(r)
        if m.sum() >= minN:
            rr = r[m]; k = np.ones(len(rr), bool)
            for _ in range(20):                      # iterative 3-sigma clipping -> the Gaussian core
                mu, sd = rr[k].mean(), rr[k].std(); k2 = np.abs(rr - mu) < 3 * sd
                if (k2 == k).all(): break
                k = k2
            w[i] = np.sqrt(np.mean(rr[k] ** 2)); g[i] = 1.0 - k.mean()
    return c, w, g
fig, axes = plt.subplots(2, 2, figsize=(14, 10), constrained_layout=True)
out = {}
for r, ang in enumerate(("alpha", "beta")):
    e = E[ang]; t = mi["tpLocalCotBeta" if ang == "beta" else "tpLocalCotAlpha"].values
    k = "B" if ang == "beta" else "A"
    ax_w, ax_g = axes[r, 0], axes[r, 1]
    c, w, g = prof(t[sel], P[f"payload_cot{k}"].values[sel], e)
    ax_w.plot(c, w, color=C["payload"], lw=2, label="SmartPixels payload (all layers)")
    ax_w.plot(c, 1.5 * w, color=C["payload"], lw=1.5, ls="--", label="1.5 × payload (target)")
    ax_g.plot(c, g, color=C["payload"], lw=2, label="SmartPixels payload")
    out[(ang, "payload")] = (c, w, g)
    for L in (1, 2, 3, 4):
        m = sel & (mi.layer.values == L)
        c, w, g = prof(t[m], P[f"base_cot{k}"].values[m], e)
        ax_w.plot(c, w, color=C[f"IL{L}"], lw=1.6, label=f"CNN IL{L}")
        ax_g.plot(c, g, color=C[f"IL{L}"], lw=1.6, label=f"CNN IL{L}")
        out[(ang, f"IL{L}")] = (c, w, g)
    if ang == "beta":
        for a in (ax_w, ax_g):
            for v in (-46.9, 46.9): a.axvline(v, color="#9e9e9e", lw=0.8, ls=":")
        ax_w.text(47.5, 0.035, "PixelAV training\nrange |cotβ|≤1.07", fontsize=7, color="#616161")
    else:
        for a in (ax_w, ax_g):
            for v in (np.degrees(np.arctan(-1.077)), np.degrees(np.arctan(0.746))): a.axvline(v, color="#9e9e9e", lw=0.8, ls=":")
    ax_w.set_yscale("log"); ax_w.set_ylim(0.02, 120)
    ax_w.set_xlabel(f"true incidence angle {'β' if ang == 'beta' else 'α'} [deg]  (atan cot{ang}; 0 = normal)")
    ax_w.set_ylabel("core RMS of (pred − true) [deg]\n(iterative 3σ clip; RMS about 0, bias included)")
    ax_w.set_title(f"cot{ang}: resolution vs true angle (signed residual; sign flips included)", fontsize=10)
    ax_w.grid(True, which="both", color="#e0e0e0", lw=0.5); ax_w.legend(fontsize=8, loc="upper left" if ang == "alpha" else "lower center", ncol=2)
    ax_g.set_ylim(0, 1); ax_g.set_xlabel(ax_w.get_xlabel()); ax_g.set_ylabel("fraction OUTSIDE the Gaussian core (tails)")
    ax_g.set_title(f"cot{ang}: fraction outside the core vs true angle", fontsize=10)
    ax_g.grid(True, color="#e0e0e0", lw=0.5); ax_g.legend(fontsize=8)
fig.suptitle("CNN (Phase-2 digis, production 'base' model) vs SmartPixels payload — barrel test events, TP-linked, pT≥0.25, helix-consistent. "
             "Dotted = PixelAV training-range edges.", fontsize=10)
fig.savefig(os.path.join(HERE, "figs/resolution_vs_angle_continuous_coreRMS.pdf"), dpi=140)
rows = [dict(angle=a, model=m, x=float(x), sigma_mad_deg=float(w), gross10=float(g))
        for (a, m), (c, W, G) in out.items() for x, w, g in zip(c, W, G)]
pd.DataFrame(rows).to_csv(os.path.join(HERE, "results/resolution_vs_angle_continuous_coreRMS.csv"), index=False)
for a in ("alpha", "beta"):
    c, W, _ = out[(a, "payload")]; k = np.abs(c) < 3
    print(a, "core RMS: payload near normal (|angle|<3):", np.round(np.nanmedian(W[k]), 2), "deg; 1.5x =", np.round(1.5 * np.nanmedian(W[k]), 2))
    for L in (1, 2, 3, 4):
        c, W, _ = out[(a, f"IL{L}")]; print("   CNN IL%d near normal:" % L, np.round(np.nanmedian(W[k]), 2), " max over bins:", np.round(np.nanmax(W), 1))
