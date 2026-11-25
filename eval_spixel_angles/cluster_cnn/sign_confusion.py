"""Sign confusion matrices of the CNN angle estimates (barrel test events, consistent labels).
Rows = true sign, columns = predicted sign, row-normalised, per true-|cot| bin; counts in the CSV."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); PRED = "/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds"
cols = ["split", "linkClass", "shN", "tpPt", "tpCharge", "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk", "hxDist", "layer"]
meta = pd.read_parquet(os.path.join(HERE, "data/meta.parquet"), columns=cols)
mi = meta.iloc[np.where((meta.split == 2) | ((meta.linkClass == 1) & (meta.shN > 0)))[0]].reset_index(drop=True)
P = pd.read_parquet(os.path.join(PRED, "predictions_test.parquet"), columns=["base_cotA", "base_cotB", "small_cotA", "small_cotB", "payload_cotA", "payload_cotB"])
assert len(P) == len(mi)
sel = ((mi.split == 2) & (mi.linkClass == 2) & (mi.tpPt >= 0.25) & (mi.tpCharge != 0) & (mi.tpLocalCotAlpha > -900)
       & (mi.hxOk == 1) & (mi.hxDist < 1.0)).values
BINS = [0, 0.1, 0.25, 0.5, 1.07, 2, 4, np.inf]; LAB = ["0-0.1", "0.1-0.25", "0.25-0.5", "0.5-1.07", "1.07-2", "2-4", ">4"]
rows = []
for ang, tcol in (("beta", "tpLocalCotBeta"), ("alpha", "tpLocalCotAlpha")):
    t = mi[tcol].values
    for model in ("base", "small", "payload"):
        p = P[f"{model}_cot{'B' if ang == 'beta' else 'A'}"].values
        ok = sel & np.isfinite(p) & (t != 0)
        for layer in (0, 1, 2, 3, 4):
            okl = ok & ((mi.layer.values == layer) if layer else True)
            for i, lab in enumerate(LAB):
                m = okl & (np.abs(t) >= BINS[i]) & (np.abs(t) < BINS[i + 1])
                ts, ps = t[m] > 0, p[m] > 0
                rows.append(dict(angle=ang, model=model, layer=layer or "all", bin=lab, n=int(m.sum()),
                                 tp_pp=int((ts & ps).sum()), tp_pn=int((ts & ~ps).sum()),
                                 tn_pp=int((~ts & ps).sum()), tn_pn=int((~ts & ~ps).sum())))
D = pd.DataFrame(rows); D["sign_acc"] = (D.tp_pp + D.tn_pn) / D.n.clip(lower=1)
D.to_csv(os.path.join(HERE, "results/sign_confusion.csv"), index=False)
fig, axes = plt.subplots(4, len(LAB), figsize=(2.1 * len(LAB), 9.2), constrained_layout=True)
for r, (ang, model) in enumerate([("beta", "base"), ("beta", "payload"), ("alpha", "base"), ("alpha", "payload")]):
    for c, lab in enumerate(LAB):
        d = D[(D.angle == ang) & (D.model == model) & (D.layer == "all") & (D.bin == lab)].iloc[0]
        M = np.array([[d.tn_pn, d.tn_pp], [d.tp_pn, d.tp_pp]], float)
        Mn = M / M.sum(1, keepdims=True).clip(min=1)
        ax = axes[r, c]; ax.imshow(Mn, cmap="Blues", vmin=0, vmax=1)
        for (i, j), v in np.ndenumerate(Mn):
            ax.text(j, i, f"{100*v:.0f}%\n({int(M[i, j]):,})", ha="center", va="center", fontsize=7.5,
                    color="white" if v > 0.6 else "#1b1b1b")
        ax.set_xticks([0, 1], ["pred −", "pred +"], fontsize=7); ax.set_yticks([0, 1], ["true −", "true +"], fontsize=7)
        if r == 0: ax.set_title(f"|true cot| {lab}", fontsize=8)
        if c == 0: ax.set_ylabel(f"cot{ang} — {'CNN' if model == 'base' else 'payload (ref)'}\n", fontsize=8)
fig.suptitle("Angle SIGN confusion, barrel test events (TP-linked, pT≥0.25, helix-consistent). Rows normalised to the true sign.", fontsize=9)
fig.savefig(os.path.join(HERE, "figs/sign_confusion.pdf"), dpi=140)
S = D[(D.layer == "all")].pivot_table(index=["angle", "model"], columns="bin", values="sign_acc")[LAB]
N = D[(D.layer == "all") & (D.model == "base") & (D.angle == "beta")].set_index("bin").n[LAB]
print((100 * S).round(1).to_string()); print("N per bin (beta, base):", N.to_dict())
L = D[(D.model == "base") & (D.layer != "all")].pivot_table(index=["angle", "layer"], columns="bin", values="sign_acc")[LAB]
print((100 * L).round(1).to_string())
