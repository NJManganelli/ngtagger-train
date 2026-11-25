"""A network ensemble as the distillation teacher: the float networks of the given runs on every track, averaged.

  python nnteacher.py --scen AAAA --runs NAME_seed1,NAME_seed2,... --out AAAA_nnT256 -> OUT/cache/<out>.npz
Same format as teacher.py (F: the six margins of each track's own window, S: P(r > R) at its thresholds, S1: at the first
crossing). Averaging: P(clean) averaged (F[:, 0] = its logit), sigma^2 averaged for the widths (F = log of its square
root), the start-radius probabilities averaged. Also writes the ensemble's test predictions (<out>_test.npz, the
preds.npz layout of a float stage) so evaluate.py-style comparisons can score the teacher itself.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import torch

import qmodel as QM
import snet
import importlib.util

# this folder's train.py, not the tree study's src/train.py (snet puts that folder first on sys.path)
_spec = importlib.util.spec_from_file_location("snet_train", snet.CODE / "train.py")
TR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TR)


def build(rec, d):
    a = rec["args"]
    heads = set(rec["heads"])
    six = set(TR.SIX) & heads
    n_q = 0 if not six else (12 if a["form"] == "sets" else 6)
    skip_idx = [j for j, n in enumerate(d["names"]) if n.startswith(("final_var_", "sig_kf_"))] if a.get("skip") == "var" else None
    m = QM.SharedNet(rec["n_in"], tuple(rec["trunk"]), n_q, rec["start_hidden"] if "start" in heads else None,
                     n_d0=2 if a["d0"] != "none" else 0, skip_idx=skip_idx, clean_hidden=a.get("clean_hidden", 0))
    m.detach_start = a.get("start_detach", False)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    runs = a.runs.split(",")
    recs = [json.load(open(snet.MODELS / r / "record.json")) for r in runs]
    a0 = recs[0]["args"]
    for r in recs:
        assert (r["args"]["variant"], r["args"]["d0"], r["args"]["form"]) == (a0["variant"], a0["d0"], a0["form"]), r["name"]
    d = TR.prepare(a.scen, a0["variant"], a0["d0"])           # truth targets; no augmentation at prediction
    idx = np.arange(len(d["X"]))
    P_clean, S2, S, S1 = 0.0, 0.0, 0.0, 0.0
    for r in recs:
        m = build(r, d)
        m.load_state_dict(torch.load(snet.MODELS / r["name"] / "state_float.pt"))
        p = TR.predict(m, d, idx, a0["form"], d["base"])
        P_clean = P_clean + 1 / (1 + np.exp(-p["F6"][:, 0].astype(np.float64)))
        S2 = S2 + np.exp(2 * p["F6"][:, 1:].astype(np.float64))
        S = S + p["S"].astype(np.float64)
        S1 = S1 + p["S1"].astype(np.float64)
        snet.log("teacher member", r["name"], "float val", r["stages"]["float"]["val"])
    n = len(recs)
    P_clean, S2, S, S1 = P_clean / n, S2 / n, S / n, S1 / n
    P_clean = np.clip(P_clean, 1e-7, 1 - 1e-7)
    F = np.column_stack([np.log(P_clean / (1 - P_clean)), 0.5 * np.log(S2)]).astype(np.float32)
    p = snet.CACHE / f"{a.out}.npz"
    np.savez_compressed(str(p) + ".tmp.npz", F=F, S=S.astype(np.float32), S1=S1.astype(np.float32), runs=np.array(runs))
    os.replace(str(p) + ".tmp.npz", p)
    va = d["va"]
    vm = TR.val_metrics(d, {"F6": F[va].astype(np.float64), "S": S[va]})
    members = [r["stages"]["float"].get("val_metrics") for r in recs]
    json.dump({"runs": runs, "ensemble_val_metrics": vm, "member_val_metrics": members},
              open(snet.CACHE / f"{a.out}_val.json", "w"), indent=1)
    snet.log("ensemble validation information (prompt, displaced) and start loss:", vm)
    te = d["te"]
    np.savez_compressed(snet.CACHE / f"{a.out}_test.npz", te=te, float_F6=F[te], float_S=S[te].astype(np.float32),
                        float_S1=S1[te].astype(np.float32))
    snet.log("written", p, "members", n)


if __name__ == "__main__":
    main()
