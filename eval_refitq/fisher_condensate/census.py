"""Census of the raw material for fisherCondensate, one study-tier file per call.

  python census.py ttbar 1        ->  out/census/ttbar_f01.npz (+ .json)

Read from the AAAA file of the file number (clusters and OT tracks are identical in every detector-scenario file):
clusters per event and surface; truth-link kinds (TRUTH-ONLY columns, read here as labels only); clusters in the window
of an OT track's extrapolation; clusters pointing to the GTT primary vertex; clusters inside jet cones; OT-track and
GTT-vertex resolution; labelled-object counts. Refit d0 / z0 resolution per detector scenario from that scenario's file
(paired by run, lumi, event; the refit track's OT track via l1TrackIdx).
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
import windowing as W  # noqa: E402

CLC = ["globalR", "globalPhi", "globalZ", "surface", "globalClusterPhi", "globalClusterCotTheta",
       "sigGlobalClusterCotTheta", "size", "charge", "tpIdx", "tpEmuClass"]
TRC = ["pt", "eta", "phi", "z0", "d0", "rInv", "tanL", "tpIdx", "tp_d0", "tp_z0", "tp_pt", "genuine", "looselyGenuine",
       "combinatoric", "cov_d0_d0", "cov_z0_z0"]
TPC = ["evt", "bx", "pt", "vx", "vy", "vz", "genFromB", "genFromC", "charge", "pdgId"]
JETC = ["pt", "eta", "phi"]
GJC = ["pt", "eta", "phi", "hadronFlavour", "partonFlavour"]
K_WIN = 4.0
JET_DR = 0.4


def np_(a):
    return ak.to_numpy(a)


def match_jets(jeta, jphi, geta, gphi, max_dr=0.4):
    if len(jeta) == 0 or len(geta) == 0:
        return np.full(len(jeta), -1)
    dr = np.hypot(jeta[:, None] - geta[None, :], C.wrap(jphi[:, None] - gphi[None, :]))
    j = np.argmin(dr, axis=1)
    return np.where(dr[np.arange(len(jeta)), j] < max_dr, j, -1)


def refit_resolution(sample, fnum, scen):
    fn = C.nano_path(sample, scen, fnum)
    t = uproot.open(fn)["Events"]
    br = C.EVENT_ID + ["L1TSmartPixelsTrack_" + c for c in ("d0", "z0", "l1TrackIdx", "spixRefitPerformed",
                                                             "spixNAcceptedHits")] + \
        ["L1TTrack_" + c for c in ("tpIdx", "tp_d0", "tp_z0", "pt", "d0", "z0")]
    A = t.arrays(br)
    l1 = ak.flatten(A.L1TSmartPixelsTrack_l1TrackIdx)
    assert ak.all(A.L1TSmartPixelsTrack_l1TrackIdx == ak.local_index(A.L1TSmartPixelsTrack_l1TrackIdx)), \
        "L1TSmartPixelsTrack is not 1:1 with L1TTrack"
    del l1
    m = A.L1TTrack_tpIdx >= 0
    d = {k: np_(ak.flatten(A[k][m])) for k in br if k not in C.EVENT_ID}
    return {"d0_res": d["L1TSmartPixelsTrack_d0"] - d["L1TTrack_tp_d0"],
            "z0_res": d["L1TSmartPixelsTrack_z0"] - d["L1TTrack_tp_z0"],
            "ot_d0_res": d["L1TTrack_d0"] - d["L1TTrack_tp_d0"],
            "pt": d["L1TTrack_pt"], "nacc": d["L1TSmartPixelsTrack_spixNAcceptedHits"],
            "performed": d["L1TSmartPixelsTrack_spixRefitPerformed"]}


def main(sample, fnum):
    fn = C.nano_path(sample, "AAAA", fnum)
    t = uproot.open(fn)["Events"]
    br = C.EVENT_ID + ["L1TSmartPixelsCluster_" + c for c in CLC] + ["L1TTrack_" + c for c in TRC] + \
        ["L1TTP_" + c for c in TPC] + ["L1puppiJetSC4_" + c for c in JETC] + ["GenJet_" + c for c in GJC] + \
        ["L1PV_z0", "GenVtx_z", "Pileup_nPU"]
    S = {}   # accumulators (sums over events)
    per_event = {k: [] for k in ("n_clusters", "n_tracks", "pv_dz", "n_pu")}
    per_event_surf = []
    win_rows = []         # per (track, surface crossed): n in window, own in window, pt, surface
    pv_rows = []          # per barrel/disc cluster sample: pointing residual etc. (subsampled)
    jet_rows = []         # per jet: pt, eta, flav, n clusters per surface in cone
    obj_rows = []         # per event: condensation objects
    track_rows = []       # per OT track: labels for the label census
    tlink = np.zeros((len(C.SURFACES), 8))
    rng = np.random.default_rng(fnum)
    for A in t.iterate(br, step_size=10):
        for e in range(len(A)):
            cl = {k: np_(A["L1TSmartPixelsCluster_" + k][e]) for k in CLC}
            tr = {k: np_(A["L1TTrack_" + k][e]) for k in TRC}
            tp = {k: np_(A["L1TTP_" + k][e]) for k in TPC}
            pvz = float(A.L1PV_z0[e][0]) if len(A.L1PV_z0[e]) else np.nan
            gvz = float(A.GenVtx_z[e])
            nc = len(cl["surface"])
            per_event["n_clusters"].append(nc)
            per_event["n_tracks"].append(len(tr["pt"]))
            per_event["pv_dz"].append(pvz - gvz)
            per_event["n_pu"].append(float(A.Pileup_nPU[e]))
            per_event_surf.append([int((cl["surface"] == s).sum()) for s in C.SURFACES])
            # ---- truth-link kinds per surface (labels only) ----
            tpi = cl["tpIdx"]
            stored = tpi >= 0
            hard = np.zeros(nc, bool)
            intime = np.zeros(nc, bool)
            hf = np.zeros(nc, bool)
            prim = np.zeros(nc, bool)
            hi_pt = np.zeros(nc, bool)
            hard[stored] = (tp["evt"][tpi[stored]] == 0) & (tp["bx"][tpi[stored]] == 0)
            intime[stored] = tp["bx"][tpi[stored]] == 0
            hf[stored] = (tp["genFromB"][tpi[stored]] > 0) | (tp["genFromC"][tpi[stored]] > 0)
            prim[stored] = np.hypot(tp["vx"][tpi[stored]], tp["vy"][tpi[stored]]) < 0.1
            hi_pt[stored] = tp["pt"][tpi[stored]] >= 2
            for si, s in enumerate(C.SURFACES):
                m = cl["surface"] == s
                tlink[si] += [m.sum(), (m & stored).sum(), (m & (tpi <= -3)).sum(), (m & (tpi == -1)).sum(),
                              (m & hard).sum(), (m & stored & ~intime).sum(), (m & hf).sum(), (m & hi_pt).sum()]
            # ---- condensation objects: TPs with clusters on >= 3 distinct surfaces ----
            if stored.any():
                key = tpi[stored] * 100 + cl["surface"][stored]
                uk = np.unique(key)
                tp_of, nsurf = np.unique(uk // 100, return_counts=True)
                obj = tp_of[nsurf >= 3]
                in_obj = np.isin(tpi, obj)
                ptobj = tp["pt"][obj]
                obj_rows.append([len(obj), int((ptobj >= 1).sum()), int((ptobj >= 2).sum()), int(in_obj.sum()), nc,
                                 int(((tp["evt"][obj] == 0) & (tp["bx"][obj] == 0)).sum())])
            # ---- OT-track windows ----
            cand, crosses = W.candidates(tr, cl, C.SURFACES, K_WIN, K_WIN)
            nt = len(tr["pt"])
            nwin = np.zeros((nt, len(C.SURFACES)), int)
            own = np.zeros((nt, len(C.SURFACES)), int)
            hasown = np.zeros((nt, len(C.SURFACES)), bool)
            for si, s in enumerate(C.SURFACES):
                m = cand["surf"] == s
                np.add.at(nwin[:, si], cand["ti"][m], 1)
                same = m & (tr["tpIdx"][cand["ti"]] >= 0) & (cl["tpIdx"][cand["ci"]] == tr["tpIdx"][cand["ti"]])
                np.add.at(own[:, si], cand["ti"][same], 1)
                # does the track's TP have ANY cluster on this surface (denominator of the window efficiency)
                mt = tr["tpIdx"] >= 0
                tps_here = np.unique(tpi[(cl["surface"] == s) & stored])
                hasown[:, si] = mt & np.isin(tr["tpIdx"], tps_here)
            union = np.zeros(nc, bool)
            union[cand["ci"]] = True
            for si, s in enumerate(C.SURFACES):
                m = cl["surface"] == s
                S.setdefault("union_in_window", np.zeros((len(C.SURFACES), 2)))
                S["union_in_window"][si] += [m.sum(), (m & union).sum()]
                S.setdefault("union_hard", np.zeros((len(C.SURFACES), 2)))
                S["union_hard"][si] += [(m & hard).sum(), (m & hard & union).sum()]
            for si in range(len(C.SURFACES)):
                c = crosses[:, si]
                win_rows.append(np.column_stack([np.full(c.sum(), si), tr["pt"][c], nwin[c, si], own[c, si],
                                                 hasown[c, si], tr["tpIdx"][c] >= 0]))
            # ---- pointing to the GTT vertex (all clusters with a direction estimate) ----
            th_c = np.arctan2(1.0, cl["globalClusterCotTheta"])
            zpt = cl["globalZ"] - cl["globalR"] * cl["globalClusterCotTheta"]
            sig = cl["globalR"] * cl["sigGlobalClusterCotTheta"]
            sub = rng.random(nc) < 0.05
            pv_rows.append(np.column_stack([cl["surface"][sub], (zpt - pvz)[sub], sig[sub], hard[sub], stored[sub],
                                            (cl["globalZ"] - pvz)[sub]]))
            del th_c
            # ---- jet cones (L1puppiJetSC4, prompt chain; label by GenJet, labels only) ----
            jp, je, jf = (np_(A["L1puppiJetSC4_" + k][e]) for k in JETC)
            gje, gjf, gjp = (np_(A["GenJet_" + k][e]) for k in ("eta", "phi", "pt"))
            ghf, gpf = np_(A.GenJet_hadronFlavour[e]), np_(A.GenJet_partonFlavour[e])
            mj = match_jets(je, jf, gje, gjf)
            acc = (jp > 15) & (np.abs(je) < 2.4)
            if acc.any():
                ceta = np.arcsinh((cl["globalZ"] - pvz) / cl["globalR"])
                cphi = cl["globalPhi"]
                for j in np.where(acc)[0]:
                    dr = np.hypot(ceta - je[j], C.wrap(cphi - jf[j]))
                    inc = dr < JET_DR
                    flav = -1 if mj[j] < 0 or gjp[mj[j]] < 5 else int(ghf[mj[j]])
                    pfl = 0 if mj[j] < 0 else int(gpf[mj[j]])
                    nsurf = [int((inc & (cl["surface"] == s)).sum()) for s in C.SURFACES]
                    jet_rows.append([jp[j], je[j], flav, pfl, int((inc & hard).sum()), int((inc & hf).sum())] + nsurf)
            # ---- label census per OT track ----
            ti = tr["tpIdx"]
            okt = ti >= 0
            r_prod = np.full(nt, np.nan)
            r_prod[okt] = np.hypot(tp["vx"][ti[okt]], tp["vy"][ti[okt]])
            hft = np.zeros(nt, bool)
            hft[okt] = (tp["genFromB"][ti[okt]] > 0) | (tp["genFromC"][ti[okt]] > 0)
            hardt = np.zeros(nt, bool)
            hardt[okt] = (tp["evt"][ti[okt]] == 0) & (tp["bx"][ti[okt]] == 0)
            track_rows.append(np.column_stack([tr["pt"], tr["eta"], okt, tr["genuine"], hft, hardt, r_prod,
                                               tr["d0"] - tr["tp_d0"], tr["z0"] - tr["tp_z0"],
                                               np.sqrt(np.abs(tr["cov_d0_d0"])), np.sqrt(np.abs(tr["cov_z0_z0"])),
                                               tr["z0"] - pvz, tr["tp_z0"] - gvz]))
    out = {
        "per_event": {k: np.array(v) for k, v in per_event.items()},
        "per_event_surf": np.array(per_event_surf),
        "tlink": tlink, "union_in_window": S["union_in_window"], "union_hard": S["union_hard"],
        "win": np.concatenate(win_rows), "pv": np.concatenate(pv_rows),
        "jets": np.array(jet_rows), "obj": np.array(obj_rows), "tracks": np.concatenate(track_rows),
    }
    # refit resolution per detector scenario
    for scen in C.SCENARIOS:
        rr = refit_resolution(sample, fnum, scen)
        for k, v in rr.items():
            out[f"refit_{scen}_{k}"] = v
    os.makedirs(os.path.join(C.OUT, "census"), exist_ok=True)
    flat = {}
    for k, v in out.items():
        if isinstance(v, dict):
            for kk, vv in v.items():
                flat[f"{k}__{kk}"] = vv
        else:
            flat[k] = v
    np.savez_compressed(os.path.join(C.OUT, "census", f"{sample}_f{fnum:02d}.npz"), **flat)
    print("done", sample, fnum, "events", len(per_event["n_clusters"]))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
