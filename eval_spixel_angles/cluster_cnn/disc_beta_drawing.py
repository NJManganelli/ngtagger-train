"""Draw the disc-beta situation from data, no interpretation layered on:
Page 1: the SmartPixels Conv1D_Full dump (rescaled, CMS frame) -- predicted vs true beta, 2D row-normalised, in two alpha bands:
        near the disc lookup alpha (alpha_eq = atan(0 - 0.312) ~ -17 deg: band -25..-10) and near normal alpha (-5..+5).
Page 2: Phase-2 disc clusters (class T, test events): emitted vs true beta, split by the module facing (axZz = local w . global z > 0 or < 0)
        and by side (z > 0 / z < 0).
Page 3: tables (per band / per facing: median residual, fraction of opposite sign, N) in beta bins."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
HERE = os.path.dirname(os.path.abspath(__file__))
deg = lambda c: np.degrees(np.arctan(c))
D = pd.read_parquet(os.path.expanduser("~/smartpixels/ngtagger-train/2t-Conv1D_Full-2bit_optimized-vars.parquet"))
tA = deg(D.cotBtrue * 1.8827422609846889); tB = deg(D.cotAtrue * 6.528905408493022); pB = deg(D.cotA * 6.528905408493022)
O = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_v2/preds/emu_cot.parquet",
                    columns=["region", "clsT", "trueCotB", "emuCotB_T", "axZz", "sideZ"])
O = O[(O.region == "disc") & O.clsT]
e = np.arange(-60, 61, 3.0); rows = []
def h2(ax, x, y, title):
    H, _, _ = np.histogram2d(np.clip(x, e[0] + 1e-6, e[-1] - 1e-6), np.clip(y, e[0] + 1e-6, e[-1] - 1e-6), bins=[e, e])
    Hn = H / H.sum(1, keepdims=True).clip(min=1)
    ax.pcolormesh(e, e, Hn.T, cmap="Blues", vmin=0, vmax=max(np.percentile(Hn[H.sum(1) > 0], 99), 1e-3))
    ax.plot([-60, 60], [-60, 60], color="#9e9e9e", lw=0.8, ls=":"); ax.axhline(0, color="#616161", lw=0.5); ax.axvline(0, color="#616161", lw=0.5)
    ax.set_xlabel("TRUE β [deg]"); ax.set_ylabel("PREDICTED / EMITTED β [deg]"); ax.set_title(title, fontsize=9); ax.set_aspect("equal")
def tab(name, x, y):
    for lo in range(-40, 40, 5):
        m = (x >= lo) & (x < lo + 5)
        if m.sum() > 30:
            r = y[m] - x[m]
            rows.append(dict(sample=name, true_beta=f"{lo}..{lo+5}", N=int(m.sum()), median_residual=round(float(np.median(r)), 2),
                             opposite_sign=f"{100*np.mean(np.sign(y[m]) != np.sign(x[m])):.0f}%" if abs(lo + 2.5) > 2.5 else "-"))
with PdfPages(os.path.join(HERE, "figs/disc_beta_drawing.pdf")) as pdf:
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.4), constrained_layout=True)
    for ax, (lo, hi, lab) in zip(axes, [(-25, -10, "near the disc lookup α_eq (α −25..−10°)"), (-5, 5, "near normal α (−5..+5°)")]):
        m = (tA >= lo) & (tA < hi); h2(ax, tB[m].values, pB[m].values, f"SmartPixels dump itself, {lab}\nN={int(m.sum())}; colour = fraction of each TRUE-β column")
        tab(f"dump, alpha {lo}..{hi}", tB[m].values, pB[m].values)
    fig.suptitle("PAGE 1 — the SmartPixels model's own β prediction vs truth (rescaled dump, CMS frame). Diagonal = perfect.", fontsize=10)
    pdf.savefig(fig); plt.close(fig)
    fig, axes = plt.subplots(2, 2, figsize=(12, 12), constrained_layout=True)
    for i, (fz, fl) in enumerate([(1, "module w points +z-ish (axZz > 0)"), (-1, "module w points −z-ish (axZz < 0)")]):
        for j, (sz, sl) in enumerate([(1, "side z > 0"), (-1, "side z < 0")]):
            m = (np.sign(O.axZz.values) == fz) & (np.sign(O.sideZ.values) == sz)
            x = deg(O.trueCotB.values[m]); y = deg(O.emuCotB_T.values[m])
            h2(axes[i, j], x, y, f"Phase-2 disc class T: {fl}, {sl}\nN={int(m.sum())}"); tab(f"disc T, facing {fz:+d}, side {sz:+d}", x, y)
    fig.suptitle("PAGE 2 — what Phase-2 disc clusters get (emitted β vs true β), by module facing and side", fontsize=10)
    pdf.savefig(fig); plt.close(fig)
    T = pd.DataFrame(rows)
    for smp, t in T.groupby("sample", sort=False):
        f2, a2 = plt.subplots(figsize=(9, 0.3 * len(t) + 1.2)); a2.axis("off")
        tb = a2.table(cellText=t.drop(columns="sample").values, colLabels=list(t.columns[1:]), loc="center", cellLoc="left"); tb.auto_set_font_size(False); tb.set_fontsize(9)
        a2.set_title(smp, fontsize=10); pdf.savefig(f2, bbox_inches="tight"); plt.close(f2)
T.to_csv(os.path.join(HERE, "results/disc_beta_drawing.csv"), index=False)
print(T[T["sample"].str.startswith("dump")].to_string(index=False))
print(T[T["sample"].str.startswith("disc")].groupby("sample").apply(lambda t: t[["true_beta","N","median_residual","opposite_sign"]].head(16).to_string(index=False)).to_string())
