"""One-vs-all ROC curves (b, c, τ⁺, τ⁻ vs all other classes) of run 2's deployed taggers, per sample and combined.

Score for "X vs all" = the softmax probability of class X; background = every other labelled class. Rows: both samples,
TTbar, H→ττ; columns: the four input sets; curves: the four IT masks.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2common as V  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from sklearn.metrics import roc_auc_score, roc_curve  # noqa: E402

OUTDIR = os.path.dirname(os.path.abspath(__file__))
TARGETS = [("b", "b"), ("charm", "c"), ("taup", "τ⁺"), ("taum", "τ⁻")]
STYLE = {"IIII": ("#000000", "--", "IIII (OT only)"), "AAAA": ("#0072B2", "-", "AAAA"),
         "AAAI": ("#E69F00", "-.", "AAAI"), "IAAA": ("#009E73", ":", "IAAA")}

P, ev, samples = V.load()
R = V.regions(samples)
aucs, figs = {}, []
for cls, name in TARGETS:
    ci = V.CI[cls]
    fig, axes = plt.subplots(len(R), 4, figsize=(19, 4.6 * len(R)), sharey=True, squeeze=False)
    for r, (rk, rl, rsel) in enumerate(R):
        for c, (var, vl) in enumerate(V.INPUT_SETS):
            ax = axes[r, c]
            nsig = None
            for m in V.MASKS:
                d = P[(var, m)]["ens"]
                sel = rsel(d["sample"])
                y, s = d["label"][sel] == ci, d["prob"][sel, ci]
                nsig = int(y.sum()) if nsig is None else nsig
                if y.sum() < 5:
                    continue
                fpr, tpr, _ = roc_curve(y, s)
                auc = roc_auc_score(y, s)
                aucs[f"{cls}_vs_all@{rk}@{var}@{m}"] = {"auc": float(auc), "n_sig": int(y.sum()), "n_bkg": int((~y).sum())}
                col, ls, lab = STYLE[m]
                ax.plot(tpr, np.clip(fpr, 1e-5, 1), color=col, ls=ls, lw=2, label=f"{lab}: AUC {auc:.3f}")
            ax.set_yscale("log")
            ax.set_xlim(0, 1)
            ax.set_ylim(1e-4, 1)
            ax.grid(True, color="#dddddd", lw=0.6)
            ax.set_title(f"{rl}: {vl}", fontsize=10)
            ax.set_xlabel(f"{name}-jet efficiency")
            ax.legend(loc="lower right", fontsize=8, frameon=False, title=f"{nsig} {name} test jets (AAAA)",
                      title_fontsize=8)
        axes[r, 0].set_ylabel("efficiency of all other jets")
    fig.suptitle(f"{name} vs all: score = P({name})", fontsize=13)
    fig.text(0.01, 0.004, V.FOOT, fontsize=7, color="#555555", wrap=True)
    fig.tight_layout(rect=(0, 0.025, 1, 0.97))
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(OUTDIR, f"roc_{cls}_vs_all.{ext}"), **({"dpi": 90} if ext == "png" else {}))
    figs.append(fig)
with PdfPages(os.path.join(OUTDIR, "roc_one_vs_all.pdf")) as pdf:
    for f in figs:
        pdf.savefig(f)
json.dump({"job": V.JOB, "score": "softmax P(class)", "background": "every other labelled class", "aucs": aucs},
          open(os.path.join(OUTDIR, "roc_one_vs_all_auc.json"), "w"), indent=1)
for k, v in aucs.items():
    print(f"{k:40s} AUC {v['auc']:.3f}  sig {v['n_sig']:5d}")
