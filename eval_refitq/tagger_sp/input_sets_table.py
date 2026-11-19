"""The results file of the tagger input sets on the seven points (prompt collection, slim tagger tier):
doc-archive/spix-bits-refit-study/results/ptcap/tagger_input_sets_prompt.md (+ .json).

  python input_sets_table.py

Reads, per point, the run folder's results_ttbar/summary.json (values, trials kept, and the paired differences between
input sets of the same point: analyze.py STEPS) and paired_vs_<reference run>.json / paired_vs_<4/7/4/4 run>.json
(analyze.py --paired-with: the same input set at two points, same test events, same bootstrap replicates). A tagger
training with fewer than three kept trials is marked "short" and its number is not quoted; a difference with a short
side is "short" too.
"""
import json
import os
import time

BASE = "/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt"
OUT = os.path.expanduser("~/smartpixels/doc-archive/spix-bits-refit-study/results/ptcap/tagger_input_sets_prompt")
REF, P4744 = "implemented_now_refheads_enlarged", "up_y_7b_qheads_enlarged_reencoded"
# display name: (run folder, bits x / y / alpha / beta)
POINTS = {"unquantized, no cluster limit": REF, "4/7/4/4": P4744, "4/4/4/4": "alloc_4444_qheads_enlarged_reencoded",
          "network, float": "network_float_qheads_enlarged_reencoded", "6/7/4/4": "y7_up_x_6b_qheads_enlarged_reencoded",
          "4/7/4/6": "y7_up_beta_6b_qheads_enlarged_reencoded", "4/7/6/4": "y7_up_alpha_6b_qheads_enlarged_reencoded"}
SP_MASKS = ["AAAA", "AAAI", "IAAA"]
# input set: (name, candidates, raw track quantities, six track-quality head outputs, start radius low / median / high)
SETS = {"baseline": ("candidates only", "yes", "no", "no", "no"),
        "candheads": ("candidates + track-quality heads", "yes", "no", "yes", "no"),
        "candmva": ("candidates + track MVA outputs", "yes", "no", "yes", "yes, reduced form"),
        "track": ("+ track quantities", "yes", "yes", "no", "no"),
        "trackmva": ("+ track quantities and track-quality heads", "yes", "yes", "yes", "no"),
        "trackstart": ("+ track quantities, heads and start radius", "yes", "yes", "yes", "yes, full form")}
METRICS = {"b_vs_light_eff@10%": "b efficiency at the 10 % light-jet fake rate", "b_vs_light_eff@1%": "b efficiency at the 1 % light-jet fake rate",
           "b_vs_light_auc": "b-against-light AUC"}
# the paired differences between input sets of one point (analyze.py step code: what it isolates, a - b)
ISOLATE = {"Lm-Lh": ("start-radius head (reduced form)", "candmva", "candheads"),
           "Lh-L1": ("track-quality heads alone", "candheads", "baseline"),
           "L3-Lh": ("raw track quantities", "trackmva", "candheads"),
           "L4s-Lm": ("everything together against candidates + track MVA outputs", "trackstart", "candmva")}
ISOLATE_OT = {"Lm'-Lh'": ("start-radius head (reduced form), outer tracker only", "candmva", "candheads"),
              "Lh'-L0": ("track-quality heads alone, outer tracker only", "candheads", "baseline")}


def load(run):
    p = os.path.join(BASE, run, "results_ttbar", "summary.json")
    return json.load(open(p)) if os.path.exists(p) else None


def kept(S, var, mask):
    c = S["cells"].get(f"{var}@{mask}")
    return None if c is None else c["selection"]["kept"]


def value(S, var, mask, metric):
    k = kept(S, var, mask) if S else None
    if k is None:
        return "reference only" if var == "trackstart" else "not run"
    if k < 3:
        return "short"
    v, e = S["cells"][f"{var}@{mask}"]["deployed"]["incl"][metric]
    return f"{v:.3f} ± {e:.3f}"


def pm(x):
    return f"{x['diff']:+.3f} ± {((x['boot_err'] or 0) ** 2 + x['seed_err'] ** 2) ** 0.5:.3f}"


def step(S, code, a, b, mask, metric, ot=False):
    """Paired difference a - b between two input sets of one point (the summary's step whose label starts with code)."""
    if not S:
        return "not run"
    ka, kb = kept(S, a, "IIII" if ot else mask), kept(S, b, "IIII" if ot else mask)
    if ka is None or kb is None:
        return "not run"
    if min(ka, kb) < 3:
        return "short"
    st = [v for lab, v in S["steps"].get(mask, {}).items() if lab.split("  ")[0] == code]
    return pm(st[0]["incl"][metric]) if st else "not run"


def between(run, other, var, mask, metric):
    """The same input set at two points: run minus other (paired_vs_<other>.json of the run folder)."""
    p = os.path.join(BASE, run, f"paired_vs_{other}.json")
    S, So = load(run), load(other)
    if not (os.path.exists(p) and S and So) or kept(S, var, mask) is None or kept(So, var, mask) is None:
        return "not run"
    if min(kept(S, var, mask), kept(So, var, mask)) < 3:
        return "short"
    t = json.load(open(p))["trainings"].get(f"{var}@{mask}")
    return pm(t[metric]) if t else "not run"


def main():
    S = {name: load(run) for name, run in POINTS.items()}
    L = ["# Tagger input sets on the seven points: what each block of inputs is worth (prompt collection)", "",
         f"Updated {time.strftime('%Y-%m-%d %H:%M')} (machine clock, CST).", "",
         "Jet tagger on the slim tagger tier, TTbar (8,500 common events, 1,693 test), prompt track collection. Seven points: the",
         "reference \"unquantized, no cluster limit\" and six quantization scenarios (bits for x / y / alpha / beta of the SmartPixels",
         "cluster; \"network, float\" = the network's outputs unquantized). Detector scenarios AAAA, AAAI, IAAA (SmartPixels layers) and,",
         "for the reference, IIII (outer tracker only). Per tagger training: 10 trials + 10 more where fewer than three are kept, best",
         "three averaged; working point = each tagger's own light-jet fake rate. \"short\" = fewer than three kept trials: not quoted.",
         "SmartPixels angles are placeholders: no design conclusion.", "",
         "## What each input set contains", "",
         "| input set | candidates | raw track quantities | six track-quality head outputs | start radius (low, median, high) |",
         "|---|---|---|---|---|"]
    L += [f"| {v[0]} (`{k}`) | " + " | ".join(v[1:]) + " |" for k, v in SETS.items()]
    L += ["",
          "Candidates: the 16 PUPPI candidates of the jet as the tagger has them today. Raw track quantities: the constituent track's",
          "parameters, fit quality, resolution and inner-tracker hits. Track-quality head outputs: the six per-track heads, retrained on",
          "each point's own tracks. Start radius: the start-radius head's 16 / 50 / 84 % read-out of ln r. Reduced form = without",
          "per-surface inputs, trained out of fold on each point's own tracks (the only form a quantization scenario can be given); full",
          "form = the step-2 head with per-surface inputs, which exists for the reference only, so the last input set is quoted there only.", ""]
    for metric, mlab in METRICS.items():
        L += [f"## {mlab}: values", "", "Value ± event-bootstrap error of the value.", ""]
        for mask in SP_MASKS + ["IIII"]:
            names = list(POINTS) if mask != "IIII" else list(POINTS)[:1]
            L += [f"### {mask}" + (" (outer tracker only; reference)" if mask == "IIII" else ""), "",
                  "| point | " + " | ".join(v[0] for v in SETS.values()) + " |", "|---|" + "---|" * len(SETS)]
            L += [f"| {n} | " + " | ".join(value(S[n], var, mask, metric) for var in SETS) + " |" for n in names]
            L.append("")
        L += [f"## {mlab}: paired differences that isolate each block", "",
              "Difference between two input sets of the same point and detector scenario, on the same test events with the same bootstrap",
              "replicates; error = paired event bootstrap ⊕ trial spread of both.", ""]
        for code, (what, a, b) in ISOLATE.items():
            L += [f"### {what}: \"{SETS[a][0]}\" minus \"{SETS[b][0]}\"", "", "| point | AAAA | AAAI | IAAA |", "|---|---|---|---|"]
            L += [f"| {n} | " + " | ".join(step(S[n], code, a, b, m, metric) for m in SP_MASKS) + " |"
                  for n in (list(POINTS)[:1] if a == "trackstart" else POINTS)]
            L.append("")
        n0 = list(POINTS)[0]
        L += ["### Outer tracker only (IIII), reference", "", "| difference | IIII |", "|---|---|"]
        L += [f"| {what}: \"{SETS[a][0]}\" minus \"{SETS[b][0]}\" | {step(S[n0], code, a, b, 'AAAA', metric, ot=True)} |"
              for code, (what, a, b) in ISOLATE_OT.items()]
        L.append("")
        L += [f"## {mlab}: each quantization scenario against the reference and against 4/7/4/4, \"{SETS['candmva'][0]}\"", "",
              "The same input set at two points, on the same test events with the same bootstrap replicates; error as above.", ""]
        for other, oname in ((REF, list(POINTS)[0]), (P4744, "4/7/4/4")):
            L += [f"### minus {oname}", "", "| point | AAAA | AAAI | IAAA |", "|---|---|---|---|"]
            L += [f"| {n} | " + " | ".join(between(run, other, "candmva", m, metric) for m in SP_MASKS) + " |"
                  for n, run in POINTS.items() if run not in (REF, other)]
            L.append("")
    L += ["## Trials kept per tagger training (kept of launched)", "",
          "| point | detector scenario | " + " | ".join(v[0] for v in SETS.values()) + " |", "|---|---|" + "---|" * len(SETS)]
    for n in POINTS:
        for m in SP_MASKS + (["IIII"] if n == list(POINTS)[0] else []):
            c = S[n]["cells"] if S[n] else {}
            L.append(f"| {n} | {m} | " + " | ".join(
                "{kept} of {launched}".format(**c[f"{v}@{m}"]["selection"]) if f"{v}@{m}" in c
                else "reference only" if v == "trackstart" else "not run" for v in SETS) + " |")
    L += ["", "Run folders: `" + BASE + "/<run>/` (per-jet scores of every trial in `preds/`), with <run> = "
          + ", ".join(f"`{r}` ({n})" for n, r in POINTS.items()) + ".", ""]
    notes = OUT + "_notes.md"
    if os.path.exists(notes):
        L += open(notes).read().splitlines()
    open(OUT + ".md", "w").write("\n".join(L) + "\n")
    json.dump({n: {"cells": {k: {"kept": c["selection"]["kept"], "launched": c["selection"]["launched"],
                                 **{m: c["deployed"]["incl"][m] for m in METRICS}} for k, c in s["cells"].items()},
                   "steps": {mk: {lab: {m: st["incl"][m] for m in METRICS} for lab, st in d.items()} for mk, d in s["steps"].items()}}
               for n, s in S.items() if s}, open(OUT + ".json", "w"))
    print(f"-> {OUT}.md")


if __name__ == "__main__":
    main()
