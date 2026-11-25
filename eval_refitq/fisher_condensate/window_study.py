"""fisherTracks z0 window around the GTT primary vertex (OT-only vertex: the IIII files), measured on the study tier.

  python window_study.py   -> out/fishertracks_window.json (+ printout)

Windows (|z0_track - z_vertex| below):
  gtt    : the GTT track-vertex association cuts, by |eta| (L1Trigger/L1TTrackMatch/python/
           l1tTrackVertexAssociationProducer_cfi.py lines 15-16): 0.37 / 0.50 / 0.60 / 0.75 / 1.00 / 1.60 cm for |eta|
           edges 0 / 0.7 / 1.0 / 1.2 / 1.6 / 2.0 / 2.4 (the last value also beyond 2.4, as the producer caps the index)
  gtt2   : twice those
  flat3  : 3.0 cm for every |eta| (the extended-collection association cut, same file lines 44-45)
Per event and per phi sector (9 sectors of 40 degrees in the track phi0, the first starting at -20 degrees: an assumption
for the processing nonants, which are shifted by half a nonant against the detector nonants). Truth (L1TTP: hard
interaction, b/c ancestry, production radius) is used only to measure what each window loses.
"""
from __future__ import annotations

import json
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

GTT_EDGES = np.array([0.0, 0.7, 1.0, 1.2, 1.6, 2.0, 2.4])
GTT_DZ = np.array([0.37, 0.50, 0.60, 0.75, 1.00, 1.60])


def window_cut(eta, name):
    i = np.clip(np.searchsorted(GTT_EDGES, np.abs(eta), side="right") - 1, 0, len(GTT_DZ) - 1)
    if name == "gtt":
        return GTT_DZ[i]
    if name == "gtt2":
        return 2 * GTT_DZ[i]
    if name == "flat3":
        return np.full(len(eta), 3.0)
    raise ValueError(name)


WINDOWS = ["gtt", "gtt2", "flat3"]


def sector(phi):
    return (np.floor((C.wrap(phi) + np.deg2rad(20)) / np.deg2rad(40)).astype(int)) % 9


def main():
    per_event = {w: [] for w in WINDOWS}       # rows: sample, n_tracks, n_in, vertex_wrong
    per_sector = {w: [] for w in WINDOWS}      # rows: n_tracks in sector, n_in in sector
    tr_rows = []                               # per track: sample, hard, hf, displaced, wrong-vertex event, in[w]...
    for sample, fnum in C.all_files():
        t = uproot.open(C.nano_path(sample, "IIII", fnum))["Events"]
        A = t.arrays(["L1TTrack_" + c for c in ("eta", "phi", "z0", "tpIdx")] + ["L1PV_z0", "GenVtx_z"] +
                     ["L1TTP_" + c for c in ("evt", "bx", "vx", "vy", "genFromB", "genFromC")])
        for e in range(len(A)):
            eta, phi, z0, tpi = (ak.to_numpy(A["L1TTrack_" + c][e]) for c in ("eta", "phi", "z0", "tpIdx"))
            pvz = float(A.L1PV_z0[e][0]) if len(A.L1PV_z0[e]) else np.nan
            wrong = abs(pvz - float(A.GenVtx_z[e])) > 1.0
            tp = {c: ak.to_numpy(A["L1TTP_" + c][e]) for c in ("evt", "bx", "vx", "vy", "genFromB", "genFromC")}
            m = tpi >= 0
            ti = np.where(m, tpi, 0)
            hard = m & (tp["evt"][ti] == 0) & (tp["bx"][ti] == 0)
            hf = m & ((tp["genFromB"][ti] > 0) | (tp["genFromC"][ti] > 0))
            disp = m & (np.hypot(tp["vx"][ti], tp["vy"][ti]) > 0.1)
            dz = np.abs(z0 - pvz)
            ins = {w: dz < window_cut(eta, w) for w in WINDOWS}
            sec = sector(phi)
            for w in WINDOWS:
                per_event[w].append((sample == "ttbar", len(z0), int(ins[w].sum()), wrong))
                for s in range(9):
                    k = sec == s
                    per_sector[w].append((sample == "ttbar", int(k.sum()), int((k & ins[w]).sum())))
            tr_rows.append(np.column_stack([np.full(len(z0), sample == "ttbar"), hard, hf, disp, np.full(len(z0), wrong),
                                            *[ins[w] for w in WINDOWS]]))
    T = np.concatenate(tr_rows).astype(bool)
    out = {"windows": {"gtt": GTT_DZ.tolist(), "gtt_eta_edges": GTT_EDGES.tolist()}, "samples": {}}
    for smp, flag in (("ttbar", True), ("htt", False)):
        R = {}
        for wi, w in enumerate(WINDOWS):
            E = np.array([r for r in per_event[w] if r[0] == flag], float)
            S = np.array([r for r in per_sector[w] if r[0] == flag], float)
            share = E[:, 2] / np.maximum(E[:, 1], 1)
            tt = T[T[:, 0] == flag]
            inw = tt[:, 5 + wi]
            wrongev = tt[:, 4]
            def lost(sel):
                return float((~inw[sel]).mean()) if sel.any() else None
            R[w] = {
                "events": int(len(E)),
                "share_in_window_per_event": {"mean": float(share.mean()), "median": float(np.median(share)),
                                              "q16": float(np.quantile(share, .16)), "q84": float(np.quantile(share, .84)),
                                              "min": float(share.min()), "max": float(share.max())},
                "tracks_per_event": {"all_mean": float(E[:, 1].mean()), "in_mean": float(E[:, 2].mean())},
                "tracks_in_window_per_sector": {"mean": float(S[:, 2].mean()), "q99": float(np.quantile(S[:, 2], .99)),
                                                "q999": float(np.quantile(S[:, 2], .999)), "max": float(S[:, 2].max()),
                                                "all_tracks_q999": float(np.quantile(S[:, 1], .999)),
                                                "all_tracks_max": float(S[:, 1].max()), "all_tracks_mean": float(S[:, 1].mean())},
                "lost_share": {"hard_interaction": lost(tt[:, 1]), "bc_daughters": lost(tt[:, 2]),
                               "displaced_r_gt_0p1": lost(tt[:, 3]),
                               "hard_interaction_in_wrong_vertex_events": lost(tt[:, 1] & wrongev),
                               "hard_interaction_in_good_vertex_events": lost(tt[:, 1] & ~wrongev),
                               "bc_daughters_in_good_vertex_events": lost(tt[:, 2] & ~wrongev),
                               "displaced_hard_interaction": lost(tt[:, 3] & tt[:, 1]),
                               "displaced_hard_interaction_good_vertex": lost(tt[:, 3] & tt[:, 1] & ~wrongev)},
                "wrong_vertex_events": int(E[:, 3].sum()),
            }
        out["samples"][smp] = R
    os.makedirs(C.OUT, exist_ok=True)
    json.dump(out, open(os.path.join(C.OUT, "fishertracks_window.json"), "w"), indent=1)
    np.savez(os.path.join(C.OUT, "fishertracks_window_sectors.npz"),
             **{f"{w}": np.array(per_sector[w], float) for w in WINDOWS})
    for smp, R in out["samples"].items():
        for w, r in R.items():
            s, sec, l = r["share_in_window_per_event"], r["tracks_in_window_per_sector"], r["lost_share"]
            print(f"{smp:5s} {w:5s} in-window share/event mean {s['mean']:.3f} med {s['median']:.3f} 16-84 {s['q16']:.3f}-{s['q84']:.3f} "
                  f"min {s['min']:.3f} max {s['max']:.3f} | tracks/event {r['tracks_per_event']['all_mean']:.0f} -> {r['tracks_per_event']['in_mean']:.1f} "
                  f"| per sector in-window mean {sec['mean']:.1f} q99 {sec['q99']:.0f} q99.9 {sec['q999']:.0f} max {sec['max']:.0f} (all: mean {sec['all_tracks_mean']:.1f} q99.9 {sec['all_tracks_q999']:.0f} max {sec['all_tracks_max']:.0f}) "
                  f"| lost: hard {l['hard_interaction']:.3f} b/c {l['bc_daughters']:.3f} displ-hard {l['displaced_hard_interaction']:.3f} (good vtx {l['displaced_hard_interaction_good_vertex']:.3f}) b/c good vtx {l['bc_daughters_in_good_vertex_events']:.3f} hard@wrongvtx {l['hard_interaction_in_wrong_vertex_events']} hard@goodvtx {l['hard_interaction_in_good_vertex_events']:.3f} | wrong-vertex events {r['wrong_vertex_events']}")


if __name__ == "__main__":
    main()
