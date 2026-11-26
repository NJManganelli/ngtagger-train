"""Stage 2 report: window containment, the slot rule, window counts and fit sizes (PLAN.md section 3).

  python -B slots.py    -> out/slots.json, printed summary
"""
from __future__ import annotations

import json
import os

import numpy as np

import otcommon as C
import geom as G

LOSS = 0.001


def load(files):
    X = {}
    for sample, f in files:
        cd = dict(np.load(os.path.join(C.OUT, f"{C.CANDS}_{sample}_f{f:02d}.npz")))
        sd = dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))
        for k in ("x_surf", "x_nwin", "x_own_avail", "x_own_rank", "x_seed_idx"):
            X.setdefault(k, []).append(cd[k])
        si = cd["x_seed_idx"]
        X.setdefault("seed", []).append(sd["s_seed"][si])
        X.setdefault("pt", []).append(G.C_B / np.maximum(np.abs(sd["s_rinv"][si]), 1e-9))
        X.setdefault("eta", []).append(np.arcsinh(sd["s_t"][si]))
        X.setdefault("genuine", []).append(sd["s_tp"][si] >= 0)
        # seed particle passes the denominator's particle cuts (truth, bookkeeping only)
        from seeds_report import prompt_mask
        pm = prompt_mask(sd, False)
        pk = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
        good = set(pk[pm].tolist())
        sk = (sd["s_ev"].astype(np.int64) << 32) | np.maximum(sd["s_tp"], 0).astype(np.int64)
        sp = np.array([k in good for k in sk.tolist()]) & (sd["s_tp"] >= 0)
        X.setdefault("prompt", []).append(sp[si])
        # seed-level key for per-seed sums
        X.setdefault("gseed", []).append(si + 10_000_000 * len(X["gseed"]))
    return {k: np.concatenate(v) for k, v in X.items()}


def main():
    rep = {}
    tr = load(C.ROLES["train"])
    va = load(C.ROLES["val"])
    slots = {}
    for S in range(1, 12):
        m = (tr["x_surf"] == S) & tr["x_own_avail"] & tr["prompt"]
        r = tr["x_own_rank"][m]
        n = m.sum()
        k = 1
        while k < 16 and np.sum(r >= k) > LOSS * n:
            k += 1
        slots[S] = k
        mv = (va["x_surf"] == S) & va["x_own_avail"] & va["prompt"]
        rv = va["x_own_rank"][mv]
        allc = va["x_surf"] == S
        nw = va["x_nwin"][allc]
        rep[G.NAME[S]] = {
            "slots": k, "own_crossings_train": int(n),
            "containment_val": float(np.mean(rv >= 0)) if mv.any() else None,
            "overflow_loss_val": float(np.mean(rv >= k)) if mv.any() else None,
            "nwin_all_mean": float(nw.mean()), "nwin_all_q99": float(np.quantile(nw, 0.99)),
            "nwin_all_q999": float(np.quantile(nw, 0.999)),
            "crossings_per_seed_val": float(allc.sum() / len(np.unique(va["gseed"]))),
            "share_window_beyond_slots_val": float(np.mean(nw > k)),
        }
    rep["slots_total"] = int(sum(slots.values()))
    # containment by seed type on validation (all surfaces)
    mv = va["x_own_avail"] & va["prompt"]
    rep["containment_val_all"] = float(np.mean(va["x_own_rank"][mv] >= 0))
    rep["containment_val_by_seed"] = {s: float(np.mean(va["x_own_rank"][mv & (va["seed"] == s)] >= 0))
                                      for s in range(8)}
    # fit size: coordinates of the crossed surfaces with a nonempty window (PS discs below the PS radius: 2)
    json.dump(rep, open(os.path.join(C.OUT, f"slots{C.T}.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
