"""True vs predicted incidence angle (atan(cot), 0 = normal incidence), row-normalised to the true bin, per surface
IL1-IL4 (barrel base CNN) and ID1-ID4 (disc CNN, TFPX disks 1-4, both sides). Test events, TP-linked, pT >= 0.25,
helix-consistent labels. 18 bins per angle (cotBeta 10 deg over +-90, cotAlpha 5 deg over +-45; ends are overflow)."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); PRED = "/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds"
D = "/Volumes/WDMac/smartpixels_scratch/cluster_cnn_data_all"
cols = ["subdet", "layer", "disk", "split", "linkClass", "tpPt", "tpCharge", "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk", "hxDist"]
mi = pd.read_parquet(os.path.join(D, "meta.parquet"), columns=cols, filters=[("split", "==", 2)]).reset_index(drop=True)
P = pd.read_parquet(os.path.join(PRED, "predictions_test_all.parquet"), columns=["subdet", "layer", "disk", "base_cotA", "base_cotB", "disc_cotA", "disc_cotB"])
assert len(P) == len(mi) and (P.subdet.values == mi.subdet.values).all() and (P.disk.values == mi.disk.values).all()
good = ((mi.linkClass == 2) & (mi.tpPt >= 0.25) & (mi.tpCharge != 0) & (mi.tpLocalCotAlpha > -900)
        & (mi.hxOk == 1) & (mi.hxDist < 1.0)).values
deg = lambda c: np.degrees(np.arctan(c))
EDGES = {"beta": np.arange(-90, 91, 10.0), "alpha": np.arange(-45, 46, 5.0)}
SURF = [(f"IL{k}", (mi.subdet.values == 1) & (mi.layer.values == k), "base") for k in (1, 2, 3, 4)] + \
       [(f"ID{k}", (mi.subdet.values == 2) & (mi.disk.values == k), "disc") for k in (1, 2, 3, 4)]
rows = []
fig, axes = plt.subplots(4, 4, figsize=(17, 17.5), constrained_layout=True)
for a, ang in enumerate(("beta", "alpha")):
    e = EDGES[ang]; w = e[1] - e[0]; lo, hi = e[0] + 1e-6, e[-1] - 1e-6
    t = mi["tpLocalCotBeta" if ang == "beta" else "tpLocalCotAlpha"].values
    for s, (name, m, model) in enumerate(SURF):
        p = P[f"{model}_cot{'B' if ang == 'beta' else 'A'}"].values
        ok = good & m & np.isfinite(p)
        td, pd_ = deg(t[ok]), deg(p[ok])
        H, _, _ = np.histogram2d(np.clip(td, lo, hi), np.clip(pd_, lo, hi), bins=[e, e])
        Hn = H / H.sum(1, keepdims=True).clip(min=1)
        opp = (np.sign(td) != np.sign(pd_))
        for thr in (5, 10, 20):
            rows.append(dict(angle=ang, surface=name, n=int(ok.sum()), true_abs_gt=thr,
                             frac_true_abs_gt=float((np.abs(td) > thr).mean()),
                             opposite_sign_given_true_abs_gt=float(opp[np.abs(td) > thr].mean()) if (np.abs(td) > thr).any() else np.nan,
                             opposite_sign_and_err_gt=float((opp & (np.abs(pd_ - td) > 2 * thr)).mean())))
        ax = axes[2 * a + s // 4, s % 4]
        ax.imshow(Hn, origin="lower", cmap="Blues", vmin=0, vmax=max(np.nanpercentile(Hn[H.sum(1) > 0], 99.5), 1e-3),
                  extent=[e[0], e[-1], e[0], e[-1]], aspect="equal")
        ax.plot([e[0], e[-1]], [e[0], e[-1]], color="#9e9e9e", lw=0.6, ls=":")
        ax.axhline(0, color="#616161", lw=0.6); ax.axvline(0, color="#616161", lw=0.6)
        for i in range(len(e) - 1):
            for j in range(len(e) - 1):
                v = Hn[i, j]
                if v >= 0.02:
                    ax.text(e[j] + w / 2, e[i] + w / 2, f"{100*v:.0f}", ha="center", va="center", fontsize=5,
                            color="white" if v > 0.45 else "#1b1b1b")
        big = np.abs(td) > 10
        ax.set_title(f"{name} cot{ang} ({'barrel' if model == 'base' else 'disc'} CNN), N={int(ok.sum()):,}\n"
                     f"opposite sign when |true|>10°: {100*opp[big].mean():.1f}% (of {100*big.mean():.0f}% of clusters)", fontsize=8)
        ax.set_xlabel("predicted angle [deg]", fontsize=7); ax.set_ylabel("true angle [deg]", fontsize=7); ax.tick_params(labelsize=6)
fig.suptitle("CNN true vs predicted incidence angle per surface (cell = % of the TRUE-angle row; < 2% unlabelled). "
             "Rows 1-2: cotBeta; rows 3-4: cotAlpha. Anti-diagonal quadrants = wrong direction.", fontsize=10)
fig.savefig(os.path.join(HERE, "figs/angle_confusion_by_surface.pdf"), dpi=130)
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "results/angle_confusion_by_surface.csv"), index=False)
pd.set_option("display.width", 200)
print(R.pivot_table(index=["angle", "surface"], columns="true_abs_gt", values="opposite_sign_given_true_abs_gt").mul(100).round(1).to_string())
print(R[R.true_abs_gt == 10].pivot_table(index="angle", columns="surface", values="frac_true_abs_gt").mul(100).round(0).to_string())
print(R.pivot_table(index=["angle", "surface"], columns="true_abs_gt", values="opposite_sign_and_err_gt").mul(100).round(1).to_string())
