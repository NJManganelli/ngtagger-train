"""Tabulate study-20 outputs (spix_combinatorics_omnibus.json) side by side, perfect tracks.
usage: compare_study20.py <label>=<result dir> [...] [--variants innovation,oracle] [--replay]"""
import json, sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opts = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
variants = opts.get("variants", "none,innovation,producer,tuned,oracle").split(",")
runs = []
for a in args:
    lab, d = a.split("=", 1)
    f = Path(d) / "spix_combinatorics_omnibus.json"
    if not f.exists():
        print(f"{lab}: missing {f}")
        continue
    runs.append((lab, json.load(open(f))["ot_refit_projection"]))
KEYS = (("containment", "cont", "{:.3f}"), ("median_su_um", "su", "{:.0f}"), ("median_sv_um", "sv", "{:.0f}"),
        ("chosen_A-in_given_A_in", "pur", "{:.3f}"), ("chosen_B2_given_A_in", "B2", "{:.3f}"),
        ("chosen_B3_given_A_in", "B3", "{:.3f}"), ("update_without_target", "noT", "{:.2f}"))
for v in variants:
    print(f"\n### variant {v}  (perfect tracks; cont = target containment in the 4-sigma ellipse, su/sv median window "
          f"sigma um, pur = P(chosen A-in | A-in exists), B2/B3 = P(chosen B2/B3 | A-in), noT = updates with no target in the ellipse)")
    for lab, r in runs:
        t = r["per_variant_class_layer"].get(v)
        if t is None:
            continue
        cells = []
        for L in r["layers"]:
            e = t["perfect"].get(f"IL{L}", {})
            cells.append(f"IL{L} " + " ".join(f"{nm} " + fmt.format(e[k]) for k, nm, fmt in KEYS
                                               if k in e and not (v == "none" and k.startswith(("chosen", "update")))))
        print(f"  {lab:22s} " + " | ".join(cells))
if "replay" in opts:
    print("\n### replay gate (producer's own AAAA selections): |du| p50/p99 um, width ratio, within 2%")
    for lab, r in runs:
        rp = r["replay_vs_cmssw"]
        print(f"  {lab:22s} bad-det {rp['n_bad_det']}  " + " | ".join(
            f"{L} {e['du_p50_um']:.2f}/{e['du_p99_um']:.1f} {e['sigu_ratio_median']:.4f} {100 * e['within_2pct']:.1f}%"
            for L, e in rp["per_layer"].items()))
