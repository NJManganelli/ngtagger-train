"""Check of fullchain.py's copied partb code: run it with the 4 x 50 forests' stored step-1 choices and compare the
step-1 fit, the window table and the step-2 candidates of TTbar 9 with the tree study's own files.

  python -B check_chain.py
"""
from __future__ import annotations

import json
import os

import numpy as np

import snr
import fullchain as FCH
import fitc
import partb

TAG, R = "tree4x50check", "rk_out_d4_n50c"


def main():
    snr.disk_guard()
    os.makedirs(FCH.CH, exist_ok=True)
    F1 = partb.fit_outer()
    out = {}
    for sample, f in FCH.FILES:
        D = fitc.load_role([(sample, f)], [R])
        U, V, Rr = (D[f"{R}|{k}"].copy() for k in "UVR")
        drop = ~(D[R + "|s1"] >= snr.THR)
        for M in (U, V, Rr):
            M[:, snr.INNER] = np.nan
            M[drop] = np.nan
        _, d2, chi2, nc = F1.predict(D, U, V, Rr)
        np.savez_compressed(FCH.cp("step1", sample, f, TAG), par=D["ot"] + d2, nouter=(nc // 2).astype(np.int8),
                            chi2=np.nan_to_num(chi2, nan=-1.0).astype(np.float32))
        ref = np.load(os.path.join(snr.TREE, "eval", f"step1_{R}_{sample}_f{f:02d}.npz"))
        out[f"step1 {sample} {f}: max |par difference|"] = float(np.nanmax(np.abs(ref["par"] - (D["ot"] + d2))))
    W = FCH.window_fit(FCH.pairs(TAG))
    Wt = json.load(open(os.path.join(snr.TREE, "eval", f"partb_windows_{R}.json")))
    out["window table max |difference| [cm]"] = max(float(np.nanmax(np.abs(np.array(W["surfaces"][k]) - np.array(Wt["surfaces"][k]))))
                                                   for k in W["surfaces"])
    FCH.cands(TAG, Wt, [("ttbar", 9)])
    mine = np.load(FCH.cp("cand2", "ttbar", 9, TAG))
    theirs = np.load(os.path.join(snr.TREE, "tables", f"cand2_{R}_ttbar_f09.npz"))
    keep = theirs["rank"] < np.array([snr.SLOTS2.get(int(s), 0) for s in range(8)])[theirs["sidx"]]
    for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own"):
        out[f"cand2 TTbar 9 {k} identical"] = bool(np.array_equal(mine[k], theirs[k][keep]))
    for k in ("cross2", "nwin2", "has_own2", "own_in2"):
        out[f"cand2 TTbar 9 {k} identical"] = bool(np.array_equal(mine[k], theirs[k]))
    json.dump(out, open(snr.cpath("eval", "check_chain.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
