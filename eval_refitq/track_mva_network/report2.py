"""Markdown tables after the physicist's rulings of 2026-11-22 (the d0 pair late in the start-radius output as the
baseline; the combined design: a distilled six-output network + the clean MVA as small trees).

  python report2.py --scen AAAA > tables2.md        (reads eval_, posthoc_, combined_<scen>.json, cost.json)
"""
from __future__ import annotations

import argparse
import json

import snet
from report import HN, STAGE_NAME, nm, ve

SIZES = (1500, 3000, 6000, 12000)
BINS = (("prompt", "0.01_0.1", "prompt, 0.01-0.1 cm"), ("displaced", "0.01_0.1", "displaced, 0.01-0.1 cm"),
        ("displaced", "0.1_inf", "displaced, >= 0.1 cm"))
FIVE = ("d0", "z0", "tanl", "rinv", "phi")


def cfg(s, size, d0="late", heads="all", det=False, kd=None, ch=0, variant="alpha_beta"):
    return (f"{s}_{variant}_sets_s{size}_d0{d0}_h{heads}{'_det' if det else ''}{f'_kd{kd}' if kd is not None else ''}"
            f"{f'_ch{ch}' if ch else ''}_r2")


def cells13(mt, start):
    c = [ve(mt[w][f"{h}/info"]) for w in snet.WINDOWS for h in snet.HEADS]
    c.append(ve(start["loss_gain"], 4))
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    s = a.scen
    R = json.load(open(snet.OUT / f"eval_{s}.json"))
    C = R["configs"]
    PH = json.load(open(snet.OUT / f"posthoc_{s}.json"))
    CB = json.load(open(snet.OUT / f"combined_{s}.json"))
    costs = {(r["size"], r["bits"], r["d0_late"]): r for r in json.load(open(snet.OUT / "cost.json"))["rows"]}
    P = []
    pr = P.append
    hdr = "| " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in snet.HEADS) + " | start-radius |"
    # ---------------------------------------------------------------- A. the all-network design, the ruling's baseline
    pr("**A. All-network design (the d0 pair in the start-radius output only): network minus the seven tree models** "
       "(information per MVA and window, prompt p / displaced d; start-radius: test-loss gain against its trees with the "
       "former inputs, which include the d0 pair; `*` beyond 2 paired errors)")
    pr("")
    pr("| size | format | DSP multiplications per track | DSPs at 1.93 tracks/clock " + hdr + " verdict |")
    pr("|" + "---|" * 18)
    for size in SIZES:
        c = C.get(cfg(s, size))
        if not c:
            continue
        for st in ("float", "qat8", "qat6"):
            e = c["stages"][st]
            v = e["verdict_baseline"]
            co = costs[(size, 8 if st == "float" else int(st[-1]), True)]
            ver = ("not worse" if v["not_worse"] else "worse: " + nm(v["worse"])) + (("; better: " + nm(v["better"])) if v["better"] else "")
            pr(f"| {c['mults']['dense']:,} | {STAGE_NAME[st]} | {c['mults']['dsp']:,} | {co['dsp']:,} | "
               + " | ".join(cells13(e["minus_trees"], e["start_minus_present_inputs"])) + f" | {ver} |")
    pr("")
    pr("**A2. Clean output of the all-network design, minus the trees** (AUC; efficiency of clean tracks at the window's "
       "10 % non-clean working point)")
    pr("")
    pr("| size | format | AUC prompt | efficiency prompt | AUC displaced | efficiency displaced |")
    pr("|---|---|---|---|---|---|")
    for size in SIZES:
        c = C.get(cfg(s, size))
        if c:
            for st in ("float", "qat8", "qat6"):
                m = c["stages"][st]["minus_trees"]
                pr(f"| {c['mults']['dense']:,} | {STAGE_NAME[st]} | {ve(m['prompt']['clean/auc'], 4)} | {ve(m['prompt']['clean/eff_at_10pct_fake'])} | "
                   f"{ve(m['displaced']['clean/auc'], 4)} | {ve(m['displaced']['clean/eff_at_10pct_fake'])} |")
    pr("")
    # ---------------------------------------------------------------- clean output: why
    pr("**B. The clean output: what changes it** (prompt window, minus the trees; information / AUC / efficiency at 10 %)")
    pr("")
    pr("| network | multiplications | format | clean information | AUC | efficiency |")
    pr("|---|---|---|---|---|---|")
    for run, d in CB.get("clean_weight_trials", {}).items():
        pr(f"| recipe trial {run.split('_', 2)[2]} (weights {d['head_w'] or 'all 1'}; direct path {d['skip'] or 'no'}) | about 3,000 | float | "
           f"{ve(d['prompt']['clean/info'])} | {ve(d['prompt']['clean/auc'], 4)} | {ve(d['prompt']['clean/eff_at_10pct_fake'])} |")
    for name, label in ((cfg(s, 3000), "shared, clean weight 16 (the recipe)"), (cfg(s, 3000, ch=8), "shared, + a private layer of 8 for clean"),
                        (cfg(s, 6000), "shared, clean weight 16 (the recipe)"), (cfg(s, 6000, ch=8), "shared, + a private layer of 8 for clean"),
                        (cfg(s, 12000), "shared, clean weight 16 (the recipe)")):
        c = C.get(name)
        if c:
            for st in ("float", "qat8"):
                m = c["stages"][st]["minus_trees"]["prompt"]
                pr(f"| {label} | {c['mults']['dense']:,} | {STAGE_NAME[st]} | {ve(m['clean/info'])} | {ve(m['clean/auc'], 4)} | {ve(m['clean/eff_at_10pct_fake'])} |")
    for B, lab in (("eq3000", "dedicated clean-only network"), ("full3000", "dedicated clean-only network")):
        sep = R.get("separate", {}).get(f"{B}|float")
        if sep:
            m = sep["minus_trees"]["prompt"]
            mult = C[f"{s}_sep_{B}_clean_r2"]["mults"]["dense"]
            pr(f"| {lab} | {mult:,} | float | {ve(m['clean/info'])} | {ve(m['clean/auc'], 4)} | {ve(m['clean/eff_at_10pct_fake'])} |")
    pr("")
    pr(f"Clean fraction of the training tracks: prompt {CB['clean_fraction_training']['prompt']:.3f}, displaced "
       f"{CB['clean_fraction_training']['displaced']:.3f}.")
    pr("")
    # ---------------------------------------------------------------- C. small clean trees
    pr("**C. The clean MVA as smaller trees (common list, the tree study's recipe, 20 trials, best by validation): minus "
       "the present clean MVA** (information; AUC; efficiency at 10 %; the displaced-track check by the particle's |d0|)")
    pr("")
    pr("| trees per window, depth | comparators (prompt + displaced) | LUTs at 12 | clocks | info p | AUC p | eff. p | info d | AUC d | eff. d | "
       + " | ".join(b[2] for b in BINS) + " | matches |")
    pr("|" + "---|" * (11 + len(BINS)))
    for shape, d in CB["clean_trees"].items():
        lab = "present (100, 3)" if shape == "present" else f"{shape.split('_')[0][1:]}, {shape.split('_')[1][1:]}"
        cm = d["comparators"]["prompt"] + d["comparators"]["displaced"]
        pr(f"| {lab} | {cm:,} | {d['luts_at_12']:,} | {d['clocks']} | " + " | ".join(
            ve(d[w][k], 4 if "auc" in k else 3) for w in snet.WINDOWS for k in ("clean/info", "clean/auc", "clean/eff_at_10pct_fake"))
           + " | " + " | ".join(ve(d[w][f"clean/eff10_d0_{b}"]) for w, b, _ in BINS) + f" | {'yes' if d['matches_present'] else 'no'} |")
    pr("")
    # ---------------------------------------------------------------- D. combined design
    pr("**D. Combined design: distilled six-output network + clean trees, minus the seven tree models** (start-radius "
       "against its trees with the former inputs; `*` beyond 2 paired errors)")
    pr("")
    pr("| network size | teacher share | format | clean trees | " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in snet.HEADS)
       + " | start-radius | verdict | DSPs | LUTs (network, adder trees / DSP cascades; + clean trees) | clocks (network; clean trees) |")
    pr("|" + "---|" * 21)
    for key, e in sorted(CB["combined"].items(), key=lambda kv: (int(kv[0].split("_s")[1].split("_")[0]), kv[0])):
        cname, st, shape = key.split("|")
        if shape not in ("present", "t25_d3", "t25_d2", "t50_d2"):
            continue
        kd = cname.split("_kd")[1].split("_")[0]
        v = e["verdict_baseline"]
        ver = ("not worse" if v["not_worse"] else "worse: " + nm(v["worse"])) + (("; better: " + nm(v["better"])) if v["better"] else "")
        pr(f"| {e['mults']['dense']:,} | {kd} | {STAGE_NAME[st]} | {shape} | " + " | ".join(cells13(e["minus_trees"], e["start_minus_present_inputs"]))
           + f" | {ver} | {e['dsp']:,} | {e['lut_network_A']:,} / {e['lut_network_B']:,}; + {e['lut_clean_trees']:,} | "
           f"{e['clocks_network_A'][0]}-{e['clocks_network_A'][1]}; {e['clocks_clean_trees']} |")
    pr("")
    # ---------------------------------------------------------------- E. d0: start recovery, remedies, the variance form
    pr("**E. The start-radius output with the d0 pair late: test-loss gain against its trees with the former inputs** "
       "(positive: better)")
    pr("")
    pr("| size | format | pair, joint (baseline) | |d0| and the d0 variance separately | pair, gradient stopped at the shared layers | separate start-radius network (512 / 1,344 multiplications) + six-only shared network |")
    pr("|---|---|---|---|---|---|")
    for size in SIZES:
        for st in ("float", "qat8", "qat6"):
            row = []
            for name in (cfg(s, size), cfg(s, size, d0="latevar"), cfg(s, size, det=True)):
                c = C.get(name)
                row.append(ve(c["stages"][st]["start_minus_present_inputs"]["loss_gain"], 4) if c and st in c["stages"] else "-")
            sub = [R.get("startsub", {}).get(f"{k}|{size}|{st}") for k in ("small", "large")]
            row.append(" / ".join(ve(x["start_minus_present_inputs"]["loss_gain"], 4) if x else "-" for x in sub))
            pr(f"| {size:,} | {STAGE_NAME[st]} | " + " | ".join(row) + " |")
    pr("")
    pr("**F. Leak check, every size: clean-output efficiency at the window's 10 % working point for clean tracks, by the "
       "particle's |d0|, network minus trees, minus the same difference for particles inside 0.01 cm** (paired; a "
       "displaced-specific penalty is negative; the trees' trap with the d0 pair in the clean MVA was about −0.37 in the "
       "first column before this correction)")
    pr("")
    pr("| size | format | design | " + " | ".join(b[2] for b in BINS) + " |")
    pr("|---|---|---|" + "---|" * len(BINS))
    for size in SIZES:
        for st in ("float", "qat8", "qat6"):
            d = PH["displaced_specific"].get(f"{size}|{st}", {})
            for key, lab in (("net_minus_trees", "no d0 pair"), ("late_minus_trees", "d0 pair late (baseline)"),
                             ("latevar_minus_trees", "|d0| + variance late"), ("detach_minus_trees", "pair late, gradient stopped")):
                if key in d:
                    pr(f"| {size:,} | {STAGE_NAME[st]} | {lab} | " + " | ".join(ve(d[key][f"{w}|{b}"]) for w, b, _ in BINS) + " |")
    pr("")
    # ---------------------------------------------------------------- G. distillation gain
    pr("**G. Distillation: the six-output network's resolution and start-radius outputs, by teacher share** "
       "(minus the trees; the clean output from the present trees)")
    pr("")
    pr("| size | format | teacher share | " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in FIVE) + " | start-radius |")
    pr("|" + "---|" * 14)
    for size in SIZES:
        for st in ("float", "qat8"):
            for kd in ("0", "0.5", "1"):
                e = CB["combined"].get(f"{cfg(s, size, heads='d0+z0+tanl+rinv+phi+start', kd=kd)}|{st}|present")
                if e:
                    pr(f"| {e['mults']['dense']:,} | {STAGE_NAME[st]} | {kd} | " + " | ".join(ve(e["minus_trees"][w][f"{h}/info"]) for w in snet.WINDOWS for h in FIVE)
                       + f" | {ve(e['start_minus_present_inputs']['loss_gain'], 4)} |")
    pr("")
    print("\n".join(P))


if __name__ == "__main__":
    main()
