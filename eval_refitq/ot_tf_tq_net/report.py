"""Markdown tables from out/eval_<name>.json (PLAN.md section 6 verdicts).

  python -B report.py <name> [--samples test,test_htt,val]   -> out/tables_<name>.md (and stdout)
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402

PN = {"d0": "d0", "z0": "z0", "tanl": "tanL", "rinv": "1/R", "phi": "φ0"}
UNITS = {"d0": "µm", "z0": "µm", "tanl": "10⁻⁵", "rinv": "10⁻⁶ cm⁻¹", "phi": "µrad"}
CLS = ("prompt", "b/c daughters", "displaced")


def f(v, e, nd=4, star=True):
    s = f"{v:+.{nd}f} ± {e:.{nd}f}"
    if star and abs(v) > 2 * e:
        s += " *"
    return s


def verdicts(S, key):
    """Heads worse / better than their reference beyond 2 paired errors for one network|stage key."""
    worse, better = [], []
    for p, e in S["widths"].items():
        k = key + " minus trees"
        if k in e:
            v, er = e[k]
            if v < -2 * er:
                worse.append(f"{PN[p]} width")
            elif v > 2 * er:
                better.append(f"{PN[p]} width")
    k = key + " gain over trees"
    if k in S["start"]:
        v, er = S["start"][k]
        if v < -2 * er:
            worse.append("start radius")
        elif v > 2 * er:
            better.append("start radius")
    for p, e in S["corrections"].items():
        for c in CLS:
            if c in e and key + " minus fit" in e[c]:
                v, er = e[c][key + " minus fit"][0]
                if v > 2 * er:
                    worse.append(f"{PN[p]} corr. {c}")
                elif v < -2 * er:
                    better.append(f"{PN[p]} corr. {c}")
    return worse, better


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--samples", default="test,test_htt,val")
    a = ap.parse_args()
    R = json.load(open(os.path.join(C.OUT, f"eval_{a.name}.json")))
    L = []
    keys = list(R["nets"])
    L.append(f"# Tables: {a.name} (tracks_OT; test = TTbar 9, 10; second test = H→ττ 1-5; validation = TTbar 8)\n")
    L.append("Network trials (validation objective per seed; failed = non-finite; outlying = above the median by more "
             "than 2 % of the median trial's gain over the constant prediction):\n")
    L.append("| network | stage | chosen | trials | failed | outlying | multiplications (needing a DSP) |")
    L.append("|---|---|---|---|---|---|---|")
    for k, v in R["nets"].items():
        pre, st = k.split("|")
        L.append(f"| {pre} | {st} | {v['run'].split('_seed')[-1]} | {v['n_trials']} | {v['failed']} | {v['outlying']} | "
                 f"{v['mults']['dense']:,} ({v['mults']['dsp']:,}) |")
    for sname in a.samples.split(","):
        S = R["samples"].get(sname)
        if S is None:
            continue
        L.append(f"\n## {sname}: {S['n_events']} events, {S['n_tracks']:,} tracks\n")
        L.append("**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, "
                 "corrections against the fit alone, core of estimate − truth):\n")
        L.append("| network | stage | worse | better |")
        L.append("|---|---|---|---|")
        for k in keys:
            w, b = verdicts(S, k)
            pre, st = k.split("|")
            L.append(f"| {pre} | {st} | {', '.join(w) or 'none'} | {', '.join(b) or 'none'} |")
        L.append("\n**Widths:** information, nats per track (matched tracks); network minus trees (paired).\n")
        heads = [p for p in S["widths"] if any((k + " minus trees") in S["widths"][p] for k in keys)]
        L.append("| model | " + " | ".join(PN[p] for p in S["widths"]) + " |")
        L.append("|---|" + "---|" * len(S["widths"]))
        L.append("| trees_OT | " + " | ".join(f(*S["widths"][p]["trees"], star=False) if "trees" in S["widths"][p] else "-"
                                          for p in S["widths"]) + " |")
        for k in keys:
            row = []
            for p in S["widths"]:
                e = S["widths"][p]
                row.append(f(*e[k + " minus trees"]) if k + " minus trees" in e else "-")
            if any(x != "-" for x in row):
                L.append(f"| {k} − trees | " + " | ".join(row) + " |")
        L.append("\n**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).\n")
        L.append("| model | loss | gain over trees |")
        L.append("|---|---|---|")
        for k, v in S["start"].items():
            if "gain" in k:
                continue
            g = S["start"].get(k + " gain over trees")
            L.append(f"| {k} | {v[0]:.5f} ± {v[1]:.5f} | {f(*g) if g else '-'} |")
        for p, e in S["corrections"].items():
            L.append(f"\n**{PN[p]} correction** ({UNITS[p]}): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; "
                     "change against the fit alone with its paired error.\n")
            L.append("| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |")
            L.append("|---|---|---|---|---|---|")
            for c in ("prompt", "b/c daughters", "displaced", "all matched"):
                if c not in e:
                    continue
                ec = e[c]
                fit = ec["fit"]
                for mn in [m for m in ec if m not in ("n", "fit") and not m.endswith("minus fit")]:
                    d = ec[mn + " minus fit"]
                    L.append(f"| {c} ({ec['n']:,}) | {fit[0]:.1f} / {fit[1]:.1f} / {fit[2]:.1f} | {mn} | {f(*d[0], nd=2)} | "
                             f"{f(*d[1], nd=2)} | {f(*d[2], nd=2)} |")
        if S.get("clean"):
            cl = S["clean"]
            L.append(f"\n**Clean output** (clean fraction {cl.get('clean_fraction', float('nan')):.3f}): AUC; efficiency of "
                     "clean tracks at 1 / 10 / 30 % of non-clean tracks kept; information (trkMVA1 after an isotonic map "
                     "fitted on training tracks).\n")
            L.append("| model | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |")
            L.append("|---|---|---|---|---|---|")
            for k, v in cl.items():
                if k == "clean_fraction" or "minus" in k:
                    continue
                L.append(f"| {k} | {v['auc'][0]:.4f} | {v['eff1'][0]:.4f} | {v['eff10'][0]:.4f} | {v['eff30'][0]:.4f} | "
                         f"{v['info'][0]:.4f} |" if "info" in v else
                         f"| {k} | {v['auc'][0]:.4f} | {v['eff1'][0]:.4f} | {v['eff10'][0]:.4f} | {v['eff30'][0]:.4f} | - |")
            L.append("\n| model minus trkMVA1 | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |")
            L.append("|---|---|---|---|---|---|")
            for k, v in cl.items():
                if "minus" not in k:
                    continue
                L.append(f"| {k.replace(' minus hybrid_trkMVA1', '')} | {f(*v['auc'])} | {f(*v['eff1'])} | {f(*v['eff10'])} | "
                         f"{f(*v['eff30'])} | {f(*v['info']) if 'info' in v else '-'} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(C.OUT, f"tables_{a.name}.md"), "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
