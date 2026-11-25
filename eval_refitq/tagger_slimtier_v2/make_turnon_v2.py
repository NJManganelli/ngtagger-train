"""Tagging efficiency vs gen pT at 10 % light+gluon mistag, every tag class, run 2: four input sets + the stock tagger,
per sample and combined.

For tag class X in b, c, τ (τ⁺ + τ⁻), μ, e: discriminant P(X) / (P(X) + P(light) + P(gluon)); threshold at 10 % mistag of
the region's light + gluon test jets (all pT), per tagger; efficiency = fraction of the true-X test jets above it per
gen-pT bin. Gen pT: the GenJet's pT (b, c), the visible τ pT (τ), the lepton pT (μ, e). Denominator: labelled test jets in
the acceptance (tagging efficiency only, not L1 jet finding). Clopper-Pearson 68 % errors; bins with < 5 jets not drawn.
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
from scipy.stats import beta  # noqa: E402

OUTDIR = os.path.dirname(os.path.abspath(__file__))
TAGS = [("b", ["b"], "b"), ("c", ["charm"], "c"), ("tau", ["taup", "taum"], "τ (τ⁺ + τ⁻)"), ("mu", ["muon"], "μ"),
        ("e", ["electron"], "e")]
TAGGERS = V.INPUT_SETS + [("stock", "stock (not retrained)")]
BINS = np.array([5, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 250])
CI = V.CI


def cp(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.0
    return float(lo), float(hi)


def turnon(prob, lab, gpt, sig):
    num = prob[:, [CI[c] for c in sig]].sum(1)
    disc = num / np.maximum(num + prob[:, CI["light"]] + prob[:, CI["gluon"]], 1e-12)
    bkg = np.isin(lab, [CI["light"], CI["gluon"]])
    thr = np.quantile(disc[bkg], 0.9)
    s = np.isin(lab, [CI[c] for c in sig])
    ok = disc > thr
    out = {"n_sig": int(s.sum()), "eff_all": float(ok[s].mean()) if s.any() else float("nan"), "bins": []}
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        b = s & (gpt >= lo) & (gpt < hi)
        n, k = int(b.sum()), int((b & ok).sum())
        out["bins"].append({"lo": float(lo), "hi": float(hi), "n": n, "k": k, "eff": k / n if n else float("nan"),
                            "cp": cp(k, n) if n else (float("nan"), float("nan"))})
    return out


P, ev, samples = V.load()
REG = V.regions(samples)
R = {}
for m in V.MASKS:
    base = P[("baseline", m)]["ens"]
    S = V.aux(m, base, samples)
    for rk, _, rsel in REG:
        for var, _ in V.INPUT_SETS:
            d = P[(var, m)]["ens"]
            sel = rsel(d["sample"])
            for t, sig, _ in TAGS:
                R[(t, rk, var, m)] = turnon(d["prob"][sel], d["label"][sel], S["gen_pt"][sel], sig)
        sel = rsel(S["sample"])
        for t, sig, _ in TAGS:
            R[(t, rk, "stock", m)] = turnon(S["stock"][sel], base["label"][sel], S["gen_pt"][sel], sig)

COL = {"IIII": "#000000", "AAAA": "#0072B2", "AAAI": "#E69F00", "IAAA": "#009E73"}
MK = {"IIII": "s", "AAAA": "o", "AAAI": "^", "IAAA": "D"}
figs, lines = [], []
for t, sig, name in TAGS:
    rows = [(rk, rl) for rk, rl, _ in REG if R[(t, rk, "baseline", "AAAA")]["n_sig"] >= 50]
    fig, axes = plt.subplots(len(rows), len(TAGGERS), figsize=(4.3 * len(TAGGERS), 4.2 * len(rows)), sharey=True,
                             squeeze=False)
    for r, (rk, rl) in enumerate(rows):
        lines.append(f"\n{name}, {rl}: overall efficiency at 10 % udsg mistag (true {name} test jets: "
                     f"{R[(t, rk, 'baseline', 'AAAA')]['n_sig']})")
        for c, (var, vl) in enumerate(TAGGERS):
            ax = axes[r, c]
            for i, m in enumerate(V.MASKS):
                x = R[(t, rk, var, m)]
                ctr = np.array([(b["lo"] + b["hi"]) / 2 for b in x["bins"]])
                eff = np.array([b["eff"] for b in x["bins"]])
                lo = np.array([b["cp"][0] for b in x["bins"]])
                hi = np.array([b["cp"][1] for b in x["bins"]])
                ok = np.array([b["n"] >= 5 for b in x["bins"]])
                ax.errorbar((ctr * (1 + (i - 1.5) * 0.015))[ok], eff[ok], yerr=[(eff - lo)[ok], (hi - eff)[ok]],
                            fmt=MK[m] + "-", color=COL[m], ms=4, lw=1.1, capsize=2,
                            label=f"{m}: {x['eff_all']:.2f} overall")
            lines.append(f"  {vl:22s} " + "  ".join(f"{m} {R[(t, rk, var, m)]['eff_all']:.3f}" for m in V.MASKS))
            ax.set_xscale("log")
            ax.set_xlim(BINS[0], BINS[-1])
            ax.set_ylim(0, 1)
            ax.set_xticks([5, 10, 20, 30, 50, 100, 200])
            ax.set_xticklabels(["5", "10", "20", "30", "50", "100", "200"])
            ax.grid(True, color="#dddddd", lw=0.6)
            ax.set_title(f"{rl}: {vl}", fontsize=10)
            ax.set_xlabel(f"gen pT of the {name} jet [GeV]")
            ax.legend(loc="upper left", fontsize=7, frameon=False)
        axes[r, 0].set_ylabel(f"{name}-tag efficiency")
    fig.suptitle(f"{name} tagging efficiency vs gen pT at 10 % light+gluon mistag", fontsize=12)
    fig.text(0.01, 0.004, V.FOOT + " Working point per tagger and region: 10 % mistag of that region's light+gluon "
             "test jets. Tagging efficiency only (not L1 jet finding). Clopper-Pearson 68 % errors.",
             fontsize=7, color="#555555", wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(OUTDIR, f"turnon_{t}_mistag10.{ext}"), **({"dpi": 90} if ext == "png" else {}))
    figs.append(fig)
with PdfPages(os.path.join(OUTDIR, "turnon_mistag10.pdf")) as pdf:
    for f in figs:
        pdf.savefig(f)
text = "\n".join(lines)
print(text)
open(os.path.join(OUTDIR, "turnon_mistag10.txt"), "w").write(__doc__ + f"\njob {V.JOB}\n" + text + "\n")
json.dump({f"{t}@{rk}@{v}@{m}": x for (t, rk, v, m), x in R.items()}, open(os.path.join(OUTDIR, "turnon_mistag10.json"), "w"),
          indent=1)
