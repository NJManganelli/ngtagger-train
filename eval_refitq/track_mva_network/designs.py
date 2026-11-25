"""The table of complete designs and the placements of the start-radius MVA (physicist, 2026-11-22).

  python designs.py --scen AAAA -> OUT/designs_<scen>.json, OUT/designs_<scen>.md
Placements of the start-radius MVA (the d0 pair is an input in every form):
  (a) an output of a shared network (all-in-one: ..._d0late_hall_r2; six-output: ..._hd0+z0+tanl+rinv+phi+start_kd*c_r2);
  (b) its own network (AAAA_startnet_<H1>x<H2>x<K>_r2);
  (c) trees on the common list + the pair (the other agent's start_finald0_alpha_beta_<scen>; and start_finald0abs: |d0|
      beside the d0 variance), re-predicted here as a check.
Each against its present trees with paired errors: start_finald0 (the common list + the pair) and start_present (the
former private inputs). Designs (the clean MVA = the present clean trees, so its displaced-track check is unchanged):
  all trees / all in one network / five-output network + clean tree + start tree / five-output network + clean tree +
  start network / six-output network + clean tree.
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

import cost as CO
import encoders as EN
import evalcore as EC
import evaluate as EV
import snet
from report import HN, ve

STAGES = ("float", "qat8", "qat6")
SIZES = (1500, 3000, 6000, 12000)
STARTNETS = ("4x4x4", "8x8x6", "12x12x8", "26x16x12")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    s = a.scen
    import xgboost as xgb
    C_, J, SR, SRS, D = snet.tree_modules()
    E = EC.Eval(s, snet.load_cache(s))
    T = E.T
    R = json.load(open(snet.OUT / f"eval_{s}.json"))
    C = R["configs"]
    cache = {}
    Tm = EV.tree_metrics(E, s, "alpha_beta", cache)
    Pm = EV.present_metrics(E, s, cache)
    out = {"start_trees": {}, "start_nets": {}, "designs": [], "five_vs_six": {}}
    # (c) the start-radius trees with the pair
    ST = {}
    for m, extra in (("start_finald0_alpha_beta", ["x_absd0", "x_sig"]), ("start_finald0abs_alpha_beta", ["x_absd0"])):
        d = snet.TREES / "start_models" / f"{m}_{s}"
        if not (d / "record.json").exists():
            continue
        S, S1 = np.load(d / f"test_{s}_alpha_beta_cumulative_S.npy"), np.load(d / f"test_{s}_alpha_beta_cumulative_S1.npy")
        b = xgb.Booster()
        b.load_model(str(d / "booster_cumulative.json"))

        class Inp:
            track = np.column_stack([T["X_alpha_beta"]] + [T[k] for k in extra]).astype(np.float32)
            slots, radii = None, T["x_radii"]
            threshold_X = SRS.Inputs.threshold_X
        Sn, S1n = SRS.cum_predict(b, T, Inp(), E.s_te)
        M = E.start_metrics(S, S1)
        ST[m] = M
        rec = json.load(open(d / "record.json"))
        out["start_trees"][m] = {"repredicted_max_abs_diff": float(np.nanmax(np.abs(Sn.astype(np.float32) - S))),
                                 "loss": EC.val_err(M["loss"]), "comparators": rec["forms"]["cumulative"]["nodes"]["split_nodes"],
                                 "minus_present_inputs": EC.val_err(Pm["loss"] - M["loss"])}
        snet.log(m, out["start_trees"][m])
    STd = ST.get("start_finald0_alpha_beta")

    def start_cmp(M):
        o = {"vs_present_inputs": EC.val_err(Pm["loss"] - M["loss"])}
        if STd is not None:
            o["vs_start_trees_pair"] = EC.val_err(STd["loss"] - M["loss"])
        return o

    def preds(cfg, st):
        return EV.net_split(E, np.load(snet.MODELS / C[cfg]["stages"][st]["best_trial"] / "preds.npz"), st)

    rec0 = json.load(open(snet.MODELS / f"{s}_alpha_beta_sets_s3000_d0none_hall_r2_seed1" / "record.json"))
    nin, nbin = len(rec0["inputs"]), int(rec0["n_binary_inputs"])
    nlog = sum(EN.kind_of(n) != "lin" for n in rec0["inputs"])
    # (b) the start-radius networks
    SN = {}
    for k in STARTNETS:
        cfg = f"{s}_startnet_{k}_r2"
        if cfg not in C:
            continue
        H1, H2, K = (int(x) for x in k.split("x"))
        for st in STAGES:
            if st not in C[cfg]["stages"]:
                continue
            M = E.start_metrics(*(lambda p: (p["S"], p["S1"]))(preds(cfg, st)))
            SN[(k, st)] = M
            co = CO.cost(None, 8 if st == "float" else int(st[-1]), nin, nbin, nlog, n_q=0, d0=True, trunk=(H1, H2), K=K)
            out["start_nets"][f"{k}|{st}"] = {"mults": C[cfg]["mults"], "loss": EC.val_err(M["loss"]), **start_cmp(M),
                                              "dsp": co["dsp"], "lut": co["lut_A"], "clocks": co["clocks_A"]}
    # five-output vs six-output (the effect of the start-radius output in the joint training)
    for size in SIZES:
        for kd in ("0", "0.5"):
            c5 = f"{s}_alpha_beta_sets_s{size}_d0none_hd0+z0+tanl+rinv+phi_kd{kd}c_r2"
            c6 = f"{s}_alpha_beta_sets_s{size}_d0late_hd0+z0+tanl+rinv+phi+start_kd{kd}c_r2"
            for st in STAGES:
                if c5 in C and c6 in C and st in C[c5]["stages"] and st in C[c6]["stages"]:
                    M5, M6 = EV.full(E, preds(c5, st), []), EV.full(E, preds(c6, st), [])
                    d = EV.compare(M5, M6, [])
                    out["five_vs_six"][f"{size}|{kd}|{st}"] = {w: {h: d[w][f"{h}/info"] for h in ("d0", "z0", "tanl", "rinv", "phi")} for w in snet.WINDOWS}
    # designs
    tree_F = {wn: np.load(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"test_{s}_alpha_beta_{wn}.npy").astype(np.float64) for wn in snet.WINDOWS}
    tr_comp = {wn: json.load(open(snet.TREES / "models" / f"final_alpha_beta_{s}" / "record.json"))["windows"][wn]["nodes"]["split_nodes"] for wn in snet.WINDOWS}
    crec = json.load(open(snet.OUT / f"combined_{s}.json"))["clean_trees"]["present"]
    clean_comp = sum(crec["comparators"].values())
    st_comp = out["start_trees"].get("start_finald0_alpha_beta", {}).get("comparators", 2225)
    tree_clk = lambda depth, n: depth + math.ceil(math.log2(n)) + 2          # noqa: E731

    def design(name, Fs, start_M, dsp, lut, clocks):
        F6 = {}
        for wn in snet.WINDOWS:
            F6[wn] = Fs[wn].copy()
            F6[wn][:, 0] = tree_F[wn][:, 0] if name != "all in one network" else Fs[wn][:, 0]
        M = {wn: E.six_metrics(wn, F6[wn]) for wn in snet.WINDOWS}
        M["start"] = start_M
        mt = EV.compare(Tm, M, [])
        sc = start_cmp(start_M)
        sg = {"loss_gain": sc.get("vs_start_trees_pair", sc["vs_present_inputs"])}
        e = {"design": name, "minus_trees": mt, "start": sc, "verdict": EV.verdict(dict(mt, start=sg)), "dsp": dsp,
             "lut": lut, "clocks": clocks,
             "displaced_check": {f"{w}|{b}": EC.val_err(M[w][f"clean/eff10_d0_{b}"] - Tm[w][f"clean/eff10_d0_{b}"])
                                 for w in snet.WINDOWS for b in ("0.01_0.1", "0.1_inf")}}
        return e

    lut_trees6 = 12 * sum(tr_comp.values())
    out["designs"].append({"design": "all trees", "dsp": 0, "lut": lut_trees6 + 12 * st_comp,
                           "comparators": sum(tr_comp.values()) + st_comp, "clocks": max(tree_clk(3, 100), tree_clk(4, 150))})
    for size in SIZES:
        for st in ("qat8", "float", "qat6"):
            bits = 8 if st == "float" else int(st[-1])
            tag = f"{size}|{st}"
            c1 = f"{s}_alpha_beta_sets_s{size}_d0late_hall_r2"
            if c1 in C and st in C[c1]["stages"]:
                Fs = preds(c1, st)
                co = CO.cost(size, bits, nin, nbin, nlog, n_q=12, d0=True)
                e = design("all in one network", Fs, E.start_metrics(Fs["S"], Fs["S1"]), co["dsp"], co["lut_A"], co["clocks_A"])
                e.update(size=size, stage=st, mults=C[c1]["mults"])
                out["designs"].append(e)
            for kd in ("0", "0.5"):
                c5 = f"{s}_alpha_beta_sets_s{size}_d0none_hd0+z0+tanl+rinv+phi_kd{kd}c_r2"
                if c5 in C and st in C[c5]["stages"]:
                    Fs = preds(c5, st)
                    co5 = CO.cost(size, bits, nin, nbin, nlog, n_q=10, start=False)
                    if STd is not None:
                        e = design("five-output network + clean tree + start tree", Fs, STd, co5["dsp"],
                                   co5["lut_A"] + 12 * (clean_comp + st_comp), [max(x, tree_clk(4, 150)) for x in co5["clocks_A"]])
                        e.update(size=size, stage=st, teacher_share=kd, mults=C[c5]["mults"])
                        out["designs"].append(e)
                    for k in STARTNETS:
                        if (k, st) in SN:
                            sn = out["start_nets"][f"{k}|{st}"]
                            e = design("five-output network + clean tree + start network", Fs, SN[(k, st)], co5["dsp"] + sn["dsp"],
                                       co5["lut_A"] + sn["lut"] + 12 * clean_comp, [max(x, y) for x, y in zip(co5["clocks_A"], sn["clocks"])])
                            e.update(size=size, stage=st, teacher_share=kd, start_net=k, mults=C[c5]["mults"]["dense"] + sn["mults"]["dense"])
                            out["designs"].append(e)
                c6 = f"{s}_alpha_beta_sets_s{size}_d0late_hd0+z0+tanl+rinv+phi+start_kd{kd}c_r2"
                for kd6 in ((kd,) if kd == "0" else ("0.5", "1")):
                    c6 = f"{s}_alpha_beta_sets_s{size}_d0late_hd0+z0+tanl+rinv+phi+start_kd{kd6}c_r2"
                    if c6 in C and st in C[c6]["stages"]:
                        Fs = preds(c6, st)
                        co6 = CO.cost(size, bits, nin, nbin, nlog, n_q=10, d0=True)
                        e = design("six-output network + clean tree", Fs, E.start_metrics(Fs["S"], Fs["S1"]), co6["dsp"],
                                   co6["lut_A"] + 12 * clean_comp, co6["clocks_A"])
                        e.update(size=size, stage=st, teacher_share=kd6, mults=C[c6]["mults"])
                        out["designs"].append(e)
    json.dump(out, open(snet.OUT / f"designs_{s}.json", "w"), indent=1)
    # markdown
    L = ["**Start-radius MVA, placement by placement: test-loss gain against its trees on the common list + the d0 pair "
         "(and against its trees with the former inputs)** (positive: better; paired)", "",
         "| placement | size | format | loss | vs trees, common list + pair | vs trees, former inputs | DSPs | LUTs | clocks |", "|---|---|---|---|---|---|---|---|---|"]
    for m, e in out["start_trees"].items():
        L.append(f"| trees ({m.replace('start_', '').replace('_alpha_beta', '')}) | {e['comparators']:,} comparators | - | {e['loss'][0]:.4f} | "
                 f"{'0 (itself)' if m == 'start_finald0_alpha_beta' else ve(EC.val_err(STd['loss'] - ST[m]['loss']), 4)} | {ve(e['minus_present_inputs'], 4)} | 0 | "
                 f"{12 * e['comparators']:,} | {tree_clk(4, 150)} |")
    for key, e in out["start_nets"].items():
        k, st = key.split("|")
        L.append(f"| own network {k} | {e['mults']['dense']:,} | {st} | {e['loss'][0]:.4f} | {ve(e.get('vs_start_trees_pair', (0, 0)), 4)} | "
                 f"{ve(e['vs_present_inputs'], 4)} | {e['dsp']:,} | {e['lut']:,} | {e['clocks'][0]}-{e['clocks'][1]} |")
    L += ["", "**Five resolution outputs: with the start-radius output in the joint training minus without it** (information, paired)", "",
          "| size | teacher share | format | " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in ("d0", "z0", "tanl", "rinv", "phi")) + " |",
          "|" + "---|" * 13]
    for key, d in out["five_vs_six"].items():
        size, kd, st = key.split("|")
        L.append(f"| {size} | {kd} | {st} | " + " | ".join(ve(d[w][h]) for w in snet.WINDOWS for h in ("d0", "z0", "tanl", "rinv", "phi")) + " |")
    L += ["", "**Complete designs against the seven present tree models** (verdict over the 13 comparisons; the start-radius "
          "against its trees on the common list + the pair; clean displaced-track check: efficiency difference for "
          "clean tracks of particles at 0.01-0.1 cm, prompt window)", "",
          "| design | size | format | teacher share | multiplications | verdict | clean check, prompt 0.01-0.1 cm | DSPs | LUTs | clocks |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for e in out["designs"]:
        if e["design"] == "all trees":
            L.append(f"| all trees | {e['comparators']:,} comparators | - | - | 0 | (reference) | 0 | 0 | {e['lut']:,} | {e['clocks']} |")
            continue
        v = e["verdict"]
        ver = ("not worse" if v["not_worse"] else "worse: " + ", ".join(v["worse"])) + (("; better: " + ", ".join(v["better"])) if v["better"] else "")
        mult = e["mults"]["dense"] if isinstance(e["mults"], dict) else e["mults"]
        L.append(f"| {e['design']}{(' (' + e['start_net'] + ')') if 'start_net' in e else ''} | {e['size']:,} | {e['stage']} | {e.get('teacher_share', '-')} | "
                 f"{mult:,} | {ver} | {ve(e['displaced_check']['prompt|0.01_0.1'])} | {e['dsp']:,} | {e['lut']:,} | {e['clocks'][0]}-{e['clocks'][1]} |")
    (snet.OUT / f"designs_{s}.md").write_text("\n".join(L) + "\n")
    snet.log("written", snet.OUT / f"designs_{s}.md")


if __name__ == "__main__":
    main()
