"""Per-OT-track dataset for proof of concept (a), one study-tier file per call.

  python build_tracks.py ttbar 1   ->  BIG/tracks/ttbar_f01.npz

Per OT track (L1TTrack, the prompt collection; identical in every detector-scenario file):
  trk_X     OT track + GTT vertex inputs (F_TRK), window multiplicities per surface
  ref_X_<s> refit-chain inputs per detector scenario s (F_REF; L1TSmartPixelsTrack of that scenario's file)
  labels    matched, genuine, tp_d0, tp_z0, tp_pt, hf, r_prod, hard     (TRUTH: labels only)
  raw refit d0 / z0 / sigma per scenario (for the "refit itself" reference)
Per window cluster (all 8 surfaces; a detector scenario is applied at load time by dropping surfaces):
  tok_X (F_TOK), tok_surf, tok_trk (owning track row), tok_own (TRUTH label: the cluster's particle is the track's)

Every input branch is screened: common.guard_inputs (TRUTH-ONLY title, truth-like name, allowed tables) and
ngtagger trackmva.refuse_truth_inputs(family="canonical") for the OT + refit track columns.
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

sys.path.insert(0, os.path.expanduser("~/smartpixels/ngtagger-train/src"))
from ngtagger.train import trackmva as tm  # noqa: E402

K_IL1, K_OTHER = 10, 6
K_WIN = 4.0
BEND = 0.0114257   # |rInv| * pT [GeV/cm]

CL_IN = ["globalR", "globalPhi", "globalZ", "surface", "globalClusterPhi", "globalClusterCotTheta",
         "sigGlobalClusterPhi", "sigGlobalClusterCotTheta", "size", "sizeX", "sizeY", "charge", "sigX", "sigY",
         "localCotAlpha", "localCotBeta", "sigAlpha", "sigBeta", "satAlpha", "satBeta"]
CL_LABEL = ["tpIdx"]
TR_IN = ["pt", "eta", "phi", "z0", "d0", "rInv", "tanL", "chi2XYRed", "chi2ZRed", "chi2BendRed", "nStubs", "hitPattern",
         "trkMVA1", "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"]
TR_LABEL = ["tpIdx", "genuine", "tp_d0", "tp_z0", "tp_pt"]
TP_LABEL = ["evt", "bx", "vx", "vy", "genFromB", "genFromC"]
REF_IN = ["pt", "phi", "tanL", "z0", "d0", "spixRefitPerformed", "spixAnyWindowTruncated", "spixNCrossings",
          "spixNAcceptedHits", "spixLayerHitMask", "spixMaxWindowMult", "spixChi2IncXTot", "spixChi2IncYTot",
          "spixChi2IncAlphaTot", "spixChi2ITAtRefit", "spixShiftChi2", "spixLogDetRatio", "cov_d0_d0", "cov_z0_z0",
          "l1TrackIdx"]

F_TOK = ["u_n", "v_n", "u_mm", "v_mm", "dist_n", "rank", "dtheta", "sig_theta", "dtheta_pull", "dphis", "sig_phis",
         "dphis_pull", "point_pull", "log_size", "sizeX", "sizeY", "charge_k", "charge_per_pix", "sigX", "sigY",
         "cotA", "cotB", "sigA", "sigB", "satA", "satB", "r_cl", "absz"]
F_TRK = (["q_over_pt", "log_pt", "eta", "tanL", "d0_mm", "z0_rel_pv", "z0_10cm", "pv_z_10cm", "log_chi2XY", "log_chi2Z",
          "log_chi2Bend", "nStubs", "trkMVA1", "log_cov_rInv", "log_cov_phi", "log_cov_tanL", "log_cov_z0",
          "log_cov_d0"] + [f"hp{b}" for b in range(7)]
         + [f"nwin_{C.SURF_NAME[s]}" for s in C.SURFACES] + [f"cross_{C.SURF_NAME[s]}" for s in C.SURFACES])
F_REF = (["dd0_mm", "dz0_mm", "ref_d0_mm", "dpt_rel", "dtanL", "dphi_mrad", "performed", "truncated", "nCross", "nAcc"]
         + [f"mask{b}" for b in range(8)]
         + ["log_maxWinMult", "log_chi2X", "log_chi2Y", "log_chi2Alpha", "log_chi2ITAtRefit", "log_shiftChi2",
            "logDetRatio", "log_cov_d0", "log_cov_z0"])


def np_(a):
    return ak.to_numpy(a)


def slog(x):
    return np.log(np.maximum(np.abs(x), 1e-12))


def l1p(x):
    return np.log1p(np.maximum(x, 0))


def guarded(t, branches):
    return C.guard_inputs(t, branches)


def event_keys(A):
    return [tuple(int(v) for v in r) for r in zip(np_(A.run), np_(A.luminosityBlock), np_(A.event))]


def refit_features(sample, fnum, scen, keys):
    fn = C.nano_path(sample, scen, fnum)
    t = uproot.open(fn)["Events"]
    tm.refuse_truth_inputs(t, family="canonical", config=scen, base_only=False)
    br = ["L1TSmartPixelsTrack_" + c for c in REF_IN]
    titles = guarded(t, br)
    A = t.arrays(C.EVENT_ID + br + ["L1TTrack_" + c for c in ("pt", "tanL", "z0", "d0", "phi")])
    k2i = {k: i for i, k in enumerate(event_keys(A))}
    assert set(k2i) == set(keys), f"{scen}: event set differs from AAAA"
    feats, raw = [], []
    for k in keys:
        e = k2i[k]
        g = {c: np_(A["L1TSmartPixelsTrack_" + c][e]) for c in REF_IN}
        o = {c: np_(A["L1TTrack_" + c][e]) for c in ("pt", "tanL", "z0", "d0", "phi")}
        assert np.array_equal(g["l1TrackIdx"], np.arange(len(o["pt"]))), "refit table not 1:1 with L1TTrack"
        perf = g["spixRefitPerformed"] > 0
        mask_bits = ((g["spixLayerHitMask"].astype(np.int64)[:, None] >> np.arange(8)) & 1).astype(np.float32)

        def chi(x):
            return np.where(x >= 0, l1p(x), -1.0)
        f = np.column_stack([
            np.clip((g["d0"] - o["d0"]) * 10, -50, 50), np.clip((g["z0"] - o["z0"]) * 10, -200, 200),
            np.clip(g["d0"] * 10, -50, 50), np.clip(g["pt"] / o["pt"] - 1, -5, 5), np.clip(g["tanL"] - o["tanL"], -1, 1),
            np.clip(C.wrap(g["phi"] - o["phi"]) * 1e3, -100, 100), perf, g["spixAnyWindowTruncated"],
            g["spixNCrossings"], g["spixNAcceptedHits"], mask_bits,
            l1p(g["spixMaxWindowMult"]), chi(g["spixChi2IncXTot"]), chi(g["spixChi2IncYTot"]),
            chi(g["spixChi2IncAlphaTot"]), chi(g["spixChi2ITAtRefit"]), chi(g["spixShiftChi2"]),
            np.clip(np.where(perf, g["spixLogDetRatio"], 0), -50, 50),
            slog(g["cov_d0_d0"]), slog(g["cov_z0_z0"])])
        feats.append(f.astype(np.float32))
        raw.append(np.column_stack([g["d0"], g["z0"], np.sqrt(np.abs(g["cov_d0_d0"])), np.sqrt(np.abs(g["cov_z0_z0"]))]))
    return np.concatenate(feats), np.concatenate(raw).astype(np.float32), titles


def ot_only_vertex(sample, fnum):
    """GTT primary vertex z built from OT-only tracks: L1PV_z0 of the IIII file (paired by run, lumi, event). The AAAA
    files' L1PV_z0 is built from the seedlessRefit tracks (the variant injection rewires the vertex finder)."""
    A = uproot.open(C.nano_path(sample, "IIII", fnum))["Events"].arrays(C.EVENT_ID + ["L1PV_z0"])
    return {k: (float(A.L1PV_z0[i][0]) if len(A.L1PV_z0[i]) else 0.0) for i, k in enumerate(event_keys(A))}


def main(sample, fnum, vertex="AAAA"):
    fn = C.nano_path(sample, "AAAA", fnum)
    t = uproot.open(fn)["Events"]
    tm.refuse_truth_inputs(t, family="canonical", config="AAAA", base_only=True)
    in_br = ["L1TSmartPixelsCluster_" + c for c in CL_IN] + ["L1TTrack_" + c for c in TR_IN] + ["L1PV_z0"]
    titles = guarded(t, in_br)
    lab_br = ["L1TSmartPixelsCluster_" + c for c in CL_LABEL] + ["L1TTrack_" + c for c in TR_LABEL] + \
        ["L1TTP_" + c for c in TP_LABEL]
    keys, TRK, LAB, TOK, TSURF, TTRK, TOWN, TIDX = [], [], [], [], [], [], [], []
    ntr_before = 0
    vtx_ot = ot_only_vertex(sample, fnum) if vertex == "IIII" else None
    for A in t.iterate(C.EVENT_ID + in_br + lab_br, step_size=10):
        ks = event_keys(A)
        for e in range(len(A)):
            keys.append(ks[e])
            cl = {c: np_(A["L1TSmartPixelsCluster_" + c][e]) for c in CL_IN + CL_LABEL}
            tr = {c: np_(A["L1TTrack_" + c][e]) for c in TR_IN + TR_LABEL}
            tp = {c: np_(A["L1TTP_" + c][e]) for c in TP_LABEL}
            pvz = float(A.L1PV_z0[e][0]) if len(A.L1PV_z0[e]) else 0.0
            if vtx_ot is not None:
                pvz = vtx_ot[ks[e]]               # the OT-only GTT primary vertex
            nt = len(tr["pt"])
            cand, crosses = W.candidates(tr, cl, C.SURFACES, K_WIN, K_WIN)
            ti, ci, s = cand["ti"], cand["ci"], cand["surf"]
            dist = np.hypot(cand["u"] / cand["wu"], cand["v"] / cand["wv"])
            # rank within (track, surface); keep the nearest K
            order = np.lexsort((dist, s, ti))
            ti, ci, s, dist = ti[order], ci[order], s[order], dist[order]
            u, v, wu, wv = (cand[k][order] for k in ("u", "v", "wu", "wv"))
            grp = ti * 100 + s
            start = np.r_[0, np.flatnonzero(np.diff(grp)) + 1]
            rank = np.arange(len(grp)) - np.repeat(start, np.diff(np.r_[start, len(grp)]))
            nwin = np.zeros((nt, len(C.SURFACES)))
            for si, ss in enumerate(C.SURFACES):
                np.add.at(nwin[:, si], ti[s == ss], 1)
            keep = rank < np.where(s == 1, K_IL1, K_OTHER)
            ti, ci, s, dist, rank, u, v, wu, wv = (x[keep] for x in (ti, ci, s, dist, rank, u, v, wu, wv))
            # direction residuals: polar angle and sin(theta)-weighted azimuth of the direction
            r, z = cl["globalR"][ci], cl["globalZ"][ci]
            cot_c = cl["globalClusterCotTheta"][ci]
            th_c = np.arctan2(1.0, cot_c)
            th_t = np.arctan2(1.0, tr["tanL"][ti])
            sig_th = cl["sigGlobalClusterCotTheta"][ci] * np.sin(th_c) ** 2
            dphid = C.wrap(cl["globalClusterPhi"][ci] - C.dir_phi_at_r(r, tr["phi"][ti], tr["rInv"][ti]))
            dphis = np.sin(th_t) * dphid
            sig_ph = cl["sigGlobalClusterPhi"][ci] * np.sin(th_c)
            point = (z - r * cot_c - pvz) / np.maximum(r * cl["sigGlobalClusterCotTheta"][ci], 0.05)
            size = cl["size"][ci].astype(float)
            tok = np.column_stack([
                u / wu, v / wv, np.clip(u * 10, -20, 20), np.clip(v * 10, -100, 100), dist, rank / 10.0,
                th_c - th_t, sig_th, np.clip((th_c - th_t) / np.maximum(sig_th, 1e-4), -20, 20),
                dphis, sig_ph, np.clip(dphis / np.maximum(sig_ph, 1e-4), -20, 20), np.clip(point, -20, 20),
                np.log1p(size), cl["sizeX"][ci], cl["sizeY"][ci], cl["charge"][ci] / 1e4,
                cl["charge"][ci] / np.maximum(size, 1) / 1e3, cl["sigX"][ci] * 1e3, cl["sigY"][ci] * 1e3,
                np.clip(cl["localCotAlpha"][ci], -10, 10) / 3, np.clip(cl["localCotBeta"][ci], -10, 10) / 3,
                np.clip(cl["sigAlpha"][ci], 0, 10), np.clip(cl["sigBeta"][ci], 0, 10), cl["satAlpha"][ci],
                cl["satBeta"][ci], r / 10, np.abs(z) / 50]).astype(np.float32)
            own = (tr["tpIdx"][ti] >= 0) & (cl["tpIdx"][ci] == tr["tpIdx"][ti])
            # track inputs
            hp = ((tr["hitPattern"].astype(np.int64)[:, None] >> np.arange(7)) & 1).astype(np.float32)
            trk = np.column_stack([
                tr["rInv"] / BEND, np.log(tr["pt"]), tr["eta"], tr["tanL"], np.clip(tr["d0"] * 10, -50, 50),
                np.clip(tr["z0"] - pvz, -30, 30), tr["z0"] / 10, np.full(nt, pvz / 10), l1p(tr["chi2XYRed"]),
                l1p(tr["chi2ZRed"]), l1p(tr["chi2BendRed"]), tr["nStubs"], tr["trkMVA1"], slog(tr["cov_rInv_rInv"]),
                slog(tr["cov_phi_phi"]), slog(tr["cov_tanL_tanL"]), slog(tr["cov_z0_z0"]), slog(tr["cov_d0_d0"]), hp,
                np.log1p(nwin), crosses.astype(np.float32)]).astype(np.float32)
            # labels (truth)
            m = tr["tpIdx"] >= 0
            tpi = np.where(m, tr["tpIdx"], 0)
            hf = m & ((tp["genFromB"][tpi] > 0) | (tp["genFromC"][tpi] > 0))
            hard = m & (tp["evt"][tpi] == 0) & (tp["bx"][tpi] == 0)
            rprod = np.where(m, np.hypot(tp["vx"][tpi], tp["vy"][tpi]), np.nan)
            lab = np.column_stack([m, tr["genuine"], np.where(m, tr["tp_d0"], np.nan), np.where(m, tr["tp_z0"], np.nan),
                                   np.where(m, tr["tp_pt"], np.nan), hf, rprod, hard, tr["d0"], tr["z0"], tr["pt"],
                                   tr["eta"], np.full(nt, len(keys) - 1), np.arange(nt), np.full(nt, pvz)])
            TRK.append(trk)
            LAB.append(lab)
            TOK.append(tok)
            TSURF.append(s.astype(np.int8))
            TTRK.append((ti + ntr_before).astype(np.int64))
            TOWN.append(own)
            ntr_before += nt
    keys_arr = np.array(keys, np.int64)
    out = {"trk_X": np.concatenate(TRK), "lab": np.concatenate(LAB).astype(np.float64),
           "tok_X": np.concatenate(TOK).astype(np.float16), "tok_surf": np.concatenate(TSURF),
           "tok_trk": np.concatenate(TTRK), "tok_own": np.concatenate(TOWN), "keys": keys_arr}
    assert np.all(np.diff(out["tok_trk"]) >= 0)
    all_titles = {"cluster+OT+PV": titles}
    for scen in C.SCENARIOS:
        f, raw, rt = refit_features(sample, fnum, scen, keys)
        assert len(f) == len(out["trk_X"])
        out[f"ref_X_{scen}"] = f
        out[f"ref_raw_{scen}"] = raw
        all_titles[f"refit {scen}"] = rt
    sub = "tracks" if vertex == "AAAA" else "tracks_otv"
    os.makedirs(os.path.join(C.BIG, sub), exist_ok=True)
    np.savez(os.path.join(C.BIG, sub, f"{sample}_f{fnum:02d}.npz"), **out)
    with open(os.path.join(C.OUT, "input_titles.json"), "w") as fh:
        json.dump({"F_TOK": F_TOK, "F_TRK": F_TRK, "F_REF": F_REF, "branches": all_titles,
                   "label_columns": ["matched", "genuine", "tp_d0", "tp_z0", "tp_pt", "hf", "r_prod", "hard", "ot_d0",
                                     "ot_z0", "ot_pt", "ot_eta", "event_index", "track_index", "pv_z"]}, fh, indent=1)
    print("done", sample, fnum, "tracks", len(out["trk_X"]), "tokens", len(out["tok_X"]),
          "own share", round(float(out["tok_own"].mean()), 4))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "AAAA")
