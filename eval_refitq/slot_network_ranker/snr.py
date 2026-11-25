"""Shared definitions of the slot-network study (doc-archive/direct-regression-bdt/SLOT_NETWORK_RANKER.md).

The tree study's code (scratch_local/direct_regression_bdt) is imported and never modified; its data directory is
only read. This study writes only under OUT.

Files (by role; TTbar 4 and 6 are never read, H->tautau 7 and 8 are never read):
  train  TTbar 1, 2, 3, 5, 7   (networks; the tree study's training files)
  val    TTbar 8               (every choice of this study: seeds, epochs, thresholds)
  test   TTbar 9, 10           (quoted results)
  coef   H->tautau 1-5         (ONLY inside the tree study's coefficient-table builders, as the tree study did)
"""
from __future__ import annotations

import os
import sys

import numpy as np

CODE = "/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt"
sys.path.insert(0, CODE)
import drb  # noqa: E402      (rank and partb, which pull in xgboost and uproot, are imported where needed)

OUT = "/Volumes/WDMac/smartpixels_scratch/slot_network_ranker"
TREE = drb.OUT
ROLES = {"train": [("ttbar", 1), ("ttbar", 2), ("ttbar", 3), ("ttbar", 5), ("ttbar", 7)],
         "val": [("ttbar", 8)], "test": [("ttbar", 9), ("ttbar", 10)]}
COEF_HTT = [("htt", 1), ("htt", 2), ("htt", 3), ("htt", 4), ("htt", 5)]
ALLOWED = {f for v in ROLES.values() for f in v} | set(COEF_HTT)
assert drb.SPLIT["train"] == ROLES["train"] and drb.SPLIT["val"] == ROLES["val"] and drb.SPLIT["test"] == ROLES["test"]
assert drb.SPLIT["train_htt"] == COEF_HTT and drb.PREFIX == "rk", "run without DRB_SPLIT (TTbar-only tables)"

OUTER, INNER = [2, 3, 6, 7], [0, 1, 4, 5]          # IL3, IL4, ID3, ID4 / IL1, IL2, ID1, ID2
CAP1 = {2: 8, 3: 4, 6: 8, 7: 4}                    # step-1 slots (the tree study's 8 / 4 / 8 / 4)
SLOTS2 = {0: 8, 1: 4, 4: 8, 5: 4}                  # step-2 slots
TREE_RANKER = {"4x50": "rk_out_d4_n50", "3x20": "rk_out_d3_n20"}
NAME = drb.NAME
SN = [NAME[s] for s in drb.SURF]                   # surface names by surface index 0-7
THR = 0.1


def check_file(sample, f):
    if (sample, f) not in ALLOWED:
        raise ValueError(f"{sample} file {f} is not read by this study")


def cpath(*p):
    return os.path.join(OUT, *p)


def disk_guard():
    import subprocess
    free = int(subprocess.run(["df", "-m", "/"], capture_output=True, text=True).stdout.split("\n")[1].split()[3])
    if free < 12288:
        raise SystemExit(f"internal disk free {free} MB < 12288 MB: not starting")
    return free


# ------------------------------------------------------------------------------------------- inputs
FEAT1 = (drb.DIFF + drb.OT_FEAT + ["n_in_window", "outer_u", "outer_v", "u_minus_outer_u", "v_minus_outer_v",
                                   "outer_surface"])               # 32 tree inputs, step 1 = rank.feature_names("out")
FEAT2 = (drb.DIFF + drb.OT_FEAT + ["step1_d0", "step1_z0", "step1_rInv", "step1_phi", "step1_tanL", "step1_class",
                                   "step1_chi2", "n_in_window", "outer_u", "outer_v", "u_minus_outer_u",
                                   "v_minus_outer_v", "outer_surface"])  # 39 tree inputs, step 2 (partb.feats2 order)
PER_SLOT = ["u", "v", "dct", "dph", "u_minus_outer_u", "v_minus_outer_v"]
BINARY = [f"ot_hitPattern_bit{b}" for b in range(7)] + ["has_outer"]
TRUTHLIKE = {"tp", "tpidx", "truth", "gen", "genuine", "sim", "own", "matched", "match", "hf", "prod", "hard", "refit"}


def screen_names(names):
    """Truth-leak guard on the input names (the nano titles are screened in check_titles)."""
    bad = [n for n in names if any(t in TRUTHLIKE or t.startswith("tp") for t in n.lower().split("_"))]
    if bad:
        raise ValueError(f"truth-like input names refused: {bad}")
    return names


def net_inputs(X, names, extra=0):
    """Tree inputs -> network inputs: the empty-value marker -1e9 (no cluster on the next surface outward) becomes 0,
    and a binary 'has_outer' input says whether that cluster exists (the information the trees read from the
    marker). Same information, no new input. 'extra' empty columns are appended (for a surface input)."""
    Y = np.empty((len(X), X.shape[1] + 1 + extra), np.float32)
    Y[:, :X.shape[1]] = X
    v = Y[:, :X.shape[1]]
    v[v <= -1e8] = 0.0
    Y[:, X.shape[1]] = X[:, names.index("outer_surface")] >= 0
    return Y, names + ["has_outer"]


# ------------------------------------------------------------------------------------------- per-file rows
def step1_file(sample, f, train):
    """Outer-surface candidates of one file. train=True: the tree's training rows (matched tracks, every slot of the
    one-stage lists); train=False: every track, the 8 / 4 / 8 / 4 slots (what the step-1 forests rank)."""
    import rank
    check_file(sample, f)
    c = rank.load_file(sample, f)
    cap = np.array([CAP1.get(s, 0) for s in range(8)])
    sel = np.isin(c["sidx"], OUTER)
    if train:
        sel &= c["t_truth"][c["trk"], 0] > 0
    else:
        sel &= c["rank"] < cap[c["sidx"]]
    k = np.flatnonzero(sel)
    X = rank.features(c, "out", k)
    out = {"X": X, "y": c["own"][k], "trk": c["trk"][k], "sidx": c["sidx"][k], "rank": c["rank"][k],
           "fitin": np.column_stack([c["feat"][k, 0], c["feat"][k, 1], c["rz"][k, 0], c["rz"][k, 1]]).astype(np.float32),
           "n_tracks": len(c["t_ot"])}
    return out


def step2_file(sample, f, train, ranker="rk_out_d4_n50c", loader=None):
    """Inner-surface candidates of the narrowed window of one file (partb.load2 / partb.feats2, slots 8 / 4 / 8 / 4).
    ranker = whose step 1 made the window (the tree study's files), or loader = a function returning the same
    dictionary for this study's own step 1."""
    import partb
    check_file(sample, f)
    c = loader(sample, f) if loader else partb.load2(sample, f, ranker, SLOTS2)
    sel = np.ones(len(c["trk"]), bool)
    if train:
        sel &= c["t_truth"][c["trk"], 0] > 0
    k = np.flatnonzero(sel)
    X = partb.feats2(c, k)
    return {"X": X, "y": c["own"][k], "trk": c["trk"][k], "sidx": c["sidx"][k], "rank": c["rank"][k],
            "fitin": np.column_stack([c["fot"][k, 0], c["fot"][k, 1], c["rz"][k, 0], c["rz"][k, 1]]).astype(np.float32),
            "n_tracks": len(c["t_ot"])}


def concat_files(parts):
    """Concatenate per-file rows; track indices become indices into the role's concatenated track list."""
    out, off = {}, 0
    for p in parts:
        for k, v in p.items():
            if k == "n_tracks":
                continue
            out.setdefault(k, []).append(v + off if k == "trk" else v)
        off += p["n_tracks"]
    out = {k: np.concatenate(v) for k, v in out.items()}
    out["n_tracks"] = off
    return out


def track_info(role):
    """Per track of the role (concatenated in file order): matched, crossing & has-own per surface (one-stage
    definitions, the tree study's rate denominator), OT |eta|, seedlessRefit's attached cluster is own."""
    rec = {}
    for sample, f in ROLES[role]:
        check_file(sample, f)
        d = np.load(drb.table_path(sample, f))
        r = {"matched": d["truth"][:, 0] > 0, "base": (d["truth"][:, 0] > 0)[:, None] & d["cross"] & d["has_own"],
             "aeta": np.abs(d["ids"][:, 4]), "refit": d["refit_sel"] == 1}
        for k, v in r.items():
            rec.setdefault(k, []).append(v)
    return {k: np.concatenate(v) for k, v in rec.items()}


# ------------------------------------------------------------------------------------------- choices and rates
def top2(rows, score, n_tracks):
    """Per (track, surface): row index and score of the best and second-best slot (-1 / NaN if none). Ties go to
    the lower slot (nearest first), as a comparator tree that keeps the earlier input on equality."""
    key = rows["trk"].astype(np.int64) * 8 + rows["sidx"]
    od = np.lexsort((rows["rank"], -score.astype(np.float64), key))       # primary key, then score, then slot
    ko = key[od]
    start = np.r_[0, np.flatnonzero(np.diff(ko)) + 1]
    cnt = np.diff(np.r_[start, len(ko)])
    i1 = np.full(n_tracks * 8, -1, np.int64)
    i2 = np.full(n_tracks * 8, -1, np.int64)
    s1 = np.full(n_tracks * 8, np.nan, np.float32)
    s2 = np.full(n_tracks * 8, np.nan, np.float32)
    i1[ko[start]], s1[ko[start]] = od[start], score[od[start]]
    two = cnt >= 2
    i2[ko[start[two]]], s2[ko[start[two]]] = od[start[two] + 1], score[od[start[two] + 1]]
    return i1.reshape(n_tracks, 8), i2.reshape(n_tracks, 8), s1.reshape(n_tracks, 8), s2.reshape(n_tracks, 8)


def own_flags(rows, i1, i2):
    o1 = (i1 >= 0) & rows["y"][np.maximum(i1, 0)]
    o2 = (i2 >= 0) & rows["y"][np.maximum(i2, 0)]
    return o1, o1 | o2


def rate_table(T, o1, o2, surfaces):
    """-> {surface|eta: {n, top1, top2, refit}} over crossings of matched tracks with an own cluster."""
    res = {}
    for si in surfaces:
        for ename, lo, hi in [("all", 0, 99)] + drb.ETA_BENCH:
            m = T["base"][:, si] & (T["aeta"] >= lo) & (T["aeta"] < hi)
            if m.sum() < 200:
                continue
            res[f"{SN[si]}|{ename}"] = {"n": int(m.sum()), "top1": float(o1[m, si].mean()), "top2": float(o2[m, si].mean()),
                                        "refit": float(T["refit"][m, si].mean())}
    return res


def choice_arrays(rows, i1, i2, s1, s2, n_tracks, surfaces, into=None):
    """Fill the downstream chain's per-track arrays (U, V, R, Z, O and the second choice, s1, s2) for the surfaces."""
    if into is None:
        into = {k: np.full((n_tracks, 8), np.nan) for k in ("U", "V", "R", "Z", "2U", "2V", "2R", "2Z", "s1", "s2")}
        into["O"], into["2O"] = np.zeros((n_tracks, 8), bool), np.zeros((n_tracks, 8), bool)
    for idx, pre in ((i1, ""), (i2, "2")):
        ok = idx >= 0
        j = np.maximum(idx, 0)
        for si in surfaces:
            for c, k in enumerate("UVRZ"):
                into[pre + k][:, si] = np.where(ok[:, si], rows["fitin"][j[:, si], c], np.nan)
            into[pre + "O"][:, si] = ok[:, si] & rows["y"][j[:, si]]
    for si in surfaces:
        into["s1"][:, si], into["s2"][:, si] = s1[:, si], s2[:, si]
    return into
