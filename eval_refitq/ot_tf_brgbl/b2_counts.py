"""Phase 2, B2: displaced particles in the local TTbar (training 1, 2, 3, 5, 7; validation 8; test 9, 10) and H->tautau
1-5 files, by |d0| and production radius, with the declared definition (PLAN.md phase-2 addendum B2).
  python -B b2_counts.py   -> out/b2_counts.json"""
import json
import os

import numpy as np

import otcommon as C

D0 = [0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
RV = [0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0]


def table(sample, f):
    P = dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))
    nev = len(np.unique(P["p_ev"]))
    rv = np.hypot(P["p_vx"], P["p_vy"])
    base = ((P["p_bx"] == 0) & (P["p_charge"] != 0) & (P["p_pt"] > 2) & (np.abs(P["p_eta"]) < 2.4)
            & (np.abs(P["p_z0"]) < 30) & (np.abs(P["p_d0"]) < 10) & (rv < 20))
    find = (P["p_nstub"] >= 4) & (P["p_nlay"] >= 4)
    disp = base & find & (np.abs(P["p_d0"]) >= 0.1)
    ad = np.abs(P["p_d0"])
    return {"events": nev,
            "displaced_findable": int(disp.sum()),
            "displaced_in_acceptance_any_stubs": int((base & (ad >= 0.1)).sum()),
            "by_absd0_findable": np.histogram(ad[base & find], D0)[0].tolist(),
            "by_prodradius_findable_displaced": np.histogram(rv[disp], RV)[0].tolist(),
            "absd0_quantiles_displaced": np.quantile(ad[disp], [0.5, 0.9, 0.99]).round(3).tolist() if disp.any() else None,
            "pt_quantiles_displaced": np.quantile(P["p_pt"][disp], [0.5, 0.9]).round(2).tolist() if disp.any() else None,
            "prodradius_quantiles_displaced": np.quantile(rv[disp], [0.5, 0.9, 0.99]).round(3).tolist() if disp.any() else None}


out = {"d0_edges_cm": D0, "prodradius_edges_cm": RV, "files": {}}
for group in ("train", "val", "test", "test_htt"):
    for s, f in C.ROLES[group]:
        out["files"][f"{s}_f{f:02d}"] = table(s, f)
for key in ("ttbar", "htt"):
    rows = [v for k, v in out["files"].items() if k.startswith(key)]
    out[key] = {"events": sum(r["events"] for r in rows), "displaced_findable": sum(r["displaced_findable"] for r in rows),
                "by_absd0_findable": np.sum([r["by_absd0_findable"] for r in rows], 0).tolist(),
                "by_prodradius_findable_displaced": np.sum([r["by_prodradius_findable_displaced"] for r in rows], 0).tolist()}
json.dump(out, open(os.path.join(C.OUT, "b2_counts.json"), "w"), indent=1)
for key in ("ttbar", "htt"):
    print(key, out[key])
for k, v in out["files"].items():
    print(k, v["events"], v["displaced_findable"], v["absd0_quantiles_displaced"], v["prodradius_quantiles_displaced"], v["pt_quantiles_displaced"])
