"""Per-constituent feature engineering: mirrors upstream TrainTagger
baseline_hardware_inputs, computed from L1PFTrkNano candidate + jet tables
(jet-relative quantities recomputed here from the link structure).

ParticleType convention (l1t::PFCandidate::id() stored in L1*PuppiCand_id):
  ChargedHadron=0, Electron=1, NeutralHadron=2, Photon=3, Muon=4
"""

from __future__ import annotations

import awkward as ak
import numpy as np

# Composable feature groups: select via data_config.feature_groups, e.g.
#   feature_groups: [baseline]                      # upstream hardware inputs
#   feature_groups: [baseline, track]               # + track-word floats
#   feature_groups: [baseline, track, trkquality]   # + trkquality BDT score
#   feature_groups: [baseline, cluster]             # + HGCal cluster shapes
FEATURE_GROUPS = {
    "baseline": [
        "pt", "pt_rel", "pt_log", "deta", "dphi", "mass",
        "isPhoton", "isElectronPlus", "isElectronMinus", "isMuonPlus", "isMuonMinus",
        "isNeutralHadron", "isChargedHadronPlus", "isChargedHadronMinus",
        "z0", "dxy", "isfilled", "puppiweight", "emid", "quality",
    ],
    "track": [
        "trk_rInv", "trk_tanL", "trk_z0", "trk_d0",
        "trk_chi2XYRed", "trk_chi2ZRed", "trk_chi2BendRed",
    ],
    # the constituent track's fit resolution + accepted IT hits (nano.TRACKRES_*; the same
    # slots for OT-only and SmartPixels tracks, 0 IT hits for OT-only)
    "trackres": ["trk_sig_d0", "trk_sig_z0", "trk_nITHits"],
    # the track-quality GBDT score as a separate, composable input option
    "trkquality": ["trk_trkMVA1"],
    "cluster": ["cl_hOverE", "cl_sigmaRRTot", "cl_absZBarycenter", "cl_eMax", "cl_sigmaZZ"],
    # global fastHisto PV transverse position + significance, one value per
    # event broadcast to every constituent slot (computed at dataset-build
    # time from the extended-track table via ngtagger.train.nnvtx; needs
    # 5-parameter d0, i.e. track_table=L1TExtTrack)
    "vertexdxy": ["vtx_dx", "vtx_dy", "vtx_dxsig", "vtx_dysig"],
    # the constituent track's longitudinal offset from the emulated PV (track z0 - the first L1Vertex z0); 0 for a
    # constituent without a track.
    # Until 2026-10-30 this group was "vertexdxy_pv" and also held vtxpv_dxy: L1 has no transverse PV position
    # (the beamspot is taken as (0, 0)), so that was the track's own d0, a copy of trk_d0. Removed as a duplicate.
    "vertexdz_pv": ["vtxpv_dz"],
    # Stage-4 on-the-fly refit-quality BDT score: the constituent's SmartPixels
    # refit track scored by the deployed Stage-3 conifer (0 for tracks without
    # a refit / neutral constituents).
    "refitbdt": ["refit_bdt_score"],
    # on-the-fly per-track resolution-quality MVAs (ngtagger.train.trackmva) of
    # the constituent's track; -1 (trackmva_feature.SENTINEL) for no track
    "trackmva": ["trkmva_clean", "trkmva_d0acc", "trkmva_z0acc", "trkmva_log_sd0", "trkmva_log_sz0"],
    # jointly trained six-head track-quality BDTs (eval_refitq/tagger_sp/joint_heads.py; a model with
    # `outputs` = these heads, gathered like "trackmva"); -1 for no track
    "trackjoint": ["trkjoint_clean", "trkjoint_d0", "trkjoint_z0", "trkjoint_tanl", "trkjoint_rinv", "trkjoint_phi"],
    # the CMSSW-computed reference track-quality heads stored in the slim tagger tier (<track table>_head_*): P(clean)
    # and log sigma_hat of d0, z0, tanL, 1/R, phi (heads_cmssw/SPEC.md); -1 for no track
    "trackheads": ["trkhead_clean", "trkhead_d0", "trkhead_z0", "trkhead_tanl", "trkhead_rinv", "trkhead_phi"],
    # per-track displacement heads, second version (eval_refitq/spixbits/displacement.py), supplied per track through
    # load_jets(track_override=...). "trackdisp": the production-radius range, ln(max(r, 0.01 cm)) of its low (16 %),
    # median and high (84 %) points; "trackdispp": P(class >= k), k = 1..4 (class = crossed active surfaces inside the
    # production radius; P(class >= 4) is 0 in a detector scenario with three active letters)
    "trackdisp": ["trkdisp_lo", "trkdisp_med", "trkdisp_hi"],
    "trackdispp": ["trkdisp_p1", "trkdisp_p2", "trkdisp_p3", "trkdisp_p4"],
    # the FIRST version's class probabilities alone, P(production radius >= 2.85, 5.95, 10.3, 14.5 cm), without its
    # regressed ln r: a test of where the first version's tagger gain came from
    "trackdisp1": ["trkdisp_v1p1", "trkdisp_v1p2", "trkdisp_v1p3", "trkdisp_v1p4"],
    # and the first version's regressed ln(production radius / cm) alone (the other half of the same test)
    "trackdisp1r": ["trkdisp_v1lnr"],
    # the start-radius head (third version; eval_refitq/spixbits/start_radius.py): ln of the low (16 %), median and high
    # (84 %) points of the start radius, floor 0.01 cm; "trackstart": the cumulative form, "trackstartq": the quantile form
    "trackstart": ["trkdisp_st_lo", "trkdisp_st_med", "trkdisp_st_hi"],
    "trackstartq": ["trkdisp_sq_lo", "trkdisp_sq_med", "trkdisp_sq_hi"],
    # "trackstartr": the cumulative form in its REDUCED form (no per-surface inputs), the only one a quantization-scenario
    # run can be given (the parametrization emulates no per-surface quantities)
    "trackstartr": ["trkdisp_sr_lo", "trkdisp_sr_med", "trkdisp_sr_hi"],
}


def resolve_feature_groups(groups: list[str]) -> list[str]:
    names: list[str] = []
    for g in groups:
        if g not in FEATURE_GROUPS:
            raise KeyError(f"unknown feature group '{g}'; known: {sorted(FEATURE_GROUPS)}")
        for n in FEATURE_GROUPS[g]:
            if n not in names:
                names.append(n)
    return names


def _dphi(phi1, phi2):
    d = phi1 - phi2
    return (d + np.pi) % (2 * np.pi) - np.pi


def build_features(jets: ak.Array, constituents: ak.Array, n_const: int = 16,
                   feature_groups: list[str] | None = None):
    """Build the (n_jets, n_const, n_features) tensor.

    jets: (event, jet) records; constituents: (event, jet, cand) records
    aligned with jets. Returns (X float32 array, feature name list).
    """
    names = resolve_feature_groups(feature_groups or ["baseline"])
    c = constituents
    pid = c["id"]
    charge = c["charge"]

    feats = {
        "pt": c.pt,
        "pt_rel": ak.where(ak.broadcast_arrays(jets.pt, c.pt)[0] > 0, c.pt / ak.broadcast_arrays(jets.pt, c.pt)[0], 0.0),
        "pt_log": np.log(ak.where(c.pt > 0, c.pt, 1.0)),
        "deta": c.eta - ak.broadcast_arrays(jets.eta, c.eta)[0],
        "dphi": _dphi(c.phi, ak.broadcast_arrays(jets.phi, c.phi)[0]),
        "mass": c.mass,
        "isPhoton": pid == 3,
        "isElectronPlus": (pid == 1) & (charge > 0),
        "isElectronMinus": (pid == 1) & (charge < 0),
        "isMuonPlus": (pid == 4) & (charge > 0),
        "isMuonMinus": (pid == 4) & (charge < 0),
        "isNeutralHadron": pid == 2,
        "isChargedHadronPlus": (pid == 0) & (charge > 0),
        "isChargedHadronMinus": (pid == 0) & (charge < 0),
        "z0": c.z0,
        "dxy": c.dxy,
        "puppiweight": c.puppiWeight,
        "emid": c.hwEmID,
        "quality": c.hwTkQuality,
    }
    for n in names:
        if n.startswith(("trk_", "cl_", "vtx_", "vtxpv_", "refit_", "trkmva_", "trkjoint_", "trkhead_", "trkdisp_")):
            if n == "cl_absZBarycenter":
                feats[n] = abs(c["cl_zBarycenter"])
            else:
                feats[n] = c[n]

    # flatten jets across events, pad candidate axis to n_const
    n_feat = len([n for n in names if n != "isfilled"])
    flat = {k: ak.flatten(v, axis=1) for k, v in feats.items() if k in names}
    padded = {k: ak.fill_none(ak.pad_none(v, n_const, axis=1, clip=True), 0.0) for k, v in flat.items()}

    isfilled = ak.fill_none(
        ak.pad_none(ak.ones_like(ak.flatten(c.pt, axis=1)), n_const, axis=1, clip=True), 0.0
    )

    columns = []
    for name in names:
        columns.append(ak.to_numpy(isfilled if name == "isfilled" else padded[name]).astype(np.float32))
    X = np.stack(columns, axis=-1)
    assert X.shape[1:] == (n_const, n_feat + 1), X.shape
    return X, list(names)
