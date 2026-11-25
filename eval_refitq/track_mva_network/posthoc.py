"""Post-hoc measurements on the chosen networks (no training, no new choice: labelled post hoc in the write-up).

  python posthoc.py --scen AAAA -> OUT/posthoc_<scen>.json

1. Hybrid: the shared network's outputs with the clean MVA taken from a dedicated clean-only network (the separate
   networks of the shared-trunk comparison: 451 or 2,572 multiplications), against the trees.
2. Displaced-track check, corrected for the overall level: per window, (network minus trees) of the clean-output
   efficiency at the 10 % working point for clean tracks of particles at 0.01-0.1 cm (and >= 0.1 cm) MINUS the same for
   particles inside 0.01 cm (paired): a displaced-specific penalty shows as a negative value; a general deficit of the
   clean output does not.
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import evalcore as EC
import evaluate as EV
import snet

SIZES = (1500, 3000, 6000, 12000)
STAGES = ("float", "qat8", "qat6")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    s = a.scen
    E = EC.Eval(s)
    R = json.load(open(snet.OUT / f"eval_{s}.json"))
    C = R["configs"]
    cache = {}
    Tm = EV.tree_metrics(E, s, "alpha_beta", cache)
    out = {"hybrid": {}, "displaced_specific": {}}

    def preds(cfg, st):
        return EV.net_split(E, np.load(snet.MODELS / C[cfg]["stages"][st]["best_trial"] / "preds.npz"), st)

    def dd(MA, MB, wn, b):
        """((B - A) at bin b) - ((B - A) inside 0.01 cm), paired."""
        x = (MB[wn][f"clean/eff10_d0_{b}"] - MA[wn][f"clean/eff10_d0_{b}"]) - \
            (MB[wn]["clean/eff10_d0_0.0_0.01"] - MA[wn]["clean/eff10_d0_0.0_0.01"])
        return EC.val_err(x)

    for size in SIZES:
        cfg = f"{s}_alpha_beta_sets_s{size}_d0none_hall_r2"
        late = f"{s}_alpha_beta_sets_s{size}_d0late_hall_r2"
        six = f"{s}_alpha_beta_sets_s{size}_d0none_hsix_r2"
        for st in STAGES:
            Fs = preds(cfg, st)
            M = EV.full(E, Fs, ["start"])
            e = {}
            for B in ("eq3000", "full3000"):
                cl = f"{s}_sep_{B}_clean_r2"
                if cl not in C:
                    continue
                Fc = preds(cl, st)
                Fh = dict(Fs)
                for wn in snet.WINDOWS:
                    Fh[wn] = Fs[wn].copy()
                    Fh[wn][:, 0] = Fc[wn][:, 0]
                Mh = EV.full(E, Fh, ["start"])
                cmp = EV.compare(Tm, Mh, ["start"])
                e[B] = {"mults": C[cfg]["mults"]["dense"] + C[cl]["mults"]["dense"], "verdict": EV.verdict(cmp),
                        "clean_prompt": cmp["prompt"]["clean/info"], "clean_displaced": cmp["displaced"]["clean/info"],
                        "auc_prompt": cmp["prompt"]["clean/auc"], "eff_prompt": cmp["prompt"]["clean/eff_at_10pct_fake"]}
            out["hybrid"][f"{size}|{st}"] = e
            d = {"net_minus_trees": {f"{wn}|{b}": dd(Tm, M, wn, b) for wn in snet.WINDOWS for b in ("0.01_0.1", "0.1_inf")}}
            if late in C and st in C[late]["stages"]:
                Ml = EV.full(E, preds(late, st), ["start"])
                d["late_minus_none"] = {f"{wn}|{b}": dd(M, Ml, wn, b) for wn in snet.WINDOWS for b in ("0.01_0.1", "0.1_inf")}
                d["late_minus_trees"] = {f"{wn}|{b}": dd(Tm, Ml, wn, b) for wn in snet.WINDOWS for b in ("0.01_0.1", "0.1_inf")}
                for tag, c2 in (("latevar", late.replace("_d0late_", "_d0latevar_")), ("detach", late.replace("_r2", "_det_r2"))):
                    if c2 in C and st in C[c2]["stages"]:
                        M2 = EV.full(E, preds(c2, st), ["start"])
                        d[f"{tag}_minus_trees"] = {f"{wn}|{b}": dd(Tm, M2, wn, b) for wn in snet.WINDOWS for b in ("0.01_0.1", "0.1_inf")}
                        d[f"{tag}_minus_late"] = {f"{wn}|{b}": dd(Ml, M2, wn, b) for wn in snet.WINDOWS for b in ("0.01_0.1", "0.1_inf")}
            if six in C and st in C[six]["stages"]:
                M6 = EV.full(E, preds(six, st), [])
                d["all_minus_six_only"] = {f"{wn}|{b}": dd(M6, M, wn, b) for wn in snet.WINDOWS for b in ("0.01_0.1", "0.1_inf")}
            out["displaced_specific"][f"{size}|{st}"] = d
            snet.log(size, st, {B: v["verdict"] for B, v in e.items()})
    json.dump(out, open(snet.OUT / f"posthoc_{s}.json", "w"), indent=1)
    snet.log("written")


if __name__ == "__main__":
    main()
