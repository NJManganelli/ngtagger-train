"""BR-GBL chain in one (angle scenario, quantization scenario): choices, the 9 inner combinations, the validation metric
per trial, the kept trial, the test sets once, the comparison across scenarios. Plan: doc-archive/br-gbl/ANGLE_QUANT_PLAN.md.
Environment as for the copies in this folder: DRB_SPLIT=mixed, DRB_QUANT, DRB_ANGLE, DRB_SCEN_OUT, DRB_SCEN_TABLES.

  python -B scenarios/seval.py choice  --ranker R --on val|val_htt|test|test_htt   (step-2 choice, saved forests)
  python -B scenarios/seval.py combos  --ranker R --set val|test                   (estimates only)
  python -B scenarios/seval.py val     --ranker R                                  (validation metric of a trial)
  python -B scenarios/seval.py pick    --size d3|d4                                (the kept trial, before any test run)
  python -B scenarios/seval.py test    --size d3|d4                                (the kept trial on the test sets)
  python -B scenarios/seval.py compare --size d3|d4                                (every scenario, paired with the reference)
  python -B scenarios/seval.py check   --ranker R --against DIR                    (equality with the stored reported chain)
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import pickle
import time

import numpy as np

import drb                       # the scenario copy (sets the paths)
import pricecond as PC           # the study's code: choice, chooser, evaluation
import sclus
from build_table import disk_guard
from check_slots import classes
from partb import THR

EV = os.path.join(drb.OUT, "eval")
SUF, SLOTS = "_g", "8-4-8-4"
TRIALS = ("out", "outs2", "outs3")
ROOT = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios"
HF, PR, DI = PC.HF, PC.PR, PC.DI


def build_final():
    """fu4.build without the regression fit, cached per table folder (training true clusters only)."""
    cache = os.path.join(drb.TABLES, "model_final.pkl")
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    import fu2
    from fu2b import PT4
    from fu2c import SPLIT_R, with_code
    from fu3 import FullTable
    tr = fu2.load(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])] for s in range(4)])
    T = FullTable(PT4, M, rmed, True)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}, tr["truth|R"][mt], tr["truth|Z"][mt])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    n = {"tracks": int(mt.sum()), "sets_from_training": sum(1 for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20),
         "noise_sigma": M.sig.tolist()}
    pickle.dump((M, T, n), open(cache, "wb"))
    return M, T, n


def cat(A, B):
    return {k: np.concatenate([A[k], B[k]]) for k in A if isinstance(A[k], np.ndarray) and k in B}


def combos(a):
    from fu2c import with_code
    from fu3 import all_options
    R = a.ranker
    M, T, ninfo = build_final()
    Dt = [PC.get_set(R, role) for _, role in PC.SETS[a.set]]
    n1 = len(Dt[0]["ot"])
    Dc = cat(Dt[0], Dt[1])
    del Dt
    estfn = lambda U, V, R_, Z: M.estimate(with_code(Dc, R_, Z), U, V, R_, Z, table=T)        # noqa: E731
    out = {"n1": n1}
    for k in ("ot", "truth", "ids", "has_own", "sample", "B|U", "B|s1", "B|O"):
        out[k] = Dc[k]
    out["refit"] = Dc["refit"][:, :5]
    for d, chi2, O, used, nskip, (oa, ob) in all_options(estfn, Dc, "B"):
        t = f"c{oa}{ob}"
        out[t + "_d"], out[t + "_chi2"], out[t + "_O"], out[t + "_used"], out[t + "_nskip"] = d, chi2, O, used, nskip.astype(np.int8)
    np.savez_compressed(os.path.join(EV, f"scomb_{R}_{a.set}.npz"), **out)
    print("combos", R, a.set, "tracks", len(Dc["ot"]), flush=True)


def load_comb(R, set_):
    Z = dict(np.load(os.path.join(EV, f"scomb_{R}_{set_}.npz")))
    cands = [{"d": Z[f"c{a}{b}_d"], "chi2": Z[f"c{a}{b}_chi2"], "O": Z[f"c{a}{b}_O"], "used": Z[f"c{a}{b}_used"],
              "nskip": Z[f"c{a}{b}_nskip"].astype(np.float64), "nc": 2 * Z[f"c{a}{b}_used"].sum(1)} for a in range(3) for b in range(3)]
    D = {k: Z[k] for k in ("ot", "truth", "ids", "has_own", "sample", "B|U", "B|s1", "B|O", "refit")}
    return D, cands, int(Z["n1"])


def lines(cands):
    return {"inner 3 x 3, price 100": PC.choose_general(cands, 100.0), "top choice": PC.choose_general(cands[:1], 0.0)}


def val(a):
    R = a.ranker
    D, cands, n1 = load_comb(R, "val")
    kept = lines(cands)
    est = {"seedlessRefit": D["refit"], **{n: D["ot"] + k[1] for n, k in kept.items()}}
    W = PC.evaluate(D, est, refs=(), nboot=a.nboot)
    out = {"ranker": R, "scenario": sclus.scenario(), "widths": W, "extras": {n: PC.extras(D, k) for n, k in kept.items()},
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"sval_{R}.json"), "w"), indent=1)
    w = W["inner 3 x 3, price 100"]
    print("validation", R, "| 9 combinations: prompt z0", round(w["prompt_z0"]["core"], 2), "b/c d0", round(w["bc_d0"]["core"], 2),
          "displaced d0", round(w["displaced_d0"]["core"], 1), flush=True)


def ranker_name(trial, size):
    return f"rkmx_{trial}_{size}_n50c"


def pick(a):
    rows = {}
    for t in TRIALS:
        f = os.path.join(EV, f"sval_{ranker_name(t, a.size)}.json")
        if os.path.exists(f):
            w = json.load(open(f))["widths"]["inner 3 x 3, price 100"]
            rows[t] = (w["prompt_z0"]["core"], w["bc_d0"]["core"])
    med = float(np.median([v[0] for v in rows.values()]))
    elig = {t: v for t, v in rows.items() if abs(v[0] - med) <= 5.0}
    best = min(elig, key=lambda t: (elig[t][0], elig[t][1]))
    out = {"size": a.size, "trials": {t: {"prompt_z0_core_3x3_val": v[0], "bc_d0_core_3x3_val": v[1], "failed": t not in elig} for t, v in rows.items()},
           "kept": best, "kept_ranker": ranker_name(best, a.size), "rule": "smallest validation prompt z0 core (outer top, inner top, second or skip), tie: b/c d0; failed: > 5 um from the median",
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    json.dump(out, open(os.path.join(EV, f"spick_{a.size}.json"), "w"), indent=1)
    print("kept", out["kept_ranker"], json.dumps(out["trials"]), flush=True)


def test(a):
    P = json.load(open(os.path.join(EV, f"spick_{a.size}.json")))
    R = P["kept_ranker"]
    D, cands, n1 = load_comb(R, "test")
    kept = lines(cands)
    rows = PC.rows_for(D, n1)
    ex = {lab: {n: PC.extras(PC.part(D, sl), PC.kept_part(k, sl)) for n, k in kept.items()} for lab, sl in rows.items()}
    np.savez_compressed(os.path.join(EV, f"stest_{a.size}.npz"), ids=D["ids"], sample=D["sample"], n1=n1,
                        **{("p100" if n.startswith("inner") else "top"): D["ot"] + k[1] for n, k in kept.items()},
                        **{("p100" if n.startswith("inner") else "top") + "_k": k[0] for n, k in kept.items()})
    json.dump({"kept_ranker": R, "scenario": sclus.scenario(), "extras": ex, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")},
              open(os.path.join(EV, f"stest_{a.size}.json"), "w"), indent=1)
    print("test estimates stored", R, flush=True)


def scen_dir(q, ang):
    return os.path.join(ROOT, f"BRGBL_AAAA_{ang}_{q}")


def compare(a):
    """Every scenario's kept trial on the test sets, paired with (both angles, notruncfloat) of the same ranker and form."""
    ref = scen_dir("notruncfloat", "both-angles")
    R0 = np.load(os.path.join(ref, "eval", f"stest_{a.size}.npz"))
    kr = json.load(open(os.path.join(ref, "eval", f"spick_{a.size}.json")))["kept_ranker"]
    Z = dict(np.load(os.path.join(ref, "eval", f"scomb_{kr}_test.npz")))
    D = {k: Z[k] for k in ("ot", "truth", "ids", "sample", "refit")}
    n1 = int(Z["n1"])
    del Z
    res = {}
    for form in ("p100", "top"):
        est, refname = {"seedlessRefit": D["refit"]}, None
        for q in sclus.QUANTS:
            for ang in sclus.ANGLES:
                f = os.path.join(scen_dir(q, ang), "eval", f"stest_{a.size}.npz")
                if not os.path.exists(f):
                    continue
                S = np.load(f)
                assert np.array_equal(S["ids"], R0["ids"]) and np.array_equal(S["sample"], R0["sample"]), ("tracks differ", q, ang)
                nm = f"{ang} | {q}"
                est[nm] = S[form]
                if (q, ang) == ("notruncfloat", "both-angles"):
                    refname = nm
        res[form] = {lab: PC.evaluate(PC.part(D, sl), {n: e[sl] for n, e in est.items()}, refs=(refname,), nboot=a.nboot)
                     for lab, sl in PC.rows_for(D, n1).items()}
    json.dump({"size": a.size, "results": res, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")},
              open(os.path.join(ROOT, f"compare_AAAA_{a.size}_BRGBL.json"), "w"), indent=1)
    print("compare written", a.size, flush=True)


def check(a):
    """Equality of this folder's tables, candidates, one-stage selections, step 1 and choices with the stored reported
    chain (folder `against`, ranker name there `against_ranker`)."""
    R, R0, A = a.ranker, a.against_ranker, a.against
    out = {}
    for sample, f in (("ttbar", 1), ("ttbar", 9), ("htt", 5)):
        T0, T1 = np.load(os.path.join(A, "tables", f"{sample}_f{f:02d}.npz")), np.load(drb.table_path(sample, f))
        out[f"table {sample}{f}"] = {k: bool(np.array_equal(np.nan_to_num(T0[k], nan=-7), np.nan_to_num(T1[k], nan=-7)))
                                     for k in ("ot", "cross", "nwin", "has_own", "refit_sel", "truth", "refit", "ids")}
        C0, C1 = np.load(os.path.join(A, "tables", f"cand_{sample}_f{f:02d}.npz")), np.load(os.path.join(drb.OUT, "tables", f"cand_{sample}_f{f:02d}.npz"))
        out[f"cand {sample}{f}"] = {k: bool(np.array_equal(C0[k], C1[k])) for k in C0.files}
        S0, S1 = np.load(os.path.join(A, "eval", f"sel_{R0}_{sample}_f{f:02d}.npz")), np.load(os.path.join(EV, f"sel_{R}_{sample}_f{f:02d}.npz"))
        out[f"sel {sample}{f}"] = {k: bool(np.array_equal(np.nan_to_num(S0[k], nan=-7), np.nan_to_num(S1[k], nan=-7))) for k in S0.files}
        P0, P1 = np.load(os.path.join(A, "eval", f"step1_{R0}_g_{sample}_f{f:02d}.npz")), np.load(os.path.join(EV, f"step1_{R}_g_{sample}_f{f:02d}.npz"))
        out[f"step1 {sample}{f} max abs diff"] = float(np.abs(P0["par"] - P1["par"]).max())
    for role in ("test", "test_htt"):
        mine = os.path.join(EV, f"pcond_choice_{R}_g_slots8-4-8-4_{role}.npz")
        for ref in (f"partb_choice_{R0}_g_slots8-4-8-4{'' if role == 'test' else '_' + role}.npz", f"pcond_choice_{R0}_g_slots8-4-8-4_{role}.npz"):
            if os.path.exists(mine) and os.path.exists(os.path.join(A, "eval", ref)):
                Zm, Zr = np.load(mine), np.load(os.path.join(A, "eval", ref))
                out[f"choice {role} vs {ref}"] = {k: bool(np.array_equal(np.nan_to_num(Zm[k], nan=-7), np.nan_to_num(Zr[k], nan=-7))) for k in Zr.files if k != "ids"}
                break
    flat = [v for x in out.values() for v in (x.values() if isinstance(x, dict) else [x == 0.0])]
    out["all_equal"] = bool(all(flat))
    json.dump(out, open(os.path.join(EV, f"scheck_{R}.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
    if not out["all_equal"]:
        raise SystemExit("the reference does not reproduce the reported chain")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["choice", "combos", "val", "pick", "test", "compare", "check"])
    ap.add_argument("--ranker", default="")
    ap.add_argument("--on", default="val")
    ap.add_argument("--set", default="val")
    ap.add_argument("--size", default="d3")
    ap.add_argument("--nboot", type=int, default=200)
    ap.add_argument("--against", default="/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt")
    ap.add_argument("--against-ranker", dest="against_ranker", default="")
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx", "run with DRB_SPLIT=mixed"
    disk_guard()
    if a.cmd == "choice":
        return PC.choice(a)
    {"combos": combos, "val": val, "pick": pick, "test": test, "compare": compare, "check": check}[a.cmd](a)


if __name__ == "__main__":
    main()
