"""Tables from out_OTBRGBL/evalotb_<name>.json (PLAN_OTBRGBL section 5 verdicts), per chain and sample.

  TQ_OUT=out_OTBRGBL python -B report_otb.py <name> [--stage qat8]  -> out_OTBRGBL/tables_otb_<name>.md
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


def f(v, e, nd=4):
    s = f"{v:+.{nd}f} ± {e:.{nd}f}"
    return s + (" *" if abs(v) > 2 * e else "")


def verdict(S, key, chain):
    worse, better = [], []
    for p, e in S["widths"].items():
        for k, v in e.items():
            if k.startswith(key + " minus trees"):
                if v[0] < -2 * v[1]:
                    worse.append(f"{PN[p]} width")
                elif v[0] > 2 * v[1]:
                    better.append(f"{PN[p]} width")
    for k, v in S["start"].items():
        if k.startswith(key + " gain over trees"):
            if v[0] < -2 * v[1]:
                worse.append("start radius")
            elif v[0] > 2 * v[1]:
                better.append("start radius")
    for p, e in S["corrections"].items():
        if p == "d0" and chain == "prompt":
            continue                    # the prompt chain's d0 output is judged against the hybrid's d0 (compare_otb)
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
    ap.add_argument("--stage", default="qat8")
    a = ap.parse_args()
    R = json.load(open(os.path.join(C.OUT, f"evalotb_{a.name}.json")))
    L = [f"# Tables_OTBRGBL: {a.name} (the chain's tracks; test TTbar 9, 10; H→ττ 1-5; validation TTbar 8)\n",
         "| network [layout] | stage | chosen seed | trials | failed | outlying | multiplications (needing a DSP) |",
         "|---|---|---|---|---|---|---|"]
    for k, v in R["nets"].items():
        L.append(f"| {k.split('|')[0]} | {v['stage']} | {v['run'].split('_seed')[-1]} | {v['n_trials']} | {v['failed']} | "
                 f"{v['outlying']} | {v['mults']['dense']:,} ({v['mults']['dsp']:,}) |")
    for cn, samples in R["chains"].items():
        L.append(f"\n# Chain: {cn}\n")
        for sname, S in samples.items():
            L.append(f"\n## {cn}, {sname}: {S['n_events']} events, {S['n_tracks']:,} tracks; clean fraction "
                     f"{S['clean'].get('clean_fraction', float('nan')):.3f}\n")
            L.append("| network [layout] | stage | worse | better |\n|---|---|---|---|")
            for k in R["nets"]:
                lay = R["nets"][k]["layout"]
                if lay not in ("shared", cn):
                    continue
                w, b = verdict(S, k, cn)
                L.append(f"| {k.split('|')[0]} | {k.split('|')[1]} | {', '.join(w) or 'none'} | {', '.join(b) or 'none'} |")
            L.append("\n**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):\n")
            L.append("| model | head | information | pull core | pull 95 % |\n|---|---|---|---|---|")
            for p, e in S["widths"].items():
                for k, v in e.items():
                    if " minus " in k:
                        continue
                    if "|" in k and k.split("|")[1] != a.stage:
                        continue
                    L.append(f"| {k} | {PN[p]} | {v[0]:.4f} ± {v[1]:.4f} | {v[2]:.3f} | {v[3]:.3f} |")
            L.append("\n| comparison | head | difference |\n|---|---|---|")
            for p, e in S["widths"].items():
                for k, v in e.items():
                    if " minus " in k and (("|" + a.stage) in k):
                        L.append(f"| {k} | {PN[p]} | {f(*v)} |")
            L.append("\n**Start radius** (log-loss per (track, threshold); gain positive = better):\n")
            L.append("| model / comparison | value |\n|---|---|")
            for k, v in S["start"].items():
                if "|" in k and ("|" + a.stage) not in k:
                    continue
                L.append(f"| {k} | {f(*v) if ('gain' in k) else f'{v[0]:.5f} ± {v[1]:.5f}'} |")
            for p, e in S["corrections"].items():
                L.append(f"\n**{PN[p]} output** ({UNITS[p]}; core / 95 % / RMS of estimate − truth; change against the chain's fit"
                         f"{' (the fit has d0 = 0)' if (p == 'd0' and cn == 'prompt') else ''}):\n")
                L.append("| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |\n|---|---|---|---|---|---|")
                for c in ("prompt", "b/c daughters", "displaced", "all matched"):
                    if c not in e:
                        continue
                    ec = e[c]
                    fit = ec["fit"]
                    for mn in ec:
                        if mn in ("n", "fit") or " minus " in mn:
                            continue
                        if "|" in mn and ("|" + a.stage) not in mn:
                            continue
                        d = ec[mn + " minus fit"]
                        L.append(f"| {c} ({ec['n']:,}) | {fit[0]:.1f} / {fit[1]:.1f} / {fit[2]:.1f} | {mn} | {f(*d[0], nd=1)} | "
                                 f"{f(*d[1], nd=1)} | {f(*d[2], nd=1)} |")
                        for k2 in ec:
                            if k2.startswith(mn + " minus ") and "fit" not in k2:
                                d2 = ec[k2]
                                L.append(f"| {c} | | {k2} | {f(*d2[0], nd=1)} | {f(*d2[1], nd=1)} | {f(*d2[2], nd=1)} |")
            if S["clean"]:
                L.append("\n**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):\n")
                L.append("| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |\n|---|---|---|---|---|---|")
                for k, v in S["clean"].items():
                    if k == "clean_fraction":
                        continue
                    L.append(f"| {k} | {v['auc'][0]:.4f} | {v['eff1'][0]:.4f} | {v['eff10'][0]:.4f} | {v['eff30'][0]:.4f} | "
                             f"{v['info'][0]:.4f} ± {v['info'][1]:.4f} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(C.OUT, f"tables_otb_{a.name}.md"), "w").write(txt)
    print(txt[:3000])


if __name__ == "__main__":
    main()
