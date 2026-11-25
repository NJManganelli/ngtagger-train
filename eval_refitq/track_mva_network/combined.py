"""The combined design: a shared network with six outputs (five resolution MVAs + the start-radius MVA with the d0 pair
late), trained with knowledge distillation, plus the clean MVA as small trees; against the seven present tree models.

  python combined.py --scen AAAA -> OUT/combined_<scen>.json
- Small clean trees (cleantrees.py), per shape: clean minus the present clean MVA (paired): information, AUC,
  efficiency at the 10 % working point, the displaced-track check by the particle's |d0|; comparators.
- Per distilled configuration (size, teacher share) and number format, its chosen trial (evaluate.py's rule) with the
  clean output from each small-tree shape: the 13 comparisons against the present trees (the start-radius output
  against its trees with the former inputs, which include the d0 pair: the ruling's baseline; and against the
  common-list start-radius trees).
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

import cost as CO
import evalcore as EC
import evaluate as EV
import snet

STAGES = ("float", "qat8", "qat6")
KEYS = ["clean/info", "clean/auc", "clean/eff_at_10pct_fake", "clean/eff10_d0_0.0_0.01", "clean/eff10_d0_0.01_0.1",
        "clean/eff10_d0_0.1_inf"]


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
    Pm = EV.present_metrics(E, s, cache)
    crec = json.load(open(snet.OUT / f"cleantrees_{s}" / "record.json"))
    pe = snet.OUT / f"cleantrees_{s}_eta" / "record.json"
    if pe.exists():                       # the smaller shapes with the learning rate scaled up (0.1 x 100 / trees)
        for k, v in json.load(open(pe))["shapes"].items():
            crec["shapes"][k + "_eta"] = v
    tree_F = {wn: np.load(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"test_{s}_alpha_beta_{wn}.npy").astype(np.float64)
              for wn in snet.WINDOWS}
    out = {"clean_trees": {}, "combined": {}}
    clean_F = {}
    # the present clean MVA itself (the clean output of the stored final-list trees): the combined design with it keeps
    # the clean MVA, its inputs and its displaced-track check identical by construction
    import xgboost as xgb
    import re
    C_, J, SR, SRS, D = snet.tree_modules()
    pres = {"comparators": {}, "trees": {}}
    for wn in snet.WINDOWS:
        b = xgb.Booster()
        b.load_model(str(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"booster_{wn}.json"))
        d_ = J.split_booster(b, 0).get_dump(dump_format="text")
        pres["comparators"][wn] = int(sum(len(re.findall(r"\[f\d+<", x)) for x in d_))
        pres["trees"][wn] = len(d_)
    clean_F["present"] = {wn: tree_F[wn][:, 0].copy() for wn in snet.WINDOWS}
    crec["shapes"] = {"present": {wn: {"comparators": pres["comparators"][wn], "trees": pres["trees"][wn]} for wn in snet.WINDOWS},
                      **crec["shapes"]}
    # class balance of the clean label per window (training tracks)
    y, _, _, W, P = SR.scenario_problem(E.T)
    tr = ~E.T["_test"] & ~E.T["_val"]
    out["clean_fraction_training"] = {wn: float(y[W[wn] & tr].mean()) for wn in snet.WINDOWS}
    for shape, e in crec["shapes"].items():
        if shape == "present":
            Fc = clean_F["present"]
        else:
            base = shape[:-4] if shape.endswith("_eta") else shape
            dd = f"cleantrees_{s}_eta" if shape.endswith("_eta") else f"cleantrees_{s}"
            Fc = {wn: np.load(snet.OUT / dd / f"test_{base}_{wn}.npy").astype(np.float64) for wn in snet.WINDOWS}
        clean_F[shape] = Fc
        d = {"comparators": {wn: e[wn]["comparators"] for wn in snet.WINDOWS}, "trees": {wn: e[wn]["trees"] for wn in snet.WINDOWS}}
        for wn in snet.WINDOWS:
            F = tree_F[wn].copy()
            F[:, 0] = Fc[wn]
            M = E.six_metrics(wn, F)
            d[wn] = EC.diff(Tm[wn], M, KEYS)
            d[wn]["abs"] = {k: EC.val_err(M[k]) for k in KEYS}
        rounds, depth = (100, 3) if shape == "present" else (int(shape.split("_")[0][1:]), int(shape.split("_")[1][1:].replace("_eta", "")))
        d["luts_at_12"] = 12 * sum(d["comparators"].values())
        d["clocks"] = depth + math.ceil(math.log2(rounds)) + 2
        d["matches_present"] = all(abs(d[wn][k][0]) <= 2 * d[wn][k][1] or d[wn][k][0] > 0 for wn in snet.WINDOWS
                                   for k in ("clean/info", "clean/auc", "clean/eff_at_10pct_fake"))
        out["clean_trees"][shape] = d
        snet.log("clean trees", shape, "matches the present clean MVA:", d["matches_present"], d["comparators"])
    names = [c for c in C if "_kd" in c and c.startswith(f"{s}_alpha_beta_sets_")]
    rec0 = json.load(open(snet.MODELS / "AAAA_alpha_beta_sets_s3000_d0none_hall_r2_seed1" / "record.json"))
    import encoders as EN
    n_log = sum(EN.kind_of(n) != "lin" for n in rec0["inputs"])
    for cfg in sorted(names):
        for st in STAGES:
            e = C[cfg]["stages"].get(st)
            if not e:
                continue
            P = np.load(snet.MODELS / e["best_trial"] / "preds.npz")
            Fs = EV.net_split(E, P, st)
            for shape in clean_F:
                if shape not in clean_F:
                    continue
                Fh = dict(Fs)
                for wn in snet.WINDOWS:
                    Fh[wn] = Fs[wn].copy()
                    Fh[wn][:, 0] = clean_F[shape][wn]
                M = EV.full(E, Fh, ["start"])
                has_start = "start" in M          # the five-output configurations have no start-radius output
                mt = EV.compare(Tm, M, ["start"])
                if has_start:
                    dp = EC.diff(Pm, M["start"])
                    dp["loss_gain"] = (-dp["loss"][0], dp["loss"][1])
                else:
                    dp = None
                size = C[cfg]["args"]["size"]
                bits = 8 if st == "float" else int(st[-1])
                cn = CO.cost(size, bits, len(rec0["inputs"]), int(rec0["n_binary_inputs"]), n_log, n_q=10,
                             d0=C[cfg]["args"].get("d0", "none") != "none", start=has_start)
                ct = out["clean_trees"][shape]
                out["combined"][f"{cfg}|{st}|{shape}"] = {
                    "mults": C[cfg]["mults"], "has_start": has_start, "minus_trees": mt, "start_minus_present_inputs": dp,
                    "verdict_baseline": EV.verdict(dict(mt, start=dp) if has_start else mt, has_start=has_start),
                    "verdict_common_start_trees": EV.verdict(mt, has_start=has_start),
                    "dsp": cn["dsp"], "lut_network_A": cn["lut_A"], "lut_network_B": cn["lut_B_cascade8"],
                    "clocks_network_A": cn["clocks_A"], "clocks_network_B": cn["clocks_B"],
                    "lut_clean_trees": ct["luts_at_12"], "clocks_clean_trees": ct["clocks"]}
                if shape in ("present", "t25_d3", "t25_d2"):
                    snet.log(cfg, st, shape, out["combined"][f"{cfg}|{st}|{shape}"]["verdict_baseline"])
    # the clean output's loss weight (recipe trials at 3,000 multiplications, one trial each, float; post hoc on test)
    out["clean_weight_trials"] = {}
    for run in ("tune3_AAAA_s3000_w1_seed2", "tune2_AAAA_s3000_seed1", "tune3_AAAA_s3000_wc4_seed1", "tune3_AAAA_s3000_wc4_seed2",
                "tune3_AAAA_s3000_w3_seed1", "tune3_AAAA_s3000_w3_seed2", "tune4_AAAA_s3000_w3_skip_seed1",
                "tune4_AAAA_s3000_w3_skip_seed2", "tune4_AAAA_s3000_cleanonly_seed1"):
        p = snet.MODELS / run / "preds.npz"
        if not p.exists() or s != "AAAA":
            continue
        Fs = EV.net_split(E, np.load(p), "float")
        rr = json.load(open(snet.MODELS / run / "record.json"))
        d = {"head_w": rr["args"].get("head_w", ""), "skip": rr["args"].get("skip", ""), "heads": rr["heads"]}
        for wn in snet.WINDOWS:
            F = tree_F[wn].copy()
            F[:, 0] = Fs[wn][:, 0]
            d[wn] = EC.diff(Tm[wn], E.six_metrics(wn, F), KEYS[:3])
        out["clean_weight_trials"][run] = d
    json.dump(out, open(snet.OUT / f"combined_{s}.json", "w"), indent=1)
    snet.log("written")


if __name__ == "__main__":
    main()
