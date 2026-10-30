"""eval_refitq/tagger_sp input sets: the exact inputs of each set in both tiers (no duplicated input), and the
filter that keeps prediction files of other inputs (e.g. the former duplicate vtxpv_dxy) out of the trial selection
and the analysis."""
import importlib.util
import pathlib

import pytest

from ngtagger.data.features import FEATURE_GROUPS, resolve_feature_groups

_COMMON = pathlib.Path(__file__).resolve().parents[1] / "eval_refitq" / "tagger_sp" / "common.py"


def _common(monkeypatch, tier):
    monkeypatch.setenv("TAGGER_SP_TIER", tier)
    spec = importlib.util.spec_from_file_location(f"tagger_sp_common_{tier}", _COMMON)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BASELINE = ["pt", "pt_rel", "pt_log", "deta", "dphi", "mass", "isPhoton", "isElectronPlus", "isElectronMinus",
            "isMuonPlus", "isMuonMinus", "isNeutralHadron", "isChargedHadronPlus", "isChargedHadronMinus", "z0", "dxy",
            "isfilled", "puppiweight", "emid", "quality"]
TRACK = ["trk_rInv", "trk_tanL", "trk_z0", "trk_d0", "trk_chi2XYRed", "trk_chi2ZRed", "trk_chi2BendRed",
         "trk_trkMVA1", "vtxpv_dz", "trk_sig_d0", "trk_sig_z0", "trk_nITHits"]
HEADS = {"slim": ["trkhead_clean", "trkhead_d0", "trkhead_z0", "trkhead_tanl", "trkhead_rinv", "trkhead_phi"],
         "canonical": ["trkmva_clean", "trkmva_d0acc", "trkmva_z0acc", "trkmva_log_sd0", "trkmva_log_sz0"]}


def test_no_group_holds_vtxpv_dxy():
    assert not any("vtxpv_dxy" in v for v in FEATURE_GROUPS.values())
    assert "vertexdxy_pv" not in FEATURE_GROUPS


@pytest.mark.parametrize("tier", ["slim", "canonical"])
def test_input_sets(monkeypatch, tier):
    C = _common(monkeypatch, tier)
    want = {"baseline": BASELINE, "track": BASELINE + TRACK, "trackmva": BASELINE + TRACK + HEADS[tier],
            "heads": BASELINE + HEADS[tier]}
    for v, names in want.items():
        assert resolve_feature_groups(C.VARIANTS[v]) == names, v
    assert [len(x) for x in want.values()] == ([20, 32, 38, 26] if tier == "slim" else [20, 32, 37, 25])
    # the jet caches hold every input of every set
    allc = resolve_feature_groups(C.GROUPS_ALL)
    assert all(set(resolve_feature_groups(C.VARIANTS[v])) <= set(allc) for v in want)


def test_stale_reason(monkeypatch):
    C = _common(monkeypatch, "slim")
    monkeypatch.setattr(C, "built_samples", lambda mask: ["ttbar"])
    cur = resolve_feature_groups(C.VARIANTS["track"])
    old = cur[:28] + ["vtxpv_dxy"] + cur[28:]          # the former "+ track" list: vtxpv_dxy before vtxpv_dz
    assert C.stale_reason("track", "AAAA", {"samples": ["ttbar"], "features": cur}) is None
    assert C.stale_reason("track", "AAAA", {"samples": ["ttbar"], "features": old}) is not None
    assert C.stale_reason("track", "AAAA", {"samples": ["ttbar", "htt"], "features": cur}) is not None
