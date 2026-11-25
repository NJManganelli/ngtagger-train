"""Class-C trade-off: closure width (full RMS, frac > 10 deg) vs leak-test AUC gain over the strong-probe base, per
variant (results/emu_{EMU}_tradeoff.csv + emu_{EMU}_leak.json; EMU=ang default (v2_emu_angle.py), EMU=cot -> *_cotspace) -> figs/emu_classC_tradeoff.pdf.
Shared legend outside the axes; the numbers are on a separate table page."""
import os, json, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
HERE = os.path.dirname(os.path.abspath(__file__))
TAG = os.environ.get("EMU", "ang"); SFX = "" if TAG == "ang" else "_cotspace"
T = pd.read_csv(os.path.join(HERE, "results", f"emu_{TAG}_tradeoff.csv")); L = json.load(open(os.path.join(HERE, "results", f"emu_{TAG}_leak.json")))
VARS = ["old", "cells+", "knn", "knn_l0.75", "knn_l0.5", "nodonor"]
PAL = dict(zip(VARS, ["#1f9e76", "#c9a100", "#2a78d6", "#4a3aa7", "#b04a9c", "#e8742c", "#e34948"]))
PAN = [("barrel", "IL2-4"), ("barrel", "IL1"), ("disc", "ID1-4")]
rows = []
fig, axes = plt.subplots(2, 3, figsize=(15, 9), layout="constrained")
for j, (reg, g) in enumerate(PAN):
    for i, met in enumerate(("full", "gt10")):
        ax = axes[i, j]
        for v in VARS:
            dA = L[reg][v] - L[reg]["strong probe base"]
            for ang, mk in (("alpha", "o"), ("beta", "s")):
                r = T[(T.region == reg) & (T.group == g) & (T.variant == v) & (T.angle == ang)].iloc[0]
                ax.scatter(dA, r[met], color=PAL[v], marker=mk, s=45, label=f"{v} ({ang})")
                if i == 0:
                    rows.append(dict(group=g, variant=v, angle=ang, dAUC=round(dA, 4), full_rms_deg=round(r.full, 2), core_deg=round(r.core, 2), frac_gt10=f"{100*r.gt10:.1f}%"))
            ref = T[(T.region == reg) & (T.group == g) & (T.variant == "class T")]
        for ang, ls in (("alpha", "--"), ("beta", ":")):
            ax.axhline(ref[ref.angle == ang][met].iloc[0], color="#1b1b1b", lw=1, ls=ls, label=f"class T ({ang})")
        ax.set_xlabel("leak AUC gain over the strong-probe base"); ax.set_ylabel("class-C full RMS [deg]" if met == "full" else "class-C fraction |res| > 10 deg")
        ax.set_title(f"{g}: {'full RMS' if met == 'full' else 'fraction > 10 deg'}", fontsize=10); ax.grid(True, color="#eeeeee")
h_, l_ = axes[0, 0].get_legend_handles_labels()
fig.legend(h_, l_, loc="outside lower center", ncol=6, fontsize=8, frameon=False)
fig.suptitle("Class-C tightening: closure width vs tell (AUC gain). Circles alpha, squares beta; black lines = class T.", fontsize=10)
t = pd.DataFrame(rows)
with PdfPages(os.path.join(HERE, "figs", f"emu_classC_tradeoff{SFX}.pdf")) as pdf:
    pdf.savefig(fig); plt.close(fig)
    f2, a2 = plt.subplots(figsize=(12, 0.3 * len(t) + 1)); a2.axis("off")
    tb = a2.table(cellText=t.values, colLabels=t.columns, loc="center", cellLoc="left"); tb.auto_set_font_size(False); tb.set_fontsize(8)
    a2.set_title("Class-C variants: leak AUC gain vs closure width", fontsize=10); pdf.savefig(f2, bbox_inches="tight")
print(t.to_string(index=False))
