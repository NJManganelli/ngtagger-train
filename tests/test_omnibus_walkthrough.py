"""The animated walk-throughs of the BR-GBL companion: what must stay the same from frame to frame.

Pinned on a synthetic track record (and on the seven example tracks where their files are on this machine):
no cluster vanishes between frames, in either view, and none moves; a cluster that failed a selection stays
faded; the legend has the same entries in the same order on every frame; the box of fit quality and track-MVA
outputs has the same lines, with a dash until a value exists; a score label, once drawn, stays where it is.
Also the own-against-unmatched separation of the cluster-angle figures.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

_DIR = pathlib.Path(__file__).resolve().parents[1] / "eval_refitq" / "combinatorics"
sys.path.insert(0, str(_DIR))
import omnibus_brgbl as BRG  # noqa: E402
import omnibus_walkthrough as WT  # noqa: E402

FRAMES = range(len(WT.STAGES))


def synthetic_track():
    """A barrel track with every state in it: IL3 ranks 3 of 4 clusters, IL4 one; IL1 keeps 3 of 5 clusters in the
    narrowed window and takes its second choice into the fit; IL2's top choice is left out of the fit; the particle
    has one cluster outside every window."""
    helix = dict(zip(WT.PAR, (0.002, 0.1, 0.003, 0.5, 0.4)))
    radius = np.array(WT.BARREL_R)
    surface1 = np.repeat([0, 1, 2, 3], [5, 3, 4, 2]).astype(np.int8)
    cidx1 = np.arange(100, 114, dtype=np.int32)
    feat1 = np.zeros((14, 4), np.float32)
    feat1[:, 0] = np.linspace(-0.03, 0.03, 14)
    feat1[:, 1] = np.linspace(0.2, -0.2, 14)
    score1 = np.full(14, -1.0, np.float32)
    score1[8:11], score1[12] = (0.9, 0.3, 0.02), 0.95            # IL3: three of four ranked; IL4: the nearest one
    in5 = np.array([0, 1, 2, 5, 6])                              # three clusters of IL1 and two of IL2 in the narrowed window
    rec = {"meta": {"name": "synthetic", "nano": "none.root", "run": 1, "lumi": 1, "event": 1, "ot_table": "L1TTrack", "ot_track": 0,
                    "collection": "prompt", "point": "synthetic", "exactness": "EXACT", "price": 50.0, "score threshold": 0.1,
                    "pair threshold": 0.3},
           "pt": 5.0, "eta": 0.39, "ot": np.array(list(helix.values())), "projection": np.array(list(helix.values())) + 1e-4,
           "h_ot": helix, "h_step1": {**helix, "d0": 0.003}, "h_fit": {**helix, "d0": 0.0025}, "h_true": {**helix, "d0": 0.0024},
           "truth": np.r_[1.0, 1.0, list(helix.values()), 0.0, 0.0, 0.01, 0.0],
           "window1": np.column_stack([np.full(8, 0.05), np.full(8, 0.3), np.r_[radius, radius], np.ones(8), np.ones(8)]),
           "window5": np.column_stack([np.full(8, 0.02), np.full(8, 0.1), np.r_[radius, radius]]),
           "cross1": np.arange(8) < 4, "cross2": np.arange(8) < 2, "nwin1": np.array([9, 3, 4, 2, 0, 0, 0, 0]),
           "nwin2": np.array([3, 2, 0, 0, 0, 0, 0, 0]),
           "s1_sidx": surface1, "s1_cidx": cidx1, "s1_feat": feat1, "s1_rz": np.column_stack([radius[surface1], np.zeros(14)]),
           "s1_phi": np.full(14, 0.5), "s1_score": score1, "s1_own": np.zeros(14, bool),
           "s5_sidx": surface1[in5], "s5_cidx": cidx1[in5], "s5_fot": feat1[in5, :2], "s5_rz": np.column_stack([radius[surface1[in5]], np.zeros(5)]),
           "s5_phi": np.full(5, 0.5), "s5_score": np.array([0.8, 0.6, 0.01, 0.7, 0.05], np.float32),
           "own_cidx": np.array([100, 105, 108, 112, 999]), "own_surface": np.array([0, 1, 2, 3, 3], np.int8),
           "own_u": np.r_[feat1[[0, 5, 8, 12], 0], 0.04], "own_v": np.r_[feat1[[0, 5, 8, 12], 1], 0.25],
           "own_r": radius[[0, 1, 2, 3, 3]], "own_phi": np.full(5, 0.5), "own_z": np.zeros(5),
           "kept_cidx": np.array([101, 105, 108, 112]), "kept_surface": np.array([0, 1, 2, 3], np.int8),
           "kept_u": feat1[[1, 5, 8, 12], 0], "kept_v": feat1[[1, 5, 8, 12], 1], "kept_r": radius, "kept_phi": np.full(4, 0.5),
           "kept_z": np.zeros(4),
           "outer_top_cidx": np.array([-1, -1, 108, 112, -1, -1, -1, -1]),
           "inner_top_cidx": np.array([100, 105] + [np.nan] * 6), "inner_second_cidx": np.array([101, 106] + [np.nan] * 6),
           "in_fit": np.array([True, False, True, True, False, False, False, False]),
           "s1": np.array([0.8, 0.7, 0.9, 0.95] + [np.nan] * 4), "s2": np.array([0.6, 0.05, 0.3] + [np.nan] * 5),
           "pair_type": 0, "pair_score": np.nan, "pair_a": np.zeros(0, np.int32), "pair_b": np.zeros(0, np.int32),
           "pair_scores": np.zeros(0, np.float32),
           "step1_chi2": 1.5, "step1_nouter": 2, "check_fired": False, "check_surface": -1, "projection_nouter": 2, "chi2": 3.2,
           "kept_comb": 3, "nskip": 1, "var_tab": np.full(5, 1e-6), "mva_found": True, "mva_board": 2.1, "mva_start_net": 0.02,
           "mva_start_tree": 0.03, "mva_corr": np.array(list(helix.values()))}
    return rec


def example_tracks():
    names = [ex["name"] for ex in json.load(open(WT.EXAMPLES))["tracks"]]
    return [pytest.param(n, marks=pytest.mark.skipif(not os.path.exists(WT.track_file(n)), reason="the chain re-run files are not here"))
            for n in names]


@pytest.fixture(params=["synthetic"] + example_tracks())
def rec(request):
    return synthetic_track() if request.param == "synthetic" else WT.load_track(WT.track_file(request.param))


def drawn(fig, rec, frame):
    """What a frame shows: per view the drawn clusters (state, x, y), the legend's texts, the box's lines, the score labels."""
    WT.draw_frame(fig, rec, frame)
    clusters = {}
    for ax in fig.axes:
        for coll in ax.collections:
            gid = coll.get_gid() or ""
            if gid.startswith("clusters:"):
                _, view, state = gid.split(":")
                clusters.setdefault(view, []).extend((int(state), float(x), float(y)) for x, y in coll.get_offsets())
    labels = sorted((t.get_gid(), t.get_text(), tuple(np.round(t.get_position(), 6))) for ax in fig.axes for t in ax.texts
                    if (t.get_gid() or "").startswith("score label"))
    return {"clusters": clusters, "legend": [t.get_text() for t in fig.legends[0].get_texts()], "labels": labels,
            "legend anchor": fig.legends[0].get_bbox_to_anchor().bounds, "texts": [t.get_text() for t in fig.texts]}


@pytest.fixture
def frames(rec):
    fig = plt.figure(figsize=WT.FIGSIZE)
    out = [drawn(fig, rec, f) for f in FRAMES]
    plt.close(fig)
    return out


def test_every_cluster_on_every_frame(rec, frames):
    n = len(WT.cluster_table(rec)["cidx"])
    assert n > 0
    for f in FRAMES:
        for view in ("r-phi", "r-z"):
            assert len(frames[f]["clusters"][view]) == n, (f, view)
    # from the first zoomed frame on, no cluster moves
    for view in ("r-phi", "r-z"):
        place = sorted((x, y) for _, x, y in frames[1]["clusters"][view])
        for f in FRAMES[2:]:
            assert sorted((x, y) for _, x, y in frames[f]["clusters"][view]) == place, (f, view)


def test_a_cluster_that_failed_stays_faded(rec):
    T = WT.cluster_table(rec)
    states = np.array([WT.cluster_states(T, f) for f in FRAMES])
    assert states.shape == (len(FRAMES), len(T["cidx"]))
    assert (states[:WT.F_OUTER] == WT.NEAR).all()                          # before the first ranking nothing is selected
    failed = states == WT.NOT_CHOSEN
    assert (failed[1:] >= failed[:-1]).all()
    assert not np.isin(states[:WT.F_FIT], (WT.FIT, WT.DROPPED)).any()      # the fit's states only from the fit's frame on
    assert (states[WT.F_FIT:] != WT.NEAR).all() and (states[WT.F_FIT:] != WT.RANKED).all()
    assert ((states[-1] == WT.FIT) == T["fit"]).all()


def test_the_synthetic_track_shows_every_state():
    rec = synthetic_track()
    T = WT.cluster_table(rec)
    assert len(T["cidx"]) == 15                                            # 14 window clusters + the own cluster outside every window
    seen = {int(s) for f in FRAMES for s in WT.cluster_states(T, f)}
    assert seen == set(range(len(WT.STATE_WORDS)))
    last = dict(zip(T["cidx"].tolist(), WT.cluster_states(T, WT.F_MVA).tolist()))
    assert last[101] == WT.FIT and last[100] == WT.DROPPED                 # IL1: the second choice is in the fit, the top is not
    assert last[105] == WT.DROPPED and last[106] == WT.DROPPED             # IL2 left out of the fit
    assert last[999] == WT.NOT_CHOSEN and last[103] == WT.NOT_CHOSEN


def test_disc_pair_scores():
    """ID3 + ID4 chosen as a pair: a disc cluster carries the best score of a choice it belongs to, and the labels are
    the three highest-scoring choices of the pair ranker."""
    rec = synthetic_track()
    add = {"sidx": [6, 7, 7], "cidx": [200, 300, 301], "rz": [[9.0, 40.0], [11.0, 50.0], [11.0, 50.0]], "phi": [0.5] * 3,
           "score": [0.1, 0.1, 0.1], "feat": [[0.01, 0.02, 0, 0], [0.0, 0.0, 0, 0], [-0.01, 0.03, 0, 0]], "own": [False] * 3}
    for k, v in add.items():
        rec["s1_" + k] = np.concatenate([rec["s1_" + k], np.array(v, rec["s1_" + k].dtype)])
    rec.update(pair_type=1, pair_a=np.array([200, 200, -1]), pair_b=np.array([300, 301, 300]),
               pair_scores=np.array([0.2, 0.7, 0.4], np.float32))
    rec["outer_top_cidx"][6:] = 200, 301
    T = WT.cluster_table(rec)
    score = dict(zip(T["cidx"].tolist(), T["score"].tolist()))
    assert score[200] == pytest.approx(0.7) and score[300] == pytest.approx(0.4) and score[301] == pytest.approx(0.7)
    pairs = WT.score_labels(rec, T)[-1]
    assert pairs["text"] == ["0.70", "0.40", "0.20"] and pairs["frame"] == WT.F_OUTER
    assert pairs["r"].tolist() == pytest.approx([10.0, 11.0, 10.0])        # the middle of a pair, or the one cluster of a choice
    state = dict(zip(T["cidx"].tolist(), WT.cluster_states(T, WT.F_STEP1).tolist()))
    assert state[200] == WT.CHOSEN and state[301] == WT.CHOSEN and state[300] == WT.NOT_CHOSEN
    fig = plt.figure(figsize=WT.FIGSIZE)
    WT.draw_frame(fig, rec, WT.F_OUTER)
    plt.close(fig)


def test_one_legend_and_one_box(rec, frames):
    words = [t for _, t in WT.legend_entries()]
    assert all(w in " ".join(words) for w in ("OT track", "final fit", "own cluster", "not chosen", "ranker score"))
    for f in FRAMES:
        assert [t.replace("\n", " ") for t in frames[f]["legend"]] == words, f
        assert frames[f]["legend anchor"] == frames[0]["legend anchor"]
        assert [n for n, _ in WT.value_box(rec, f)] == [n for n, _ in WT.value_box(rec, 0)]
        for name, value in WT.value_box(rec, f):
            assert name in frames[f]["texts"] and value in frames[f]["texts"]
    assert {v for _, v in WT.value_box(rec, WT.F_OT)} == {"—"}
    if rec["mva_found"]:
        assert "—" not in {v for _, v in WT.value_box(rec, WT.F_MVA)}


def test_score_labels_stay_put(rec, frames):
    T = WT.cluster_table(rec)
    for g in WT.score_labels(rec, T):
        assert len(g["text"]) <= 3
    assert not frames[WT.F_WINDOWS]["labels"]
    for f in FRAMES[1:-1]:
        assert set(frames[f]["labels"]) <= set(frames[f + 1]["labels"]), f
    assert frames[WT.F_INNER]["labels"] == frames[WT.F_MVA]["labels"] != []


def test_label_slots():
    out = WT._slots(np.array([0.0, 0.1, 0.2]), 10.0, 1.7)
    assert np.allclose(np.diff(out), 1.7) and out[0] == 0.0
    out = WT._slots(np.array([9.0, 9.5, 9.9]), 10.0, 1.7)
    assert out[-1] <= 10.0 - 0.85 + 1e-9 and np.allclose(np.diff(out), 1.7)


def test_separation():
    rng = np.random.default_rng(3)
    ev = rng.integers(0, 40, 4000)
    wide, narrow = rng.normal(0, 5, 4000), rng.normal(0, 1, 4000)
    v, lo, hi = BRG.separation(narrow, wide, ev, ev, nboot=20)
    assert 0.8 < lo <= v <= hi < 0.95
    assert abs(BRG.separation(narrow, rng.normal(0, 1, 4000), ev, ev, nboot=5)[0] - 0.5) < 0.03
    assert BRG.separation(np.full(100, 0.1), np.full(100, 2.0), ev[:100], ev[:100], nboot=5)[0] == pytest.approx(1.0)
    assert np.isnan(BRG.separation(narrow[:10], wide, ev[:10], ev, nboot=5)[0])
