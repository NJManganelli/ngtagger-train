"""τ charge tagging by truth class (true τ⁺, true τ⁻), run 2: the four input sets and the stock NG tagger, per sample and
combined.

For true τ⁺ (τ⁻) jets:
  right sign      = P(τ⁺) > P(τ⁻) (P(τ⁻) > P(τ⁺));
  charge-tag eff. = τ-ID AND right sign, with τ-ID = (P(τ⁺)+P(τ⁻)) / (P(τ⁺)+P(τ⁻)+P(light)+P(gluon)) above the threshold
                    giving 10 % mistag of the region's light + gluon test jets, per tagger.
Binomial errors.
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

OUTDIR = os.path.dirname(os.path.abspath(__file__))
TRUTH = [("taup", "τ⁺", "taum"), ("taum", "τ⁻", "taup")]
TAGGERS = V.INPUT_SETS + [("stock", "stock (not retrained)")]
CI = V.CI


def metrics(prob, lab):
    pp, pm = prob[:, CI["taup"]], prob[:, CI["taum"]]
    disc = (pp + pm) / np.maximum(pp + pm + prob[:, CI["light"]] + prob[:, CI["gluon"]], 1e-12)
    bkg = np.isin(lab, [CI["light"], CI["gluon"]])
    thr = np.quantile(disc[bkg], 0.9)
    out = {}
    for cls, _, opp in TRUTH:
        t = lab == CI[cls]
        right = prob[t, CI[cls]] > prob[t, CI[opp]]
        ide = disc[t] > thr
        out[cls] = {"n": int(t.sum()), "right_sign": float(right.mean()), "charge_tag_eff": float((ide & right).mean()),
                    "id_eff": float(ide.mean()), "right_given_id": float(right[ide].mean()) if ide.any() else float("nan")}
    return out


def err(p, n):
    return float(np.sqrt(max(p * (1 - p), 0) / n)) if n else float("nan")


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
            R[(rk, var, m)] = metrics(d["prob"][sel], d["label"][sel])
        sel = rsel(S["sample"])
        R[(rk, "stock", m)] = metrics(S["stock"][sel], base["label"][sel])

COL = {"IIII": "#000000", "AAAA": "#0072B2", "AAAI": "#E69F00", "IAAA": "#009E73"}
MK = {"IIII": "s", "AAAA": "o", "AAAI": "^", "IAAA": "D"}
lines = []
for key, title, stem in (("right_sign", "right sign (P(true sign) > P(opposite)), all true τ jets", "tau_charge_rightsign"),
                         ("charge_tag_eff", "τ-ID at 10 % light+gluon mistag AND right sign", "tau_charge_tageff")):
    fig, axes = plt.subplots(2, len(REG), figsize=(6 * len(REG), 8.4), sharex=True, squeeze=False)
    x = np.arange(len(TAGGERS))
    for r, (cls, name, _) in enumerate(TRUTH):
        for c, (rk, rl, _) in enumerate(REG):
            ax = axes[r, c]
            for i, m in enumerate(V.MASKS):
                v = np.array([R[(rk, t, m)][cls][key] for t, _ in TAGGERS])
                e = np.array([err(R[(rk, t, m)][cls][key], R[(rk, t, m)][cls]["n"]) for t, _ in TAGGERS])
                ax.errorbar(x + (i - 1.5) * 0.12, v, yerr=e, fmt=MK[m], color=COL[m], ms=5, capsize=2, lw=1.1,
                            label=m + (" (OT only)" if m == "IIII" else ""))
            if key == "right_sign":
                ax.axhline(0.5, color="#999999", lw=0.8, ls=":")
            ax.set_ylim(0, 1)
            ax.grid(True, axis="y", color="#dddddd", lw=0.6)
            ax.set_title(f"{rl}: true {name} ({R[(rk, 'baseline', 'AAAA')][cls]['n']} test jets)", fontsize=10)
            ax.set_xticks(x)
            ax.set_xticklabels(["baseline", "+ heads", "+ tracks", "+ tracks\n& heads", "stock"], fontsize=8)
        axes[r, 0].set_ylabel("fraction of true τ jets")
    axes[0, 0].legend(loc="lower left", fontsize=8, frameon=False)
    fig.suptitle(f"τ charge tagging by truth class: {title}", fontsize=12)
    fig.text(0.01, 0.004, V.FOOT + " τ-ID threshold set on each region's own light+gluon test jets. Binomial errors.",
             fontsize=7, color="#555555", wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(OUTDIR, f"{stem}.{ext}"), **({"dpi": 100} if ext == "png" else {}))
for rk, rl, _ in REG:
    for cls, name, _ in TRUTH:
        lines.append(f"\n{rl}, true {name}: right sign | τ-ID@10% and right sign | right sign given τ-ID")
        for t, tl in TAGGERS:
            lines.append(f"  {tl:22s} " + "  ".join(
                f"{m} {R[(rk, t, m)][cls]['right_sign']:.3f}/{R[(rk, t, m)][cls]['charge_tag_eff']:.3f}/"
                f"{R[(rk, t, m)][cls]['right_given_id']:.3f}" for m in V.MASKS) + f"   (n {R[(rk, t, 'AAAA')][cls]['n']})")
text = "\n".join(lines)
print(text)
open(os.path.join(OUTDIR, "tau_charge_by_truth.txt"), "w").write(__doc__ + f"\njob {V.JOB}\n" + text + "\n")
json.dump({f"{rk}@{t}@{m}": v for (rk, t, m), v in R.items()}, open(os.path.join(OUTDIR, "tau_charge_by_truth.json"), "w"),
          indent=1)
