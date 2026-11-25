"""Flatten the CNN-angle nanos into per-track / per-event arrays for the
vertexing pilot (eval_vertex/).

Two track collections, row-aligned in the nano (verified: nL1TTrack ==
nL1TSmartPixelsTrackDigiRefitAAAA in every event, and tracks without a refit
carry the baseline parameters bit-identically):

  base   L1TTrack                          Phase-2 OT-only tracks (FastHisto/NNVtx input)
  refit  L1TSmartPixelsTrackDigiRefitAAAA  the same tracks after the SmartPixels IT refit

Truth (never a model input):
  event  GenVtx_{x,y,z}  hard-scatter PV
  track  L1TTrack_{genuine,tpFromHardInteraction,tp_pt,tp_d0,tp_z0}  the OT
         associator's TP (also used for the refit row: the IT hits never outvote
         the >= 4 OT stubs, so it is the majority owner); tp_pt < 0 = no TP.
         refit n_it_wrong = accepted IT hits whose cluster tpIdx differs from
         the refit track's tpIdx (its weighted cluster-majority owner; both
         L1TTP rows, <= -3 for a TP not written to L1TTP; equal <=> same TP).

Per-track online quantities are stored raw; the model feature sets are built in
track_mvas.features(). Output: one npz on the scratch disk.
"""
from __future__ import annotations

import argparse
import glob
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from ngtagger.train.trkquality import nlaymiss_interior  # noqa: E402

B, R, H = "L1TTrack_", "L1TSmartPixelsTrackDigiRefitAAAA_", "L1TSmartPixelsRefitHitDigiRefitAAAA_"
SCRATCH = "/Volumes/WDMac/smartpixels_scratch/vtx_study"

BASE_COLS = ["pt", "eta", "phi", "z0", "d0", "tanL", "rInv", "trkMVA1", "chi2XYRed", "chi2ZRed",
             "chi2BendRed", "nStubs", "hitPattern", "genuine", "looselyGenuine",
             "tpFromHardInteraction", "tp_pt", "tp_d0", "tp_z0", "tp_phi0",
             "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"]
REFIT_COLS = ["pt", "eta", "phi", "z0", "d0", "tanL", "rInv", "chi2XYRed", "chi2ZRed", "chi2BendRed",
              "spixRefitPerformed", "spixAnyWindowTruncated", "spixNCrossings", "spixNAcceptedHits",
              "spixLayerHitMask", "spixMaxWindowMult", "tpIdx", "spixChi2IncXTot",
              "spixChi2IncYTot", "spixChi2IncAlphaTot", "spixChi2ITAtSeed", "spixChi2ITAtRefit",
              "spixShiftChi2", "spixLogDetRatio"]
HIT_COLS = ["hitAccepted", "trackIdx", "selClusterIdx", "hasAlpha", "windowMult",
            "pullX", "pullY", "pullAlpha", "chi2IncX", "chi2IncY", "chi2IncAlpha"]


def complete_files(pattern):
    """Only files whose cmsRun log shows the input was closed (job finished)."""
    out = []
    for f in sorted(glob.glob(pattern)):
        log = os.path.join(os.path.dirname(f), "log_" + os.path.basename(f).replace(".root", ".txt"))
        if os.path.exists(log) and "Closed file" in open(log, errors="ignore").read()[-4000:]:
            out.append(f)
        else:
            print(f"skip (no completed log): {f}")
    return out


def hit_aggregates(ev, n_trk_total, trk_offset):
    """Per-refit-track aggregates of the ACCEPTED IT hits (online quantities),
    plus the truth count n_it_wrong."""
    h = {c: ev[H + c] for c in HIT_COLS}
    nh = ak.num(h["trackIdx"])
    evi = np.repeat(np.arange(len(nh)), ak.to_numpy(nh))
    g = trk_offset[evi] + ak.to_numpy(ak.flatten(h["trackIdx"])).astype(np.int64)
    acc = ak.to_numpy(ak.flatten(h["hitAccepted"])).astype(bool)
    fl = {c: ak.to_numpy(ak.flatten(h[c])).astype(np.float64) for c in HIT_COLS}

    # truth: cluster owner vs the track's matched TP
    sel = h["selClusterIdx"]
    ctp = ev["L1TSmartPixelsCluster_tpIdx"]
    htp = ak.where(sel >= 0, ctp[ak.where(sel >= 0, sel, 0)], -2)
    ttp = ev[R + "tpIdx"][h["trackIdx"]]
    wrong = ak.to_numpy(ak.flatten(htp != ttp)) & acc

    N = n_trk_total
    out = {}
    gi, a = g[acc], {c: v[acc] for c, v in fl.items()}
    out["h_nacc"] = np.bincount(gi, minlength=N).astype(np.float64)
    out["h_nangle"] = np.bincount(gi, weights=a["hasAlpha"], minlength=N)
    out["h_chi2_angle_per_cl"] = np.bincount(gi, weights=a["chi2IncAlpha"] * a["hasAlpha"], minlength=N) \
        / np.maximum(out["h_nangle"], 1)
    out["h_chi2_pos_per_hit"] = np.bincount(gi, weights=a["chi2IncX"] + a["chi2IncY"], minlength=N) \
        / np.maximum(out["h_nacc"], 1)
    out["h_mean_wmult"] = np.bincount(gi, weights=a["windowMult"], minlength=N) / np.maximum(out["h_nacc"], 1)
    # max / second |angle pull|, max |position pull|
    pa = np.where(a["hasAlpha"] > 0, np.abs(a["pullAlpha"]), 0.0)
    pp = np.maximum(np.abs(a["pullX"]), np.abs(a["pullY"]))
    mx_a = np.zeros(N); mx_p = np.zeros(N); sec_a = np.zeros(N)
    np.maximum.at(mx_a, gi, pa)
    np.maximum.at(mx_p, gi, pp)
    # second largest: largest after removing one occurrence of the max
    is_max = np.isclose(pa, mx_a[gi])
    first_max = np.zeros(len(gi), bool)
    order = np.lexsort((~is_max, gi))
    seen = np.zeros(N, bool)
    for k in order:  # small (<1e5 hits/file): fine
        if is_max[k] and not seen[gi[k]]:
            first_max[k] = True
            seen[gi[k]] = True
    np.maximum.at(sec_a, gi[~first_max], pa[~first_max])
    out["h_max_angle_pull"], out["h_second_angle_pull"], out["h_max_pos_pull"] = mx_a, sec_a, mx_p
    out["t_n_it_wrong"] = np.bincount(g[wrong], minlength=N).astype(np.float64)
    return out


def load_file(fn):
    br = [B + c for c in BASE_COLS] + [R + c for c in REFIT_COLS] + [H + c for c in HIT_COLS]
    br += ["L1TSmartPixelsCluster_tpIdx", "GenVtx_x", "GenVtx_y", "GenVtx_z", "L1Vertex_z0"]
    ev = uproot.open(fn)["Events"].arrays(br)
    ntrk = ak.to_numpy(ak.num(ev[B + "pt"]))
    assert np.array_equal(ntrk, ak.to_numpy(ak.num(ev[R + "pt"]))), "collections not row aligned"
    off = np.concatenate([[0], np.cumsum(ntrk)[:-1]])
    T = {}
    for c in BASE_COLS:
        T["b_" + c] = ak.to_numpy(ak.flatten(ev[B + c])).astype(np.float64)
    for c in REFIT_COLS:
        T["r_" + c] = ak.to_numpy(ak.flatten(ev[R + c])).astype(np.float64)
    T.update(hit_aggregates(ev, int(ntrk.sum()), off))
    T["b_nmiss_interior"] = nlaymiss_interior(T["b_hitPattern"].astype(np.int64)).astype(np.float64)
    E = {"gen_x": ak.to_numpy(ev["GenVtx_x"]).astype(np.float64),
         "gen_y": ak.to_numpy(ev["GenVtx_y"]).astype(np.float64),
         "gen_z": ak.to_numpy(ev["GenVtx_z"]).astype(np.float64),
         "l1vtx_z0": ak.to_numpy(ak.firsts(ev["L1Vertex_z0"])).astype(np.float64),
         "ntrk": ntrk.astype(np.int64)}
    return T, E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pattern", required=True, help="nano glob (unified cluster schema, TP links as tpIdx rows)")
    ap.add_argument("--out", default=f"{SCRATCH}/vtx_dataset_cnn10.npz")
    a = ap.parse_args()
    files = complete_files(a.pattern)
    print("files:", *files, sep="\n  ")
    Ts, Es = [], []
    for i, fn in enumerate(files):
        T, E = load_file(fn)
        E["file"] = np.full(len(E["ntrk"]), i)
        Ts.append(T); Es.append(E)
        print(f"{os.path.basename(fn)}: {len(E['ntrk'])} ev, {int(E['ntrk'].sum())} tracks", flush=True)
    T = {k: np.concatenate([t[k] for t in Ts]) for k in Ts[0]}
    E = {k: np.concatenate([e[k] for e in Es]) for k in Es[0]}
    E["evt"] = np.arange(len(E["ntrk"]))
    T["evt"] = np.repeat(E["evt"], E["ntrk"])
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    np.savez_compressed(a.out, **{"T_" + k: v for k, v in T.items()}, **{"E_" + k: v for k, v in E.items()},
                        files=np.array(files))
    print(f"wrote {a.out}: {len(E['evt'])} events, {len(T['evt'])} tracks")


if __name__ == "__main__":
    main()
