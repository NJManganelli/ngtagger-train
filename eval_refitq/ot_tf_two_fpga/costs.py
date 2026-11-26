"""Two-FPGA layout study: per-FPGA resources for layout (A) split by stage and (B) split by eta, [E] on the OT study's
cost basis (RESULTS.md C3; out/cost*.json of ~/smartpixels/scratch_local/ot_tf_brgbl) and this study's measurements
(out/widths.json, out/dupcross.json, out/dispov.json).

  python -B costs.py      -> out/costs.json and markdown tables on stdout
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
OTOUT = "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/out"
VU13P = {"LUT": 1_728_000, "DSP": 12_288, "BRAM": 2_688, "URAM": 1_280}
SEEDING = {"LUT": 398_000, "DSP": 1_696, "BRAM": 554, "URAM": 200}     # upper bound: tracklet full sector VMR -> TB
TQ = {"LUT": 33_600, "DSP": 1_338, "BRAM": 0, "URAM": 0}                # six-output network stand-in, one copy, II = 1
URAM_PIPE = {46: 61, 74: 75, 78: 104}
BRAM_PIPE = 54
SEEDS_Q999 = 779.8                                                     # OT study sizing, whole nonant
FILTER_LUT_PER_INST, FILTER_DSP_PER_INST = 4_200, 8                    # RESULTS.md B3b (50 x 3, high-cost)


def per_pipe(slots, ntrees, mhz, case):
    f = {46: "cost.json", 74: "cost_p2.json", 78: "cost_p2c.json"}[slots]
    rows = json.load(open(os.path.join(OTOUT, f)))["rows"]
    r = next(x for x in rows if x["ntrees"] == ntrees and x["MHz"] == mhz)
    dr = r["DR_cells"] * 800 + 20_000
    lut = (r["LUT_total"] if case == "high" else r["LUT_total_lowcost"]) - dr
    return {"LUT": lut / r["pipelines"], "DSP": r["DSP_total"] / r["pipelines"], "BRAM": BRAM_PIPE,
            "URAM": URAM_PIPE[slots]}, r["pipelines"], r["DR_cells"]


def add(*xs, scale=None):
    out = {k: 0.0 for k in VU13P}
    for i, x in enumerate(xs):
        s = 1.0 if scale is None else scale[i]
        for k in VU13P:
            out[k] += s * x.get(k, 0.0)
    return out


def pct(x):
    return {k: 100 * x[k] / VU13P[k] for k in VU13P}


def fmt(x):
    p = pct(x)
    return (f"{x['LUT'] / 1e6:.2f}M ({p['LUT']:.0f} %) | {x['DSP']:,.0f} ({p['DSP']:.0f} %) | {x['BRAM']:,.0f} "
            f"({p['BRAM']:.0f} %) | {x['URAM']:,.0f} ({p['URAM']:.0f} %)")


def main():
    W = json.load(open(os.path.join(OUT, "widths.json")))
    DC = json.load(open(os.path.join(OUT, "dupcross.json")))
    DV = json.load(open(os.path.join(OUT, "dispov.json")))
    A = json.load(open(os.path.join(OUT, "analysis.json")))
    rule = "T70"
    ratio = W["seeds"][rule]["larger_half_q999_over_all_q999"]
    dup = A["duplication"][f"wv5|{rule}|0"]
    load_share = max(dup["fpga_plus"][0], dup["fpga_minus"][0]) / dup["copies_per_nonant_event"][0]
    acc_half = max(DC["combined"][rule]["accepted_per_fpga_q999"])
    acc_whole = max(DC[f]["accepted_whole_q999"] for f in ("8", "9", "10"))
    res = {"rule": rule, "seed_ratio": ratio, "load_share": load_share, "acc_half_q999": acc_half,
           "acc_whole_q999": acc_whole, "configs": {}}
    lines = []
    for slots, nt, mhz, case in ((78, 50, 360, "high"), (78, 20, 360, "high"), (78, 50, 360, "low"),
                                 (74, 50, 360, "high"), (46, 50, 360, "high"), (78, 50, 240, "high"),
                                 (78, 20, 240, "high")):
        pp, P, cells = per_pipe(slots, nt, mhz, case)
        clocks = 162 if mhz == 360 else 108
        Ph = math.ceil(SEEDS_Q999 * ratio / clocks)
        dr_whole = {"LUT": cells * 800 + 20_000}
        dr_half = {"LUT": round(cells * acc_half / acc_whole) * 800 + 20_000}
        glue_b = {"LUT": 30_000}                                     # input filter / merge and cross-FPGA check [E]
        cfg = f"{slots} slots, {nt} x 3, {mhz} MHz, {case}-cost"
        # (A) pure: FPGA 1 seeding, FPGA 2 everything after it
        a1 = add(SEEDING)
        a2 = add(pp, dr_whole, TQ, scale=[P, 1, 1])
        best = None
        for k in range(0, P + 1):
            f1 = add(SEEDING, pp, scale=[1, k])
            f2 = add(pp, dr_whole, TQ, scale=[P - k, 1, 1])
            m = max(f1["LUT"], f2["LUT"])
            if best is None or m < best[0]:
                best = (m, k, f1, f2)
        # (B)
        b = add(SEEDING, pp, dr_half, TQ, glue_b, scale=[load_share, Ph, 1, 1, 1])
        b_hi = add(SEEDING, pp, dr_half, TQ, glue_b, scale=[1.0, Ph, 1, 1, 1])
        res["configs"][cfg] = {"P_whole": P, "P_half": Ph, "A_pure": [a1, a2], "A_spill_k": best[1],
                               "A_spill": [best[2], best[3]], "B": b, "B_seeding_full": b_hi}
        lines.append(f"\n### {cfg}: pipelines whole {P}, per FPGA in (B) {Ph}")
        lines.append("| layout, FPGA | LUTs | DSPs | block RAM | UltraRAM |")
        lines.append("|---|---|---|---|---|")
        lines.append(f"| (A) FPGA 1: seeding | {fmt(a1)} |")
        lines.append(f"| (A) FPGA 2: {P} pipelines + duplicate removal + track quality | {fmt(a2)} |")
        lines.append(f"| (A, {best[1]} pipelines moved) FPGA 1 | {fmt(best[2])} |")
        lines.append(f"| (A, {best[1]} pipelines moved) FPGA 2 | {fmt(best[3])} |")
        lines.append(f"| (B) each FPGA (seeding at {load_share:.2f} of the stand-in) | {fmt(b)} |")
        lines.append(f"| (B) each FPGA (seeding at the full stand-in) | {fmt(b_hi)} |")
    # displaced option
    dv = DV["rules"][rule]["seeds_per_nonant_event"]
    raw_whole, raw_half = 3387.0, max(dv["plus"][1], dv["minus"][1]) * 3387.0 / dv["all"][1]
    f_whole, f_half = 349.0, max(dv["filtered_plus"][1], dv["filtered_minus"][1]) * 349.0 / dv["filtered_all"][1]
    disp = {"filter_instances_whole": math.ceil(raw_whole / 162), "filter_instances_half": math.ceil(raw_half / 162),
            "pipelines_whole": math.ceil(f_whole / 162), "pipelines_half": math.ceil(f_half / 162),
            "raw_half_q999_scaled": raw_half, "filtered_half_q999_scaled": f_half}
    res["displaced"] = disp
    json.dump(res, open(os.path.join(OUT, "costs.json"), "w"), indent=1)
    print("\n".join(lines))
    print("displaced:", disp, "ratio", ratio, "load share", load_share, "acc", acc_half, acc_whole)


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


# ---------------------------------------------------------------------------------------------------------------
# Update 2026-11-26 01:05 CST (coordinator): prompt baseline 62 slots (D2 and D4 capped at 8; RESULTS.md, phase-2
# answer 2: 95.98 %, 2.47 fakes, "saves 0.43M LUTs"). cost_p2c.json holds only the 78-slot rows, so the per-pipeline
# cost is recomputed with the OT study's own cost.py formula (forest LUTs per slot + 1.25k per slot + 10k; DSPs
# 110 + 3 per slot + 316 for the fit), checked against cost_p2c.json at 78 slots.
#   python -B costs.py 62      -> out/costs62.json and markdown tables
NAMES = ["L1", "L2", "L3", "L4", "L5", "L6", "D1", "D2", "D3", "D4", "D5"]
DR_CELLS = 174        # 99.9 % point of accepted tracks per nonant-event, final_p2c_cap8_n50_ttbar_f08 (174.7) and 78 slots
# displaced add-on per RESULTS.md B6 (55 slots, 3 pipelines at 360 MHz, 21 filter instances, DR bank +24k)
DISP_PIPE = {"50high": {"LUT": 286_000, "DSP": 617, "BRAM": 54, "URAM": 127},
             "20high": {"LUT": 167_000, "DSP": 617, "BRAM": 54, "URAM": 127},
             "50low": {"LUT": 160_000, "DSP": 617, "BRAM": 54, "URAM": 127}}
FILTER_INST = {"50high": 4_200, "20high": 1_670, "50low": 1_520}
DISP_DR = {"LUT": 24_000}


def forest_luts(nodes, ntrees, case):
    return 12 * nodes if case == "high" else 1.5 * nodes + 20 * ntrees


def per_pipe_formula(slots, ntrees, case):
    nodes = {int(a): b for a, b in json.load(open(os.path.join(OTOUT, f"rk_n{ntrees}_p2c_nodes.json"))).items()}
    k = sum(slots.values())
    lut = sum(slots[NAMES[s - 1]] * forest_luts(nodes[s], ntrees, case) for s in range(1, 12)) + 1250 * k + 10_000
    return {"LUT": lut, "DSP": 110 + 3 * k + 316, "BRAM": BRAM_PIPE, "URAM": URAM_PIPE[78]}


def main62():
    W = json.load(open(os.path.join(OUT, "widths.json")))
    DC = json.load(open(os.path.join(OUT, "dupcross.json")))
    A = json.load(open(os.path.join(OUT, "analysis.json")))
    DW = json.load(open(os.path.join(OUT, "dupwidths.json")))
    C = json.load(open(os.path.join(OUT, "costs.json")))
    rule = "T70"
    ratio = W["seeds"][rule]["larger_half_q999_over_all_q999"]
    dup = A["duplication"][f"wv5|{rule}|0"]
    share = max(dup["fpga_plus"][0], dup["fpga_minus"][0]) / dup["copies_per_nonant_event"][0]
    share_d = (1 + DW["prompt_plus_displaced_filtered_T70"][0]) / 2
    acc_half = max(DC["combined"][rule]["accepted_per_fpga_q999"])
    acc_whole = max(DC[f]["accepted_whole_q999"] for f in ("8", "9", "10"))
    s78 = json.load(open(os.path.join(OTOUT, "slots_p2c.json")))
    slots78 = {n: s78[n]["slots"] for n in NAMES}
    slots62 = dict(slots78, D2=8, D4=8)
    # closure of the formula against the OT study's 78-slot file
    ref, P, _ = per_pipe(78, 50, 360, "high")
    chk = per_pipe_formula(slots78, 50, "high")
    out = {"slots62": slots62, "slots62_total": sum(slots62.values()), "check78": [chk["LUT"], ref["LUT"], chk["DSP"], ref["DSP"]],
           "seed_load_share": share, "seed_load_share_with_displaced": share_d, "configs": {}}
    lines = [f"formula check at 78 slots: {chk['LUT']:.0f} vs {ref['LUT']:.0f} LUTs, {chk['DSP']} vs {ref['DSP']} DSPs"]
    P = 5
    Ph = math.ceil(SEEDS_Q999 * ratio / 162)
    disp = C["displaced"]
    for nt, case, key in ((50, "high", "50high"), (20, "high", "20high"), (50, "low", "50low")):
        pp = per_pipe_formula(slots62, nt, case)
        dr_whole = {"LUT": DR_CELLS * 800 + 20_000}
        dr_half = {"LUT": round(DR_CELLS * acc_half / acc_whole) * 800 + 20_000}
        glue_b = {"LUT": 30_000}
        cfg = f"62 slots, {nt} x 3, 360 MHz, {case}-cost"
        rows = {}
        rows["A_all_late_on_2"] = (add(SEEDING), add(pp, dr_whole, TQ, scale=[P, 1, 1]), 0)
        best = None
        for k in range(P + 1):
            f1 = add(SEEDING, pp, scale=[1, k])
            f2 = add(pp, dr_whole, TQ, scale=[P - k, 1, 1])
            m = max(f1["LUT"], f2["LUT"])
            if best is None or m < best[0]:
                best = (m, k, f1, f2)
        rows["A_best_split"] = (best[2], best[3], best[1])
        rows["B_seeding_share"] = (add(SEEDING, pp, dr_half, TQ, glue_b, scale=[share, Ph, 1, 1, 1]),)
        rows["B_seeding_full"] = (add(SEEDING, pp, dr_half, TQ, glue_b, scale=[1.0, Ph, 1, 1, 1]),)
        # prompt + filtered displaced
        dp = DISP_PIPE[key]
        filt_w = {"LUT": FILTER_INST[key] * disp["filter_instances_whole"], "DSP": 8 * disp["filter_instances_whole"]}
        filt_h = {"LUT": FILTER_INST[key] * disp["filter_instances_half"], "DSP": 8 * disp["filter_instances_half"]}
        nd_w, nd_h = disp["pipelines_whole"], disp["pipelines_half"]
        bestd = None
        for k in range(P + 1):
            for j in range(nd_w + 1):
                f1 = add(SEEDING, filt_w, pp, dp, scale=[1, 1, k, j])
                f2 = add(pp, dp, dr_whole, DISP_DR, TQ, scale=[P - k, nd_w - j, 1, 1, 1])
                m = max(f1["LUT"], f2["LUT"])
                if bestd is None or m < bestd[0]:
                    bestd = (m, (k, j), f1, f2)
        rows["A_disp_best_split"] = (bestd[2], bestd[3], bestd[1])
        rows["B_disp_seeding_share"] = (add(SEEDING, filt_h, pp, dp, dr_half, DISP_DR, TQ, glue_b,
                                            scale=[share_d, 1, Ph, nd_h, 1, 1, 1, 1]),)
        rows["B_disp_seeding_full"] = (add(SEEDING, filt_h, pp, dp, dr_half, DISP_DR, TQ, glue_b,
                                           scale=[1.0, 1, Ph, nd_h, 1, 1, 1, 1]),)
        out["configs"][cfg] = {"per_pipe": pp, "rows": {k: [list(x) if isinstance(x, tuple) else x for x in v]
                                                        for k, v in rows.items()}}
        lines.append(f"\n### {cfg}: per pipeline {pp['LUT'] / 1e3:.1f}k LUTs, {pp['DSP']} DSPs; pipelines (A) {P}, "
                     f"(B) {Ph} + {Ph}")
        lines.append("| layout, FPGA | LUTs | DSPs | block RAM | UltraRAM |")
        lines.append("|---|---|---|---|---|")
        a1, a2, _ = rows["A_all_late_on_2"]
        lines.append(f"| (A) all late stages on FPGA 2: FPGA 1 (seeding) | {fmt(a1)} |")
        lines.append(f"| (A) all late stages on FPGA 2: FPGA 2 ({P} pipelines + DR + TQ) | {fmt(a2)} |")
        f1, f2, k = rows["A_best_split"]
        lines.append(f"| (A) best split, {k} pipelines on FPGA 1: FPGA 1 | {fmt(f1)} |")
        lines.append(f"| (A) best split: FPGA 2 ({P - k} pipelines + DR + TQ) | {fmt(f2)} |")
        lines.append(f"| (B) each FPGA, seeding {share:.2f} | {fmt(rows['B_seeding_share'][0])} |")
        lines.append(f"| (B) each FPGA, seeding full | {fmt(rows['B_seeding_full'][0])} |")
        f1, f2, (k, j) = rows["A_disp_best_split"]
        lines.append(f"| (A) + displaced, best split ({k} prompt + {j} displaced pipelines and the filter on FPGA 1): FPGA 1 | {fmt(f1)} |")
        lines.append(f"| (A) + displaced: FPGA 2 ({P - k} prompt + {nd_w - j} displaced pipelines + DR + TQ) | {fmt(f2)} |")
        lines.append(f"| (B) + displaced, each FPGA ({Ph} + {nd_h} pipelines, {disp['filter_instances_half']} filter instances), seeding {share_d:.2f} | {fmt(rows['B_disp_seeding_share'][0])} |")
        lines.append(f"| (B) + displaced, each FPGA, seeding full | {fmt(rows['B_disp_seeding_full'][0])} |")
    json.dump(out, open(os.path.join(OUT, "costs62.json"), "w"), indent=1)
    print("\n".join(lines))


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "62":
    main62()
