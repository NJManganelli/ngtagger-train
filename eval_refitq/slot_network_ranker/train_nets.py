"""Train the per-slot scoring networks of one step (one network per surface, or one shared network with a surface
input), floating point and quantization-aware, several seeds per size.

  python -B train_nets.py --step 1|2 [--window t4x50|<full-chain tag>] [--variant surface|shared]
                          [--sizes 28 56 102 198 394] [--seeds 0 1 2] [--bits w8a8i12 w6a6i12 w8a8i8 w6a6i6]
                          [--epochs 20] [--qepochs 6] [--dry] [--max-rows N]
Rows: the tree study's slot inputs (snr.py), training = filled slots of matched tracks of TTbar 1, 2, 3, 5, 7;
validation loss on the matched tracks' slots of TTbar 8; scores written for every slot of TTbar 8 (selection) and
TTbar 9, 10 (test). TRUTH: the own-cluster flag is the label only.
Output per call: OUT/eval/scores_<tag>_s<size>_seed<seeds>.npz (logits), OUT/models/nets_<...>.pkl, OUT/eval/train_<...>.json.
Memory: one group (surface) of rows prepared at a time; heavy libraries (xgboost, uproot) not imported.
"""
from __future__ import annotations

import argparse
import copy
import json
import pickle
import resource
import time

import numpy as np
import torch

import qnet
import snr

SIZES = {"28": (4,), "56": (8,), "102": (8, 6), "198": (16, 6), "394": (24, 10)}
BITS = {"w8a8i12": {"w": 8, "a": 8, "i": 12}, "w6a6i12": {"w": 6, "a": 6, "i": 12},
        "w8a8i8": {"w": 8, "a": 8, "i": 8}, "w6a6i6": {"w": 6, "a": 6, "i": 6}}


def cache(step, role, kind, window):
    f = f"step1_{role}_{kind}.npz" if step == 1 else f"step2_{role}_{kind}_{window}.npz"
    return np.load(snr.cpath("cache", f))


def inputs(rows, step, shared, surfaces, k=None):
    """Network inputs of the rows k (all if None): marker -> 0, has_outer, and for the shared network the surface."""
    names0 = list(snr.FEAT1 if step == 1 else snr.FEAT2)
    X = rows["X"] if k is None else rows["X"][k]
    sidx = rows["sidx"] if k is None else rows["sidx"][k]
    Y, names = snr.net_inputs(X, names0, extra=len(surfaces) if shared else 0)
    if shared:
        n0 = len(names)
        for j, s in enumerate(surfaces):
            Y[:, n0 + j] = sidx == s
        names = names + [f"surface_{snr.SN[s]}" for s in surfaces]
    snr.screen_names([n for n in names if not n.startswith("surface_")])
    return Y, names


def rate_of(rows, score, T, si):
    i1, i2, s1, s2 = snr.top2(rows, score, len(T["matched"]))
    o1 = (i1 >= 0) & rows["y"][np.maximum(i1, 0)]
    m = T["base"][:, si]
    return float(o1[m, si].mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=int, required=True)
    ap.add_argument("--window", default="t4x50")
    ap.add_argument("--variant", default="surface", choices=["surface", "shared"])
    ap.add_argument("--sizes", nargs="+", default=list(SIZES))
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2])
    ap.add_argument("--bits", nargs="+", default=list(BITS))
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--qepochs", type=int, default=10)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--qlr", type=float, default=1e-3)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--max-rows", type=int, default=0, help="dry runs: at most this many training rows per group")
    ap.add_argument("--tag-suffix", default="")
    ap.add_argument("--group", default="", help="one surface (e.g. IL1): one process per surface keeps the memory low")
    a = ap.parse_args()
    snr.disk_guard()
    t0 = time.time()
    step, shared = a.step, a.variant == "shared"
    surfaces = snr.OUTER if step == 1 else snr.INNER
    tag = (f"step{step}_{a.variant}" + ("" if step == 1 else f"_{a.window}") + a.tag_suffix + (f"_{a.group}" if a.group else "")
           + ("_dry" if a.dry else ""))
    trf, vaf, tef = cache(step, "train", "train", a.window), cache(step, "val", "eval", a.window), cache(step, "test", "eval", a.window)
    tr = {k: trf[k] for k in ("X", "y", "sidx")}
    va = {k: vaf[k] for k in ("X", "y", "sidx", "trk", "rank")}
    te = {k: tef[k] for k in ("X", "y", "sidx", "trk", "rank")}
    Tv = snr.track_info("val")
    assert int(vaf["n_tracks"]) == len(Tv["matched"]) and int(tef["n_tracks"]) == len(snr.track_info("test")["matched"])
    mva = Tv["matched"][va["trk"]]                                     # validation loss on matched tracks' slots
    groups = [[s] for s in surfaces] if not shared else [surfaces]
    if a.group:
        groups = [g for g in groups if "+".join(snr.SN[s] for s in g) == a.group]
        assert len(groups) == 1, a.group
    nets, log = {}, {"configs": {}, "rows": {}}
    G = {}
    for g in groups:                                                   # prepare every group once, then free the cache
        gname = "+".join(snr.SN[s] for s in g)
        ktr = np.flatnonzero(np.isin(tr["sidx"], g))
        if a.max_rows and len(ktr) > a.max_rows:
            ktr = np.sort(np.random.default_rng(0).choice(ktr, a.max_rows, replace=False))
        kva, kte = np.isin(va["sidx"], g), np.isin(te["sidx"], g)
        Ptr, names = inputs(tr, step, shared, surfaces, ktr)
        binary = np.array([n in snr.BINARY or n.startswith("surface_") for n in names])
        fmt = qnet.input_formats(Ptr, binary)
        Ptr = qnet.prep_(Ptr, fmt)
        Pva = qnet.prep_(inputs(va, step, shared, surfaces, kva)[0], fmt)
        Pte = qnet.prep_(inputs(te, step, shared, surfaces, kte)[0], fmt)
        ytr = tr["y"][ktr].astype(np.float32)
        G[gname] = {"g": g, "Ptr": Ptr, "ytr": ytr, "Pva": Pva, "Pte": Pte, "kva": kva, "kte": kte,
                    "Pvl": Pva[mva[kva]], "yvl": va["y"][kva][mva[kva]].astype(np.float32),
                    "bs": int(np.clip(len(Ptr) // 100, 512, 4096)),
                    "cal": Ptr[np.random.default_rng(1).choice(len(Ptr), min(100_000, len(Ptr)), replace=False)]}
        nets[gname] = {"fmt": fmt, "names": names}
        log["rows"][gname] = {"train": int(len(ytr)), "own_share": float(ytr.mean()), "val_matched": int(len(G[gname]["yvl"])),
                              "batch": G[gname]["bs"]}
    del tr, trf
    va.pop("X"), te.pop("X")
    for size in a.sizes:
        scores = {}
        for seed in a.seeds:
            for gname, q in G.items():
                g = q["g"]
                torch.manual_seed(1000 * seed + 17 * g[0] + 1)
                m = qnet.QNet(q["Ptr"].shape[1], SIZES[size])
                info = qnet.fit(m, q["Ptr"], q["ytr"], q["Pvl"], q["yvl"], 2 if a.dry else a.epochs, a.lr, seed, bs=q["bs"])
                for bits in ["float"] + a.bits:
                    if bits == "float":
                        mq, inf = m, info
                    else:
                        mq = copy.deepcopy(m)
                        mq.set_quant(BITS[bits], nets[gname]["fmt"]["I"], q["cal"])
                        before = qnet.bce(mq, q["Pvl"], q["yvl"])
                        inf = qnet.fit(mq, q["Ptr"], q["ytr"], q["Pvl"], q["yvl"], 1 if a.dry else a.qepochs, a.qlr, seed + 100,
                                       bs=q["bs"], lr_end=1e-5)
                        inf["val_loss_before_finetune"] = before
                    key = f"{gname}|{size}|{seed}|{bits}"            # scores over the group's rows only
                    scores[key + "|val"] = qnet.forward_np(mq, q["Pva"]).astype(np.float32)
                    scores[key + "|test"] = qnet.forward_np(mq, q["Pte"]).astype(np.float32)
                    full = np.full(len(va["y"]), -np.inf, np.float32)
                    full[q["kva"]] = scores[key + "|val"]
                    vr = {snr.SN[s]: rate_of(va, full, Tv, s) for s in g}
                    log["configs"][key] = {"val_loss": inf["val_loss"], "best_epoch": inf["best_epoch"],
                                                        "history": inf["history"], "val_top1": vr,
                                                        "val_loss_before_finetune": inf.get("val_loss_before_finetune")}
                    nets[gname][key.split("|", 1)[1]] = mq.export()
                    print(time.strftime("%H:%M:%S"), gname, key, "val loss", round(inf["val_loss"], 5), "epoch", inf["best_epoch"],
                          "val top-1", {k: round(v, 4) for k, v in vr.items()}, "| s", round(time.time() - t0, 1),
                          "| peak GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3), flush=True)
        np.savez(snr.cpath("eval", f"scores_{tag}_s{size}_seed{'-'.join(map(str, a.seeds))}.npz"), **scores)
        del scores
    log["seconds"] = round(time.time() - t0, 1)
    log["peak_rss_GB"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3)
    base = f"{tag}_s{'-'.join(a.sizes)}_seed{'-'.join(map(str, a.seeds))}"
    pickle.dump(nets, open(snr.cpath("models", f"nets_{base}.pkl"), "wb"))
    json.dump(log, open(snr.cpath("eval", f"train_{base}.json"), "w"), indent=1)
    print("seconds", log["seconds"], "peak GB", log["peak_rss_GB"], flush=True)


if __name__ == "__main__":
    main()
