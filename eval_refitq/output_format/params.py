"""Output track word study, part 1: resolution of the five track parameters and the bits that saturate it.

  OMP_NUM_THREADS=3 python -B params.py [--nboot 100]   -> OUT/params.json, printed tables

Reads only (nothing written outside OUT):
  direct_regression_bdt/tables/{ttbar_f09,ttbar_f10,htt_f05}.npz   per-track OT track, seedlessRefit, truth, ids
  direct_regression_bdt/eval/fu5_est_*.npz                         rank-then-fit estimates on the same tracks
Test files only: TTbar 9, 10 and H->tautau 5 (the mixed chain's test roles). Truth is used for evaluation only.

Quantization follows TTTrack_TrackWord: k = floor(x / LSB), clamped to the n-bit two's-complement range, decoded as
(k + 0.5) * LSB. The range is kept at the word's (or a stated one) and the LSB = 2 * range / 2^n.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess

import numpy as np

DRB = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt"
OUT = "/Volumes/WDMac/smartpixels_scratch/output_format"
FILES = [("ttbar", 9), ("ttbar", 10), ("htt", 5)]
OT_COL = [4, 3, 0, 1, 2]            # drb.OT_FEAT: rInv, phi, tanL, z0, d0, ... -> order d0, z0, rInv, phi, tanL
TR_COL = [2, 3, 4, 5, 6]            # truth: tp_d0, tp_z0, tp_rInv, tp_phi0, tp_tanL
PARAMS = ["d0", "z0", "rInv", "phi", "tanL"]
SCALE = np.array([1e4, 1e4, 1e5, 1e3, 1e3])          # um, um, 1e-5 / cm, mrad, 1e-3
UNIT = ["um", "um", "1e-5/cm", "mrad", "1e-3"]
# TTTrack_TrackWord.h: (bits, half range) per parameter; LSB = 2 * half range / 2^bits (tanL: 1/4096 over +-8)
WORD = {"d0": (13, 16.0), "z0": (12, 20.46912512), "rInv": (15, 0.006), "phi": (12, 0.7853981696), "tanL": (16, 8.0)}
ETA_BINS = [(0.0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4), (2.4, 9.9)]
PT_BINS = [(2.0, 3.0), (3.0, 5.0), (5.0, 10.0), (10.0, 1e9)]


def disk_free():
    free = int(subprocess.run(["df", "-m", "/"], capture_output=True, text=True).stdout.split("\n")[1].split()[3])
    if free < 12288:
        raise SystemExit(f"internal disk free {free} MB < 12288 MB: not starting")
    return free


def load():
    D = {k: [] for k in ("ot", "truth", "ids", "refit", "sample")}
    for s, f in FILES:
        d = np.load(os.path.join(DRB, "tables", f"{s}_f{f:02d}.npz"))
        D["ot"].append(d["ot"][:, OT_COL].astype(np.float64))
        D["truth"].append(d["truth"])
        D["ids"].append(d["ids"])
        D["refit"].append(d["refit"][:, :5])
        D["sample"].append(np.full(len(d["ot"]), 0 if s == "ttbar" else 1))
    D = {k: np.concatenate(v) for k, v in D.items()}
    est = {"OT track as stored": D["ot"], "seedlessRefit as stored": D["refit"]}
    E = lambda n: np.load(os.path.join(DRB, "eval", n))                                  # noqa: E731
    z = E("fu5_est_rkmx_out_d3_n50c_0.npz")
    assert int(z["n1"]) == int((D["sample"] == 0).sum()) and len(z["p100"]) == len(D["ot"])
    est["rank-then-fit, recommended: 50x3 ranker, inner 3x3 (regression-fitted step 1)"] = z["p100"]
    z = E("fu5_est_rkmx_out_d4_n50c_1full.npz")
    est["rank-then-fit, best: 50x4 ranker, inner 3x3 (broken-line chain)"] = z["p100"]
    est["rank-then-fit, 50x4 ranker, top choice (broken-line chain)"] = z["top"]
    z = E("fu5_est_rkmx_out_d3_n20c_1full.npz")
    est["rank-then-fit, lean: 20x3 ranker, top choice (broken-line chain)"] = z["top"]
    return D, est


def classes(truth):
    m = truth[:, 0] > 0
    r = np.nan_to_num(truth[:, 9], nan=0)
    return {"prompt": m & (r <= 0.1), "b/c-hadron daughters": m & (truth[:, 8] > 0), "displaced": m & (r > 0.1)}


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def resid(est, truth, j):
    r = est[:, j] - truth[:, TR_COL[j]]
    if PARAMS[j] == "phi":
        r = wrap(r)
    return r * SCALE[j]


def widths(r):
    if len(r) < 40:
        return np.nan, np.nan
    q = np.quantile(r, [0.16, 0.84, 0.025, 0.975])
    return (q[1] - q[0]) / 2, (q[3] - q[2]) / 2


def quantize(x, nbits, half, clamp=True):
    """clamp=False for phi: the word holds phi relative to the sector centre (range +-pi/4 is never reached there);
    the global phi is quantized with the same LSB and no clamp."""
    lsb = 2 * half / 2 ** nbits
    k = np.floor(x / lsb)
    if clamp:
        k = np.clip(k, -2 ** (nbits - 1), 2 ** (nbits - 1) - 1)
    return (k + 0.5) * lsb


def quantize_pw(x, edges, lsbs):
    """Nonuniform symmetric code: on |x| in [edges[i], edges[i+1]) steps of lsbs[i]; saturates at edges[-1]."""
    a, s = np.abs(x), np.sign(x)
    out = np.empty_like(a)
    a = np.minimum(a, edges[-1] * (1 - 1e-12))
    for lo, hi, l in zip(edges[:-1], edges[1:], lsbs):
        m = (a >= lo) & (a < hi)
        out[m] = lo + (np.floor((a[m] - lo) / l) + 0.5) * l
    return s * out


def boot_widths(r, ev, nboot, rng):
    """Event-bootstrap errors of the two widths."""
    u, inv = np.unique(ev, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    b = np.r_[0, np.cumsum(np.bincount(inv))]
    C, W = [], []
    for _ in range(nboot):
        e = rng.integers(0, len(u), len(u))
        idx = np.concatenate([order[b[i]:b[i + 1]] for i in e])
        c, w = widths(r[idx])
        C.append(c)
        W.append(w)
    return float(np.nanstd(C)), float(np.nanstd(W))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nboot", type=int, default=100)
    ap.add_argument("--short", action="store_true")
    a = ap.parse_args()
    print("internal disk free MB:", disk_free(), flush=True)
    D, est = load()
    if a.short:
        n = 5000
        D = {k: v[:n] for k, v in D.items()}
        est = {k: v[:n] for k, v in est.items()}
    T = D["truth"]
    cls = classes(T)
    aeta, pt = np.abs(D["ids"][:, 4]), D["ids"][:, 3]
    ev = (D["sample"] * 10 ** 6 + D["ids"][:, 0] * 1000 + D["ids"][:, 1]).astype(np.int64)
    rng = np.random.default_rng(11)
    res = {"n_tracks": int(len(T)), "n_class": {c: int(m.sum()) for c, m in cls.items()}, "resolution": {}, "scan": {},
           "eta": {}, "pt": {}, "nonuniform_d0": {}, "z0_by_value": {}, "ranges": {}}
    # 1. resolution table: core and 95 % widths per estimate, parameter and class (+ per sample for TTbar / H->tautau)
    for en, e in est.items():
        res["resolution"][en] = {}
        for j, p in enumerate(PARAMS):
            o = {}
            for cn, m in cls.items():
                for sn, sm in (("all", np.ones(len(T), bool)), ("TTbar", D["sample"] == 0), ("H->tautau", D["sample"] == 1)):
                    mm = m & sm & np.isfinite(e[:, j])
                    r = resid(e[mm], T[mm], j)
                    c, w = widths(r)
                    ce, we = boot_widths(r, ev[mm], a.nboot, rng) if sn == "all" else (np.nan, np.nan)
                    o[f"{cn}|{sn}"] = {"n": int(mm.sum()), "core": c, "w95": w, "core_err": ce, "w95_err": we}
            res["resolution"][en][p] = o
        print("resolution done:", en, flush=True)
    # 2. per |eta| and per pT core widths (prompt and b/c), for the estimates that matter
    keep = ["seedlessRefit as stored", "rank-then-fit, recommended: 50x3 ranker, inner 3x3 (regression-fitted step 1)",
            "rank-then-fit, best: 50x4 ranker, inner 3x3 (broken-line chain)", "OT track as stored"]
    for en in keep:
        e = est[en]
        res["eta"][en], res["pt"][en] = {}, {}
        for j, p in enumerate(PARAMS):
            res["eta"][en][p], res["pt"][en][p] = {}, {}
            for cn in ("prompt", "b/c-hadron daughters", "displaced"):
                for lo, hi in ETA_BINS:
                    mm = cls[cn] & (aeta >= lo) & (aeta < hi) & np.isfinite(e[:, j])
                    c, w = widths(resid(e[mm], T[mm], j))
                    res["eta"][en][p][f"{cn}|{lo}-{hi}"] = {"n": int(mm.sum()), "core": c, "w95": w}
                for lo, hi in PT_BINS:
                    mm = cls[cn] & (pt >= lo) & (pt < hi) & np.isfinite(e[:, j])
                    c, w = widths(resid(e[mm], T[mm], j))
                    res["pt"][en][p][f"{cn}|{lo}-{hi}"] = {"n": int(mm.sum()), "core": c, "w95": w}
    # 3. quantization scan at the word's range: relative change of core and 95 % widths, per class, |eta| bin, pT bin
    for en in keep[:3]:
        e = est[en]
        res["scan"][en] = {}
        for j, p in enumerate(PARAMS):
            nb0, half = WORD[p]
            S = {}
            sels = {cn: cls[cn] for cn in ("prompt", "b/c-hadron daughters", "displaced")}
            for cn in ("prompt", "b/c-hadron daughters"):
                for lo, hi in ETA_BINS:
                    sels[f"{cn}|eta {lo}-{hi}"] = cls[cn] & (aeta >= lo) & (aeta < hi)
                for lo, hi in PT_BINS:
                    sels[f"{cn}|pT {lo}-{hi}"] = cls[cn] & (pt >= lo) & (pt < hi)
            ref = {}
            for sn, m in sels.items():
                mm = m & np.isfinite(e[:, j])
                ref[sn] = (mm, widths(resid(e[mm], T[mm], j)))
            for nb in range(nb0 - 6, nb0 + 9):
                eq = e.copy()
                eq[:, j] = quantize(e[:, j], nb, half, clamp=(p != "phi"))
                row = {}
                for sn, (mm, (c0, w0)) in ref.items():
                    if mm.sum() < 200:
                        continue
                    c, w = widths(resid(eq[mm], T[mm], j))
                    row[sn] = {"core_rel": float(c / c0 - 1), "w95_rel": float(w / w0 - 1), "core0": c0, "w950": w0}
                S[nb] = {"lsb": 2 * half / 2 ** nb * SCALE[j], "sel": row}
            res["scan"][en][p] = S
        print("scan done:", en, flush=True)
    # 4. d0 and z0 against their own value (for a nonuniform code), and the share of tracks outside candidate ranges
    edges = [0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 16.0]
    m_all = T[:, 0] > 0
    for en in keep[:3]:
        e = est[en]
        o = {}
        for lo, hi in zip(edges[:-1], edges[1:]):
            mm = m_all & (np.abs(e[:, 0]) >= lo) & (np.abs(e[:, 0]) < hi)
            c, w = widths(resid(e[mm], T[mm], 0))
            sub = {}
            for cn in ("prompt", "b/c-hadron daughters", "displaced"):
                m2 = mm & cls[cn]
                sub[cn] = {"n": int(m2.sum()), "core": widths(resid(e[m2], T[m2], 0))[0]}
                hp = m2 & (pt >= 10)
                sub[cn + ", pT >= 10"] = {"n": int(hp.sum()), "core": widths(resid(e[hp], T[hp], 0))[0]}
            o[f"{lo}-{hi}"] = {"n": int(mm.sum()), "share_of_matched": float(mm.sum() / m_all.sum()), "core": c, "w95": w,
                               "classes": sub}
        res["nonuniform_d0"][en] = o
        oz = {}
        for lo, hi in ((0, 2), (2, 5), (5, 10), (10, 15), (15, 20.5)):
            mm = cls["prompt"] & (np.abs(e[:, 1]) >= lo) & (np.abs(e[:, 1]) < hi)
            c, w = widths(resid(e[mm], T[mm], 1))
            oz[f"{lo}-{hi}"] = {"n": int(mm.sum()), "core": c, "w95": w}
        res["z0_by_value"][en] = oz
    for en, e in est.items():
        f = np.isfinite(e).all(1)
        res["ranges"][en] = {"abs_d0_gt": {str(x): float((np.abs(e[f, 0]) > x).mean()) for x in (1, 2, 4, 8, 16)},
                             "abs_z0_gt": {str(x): float((np.abs(e[f, 1]) > x).mean()) for x in (10, 15, 20.47)},
                             "abs_tanL_gt": {str(x): float((np.abs(e[f, 4]) > x).mean()) for x in (4, 6, 8)},
                             "abs_rInv_gt": {str(x): float((np.abs(e[f, 2]) > x).mean()) for x in (0.0057, 0.006)},
                             "finite": float(f.mean())}
    # 5. nonuniform d0 code tried on the recommended estimate: steps chosen from the per-region cores above
    res["nonuniform_try"] = {}
    for en in keep[:3]:
        e = est[en]
        for name, lsb_um in (("A", [5, 5, 5, 10, 20, 80, 160]), ("B", [10, 10, 10, 20, 40, 160, 320]),
                             ("C", [5, 5, 10, 20, 40, 160, 320])):
            lsbs = [x * 1e-4 for x in lsb_um]
            codes = sum((hi - lo) / l for lo, hi, l in zip(edges[:-1], edges[1:], lsbs))
            eq = e.copy()
            eq[:, 0] = quantize_pw(e[:, 0], edges, lsbs)
            row = {"lsb_um": lsb_um, "codes_per_sign": codes, "bits": int(1 + np.ceil(np.log2(codes)))}
            for cn in ("prompt", "b/c-hadron daughters", "displaced"):
                mm = cls[cn] & np.isfinite(e[:, 0])
                c0, w0 = widths(resid(e[mm], T[mm], 0))
                c, w = widths(resid(eq[mm], T[mm], 0))
                row[cn] = {"core_rel": float(c / c0 - 1), "w95_rel": float(w / w0 - 1)}
                hp = mm & (pt >= 10)
                c0, w0 = widths(resid(e[hp], T[hp], 0))
                c, w = widths(resid(eq[hp], T[hp], 0))
                row[cn + ", pT >= 10"] = {"core_rel": float(c / c0 - 1), "w95_rel": float(w / w0 - 1)}
            res["nonuniform_try"][f"{en}|{name}"] = row
    tag = "_short" if a.short else ""
    json.dump(res, open(os.path.join(OUT, f"params{tag}.json"), "w"), indent=1, default=float)
    print("written", os.path.join(OUT, f"params{tag}.json"))


if __name__ == "__main__":
    main()
