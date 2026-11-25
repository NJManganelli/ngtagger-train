"""The ruled network's outputs and last hidden layer on every track, as extra inputs of the clean trees (stacking).

  python netfeatures.py --scen AAAA --config NAME [--stage qat8] -> OUT/cache/<scen>_netout_<stage>.npz (outputs),
                                                                     OUT/cache/<scen>_nethid_<stage>.npz (hidden layer)
The trial: the pre-declared rule of evaluate.py on the configuration's trials (failed and outlying discarded, the best
by that stage's validation objective). The fixed-point model is rebuilt from its saved state and formats (no new
calibration), evaluated exactly (float64). Check: its test outputs equal the run's stored test predictions.
Outputs (8 columns): the five log sigma_hat of the track's own window; the start-radius logits of P(r > 0.01 cm),
P(r > 0.1 cm) and P(r > first crossing) (the last knot for a track without a crossing). Hidden: the trunk's last layer.
The network's values on its own training tracks are in-sample.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os

import numpy as np
import torch

import qmodel as QM
import snet

_spec = importlib.util.spec_from_file_location("snet_train", snet.CODE / "train.py")
TR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TR)
_spec2 = importlib.util.spec_from_file_location("snet_nnteacher", snet.CODE / "nnteacher.py")
NT = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(NT)


def choose(cfg, stage):
    paths = sorted(p for p in snet.MODELS.glob(cfg + "_seed*") if (p / "record.json").exists() and not p.name.endswith("_dry"))
    vals = np.array([json.load(open(p / "record.json"))["stages"][stage]["val"] for p in paths], float)
    ok = np.isfinite(vals)
    keep = ok & (vals <= np.median(vals[ok]) + 0.05)
    return paths[int(np.flatnonzero(keep)[np.argmin(vals[keep])])], vals.tolist(), keep.tolist()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--config", required=True)
    ap.add_argument("--stage", default="qat8")
    a = ap.parse_args()
    run, vals, keep = choose(a.config, a.stage)
    rec = json.load(open(run / "record.json"))
    ra = rec["args"]
    d = TR.prepare(a.scen, ra["variant"], ra["d0"])
    m = NT.build(rec, d)
    m.load_state_dict(torch.load(run / f"state_{a.stage}.pt"))
    ex = json.load(open(run / f"export_{a.stage}.json"))
    m.q, m.in_int = ex["q"], np.asarray(ex["in_int"])
    m.d0_int = None if ex["d0_int"] is None else np.asarray(ex["d0_int"])
    m.act_int = {k: int(v) for k, v in ex["act_int"].items()}
    idx = np.arange(len(d["X"]))
    p = TR.predict(m, d, idx, ra["form"], d["base"])
    st = np.load(run / "preds.npz")
    check = float(np.max(np.abs(p["F6"][d["te"]].astype(np.float32) - st[f"{a.stage}_F6"])))
    check_S = float(np.nanmax(np.abs(p["S"][d["te"]].astype(np.float32) - st[f"{a.stage}_S"])))
    # the start-radius logits at 0.01 cm, 0.1 cm and the first crossing
    m = m.double()
    H, L = [], []
    with torch.no_grad():
        for i in range(0, len(idx), 20000):
            j = idx[i:i + 20000]
            x = torch.as_tensor(d["X"][j], dtype=torch.float64)
            d0 = None if d["D"] is None else torch.as_tensor(d["D"][j], dtype=torch.float64)
            b = m.q
            fin = b - m.in_int
            h = QM.fq(x, torch.as_tensor(fin, dtype=x.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
            for k, Lyr in enumerate(m.trunk):
                h, fin = m._act("trunk%d" % k, m._qlin(Lyr, h, fin), False)
            H.append(h.numpy())
            _, A = m(x, d0)
            L.append(QM.knot_logits(A).numpy())
    H, Lk = np.concatenate(H), np.concatenate(L)
    g = np.log(np.asarray(QM.KNOTS_CM))
    k01, k1 = int(np.argmin(np.abs(g - np.log(0.01)))), int(np.argmin(np.abs(g - np.log(0.1))))
    kk, ff = d["k1"], d["f1"].astype(np.float64)
    l1 = Lk[np.arange(len(Lk)), kk] + ff * (Lk[np.arange(len(Lk)), kk + 1] - Lk[np.arange(len(Lk)), kk])
    l1 = np.where(d["has_r1"], l1, Lk[:, -1])
    Xo = np.column_stack([p["F6"][:, 1:6], Lk[:, k01], Lk[:, k1], l1]).astype(np.float32)
    names = ["net_logsig_d0", "net_logsig_z0", "net_logsig_tanl", "net_logsig_rinv", "net_logsig_phi",
             "net_start_logit_0p01cm", "net_start_logit_0p1cm", "net_start_logit_first_crossing"]
    snet.truth_screen(names)
    for kind, Xk, nm in (("netout", Xo, names), ("nethid", H.astype(np.float32), [f"net_hidden_{i}" for i in range(H.shape[1])])):
        pth = snet.CACHE / f"{a.scen}_{kind}_{a.stage}.npz"
        np.savez_compressed(str(pth) + ".tmp.npz", X=Xk, names=np.array(nm), run=str(run))
        os.replace(str(pth) + ".tmp.npz", pth)
    info = {"run": run.name, "trial_vals": vals, "kept": keep, "check_max_abs_F6_vs_stored": check, "check_max_abs_S_vs_stored": check_S,
            "hidden_width": int(H.shape[1]), "mults": rec["mults"]}
    json.dump(info, open(snet.CACHE / f"{a.scen}_netfeatures_{a.stage}.json", "w"), indent=1)
    snet.log(info)


if __name__ == "__main__":
    main()
