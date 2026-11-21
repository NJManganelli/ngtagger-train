"""Tables and figures of the learning curve (learning_curve.py fit -> curves.json) for
doc-archive/two-layer-track-heads/results/learning_curve.md.

  python learning_curve_report.py --curves DIR/curves.json --fig FIGDIR > tables.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

HEADS = ("clean", "d0", "z0", "tanl", "rinv", "phi")
UNIT = {"d0": "um", "z0": "um", "tanl": "1e-5", "rinv": "1e-6/cm", "phi": "urad"}
SHAPE_NAME = {"base": "today: depth 3, 100 rounds", "d3_300": "depth 3", "d4": "depth 4", "d5": "depth 5"}
# today's model in neutral ink; the three shapes in the reference palette's first three categorical slots (validated
# all-pairs), each with its own marker
STYLE = {"base": ("#0b0b0b", "o"), "d3_300": ("#2a78d6", "s"), "d4": ("#eb6834", "^"), "d5": ("#1baf7a", "D")}
SCALES = ("2", "3", "5")
SCEN_ORDER = ("AAAA", "AAAI", "IAAA", "IIAA", "IIII")


def label(ds):
    """(scenario, inputs label) of a dataset name."""
    p = ds.split("_")
    if "p2x" in p:
        q = "_".join(p[2:])
        return p[0], {"implemented_now": "replay notruncfloat", "alloc_4444": "replay trunc4444",
                      "up_y_7b": "replay trunc4744"}.get(q, q)
    return p[0], p[1]


def verdict(g2, g5, err):
    if g5 < err:
        return "flat"
    if g2 > err:
        return "still rising"
    return "slow"


def pm(v, e, f="{:+.4f}"):
    return f"{f.format(v)} ± {e:.4f}"


def gain_tables(C):
    out = ["### Gains of today's model at 2x, 3x and 5x the training events (estimates)", "",
           "Information over the constant, nats per track, on the fixed test events. \"now\": the full training sample ± "
           "the test-sample error (event bootstrap). Gains: the fitted curve's rise from now, ± the joint bootstrap (test "
           "events and event subsets). c: the fitted exponent. Leave-last-out: the full-sample point minus the "
           "prediction of the fit to the fractions below 1, in units of its error. Verdict: flat = gain at 5x below the "
           "test-sample error; still rising = gain at 2x above it; slow = between.", "",
           "| scenario | inputs | window | head | now | gain 2x | gain 3x | gain 5x | c | leave-last-out | verdict |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for key, v in C.items():
        ds, w = key.split("/")
        sc, inp = label(ds)
        for h in HEADS:
            r = v["curves"]["shapes"]["base"]["q"].get(f"{h}|info")
            if r is None:
                continue
            g, gs = r["gains"], r["gains_sd"]
            llo = r["llo_residual"] / r["llo_residual_sd"] if r["llo_residual_sd"] > 0 else float("nan")
            rows.append((SCEN_ORDER.index(sc) if sc in SCEN_ORDER else 9, inp, w, HEADS.index(h),
                         f"| {sc} | {inp} | {w} | {h} | {r['full']:.4f} ± {r['full_test_sd']:.4f} | "
                         f"{pm(g['2'], gs['2'])} | {pm(g['3'], gs['3'])} | {pm(g['5'], gs['5'])} | {r['fit']['c']:.2f} | "
                         f"{llo:+.1f} | {verdict(g['2'], g['5'], r['full_test_sd'])} |"))
    out += [r[-1] for r in sorted(rows)]
    return out + [""]


def readout_tables(C):
    out = ["### Physical readouts of today's model against the training sample", "",
           "Per fraction of the training events: the mean over the 5 event subsets (± their sd); \"now\" ± the test-sample "
           "error; 2x and 5x from the fitted curves (estimates: d0 W from the d0 head's information curve, AUC from its "
           "own curve). Coverage: the fraction of matched tracks with |r| < sigma_hat (0.683 for a calibrated Gaussian).", "",
           "| scenario | inputs | window | readout | 1/8 | 1/4 | 1/2 | 3/4 | now | 2x (est.) | 5x (est.) |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for key, v in C.items():
        ds, w = key.split("/")
        sc, inp = label(ds)
        q = v["curves"]["shapes"]["base"]["q"]
        for name, qq, fmt in (("d0 W (um)", "d0|logW", "{:.2f}"), ("d0 coverage", "d0|coverage", "{:.3f}"),
                              ("clean AUC", "clean|auc", "{:.4f}")):
            r = q[qq]
            pf = r["per_frac"]
            cells = [f"{fmt.format(pf[f]['mean'])} ± {fmt.format(pf[f]['sd'])}" for f in ("0.125", "0.25", "0.5", "0.75")]
            now = f"{fmt.format(r['full'])} ± {fmt.format(r['full_test_sd'])}"
            if qq == "d0|logW":
                ext = [fmt.format(r["full"] * np.exp(-r["gains"][s])) for s in ("2", "5")]
            elif "gains" in r:
                ext = [fmt.format(r["full"] + r["gains"][s]) for s in ("2", "5")]
            else:
                ext = ["—", "—"]
            rows.append((SCEN_ORDER.index(sc) if sc in SCEN_ORDER else 9, inp, w, name,
                         f"| {sc} | {inp} | {w} | {name} | " + " | ".join(cells) + f" | {now} | {ext[0]} | {ext[1]} |"))
    out += [r[-1] for r in sorted(rows)]
    return out + [""]


def capacity_tables(C):
    out = ["### About 3x the comparators, at the full training sample", "",
           "Per window: the shape (fixed at the full sample on the validation events), its comparator count (internal "
           "nodes summed over every tree of the six outputs) and its ratio to today's, the learning rate chosen, and per "
           "head the test information minus today's model's, ± the paired event bootstrap; then the same difference "
           "at 2x and 5x the sample from the two fitted curves (estimates, ± joint bootstrap).", "",
           "| scenario | inputs | window | shape | comparators | ratio | learning rate | "
           + " | ".join(f"{h} now" for h in HEADS) + " | d0 at 2x | d0 at 5x | clean at 5x |",
           "|---|---|---|---|---|---|---|" + "---|" * len(HEADS) + "---|---|---|"]
    rows = []
    for key, v in C.items():
        ds, w = key.split("/")
        sc, inp = label(ds)
        sh = v["curves"]["shapes"]
        if len(sh) == 1:
            continue
        nb = sh["base"]["nodes_full"]
        for s in ("d3_300", "d4", "d5"):
            q = sh[s]["q"]
            cells = [pm(q[f"{h}|info"]["vs_base_full"], q[f"{h}|info"]["vs_base_full_sd"]) for h in HEADS]
            at = [pm(q["d0|info"]["vs_base_at"][x], q["d0|info"]["vs_base_at_sd"][x]) for x in ("2", "5")]
            at.append(pm(q["clean|info"]["vs_base_at"]["5"], q["clean|info"]["vs_base_at_sd"]["5"]))
            spec = v["record"]["shapes"][s]
            edge = " (grid edge)" if spec["eta"] in (min(c["eta"] for c in spec["candidates"]),
                                                     max(c["eta"] for c in spec["candidates"])) else ""
            rows.append((SCEN_ORDER.index(sc) if sc in SCEN_ORDER else 9, inp, w, s,
                         f"| {sc} | {inp} | {w} | {SHAPE_NAME[s]}, {spec['rounds']} rounds | {sh[s]['nodes_full']:,} | "
                         f"{sh[s]['nodes_full'] / nb:.2f} | {spec['eta']}{edge} | " + " | ".join(cells + at) + " |"))
        rows.append((SCEN_ORDER.index(sc) if sc in SCEN_ORDER else 9, inp, w, "a",
                     f"| {sc} | {inp} | {w} | {SHAPE_NAME['base']} | {nb:,} | 1.00 | 0.1 | " + " | ".join(["0"] * len(HEADS))
                     + " | | | |"))
    out += [r[-1] for r in sorted(rows)]
    return out + [""]


def figures(C, figdir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figdir.mkdir(parents=True, exist_ok=True)
    groups = {}
    for key in C:
        ds, w = key.split("/")
        sc, inp = label(ds)
        groups.setdefault(sc + ("_quantized" if inp.startswith("replay") else ""), []).append(key)
    made = []
    xt = [0.125, 0.25, 0.5, 1, 2, 3, 5]
    for g, keys in groups.items():
        keys = sorted(keys, key=lambda k: (label(k.split("/")[0])[1], k.split("/")[1] != "prompt"))
        fig, axes = plt.subplots(len(keys), len(HEADS), figsize=(2.55 * len(HEADS), 2.25 * len(keys) + 0.6),
                                 squeeze=False, facecolor="#fcfcfb")
        for i, key in enumerate(keys):
            v = C[key]
            sh = v["curves"]["shapes"]
            ds, w = key.split("/")
            _, inp = label(ds)
            for j, h in enumerate(HEADS):
                ax = axes[i, j]
                ax.set_facecolor("#fcfcfb")
                rb = sh["base"]["q"][f"{h}|info"]
                ref = rb["full"]
                err = rb["full_test_sd"]
                ax.axhspan(-err, err, color="#d9d8d3", lw=0, zorder=0)
                ax.axhline(0, color="#a8a7a1", lw=0.8, zorder=1)
                for s in ("base", "d3_300", "d4", "d5"):
                    if s not in sh:
                        continue
                    r = sh[s]["q"][f"{h}|info"]
                    col, mk = STYLE[s]
                    pf = r["per_frac"]
                    xs = np.array([pf[f]["x"] for f in pf])
                    ys = np.array([pf[f]["mean"] for f in pf]) - ref
                    es = np.array([pf[f]["sd"] for f in pf])
                    ax.errorbar(xs, ys, yerr=es if s == "base" else None, fmt=mk, ms=4.5 if s == "base" else 4, color=col,
                                mfc=col if s == "base" else "#fcfcfb", mew=1.2, elinewidth=1, capsize=0, lw=0, zorder=4,
                                label=SHAPE_NAME[s] if s == "base" else f"{SHAPE_NAME[s]}, {v['record']['shapes'][s]['rounds']} rounds")
                    fitp = r["fit"]
                    xx = np.geomspace(0.125, 1, 50)
                    xe = np.geomspace(1, 5, 30)
                    f = lambda x: fitp["v_inf"] - fitp["beta"] * x ** -fitp["c"] - ref  # noqa: E731
                    ax.plot(xx, f(xx), color=col, lw=1.6 if s == "base" else 1.2, zorder=3)
                    ax.plot(xe, f(xe), color=col, lw=1.6 if s == "base" else 1.2, ls=(0, (3, 2)), zorder=3)
                    if s == "base":
                        gx = np.array([2, 3, 5])
                        gy = np.array([r["gains"][k] for k in SCALES]) + (r["full"] - ref)
                        ge = np.array([r["gains_sd"][k] for k in SCALES])
                        ax.errorbar(gx, gy, yerr=ge, fmt="o", ms=4.5, mfc="#fcfcfb", mec=col, color=col, elinewidth=1,
                                    capsize=0, zorder=5)
                ax.set_xscale("log")
                ax.set_xticks(xt)
                ax.set_xticklabels(["1/8", "1/4", "1/2", "1", "2", "3", "5"], fontsize=7, color="#52514e")
                ax.minorticks_off()
                ax.tick_params(axis="y", labelsize=7, colors="#52514e", length=2)
                ax.tick_params(axis="x", length=2)
                for sp in ("top", "right"):
                    ax.spines[sp].set_visible(False)
                for sp in ("left", "bottom"):
                    ax.spines[sp].set_color("#a8a7a1")
                ax.grid(axis="y", color="#ecebe7", lw=0.6, zorder=0)
                if i == 0:
                    ax.set_title(f"{h} head", fontsize=9, color="#0b0b0b")
                if j == 0:
                    ax.set_ylabel(f"{inp}, {w}\nnats/track vs today", fontsize=7.5, color="#52514e")
                if i == len(keys) - 1:
                    ax.set_xlabel("training events / current", fontsize=7.5, color="#52514e")
        hnd, lab = axes[0, 0].get_legend_handles_labels()
        hnd.append(plt.Rectangle((0, 0), 1, 1, color="#d9d8d3"))
        lab.append("± test-sample error now")
        fig.legend(hnd, lab, loc="upper center", ncol=len(lab), fontsize=8, frameon=False, bbox_to_anchor=(0.5, 1.0))
        name = g.split("_")[0]
        fig.suptitle(f"{name}{' (quantized inputs, enlarged prompt sample)' if g.endswith('quantized') else ''}: test "
                     "information against the training sample; open circles and dashes: extrapolation (estimate)",
                     fontsize=9.5, y=1.0 - 0.26 / (2.25 * len(keys) + 0.6), color="#0b0b0b")
        fig.tight_layout(rect=(0, 0, 1, 1 - 0.5 / (2.25 * len(keys) + 0.6)))
        for ext in ("png", "svg"):
            fig.savefig(figdir / f"learning_curve_{g}.{ext}", dpi=150)
        plt.close(fig)
        made.append(g)
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--curves", required=True)
    ap.add_argument("--fig", required=True)
    a = ap.parse_args()
    C = json.load(open(a.curves))
    made = figures(C, Path(a.fig))
    print("\n".join(gain_tables(C) + readout_tables(C) + capacity_tables(C)))
    print("\n".join(f"![{g}](figures/learning_curve_{g}.png) ([SVG](figures/learning_curve_{g}.svg))" for g in made))


if __name__ == "__main__":
    main()
