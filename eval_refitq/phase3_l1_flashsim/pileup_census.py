"""Pileup census of one study-tier file: what share of L1 tracks, PUPPI candidates and jet constituents come from
the hard interaction, from pileup interactions, or have no particle; per-interaction statistics for a
per-interaction overlay design; origin of hard-interaction tracks (generator particle kept in GenPart, generator
particle pruned from GenPart, Geant-made secondary).

Truth columns are used only as labels here. Reads column-wise in chunks of events (peak well below 1.5 GB).

usage: python pileup_census.py <study-tier file> <out.json>
"""
import json
import sys

import awkward as ak
import numpy as np
import uproot

fn, out = sys.argv[1], sys.argv[2]
t = uproot.open(fn)["Events"]

COLS = [
    "event", "GenVtx_z",
    "L1TTP_pt", "L1TTP_eta", "L1TTP_charge", "L1TTP_bx", "L1TTP_evt", "L1TTP_vx", "L1TTP_vy", "L1TTP_vz",
    "L1TTP_genPartIdx", "L1TTP_pdgId",
    "L1TTrack_tpIdx", "L1TTrack_pt", "L1TTrack_z0",
    "L1TExtTrack_tpIdx", "L1TExtTrack_pt",
    "L1TSmartPixelsTrack_l1TrackIdx", "L1TSmartPixelsExtTrack_l1TrackIdx",
    "L1PuppiCand_pt", "L1PuppiCand_l1TrackIdx", "L1PuppiCand_puppiWeight", "L1PuppiCand_charge",
    "L1PFCand_pt", "L1PFCand_charge",
    "L1ExtPuppiCand_pt", "L1ExtPuppiCand_l1TrackIdx", "L1ExtPuppiCand_puppiWeight",
    "L1SC4NGJetCands_jetIdx", "L1SC4NGJetCands_candIdx",
    "L1puppiJetSC4NG_pt", "L1puppiJetSC4NG_eta", "L1puppiJetSC4NG_phi",
    "GenJet_pt", "GenJet_eta", "GenJet_phi",
    "L1PV_z0", "L1Vertex_z0", "L1GTPV_z0",
]


def origin_of_tp(tp_evt_bx, tpidx):
    """0 = hard interaction (bx 0, evt 0); 1 = in-time pileup; 2 = out-of-time; 3 = no particle (fake / unmatched)"""
    out = np.full(len(tpidx), 3, dtype=np.int8)
    ok = tpidx >= 0
    evt, bx = tp_evt_bx
    e, b = evt[tpidx[ok]], bx[tpidx[ok]]
    o = np.where(b != 0, 2, np.where(e == 0, 0, 1))
    out[ok] = o
    return out


acc = {
    "n_events": 0,
    "inter_n_charged_acc": [], "inter_sumpt_acc": [], "inter_n_prompt_tracks": [], "inter_vz": [],
    "inter_n_charged_1": [], "inter_is_hard": [], "inter_vz_share_mode": [],
    "n_intime_interactions": [],
    "trk_origin": np.zeros(4, np.int64), "ext_origin": np.zeros(4, np.int64),
    "hard_trk_genclass": {"in_GenPart": 0, "generator_pruned": 0, "generator_no_kept_ancestor": 0, "geant_made": 0},
    "puppi": {k: np.zeros(4) for k in ("n_charged", "pt_charged", "n_charged_w", "pt_charged_w")},
    "puppi_neutral": {"n": 0.0, "pt": 0.0, "n_w": 0.0, "pt_w": 0.0},
    "puppi_n": 0.0, "pfcand_n": 0.0, "pfcand_n_charged": 0.0,
    "jet_const_pt": np.zeros(5),  # hard, intime PU, OOT, unmatched charged, neutral
    "jet_const_pt_genmatched": np.zeros(5),
    "pv_dz": [], "vtx_dz": [], "gtpv_dz": [],
}

for A in t.iterate(COLS, step_size=4, library="ak"):
    nev = len(A)
    acc["n_events"] += nev
    for i in range(nev):
        a = A[i]
        evt = ak.to_numpy(a["L1TTP_evt"]).astype(np.int64)
        bx = ak.to_numpy(a["L1TTP_bx"]).astype(np.int64)
        pt = ak.to_numpy(a["L1TTP_pt"])
        eta = ak.to_numpy(a["L1TTP_eta"])
        q = ak.to_numpy(a["L1TTP_charge"])
        vz = ak.to_numpy(a["L1TTP_vz"])
        vr = np.hypot(ak.to_numpy(a["L1TTP_vx"]), ak.to_numpy(a["L1TTP_vy"]))
        gpi = ak.to_numpy(a["L1TTP_genPartIdx"])
        intime = bx == 0
        # interactions in time: all evt values seen among in-time TPs (any |p| > 1 GeV charged or linked)
        ev_ids = np.unique(evt[intime])
        acc["n_intime_interactions"].append(int(len(ev_ids)))
        sel_acc = intime & (q != 0) & (pt > 2.0) & (np.abs(eta) < 2.4)
        sel_1 = intime & (q != 0) & (pt > 1.0) & (np.abs(eta) < 2.5)
        # tracks
        tpi = ak.to_numpy(a["L1TTrack_tpIdx"]).astype(np.int64)
        o = origin_of_tp((evt, bx), tpi)
        acc["trk_origin"] += np.bincount(o, minlength=4)
        tpe = ak.to_numpy(a["L1TExtTrack_tpIdx"]).astype(np.int64)
        oe = origin_of_tp((evt, bx), tpe)
        acc["ext_origin"] += np.bincount(oe, minlength=4)
        # per-interaction counts
        n_acc = np.bincount(evt[sel_acc], minlength=evt.max() + 1)
        s_acc = np.bincount(evt[sel_acc], weights=pt[sel_acc], minlength=evt.max() + 1)
        n_1 = np.bincount(evt[sel_1], minlength=evt.max() + 1)
        trk_tp = tpi[o <= 1]
        n_trk = np.bincount(evt[trk_tp], minlength=evt.max() + 1)
        # interaction z: mode of vz among its in-time primaries (production radius < 0.05 cm)
        prim = intime & (vr < 0.05) & (q != 0)
        for e in ev_ids:
            m = prim & (evt == e)
            if m.sum() == 0:
                zz, share = np.nan, np.nan
            else:
                vals, cnt = np.unique(vz[m], return_counts=True)
                zz, share = float(vals[np.argmax(cnt)]), float(cnt.max() / cnt.sum())
            acc["inter_vz"].append(zz)
            acc["inter_vz_share_mode"].append(share)
            acc["inter_n_charged_acc"].append(int(n_acc[e]))
            acc["inter_sumpt_acc"].append(float(s_acc[e]))
            acc["inter_n_charged_1"].append(int(n_1[e]))
            acc["inter_n_prompt_tracks"].append(int(n_trk[e]))
            acc["inter_is_hard"].append(int(e == 0))
        # origin of hard-interaction prompt tracks
        h = trk_tp[(evt[trk_tp] == 0) & (bx[trk_tp] == 0)]
        g = gpi[h]
        acc["hard_trk_genclass"]["in_GenPart"] += int((g >= 0).sum())
        acc["hard_trk_genclass"]["geant_made"] += int((g == -1).sum())
        acc["hard_trk_genclass"]["generator_no_kept_ancestor"] += int((g == -2).sum())
        acc["hard_trk_genclass"]["generator_pruned"] += int((g <= -3).sum())
        # PUPPI candidates (prompt chain): link candidate -> SmartPixels track -> OT track -> particle
        spx_l1 = ak.to_numpy(a["L1TSmartPixelsTrack_l1TrackIdx"]).astype(np.int64)
        c_pt = ak.to_numpy(a["L1PuppiCand_pt"])
        c_w = ak.to_numpy(a["L1PuppiCand_puppiWeight"])
        c_ti = ak.to_numpy(a["L1PuppiCand_l1TrackIdx"]).astype(np.int64)
        acc["puppi_n"] += len(c_pt)
        pf_q = ak.to_numpy(a["L1PFCand_charge"])
        acc["pfcand_n"] += len(pf_q)
        acc["pfcand_n_charged"] += int((pf_q != 0).sum())
        ch = c_ti >= 0
        ot = np.full(len(c_ti), -1, np.int64)
        ot[ch] = spx_l1[c_ti[ch]]
        ot_ok = ot >= 0
        ctp = np.full(len(c_ti), -1, np.int64)
        ctp[ot_ok] = tpi[ot[ot_ok]]
        co = origin_of_tp((evt, bx), ctp)
        co[~ch] = 4  # neutral (no track)
        for k in range(4):
            m = ch & (co == k)
            acc["puppi"]["n_charged"][k] += m.sum()
            acc["puppi"]["pt_charged"][k] += c_pt[m].sum()
            mw = m & (c_w > 0)
            acc["puppi"]["n_charged_w"][k] += mw.sum()
            acc["puppi"]["pt_charged_w"][k] += (c_pt * c_w)[m].sum()
        nm = ~ch
        acc["puppi_neutral"]["n"] += nm.sum()
        acc["puppi_neutral"]["pt"] += c_pt[nm].sum()
        acc["puppi_neutral"]["n_w"] += (nm & (c_w > 0)).sum()
        acc["puppi_neutral"]["pt_w"] += (c_pt * c_w)[nm].sum()
        # jets: SC4NG constituents (extended chain) -> SmartPixels ext track -> OT ext track -> particle
        sxe_l1 = ak.to_numpy(a["L1TSmartPixelsExtTrack_l1TrackIdx"]).astype(np.int64)
        x_pt = ak.to_numpy(a["L1ExtPuppiCand_pt"]) * ak.to_numpy(a["L1ExtPuppiCand_puppiWeight"])
        x_ti = ak.to_numpy(a["L1ExtPuppiCand_l1TrackIdx"]).astype(np.int64)
        xch = x_ti >= 0
        xot = np.full(len(x_ti), -1, np.int64)
        xot[xch] = sxe_l1[x_ti[xch]]
        xtp = np.full(len(x_ti), -1, np.int64)
        xtp[xot >= 0] = tpe[xot[xot >= 0]]
        xo = origin_of_tp((evt, bx), xtp)
        xo[~xch] = 4
        lj = ak.to_numpy(a["L1SC4NGJetCands_jetIdx"]).astype(np.int64)
        lc = ak.to_numpy(a["L1SC4NGJetCands_candIdx"]).astype(np.int64)
        jpt = ak.to_numpy(a["L1puppiJetSC4NG_pt"])
        jeta = ak.to_numpy(a["L1puppiJetSC4NG_eta"])
        jphi = ak.to_numpy(a["L1puppiJetSC4NG_phi"])
        gpt = ak.to_numpy(a["GenJet_pt"])
        geta = ak.to_numpy(a["GenJet_eta"])
        gphi = ak.to_numpy(a["GenJet_phi"])
        okj = (lc >= 0) & (lc < len(x_pt)) & (lj >= 0)
        lj, lc = lj[okj], lc[okj]
        sel_j = (jpt[lj] > 30) & (np.abs(jeta[lj]) < 2.4)
        acc["jet_const_pt"] += np.bincount(xo[lc[sel_j]], weights=x_pt[lc[sel_j]], minlength=5)
        # gen-matched jets (dR < 0.3 to a GenJet with pT > 20)
        gm = np.zeros(len(jpt), bool)
        for j in range(len(jpt)):
            if len(gpt):
                dphi = np.angle(np.exp(1j * (gphi - jphi[j])))
                dr = np.hypot(geta - jeta[j], dphi)
                gm[j] = np.any((dr < 0.3) & (gpt > 20))
        sel_g = sel_j & gm[lj]
        acc["jet_const_pt_genmatched"] += np.bincount(xo[lc[sel_g]], weights=x_pt[lc[sel_g]], minlength=5)
        gz = float(a["GenVtx_z"])
        for key, col in (("pv_dz", "L1PV_z0"), ("vtx_dz", "L1Vertex_z0"), ("gtpv_dz", "L1GTPV_z0")):
            v = ak.to_numpy(a[col])
            acc[key].append(float(v[0] - gz) if len(v) else np.nan)

# summarise
n = acc["n_events"]
iv = np.array(acc["inter_n_charged_acc"]); ish = np.array(acc["inter_is_hard"]).astype(bool)
sp = np.array(acc["inter_sumpt_acc"]); ntr = np.array(acc["inter_n_prompt_tracks"])
n1 = np.array(acc["inter_n_charged_1"]); share = np.array(acc["inter_vz_share_mode"])
res = {
    "file": fn, "n_events": n,
    "intime_interactions_per_event": {"mean": float(np.mean(acc["n_intime_interactions"])),
                                      "min": int(np.min(acc["n_intime_interactions"])),
                                      "max": int(np.max(acc["n_intime_interactions"]))},
    "pileup_interaction": {
        "n": int((~ish).sum()),
        "charged_pt2_eta24_mean": float(iv[~ish].mean()),
        "charged_pt2_eta24_quantiles_50_90_99": np.quantile(iv[~ish], [0.5, 0.9, 0.99]).tolist(),
        "share_with_zero": float((iv[~ish] == 0).mean()),
        "sumpt_pt2_eta24_mean": float(sp[~ish].mean()),
        "sumpt_quantiles_50_90_99_999": np.quantile(sp[~ish], [0.5, 0.9, 0.99, 0.999]).tolist(),
        "charged_pt1_eta25_mean": float(n1[~ish].mean()),
        "prompt_tracks_mean": float(ntr[~ish].mean()),
        "prompt_tracks_quantiles_50_90_99": np.quantile(ntr[~ish], [0.5, 0.9, 0.99]).tolist(),
        "share_with_no_track": float((ntr[~ish] == 0).mean()),
        "track_share_from_top10pct_sumpt_interactions": float(
            ntr[~ish][sp[~ish] >= np.quantile(sp[~ish], 0.9)].sum() / max(ntr[~ish].sum(), 1)),
        "vz_mode_share_median": float(np.nanmedian(share[~ish])),
    },
    "hard_interaction": {"charged_pt2_eta24_mean": float(iv[ish].mean()), "sumpt_mean": float(sp[ish].mean()),
                         "prompt_tracks_mean": float(ntr[ish].mean())},
    "prompt_tracks_per_event": dict(zip(["hard", "intime_pileup", "out_of_time", "no_particle"],
                                        (acc["trk_origin"] / n).tolist())),
    "extended_tracks_per_event": dict(zip(["hard", "intime_pileup", "out_of_time", "no_particle"],
                                          (acc["ext_origin"] / n).tolist())),
    "hard_prompt_track_particle_class": acc["hard_trk_genclass"],
    "puppi_prompt_per_event": {
        "n_candidates": acc["puppi_n"] / n, "n_pfcand_table": acc["pfcand_n"] / n,
        "n_pfcand_charged": acc["pfcand_n_charged"] / n,
        "charged_n": dict(zip(["hard", "intime_pileup", "out_of_time", "no_particle"],
                              (acc["puppi"]["n_charged"] / n).tolist())),
        "charged_pt": dict(zip(["hard", "intime_pileup", "out_of_time", "no_particle"],
                               (acc["puppi"]["pt_charged"] / n).tolist())),
        "charged_n_weight_gt0": dict(zip(["hard", "intime_pileup", "out_of_time", "no_particle"],
                                         (acc["puppi"]["n_charged_w"] / n).tolist())),
        "charged_pt_weighted": dict(zip(["hard", "intime_pileup", "out_of_time", "no_particle"],
                                        (acc["puppi"]["pt_charged_w"] / n).tolist())),
        "neutral": {k: v / n for k, v in acc["puppi_neutral"].items()},
    },
    "sc4ng_jets_pt30_eta24_constituent_weighted_pt_share": dict(zip(
        ["hard_charged", "intime_pileup_charged", "out_of_time_charged", "charged_no_particle", "neutral"],
        (acc["jet_const_pt"] / acc["jet_const_pt"].sum()).tolist())),
    "same_genmatched": dict(zip(
        ["hard_charged", "intime_pileup_charged", "out_of_time_charged", "charged_no_particle", "neutral"],
        (acc["jet_const_pt_genmatched"] / acc["jet_const_pt_genmatched"].sum()).tolist())),
}
for key in ("pv_dz", "vtx_dz", "gtpv_dz"):
    d = np.abs(np.array(acc[key]))
    res[key + "_to_GenVtx"] = {"share_lt_0.15cm": float(np.nanmean(d < 0.15)), "share_lt_0.5cm": float(np.nanmean(d < 0.5)),
                                "median_cm": float(np.nanmedian(d))}
json.dump(res, open(out, "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
