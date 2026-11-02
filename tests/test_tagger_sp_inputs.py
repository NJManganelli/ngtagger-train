"""eval_refitq/tagger_sp: the exact inputs of each set in both tiers (no duplicated input); the filter that keeps
prediction files of other inputs (e.g. the former duplicate vtxpv_dxy) out of the trial selection and the analysis;
the slim tier's per-sample identity, pairing and hash splits (TTbar's split unchanged)."""
import importlib.util
import pathlib
import sys

import numpy as np
import pytest

from ngtagger.data.features import FEATURE_GROUPS, resolve_feature_groups

_DIR = pathlib.Path(__file__).resolve().parents[1] / "eval_refitq" / "tagger_sp"
_COMMON = _DIR / "common.py"


def _common(monkeypatch, tier):
    monkeypatch.setenv("TAGGER_SP_TIER", tier)
    spec = importlib.util.spec_from_file_location(f"tagger_sp_common_{tier}", _COMMON)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _slimtier(monkeypatch, out):
    """slimtier.py with its own `common` (another test module may hold a different module of that name)."""
    monkeypatch.setenv("TAGGER_SP_OUT", str(out))
    C = _common(monkeypatch, "slim")
    monkeypatch.setitem(sys.modules, "common", C)
    spec = importlib.util.spec_from_file_location("tagger_sp_slimtier", _DIR / "slimtier.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return C, mod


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


# eight TTbar identities and their split hashes as computed by the first slim-tier run's code (2026-11-02)
_EV = np.array([[1, 1, 1], [1, 7, 123], [1, 40, 3999], [1, 100, 9999], [1, 3, 77], [1, 55, 5432], [1, 12, 1200],
                [1, 99, 9876]], np.int64)
_U_TEST = [0.7389329717585207, 0.36970253918450646, 0.6837410721874488, 0.6228813815351099, 0.19384306761959824,
           0.5672589078594531, 0.5226423013981004, 0.3681062968312444]
_U_VAL = [0.13630824706799882, 0.6723103764728945, 0.4054626677826625, 0.10107194554316457, 0.6358043985966866,
          0.31876644409330224, 0.25227593210190236, 0.15008102752224883]


def test_slim_ttbar_split_unchanged(monkeypatch, tmp_path):
    _, S = _slimtier(monkeypatch, tmp_path)
    assert S._u("ttbar", _EV, "test").tolist() == _U_TEST
    assert S._u("ttbar", _EV, "val").tolist() == _U_VAL
    assert S.is_test("ttbar", _EV).tolist() == [False, False, False, False, True, False, False, False]


def test_slim_htt_split_has_its_own_seeds(monkeypatch, tmp_path):
    _, S = _slimtier(monkeypatch, tmp_path)
    assert S._u("htt", _EV, "test").tolist() != _U_TEST
    rng = np.random.default_rng(1)
    ev = np.column_stack([np.ones(40000, np.int64), rng.integers(1, 5000, 40000), rng.integers(1, 10**6, 40000)])
    ev = np.unique(ev, axis=0)
    t, v = S.is_test("htt", ev), S.is_val("htt", ev)
    assert abs(t.mean() - 0.2) < 0.01 and abs(v[~t].mean() - 0.1) < 0.01 and not (t & v).any()
    # independent of TTbar's split for the same identities
    assert abs((t & S.is_test("ttbar", ev)).mean() - 0.04) < 0.005


def test_slim_pairing_and_keys_carry_the_sample(monkeypatch, tmp_path):
    C, S = _slimtier(monkeypatch, tmp_path)
    (tmp_path / "cache").mkdir()
    tt = np.array([[1, 1, 1], [1, 1, 2], [1, 2, 7]], np.int64)
    ht = np.array([[1, 1, 2], [1, 3, 9]], np.int64)                 # (1, 1, 2) repeats across the samples
    np.save(S.common_path("ttbar"), tt)
    np.save(S.common_path("htt"), ht)
    assert S.in_common("ttbar", [[1, 2, 7], [1, 3, 9]]).tolist() == [True, False]
    assert S.in_common("htt", [[1, 2, 7], [1, 3, 9]]).tolist() == [False, True]
    assert S.repeated_identities({"ttbar": tt, "htt": ht}) == {"ttbar": 1, "htt": 1}
    k = np.concatenate([C.event_key(0, 0, tt), C.event_key(1, 0, ht)])
    assert len(np.unique(k)) == 5 and C.key_sample_idx(k).tolist() == [0, 0, 0, 1, 1]
