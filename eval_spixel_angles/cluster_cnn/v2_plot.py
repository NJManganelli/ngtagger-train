"""Continuous core-RMS resolution vs true angle per surface (IL1-4, ID1-4) from results/v2_profiles_<name>.csv (v2_eval.py):
chosen models + SmartPixels payload + 1.5 x payload (target) + the SmartPixels dump (PixelAV, all angles, dotted).
Also 18-bin confusion panels for chosen models from V2/confusion_<name>.npz.
usage: v2_plot.py <profiles name> <out tag> model1 model2 ...
"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from v2_common import HERE, V2, EDGES

name, out, models = sys.argv[1], sys.argv[2], sys.argv[3:]
P = pd.read_csv(os.path.join(HERE, "results", f"v2_profiles_{name}.csv"))
PAL = ["#2a78d6", "#e8742c", "#1f9e76", "#b04a9c", "#c9a100", "#e34948", "#4a3aa7", "#7a7a7a"]
SURF = [f"IL{k}" for k in range(1, 5)] + [f"ID{k}" for k in range(1, 5)]
SPR = {"A": (-47.1, 36.7), "B": (-46.9, 46.9)}
variant = lambda t: t.split("_", 1)[1] if t.startswith(("barrel", "disc")) else t   # same colour for barrel/disc of a variant
VARS = list(dict.fromkeys(variant(t) for t in models))
for ang in "AB":
    fig, axes = plt.subplots(4, 4, figsize=(20, 16), constrained_layout=True)
    for i, s in enumerate(SURF):
        axw, axt = axes[(i // 4) * 2, i % 4], axes[(i // 4) * 2 + 1, i % 4]
        q = P[(P.angle == ang) & (P.surface == s)]
        pl = q[q.model == "payload"]
        axw.plot(pl.x, pl.core_rms, color="#1b1b1b", lw=2, label="SmartPixels payload")
        axw.plot(pl.x, 1.5 * pl.core_rms, color="#1b1b1b", lw=1.3, ls="--", label="1.5 x payload (target)")
        sp = P[(P.angle == ang) & (P.model == "spdump")]
        axw.plot(sp.x, sp.core_rms, color="#7a7a7a", lw=1.3, ls=":", label="SP model dump (PixelAV)")
        for mdl in models:
            d = q[q.model == mdl]
            if len(d):
                c = PAL[VARS.index(variant(mdl)) % len(PAL)]
                axw.plot(d.x, d.core_rms, color=c, lw=1.6, label=mdl)
                axt.plot(d.x, d["tail"], color=c, lw=1.6, label=mdl)
        for a_ in (axw, axt):
            for v in SPR[ang]:
                a_.axvline(v, color="#9e9e9e", lw=0.8, ls=":")
            a_.grid(True, which="both", color="#e6e6e6", lw=0.5)
        axw.set_yscale("log"); axw.set_ylim(0.2, 100)
        axw.set_title(f"{s} cot{'Alpha' if ang == 'A' else 'Beta'}: robust core RMS (about 0) [deg]", fontsize=9)
        axt.set_title(f"{s}: fraction outside the core", fontsize=9); axt.set_ylim(0, 0.6)
        axt.set_xlabel("true angle [deg] (atan cot; 0 = normal)", fontsize=8)
        axw.legend(fontsize=6)
    fig.suptitle(f"v2 cluster CNNs vs SmartPixels, cot{'Alpha' if ang == 'A' else 'Beta'} (test events, helix-consistent labels). "
                 "Dotted verticals = SmartPixels training range.", fontsize=11)
    fig.savefig(os.path.join(HERE, "figs", f"v2_res_vs_angle_{out}_{ang}.pdf"), dpi=110); plt.close(fig)
C = np.load(os.path.join(V2, f"confusion_{name}.npz"))
fig, axes = plt.subplots(len(models) * 2, 8, figsize=(26, 6.6 * len(models)), constrained_layout=True, squeeze=False)
for r, mdl in enumerate(models):
    for a, ang in enumerate("BA"):
        e = EDGES[ang]
        for j, s in enumerate(SURF):
            ax = axes[2 * r + a, j]; k = f"{mdl}|{s}|{ang}"
            if k not in C:
                ax.axis("off"); continue
            Hn = C[k]
            ax.imshow(Hn, origin="lower", cmap="Blues", vmin=0, vmax=max(float(np.nanmax(Hn)), 1e-3), extent=[e[0], e[-1], e[0], e[-1]])
            ax.plot([e[0], e[-1]], [e[0], e[-1]], color="#9e9e9e", lw=0.6, ls=":")
            ax.set_title(f"{mdl} {s} cot{'Beta' if ang == 'B' else 'Alpha'}", fontsize=7); ax.tick_params(labelsize=6)
            if j == 0:
                ax.set_ylabel("true [deg]", fontsize=7)
            ax.set_xlabel("pred [deg]", fontsize=7)
fig.savefig(os.path.join(HERE, "figs", f"v2_confusion_{out}.pdf"), dpi=90); plt.close(fig)
print("wrote figs for", out)
