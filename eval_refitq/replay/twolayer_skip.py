"""The skip-price bins the two-layer detector scenarios AAII and IAAI visit and no fitted scenario populated
(doc-archive/two-layer-track-heads/README.md, "Refit payload windows"), fitted with the C1b recipe on their own hits.

  WPC_CANON=<their study tier> python twolayer_skip.py rows  --out DIR [--scen AAII IAAI]      fit files, own rows
  WPC_CANON=...                python twolayer_skip.py fit   --out DIR                          -> DIR/wpc_cuts_c1b_v2.json
  WPC_CANON=...                python twolayer_skip.py check --out DIR [--files 4 6]           the cut on files 4 and 6

Recipe: run_c1b.cut_pass (the C1b cut fit's pass: the disc arm with the fitted disc material scale, own and
leave-one-out rows; the fit files TTbar 1, 2, 3, 5, 7-10) on AAII and IAAI, the gate population of cuts.populations
(own primaries, table criterion, clean history), the 99 % quantile per (cut-surface code, first visit) of cuts._fit_table.
Payload v2 = the v1 cut file with ONLY the target bins (TARGET, every dims) replaced by these fits, each only if it
holds at least cuts.MIN_N values; every other bin, hence every other scenario's skip price, is v1's.
TARGET = the bins the CMSSW fallback counts of AAII (IL2, first visit) and IAAI (IL3, first barrel visit of a
disc-going track) named: "2|1" and "103|1".
Check (pre-declared): on the known-good file 4 and the gate file 6 (never fitted), per scenario, target bin and dims with
at least 200 gate-population hits, the share above the v2 cut must be 1 % within three binomial errors; a failure is
MATERIAL.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import common as CM
import cuts as CU
import run_c1b as RC

TARGET = ("2|1", "103|1")
DIMS = ("xy", "xya", "xyb", "xyab")
V1 = os.path.join(os.path.expanduser("~"), "smartpixels/scratch_local/spixbits/cache/payload/wpc_cuts_c1b_v1.json")
SCALE = os.path.join(os.path.dirname(V1), "scalefit_summary.json")


def _args(a, files):
    """cut_pass's arguments, on the given files (it reads CM.FIT_FILES)."""
    CM.FIT_FILES = tuple(files)
    return argparse.Namespace(scen=a.scen, chunk=10, nev=None, out=a.out)


def _rows(a, files, tag):
    scale = float(json.load(open(SCALE))["scale"])
    own, loo, d5 = RC.cut_pass(_args(a, files), scale)
    np.savez_compressed(os.path.join(a.out, f"rows_{tag}.npz"), **{f"own__{k}": v for k, v in own.items()},
                        **{f"loo__{k}": v for k, v in loo.items()})
    return own, loo, d5


def load_rows(a, tag):
    Z = np.load(os.path.join(a.out, f"rows_{tag}.npz"))
    own = {k[5:]: Z[k] for k in Z.files if k.startswith("own__")}
    loo = {k[5:]: Z[k] for k in Z.files if k.startswith("loo__")}
    loo["dims"] = {d: loo.pop(f"d_{d}") for d in DIMS}
    return own, loo


def rows(a):
    t0 = time.time()
    _, _, d5 = _rows(a, CM.FIT_FILES, "fit")
    json.dump({"files": list(CM.FIT_FILES), "scen": a.scen, "D5": d5, "seconds": round(time.time() - t0, 1)},
              open(os.path.join(a.out, "rows_fit.json"), "w"), indent=1)
    print("rows done", d5, flush=True)


def fit(a):
    own, loo = load_rows(a, "fit")
    new = CU.fit({"calibrated": own}, {"calibrated": loo}, {"scenarios": a.scen}, "smoothed", clean=True)
    v1 = CU.Cuts.load(V1)
    doc = json.loads(json.dumps(v1.doc))
    rec = {"target": list(TARGET), "replaced": {}, "kept": {}, "v1_fallback_bins_seen": {}}
    for dims in DIMS:
        key = f"gate|{dims}|calibrated"
        for b in TARGET:
            e = new.doc["cuts"][key].get(b)
            if e is not None and e["value"] is not None and e["n"] >= CU.MIN_N:
                doc["cuts"][key][b] = dict(e, source=f"fitted on {', '.join(a.scen)} (twolayer_skip.py)")
                rec["replaced"][f"{key}/{b}"] = {"v1": v1.doc["cuts"][key].get(b), "v2": e,
                                                 "v1_price": float(v1.chi2("gate", dims, "calibrated", [int(b.split("|")[0])], [int(b.split("|")[1])])[0])}
            else:
                rec["kept"][f"{key}/{b}"] = {"new": e}
        for b, e in new.doc["cuts"][key].items():            # what else the new scenarios fill that v1 resolves by fallback
            o = v1.doc["cuts"][key].get(b)
            if "|" in b and (o is None or o["value"] is None or o["n"] < CU.MIN_N) and e["n"] > 0:
                rec["v1_fallback_bins_seen"][f"{key}/{b}"] = {"n_new": e["n"], "value_new": e["value"]}
    doc["created"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    doc["provenance"] = {"v1": v1.doc["provenance"], "v2": {
        "what": "v1 with the target bins fitted on the two-layer scenarios' own hits (the C1b recipe)",
        "target": list(TARGET), "scenarios": a.scen, "files": list(CM.FIT_FILES), "canon": str(CM.CANON),
        "v1_file": V1}}
    CU.Cuts(doc).save(os.path.join(a.out, "wpc_cuts_c1b_v2.json"))
    json.dump(rec, open(os.path.join(a.out, "fit_summary.json"), "w"), indent=1, default=float)
    print(json.dumps({k: {kk: (vv["v1_price"], vv["v2"]["value"], vv["v2"]["n"]) for kk, vv in rec[k].items()}
                      for k in ("replaced",)}, indent=1, default=float), flush=True)
    print("kept", list(rec["kept"]), "other fallback bins seen", rec["v1_fallback_bins_seen"], flush=True)


def check(a):
    v2 = CU.Cuts.load(os.path.join(a.out, "wpc_cuts_c1b_v2.json"))
    res, ok = {}, True
    for f in a.files:
        own, loo = load_rows(a, f"f{f:02d}") if os.path.exists(os.path.join(a.out, f"rows_f{f:02d}.npz")) else (None, None)
        if own is None:
            own, loo, _ = _rows(a, (f,), f"f{f:02d}")
            loo["dims"] = {d: loo.pop(f"d_{d}") for d in DIMS}
        gate, _, _ = CU.populations(own, loo, clean=True)
        for b in TARGET:
            S, fv = (int(x) for x in b.split("|"))
            m = gate & (own["surface"] == S) & (own["first"] == bool(fv))
            for dims in DIMS:
                cut = float(v2.chi2("gate", dims, "calibrated", [S], [fv])[0])
                x = own[f"g_{dims}"][m]
                x = x[np.isfinite(x)]
                n = len(x)
                share = float(np.mean(x > cut)) if n else float("nan")
                err = float(np.sqrt(0.01 * 0.99 / n)) if n else float("nan")
                passed = bool(n < 200 or abs(share - 0.01) <= 3 * err)
                ok &= passed
                res[f"f{f:02d}/{b}/{dims}"] = {"n": n, "cut": cut, "share_above": share, "binomial_err": err,
                                               "judged": n >= 200, "pass": passed}
    res["PASS"] = bool(ok)
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    for k, v in res.items():
        print(k, v, flush=True)
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("rows", "fit", "check"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--scen", nargs="+", default=["AAII", "IAAI"])
    ap.add_argument("--files", type=int, nargs="+", default=[CM.PRED_FILE, 6])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    return {"rows": rows, "fit": fit, "check": check}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main() or 0)
