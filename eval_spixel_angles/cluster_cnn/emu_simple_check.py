"""SIMPLE sanity plot for the approved emulator settings (bias kept + 1.5 x spread; nearest dump rows outside coverage):
per angle (CMS alpha, CMS beta) and region, residual = output - truth (degrees, log-y, unit area):
  grey  = SmartPixels Conv1D_Full dump, 1x (rescaled to physical units, CMS frame, PixelAV angle distribution)
  black = TARGET: the same dump with its per-cell bias kept and spread x1.5 (cells: 5x5 deg in (alpha, beta))
  orange= Phase-2 class T (TP-linked, helix-consistent): emulated - truth
  green = Phase-2 class C route applied to linked clusters (closure: CNN + donor + response) - truth
Phase-2 = held-out test events. The target (black) is on the PixelAV angle distribution; T/C are on the Phase-2 one."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
SF = {"cotA": 6.528905408493022, "cotB": 1.8827422609846889}
D = pd.read_parquet(os.path.expanduser("~/smartpixels/ngtagger-train/2t-Conv1D_Full-2bit_optimized-vars.parquet"))
deg = lambda c: np.degrees(np.arctan(c))
# CMS frame: CMS alpha = spec cotB, CMS beta = spec cotA (pure swap)
tA, pA = deg(D.cotBtrue * SF["cotB"]), deg(D.cotB * SF["cotB"]); tB, pB = deg(D.cotAtrue * SF["cotA"]), deg(D.cotA * SF["cotA"])
rD = {"A": (pA - tA).values, "B": (pB - tB).values}
cell = (np.floor(tA / 5).astype(int) * 1000 + np.floor(tB / 5).astype(int)).values
tgt = {}
for v in "AB":
    med = pd.Series(rD[v]).groupby(cell).transform("median").values
    tgt[v] = med + 1.5 * (rD[v] - med)
O = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_v2/preds/emu_bs_barrel_pos_hubsig.parquet",
                    columns=["region", "surface", "clsT", "trueA", "trueB", "emuA_bs", "emuB_bs", "emuA_Cpath_bs", "emuB_Cpath_bs"])
wrap = lambda d: (d + 90) % 180 - 90
def stats(r):
    r = r[np.isfinite(r)]; m = np.median(r); s = 1.4826 * np.median(np.abs(r - m)); k = np.abs(r - m) < 2.5 * s
    for _ in range(20):
        mu, sd = r[k].mean(), r[k].std(); k2 = np.abs(r - mu) < 2.5 * sd
        if (k2 == k).all(): break
        k = k2
    return np.sqrt(np.mean(r[k] ** 2)), np.sqrt(np.mean(r ** 2)), np.mean(np.abs(r) > 10)
GROUPS = [("barrel IL2-4", O.surface.isin(["IL2", "IL3", "IL4"])), ("barrel IL1 (3D)", O.surface == "IL1"), ("discs ID1-4", O.region == "disc")]
e = np.linspace(-60, 60, 121)
ST = []
fig, axes = plt.subplots(2, 3, figsize=(16, 10), constrained_layout=True)
for i, v in enumerate("AB"):
    for j, (gname, gm) in enumerate(GROUPS):
        ax = axes[i, j]; T = gm.values & O.clsT.values
        curves = [("SmartPixels dump 1x", rD[v], "#9e9e9e", 1.5, "-"),
                  ("TARGET: dump, bias kept + 1.5x spread", tgt[v], "#1b1b1b", 2.2, "-"),
                  ("Phase-2 class T (truth-linked)", wrap(O[f"emu{v}_bs"].values[T] - O[f"true{v}"].values[T]), "#e8742c", 1.6, "-"),
                  ("Phase-2 class C route (closure on linked)", wrap(O[f"emu{v}_Cpath_bs"].values[T] - O[f"true{v}"].values[T]), "#1f9e76", 1.6, "--")]
        # target REWEIGHTED to this group's Phase-2 true-angle distribution (5x5 deg cells) = what class T should reproduce
        pc = (np.floor(O.trueA.values[T] / 5).astype(int) * 1000 + np.floor(O.trueB.values[T] / 5).astype(int))
        wP = pd.Series(pc).value_counts(normalize=True); wD = pd.Series(cell).value_counts(normalize=True)
        wrow = (pd.Series(cell).map(wP).fillna(0) / pd.Series(cell).map(wD)).values
        cov = wP.index.isin(wD.index); covfrac = wP[cov].sum()
        curves.insert(2, (f"TARGET reweighted to Phase-2 angles ({100*covfrac:.0f}% of mass in dump cells)", tgt[v], "#1b1b1b", 1.4, ":"))
        W = {len(curves) - 3: wrow}
        for ci, (lab, r, col, lw, ls) in enumerate(curves):
            w = W.get(ci)
            if w is not None:
                ok = np.isfinite(r); r, w = r[ok], w[ok]
                h, _ = np.histogram(np.clip(r, e[0] + 1e-6, e[-1] - 1e-6), bins=e, weights=w)
                idx = np.random.default_rng(0).choice(len(r), 200000, p=w / w.sum()); c, f, g = stats(r[idx])
                ax.stairs(h / h.sum() / np.diff(e), e, color=col, lw=lw, ls=ls, label=lab); ST.append((gname, v, lab, c, f, g))
                continue
            r = r[np.isfinite(r)]; h, _ = np.histogram(np.clip(r, e[0] + 1e-6, e[-1] - 1e-6), bins=e)
            c, f, g = stats(r)
            ax.stairs(h / h.sum() / np.diff(e), e, color=col, lw=lw, ls=ls, label=lab); ST.append((gname, v, lab, c, f, g))
        ax.set_yscale("log"); ax.set_ylim(1e-6, 1); ax.grid(True, color="#eeeeee")
        ax.set_title(f"CMS {'α (bending)' if v == 'A' else 'β'} — {gname}", fontsize=10)
        ax.set_xlabel("output − truth [deg] (ends = overflow)"); ax.set_ylabel("density (unit area)")
fig.suptitle("Emulator sanity check (approved settings: bias kept + 1.5× spread, nearest dump rows outside coverage). "
             "Black = target on the PixelAV angle mix; orange/green = what Phase-2 clusters get.", fontsize=10)
h_, l_ = axes[0, 0].get_legend_handles_labels()
fig.legend(h_, l_, loc="outside lower center", ncol=3, fontsize=9, frameon=False)
from matplotlib.backends.backend_pdf import PdfPages
T = pd.DataFrame(ST, columns=["group", "angle", "curve", "core RMS [deg]", "full RMS [deg]", "frac >10 deg"])
T["angle"] = T.angle.map({"A": "CMS alpha", "B": "CMS beta"}); T["frac >10 deg"] = (100 * T["frac >10 deg"]).round(1).astype(str) + "%"
T[["core RMS [deg]", "full RMS [deg]"]] = T[["core RMS [deg]", "full RMS [deg]"]].round(1)
T.to_csv(os.path.join(HERE, "results/emu_simple_check.csv"), index=False)
with PdfPages(os.path.join(HERE, "figs/emu_simple_check.pdf")) as pdf:
    pdf.savefig(fig)
    for ang in ("CMS alpha", "CMS beta"):
        t = T[T.angle == ang].drop(columns="angle")
        f2, a2 = plt.subplots(figsize=(16, 0.32 * len(t) + 1.2)); a2.axis("off")
        tb = a2.table(cellText=t.values, colLabels=t.columns, loc="center", cellLoc="left", colLoc="left"); tb.auto_set_font_size(False); tb.set_fontsize(9)
        tb.auto_set_column_width(list(range(t.shape[1]))); a2.set_title(f"Statistics per panel -- {ang}", fontsize=11)
        pdf.savefig(f2, bbox_inches="tight"); plt.close(f2)
print("saved")
print("ok")
