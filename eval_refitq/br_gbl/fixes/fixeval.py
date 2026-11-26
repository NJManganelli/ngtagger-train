"""Evaluation of the fix-package lines (plan: doc-archive/br-gbl/FIX_PACKAGE.md): the five decision columns,
displaced-not-b/c d0, prompt 1/R at pT >= 10 GeV and the IL3 barrel-end skip rate, with paired event-bootstrap errors.

  python -B fixeval.py compare --set val|test --lines rebuild,fix1,...  [--pairs a:b,c:d]  [--name NAME]
  python -B fixeval.py retune                                          # validation: price x threshold grid, the pick
"""
from __future__ import annotations

import argparse
import json
import os
import sys

os.environ.setdefault("DRB_SPLIT", "mixed")
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402

import drb  # noqa: E402
import fitc  # noqa: E402
from check_slots import classes  # noqa: E402
from pricecond import DI, HF, PR, draws_of  # noqa: E402

BASE = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes")
CHAIN, EVAL, SIDE = (os.path.join(BASE, d) for d in ("chain", "eval", "side"))
FILES = {"val": drb.SPLIT["val"] + drb.SPLIT["val_htt"], "test": drb.SPLIT["test"] + drb.SPLIT["test_htt"]}
COLS = [("b/c d0", 0, "hf", "core"), ("prompt z0 core", 1, "pr", "core"), ("prompt z0 95 %", 1, "pr", "w95"),
        ("prompt d0", 0, "pr", "core"), ("displaced d0", 0, "di", "core"), ("displaced, not b/c, d0", 0, "dnb", "core"),
        ("prompt 1/R at pT >= 10 GeV", 2, "prhi", "core")]
DEC = [c[0] for c in COLS[:5]]
PRICES = [25.0, 50.0, 100.0, 200.0, 400.0]
THRS = [13.8, 25.0, 50.0, 100.0, 200.0]


def tagf(s, f):
    return f"{s}_f{f:02d}"


def line_dir(name):
    return os.path.join(CHAIN, f"AAAA_none_rkmx_out_d3_n50c_{name}")


def load_line(name, set_):
    keys = ("fit", "ot", "truth", "ids", "sample", "U", "otop_used", "otop_own", "own")
    parts = [np.load(os.path.join(line_dir(name), f"{tagf(s, f)}.npz")) for s, f in FILES[set_]]
    return {k: np.concatenate([p[k] for p in parts]) for k in keys}


def masks(L):
    tru = L["truth"]
    cl = classes(tru)
    r = np.nan_to_num(tru[:, 9], nan=0.0)
    dnb = (tru[:, 0] > 0) & (r > 0.1) & ~(tru[:, 8] > 0)
    pt = L["ids"][:, 3]
    return {"hf": cl[HF], "pr": cl[PR], "di": cl[DI], "dnb": dnb, "prhi": cl[PR] & (pt >= 10.0)}


def il3_skip(L):
    aeta = np.abs(L["ids"][:, 4])
    m = (L["truth"][:, 0] > 0) & (aeta >= 1.6) & (aeta < 2.0) & L["otop_used"][:, 2]
    sk = m & ~np.isfinite(L["U"][:, 2])
    n = int(m.sum())
    p = float(sk.sum() / max(n, 1))
    return {"tracks with IL3 in the outer pair": n, "share left out": p, "error": float(np.sqrt(p * (1 - p) / max(n, 1))),
            "own share of those left out": float(L["otop_own"][sk, 2].mean()) if sk.any() else None}


def evaluate(L, est, nboot, pairs):
    """est: {name: fit (n x 5)}; widths and paired differences with event bootstrap."""
    M = masks(L)
    draws = draws_of({"sample": L["sample"].astype(np.int64), "ids": L["ids"]}, nboot)
    names = list(est)
    tru = L["truth"]
    out = {"values": {}, "diffs": {}}
    for cn, j, mk, kd in COLS:
        m = M[mk]
        res = np.column_stack([est[n][:, j] - tru[:, fitc.TR_COL[j]] for n in names])
        if j == 3:
            res = drb.FC.wrap(res)
        Rm = (res * fitc.SCALE[j]).astype(np.float32)
        wi = 0 if kd == "core" else 1
        v = fitc.widths(Rm[m])[wi]
        B = np.array([fitc.widths(Rm[d][m[d]])[wi] for d in draws])
        out["values"][cn] = {n: [float(v[i]), float(np.nanstd(B[:, i]))] for i, n in enumerate(names)}
        out["diffs"][cn] = {f"{a} - {b}": [float(v[names.index(a)] - v[names.index(b)]), float(np.nanstd(B[:, names.index(a)] - B[:, names.index(b)]))]
                            for a, b in pairs}
    return out


def compare(a):
    lines = a.lines.split(",")
    Ls = {n: load_line(n, a.set) for n in lines}
    ref = Ls[lines[0]]
    for n, L in Ls.items():
        assert np.array_equal(L["ids"], ref["ids"]), f"{n} not aligned"
    est = {n: L["fit"] for n, L in Ls.items()}
    pairs = [tuple(p.split(":")) for p in a.pairs.split(",")] if a.pairs else [(lines[i], lines[i - 1]) for i in range(1, len(lines))]
    n1 = int((ref["sample"] == 0).sum())
    res = {}
    for lab, sl in (("TTbar", slice(0, n1)), ("H->tautau", slice(n1, None)), ("combined", slice(None))):
        Lsl = {k: v[sl] for k, v in ref.items()}
        res[lab] = evaluate(Lsl, {n: e[sl] for n, e in est.items()}, a.nboot, pairs)
    res["IL3 barrel end"] = {n: il3_skip(L) for n, L in Ls.items()}
    W = res["combined"]["diffs"]
    res["readings"] = {}
    for a_, b_ in pairs:
        k = f"{a_} - {b_}"
        better = [c for c in DEC if W[c][k][0] < -2 * W[c][k][1]]
        worse = [c for c in DEC if W[c][k][0] > 2 * W[c][k][1]]
        within1 = all(abs(W[c][k][0]) <= W[c][k][1] for c in DEC)
        res["readings"][k] = {"better beyond 2": better, "worse beyond 2": worse, "all five within 1 paired error": within1}
    name = a.name or f"{a.set}_{'_'.join(lines)}"
    json.dump(res, open(os.path.join(EVAL, f"cmp_{name}.json"), "w"), indent=1)
    V = res["combined"]["values"]
    print("#####", a.set, "combined")
    for n in lines:
        print(f"  {n:12s} " + " | ".join(f"{c} {V[c][n][0]:.2f}" for c, *_ in COLS) + f" | IL3 end skip {res['IL3 barrel end'][n]['share left out']:.3f} ({res['IL3 barrel end'][n]['tracks with IL3 in the outer pair']})")
    for a_, b_ in pairs:
        k = f"{a_} - {b_}"
        print(f"  {k:24s} " + " | ".join(f"{c[:12]} {W[c][k][0]:+.2f}±{W[c][k][1]:.2f}" for c, *_ in COLS) + f" | {res['readings'][k]}")


def retune(a):
    """Validation: price x threshold grid around the line fixes 1-4 (2 bits); the declared rule picks."""
    base = "fix1234"
    Lb = load_line(base, "val")
    est, meta = {}, {}
    for thr in THRS:
        nm = base if thr == 25.0 else f"{base}_thr{thr:g}"
        L = load_line(nm, "val")
        assert np.array_equal(L["ids"], Lb["ids"])
        S = [np.load(os.path.join(SIDE, f"{nm}_{tagf(s, f)}.npz")) for s, f in FILES["val"]]
        chi = np.concatenate([z["chi_all"] for z in S]).astype(np.float64)
        nsk = np.concatenate([z["nsk_all"] for z in S]).astype(np.float64)
        dall = np.concatenate([z["d_all"] for z in S])
        rows = np.arange(len(chi))
        for p in PRICES:
            best = np.argmin(chi + p * nsk, axis=1)
            key = f"price {p:g}, threshold {thr:g}"
            est[key] = L["ot"] + dall[rows, best].astype(np.float64)
            meta[key] = (p, thr)
        if thr == 25.0:
            chk = np.abs(est["price 100, threshold 25"] - Lb["fit"]).max()
    ref = "price 100, threshold 25"
    pairs = [(k, ref) for k in est if k != ref]
    R = evaluate(Lb, est, a.nboot, pairs)
    grid = {}
    for k in est:
        vals = [R["values"][c][k][0] for c in DEC]
        ratio = float(np.mean([vals[i] / R["values"][c][ref][0] for i, c in enumerate(DEC)]))
        adm = k == ref or all(R["diffs"][c][f"{k} - {ref}"][0] <= 2 * R["diffs"][c][f"{k} - {ref}"][1] for c in DEC)
        grid[k] = {"price": meta[k][0], "threshold": meta[k][1], "admissible": bool(adm), "mean ratio": ratio,
                   "columns": {c: R["values"][c][k] for c in DEC},
                   "change": {c: R["diffs"][c].get(f"{k} - {ref}") for c in DEC}}
    ok = {k: v for k, v in grid.items() if v["admissible"]}
    pick = min(ok, key=lambda k: ok[k]["mean ratio"])
    if ok[pick]["mean ratio"] >= grid[ref]["mean ratio"]:
        pick = ref
    out = {"price": grid[pick]["price"], "thr": grid[pick]["threshold"], "pick": pick, "reference check (largest |difference|)": float(chk),
           "grid": grid}
    json.dump(out, open(os.path.join(EVAL, "retune_pick.json"), "w"), indent=1)
    print("pick", pick, "mean ratio", ok[pick]["mean ratio"], "check", chk)
    for k, v in sorted(grid.items(), key=lambda x: x[1]["mean ratio"])[:10]:
        print(f"  {k:30s} admissible {v['admissible']} ratio {v['mean ratio']:.4f} " + " ".join(f"{c[:10]} {v['change'][c][0]:+.2f}±{v['change'][c][1]:.2f}" for c in DEC if v['change'][c]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["compare", "retune"])
    ap.add_argument("--set", default="val")
    ap.add_argument("--lines", default="")
    ap.add_argument("--pairs", default="")
    ap.add_argument("--name", default="")
    ap.add_argument("--nboot", type=int, default=200)
    a = ap.parse_args()
    os.makedirs(EVAL, exist_ok=True)
    {"compare": compare, "retune": retune}[a.cmd](a)


if __name__ == "__main__":
    main()
