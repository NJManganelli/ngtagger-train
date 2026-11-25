"""Binned pass/fail checks of the stage A proof of concept, against the criteria fixed in poc_stage_a.py:
widths of the 5 residuals, median sigma(z0), sigma(d0), and the 68 % width of the pulls, per (pT x |eta|) bin and per
production-radius bin: |gen/real - 1| <= max(5 %, 2 sd); efficiency per bin: |gen - real| <= max(0.02, 2 sd).
Generated = full chain (sampled mask). sd from a bootstrap of both samples.

usage: python checks_poc.py <run folder under out/> <sample>
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
run, sample = sys.argv[1], sys.argv[2]
E = np.load(os.path.join(HERE, "out", run, f"eval_{sample}.npz"))
rng = np.random.default_rng(5)
tr, tg = E["t_real"], E["t_gen"]
pt, ae, rp = E["pt"], E["aeta"], E["rprod"]
sr, sg = np.exp(tr[:, 5:7]), np.exp(tg[:, 5:7])
Q = {"rinv_rel": (tr[:, 0], tg[:, 0], "w"), "phi0": (tr[:, 1], tg[:, 1], "w"), "tanL": (tr[:, 2], tg[:, 2], "w"),
     "z0": (tr[:, 3], tg[:, 3], "w"), "d0": (tr[:, 4], tg[:, 4], "w"),
     "sigma_z0": (sr[:, 0], sg[:, 0], "m"), "sigma_d0": (sr[:, 1], sg[:, 1], "m"),
     "pull_z0": (tr[:, 3] / sr[:, 0], tg[:, 3] / sg[:, 0], "w"), "pull_d0": (tr[:, 4] / sr[:, 1], tg[:, 4] / sg[:, 1], "w")}
F = {"w": lambda x: np.quantile(np.abs(x), 0.68), "m": np.median}
bins = []
for plo, phi in ((2, 5), (5, 1e9)):
    for elo, ehi in ((0, 1.1), (1.1, 1.8), (1.8, 2.4)):
        bins.append((f"pT {plo}-{phi if phi < 1e9 else 'inf'}, |eta| {elo}-{ehi}",
                     (pt >= plo) & (pt < phi) & (ae >= elo) & (ae < ehi)))
for rlo, rhi in ((1, 5), (5, 40)):
    bins.append((f"production radius {rlo}-{rhi} cm", (rp >= rlo) & (rp < rhi)))
out, n_fail, n_tot = [], 0, 0
for name, b in bins:
    row = {"bin": name, "n": int(b.sum())}
    for q, (r, g, kind) in Q.items():
        f = F[kind]
        rr, gg = r[b], g[b]
        ratio = f(gg) / f(rr)
        bs = [f(gg[rng.integers(0, len(gg), len(gg))]) / f(rr[rng.integers(0, len(rr), len(rr))]) for _ in range(100)]
        sd = float(np.std(bs))
        ok = abs(ratio - 1) <= max(0.05, 2 * sd)
        n_fail += not ok
        n_tot += 1
        row[q] = {"ratio": round(float(ratio), 3), "sd": round(sd, 3), "pass": bool(ok)}
    out.append(row)
# efficiency bins
er, ep = E["e_real"].astype(float), E["e_p"]
eff_rows, e_fail, e_tot = [], 0, 0
for var, vals, edges, cut in (("pT", E["e_pt"], [1.5, 1.8, 2.0, 2.2, 2.5, 3, 4, 6, 10, 30, 1e9], None),
                              ("|eta|", E["e_aeta"], [0, 0.4, 0.8, 1.1, 1.4, 1.8, 2.1, 2.5], 2),
                              ("production radius", E["e_r"], [0, 0.05, 0.5, 2, 5, 10, 20, 40, 1e9], 2),
                              ("density in z", E["e_envdz"], [0, 1, 2, 4, 8, 16, 1e9], 2)):
    for lo, hi in zip(edges[:-1], edges[1:]):
        b = (vals >= lo) & (vals < hi)
        if cut is not None:
            b &= E["e_pt"] > cut
        if b.sum() < 20:
            continue
        r_, g_ = er[b].mean(), ep[b].mean()
        sd = np.sqrt(r_ * (1 - r_) / b.sum() + np.mean(ep[b] * (1 - ep[b])) / b.sum())
        ok = abs(g_ - r_) <= max(0.02, 2 * sd)
        e_fail += not ok
        e_tot += 1
        eff_rows.append({"var": var, "lo": lo, "hi": hi, "n": int(b.sum()), "real": round(float(r_), 4),
                         "gen": round(float(g_), 4), "sd": round(float(sd), 4), "pass": bool(ok)})
res = {"run": run, "sample": sample, "width_checks_failed": n_fail, "width_checks_total": n_tot,
       "efficiency_checks_failed": e_fail, "efficiency_checks_total": e_tot, "bins": out, "efficiency": eff_rows}
json.dump(res, open(os.path.join(HERE, "out", run, f"checks_{sample}.json"), "w"), indent=1)
print(f"{run} {sample}: width/error/pull checks failed {n_fail} of {n_tot}; efficiency checks failed {e_fail} of {e_tot}")
for row in out:
    bad = {q: v for q, v in row.items() if isinstance(v, dict) and not v["pass"]}
    if bad:
        print("  ", row["bin"], row["n"], bad)
for r in eff_rows:
    if not r["pass"]:
        print("   efficiency", r)
