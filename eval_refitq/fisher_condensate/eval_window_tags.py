"""Diagnostic: per-track metrics of several prediction tags on the same in-window tracks (twice the GTT association cuts
around the OT-only vertex), out of fold, AAAA; paired event-bootstrap sd of each tag minus the first.

  FC_TRACKS=tracks_otv python eval_window_tags.py <name> <tag> <tag> ...   ->  out/<name>.json, out/<name>_tables.md

A tag is a prediction label in BIG/preds (<tag>_AAAA_f<k>_s*.npz, seeds averaged; use one seed per fold).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import eval_track as E  # noqa: E402
from eval_oof import KEYS, get, oof  # noqa: E402
from eval_window import HDR  # noqa: E402
from train_track import LAB  # noqa: E402

NBOOT = 50


def main(name, tags):
    assert C.TRACKS_SUBDIR == "tracks_otv", "run with FC_TRACKS=tracks_otv"
    labs = np.concatenate([np.load(C.track_file(s, f))["lab"] for s, f in C.all_files()])
    _, ev = E.file_tables()
    inw = np.abs(labs[:, LAB["ot_z0"]] - labs[:, LAB["pv_z"]]) < C.window_cut(labs[:, LAB["ot_eta"]], "gtt2")
    rows = np.where(inw)[0]
    lab = labs[rows]
    P = {}
    for t in tags:
        r, out, _ = oof(t, "AAAA")
        pos = np.searchsorted(r, rows)
        assert np.array_equal(r[np.clip(pos, 0, len(r) - 1)], rows), f"{t}: in-window tracks missing"
        P[t] = E.decode(out[pos], lab)
    M = {t: E.metrics(p, lab) for t, p in P.items()}
    ue, inv = np.unique(ev[rows], return_inverse=True)
    grp = np.split(np.argsort(inv, kind="stable"), np.cumsum(np.bincount(inv))[:-1])
    rng = np.random.default_rng(0)
    reps = []
    for _ in range(NBOOT):
        ix = np.concatenate([grp[i] for i in rng.integers(0, len(ue), len(ue))])
        reps.append({t: {k: get(E.metrics({a: b[ix] for a, b in p.items()}, lab[ix], lean=True), k) for k in KEYS}
                     for t, p in P.items()})
    D = {f"{t} - {tags[0]} | {k[0]} {k[1]}": [get(M[t], k) - get(M[tags[0]], k),
                                              float(np.nanstd([r[t][k] - r[tags[0]][k] for r in reps]))]
         for t in tags[1:] for k in KEYS}
    json.dump({"tracks": int(len(rows)), "metrics": M, "differences": D}, open(os.path.join(C.OUT, f"{name}.json"), "w"),
              indent=1, default=float)
    L = ["| quantity | " + " | ".join(tags) + " |", "|---" * (1 + len(tags)) + "|"]
    for k, h in zip(KEYS, HDR):
        cells = []
        for t in tags:
            x = get(M[t], k)
            s = "–" if not np.isfinite(x) else (f"{x:.0f}" if k[1] == "core_um" else f"{x:.3f}")
            if t != tags[0] and np.isfinite(x):
                sd = D[f"{t} - {tags[0]} | {k[0]} {k[1]}"][1]
                s += f" (± {sd:.0f})" if k[1] == "core_um" else f" (± {sd:.3f})"
            cells.append(s)
        L.append(f"| {h} | " + " | ".join(cells) + " |")
    open(os.path.join(C.OUT, f"{name}_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
