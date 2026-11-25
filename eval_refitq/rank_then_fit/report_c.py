"""Tables (markdown) and figures (PNG + SVG) of Part C from eval/partc_results.json, eval/rank_rates.json and the
ranker logs.   python -B report_c.py
"""
from __future__ import annotations

import json
import os

os.environ.setdefault("MPLCONFIGDIR", "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/mpl")
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import drb  # noqa: E402
from build_table import disk_guard  # noqa: E402
from report import COLORS, INK, INK2, SURFACE, save, style  # noqa: E402

HF, PR, DI, AL = ("b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)",
                  "all matched")
RK = {"rk_out_d3_n20": "outward-aware, depth 3 × 20 trees", "rk_base_d4_n50": "slot-only, depth 4 × 50 trees",
      "rk_out_d4_n50": "outward-aware, depth 4 × 50 trees", "rk_out_d6_n200": "outward-aware, depth 6 × 200 trees",
      "rk_out_ang0_d4_n50": "outward-aware, no angle inputs, depth 4 × 50 trees",
      "rk_base_d3_n20": "slot-only, depth 3 × 20 trees", "rk_base_d4_n200": "slot-only, depth 4 × 200 trees",
      "rk_out_d4_n200": "outward-aware, depth 4 × 200 trees", "rk_base_d6_n200": "slot-only, depth 6 × 200 trees",
      "rk_base_ang0_d4_n50": "slot-only, no angle inputs, depth 4 × 50 trees"}


def nice(n):
    for k, v in sorted(RK.items(), key=lambda x: -len(x[0])):
        if n.startswith(k):
            return n.replace(k, "ranker " + v)
    return n


def pm(o, d=0):
    return f"{o['core']:.{d}f} ± {o['core_err']:.{d}f}" if np.isfinite(o["core"]) else "–"


def mults(k):
    """(one-pass fit, two-pass fit, chi2) multiplications for k surfaces with a cluster (n = 2k coordinates)."""
    n = 2 * k
    return 5 * n, 2 * n + 2 * k + 5 * (n + 2 * k), n * n + n


def main():
    disk_guard()
    J = json.load(open(os.path.join(drb.OUT, "eval", "partc_results.json")))
    R, I = J["results"], J["info"]
    rates = json.load(open(os.path.join(drb.OUT, "eval", "rank_rates.json")))
    names = list(R["d0"])
    ref_d, ref_z = R["d0"]["seedlessRefit"][HF]["core"], R["z0"]["seedlessRefit"][PR]["core"]
    L = ["# Part C tables (ranking form). Measured on the test files (TTbar 9 and 10) unless marked.", "",
         "Core width = half the 16-84 % interval of (estimate − truth); errors from 200 event-bootstrap replicas; "
         "\"paired\" = error of a difference on the same resampled events. N = number of combinations fitted in "
         "parallel; the kept one has the lowest fit χ².", "",
         "## Resolution: core width ± error (95 % width) [µm]", "",
         "| estimator | b/c-daughter d0 | ratio to seedlessRefit | displaced d0 | prompt z0 | ratio to seedlessRefit | prompt d0 |",
         "|---|---|---|---|---|---|---|"]
    for n in names:
        d, z = R["d0"][n], R["z0"][n]
        L.append(f"| {nice(n)} | {pm(d[HF])} ({d[HF]['w95']:.0f}) | {d[HF]['core'] / ref_d:.2f} | {pm(d[DI])} ({d[DI]['w95']:.0f}) | "
                 f"{pm(z[PR])} ({z[PR]['w95']:.0f}) | {z[PR]['core'] / ref_z:.2f} | {pm(d[PR])} ({d[PR]['w95']:.0f}) |")
    L += ["", f"Tracks: b/c-hadron daughters {R['d0']['OT track'][HF]['n']:,}, displaced {R['d0']['OT track'][DI]['n']:,}, "
          f"prompt {R['d0']['OT track'][PR]['n']:,}.", "",
          "## Combinations against N = 1 (same ranker): change of the core width [µm] (paired error)", "",
          "| estimator | b/c-daughter d0 | displaced d0 | prompt z0 | prompt z0, 95 % width |", "|---|---|---|---|---|"]
    for n in names:
        o = R["d0"][n][HF]
        if "vs" not in o:
            continue
        f = lambda x, k="core": f"{x[k + '_minus_vs']:+.1f} (± {x[k + '_minus_vs_err']:.1f})"      # noqa: E731
        L.append(f"| {nice(n)} | {f(o)} | {f(R['d0'][n][DI])} | {f(R['z0'][n][PR])} | {f(R['z0'][n][PR], 'w95')} |")
    L += ["", "## The kept choice: own-cluster shares, surfaces used, multiplications", "",
          "Own on IL1: matched tracks with an own cluster on IL1 whose kept choice on IL1 is that cluster. Own on every "
          "surface: matched tracks with an own cluster somewhere, whose kept choice is the own cluster on every surface "
          "that has one. Multiplications [E]: per fit, two-pass = 26 k and χ² = 4 k² + 2 k for k surfaces with a "
          "cluster, taken at the mean k; N fits in parallel cost N times that.", "",
          "| estimator | own on IL1 | own on every surface | surfaces used, mean | OT track left unchanged | "
          "multiplications of one fit (two-pass + χ²) | × N |", "|---|---|---|---|---|---|---|"]
    for n in names:
        if n not in I:
            continue
        i = I[n]
        k = i["coords_mean"] / 2
        _, two, chi = mults(k)
        N = int(n.split("N = ")[1].split()[0].rstrip(",")) if "N = " in n else 1
        L.append(f"| {nice(n)} | {i['own_on_IL1']:.3f} | {i['own_on_every_surface']:.3f} | {k:.2f} | "
                 f"{i['ot_unchanged']:.3f} | {two:.0f} + {chi if N > 1 else 0:.0f} | {N * (two + (chi if N > 1 else 0)):.0f} |")
    L += ["", f"Score thresholds chosen on the validation file: {J['thresholds']}. Prices for leaving a surface out: "
          f"{J['skip_price']}. Coefficient sets: {J['n_coefficient_sets']} ({J['coefficient_sets_pt_pooled']} of them "
          "pooled over pT).", ""]
    sel = ["OT track", "seedlessRefit", "TRUTH-ONLY ceiling: true own clusters, two-pass fit", "rk_out_d4_n50, N = 1",
           "rk_out_d4_n50, N = 8", "rk_out_d4_n50, N = 9 with the option of no cluster", "rk_out_d6_n200, N = 8"]
    L += ["## Per |η| benchmark: core width ± error [µm]", ""]
    for p, c in (("d0", HF), ("d0", PR), ("z0", PR)):
        L += [f"### {p}, {c.split(' (')[0]}", "", "| estimator | " + " | ".join(e[0].replace("|eta|", "\\|η\\|") for e in drb.ETA_BENCH) + " |",
              "|---|" + "---|" * len(drb.ETA_BENCH),
              "| tracks | " + " | ".join(f"{R[p]['OT track'][f'{c} @ {e[0]}']['n']:,}" for e in drb.ETA_BENCH) + " |"]
        for n in sel:
            L.append(f"| {nice(n)} | " + " | ".join(pm(R[p][n][f"{c} @ {e[0]}"]) for e in drb.ETA_BENCH) + " |")
        L.append("")
    U = {"rInv": "1/R [10⁻⁵/cm]", "phi": "φ0 [mrad]", "tanL": "tan λ [10⁻³]"}
    L += ["## The other three parameters, prompt tracks: core width", "", "| estimator | " + " | ".join(U.values()) + " |",
          "|---|---|---|---|"]
    for n in sel:
        L.append(f"| {nice(n)} | " + " | ".join(pm(R[p][n][PR], 2) for p in U) + " |")
    # ranker sizes
    L += ["", "## Size of the scoring forests (measured nodes; LUTs estimated at 12 per trained split node)", "",
          "One forest per slot (IL1 64, IL2 32, IL3 16, IL4 4, ID1 64, ID2 32, ID3 16, ID4 8 = 236 forests per "
          "pipeline, the same forest in every slot of a surface). Latency class: depth + ⌈log2(trees)⌉ + 2 clocks.", "",
          "| ranker | split nodes per forest (IL1 … ID4) | share of a full tree | LUTs per pipeline | LUTs per processor (2 "
          "pipelines) | share of a VU13P | clocks |", "|---|---|---|---|---|---|---|"]
    for k, lab in RK.items():
        p = os.path.join(drb.OUT, "logs", k + ".json")
        if not os.path.exists(p):
            continue
        g = json.load(open(p))
        nodes = [g["surfaces"][drb.NAME[s]]["split_nodes"] for s in drb.SURF]
        full = np.mean([g["surfaces"][drb.NAME[s]]["share_of_full_tree"] for s in drb.SURF])
        lut = 12 * sum(nd * drb.SLOTS[s] for nd, s in zip(nodes, drb.SURF))
        d, t = int(k.split("_d")[1].split("_")[0]), int(k.split("_n")[1])
        L.append(f"| {lab} | {' / '.join(str(x) for x in nodes)} | {full:.2f} | {lut / 1e3:.0f}k | {2 * lut / 1e3:.0f}k | "
                 f"{100 * 2 * lut / 1.728e6:.0f} % | {d + int(np.ceil(np.log2(t))) + 2} |")
    L.append("")
    open(os.path.join(drb.DOC, "tables_part_c.md"), "w").write("\n".join(L) + "\n")

    # figure 1: own-cluster rate on IL1 and IL2 against |eta|
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), facecolor=SURFACE)
    x = np.arange(len(drb.ETA_BENCH))
    lines = [("own cluster in the slots (ceiling)", lambda r: r["in_slots"], ":", "x"),
             ("nearest cluster", lambda r: r["nearest"], "-", "o"),
             ("seedlessRefit's attached cluster", lambda r: r["refit"], "-", "s"),
             ("ranker slot-only, depth 4 × 50 trees, top-1", lambda r: r["rk_base_d4_n50"][0], "-", "D"),
             ("ranker outward-aware, depth 4 × 50 trees, top-1", lambda r: r["rk_out_d4_n50"][0], "-", "^"),
             ("ranker outward-aware, depth 4 × 50 trees, top-2", lambda r: r["rk_out_d4_n50"][1], "--", "v"),
             ("ranker outward-aware, depth 6 × 200 trees, top-1", lambda r: r["rk_out_d6_n200"][0], "-", "P")]
    for ax, sname in zip(axes, ("IL1", "IL2", "ID1")):
        style(ax)
        for i, (lab, get, ls, mk) in enumerate(lines):
            xs = [j for j, e in enumerate(drb.ETA_BENCH) if f"{sname}|{e[0]}" in rates]
            ys = [get(rates[f"{sname}|{drb.ETA_BENCH[j][0]}"]) for j in xs]
            ax.plot(xs, ys, color=COLORS[i], ls=ls, marker=mk, ms=6, lw=2, label=lab)
        ax.set_xticks(x)
        ax.set_xticklabels([e[0].replace("|eta|", "|η|") for e in drb.ETA_BENCH], fontsize=8.5)
        ax.set_xlim(-0.4, len(x) - 0.6)
        ax.set_ylim(0.3, 1.0)
        ax.set_xlabel("|η| of the OT track (benchmark intervals)", color=INK, fontsize=10)
        ax.set_ylabel("share of crossings where the chosen cluster is the own one", color=INK, fontsize=9.5)
        ax.set_title(f"{sname} (matched tracks with an own cluster there)", color=INK, fontsize=10, loc="left")
    axes[1].legend(fontsize=8, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.16))
    save(fig, "part_c_own_cluster_rate")

    # figure 2: headline widths per estimator
    show = [n for n in names if "no score threshold" not in n and "one-pass" not in n and n != "OT track"
            and not n.startswith("nearest")]
    fig, axes = plt.subplots(1, 3, figsize=(15, 6.2), facecolor=SURFACE, sharey=True)
    y = np.arange(len(show))[::-1]
    for ax, (p, c, title, ref) in zip(axes, (("d0", HF, "d0 of b/c-hadron daughters", ref_d),
                                             ("z0", PR, "z0 of prompt tracks", ref_z),
                                             ("d0", DI, "d0 of displaced tracks", R["d0"]["seedlessRefit"][DI]["core"]))):
        style(ax)
        v = np.array([R[p][n][c]["core"] for n in show])
        e = np.array([R[p][n][c]["core_err"] for n in show])
        ax.errorbar(v, y, xerr=e, fmt="o", color=COLORS[0], ms=6, lw=2, capsize=2)
        ax.axvline(ref, color=INK2, lw=1.2)
        ax.axvline(1.5 * ref, color=INK2, lw=1.2, ls="-.")
        ax.text(ref * 0.98, len(show) - 0.35, "seedlessRefit", color=INK2, fontsize=8, ha="right")
        ax.text(1.5 * ref * 1.02, len(show) - 0.35, "1.5 × seedlessRefit", color=INK2, fontsize=8, ha="left")
        for vi, yi in zip(v, y):
            ax.text(vi * 1.06, yi + 0.12, f"{vi:.0f}", color=INK2, fontsize=8)
        ax.set_xscale("log")
        from matplotlib.ticker import FuncFormatter, LogLocator
        ax.xaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda t, _: f"{t:g}"))
        ax.xaxis.set_minor_formatter(FuncFormatter(lambda t, _: ""))
        ax.set_ylim(-0.6, len(show) + 0.1)
        ax.set_xlim(v.min() * 0.78, v.max() * 1.25)
        ax.set_xlabel("core width of (estimate − truth) [µm]", color=INK, fontsize=10)
        ax.set_title(f"{title} ({R[p]['OT track'][c]['n']:,} test tracks)", color=INK, fontsize=11, loc="left")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([nice(n) for n in show], fontsize=8.5, color=INK)
    save(fig, "part_c_core_widths")
    print("part C tables and figures written")


if __name__ == "__main__":
    main()
