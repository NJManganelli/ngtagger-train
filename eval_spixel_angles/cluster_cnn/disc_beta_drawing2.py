"""Disc-beta drawing v2 (user request): (a) the two dump alpha bands AVERAGED into one panel; (b) Phase-2 disc class T for
'+ facing' (local w points AWAY from the IP: sign(axZz) == sign(z)) and '- facing' (w points TOWARD the IP), sides merged;
(c) their DIFFERENCE, with the - facing panel mirrored (beta -> -beta on both axes) so both populate the same quadrant;
(d) 1D: median emitted beta and 16-84% band vs true beta for dump-average, + facing, mirrored - facing. Row-normalised 2D."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
HERE = os.path.dirname(os.path.abspath(__file__))
deg = lambda c: np.degrees(np.arctan(c))
D = pd.read_parquet(os.path.expanduser("~/smartpixels/ngtagger-train/2t-Conv1D_Full-2bit_optimized-vars.parquet"))
tA = deg(D.cotBtrue * 1.8827422609846889).values; tB = deg(D.cotAtrue * 6.528905408493022).values; pB = deg(D.cotA * 6.528905408493022).values
band = ((tA >= -25) & (tA < -10)) | ((tA >= -5) & (tA < 5))
dx, dy = tB[band], pB[band]
# 1.5x target on the same dump rows: per (alpha, beta) 5-deg cell, bias kept + 1.5 x spread, in ANGLE space (the approved construction)
cellD = (np.floor(tA / 5).astype(int) * 1000 + np.floor(tB / 5).astype(int))
rD = pB - tB; medD = pd.Series(rD).groupby(cellD).transform("median").values
tgt_y = np.clip(tB + medD + 1.5 * (rD - medD), -89.99, 89.99)[band]
O = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_v2/preds/emu_cot.parquet", columns=["region", "clsT", "trueCotB", "emuCotB_T", "axZz", "sideZ"])
O = O[(O.region == "disc") & O.clsT]
away = np.sign(O.axZz.values) == np.sign(O.sideZ.values)
x_all, y_all = deg(O.trueCotB.values), deg(O.emuCotB_T.values)
xp, yp = x_all[away], y_all[away]; xm, ym = -x_all[~away], -y_all[~away]          # - facing mirrored
e = np.arange(-60, 61, 3.0)
def H(x, y):
    h, _, _ = np.histogram2d(np.clip(x, e[0] + 1e-6, e[-1] - 1e-6), np.clip(y, e[0] + 1e-6, e[-1] - 1e-6), bins=[e, e])
    return h / h.sum(1, keepdims=True).clip(min=1), h.sum(1)
def draw(ax, Hn, title, cmap="Blues", vmin=0, vmax=None):
    im = ax.pcolormesh(e, e, Hn.T, cmap=cmap, vmin=vmin, vmax=vmax)
    ax.plot([-60, 60], [-60, 60], color="#9e9e9e", lw=0.8, ls=":"); ax.axhline(0, color="#616161", lw=0.5); ax.axvline(0, color="#616161", lw=0.5)
    ax.set_xlabel("TRUE β [deg]"); ax.set_ylabel("EMITTED / PREDICTED β [deg]"); ax.set_title(title, fontsize=9); ax.set_aspect("equal"); return im
Hd, nd_ = H(dx, dy); Hp, np_ = H(xp, yp); Hm2, nm2_ = H(x_all[~away], y_all[~away])      # - facing NOT mirrored here
with PdfPages(os.path.join(HERE, "figs/disc_beta_drawing2.pdf")) as pdf:
    Ht, nt_ = H(dx, tgt_y)
    fig, axs = plt.subplots(2, 5, figsize=(30, 13), constrained_layout=True); axes = axs[0]
    vmax = np.percentile(Hd[Hd > 0], 99)
    draw(axes[0], Hd, f"SmartPixels dump, AVERAGE of α −25..−10° and −5..+5°\nN={len(dx)}", vmax=vmax)
    draw(axes[1], Hp, f"Phase-2 discs, + facing (w away from IP)\nN={len(xp)}", vmax=vmax)
    draw(axes[2], Hm2, f"Phase-2 discs, − facing (w toward IP)\nN={int((~away).sum())}", vmax=vmax)
    for ax, Hx, nx, lab in ((axes[3], Hp, np_, "+ facing"), (axes[4], Hm2, nm2_, "− facing")):
        diff = np.where((nx[:, None] > 200) & (nd_[:, None] > 30), Hx - Hd, np.nan)
        im = draw(ax, diff, f"DIFFERENCE: ({lab}) − (dump average)\n(true-β columns with N>200 disc, N>30 dump)", cmap="RdBu_r", vmin=-0.15, vmax=0.15)
        print(lab, "max |diff|:", np.nanmax(np.abs(diff)))
    fig.colorbar(im, ax=axes[3:], label="difference in column fraction", shrink=0.8)
    draw(axs[1, 0], Ht, "TARGET: dump average, bias kept + 1.5x spread", vmax=vmax)
    draw(axs[1, 1], Hp, "+ facing (as above)", vmax=vmax); draw(axs[1, 2], Hm2, "- facing (as above)", vmax=vmax)
    for ax, Hx, nx, lab in ((axs[1, 3], Hp, np_, "+ facing"), (axs[1, 4], Hm2, nm2_, "- facing")):
        diff = np.where((nx[:, None] > 200) & (nt_[:, None] > 30), Hx - Ht, np.nan)
        im = draw(ax, diff, f"DIFFERENCE: ({lab}) - (1.5x TARGET average)", cmap="RdBu_r", vmin=-0.15, vmax=0.15)
        print(lab, "vs target max |diff|:", np.nanmax(np.abs(diff)))
    fig.colorbar(im, ax=axs[1, 3:], label="difference in column fraction", shrink=0.8)
    fig.suptitle("Disc β vs the SmartPixels dump average: colour = fraction of each TRUE-β column. Diagonal = perfect. No mirroring. Top row: vs the 1x dump average; bottom row: vs the 1.5x target average.", fontsize=10)
    pdf.savefig(fig); plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 6.5), constrained_layout=True)
    c = 0.5 * (e[1:] + e[:-1])
    for lab, x, y, col, ls in (("SmartPixels dump (α-band average)", dx, dy, "#1b1b1b", "-"), ("discs + facing", xp, yp, "#e8742c", "-"),
                               ("discs − facing (mirrored)", xm, ym, "#2a78d6", "--")):
        med, lo, hi = [], [], []
        for i in range(len(c)):
            m = (x >= e[i]) & (x < e[i + 1])
            if m.sum() >= 30: med.append(np.median(y[m])); lo.append(np.quantile(y[m], .16)); hi.append(np.quantile(y[m], .84))
            else: med.append(np.nan); lo.append(np.nan); hi.append(np.nan)
        ax.plot(c, med, color=col, ls=ls, lw=2, label=f"{lab}: median"); ax.fill_between(c, lo, hi, color=col, alpha=0.12, label=f"{lab}: 16-84%")
    ax.plot([-60, 60], [-60, 60], color="#9e9e9e", lw=0.8, ls=":", label="perfect")
    ax.set_xlim(-45, 45); ax.set_ylim(-45, 45); ax.set_xlabel("TRUE β [deg]"); ax.set_ylabel("EMITTED / PREDICTED β [deg]"); ax.grid(True, color="#eeeeee")
    fig.legend(loc="outside lower center", ncol=3, fontsize=8, frameon=False)
    fig.suptitle("Median and 16-84% band of emitted β vs true β", fontsize=10)
    pdf.savefig(fig); plt.close(fig)
print("dump N", len(dx), "+facing N", len(xp), "-facing N", len(xm))
