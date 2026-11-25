"""Proof of concept (b) results: b efficiency at 10 % light-quark fake rate (discriminant p_b / (p_b + p_light)) for every
jet input set in BIG/jetpreds, with paired event-bootstrap errors (the same event replicates for every set; jets of
different candidate scenarios are different objects in the same events). -> out/poc_jets.json, out/poc_jets_tables.md"""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np
from sklearn.metrics import roc_auc_score, roc_curve

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

B = 200


def eff10(y, s, w=None):
    fpr, tpr, _ = roc_curve(y, s, sample_weight=w)
    return float(np.interp(0.1, fpr, tpr))


def main():
    sets = {}
    for f in sorted(glob.glob(os.path.join(C.BIG, "jetpreds", "*.npz"))):
        tag = os.path.basename(f)[:-4]
        d = np.load(f)
        lab, sc = d["label"], d["scores"]
        m = (lab == 0) | (lab == 2)
        disc = sc[m, 0] / (sc[m, 0] + sc[m, 2] + 1e-9)
        # event key from (run, lumi, event)
        meta = d["meta"][m]
        sets[tag] = {"y": lab[m] == 0, "s": disc, "key": [tuple(r) for r in meta[:, :3].astype(np.int64).tolist()],
                     "n_b": int((lab == 0).sum()), "n_light": int((lab == 2).sum())}
    keys = sorted(set().union(*[set(v["key"]) for v in sets.values()]))
    kid = {k: i for i, k in enumerate(keys)}
    for v in sets.values():
        v["ev"] = np.array([kid[k] for k in v["key"]])
    rng = np.random.default_rng(1)
    reps = [np.bincount(rng.integers(0, len(keys), len(keys)), minlength=len(keys)) for _ in range(B)]
    R = {}
    for tag, v in sets.items():
        e = eff10(v["y"], v["s"])
        boots = np.array([eff10(v["y"], v["s"], w[v["ev"]]) for w in reps])
        R[tag] = {"eff10": e, "auc": float(roc_auc_score(v["y"], v["s"])), "sd": float(boots.std()), "boots": boots,
                  "n_b": v["n_b"], "n_light": v["n_light"]}
    pairs = []
    for a, b in [("IIII__none", "IIII__floor_AAAA"), ("IIII__none", "IIII__fc_AAAA"), ("IIII__floor_AAAA", "IIII__fc_AAAA"),
                 ("IIII__floor_AAAA", "IIII__fc_AAAI"), ("IIII__floor_AAAA", "IIII__fc_IAAA"),
                 ("AAAA__none", "IIII__fc_AAAA"), ("AAAI__none", "IIII__fc_AAAI"), ("IAAA__none", "IIII__fc_IAAA"),
                 ("AAAA__refit_AAAA", "IIII__fc_AAAA"), ("AAAI__refit_AAAI", "IIII__fc_AAAI"),
                 ("IAAA__refit_IAAA", "IIII__fc_IAAA"), ("AAAA__none", "AAAA__refit_AAAA"),
                 ("AAAA__refit_AAAA", "AAAA__fcref_AAAA"), ("IIII__none", "AAAA__none"),
                 ("IIII__refit_AAAA", "IIII__fc_AAAA"), ("IIII__refit_AAAI", "IIII__fc_AAAI"),
                 ("IIII__refit_IAAA", "IIII__fc_IAAA"), ("IIII__floor_AAAA", "IIII__refit_AAAA"),
                 ("IIII__fc_AAAA", "IIII__fcnoang_AAAA"),
                 ("IIII__fc_AAAA", "IIII__smallC_AAAA"), ("IIII__fc_AAAA", "IIII__smallCe_AAAA"),
                 ("IIII__fc_AAAA", "IIII__smallBm_AAAA"), ("AAAA__refit_AAAA", "IIII__smallCe_AAAA"),
                 ("AAAA__refit_AAAA", "IIII__smallBm_AAAA"), ("IIII__fc_AAAI", "IIII__smallCe_AAAI"),
                 ("IIII__fc_IAAA", "IIII__smallCe_IAAA"), ("AAAI__refit_AAAI", "IIII__smallCe_AAAI"),
                 ("IAAA__refit_IAAA", "IIII__smallCe_IAAA")] + [
                 # fisherTracks retraining (2026-11-21): old (vertex from the AAAA files, all tracks) against new (OT-only
                 # vertex, z0 window; tracks outside carry OT values and a flag), and new against the IIII jets alone
                 p for old, new in (("floor", "floorWbest"), ("refit", "refitWbest"), ("fc", "fcWbest"),
                                    ("smallBm", "smallBmW"), ("smallCe", "smallCeW"), ("smallC", "smallCW"))
                 for p in ((f"IIII__{old}_AAAA", f"IIII__{new}_AAAA__otv"), ("IIII__none", f"IIII__{new}_AAAA__otv"),
                           ("AAAA__refit_AAAA", f"IIII__{new}_AAAA__otv"))] + [
                 # equal trial count: the first trial (seed 0) of the new per-track networks against the old single trial
                 (f"IIII__{old}_AAAA", f"IIII__{new}s0_AAAA__otv") for old, new in (("floor", "floorW"), ("refit", "refitW"),
                                                                                    ("fc", "fcW"))] + [
                 # equal optimizer steps (96 epochs inside the window), first trial, against the old single trial
                 ("IIII__fc_AAAA", "IIII__fcWep96_AAAA__otv"), ("IIII__fcWs0_AAAA__otv", "IIII__fcWep96_AAAA__otv"),
                 ("AAAA__refit_AAAA", "IIII__fcWep96_AAAA__otv")]:
        if a in R and b in R:
            d = R[b]["boots"] - R[a]["boots"]
            pairs.append((a, b, R[b]["eff10"] - R[a]["eff10"], float(d.std())))
    out = {k: {kk: vv for kk, vv in v.items() if kk != "boots"} for k, v in R.items()}
    out["pairs"] = [{"a": a, "b": b, "diff": d, "sd": s} for a, b, d, s in pairs]
    name = sys.argv[1] if len(sys.argv) > 1 else "poc_jets"
    json.dump(out, open(os.path.join(C.OUT, f"{name}.json"), "w"), indent=1)
    L = ["| jet input set | b efficiency at 10 % light-quark fake rate | AUC (b vs light quark) | b / light-quark jets |",
         "|---|---|---|---|"]
    for k, v in R.items():
        L.append(f"| {k} | {v['eff10']:.3f} ± {v['sd']:.3f} | {v['auc']:.3f} | {v['n_b']} / {v['n_light']} |")
    L.append("\nPaired differences (second minus first, same event replicates):\n")
    for a, b, d, s in pairs:
        L.append(f"- {b} − {a}: {d:+.3f} ± {s:.3f}")
    open(os.path.join(C.OUT, f"{name}_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
