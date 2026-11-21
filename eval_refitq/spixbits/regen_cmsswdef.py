"""The head inputs of the prompt enlarged sample regenerated with heads.py's CMSSW definitions (physicist's ruling of
2026-11-21, commit 33fe822: the per-hit chi2 increments rounded to 12 mantissa bits as NanoAOD's
MiniFloatConverter::reduceMantissaToNbitsRounding rounds them, saturating; inputs 25-27 their float32 sum left to right
in visit order), the comparison with the previous inputs, and the per-quantization-scenario heads retrained on them.

  python regen_cmsswdef.py regen --scen AAAA [AAAI ...] --files 5 7 8 [--workers 2] [--dest DIR] [--nev N]
  python regen_cmsswdef.py compare --scen AAAA [AAAI ...] --files ... [--dest DIR]
  python regen_cmsswdef.py retrain [--trials 20]
  python regen_cmsswdef.py quality

regen    the replay exactly as ext_scan.run_unit runs it (prompt collection, registry arms.json, heads.replay_columns and
         heads.matrix), one pass per file for the four quantization scenarios (implemented now, network float, 4/7/4/4,
         4/4/4/4). The outputs mirror the replay scans' layout, so that retrain_heads_q.load_tracks reads them with
         ext_scan.ROOTS pointed at them: <dest>/prompt_tracks_v2_cmsswdef (the five scan files, unit files _00 and _04
         as in scan p2), <dest>/prompt_tracks_v2x_cmsswdef and <dest>/prompt_tracks_v2z_cmsswdef (the further files,
         unit _00 as in scans p2x and p2z); every array run_unit returns per quantization scenario; the truth files copied
         unchanged from the old scans (the regenerated truth is checked equal to them). Beside them,
         <dest>/cmsswdef_diag/<detector scenario>_fNN.npz: per track and quantization scenario the slot width of its chunk
         and the three totals of inputs 25-27 under the four combinations of rounding (the previous one, which carries
         into the exponent, or NanoAOD's) and summation (numpy's float32 row sum or left to right), and the number of
         accepted increments and of those the two roundings give differently: so that the two changes are told apart.
compare  old against new per detector scenario, file and quantization scenario: every array of the unit, and per head
         input (14-38) the tracks that changed, with the two effects separated (light: outside the lane).
retrain  retrain_heads_q.py's own `one` (version p2x, 20 trials, the reference first) on the regenerated inputs, with
         ext_scan.ROOTS pointed at them, into a new folder (its event split copied there).
quality  the retrained heads against the previous ones: test information per head and window, best trial, with the
         spread over the trials.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

SCRATCH = Path("/Volumes/WDMac/smartpixels_scratch/spixbits")
SUFFIX = "_cmsswdef"
QUANT = ("implemented_now", "network_float", "alloc_4444", "up_y_7b")
SCAN_FILES = (5, 7, 8, 9, 10)
FURTHER_FILES = (1, 2, 3, 101, 102, 103, 104, 105, 107, 108)
OLD_Q_ROOT = Path.home() / "smartpixels/scratch_local/spixbits/heads_retrained_per_quantization_prompt_enlarged"
NEW_Q_ROOT = SCRATCH / "heads_retrained_per_quantization_prompt_enlarged_cmsswdef"
MIN_FREE_INTERNAL_GB, MIN_FREE_EXTERNAL_GB = 13.0, 20.0
INPUT_25 = 11                                       # head input 25 among the 25 refit inputs (14-38): 25 - 14


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def round_mantissa_carry(x, bits=12):
    """heads.round_mantissa before commit 33fe822 (it carries into the exponent): for the comparison only."""
    x = np.ascontiguousarray(x, np.float32)
    i = x.view(np.int32).astype(np.int64)
    shift = 23 - bits
    mask = (1 << shift) - 1
    half = 1 << (shift - 1)
    out = np.where((i & mask) != 0, ((i + half) >> shift) << shift, i)
    out = np.where(np.isfinite(x) & (x != 0), out, i).astype(np.int32)
    return out.view(np.float32).astype(np.float64)


def version_of(f):
    """The scan versions whose layout a file's units mirror: the three of the first pass, then 4/7/4/4."""
    return ("p2", "p2") if f in SCAN_FILES else ("p2x", "p2z")


def unit_name(XS, ver, name, scen, f):
    k_ = XS.arms_per_unit(ver)
    k = next(i for i in range(0, len(XS.SETS[ver]), k_) if name in XS.SETS[ver][i:i + k_]) // k_
    return f"{scen}_f{f:02d}_{k:02d}.npz"


def layout(XS, scen, f, dest):
    """{(new root, old root, unit file name): [quantization scenarios]} of one file."""
    out = {}
    for name in QUANT:
        ver = XS.scan_of(name, f in FURTHER_FILES)
        assert ver in version_of(f), (name, f, ver)
        old = Path(XS.ROOTS[ver])
        new = Path(dest) / (old.name + SUFFIX)
        out.setdefault((new, old, unit_name(XS, ver, name, scen, f)), []).append(name)
    return out


# ---------------------------------------------------------------- regen ----
CALLS = []


def install_diag(HD):
    """heads.replay_columns, recording per call the totals of inputs 25-27 under both roundings and both summations."""
    orig = HD.replay_columns

    def replay_columns(S, ctx_a, out, T_stored, kpt, cfg, alpha_sent=True):
        T = orig(S, ctx_a, out, T_stored, kpt, cfg, alpha_sent=alpha_sent)
        rec, refit = out["rec"], out["refit"]
        n = len(refit)
        acc = rec["acc"] & refit[:, None]
        c2 = rec["chi2"]
        k = c2.shape[1]
        r = {"new": HD.round_mantissa(c2.ravel()).reshape(c2.shape), "old": round_mantissa_carry(c2.ravel()).reshape(c2.shape)}
        d = {"width": np.full(n, k, np.int16)}
        for rn, v in r.items():
            x = np.where(acc[:, :, None], v, 0.0)
            pair = np.column_stack([x[:, :, i].astype(np.float32).sum(1, dtype=np.float32) for i in range(3)])
            seq = np.zeros((n, 3), np.float32)
            for j in range(k):
                seq = seq + x[:, j, :3].astype(np.float32)
            d[f"tot_{rn}round_oldsum"] = np.where(refit[:, None], pair, 0).astype(np.float32)
            d[f"tot_{rn}round_newsum"] = np.where(refit[:, None], seq, 0).astype(np.float32)
        live = acc[:, :, None] & np.isfinite(c2[:, :, :3]) & (c2[:, :, :3] != 0)
        d["n_increments"] = live.sum((1, 2)).astype(np.int16)
        d["n_increments_rounded_differently"] = (live & (r["new"][:, :, :3] != r["old"][:, :, :3])).sum((1, 2)).astype(np.int16)
        got = np.column_stack([T[f"r_spixChi2Inc{c}Tot"] for c in ("X", "Y", "Alpha")]).astype(np.float32)
        assert np.array_equal(got, d["tot_newround_newsum"]), "heads.replay_columns does not use the definitions of commit 33fe822"
        CALLS.append(d)
        return T
    HD.replay_columns = replay_columns


def free_gb(p):
    return shutil.disk_usage(p).free / 2 ** 30


def regen_file(S, XS, reg, scen, f, dest, nev):
    L = layout(XS, scen, f, dest)
    diag = Path(dest) / "cmsswdef_diag" / f"{scen}_f{f:02d}.npz"
    if diag.exists() and all((new / "units" / u).exists() for new, _, u in L):
        log(f"{scen} file {f}: done before")
        return
    for p, lim in ((Path.home(), MIN_FREE_INTERNAL_GB), (Path(dest), MIN_FREE_EXTERNAL_GB)):
        if free_gb(p) < lim:
            raise SystemExit(f"STOP: {p} has {free_gb(p):.1f} GB free (limit {lim})")
    t0 = time.time()
    del CALLS[:]
    truth, arms = XS.run_unit(S, reg, f, scen, list(QUANT), nev=nev)
    n = len(truth["run"])
    per = {name: [c for c in CALLS[i::len(QUANT)]] for i, name in enumerate(QUANT)}
    dg = {}
    for name, cs in per.items():
        for k in cs[0]:
            dg[f"{name}__{k}"] = np.concatenate([c[k] for c in cs])
        assert len(dg[f"{name}__width"]) == n
    same_truth = {}
    for new, old, u in L:
        tf = f"{scen}_f{f:02d}_truth.npz"
        with np.load(old / "truth" / tf) as Z:
            same_truth[str(old)] = all(np.array_equal(Z[k][:n] if nev else Z[k], truth[k], equal_nan=truth[k].dtype.kind == "f") for k in Z.files)
        (new / "truth").mkdir(parents=True, exist_ok=True)
        if not (new / "truth" / tf).exists():
            shutil.copyfile(old / "truth" / tf, new / "truth" / tf)
        if not (new / "arms.json").exists() and (old / "arms.json").exists():
            shutil.copyfile(old / "arms.json", new / "arms.json")
    for new, old, u in L:
        names = L[(new, old, u)]
        XS.RS.save_npz(new / "units" / u, {f"{nm}__{k}": v for nm in names for k, v in arms[nm].items()})
    XS.RS.save_npz(diag, dict(dg, truth_equal_to_old=np.array(json.dumps(same_truth))))
    log(f"{scen} file {f}: {n} tracks, {len(CALLS) // len(QUANT)} chunks, truth equal to the old scans: {same_truth} ({time.time() - t0:.0f} s)")


def regen(a):
    Path(a.dest).mkdir(parents=True, exist_ok=True)
    tasks = a.task or [f"{s}:{f}" for s in a.scen for f in a.files]
    if a.workers > 1 and not a.task:
        groups = [tasks[i::a.workers] for i in range(a.workers)]
        procs = [subprocess.Popen([sys.executable, __file__, "regen", "--dest", a.dest, "--task", *g] + (["--nev", str(a.nev)] if a.nev else []))
                 for g in groups if g]
        rc = [p.wait() for p in procs]
        log("workers exited", rc)
        return max(rc)
    import ext_scan as XS
    import heads as HD
    XS.VERSION = "p2"                         # the prompt collection without the per-surface record (p2, p2x and p2z alike)
    XS.use_collection()
    install_diag(HD)
    S = XS.RS.Study()
    reg = json.load(open(HERE / "arms.json"))
    for t in tasks:
        scen, f = t.split(":")
        regen_file(S, XS, reg, scen, int(f), a.dest, a.nev)
    return 0


# ---------------------------------------------------------------- compare ----
def compare(a):
    for scen in a.scen:
        compare_scen(a, scen)
    return 0


def compare_scen(a, scen):
    import ext_scan as XS
    res = {}
    for f in a.files:
        L = layout(XS, scen, f, a.dest)
        dg = np.load(Path(a.dest) / "cmsswdef_diag" / f"{scen}_f{f:02d}.npz")
        for (new, old, u), names in L.items():
            Zo, Zn = np.load(old / "units" / u), np.load(new / "units" / u)
            for nm in names:
                keys = sorted(k for k in Zn.files if k.startswith(nm + "__"))
                n = len(Zn[f"{nm}__refit"])
                diff = {k.split("__")[1]: int((~np.isclose(Zo[k][:n], Zn[k], rtol=0, atol=0, equal_nan=True)).reshape(n, -1).any(1).sum())
                        if Zn[k].dtype.kind == "f" else int((Zo[k][:n] != Zn[k]).reshape(n, -1).any(1).sum()) for k in keys}
                Xo, Xn = Zo[f"{nm}__inputs"][:n], Zn[f"{nm}__inputs"]
                ch = Xo != Xn
                tot = lambda v: dg[f"{nm}__tot_{v}"]                      # noqa: E731
                by_round = (tot("newround_oldsum") != tot("oldround_oldsum")).any(1)
                by_sum = (tot("oldround_newsum") != tot("oldround_oldsum")).any(1)
                w = dg[f"{nm}__width"]
                agg = ch[:, 18:25].any(1)
                rnd_tracks = dg[f"{nm}__n_increments_rounded_differently"] > 0
                res[f"{scen}/f{f:02d}/{nm}"] = {
                    "tracks": n, "arrays_with_changes": {k: v for k, v in diff.items() if v},
                    "inputs_changed_per_index": {str(14 + i): int(ch[:, i].sum()) for i in range(ch.shape[1]) if ch[:, i].any()},
                    "tracks_any_input_changed": int(ch.any(1).sum()),
                    "old_reproduced_by_old_definitions": bool(np.array_equal(Xo[:, INPUT_25:INPUT_25 + 3].astype(np.float32), tot("oldround_oldsum"))),
                    "new_equal_new_definitions": bool(np.array_equal(Xn[:, INPUT_25:INPUT_25 + 3].astype(np.float32), tot("newround_newsum"))),
                    "tracks_25_27_changed_by_rounding": int(by_round.sum()), "tracks_25_27_changed_by_summation": int(by_sum.sum()),
                    "tracks_25_27_changed_by_summation_width_below_8": int((by_sum & (w < 8)).sum()),
                    "tracks_in_chunks_width_8_or_more": int((w >= 8).sum()), "max_width": int(w.max()),
                    "tracks_32_38_changed": int(agg.sum()), "tracks_32_38_changed_without_rounding_change": int((agg & ~rnd_tracks).sum()),
                    "increments": int(dg[f"{nm}__n_increments"].sum()), "increments_rounded_differently": int(dg[f"{nm}__n_increments_rounded_differently"].sum())}
    out = Path(a.dest) / "cmsswdef_diag" / f"compare_{scen}.json"
    prev = json.load(open(out)) if out.exists() else {}
    prev.update(res)
    out.write_text(json.dumps(prev, indent=1))
    # summary per quantization scenario over the files
    for nm in QUANT:
        rs = [v for k, v in res.items() if k.endswith("/" + nm)]
        if not rs:
            continue
        S = lambda key: sum(r[key] for r in rs)          # noqa: E731
        idx = {}
        for r in rs:
            for k, v in r["inputs_changed_per_index"].items():
                idx[k] = idx.get(k, 0) + v
        other = sorted({k for r in rs for k in r["arrays_with_changes"]} - {"inputs", "margins"})
        mg = sum(r["arrays_with_changes"].get("margins", 0) for r in rs)
        log(f"{scen} {nm}: {S('tracks')} tracks; deployed-head margins changed {mg}; any input changed {S('tracks_any_input_changed')} ({S('tracks_any_input_changed') / S('tracks'):.2e}); "
            f"per input {idx}; 25-27 by rounding {S('tracks_25_27_changed_by_rounding')}, by summation {S('tracks_25_27_changed_by_summation')} "
            f"(of them width < 8: {S('tracks_25_27_changed_by_summation_width_below_8')}; tracks in chunks of width >= 8: {S('tracks_in_chunks_width_8_or_more')}); "
            f"32-38 changed {S('tracks_32_38_changed')} (without a rounding change {S('tracks_32_38_changed_without_rounding_change')}); "
            f"increments rounded differently {S('increments_rounded_differently')} / {S('increments')} = {S('increments_rounded_differently') / max(S('increments'), 1):.2e}; "
            f"old reproduced {all(r['old_reproduced_by_old_definitions'] for r in rs)}, new consistent {all(r['new_equal_new_definitions'] for r in rs)}; "
            f"other arrays changed: {other or 'none'}")


# ---------------------------------------------------------------- retrain / quality ----
def retrain(a):
    NEW_Q_ROOT.mkdir(parents=True, exist_ok=True)
    if not (NEW_Q_ROOT / "event_split.npz").exists():
        shutil.copyfile(OLD_Q_ROOT / "event_split.npz", NEW_Q_ROOT / "event_split.npz")
    os.environ["SPIXBITS_Q_VERSION"] = "p2x"
    os.environ["SPIXBITS_Q_ROOT"] = str(NEW_Q_ROOT)
    import retrain_heads_q as RQ
    import ext_scan as XS
    for v in ("p2", "p2x", "p2z"):
        XS.ROOTS[v] = str(Path(a.dest) / (Path(XS.ROOTS[v]).name + SUFFIX))
    assert RQ.ROOT == NEW_Q_ROOT and RQ.VERSION == "p2x"
    return RQ.one(argparse.Namespace(scen=["AAAA"], allocs=[q for q in QUANT if q != RQ.REFERENCE], trials=a.trials))


def quality(a):
    heads = None
    out = {}
    for name in QUANT:
        o, n = (json.load(open(r / "trials" / "AAAA" / f"{name}.json")) for r in (OLD_Q_ROOT, NEW_Q_ROOT))
        heads = n["heads"]
        for w in ("prompt", "displaced"):
            e = {}
            for tag, r in (("old", o), ("new", n)):
                W = r["windows"][w]
                good = [v["info_test"] for v in W["trials"].values() if not v["failed"]]
                e[tag] = {"best": W["best_trial"], "info": W["own_info_test"], "trial_sd": np.std(good, 0).tolist(),
                          "regression_sum": W["own_info_test_regression_sum"], "regression_sum_trial_sd": W["own_trial_sd_regression_sum"],
                          "n_train": W["n_train"]}
            sd = np.hypot(e["old"]["trial_sd"], e["new"]["trial_sd"])
            e["new_minus_old"] = (np.array(e["new"]["info"]) - np.array(e["old"]["info"])).tolist()
            e["in_trial_sd"] = (np.array(e["new_minus_old"]) / np.maximum(sd, 1e-12)).tolist()
            out[f"{name}/{w}"] = e
            log(f"{name:16s} {w:9s} " + "  ".join(f"{h} {e['old']['info'][k]:.4f}->{e['new']['info'][k]:.4f} ({e['in_trial_sd'][k]:+.1f} sd)"
                                                  for k, h in enumerate(heads)))
    (NEW_Q_ROOT / "quality_against_previous.json").write_text(json.dumps({"heads": heads, "per_scenario_window": out}, indent=1))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("job", choices=("regen", "compare", "retrain", "quality"))
    ap.add_argument("--scen", nargs="+", default=["AAAA"])
    ap.add_argument("--files", type=int, nargs="+", default=list(SCAN_FILES) + list(FURTHER_FILES))
    ap.add_argument("--dest", default=str(SCRATCH))
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--task", nargs="+", default=None, help=argparse.SUPPRESS)       # a worker's (detector scenario:file) list
    ap.add_argument("--nev", type=int, default=None, help="development only")
    ap.add_argument("--trials", type=int, default=20)
    a = ap.parse_args()
    return {"regen": regen, "compare": compare, "retrain": retrain, "quality": quality}[a.job](a)


if __name__ == "__main__":
    raise SystemExit(main())
