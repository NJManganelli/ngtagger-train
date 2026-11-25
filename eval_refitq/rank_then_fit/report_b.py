"""Tables of Part B (two-step form) from the eval/partb_*.json files and the ranker logs.  python -B report_b.py"""
from __future__ import annotations

import glob
import json
import os

import numpy as np

import drb
from build_table import disk_guard

HF, PR, DI = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
LAB = {"rk_out_d4_n50": "depth 4 × 50 trees", "rk_out_d3_n20": "depth 3 × 20 trees",
       "rk_out_d4_n50c": "depth 4 × 50 trees, outer slots 8 / 4 / 8 / 4",
       "rk_out_d3_n20c": "depth 3 × 20 trees, outer slots 8 / 4 / 8 / 4"}
OUTER = {"": {"IL3": 16, "IL4": 4, "ID3": 16, "ID4": 8}, "c": {"IL3": 8, "IL4": 4, "ID3": 8, "ID4": 4}}


def luts(nodes_slots, trees):
    """(high-cost, low-cost) LUTs per processor (2 pipelines) for a list of (split nodes per forest, slots)."""
    hi = 2 * sum(12 * n * s for n, s in nodes_slots)
    lo = 2 * sum((1.5 * n + 20 * trees) * s for n, s in nodes_slots)
    return hi, lo


def main():
    disk_guard()
    L = ["# Part B tables (two-step form, coordinator's form). Measured on the test files (TTbar 9, 10) unless marked.", "",
         "Fixed settings, not retuned in Part B: score threshold 0.1, leave-out price 100 (both were tuned in Part C "
         "after test-file numbers had been seen; every N = 1 / N = 8 line depends on the threshold, every leave-out "
         "line on both).", ""]
    # step 1
    L += ["## Step 1 (ranker + fit on IL3, IL4, ID3, ID4): core widths of prompt tracks", "",
          "| step-1 ranker | estimator | d0 [µm] | z0 [µm] | 1/R [10⁻⁵/cm] | φ0 [mrad] | tan λ [10⁻³] |", "|---|---|---|---|---|---|---|"]
    for r in LAB:
        p = os.path.join(drb.OUT, "eval", f"partb_step1_{r}.json")
        if not os.path.exists(p):
            continue
        J = json.load(open(p))
        sh = J["share_of_matched_tracks_by_outer_surfaces_used"]
        for k in ("OT track", "seedlessRefit", "step 1", "step 1 | step-1 class >= 1",
                  "step 1 with the true outer clusters (TRUTH-ONLY)"):
            if r != "rk_out_d4_n50" and k in ("OT track", "seedlessRefit"):
                continue
            v = J[k]
            L.append(f"| {LAB[r]} | {k.replace('| step-1 class >= 1', '(tracks with at least one outer cluster used)')} | "
                     f"{v['d0']:.0f} | {v['z0']:.0f} | {v['rInv']:.2f} | {v['phi']:.2f} | {v['tanL']:.2f} |")
        L.append(f"| {LAB[r]} | share of matched tracks with 0 / 1 / 2 or more outer surfaces used | "
                 f"{sh['0']:.3f} / {sh['1']:.3f} / {sh['2'] + sh['3'] + sh['4']:.3f} | | | | |")
    # windows
    L += ["", "## Own-cluster residuals against the step-1 projection (training files; ranker depth 4 × 50)", "",
          "Step-1 class = number of outer surfaces with a cluster used in step 1. Class 0 tracks keep the OT-only "
          "projection and the OT-only window.", "",
          "| surface | step-1 class | own pairs | r-φ core [µm] | z or r core [µm] | r-φ 98 % point [µm] | z or r 98 % point [µm] |",
          "|---|---|---|---|---|---|---|"]
    W = json.load(open(os.path.join(drb.OUT, "eval", "partb_windows_rk_out_d4_n50.json")))
    for k, v in W["summary"].items():
        s, c = k.split("|")
        L.append(f"| {s} | {c.replace('class ', '').replace('2', '2 or more')} | {v['pairs']:,} | {v['u_core_um']:.0f} | "
                 f"{v['v_core_um']:.0f} | {v['u_98_um']:.0f} | {v['v_98_um']:.0f} |")
    # results
    res = {}
    for p in sorted(glob.glob(os.path.join(drb.OUT, "eval", "partb_results_*.json"))):
        tag = os.path.basename(p)[len("partb_results_"):-5]
        if tag.endswith("_dry"):
            continue
        r, sl = tag.split("_slots")
        res[(r, sl)] = json.load(open(p))
    L += ["", "## Resolution: core width ± error (95 % width) [µm], and the change against the one-stage Part C result "
          "with the same ranker and variant (paired error)", "",
          "| ranker (both steps) | step-2 slots IL1 / IL2 / ID1 / ID2 | estimator | b/c-daughter d0 | displaced d0 | prompt z0 | "
          "prompt d0 | own cluster kept on IL1 | against Part C: b/c d0 | prompt z0 |", "|" + "---|" * 10]
    for (r, sl), J in res.items():
        R, I = J["results"], J["info"]
        for n in R["d0"]:
            if n in ("OT track",):
                continue
            d, z = R["d0"][n], R["z0"][n]
            f = lambda o: f"{o['core']:.0f} ± {o['core_err']:.0f} ({o['w95']:.0f})"            # noqa: E731
            vs = (f"{d[HF]['core_minus_vs']:+.1f} (± {d[HF]['core_minus_vs_err']:.1f}) | "
                  f"{z[PR]['core_minus_vs']:+.1f} (± {z[PR]['core_minus_vs_err']:.1f})") if "vs" in d[HF] else "– | –"
            L.append(f"| {LAB[r]} | {sl.replace('-', ' / ')} | {n} | {f(d[HF])} | {f(d[DI])} | {f(z[PR])} | {f(d[PR])} | "
                     f"{I.get(n, {}).get('own_on_IL1', float('nan')):.3f} | {vs} |")
    L += ["", "## Step-2 own-cluster rates per |η| benchmark (denominator as in Part C: crossings of matched tracks with "
          "an own cluster on the surface, OT-only crossing)", "",
          "| ranker | step-2 slots | surface | \\|η\\| | crossings | own cluster in the step-2 slots | top-1 | top-2 | "
          "seedlessRefit attached is own |", "|" + "---|" * 9]
    for (r, sl), J in res.items():
        for k, v in J["rates"].items():
            s, e = k.split("|", 1)
            L.append(f"| {LAB[r]} | {sl.replace('-', ' / ')} | {s} | {e.replace('|eta|', chr(92) + '|η' + chr(92) + '|')} | {v['n']:,} | "
                     f"{v['own_in_step2_slots']:.3f} | {v['top1']:.3f} | {v['top2']:.3f} | {v['refit']:.3f} |")
    # cost
    L += ["", "## Cost of the scoring forests (nodes measured; LUTs estimated)", "",
          "High-cost case: 12 LUTs per trained split node. Low-cost case: 1.5 LUTs per node plus 20 per tree. Both "
          "pipelines of a processor. VU13P: 1,728,000 LUTs; the budget for trees in the hardware document is half, "
          "864,000.", "",
          "| ranker | configuration | forests per pipeline | high-cost LUTs per processor | share of a VU13P | low-cost LUTs "
          "per processor | share |", "|---|---|---|---|---|---|---|"]
    cost = {}
    for base, trees in (("rk_out_d3_n20", 20), ("rk_out_d4_n50", 50)):
        g = json.load(open(os.path.join(drb.OUT, "logs", base + ".json")))["surfaces"]
        allc = [(g[drb.NAME[s]]["split_nodes"], drb.SLOTS[s]) for s in drb.SURF]
        rows = [("Part C, one stage, all eight surfaces with the ruled slots", allc)]
        for (r, sl), J in res.items():
            if not r.startswith(base):
                continue
            oc = OUTER["c" if r.endswith("c") else ""]
            inner = [(J["ranker"]["surfaces"][k]["split_nodes"], J["ranker"]["slots"][k]) for k in ("IL1", "IL2", "ID1", "ID2")]
            outer = [(g[k]["split_nodes"], n) for k, n in oc.items()]
            rows.append((f"two-step: outer {' / '.join(str(v) for v in oc.values())}, inner {sl.replace('-', ' / ')}",
                         outer + inner))
        for lab, ns in rows:
            hi, lo = luts(ns, trees)
            cost[(base, lab)] = (hi, lo)
            L.append(f"| {LAB[base]} | {lab} | {sum(s for _, s in ns)} | {hi / 1e3:.0f}k | {100 * hi / 1.728e6:.0f} % | "
                     f"{lo / 1e3:.0f}k | {100 * lo / 1.728e6:.0f} % |")
    L.append("")
    open(os.path.join(drb.DOC, "tables_part_b.md"), "w").write("\n".join(L) + "\n")
    occ = os.path.join(drb.OUT, "eval", "partb_occupancy_rk_out_d4_n50.md")
    open(os.path.join(drb.DOC, "tables_part_b_occupancy.md"), "w").write(open(occ).read())
    print("\n".join(L[-len(cost) - 12:]))


if __name__ == "__main__":
    main()
