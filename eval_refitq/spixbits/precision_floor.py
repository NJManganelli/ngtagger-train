"""The stored-precision floor of the head outputs, for storing the four quantization scenarios simultaneously in the
CMSSW nano (doc-archive/four-variant-embedding/PLAN.md, "Round 2 amendments" item 2).

The replay of one scan file (prompt collection) is run twice per quantization scenario on the same events: once on
the study tier's stored cluster values, once with every stored position and angle value redrawn uniformly inside its
stored-precision interval (localX, localY: 16 mantissa bits; localCotAlpha, localCotBeta and the true angles: 12). The
hash, the sub-area, the class test, the true-angle bin, the cap's pT ranking and the has-flags keep the stored values
(they are keys). The per-quantization-scenario heads of the enlarged sample are applied to both; the floor is the share
of tracks with any head output differing by more than 1e-3.

  python precision_floor.py run [--file 5] [--scen AAAA] [--seeds 1 2] [--nev N]
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SCENARIOS = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
HEADS_DIR = Path.home() / "smartpixels/doc-archive/spix-bits-refit-study/parametrization/prompt_v2/heads/per_quantization_enlarged"
OUT = Path.home() / "smartpixels/scratch_local/spixbits/precision_floor"
P2_UNITS = Path("/Volumes/WDMac/smartpixels_scratch/spixbits/prompt_tracks_v2/units")
POS_BITS, ANG_BITS = 16, 12
THRESHOLDS = (1e-5, 1e-4, 1e-3, 1e-2)
PAIRWISE_FROM = 8      # numpy's float32 sum along a row is sequential below 8 elements and pairwise from 8 on


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def interval_draw(v, bits, rng):
    """v + u * step, u uniform on [-1/2, 1/2), step one unit of a `bits`-bit mantissa of v; zero, non-finite values
    and the -999 sentinels are kept."""
    v = np.asarray(v, np.float64)
    out = v.copy()
    ok = np.isfinite(v) & (v != 0) & (np.abs(v) < 900)
    step = 2.0 ** (np.floor(np.log2(np.abs(v[ok]))) - bits)
    out[ok] = v[ok] + (rng.random(int(ok.sum())) - 0.5) * step
    return out


def perturbed(ctx, B, net, rng):
    """(ctx, B) with the fitted and quantized values redrawn in their stored-precision intervals, keys untouched."""
    K = dict(ctx["K"])
    for c, b in (("localX", POS_BITS), ("localY", POS_BITS), ("localCotAlpha", ANG_BITS), ("localCotBeta", ANG_BITS)):
        K[c] = interval_draw(K[c], b, rng).astype(np.float32)
    Bp = dict(B)
    Bp["x"], Bp["y"] = K["localX"].astype(np.float64), K["localY"].astype(np.float64)
    Bp["today_A"], Bp["today_B"] = K["localCotBeta"].astype(np.float64), K["localCotAlpha"].astype(np.float64)
    T = B["class_T"]
    j = B["draw_row"][T]
    tA, tB = interval_draw(B["true_A"], ANG_BITS, rng), interval_draw(B["true_B"], ANG_BITS, rng)
    Bp["net_A"], Bp["net_B"] = Bp["today_A"].copy(), Bp["today_B"].copy()
    Bp["net_A"][T] = tA[T] + net.rA[j]
    Bp["net_B"][T] = tB[T] + net.rB[j]
    return dict(ctx, K=K), Bp


def summation_check(HD, out):
    """(chunk sums pairwise, refitted tracks, tracks whose float32 chi2-increment total summed sequentially in visit order
    differs from numpy's row sum in any of x, y, alpha) for one replay output, as heads.replay_columns sums."""
    refit = out["refit"]
    acc = out["rec"]["acc"] & refit[:, None]
    c2 = out["rec"]["chi2"]
    chi2 = np.where(acc[:, :, None], HD.round_mantissa(c2.ravel()).reshape(c2.shape), 0.0)
    differs = np.zeros(len(refit), bool)
    for i in range(3):
        x = chi2[:, :, i].astype(np.float32)
        seq = np.zeros(len(x), np.float32)
        for j in range(x.shape[1]):
            seq = (seq + x[:, j]).astype(np.float32)
        differs |= refit & (seq != x.sum(1, dtype=np.float32))
    return [int(c2.shape[1] >= PAIRWISE_FROM), int(refit.sum()), int(differs.sum())]


def run(a):
    import awkward as ak
    import ext_scan as XS
    import heads as HD
    import run_scan as RS
    import study as ST
    ST.CM.set_collection("prompt")
    HD.expect_collection("prompt")
    S = RS.Study()
    EM, AR, CM = S.EM, S.AR, S.CM
    reg = json.load(open(HERE / "arms.json"))
    specs = {x["name"]: x["spec"] for x in reg["arms"]}
    path = ST.input_path(a.scen, a.file)
    HD.refuse_truth(path)
    cfg = CM.producer_config(path)
    assert CM.mask_of(cfg) == a.scen
    tools = ST.tools(cfg)
    arms = {k: RS.build_arm(AR, cfg, k, specs[k]) for k in SCENARIOS.values()}
    heads = {q: HD.Heads.from_npz(HEADS_DIR / f"{k}_{a.scen}.npz", a.scen) for q, k in SCENARIOS.items()}
    keys = AR.OP._keys(str(path))
    br = list(dict.fromkeys(AR.branches(path) + HD.nano_branches(keys) + ["run", "luminosityBlock", "event"]
                            + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")))
    rows = {q: {"ref": [], **{f"s{s}": [] for s in a.seeds}} for q in SCENARIOS}
    evid, max_slots, sumcheck = [], 0, {q: [0, 0, 0] for q in SCENARIOS}
    for start, A in CM.iterate(path, br, chunk=10, nev=a.nev):
        ctx = AR.prepare(A, S.geo)
        kpt = CM.pt_constant(ctx)
        B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT)
        Ts = HD.stored_columns(A)
        ev = ctx["tev"]
        toff = np.concatenate([[0], np.cumsum(ctx["T"]["_n"])])
        evid.append(np.column_stack([np.asarray(A[k])[ev].astype(np.int64) for k in ("run", "luminosityBlock", "event")]
                                    + [(np.arange(ctx["ntrk"]) - toff[ev]).astype(np.int64)]))
        variants = {"ref": (ctx, B)}
        for s in a.seeds:
            variants[f"s{s}"] = perturbed(ctx, B, S.net, np.random.default_rng([s, a.file, start]))
        for q, k in SCENARIOS.items():
            spec = specs[k]
            t_a = S.tools_for(tools, spec)
            for v, (c, b) in variants.items():
                ctx_a = c if k == RS.BASE else EM.emulate(c, b, spec, S.LT)
                out = AR.run_arm(ctx_a, S.geo, cfg, a.scen, arms[k], t_a)
                max_slots = max(max_slots, out["rec"]["chi2"].shape[1])
                if v == "ref":
                    sumcheck[q] = [x + y for x, y in zip(sumcheck[q], summation_check(HD, out))]
                Tr = HD.replay_columns(S, ctx_a, out, Ts, kpt, cfg, alpha_sent="beta" in spec.get("send", ["alpha", "beta"]))
                X, _ = HD.matrix(Tr)
                acc = out["rec"]["acc"] & out["refit"][:, None]
                rows[q][v].append({"X": X, "m": heads[q].margins(X, Tr["r_d0"]).astype(np.float64), "refit": out["refit"],
                                   "ci": np.sort(np.where(acc, out["rec"]["ci"], -1), 1)})
        log(f"chunk at entry {start}: {ctx['ntrk']} tracks")
    evid = np.concatenate(evid)
    cat = lambda L, key: np.concatenate([d[key] for d in L]) if L[0][key].ndim == 1 else np.concatenate(
        [np.pad(d[key], ((0, 0), (0, max(x[key].shape[1] for x in L) - d[key].shape[1])), constant_values=-1) for d in L])
    res = {"file": a.file, "detector_scenario": a.scen, "collection": "prompt", "events": int(len(np.unique(evid[:, :3], axis=0))),
           "tracks": int(len(evid)), "seeds": a.seeds, "max_visit_slots": int(max_slots),
           "chi2_total_summation": {q: {"chunks_pairwise": c[0], "refitted_tracks": c[1],
                                        "tracks_sequential_differs_from_numpy": c[2]} for q, c in sumcheck.items()},
           "position_bits": POS_BITS, "angle_bits": ANG_BITS, "heads": str(HEADS_DIR), "scenarios": {}}
    OUT.mkdir(parents=True, exist_ok=True)
    arrays = {"evid": evid}
    for q in SCENARIOS:
        ref = {k: cat(rows[q]["ref"], k) for k in ("X", "m", "refit", "ci")}
        arrays[f"{q}__ref_m"], arrays[f"{q}__ref_X"] = ref["m"], ref["X"]
        r = {"refitted": int(ref["refit"].sum()), "per_seed": {}}
        for s in a.seeds:
            p = {k: cat(rows[q][f"s{s}"], k) for k in ("X", "m", "refit", "ci")}
            arrays[f"{q}__s{s}_m"], arrays[f"{q}__s{s}_X"] = p["m"], p["X"]
            dm = np.abs(p["m"] - ref["m"])
            dP = np.abs(1 / (1 + np.exp(-p["m"][:, 0])) - 1 / (1 + np.exp(-ref["m"][:, 0])))
            w = max(ref["ci"].shape[1], p["ci"].shape[1])
            pad = lambda x: np.pad(x, ((0, 0), (0, w - x.shape[1])), constant_values=-1)
            same = (pad(ref["ci"]) == pad(p["ci"])).all(1) & (ref["refit"] == p["refit"])
            dX = (p["X"] != ref["X"]).any(1)
            rf = ref["refit"] | p["refit"]
            share = lambda sel, t: float((dm[sel] > t).any(1).mean()) if sel.any() else float("nan")
            r["per_seed"][s] = {
                "share_any_head_margin_gt": {f"{t:g}": share(np.ones(len(dm), bool), t) for t in THRESHOLDS},
                "share_any_head_margin_gt_refitted": {f"{t:g}": share(rf, t) for t in THRESHOLDS},
                "share_any_head_margin_gt_1e-3_same_clusters": share(same & rf, 1e-3),
                "share_any_head_margin_gt_1e-3_other_clusters": share(~same & rf, 1e-3),
                "share_per_head_margin_gt_1e-3": {h: float((dm[:, i] > 1e-3).mean()) for i, h in enumerate(HD.HEADS)},
                "share_clean_probability_gt_1e-3": float((dP > 1e-3).mean()),
                "share_tracks_any_input_differs": float(dX.mean()),
                "share_refitted_same_accepted_clusters": float(same[rf].mean()) if rf.any() else float("nan"),
                "median_abs_margin_change_where_gt_1e-3": float(np.median(dm.max(1)[(dm > 1e-3).any(1)])) if (dm > 1e-3).any() else 0.0}
        res["scenarios"][q] = r
        log(q, json.dumps(r["per_seed"]))
    res["cross_check_against_scan_p2"] = cross_check(arrays, evid, a)
    tag = f"{a.scen}_f{a.file:02d}" + (f"_nev{a.nev}" if a.nev else "")
    np.savez_compressed(OUT / f"floor_{tag}.npz", **arrays)
    (OUT / f"floor_{tag}.json").write_text(json.dumps(res, indent=1))
    log("wrote", OUT / f"floor_{tag}.json")
    return 0


def cross_check(arrays, evid, a):
    """The unperturbed inputs against the stored inputs of scan p2 (same file, same code path): the share of tracks
    whose 25 refit inputs are identical in float32."""
    out = {}
    if a.nev or not P2_UNITS.exists():
        return {"skipped": "partial file" if a.nev else "scan p2 units not available"}
    for q, k in SCENARIOS.items():
        for f in sorted(P2_UNITS.glob(f"{a.scen}_f{a.file:02d}_*.npz")):
            Z = np.load(f)
            if f"{k}__inputs" in Z.files:
                S_ = Z[f"{k}__inputs"]
                mine = arrays[f"{q}__ref_X"][:, 13:]
                out[q] = {"unit": f.name, "tracks": int(len(S_)),
                          "share_identical": float((S_ == mine).all(1).mean()) if S_.shape == mine.shape else None}
                break
        else:
            out[q] = {"unit": None}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("job", choices=("run",))
    ap.add_argument("--file", type=int, default=5)
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2])
    ap.add_argument("--nev", type=int, default=None)
    a = ap.parse_args()
    return run(a)


if __name__ == "__main__":
    os.environ.setdefault("SPIXBITS_EXT_VERSION", "p2")
    raise SystemExit(main())
