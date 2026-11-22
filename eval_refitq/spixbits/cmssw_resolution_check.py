"""The resolution-width, fixed-point and head-information criteria of the in-job closure of the quantization scenarios
stored simultaneously in the CMSSW nano (doc-archive/four-variant-embedding/PLAN.md section 4, track level, the last
two bullets; Round 2 amendment 4; Round 2 amendment 2 and the decision of 2026-11-21, item 3; section 5 item 1).

  python cmssw_resolution_check.py --constants-only [--out DIR]      once, through the lane (about 3 GB): the deployed
                                                                     heads' training constants -> <out>/deployed_head_constants_AAAA.json
  python cmssw_resolution_check.py [--width-files 5 7 8 9 10] [--head-files 1 2 3 5 7 8 9 10] [--out DIR] [--tag T]
  (the replay imports alone take about 2 GB: run it through the lane too)

Inputs, per pilot file NN: the production study tier prod_fNN_study_AAAA.root (CMSSW route: the four track sets, the
OT track, the TP table, the cluster links and the clusters' TP) and route_arrays/prod_fNN_inject.npz
(cmssw_inject_closure.py --save: the Python replay re-run on the same study tier, final heads). Everything is paired by
(run, luminosityBlock, event) and the track index along axis 1, never by entry order.

Definitions REUSED, not re-derived:
- population, prompt origin, delivered values: fom.track_truth (OT track with a TP, TP pT >= 2 GeV, |eta| < 2.4;
  prompt = not from b/c and production radius < 100 um), a track whose refit does not run keeps its OT values;
- the six prompt cells and the pooled prompt group: analysis/core.partitions ("six" groups 0-5, "origin" group 0);
- width = 68 % of |delivered - true| about zero, um, residuals formed in float32 as core.summarize forms them;
- paired event bootstrap: core.weights (multinomial, 1,000 replicas, seed 20261111, events sorted by key) and
  core.boot_widths; the same weights for both routes, the README units and the canon_v5 nanos (the same 500 events);
- head information: retrain_heads_q.problem_data (labels: clean = OT track genuine and no accepted cluster of another
  particle; residual targets against the OT track's TP in joint_heads.UNIT; windows by the route's own |d0| <= 0.02 cm)
  and joint_heads.Problem.track_losses; the constant (base), the winsorisation cap and the bending constant are the
  deployed heads' own, rebuilt from their training tracks (retrain_heads_q.load_tracks on the _cmsswdef sample) and
  checked against the trial records; the paired event bootstrap of retrain_heads_q.boot_diff (ratio of weighted sums
  per event, seed 20261113), per head, with 1,000 replicas (boot_diff: 200). The material reading is on the event
  split's validation events; the test events and all events are reported beside it.

Criteria (applied as written; the three trunc scenarios gated, notruncfloat reported (minor), section 5 item 1 and
the decision of 2026-11-21 item 3):
- widths: one global test of the 12 differences (CMSSW - Python) with their bootstrap covariance, material if
  p < 0.01; per bin material only above 3.2 sd; z-values reported (minor);
- fixed points: the CMSSW pooled prompt d0 and z0 widths within 1 bootstrap sd of the README_ptcap value (minor); a
  miss is "explained by the bridge" when the CMSSW notruncfloat width in the same bin differs from its canon_v5 value
  by at least the same amount, within 1 bootstrap sd; unexplained misses beyond 2 sd are material;
- heads: the information per head and window lower on the CMSSW route by more than 2 bootstrap sd (paired by event)
  is material.
Output: <out>/resolution_check_AAAA.json and the printed tables.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HEADS_ROOT = Path("/Volumes/WDMac/smartpixels_scratch/spixbits/heads_retrained_per_quantization_prompt_enlarged_cmsswdef")
os.environ.setdefault("SPIXBITS_Q_VERSION", "p2x")          # retrain_heads_q: the enlarged sample the deployed heads used
os.environ.setdefault("SPIXBITS_Q_ROOT", str(HEADS_ROOT))
for p in (HERE, HERE / "analysis"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study as ST                                          # noqa: E402  (the replay's paths and `common` first)
import fom as FM                                            # noqa: E402
import core                                                 # noqa: E402  (analysis/core.py)
import retrain_heads_q as RQ                                # noqa: E402
import ext_scan as XS                                       # noqa: E402
import joint_heads as J                                     # noqa: E402
from ngtagger.train import trackmva as TM                   # noqa: E402

PILOT = Path("/Volumes/WDMac/smartpixels_scratch/quant_pilot")
PROD = PILOT / "production"
ROUTE = PILOT / "route_arrays"
OUT = PILOT / "resolution"
CANON = Path(ST.CANON_V5)
README_UNITS = Path("/Volumes/WDMac/smartpixels_scratch/spixbits/prompt_v2/units")
README_RESULTS = Path.home() / "smartpixels/doc-archive/spix-bits-refit-study/results/ptcap"
REGEN_DEST = Path("/Volumes/WDMac/smartpixels_scratch/spixbits")
SCEN = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
GATED = ("truncfloat", "trunc4744", "trunc4444")
README_UNIT_GROUP = {"implemented_now": "priority_00", "network_float": "priority_00", "alloc_4444": "priority_00",
                     "up_y_7b": "scan_up_00"}
PARS = ("rInv", "phi", "tanL", "z0", "d0")
TP_COLS = ("pt", "eta", "phi0", "d0", "z0", "charge", "vx", "vy", "genFromB", "genFromC", "evt", "bx")
WIDTH_FILES = (5, 7, 8, 9, 10)
HEAD_FILES = (1, 2, 3, 5, 7, 8, 9, 10)
N_CELLS = 6
P_GLOBAL, Z_BIN, Z_HEAD, SD_FP, SD_FP_MAT = 0.01, 3.2, 2.0, 1.0, 2.0
HEAD_NREP, HEAD_SEED = 1000, 20261113
MIN_FREE_GB = 13.0


def log(*a):
    print(time.strftime("[%H:%M:%S %Z]"), *a, flush=True)


def table(q):
    return "L1TSmartPixelsTrack" + ("" if q == "notruncfloat" else q[:1].upper() + q[1:])


# ---------------------------------------------------------------- reading ----
def read_nano(path, tables, links):
    """Per OT track (flat, entry order then axis 1): event identity, truth (fom.track_truth on the TP table at
    L1TTrack_tpIdx), the OT values, per table its five parameters and refit flag; with links, every table's
    (track, cluster) links and the clusters' TP as global rows."""
    import awkward as ak
    import uproot
    ev = uproot.open(path)["Events"]
    keys = set(ev.keys())
    otl = [f"L1TTrack_tp_{c}" for c in ("pt", "eta", "d0", "z0") if f"L1TTrack_tp_{c}" in keys]
    br = ["run", "luminosityBlock", "event", "L1TTrack_tpIdx", "L1TTrack_genuine", "L1TTrack_d0", "L1TTrack_z0"] \
        + [f"L1TTP_{c}" for c in TP_COLS] + otl
    for t in tables:
        br += [f"{t}_{p}" for p in PARS] + [f"{t}_spixRefitPerformed"]
        if links:
            br += [f"{t}Cluster_trackIdx", f"{t}Cluster_clusterIdx"]
    if links:
        br.append("L1TSmartPixelsCluster_tpIdx")
    A = ev.arrays(br)
    fl = lambda c: ak.to_numpy(ak.flatten(A[c]))                 # noqa: E731
    nev = len(A["event"])
    ntrk = ak.to_numpy(ak.num(A["L1TTrack_tpIdx"]))
    toff = np.concatenate([[0], np.cumsum(ntrk)])
    tev = np.repeat(np.arange(nev), ntrk)
    ntp = ak.to_numpy(ak.num(A["L1TTP_pt"]))
    tpoff = np.concatenate([[0], np.cumsum(ntp)])
    tp = fl("L1TTrack_tpIdx").astype(np.int64)
    ctx = {"trk_tp": np.where(tp >= 0, tpoff[tev] + tp, -1),
           "TP": {c: fl(f"L1TTP_{c}").astype(np.float64) for c in TP_COLS}}
    tr = FM.track_truth(ctx)
    D = {"run": np.asarray(A["run"]).astype(np.int64), "lumi": np.asarray(A["luminosityBlock"]).astype(np.int64),
         "event": np.asarray(A["event"]).astype(np.int64), "ntrk": ntrk, "toff": toff, "tev": tev,
         "itrk": np.arange(len(tev)) - toff[tev], "trk_tp": ctx["trk_tp"], "truth": tr,
         "tp_phi0": np.where(tp >= 0, ctx["TP"]["phi0"][np.maximum(ctx["trk_tp"], 0)], np.nan),
         "tp_charge": np.where(tp >= 0, ctx["TP"]["charge"][np.maximum(ctx["trk_tp"], 0)], np.nan),
         "ot_genuine": fl("L1TTrack_genuine") > 0, "ot_d0": fl("L1TTrack_d0"), "ot_z0": fl("L1TTrack_z0"),
         "otlink": {c: fl(c) for c in otl}, "tables": {}}
    for t in tables:
        n_t = ak.to_numpy(ak.num(A[f"{t}_d0"]))
        assert np.array_equal(n_t, ntrk), f"{path}: {t} is not row-aligned with L1TTrack"
        D["tables"][t] = {"a": np.column_stack([fl(f"{t}_{p}") for p in PARS]),           # float32 as stored
                          "refit": fl(f"{t}_spixRefitPerformed") > 0}
    if links:
        ncl = ak.to_numpy(ak.num(A["L1TSmartPixelsCluster_tpIdx"]))
        coff = np.concatenate([[0], np.cumsum(ncl)])
        cev = np.repeat(np.arange(nev), ncl)
        ct = fl("L1TSmartPixelsCluster_tpIdx").astype(np.int64)
        D["coff"] = coff
        D["cl_tp"] = np.where(ct >= 0, tpoff[cev] + ct, -1)
        for t in tables:
            lt, lc = A[f"{t}Cluster_trackIdx"], A[f"{t}Cluster_clusterIdx"]
            ln = ak.to_numpy(ak.num(lt))
            lev = np.repeat(np.arange(nev), ln)
            ti, ci = ak.to_numpy(ak.flatten(lt)).astype(np.int64), ak.to_numpy(ak.flatten(lc)).astype(np.int64)
            assert (ti < ntrk[lev]).all() and (ci < ncl[lev]).all(), f"{path}: {t} link outside its tables"
            D["tables"][t]["links"] = (toff[lev] + ti, coff[lev] + ci)
    return D


def read_route(path, D, q):
    """One quantization scenario's arrays of cmssw_inject_closure --save, placed at the nano's flat track rows by
    (run, lumi, event, track index); asserts a one-to-one match."""
    z = np.load(path)
    g = lambda k: z[f"{q}__{k}"]                                    # noqa: E731
    ent = {k: i for i, k in enumerate(zip(D["run"].tolist(), D["lumi"].tolist(), D["event"].tolist()))}
    assert len(ent) == len(D["run"]), f"{path}: an event identity appears twice"
    e = np.array([ent[k] for k in zip(g("run").astype(np.int64).tolist(), g("lumi").astype(np.int64).tolist(),
                                      g("event").astype(np.int64).tolist())])
    it = g("itrk").astype(np.int64)
    assert ((it >= 0) & (it < D["ntrk"][e])).all(), f"{path} {q}: track index outside the event's L1TTrack"
    row = D["toff"][e] + it
    n = len(D["tev"])
    assert len(row) == n and len(np.unique(row)) == n, f"{path} {q}: not one route row per nano track"
    out = {}
    for k in ("a_py", "a_cm", "refit_py", "refit_cm", "heads_py", "heads_cm", "ci_py", "same"):
        v = g(k)
        o = np.empty_like(v)
        o[row] = v
        out[k] = o
    return out


# ---------------------------------------------------------------- widths ----
class Pop:
    """The population of the width files in core.Truth's layout (the fields core.partitions and core.weights read)."""

    def __init__(self, run, lumi, event, track, tp_pt, tp_eta, tp_d0, tp_z0, origin):
        self.run, self.lumi, self.event, self.track = run, lumi, event, track
        self.tp_pt, self.tp_eta = tp_pt.astype(np.float32), tp_eta.astype(np.float32)
        self.tp_d0, self.tp_z0 = tp_d0.astype(np.float32), tp_z0.astype(np.float32)
        self.origin = origin.astype(np.int8)
        self.n = len(run)
        key = np.stack([run, lumi, event], 1)
        self.event_keys, self.ev = np.unique(key, axis=0, return_inverse=True)
        self.ev = self.ev.ravel()
        self.n_events = len(self.event_keys)
        aeta = np.abs(self.tp_eta)
        self.ieta = np.clip(np.digitize(aeta, core.ETA_EDGES) - 1, 0, 2)
        self.ipt = np.clip(np.digitize(self.tp_pt, core.PT_EDGES) - 1, 0, 3)
        self.prompt = self.origin == 0

    def track_keys(self):
        return np.stack([self.run, self.lumi, self.event, self.track], 1)


def residuals(T, a32):
    return {"d0": (a32[:, 4] - T.tp_d0) * core.CM2UM, "z0": (a32[:, 3] - T.tp_z0) * core.CM2UM}   # as core.summarize


def track_differences(T, P, a_cm, a_py):
    """Per bin (six cells x d0, z0): how many tracks' |residual| differ between the routes, and by how much (um)."""
    rc, rp = residuals(T, a_cm), residuals(T, a_py)
    lab = P["six"][0]
    out = []
    for qn in ("d0", "z0"):
        dd = np.abs(np.abs(rc[qn]).astype(np.float64) - np.abs(rp[qn]).astype(np.float64))
        for c in range(N_CELLS):
            m = lab == c
            x = dd[m]
            nz = x[x > 0]
            out.append({"tracks": int(m.sum()), "tracks_differing": int(len(nz)),
                        "median_abs_diff_of_differing_um": float(np.median(nz)) if len(nz) else 0.0,
                        "max_abs_diff_um": float(x.max()) if len(x) else 0.0,
                        "tracks_differing_by_more_than_1um": int((x > 1.0).sum())})
    return out


def widths(T, P, W, a32):
    """(point, replicas) of the 68 % widths: the six prompt cells then the pooled prompt group, for d0 and z0, from a
    (n, 5) float32 delivered vector in the CMSSW convention (rInv, phi, tanL, z0, d0)."""
    r = residuals(T, a32)
    out = {}
    for qn, v in r.items():
        lab, names = P["six"]
        pt6, rp6 = core.boot_widths(np.abs(v).astype(np.float32), T.ev, lab, len(names), W)
        lab, names = P["origin"]
        pto, rpo = core.boot_widths(np.abs(v).astype(np.float32), T.ev, lab, len(names), W)
        out[qn] = (np.concatenate([pt6[:N_CELLS, 0], pto[:1, 0]]).astype(np.float64),
                   np.concatenate([rp6[:N_CELLS], rpo[:1]]).astype(np.float64))
    return out


def global_test(d, reps):
    """chi2 = d' S+ d with S the bootstrap covariance of the differences (pseudo-inverse on its numerical support);
    df = the support's dimension. A difference outside the support (zero bootstrap variance there) gives p = 0."""
    from scipy.stats import chi2
    S = np.cov(reps)
    lam, V = np.linalg.eigh(S)
    keep = lam > 1e-12 * max(lam.max(), 1e-300)
    proj = V.T @ d
    outside = bool(np.any(np.abs(proj[~keep]) > 1e-9 * max(np.abs(d).max(), 1e-300)) and np.abs(d).max() > 0)
    stat = float(np.sum(proj[keep] ** 2 / lam[keep]))
    df = int(keep.sum())
    p = 0.0 if outside else (float(chi2.sf(stat, df)) if df else 1.0)
    return {"chi2": stat, "df": df, "p": p, "difference_outside_bootstrap_support": outside,
            "correlation_max_offdiag": float(np.max(np.abs(np.corrcoef(reps) - np.eye(len(d))))) if df == len(d) else None}


def zval(d, sd):
    if sd > 0:
        return float(d / sd)
    return 0.0 if d == 0 else float(np.sign(d) * np.inf)


def readme_fixed_points():
    fp = json.load(open(README_RESULTS / "fixed_points.json"))["detector_scenarios"]["AAAA"]
    sc = json.load(open(README_RESULTS / "scans.json"))["detector_scenarios"]["AAAA"]
    out = {}
    for q, name in SCEN.items():
        if name in fp["quantization_scenarios"]:
            e = fp["quantization_scenarios"][name]
            out[q] = {"source": "README_ptcap fixed points (results/ptcap/fixed_points.json)",
                      "d0": e["d0_w68_um"], "z0": e["z0_w68_um"]}
        else:
            e = sc["scans"]["y"]["up"]["points"][name]
            out[q] = {"source": f"README_ptcap y up-scan point '{e['name']}' (results/ptcap/scans.json)",
                      "d0": e["d0"], "z0": e["z0"]}
    out["_population"] = {"n_tracks": fp["population"]["n_tracks"], "origin_counts": fp["population"]["origin_counts"],
                          "six_counts": fp["population"]["cells"]["six"]["counts"][:N_CELLS]}
    return out


def pair_rows(T, keys):
    """Index into `keys` (n, 4) for every population track of T, by (run, lumi, event, track)."""
    k = np.ascontiguousarray(keys.astype(np.int64)).view([("", np.int64)] * 4).ravel()
    t = np.ascontiguousarray(T.track_keys().astype(np.int64)).view([("", np.int64)] * 4).ravel()
    o = np.argsort(k)
    pos = np.searchsorted(k[o], t)
    pos = np.minimum(pos, len(k) - 1)
    ok = k[o][pos] == t
    return o[pos], ok


def readme_arm(T, name, files):
    """The README units' delivered vector of one quantization scenario, at T's tracks."""
    tk, aa = [], []
    for f in files:
        tz = np.load(README_UNITS / "truth" / f"AAAA_f{f:02d}_truth.npz")
        grp, k = README_UNIT_GROUP[name].rsplit("_", 1)
        uz = np.load(README_UNITS / grp / f"AAAA_f{f:02d}_{grp}_{k}.npz")
        tk.append(np.stack([tz["run"], tz["lumi"], tz["event"], tz["track"]], 1))
        aa.append(uz[f"{name}__a"])
    idx, ok = pair_rows(T, np.concatenate(tk))
    return np.concatenate(aa)[idx], ok, len(np.concatenate(tk))


def canon_cmssw(T, files):
    """The canon_v5 nanos' CMSSW canonical chain (L1TSmartPixelsTrack, the prompt refitted collection) at T's tracks,
    with its own population, for the bridge rule."""
    keys, aa, popk = [], [], []
    for f in files:
        D = read_nano(CANON / f"spstudy_AAAA_f{f:02d}_100ev.root", ["L1TSmartPixelsTrack"], links=False)
        k = np.stack([D["run"][D["tev"]], D["lumi"][D["tev"]], D["event"][D["tev"]], D["itrk"]], 1)
        keys.append(k)
        aa.append(D["tables"]["L1TSmartPixelsTrack"]["a"])
        popk.append(k[D["truth"]["pop"]])
    idx, ok = pair_rows(T, np.concatenate(keys))
    pk = np.concatenate(popk)
    return np.concatenate(aa)[idx], ok, len(pk)


def width_check(files, scens):
    """Everything on the width files: per scenario the 12 CMSSW and Python widths and their test; the fixed points
    against README_ptcap; the bridge (canon_v5 CMSSW canonical chain); the README units re-read for a paired view."""
    rows = {q: {"cm": [], "py": []} for q in scens}
    tp = {k: [] for k in ("run", "lumi", "event", "track", "tp_pt", "tp_eta", "tp_d0", "tp_z0", "origin")}
    checks = {"nonrefit": {q: {"cmssw_tracks_not_refitted": 0, "cmssw_not_equal_ot": 0, "python_tracks_not_refitted": 0,
                               "python_not_equal_ot": 0} for q in scens},
              "a_cm_route_equals_nano": {q: True for q in scens}, "otlink_truth_equal": {}}
    for f in files:
        D = read_nano(PROD / f"prod_f{f:02d}" / f"prod_f{f:02d}_study_AAAA.root", [table(q) for q in scens], links=False)
        pop = D["truth"]["pop"]
        for k, v in (("run", D["run"][D["tev"]]), ("lumi", D["lumi"][D["tev"]]), ("event", D["event"][D["tev"]]),
                     ("track", D["itrk"]), ("tp_pt", D["truth"]["pt"]), ("tp_eta", D["truth"]["eta"]),
                     ("tp_d0", D["truth"]["d0"]), ("tp_z0", D["truth"]["z0"]), ("origin", D["truth"]["origin"])):
            tp[k].append(v[pop])
        for c, v in D["otlink"].items():                          # the OT track's own TP copy ("otlink") against the TP table
            mine = D["truth"][c.split("_")[-1]]
            e = checks["otlink_truth_equal"].setdefault(c, [0, 0])
            e[0] += int(np.sum(v[pop].astype(np.float32) == mine[pop].astype(np.float32)))
            e[1] += int(pop.sum())
        ot = np.column_stack([D["ot_d0"], D["ot_z0"]])
        for q in scens:
            R = read_route(ROUTE / f"prod_f{f:02d}_inject.npz", D, q)
            cm = D["tables"][table(q)]
            checks["a_cm_route_equals_nano"][q] &= bool(np.array_equal(R["a_cm"].astype(np.float32), cm["a"].astype(np.float32)))
            a_cm = cm["a"].astype(np.float32).copy()
            a_py = R["a_py"].astype(np.float32)                   # float32 as the README units store the delivered vector
            for side, a, rf in (("cmssw", a_cm, cm["refit"]), ("python", a_py, R["refit_py"])):
                nr = ~rf
                bad = nr & ~((a[:, 4] == ot[:, 0].astype(np.float32)) & (a[:, 3] == ot[:, 1].astype(np.float32)))
                checks["nonrefit"][q][f"{side}_tracks_not_refitted"] += int((nr & pop).sum())
                checks["nonrefit"][q][f"{side}_not_equal_ot"] += int((bad & pop).sum())
                a[bad, 4], a[bad, 3] = ot[bad, 0], ot[bad, 1]     # the README rule, applied where not already so
            rows[q]["cm"].append(a_cm[pop])
            rows[q]["py"].append(a_py[pop])
        log(f"widths: file {f}: {int(pop.sum())} population tracks")
    T = Pop(**{k: np.concatenate(v) for k, v in tp.items()})
    W = core.weights(T)
    P = core.partitions(T)
    cell_names = P["six"][1][:N_CELLS]
    bins = [f"{c}, {qn}" for qn in ("d0", "z0") for c in cell_names]
    res = {"files": list(files), "n_events": T.n_events, "population": {
        "n_tracks": T.n, "origin_counts": np.bincount(T.origin, minlength=4).tolist(),
        "six_counts": [int((P["six"][0] == g).sum()) for g in range(N_CELLS)], "cells": cell_names}, "checks": checks,
        "scenarios": {}}
    Wd = {}
    for q in scens:
        a_cm, a_py = np.concatenate(rows[q]["cm"]), np.concatenate(rows[q]["py"])
        wc, wp = widths(T, P, W, a_cm), widths(T, P, W, a_py)
        Wd[q] = {"cm": wc, "py": wp}
        tdiff = track_differences(T, P, a_cm, a_py)
        d = np.concatenate([wc[qn][0][:N_CELLS] - wp[qn][0][:N_CELLS] for qn in ("d0", "z0")])
        dr = np.concatenate([wc[qn][1][:N_CELLS] - wp[qn][1][:N_CELLS] for qn in ("d0", "z0")])
        sd = dr.std(1, ddof=1)
        g = global_test(d, dr)
        per = []
        for i, b in enumerate(bins):
            qn, c = ("d0", "z0")[i // N_CELLS], i % N_CELLS
            z = zval(d[i], sd[i])
            per.append({"bin": b, "cmssw_um": wc[qn][0][c], "python_um": wp[qn][0][c], "difference_um": float(d[i]),
                        "bootstrap_sd_um": float(sd[i]), "z": z, "beyond_3.2_sd": bool(abs(z) > Z_BIN),
                        "beyond_1_sd": bool(abs(z) > 1.0), "per_track": tdiff[i]})
        material = bool(g["p"] < P_GLOBAL or any(x["beyond_3.2_sd"] for x in per))
        res["scenarios"][q] = {"bins": per, "global": g, "gated": q in GATED, "material_fail": material,
                               "verdict": ("FAIL" if material else "PASS") if q in GATED else
                               f"reported (minor){': would fail if gated' if material else ''}"}
    res["fixed_points"] = fixed_points(T, W, P, files, scens, Wd)
    return res


def fixed_points(T, W, P, files, scens, Wd):
    """CMSSW pooled prompt widths against README_ptcap, the bridge rule, and the paired view on the README units."""
    out = {"definition": "pooled prompt group (core 'origin' partition, group 0); 'within' = |CMSSW - README| <= 1 x the "
                         "README value's bootstrap sd; bridge = CMSSW notruncfloat (pilot) - CMSSW canonical chain "
                         "(canon_v5 nanos), same events and weights; a miss is explained when |bridge| >= |miss| - 1 sd; "
                         "material = unexplained and |miss| > 2 sd"}
    scan_files = tuple(files) == WIDTH_FILES
    rd = readme_fixed_points()
    out["readme_population"] = rd["_population"]
    out["population_equal_to_readme"] = bool(scan_files and T.n == rd["_population"]["n_tracks"]
                                              and np.bincount(T.origin, minlength=4).tolist() == rd["_population"]["origin_counts"])
    if not set(files) <= set(WIDTH_FILES):
        out["skipped"] = "the width files are not scan files: no README units or quoted values to compare with"
        return out
    # the canon_v5 CMSSW canonical chain (bridge reference) and the README units, at the same tracks
    a5, ok5, n5 = canon_cmssw(T, files)
    out["canon_v5"] = {"population_tracks": n5, "paired_tracks": int(ok5.sum()), "pilot_population_tracks": T.n}
    assert ok5.all(), "a pilot population track is missing from the canon_v5 nanos"
    w5 = widths(T, P, W, a5.astype(np.float32))
    pilot_nt = Wd["notruncfloat"]["cm"] if "notruncfloat" in scens else None
    readme_w = {}
    for q in scens:
        aR, okR, nR = readme_arm(T, SCEN[q], files)
        assert okR.all(), f"a pilot population track is missing from the README units ({SCEN[q]})"
        wR = widths(T, P, W, aR.astype(np.float32))
        readme_w[q] = (wR, nR)
    res = {}
    for q in scens:
        wc, wp = Wd[q]["cm"], Wd[q]["py"]
        wR, nR = readme_w[q]
        e = {"readme_source": rd[q]["source"], "readme_units_population_tracks": nR}
        for qn in ("d0", "z0"):
            ref = rd[q][qn]
            v_cm, r_cm = wc[qn][0][N_CELLS], wc[qn][1][N_CELLS]
            v_py, r_py = wp[qn][0][N_CELLS], wp[qn][1][N_CELLS]
            v_R, r_R = wR[qn][0][N_CELLS], wR[qn][1][N_CELLS]
            sdR = float(ref["sd"])
            miss = float(v_cm - ref["value"])
            within = abs(miss) <= SD_FP * sdR
            x = {"cmssw_um": v_cm, "python_um": v_py, "readme_um": float(ref["value"]), "readme_sd_um": sdR,
                 "cmssw_minus_readme_um": miss, "in_readme_sd": miss / sdR if sdR > 0 else None,
                 "within_1_sd": bool(within),
                 "readme_recomputed_from_units_um": v_R, "readme_recomputed_minus_quoted_um": float(v_R - ref["value"]),
                 "paired": {"cmssw_minus_readme_units_um": float(v_cm - v_R), "sd_um": float(np.std(r_cm - r_R, ddof=1)),
                            "python_minus_readme_units_um": float(v_py - v_R), "python_minus_readme_units_sd_um": float(np.std(r_py - r_R, ddof=1)),
                            "cmssw_minus_python_um": float(v_cm - v_py), "cmssw_minus_python_sd_um": float(np.std(r_cm - r_py, ddof=1))}}
            if pilot_nt is not None:
                b = float(pilot_nt[qn][0][N_CELLS] - w5[qn][0][N_CELLS])
                b_rep = pilot_nt[qn][1][N_CELLS] - w5[qn][1][N_CELLS]
                x["bridge"] = {"cmssw_notruncfloat_pilot_um": float(pilot_nt[qn][0][N_CELLS]),
                               "cmssw_canonical_chain_canon_v5_um": float(w5[qn][0][N_CELLS]), "bridge_um": b,
                               "bridge_sd_um": float(np.std(b_rep, ddof=1))}
                # the alternative reading: "its canon_v5 value" = the README's "unquantized, no cluster limit" (the
                # Python replay of implemented now on canon_v5)
                nt_ref = rd["notruncfloat"][qn]["value"] if "notruncfloat" in rd else None
                b_alt = float(pilot_nt[qn][0][N_CELLS] - nt_ref) if nt_ref is not None else None
                x["bridge"]["alternative_reference_readme_implemented_now_um"] = nt_ref
                x["bridge"]["alternative_bridge_um"] = b_alt
                if within:
                    x["explained_by_bridge"] = None
                    x["explained_by_bridge_alternative"] = None
                    x["material_fail"] = False
                else:
                    expl = abs(b) >= abs(miss) - SD_FP * sdR
                    expl_alt = (abs(b_alt) >= abs(miss) - SD_FP * sdR) if b_alt is not None else None
                    x["explained_by_bridge"] = bool(expl)
                    x["explained_by_bridge_alternative"] = expl_alt
                    x["bridge_same_sign_as_miss"] = bool(np.sign(b) == np.sign(miss)) if b != 0 else False
                    x["material_fail"] = bool(not expl and abs(miss) > SD_FP_MAT * sdR)
                    x["material_fail_alternative"] = bool(not expl_alt and abs(miss) > SD_FP_MAT * sdR) if expl_alt is not None else None
            e[qn] = x
        e["gated"] = q in GATED
        e["minor_pass"] = bool(all(e[qn]["within_1_sd"] for qn in ("d0", "z0")))
        e["material_fail"] = bool(any(e[qn].get("material_fail", False) for qn in ("d0", "z0")))
        res[q] = e
    out["scenarios"] = res
    out["canon_v5_widths_um"] = {qn: {"pooled_prompt": float(w5[qn][0][N_CELLS]), "cells": w5[qn][0][:N_CELLS].tolist()}
                                 for qn in ("d0", "z0")}
    return out


# ---------------------------------------------------------------- heads ----
CONSTANTS = "deployed_head_constants_AAAA.json"
PROBLEM_KEYS = ("base", "cap", "core", "scale")


def sha256(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rebuild_deployed(name, S):
    """The deployed head's training problem per window, rebuilt as retrain_heads_q.train_one builds it (regen_cmsswdef
    retrain: version p2x, ext_scan's roots at the _cmsswdef sample), reduced to what the information needs: the bending
    constant, and per window the constant (base), cap, core and scale, with the check against the trial record.
    Heavy (about 2 GB): run through the lane with --constants-only."""
    XS.VERSION = RQ.VERSION
    for v in ("p2", "p2x", "p2z"):
        base = Path(XS.ROOTS[v]).name
        if not base.endswith("_cmsswdef"):
            XS.ROOTS[v] = str(REGEN_DEST / (base + "_cmsswdef"))
    root = XS.out_root()
    D = RQ.problem_data(*RQ.load_tracks(root, "AAAA", RQ.files(), name), S)
    rec = json.load(open(HEADS_ROOT / "trials" / "AAAA" / f"{name}.json"))
    out = {"k_bend": D["k_bend"], "training_roots": {v: XS.ROOTS[v] for v in ("p2", "p2x", "p2z")},
           "check": {"k_bend_record": rec["k_bend"]}, "windows": {}}
    for wname, w in (("prompt", np.abs(D["d0"]) <= TM.D0_SPLIT), ("displaced", np.abs(D["d0"]) > TM.D0_SPLIT)):
        tr = np.flatnonzero(w & ~D["test"] & ~D["val"])
        P = J.Problem(D["y"], D["R"], tr)
        out["windows"][wname] = {k: np.asarray(getattr(P, k), np.float64).tolist() for k in PROBLEM_KEYS}
        out["check"][wname] = {"n_train_rebuilt": int(len(tr)), "n_train_record": rec["windows"][wname]["n_train"],
                               "base_max_abs_diff_to_record": float(np.max(np.abs(P.base - np.array(rec["windows"][wname]["base"]))))}
    out["check"]["matches_record"] = bool(abs(D["k_bend"] - rec["k_bend"]) <= 1e-12 * abs(rec["k_bend"]) and all(
        out["check"][w]["n_train_rebuilt"] == out["check"][w]["n_train_record"]
        and out["check"][w]["base_max_abs_diff_to_record"] < 1e-9 for w in ("prompt", "displaced")))
    return out


def constants_signature():
    return {"event_split_sha256": sha256(HEADS_ROOT / "event_split.npz"),
            "trial_records_sha256": {n: sha256(HEADS_ROOT / "trials" / "AAAA" / f"{n}.json") for n in SCEN.values()}}


def write_constants(out_dir):
    S = dict(np.load(HEADS_ROOT / "event_split.npz"))
    C = {"signature": constants_signature(), "made_at_local": time.strftime("%Y-%m-%d %H:%M %Z"), "scenarios": {}}
    for name in SCEN.values():
        C["scenarios"][name] = rebuild_deployed(name, S)
        log(f"deployed constants {name}: matches the trial record {C['scenarios'][name]['check']['matches_record']}")
    p = Path(out_dir) / CONSTANTS
    p.write_text(json.dumps(C, indent=1))
    log(f"written {p}")


def deployed_problem(name, out_dir):
    """(k_bend, {window: joint_heads.Problem carrying the deployed constant and cap}, checks) from the constants file;
    refuses a missing or stale file (the rebuild is heavy: --constants-only through the lane)."""
    p = Path(out_dir) / CONSTANTS
    if not p.exists():
        raise SystemExit(f"{p} missing: run --constants-only through the lane first")
    C = json.load(open(p))
    if C["signature"] != constants_signature():
        raise SystemExit(f"{p} is stale (event split or trial records changed): run --constants-only again")
    c = C["scenarios"][name]
    Ps = {}
    for wname, v in c["windows"].items():
        P = object.__new__(J.Problem)                       # the attributes Problem.__init__ sets, in width mode
        P.heads = J.head_list()
        P.pidx = {pp: i for i, pp in enumerate(J.PARAMS)}
        P.mu_head = {}
        for k in PROBLEM_KEYS:
            setattr(P, k, np.asarray(v[k], np.float64))
        Ps[wname] = P
    return c["k_bend"], Ps, dict(c["check"], constants_file=str(p))


def route_labels(D, a32, n_wrong, S, k_bend):
    """retrain_heads_q.problem_data on one route's tracks: y, R, windows by the route's own d0, test / val flags."""
    tr = D["truth"]
    T = {"run": D["run"][D["tev"]], "lumi": D["lumi"][D["tev"]], "event": D["event"][D["tev"]],
         "matched": D["trk_tp"] >= 0, "tp_pt": tr["pt"].astype(np.float32), "tp_eta": tr["eta"].astype(np.float32),
         "tp_phi0": D["tp_phi0"].astype(np.float32), "tp_d0": tr["d0"].astype(np.float32),
         "tp_z0": tr["z0"].astype(np.float32), "tp_charge": np.nan_to_num(D["tp_charge"]).astype(np.int8),
         "ot_genuine": D["ot_genuine"], "ot_inputs": np.zeros((len(a32), 13), np.float32)}
    A = {"a": a32, "n_wrong_hits": n_wrong.astype(np.int8), "inputs": np.zeros((len(a32), 25), np.float32)}
    return RQ.problem_data(T, A, S, k_bend=k_bend)


def margins_of(h):
    """The heads' six margins from the stored outputs (P(clean), then the five log sigma_hat margins)."""
    p = np.clip(h[:, 0].astype(np.float64), 1e-12, 1 - 1e-12)
    return np.column_stack([np.log(p / (1 - p)), h[:, 1:].astype(np.float64)])


def head_info(Pdep, y, R, F, idx, evkey):
    """Per event sums of (constant loss - head loss) per head and the counts, on tracks idx (joint_heads.Problem with
    the deployed constant and cap)."""
    P = copy.copy(Pdep)
    P.y = y
    P.R = np.clip(R, -Pdep.cap, Pdep.cap)
    P.matched = np.isfinite(R[:, 0])
    g = P.track_losses(np.tile(Pdep.base, (len(idx), 1)), idx) - P.track_losses(F[idx], idx)
    ev = evkey[idx]
    return ev, g


def per_event(ev, g, events):
    pos = np.searchsorted(events, ev)
    s = np.stack([np.bincount(pos, weights=np.nan_to_num(g[:, k]), minlength=len(events)) for k in range(g.shape[1])], 1)
    c = np.stack([np.bincount(pos, weights=np.isfinite(g[:, k]).astype(float), minlength=len(events)) for k in range(g.shape[1])], 1)
    return s, c


def head_check(files, scens, out_dir):
    S = dict(np.load(HEADS_ROOT / "event_split.npz"))
    for q in scens:                                         # fail early on a missing or stale constants file
        deployed_problem(SCEN[q], out_dir)
    data = []
    for f in files:
        D = read_nano(PROD / f"prod_f{f:02d}" / f"prod_f{f:02d}_study_AAAA.root", [table(q) for q in scens], links=True)
        D["route"] = {q: read_route(ROUTE / f"prod_f{f:02d}_inject.npz", D, q) for q in scens}
        data.append(D)
        log(f"heads: file {f}: {len(D['tev'])} tracks")
    res = {"files": list(files), "event_split": str(HEADS_ROOT / "event_split.npz"), "scenarios": {}}
    for q in scens:
        k_bend, Ps, chk = deployed_problem(SCEN[q], out_dir)
        per_route = {"cm": [], "py": []}
        lk = {"cmssw_links_on_tracks_not_refitted": 0, "python_accepted_on_tracks_not_refitted": 0,
              "tracks_clean_label_differs": 0, "tracks": 0, "tracks_nonfinite_head_output_cmssw": 0,
              "tracks_nonfinite_head_output_python": 0}
        for D in data:
            R_ = D["route"][q]
            t = D["tables"][table(q)]
            n = len(D["tev"])
            trk_tp = D["trk_tp"]
            # Python: accepted clusters (acc & refit) as event-local cluster indices
            ci = R_["ci_py"]
            ncl = np.diff(D["coff"])[D["tev"]]
            assert (ci < ncl[:, None]).all(), "a Python accepted cluster outside the event's cluster table"
            gci = np.where(ci >= 0, D["coff"][D["tev"]][:, None] + ci, -1)
            ctp = D["cl_tp"][np.maximum(gci, 0)]
            wrong_py = ((ci >= 0) & ((ctp != trk_tp[:, None]) | (trk_tp[:, None] < 0))).sum(1)
            lk["python_accepted_on_tracks_not_refitted"] += int(((ci >= 0).any(1) & ~R_["refit_py"]).sum())
            # CMSSW: the link table, counted for refitted tracks (as the replay's acc & refit)
            gt, gc = t["links"]
            lk["cmssw_links_on_tracks_not_refitted"] += int((~t["refit"][gt]).sum())
            keep = t["refit"][gt]
            w = keep & ((D["cl_tp"][gc] != trk_tp[gt]) | (trk_tp[gt] < 0))
            wrong_cm = np.bincount(gt[w], minlength=n)
            for side, a, h, nw in (("cm", t["a"].astype(np.float32), R_["heads_cm"], wrong_cm),
                                   ("py", R_["a_py"].astype(np.float32), R_["heads_py"], wrong_py)):
                L = route_labels(D, a, nw, S, k_bend)
                lk[f"tracks_nonfinite_head_output_{'cmssw' if side == 'cm' else 'python'}"] += int((~np.isfinite(h)).any(1).sum())
                per_route[side].append({"y": L["y"], "R": L["R"], "d0": L["d0"], "test": L["test"], "val": L["val"],
                                        "key": L["key"], "F": margins_of(h)})
            lk["tracks_clean_label_differs"] += int((per_route["cm"][-1]["y"] != per_route["py"][-1]["y"]).sum())
            lk["tracks"] += n
        cat = {s: {k: np.concatenate([d[k] for d in per_route[s]]) for k in per_route[s][0]} for s in per_route}
        assert np.array_equal(cat["cm"]["key"], cat["py"]["key"]) and np.array_equal(cat["cm"]["test"], cat["py"]["test"])
        rq = {"deployed_training_check": chk, "labels": lk, "gated": q in GATED, "windows": {}}
        for wname in ("prompt", "displaced"):
            rq["windows"][wname] = {}
            for sname in ("validation", "test", "all"):
                sel = {"validation": cat["py"]["val"], "test": cat["py"]["test"],
                       "all": np.ones(len(cat["py"]["key"]), bool)}[sname]
                parts = {}
                for s in ("cm", "py"):
                    inw = np.abs(cat[s]["d0"]) <= TM.D0_SPLIT if wname == "prompt" else np.abs(cat[s]["d0"]) > TM.D0_SPLIT
                    idx = np.flatnonzero(inw & sel)
                    parts[s] = (idx, *head_info(Ps[wname], cat[s]["y"], cat[s]["R"], cat[s]["F"], idx, cat[s]["key"]))
                events = np.unique(np.concatenate([parts[s][1] for s in parts]))
                if not len(events):                         # no event of this set in these files
                    rq["windows"][wname][sname] = {"n_events": 0, "material_fail": False}
                    continue
                sc, cc = per_event(parts["cm"][1], parts["cm"][2], events)
                sp, cp = per_event(parts["py"][1], parts["py"][2], events)
                info_cm = sc.sum(0) / np.maximum(cc.sum(0), 1)
                info_py = sp.sum(0) / np.maximum(cp.sum(0), 1)
                rng = np.random.default_rng(HEAD_SEED)
                Wm = rng.multinomial(len(events), np.full(len(events), 1 / len(events)), size=HEAD_NREP).astype(np.float64)
                rep = (Wm @ sc) / np.maximum(Wm @ cc, 1) - (Wm @ sp) / np.maximum(Wm @ cp, 1)
                diff = info_cm - info_py
                sd = rep.std(0, ddof=1)
                regs = slice(1, 6)
                e = {"n_events": int(len(events)), "n_tracks_cmssw": int(len(parts["cm"][0])),
                     "n_tracks_python": int(len(parts["py"][0])),
                     "n_tracks_window_membership_differs": int(np.sum(
                         (np.abs(cat["cm"]["d0"]) <= TM.D0_SPLIT) != (np.abs(cat["py"]["d0"]) <= TM.D0_SPLIT))),
                     "heads": {}}
                for k, hn in enumerate(J.head_list()):
                    z = zval(diff[k], sd[k])
                    e["heads"][hn[0]] = {"cmssw_nats": float(info_cm[k]), "python_nats": float(info_py[k]),
                                         "difference_nats": float(diff[k]), "bootstrap_sd_nats": float(sd[k]), "z": z,
                                         "cmssw_lower_by_more_than_2_sd": bool(z < -Z_HEAD)}
                rs = rep[:, regs].sum(1)
                e["regression_sum"] = {"cmssw_nats": float(info_cm[regs].sum()), "python_nats": float(info_py[regs].sum()),
                                       "difference_nats": float(diff[regs].sum()), "bootstrap_sd_nats": float(rs.std(ddof=1)),
                                       "z": zval(diff[regs].sum(), rs.std(ddof=1))}
                e["material_fail"] = bool(any(v["cmssw_lower_by_more_than_2_sd"] for v in e["heads"].values()))
                rq["windows"][wname][sname] = e
        mf = {s: any(rq["windows"][w][s]["material_fail"] for w in rq["windows"]) for s in ("validation", "test", "all")}
        rq["material_fail_by_event_set"] = mf
        rq["verdict"] = ("FAIL" if mf["validation"] else "PASS") if q in GATED else \
            f"reported (minor){': would fail if gated' if mf['validation'] else ''}"
        res["scenarios"][q] = rq
        log(f"heads: {q} done (deployed training rebuilt: {chk['matches_record']})")
    return res


# ---------------------------------------------------------------- report ----
def print_report(R):
    W = R.get("widths")
    if W:
        print(f"\nWIDTHS (files {W['files']}, {W['n_events']} events, population {W['population']['n_tracks']}, "
              f"six cells {W['population']['six_counts']})")
        for q, s in W["scenarios"].items():
            g = s["global"]
            print(f"\n{q}: global chi2 {g['chi2']:.2f} / df {g['df']}, p = {g['p']:.4f} -> {s['verdict']}")
            print(f"  {'bin':45s} {'CMSSW':>9s} {'Python':>9s} {'diff':>10s} {'sd':>9s} {'z':>7s}")
            for b in s["bins"]:
                t = b["per_track"]
                print(f"  {b['bin']:45s} {b['cmssw_um']:9.3f} {b['python_um']:9.3f} {b['difference_um']:10.4f} "
                      f"{b['bootstrap_sd_um']:9.4f} {b['z']:7.2f}  [tracks |r| differ {t['tracks_differing']}/{t['tracks']}, "
                      f"max {t['max_abs_diff_um']:.3g} um]{'  > 3.2 sd' if b['beyond_3.2_sd'] else ''}")
        F = W["fixed_points"]
        if "scenarios" in F:
            print("\nFIXED POINTS (pooled prompt)")
            for q, e in F["scenarios"].items():
                for qn in ("d0", "z0"):
                    x = e[qn]
                    br = x.get("bridge", {})
                    print(f"  {q:12s} {qn}: CMSSW {x['cmssw_um']:.2f}  README {x['readme_um']:.2f} +- {x['readme_sd_um']:.2f}  "
                          f"miss {x['cmssw_minus_readme_um']:+.2f} ({x['in_readme_sd']:+.2f} sd) within={x['within_1_sd']}  "
                          f"bridge {br.get('bridge_um', float('nan')):+.3f}  explained={x.get('explained_by_bridge')}  "
                          f"material={x.get('material_fail')}  [paired CMSSW-README units {x['paired']['cmssw_minus_readme_units_um']:+.3f}"
                          f" +- {x['paired']['sd_um']:.3f}; Python-README units {x['paired']['python_minus_readme_units_um']:+.3f}]")
    H = R.get("heads")
    if H:
        print(f"\nHEAD INFORMATION (files {H['files']}), CMSSW - Python, nats per track (z)")
        for q, s in H["scenarios"].items():
            print(f"\n{q}: {s['verdict']}  (deployed training rebuilt: {s['deployed_training_check']['matches_record']})")
            for w, ws in s["windows"].items():
                for sn, e in ws.items():
                    if not e["n_events"]:
                        continue
                    hs ="  ".join(f"{h} {v['cmssw_nats']:.4f}/{v['python_nats']:.4f} {v['difference_nats']:+.5f} ({v['z']:+.1f})"
                                   for h, v in e["heads"].items())
                    print(f"  {w:9s} {sn:10s} ev {e['n_events']:4d} trk {e['n_tracks_cmssw']:6d}: {hs}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--width-files", type=int, nargs="*", default=list(WIDTH_FILES))
    ap.add_argument("--head-files", type=int, nargs="*", default=list(HEAD_FILES))
    ap.add_argument("--scenarios", default=",".join(SCEN))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--tag", default=None, help="output name suffix (default: none for the default files, _dev otherwise)")
    ap.add_argument("--constants-only", action="store_true",
                    help="rebuild the deployed heads' training constants into <out>/" + CONSTANTS + " (heavy: the lane)")
    a = ap.parse_args()
    import shutil
    free = shutil.disk_usage("/System/Volumes/Data").free / 1e9
    if free < MIN_FREE_GB:
        raise SystemExit(f"free disk {free:.1f} GB below {MIN_FREE_GB} GB: nothing run")
    Path(a.out).mkdir(parents=True, exist_ok=True)
    if a.constants_only:
        write_constants(a.out)
        return 0
    scens = a.scenarios.split(",")
    R = {"provenance": {"run_at_local": time.strftime("%Y-%m-%d %H:%M %Z"), "script": str(Path(__file__).resolve()),
                        "commit": subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short", "HEAD"],
                                                 capture_output=True, text=True).stdout.strip(),
                        "production": str(PROD), "route_arrays": str(ROUTE), "canon_v5": str(CANON),
                        "readme_units": str(README_UNITS), "readme_results": str(README_RESULTS),
                        "deployed_heads": str(HEADS_ROOT), "quantization_scenarios": SCEN, "gated": list(GATED)}}
    if a.width_files:
        R["widths"] = width_check(a.width_files, scens)
    if a.head_files:
        R["heads"] = head_check(a.head_files, scens, a.out)
    v = {}
    for q in GATED:
        if q not in scens:
            continue
        parts = {}
        if "widths" in R:
            parts["widths_material"] = R["widths"]["scenarios"][q]["material_fail"]
            fp = R["widths"]["fixed_points"].get("scenarios", {}).get(q)
            if fp:
                parts["fixed_points_minor_pass"] = fp["minor_pass"]
                parts["fixed_points_material"] = fp["material_fail"]
        if "heads" in R:
            parts["heads_material"] = R["heads"]["scenarios"][q]["material_fail_by_event_set"]["validation"]
        parts["material_pass"] = not any(parts.get(k, False) for k in ("widths_material", "fixed_points_material", "heads_material"))
        v[q] = parts
    R["verdicts"] = v
    tag = a.tag if a.tag is not None else (
        "" if (tuple(a.width_files) == WIDTH_FILES and tuple(a.head_files) == HEAD_FILES) else "_dev")
    outp = Path(a.out) / f"resolution_check_AAAA{tag}.json"
    outp.write_text(json.dumps(R, indent=1, default=float))
    print_report(R)
    print(json.dumps(v, indent=1))
    log(f"written {outp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
