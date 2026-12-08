"""The three highest ranker scores per track and surface (companion figures of the ranking forests).

Pinned: the top-k extraction orders by falling score and keeps the candidates' own order among equal scores (the
chain's rule: the nearer cluster first); a group with fewer than k candidates has -1 in the missing places and is
still counted; candidates the ranker does not read (score -1) and non-finite scores do not count. The per-surface
record gives ID3 and ID4 no single score, only the disc pair ranker's choices. The figures keep the tracks without a
candidate, a second or a third in a "no cluster" bin, and every panel of every figure has the same axes and bins.
"""
from __future__ import annotations

import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402

_DIR = pathlib.Path(__file__).resolve().parents[1] / "eval_refitq" / "combinatorics"
sys.path.insert(0, str(_DIR))
import extract_chain_tracks as EX  # noqa: E402
import omnibus_brgbl as BRG  # noqa: E402


def test_top_k_order_ties_and_missing():
    #                 group 0: three, two tied at the top   group 2: one    group 3: four
    group = np.array([0, 0, 0, 2, 3, 3, 3, 3])
    score = np.array([0.9, 0.2, 0.9, 0.5, 0.1, 0.7, 0.7, 0.7], np.float32)
    idx, count = EX.top_k(group, score, 3, 5)
    assert idx[0].tolist() == [0, 2, 1]                 # the tie keeps the candidates' order: 0 before 2
    assert idx[1].tolist() == [-1, -1, -1] and idx[4].tolist() == [-1, -1, -1]      # groups without a candidate
    assert idx[2].tolist() == [3, -1, -1]               # no second, no third
    assert idx[3].tolist() == [5, 6, 7]                 # three equal scores in order; the fourth (0.1) is left out
    assert count.tolist() == [3, 0, 1, 4, 0]


def test_top_k_all_equal_scores_keep_candidate_order():
    idx, count = EX.top_k(np.zeros(4, int), np.full(4, 0.5), 3, 1)
    assert idx[0].tolist() == [0, 1, 2] and count.tolist() == [4]


def test_top_k_unranked_and_nan_do_not_count():
    group = np.array([0, 0, 0, 1, 1])
    score = np.array([-1.0, 0.3, np.nan, -1.0, np.nan])
    idx, count = EX.top_k(group, score, 3, 2, ranked=score >= 0)
    assert idx[0].tolist() == [1, -1, -1] and idx[1].tolist() == [-1, -1, -1]
    assert count.tolist() == [1, 0]
    idx, count = EX.top_k(group, score, 2, 2)           # without the mask only the non-finite scores are left out
    assert idx[0].tolist() == [1, 0] and count.tolist() == [2, 1]


def test_top_k_agrees_with_a_plain_sort():
    rng = np.random.default_rng(3)
    group = rng.integers(0, 40, 500)
    score = rng.integers(0, 6, 500) / 5.0               # many ties
    idx, count = EX.top_k(group, score, 3, 40)
    for g in range(40):
        mine = np.flatnonzero(group == g)
        want = sorted(mine, key=lambda i: (-score[i], i))[:3]
        assert idx[g][idx[g] >= 0].tolist() == want and count[g] == len(mine)


def _candidates(trk, sidx, score, own):
    return {"trk": np.array(trk), "sidx": np.array(sidx, np.int8), "score": np.array(score, np.float32), "own": np.array(own, bool)}


def test_ranker_scores_per_surface_and_pairs():
    # track 0: IL3 with 3 ranked + 1 beyond the cap (-1); IL1 with 2; track 1: a disc-pair track with 2 choices
    c = _candidates([0, 0, 0, 0, 1, 1], [2, 2, 2, 2, 6, 7], [0.2, 0.9, 0.2, -1.0, 0.8, 0.6], [False, True, False, False, True, False])
    X = _candidates([0, 0], [0, 0], [0.4, 0.7], [True, False])
    R = {"trk": np.array([1, 1, 1]), "a": np.array([4, 4, -1]), "b": np.array([5, -1, 5])}
    out = EX.ranker_scores(c, X, R, np.array([0.3, 0.95, 0.95], np.float32), np.array([False, True, False]), 3, {2: 5, 3: 3, 6: 16, 7: 8},
                           (0, 1, 4, 5))
    np.testing.assert_allclose(out["top_score"][0, 2], [0.9, 0.2, 0.2])
    assert out["top_own"][0, 2].tolist() == [True, False, False] and out["n_ranked"][0, 2] == 3 and out["own_ranked"][0, 2]
    np.testing.assert_allclose(out["top_score"][0, 0], [0.7, 0.4, np.nan])
    assert out["top_own"][0, 0].tolist() == [False, True, False] and out["n_ranked"][0, 0] == 2
    assert np.isnan(out["top_score"][:, 6:]).all() and (out["n_ranked"][:, 6:] == 0).all()      # no single score on ID3, ID4
    assert np.isnan(out["top_score"][2]).all() and np.isnan(out["pair_top_score"][0]).all()
    np.testing.assert_allclose(out["pair_top_score"][1], [0.95, 0.95, 0.3])                     # the tie in the rows' order
    assert out["pair_top_right"][1].tolist() == [True, False, False] and out["n_pair_choices"].tolist() == [0, 3, 0]
    assert out["pair_top_member"][1].tolist() == [[1, 0], [0, 1], [1, 1]] and out["pair_top_member"][0].tolist() == [[-9, -9]] * 3
    assert out["pair_top_own"][1].tolist() == [[True, False], [False, False], [True, False]]
    assert out["pair_right_ranked"].tolist() == [False, True, False]


def test_ranker_scores_without_any_pair_choice():
    c = _candidates([0], [2], [0.5], [True])
    X = _candidates([], [], [], [])
    R = {"trk": np.zeros(0, np.int64), "a": np.zeros(0, np.int64), "b": np.zeros(0, np.int64)}
    out = EX.ranker_scores(c, X, R, np.zeros(0, np.float32), np.zeros(0, bool), 2, {2: 5, 3: 3}, (0, 1, 4, 5))
    assert np.isnan(out["pair_top_score"]).all() and not out["pair_top_right"].any() and (out["pair_top_member"] == -9).all()
    assert out["top_score"][0, 2, 0] == 0.5


def _scores(n=400, seed=1, collection="prompt"):
    """Synthetic concatenated score arrays: IL1 crossed by every track, with 0, 1, 2 or 3 ranked candidates in turn;
    disc-pair tracks with 0 to 3 choices; unmatched tracks at the end."""
    rng = np.random.default_rng(seed)
    S = {"top_score": np.full((n, 8, 3), np.nan, np.float32), "top_own": np.zeros((n, 8, 3), bool), "n_ranked": np.zeros((n, 8), np.int16),
         "own_ranked": np.zeros((n, 8), bool), "pair_top_score": np.full((n, 3), np.nan, np.float32),
         "pair_top_right": np.zeros((n, 3), bool), "n_pair_choices": np.zeros(n, np.int16), "pair_right_ranked": np.zeros(n, bool),
         "pair_type": np.ones(n, np.int8), "cross": np.zeros((n, 8), bool), "matched": np.arange(n) < n - 40, "event": np.arange(n) // 4}
    k = np.arange(n) % 4
    sc = np.sort(rng.random((n, 3)), axis=1)[:, ::-1]
    S["cross"][:, 0] = True
    S["top_score"][:, 0] = np.where(np.arange(3)[None, :] < k[:, None], sc, np.nan)
    S["n_ranked"][:, 0] = k
    S["top_own"][:, 0, 0] = (k > 0) & (np.arange(n) % 8 < 4)
    S["own_ranked"][:, 0] = S["top_own"][:, 0, 0] | ((k > 0) & (np.arange(n) % 16 < 8))
    S["pair_top_score"][:] = np.where(np.arange(3)[None, :] < k[:, None], sc, np.nan)
    S["n_pair_choices"][:] = k
    S["pair_top_right"][:, 0] = k > 1
    S["meta"] = {"point": "synthetic", "collection": collection, "files": ["ttbar:11"], "n_events": n // 4, "n_tracks": n,
                 "score threshold": 0.1, "pair threshold": 0.3, "outer": {"IL3": 5, "IL4": 3},
                 "inner": {"IL1": 8, "IL2": 4, "ID1": 8, "ID2": 4}, "pair": {"ID3": 4, "ID4": 4}}
    return S


def test_numbers_keep_the_tracks_without_a_candidate_second_or_third():
    S = _scores()
    N = BRG.top_scores_numbers(S)
    r = N["IL1"]["all"]
    assert r["tracks"] == 360                                      # every matched crossing track; the 40 unmatched are not used
    assert (r["no candidate"], r["no second"], r["no third"]) == (0.25, 0.5, 0.75)
    assert r["tracks with two scores"] == 180
    own, other = N["IL1"]["top_own"], N["IL1"]["top_not_own"]
    assert own["tracks"] + other["tracks"] == 270                  # a track without a candidate is in neither split
    assert own["no candidate"] == 0 and other["no candidate"] == 0
    assert 0 < other["own among the ranked"] < 1
    assert N["IL2"]["all"]["tracks"] == 0 and np.isnan(N["IL2"]["all"]["correlation"])
    assert "ID3" not in N and "ID4" not in N and N["ID3 + ID4 pairs"]["all"]["no candidate"] == 0.25
    assert BRG.top_scores_of(S, 7) is None                         # ID4: no score of its own
    sc, _, _ = BRG.top_scores_of(S, 0)
    two = np.isfinite(sc[:, 1])
    assert abs(r["correlation"] - np.corrcoef(sc[two, 0], sc[two, 1])[0, 1]) < 1e-12      # on the tracks with both scores only


def _drawn(panel):
    import matplotlib.pyplot as plt
    fig = panel.figure()
    axs = [a for a in fig.axes[:8] if a.axison]
    return fig, axs, plt


def test_panels_draw_and_state_the_missing_ranks():
    S = _scores()
    panels = BRG.top_scores_panels(S, {})
    assert [p.name for p in panels] == ["ranker_top3_scores", "ranker_top3_scores_top_own", "ranker_top3_scores_top_not_own",
                                        "ranker_top2_correlation", "ranker_top2_correlation_top_own",
                                        "ranker_top2_correlation_top_not_own"]
    for p in panels:
        assert "PAIRS" in p.caption and BRG.PLACEHOLDER in p.caption and "no cluster" in p.caption
        fig, axs, plt = _drawn(p)
        assert len(axs) == 7 and axs[0].get_title(loc="left").startswith("IL1:") and not fig.axes[7].axison      # ID4: a note
        assert [t.get_text() for t in axs[0].get_xticklabels()][0] == "no\ncluster"
        assert [t.get_text() for t in axs[6].get_xticklabels()][0] == "no\npair"
        plt.close(fig)
    assert "IL1 25 % / 50 % / 75 %" in panels[0].caption and "BOTH scores" in panels[3].caption


def test_no_cluster_bin_holds_the_tracks_without_that_candidate():
    S = _scores()
    panels = BRG.top_scores_panels(S, {})
    fig, axs, plt = _drawn(panels[0])
    bars = [b for b in axs[0].patches if b.get_gid() == "no cluster"]
    assert [round(b.get_height(), 6) for b in bars] == [0.25, 0.5, 0.75]
    assert all(BRG.NO_BIN[0] <= b.get_x() and b.get_x() + b.get_width() <= BRG.NO_BIN[1] + 1e-12 < 0 for b in bars)
    for j, line in enumerate(axs[0].lines[:3]):                    # curve + bar: every track of the panel
        assert abs(line.get_ydata()[:-1].sum() + bars[j].get_height() - 1) < 1e-9
    plt.close(fig)
    fig, axs, plt = _drawn(panels[3])
    mesh = {c.get_gid(): c.get_array() for c in axs[0].collections}
    assert abs(np.nansum(mesh["scores"]) - 0.5) < 1e-9 and abs(np.nansum(mesh["no second"]) - 0.25) < 1e-9
    assert abs(np.nansum(mesh["no candidate"]) - 0.25) < 1e-9
    plt.close(fig)


def test_every_panel_of_every_figure_has_the_same_axes_and_bins():
    """Also between two different inputs (the prompt and the extended collection's figures compare at a glance)."""
    seen = {}
    for S in (_scores(), _scores(n=800, seed=5, collection="extended")):
        for p in BRG.top_scores_panels(S, {}):
            kind = "distribution" if "top3" in p.name else "correlation"
            fig, axs, plt = _drawn(p)
            for ax in axs:
                if kind == "distribution":
                    bins = [tuple(np.round(ln.get_xdata(), 12)) for ln in ax.lines[:3]]
                    assert len(set(bins)) == 1 and np.allclose(bins[0], BRG.SCORE_EDGES)
                    extra = (ax.get_yscale(),)
                else:
                    bins = [tuple(np.round(c.get_coordinates(), 12).ravel()) for c in ax.collections]
                    extra = tuple(c.norm.vmin for c in ax.collections) + tuple(c.norm.vmax for c in ax.collections)
                    assert set(extra) == set(BRG.COLOUR_RANGE)
                seen.setdefault(kind, set()).add((ax.get_xlim(), ax.get_ylim(), tuple(ax.get_xticks()), tuple(bins), extra))
            plt.close(fig)
    assert len(seen["distribution"]) == 1 and len(seen["correlation"]) == 1
    xlim, ylim = next(iter(seen["distribution"]))[:2]
    assert xlim == BRG.AXIS_RANGE and ylim == BRG.SHARE_RANGE
    xlim, ylim = next(iter(seen["correlation"]))[:2]
    assert xlim == BRG.AXIS_RANGE and ylim == BRG.AXIS_RANGE


def test_pearson_degenerate_inputs():
    assert np.isnan(BRG.pearson(np.zeros((0, 2)))) and np.isnan(BRG.pearson(np.array([[0.5, 0.1], [0.5, 0.2], [0.5, 0.3]])))
    assert abs(BRG.pearson(np.array([[0.1, 0.2], [0.2, 0.4], [0.3, 0.6]])) - 1) < 1e-12
