"""Figures for FEASIBILITY_flow.md (PNG, light background, fixed colours: real = blue, generated = orange)."""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.expanduser("~/smartpixels/doc-archive/l1-flow-bphys-study/figures_flow")
REAL, GEN, BASE, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#52514e"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.grid": True, "grid.color": "#e4e3df", "grid.linewidth": 0.5,
                     "figure.facecolor": "white", "axes.facecolor": "#fcfcfb", "legend.frameon": False})
PARAMS = ["1/R (relative)", "phi0", "tanL", "z0", "d0"]


def residual_closure(det, name, title):
    z = np.load(os.path.join(HERE, f"proto_{det}_v2", f"eval_{name}.npz"))
    pt, ae, r = z["pt"], z["aeta"], z["rprod"]
    bins = [("pT 2-5 GeV, |eta| < 1.1", (pt < 5) & (ae < 1.1)),
            ("pT >= 5 GeV, |eta| < 1.1", (pt >= 5) & (ae < 1.1)),
            ("pT 2-5 GeV, |eta| 1.8-2.4", (pt < 5) & (ae >= 1.8)),
            ("production radius > 1 cm", r > 1.0)]
    fig, axs = plt.subplots(len(bins), 5, figsize=(11, 8.2), constrained_layout=True)
    edges = np.linspace(-6, 6, 61)
    for i, (bn, s) in enumerate(bins):
        for k in range(5):
            ax = axs[i, k]
            hr, _ = np.histogram(np.clip(z["y_real"][s, k], -5.99, 5.99), edges)
            hg, _ = np.histogram(np.clip(z["y_gen"][s, k], -5.99, 5.99), edges)
            c = 0.5 * (edges[1:] + edges[:-1])
            ax.errorbar(c, hr, yerr=np.sqrt(hr), fmt="o", ms=2.5, color=REAL, lw=0.8, label="real (test)")
            ax.step(edges[:-1], hg, where="post", color=GEN, lw=1.5, label="generated (flow)")
            ax.set_yscale("log")
            ax.set_ylim(0.5, max(hr.max(), hg.max()) * 2)
            if i == len(bins) - 1:
                ax.set_xlabel(f"asinh(residual / s), {PARAMS[k]}")
            if k == 0:
                ax.set_ylabel(f"{bn}\n(n = {s.sum():,})")
            if i == 0 and k == 0:
                ax.legend(loc="upper left", fontsize=7)
    fig.suptitle(title, fontsize=9, color=INK)
    out = os.path.join(DOC, f"closure_residuals_{det}_{name}.png")
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def efficiency_closure(det, which="test_ttbar", title=""):
    rep = json.load(open(os.path.join(HERE, f"proto_{det}_v2", "proto2_report.json")))
    eb = rep[which]["efficiency_bins"]
    fig, axs = plt.subplots(1, 5, figsize=(12, 2.6), constrained_layout=True)
    for ax, (var, rows) in zip(axs, eb.items()):
        rows = np.array(rows)
        x = np.arange(len(rows))
        lab = [f"{lo:g}-{hi:g}" if hi < 1e8 else f">{lo:g}" for lo, hi in rows[:, :2]]
        ax.errorbar(x, rows[:, 3], yerr=rows[:, 5], fmt="o", ms=3.5, color=REAL, label="real")
        ax.plot(x, rows[:, 4], "s", ms=3.5, mfc="none", color=GEN, label="model (mean P)")
        ax.set_xticks(x)
        ax.set_xticklabels(lab, rotation=55, ha="right", fontsize=6.5)
        ax.set_title(var + ("" if var == "pT" else " (pT > 2 GeV)"), fontsize=8)
        ax.set_ylim(0, 1.0)
    axs[0].set_ylabel("share with a prompt OT track")
    axs[0].legend(loc="lower right", fontsize=7)
    fig.suptitle(title, fontsize=9)
    out = os.path.join(DOC, f"closure_efficiency_{det}_{which}.png")
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def census_radius():
    c = json.load(open(os.path.join(HERE, "stats", "census.json")))
    d = c["AAAA_ttbar"]["census"]
    keys = [k for k in d if k.startswith("pion, r_prod=")]
    lab = [k.split("=")[1].replace(" cm", "") for k in keys]
    n = np.array([d[k][0] for k in keys], float)
    pr = np.array([d[k][1] for k in keys], float)
    ex = np.array([d[k][3] for k in keys], float)
    k0 = c["AAAA_ttbar"]["k0s_by_r"]
    k0n = np.array([k0[k.replace("pion, ", "")][0] for k in keys], float)
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.0), constrained_layout=True)
    x = np.arange(len(keys))
    axs[0].bar(x - 0.2, n, 0.38, color=REAL, label="pions in acceptance")
    axs[0].bar(x + 0.2, k0n, 0.38, color=BASE, label="of which K0S daughters")
    axs[0].set_yscale("log")
    axs[0].set_xticks(x)
    axs[0].set_xticklabels(lab, rotation=30, fontsize=7)
    axs[0].set_xlabel("production radius [cm]")
    axs[0].set_ylabel("particles in 1,000 TTbar events")
    axs[0].legend(fontsize=7)
    for arr, col, nm in ((pr, REAL, "prompt OT track (L1TTrack)"), (ex, GEN, "extended OT track (L1TExtTrack)")):
        e = arr / n
        axs[1].errorbar(x, e, yerr=np.sqrt(e * (1 - e) / n), fmt="o-", ms=3.5, color=col, lw=1.2, label=nm)
    axs[1].set_xticks(x)
    axs[1].set_xticklabels(lab, rotation=30, fontsize=7)
    axs[1].set_xlabel("production radius [cm]")
    axs[1].set_ylabel("share with a matched track")
    axs[1].set_ylim(0, 1)
    axs[1].legend(fontsize=7, loc="lower left")
    fig.suptitle("Charged pions, pT > 2 GeV, |eta| < 2.4, in-time (hard interaction + pileup); study tier, "
                 "1,000 TTbar events (same in every detector scenario)", fontsize=8)
    out = os.path.join(DOC, "census_pions_vs_radius.png")
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


if __name__ == "__main__":
    os.makedirs(DOC, exist_ok=True)
    det = sys.argv[1] if len(sys.argv) > 1 else "AAAA"
    print(census_radius())
    if os.path.exists(os.path.join(HERE, f"proto_{det}_v2", "proto2_report.json")):
        print(residual_closure(det, "test_ttbar", f"PROTOTYPE (second iteration), {det}, prompt SmartPixels track, "
                                                  "full chain (layer mask sampled): real vs generated residuals, "
                                                  "TTbar test files 4 and 6 (not trained on)"))
        print(residual_closure(det, "transfer_htt", f"PROTOTYPE (second iteration), {det}: TTbar-trained chain "
                                                    "applied to H->tautau (7 files, never trained on)"))
        print(efficiency_closure(det, "test_ttbar", f"PROTOTYPE (second iteration) efficiency closure, TTbar test "
                                                    "files 4 and 6; the OT track is the same in every detector scenario"))
        print(efficiency_closure(det, "transfer_htt", f"PROTOTYPE (second iteration) efficiency closure, H->tautau "
                                                      "(never trained on)"))
