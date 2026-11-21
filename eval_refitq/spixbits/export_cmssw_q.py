"""The CMSSW payload of the SmartPixels output emulation and its unit references, for storing the four quantization
scenarios simultaneously in the CMSSW nano (doc-archive/four-variant-embedding/PLAN.md, package 1, section 2.9).

  python export_cmssw_q.py export [--out DIR]     the payload folder smartpixels_outputs/v1 and the unit references
  python export_cmssw_q.py verify [--out DIR]     reload the exported files and reproduce every draw and lookup

Payload (DIR/smartpixels_outputs/v1/):
  network_library.root   the full-MLP network's residual library in the draw order of emulate.Network (a stable sort by
                         true-angle cell): TTree "library" (rcotA, rcotB float32; entry i = npz row Network.order[i];
                         a draw's index is reported as this draw-order position), TTree "cells" (2,900
                         entries: start, count, remap = the cell a draw uses: itself with >= 20 entries, else the nearest
                         populated cell of emulate.Network)
  emulator.json          constants (sub-area, cap, cell edges as exact doubles, salts, the pT constant, stored bit widths,
                         class test) and the three trunc scenarios' registry entries copied verbatim
  module_links.json      per IT module of the refit geometry: surface, ring (barrel: module number along z; disc: the
                         cluster table's ring = pxfBlade), facing (emulate.Links), hw and hl (the geometry dump's doubles)
  link_tables.json       cache/link_tables.json, unchanged
  sizeblind_R_v3.json    spixbits/sizeblind_R_v3.json, unchanged
  arms.json              spixbits/arms.json, unchanged (the unit test compares the emulator settings with it)
  manifest.json          sha256 of every file, the provenance
Unit references (DIR/unit_reference_q/): unit_reference_q.json (hash and uniforms, quantizers, rounding, summation
rule cases) and unit_reference_q.root (draws, pT, link lookups and one-sided costs, chi2 totals of replay tracks).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = Path.home() / "smartpixels/scratch_local/spixbits/cmssw_q_export"
QUANT = {"truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
ALL_QUANT = {"notruncfloat": "implemented_now", **QUANT}
STORED_BITS = {"localX": 16, "localY": 16, "globalZ": 16, "localCotAlpha": 12, "localCotBeta": 12,
               "tpLocalCotAlpha": 12, "tpLocalCotBeta": 12}
CLASS_T_MAX_ABS_COT = 50.0
SUM_FILE, SUM_SCEN, SUM_NEV = 5, "AAAA", 10


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md5(path):
    """The checksum the CMSSW loaders verify (FWCore/Utilities Digest)."""
    return hashlib.md5(open(path, "rb").read()).hexdigest()


def git_head():
    """The commit the code runs from: the lane's frozen-copy manifest (with a note if the copy differs from it), else git."""
    job = os.environ.get("SP_JOB_DIR")
    if job and os.path.exists(os.path.join(job, "manifest.json")):
        m = json.load(open(os.path.join(job, "manifest.json")))
        dirty = any(f.get("origin") not in ("tracked", "guard") for f in m.get("files", [])) or os.path.getsize(os.path.join(job, "tree.patch")) > 0
        return m["commit"] + (" + uncommitted changes (lane job " + os.path.basename(job) + ")" if dirty else "")
    r = subprocess.run(["git", "-C", str(HERE), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip()


def recreate(path):
    """uproot.recreate on a fresh file: over an existing one it keeps the old file's length (trailing bytes)."""
    import uproot
    Path(path).unlink(missing_ok=True)
    return uproot.recreate(path, compression=uproot.ZLIB(6))


def write_tree(f, name, cols):
    """A TTree (uproot's dict assignment writes an RNTuple since uproot 5.7)."""
    f.mktree(name, {k: v.dtype for k, v in cols.items()})
    f[name].extend(cols)


def remap_table(net):
    """Per cell (a * nb + b), the cell emulate.Network.draw uses."""
    EM = __import__("emulate")
    ncell = (len(EM.A_EDGES) - 1) * net.nb
    c = np.arange(ncell)
    out = c.copy()
    bad = net.counts[c] < EM.MIN_CELL
    _, k = net.tree.query(np.column_stack([c[bad] // net.nb, c[bad] % net.nb]) * [1, 0.2])
    out[bad] = (net.pop[k, 0] * net.nb + net.pop[k, 1]).astype(int)
    return out


def module_links(geo, links, geometry_json):
    mods = {m["detId"]: m for m in json.load(open(geometry_json))["modules"]}
    rows = []
    for i, d in enumerate(geo["detId"]):
        m = mods[int(d)]
        disc = bool(links.disc[i])
        rows.append({"detId": int(d), "surface": int(geo["surface"][i]), "disc": disc,
                     "ring": int(m["blade"]) if disc else int(links.barrel_ring[i]), "facing": int(links.facing[i]),
                     "hw": float(geo["hw"][i]), "hl": float(geo["hl"][i])})
    return rows


def hash_cases(EM):
    rng = np.random.default_rng(20261121)
    n = 20
    run = np.r_[1, 1, 1, 0, 2 ** 32 - 1, rng.integers(1, 10 ** 6, n - 5)].astype(np.int64)
    lumi = np.r_[1, 2, 1, 0, 2 ** 20, rng.integers(1, 10 ** 4, n - 5)].astype(np.int64)
    event = np.r_[1, 1, 2, 0, 2 ** 40, rng.integers(1, 10 ** 8, n - 5)].astype(np.int64)
    det = np.r_[303042565, 303042565, 352588804, 0, 4294967295, rng.integers(3 * 10 ** 8, 3.6 * 10 ** 8, n - 5)].astype(np.int64)
    lx = np.r_[0.0, -0.0, 0.123456, -0.8399, 1.0e-30, rng.uniform(-1.7, 1.7, n - 5)].astype(np.float32)
    ly = np.r_[0.0, 0.0, -2.17, 1.08, -1.0e-30, rng.uniform(-2.2, 2.2, n - 5)].astype(np.float32)
    h = EM.cluster_hash(run, lumi, event, det, lx, ly)
    salts = {k: v for k, v in EM.SALT.items() if k in ("phase_localX", "phase_localY", "draw", "cap")}
    return [{"run": int(run[i]), "lumi": int(lumi[i]), "event": int(event[i]), "detId": int(det[i]),
             "localX_bits": int(np.float32(lx[i]).view(np.uint32)), "localY_bits": int(np.float32(ly[i]).view(np.uint32)),
             "hash": str(int(h[i])), "uniform": {k: float(EM.uniform(h[i:i + 1], s)[0]) for k, s in salts.items()}}
            for i in range(n)]


def quantizer_cases(EM):
    cases = {"position": [], "angle": []}
    eps = np.nextafter(1.0, 0.0)
    for step_um in (150.0, 18.75):
        s = step_um * 1e-4
        for x0 in (-0.84, -0.84 + 3 * 0.24, 0.24 - 2.1725, -2.1725):
            for phase in (0.0, eps, 0.5, 0.123456789):
                for x in (x0, x0 + 1e-9, x0 + s * phase, x0 + 0.24 - 1e-12, x0 + 0.24, x0 - 0.5 * s, x0 + 0.1, -0.0005, 0.0):
                    q = float(EM.quantize_position(np.float64(x), np.float64(x0), s, np.float64(phase)))
                    cases["position"].append({"x": x, "x0": x0, "step_um": step_um, "phase": float(phase), "q": q})
    for lo, hi in ((-0.8384613713622089, 0.5930654825270191), (0.12871280195191587, 10.068023865425499), (-1.0, 1.0)):
        for bits in (4, 2, 7):
            n = 2 ** bits - 2
            st = (hi - lo) / n
            for v in (lo, np.nextafter(lo, -np.inf), np.nextafter(lo, np.inf), hi, np.nextafter(hi, -np.inf), hi + 1, lo - 1,
                      lo + st, lo + 3.5 * st, (lo + hi) / 2, -50.0, 49.0):
                q, f = EM.quantize_angle(np.float64(v), lo, hi, bits)
                cases["angle"].append({"v": float(v), "lo": lo, "hi": hi, "bits": bits, "q": float(q), "flag": int(f),
                                       "code": int(np.floor((v - lo) / st)) if int(f) == 0 else (-1 if int(f) < 0 else n)})
    return cases


def rounding_cases():
    """heads.round_mantissa (12 bits, the Python's: a carry into the exponent) on boundary values."""
    import heads as HD
    vals = []
    for e in (-20, -3, 0, 1, 7):
        base = np.float32(2.0 ** e)
        bits = base.view(np.uint32)
        for m in (0, 1, (1 << 10) - 1, 1 << 10, (1 << 11) - 1, 1 << 11, (1 << 23) - 1, (1 << 23) - (1 << 10), (1 << 23) - (1 << 11) - 1,
                  (1 << 23) - (1 << 11), (1 << 23) - (1 << 11) + 1, 12345, 4096 * 2047 + 2048, 4096 * 2047 + 2047):
            vals.append(np.uint32(int(bits) + m).view(np.float32))
    vals += [np.float32(x) for x in (0.0, -0.0, 1e-38, 3.4e38, -7.123, 1234.5678)]
    x = np.array(vals, np.float32)
    r = HD.round_mantissa(x)
    return [{"in_bits": int(a.view(np.uint32)), "out": float(b)} for a, b in zip(x, r)]


def numpy_sum(x):
    """numpy 2's float32 row sum (identity 0; sequential below 8 elements, eight accumulators from 8), written out."""
    n = x.shape[1]
    f = lambda a, b: (a + b).astype(np.float32)
    if n < 8:
        r = np.zeros(len(x), np.float32)
        for j in range(n):
            r = f(r, x[:, j])
        return r
    acc = [x[:, j].copy() for j in range(8)]
    i = 8
    while i + 8 <= n:
        for j in range(8):
            acc[j] = f(acc[j], x[:, i + j])
        i += 8
    r = f(f(f(acc[0], acc[1]), f(acc[2], acc[3])), f(f(acc[4], acc[5]), f(acc[6], acc[7])))
    for j in range(i, n):
        r = f(r, x[:, j])
    return f(np.float32(0), r)


def export(a):
    import uproot
    import heads as HD
    import run_scan as RS
    import study as ST
    import emulate as EM
    out = Path(a.out)
    pay = out / "smartpixels_outputs" / "v1"
    ref = out / "unit_reference_q"
    pay.mkdir(parents=True, exist_ok=True)
    ref.mkdir(parents=True, exist_ok=True)
    ST.CM.set_collection("prompt")
    HD.expect_collection("prompt")
    S = RS.Study()
    net, geo = S.net, S.geo
    # the library in draw order
    cells = remap_table(net)
    with recreate(pay / "network_library.root") as f:
        write_tree(f, "library", {"rcotA": net.rA[net.order].astype(np.float32), "rcotB": net.rB[net.order].astype(np.float32)})
        write_tree(f, "cells", {"start": net.starts[:-1].astype(np.int64), "count": net.counts.astype(np.int64),
                                "remap": cells.astype(np.int32)})
    assert np.array_equal(net.rA[net.order].astype(np.float32).astype(np.float64), net.rA[net.order])
    reg = json.load(open(HERE / "arms.json"))
    specs = {x["name"]: x["spec"] for x in reg["arms"]}
    emu = {"what": "constants of eval_refitq/spixbits/emulate.py (base, emulate) for the three trunc quantization scenarios",
           "subarea_cm": EM.SUBAREA_CM, "cap_per_subarea": EM.CAP_PER_SUBAREA, "max_subareas_per_axis": 64,
           "meas_angle_max": EM.MEAS_ANGLE_MAX, "min_cell": EM.MIN_CELL,
           "a_edges": [float(x) for x in EM.A_EDGES], "b_edges": [float(x) for x in EM.B_EDGES],
           "kdtree_b_weight": 0.2, "salts": {k: EM.SALT[k] for k in ("phase_localX", "phase_localY", "draw", "cap")},
           "hash_golden": "0x9E3779B97F4A7C15", "uniform_salt_multiplier": "0xD6E8FEB86659FD93",
           "kpt_gev_cm": EM.KPT_GEV_CM, "kpt_formula": "0.299792458 * 3.8112 / 100.0",
           "stored_bits": STORED_BITS, "class_t_max_abs_cot": CLASS_T_MAX_ABS_COT,
           "frames": "SmartPixels x = CMS localY, y = localX; SmartPixels alpha (A) = CMS localCotBeta, beta (B) = localCotAlpha",
           "scenarios": {q: {"registry_key": k, "spec": specs[k]} for q, k in QUANT.items()}}
    (pay / "emulator.json").write_text(json.dumps(emu, indent=1))
    (pay / "module_links.json").write_text(json.dumps({
        "what": "per module of the refit geometry (surfaces 1-4, 11-14): emulate.Links' surface, ring and facing; the "
                "sub-area origin's hw, hl (study.geometry(): the geometry dump's doubles)",
        "code": "surface * 10000 + ring * 100 + (globalZ > 0) * 10 + facing",
        "modules": module_links(geo, S.links, ST.CM.GEOMETRY)}, indent=0))
    for src, dst in ((ST.CACHE / "link_tables.json", "link_tables.json"), (HERE / "sizeblind_R_v3.json", "sizeblind_R_v3.json"),
                     (HERE / "arms.json", "arms.json")):
        (pay / dst).unlink(missing_ok=True)              # a previous export's copy keeps the frozen tree's read-only mode
        shutil.copyfile(src, pay / dst)
    # unit references, small
    small = {"hash": hash_cases(EM), "quantizer": quantizer_cases(EM), "round_mantissa_12": rounding_cases()}
    rng = np.random.default_rng(7)
    sm = (rng.random((2000, 8)) * 10.0 ** rng.uniform(-4, 3, (2000, 8))).astype(np.float32)
    sm[rng.random(sm.shape) < 0.4] = 0
    small["sum_rule"] = {"what": "numpy 2 float32 row sums of widths 6, 7, 8 on random rows (identity 0; sequential below 8, "
                                 "eight accumulators from 8)", "numpy": np.__version__,
                         "cases": {str(k): {"x": sm[:200, :k].tolist(), "sum": sm[:200, :k].sum(1, dtype=np.float32).tolist()}
                                   for k in (6, 7, 8)}}
    for k in (3, 6, 7, 8, 9, 12, 16):
        x = (rng.random((50000, k)) * 10.0 ** rng.uniform(-3, 3, (50000, k))).astype(np.float32)
        assert np.array_equal(numpy_sum(x), x.sum(1, dtype=np.float32)), k
    (ref / "unit_reference_q.json").write_text(json.dumps(small, indent=0))
    # unit references, large
    n = 100000
    tA, tB, u = rng.uniform(-9.0, 9.0, n), rng.uniform(-1.6, 1.6, n), rng.random(n)
    na, nb_ = len(EM.A_EDGES), len(EM.B_EDGES)
    tA[:na], tB[na:na + nb_] = EM.A_EDGES, EM.B_EDGES               # exactly on the cell edges
    tB[:na], tA[na:na + nb_] = 0.0, 0.0
    u[-2:] = 0.0, np.nextafter(1.0, 0.0)
    j, exact = net.draw(tA, tB, u)
    m = rng.integers(0, len(geo["detId"]), 10000)
    cb = np.r_[rng.uniform(-3, 3, 9990), [0.0, np.nan, np.inf, -np.inf, 1e-9, -1e-9, 50.0, -50.0, 0.5, -0.5]]
    phi = np.arctan2(geo["origin"][m, 1], geo["origin"][m, 0]) + rng.normal(0, 0.01, 10000)
    r = np.hypot(geo["origin"][m, 0], geo["origin"][m, 1]) + rng.normal(0, 0.05, 10000)
    z = geo["origin"][m, 2] + rng.normal(0, 0.5, 10000)
    pt = EM.pt_from_bending_angle(cb, phi, r, z, geo["ex"][m], geo["ez"][m])
    inv = np.empty_like(net.order)
    inv[net.order] = np.arange(len(net.order))
    big = {"draw": {"cotA_true": tA, "cotB_true": tB, "u": u, "row": j.astype(np.int64), "position": inv[j].astype(np.int64),
                    "exact": exact.astype(np.int8)},
           "pt": {"cot_bend": cb, "phi": phi, "r": r, "z": z, "ex0": geo["ex"][m, 0], "ex1": geo["ex"][m, 1], "ex2": geo["ex"][m, 2],
                  "ez0": geo["ez"][m, 0], "ez1": geo["ez"][m, 1], "ez2": geo["ez"][m, 2], "pt": pt}}
    big.update(lookup_refs(S, specs, rng))
    big.update(sum_refs(S, specs))
    with recreate(ref / "unit_reference_q.root") as f:
        for name, cols in big.items():
            write_tree(f, name, {k: np.asarray(v) for k, v in cols.items()})
    files = sorted(p for p in pay.iterdir() if p.name != "manifest.json")
    man = {"schema": "spix-outputs-payload/1",
           "what": "the SmartPixels output emulation payload (quantization scenarios truncfloat, trunc4744, trunc4444)",
           "version": "v1", "files": {p.name: {"sha256": sha256(p), "md5": md5(p), "bytes": p.stat().st_size} for p in files},
           "provenance": {"repository": "ngtagger-train-spixbits", "branch": "spixbits", "commit": git_head(),
                          "exporter": "eval_refitq/spixbits/export_cmssw_q.py",
                          "sources": {"cache/link_tables.json": sha256(ST.CACHE / "link_tables.json"),
                                      "cache/network_residuals.npz": sha256(ST.CACHE / "network_residuals.npz"),
                                      "spixbits/sizeblind_R_v3.json": sha256(HERE / "sizeblind_R_v3.json"),
                                      "spixbits/arms.json": sha256(HERE / "arms.json"),
                                      "geometry": str(ST.CM.GEOMETRY), "geometry_sha256": sha256(ST.CM.GEOMETRY)},
                          "fit_sample": "canon_v5 AAAA TTbar files 1-10 (in-sample; files 4 and 6 included, as the bits study notes)",
                          "network": "full-MLP 4-bit quantized network residual library, 1,401,971 clusters (unchanged, decision 9)"}}
    (pay / "manifest.json").write_text(json.dumps(man, indent=1))
    man_ref = {"files": {p.name: {"sha256": sha256(p), "bytes": p.stat().st_size} for p in sorted(ref.iterdir())},
               "commit": git_head()}
    (out / "unit_reference_q.manifest.json").write_text(json.dumps(man_ref, indent=1))
    log("exported", pay, ref)
    return verify(a)


def lookup_refs(S, specs, rng):
    """The per-link lookups (emulate.LinkLookup) and the one-sided cost (arms.flag_cost) on random predictions."""
    import run_scan as RS
    import study as ST
    LT, AR = S.LT, S.AR
    cfg = ST.CM.producer_config(ST.input_path(SUM_SCEN, SUM_FILE))
    n = 20000
    pool = rng.integers(0, LT.npool, n)
    ca = np.r_[rng.uniform(-3, 3, n - 6), [np.nan, 0.0, 50.0, -50.0, np.inf, -np.inf]]
    cb = np.r_[rng.uniform(-12, 12, n - 6), [0.0, np.nan, -50.0, 50.0, -np.inf, np.inf]]
    out = {}
    surf_rows = np.r_[S.geo["by_surface"][1][:1], S.geo["by_surface"][11][:1]]
    mi = surf_rows[rng.integers(0, 2, n)]
    for q, key in QUANT.items():
        spec = specs[key]
        L = S.EM.LinkLookup(LT, "net", spec.get("bits_alpha"), spec.get("bits_beta"), spec.get("range", "link"))
        K = {"sb_pool": pool, "sb_flagAlpha": rng.integers(-1, 2, n).astype(np.int8), "sb_flagBeta": rng.integers(-1, 2, n).astype(np.int8),
             "sb_loAlpha": rng.uniform(-2, 0, n), "sb_hiAlpha": rng.uniform(0, 2, n), "sb_loBeta": rng.uniform(-8, 0, n),
             "sb_hiBeta": rng.uniform(0, 8, n)}
        ci = np.arange(n)
        mean, sig = L.lookup(K, ci, ca, cb)
        _, sig0 = L.lookup(K, ci, ca, cb, with_qvar=False)
        arm = RS.build_arm(AR, cfg, key, spec)

        class T:
            linktable = L
        cost = {}
        for consumer in ("rank", "update"):
            c, nfl = AR.flag_cost(arm, consumer, {"K": K}, S.geo, ci, mi, ca, cb, T)
            cost[consumer] = (c, nfl)
        out[f"lookup_{q}"] = {"pool": pool, "cot_a_pred": ca, "cot_b_pred": cb, "surface": S.geo["surface"][mi],
                              "flagAlpha": K["sb_flagAlpha"], "flagBeta": K["sb_flagBeta"], "loAlpha": K["sb_loAlpha"],
                              "hiAlpha": K["sb_hiAlpha"], "loBeta": K["sb_loBeta"], "hiBeta": K["sb_hiBeta"],
                              "mean0": mean[:, 0], "mean1": mean[:, 1], "sig0": sig[:, 0], "sig1": sig[:, 1],
                              "sig0_noq": sig0[:, 0], "sig1_noq": sig0[:, 1], "cost_rank": cost["rank"][0],
                              "nflag_rank": cost["rank"][1], "cost_update": cost["update"][0], "nflag_update": cost["update"][1]}
    return out


def sum_refs(S, specs):
    """Head inputs 25-27 in the replay definition on recorded replay tracks (AAAA file 5, first 10 events, every
    quantization scenario): the unrounded per-slot chi2 increments, the accepted mask, and the totals as
    heads.replay_columns computes them."""
    import heads as HD
    import study as ST
    import run_scan as RS
    AR, EM, CM = S.AR, S.EM, S.CM
    path = ST.input_path(SUM_SCEN, SUM_FILE)
    cfg = CM.producer_config(path)
    tools = ST.tools(cfg)
    keys = AR.OP._keys(str(path))
    br = list(dict.fromkeys(AR.branches(path) + HD.nano_branches(keys) + ["run", "luminosityBlock", "event"]
                            + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")))
    out = {}
    for start, A in CM.iterate(path, br, chunk=10, nev=SUM_NEV):
        ctx = AR.prepare(A, S.geo)
        B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT)
        for q, key in ALL_QUANT.items():
            spec = specs[key]
            ctx_a = ctx if key == RS.BASE else EM.emulate(ctx, B, spec, S.LT)
            o = AR.run_arm(ctx_a, S.geo, cfg, SUM_SCEN, RS.build_arm(AR, cfg, key, spec), S.tools_for(tools, spec))
            refit = o["refit"]
            acc = o["rec"]["acc"] & refit[:, None]
            c2 = o["rec"]["chi2"]
            k = c2.shape[1]
            chi2 = np.where(acc[:, :, None], HD.round_mantissa(c2.ravel()).reshape(c2.shape), 0.0)
            d = {"refit": refit.astype(np.int8), "nslot": np.full(len(refit), k, np.int32)}
            for j in range(8):
                d[f"acc{j}"] = (acc[:, j] if j < k else np.zeros(len(refit), bool)).astype(np.int8)
                for i, c in enumerate("xya"):
                    d[f"chi2{c}{j}"] = c2[:, j, i] if j < k else np.zeros(len(refit))
            for i, c in enumerate(("X", "Y", "Alpha")):
                d[f"tot{c}"] = np.where(refit, chi2[:, :, i].astype(np.float32).sum(1, dtype=np.float32), 0.0).astype(np.float32)
            out[f"sum_{q}"] = d
        break
    return out


def verify(a):
    """Reload the exported payload: an independent reader of the library reproduces every draw of emulate.Network
    (row and residual values), the copied link tables give the same LinkLookup results, and the module links equal
    emulate.Links on every module."""
    import uproot
    import heads as HD
    import run_scan as RS
    import study as ST
    import emulate as EM
    out = Path(a.out)
    pay = out / "smartpixels_outputs" / "v1"
    ref = out / "unit_reference_q"
    ST.CM.set_collection("prompt")
    HD.expect_collection("prompt")
    S = RS.Study()
    man = json.load(open(pay / "manifest.json"))
    for name, d in man["files"].items():
        assert sha256(pay / name) == d["sha256"], name
    emu = json.load(open(pay / "emulator.json"))
    with uproot.open(pay / "network_library.root") as f:
        L = f["library"].arrays(library="np")
        C = f["cells"].arrays(library="np")
    ae, be = np.array(emu["a_edges"]), np.array(emu["b_edges"])
    assert np.array_equal(ae, EM.A_EDGES) and np.array_equal(be, EM.B_EDGES)
    nb = len(be) - 1
    with uproot.open(ref / "unit_reference_q.root") as f:
        D = f["draw"].arrays(library="np")
    ia = np.clip(np.searchsorted(ae, D["cotA_true"], side="right") - 1, 0, len(ae) - 2)
    ib = np.clip(np.searchsorted(be, D["cotB_true"], side="right") - 1, 0, nb - 1)
    c = C["remap"][ia * nb + ib]
    pos = C["start"][c] + (D["u"] * C["count"][c]).astype(np.int64)
    j_ref, _ = S.net.draw(D["cotA_true"], D["cotB_true"], D["u"])
    res = {"draws": len(pos), "draw_rows_identical": float((S.net.order[pos] == j_ref).mean()),
           "draw_rows_match_reference_file": float((S.net.order[pos] == D["row"]).mean()),
           "residuals_identical": float(((L["rcotA"][pos].astype(np.float64) == S.net.rA[j_ref])
                                         & (L["rcotB"][pos].astype(np.float64) == S.net.rB[j_ref])).mean())}
    LT2 = EM.LinkTables(pay / "link_tables.json")
    rng = np.random.default_rng(3)
    n = 50000
    K = {"sb_pool": rng.integers(0, S.LT.npool, n)}
    ca, cb = rng.uniform(-3, 3, n), rng.uniform(-12, 12, n)
    same = True
    for q, key in QUANT.items():
        sp = emu["scenarios"][q]["spec"]
        for with_q in (True, False):
            m1, s1 = EM.LinkLookup(S.LT, "net", sp.get("bits_alpha"), sp.get("bits_beta")).lookup(K, np.arange(n), ca, cb, with_q)
            m2, s2 = EM.LinkLookup(LT2, "net", sp.get("bits_alpha"), sp.get("bits_beta")).lookup(K, np.arange(n), ca, cb, with_q)
            same &= np.array_equal(m1, m2) and np.array_equal(s1, s2)
    res["link_lookups_identical"] = bool(same)
    ml = json.load(open(pay / "module_links.json"))["modules"]
    det = np.array([m["detId"] for m in ml])
    mi = ST.OP.module_index(S.geo, det)
    ring = np.array([m["ring"] for m in ml])
    zp = np.array([m["surface"] for m in ml]) * 0
    code_x = S.links.code(mi, ring, zp + 1.0)
    code_e = np.array([m["surface"] * 10000 + m["ring"] * 100 + 10 + m["facing"] for m in ml])
    res["module_link_codes_identical"] = float((code_x == code_e).mean())
    res["module_hw_hl_identical"] = bool(np.array_equal(np.array([m["hw"] for m in ml]), S.geo["hw"][mi])
                                         and np.array_equal(np.array([m["hl"] for m in ml]), S.geo["hl"][mi]))
    res["disc_ring_equals_cluster_table"] = disc_ring_check(S, ml)
    with uproot.open(ref / "unit_reference_q.root") as f:
        for q in ALL_QUANT:
            d = f[f"sum_{q}"].arrays(library="np")
            k = int(d["nslot"][0])
            for i, cc in enumerate(("X", "Y", "Alpha")):
                x = np.stack([np.where(d[f"acc{j}"] > 0, HD.round_mantissa(d[f"chi2{'xya'[i]}{j}"]), 0.0) for j in range(k)], 1)
                tot = np.where(d["refit"] > 0, numpy_sum(x.astype(np.float32)), np.float32(0))
                res[f"sum_rule_{q}_{cc}"] = float((tot == d[f"tot{cc}"]).mean())
            res[f"sum_{q}_nslot"] = k
    ok = (res["draw_rows_identical"] == 1.0 and res["draw_rows_match_reference_file"] == 1.0 and res["residuals_identical"] == 1.0
          and res["link_lookups_identical"] and res["module_link_codes_identical"] == 1.0 and res["module_hw_hl_identical"]
          and res["disc_ring_equals_cluster_table"]["share"] == 1.0
          and all(v == 1.0 for k, v in res.items() if k.startswith("sum_rule_")))
    res["verdict"] = "PASS" if ok else "FAIL"
    (out / "verify.json").write_text(json.dumps(res, indent=1))
    log(json.dumps(res))
    return 0 if ok else 1


def disc_ring_check(S, ml):
    """The cluster table's ring (pxfBlade) of every disc cluster of AAAA file 5 (10 events) against module_links."""
    import awkward as ak
    import study as ST
    ring_of = {m["detId"]: m["ring"] for m in ml if m["disc"]}
    path = ST.input_path(SUM_SCEN, SUM_FILE)
    t = S.AR.SPN.CLUSTER_TABLE
    import uproot
    with uproot.open(str(path)) as fh:
        A = fh["Events"].arrays([f"{t}_detId", f"{t}_ring", f"{t}_surface"], entry_stop=10)
    det = ak.to_numpy(ak.flatten(A[f"{t}_detId"])).astype(np.int64)
    ring = ak.to_numpy(ak.flatten(A[f"{t}_ring"])).astype(np.int64)
    sel = np.array([d in ring_of for d in det])
    exp = np.array([ring_of[d] for d in det[sel]])
    return {"disc_clusters": int(sel.sum()), "share": float((ring[sel] == exp).mean()) if sel.any() else float("nan")}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("job", choices=("export", "verify"))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    a = ap.parse_args()
    return {"export": export, "verify": verify}[a.job](a)


if __name__ == "__main__":
    os.environ.setdefault("SPIXBITS_EXT_VERSION", "p2")
    raise SystemExit(main())
