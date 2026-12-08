"""The Python BR-GBL chain re-run on a few files with every stage's intermediates kept, for the companion figures.

DEPENDENCY (read this first): this script drives chain code that is NOT in this repository and not in git at all:
  <chain-code>/br_gbl_fixes/fixchain.py           the chain (fetch_file: stage 1-2; run_file: stages 3-8)
  <chain-code>/full_precision/spquant_chain.py    the quantization-scenario switch the matrix runs it behind
  <chain-code>/br_gbl_extended/hook_v4d/          the pre4 geometry and the track-collection switch
and the modules those import. It is the only file here that does; the drawing code and the notebooks read only the
npz files it writes. If the chain code changes or disappears, the figures can still be redrawn from the npz files but
not re-extracted.

  <chain python> -B extract_chain_tracks.py --point <matrix point folder> --work <own folder> \
      --files ttbar:11,ttbar:19 [--examples walkthrough_examples.json] --out <folder for the npz files>

What it does, per file:
  1. copies (never moves, never links) the pieces the chain reads from the matrix point into --work, and points every
     root the chain writes under (provenance record, read records, geometry and collection records) at --work.
     --point is only read. --work must lie under WORK_PREFIX and outside every matrix folder; otherwise refused.
  2. runs stage 1-2 from the nano with the candidates kept (fetch_file, keep_c) and stages 3-8 with the intermediates
     kept (run_file, keep), with the point's own models, windows and fit tables.
  3. EXACTNESS: compares every array of the re-run's stage 1-2 result with the point's stored fetch cache, every array
     of its output with the point's stored chain output, and the 27 combinations with the stored ones (validation
     files), bit for bit (NaN equal to NaN). Any difference stops the script: no npz is written for that file.
  4. writes <out>/scores__<point>__<sample>_fNN.npz: per track and surface the 3 highest ranker scores with their
     own flags and the number of ranked clusters (top_k), and for ID3 + ID4 the 3 highest choices of the disc pair
     ranker. The two highest are checked against the chain's own top and second choice, bit for bit, or the script
     stops.
  5. writes <out>/<point>__<sample>_fNN.npz (the projection study's per-track arrays and, per window cluster, the
     cluster's two angles and the projected track's: ang_<projection>_<surface>; genuine tracks) and, for each
     example track of --examples in that file, <out>/track__<name>.npz (one track through every stage), and
     <out>/exactness__<point>__<sample>_fNN.json. With --scores-only, step 5 writes the exactness record alone.

The pre4 hook refuses output roots outside the matrix's own tree (spcollection.ROOT_PREFIX). This script runs under
its own root by design, so it installs the hook itself with that one constant replaced in memory; no hook file is
edited, and no child process is spawned (the fit tables are loaded from the point's model_and_fit_tables.pkl, not
rebuilt).

Truth (the particle's own clusters, its helix) is carried for the reader and for the labels only.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import shutil
import sys
import time

WORK_PREFIX = "/Volumes/WDMac/smartpixels_scratch/omnibus_companion/chain_rerun"
NANO_ROOT = "/Volumes/Elements/smartpixels-scratch-elements/nano_AAAA_study_v2p6pre2"
SEALED = ("6ab5e6ec", "b1b839d9", "247f6fbb", "a0f854b5")
FETCH_TAG = "new99qs53str"
SURF = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")


def prepare(point, work, quant, files):
    """Copy the chain's inputs for `files` from the point into work; return the paths the chain is given."""
    rp, rw = os.path.realpath(point), os.path.realpath(work)
    if not rw.startswith(WORK_PREFIX + os.sep) or "/matrix/" in rw or rw.startswith(rp):
        raise SystemExit(f"--work {work}: must be an own folder under {WORK_PREFIX}")
    need = ["roles.json", f"root/chain/{quant}/model_and_fit_tables.pkl", f"root/{quant}/old/eval/partb_windows_rkmx_out_d3_n50c_g.json",
            f"root/{quant}/cache/pairdisc_4x4_new.ubj"]
    need += [f"root/{quant}/cache/wide99new_{s}.ubj" for s in ("IL3", "IL4", "ID3", "ID4")]
    need += [f"root/{quant}/old/models/step2_rkmx_out_d3_n50c_g_slots8-4-8-4_{s}.ubj" for s in ("IL1", "IL2", "ID1", "ID2")]
    for s, f in files:
        need += [f"data/tables/{s}_f{f:02d}.npz", f"root/{quant}/cache/fetch_{FETCH_TAG}_{s}_f{f:02d}.npz"]
    for rel in need:
        src, dst = os.path.join(point, rel), os.path.join(work, rel)
        if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst + ".part")
            os.replace(dst + ".part", dst)
    os.makedirs(os.path.join(work, "empty_cluster_cache"), exist_ok=True)
    return need


def environment(work, code, collection):
    root = os.path.join(work, "root")
    os.environ.update(
        SP_COLLECTION=collection, SP_CHAIN_VERSION="pre4", SP_SAMPLES_CONFIG=os.path.join(work, "roles.json"), SP_NANO_ROOT=NANO_ROOT,
        SP_DATA_OUT=os.path.join(work, "data"), SP_DATA_ROOT=root, SP_QUANT_ROOT=root,
        SP_QUANT_CACHE=os.path.join(work, "empty_cluster_cache"), SP_CLUSTER_CACHE=os.path.join(work, "empty_cluster_cache"),
        SP_COLLECTION_LOG=os.path.join(root, "collection_reads"), SP_GEOMETRY_LOG=os.path.join(root, "geometry_records"),
        SP_WFIX_LOG=os.path.join(root, "wfix_records"), SP_OPT1_LOG=os.path.join(root, "opt1_records"),
        SP_HEAVY_LANE="0", SP_LANE="host", DRB_SPLIT="mixed", SP_QUANT_PIECES="own", SP_HOOK_POSITIONS="float32", SP_OT_PHI="stored",
        SP_ANGLE="both-angles", SP_ANGLE_FORM="global", SP_JOB="omnibus-extract", DETECTOR="AAAA")
    for v in ("ANGLE", "ANGLE_PIECES", "CHAIN_REDO", "BRGBL_MANIFEST", "BRGBL_SURFACES_OFF", "SP_DETECTOR", "SP_ANGLE_CONTROL_ROOT",
              "SP_ANGLE_LOCAL_ROOT", "REG_SIGMA_FLOOR", "BRGBL_DROP_TRKMVA1", "CORR_TRAINFLOOR", "SP_DETECTOR_WIDTHS", "SP_NANO_TTBAR",
              "SP_NANO_HTT", "SP_NANO_FILE", "SP_POSITIONS", "FIXCHAIN_QUANT", "DRB_QUANT", "DRB_ANGLE", "SP_QUANT_ROLES", "BRGBL_OUT",
              "PYTHONPATH"):
        os.environ.pop(v, None)
    hook = os.path.join(code, "br_gbl_extended", "hook_v4d")
    sys.path.insert(0, hook)
    import spcollection
    spcollection.ROOT_PREFIX = WORK_PREFIX            # in memory only: this run's roots are its own (see the header)
    spcollection._check_roots()
    import geometry_pre4
    geometry_pre4.install()
    spcollection.apply()
    sys.path.insert(0, os.path.join(code, "full_precision"))
    sys.argv = ["spquant_chain.py", "line"]
    import spquant_chain
    return spquant_chain.FX


def same(a, b):
    import numpy as np
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return False
    return bool(np.array_equal(a, b, equal_nan=a.dtype.kind == "f" and b.dtype.kind == "f"))


def top_k(group, score, k, ngroups, ranked=None):
    """The k highest-scored candidates of each group, as the chain's rankers order them (rank.top2): by falling
    score, equal scores in the candidates' own order (the nearer cluster first). Returns (index into the candidate
    arrays, shape (ngroups, k), -1 where a group has fewer candidates; the number of candidates per group). Only
    candidates with `ranked` (default: all) and a finite score count."""
    import numpy as np
    group, score = np.asarray(group, np.int64), np.asarray(score)
    use = np.isfinite(score) if ranked is None else np.asarray(ranked, bool) & np.isfinite(score)
    sel = np.flatnonzero(use)
    od = sel[np.lexsort((-score[sel], group[sel]))]            # stable: ties keep the candidates' order
    g = group[od]
    idx, count = np.full((ngroups, k), -1, np.int64), np.zeros(ngroups, np.int32)
    if len(g):
        start = np.r_[0, np.flatnonzero(np.diff(g)) + 1]
        size = np.diff(np.r_[start, len(g)])
        place = np.arange(len(g)) - np.repeat(start, size)
        keep = place < k
        idx[g[keep], place[keep]] = od[keep]
        count[g[start]] = size
    return idx, count


def ranker_scores(c, X, R, pair_score, pair_right, n, outer_cap, inner, k=3):
    """Per track and surface the k highest ranker scores. IL3, IL4: the outer rankers on the nearest outer_cap[si]
    clusters of the OT-only window (candidates c; a cluster beyond the cap has score -1 and is not ranked). The
    surfaces of `inner`: the inner rankers on the stored clusters of the narrowed window (candidates X). ID3 + ID4:
    the disc pair ranker's choices (rows R: member a on ID3, b on ID4; a candidate index, -1 the disc left empty, -2
    not crossed), with pair_right the ranker's own training label of a choice. ID3 and ID4 get no single score."""
    import numpy as np
    S, O = np.full((n, 8, k), np.nan, np.float32), np.zeros((n, 8, k), bool)
    N, any_own = np.zeros((n, 8), np.int16), np.zeros((n, 8), bool)
    for cand, surfaces in ((c, tuple(si for si in outer_cap if si < 4)), (X, tuple(inner))):
        for si in surfaces:
            on = (cand["sidx"] == si) & (cand["score"] >= 0)
            if not on.any():
                continue
            idx, cnt = top_k(cand["trk"], cand["score"], k, n, on)
            ok, j = idx >= 0, np.maximum(idx, 0)
            S[:, si], O[:, si], N[:, si] = np.where(ok, cand["score"][j], np.nan), ok & cand["own"][j], cnt
            any_own[:, si] = np.bincount(cand["trk"][on & cand["own"]], minlength=n) > 0
    idx, cnt = top_k(R["trk"], pair_score, k, n)
    ok, j = idx >= 0, np.maximum(idx, 0)
    has = len(R["trk"]) > 0
    member = np.full((n, k, 2), -9, np.int8)                   # 1 a cluster, 0 the disc left empty, -1 not crossed, -9 no choice
    own = np.zeros((n, k, 2), bool)
    for q, key in enumerate("ab"):
        x = R[key][j] if has else np.full((n, k), -9)
        member[:, :, q] = np.where(ok, np.where(x >= 0, 1, np.where(x == -1, 0, -1)), -9)
        own[:, :, q] = (ok & (x >= 0) & c["own"][np.maximum(x, 0)]) if has else False
    return {"top_score": S, "top_own": O, "n_ranked": N, "own_ranked": any_own,
            "pair_top_score": np.where(ok, pair_score[j], np.nan).astype(np.float32) if has else np.full((n, k), np.nan, np.float32),
            "pair_top_right": (ok & pair_right[j]) if has else np.zeros((n, k), bool), "pair_top_member": member, "pair_top_own": own,
            "n_pair_choices": cnt.astype(np.int16),
            "pair_right_ranked": np.bincount(R["trk"][pair_right], minlength=n) > 0 if has else np.zeros(n, bool)}


def compare(new, stored):
    """{key: equal} over every stored key, plus the keys missing on either side."""
    rec = {k: same(new[k], stored[k]) for k in stored.files if k in new}
    return {"arrays compared": len(rec), "equal": sum(rec.values()), "different": sorted(k for k, v in rec.items() if not v),
            "stored only": sorted(k for k in stored.files if k not in new), "re-run only": sorted(k for k in new if k not in stored.files)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chain-code", default=os.path.expanduser("~/smartpixels/scratch_local"))
    ap.add_argument("--point", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--files", required=True)
    ap.add_argument("--examples", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scores-only", action="store_true", help="write the ranker-score files and the exactness records only")
    a = ap.parse_args()
    point = a.point.rstrip("/")
    name = os.path.basename(point)
    collection, quant = open(os.path.join(point, "COLLECTION")).read().strip(), name.split("_", 2)[2]
    assert open(os.path.join(point, "CHAIN_VERSION")).read().strip() == "pre4" and quant == "notruncfloat", (name, quant)
    files = [(s, int(f)) for s, f in (x.split(":") for x in a.files.split(","))]
    roles = json.load(open(os.path.join(point, "roles.json")))
    for s, f in files:
        nano = roles["samples"][s]["files"][str(f)]["nano"]
        if any(g in nano for g in SEALED) or f in roles["samples"][s].get("closed", []):
            raise SystemExit(f"{s}:{f} is a sealed or closed file")
    prepare(point, a.work, quant, files)
    FX = environment(a.work, a.chain_code, collection)
    import numpy as np
    AC, drb, partb, WO, FP = FX.AC, FX.drb, FX.partb, FX.WO, FX.FP
    FC = drb.FC
    import geometry_pre4 as GEO
    ln = f"brgbl_four_surface_integer_{quant}"
    FX.set_quant(FX.LINES[ln]["quant"])
    # as fixchain.line, without the build (the point's saved model and tables) and without any output of its own
    cfg = FX.resolve(FX.LINES[ln], argparse.Namespace(thr=None))
    FX.apply(cfg)
    with open(os.path.join(a.work, f"root/chain/{quant}/model_and_fit_tables.pkl"), "rb") as fh:
        S = pickle.load(fh)
    assert S["cfg"] == cfg, "the point's saved configuration is not this line's"
    M, T, T1, rmed, info = S["M"], S["T"], S["T1"], S["rmed"], S["info"]
    FX.STATE["zc"], FX.STATE["level"] = S["zc"], S["level"]
    imodels = FX.inner_models()
    partb.SUF = "_g"
    Wn2 = json.load(open(FX.old_path("eval", "partb_windows_rkmx_out_d3_n50c_g.json")))
    import final_fit_table
    FX.BOARD["obj"] = final_fit_table.Board(cfg["board"], M, T, rmed, FX.STATE["zc"], info["disc z of the model-computed sets"])
    T = FX.BOARD["obj"].table
    FX.BOARD["step1"] = final_fit_table.Step1Fill(T1, FX.BOARD["obj"])
    # as fixchain.fetch with the matrix's flags: --cross new --win99 --pair --pairk 4x4 --slots53 --stable --read
    FX.STATE["cross"], FX.STATE["phi_sort"] = "new", "stable"
    WO.crossing = FX.crossing
    W0, Wn = json.load(open(drb.WINDOWS)), json.load(open(FX.WIN_NEW))
    omodels, pair = FX.outer_models("wide99"), FX.pair_model("4x4")
    examples = json.load(open(a.examples))["tracks"] if a.examples else []
    os.makedirs(a.out, exist_ok=True)
    ev_tracks = np.load(os.path.join(point, "eval", "eval_tracks.npz"))
    for s, f in files:
        t0 = time.time()
        tag = f"{s}_f{f:02d}"
        out1, c = FX.fetch_file(s, f, omodels, W0, FX.OCAP_FINAL, 0.99, keep_c=True, Wout=Wn, pair=pair, read=FX.READ_FINAL)
        K = {}
        out, sd, inf = FX.run_file(s, f, cfg, M, T, T1, imodels, Wn2, side=True, LT=FX.Logged(T), LT1=FX.Logged(T1), keep=K)
        st_fetch = np.load(os.path.join(point, f"root/{quant}/cache/fetch_{FETCH_TAG}_{tag}.npz"))
        st_out = np.load(os.path.join(point, f"root/chain/{quant}/{tag}.npz"))
        exact = {"point": point, "file": f"{s}:{f}", "collection": collection, "tracks": int(len(out["ids"])),
                 "stage 1-2 against the stored fetch cache": compare(out1, st_fetch),
                 "stages 3-8 against the stored chain output": compare(out, st_out)}
        side = os.path.join(point, f"root/chain/{quant}/all_combinations_{tag}.npz")
        if os.path.exists(side):
            exact["the 27 combinations against the stored ones"] = compare(sd, np.load(side))
        ok = all(not v["different"] and not v["stored only"] for k, v in exact.items() if isinstance(v, dict))
        exact["verdict"] = "EXACT: every stored array reproduced bit for bit" if ok else "DIFFERENT"
        exact["seconds"], exact["made"] = round(time.time() - t0, 1), time.strftime("%Y-%m-%d %H:%M %Z")
        json.dump(exact, open(os.path.join(a.out, f"exactness__{name}__{tag}.json"), "w"), indent=1)
        print(json.dumps(exact), flush=True)
        if not ok:
            raise SystemExit(f"{tag}: the re-run does not reproduce the stored point; nothing written for it")
        D, X, Ic, st4, Z = K["D"], K["X"], K["Ic"], K["stage4"], K["Z"]
        n = len(D["ot"])
        # ---- the 3 highest ranker scores per track and surface, and the 3 highest disc-pair choices
        R, ptype, slots = FP.pair_rows_k(c, pair[2], (1,))
        has_pairs = len(R["trk"]) > 0
        pscore = pair[0].inplace_predict(FP.pair_features(c, R)) if has_pairs else np.zeros(0, np.float32)
        ra, rb = FP.pair_labels(c, R, slots) if has_pairs else (np.zeros(0, bool), np.zeros(0, bool))
        RS = ranker_scores(c, X, R, pscore, ra & rb, n, FX.OCAP_FINAL, FX.INNER)
        for what, mine, chains in (("outer top", RS["top_score"][:, 2:4, 0], out1["oS"][:, 2:4]),
                                   ("outer second", RS["top_score"][:, 2:4, 1], out1["o2S"][:, 2:4]),
                                   ("inner top", RS["top_score"][:, FX.INNER, 0], Ic["1"]["S"][:, FX.INNER]),
                                   ("inner second", RS["top_score"][:, FX.INNER, 1], Ic["2"]["S"][:, FX.INNER]),
                                   ("best disc pair", RS["pair_top_score"][:, 0], out1["pair_score"])):
            if not same(mine.astype(np.float64), np.asarray(chains, np.float64)):
                raise SystemExit(f"{tag}: the {what} score of the top-3 extraction is not the chain's own")
        cross = out1["cross"].copy()
        cross[:, FX.INNER] = X["cross2"][:, FX.INNER]
        np.savez_compressed(os.path.join(a.out, f"scores__{name}__{tag}.npz"), **RS, pair_type=out1["pair_type"], cross=cross,
                            matched=D["truth"][:, 0] > 0, genuine=D["truth"][:, 1] > 0.5, pt=D["ids"][:, 3], eta=D["ids"][:, 4],
                            entry=D["ids"][:, 1].astype(np.int32), track=D["ids"][:, 2].astype(np.int32), run=out["run"],
                            lumi=out["lumi"], event=out["event"],
                            meta=json.dumps({"point": name, "collection": collection, "sample": s, "file": f, "chain line": ln,
                                             "nano": roles["samples"][s]["files"][str(f)]["nano"], "exactness": exact["verdict"],
                                             "score threshold": float(FX.THR), "pair threshold": float(pair[1]),
                                             "outer ranker: nearest clusters ranked": {SURF[x]: int(FX.OCAP_FINAL[x]) for x in (2, 3)},
                                             "inner ranker: nearest clusters ranked": dict(zip((SURF[x] for x in FX.INNER), [8, 4, 8, 4])),
                                             "disc pair ranker: nearest clusters per disc": {SURF[x]: int(pair[2][x]) for x in (6, 7)},
                                             "checked against the chain": "top and second score per surface, best pair score: equal"}))
        if a.scores_only:
            print("  scores", tag, flush=True)
            continue
        par = D["ot"] + st4["sub"]["d"]
        nproj = st4["sub"]["n"].astype(int)
        # ---- the projection study: per (track, projection, surface), genuine tracks
        genuine = D["truth"][:, 1] > 0.5
        rows = {k: [] for k in ("proj", "surface", "trk", "has_own", "own_in", "own_first8", "others")}
        for p, cand, cross, nwin in ((0, c, out1["cross"], out1["nwin"]), (1, X, X["cross2"], X["nwin2"])):
            for si in range(8):
                if p == 1 and si not in FX.INNER:
                    continue
                k = np.flatnonzero(cand["sidx"] == si)
                trk, own = cand["trk"][k], cand["own"][k]
                nown = np.bincount(trk[own], minlength=n)
                nown8 = np.bincount(trk[own & (cand["rank"][k] < AC.SLOTD.get(si, 10 ** 6))], minlength=n)
                sel = genuine & cross[:, si] & ((nproj > 0) if p == 1 else True)
                t = np.flatnonzero(sel)
                rows["proj"].append(np.full(len(t), p, np.int8)), rows["surface"].append(np.full(len(t), si, np.int8))
                rows["trk"].append(t.astype(np.int32)), rows["has_own"].append(D["has_own"][t, si] if p == 0 else Z["has_own"][t, si])
                rows["own_in"].append(nown[t] > 0), rows["own_first8"].append(nown8[t] > 0)
                rows["others"].append((nwin[t, si] - nown[t]).astype(np.int32))
        proj = {k: np.concatenate(v) for k, v in rows.items()}
        # ---- the angle figures: per window cluster of a genuine track, the cluster's two angles and the projected track's
        col = {q: [] for q in ("globalR", "globalPhi", "globalClusterPhi", "globalClusterCotTheta")}
        hel = {0: {q: [] for q in ("phi", "d0", "rInv", "tanL")}, 1: {q: [] for q in ("phi", "d0", "rInv", "tanL")}}
        ntrk, ncl = [], []
        for cl, tr, ttp, hit in partb.events(s, f, None):
            for q in col:
                col[q].append(np.asarray(cl[q], np.float64))
            t1 = partb.helix1(tr, par[sum(ntrk):sum(ntrk) + len(ttp)])
            for q in hel[0]:
                hel[0][q].append(np.asarray(tr[q], np.float64)), hel[1][q].append(np.asarray(t1[q], np.float64))
            ntrk.append(len(ttp)), ncl.append(len(cl["globalR"]))
        col = {q: np.concatenate(v) for q, v in col.items()}
        hel = {p: {q: np.concatenate(v) for q, v in h.items()} for p, h in hel.items()}
        t_off, c_off = np.r_[0, np.cumsum(ntrk)], np.r_[0, np.cumsum(ncl)]
        assert t_off[-1] == n
        angles = {}
        for p, cand, cross in ((0, c, out1["cross"]), (1, X, X["cross2"])):
            g = c_off[np.searchsorted(t_off, cand["trk"], "right") - 1] + cand["cidx"]
            r, t, helix = col["globalR"][g], cand["trk"], hel[p]
            tk_dir = GEO.dir_phi_at_r(r, helix["phi"][t], helix["rInv"][t], helix["d0"][t])      # the pre4 chain's exact direction
            dct = np.clip(col["globalClusterCotTheta"][g] - helix["tanL"][t], -50, 50)
            dph = FC.wrap(col["globalClusterPhi"][g] - tk_dir)
            for q, off in (("cot theta", dct - cand["feat"][:, 2]), ("direction azimuth", FC.wrap(dph - cand["feat"][:, 3]))):
                if not np.nanmax(np.abs(off), initial=0) < 2e-5:
                    raise SystemExit(f"{tag}: the {q} difference rebuilt from the cluster and the track is not the chain's own "
                                     f"(projection {p}, largest difference {np.nanmax(np.abs(off)):.3g})")
            # the direction azimuth measured from the radial direction through the cluster (the absolute azimuth is uniform)
            cl_psi = FC.wrap(col["globalClusterPhi"][g] - col["globalPhi"][g])
            tk_psi = FC.wrap(tk_dir - FC.phi_at_r(r, helix["phi"][t], helix["d0"][t], helix["rInv"][t]))
            A = np.column_stack([cand["feat"][:, 2], cand["feat"][:, 3], col["globalClusterCotTheta"][g], helix["tanL"][t], cl_psi, tk_psi])
            for si in range(8):
                if p == 1 and si not in FX.INNER:
                    continue
                k = np.flatnonzero(cand["sidx"] == si)
                sel = genuine & cross[:, si] & ((nproj > 0) if p == 1 else True)
                first = np.full(n, -1)
                ko = k[cand["own"][k]][::-1]
                first[cand["trk"][ko]] = ko
                k = k[sel[cand["trk"][k]]]
                kind = np.where(cand["own"][k], np.where(first[cand["trk"][k]] == k, 1, 2), 0).astype(np.int8)
                angles[f"ang_{p}_{si}"], angles[f"ang_kind_{p}_{si}"] = A[k].astype(np.float32), kind
                angles[f"ang_trk_{p}_{si}"] = cand["trk"][k].astype(np.int32)
        np.savez_compressed(os.path.join(a.out, f"{name}__{tag}.npz"), **proj, **angles, pt=D["ids"][:, 3], eta=D["ids"][:, 4],
                            angle_columns=np.array(["cluster cot theta - track tan lambda (the chain's input)",
                                                    "cluster direction azimuth - track direction azimuth at the cluster's radius (the chain's input)",
                                                    "cluster cot theta", "track tan lambda",
                                                    "cluster direction azimuth - azimuth of the cluster's position",
                                                    "track direction azimuth - azimuth of the track's position, at the cluster's radius"]),
                            entry=D["ids"][:, 1].astype(np.int32), track=D["ids"][:, 2].astype(np.int32), run=out["run"],
                            lumi=out["lumi"], event=out["event"], n_outer_projection=nproj.astype(np.int8),
                            meta=json.dumps({"point": name, "collection": collection, "sample": s, "file": f, "chain line": ln,
                                             "nano": roles["samples"][s]["files"][str(f)]["nano"], "exactness": exact["verdict"],
                                             "stored slots per surface (nearest kept from the OT-only window)": [int(FX.STORE[x]) for x in drb.SURF],
                                             "inner slots (nearest kept from the narrowed window)": [8, 4, 8, 4],
                                             "read widths IL3, IL4, ID3, ID4": [32, 16, 48, 32]}))
        # ---- the example tracks of this file
        mine = [ex for ex in examples if ex["sample"] == s and ex["file"] == f and ex["collection"] == collection]
        if not mine:
            continue
        want = {}
        for ex in mine:
            i = np.flatnonzero((D["ids"][:, 1] == ex["entry"]) & (D["ids"][:, 2] == ex["ot_track"]))
            assert len(i) == 1 and (out["run"][i[0]], out["lumi"][i[0]], out["event"][i[0]]) == (ex["run"], ex["lumi"], ex["event"]), ex
            want.setdefault(ex["entry"], []).append((ex, int(i[0])))
        n0 = 0
        for ent, (cl, tr, ttp, hit) in enumerate(partb.events(s, f, None)):
            for ex, i in want.get(ent, []):
                tk = i - n0
                assert tk == ex["ot_track"]
                rec = {"meta": json.dumps({"name": ex["name"], "reason": ex["reason"], "point": name, "collection": collection, "sample": s,
                                           "file": f, "nano": os.path.basename(roles["samples"][s]["files"][str(f)]["nano"]),
                                           "run": ex["run"], "lumi": ex["lumi"], "event": ex["event"], "entry": ent, "ot_track": tk,
                                           "ot_table": "L1TExtTrack" if collection == "extended" else "L1TTrack",
                                           "chain line": ln, "exactness": exact["verdict"], "price": cfg["price"],
                                           "score threshold": float(FX.THR), "pair threshold": float(pair[1])}),
                       "ot": D["ot"][i], "pt": D["ids"][i, 3], "eta": D["ids"][i, 4], "truth": D["truth"][i], "tp": int(ttp[tk]),
                       "step1_correction": st4["d1"][i], "step1_chi2": st4["chi1"][i], "step1_nouter": st4["nout"][i],
                       "check_fired": st4["fired"][i], "check_surface": st4["surf"][i], "projection": par[i],
                       "projection_nouter": nproj[i], "projection_chi2": st4["sub"]["chi"][i],
                       "fit": out["fit"][i], "chi2": out["chi2"][i], "kept_comb": out["kept_comb"][i], "nskip": out["nskip"][i],
                       "in_fit": out["in_fit"][i], "var_tab": out["var_tab"][i], "kept_cidx": out["cidx"][i], "kept_own": out["own"][i],
                       "kept_score": out["score"][i], "s1": out["s1"][i], "s2": out["s2"][i], "no_fit": out["no_fit"][i],
                       "chi2_all": K["allc"][0][i], "nskip_all": K["allc"][1][i],
                       "pair_type": out1["pair_type"][i], "pair_score": out1["pair_score"][i],
                       "outer_top_cidx": out1["oC"][i], "outer_second_cidx": out1["o2C"][i],
                       "inner_top_cidx": Ic["1"]["C"][i], "inner_second_cidx": Ic["2"]["C"][i]}
                # windows: the chain's own functions on this event's tracks
                aeta = np.abs(WO.eta_of(tr))
                t1 = partb.helix1(tr, par[n0:n0 + len(ttp)])
                w1, w5 = np.full((8, 5), np.nan), np.full((8, 3), np.nan)
                for si, sf in enumerate(drb.SURF):
                    okc, rref = WO.crossing(sf, tr)
                    Ws = Wn if si in FX.OUTER else W0
                    wu, wv = WO.window(Ws, sf, tr["pt"], aeta, 0.99 if si in FX.OUTER else 0.98)
                    su, sv = FX.rows_w68(Ws, sf, "u", tr["pt"], aeta), FX.rows_w68(Ws, sf, "v", tr["pt"], aeta)
                    if out1["cross"][i, si]:
                        w1[si] = wu[tk], wv[tk], rref[tk], su[tk], sv[tk]
                    if si in FX.INNER and X["cross2"][i, si]:
                        okc, rref = WO.crossing(sf, t1)
                        wu, wv = partb.win(Wn2, drb.NAME[sf], tr["pt"], aeta, nproj[n0:n0 + len(ttp)])
                        w5[si] = wu[tk], wv[tk], rref[tk]
                rec.update(window1=w1, window5=w5, cross1=out1["cross"][i], nwin1=out1["nwin"][i], cross2=X["cross2"][i], nwin2=X["nwin2"][i])
                k = np.flatnonzero(c["trk"] == i)
                rec.update({f"s1_{q}": c[q][k] for q in ("sidx", "rank", "cidx", "feat", "rz", "own", "score")})
                rec["s1_phi"] = cl["globalPhi"][c["cidx"][k]]
                k = np.flatnonzero(X["trk"] == i)
                rec.update({f"s5_{q}": X[q][k] for q in ("sidx", "rank", "cidx", "feat", "fot", "rz", "own", "score")})
                rec["s5_phi"] = cl["globalPhi"][X["cidx"][k]]
                k = np.flatnonzero(R["trk"] == i)
                mem = lambda x: np.where(x >= 0, c["cidx"][np.maximum(x, 0)], x).astype(np.int32)      # noqa: E731
                rec.update(pair_a=mem(R["a"][k]), pair_b=mem(R["b"][k]), pair_scores=pscore[k])
                # the particle's own clusters and the kept clusters about the OT helix (the chain's residuals)
                for nm, idx in (("own", np.flatnonzero(cl["tpIdx"] == ttp[tk]) if ttp[tk] >= 0 else np.zeros(0, int)),
                                ("kept", out["cidx"][i][out["cidx"][i] >= 0].astype(int))):
                    idx = idx[np.isin(cl["surface"][idx], drb.SURF)]
                    u, v = np.full(len(idx), np.nan), np.full(len(idx), np.nan)
                    for sf in drb.SURF:
                        m = cl["surface"][idx] == sf
                        if m.any():
                            u[m], v[m] = WO.residuals(sf, cl["globalR"][idx[m]], cl["globalPhi"][idx[m]], cl["globalZ"][idx[m]], tr,
                                                      np.full(int(m.sum()), tk))
                    rec.update({f"{nm}_cidx": idx.astype(np.int32), f"{nm}_surface": np.array([drb.SURF.index(x) for x in cl["surface"][idx]], np.int8),
                                f"{nm}_u": u, f"{nm}_v": v, f"{nm}_r": cl["globalR"][idx], f"{nm}_phi": cl["globalPhi"][idx],
                                f"{nm}_z": cl["globalZ"][idx]})
                # the track MVAs' stored outputs for this track (the point's evaluation), joined on (sample code, file, entry, track)
                code = roles["samples"][s]["code"]
                e = np.flatnonzero((ev_tracks["sample"] == code) & (ev_tracks["ids"][:, 0] == f) & (ev_tracks["ids"][:, 1] == ent)
                                   & (ev_tracks["ids"][:, 2] == tk))
                rec["mva_found"] = len(e) == 1
                if len(e) == 1:
                    rec.update({f"mva_{q}": ev_tracks[q][e[0]] for q in ev_tracks.files if q not in ("ids", "sample", "ev", "truth", "role")})
                    assert same(ev_tracks["fit"][e[0]], out["fit"][i])
                np.savez_compressed(os.path.join(a.out, f"track__{ex['name']}.npz"), **rec)
                print("  track", ex["name"], "row", i, flush=True)
            n0 += len(ttp)


if __name__ == "__main__":
    main()
