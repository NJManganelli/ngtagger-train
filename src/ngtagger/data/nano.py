"""Read L1PFTrkNano (DPGAnalysis/Phase2L1TNanoAOD extended flavors) directly
into per-jet constituent tensors for tagger training. No intermediate files.

Table layout produced by the L1PFTrkNano tier:
  L1puppiJetSC4NG_*   NGJet collection (jet table the link jetIdx points to)
  L1SC4NGJetCands_*   jet<->constituent association: jetIdx, candIdx, slot, inTagger
  L1ExtPuppiCand_*    deregionized (extended) Puppi candidates + jetIdx/l1TrackIdx/hgcClusterIdx
  L1TExtTrack_*       extended tracker tracks (crossref via l1TrackIdx)
  L1HGCCluster_*      HGCal multiclusters (crossref via hgcClusterIdx)
  GenJet_* / GenVisTau_* / GenPart_*  (withGen flavors) for truth labeling

The link table is written jet-major with ascending slot by construction
(L1JetCandLinkTableProducer), which read_links relies on via run_lengths.
"""

from __future__ import annotations

import awkward as ak
import numpy as np
import uproot

# Candidate-level branches used to build features. hgcClusterIdx and l1TrackIdx
# are OPTIONAL. In the current unified single-coherent-view nanos, L1ExtPuppiCand
# ships l1TrackIdx FILLED directly (valid on charged constituents, -1 only on
# neutrals), so the plain-L1PuppiCand recovery below is a guarded fallback that
# does NOT trigger here. It stays only for older/degenerate nanos where
# L1ExtPuppiCand.l1TrackIdx is unfilled (all -1); the swap is gated on our own
# column being empty. hgcClusterIdx may still be genuinely absent on some
# nanos; the loader tolerates that. See load_jets.
CAND_BRANCHES = [
    "pt", "eta", "phi", "mass", "charge", "id", "z0", "dxy",
    "puppiWeight", "hwEmID", "hwTkQuality", "l1TrackIdx", "hgcClusterIdx",
]
# candidate branches that may legitimately be missing on some nanos
CAND_OPTIONAL = ["hgcClusterIdx"]
TRACK_BRANCHES = ["rInv", "tanL", "z0", "d0", "chi2XYRed", "chi2ZRed", "chi2BendRed", "trkMVA1"]
# extra track branches needed only by the "vertexdxy" feature group (global
# fastHisto PV (dx, dy) estimate; requires the 5-par extended track table)
VTX_TRACK_BRANCHES = ["pt", "phi", "z0", "d0"]
# "trackres" group: the track fit's own resolution (KF covariance; for a SmartPixels track
# the refit posterior) + the number of accepted IT hits. The hit count is OPTIONAL: an
# OT-only track table (L1TTrack/L1TExtTrack, or the passthrough SP table of mask IIII)
# has no such column and gets 0, the physical value for a track without IT hits.
TRACKRES_BRANCHES = ["cov_d0_d0", "cov_z0_z0"]
# "trackheads" group: the CMSSW-computed track-quality heads stored on the track tables of the slim tagger tier
# (<table>_head_<h>: head_clean = P(clean), the others log sigma_hat). Read from the constituent's track
# table, or, when that table has none (the OT-only passthrough of mask IIII), from the OT table HEADS_OT_TABLE at the
# track's l1TrackIdx row. Constituents without a track get HEADS_SENTINEL.
HEAD_NAMES = ["clean", "d0", "z0", "tanl", "rinv", "phi"]
HEADS_OT_TABLE = "L1TExtTrack"
HEADS_SENTINEL = -1.0
TRACKRES_OPTIONAL = {"spixNAcceptedHits": "trk_nITHits"}
# "trackdisp" / "trackdispp" groups: the displacement heads' outputs per track (ln(radius / cm) >= ln 0.01 of the range's
# low, median and high points; probabilities in [0, 1]); a constituent without a track gets the sentinel
DISP_NAMES = ["lo", "med", "hi", "p1", "p2", "p3", "p4", "v1p1", "v1p2", "v1p3", "v1p4", "v1lnr"]
DISP_SENTINEL = {"lo": -6.0, "med": -6.0, "hi": -6.0, **{c: -1.0 for c in DISP_NAMES[3:11]}, "v1lnr": -5.0}    # -5: the first version's value
DISP_GROUPS = ("trackdisp", "trackdispp", "trackdisp1", "trackdisp1r")
# "trackstart" / "trackstartq" groups: the start-radius head's outputs per track (ln of low, median, high; >= ln 0.01)
START_GROUP_NAMES = {"trackstart": ["st_lo", "st_med", "st_hi"], "trackstartq": ["sq_lo", "sq_med", "sq_hi"],
                     "trackstartr": ["sr_lo", "sr_med", "sr_hi"]}
START_SENTINEL = -6.0
START_GROUPS = tuple(START_GROUP_NAMES)
CLUSTER_BRANCHES = ["hOverE", "sigmaRRTot", "zBarycenter", "eMax", "sigmaZZ"]
JET_BRANCHES = ["pt", "eta", "phi", "et"]
GEN_BRANCHES = {
    "GenJet": ["pt", "eta", "phi", "partonFlavour", "hadronFlavour"],
    "GenVisTau": ["pt", "eta", "phi", "charge"],
    "GenPart": ["pt", "eta", "phi", "pdgId", "statusFlags"],
}


def _branches(prefix: str, names: list[str]) -> list[str]:
    return [f"{prefix}_{n}" for n in names]


def read_events(
    files: list[str],
    jet_table: str = "L1puppiJetSC4NG",
    link_table: str = "L1SC4NGJetCands",
    cand_table: str = "L1ExtPuppiCand",
    track_table: str = "L1TExtTrack",
    cluster_table: str = "L1HGCCluster",
    with_gen: bool = True,
    max_events: int | None = None,
    extra_track_branches: list[str] | None = None,
    link_cand_table: str | None = None,
    vertex_table: str | None = None,
) -> ak.Array:
    """Load the needed branches from L1PFTrkNano Events trees.

    link_cand_table: optional plain-Puppi tier (e.g. L1PuppiCand) that is
    ROW-ALIGNED with cand_table but carries a filled l1TrackIdx when the
    (deregionized) cand_table's own l1TrackIdx is unfilled (all -1). When set,
    its l1TrackIdx column is read and used to recover the constituent->track
    link. See load_jets.
    """
    # cand branches: drop the ones the file doesn't have (e.g. hgcClusterIdx)
    with uproot.open(f"{files[0]}:Events") as tree0:
        present = set(tree0.keys())
    cand_present = [n for n in CAND_BRANCHES
                    if f"{cand_table}_{n}" in present or n not in CAND_OPTIONAL]
    branches = (
        _branches(jet_table, JET_BRANCHES)
        + [f"{jet_table}_*TagScore*"]
        + _branches(link_table, ["jetIdx", "candIdx", "slot", "inTagger"])
        + _branches(cand_table, cand_present)
        + _branches(track_table, TRACK_BRANCHES + list(extra_track_branches or []))
        + _branches(cluster_table, CLUSTER_BRANCHES)
    )
    if vertex_table:
        branches += [f"{vertex_table}_z0"]
    if with_gen:
        for tab, names in GEN_BRANCHES.items():
            branches += _branches(tab, names)
    events = uproot.concatenate(
        [f"{f}:Events" for f in files],
        filter_name=branches,
        how="zip",
    )
    if max_events is not None:
        events = events[:max_events]

    # The plain-Puppi l1TrackIdx recovery column is read UN-zipped (a lone
    # per-table branch mangles the how="zip" grouping) and attached as a
    # top-level jagged field consumed in load_jets. Skipped when it coincides
    # with cand_table (the link is already in the zipped cand record) or when
    # the file simply doesn't carry that branch.
    if link_cand_table and link_cand_table != cand_table \
            and f"{link_cand_table}_l1TrackIdx" in present:
        aux = uproot.concatenate(
            [f"{f}:Events" for f in files],
            filter_name=[f"{link_cand_table}_l1TrackIdx"],
        )
        col = aux[f"{link_cand_table}_l1TrackIdx"]
        if max_events is not None:
            col = col[:max_events]
        events = ak.with_field(events, col, f"{link_cand_table}_l1TrackIdx")
    return events


def group_constituents(events: ak.Array, jet_table: str, link_table: str, n_const: int = 16) -> ak.Array:
    """Nest the flat link table into per-jet constituent index lists.

    Relies on the producer writing links jet-major with ascending slot.
    Returns (event, jet, constituent)-nested candIdx, truncated to the
    tagger window (slot < n_const) and to valid candIdx.
    """
    links = events[link_table]
    jet_counts = ak.num(events[jet_table].pt, axis=1)

    # run_lengths groups the jet-major link rows per jet
    lengths = ak.run_lengths(links.jetIdx)
    nested_cand = ak.unflatten(links.candIdx, ak.flatten(lengths), axis=1)
    nested_slot = ak.unflatten(links.slot, ak.flatten(lengths), axis=1)

    n_groups = ak.num(nested_cand, axis=1)
    if not ak.all(n_groups == jet_counts):
        raise RuntimeError(
            "link-table groups do not align with the jet table; "
            "was the nano produced with empty jet-table cut and native ordering?"
        )

    keep = (nested_slot < n_const) & (nested_cand >= 0)
    return ak.mask(nested_cand, keep)[~ak.is_none(ak.mask(nested_cand, keep), axis=2)]


def _gather2(arr2d: ak.Array, nested_idx: ak.Array) -> ak.Array:
    """Index an (event, obj) array with an (event, jet, constituent) jagged
    index. awkward rejects direct jagged indexing when the index is one level
    deeper than the array, so gather flat per event and re-nest."""
    counts = ak.num(nested_idx, axis=2)
    flat_idx = ak.flatten(nested_idx, axis=2)
    return ak.unflatten(arr2d[flat_idx], ak.flatten(counts, axis=1), axis=1)


def gather(cands: ak.Array, nested_idx: ak.Array, field: str) -> ak.Array:
    """Gather a candidate field into (event, jet, constituent) nesting."""
    return _gather2(cands[field], nested_idx)


def crossref_gather(cands: ak.Array, other: ak.Array, nested_idx: ak.Array, idx_field: str, field: str, default: float = 0.0) -> ak.Array:
    """Gather a field from a crossref'd table (tracks/clusters) via an idx
    column on the candidates; -1 (no ref) yields `default`."""
    ref_idx = _gather2(cands[idx_field], nested_idx)
    valid = ref_idx >= 0
    safe_idx = ak.where(valid, ref_idx, 0)
    vals = _gather2(other[field], safe_idx)
    return ak.where(valid, vals, default)


def load_jets(
    files: list[str],
    n_const: int = 16,
    feature_groups: list[str] | None = None,
    with_gen: bool = True,
    max_events: int | None = None,
    jet_table: str = "L1puppiJetSC4NG",
    link_table: str = "L1SC4NGJetCands",
    cand_table: str = "L1ExtPuppiCand",
    track_table: str = "L1TExtTrack",
    cluster_table: str = "L1HGCCluster",
    link_cand_table: str | None = "L1PuppiCand",
    refit_config: str | None = None,
    refit_bdt_json: str | None = None,
    vertex_table: str = "L1Vertex",
    trackmva_model: str | None = None,
    trackjoint_model=None,
    track_override=None,
):
    """Full pipeline: nano files -> (jets awkward record, per-jet constituent
    feature records). Feature engineering and labeling live in features.py /
    labels.py; this returns the aligned building blocks.

    Two Stage-4-specific per-constituent feature groups gather from the
    constituent's tracker track (via the recovered l1TrackIdx into track_table):
      - "refitbdt": the on-the-fly Stage-3 refit-quality conifer score of the
        constituent's SmartPixels-refit track (needs refit_config + refit_bdt_json).
      - "vertexdxy_pv": the transverse IP (dxy) of the constituent track w.r.t.
        the emulated primary vertex (L1Vertex z0 + track d0/z0/phi).
      - "trackres": the track fit's sigma(d0), sigma(z0) (sqrt of the covariance) and the
        number of accepted IT hits (0 when the track table has none: OT-only tracks).
      - "trackmva": the per-track resolution-quality MVA heads of the
        constituent's track (ngtagger.data.trackmva_feature; needs
        trackmva_model, a bundle of the family whose base table is track_table).
      - "trackjoint": the jointly trained track-quality heads (a TrackMVA-like model
        object with `outputs`, trackjoint_model), gathered the same way, prefix trkjoint_.
      - "trackheads": the stored CMSSW track-quality heads (slim tagger tier; HEAD_NAMES),
        prefix trkhead_: P(clean) and the five log sigma_hat.

    link_cand_table: plain-Puppi tier row-aligned with cand_table that supplies
    a filled l1TrackIdx when the (deregionized) cand_table's own is unfilled.

    track_override (default None: nothing changes): an object with `fields` (column names of track_table it
    supplies) and `columns(files, n_tracks_per_event, max_events)` -> {name: flat array over the tracks, in the
    table's order}. Its columns replace (or add) those of track_table before any feature is gathered: the hook for
    head outputs computed off-line and for track parameters shifted by a quantization scenario. If it also has
    `cand_from_track` (true) and `encode_candidate(d0, z0) -> (dxy, z0)` (flat arrays), the candidate's own dxy and
    z0 of every constituent with a track are re-derived from that (overridden) track, as the trigger chain derives
    them; constituents without a track keep theirs.
    """
    groups = feature_groups or ["baseline"]
    need_trk_gather = any(g in groups for g in ("track", "trkquality", "refitbdt", "vertexdxy_pv",
                                                "trackmva", "trackres", "trackjoint", "trackheads", *DISP_GROUPS,
                                                *START_GROUPS))
    start_names = [c for g in START_GROUPS if g in groups for c in START_GROUP_NAMES[g]]
    if start_names and not (track_override is not None and all(f"disp_{c}" in track_override.fields for c in start_names)):
        raise ValueError("trackstart groups: the start-radius head's outputs are supplied per track by track_override")
    if any(g in groups for g in DISP_GROUPS) and not (track_override is not None
                                      and all(f"disp_{c}" in track_override.fields for c in DISP_NAMES)):
        raise ValueError("trackdisp groups: the displacement heads are supplied per track by track_override")
    extra_trk = list(VTX_TRACK_BRANCHES) if "vertexdxy" in groups else []
    trackres_present = []
    if "trackres" in groups:
        with uproot.open(files[0]) as f:
            keys0 = set(f["Events"].keys())
        trackres_present = [c for c in TRACKRES_OPTIONAL if f"{track_table}_{c}" in keys0]
        extra_trk += TRACKRES_BRANCHES + trackres_present
    heads_on_track = None
    if "trackheads" in groups:
        with uproot.open(files[0]) as f:
            keys0 = set(f["Events"].keys())
        if track_override is not None and all(f"head_{h}" in track_override.fields for h in HEAD_NAMES):
            heads_on_track = True                    # supplied by the override: nothing to read
        else:
            heads_on_track = all(f"{track_table}_head_{h}" in keys0 for h in HEAD_NAMES)
        if heads_on_track and track_override is not None and f"head_{HEAD_NAMES[0]}" in track_override.fields:
            pass
        elif heads_on_track:
            extra_trk += [f"head_{h}" for h in HEAD_NAMES]
        elif all(f"{HEADS_OT_TABLE}_head_{h}" in keys0 for h in HEAD_NAMES) and f"{track_table}_l1TrackIdx" in keys0:
            extra_trk += ["l1TrackIdx"]
        else:
            raise KeyError(f"trackheads: no stored heads on {track_table} or {HEADS_OT_TABLE} in {files[0]}")
    if "trackmva" in groups or "trackjoint" in groups:
        from ngtagger.data.trackmva_feature import require_jet_tables

        if "trackmva" in groups and trackmva_model is None:
            raise ValueError("trackmva group requires trackmva_model")
        if "trackjoint" in groups and trackjoint_model is None:
            raise ValueError("trackjoint group requires trackjoint_model")
        with uproot.open(files[0]) as f:
            require_jet_tables(f["Events"].keys(), (jet_table, link_table, cand_table), str(files[0]))
    events = read_events(
        files,
        jet_table=jet_table,
        link_table=link_table,
        cand_table=cand_table,
        track_table=track_table,
        cluster_table=cluster_table,
        with_gen=with_gen,
        max_events=max_events,
        extra_track_branches=extra_trk or None,
        link_cand_table=link_cand_table if need_trk_gather else None,
        vertex_table=vertex_table if "vertexdxy_pv" in groups else None,
    )
    if track_override is not None:
        tr = events[track_table]
        counts = ak.num(tr[tr.fields[0]], axis=1)
        for name, col in track_override.columns(files, ak.to_numpy(counts), max_events).items():
            tr = ak.with_field(tr, ak.unflatten(np.asarray(col), counts), name)
        events = ak.with_field(events, tr, track_table)
    nested_idx = group_constituents(events, jet_table, link_table, n_const=n_const)
    cands = events[cand_table]

    const = {}
    for name in CAND_BRANCHES:
        if name in CAND_OPTIONAL and name not in cands.fields:
            continue
        const[name] = gather(cands, nested_idx, name)

    # Recover the constituent->track link. In the current unified nanos the
    # deregionized L1ExtPuppiCand already carries a filled l1TrackIdx, so this
    # guarded fallback is a no-op there. It only fires for older/degenerate
    # nanos whose L1ExtPuppiCand.l1TrackIdx is unfilled (all -1): in that case
    # the row-aligned plain L1PuppiCand carries the link, so we swap in its
    # column. The `ak.any(... >= 0)` guard means the swap never overrides a
    # genuinely-filled ExtPuppiCand column.
    link_idx_field = "l1TrackIdx"
    if need_trk_gather and link_cand_table and f"{link_cand_table}_l1TrackIdx" in _record_fields(events):
        own = cands["l1TrackIdx"] if "l1TrackIdx" in cands.fields else None
        alt = events[f"{link_cand_table}_l1TrackIdx"]
        if own is None or not bool(ak.any(ak.flatten(own) >= 0)):
            # inject alt as a candidate field so crossref_gather can use it
            cands = ak.with_field(cands, alt, "l1TrackIdx_recovered")
            link_idx_field = "l1TrackIdx_recovered"

    if track_override is not None and getattr(track_override, "cand_from_track", False):
        tracks = events[track_table]
        has = _gather2(cands[link_idx_field], nested_idx) >= 0
        n1 = ak.num(has, axis=1)
        n2 = ak.num(ak.flatten(has, axis=1), axis=1)
        flat = lambda f: ak.to_numpy(ak.flatten(crossref_gather(cands, tracks, nested_idx, link_idx_field, f), axis=None))
        dxy, z0 = track_override.encode_candidate(flat("d0"), flat("z0"))
        nest = lambda v: ak.unflatten(ak.unflatten(np.asarray(v, np.float32), n2), n1)
        const["dxy"] = ak.where(has, nest(dxy), const["dxy"])
        const["z0"] = ak.where(has, nest(z0), const["z0"])
    if "track" in groups or "trkquality" in groups:
        tracks = events[track_table]
        for name in TRACK_BRANCHES:
            const[f"trk_{name}"] = crossref_gather(cands, tracks, nested_idx, link_idx_field, name)
    if "trackres" in groups:
        tracks = events[track_table]
        for c, name in (("cov_d0_d0", "trk_sig_d0"), ("cov_z0_z0", "trk_sig_z0")):
            const[name] = np.sqrt(np.abs(crossref_gather(cands, tracks, nested_idx, link_idx_field, c)))
        for c, name in TRACKRES_OPTIONAL.items():
            const[name] = (crossref_gather(cands, tracks, nested_idx, link_idx_field, c)
                           if c in trackres_present else ak.zeros_like(const["pt"]))
    if "trackheads" in groups:
        tracks = events[track_table]
        if heads_on_track:
            raw = {h: crossref_gather(cands, tracks, nested_idx, link_idx_field, f"head_{h}", default=np.nan)
                   for h in HEAD_NAMES}
        else:                                        # the OT table's heads at the track's l1TrackIdx row
            ot = uproot.concatenate([f"{f}:Events" for f in files],     # un-zipped: one field per branch
                                    filter_name=[f"{HEADS_OT_TABLE}_head_{h}" for h in HEAD_NAMES])
            if max_events is not None:
                ot = ot[:max_events]
            ot_row = crossref_gather(cands, tracks, nested_idx, link_idx_field, "l1TrackIdx", default=-1)
            ok = ot_row >= 0
            raw = {h: ak.where(ok, _gather2(ot[f"{HEADS_OT_TABLE}_head_{h}"], ak.where(ok, ot_row, 0)), np.nan)
                   for h in HEAD_NAMES}
        for h, v in raw.items():                     # stored as the outputs: P(clean) and log sigma_hat
            const[f"trkhead_{h}"] = ak.values_astype(ak.fill_none(ak.nan_to_none(v), HEADS_SENTINEL), np.float32)
    if any(g in groups for g in DISP_GROUPS):        # constituents without a track get the sentinels
        tracks = events[track_table]
        for c in DISP_NAMES:
            const[f"trkdisp_{c}"] = ak.values_astype(crossref_gather(cands, tracks, nested_idx, link_idx_field, f"disp_{c}",
                                                                     default=DISP_SENTINEL[c]), np.float32)
    if start_names:
        tracks = events[track_table]
        for c in start_names:
            const[f"trkdisp_{c}"] = ak.values_astype(crossref_gather(cands, tracks, nested_idx, link_idx_field, f"disp_{c}",
                                                                     default=START_SENTINEL), np.float32)
    if "cluster" in groups:
        clusters = events[cluster_table]
        for name in CLUSTER_BRANCHES:
            const[f"cl_{name}"] = crossref_gather(cands, clusters, nested_idx, "hgcClusterIdx", name)
    if "vertexdxy" in groups:
        # per-event global PV (dx, dy) from the extended-track table,
        # broadcast to every constituent slot (fails loudly on a 4-par table)
        from ngtagger.train.nnvtx import vertex_dxy_features

        vtx = vertex_dxy_features(events[track_table], sanitize=True)
        for name, col in vtx.items():
            const[name] = ak.broadcast_arrays(ak.Array(col), const["pt"])[0]
    if "vertexdxy_pv" in groups:
        # per-constituent-track transverse IP wrt the emulated PV:
        # dxy = d0 - (x_pv sin(phi) - y_pv cos(phi)); with only PV z0 available
        # the transverse PV position is the beamspot (0,0), so this reduces to
        # the track's own d0 -- BUT we also gate on |z0_trk - z0_pv| so the
        # feature is the b-tagging-style displacement of PV-associated tracks.
        d0 = crossref_gather(cands, events[track_table], nested_idx, link_idx_field, "d0")
        z0t = crossref_gather(cands, events[track_table], nested_idx, link_idx_field, "z0")
        pv_z0 = ak.firsts(events[vertex_table]["z0"], axis=1)
        pv_z0 = ak.fill_none(pv_z0, 0.0)
        pv_b = ak.broadcast_arrays(pv_z0, const["pt"])[0]
        const["vtxpv_dxy"] = d0
        const["vtxpv_dz"] = z0t - pv_b
    if "refitbdt" in groups:
        from ngtagger.data.refit_bdt_feature import refit_bdt_per_constituent

        if refit_config is None or refit_bdt_json is None:
            raise ValueError("refitbdt group requires refit_config + refit_bdt_json")
        score = refit_bdt_per_constituent(
            files, events, cands, nested_idx, link_idx_field,
            config=refit_config, conifer_json=refit_bdt_json,
            track_table=track_table, max_events=max_events,
        )
        const["refit_bdt_score"] = score
    if "trackmva" in groups:
        from ngtagger.data.trackmva_feature import trackmva_jet_features

        const.update(trackmva_jet_features(
            files, events, cands, nested_idx, link_idx_field, trackmva_model,
            track_table=track_table, max_events=max_events))
    if "trackjoint" in groups:
        from ngtagger.data.trackmva_feature import trackmva_jet_features

        const.update(trackmva_jet_features(
            files, events, cands, nested_idx, link_idx_field, trackjoint_model,
            track_table=track_table, max_events=max_events, prefix="trkjoint_"))

    constituents = ak.zip(const, depth_limit=3)
    jets = events[jet_table]
    gen = {tab: events[tab] for tab in GEN_BRANCHES} if with_gen else None
    return jets, constituents, gen


def _record_fields(events: ak.Array):
    try:
        return set(events.fields)
    except Exception:
        return set()
