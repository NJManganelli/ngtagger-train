"""The skip-price bins the two-layer detector scenarios AAII and IAAI visit first and no fitted scenario populated
(doc-archive/two-layer-track-heads/PLAN_payload_v2.md), fitted with the C1b recipe on their own hits.

  WPC_CANON=<their study tier> python twolayer_skip.py rows  --out DIR --files N [--scen AAII IAAI]   one fit file's rows
  WPC_CANON=...                python twolayer_skip.py fit   --out DIR                          -> DIR/wpc_cuts_c1b_v2.json
  WPC_CANON=...                python twolayer_skip.py check --out DIR [--files 4 6]           the cut on files 4 and 6

Recipe: run_c1b.cut_pass (the C1b cut fit's pass: the disc arm inn_disc with the fitted disc material scale, own and
leave-one-out rows; the fit files TTbar 1, 2, 3, 5, 7-10) on AAII and IAAI, the gate population of cuts.populations
(own primaries, table criterion, clean history), the 99 % quantile per (cut-surface code, first visit) of
cuts._fit_table. The tool files the pass reads by default are checked against the pinned payload's PROVENANCE first.
Two arm defaults changed after C1b (arms.py: truth_modules, window_fallback); they cannot touch a first-visit row (the
seed after Q, before any selection), so a fitted first-visit bin means what a v1 one means; later-visit numbers would
differ, which is why only first-visit bins are fitted.
TARGET (pre-declared): every first-visit bin "S|1" of the gate tables whose v1 entry holds fewer than cuts.MIN_N values
(the bins CMSSW resolves by the fallback chain) and that AAII and IAAI fill with at least MIN_N values in all four
dims. Expected: "2|1" (AAII, barrel layer 2 first), "103|1" (IAAI, barrel layer 3 first visited by a disc-going
track), possibly "102|1" (AAII). Payload v2 = the v1 cut file with only those bins replaced; every other bin is v1's.
Check (pre-declared, C1b's own judgement of a consumer's cut, gates.e1b_consumer / e1b_verdict): on the known-good file
4 and the gate file 6 (never fitted), the replaced bins' coverage with the exact order-statistic null and the pooled
one-sided shortfall bound; over-coverage is MINOR. Later-visit bins of the two scenarios: reported only.
D5 (barrel-only tracks unchanged with the discs on) must be 0 on the fit files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time

import numpy as np

import common as CM
import cuts as CU
import gates as G
import run_c1b as RC

DIMS = ("xy", "xya", "xyb", "xyab")
PAYLOAD = os.path.join(os.path.expanduser("~"), "smartpixels/scratch_local/spixbits/cache/payload")
V1 = os.path.join(PAYLOAD, "wpc_cuts_c1b_v1.json")
SCALE = os.path.join(PAYLOAD, "scalefit_summary.json")


def check_tools():
    """The files the pass reads by default must be the ones payload v1 was made with (PROVENANCE sha256)."""
    import angle_import as AI
    import arms as AR
    import disc_angles as DA
    import disc_material as DM
    import seedmodel as SMOD
    prov = json.load(open(os.path.join(PAYLOAD, "PROVENANCE.json")))
    used = {"seed_model_v1.json": SMOD.MODEL_FILE, "disc_material_v1.json": DM.TABLE, "scalefit_summary.json": SCALE,
            "refit_calibration_v3.json": AR.CALIBRATION, "angle_table_v1a1e_canon_v3.json": AI.TABLE,
            "angle_table_v1a1e_disclocal_canon_v3.json": DA.DISC_TABLE, "spix_module_geometry_D121.json": CM.GEOMETRY}
    for name, path in used.items():
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != prov[name]["sha256"]:
            raise SystemExit(f"{path}: not the {name} payload v1 was made with")


def _rows(a, files, tag):
    CM.FIT_FILES = tuple(files)                     # cut_pass reads the fit files from common
    scale = float(json.load(open(SCALE))["scale"])
    own, loo, d5 = RC.cut_pass(argparse.Namespace(scen=a.scen, chunk=10, nev=a.nev, out=a.out), scale)
    np.savez_compressed(os.path.join(a.out, f"rows_{tag}.npz"), **{f"own__{k}": v for k, v in own.items()},
                        **{f"loo__{k}": v for k, v in loo.items()})
    return d5


def load_rows(a, tag):
    Z = np.load(os.path.join(a.out, f"rows_{tag}.npz"))
    own = {k[5:]: Z[k] for k in Z.files if k.startswith("own__")}
    loo = {k[5:]: Z[k] for k in Z.files if k.startswith("loo__")}
    return own, loo


FIT_FILES = (1, 2, 3, 5, 7, 8, 9, 10)


def rows(a):
    """One lane job per fit file (--files N): its own rows, rows_fit_fNN.npz, and its D5."""
    check_tools()
    for f in a.files:
        if f not in FIT_FILES:
            raise SystemExit(f"file {f} is not a fit file")
        t0 = time.time()
        d5 = _rows(a, (f,), f"fit_f{f:02d}")
        json.dump({"scen": a.scen, "file": f, "D5": d5, "seconds": round(time.time() - t0, 1)},
                  open(os.path.join(a.out, f"rows_fit_f{f:02d}.json"), "w"), indent=1)
        print("rows done", f, d5, flush=True)
        if d5["different"]:
            raise SystemExit(f"MATERIAL: D5 {d5['different']} of {d5['tracks']} barrel-only tracks differ with the discs on")


def fit(a):
    parts = [load_rows(a, f"fit_f{f:02d}") for f in FIT_FILES]          # every fit file must be there
    own = {k: np.concatenate([p[0][k] for p in parts]) for k in parts[0][0]}
    loo = {k: np.concatenate([p[1][k] for p in parts]) for k in parts[0][1]}
    loo["dims"] = {d: loo.pop(f"d_{d}") for d in DIMS}
    new = CU.fit({"calibrated": own}, {"calibrated": loo}, {"scenarios": a.scen}, "smoothed", clean=True)
    v1 = CU.Cuts.load(V1)
    doc = json.loads(json.dumps(v1.doc))
    weak = lambda e: e is None or e["value"] is None or e["n"] < CU.MIN_N        # noqa: E731
    keys = [f"gate|{d}|calibrated" for d in DIMS]
    first = sorted({b for k in keys for b in v1.doc["cuts"][k] if b.endswith("|1") and weak(v1.doc["cuts"][k][b])})
    target = [b for b in first if all(not weak(new.doc["cuts"][k].get(b)) for k in keys)]
    rec = {"rule": "first-visit bins below MIN_N in v1, filled with >= MIN_N by the new scenarios in every dims",
           "v1_weak_first_visit_bins": first, "target": target, "replaced": {}, "new_n_weak_bins": {}}
    for k in keys:
        for b in first:
            e = new.doc["cuts"][k].get(b)
            rec["new_n_weak_bins"][f"{k}/{b}"] = None if e is None else e["n"]
        for b in target:
            e = new.doc["cuts"][k][b]
            S, f = (int(x) for x in b.split("|"))
            rec["replaced"][f"{k}/{b}"] = {"v1_price": float(v1.chi2("gate", k.split("|")[1], "calibrated", [S], [f])[0]),
                                          "v2_price": e["value"], "n": e["n"]}
            doc["cuts"][k][b] = dict(e, source=f"fitted on {', '.join(a.scen)} (twolayer_skip.py)")
    doc["created"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    doc["provenance"] = {"v1": v1.doc["provenance"], "v2": {
        "what": "v1 with the target bins fitted on the two-layer scenarios' own hits (the C1b recipe)", "rule": rec["rule"],
        "target": target, "scenarios": a.scen, "files": list(FIT_FILES), "canon": str(CM.CANON)}}
    CU.Cuts(doc).save(os.path.join(a.out, "wpc_cuts_c1b_v2.json"))
    json.dump(rec, open(os.path.join(a.out, "fit_summary.json"), "w"), indent=1, default=float)
    print(json.dumps(rec, indent=1, default=float), flush=True)
    if not target:
        raise SystemExit("MATERIAL: no bin reaches MIN_N")


def check(a):
    v2 = CU.Cuts.load(os.path.join(a.out, "wpc_cuts_c1b_v2.json"))
    target = v2.doc["provenance"]["v2"]["target"]
    res, mat, minor = {}, [], []
    for f in a.files:
        tag = f"f{f:02d}"
        if not os.path.exists(os.path.join(a.out, f"rows_{tag}.npz")):
            _rows(a, (f,), tag)
        own, loo = load_rows(a, tag)
        gate, _, _ = CU.populations(own, {k: loo[k] for k in ("own_primary", "clean_track", "n_acc") if k in loo})
        surf, first = own["surface"].astype(np.int64), own["first"].astype(np.int64)
        is_t = np.zeros(len(surf), bool)
        for b in target:
            S, fv = (int(x) for x in b.split("|"))
            is_t |= (surf == S) & (first == fv)
        for part, sel in (("target", gate & is_t), ("later visits (reported)", gate & (first == 0))):
            if not sel.any():
                (mat if part == "target" else minor).append(f"{tag}: no {part} rows")
                continue
            for dims in DIMS:
                r = G.e1b_consumer(v2, "gate", f"gate|{dims}|calibrated", own[f"g_{dims}"][sel], surf[sel], first[sel],
                                   own["ev"][sel])
                res[f"{tag}/{part}/{dims}"] = r
                if part == "target":
                    m_, n_ = G.e1b_verdict(f"{'/'.join(a.scen)} {tag}", f"gate|{dims}", r, safe_direction_minor=True)
                    mat += m_
                    minor += n_
    res["MATERIAL"], res["MINOR"], res["PASS"] = mat, minor, not mat
    json.dump(res, open(os.path.join(a.out, "check.json"), "w"), indent=1, default=float)
    for k, r in res.items():
        if isinstance(r, dict):
            print(k, "pooled", {x: round(y, 4) if isinstance(y, float) else y for x, y in r["pooled"].items()},
                  "bins", [(b["bin"], b["n_test"], round(b["coverage"], 4), round(b["z"], 2)) for b in r["bins"]], flush=True)
    print("MATERIAL", mat, "MINOR", minor, flush=True)
    return 0 if not mat else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("rows", "fit", "check"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--scen", nargs="+", default=["AAII", "IAAI"])
    ap.add_argument("--files", type=int, nargs="+", default=[CM.PRED_FILE, 6])
    ap.add_argument("--nev", type=int, default=None, help="events per file (development only)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    return {"rows": rows, "fit": fit, "check": check}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main() or 0)
