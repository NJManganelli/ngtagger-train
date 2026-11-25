"""One gradient-boosted regression (xgboost, histogram method) of one track parameter, one-step form.

  python -B train.py --target d0 --order near --depth 4 --trees 1000 --lr 0.1 [--angles 0] [--frac 0.5] [--htt]
                     [--loss huber|squared] [--surfaces IL3,IL4,ID3,ID4] [--name-tag X] [--dry | --onefile]

Target: (truth - OT) of the parameter, in the units of UNIT; training on matched tracks (L1TTrack tpIdx >= 0) of the
training files. Inputs: the OT inputs + the slots in the given fill order (truth never enters: build_table.py
screens every input column). Saves the model, and the predictions on every validation and test track at the tree
counts of CHECK (the first n trees of the same model).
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

# target units: d0, z0 in 100 um; rInv in 1e-5 / cm; phi in mrad; tanL in 1e-3
UNIT = {"d0": 1e2, "z0": 1e2, "rInv": 1e5, "phi": 1e3, "tanL": 1e3}
TRUTH_COL = {"d0": 2, "z0": 3, "rInv": 4, "phi": 5, "tanL": 6}
CHECK = [100, 300, 1000, 2000]


def feature_names():
    return drb.OT_FEAT + drb.slot_names()


def column_mask(angles=True, surfaces=None, max_slots=None):
    names = feature_names()
    keep = np.ones(len(names), bool)
    for i, n in enumerate(names):
        if n.startswith("ot_"):
            continue
        surf, slot, d = n.split("_")
        if not angles and d in drb.ANGLE:
            keep[i] = False
        if surfaces is not None and surf not in surfaces:
            keep[i] = False
        if max_slots is not None and int(slot[4:]) >= max_slots.get(surf, 10 ** 6):
            keep[i] = False
    return keep


def load_meta(files, target, tag="", matched_only=True, frac=1.0):
    """Per file: (path stem, selected track indices, scaled target, ids)."""
    out = []
    for sample, f in files:
        d = np.load(drb.table_path(sample, f, tag))
        truth, ids = d["truth"], d["ids"]
        sel = truth[:, 0] > 0 if matched_only else np.ones(len(truth), bool)
        if frac < 1.0:
            ev = ids[:, 1]
            sel &= ev < frac * (ev.max() + 1)
        ot = d["ot"][:, drb.OT_FEAT.index("ot_" + target)].astype(np.float64)
        dy = truth[:, TRUTH_COL[target]] - ot
        if target == "phi":
            dy = drb.FC.wrap(dy)
        idx = np.flatnonzero(sel)
        meta = np.column_stack([np.full(len(idx), 0 if sample == "ttbar" else 1), ids[idx, :3]])
        out.append((f"{sample}_f{f:02d}{tag}", idx, (dy[idx] * UNIT[target]).astype(np.float32), meta,
                    np.abs(truth[idx, TRUTH_COL["d0"]])))
        del d
    return out


def chunks(meta, order, cols, size=8192):
    """(X chunk float32, y chunk) from the memory-mapped input matrices (cache_x.py)."""
    ci = np.flatnonzero(cols)
    for stem, idx, y, *_ in meta:
        X = np.load(os.path.join(drb.OUT, "tables", f"X_{order}_{stem}.npy"), mmap_mode="r")
        for j in range(0, len(idx), size):
            x = np.asarray(X[idx[j]:idx[min(j + size, len(idx)) - 1] + 1])
            x = x[idx[j:j + size] - idx[j]]
            yield (x if len(ci) == x.shape[1] else x[:, ci]), y[j:j + size], j
        del X


class Batches(xgb.DataIter):
    def __init__(self, meta, order, cols, weights=None):
        self.args, self.gen, self.keep = (meta, order, cols), None, None
        self.weights, self.pos = weights, 0
        super().__init__()

    def next(self, input_data):
        if self.gen is None:
            self.gen = chunks(*self.args)
        try:
            self.keep = next(self.gen)
        except StopIteration:
            return False
        n = len(self.keep[1])
        if self.weights is None:
            input_data(data=self.keep[0], label=self.keep[1])
        else:
            input_data(data=self.keep[0], label=self.keep[1], weight=self.weights[self.pos:self.pos + n])
        self.pos += n
        return True

    def reset(self):
        self.gen, self.pos = None, 0


def predict(bst, meta, order, cols, checks, missing):
    out = {n: [] for n in checks}
    for x, *_ in chunks(meta, order, cols):
        for n in checks:
            out[n].append(bst.inplace_predict(x, iteration_range=(0, n), missing=missing))
    return {n: np.concatenate(v) for n, v in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default="d0")
    ap.add_argument("--order", default="near", choices=["near", "arr"])
    ap.add_argument("--depth", type=int, default=4)
    ap.add_argument("--trees", type=int, default=300)
    ap.add_argument("--lr", type=float, default=0.1)
    ap.add_argument("--angles", type=int, default=1)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--htt", action="store_true")
    ap.add_argument("--loss", default="huber")
    ap.add_argument("--empty", default="sentinel", choices=["sentinel", "missing"],
                    help="sentinel: an empty slot is the value -1e9 (always the low side of a split); "
                         "missing: an empty slot is a missing value (each split learns which side it goes)")
    ap.add_argument("--slope", type=float, default=0.0, help="Huber slope in target units; 0 = twice the target's core")
    ap.add_argument("--weight", default="", choices=["", "flat_d0"],
                    help="flat_d0: training weights that make the distribution of |true d0| flat in logarithmic bins "
                         "between 10 um and 1 cm (weight ratio capped at 100); TRUTH used as a training weight only")
    ap.add_argument("--surfaces", default="")
    ap.add_argument("--name-tag", default="")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--onefile", action="store_true")
    a = ap.parse_args()
    free0 = disk_guard()
    t0 = time.time()
    surfaces = a.surfaces.split(",") if a.surfaces else None
    cols = column_mask(bool(a.angles), surfaces)
    missing = float(drb.SENTINEL) if a.empty == "missing" else np.nan
    tag = "_dry" if a.dry else ""
    if a.dry:
        tr_files = va_files = te_files = [("ttbar", 1)]
    elif a.onefile:
        tr_files, va_files, te_files = [("ttbar", 1)], drb.SPLIT["val"], drb.SPLIT["val"]
    else:
        tr_files = drb.SPLIT["train"] + (drb.SPLIT["train_htt"] if a.htt else [])
        va_files, te_files = drb.SPLIT["val"], drb.SPLIT["test"]
    mtr = load_meta(tr_files, a.target, tag, frac=a.frac)
    y = np.concatenate([m[2] for m in mtr])
    q = np.quantile(y, [0.16, 0.84])
    delta = a.slope if a.slope > 0 else float(q[1] - q[0])   # default Huber slope: twice the target's core width
    ntr, nfeat = len(y), int(cols.sum())
    wts = None
    if a.weight == "flat_d0":
        ad0 = np.concatenate([m[4] for m in mtr])
        edges = np.r_[0, np.logspace(-3, 0, 13), np.inf]                  # cm: 10 um ... 1 cm, 4 bins per decade
        b = np.digitize(ad0, edges) - 1
        cnt = np.bincount(b, minlength=len(edges) - 1).astype(float)
        wts = 1.0 / np.maximum(cnt[b], cnt.max() / 100)
        wts = (wts / wts.mean()).astype(np.float32)
    dtr = xgb.QuantileDMatrix(Batches(mtr, a.order, cols, wts), max_bin=256, nthread=3, missing=missing)
    rss_dm = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    par = {"tree_method": "hist", "max_depth": a.depth, "eta": a.lr, "nthread": 3, "max_bin": 256,
           "min_child_weight": 20, "subsample": 0.8, "lambda": 1.0, "base_score": 0.0, "seed": 1}
    if a.loss == "huber":
        par.update(objective="reg:pseudohubererror", huber_slope=delta)
    else:
        par.update(objective="reg:squarederror")
    t1 = time.time()
    bst = xgb.train(par, dtr, a.trees)
    t_train = time.time() - t1
    name = (f"{a.target}_{a.order}_ang{a.angles}_d{a.depth}_n{a.trees}_lr{a.lr:g}_{a.loss}"
            + ("_missing" if a.empty == "missing" else "") + (f"_slope{a.slope:g}" if a.slope > 0 else "")
            + (f"_frac{a.frac:g}" if a.frac < 1 else "") + ("_htt" if a.htt else "")
            + (("_w" + a.weight) if a.weight else "")
            + (("_" + a.surfaces.replace(",", "")) if a.surfaces else "") + a.name_tag
            + ("_dry" if a.dry else "") + ("_onefile" if a.onefile else ""))
    bst.save_model(os.path.join(drb.OUT, "models", name + ".ubj"))
    del dtr
    out = {}
    checks = [n for n in CHECK if n <= a.trees] or [a.trees]
    for role, files in (("val", va_files), ("test", te_files)):
        me = load_meta(files, a.target, tag, matched_only=False)
        pr = predict(bst, me, a.order, cols, checks, missing)
        for n in checks:
            out[f"{role}_pred_n{n}"] = (pr[n] / UNIT[a.target]).astype(np.float32)
        out[f"{role}_ids"] = np.concatenate([m[3] for m in me])
        if role == "val":
            ye = np.concatenate([m[2] for m in me])
            m = np.isfinite(ye)
            val_core = {n: drb.core(out[f"val_pred_n{n}"][m] - ye[m] / UNIT[a.target]) for n in checks}
            val_core0 = drb.core(ye[m] / UNIT[a.target])
    np.savez_compressed(os.path.join(drb.OUT, "eval", "pred_" + name + ".npz"), **out)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    free1 = disk_guard()
    rec = {"name": name, "args": vars(a), "n_train": int(ntr), "n_features": int(nfeat), "huber_slope_units": delta,
           "unit": UNIT[a.target], "seconds_train": round(t_train, 1), "seconds_total": round(time.time() - t0, 1),
           "peak_rss_GB": round(peak, 3), "peak_rss_GB_after_matrix": round(rss_dm, 3), "disk_free_MB_before": free0,
           "disk_free_MB_after": free1, "val_core_OT": val_core0, "val_core": val_core}
    json.dump(rec, open(os.path.join(drb.OUT, "logs", name + ".json"), "w"), indent=1)
    sc = 1e4 if a.target in ("d0", "z0") else 1.0
    print(time.strftime("%H:%M:%S"), name, "train", ntr, "x", nfeat, "| train s", rec["seconds_train"], "| peak GB",
          rec["peak_rss_GB"], "(matrix", rec["peak_rss_GB_after_matrix"], ") | disk MB", free0, "->", free1,
          "| val core OT", round(val_core0 * sc, 5), "->", {n: round(v * sc, 5) for n, v in val_core.items()}, flush=True)


if __name__ == "__main__":
    main()
