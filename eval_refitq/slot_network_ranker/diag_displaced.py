"""Diagnostic: how the kept choices differ between a network configuration (full chain) and the 4 x 50 forests on
displaced and prompt matched test tracks, per surface (top choice after the 0.1 threshold).

  python -B diag_displaced.py --size 102 --bits w8a8i12
Per surface and class: share of crossings with an own cluster whose own cluster is used; share of tracks with no
own cluster on the surface that get a cluster (a wrong one) used; mean number of surfaces used.
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import snr
import chain
from select_eval import choices, pick, rows_of, scores
from check_slots import classes


def stats(A, D, T):
    cls = classes(D["truth"])
    used = np.isfinite(A["U"]) & (A["s1"] >= snr.THR)
    out = {}
    for cname, short in (("displaced (production radius > 1 mm)", "displaced"), ("prompt (production radius <= 1 mm)", "prompt"),
                         ("b/c-hadron daughters", "b/c daughters")):
        m = cls[cname]
        r = {}
        for si in range(8):
            h = D["has_own"][:, si]
            own = m & h
            no = m & ~h & T["cross"][:, si]
            r[snr.SN[si]] = {"own_used": float((used & A["O"])[own, si].mean()) if own.sum() else None,
                             "wrong_used_when_no_own": float(used[no, si].mean()) if no.sum() else None,
                             "n_own": int(own.sum()), "n_no_own": int(no.sum())}
        r["surfaces_used_mean"] = float(used[m].sum(1).mean())
        out[short] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="102")
    ap.add_argument("--bits", default="w8a8i12")
    a = ap.parse_args()
    snr.disk_guard()
    D = chain.load_D("test")
    T = {"cross": np.concatenate([np.load(snr.drb.table_path(s, f))["cross"] for s, f in snr.ROLES["test"]])}
    window = f"net{a.size}_{a.bits}"
    r1t, r2t = rows_of(1, None, "test"), rows_of(2, window, "test")
    p1, _ = pick(1, None, a.size, a.bits)
    p2, _ = pick(2, window, a.size, a.bits)
    A = choices(r2t, scores(2, window, a.size, a.bits, p2, r2t, "test"), snr.INNER,
                choices(r1t, scores(1, None, a.size, a.bits, p1, r1t, "test"), snr.OUTER))
    out = {"network": stats(A, D, T), "4x50 trees": stats(chain.tree_choice("rk_out_d4_n50c"), D, T),
           "3x20 trees": stats(chain.tree_choice("rk_out_d3_n20c"), D, T)}
    json.dump(out, open(snr.cpath("eval", f"diag_displaced_{a.size}_{a.bits}.json"), "w"), indent=1)
    for cl in ("displaced", "prompt"):
        print("####", cl)
        for k, v in out.items():
            print(f"{k:12s}", "surfaces used", round(v[cl]["surfaces_used_mean"], 3),
                  {s: (round(x["own_used"], 3) if x["own_used"] is not None else None,
                       round(x["wrong_used_when_no_own"], 3) if x["wrong_used_when_no_own"] is not None else None) for s, x in v[cl].items()
                   if s != "surfaces_used_mean"})


if __name__ == "__main__":
    main()
