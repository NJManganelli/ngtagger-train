"""Select the kept trial per surface on the validation file, then evaluate on the test files exactly as the tree
study does: own-cluster rates per surface and |eta| benchmark, and the downstream chain (top choice, inner 2 x 2,
inner 3 x 3 at price 100) with paired event-bootstrap errors against the 3 x 20 and 4 x 50 forests.

  python -B select_eval.py --window t4x50 [--sizes ...] [--bits ...] [--boot 200] [--out <name>]
  python -B select_eval.py --full --sizes ... --bits ...   (full network chain: step 2 on each configuration's own window)
Selection rule (pre-declared): per surface network and bit width, the trial with the highest validation top-1 rate;
a trial is discarded if its validation loss is not finite or its rate is more than 1 point below its siblings' median.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import snr
import chain
from snr import drb

HF, PR, DI = chain.HF, chain.PR, chain.DI
SIZES = ["28", "56", "102", "198", "394"]
BITS = ["float", "w8a8i12", "w6a6i12", "w8a8i8", "w6a6i6"]


VARIANT = {"v": "surface"}                                         # "surface" (one network per surface) or "shared"


def tagname(step, window, group):
    return f"step{step}_{VARIANT['v']}" + ("" if step == 1 else f"_{window}") + f"_{group}"


def shared_group(step):
    return "+".join(snr.SN[s] for s in (snr.OUTER if step == 1 else snr.INNER))


def pick(step, window, size, bits, seeds=(0, 1, 2)):
    if VARIANT["v"] == "shared":
        return pick_shared(step, window, size, bits, seeds)
    out, info = {}, {}
    for si in (snr.OUTER if step == 1 else snr.INNER):
        g = snr.SN[si]
        vals = {}
        for seed in seeds:
            f = snr.cpath("eval", f"train_{tagname(step, window, g)}_s{size}_seed{seed}.json")
            if not os.path.exists(f):
                continue
            c = json.load(open(f))["configs"][f"{g}|{size}|{seed}|{bits}"]
            vals[seed] = (c["val_top1"][g], c["val_loss"])
        med = float(np.median([v[0] for v in vals.values()]))
        kept = [s for s, v in vals.items() if np.isfinite(v[1]) and v[0] >= med - 0.01]
        best = max(kept, key=lambda s: (vals[s][0], -vals[s][1]))
        out[g] = best
        info[g] = {"val_top1": {str(s): v[0] for s, v in vals.items()}, "kept": kept, "discarded": [s for s in vals if s not in kept],
                   "best": best, "val_spread": float(max(vals[s][0] for s in kept) - min(vals[s][0] for s in kept))}
    return out, info


def pick_shared(step, window, size, bits, seeds):
    """One network for the step's four surfaces: the trial with the highest crossing-weighted mean validation top-1."""
    g = shared_group(step)
    vals = {}
    for seed in seeds:
        f = snr.cpath("eval", f"train_{tagname(step, window, g)}_s{size}_seed{seed}.json")
        if not os.path.exists(f):
            continue
        L = json.load(open(f))
        c = L["configs"][f"{g}|{size}|{seed}|{bits}"]
        Tv = snr.track_info("val")
        w = {s: Tv["base"][:, si].sum() for si, s in ((si, snr.SN[si]) for si in (snr.OUTER if step == 1 else snr.INNER))}
        vals[seed] = (sum(c["val_top1"][s] * w[s] for s in w) / sum(w.values()), c["val_loss"])
    med = float(np.median([v[0] for v in vals.values()]))
    kept = [s for s, v in vals.items() if np.isfinite(v[1]) and v[0] >= med - 0.01]
    best = max(kept, key=lambda s: (vals[s][0], -vals[s][1]))
    info = {"val_top1_weighted": {str(s): v[0] for s, v in vals.items()}, "kept": kept, "best": best,
            "val_spread": float(max(vals[s][0] for s in kept) - min(vals[s][0] for s in kept))}
    surf = snr.OUTER if step == 1 else snr.INNER
    return {snr.SN[si]: best for si in surf}, {snr.SN[si]: info for si in surf}


def rows_of(step, window, role):
    f = f"step1_{role}_eval.npz" if step == 1 else f"step2_{role}_eval_{window}.npz"
    z = np.load(snr.cpath("cache", f))
    return {k: z[k] for k in ("trk", "sidx", "rank", "y", "fitin")} | {"n_tracks": int(z["n_tracks"])}


def scores(step, window, size, bits, picks, rows, role, seed_all=None):
    full = np.full(len(rows["y"]), -np.inf)
    if VARIANT["v"] == "shared":
        g = shared_group(step)
        seed = picks[snr.SN[(snr.OUTER if step == 1 else snr.INNER)[0]]] if seed_all is None else seed_all
        z = np.load(snr.cpath("eval", f"scores_{tagname(step, window, g)}_s{size}_seed{seed}.npz"))
        full[np.isin(rows["sidx"], snr.OUTER if step == 1 else snr.INNER)] = z[f"{g}|{size}|{seed}|{bits}|{role}"]
        return full
    for si in (snr.OUTER if step == 1 else snr.INNER):
        g = snr.SN[si]
        seed = picks[g] if seed_all is None else seed_all
        z = np.load(snr.cpath("eval", f"scores_{tagname(step, window, g)}_s{size}_seed{seed}.npz"))
        full[rows["sidx"] == si] = z[f"{g}|{size}|{seed}|{bits}|{role}"]
    return full


def choices(rows, sc, surfaces, A=None):
    n = rows["n_tracks"]
    i1, i2, s1, s2 = snr.top2(rows, sc, n)
    sg = lambda x: 1 / (1 + np.exp(-x.astype(np.float64)))          # noqa: E731  (logit -> probability)
    return snr.choice_arrays(rows, i1, i2, sg(s1), sg(s2), n, surfaces, A)


def empty_share(T, A, surfaces):
    """Share of crossings of matched tracks with at least one filled slot whose top score is below the threshold."""
    m = T["matched"][:, None] & np.isfinite(A["s1"])
    k = m[:, surfaces]
    return float((A["s1"][:, surfaces][k] < snr.THR).mean())


def draws_of(D, nboot):
    """The event-bootstrap draws of fitc.evaluate (same keys, same seed 7)."""
    ev = (D["sample"] * 10 ** 6 + D["ids"][:, 0] * 1000 + D["ids"][:, 1]).astype(int)
    uev, inv = np.unique(ev, return_inverse=True)
    oix = np.argsort(inv, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(7)
    return [np.concatenate([oix[bounds[e]:bounds[e + 1]] for e in rng.integers(0, len(uev), len(uev))]) for _ in range(nboot)]


def boot_widths(D, est, draws):
    """Core (half 16-84 %) and 95 % (half 2.5-97.5 %) widths of b/c-daughter d0, prompt z0, displaced d0, with the
    bootstrap replicas (for paired differences)."""
    from check_slots import classes
    cls = classes(D["truth"])
    names = list(est)
    out = {}
    for lab, cname, j in (("bc_d0", HF, 0), ("prompt_z0", PR, 1), ("displaced_d0", DI, 0)):
        m = cls[cname]
        R = (np.column_stack([est[n][:, j] for n in names]) - D["truth"][:, 2 + j][:, None]) * 1e4
        Q = np.quantile(R[m], (0.16, 0.84, 0.025, 0.975), axis=0)
        core, w95 = (Q[1] - Q[0]) / 2, (Q[3] - Q[2]) / 2
        B = np.array([np.quantile(R[d][m[d]], (0.16, 0.84), axis=0) for d in draws])
        Bc = (B[:, 1] - B[:, 0]) / 2
        out[lab] = {"names": names, "core": core, "w95": w95, "boot": Bc}
    return out


def rate_boot(T, O_a, O_b, si, lo, hi, draws_tr):
    m = T["base"][:, si] & (T["aeta"] >= lo) & (T["aeta"] < hi)
    d = (O_a[:, si].astype(float) - O_b[:, si].astype(float))
    vals = [d[x][m[x]].mean() for x in draws_tr]
    return float(d[m].mean()), float(np.std(vals))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--window", default="t4x50")
    ap.add_argument("--sizes", nargs="+", default=SIZES)
    ap.add_argument("--bits", nargs="+", default=BITS)
    ap.add_argument("--boot", type=int, default=200)
    ap.add_argument("--out", default="")
    ap.add_argument("--variant", default="surface", choices=["surface", "shared"])
    ap.add_argument("--full", action="store_true", help="full network chain: step 2 on each configuration's own window")
    ap.add_argument("--outer-trees", action="store_true", help="step-2 networks only, behind the 4 x 50 forests' step 1")
    a = ap.parse_args()
    VARIANT["v"] = a.variant
    snr.disk_guard()
    t0 = time.time()
    Tv, Tt = snr.track_info("val"), snr.track_info("test")
    r1v, r1t = rows_of(1, None, "val"), rows_of(1, None, "test")
    res = {"window": "full network chain" if a.full else a.window, "configs": {}, "trees": {}}
    # trees: rates, empty shares (validation), choice arrays
    TA = {}
    for key, r in snr.TREE_RANKER.items():
        Av, At = chain.tree_choice(r + "c", "val"), chain.tree_choice(r + "c", "test")
        TA[key] = At
        res["trees"][key] = {"rates": snr.rate_table(Tt, At["O"], At["O"] | At["2O"], range(8)),
                             "val_empty_share_step1": empty_share(Tv, Av, snr.OUTER),
                             "val_empty_share_step2": empty_share(Tv, Av, snr.INNER)}
    # downstream chain: tables, test tracks, the trees' lines (memory: each configuration's lines are formed right
    # after its choices, and only its own-cluster flags are kept)
    Tb = chain.load_tables()
    D = chain.load_D("test")
    est = {"seedlessRefit": D["refit"][:, :5].copy()}
    tcache = snr.cpath("eval", "tree_lines_test.npz")
    if os.path.exists(tcache):                      # the trees' lines are deterministic: computed once, then read
        z = np.load(tcache)
        tl = json.load(open(snr.cpath("eval", "tree_lines_test_rates.json")))
        for k in z.files:
            est[k] = z[k]
        for key in TA:
            res["trees"][key]["lines"] = tl[key]
    else:
        tl = {}
        for key, At in TA.items():
            D = chain.attach(D, At, "B")
            for nm, (e, rt) in chain.lines(Tb, D, "B").items():
                est[f"{key} trees|{nm}"] = e
                res["trees"][key].setdefault("lines", {})[nm] = {"rates": rt}
            tl[key] = res["trees"][key]["lines"]
        np.savez(tcache, **{k: v for k, v in est.items() if "trees|" in k})
        json.dump(tl, open(snr.cpath("eval", "tree_lines_test_rates.json"), "w"), indent=1, default=float)
    TA = {k: {"O": v["O"], "U": v["U"], "s1": v["s1"]} for k, v in TA.items()}
    Tv4 = chain.tree_choice("rk_out_d4_n50c", "val") if a.outer_trees else None
    T4full = chain.tree_choice("rk_out_d4_n50c") if a.outer_trees else None
    NA = {}
    for size in a.sizes:
        for bits in a.bits:
            ck = f"{size}|{bits}"
            window = f"net{size}_{bits}" if a.full else a.window
            r2v, r2t = rows_of(2, window, "val"), rows_of(2, window, "test")
            p1, i1 = pick(1, None, size, bits)
            p2, i2 = pick(2, window, size, bits)
            Av = choices(r2v, scores(2, window, size, bits, p2, r2v, "val"), snr.INNER,
                         choices(r1v, scores(1, None, size, bits, p1, r1v, "val"), snr.OUTER))
            At = choices(r2t, scores(2, window, size, bits, p2, r2t, "test"), snr.INNER,
                         choices(r1t, scores(1, None, size, bits, p1, r1t, "test"), snr.OUTER))
            step1_net_rates = snr.rate_table(Tt, At["O"], At["O"] | At["2O"], snr.OUTER)
            if a.outer_trees:   # step 2 only: the 4 x 50 forests' own step 1 on the outer surfaces (consistent window)
                for X_, T_ in ((At, T4full), (Av, Tv4)):
                    for k in X_:
                        X_[k][:, snr.OUTER] = T_[k][:, snr.OUTER]
            NA[ck] = {"O": At["O"]}
            if a.full:          # the full chain's step 1 (numpy forward of the exported integers) = this selection's
                ref = np.concatenate([np.load(os.path.join(snr.OUT, "chain", f"choice1_{window}_{s_}_f{f_:02d}.npz"))["U"]
                                      for s_, f_ in snr.ROLES["test"]])
                same = (np.isnan(ref) & np.isnan(At["U"])) | (ref == At["U"])
                res.setdefault("full_chain_step1_identical", {})[ck] = float(same[:, snr.OUTER].mean())
            # test-file spread over the seeds, per surface (each seed's own network on that surface)
            spread = {}
            for step, rows, surf, win in ((1, r1t, snr.OUTER, None), (2, r2t, snr.INNER, window)):
                for si in surf:
                    g = snr.SN[si]
                    kept = (i1 if step == 1 else i2)[g]["kept"]
                    vals = {}
                    for seed in kept:
                        A_ = choices(rows, scores(step, win, size, bits, None, rows, "test", seed_all=seed), surf)
                        m = Tt["base"][:, si]
                        vals[str(seed)] = float(A_["O"][m, si].mean())
                    spread[g] = {"test_top1_by_seed": vals, "test_spread": float(max(vals.values()) - min(vals.values()))}
            # outer choice agreement with the 4 x 50 forests (bounds what the 4 x 50 window means for this network)
            T4 = TA["4x50"]
            u1 = np.isfinite(At["U"][:, snr.OUTER]) & (At["s1"][:, snr.OUTER] >= snr.THR)
            u4 = np.isfinite(T4["U"][:, snr.OUTER]) & (T4["s1"][:, snr.OUTER] >= snr.THR)
            same = (u1 == u4) & (~u1 | (At["U"][:, snr.OUTER] == T4["U"][:, snr.OUTER]))
            res["configs"][ck] = {"step1_network_rates": step1_net_rates, "picks_step1": p1, "picks_step2": p2, "trials_step1": i1, "trials_step2": i2, "seed_spread": spread,
                                  "rates": snr.rate_table(Tt, At["O"], At["O"] | At["2O"], range(8)),
                                  "val_rates": snr.rate_table(Tv, Av["O"], Av["O"] | Av["2O"], range(8)),
                                  "val_empty_share_step1": empty_share(Tv, Av, snr.OUTER),
                                  "val_empty_share_step2": empty_share(Tv, Av, snr.INNER),
                                  "test_tracks_step1_input_same_as_4x50": float(same.all(1)[Tt["matched"]].mean())}
            D = chain.attach(D, At, "B")
            for nm, (e, rt) in chain.lines(Tb, D, "B").items():
                est[f"{ck}|{nm}"] = e.astype(np.float64)
                res["configs"][ck].setdefault("lines", {})[nm] = {"rates": rt}
            del At, Av, r2v, r2t
            print(time.strftime("%H:%M:%S"), ck, "IL1 test top-1", round(res["configs"][ck]["rates"]["IL1|all"]["top1"], 4),
                  "| picks", p1, p2, "| peak GB", round(__import__("resource").getrusage(0).ru_maxrss / 1e9, 3), flush=True)
    draws = draws_of(D, a.boot)
    W = boot_widths(D, est, draws)
    names = W["bc_d0"]["names"]
    ix = {n: i for i, n in enumerate(names)}

    def wid(n, ref=None):
        o = {}
        for lab, w in W.items():
            i = ix[n]
            o[lab] = {"core": float(w["core"][i]), "core_err": float(np.std(w["boot"][:, i])), "w95": float(w["w95"][i])}
            if ref is not None:
                k = ix[ref]
                o[lab]["minus_ref"] = float(w["core"][i] - w["core"][k])
                o[lab]["minus_ref_err"] = float(np.std(w["boot"][:, i] - w["boot"][:, k]))
        return o
    res["seedlessRefit"] = wid("seedlessRefit")
    for key in TA:
        for nm in res["trees"][key]["lines"]:
            res["trees"][key]["lines"][nm]["widths"] = wid(f"{key} trees|{nm}")
    # rate differences with paired errors (IL1 by |eta|, other surfaces all |eta|), against both forests
    trk_draws = draws
    for ck, At in NA.items():
        for nm in res["configs"][ck]["lines"]:
            res["configs"][ck]["lines"][nm]["widths"] = {key: wid(f"{ck}|{nm}", f"{key} trees|{nm}") for key in TA}
        rd = {}
        for key, TAk in TA.items():
            dd = {}
            for si in range(8):
                for ename, lo, hi in [("all", 0, 99)] + (drb.ETA_BENCH if si == 0 else []):
                    if f"{snr.SN[si]}|{ename}" in res["trees"][key]["rates"]:
                        dd[f"{snr.SN[si]}|{ename}"] = rate_boot(Tt, At["O"], TAk["O"], si, lo, hi, trk_draws)
            rd[key] = dd
        res["configs"][ck]["rate_minus_trees"] = rd
    res["seconds"] = round(time.time() - t0, 1)
    out = a.out or (("select_eval_full" if a.full else f"select_eval_{a.window}") + ("_outer4x50" if a.outer_trees else "")
                    + ("_shared" if a.variant == "shared" else ""))
    json.dump(res, open(snr.cpath("eval", out + ".json"), "w"), indent=1, default=float)
    for key in TA:
        w = res["trees"][key]["lines"]
        print(key, {nm: {lab: round(v["core"], 1) for lab, v in x["widths"].items()} for nm, x in w.items()})
    for ck in NA:
        w = res["configs"][ck]["lines"]
        print(ck, {nm: {lab: (round(v["core"], 1), round(v["minus_ref"], 1), round(v["minus_ref_err"], 1))
                        for lab, v in x["widths"]["4x50"].items()} for nm, x in w.items() if nm != "inner 2 x 2"})
    print("seconds", res["seconds"], flush=True)


if __name__ == "__main__":
    main()
