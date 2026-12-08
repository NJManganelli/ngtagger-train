"""The disc extension of the SmartPixels omnibus, on synthetic inputs.

Pins the pieces that decide WHICH surfaces a refit visits and how they are named:
the mask semantics (character k = ILk AND IDk), the disc-plane crossing, the
producer's path order with its traversed-surface count, the visit sequence, the
combination count over surface codes 11-14 (an 8-way key packing once merged
disc crossings into the next track), the ParameterSets parser, the sigma-table
lookup and the monitor-summary diff.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

import numpy as np
import pytest

from ngtagger.data import spix_nano as SPN

_DIR = pathlib.Path(__file__).resolve().parents[1] / "eval_refitq" / "combinatorics"
sys.path.insert(0, str(_DIR))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, _DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def OP():
    return _load("ot_projection")


@pytest.fixture(scope="module")
def RP():
    return _load("ot_refit_projection")


@pytest.fixture(scope="module")
def OSU():
    return _load("omnibus_support")


@pytest.fixture(scope="module")
def om():
    return _load("spix_combinatorics_omnibus")


def test_mask_surfaces():
    assert SPN.mask_surfaces("AAAA") == (1, 2, 3, 4, 11, 12, 13, 14)
    assert SPN.mask_surfaces("AIAI") == (1, 3, 11, 13)
    assert SPN.mask_surfaces("IIII") == ()
    with pytest.raises(ValueError):
        SPN.mask_surfaces("AAA")
    assert SPN.is_disc_surface(np.array([1, 4, 11, 14])).tolist() == [False, False, True, True]
    assert [SPN.surface_name(s) for s in SPN.SP_SURFACES] == \
        ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]


def _geo():
    """A toy geometry: layers at r = 3, 6 (|z| <= 20) and discs at |z| = 25, 32 (r 3-16)."""
    return {"surfaces": (1, 2, 11, 12), "R": {1: 3.0, 2: 6.0}, "halfZ": {1: 20.0, 2: 20.0},
            "Z": {11: 25.0, 12: 32.0}, "rext": {11: (3.0, 16.0), 12: (3.0, 16.0)}}


def _helix(rinv, phi, tanl, z0, d0):
    return np.array([[rinv, phi, tanl, z0, d0]], float)


def test_disc_plane_crossing(OP):
    a = _helix(1e-4, 0.3, 2.0, 1.0, 0.0)
    s = OP.disc_s(a, 25.0)[0]
    p, _ = OP.helix_at(a, np.array([s]))
    assert p[0, 2] == pytest.approx(25.0)            # lands on the plane on its own side
    a_back = _helix(1e-4, 0.3, -2.0, 1.0, 0.0)
    p, _ = OP.helix_at(a_back, OP.disc_s(a_back, 25.0))
    assert p[0, 2] == pytest.approx(-25.0)
    assert np.isnan(OP.disc_s(_helix(1e-4, 0.3, 0.0, 1.0, 0.0), 25.0)[0])   # parallel to the disc
    # a soft track that turns back before the plane: no crossing
    assert np.isnan(OP.disc_s(_helix(0.05, 0.3, 0.05, 0.0, 0.0), 25.0)[0])


def test_path_order_and_traversed(OP, RP):
    geo = _geo()
    # forward track (eta ~ 1.9): IL1 at z ~ 9.5 (traversed), IL2 at z ~ 19 (traversed),
    # the discs at r ~ 7.9 and 10.1 (traversed)
    fwd = _helix(1e-4, 0.3, 3.2, 0.0, 0.0)
    P = RP.surface_path(fwd, geo)
    assert P["codes"][0].tolist() == [1, 2, 11, 12]
    assert P["nT"][0].tolist() == [1, 2, 3, 4]                      # insertion order 1, 2, 11, 12
    # very forward (eta ~ 2.6): IL2 crossed beyond its |z| extent -> on the path, not traversed
    vf = _helix(1e-4, 0.3, 6.5, 0.0, 0.0)
    P = RP.surface_path(vf, geo)
    order = P["codes"][0].tolist()
    assert order == [1, 11, 12, 2]
    nT = dict(zip(P["surfaces"], P["nT"][0].tolist()))
    assert nT[2] == nT[12]                                          # not traversed: no new material
    seq = RP.visit_sequence(P, RP.active_surfaces("AAAA"))
    assert seq[0].tolist() == [2, 12, 11, 1]                        # outside-in along the path
    seq = RP.visit_sequence(P, RP.active_surfaces("AIII"))
    assert seq[0].tolist() == [11, 1]                               # mask char 1 = IL1 + ID1
    # central track: the discs are not on its path
    cen = _helix(1e-4, 0.3, 0.2, 0.0, 0.0)
    P = RP.surface_path(cen, geo)
    assert P["codes"][0].tolist() == [1, 2, -1, -1]


def test_process_noise_counts_traversed(RP):
    a = _helix(1e-3, 0.3, 1.0, 0.0, 0.0)
    C1 = np.zeros((1, 5, 5)); C2 = np.zeros((1, 5, 5))
    t = np.array([0])
    RP.add_process_noise(a, C1, t, np.array([3]), np.array([2]), np.array([6.0]), 0.0057)
    RP.add_process_noise(a, C2, t, np.array([4]), np.array([2]), np.array([6.0]), 0.0057)
    assert np.allclose(C2, 2 * C1)                                  # two traversed surfaces = 2 theta0^2
    C3 = np.zeros((1, 5, 5))
    RP.add_process_noise(a, C3, t, np.array([2]), np.array([2]), np.array([6.0]), 0.0057)
    assert np.allclose(C3, C1)                                      # the max(1, ...) floor
    # the kink Jacobian: d(d0) = +r_s d(phi0)
    assert C1[0, 4, 1] / C1[0, 1, 1] == pytest.approx(6.0)


def test_combinations_over_disc_codes(om):
    """Two tracks, the first crossing IL1 and ID1-ID3: its disc crossings must stay
    with it (a code >= 8 once spilled into the next track's key)."""
    X = {c: [] for c in ("event", "trackIdx", "layer", "detId", "projLocalX", "projLocalY",
                         "projSigX", "projSigY")}
    K = {c: [] for c in ("event", "detId", "localX", "localY", "tpIdx")}
    det = 100
    for trk, surfs in ((0, (1, 11, 12, 13)), (1, (1,))):
        for s in surfs:
            det += 1
            for c, v in (("event", 0), ("trackIdx", trk), ("layer", s), ("detId", det), ("projLocalX", 0.0),
                         ("projLocalY", 0.0), ("projSigX", 1.0), ("projSigY", 1.0)):
                X[c].append(v)
            for i in range(2):                                      # two candidates everywhere
                for c, v in (("event", 0), ("detId", det), ("localX", 0.01 * i), ("localY", 0.0), ("tpIdx", -1)):
                    K[c].append(v)
    X = {k: np.asarray(v) for k, v in X.items()}
    X["trk_tpIdx"] = np.full(len(X["layer"]), -1)
    K = {k: np.asarray(v) for k, v in K.items()}
    combos, ntrk, _, _ = om._combinations_per_track(X, K, [2.0])
    assert ntrk == 2
    assert sorted(combos[2.0].tolist()) == [2.0, 16.0]


def test_pset_parser(OSU):
    blob = (b"<@module_edm_type=+Z(EDProducer\x00);@module_label=+Z(prodA\x00);"
            b"@module_type=+Z(L1SmartPixelsTrackProducer\x00);seedlessRefitMaxKFUpdates=+I(+8);"
            b"seedlessRefitUseAngles=+Z(alphaBeta\x00);seedlessRefitWindowDiscR=+d({0.3,0.3,0.3,0.3});"
            b"smartPixelsActiveLayers=+Z(1010\x00)>@\x00\x01"
            b"<@module_edm_type=+Z(EDProducer\x00);@module_label=+Z(tab\x00);"
            b"@module_type=+Z(L1TTTrackFlatTableProducer\x00);name=+Z(L1TSmartPixelsTrack\x00);"
            b"src=+t(prodA:Level1TTTracks)>")
    lab, p = OSU.producer_params(blob, "L1TSmartPixelsTrack")
    assert lab == "prodA"
    cfg = OSU.refit_producer_config(p)
    assert cfg == {"useAngles": "alphaBeta", "maxKFUpdates": 8, "windowDiscR": (0.3, 0.3, 0.3, 0.3)}
    assert p["smartPixelsActiveLayers"] == "1010"


def test_sigma_table(OSU, tmp_path):
    J = {"corrections": [
        {"name": n, "data": {"nodetype": "category", "input": "surface", "content": [
            {"key": 1, "value": {"nodetype": "binning", "edges": [0.0, 1.0, 12.0], "content": [0.1, 0.5]}},
            {"key": 11, "value": {"nodetype": "binning", "edges": [0.0, 2.0, 12.0], "content": [0.2, 0.9]}}]}}
        for n in ("spix_emu_alpha_sigma", "spix_emu_beta_sigma")]}
    p = tmp_path / "sigma.json"
    p.write_text(json.dumps(J))
    T = OSU.SigmaTable(str(p))
    v = T.evaluate("beta", np.array([1, 1, 11, 11, 11]), np.array([0.5, 1.5, 1.0, 3.0, 40.0]))
    assert v.tolist() == [0.1, 0.5, 0.2, 0.9, 0.9]                  # clamped above the top edge
    assert OSU.width68(np.random.default_rng(0).normal(0, 2.0, 200000)) == pytest.approx(2.0, rel=0.02)


def test_monitor_diff():
    md = _load("monitor_diff")
    A = {"provenance": {"build": "x", "created": "t0"}, "R1": {"OT": {"d0": 100.0, "z0": 50.0}}, "flags": ["a"],
         "R2": {"ID1": 0.9}}
    B = {"provenance": {"build": "y", "created": "t1"}, "R1": {"OT": {"d0": 110.0, "z0": 50.5}, "SP": {"d0": 1.0}},
         "flags": ["a"], "R2": {"ID1": None}}
    prov, ch, only_a, only_b = md.compare(A, B, rel=0.05)
    assert prov == [("build", "x", "y")]                             # 'created' is not a difference
    assert [c[0] for c in ch] == ["R2.ID1", "R1.OT.d0"]               # a number that became None is reported
    assert only_b == ["R1.SP.d0"] and only_a == []


def test_selection_closure(RP):
    """The producer's window + metric: box per surface, the first maxHitsPerWindow
    in readout order, lowest chi2 (first on a tie), truncation when another
    cluster of the module follows the last one kept."""
    cfg = dict(RP.PRODUCER_DEFAULTS, maxHitsPerWindow=3, useAngles="alpha")
    # crossing 0: barrel IL1 (window 0.05 x 0.45), crossing 1: disc ID2 (0.2 x 0.3)
    H = {"event": np.array([0, 0]), "detId": np.array([10, 20]), "layer": np.array([1, 12]),
         "projLocalX": np.array([0.0, 0.0]), "projLocalY": np.array([0.0, 0.0]),
         "projCotAlpha": np.array([0.0, 0.0]), "projCotBeta": np.array([0.0, 0.0])}
    #            in-window ............... out   in    in    in (4th -> truncated)
    xs = [0.04, 0.01, 0.06, 0.03, 0.0] + [0.1, 0.25, 0.15, 0.0]
    ys = [0.0, 0.0, 0.0, 0.40, 0.0] + [0.0, 0.0, 0.2, 0.31]
    K = {"event": np.zeros(9, int), "detId": np.array([10] * 5 + [20] * 4),
         "localX": np.array(xs), "localY": np.array(ys),
         "sigX": np.full(9, 0.01), "sigY": np.full(9, 0.1),
         "localCotAlpha": np.zeros(9), "localCotBeta": np.zeros(9),
         "sigAlpha": np.ones(9), "sigBeta": np.ones(9),
         "hasAlpha": np.ones(9, np.uint8), "hasBeta": np.ones(9, np.uint8)}
    sc = RP.selection_closure(H, K, np.array([0]), cfg)
    # IL1: clusters 0, 1, 3 in window (2 is beyond 0.05), the 3rd kept is row 3 and row 4
    # follows -> truncated; the best is row 1 (dx 0.01)
    assert sc["mult"].tolist() == [3, 2]
    assert sc["truncated"].tolist() == [True, False]
    assert sc["best"].tolist() == [1, 5]


def test_track_parameter_residuals(om):
    """R1's residual conventions: pT relative, phi0 wrapped, cotTheta = sinh(eta),
    the q/pT pull through rInv."""
    TP = {"pt": np.array([4.0]), "eta": np.array([0.5]), "phi0": np.array([3.1]), "d0": np.array([0.001]),
          "z0": np.array([1.0]), "charge": np.array([1.0])}
    kpt = 0.0057
    trk = {"pt": np.array([4.4]), "phi": np.array([-3.1]), "tanL": np.array([np.sinh(0.5) + 0.01]),
           "z0": np.array([1.002]), "d0": np.array([0.0015]), "rInv": np.array([kpt / 4.4]),
           "cov_rInv_rInv": np.array([1e-8]), "cov_phi_phi": np.array([1e-6]), "cov_tanL_tanL": np.array([1e-4]),
           "cov_z0_z0": np.array([1e-6]), "cov_d0_d0": np.array([1e-8])}
    R = om._param_residuals(trk, TP, np.array([0]), kpt)
    assert R["pt"][0][0] == pytest.approx(0.1)
    assert R["phi"][0][0] == pytest.approx(2 * np.pi - 6.2)          # wrapped across +-pi
    assert R["tanL"][0][0] == pytest.approx(0.01)
    assert R["d0"][1][0] == pytest.approx(0.0005 / 1e-4)
    assert R["pt"][1][0] == pytest.approx((kpt / 4.4 - kpt / 4.0) / 1e-4)


def test_sealed_files_are_dropped_by_name(OSU, tmp_path):
    """The four sealed Elements files never reach a reader: dropped by name, without being opened."""
    sealed = ["spbrgbl_AAAA_6ab5e6ec-0000.root", "spstudy_AAAA_b1b839d9-1.root", "spbrgbl_IIII_247f6fbb-2.root",
              "x_a0f854b5-3.root", "ttbar_f24.npz", "fetch_new99qs53str_ttbar_f35.npz", "htt_f14.npz",
              "all_combinations_htt_f18.npz"]
    open_ones = ["spbrgbl_AAAA_2c40250f-69b4.root", "ttbar_f11.npz", "htt_f12.npz", "displacedsusy_f24.npz",
                 "minbias_f14.npz", "ttbar_f240.npz"]
    assert all(OSU.is_sealed(f"/some/where/{n}") for n in sealed)
    assert not any(OSU.is_sealed(n) for n in open_ones)
    for n in sealed[:2] + open_ones[:2]:
        (tmp_path / n).write_bytes(b"")
    got = OSU.expand_inputs([str(tmp_path / "*.root"), str(tmp_path / "*.npz"), "", "no_such_file.root"])
    assert [pathlib.Path(f).name for f in got] == ["spbrgbl_AAAA_2c40250f-69b4.root", "ttbar_f11.npz", "no_such_file.root"]


def test_sections_and_run_order(om):
    """Every study is registered once; a study that folds another's numbers in runs after it."""
    fns = [g[1] for _, _, grp in om.SECTIONS for g in grp]
    assert len(fns) == len(set(fns)) == 31
    assert {g[3] for _, _, grp in om.SECTIONS for g in grp} <= {om.VARIANT, om.SHARED, om.MASK}
    order = om._run_order(om.SECTIONS)
    assert sorted(order) == [(si, ri) for si, (_, _, grp) in enumerate(om.SECTIONS) for ri in range(len(grp))]
    at = {om.SECTIONS[si][2][ri][1]: k for k, (si, ri) in enumerate(order)}
    for later, firsts in om.RUN_AFTER.items():
        assert all(at[f] < at[later] for f in firsts)


def test_no_refit_table_means_no_variant(om, monkeypatch):
    """A nano without the Kalman refit hit table (BR-GBL nanos) gives no variant; asking for one is an error."""
    monkeypatch.setattr(om, "_keys", lambda path: {"L1TSmartPixelsCluster_detId", "L1TSmartPixelsBRGBLTrackTrunc4744_d0"})
    assert om.select_variants(["a.root"]) == []
    with pytest.raises(SystemExit):
        om.select_variants(["a.root"], "AAAA")


def test_brgbl_statistics_and_panel(tmp_path):
    """The BR-GBL studies' ROC with its event bootstrap, the widths, and one panel written as SVG + PNG."""
    BRG = _load("omnibus_brgbl")
    rng = np.random.default_rng(3)
    label = rng.random(4000) < 0.5
    score = rng.normal(label.astype(float), 1.0)
    event = np.repeat(np.arange(400), 10)
    fpr, tpr = BRG.roc(score, label)
    assert fpr[0] == tpr[0] == 0 and fpr[-1] == pytest.approx(1) and tpr[-1] == pytest.approx(1)
    assert np.all(np.diff(fpr) >= 0) and np.all(np.diff(tpr) >= 0)
    grid = np.linspace(0.01, 1, 50)
    mid, lo, hi, auc, alo, ahi = BRG.roc_band(score, label, event, grid, nboot=30)
    assert 0.72 < auc < 0.80 and alo < auc < ahi          # two unit Gaussians one sigma apart: 0.76
    assert np.all(lo <= hi) and np.mean((lo <= mid) & (mid <= hi)) > 0.9
    x = rng.normal(0, 2.0, 20000)
    assert BRG.core(x) == pytest.approx(2.0, rel=0.05) and BRG.half95(x) == pytest.approx(3.92, rel=0.05)
    v, a, b = BRG.boot_stat(BRG.core, x, np.repeat(np.arange(2000), 10), nboot=20)
    assert a < v < b

    def draw(ax):
        BRG.style(ax)
        ax.plot(grid, mid)
    path = BRG.Panel("smoke", draw, "caption").save(str(tmp_path))
    assert path.endswith("smoke.svg") and (tmp_path / "smoke.png").stat().st_size > 1000


def test_walkthrough_helix_and_record(tmp_path):
    """The walk-through's helix (exact in d0) and its reading of one track record as extract_chain_tracks.py writes it."""
    WT = _load("omnibus_walkthrough")
    h = {"d0": 0.02, "z0": 1.0, "rInv": 0.003, "phi0": 0.4, "tanL": 0.5}
    r = np.array([3.0, 10.0])
    s = WT.s_at_r(r, h)
    assert np.allclose(WT.z_at_r(r, h), h["z0"] + h["tanL"] * s)
    assert np.allclose(WT.phi_at_r(r, dict(h, d0=0.0, rInv=0.0)), h["phi0"])       # a straight line through the origin
    assert np.isnan(WT.s_at_r(np.array([0.01]), h)[0])          # inside |d0|: not reached
    rec = {"s1_sidx": np.array([2, 2, 2, 2, 2, 2, 6, 6, 0]), "s1_cidx": np.arange(9), "s1_feat": np.zeros((9, 4), np.float32),
           "s1_rz": np.ones((9, 2), np.float32), "s1_own": np.zeros(9, bool), "s1_score": np.linspace(0.1, 0.9, 9).astype(np.float32),
           "pair_a": np.array([6, 6, -1]), "pair_b": np.array([20, 21, 20]), "pair_scores": np.array([0.2, 0.7, 0.4], np.float32)}
    c = WT.candidates(rec, 1, 2)
    assert np.isfinite(c["score"]).sum() == 5 and np.isnan(c["score"][5])          # IL3 ranks its nearest 5
    c = WT.candidates(rec, 1, 6)
    assert c["score"][0] == pytest.approx(0.7) and np.isnan(c["score"][1])         # best pair with cluster 6; cluster 7 in no pair
    assert np.isnan(WT.candidates(rec, 1, 0)["score"]).all()                       # inner surfaces are not ranked in stage 1
    meta = {"exactness": "DIFFERENT"}
    np.savez(tmp_path / "t.npz", meta=json.dumps(meta), ot=np.zeros(5), projection=np.zeros(5), fit=np.zeros(5), truth=np.zeros(11))
    with pytest.raises(SystemExit):
        WT.load_track(str(tmp_path / "t.npz"))


def test_report_figures_carry_title_and_caption():
    """The omnibus's figure records: a panel states its result (say), the legend goes below the axes unless a study
    placed it beside them on purpose, and the PNG is written with the caption (a file read alone) or without."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    OSU = _load("omnibus_support")
    with plt.rc_context(OSU.STYLE):
        fig, (a, b) = plt.subplots(1, 2)
        for ax in (a, b):
            ax.plot([0, 1], [0, 1], label="a line")
        a.legend()
        kept = b.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))
        kept._omni_keep = True
        OSU.legends_outside([a, b])
        assert a.get_legend().get_bbox_to_anchor().transformed(a.transAxes.inverted()).y0 < 0
        assert b.get_legend() is kept
        OSU.say(a, "The line  rises\nfrom 0 to 1", "What is   plotted.")
        assert a._omni == {"title": "The line rises from 0 to 1", "caption": "What is plotted."}
        rec = {"fig": fig, "name": "t_1", "caption": a._omni["caption"] + " Input: a test."}
        size = tuple(fig.get_size_inches())
        with_caption, without = OSU.figure_png(rec, True), OSU.figure_png(rec, False)
        assert with_caption[:4] == without[:4] == b"\x89PNG" and len(with_caption) > len(without)
        assert not fig.texts and tuple(fig.get_size_inches()) == size
        plt.close(fig)
    assert OSU.pct(0.934) == "93.4 %" and OSU.pct(None) == "-"
    assert OSU.span([0.5, float("nan"), 0.25], "{:.2f}") == "0.25 to 0.50" and OSU.span([1, 1]) == "1"


def test_own_on_surface_counts_crossings_without_a_module(om):
    """A crossing where nothing was accepted has no module in the stored table; whether the particle left a cluster
    there is found through (event, particle, surface)."""
    K = {"event": np.array([0, 0, 1]), "tpIdx": np.array([5, -1, 5]), "surface": np.array([1, 1, 12])}
    X = {"event": np.array([0, 0, 1, 1]), "layer": np.array([1, 2, 12, 12])}
    tp = np.array([5, 5, 5, -1])
    assert om.own_on_surface(X, K, tp).tolist() == [True, False, True, False]


def test_charge_order_is_tie_aware(om):
    """One module, 12 clusters, each the accepted own cluster of one crossing: charges 9, 8, then ten tied at 5.
    Ties in favour put a tied cluster at position 2, ties against at position 11; a cluster picked at random is
    among the four highest with probability 4 / 12."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = 12
    K = {"event": np.zeros(n, np.int64), "detId": np.full(n, 7), "charge": np.array([9.0, 8.0] + [5.0] * 10, np.float32),
         "sizeX": np.ones(n), "sizeY": np.ones(n)}
    X = {"hitAccepted": np.ones(n), "selHitClass": np.zeros(n), "layer": np.ones(n, np.int64)}
    P = {"ci": np.arange(n), "xi": np.arange(n), "is_selected": np.ones(n, bool)}
    fig, axes = plt.subplots(1, 2)
    out = {}
    om.study_charge_gate(X, K, P, axes, out)
    plt.close(fig)
    r = out["charge_gate"]
    assert r["survival_vs_topN_ties_in_favour"][4] == pytest.approx(1.0)
    assert r["survival_vs_topN"][4] == pytest.approx(2 / 12)
    assert r["survival_vs_topN_ordinary_cluster"][4] == pytest.approx(4 / 12)
    assert r["tied_with_another"] == pytest.approx(10 / 12)
    assert r["charge_median_value"]["fraction_exactly_at"] == pytest.approx(10 / 12)


def test_scenario_groups_need_a_finished_reference():
    """An overlay group is drawn only with its reference and one more finished point; a point's name is read as
    detector scenario, collection, quantization scenario and angle form."""
    BRG = _load("omnibus_brgbl")
    assert BRG.point_name("AAAA_prompt_trunc4744_both_angles_local") == ("AAAA", "prompt", "trunc4744", "both_angles_local")
    assert BRG.point_name("AAAI_extended_truncfloat") == ("AAAI", "extended", "truncfloat", "")
    done = {"AAAA_prompt_notruncfloat": "", "AAAA_prompt_onetruncfloat": "", "AAAI_prompt_truncfloat": "",
            "AAAA_extended_truncfloat": ""}
    groups = {g[0]: g[3] for g in BRG.scenario_groups(done)}
    assert groups == {"scenarios_AAAA_prompt": ["AAAA_prompt_notruncfloat", "AAAA_prompt_onetruncfloat"],
                      "scenarios_AAAI_prompt": ["AAAA_prompt_notruncfloat", "AAAI_prompt_truncfloat"]}
    assert "cap of 1 cluster" in BRG.scenario_words("AAAA_prompt_onetruncfloat", False)
    assert BRG.scenario_words("AAAI_prompt_truncfloat", True).startswith("AAAI: ")
