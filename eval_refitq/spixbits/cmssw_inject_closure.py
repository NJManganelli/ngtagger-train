"""The in-job track and head closure of the quantization scenarios stored simultaneously in the CMSSW nano
(doc-archive/four-variant-embedding/PLAN.md section 4, track and head level, in-job, and the decision of 2026-11-21):
the Python replay re-run on the pilot's own study-tier file (its stored clusters and OT tracks), per quantization
scenario, against the CMSSW track sets in the same file (slim or full).

Per trunc scenario (material criteria): >= 99 % of the refitted tracks with identical accepted-cluster sets; for those
|delta parameter| <= 0.01 sigma for >= 99.9 %; the share of tracks with any head output differing by more than 1e-3
at most 2 % (floor 0 under the decision of 2026-11-21); where CMSSW wrote its head inputs (writeFeatures, TEST ONLY)
and they are bit-identical in float32 to the replay's, outputs within 1e-5 x max(1, |value|). notruncfloat (the
canonical chain at full precision) is reported against its stored-precision floor.

  python cmssw_inject_closure.py <study-tier nano> [--nev N] [--out result.json] [--save arrays.npz] [--defect NAME]
  (--save: per quantization scenario and track, in the replay's track order: run, lumi, event, track index, both
  routes' parameters, the Python covariance diagonal, accepted-cluster count and accepted clusters (cluster-table
  index, -1 padded), heads and inputs)
                                  [--scenarios notruncfloat,...] [--heads <npz dir>]

With --scenarios notruncfloat --input-check on a study tier made at the cluster table's full precision (closurePrecision)
and with writeFeatures, it is package 6's head-input check (Round 2 amendment 5, as the physicist rewrote it on
2026-11-21): every head input the refit does not compute (NOT_REFIT_COMPUTED: the OT track's 1-13, the counts and
constants 19-24, 28, 32, 35) agrees to 1e-6 relative for the tracks with identical accepted clusters (material); the
inputs the refit computes are reported as the distribution of their relative differences; the tracks whose clusters
differ are listed.

--defect plants a defect on the Python side (section 4's planted defects at track level): errors_not_following (the
errors without the quantization variance), flags_off (range codes treated as values); the closure must then fail.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import awkward as ak
import numpy as np

SCEN = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
HEADS_DIR = Path.home() / "smartpixels/doc-archive/spix-bits-refit-study/parametrization/prompt_v2/heads/per_quantization_enlarged"
PARS = ("rInv", "phi", "tanL", "z0", "d0")
HEAD_OUT = ("clean", "d0", "z0", "tanl", "rinv", "phi")
CI_WIDTH = 12                                       # the saved accepted-cluster indices, -1 padded (visit slots <= 12)
NOT_REFIT_COMPUTED = tuple(range(1, 14)) + (19, 20, 21, 22, 23, 24, 28, 32, 35)    # 1-based head inputs (SPEC.md order)


def table(q):
    return "L1TSmartPixelsTrack" + ("" if q == "notruncfloat" else q[:1].upper() + q[1:])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("nano")
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--out", default="")
    ap.add_argument("--save", default="")
    ap.add_argument("--defect", default="", choices=("", "errors_not_following", "flags_off"))
    ap.add_argument("--scenarios", default=",".join(SCEN))
    ap.add_argument("--heads", default=str(HEADS_DIR), help="the per-quantization-scenario heads (<key>_<mask>.npz)")
    ap.add_argument("--input-check", action="store_true",
                    help="package 6's head-input check: the nano is made at closurePrecision; material for notruncfloat")
    a = ap.parse_args()
    scens = {q: SCEN[q] for q in a.scenarios.split(",")}
    import uproot
    import heads as HD
    import run_scan as RS
    import study as ST
    ST.CM.set_collection("prompt")
    HD.expect_collection("prompt")
    S = RS.Study()
    EM, AR, CM = S.EM, S.AR, S.CM
    reg = json.load(open(Path(__file__).resolve().parent / "arms.json"))
    specs = {x["name"]: dict(x["spec"]) for x in reg["arms"]}
    for k in ("up_y_7b", "alloc_4444"):
        if a.defect == "errors_not_following":
            specs[k]["errors_not_following"] = True
        elif a.defect == "flags_off":
            specs[k]["flag"] = "off"
    path = a.nano
    cfg = CM.producer_config(path)
    scen = CM.mask_of(cfg)
    tools = ST.tools(cfg)
    arms = {k: RS.build_arm(AR, cfg, k, specs[k]) for k in scens.values()}
    heads = {q: HD.Heads.from_npz(Path(a.heads) / f"{k}_{scen}.npz", scen) for q, k in scens.items()}
    keys = AR.OP._keys(path)
    br = list(dict.fromkeys(AR.branches(path) + HD.nano_branches(keys) + ["run", "luminosityBlock", "event"]
                            + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")))
    ev = uproot.open(path)["Events"]
    fk = set(ev.keys())
    rows = {q: [] for q in scens}
    max_slots = 0
    for start, A in CM.iterate(path, br, chunk=10, nev=a.nev):
        ctx = AR.prepare(A, S.geo)
        kpt = CM.pt_constant(ctx)
        B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT)
        Ts = HD.stored_columns(A)
        n_ev = len(A["event"])
        tev = ctx["tev"]
        toff = np.concatenate([[0], np.cumsum(ctx["T"]["_n"])])
        coff = ctx["coff"]
        for q, k in scens.items():
            spec = specs[k]
            ctx_a = ctx if k == RS.BASE else EM.emulate(ctx, B, spec, S.LT)
            out = AR.run_arm(ctx_a, S.geo, cfg, scen, arms[k], S.tools_for(tools, spec))
            max_slots = max(max_slots, out["rec"]["chi2"].shape[1])
            Tr = HD.replay_columns(S, ctx_a, out, Ts, kpt, cfg, alpha_sent=True)
            X, _ = HD.matrix(Tr)
            m = heads[q].margins(X, Tr["r_d0"])
            o = np.column_stack([1 / (1 + np.exp(-m[:, 0])), m[:, 1:]])
            acc = out["rec"]["acc"] & out["refit"][:, None]
            ci = np.where(acc, out["rec"]["ci"] - coff[tev][:, None], -1)
            # the CMSSW side of the same entries
            t = table(q)
            cols = [f"{t}_{p}" for p in PARS] + [f"{t}_cov_{p}_{p}" for p in PARS] + [f"{t}_head_{h}" for h in HEAD_OUT] \
                + [f"{t}_spixRefitPerformed", f"{t}Cluster_trackIdx", f"{t}Cluster_clusterIdx"]
            feat = [c for c in (f"{t}_head_feature{i}" for i in range(38)) if c in fk]
            C = ev.arrays(cols + feat, entry_start=start, entry_stop=start + n_ev)
            ntrk = ak.to_numpy(ak.num(C[f"{t}_{PARS[0]}"]))
            assert np.array_equal(ntrk, np.asarray(ctx["T"]["_n"])), f"{t}: track counts differ from L1TTrack's"
            g = {p: ak.to_numpy(ak.flatten(C[f"{t}_{p}"])).astype(np.float64) for p in PARS}
            sg = {p: np.sqrt(np.abs(ak.to_numpy(ak.flatten(C[f"{t}_cov_{p}_{p}"])).astype(np.float64))) for p in PARS}
            ho = np.column_stack([ak.to_numpy(ak.flatten(C[f"{t}_head_{h}"])) for h in HEAD_OUT]).astype(np.float64)
            # accepted clusters per track from the link table
            lt, lc = C[f"{t}Cluster_trackIdx"], C[f"{t}Cluster_clusterIdx"]
            cm = [[] for _ in range(ctx["ntrk"])]
            for e in range(n_ev):
                for ti, cidx in zip(ak.to_numpy(lt[e]), ak.to_numpy(lc[e])):
                    cm[toff[e] + ti].append(int(cidx))
            same = np.array([sorted(cm[i]) == sorted(int(x) for x in ci[i] if x >= 0) for i in range(ctx["ntrk"])])
            Fc = np.column_stack([ak.to_numpy(ak.flatten(C[c])) for c in feat]).astype(np.float32) if len(feat) == 38 else None
            rows[q].append({"run": np.asarray(A["run"])[tev], "lumi": np.asarray(A["luminosityBlock"])[tev],
                            "event": np.asarray(A["event"])[tev], "itrk": np.arange(ctx["ntrk"]) - toff[tev],
                            "cov_py": np.einsum("nii->ni", out["C"]), "nacc_py": acc.sum(1),
                            "ci_py": np.pad(ci, ((0, 0), (0, CI_WIDTH - ci.shape[1])), constant_values=-1),
                            "refit_py": out["refit"], "refit_cm": ak.to_numpy(ak.flatten(C[f"{t}_spixRefitPerformed"])) > 0,
                            "same": same, "a_py": out["a"], "a_cm": np.column_stack([g[p] for p in PARS]),
                            "sig_cm": np.column_stack([sg[p] for p in PARS]), "heads_py": o, "heads_cm": ho, "X_py": X,
                            "X_cm": Fc})
        print(f"chunk at entry {start}: {ctx['ntrk']} tracks", flush=True)
    res = {"nano": path, "detector_scenario": scen, "defect": a.defect, "max_visit_slots": int(max_slots), "scenarios": {}}
    arrays = {}
    for q in scens:
        R = {k: (np.concatenate([d[k] for d in rows[q]]) if rows[q][0][k] is not None else None) for k in rows[q][0]}
        refit = R["refit_py"] | R["refit_cm"]
        same = R["same"] & (R["refit_py"] == R["refit_cm"])
        d = np.abs(R["a_cm"] - R["a_py"]) / np.where(R["sig_cm"] > 0, R["sig_cm"], 1.0)
        dh = np.abs(R["heads_cm"] - R["heads_py"])
        anyh = (dh > 1e-3).any(1)
        r = {"tracks": int(len(refit)), "refitted": int(refit.sum()),
             "share_refitted_same_clusters": float(same[refit].mean()) if refit.any() else float("nan"),
             "share_same_within_0.01_sigma": float((d[same & refit] <= 0.01).all(1).mean()) if (same & refit).any() else float("nan"),
             "max_delta_sigma_same": float(d[same & refit].max()) if (same & refit).any() else float("nan"),
             "share_any_head_gt_1e-3": float(anyh.mean()),
             "share_any_head_gt_1e-3_same_clusters": float(anyh[same].mean()) if same.any() else float("nan")}
        if R["X_cm"] is not None:
            ident = (R["X_cm"] == R["X_py"]).all(1)
            tol = (dh <= 1e-5 * np.maximum(1.0, np.abs(R["heads_py"]))).all(1)
            # 1-based input numbers (SPEC.md); -999 and other exact matches agree
            close = (R["X_cm"] == R["X_py"]) | (np.abs(R["X_cm"].astype(np.float64) - R["X_py"])
                                                 <= 1e-6 * np.abs(R["X_py"].astype(np.float64)))
            within = close.all(1)
            off = np.flatnonzero(~within)
            r.update({"share_inputs_bit_identical": float(ident.mean()),
                      "share_identical_inputs_outputs_within_1e-5": float(tol[ident].mean()) if ident.any() else float("nan"),
                      "inputs_differing_per_feature": {int(i) + 1: int(v) for i, v in enumerate((R["X_cm"] != R["X_py"]).sum(0)) if v},
                      "share_same_clusters_inputs_within_1e-6_rel": float(within[same].mean()) if same.any() else float("nan"),
                      "inputs_beyond_1e-6_rel_per_feature": {int(i) + 1: int(v) for i, v in enumerate((~close).sum(0)) if v},
                      "tracks_inputs_beyond_1e-6_rel": [
                          {"run": int(R["run"][i]), "event": int(R["event"][i]), "track": int(R["itrk"][i]),
                           "same_clusters": bool(same[i]), "inputs": [int(f) + 1 for f in np.flatnonzero(~close[i])]}
                          for i in off[:200]]})
            if q == "notruncfloat" and a.input_check:
                gated = [i - 1 for i in NOT_REFIT_COMPUTED]
                rel = np.abs(R["X_cm"].astype(np.float64) - R["X_py"]) / np.maximum(np.abs(R["X_py"].astype(np.float64)), 1e-30)
                r["input_check_material_pass"] = bool(close[same][:, gated].all())
                r["input_check_refit_computed_rel_diff"] = {
                    int(i) + 1: {"median": float(np.median(rel[same, i])), "p99": float(np.quantile(rel[same, i], 0.99)),
                                 "max": float(rel[same, i].max())}
                    for i in range(rel.shape[1]) if i + 1 not in NOT_REFIT_COMPUTED and same.any()}
        if q != "notruncfloat":
            r["material_pass"] = bool(r["share_refitted_same_clusters"] >= 0.99 and r["share_same_within_0.01_sigma"] >= 0.999
                                      and r["share_any_head_gt_1e-3"] <= 0.02
                                      and r.get("share_identical_inputs_outputs_within_1e-5", 1.0) == 1.0)
        res["scenarios"][q] = r
        for k, v in R.items():
            if v is not None:
                arrays[f"{q}__{k}"] = v
    res["verdict"] = "PASS" if all(r.get("material_pass", True) and r.get("input_check_material_pass", True)
                                   for r in res["scenarios"].values()) else "FAIL"
    print(json.dumps(res, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))
    if a.save:
        np.savez_compressed(a.save, **arrays)
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    os.environ.setdefault("SPIXBITS_EXT_VERSION", "p2")
    sys.exit(main())
