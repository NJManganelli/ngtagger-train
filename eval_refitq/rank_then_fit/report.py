"""Tables (markdown) and figures (PNG + SVG) of Part A from eval/results.json, eval/tree_stats.json and the logs.

  python -B report.py
Writes doc-archive/direct-regression-bdt/tables_part_a.md and figures/*.png, *.svg.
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

# the reference categorical palette in fixed order (dataviz skill palette.md, light slots), line styles and markers as
# a second encoding; the palette validator needs Node.js, which this machine does not have
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e6e5e1", "#fcfcfb"
PROMPT, HF, ALL, DISP = ("prompt (production radius <= 1 mm)", "b/c-hadron daughters", "all matched",
                         "displaced (production radius > 1 mm)")
BUD5 = {3: 900, 4: 450, 6: 110, 8: 28}
BUD2 = {3: 2250, 4: 1125, 6: 280, 8: 70}
LOW5 = {3: 2700, 4: 1960, 6: 740, 8: 210}
LOW2 = {3: 6750, 4: 4900, 6: 1860, 8: 530}
DEPTHS, TREES = (3, 4, 6, 8), (100, 300, 1000, 2000)
FIG = os.path.join(drb.DOC, "figures")


def budget(d, n):
    if n <= BUD5[d]:
        return "5 outputs"
    if n <= BUD2[d]:
        return "2 outputs"
    if n <= LOW5[d]:
        return "low-cost case only (5 outputs)"
    if n <= LOW2[d]:
        return "low-cost case only (2 outputs)"
    return "outside"


def pm(o, k="core", digits=0):
    if not np.isfinite(o[k]):
        return "–"
    return f"{o[k]:.{digits}f} ± {o[k + '_err']:.{digits}f}"


def style(ax):
    ax.set_facecolor(SURFACE)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#a8a7a1")
    ax.tick_params(colors=INK2, labelsize=9)


def plain_log(ax):
    from matplotlib.ticker import FuncFormatter, LogLocator
    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))


def save(fig, name):
    for ax in fig.axes:
        if ax.get_yscale() == "log":
            plain_log(ax)
    os.makedirs(FIG, exist_ok=True)
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), dpi=150, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def main():
    disk_guard()
    R = json.load(open(os.path.join(drb.OUT, "eval", "results.json")))
    S = json.load(open(os.path.join(drb.OUT, "eval", "tree_stats.json")))
    E, CH = R["estimators"], R["choices"]
    L = ["# Part A tables (one-step form). Every number is measured on the test files (TTbar 9 and 10) unless marked.",
         "", "Widths are of (estimate − truth). Core = half the 16-84 % interval; 95 % = half the 2.5-97.5 % interval. "
         f"Errors: event bootstrap ({R['n_test_events']} test events, 200 replicas). \"Paired\" errors are of a "
         "difference on the same resampled events.", ""]

    def get(t, order, ang, d, n, extra=""):
        return E[t].get(f"{t}|{order}|ang{ang}|d{d}|n{n}{extra}")

    # ---- table 1: headline, all sizes
    for t, cl, label in (("d0", HF, "d0 of b/c-hadron daughters"), ("z0", PROMPT, "z0 of prompt tracks")):
        ref, ot = E[t]["seedlessRefit"][cl], E[t]["OT track"][cl]
        L += [f"## {label}: core width [µm] (95 % width [µm]) per size, {ref['n']:,} test tracks", "",
              f"OT track as it is: {pm(ot)} ({ot['w95']:.0f}). seedlessRefit as stored: {pm(ref)} ({ref['w95']:.0f}); "
              f"1.5 × seedlessRefit = {1.5 * ref['core']:.0f}.", "",
              "| depth | trees | fits the high-cost VU13P table for | nearest first: core (95 %) | ratio to seedlessRefit "
              "(paired error) | arrival order: core (95 %) | arrival − nearest, core (paired error) | learning rate "
              "chosen (nearest / arrival) |", "|---|---|---|---|---|---|---|---|"]
        for d in DEPTHS:
            for n in TREES:
                a, b = get(t, "near", 1, d, n), get(t, "arr", 1, d, n)
                if a is None:
                    continue
                a_, b_ = a[cl], (b[cl] if b else None)
                lr = f"{CH[f'{t}|near|ang1|d{d}|n{n}']['lr']:g} / " + (f"{CH[f'{t}|arr|ang1|d{d}|n{n}']['lr']:g}" if b else "–")
                L.append(f"| {d} | {n} | {budget(d, n)} | {pm(a_)} ({a_['w95']:.0f}) | "
                         f"{a_['core'] / ref['core']:.2f} (± {a_['core_minus_refit_err'] / ref['core']:.2f}) | "
                         + (f"{pm(b_)} ({b_['w95']:.0f}) | {a_.get('core_arr_minus_this', float('nan')):+.0f} "
                            f"(± {a_.get('core_arr_minus_this_err', float('nan')):.0f})" if b else "– | –") + f" | {lr} |")
        L.append("")

    # ---- chosen sizes (by validation core width) per budget
    def best(t, order, ok):
        c = [(CH[k]["val_core_all_matched"], k) for k in CH
             if CH[k]["family"] == "scan" and CH[k]["target"] == t and CH[k]["order"] == order and CH[k]["angles"] == 1
             and CH[k]["frac"] == 1 and not CH[k]["htt"] and ok(CH[k]["depth"], CH[k]["trees"])]
        return min(c)[1] if c else None

    picks = {}
    for t in ("d0", "z0"):
        picks[t] = [("OT track as it is", "OT track"), ("seedlessRefit as stored", "seedlessRefit")]
        for lab, ok in (("best size inside the 5-output budget", lambda d, n: n <= BUD5[d]),
                        ("best size inside the 2-output budget", lambda d, n: n <= BUD2[d]),
                        ("best size of the whole grid", lambda d, n: True)):
            k = best(t, "near", ok)
            picks[t].append((f"{lab}: depth {CH[k]['depth']}, {CH[k]['trees']} trees, nearest first", k))
            ka = k.replace("|near|", "|arr|")
            if ka in E[t] and "5-output" in lab:
                picks[t].append((f"the same size, arrival order", ka))
    L += ["## Per class of track, selected sizes (sizes selected on the validation file)", ""]
    for t in ("d0", "z0"):
        L += [f"### {t}: core width ± error (95 % width) [µm]", "",
              "| estimator | all matched | prompt | b/c-hadron daughters | displaced |", "|---|---|---|---|---|"]
        for lab, k in picks[t]:
            o = E[t][k]
            L.append(f"| {lab} | " + " | ".join(f"{pm(o[c])} ({o[c]['w95']:.0f} ± {o[c]['w95_err']:.0f})"
                                                 for c in (ALL, PROMPT, HF, DISP)) + " |")
        L += ["", "Tracks: " + ", ".join(f"{c.split(' (')[0]} {E[t]['OT track'][c]['n']:,}" for c in (ALL, PROMPT, HF, DISP))
              + ".", ""]
    L += ["## Per |η| benchmark, selected sizes: core width ± error [µm] (tracks)", ""]
    for t, cls in (("d0", (PROMPT, HF)), ("z0", (PROMPT,))):
        for c in cls:
            L += [f"### {t}, {c.split(' (')[0]}", "", "| estimator | " + " | ".join(e[0] for e in drb.ETA_BENCH) + " |",
                  "|---|" + "---|" * len(drb.ETA_BENCH)]
            L.append("| tracks | " + " | ".join(f"{E[t]['OT track'][f'{c} @ {e[0]}']['n']:,}" for e in drb.ETA_BENCH) + " |")
            for lab, k in picks[t]:
                L.append(f"| {lab} | " + " | ".join(pm(E[t][k][f"{c} @ {e[0]}"]) for e in drb.ETA_BENCH) + " |")
            L.append("")

    # ---- flat-in-true-d0 training weights (added after the scan; not part of the pre-declared grid)
    wk = sorted((k for k in E["d0"] if "wflat_d0" in k),
                key=lambda k: (CH[k]["order"] != "near", CH[k]["depth"], CH[k]["trees"]))
    if wk:
        L += ["## d0 trained with weights that flatten the true |d0| distribution (added after the scan)", "",
              "Core width ± error (95 % width) [µm]. The unweighted size of the same depth and trees is given below "
              "each weighted line.", "", "| estimator | all matched | prompt | b/c-hadron daughters | displaced |",
              "|---|---|---|---|---|"]
        for k in wk:
            c = CH[k]
            base = f"d0|{c['order']}|ang1|d{c['depth']}|n{c['trees']}"
            for lab, kk in ((f"weighted: depth {c['depth']}, {c['trees']} trees, "
                             f"{'nearest first' if c['order'] == 'near' else 'arrival order'}", k), ("the same, unweighted", base)):
                if kk in E["d0"]:
                    o = E["d0"][kk]
                    L.append(f"| {lab} | " + " | ".join(f"{pm(o[x])} ({o[x]['w95']:.0f})" for x in (ALL, PROMPT, HF, DISP)) + " |")
        for lab, kk in (("OT track as it is", "OT track"), ("seedlessRefit as stored", "seedlessRefit")):
            o = E["d0"][kk]
            L.append(f"| {lab} | " + " | ".join(f"{pm(o[x])} ({o[x]['w95']:.0f})" for x in (ALL, PROMPT, HF, DISP)) + " |")
        L.append("")

    # ---- angles
    L += ["## With and without the angle inputs (nearest first; a number only, no detector conclusion)", "",
          "| target, class | depth | trees | with angles: core [µm] | without: core [µm] | without − with (paired error) |",
          "|---|---|---|---|---|---|"]
    for t, cl in (("d0", HF), ("z0", PROMPT)):
        for order in ("near", "arr"):
            for d in DEPTHS:
                for n in TREES:
                    a, b = get(t, order, 1, d, n), get(t, order, 0, d, n)
                    if a is None or b is None:
                        continue
                    L.append(f"| {t}, {cl.split(' (')[0]}, {'nearest first' if order == 'near' else 'arrival order'} | {d} | "
                             f"{n} | {pm(a[cl])} | {pm(b[cl])} | {a[cl]['core_ang0_minus_this']:+.0f} "
                             f"(± {a[cl]['core_ang0_minus_this_err']:.0f}) |")
    L.append("")

    # ---- tree statistics
    L += ["## Size and sparsity of the trained forests (measured on the trained models; LUTs and clocks estimated)", "",
          "One forest = one regressed output in one pipeline. LUT estimate A: 12 LUTs × the split nodes actually "
          "trained. LUT estimate B: the hardware document's formula, 12 × 2^depth per tree. Latency class: depth + "
          "⌈log2(trees)⌉ + 2 clocks at 240 MHz. \"Distinct thresholds\": distinct (input, threshold) pairs.", "",
          "| output, fill order | depth | trees | split nodes | share of a full tree | distinct thresholds | inputs used "
          "(of 966) | most thresholds on one input | LUTs A [k] | LUTs B [k] | clocks |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    stat = {}
    for k, c in CH.items():
        if c["family"] != "scan" or c["frac"] < 1 or c["htt"] or c["model"] not in S:
            continue
        s = S[c["model"]].get(str(c["trees"]))
        if s:
            stat[k] = s
    for t in ("d0", "z0"):
        for order in ("near", "arr"):
            for d in DEPTHS:
                for n in TREES:
                    s = stat.get(f"{t}|{order}|ang1|d{d}|n{n}")
                    if not s:
                        continue
                    L.append(f"| {t}, {'nearest first' if order == 'near' else 'arrival order'} | {d} | {n} | "
                             f"{s['split_nodes']:,} | {s['share_of_full_tree']:.2f} | {s['distinct_input_threshold_pairs']:,} | "
                             f"{s['inputs_used']} | {s['thresholds_per_input_max']} ({s['input_with_most_thresholds']}) | "
                             f"{s['luts_12_per_trained_node_one_forest'] / 1e3:.0f} | "
                             f"{s['luts_12_per_full_tree_node_one_forest'] / 1e3:.0f} | {s['latency_clocks']} |")
    L += ["", "### Where the split nodes are (share of split nodes)", "",
          "| output, fill order, size | OT inputs | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 | slot 0 | slot 1 | slots 2-3 | "
          "slots 4-7 | slots 8-15 | slots 16-31 | slots 32-63 | r-φ difference | z or r difference | cot θ difference | "
          "direction-φ difference |", "|" + "---|" * 21]
    for t in ("d0", "z0"):
        for order in ("near", "arr"):
            for d, n in ((3, 300), (4, 300), (4, 1000), (6, 100), (6, 1000), (8, 1000)):
                s = stat.get(f"{t}|{order}|ang1|d{d}|n{n}")
                if not s:
                    continue
                g, sp, df = s["share_nodes_by_surface"], s["share_nodes_by_slot_position"], s["share_nodes_by_difference"]
                L.append(f"| {t}, {'nearest first' if order == 'near' else 'arrival order'}, depth {d}, {n} trees | "
                         + " | ".join(f"{g[x]:.2f}" for x in ["OT"] + [drb.NAME[s_] for s_ in drb.SURF]) + " | "
                         + " | ".join(f"{sp[x]:.2f}" for x in ["0", "1", "2-3", "4-7", "8-15", "16-31", "32-63"]) + " | "
                         + " | ".join(f"{df[x]:.2f}" for x in drb.DIFF) + " |")
    L.append("")

    # ---- learning curve
    L += ["## Learning curve (nearest first, with angles): core width [µm] against the share of the training tracks", "",
          "| target, class | depth | trees | 25 % | 50 % | 100 % | change 50 % → 100 % |", "|---|---|---|---|---|---|---|"]
    curve = {}
    for t, cl in (("d0", HF), ("z0", PROMPT), ("d0", PROMPT)):
        for d, n in ((4, 1000), (6, 1000)):
            row = [get(t, "near", 1, d, n, f"|frac{f:g}") for f in (0.25, 0.5)] + [get(t, "near", 1, d, n)]
            if any(r is None for r in row):
                continue
            curve[(t, cl, d, n)] = [(r[cl]["core"], r[cl]["core_err"]) for r in row]
            L.append(f"| {t}, {cl.split(' (')[0]} | {d} | {n} | " + " | ".join(pm(r[cl]) for r in row)
                     + f" | {100 * (row[2][cl]['core'] / row[1][cl]['core'] - 1):+.0f} % |")
    L.append("")

    # ---- other parameters
    U = R["units"]
    L += ["## The other three parameters (nearest first, with angles), all matched and prompt tracks: core width", "",
          "| parameter [unit] | class | OT track | seedlessRefit | " + " | ".join(
              f"depth {d}, {n} trees" for d, n in ((3, 300), (4, 300), (4, 1000), (6, 1000), (8, 1000))) + " |",
          "|---|---|---|---|---|---|---|---|---|"]
    for t in ("rInv", "phi", "tanL"):
        for cl in (ALL, PROMPT):
            cells = []
            for d, n in ((3, 300), (4, 300), (4, 1000), (6, 1000), (8, 1000)):
                o = get(t, "near", 1, d, n)
                cells.append(pm(o[cl], digits=2) if o else "–")
            L.append(f"| {t} [{U[t]}] | {cl.split(' (')[0]} | {pm(E[t]['OT track'][cl], digits=2)} | "
                     f"{pm(E[t]['seedlessRefit'][cl], digits=2)} | " + " | ".join(cells) + " |")
    L.append("")

    # ---- resources
    secs = [c["seconds_train"] for c in CH.values()]
    peaks = [c["peak_rss_GB"] for c in CH.values()]
    L += ["## Resources of the trainings (measured)", "",
          f"{len(set(c['model'] for c in CH.values()))} trainings; training time {min(secs):.0f}-{max(secs):.0f} s each "
          f"(3 threads); peak resident memory {min(peaks):.2f}-{max(peaks):.2f} GB.", ""]
    open(os.path.join(drb.DOC, "tables_part_a.md"), "w").write("\n".join(L) + "\n")

    # ================= figures
    # figure 1: core width against trees per depth; nearest first solid, arrival dashed
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), facecolor=SURFACE)
    for ax, (t, cl, title) in zip(axes, (("d0", HF, "d0 of b/c-hadron daughters"), ("z0", PROMPT, "z0 of prompt tracks"))):
        style(ax)
        ref, ot = E[t]["seedlessRefit"][cl]["core"], E[t]["OT track"][cl]["core"]
        for i, d in enumerate(DEPTHS):
            for order, ls, mk in (("near", "-", "o"), ("arr", "--", "s")):
                xs = [n for n in TREES if get(t, order, 1, d, n)]
                ys = [get(t, order, 1, d, n)[cl]["core"] for n in xs]
                es = [get(t, order, 1, d, n)[cl]["core_err"] for n in xs]
                ax.errorbar(xs, ys, yerr=es, color=COLORS[i], ls=ls, marker=mk, ms=6, lw=2, capsize=2,
                            mfc=COLORS[i] if order == "near" else SURFACE,
                            label=f"depth {d}, {'nearest first' if order == 'near' else 'arrival order'}")
        for y, lab, ls in ((ot, f"OT track as it is ({ot:.0f} µm)", ":"), (1.5 * ref, f"1.5 × seedlessRefit ({1.5 * ref:.0f} µm)", "-."),
                           (ref, f"seedlessRefit as stored ({ref:.0f} µm)", "-")):
            ax.axhline(y, color=INK2, lw=1.2, ls=ls)
            ax.text(95, y * 1.04, lab, color=INK2, fontsize=8.5, va="bottom", ha="left")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xticks(TREES)
        ax.set_xticklabels([str(n) for n in TREES])
        ax.set_xlim(90, 2300)
        ax.set_xlabel("trees per regressed output", color=INK, fontsize=10)
        ax.set_ylabel("core width of (estimate − truth) [µm]", color=INK, fontsize=10)
        ax.set_title(f"{title} ({E[t]['OT track'][cl]['n']:,} test tracks)", color=INK, fontsize=11, loc="left")
    axes[1].legend(fontsize=8, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(-0.1, -0.16))
    save(fig, "part_a_core_width_vs_size")

    # figure 2: per |eta| benchmark
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), facecolor=SURFACE)
    x = np.arange(len(drb.ETA_BENCH))
    for ax, (t, cl, title) in zip(axes, (("d0", PROMPT, "d0 of prompt tracks"), ("d0", HF, "d0 of b/c-hadron daughters"),
                                         ("z0", PROMPT, "z0 of prompt tracks"))):
        style(ax)
        for i, (lab, k) in enumerate(picks[t]):
            ys = np.array([E[t][k][f"{cl} @ {e[0]}"]["core"] for e in drb.ETA_BENCH])
            es = np.array([E[t][k][f"{cl} @ {e[0]}"]["core_err"] for e in drb.ETA_BENCH])
            ax.errorbar(x, ys, yerr=es, color=COLORS[i], marker="osD^vP"[i], ms=6, lw=2, capsize=2,
                        ls=["-", "-", "-", "--", "-", "-"][i], label=lab)
        ax.set_yscale("log")
        ax.set_xticks(x)
        ax.set_xticklabels([e[0].replace("|eta|", "|η|") for e in drb.ETA_BENCH], fontsize=8.5)
        ax.set_xlabel("|η| of the OT track (benchmark intervals)", color=INK, fontsize=10)
        ax.set_ylabel("core width of (estimate − truth) [µm]", color=INK, fontsize=10)
        ax.set_title(title, color=INK, fontsize=11, loc="left")
    axes[1].legend(fontsize=8, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.16))
    save(fig, "part_a_core_width_vs_eta")

    # figure 3: learning curve
    if curve:
        fig, ax = plt.subplots(figsize=(6.4, 4.4), facecolor=SURFACE)
        style(ax)
        for i, ((t, cl, d, n), v) in enumerate(curve.items()):
            ax.errorbar([25, 50, 100], [a for a, _ in v], yerr=[b for _, b in v], color=COLORS[i], marker="osD^vP"[i],
                        ms=6, lw=2, capsize=2, ls="-" if d == 4 else "--",
                        label=f"{t}, {cl.split(' (')[0]}, depth {d}, {n} trees")
        ax.set_yscale("log")
        ax.set_xticks([25, 50, 100])
        ax.set_xlabel("share of the training tracks used [%] (100 % = 91,533 matched tracks, 500 events)", color=INK, fontsize=9.5)
        ax.set_ylabel("core width of (estimate − truth) [µm]", color=INK, fontsize=10)
        ax.set_title("Learning curve, nearest-first slots, test files", color=INK, fontsize=11, loc="left")
        ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
        save(fig, "part_a_learning_curve")
    print("tables and figures written")


if __name__ == "__main__":
    main()
