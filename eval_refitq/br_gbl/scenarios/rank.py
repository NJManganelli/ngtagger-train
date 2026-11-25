"""Ranking form, step 1: trees score each cluster of a surface ("is this the track's own cluster"), one shared model
per surface applied to every slot of that surface.

  python -B rank.py train --variant base|out|base_ang0|out_ang0 --depth 3 --trees 20 [--short]
  python -B rank.py rates --names rk_base_d3_n20 rk_out_d3_n20 ...

Inputs per slot (no truth; the candidate lists come from build_cand.py, whose input columns are screened):
  base : the slot's four differences (u, v, dct, dph), the 22 OT inputs, the number of clusters in the window
  out  : base + against the NEAREST cluster (slot 0) of the next surface outward that has a cluster: its u and v, the
         slot's u and v minus those, and which surface that is (-1e9 / -1 when there is none)
  *_ang0 : without the two angle differences
The slot position is NOT an input, so the ranker itself needs no sorted slots; "out" needs the nearest cluster of
the outer surface (a minimum search, a comparator tree).
TRUTH (the own-cluster label) is the training label and is used to evaluate.
Per file and ranker: sel_<name>_<sample>_fNN.npz with, per (track, surface), the candidate index and score of the
top-ranked and second-ranked cluster.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import time

import numpy as np
import xgboost as xgb

import drb
from build_table import disk_guard

NS = 8
MAX_ROWS = 800_000


def load_file(sample, f, tag=""):
    c = dict(np.load(os.path.join(drb.OUT, "tables", f"cand_{sample}_f{f:02d}{tag}.npz")))
    d = np.load(drb.table_path(sample, f, tag))
    for k in ("ot", "nwin", "cross", "has_own", "truth", "ids", "refit", "refit_sel"):
        c["t_" + k] = d[k]
    return c


def nearest_uv(c):
    """Per (track, surface): u, v of the slot-0 cluster (NaN if none); and the next surface outward with a cluster."""
    nt = len(c["t_ot"])
    U0 = np.full((nt, NS), np.nan, np.float32)
    V0 = np.full((nt, NS), np.nan, np.float32)
    m = c["rank"] == 0
    U0[c["trk"][m], c["sidx"][m]] = c["feat"][m, 0]
    V0[c["trk"][m], c["sidx"][m]] = c["feat"][m, 1]
    nxt = np.full((nt, NS), -1, np.int8)
    for si in range(NS - 2, -1, -1):
        nxt[:, si] = np.where(np.isfinite(U0[:, si + 1]), si + 1, nxt[:, si + 1])
    return U0, V0, nxt


def features(c, variant, rows=None):
    rows = np.arange(len(c["trk"])) if rows is None else rows
    trk, si, feat = c["trk"][rows], c["sidx"][rows], c["feat"][rows]
    ang = "ang0" not in variant
    cols = [feat[:, :4] if ang else feat[:, :2], c["t_ot"][trk],
            c["t_nwin"][trk, si].astype(np.float32)[:, None]]
    if variant.startswith("out"):
        U0, V0, nxt = nearest_uv(c)
        n = nxt[trk, si]
        ok = n >= 0
        nn = np.where(ok, n, 0)
        uo, vo = U0[trk, nn], V0[trk, nn]
        s = np.float32(drb.SENTINEL)
        cols.append(np.column_stack([np.where(ok, uo, s), np.where(ok, vo, s), np.where(ok, feat[:, 0] - uo, s),
                                     np.where(ok, feat[:, 1] - vo, s), n.astype(np.float32)]).astype(np.float32))
    return np.concatenate(cols, axis=1, dtype=np.float32)


def feature_names(variant):
    ang = "ang0" not in variant
    n = (drb.DIFF if ang else drb.DIFF[:2]) + drb.OT_FEAT + ["n_in_window"]
    if variant.startswith("out"):
        n = n + ["outer_u", "outer_v", "u_minus_outer_u", "v_minus_outer_v", "outer_surface"]
    return n


def top2(c, score):
    """Per (track, surface): candidate index and score of the best and second-best scored cluster (-1 if none)."""
    nt = len(c["t_ot"])
    key = c["trk"].astype(np.int64) * NS + c["sidx"]
    od = np.lexsort((-score, key))
    ko = key[od]
    start = np.r_[0, np.flatnonzero(np.diff(ko)) + 1]
    cnt = np.diff(np.r_[start, len(ko)])
    i1 = np.full(nt * NS, -1, np.int32)
    i2 = np.full(nt * NS, -1, np.int32)
    s1 = np.full(nt * NS, np.nan, np.float32)
    s2 = np.full(nt * NS, np.nan, np.float32)
    i1[ko[start]], s1[ko[start]] = od[start], score[od[start]]
    two = cnt >= 2
    i2[ko[start[two]]], s2[ko[start[two]]] = od[start[two] + 1], score[od[start[two] + 1]]
    return i1.reshape(nt, NS), i2.reshape(nt, NS), s1.reshape(nt, NS), s2.reshape(nt, NS)


def all_files():
    return [f for role in ("train", "val", "test", "train_htt", "val_htt", "test_htt") for f in drb.SPLIT[role]]


def train(a):
    disk_guard()
    name = f"{drb.PREFIX}_{a.variant}_d{a.depth}_n{a.trees}" + ("_dry" if a.short else "")
    files = drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + (drb.SPLIT["train_htt"] if drb.PREFIX == "rkmx" else [])
    t0 = time.time()
    rng = np.random.default_rng(3)
    info = {"name": name, "features": feature_names(a.variant), "surfaces": {}}
    models = {}
    for si in range(NS):
        X, Y, nrow = [], [], {"ttbar": 0, "htt": 0}
        for sample, f in files:
            c = load_file(sample, f)
            k = (c["t_truth"][c["trk"], 0] > 0) & (c["sidx"] == si)       # candidates of matched tracks
            if k.sum() * len(files) > MAX_ROWS:                           # thin a full surface at random
                k &= rng.random(len(k)) < MAX_ROWS / (k.sum() * len(files))
            k = np.flatnonzero(k)
            X.append(features(c, a.variant, k))
            Y.append(c["own"][k])
            nrow[sample] += len(k)
            del c
        x, y = np.concatenate(X), np.concatenate(Y).astype(np.float32)
        del X, Y
        dm = xgb.QuantileDMatrix(x, label=y, max_bin=256, nthread=3)
        n = len(y)
        del x
        seed = int(a.variant.split("s")[-1]) if a.variant.startswith("out") and a.variant[3:4] == "s" else 1   # SCENARIO COPY
        par = {"tree_method": "hist", "max_depth": a.depth, "eta": 0.3 if a.trees <= 50 else 0.1, "nthread": 3,
               "max_bin": 256, "min_child_weight": 20, "subsample": 0.8, "objective": "binary:logistic", "seed": seed}
        bst = xgb.train(par, dm, 5 if a.short else a.trees)
        bst.save_model(os.path.join(drb.OUT, "models", f"{name}_{drb.NAME[drb.SURF[si]]}.ubj"))
        df = bst.trees_to_dataframe()
        info["surfaces"][drb.NAME[drb.SURF[si]]] = {
            "n_train": int(n), "n_train_by_sample": nrow, "own_share": float(y.mean()),
            "split_nodes": int((df.Feature != "Leaf").sum()),
            "share_of_full_tree": float((df.Feature != "Leaf").sum() / (bst.num_boosted_rounds() * (2 ** a.depth - 1)))}
        models[si] = bst
        del dm
    for sample, f in ([("ttbar", 1)] if a.short else all_files()):
        c = load_file(sample, f)
        score = np.zeros(len(c["trk"]), np.float32)
        for si in range(NS):
            k = np.flatnonzero(c["sidx"] == si)
            for j in range(0, len(k), 200_000):
                score[k[j:j + 200_000]] = models[si].inplace_predict(features(c, a.variant, k[j:j + 200_000]))
        i1, i2, s1, s2 = top2(c, score)
        np.savez_compressed(os.path.join(drb.OUT, "eval", f"sel_{name}_{sample}_f{f:02d}.npz"), i1=i1, i2=i2, s1=s1, s2=s2)
        del c
    info["seconds"] = round(time.time() - t0, 1)
    info["peak_rss_GB"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3)
    info["args"] = vars(a) | {"cmd": None}
    json.dump(info, open(os.path.join(drb.OUT, "logs", name + ".json"), "w"), indent=1, default=str)
    print(time.strftime("%H:%M:%S"), name, "s", info["seconds"], "peak GB", info["peak_rss_GB"], "nodes",
          {k: v["split_nodes"] for k, v in info["surfaces"].items()}, flush=True)


def resel(a):
    """Re-select the top-2 of an existing ranker with fewer slots per surface (the nearest caps[s] clusters only);
    the forests are unchanged. Writes sel_<out>_... files."""
    disk_guard()
    caps = np.array([int(x) for x in a.caps.split(",")])
    variant = a.name.split("_", 1)[1].split("_d")[0]
    models = {si: xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"{a.name}_{drb.NAME[drb.SURF[si]]}.ubj"))
              for si in range(NS)}
    for sample, f in all_files():
        c = load_file(sample, f)
        score = np.zeros(len(c["trk"]), np.float32)
        for si in range(NS):
            k = np.flatnonzero(c["sidx"] == si)
            for j in range(0, len(k), 200_000):
                score[k[j:j + 200_000]] = models[si].inplace_predict(features(c, variant, k[j:j + 200_000]))
        score[c["rank"] >= caps[c["sidx"]]] = -1.0
        i1, i2, s1, s2 = top2(c, score)
        i2[s2 < 0] = -1
        s2[s2 < 0] = np.nan
        np.savez_compressed(os.path.join(drb.OUT, "eval", f"sel_{a.out}_{sample}_f{f:02d}.npz"), i1=i1, i2=i2, s1=s1, s2=s2)
    print("re-selected", a.name, "->", a.out, "caps", caps.tolist(), flush=True)


def rate_arrays(names, roles=("test",)):
    """Per crossing arrays over the files of the roles: matched & has an own cluster, |eta|, and per method own flags."""
    out = {}
    for role in roles:
        for sample, f in drb.SPLIT[role]:
            c = load_file(sample, f)
            nt = len(c["t_ot"])
            base = (c["t_truth"][:, 0] > 0)[:, None] & c["t_cross"] & c["t_has_own"]
            rec = {"base": base, "aeta": np.abs(c["t_ids"][:, 4]), "refit": c["t_refit_sel"] == 1}
            near = np.zeros((nt, NS), bool)
            m = (c["rank"] == 0) & c["own"]
            near[c["trk"][m], c["sidx"][m]] = True
            rec["nearest"] = near
            inslots = np.zeros((nt, NS), bool)
            inslots[c["trk"][c["own"]], c["sidx"][c["own"]]] = True
            rec["in_slots"] = inslots
            for n in names:
                s = np.load(os.path.join(drb.OUT, "eval", f"sel_{n}_{sample}_f{f:02d}.npz"))
                o1 = (s["i1"] >= 0) & c["own"][np.maximum(s["i1"], 0)]
                o2 = (s["i2"] >= 0) & c["own"][np.maximum(s["i2"], 0)]
                rec[n + "|top1"], rec[n + "|top2"] = o1, o1 | o2
            for k, v in rec.items():
                out.setdefault(k, []).append(v)
    return {k: np.concatenate(v) for k, v in out.items()}


def rates(a):
    disk_guard()
    R = rate_arrays(a.names, tuple(a.roles))
    L = ["## Own-cluster rates per surface and |η| benchmark (measured, test files TTbar 9 and 10)", "",
         "Denominator: crossings of matched tracks that have an own cluster on the surface (TRUTH label). \"In the "
         "slots\" is the ceiling for every method. seedlessRefit: its attached cluster is the own one (a crossing "
         "where it attached nothing counts as not own).", ""]
    hdr = ["surface", "\\|η\\|", "crossings", "own in the slots", "nearest is own", "seedlessRefit attached is own"]
    for n in a.names:
        hdr += [f"{n}: top-1", "top-2"]
    L += ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    res = {}
    for si, s in enumerate(drb.SURF):
        for ename, lo, hi in [("all", 0, 99)] + drb.ETA_BENCH:
            m = R["base"][:, si] & (R["aeta"] >= lo) & (R["aeta"] < hi)
            if m.sum() < 200:
                continue
            row = [drb.NAME[s], ename.replace("|eta|", "\\|η\\|"), f"{m.sum():,}", f"{R['in_slots'][m, si].mean():.3f}",
                   f"{R['nearest'][m, si].mean():.3f}", f"{R['refit'][m, si].mean():.3f}"]
            rr = {"n": int(m.sum()), "in_slots": float(R["in_slots"][m, si].mean()),
                  "nearest": float(R["nearest"][m, si].mean()), "refit": float(R["refit"][m, si].mean())}
            for n in a.names:
                row += [f"{R[n + '|top1'][m, si].mean():.3f}", f"{R[n + '|top2'][m, si].mean():.3f}"]
                rr[n] = [float(R[n + '|top1'][m, si].mean()), float(R[n + '|top2'][m, si].mean())]
            res[f"{drb.NAME[s]}|{ename}"] = rr
            L.append("| " + " | ".join(row) + " |")
    open(os.path.join(drb.OUT, "eval", f"rank_rates{a.tag}.md"), "w").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(drb.OUT, "eval", f"rank_rates{a.tag}.json"), "w"), indent=1)
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    t = sub.add_parser("train")
    t.add_argument("--variant", default="base")
    t.add_argument("--depth", type=int, default=3)
    t.add_argument("--trees", type=int, default=20)
    t.add_argument("--short", action="store_true")
    r = sub.add_parser("rates")
    r.add_argument("--names", nargs="+")
    r.add_argument("--tag", default="")
    r.add_argument("--roles", nargs="+", default=["test"])
    q = sub.add_parser("resel")
    q.add_argument("--name")
    q.add_argument("--caps")
    q.add_argument("--out")
    a = ap.parse_args()
    {"train": train, "rates": rates, "resel": resel}[a.cmd](a)


if __name__ == "__main__":
    main()
