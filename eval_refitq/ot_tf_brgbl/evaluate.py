"""Metrics against the hybrid on the same events, with paired event-bootstrap errors (PLAN.md section 7).

  python -B evaluate.py <group> [ntrees ...]     group: test | test_htt | val
Reads out/final_<sample>_fNN.npz of the group's files; writes out/eval_<group>.json and prints markdown tables.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import otcommon as C
import geom as G

PT_BINS = [2, 3, 5, 10, 20, 50, 1e9]
ETA_BINS = [0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4]
NBOOT = 200
PAR = ["rinv", "phi0", "tanl", "z0"]
# phase 2 (coordinator, 23:00): emulated hybrid references from hyb4.py, OTF_EMU_REFS="hyb4" (the 4-parameter
# Kalman filter, the production default: the headline reference) or "hyb5" (the 5-parameter port, closure);
# "hyb" stays the nano's L1TTrack (5-parameter fit, canon_v5 posture)
EMU = [x for x in os.environ.get("OTF_EMU_REFS", "").split(",") if x]
REFS = ["hyb"] + EMU


def load_group(group, nts):
    D = {"ev_off": 0}
    recs = {f"n{nt}": [] for nt in nts}
    recs["hyb"] = []
    P = []
    nev_tot = 0
    for sample, f in C.ROLES[group]:
        d = {}
        for nt in nts:
            dd = dict(np.load(os.path.join(C.OUT, f"{C.FINAL}_n{nt}_{sample}_f{f:02d}.npz"), allow_pickle=True))
            d.update(dd)
        nev = int(d["nev"][0])
        # particles (prompt)
        pk = d["p_key"]
        P.append({"ev": d["p_ev"].astype(np.int64) + nev_tot, "idx": (pk & 0xffffffff).astype(np.int64),
                  "pt": d["p_pt"], "eta": d["p_eta"], "phi0": d["p_phi0"], "z0": d["p_z0"], "q": d["p_charge"],
                  "prompt": d["p_prompt"], "prompt_nostub": d["p_prompt_nostub"]})
        for nt in nts:
            k = f"n{nt}"
            recs[k].append({"ev": d[f"{k}_ev"].astype(np.int64) + nev_tot, "tp": d[f"{k}_tp"], "par": d[f"{k}_params"],
                            "nstub": d[f"{k}_nstub"], "chi": d[f"{k}_chi2ndf"]})
        recs["hyb"].append({"ev": d["h_ev"].astype(np.int64) + nev_tot, "tp": d["h_tp"], "par": d["h_params"],
                            "nstub": np.zeros(len(d["h_ev"])), "chi": np.zeros(len(d["h_ev"]))})
        for name in EMU:
            h4 = np.load(os.path.join(C.OUT, f"{name}_{sample}_f{f:02d}.npz"))
            assert int(h4["nev"][0]) == nev
            recs.setdefault(name, []).append({"ev": h4["ev"].astype(np.int64) + nev_tot, "tp": h4["tp"].astype(np.int64),
                                              "par": h4["par"].astype(float), "nstub": h4["nstub"].astype(float),
                                              "chi": np.zeros(len(h4["ev"]))})
        nev_tot += nev
    cat = lambda L: {k: np.concatenate([x[k] for x in L]) for k in L[0]}
    return cat(P), {k: cat(v) for k, v in recs.items()}, nev_tot


def best_match(R, pkey):
    """Per particle key: index of its matched track (most stubs, then lowest chi2/ndf, then first)."""
    ok = R["tp"] >= 0
    key = (R["ev"][ok] << 32) | R["tp"][ok]
    idx = np.flatnonzero(ok)
    o = np.lexsort((R["chi"][idx], -R["nstub"][idx], key))
    key, idx = key[o], idx[o]
    first = np.r_[True, key[1:] != key[:-1]]
    key, idx = key[first], idx[first]
    j = np.searchsorted(key, pkey)
    j = np.minimum(j, len(key) - 1)
    hit = key[j] == pkey
    return np.where(hit, idx[j], -1)


def residuals(R, P, sel, ti, rinv_sign):
    par = R["par"][ti]
    tru = np.column_stack([rinv_sign * P["q"][sel] * G.C_B / P["pt"][sel], P["phi0"][sel], np.sinh(P["eta"][sel]),
                           P["z0"][sel]])
    res = par - tru
    res[:, 1] = G.wrap(res[:, 1])
    return res


def summarize(P, R, nev, evsel, rinv_sign):
    """Metrics on the events in evsel (bootstrap: an event multiplicity array)."""
    w_ev = evsel
    pm = P["prompt"]
    pkey = (P["ev"] << 32) | P["idx"]
    bm = best_match(R, pkey)
    w = w_ev[P["ev"]]
    found = bm >= 0
    out = {"eff": float(np.sum(w * (found & pm)) / max(np.sum(w * pm), 1)),
           "eff_nostub_rule": float(np.sum(w * (found & P["prompt_nostub"])) / max(np.sum(w * P["prompt_nostub"]), 1))}
    wt = w_ev[R["ev"]]
    out["fakes_per_event"] = float(np.sum(wt * (R["tp"] < 0)) / max(np.sum(w_ev), 1))
    ok = R["tp"] >= 0
    key = (R["ev"][ok] << 32) | R["tp"][ok]
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    out["dups_per_event"] = float(np.sum(wt[ok] * (cnt[inv] - 1) / cnt[inv]) / max(np.sum(w_ev), 1))
    out["tracks_per_event"] = float(np.sum(wt) / max(np.sum(w_ev), 1))
    # efficiency in bins
    for name, var, bins in (("pt", P["pt"], PT_BINS), ("abseta", np.abs(P["eta"]), ETA_BINS)):
        e = []
        for lo, hi in zip(bins[:-1], bins[1:]):
            m = pm & (var >= lo) & (var < hi)
            e.append(float(np.sum(w * (found & m)) / max(np.sum(w * m), 1)))
        out[f"eff_vs_{name}"] = e
    return out, bm


def weighted_widths(x, w):
    """Core (half 16-84 %) and 95 % (half 2.5-97.5 %) widths with integer event weights (bootstrap)."""
    if len(x) < 40:
        return np.nan, np.nan
    xs = np.repeat(x, w.astype(np.int64))
    if len(xs) < 40:
        return np.nan, np.nan
    q = np.quantile(xs, [0.025, 0.16, 0.84, 0.975])
    return (q[2] - q[1]) / 2, (q[3] - q[0]) / 2


def main():
    group = sys.argv[1]
    nts = [int(x) for x in sys.argv[2:]] or [50, 20]
    P, R, nev = load_group(group, nts)
    rinv_sign = 1.0
    # the hybrid's 1/R sign convention against the particle charge
    keys = list(R)
    rng = np.random.default_rng(11)
    pkey = (P["ev"] << 32) | P["idx"]
    res = {"events": nev}
    base = {}
    BM = {}
    for k in keys:
        s, bm = summarize(P, R[k], nev, np.ones(nev), rinv_sign)
        base[k] = s
        BM[k] = bm
    # sign convention for each chain's 1/R (sign of the median of 1/R x charge on matched prompt particles)
    sgn = {}
    for k in keys:
        m = (BM[k] >= 0) & P["prompt"]
        sgn[k] = float(np.sign(np.median(R[k]["par"][BM[k][m], 0] * P["q"][m])))
    # resolutions: (a) each chain on its own found prompt particles; (b) on particles both chains find (paired)
    both = P["prompt"].copy()
    for k in keys:
        both &= BM[k] >= 0
    def widths(k, sel, w_ev):
        r = residuals(R[k], P, sel, BM[k][sel], sgn[k])
        w = w_ev[P["ev"][sel]]
        return [weighted_widths(r[:, i], w) for i in range(4)]
    for k in keys:
        own = P["prompt"] & (BM[k] >= 0)
        base[k]["res_own"] = widths(k, own, np.ones(nev))
        base[k]["res_both"] = widths(k, both, np.ones(nev))
    # bootstrap over events
    boot = {k: [] for k in keys}
    for b in range(NBOOT):
        w_ev = np.bincount(rng.integers(0, nev, nev), minlength=nev).astype(float)
        for k in keys:
            s, _ = summarize(P, R[k], nev, w_ev, rinv_sign)
            s["res_both"] = widths(k, both, w_ev)
            boot[k].append(s)
    def err(k, f):
        return float(np.std([f(s) for s in boot[k]]))
    def derr(k, f, ref="hyb"):
        return float(np.std([f(a) - f(b) for a, b in zip(boot[k], boot[ref])]))
    table = {}
    # "_minus_hybrid": against the nano's L1TTrack (5-parameter fit); "_minus_hyb4": against the emulated
    # 4-parameter hybrid (the headline reference when present)
    sfx = {"hyb": "_minus_hybrid", **{name: "_minus_" + name for name in EMU}}
    for k in keys:
        t = {}
        for m in ("eff", "eff_nostub_rule", "fakes_per_event", "dups_per_event", "tracks_per_event"):
            t[m] = [base[k][m], err(k, lambda s: s[m])]
            for ref in REFS:
                if k != ref and not (k == "hyb" and ref in EMU):
                    t[m + sfx[ref]] = [base[k][m] - base[ref][m], derr(k, lambda s: s[m], ref)]
        for i, pn in enumerate(PAR):
            for j, wn in enumerate(("core", "w95")):
                t[f"{pn}_{wn}_both"] = [base[k]["res_both"][i][j], err(k, lambda s: s["res_both"][i][j])]
                for ref in REFS:
                    if k != ref and not (k == "hyb" and ref in EMU):
                        t[f"{pn}_{wn}_both{sfx[ref]}"] = [base[k]["res_both"][i][j] - base[ref]["res_both"][i][j],
                                                          derr(k, lambda s: s["res_both"][i][j], ref)]
                t[f"{pn}_{wn}_own"] = base[k]["res_own"][i][j]
        t["eff_vs_pt"] = base[k]["eff_vs_pt"]
        t["eff_vs_abseta"] = base[k]["eff_vs_abseta"]
        t["eff_vs_pt_err"] = [float(np.std([s["eff_vs_pt"][i] for s in boot[k]])) for i in range(len(PT_BINS) - 1)]
        t["eff_vs_abseta_err"] = [float(np.std([s["eff_vs_abseta"][i] for s in boot[k]]))
                                  for i in range(len(ETA_BINS) - 1)]
        table[k] = t
    res["table"] = table
    res["rinv_sign"] = sgn
    res["prompt_particles"] = int(P["prompt"].sum())
    res["found_by_all"] = int(both.sum())
    json.dump(res, open(os.path.join(C.OUT, f"eval{C.VAR}{C.T}{C.FINALTAG}{''.join('_' + x for x in EMU)}_{group}.json"), "w"), indent=1)
    print(json.dumps(res, indent=1)[:6000])


if __name__ == "__main__":
    main()
