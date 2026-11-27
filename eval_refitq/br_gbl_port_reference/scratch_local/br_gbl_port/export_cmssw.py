"""The CMSSW payload of the BR-GBL v1 reference line "port" (doc-archive/br-gbl/CMSSW_PORT_PLAN.md, package 1): detector
scenario AAAA, quantization scenario notruncfloat, both angles; input tracks _OT (5-parameter prompt hybrid).

  python -B export_cmssw.py count        # enumerate every coefficient-set key the crossing rule can reach; counts only
  python -B export_cmssw.py export       # count + make every set + write the payload folder and its manifest

Reads the line's saved model and tables (chain/AAAA_none_rkmx_out_d3_n50c_port/tables.pkl, fixchain line --save-tables),
the windows, the rankers and the retune pick. Writes one flat folder with unique basenames (grid jobs ship the files
flat), /Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1/, outside any repository:
  common_{windows_outer99, windows_inner98, constants}.json
  AAAA_notruncfloat_both-angles_{rank_IL3, rank_IL4, pair_ID3ID4, rank_IL1, rank_IL2, rank_ID1, rank_ID2}.json (conifer)
  AAAA_notruncfloat_both-angles_{windows_narrowed.json, model.json, coef_final.root, coef_step1.root}
  manifest.json (md5 and sha256 of every file, provenance)
The coefficient files hold every enumerated key: a CMSSW option (a) table, or the closure reference of option (b).
The reachable keys: per |eta| bin, pT bin and z0 class, the surfaces a helix of that cell can cross (the line's crossing
rule and a defined window), sampled on a grid of OT tracks (|eta| step 0.0025, z0 step 0.25 cm in [-20, 20] cm, 14 pT
values, both charges); the inner surfaces' crossing also with the OT helix moved by z0 +-0.3 cm and |eta| +-0.02 (the
projection track). Every non-empty subset of a cell's crossable surfaces is a pattern; every ladder code of its barrel
surfaces; the z0 class only on patterns with a disc cluster. A set from training tracks needs 20 tracks, as in the line;
every other key gets the model-computed set at the key centre (fixchain.ZFull.make, brgbl_chain.CovTable.make).
The coverage check: the enumeration against every key the line addressed on the 13 role files (base fits and step 1,
fixchain's inventories) and every set it made on first use (the kept patterns' own sets included).
No truth is read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pickle
import shutil
import sys
import time

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes"))
import fixchain as FX            # noqa: E402  (imports the chain modules; the pickled classes resolve here)

import awkward as ak             # noqa: E402
import numpy as np               # noqa: E402
import uproot                    # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forest as FOREST          # noqa: E402  (the conifer JSON writer)

AC, WO, drb, partb, fu2c, fu2, fu3 = FX.AC, FX.WO, FX.drb, FX.partb, FX.fu2c, FX.fu2, FX.fu3
BASE = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_port")
LINE_DIR = os.path.join(FX.CHAIN, "AAAA_none_rkmx_out_d3_n50c_port")
OUT = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1"
PREFIX = "AAAA_notruncfloat_both-angles"
NARROWED = os.path.join(drb.OUT, "eval", "partb_windows_rkmx_out_d3_n50c_g.json")
INNER_MODEL = os.path.join(drb.OUT, "models", "step2_rkmx_out_d3_n50c_g_slots8-4-8-4_{}.ubj")
PT_SAMPLES = [1.9, 2.0, 2.4, 2.99, 3.0, 4.0, 4.99, 5.0, 7.0, 9.99, 10.0, 20.0, 50.0, 1000.0]
K_BEND = 0.0114257


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def load_line():
    cfg = FX.resolve(FX.LINES["port"], argparse.Namespace(thr=None))
    FX.apply(cfg)
    with open(os.path.join(LINE_DIR, "tables.pkl"), "rb") as fh:
        S = pickle.load(fh)
    FX.STATE["zc"], FX.STATE["level"] = S["zc"], S["level"]
    return cfg, S


# ---------------------------------------------------------------------------------------------- the reachable keys
def crossed(s, z0, tanl, rinv, pt, aeta, Wo, Wn):
    tr = {"pt": pt, "z0": z0, "tanL": tanl, "rInv": rinv}
    ok, _ = FX.crossing(s, tr)
    si = drb.SURF.index(s)
    if si in FX.OUTER:
        wu, wv = WO.window(Wo, s, pt, aeta, 0.99)
        return ok & np.isfinite(wu) & np.isfinite(wv)
    defined = np.zeros(len(pt), bool)
    for n in (0, 1, 2):
        wu, wv = partb.win(Wn, drb.NAME[s], pt, aeta, np.full(len(pt), n))
        defined |= np.isfinite(wu) & np.isfinite(wv)
    return ok & defined


def cells(zc, Wo, Wn):
    """{(eta bin, pT bin, z0 class or -1 for the union over z0): set of crossable-surface masks}."""
    eta = np.arange(0.0, 2.6, 0.0025) + 0.00125
    z0s = np.arange(-20.0, 20.0001, 0.25)
    E, Z = np.meshgrid(eta, z0s, indexing="ij")
    E, Z = E.ravel(), Z.ravel()
    eb = np.minimum((E / 0.1).astype(int), 25)
    cls = np.searchsorted(zc.edges, Z, side="right")           # eta >= 0: w = z0
    out = {}
    for pt in PT_SAMPLES:
        pb = int(np.clip(np.searchsorted(FX.PT4, pt, side="right") - 1, 0, len(FX.PT4) - 1))
        P = np.full(len(E), pt)
        for q in (1.0, -1.0):
            rinv = np.full(len(E), q * K_BEND / pt)
            mask = np.zeros(len(E), np.int64)
            for si, s in enumerate(drb.SURF):
                if si in FX.OUTER:
                    c = crossed(s, Z, np.sinh(E), rinv, P, E, Wo, Wn)
                else:
                    c = np.zeros(len(E), bool)
                    for dz in (-0.3, 0.0, 0.3):
                        for de in (-0.02, 0.0, 0.02):
                            e2 = np.clip(E + de, 0.0, None)
                            c |= crossed(s, Z + dz, np.sinh(e2), rinv, P, e2, Wo, Wn)
                mask |= c.astype(np.int64) << si
            for key in np.unique(np.column_stack([eb, cls, mask]), axis=0):
                e_, c_, m_ = (int(x) for x in key)
                if m_:
                    out.setdefault((e_, pb, c_), set()).add(m_)
    return out


def subsets(m):
    s = m
    while s:
        yield s
        s = (s - 1) & m


def keys_of(cellmap, outer_only=False):
    """The (e, pT bin, pattern) keys of the final table (or of the step-1 table: outer surfaces only)."""
    keys = set()
    omask = sum(1 << si for si in FX.OUTER)
    for (e_, pb, c_), masks in cellmap.items():
        for m in masks:
            m = m & omask if outer_only else m
            for pat in subsets(m):
                disc = bool(pat & 0xF0)
                clsf = c_ + 1 if disc else 0
                for lad in subsets(pat & 0x0F) if pat & 0x0F else []:
                    keys.add((e_ + 100 * (lad + 16 * clsf), pb, pat))
                keys.add((e_ + 100 * (16 * clsf), pb, pat))          # every barrel cluster on its inner ladder
    return keys


def addressed(which):
    """Every key the line's base fits (final) or step 1 addressed on the 13 role files (the line's inventories, and
    the sets it made on first use where a run listed them); for the final table also every kept pattern's own set
    (its key from the line's outputs: |eta| and pT of the OT track, the kept pattern and its code)."""
    got = set()
    for fn in os.listdir(LINE_DIR):
        if fn.startswith(f"inventory_{which}_") or fn.startswith(f"inventory_made_{which}_"):
            inv = np.load(os.path.join(LINE_DIR, fn))
            got |= {(int(r[0]), int(r[1]), int(r[2])) for r in inv}
    if which == "final":
        for s, f in FX.TRAIN + FX.VAL + FX.TEST:
            o = np.load(os.path.join(LINE_DIR, f"{FX.tagf(s, f)}.npz"))
            use = o["pattern"] > 0
            eb = np.minimum((np.abs(o["ids"][use, 4]) / 0.1).astype(int), 25)
            pb = np.clip(np.searchsorted(FX.PT4, o["ids"][use, 3], side="right") - 1, 0, len(FX.PT4) - 1)
            e = eb + 100 * o["code"][use].astype(int)
            got |= set(zip(e.tolist(), pb.tolist(), o["pattern"][use].astype(int).tolist()))
    return got


def count(a):
    cfg, S = load_line()
    Wo, Wn = json.load(open(FX.WIN_NEW)), json.load(open(NARROWED))
    cm = cells(S["zc"], Wo, Wn)
    kf, k1 = keys_of(cm), keys_of(cm, outer_only=True)
    af, a1 = addressed("final"), addressed("step1")
    T, T1 = S["T"], S["T1"]
    tr_f = {k for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20 and len(v) <= 3}
    tr_1 = {k for k, v in T1.sum.items() if k[1] >= 0 and v[0] >= 20 and len(v) <= 3}
    res = {"final: reachable keys": len(kf), "final: from training tracks (>= 20)": len(tr_f),
           "final: training keys outside the reachable ones": len(tr_f - kf),
           "final: addressed or made on the 13 role files": len(af), "final: addressed but not reachable": len(af - kf),
           "step-1: reachable keys": len(k1), "step-1: from training tracks": len(tr_1),
           "step-1: addressed or made on the 13 role files": len(a1), "step-1: addressed but not reachable": len(a1 - k1),
           "final reachable by number of surfaces": {int(n): int(sum(1 for k in kf if bin(k[2]).count("1") == n)) for n in range(1, 9)},
           "final reachable with a z0 class": int(sum(1 for k in kf if (k[0] // 100) >= 16)),
           "cells (eta bin, pT bin, z0 class)": len(cm)}
    miss = sorted(af - kf)
    if miss:
        res["addressed keys not reachable (eta bin + 100 x code, pT bin, pattern)"] = [list(k) for k in miss]
        res["the same, decoded"] = [{"eta_bin": k[0] % 100, "ladder": (k[0] // 100) % 16, "z0 class + 1": (k[0] // 100) // 16,
                                     "pt_bin": k[1], "surfaces": [drb.NAME[drb.SURF[i]] for i in range(8) if k[2] >> i & 1]} for k in miss]
    miss1 = sorted(a1 - k1)
    if miss1:
        res["step-1 addressed keys not reachable"] = [list(k) for k in miss1]
    log("count", json.dumps(res))
    return cfg, S, kf | af | tr_f, k1 | a1 | tr_1, res


# ---------------------------------------------------------------------------------------------- the sets
def sets_of(T, keys, with_cov):
    """K (5 x m), P (m x m, upper triangle row-major) and the set covariance (5 x 5 upper triangle), eta > 0 frame."""
    rows = {k: [] for k in ("eta_bin", "code", "pt_bin", "pattern", "kind", "n_tracks", "m", "K", "P", "cov")}
    t0, n_made = time.time(), 0
    for (e, p_, pat) in sorted(keys):
        a = T.sum.get((e, p_, pat))
        if a is not None and a[0] >= 20 and len(a) <= 3:
            kind, n, K, P = 0, int(a[0]), a[1] / a[0], a[2] / a[0]
        else:
            a = T.make(e, p_, pat)                                   # the model-computed set at the key centre
            kind, n, K, P = 1, 0, a[1] / a[0], a[2] / a[0]
            n_made += 1
            if n_made % 2000 == 0:
                log("made", n_made, "model sets", round(time.time() - t0), "s")
        m = P.shape[0]
        iu = np.triu_indices(m)
        rows["eta_bin"].append(e % 100)
        rows["code"].append(e // 100)
        rows["pt_bin"].append(p_)
        rows["pattern"].append(pat)
        rows["kind"].append(kind)
        rows["n_tracks"].append(n)
        rows["m"].append(m)
        rows["K"].append(np.asarray(K, np.float64).ravel())
        rows["P"].append(np.asarray(P, np.float64)[iu])
        if with_cov:
            f = T.fix[(e, p_, pat)]
            C = f[1] / f[0]
            rows["cov"].append(np.asarray(C, np.float64)[np.triu_indices(5)])
    if not with_cov:
        del rows["cov"]
    return rows, n_made


def write_root(path, rows):
    flat = {k: np.asarray(rows[k], dt) for k, dt in (("eta_bin", np.uint8), ("code", np.uint16), ("pt_bin", np.uint8),
                                                      ("pattern", np.uint8), ("kind", np.uint8), ("n_tracks", np.int32),
                                                      ("m", np.uint8))}
    jag = {k: ak.unflatten(np.concatenate(rows[k]), [len(x) for x in rows[k]]) for k in ("K", "P", "cov") if k in rows}
    with uproot.recreate(path) as f:
        f["sets"] = {**flat, **jag}


# ---------------------------------------------------------------------------------------------- forests
# ---------------------------------------------------------------------------------------------- the payload
def constants(cfg, S, pair_info):
    zc = S["zc"]
    return {
        "parameter_order": drb.PARAMS, "units": "cm, rad; 1/R in 1/cm",
        "surfaces": {drb.NAME[s]: {"index": i, "code": s} for i, s in enumerate(drb.SURF)},
        "outer_surfaces": [drb.NAME[drb.SURF[i]] for i in FX.OUTER], "inner_surfaces": [drb.NAME[drb.SURF[i]] for i in FX.INNER],
        "ot_inputs": drb.OT_FEAT,
        "crossing": {"barrel_module_half_z": {drb.NAME[k]: v for k, v in FX.HALF_Z.items()},
                     "barrel_crossing_radii (ladder medians, both tested)": FX.LADDER_R.tolist(),
                     "disc_z": {drb.NAME[k]: v for k, v in WO.DISC_Z.items()},
                     "disc_r_range": [WO.DISC_R[0], FX.DISC_RMAX["new"]],
                     "barrel_reference_radius": {drb.NAME[k]: v for k, v in WO.BARREL_R.items()}},
        "ladder_split_radius": fu2c.SPLIT_R.tolist(),
        "ladder_median_radius_of_the_sets": np.asarray(S["rmed"]).tolist(),
        "disc_mean_abs_z_of_the_sets": {drb.NAME[drb.SURF[int(k)]]: v for k, v in S["info"]["disc z of the model-computed sets"].items()},
        "z0_class": {"bits": zc.bits, "edges_cm (w = z0 x sign(eta))": zc.edges.tolist(), "set_z0_cm": zc.rep.tolist(),
                     "set_z0_without_class_cm": zc.rep_none, "only_on_patterns_with_a_disc_cluster": bool(zc.disc_only)},
        "set_address": {"eta_bin": "min(int(|eta| / 0.1), 25)", "pt_bin_lower_edges_GeV": FX.PT4.tolist(),
                        "code": "ladder bits (bit s: barrel surface s on its outer ladder, radius > split) + 16 x (z0 class + 1) on disc patterns, else + 0",
                        "pattern": "bit i: surface index i has a cluster", "min_training_tracks": 20},
        "mirror": "sets are stored for eta > 0; for eta < 0 the measurement vector's v of every surface and the parameter rows z0 and tanL change sign (fixchain.flips_dz)",
        "windows": {"outer": "windows_outer99.json at target 0.99", "inner_n0": "windows_inner98.json at target 0.98",
                    "inner_n12": "windows_narrowed.json (n = 1, 2; |eta| 0.2 x 13; pT < 3, 3-5, >= 5)",
                    "eta_cell": WO.ETA_CELL, "n_eta_cells": WO.N_CELL, "pt_classes_GeV": list(WO.PT_CLASSES),
                    "phi_preselection": "W_u / max(r_ref - 1, 1) + 0.02 rad"},
        "keep_nearest": {drb.NAME[drb.SURF[k]]: v for k, v in FX.OCAP_FINAL.items() if k in (2, 3)},
        "pair_ranker_nearest": {drb.NAME[drb.SURF[k]]: v for k, v in FX.PAIR_KINDS["4x4"].items() if k in (6, 7)},
        "read_width": {drb.NAME[drb.SURF[k]]: v for k, v in FX.READ_FINAL.items()},
        "read_width_rule": "the first N window clusters in phi order from the window's lower phi edge; the window count stays uncapped",
        "phi_sort": "stable: ties in cluster-table order",
        "inner_slots": {drb.NAME[drb.SURF[k]]: v for k, v in AC.SLOTD.items()},
        "stored_slots_for_slot0": {drb.NAME[k]: v for k, v in drb.SLOTS.items()},
        "score_threshold": FX.partb.THR, "pair_threshold": pair_info["threshold"],
        "scores": "logistic probabilities of the forests; a pair-chosen disc member carries 1.0", "price": cfg["price"],
        "outer_check_threshold (strictly above)": cfg["thr"],
        "combinations": {"outer": AC.OUT_COMB, "inner": AC.IN_COMB, "bases": AC.BASES, "order": "outer-major; ties to the earlier"},
        "missing": {"differences": float(drb.SENTINEL), "surface_index": -1, "step1_chi2_without_outer_cluster": -1.0},
        "dct_clip": 50.0, "wrap": "(x + pi) mod 2 pi - pi, a value in [-pi, pi)",
        "k_bend (|1/R| x pT, GeV/cm)": K_BEND,
        "forest_inputs": {"outer single scorers (32)": FX.rank.feature_names("out")},
    }


def export(a):
    cfg, S, kf, k1, res = count(a)
    if os.path.exists(OUT):
        raise SystemExit(f"{OUT} exists: not overwritten")
    os.makedirs(OUT)
    nm_ = lambda x: os.path.join(OUT, f"{PREFIX}_{x}")              # noqa: E731
    pair_path, pair_json = FX.pair_files("4x4")
    pair_info = json.load(open(pair_json))
    shutil.copyfile(FX.WIN_NEW, os.path.join(OUT, "common_windows_outer99.json"))
    shutil.copyfile(drb.WINDOWS, os.path.join(OUT, "common_windows_inner98.json"))
    shutil.copyfile(NARROWED, nm_("windows_narrowed.json"))
    json.dump(constants(cfg, S, pair_info), open(os.path.join(OUT, "common_constants.json"), "w"), indent=1)
    M = S["T"].M
    json.dump({"sigma_noise_cm (surface index, |eta| bin of 0.4, coordinate u/v/dcot/dphi)": np.asarray(M.sig).tolist(),
               "ladder_median_radius": np.asarray(S["rmed"]).tolist()}, open(nm_("model.json"), "w"))
    forests = {"rank_IL3": (os.path.join(FX.CACHE, "wide99new_IL3.ubj"), 32, "IL3 single scorer, 50 x depth 3"),
               "rank_IL4": (os.path.join(FX.CACHE, "wide99new_IL4.ubj"), 32, "IL4 single scorer, 50 x depth 3"),
               "pair_ID3ID4": (pair_path, None, "disc pair ranker 4 x 4, 50 x depth 3")}
    for nm in ("IL1", "IL2", "ID1", "ID2"):
        forests[f"rank_{nm}"] = (INNER_MODEL.format(nm), 39, f"{nm} inner ranker, 50 x depth 3")
    for nm, (path, nf, what) in forests.items():
        json.dump(FOREST.conifer_from_xgb(path, nf, what), open(nm_(f"{nm}.json"), "w"))
    rows_f, made_f = sets_of(S["T"], kf, True)
    log("final sets", len(rows_f["m"]), "model-computed", made_f)
    write_root(nm_("coef_final.root"), rows_f)
    rows_1, made_1 = sets_of(S["T1"], k1, False)
    log("step-1 sets", len(rows_1["m"]), "model-computed", made_1)
    write_root(nm_("coef_step1.root"), rows_1)
    src = {p: digest(p, "sha256") for p in (FX.__file__, AC.__file__, FOREST.__file__, os.path.abspath(__file__),
                                            os.path.join(LINE_DIR, "tables.pkl"))}
    files = {}
    for root, _, fns in os.walk(OUT):
        for fn in sorted(fns):
            p = os.path.join(root, fn)
            files[os.path.relpath(p, OUT)] = {"md5": digest(p, "md5"), "sha256": digest(p, "sha256"), "bytes": os.path.getsize(p)}
    man = {"schema": "brgbl-payload-1", "what": "BR-GBL v1 reference line 'port' (final configuration + stable phi sort + read widths)",
           "detector_scenario": "AAAA", "quantization_scenario": "notruncfloat", "angle_scenario": "both angles",
           "input_tracks": "_OT: canon_v5 L1TTrack, prompt hybrid with a 5-parameter Kalman filter (promptHnpar=5)",
           "line_config": {k: (v if not isinstance(v, np.generic) else v.item()) for k, v in cfg.items()},
           "training_files": [f"{s}:{f}" for s, f in FX.TRAIN], "validation_files": [f"{s}:{f}" for s, f in FX.VAL],
           "test_files": [f"{s}:{f}" for s, f in FX.TEST],
           "sets": {"final": len(rows_f["m"]), "final_model_computed": made_f, "step1": len(rows_1["m"]),
                    "step1_model_computed": made_1, "count": res},
           "source_sha256": src, "made": time.strftime("%Y-%m-%d %H:%M %Z"), "files": files}
    json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
    log("export done", json.dumps({k: v["bytes"] for k, v in files.items()}))


def model(a):
    """The CMSSW payload of the C++ coefficient model (question 1, ruled 2026-11-26: the C++ makes the sets from the
    model as the Python does). Adds to the export folder: the model constants with the material planes as the Python
    parsed them, the training-track sets alone, and every reachable key; the full tables stay as the closure
    reference. Rewrites the manifest with the payload / reference roles and the reference snapshot commit."""
    cfg, S = load_line()
    T = S["T"]
    M = T.M
    nm_ = lambda x: os.path.join(OUT, f"{PREFIX}_{x}")              # noqa: E731
    L = S["level"]
    level = [float(L["f"][L["gid"][eb * 4 + 3]]) for eb in range(26)]
    planes = []
    for pl in M.mat.planes:
        q = {"disc": bool(pl["disc"]), "xx0": float(pl["xx0"]), "surface_index": int(pl["surf"])}
        if pl["disc"]:
            q.update(z=float(pl["z"]), r_min=float(pl["r_ext"][0]), r_max=float(pl["r_ext"][1]))
        else:
            q.update(r=float(pl["r"]), half_z=float(pl["half_z"]))
        planes.append(q)
    zc = S["zc"]
    zdisc = S["info"]["disc z of the model-computed sets"]
    mod = {"parameter_order": drb.PARAMS,
           "prior_A": np.asarray(M.AB[0]).tolist(), "prior_B": np.asarray(M.AB[1]).tolist(),
           "prior_rule": "C = A[eb] + B[eb] / pT^2, eb = min(int(|eta| / 0.1), 25); at pT >= 10 GeV row and column 1/R "
                         "times level[eb]; mirrored for eta < 0 (rows z0 and tanL change sign)",
           "level_pt_min": 10.0, "level": level,
           "sigma_noise_cm (surface index, |eta| bin of 0.4, coordinate u/v/dcot/dphi)": np.asarray(M.sig).tolist(),
           "highland": {"c0": M.mat.c0, "c1": M.mat.c1}, "scattering_scale": float(M.mat.k2),
           "scattering_rule": "Highland on the cumulative thickness in crossing order: theta_j^2 = k (f(X_<=j) - f(X_<j)), "
                              "f(X) = (c0 / p)^2 X (1 + c1 ln X)^2, X of a plane = xx0 x sec(lambda) (/ |tanL| on discs)",
           "planes": planes,
           "jacobian_steps": fu2.STEP.tolist(), "ladder_median_radius": np.asarray(S["rmed"]).tolist(),
           "disc_mean_abs_z": [float(zdisc[k]) for k in sorted(zdisc, key=int)],
           "z0_class": {"edges": zc.edges.tolist(), "set_z0": zc.rep.tolist(), "set_z0_without_class": zc.rep_none},
           "set_pt": [float(fu3.PT_REP[k]) for k in range(len(FX.PT4))], "k_bend": K_BEND, "min_training_tracks": 20}
    json.dump(mod, open(nm_("model.json"), "w"), indent=1)
    rng = np.random.default_rng(5)
    ref = {}
    for nm in ("final", "step1"):
        t = uproot.open(nm_(f"coef_{nm}.root"))["sets"].arrays(library="ak")
        rec = lambda i: {k: (ak.to_list(t[k][i]) if k in ("K", "P", "cov") else int(t[k][i]))      # noqa: E731
                         for k in t.fields if k != "kind"}
        kind = np.asarray(t["kind"])
        tr = [rec(i) for i in np.flatnonzero(kind == 0)]
        json.dump({"sets": tr}, open(nm_(f"coef_{nm}_training.json"), "w"))
        keys = np.column_stack([np.asarray(t[k]) for k in ("eta_bin", "code", "pt_bin", "pattern")]).astype(int)
        json.dump({"columns": ["eta_bin", "code", "pt_bin", "pattern"], "keys": keys.tolist()}, open(nm_(f"coef_{nm}_keys.json"), "w"))
        made = np.flatnonzero(kind == 1)
        ref[nm] = [rec(i) for i in rng.choice(made, min(len(made), 500 if nm == "final" else 200), replace=False)]
        log(nm, "training sets", len(tr), "reachable keys", len(keys))
    json.dump(ref, open(nm_("coef_model_reference.json"), "w"))
    man = json.load(open(os.path.join(OUT, "manifest.json")))
    payload = ["common_windows_outer99.json", "common_windows_inner98.json", "common_constants.json"] + \
        [f"{PREFIX}_{x}" for x in ("windows_narrowed.json", "model.json", "rank_IL3.json", "rank_IL4.json", "pair_ID3ID4.json",
                                    "rank_IL1.json", "rank_IL2.json", "rank_ID1.json", "rank_ID2.json",
                                    "coef_final_training.json", "coef_step1_training.json", "coef_final_keys.json",
                                    "coef_step1_keys.json")]
    files = {}
    for fn in sorted(os.listdir(OUT)):
        if fn == "manifest.json":
            continue
        p = os.path.join(OUT, fn)
        files[fn] = {"md5": digest(p, "md5"), "sha256": digest(p, "sha256"), "bytes": os.path.getsize(p),
                     "role": "payload" if fn in payload else "closure reference"}
    man.update(files=files, file_prefix=f"{PREFIX}_", reference_snapshot="ngtagger-train BR-GBLv1 73a90a8, eval_refitq/br_gbl_port_reference/",
               coefficient_source="the C++ makes every set from the model, as the Python does; the training-track sets "
                                  "and the reachable keys are read from the payload")
    man["source_sha256"][os.path.abspath(__file__)] = digest(os.path.abspath(__file__), "sha256")
    json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
    log("model payload done", json.dumps({k: (v["bytes"], v["role"]) for k, v in files.items()}))


def set_validity(P, cov=None):
    """The reasons a set is invalid (empty if valid): P must be positive definite and every variance positive."""
    why = []
    if np.linalg.eigvalsh(P).min() <= 0:
        why.append("P not positive definite")
    if cov is not None:
        bad = [n for n, v in zip(drb.PARAMS, np.diag(cov)) if v <= 0]
        if bad:
            why.append("non-positive variance " + ",".join(bad))
    return why


def validity(a):
    """Checks every exported set and records the invalid ones in the manifest ("sets": "invalid_final",
    "invalid_step1"); the rest of the manifest is kept as it is."""
    def upper(u, m):
        M = np.zeros((m, m))
        M[np.triu_indices(m)] = u
        return M + np.triu(M, 1).T
    out = {}
    for nm in ("final", "step1"):
        t = uproot.open(os.path.join(OUT, f"{PREFIX}_coef_{nm}.root"))["sets"].arrays(library="np")
        bad = []
        for i in range(len(t["pattern"])):
            m = int(t["m"][i])
            cov = upper(np.asarray(t["cov"][i], float), 5) if nm == "final" else None
            why = set_validity(upper(np.asarray(t["P"][i], float), m), cov)
            if why:
                bad.append({"eta_bin": int(t["eta_bin"][i]), "code": int(t["code"][i]), "pt_bin": int(t["pt_bin"][i]),
                            "pattern": int(t["pattern"][i]), "model_computed": bool(t["kind"][i] == 1), "why": why})
        out[nm] = bad
        log(nm, "invalid sets", len(bad), json.dumps(bad))
    mp = os.path.join(OUT, "manifest.json")
    man = json.load(open(mp))
    man["sets"]["invalid_final"], man["sets"]["invalid_step1"] = out["final"], out["step1"]
    man["source_sha256"][os.path.abspath(__file__)] = digest(os.path.abspath(__file__), "sha256")
    json.dump(man, open(mp + ".tmp", "w"), indent=1)
    os.replace(mp + ".tmp", mp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["count", "export", "model", "validity"])
    a = ap.parse_args()
    FX.guard_disk()
    {"count": count, "export": export, "model": model, "validity": validity}[a.cmd](a)


if __name__ == "__main__":
    main()
