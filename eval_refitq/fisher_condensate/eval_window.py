"""fisherTracks retraining: old networks (vertex from the AAAA files, trained on all tracks) against new ones (OT-only GTT
primary vertex from the IIII files, trained and evaluated inside the z0 window "gtt2"), side by side on the same tracks:
every OT track inside the window (OT-only vertex), out of fold, AAAA.

  FC_TRACKS=tracks_otv python eval_window.py   ->  out/fishertracks_retrain.json, out/fishertracks_retrain_tables.md

Old: one trial per fold for floor / refit / fc; the best of 3 for the reduced networks. New: the best of 3 per fold for
every network (select_best.py; train_small.py keeps its best-1). Errors: paired event bootstrap (50 replicates), new
minus old on the same replicates.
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
from train_track import LAB  # noqa: E402

PAIRS = [("network fed OT track + vertex only", "floor", "floorWbest"),
         ("network fed OT track + vertex + refit outputs", "refit", "refitWbest"),
         ("network fed OT track + vertex + clusters, 1.1M", "fc", "fcWbest"),
         ("network fed OT track + vertex + clusters, 116k", "smallBm", "smallBmW"),
         ("network fed OT track + vertex + clusters, 56k", "smallCe", "smallCeW"),
         ("network fed OT track + vertex + clusters, 25k", "smallC", "smallCW")]
HDR = ["d0 core, displaced (µm)", "d0 core, b/c daughters (µm)", "d0 core, prompt (µm)", "z0 core, prompt (µm)",
       "heavy flavour among hard-interaction tracks: AUC", "… efficiency at 10 %", "… by |d0|/σ(d0): AUC",
       "produced beyond 0.1 cm, hard-interaction tracks: AUC", "beyond IL1 vs 0.1 cm–IL1: efficiency at 10 %",
       "hard interaction vs pileup: AUC", "genuine: AUC"]
NBOOT = 50


def main():
    assert C.TRACKS_SUBDIR == "tracks_otv", "run with FC_TRACKS=tracks_otv (the window is defined by the OT-only vertex)"
    raw, ev = E.file_tables()
    lc = E.trk_logcov_table()
    labs = np.concatenate([np.load(C.track_file(s, f))["lab"] for s, f in C.all_files()])
    inw = np.abs(labs[:, LAB["ot_z0"]] - labs[:, LAB["pv_z"]]) < C.window_cut(labs[:, LAB["ot_eta"]], "gtt2")
    rows = np.where(inw)[0]
    lab = labs[rows]
    preds = {"OT track, as stored": E.ot_raw(rows, lab, lc),
             "seedlessRefit, as stored": dict(zip(("d0", "z0", "sd0", "sz0"), raw["AAAA"][rows][:, :4].T))}
    have = []
    for name, old, new in PAIRS:
        o, n = oof(old, "AAAA"), oof(new, "AAAA")
        if o is None or n is None:
            print("skip", name, "old" if o is None else "", "new" if n is None else "")
            continue
        ro, outo, _ = o
        rn, outn, _ = n
        assert np.array_equal(rn, rows), f"{new}: rows are not the in-window tracks"
        pos = np.searchsorted(ro, rows)
        assert np.array_equal(ro[pos], rows), f"{old}: some in-window tracks have no out-of-fold prediction"
        preds[f"{name}: old"] = E.decode(outo[pos], lab)
        preds[f"{name}: new"] = E.decode(outn, lab)
        have.append(name)
    M = {k: E.metrics(P, lab) for k, P in preds.items()}
    # paired bootstrap over events
    evr = ev[rows]
    ue, inv = np.unique(evr, return_inverse=True)
    groups = np.split(np.argsort(inv, kind="stable"), np.cumsum(np.bincount(inv))[:-1])
    rng = np.random.default_rng(0)
    reps = []
    for _ in range(NBOOT):
        ix = np.concatenate([groups[i] for i in rng.integers(0, len(ue), len(ue))])
        reps.append({k: {kk: get(E.metrics({a: b[ix] for a, b in P.items()}, lab[ix], lean=True), kk) for kk in KEYS}
                     for k, P in preds.items() if k.endswith(("old", "new"))})
    B = {}
    for name in have:
        for k in KEYS:
            d = [r[f"{name}: new"][k] - r[f"{name}: old"][k] for r in reps]
            B[f"{name} | {k[0]} {k[1]}"] = [get(M[f"{name}: old"], k), get(M[f"{name}: new"], k), float(np.nanstd(d))]
    R = {"tracks": int(len(rows)), "events": int(len(ue)), "share_of_all_tracks": float(inw.mean()),
         "metrics": M, "new_minus_old": B}
    json.dump(R, open(os.path.join(C.OUT, "fishertracks_retrain.json"), "w"), indent=1, default=float)
    L = [f"{len(rows):,} OT tracks inside the window (twice the GTT association cuts, OT-only vertex), {len(ue)} events, "
         f"out of fold, AAAA.\n",
         "| quantity | OT track, as stored | seedlessRefit, as stored | " + " | ".join(f"{n}: old / new (± sd of the difference)" for n in have) + " |",
         "|---" * (3 + len(have)) + "|"]
    for k, h in zip(KEYS, HDR):
        f = (lambda x: "–" if not np.isfinite(x) else (f"{x:.0f}" if k[1] == "core_um" else f"{x:.3f}"))
        cells = [f(get(M["OT track, as stored"], k)), f(get(M["seedlessRefit, as stored"], k))]
        for n in have:
            a, b, sd = B[f"{n} | {k[0]} {k[1]}"]
            cells.append(f"{f(a)} / {f(b)} (± {sd:.0f})" if k[1] == "core_um" else f"{f(a)} / {f(b)} (± {sd:.3f})")
        L.append(f"| {h} | " + " | ".join(cells) + " |")
    open(os.path.join(C.OUT, "fishertracks_retrain_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
