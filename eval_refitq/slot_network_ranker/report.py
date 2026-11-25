"""Tables for SLOT_NETWORK_RANKER.md from the select_eval results (printed as markdown).

  python -B report.py --main <select_eval json> [--full <json> ...] [--shared <json>]
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import cost
import snr
from snr import drb

BITLAB = {"float": "floating point", "w8a8i12": "8 bits", "w6a6i12": "6 bits", "w8a8i8": "8 bits, inputs 8",
          "w6a6i6": "6 bits, inputs 6"}
LINES = ("top choice", "inner 3 x 3, price 100")
WID = (("bc_d0", "b/c-daughter d0"), ("prompt_z0", "prompt z0"), ("displaced_d0", "displaced d0"))
ETAS = ["all"] + [e[0] for e in drb.ETA_BENCH]
ELAB = {"all": "all", "|eta|<0.1": "0.0", "0.3-0.5": "0.4", "0.7-0.9": "0.8", "1.3-1.5": "1.4", "1.7-1.9": "1.8",
        "2.1-2.3": "2.2", "|eta|>=2.3": "2.4"}


def verdict(cfg, R, key):
    """Pre-declared 'matches the trees' for tree size key. -> (bool, list of failures)."""
    fails = []
    tr = R["trees"][key]["rates"]
    for e in ETAS[1:]:
        d = cfg["rates"][f"IL1|{e}"]["top1"] - tr[f"IL1|{e}"]["top1"]
        if d < -0.010:
            fails.append(f"IL1 at {ELAB[e]}: {100 * d:+.1f} points")
    for si in range(1, 8):
        k = f"{snr.SN[si]}|all"
        d = cfg["rates"][k]["top1"] - tr[k]["top1"]
        if d < -0.010:
            fails.append(f"{snr.SN[si]}: {100 * d:+.1f} points")
    for ln in LINES:
        w = cfg["lines"][ln]["widths"][key]
        for lab, name in WID:
            if w[lab]["minus_ref"] > 2 * w[lab]["minus_ref_err"]:
                fails.append(f"{name} ({ln}): {w[lab]['minus_ref']:+.1f} ± {w[lab]['minus_ref_err']:.1f} µm")
    return not fails, fails


def worst_il1(cfg, R, key):
    tr = R["trees"][key]["rates"]
    d = [(cfg["rates"][f"IL1|{e}"]["top1"] - tr[f"IL1|{e}"]["top1"], e) for e in ETAS[1:]]
    return min(d)


def worst_other(cfg, R, key):
    tr = R["trees"][key]["rates"]
    d = [(cfg["rates"][f"{snr.SN[si]}|all"]["top1"] - tr[f"{snr.SN[si]}|all"]["top1"], snr.SN[si]) for si in range(1, 8)]
    return min(d)


def main_table(R, label):
    print(f"\n#### {label}\n")
    print("| ranker | IL1 top-1 (all \\|η\\|) | IL1 worst \\|η\\| benchmark against 4 × 50 / 3 × 20 [points] | other surfaces, worst against 4 × 50 / 3 × 20 | "
          "b/c-daughter d0: top / 3 × 3 | prompt z0: top / 3 × 3 | displaced d0: top / 3 × 3 | matches 4 × 50 | matches 3 × 20 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for key in ("3x20", "4x50"):
        t = R["trees"][key]
        cells = [f"{key.replace('x', ' × ')} trees", f"{t['rates']['IL1|all']['top1']:.3f}", "—", "—"]
        for lab, _ in WID:
            a, b = (t["lines"][ln]["widths"][lab] for ln in LINES)
            cells.append(f"{a['core']:.1f} ± {a['core_err']:.1f} / {b['core']:.1f} ± {b['core_err']:.1f}" if lab != "displaced_d0"
                         else f"{a['core']:.0f} ± {a['core_err']:.0f} / {b['core']:.0f} ± {b['core_err']:.0f}")
        print("| " + " | ".join(cells + ["—", "—"]) + " |")
    for ck, cfg in R["configs"].items():
        size, bits = ck.split("|")
        cells = [f"network {size}, {BITLAB[bits]}", f"{cfg['rates']['IL1|all']['top1']:.3f}"]
        w4, w3 = worst_il1(cfg, R, "4x50"), worst_il1(cfg, R, "3x20")
        cells.append(f"{100 * w4[0]:+.1f} ({ELAB[w4[1]]}) / {100 * w3[0]:+.1f} ({ELAB[w3[1]]})")
        o4, o3 = worst_other(cfg, R, "4x50"), worst_other(cfg, R, "3x20")
        cells.append(f"{100 * o4[0]:+.1f} ({o4[1]}) / {100 * o3[0]:+.1f} ({o3[1]})")
        for lab, _ in WID:
            parts = []
            for ln in LINES:
                w = cfg["lines"][ln]["widths"]["4x50"][lab]
                f = "{:.1f}" if lab != "displaced_d0" else "{:.0f}"
                parts.append(f"{f.format(w['core'])} ({f.format(w['minus_ref'])} ± {f.format(w['minus_ref_err'])})".replace("(-", "(−"))
            cells.append(" / ".join(parts))
        for key in ("4x50", "3x20"):
            ok, fails = verdict(cfg, R, key)
            cells.append("yes" if ok else f"no: {len(fails)}")
        print("| " + " | ".join(cells) + " |")


def fails_list(R, label):
    print(f"\n#### Failed conditions, {label}\n")
    for ck, cfg in R["configs"].items():
        for key in ("4x50", "3x20"):
            ok, fails = verdict(cfg, R, key)
            if not ok:
                print(f"- {ck} against {key}: " + "; ".join(fails))


def rates_table(R, label, surf="IL1"):
    print(f"\n#### {surf} own-cluster top-1 / top-2 by \\|η\\| benchmark, {label}\n")
    es = [e for e in ETAS if f"{surf}|{e}" in R["trees"]["4x50"]["rates"]]
    print("| ranker | " + " | ".join(ELAB[e] for e in es) + " |")
    print("|---|" + "---|" * len(es))
    t = R["trees"]["4x50"]["rates"]
    print("| crossings | " + " | ".join(f"{t[f'{surf}|{e}']['n']:,}" for e in es) + " |")
    print("| seedlessRefit's attached is own | " + " | ".join(f"{t[f'{surf}|{e}']['refit']:.3f}" for e in es) + " |")
    for key in ("3x20", "4x50"):
        t = R["trees"][key]["rates"]
        print(f"| {key.replace('x', ' × ')} trees | " + " | ".join(f"{t[f'{surf}|{e}']['top1']:.3f} / {t[f'{surf}|{e}']['top2']:.3f}" for e in es) + " |")
    for ck, cfg in R["configs"].items():
        size, bits = ck.split("|")
        t = cfg["rates"]
        print(f"| network {size}, {BITLAB[bits]} | " + " | ".join(f"{t[f'{surf}|{e}']['top1']:.3f} / {t[f'{surf}|{e}']['top2']:.3f}" for e in es) + " |")


def surfaces_table(R, label):
    print(f"\n#### Own-cluster top-1 / top-2 per surface (all \\|η\\|), {label}\n")
    print("| ranker | " + " | ".join(snr.SN) + " |")
    print("|---|" + "---|" * 8)
    for key in ("3x20", "4x50"):
        t = R["trees"][key]["rates"]
        print(f"| {key.replace('x', ' × ')} trees | " + " | ".join(f"{t[f'{s}|all']['top1']:.3f} / {t[f'{s}|all']['top2']:.3f}" for s in snr.SN) + " |")
    for ck, cfg in R["configs"].items():
        size, bits = ck.split("|")
        t = cfg["rates"]
        print(f"| network {size}, {BITLAB[bits]} | " + " | ".join(f"{t[f'{s}|all']['top1']:.3f} / {t[f'{s}|all']['top2']:.3f}" for s in snr.SN) + " |")


def widths_table(R, label, key):
    print(f"\n#### Core width ± error (95 % width), µm, and the paired difference to the {key.replace('x', ' × ')} trees, {label}\n")
    print("| ranker | line | b/c-daughter d0 | Δ | prompt z0 | Δ | displaced d0 | Δ |")
    print("|---|---|---|---|---|---|---|---|")
    s = R["seedlessRefit"]
    print("| seedlessRefit as stored | — | " + " | ".join(f"{s[lab]['core']:.1f} ± {s[lab]['core_err']:.1f} ({s[lab]['w95']:.0f}) | " for lab, _ in WID).rstrip(" |") + " |")
    for ln in LINES:
        w = R["trees"][key]["lines"][ln]["widths"]
        print(f"| {key.replace('x', ' × ')} trees | {ln} | " + " | ".join(f"{w[lab]['core']:.1f} ± {w[lab]['core_err']:.1f} ({w[lab]['w95']:.0f}) | —" for lab, _ in WID) + " |")
    for ck, cfg in R["configs"].items():
        size, bits = ck.split("|")
        for ln in LINES:
            w = cfg["lines"][ln]["widths"][key]
            print(f"| network {size}, {BITLAB[bits]} | {ln} | " + " | ".join(
                f"{w[lab]['core']:.1f} ± {w[lab]['core_err']:.1f} ({w[lab]['w95']:.0f}) | {w[lab]['minus_ref']:+.1f} ± {w[lab]['minus_ref_err']:.1f}"
                for lab, _ in WID) + " |")


def trials_table(R, label):
    print(f"\n#### Trials, {label}: validation top-1 of the kept trial, spread of the kept trials (validation / test), discarded\n")
    print("| ranker | " + " | ".join(snr.SN) + " |")
    print("|---|" + "---|" * 8)
    for ck, cfg in R["configs"].items():
        size, bits = ck.split("|")
        cells = []
        for si in range(8):
            g = snr.SN[si]
            tri = cfg["trials_step1"].get(g) or cfg["trials_step2"].get(g)
            sp = cfg["seed_spread"][g]
            best = tri["best"]
            v = tri.get("val_top1", tri.get("val_top1_weighted"))[str(best)]
            cells.append(f"{v:.3f}; {100 * tri['val_spread']:.1f} / {100 * sp['test_spread']:.1f}" + (f"; discarded {tri['discarded']}" if tri.get("discarded") else ""))
        print(f"| network {size}, {BITLAB[bits]} | " + " | ".join(cells) + " |")


def empty_table(R, label):
    print(f"\n#### Share of crossings (matched tracks, at least one filled slot) left empty by the threshold 0.1, validation file, {label}\n")
    print("| ranker | step 1 | step 2 | test tracks whose step-1 input equals the 4 × 50 trees' |")
    print("|---|---|---|---|")
    for key in ("3x20", "4x50"):
        t = R["trees"][key]
        print(f"| {key.replace('x', ' × ')} trees | {t['val_empty_share_step1']:.4f} | {t['val_empty_share_step2']:.4f} | — |")
    for ck, cfg in R["configs"].items():
        size, bits = ck.split("|")
        print(f"| network {size}, {BITLAB[bits]} | {cfg['val_empty_share_step1']:.4f} | {cfg['val_empty_share_step2']:.4f} | "
              f"{cfg['test_tracks_step1_input_same_as_4x50']:.3f} |")


def cost_table():
    print("\n#### Cost per size [estimated]\n")
    print("| size | layers | multiplications per slot (dense count step 1 / 2) | per (track, surface) context, step 1 / 2 | per pipeline | "
          "DSPs per processor (share of 12,288) | LUTs: adders and activations, adder tree (share) / sums in DSP cascade | "
          "LUTs if every multiply is in LUTs, 8 bits / 6 bits | clocks per network: adder tree / DSP cascade | chain clocks against 4 × 50 / 3 × 20 trees |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for s in cost.SIZES:
        c = cost.cost(s)
        lay = " → ".join(["6"] + [str(x) for x in c["hidden"]] + ["1"])
        lm = c["lut_if_all_multiplies_in_luts"]
        print(f"| {s} | {lay} | {c['per_slot']} ({c['per_slot_dense']['1']} / {c['per_slot_dense']['2']}) | "
              f"{c['context_per_track_surface']['1']} / {c['context_per_track_surface']['2']} | {c['per_pipeline']:,} | "
              f"{c['per_processor']:,} ({100 * c['dsp_share']:.0f} %) | {c['lut_adders_activations'] / 1e3:.0f}k ({100 * c['lut_adders_share']:.0f} %) / "
              f"{c['lut_activations_only_dsp_cascade'] / 1e3:.0f}k | {lm['8 bits, 12-bit inputs'][0] / 1e3:.0f}-{lm['8 bits, 12-bit inputs'][1] / 1e3:.0f}k / "
              f"{lm['6 bits, 12-bit inputs'][0] / 1e3:.0f}-{lm['6 bits, 12-bit inputs'][1] / 1e3:.0f}k | {c['clocks_per_network']} / "
              f"{c['clocks_per_network_dsp_cascade']} | {c['chain_clocks_minus_trees']['4x50']:+d} / {c['chain_clocks_minus_trees']['3x20']:+d} "
              f"(cascade {c['chain_clocks_minus_trees_dsp_cascade']['4x50']:+d} / {c['chain_clocks_minus_trees_dsp_cascade']['3x20']:+d}) |")


def load_merged(mode, sizes=("28", "56", "102", "198", "394"), bits=("float", "w8a8i12", "w6a6i12", "w8a8i8", "w6a6i6")):
    """Merge the one-configuration select_eval files of a mode (full, outer, shared)."""
    import os
    R = None
    for b in bits:
        for sz in sizes:
            f = snr.cpath("eval", f"select_eval_{mode}_{sz}_{b}.json")
            if not os.path.exists(f):
                continue
            r = json.load(open(f))
            if R is None:
                R = {k: v for k, v in r.items() if k != "configs"} | {"configs": {}}
            R["configs"].update(r["configs"])
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", default="")
    ap.add_argument("--mode", default="")
    ap.add_argument("--label", default="")
    ap.add_argument("--what", nargs="+", default=["main", "fails", "il1", "surfaces", "w4", "w3", "trials", "empty", "cost"])
    a = ap.parse_args()
    R = load_merged(a.mode) if a.mode else json.load(open(snr.cpath("eval", a.main)))
    lab = a.label or a.mode or a.main
    for w in a.what:
        {"main": lambda: main_table(R, lab), "fails": lambda: fails_list(R, lab), "il1": lambda: rates_table(R, lab),
         "il2": lambda: rates_table(R, lab, "IL2"), "surfaces": lambda: surfaces_table(R, lab),
         "w4": lambda: widths_table(R, lab, "4x50"), "w3": lambda: widths_table(R, lab, "3x20"),
         "trials": lambda: trials_table(R, lab), "empty": lambda: empty_table(R, lab), "cost": cost_table}[w]()


if __name__ == "__main__":
    main()
