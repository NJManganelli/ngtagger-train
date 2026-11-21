"""Markdown tables of the two-layer track heads beside AAAA / AAAI / IAAA (doc-archive/two-layer-track-heads/README.md),
from the results of twolayer_heads.sh eval / start.

  python twolayer_tables.py [--results /Volumes/WDMac/smartpixels_scratch/two_layer_heads/results] > tables.md
"""
from __future__ import annotations

import argparse
import json
import os

B = "/Volumes/WDMac/smartpixels_scratch/two_layer_heads"
WIDTH = [("d0", "µm"), ("z0", "µm"), ("tanl", "1e-5"), ("rinv", "1e-6/cm"), ("phi", "µrad")]
ORDER = ["AAAA", "AAAI", "IAAA", "AAII", "IAAI", "IIAA"]


def pm(v, sd, fmt):
    return f"{v:{fmt}} ± {sd:{fmt}}"


def heads_tables(path, title, which="common_test"):
    d = json.load(open(path))
    out = [f"### {title}", ""]
    for w in ("prompt", "displaced"):
        out += [f"**{w} window** (|d0| {'≤' if w == 'prompt' else '>'} 0.02 cm). Test tracks (events); clean head AUC; "
                "per width head the effective width W, then 1-sigma coverage / 68 % point of |r|/σ̂; information over the "
                "constant (nats per track, test tracks).", "",
                "| detector scenario | test tracks (events) | clean AUC | " + " | ".join(f"{h} W [{u}]" for h, u in WIDTH)
                + " | " + " | ".join(f"{h} cov / pull68" for h, _ in WIDTH) + " | info: clean, d0, z0, tanL, 1/R, φ |",
                "|" + "---|" * (3 + 2 * len(WIDTH) + 1)]
        for m in [x for x in ORDER if x in d["masks"]]:
            e = d["masks"][m][w][which]
            row = [m, f"{e['n_tracks']:,} ({e['n_events']})", pm(e["clean"]["auc"], e["clean"]["auc_sd"], ".4f")]
            row += [pm(e[h]["W"], e[h]["W_sd"], ".1f" if e[h]["W"] < 1000 else ".0f") for h, _ in WIDTH]
            row += [f"{e[h]['coverage_1sigma']:.3f} / {e[h]['pull_68']:.3f}" for h, _ in WIDTH]
            row += [", ".join(f"{e[h]['info']:.3f}" for h in ("clean", "d0", "z0", "tanl", "rinv", "phi"))]
            out.append("| " + " | ".join(row) + " |")
        out.append("")
    return out


def sr(e, key, fmt=".2f"):
    x = e.get(key)
    return "–" if x is None else f"{x['value']:{fmt}} ± {x['sd']:{fmt}}"


def start_tables(reports, title):
    """reports: [(json path, masks to take)]: the figures of start_radius_head.md for each detector scenario."""
    rows = {}
    for p, masks in reports:
        d = json.load(open(p))
        for m in masks:
            if m in d["masks"]:
                rows[m] = d["masks"][m]
    out = [f"### {title}", ""]
    bk = [("between 0.1 cm and the first surface", "0.1 cm to first surface"),
          ("prompt (inside 0.01 cm) with fitted |d0| > 0.02 cm", "prompt, fitted d0 > 0.02 cm"), ("no matched particle", "no particle")]
    out += ["Produced beyond the first crossed surface, efficiency at 10 % (1 %) of each background:", "",
            "| detector scenario | test tracks (events) | background | cumulative form | quantile form | \\|d0\\|/σ(d0) |", "|---|---|---|---|---|---|"]
    for m in [x for x in ORDER if x in rows]:
        r = rows[m]
        for k, name in bk:
            cell = []
            for form, s in (("cumulative", "head"), ("quantiles", "head"), ("cumulative", "|d0|/sigma")):
                f = r["forms"][form]
                cell.append(f"{sr(f, f'1|all|{k}|{s}|0.1')} ({sr(f, f'1|all|{k}|{s}|0.01')})")
            out.append(f"| {m} | {r['n_test_tracks']:,} ({r['n_test_events']}) | {name} | " + " | ".join(cell) + " |")
    out += ["", "The same at 10 % of the background \"0.1 cm to the first surface\", cumulative form (in brackets \\|d0\\|/σ):", "",
            "| detector scenario | K0S pions | \\|η\\| < 1.1 | 1.1–1.8 | 1.8–2.4 |", "|---|---|---|---|---|"]
    for m in [x for x in ORDER if x in rows]:
        f = rows[m]["forms"]["cumulative"]
        k = "between 0.1 cm and the first surface"
        cells = [f"{sr(f, f'1|{who}|{k}|head|0.1')} ({sr(f, f'1|{who}|{k}||d0|/sigma|0.1')})"
                 for who in ("K0S pions", "|eta| < 1.1", "1.1-1.8", "1.8-2.4")]
        out.append(f"| {m} | " + " | ".join(cells) + " |")
    bands = ["0.01-0.1 cm", "0.1-1 cm", "1 cm to the first surface", "beyond the first surface"]
    out += ["", "Resolution and coverage by true start radius (half-width of quoted median minus truth in ln r; truth inside "
            "the quoted low–high, stated 68 %):", "",
            "| detector scenario | form | " + " | ".join(bands) + " |", "|---|---|" + "---|" * len(bands)]
    for m in [x for x in ORDER if x in rows]:
        for form in ("cumulative", "quantiles"):
            f = rows[m]["forms"][form]
            out.append(f"| {m} | {form} | " + " | ".join(f"{sr(f, f'2|{b}|half_width_68')}, {sr(f, f'2|{b}|truth_inside_low_high')}"
                                                         for b in bands) + " |")
    pairs = [("0.1-1 cm against inside 0.01 cm", "0.1–1 cm against inside 0.01 cm"),
             ("beyond the first surface against 0.1 cm to the first surface", "beyond the first surface against 0.1 cm to it")]
    sl = ["0-1", "1-2", "2-4", "4-8", "8-1e+09"]
    for p, name in pairs:
        out += ["", f"Complementarity, {name} (area under the curve; head = its quoted high point, cumulative form):", "",
                "| detector scenario | all: head | all: \\|d0\\|/σ | head inside \\|d0\\|/σ < 1 | 1–2 | 2–4 | 4–8 | > 8 |", "|---|---|---|---|---|---|---|---|"]
        for m in [x for x in ORDER if x in rows]:
            f = rows[m]["forms"]["cumulative"]
            cells = [sr(f, f"3|{p}|all|head_high"), sr(f, f"3|{p}|all|sig")] + [sr(f, f"3|{p}|d0/sigma {s}|head_high") for s in sl]
            out.append(f"| {m} | " + " | ".join(cells) + " |")
    out.append("")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(B, "results"))
    a = ap.parse_args()
    R = a.results
    lines = []
    for f, t in (("heads_cmssw_quality.json", "CMSSW track-quality heads (reference heads, extended collection)"),
                 ("heads_retrained_quality_prompt.json", "Track-quality heads retrained per detector scenario, prompt collection"),
                 ("heads_retrained_quality_extended.json", "Track-quality heads retrained per detector scenario, extended collection")):
        if os.path.exists(os.path.join(R, f)):
            for which, label in (("common_test", "common test events"), ("all_test", "every test event of the recipe")):
                lines += heads_tables(os.path.join(R, f), f"{t}: {label}", which)
    for coll in ("prompt", "extended"):
        new = os.path.join(B, "spixbits", "start_radius", coll, "report.json")
        old = os.path.join(R, f"start_radius_existing_common_{coll}.json")
        if os.path.exists(new) and os.path.exists(old):
            lines += start_tables([(old, ["AAAA", "AAAI", "IAAA"]), (new, ["AAII", "IAAI", "IIAA"])],
                                  f"Start-radius head (step 1, study tier), {coll} collection, common test events")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
