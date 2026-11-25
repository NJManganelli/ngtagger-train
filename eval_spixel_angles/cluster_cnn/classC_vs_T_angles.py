"""Distribution of EMITTED angles (production output, approved angle-space construction, knn class C): class T vs class C,
split into class C 'linked but truth inconsistent' and class C 'unlinked'. Also the CNN estimate for each group and the true angle
for class T. Per region (IL2-4, IL1, ID1-4) and angle (CMS alpha, beta). Test events. Saturation counts on the table page."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
HERE = os.path.dirname(os.path.abspath(__file__)); deg = lambda c: np.degrees(np.arctan(c))
O = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_v2/preds/emu_ang.parquet",
                    columns=["region", "surface", "clsT", "linkClass", "trueCotA", "trueCotB", "cnnCotA", "cnnCotB",
                             "emuCotA_knn", "emuCotB_knn", "satA_knn", "satB_knn", "emuCotA_T", "emuCotB_T", "satA_T", "satB_T"])
REG = [("IL2-4", O.surface.isin(["IL2", "IL3", "IL4"]).values), ("IL1", (O.surface == "IL1").values), ("ID1-4", (O.region == "disc").values)]
T = O.clsT.values; CL = (~T) & (O.linkClass.values == 2); CU = (~T) & (O.linkClass.values == 1)
e = {"A": np.linspace(-70, 70, 141), "B": np.linspace(-90, 90, 181)}
rows = []; fig, axes = plt.subplots(2, 3, figsize=(18, 10), constrained_layout=True)
for i, v in enumerate("AB"):
    for j, (rn, rm) in enumerate(REG):
        ax = axes[i, j]
        emitT = deg(O[f"emuCot{v}_T"].values)                     # class T output
        emitC = deg(O[f"emuCot{v}_knn"].values)                   # production output (class C route for non-T rows)
        curves = [("class T: TRUE angle", deg(O[f"trueCot{v}"].values)[rm & T], "#9e9e9e", "-", 1.4),
                  ("class T: EMITTED", emitT[rm & T], "#e8742c", "-", 2.0),
                  ("class C, linked (bad truth): EMITTED", emitC[rm & CL], "#1f9e76", "-", 1.6),
                  ("class C, unlinked: EMITTED", emitC[rm & CU], "#2a78d6", "-", 1.6),
                  ("class C, unlinked: CNN estimate (before emulation)", deg(O[f"cnnCot{v}"].values)[rm & CU], "#2a78d6", ":", 1.2)]
        for lab, x, col, ls, lw in curves:
            x = x[np.isfinite(x)]; h, _ = np.histogram(np.clip(x, e[v][0] + 1e-6, e[v][-1] - 1e-6), bins=e[v])
            ax.stairs(h / max(h.sum(), 1) / np.diff(e[v]), e[v], color=col, ls=ls, lw=lw, label=lab)
            rows.append(dict(region=rn, angle="alpha" if v == "A" else "beta", curve=lab, N=len(x), mean=round(float(np.mean(x)), 2),
                             rms=round(float(np.sqrt(np.mean(x ** 2))), 2), frac_abs_gt60=f"{100*np.mean(np.abs(x) > 60):.2f}%"))
        for lab, sm in (("class T", rm & T), ("class C", rm & ~T)):
            s = O[f"sat{v}_T"].values[sm] if lab == "class T" else O[f"sat{v}_knn"].values[sm]
            rows.append(dict(region=rn, angle="alpha" if v == "A" else "beta", curve=f"SATURATED (|angle| hit 90 - 0.01 deg): {lab}",
                             N=int(sm.sum()), mean=np.nan, rms=np.nan, frac_abs_gt60=f"{100*np.nanmean(s):.3f}%"))
        ax.set_yscale("log"); ax.set_ylim(1e-6, 0.3); ax.grid(True, color="#eeeeee")
        ax.set_title(f"CMS {'α (bending)' if v == 'A' else 'β'} — {rn}", fontsize=10); ax.set_xlabel("angle [deg]"); ax.set_ylabel("density (unit area)")
h_, l_ = axes[0, 0].get_legend_handles_labels(); fig.legend(h_, l_, loc="outside lower center", ncol=3, fontsize=9, frameon=False)
fig.suptitle("Emitted angle distributions: class T vs class C (linked-bad-truth, unlinked). Test events.", fontsize=11)
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "results/classC_vs_T_angles.csv"), index=False)
with PdfPages(os.path.join(HERE, "figs/classC_vs_T_angles.pdf")) as pdf:
    pdf.savefig(fig); plt.close(fig)
    for (rn, an), t in R.groupby(["region", "angle"], sort=False):
        f2, a2 = plt.subplots(figsize=(13, 0.34 * len(t) + 1.2)); a2.axis("off")
        tb = a2.table(cellText=t.drop(columns=["region", "angle"]).values, colLabels=["curve", "N", "mean", "rms", "frac |angle|>60 (or saturated frac)"],
                      loc="center", cellLoc="left"); tb.auto_set_font_size(False); tb.set_fontsize(9); tb.auto_set_column_width([0, 1, 2, 3, 4])
        a2.set_title(f"{rn}, CMS {an}", fontsize=10); pdf.savefig(f2, bbox_inches="tight"); plt.close(f2)
pd.set_option("display.width", 220); print(R.to_string(index=False))
