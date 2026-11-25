"""Own-cluster-in-slots rates per surface and |eta| benchmark, and the reference resolutions (OT track as it is,
seedlessRefit as stored) per track class. TRUTH is used for the own-cluster label and to evaluate only.

  python -B check_slots.py [--tag _dry] [--files-tag ""]
"""
from __future__ import annotations

import argparse
import os

import numpy as np

import drb


def load(keys, roles=("train", "val", "test"), tag=""):
    parts = {k: [] for k in keys}
    for role in roles:
        for sample, f in drb.SPLIT[role]:
            d = np.load(drb.table_path(sample, f, tag))
            for k in keys:
                parts[k].append(d[k])
    return {k: np.concatenate(v) for k, v in parts.items()}


def classes(truth):
    m = truth[:, 0] > 0
    r = np.nan_to_num(truth[:, 9], nan=0)
    return {"all matched": m, "prompt (production radius <= 1 mm)": m & (r <= 0.1),
            "b/c-hadron daughters": m & (truth[:, 8] > 0), "displaced (production radius > 1 mm)": m & (r > 0.1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="")
    ap.add_argument("--table-tag", default="")
    a = ap.parse_args()
    D = load(["cross", "nwin", "has_own", "own_rank_near", "own_rank_arr", "truth", "refit", "ids", "ot", "slots"],
             tag=a.table_tag)
    slots = D["slots"][:8]
    aeta = np.abs(D["ids"][:, 4])
    m = D["truth"][:, 0] > 0
    L = ["## Own cluster in the slots (measured; TTbar files 1, 2, 3, 5, 7, 8, 9, 10; matched tracks that cross the "
         "surface and have an own cluster on it)", "",
         "Columns: crossings with an own cluster; share with the own cluster inside the 98 % window; share with it in "
         "the slots when filled nearest first; the same in arrival order; share of crossings with more clusters in "
         "the window than slots; share where the own cluster is the nearest.", "",
         "| surface (slots) | \\|eta\\| | crossings | in window | in slots, nearest first | in slots, arrival order | "
         "window fuller than slots | own is nearest |", "|---|---|---|---|---|---|---|---|"]
    for si, s in enumerate(drb.SURF):
        for name, lo, hi in [("all", 0, 99)] + drb.ETA_BENCH:
            h = m & D["cross"][:, si] & D["has_own"][:, si] & (aeta >= lo) & (aeta < hi)
            if h.sum() < 200:
                continue
            rn, ra = D["own_rank_near"][h, si], D["own_rank_arr"][h, si]
            c = D["cross"][:, si] & (aeta >= lo) & (aeta < hi)
            L.append(f"| {drb.NAME[s]} ({slots[si]}) | {name} | {h.sum():,} | {(rn >= 0).mean():.4f} | "
                     f"{((rn >= 0) & (rn < slots[si])).mean():.4f} | {((ra >= 0) & (ra < slots[si])).mean():.4f} | "
                     f"{(D['nwin'][c, si] > slots[si]).mean():.4f} | {(rn == 0).mean():.3f} |")
    if slots[4] != 128:
        L += ["", "ID1 with 128 slots instead of 64 (from the stored position of the own cluster in the full ordered "
              "window list):", "", "| \\|eta\\| | in slots, nearest first, 64 / 128 | arrival order, 64 / 128 |",
              "|---|---|---|"]
        for name, lo, hi in [("all", 0, 99)] + drb.ETA_BENCH:
            h = m & D["cross"][:, 4] & D["has_own"][:, 4] & (aeta >= lo) & (aeta < hi)
            if h.sum() < 200:
                continue
            rn, ra = D["own_rank_near"][h, 4], D["own_rank_arr"][h, 4]
            f = lambda r, k: ((r >= 0) & (r < k)).mean()                               # noqa: E731
            L.append(f"| {name} | {f(rn, 64):.4f} / {f(rn, 128):.4f} | {f(ra, 64):.4f} / {f(ra, 128):.4f} |")
    # reference resolutions on the test files
    T = load(["truth", "refit", "ids", "ot"], roles=("test",), tag=a.table_tag)
    cl = classes(T["truth"])
    ot_d0, ot_z0 = T["ot"][:, drb.OT_FEAT.index("ot_d0")], T["ot"][:, drb.OT_FEAT.index("ot_z0")]
    L += ["", "## Reference resolutions on the test files (TTbar 9, 10; measured)", "",
          "Core = half the 16-84 % interval, 95 % = half the 2.5-97.5 % interval of (estimate - truth), micrometres.",
          "", "| class | tracks | OT d0 core / 95 % | seedlessRefit d0 core / 95 % | OT z0 core / 95 % | "
          "seedlessRefit z0 core / 95 % |", "|---|---|---|---|---|---|"]
    for k, sel in cl.items():
        t = T["truth"][sel]
        f = lambda x: f"{drb.core(x) * 1e4:.0f} / {drb.w95(x) * 1e4:.0f}"              # noqa: E731
        L.append(f"| {k} | {sel.sum():,} | {f(ot_d0[sel] - t[:, 2])} | {f(T['refit'][sel, 0] - t[:, 2])} | "
                 f"{f(ot_z0[sel] - t[:, 3])} | {f(T['refit'][sel, 1] - t[:, 3])} |")
    L += ["", f"Tracks: all {len(m):,}; matched {m.mean():.4f}; refit performed on the test files "
          f"{T['refit'][:, 5].mean():.4f}."]
    p = os.path.join(drb.OUT, "eval", f"slots_and_reference{a.tag}.md")
    open(p, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
