"""Fine-grained true-vs-predicted incidence-angle confusion (angle = atan(cot), 0 = normal incidence), row-normalised
to the true bin. Barrel test events, TP-linked, pT >= 0.25, helix-consistent labels. Mass in the anti-diagonal quadrants
= wrong direction at a significant angle."""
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
EDGES = {"beta": np.arange(-90, 91, 10.0), "alpha": np.arange(-45, 46, 5.0)}
def mat(ang, model, layer):
    t = mi["tpLocalCotBeta" if ang == "beta" else "tpLocalCotAlpha"].values; p = P[f"{model}_cot{'B' if ang == 'beta' else 'A'}"].values
    ok = sel & np.isfinite(p) & ((mi.layer.values == layer) if layer != "all" else True)
    e = EDGES[ang]; lo, hi = e[0] + 1e-6, e[-1] - 1e-6
    H, _, _ = np.histogram2d(np.clip(deg(t[ok]), lo, hi), np.clip(deg(p[ok]), lo, hi), bins=[e, e]); return H
def draw(ax, H, e, title):
    Hn = H / H.sum(1, keepdims=True).clip(min=1)
    ax.imshow(Hn, origin="lower", cmap="Blues", vmin=0, vmax=np.nanpercentile(Hn[H.sum(1) > 0], 99.5) or 1,
              extent=[e[0], e[-1], e[0], e[-1]], aspect="equal")
    ax.plot([e[0], e[-1]], [e[0], e[-1]], color="#9e9e9e", lw=0.6, ls=":")
    ax.axhline(0, color="#616161", lw=0.6); ax.axvline(0, color="#616161", lw=0.6)
    w = e[1] - e[0]
    for i in range(len(e) - 1):
        for j in range(len(e) - 1):
            v = Hn[i, j]
            if v >= 0.02:
                ax.text(e[j] + w / 2, e[i] + w / 2, f"{100*v:.0f}", ha="center", va="center", fontsize=5.5,
                        color="white" if v > 0.45 else "#1b1b1b")
    ax.set_title(title, fontsize=8); ax.set_xlabel("predicted angle [deg]", fontsize=7); ax.set_ylabel("true angle [deg]", fontsize=7)
    ax.tick_params(labelsize=6)
fig, axes = plt.subplots(2, 2, figsize=(11, 11), constrained_layout=True)
for r, ang in enumerate(("beta", "alpha")):
    for c, model in enumerate(("base", "payload")):
        H = mat(ang, model, "all")
        e = EDGES[ang]; wrong = H[np.ix_(np.arange(len(e) - 1)[e[:-1] >= 0], np.arange(len(e) - 1)[e[1:] <= 0])].sum() + \
            H[np.ix_(np.arange(len(e) - 1)[e[1:] <= 0], np.arange(len(e) - 1)[e[:-1] >= 0])].sum()
        draw(axes[r, c], H, e, f"cot{ang} — {'CNN (Phase-2 digis)' if model == 'base' else 'SmartPixels payload (reference)'}\n"
             f"opposite-sign fraction {100*wrong/H.sum():.1f}%  (N={int(H.sum()):,}; ends are overflow)")
fig.suptitle("True vs predicted incidence angle, barrel test events; cell = % of the TRUE-angle row (cells < 2% unlabelled)", fontsize=9)
fig.savefig(os.path.join(HERE, "figs/angle_confusion_fine.pdf"), dpi=150)
fig, axes = plt.subplots(2, 4, figsize=(18, 9.4), constrained_layout=True)
for r, ang in enumerate(("beta", "alpha")):
    for c, layer in enumerate((1, 2, 3, 4)):
        draw(axes[r, c], mat(ang, "base", layer), EDGES[ang], f"CNN cot{ang}, IL{layer}")
fig.suptitle("CNN true vs predicted incidence angle per barrel layer (row-normalised %)", fontsize=10)
fig.savefig(os.path.join(HERE, "figs/angle_confusion_fine_by_layer.pdf"), dpi=130)
np.savez(os.path.join(HERE, "results/angle_confusion_fine.npz"),
         **{f"{a}_{m}_{l}": mat(a, m, l) for a in ("beta", "alpha") for m in ("base", "payload") for l in ("all", 1, 2, 3, 4)},
         edges_beta=EDGES["beta"], edges_alpha=EDGES["alpha"])
print("ok")
