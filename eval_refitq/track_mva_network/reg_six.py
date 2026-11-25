"""The six existing outputs of the jointly trained extension (reg_joint.py) on the study's existing comparisons: the 13
comparisons against the seven present tree models (scenario_eval.py's, unchanged), and the same 13 paired against the
ruled six-output network (its trial of the pre-declared rule per format).

  python -B reg_six.py -> OUTR/six_check.json, OUTR/six_check.md
Clean MVA: the present clean trees (100 x 3), as in the ruled design (the network has no clean output). Start-radius
reference: its trees on the common list + the pair (start_finald0_alpha_beta_AAAA).
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np

import evalcore as EC
import evaluate as EV
import reg_data as RD
import reg_eval as RE
import snet
from netfeatures import choose as choose_ruled

RULED = "AAAA_alpha_beta_sets_s1500_d0latevar_hd0+z0+tanl+rinv+phi+start_kd0.5c_r2"
HN = {"clean": "clean", "d0": "d0", "z0": "z0", "tanl": "tanL", "rinv": "1/R", "phi": "φ"}
SN = {"float": "float", "qat8": "8 bits"}


def metrics(E, Fs, tree_clean):
    M = {}
    for wn in snet.WINDOWS:
        F = Fs[wn].copy()
        F[:, 0] = tree_clean[wn]
        M[wn] = E.six_metrics(wn, F)
    M["start"] = E.start_metrics(Fs["S"], Fs["S1"])
    return M


def main():
    s = "AAAA"
    E = EC.Eval(s)
    cache = {}
    Tm = EV.tree_metrics(E, s, "alpha_beta", cache)
    d = snet.TREES / "start_models" / f"start_finald0_alpha_beta_{s}"
    Mst = E.start_metrics(np.load(d / f"test_{s}_alpha_beta_cumulative_S.npy"), np.load(d / f"test_{s}_alpha_beta_cumulative_S1.npy"))
    tree_F = {wn: np.load(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"test_{s}_alpha_beta_{wn}.npy").astype(np.float64)
              for wn in snet.WINDOWS}
    tree_clean = {wn: tree_F[wn][:, 0] for wn in snet.WINDOWS}
    Tm = dict(Tm, start=Mst)
    ve = lambda x, dd=3: f"{x[0]:+.{dd}f} ± {x[1]:.{dd}f}" + (" *" if abs(x[0]) > 2 * x[1] else "")   # noqa: E731
    cfgs = sorted({os.path.basename(r).rsplit("_seed", 1)[0] for r in glob.glob(os.path.join(RD.OUTR, "models", "kalman_joint_*_A_seed*"))
                   if not r.endswith("_dry")})
    out = {"rows": []}
    L = ["Network minus the seven present tree models (top line per format) and minus the ruled six-output network (second "
         "line), information per MVA and window (nats per track); start-radius: test-loss gain (positive = better); "
         "`*` beyond 2 paired errors. The clean MVA is the present trees in every column, so its difference is 0.", "",
         "| network | format | against | " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in snet.HEADS if h != "clean")
         + " | start-radius | verdict (13) |", "|" + "---|" * 15]
    ruled = {}
    for st in ("float", "qat8"):
        run, vals, keep = choose_ruled(RULED, st)
        P = np.load(run / "preds.npz")
        ruled[st] = (run.name, metrics(E, EV.net_split(E, P, st), tree_clean))
    for cfg in cfgs:
        runs = RE.runs_of(cfg)
        for st in ("float", "qat8"):
            run, rec, vals, keep = RE.choose(runs, st, RE.THR["joint"])
            P = np.load(os.path.join(run, "preds.npz"))
            M = metrics(E, EV.net_split(E, P, st), tree_clean)
            row = {"config": cfg, "stage": st, "trial": os.path.basename(run), "trial_vals": vals, "kept": keep, "mults": rec["mults"],
                   "mults_regression_output": rec["mults_regression_output"], "ruled_trial": ruled[st][0]}
            for lab, ref in (("trees", Tm), ("ruled network", ruled[st][1])):
                mt = EV.compare(ref, M, [])
                v = EV.verdict(mt)
                row[f"minus {lab}"] = {"cmp": mt, "verdict": v}
                ver = ("not worse" if v["not_worse"] else "worse: " + ", ".join(v["worse"])) + (("; better: " + ", ".join(v["better"])) if v["better"] else "")
                L.append(f"| {cfg} ({rec['mults']['dense']:,} multiplications) | {SN[st]} | {lab} | "
                         + " | ".join(ve(mt[w][f"{h}/info"]) for w in snet.WINDOWS for h in snet.HEADS if h != "clean")
                         + f" | {ve(mt['start']['loss_gain'], 4)} | {ver} |")
            out["rows"].append(row)
            snet.log(cfg, st, row["minus trees"]["verdict"], row["minus ruled network"]["verdict"])
    for st in ("float", "qat8"):
        mt = EV.compare(Tm, ruled[st][1], [])
        v = EV.verdict(mt)
        ver = ("not worse" if v["not_worse"] else "worse: " + ", ".join(v["worse"])) + (("; better: " + ", ".join(v["better"])) if v["better"] else "")
        L.append(f"| the ruled network (reference; {ruled[st][0].rsplit('_', 1)[1]}) | {SN[st]} | trees | "
                 + " | ".join(ve(mt[w][f"{h}/info"]) for w in snet.WINDOWS for h in snet.HEADS if h != "clean")
                 + f" | {ve(mt['start']['loss_gain'], 4)} | {ver} |")
    json.dump(out, open(os.path.join(RD.OUTR, "six_check.json"), "w"), indent=1, default=float)
    open(os.path.join(RD.OUTR, "six_check.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
