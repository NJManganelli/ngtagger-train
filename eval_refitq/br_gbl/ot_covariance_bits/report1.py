"""Markdown tables for the write-up from info_<set>.json (the fit-free information; reads only this study's JSON).

  python -B report1.py --set val|test
"""
from __future__ import annotations

import argparse
import json
import os

OUT = "/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits"
PN = ["d0", "z0", "1/R", "phi0", "tanL"]
PNN = ["d0", "z0", "1/R", "φ0", "tan λ"]


def cell(o, j):
    return f"{o['dI_mbit'][j]:.1f} ± {o['dI_err'][j]:.1f}"


def tot(o):
    return f"{o['total']:.1f} ± {o['total_err']:.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    a = ap.parse_args()
    o = json.load(open(os.path.join(OUT, f"info_{a.set}.json")))
    F = o["families"]
    L = [f"Information figure ΔI in millibits per track (Student-t, ν = {', '.join(f'{PNN[j]} {o['nu'][p]:g}' for j, p in enumerate(PN))}), "
         f"{a.set} files, {o['tracks']} matched tracks; ± = event-bootstrap error.", ""]
    hdr = "| code | " + " | ".join(PNN) + " | total |"
    sep = "|---|" + "---|" * 6
    L += ["**Float references** (the smooth predicted-spread model; rms of log(predicted / bin scale) in brackets)", "", hdr, sep]
    for k in ("own", "all"):
        r = F["float"][k]
        L.append(f"| float, {'own term' if k == 'own' else 'all five terms'} | " + " | ".join(f"{cell(r, j)} ({r['rms_log_ratio'][j]:.2f})" for j in range(5)) + f" | {tot(r)} |")
    L.append("| float, better of the two per parameter | " + " | ".join(o["float per parameter (better of own / all)"]) + f" | {o['float total']:.1f} ± {o['float total err']:.1f} |")
    for fam in ("per term, global log scale", "per term, relative to the table bin"):
        L += ["", f"**{fam}: k bits on each term** (the total spends 5 k bits)", "", hdr.replace("code", "k"), sep]
        for k, r in F[fam].items():
            L.append(f"| {k} | " + " | ".join(cell(r, j) for j in range(5)) + f" | {tot(r)} |")
    for fam in ("joint: bit allocation (chosen on validation)", "joint: first principal component", "joint: k-means"):
        L += ["", f"**{fam}** (B bits in total)", "", hdr.replace("code", "B"), sep]
        for k, r in F[fam].items():
            L.append(f"| {k} | " + " | ".join(cell(r, j) for j in range(5)) + f" | {tot(r)} |")
    L += ["", "**Free proxies in the track word (0 extra bits), and the covariance beyond them**", "", hdr, sep]
    for k, r in F["free proxies (0 extra bits)"].items():
        L.append(f"| {k} | " + " | ".join(cell(r, j) for j in range(5)) + f" | {tot(r)} |")
    for pn in ("number of stubs", "hit pattern"):
        r0 = F[f"beyond the {pn}: the proxy alone"]["proxy"]
        L.append(f"| {pn} (hierarchical, as below) | " + " | ".join(cell(r0, j) for j in range(5)) + f" | {tot(r0)} |")
        for k, r in F[f"beyond the {pn}: proxy + per-term relative code"].items():
            L.append(f"| {pn} + {k} bit(s) per term (5 × {k} bits) | " + " | ".join(cell(r, j) for j in range(5)) + f" | {tot(r)}; beyond the proxy {r['beyond the proxy, total']:+.1f} ± {r['beyond the proxy, total err']:.1f} |")
        r = F[f"beyond the {pn}: proxy + float (all five terms)"]["float"]
        L.append(f"| {pn} + float | " + " | ".join(cell(r, j) for j in range(5)) + f" | {tot(r)}; beyond the proxy {r['total'] - r0['total']:+.1f} |")
    L += ["", "**Saturation** (smallest budget within one paired error of float)", "", "| code family | " + " | ".join(PNN) + " | total |", sep]
    for fam, d in o["saturation (smallest budget within one paired error of float)"].items():
        L.append(f"| {fam} | " + " | ".join(str(d[p]) for p in PN) + f" | {d['total']} |")
    L += ["", "**Per-term codes against the own-term float** (secondary)", "", "| code family | " + " | ".join(PNN) + " |", "|---|" + "---|" * 5]
    for fam, d in o.get("saturation of per-term codes against the own-term float", {}).items():
        L.append(f"| {fam} | " + " | ".join(str(d[p]) for p in PN) + " |")
    L += ["", f"First principal component of the standardized log σ ratios: {o['first principal component (standardized log ratios d0, z0, 1/R, phi0, tanL)']}, "
          f"{100 * o['its share of the variance']:.0f} % of the variance.", ""]
    c = o["calibration"]
    L += ["**Does the spread follow the own σ?** (own-σ quintiles per table-bin group, groups with at least 250 tracks)", "",
          "| tracks | parameter | groups | slope of log core vs log own σ | core ratio top / bottom quintile (track-weighted; median) |", "|---|---|---|---|---|"]
    for lab in ("training", a.set):
        for j, p in enumerate(PN):
            r = c[lab][p]
            L.append(f"| {lab} | {PNN[j]} | {r['groups']} | {r['slope log core vs log own sigma (track-weighted)']:.2f} ± {r['its error (spread over groups)']:.2f} | "
                     f"{r['core ratio top / bottom quintile, track-weighted mean']:.2f}; {r['core ratio top / bottom quintile, median over groups']:.2f} |")
    cv = c["calibration curve (deciles of own / bin sigma: median ratio, core of e / bin sigma)"]
    L += ["", f"**Calibration curve** ({a.set}): per decile of own σ / bin σ, the median ratio → the core of (OT − truth) / bin σ", "",
          "| parameter | " + " | ".join(f"decile {i + 1}" for i in range(10)) + " |", "|---|" + "---|" * 10]
    for j, p in enumerate(PN):
        L.append(f"| {PNN[j]} | " + " | ".join(f"{x:.2f} → {y:.2f}" for x, y in cv[p]) + " |")
    L += ["", "**Off-diagonal indication** (correlation of the OT errors within table-bin groups, across subgroups)", "",
          "| tracks: pair by subgroup | subgroups | χ² per subgroup (1 = statistics only) | rms of ρ − ρ(group) |", "|---|---|---|---|"]
    for k, r in o["off-diagonal indication"].items():
        ch = r["chi2 per subgroup (1 = statistics only)"]
        rm = r["track-weighted rms of (rho - rho of the group)"]
        L.append(f"| {k} | {r['subgroups']} | {ch:.2f} | {rm:.3f} |" if ch is not None else f"| {k} | 0 | — | — |")
    print("\n".join(L))


if __name__ == "__main__":
    main()
