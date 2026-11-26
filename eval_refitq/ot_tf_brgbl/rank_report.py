"""Ranker check on validation: per surface, for crossings of prompt-particle seeds with an own stub in the slots,
how often the top choice is own (forest) against the nearest candidate (no forest); and on fake seeds, how often
the top score passes 0.1.

  python -B rank_report.py <ntrees> [sample fnum]     -> printed, out/rank_report_n<nt>.json
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import otcommon as C
import geom as G
import chain as CH
from seeds_report import prompt_mask


def main():
    nt = int(sys.argv[1])
    sample, f = (sys.argv[2], int(sys.argv[3])) if len(sys.argv) > 3 else ("ttbar", 8)
    sd = dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))
    cd = dict(np.load(os.path.join(C.OUT, f"{C.CANDS}_{sample}_f{f:02d}.npz")))
    sc = np.load(os.path.join(C.OUT, f"{C.SCORE}_n{nt}_{sample}_f{f:02d}.npy"))
    TOP, SEC = CH.per_surface(sd, cd, sc)
    rank0 = np.where(cd["c_rank"] == 0, 1.0, 0.0).astype(np.float32)
    TOPN, _ = CH.per_surface(sd, cd, rank0 + 1e-3 * (12 - cd["c_rank"]))
    lab = cd["lab_own"].astype(bool)
    pm = prompt_mask(sd, False)
    pk = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
    good = set(pk[pm].tolist())
    sk = (sd["s_ev"].astype(np.int64) << 32) | np.maximum(sd["s_tp"], 0).astype(np.int64)
    prompt_seed = np.array([k in good for k in sk.tolist()]) & (sd["s_tp"] >= 0)
    # own in slots per (seed, surface)
    own_in = np.zeros(TOP.shape, bool)
    xi = cd["c_x_idx"]
    own_in[cd["x_seed_idx"][xi[lab]], cd["x_surf"][xi[lab]].astype(int)] = True
    rep = {}
    for S in range(1, 12):
        m = prompt_seed & own_in[:, S]
        t = TOP[m, S]
        tn = TOPN[m, S]
        top_own = lab[np.maximum(t, 0)] & (t >= 0)
        near_own = lab[np.maximum(tn, 0)] & (tn >= 0)
        sc_top = np.where(t >= 0, sc[np.maximum(t, 0)], -1)
        fk = (sd["s_tp"] < 0) & (TOP[:, S] >= 0)
        rep[G.NAME[S]] = {"n": int(m.sum()), "top_is_own": float(top_own.mean()), "nearest_is_own": float(near_own.mean()),
                          "top_own_and_score_ge_0.1": float((top_own & (sc_top >= 0.1)).mean()),
                          "fake_seed_top_score_ge_0.1": float(np.mean(sc[np.maximum(TOP[fk, S], 0)] >= 0.1))}
        print(G.NAME[S], rep[G.NAME[S]], flush=True)
    json.dump(rep, open(os.path.join(C.OUT, f"rank_report_n{nt}{C.T}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
