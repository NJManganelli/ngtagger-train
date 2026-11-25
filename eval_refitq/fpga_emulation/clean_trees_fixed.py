"""The clean-track trees (detector scenario AAAA) in fixed point: format scan, conifer export, Python bit model.

  python clean_trees_fixed.py scan                       -> OUT/clean_scan_val.json      (validation tracks only)
  python clean_trees_fixed.py export --W 12 --Fs 10      -> OUT/clean_W<W>_Fs<Fs>/ (conifer HLS projects, test codes,
                                                            the Python integer reference, the float model's margins)

The model is read only: output 0 of the present six-target boosters (standard_retrain/models/final_alpha_beta_AAAA/
booster_<window>.json), i.e. the trees with tree_info == 0: 100 trees of depth 3 per window.

Fixed-point definition (pre-declared in RESUME.md, 18:27 CST):
- inputs: one width W for all 81 inputs, a per-input power-of-two binary point (frac bits); codes = floor(x * 2^frac),
  saturated to [-2^(W-1), 2^(W-1) - 1]; NaN -> the most positive code (every node sends missing right);
- thresholds: t_code = ceil(t * 2^frac) (pre-rounded up: x_code < t_code <=> x_grid < t for grid inputs);
- leaves and base score: round to nearest on 2^-Fs; integer bits from |base| + sum over trees of max |leaf|.
- range modes: "thr" (binary point from both windows' clean-forest thresholds: values beyond saturate, which is exact for
  trees) and "train" (binary point from the training tracks' largest |x|).
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

OUT = Path("/Volumes/WDMac/smartpixels_scratch/fpga_emulation")
MODEL = Path("/Volumes/WDMac/smartpixels_scratch/standard_retrain/models/final_alpha_beta_AAAA")
WINDOWS = ("prompt", "displaced")
W_LIST = (8, 10, 12, 14, 16, 18, 20, 22, 24)
AP_INCLUDE = "/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/lib/python3.12/site-packages/hls4ml/templates/vivado/ap_types"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


class Forest:
    """The clean output's trees of one window, as arrays (xgboost node ids)."""

    def __init__(self, wn):
        m = json.load(open(MODEL / f"booster_{wn}.json"))
        L = m["learner"]
        self.base = np.float32(float(L["learner_model_param"]["base_score"].strip("[]").split(",")[0]))
        self.n_features = int(L["learner_model_param"]["num_feature"])
        mdl = L["gradient_booster"]["model"]
        self.tree_ids = [i for i, k in enumerate(mdl["tree_info"]) if k == 0]
        self.trees = []
        for i in self.tree_ids:
            t = mdl["trees"][i]
            d = {"left": np.array(t["left_children"], np.int64), "right": np.array(t["right_children"], np.int64),
                 "feat": np.array(t["split_indices"], np.int64), "cond": np.array(t["split_conditions"], np.float32),
                 "dl": np.array(t["default_left"], bool), "parent": np.array(t["parents"], np.int64)}
            d["split"] = d["left"] != -1
            assert np.all(d["parent"][1:] < np.arange(1, len(d["left"]))), "a child precedes its parent"
            self.trees.append(d)
        self.depth = max(self._depth(t) for t in self.trees)

    @staticmethod
    def _depth(t):
        dep = np.zeros(len(t["left"]), int)
        for i in range(1, len(dep)):
            dep[i] = dep[t["parent"][i]] + 1
        return int(dep.max())

    def thresholds(self, f):
        return np.concatenate([t["cond"][t["split"] & (t["feat"] == f)] for t in self.trees]).astype(np.float64)

    def leaf_nodes(self, X, tcode=None):
        """Reached node per (track, tree). Float path: x < t (NaN -> default direction); code path: x_code < t_code."""
        n = len(X)
        out = np.empty((n, len(self.trees)), np.int64)
        rows = np.arange(n)
        for k, t in enumerate(self.trees):
            node = np.zeros(n, np.int64)
            for _ in range(self.depth):
                isl = ~t["split"][node]
                v = X[rows, t["feat"][node]]
                if tcode is None:
                    go = np.where(np.isnan(v), t["dl"][node], v < t["cond"][node])
                else:
                    go = v < tcode[k][node]
                node = np.where(isl, node, np.where(go, t["left"][node], t["right"][node]))
            assert not t["split"][node].any()
            out[:, k] = node
        return out

    def margin_float32(self, nodes):
        """base + leaves, accumulated in float32 tree by tree (xgboost's order)."""
        F = np.full(len(nodes), self.base, np.float32)
        for k, t in enumerate(self.trees):
            F = (F + t["cond"][nodes[:, k]]).astype(np.float32)
        return F

    def leaf_codes(self, Fs):
        return [np.where(t["split"], 0, np.floor(t["cond"].astype(np.float64) * 2.0 ** Fs + 0.5)).astype(np.int64)
                for t in self.trees]

    def base_code(self, Fs):
        return int(np.floor(float(self.base) * 2.0 ** Fs + 0.5))

    def score_bound(self):
        return abs(float(self.base)) + sum(float(np.max(np.abs(t["cond"][~t["split"]]))) for t in self.trees)


class Formats:
    """Per input: fractional bits `frac` and an offset `off` (2^(W-1) for an unsigned input, 0 for a signed one).

    Code = clip(floor(x * 2^frac) - off, -2^(W-1), 2^(W-1) - 1): one signed W-bit word per input. An input is unsigned
    when every training value (both windows) and every threshold is >= 0; its offset is the top bit inverted, i.e. it uses
    all 2^W codes (free in hardware). `frac` is the finest binary point for which (mode "thr") every threshold of both
    windows' clean forests is a valid code, or (mode "train") the training tracks' largest value is representable and
    every threshold is valid."""

    def __init__(self, forests, D, W, mode):
        self.W, self.mode = W, mode
        lo, hi = -2 ** (W - 1), 2 ** (W - 1) - 1
        nf = forests[0].n_features
        self.frac = np.zeros(nf, np.int64)
        self.off = np.zeros(nf, np.int64)
        self.unsigned = np.zeros(nf, bool)
        for f in range(nf):
            thr = np.concatenate([F.thresholds(f) for F in forests])
            tmin = min(float(D[f"train_min_{w}"][f]) for w in WINDOWS)
            tmax = max(float(np.nanmax(np.abs([D[f"train_min_{w}"][f], D[f"train_max_{w}"][f]]))) for w in WINDOWS)
            uns = bool(np.isfinite(tmin) and tmin >= 0 and (not len(thr) or thr.min() >= 0))
            off = 2 ** (W - 1) if uns else 0

            def valid(fr):
                if len(thr):
                    tc = np.ceil(thr * 2.0 ** fr) - off
                    if not (np.all(tc >= lo if uns else tc > lo) and np.all(tc <= hi)):
                        return False
                if mode == "train" or not len(thr):
                    m = tmax if np.isfinite(tmax) and tmax > 0 else 1.0
                    if math.floor(m * 2.0 ** fr) - off > hi:
                        return False
                return True
            fr = 90
            while not valid(fr):
                fr -= 1
                assert fr > -90, f
            self.frac[f], self.off[f], self.unsigned[f] = fr, off, uns

    def describe(self):
        return [f"ap_{'u' if u else ''}fixed<{self.W},{self.W - int(fr)}>" for fr, u in zip(self.frac, self.unsigned)]


def input_codes(X, fm):
    lo, hi = -2 ** (fm.W - 1), 2 ** (fm.W - 1) - 1
    X = np.asarray(X, np.float64)
    with np.errstate(over="ignore", invalid="ignore"):
        Z = np.floor(X * np.exp2(fm.frac.astype(np.float64))[None, :]) - fm.off[None, :]
    Z = np.where(np.isnan(X), hi, Z)
    return np.clip(Z, lo, hi).astype(np.int64)


def grid_values(Xc, fm):
    """The grid value (as a float) of each input code: what the hardware word means."""
    return (Xc.astype(np.float64) + fm.off[None, :]) * np.exp2(-fm.frac.astype(np.float64))[None, :]


def threshold_codes(forest, fm):
    return [np.where(t["split"], np.ceil(t["cond"].astype(np.float64) * np.exp2(fm.frac[t["feat"]].astype(np.float64)))
                     - fm.off[t["feat"]], 0).astype(np.int64) for t in forest.trees]


def int_score(nodes, lcodes, bcode):
    S = np.full(len(nodes), bcode, np.int64)
    for k, lc in enumerate(lcodes):
        S += lc[nodes[:, k]]
    return S


def logloss(F, y):
    F = np.asarray(F, np.float64)
    return np.where(y > 0, np.logaddexp(0, -F), np.logaddexp(0, F))


def working_point(F, y, fake=0.10):
    """The tree report's rule (sample weights 1): keep the highest scores until 10 % of non-clean tracks are kept."""
    order = np.argsort(-np.asarray(F, np.float64), kind="stable")
    yo = y[order]
    fk = np.cumsum(1 - yo) / max((1 - yo).sum(), 1)
    n = int(np.searchsorted(fk, fake, side="right"))
    return float(F[order[n - 1]]), float(yo[:n].sum() / max(yo.sum(), 1))


def compare(Fref, Fnew, y, cut=None):
    """Decisions at the reference's working point (score >= cut), information change, efficiency and AUC change."""
    from sklearn.metrics import roc_auc_score
    c, eff = working_point(Fref, y)
    cut = c if cut is None else cut
    keep_r = np.asarray(Fref, np.float64) >= c
    keep_n = np.asarray(Fnew, np.float64) >= cut
    _, eff_n = working_point(Fnew, y)
    return {"n": int(len(y)), "same_decision": float(np.mean(keep_r == keep_n)), "n_flipped": int(np.sum(keep_r != keep_n)),
            "d_info_nats": float(np.mean(logloss(Fref, y)) - np.mean(logloss(Fnew, y))),
            "max_abs_score_diff": float(np.max(np.abs(np.asarray(Fnew, np.float64) - np.asarray(Fref, np.float64)))),
            "eff10_ref": eff, "d_eff10": eff_n - eff,
            "d_auc": float(roc_auc_score(y, Fnew) - roc_auc_score(y, Fref)), "cut_ref": c}


def scan(a):
    D = np.load(OUT / "inputs_AAAA_clean.npz")
    forests = {w: Forest(w) for w in WINDOWS}
    res = {"rule": "smallest W and Fs with >= 99.9 % same decisions and |d_info| < 0.0005 nats in both windows (validation)",
           "Fs": {}, "W": {}}
    for wn, F in forests.items():
        X, y = D[f"X_val_{wn}"], D[f"y_val_{wn}"].astype(int)
        nf = F.leaf_nodes(X)
        Ff = F.margin_float32(nf)
        for Fs in (6, 8, 10, 12, 14):
            S = int_score(nf, F.leaf_codes(Fs), F.base_code(Fs)) * 2.0 ** -Fs
            res["Fs"].setdefault(str(Fs), {})[wn] = compare(Ff, S, y)
        for mode in ("thr", "train"):
            for W in W_LIST:
                fm = Formats(list(forests.values()), D, W, mode)
                nq = F.leaf_nodes(input_codes(X, fm), threshold_codes(F, fm))
                res["W"].setdefault(f"{mode}_W{W}", {})[wn] = compare(Ff, F.margin_float32(nq), y)
    for key in ("Fs", "W"):
        for k, v in res[key].items():
            v["passes"] = all(v[w]["same_decision"] >= 0.999 and abs(v[w]["d_info_nats"]) < 0.0005 for w in WINDOWS)
            log(key, k, "passes" if v["passes"] else "fails",
                {w: (round(v[w]["same_decision"], 5), v[w]["n_flipped"], f"{v[w]['d_info_nats']:+.2e}", f"{v[w]['d_eff10']:+.4f}") for w in WINDOWS})
    json.dump(res, open(OUT / "clean_scan_val.json", "w"), indent=1)


def conifer_dict(F, tcodes, lcodes, bcode, Fs, names):
    trees = []
    for t, tc, lc in zip(F.trees, tcodes, lcodes):
        n = len(t["left"])
        feat = np.where(t["split"], t["feat"], -2)
        weight = [[0] * F.n_features for _ in range(n)]
        for i in range(n):
            if feat[i] >= 0:
                weight[i][int(feat[i])] = 1
        trees.append([{"feature": [int(v) for v in feat],
                       "threshold": [float(v) if s else 0.0 for v, s in zip(tc, t["split"])],
                       "weight": weight,
                       "children_left": [int(v) for v in t["left"]], "children_right": [int(v) for v in t["right"]],
                       "value": [float(v) * 2.0 ** -Fs if not s else 0.0 for v, s in zip(lc, t["split"])]}])
    return {"max_depth": F.depth, "n_trees": len(trees), "n_classes": 2, "n_features": F.n_features, "trees": trees,
            "init_predict": [bcode * 2.0 ** -Fs], "norm": 1, "library": "xgboost", "splitting_convention": "<",
            "feature_map": {str(nm): i for i, nm in enumerate(names)}}


def float_dict(F, names):
    trees = []
    for t in F.trees:
        n = len(t["left"])
        feat = np.where(t["split"], t["feat"], -2)
        weight = [[0] * F.n_features for _ in range(n)]
        for i in range(n):
            if feat[i] >= 0:
                weight[i][int(feat[i])] = 1
        trees.append([{"feature": [int(v) for v in feat],
                       "threshold": [float(v) if s else 0.0 for v, s in zip(t["cond"], t["split"])], "weight": weight,
                       "children_left": [int(v) for v in t["left"]], "children_right": [int(v) for v in t["right"]],
                       "value": [float(v) if not s else 0.0 for v, s in zip(t["cond"], t["split"])]}])
    return {"max_depth": F.depth, "n_trees": len(trees), "n_classes": 2, "n_features": F.n_features, "trees": trees,
            "init_predict": [float(F.base)], "norm": 1, "library": "xgboost", "splitting_convention": "<",
            "feature_map": {str(nm): i for i, nm in enumerate(names)}}


def export(a):
    import os
    import conifer
    import xgboost as xgb
    D = np.load(OUT / "inputs_AAAA_clean.npz")
    names = json.load(open(OUT / "inputs_AAAA_clean.json"))["names"]
    forests = {w: Forest(w) for w in WINDOWS}
    W, Fs, mode = a.W, a.Fs, a.mode
    fm = Formats(list(forests.values()), D, W, mode)
    Is = max(int(math.floor(math.log2(F.score_bound()))) + 2 for F in forests.values())
    Ws = Is + Fs
    dest = OUT / f"clean_{mode}_W{W}_Fs{Fs}"
    dest.mkdir(parents=True, exist_ok=True)
    fmt = {"mode": mode, "W": W, "frac_bits": fm.frac.tolist(), "unsigned": fm.unsigned.tolist(),
           "input_type": f"ap_fixed<{W},{W},AP_TRN,AP_SAT> (codes)", "per_input_format": fm.describe(), "Fs": Fs, "score_int_bits": Is,
           "score_type": f"ap_fixed<{Ws},{Is}>", "score_bound": {w: F.score_bound() for w, F in forests.items()}}
    os.environ["XILINX_AP_INCLUDE"] = AP_INCLUDE
    summary = {"format": fmt, "windows": {}}
    for wn, F in forests.items():
        X, y, Fst = D[f"X_test_{wn}"], D[f"y_test_{wn}"].astype(int), D[f"F_test_{wn}"][:, 0]
        # L0: the extracted clean trees in float32 reproduce the stored test margins; conifer's float Python model agrees
        nf = F.leaf_nodes(X)
        Ff = F.margin_float32(nf)
        e = {"L0_max_abs_vs_stored": float(np.max(np.abs(Ff - Fst)))}
        cm = conifer.model.make_model(float_dict(F, names))
        Fc = np.asarray(cm.decision_function(X.astype(np.float64))).reshape(-1)
        e["L0_conifer_python_max_abs_vs_stored"] = float(np.max(np.abs(Fc - Fst)))
        # L1: the Python integer model of the quantised forest
        tc, lc, bc = threshold_codes(F, fm), F.leaf_codes(Fs), F.base_code(Fs)
        Xv, yv = D[f"X_val_{wn}"], D[f"y_val_{wn}"].astype(int)            # the joint check of (W, Fs), validation
        e["L1_vs_float_validation"] = compare(F.margin_float32(F.leaf_nodes(Xv)),
                                              int_score(F.leaf_nodes(input_codes(Xv, fm), tc), lc, bc) * 2.0 ** -Fs, yv)
        Xc = input_codes(X, fm)
        nq = F.leaf_nodes(Xc, tc)
        Sref = int_score(nq, lc, bc)
        # cross-check of the pre-rounded thresholds: xgboost's own traversal of the grid inputs, original float thresholds
        b = xgb.Booster()
        b.load_model(str(MODEL / f"booster_{wn}.json"))
        Xg64 = grid_values(Xc, fm)
        Xg = Xg64.astype(np.float32)
        assert np.array_equal(Xg.astype(np.float64), Xg64), "grid values not exact in float32"
        lx = b.predict(xgb.DMatrix(Xg), pred_leaf=True).astype(np.int64)[:, F.tree_ids]
        e["L1_xgboost_grid_leaves_equal_code_leaves"] = bool(np.array_equal(lx, nq))
        e["L1_tracks_with_a_changed_leaf_vs_float"] = int(np.sum(np.any(nq != nf, axis=1)))
        e["L1_vs_float"] = compare(Fst, Sref * 2.0 ** -Fs, y)
        # write the conifer HLS project and the test vectors (integer codes)
        cfg = {"Backend": "xilinxhls", "OutputDir": str(dest / f"conifer_{wn}"), "ProjectName": f"clean_{wn}",
               "XilinxPart": "xcvp1802-lsvc4072-2MP-e-S", "ClockPeriod": 2.778, "Unroll": True,
               "InputPrecision": f"ap_fixed<{W},{W},AP_TRN,AP_SAT>", "ThresholdPrecision": f"ap_fixed<{W},{W},AP_TRN,AP_SAT>",
               "ScorePrecision": f"ap_fixed<{Ws},{Is}>"}
        hm = conifer.model.make_model(conifer_dict(F, tc, lc, bc, Fs, names), cfg)
        hm.write()
        Xc.astype(np.int32).tofile(dest / f"test_codes_{wn}.i32")
        np.save(dest / f"ref_score_codes_{wn}.npy", Sref)
        np.save(dest / f"float_margin_{wn}.npy", Fst)
        np.save(dest / f"y_{wn}.npy", y.astype(np.int8))
        np.save(dest / f"ref_leaf_nodes_{wn}.npy", nq.astype(np.int16))
        np.save(dest / f"float_leaf_nodes_{wn}.npy", nf.astype(np.int16))
        if a.compile:
            t0 = time.time()
            hm.compile()
            e["conifer_compile_s"] = round(time.time() - t0, 1)
            t0 = time.time()
            Sb = np.asarray(hm.decision_function(Xc.astype(np.float64))).reshape(-1)
            e["conifer_bridge_run_s"] = round(time.time() - t0, 1)
            Sbc = np.round(Sb * 2.0 ** Fs).astype(np.int64)
            assert np.array_equal(Sbc * 2.0 ** -Fs, Sb), "bridge output not on the score grid"
            np.save(dest / f"conifer_bridge_score_codes_{wn}.npy", Sbc)
            e["L2_bridge_vs_L1_lsb_max"] = int(np.max(np.abs(Sbc - Sref)))
            e["L2_bridge_vs_L1_tracks_differing"] = int(np.sum(Sbc != Sref))
            e["L2_bridge_vs_float"] = compare(Fst, Sb, y)
        summary["windows"][wn] = e
        log(wn, json.dumps(e, default=str))
    json.dump(summary, open(dest / "export_summary.json", "w"), indent=1, default=str)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("scan")
    e = sp.add_parser("export")
    e.add_argument("--W", type=int, required=True)
    e.add_argument("--Fs", type=int, required=True)
    e.add_argument("--mode", default="thr", choices=("thr", "train"))
    e.add_argument("--compile", action="store_true")
    a = ap.parse_args()
    {"scan": scan, "export": export}[a.cmd](a)


if __name__ == "__main__":
    main()
