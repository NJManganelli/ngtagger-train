"""The ruled six-output network's shared layers on every track (the frozen trunk of the regression's shared form).

  python -B reg_trunk.py --stage float|qat8 -> OUTR/trunk_<stage>.npz (H: the trunk's last hidden layer, run, act_int)
The ruled configuration AAAA_alpha_beta_sets_s1500_d0latevar_hd0+z0+tanl+rinv+phi+start_kd0.5c_r2, the trial of the
pre-declared rule at 8 bits (netfeatures.choose: failed and outlying discarded, the best by the 8-bit validation
objective); --stage float takes the float state of the same trial, so both stages of the head see one trunk.
The model is rebuilt from its saved state and formats (no new calibration) and evaluated exactly (float64); check: its
six outputs on the test tracks equal the run's stored test predictions. Nothing is written into the study's OUT.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import torch

import qmodel as QM
import reg_data as RD
import snet
from netfeatures import NT, TR, choose

RULED = "AAAA_alpha_beta_sets_s1500_d0latevar_hd0+z0+tanl+rinv+phi+start_kd0.5c_r2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="qat8", choices=["float", "qat8"])
    a = ap.parse_args()
    run, vals, keep = choose(RULED, "qat8")                 # the deployed 8-bit trial; its float state for --stage float
    rec = json.load(open(run / "record.json"))
    ra = rec["args"]
    d = TR.prepare("AAAA", ra["variant"], ra["d0"])
    m = NT.build(rec, d)
    m.load_state_dict(torch.load(run / f"state_{a.stage}.pt"))
    act_last = None
    if a.stage != "float":
        ex = json.load(open(run / f"export_{a.stage}.json"))
        m.q, m.in_int = ex["q"], np.asarray(ex["in_int"])
        m.d0_int = None if ex["d0_int"] is None else np.asarray(ex["d0_int"])
        m.act_int = {k: int(v) for k, v in ex["act_int"].items()}
        act_last = m.act_int[f"trunk{len(m.trunk) - 1}"]
    idx = np.arange(len(d["X"]))
    p = TR.predict(m, d, idx, ra["form"], d["base"])
    st = np.load(run / "preds.npz")
    check = float(np.max(np.abs(p["F6"][d["te"]].astype(np.float32) - st[f"{a.stage}_F6"])))
    m = m.double()
    H = []
    with torch.no_grad():
        for i in range(0, len(idx), 20000):
            x = torch.as_tensor(d["X"][idx[i:i + 20000]], dtype=torch.float64)
            if m.q is None:
                h = x
                for Lyr in m.trunk:
                    h = torch.relu(Lyr(h))
            else:
                b = m.q
                fin = b - m.in_int
                h = QM.fq(x, torch.as_tensor(fin, dtype=x.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
                for k, Lyr in enumerate(m.trunk):
                    h, fin = m._act("trunk%d" % k, m._qlin(Lyr, h, fin), False)
            H.append(h.numpy())
    H = np.concatenate(H)
    info = {"run": run.name, "stage": a.stage, "trial_vals": vals, "kept": keep, "check_max_abs_F6_vs_stored": check,
            "hidden_width": int(H.shape[1]), "act_int_last": act_last, "mults": rec["mults"]}
    out = os.path.join(RD.OUTR, f"trunk_{a.stage}.npz")
    np.savez_compressed(out + ".tmp.npz", H=H.astype(np.float64), run=run.name, act_int_last=-1 if act_last is None else act_last)
    os.replace(out + ".tmp.npz", out)
    if a.stage == "qat8":                                   # the same as the stacking study's stored hidden layer?
        old = snet.CACHE / "AAAA_nethid_qat8.npz"
        if old.exists():
            o = np.load(old)
            info["equal_to_stored_nethid_qat8"] = bool(str(o["run"]) .endswith(run.name) and np.array_equal(o["X"], H.astype(np.float32)))
    json.dump(info, open(os.path.join(RD.OUTR, f"trunk_{a.stage}.json"), "w"), indent=1)
    snet.log(info)


if __name__ == "__main__":
    main()
