"""The ruled design in one detector scenario against that scenario's seven present tree models (13 comparisons).

  python scenario_eval.py --scen IAAA -> OUT/scenario_<scen>.json, OUT/scenario_<scen>.md
Design: the six-output network (five resolution MVAs + start-radius; |d0| beside the d0 variance late; distilled at 0.5
from the trees) at ladder step 1,500, the trial chosen by the pre-declared rule per number format; the clean MVA from
the present clean trees (100 x 3) or the retrained 100 x 4 forest (cleantrees.py --tag big4). Start-radius reference:
start_finald0_alpha_beta_<scen> (its trees on the common list + the pair); also reported against start_present_<scen>.
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import evalcore as EC
import evaluate as EV
import snet
from netfeatures import choose

STAGES = ("float", "qat8", "qat6")
SN = {"float": "float", "qat8": "8 bits", "qat6": "6 bits"}
HN = {"clean": "clean", "d0": "d0", "z0": "z0", "tanl": "tanL", "rinv": "1/R", "phi": "φ"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", required=True)
    ap.add_argument("--size", type=int, default=1500)
    a = ap.parse_args()
    s = a.scen
    E = EC.Eval(s)
    cache = {}
    Tm = EV.tree_metrics(E, s, "alpha_beta", cache)
    Pm = EV.present_metrics(E, s, cache)
    d = snet.TREES / "start_models" / f"start_finald0_alpha_beta_{s}"
    Mst = E.start_metrics(np.load(d / f"test_{s}_alpha_beta_cumulative_S.npy"), np.load(d / f"test_{s}_alpha_beta_cumulative_S1.npy"))
    tree_F = {wn: np.load(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"test_{s}_alpha_beta_{wn}.npy").astype(np.float64)
              for wn in snet.WINDOWS}
    cdir = snet.OUT / f"cleantrees_{s}_big4"
    if not (cdir / "record.json").exists():
        cdir = snet.OUT / f"cleantrees_{s}_big"          # AAAA: the 100 x 4 of the spare-clock scan
    clean = {"present 100 × 3": {wn: tree_F[wn][:, 0] for wn in snet.WINDOWS}}
    if (cdir / "record.json").exists():
        clean["100 × 4"] = {wn: np.load(cdir / f"test_t100_d4_{wn}.npy").astype(np.float64) for wn in snet.WINDOWS}
    cfg = f"{s}_alpha_beta_sets_s{a.size}_d0latevar_hd0+z0+tanl+rinv+phi+start_kd0.5c_r2"
    out = {"scenario": s, "config": cfg, "start_trees_loss": EC.val_err(Mst["loss"]), "start_present_loss": EC.val_err(Pm["loss"]),
           "rows": []}
    L = [f"**{s}** — the ruled design minus the seven present tree models (information per MVA and window; start-radius: "
         f"test-loss gain against its trees on the common list + the pair, loss {Mst['loss'][0]:.4f}; `*` beyond 2 paired errors)", "",
         "| format | clean MVA | " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in snet.HEADS)
         + " | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |",
         "|" + "---|" * 19]
    ve = lambda x, dd=3: f"{x[0]:+.{dd}f} ± {x[1]:.{dd}f}" + (" *" if abs(x[0]) > 2 * x[1] else "")   # noqa: E731
    rec0 = json.load(open(sorted(snet.MODELS.glob(cfg + "_seed*"))[0] / "record.json"))
    out["mults"] = rec0["mults"]
    for st in [x for x in STAGES if x in rec0["stages"]]:
        run, vals, keep = choose(cfg, st)
        P = np.load(run / "preds.npz")
        Fs = EV.net_split(E, P, st)
        Ms = E.start_metrics(Fs["S"], Fs["S1"])
        for cname, cF in clean.items():
            M = {}
            for wn in snet.WINDOWS:
                F = Fs[wn].copy()
                F[:, 0] = cF[wn]
                M[wn] = E.six_metrics(wn, F)
            M["start"] = Ms
            mt = EV.compare(Tm, M, [])
            sg = EC.val_err(Mst["loss"] - Ms["loss"])
            sp = EC.val_err(Pm["loss"] - Ms["loss"])
            v = EV.verdict(dict(mt, start={"loss_gain": sg}))
            chk = {}
            for wn, b in (("prompt", "0.01_0.1"), ("displaced", "0.1_inf")):
                raw = M[wn][f"clean/eff10_d0_{b}"] - Tm[wn][f"clean/eff10_d0_{b}"]
                cor = raw - (M[wn]["clean/eff10_d0_0.0_0.01"] - Tm[wn]["clean/eff10_d0_0.0_0.01"])
                chk[wn] = (EC.val_err(raw), EC.val_err(cor))
            row = {"stage": st, "clean": cname, "trial": run.name, "trial_vals": vals, "kept": keep, "minus_trees": mt,
                   "start_vs_trees_pair": sg, "start_vs_present_inputs": sp, "verdict": v, "clean_check": chk}
            out["rows"].append(row)
            ver = ("not worse" if v["not_worse"] else "worse: " + ", ".join(v["worse"])) + (("; better: " + ", ".join(v["better"])) if v["better"] else "")
            L.append(f"| {SN[st]} | {cname} | " + " | ".join(ve(mt[w][f"{h}/info"]) for w in snet.WINDOWS for h in snet.HEADS)
                     + f" | {ve(sg, 4)} | {ver} | {ve(sp, 4)} | {ve(chk['prompt'][0])} / {ve(chk['prompt'][1])} | "
                     f"{ve(chk['displaced'][0])} / {ve(chk['displaced'][1])} |")
            snet.log(s, st, cname, ver)
    tag = "" if a.size == 1500 else f"_s{a.size}"
    L[0] = L[0].replace(f"**{s}**", f"**{s}**, {rec0['mults']['dense']:,} multiplications per track ({rec0['mults']['dsp']:,} needing a DSP)")
    json.dump(out, open(snet.OUT / f"scenario_{s}{tag}.json", "w"), indent=1)
    (snet.OUT / f"scenario_{s}{tag}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
