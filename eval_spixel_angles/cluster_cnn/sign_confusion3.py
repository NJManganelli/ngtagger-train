"""3-class angle confusion: true vs predicted incidence angle in {< -5 deg, |angle| <= 5 deg, > +5 deg}
(angle = atan(cot), 0 = normal incidence). The off-diagonal corners (true > +5 & pred < -5, and vice versa) are the
GROSS errors: wrong direction AND a significant angle, i.e. an error of at least 10 deg. Barrel test events, TP-linked,
pT >= 0.25, helix-consistent labels."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); PRED = "/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds"
cols = ["split", "linkClass", "shN", "tpPt", "tpCharge", "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk", "hxDist", "layer"]
meta = pd.read_parquet(os.path.join(HERE, "data/meta.parquet"), columns=cols)
mi = meta.iloc[np.where((meta.split == 2) | ((meta.linkClass == 1) & (meta.shN > 0)))[0]].reset_index(drop=True)
P = pd.read_parquet(os.path.join(PRED, "predictions_test.parquet"), columns=["base_cotA", "base_cotB", "payload_cotA", "payload_cotB"])
sel = ((mi.split == 2) & (mi.linkClass == 2) & (mi.tpPt >= 0.25) & (mi.tpCharge != 0) & (mi.tpLocalCotAlpha > -900)
       & (mi.hxOk == 1) & (mi.hxDist < 1.0)).values
TH = 5.0; CL = ["< −5°", "|θ| ≤ 5°", "> +5°"]
cls = lambda c: np.where(np.degrees(np.arctan(c)) < -TH, 0, np.where(np.degrees(np.arctan(c)) > TH, 2, 1))
rows = []; mats = {}
for ang, tcol in (("beta", "tpLocalCotBeta"), ("alpha", "tpLocalCotAlpha")):
    for model in ("base", "payload"):
        p = P[f"{model}_cot{'B' if ang == 'beta' else 'A'}"].values; t = mi[tcol].values
        for layer in ("all", 1, 2, 3, 4):
            ok = sel & np.isfinite(p) & ((mi.layer.values == layer) if layer != "all" else True)
            M = np.zeros((3, 3), int); np.add.at(M, (cls(t[ok]), cls(p[ok])), 1)
            mats[(ang, model, layer)] = M; n = M.sum()
            gross = M[0, 2] + M[2, 0]; big = M[0].sum() + M[2].sum()
            rows.append(dict(angle=ang, model=model, layer=layer, n=int(n),
                             frac_true_significant=big / n, gross_wrong_sign_frac_of_all=gross / n,
                             gross_wrong_sign_frac_of_significant=gross / max(big, 1),
                             significant_called_small_frac=(M[0, 1] + M[2, 1]) / max(big, 1)))
D = pd.DataFrame(rows); D.to_csv(os.path.join(HERE, "results/sign_confusion_3class.csv"), index=False)
fig, axes = plt.subplots(2, 2, figsize=(9, 8.4), constrained_layout=True)
for r, ang in enumerate(("beta", "alpha")):
    for c, model in enumerate(("base", "payload")):
        M = mats[(ang, model, "all")]; Mn = M / M.sum(1, keepdims=True)
        ax = axes[r, c]; ax.imshow(Mn, cmap="Blues", vmin=0, vmax=1)
        for (i, j), v in np.ndenumerate(Mn):
            gross = (i, j) in ((0, 2), (2, 0))
            ax.text(j, i, f"{100*v:.1f}%\n({M[i, j]:,})", ha="center", va="center", fontsize=9,
                    color="white" if v > 0.6 else "#1b1b1b", fontweight="bold" if gross else "normal")
            if gross: ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fill=False, ec="#c62828", lw=2))
        ax.set_xticks(range(3), [f"pred {x}" for x in CL], fontsize=8); ax.set_yticks(range(3), [f"true {x}" for x in CL], fontsize=8)
        d = D[(D.angle == ang) & (D.model == model) & (D.layer == "all")].iloc[0]
        ax.set_title(f"cot{ang} — {'CNN (Phase-2 digis)' if model == 'base' else 'SmartPixels payload (reference)'}\n"
                     f"gross (red boxes): {100*d.gross_wrong_sign_frac_of_all:.1f}% of all, "
                     f"{100*d.gross_wrong_sign_frac_of_significant:.1f}% of |θ|>5°", fontsize=9)
fig.suptitle("Incidence-angle confusion, barrel test events (rows normalised to the true class). Red = wrong direction AND |θ| > 5° on both sides (error ≥ 10°).", fontsize=9)
fig.savefig(os.path.join(HERE, "figs/sign_confusion_3class.pdf"), dpi=140)
pd.set_option("display.width", 200)
print(D.assign(**{k: (100 * D[k]).round(1) for k in D.columns if k.startswith(("frac", "gross", "signif"))}).to_string(index=False))
