"""One table per target: verdicts per size and format on test / H->tautau / validation, the head numbers on test, and
the costs. Reads out/eval_all.json and out/cost_all.json.   python -B summary.py -> out/summary_all.md
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report as RP  # noqa: E402
import tqcommon as C  # noqa: E402

PN = RP.PN


def main():
    R = None
    for t in ("t_low", "t_next", "t_ideal", "t_stretch"):       # per-target evaluations (memory), merged here
        X = json.load(open(os.path.join(C.OUT, f"eval_{t}.json")))
        if R is None:
            R = X
            continue
        R["nets"].update(X["nets"])
        for sn, S in X["samples"].items():
            for part in ("widths", "corrections"):
                for p, e in S[part].items():
                    R["samples"][sn][part].setdefault(p, {})
                    for k, v in e.items():
                        if isinstance(v, dict) and k in R["samples"][sn][part][p]:
                            R["samples"][sn][part][p][k].update(v)
                        else:
                            R["samples"][sn][part][p][k] = v
            R["samples"][sn]["start"].update(S["start"])
    K = json.load(open(os.path.join(C.OUT, "cost_all.json")))
    L = ["# Summary: network_OT per target, size and format (verdicts: worse / better beyond 2 paired errors)\n",
         f"Track rate: {K['rate']}; copies per Apollo: {K['copies_per_apollo']}\n"]
    for key in R["nets"]:
        pre, st = key.split("|")
        row = [pre, st]
        for sname in ("test", "test_htt", "val"):
            S = R["samples"][sname]
            present = any(key + " minus trees" in e for e in S["widths"].values()) or (key + " gain over trees") in S["start"]
            if not present:
                row.append("not stored")
                continue
            w, b = RP.verdicts(S, key)
            row.append(("worse: " + ", ".join(w)) if w else "pass")
        L.append("| " + " | ".join(row) + " |")
    L.insert(2, "| network | stage | test TTbar | H→ττ | validation |\n|---|---|---|---|---|")
    L.append("\n## Head numbers on test (TTbar 9, 10)\n")
    S = R["samples"]["test"]
    L.append("| network | stage | widths: network − trees (nats) | start: gain over trees | corrections: core change (prompt / b/c / displaced) |")
    L.append("|---|---|---|---|---|")
    for key in R["nets"]:
        pre, st = key.split("|")
        ws = [f"{PN[p]} {RP.f(*S['widths'][p][key + ' minus trees'])}" for p in S["widths"] if key + " minus trees" in S["widths"][p]]
        sg = S["start"].get(key + " gain over trees")
        cs = []
        for p, e in S["corrections"].items():
            vals = [e[c][key + " minus fit"][0] for c in ("prompt", "b/c daughters", "displaced") if c in e and key + " minus fit" in e[c]]
            if vals:
                cs.append(f"{PN[p]} " + " / ".join(f"{v:+.1f}±{er:.1f}" for v, er in vals))
        if ws or sg or cs:
            L.append(f"| {pre} | {st} | {'; '.join(ws) or '-'} | {RP.f(*sg) if sg else '-'} | {'; '.join(cs) or '-'} |")
    L.append("\n## Costs [estimated], per copy (= per Apollo: one copy), 8 bits / 6 bits\n")
    L.append("| network | multiplications (needing a DSP) | DSP48E2 packed / unpacked (8 b) | % VU13P / Apollo (packed) | LUTs 8 b / 6 b | % VU13P (8 b) | FFs 8 b | clocks at 360 MHz |")
    L.append("|---|---|---|---|---|---|---|---|")
    for pre, e in K["nets"].items():
        c8, c6 = e["b8"], e["b6"]
        L.append(f"| {pre} | {c8['mults_dense']:,} ({c8['mults_dsp']:,}) | {c8['dsp_packed']:,} / {c8['dsp_unpacked']:,} | "
                 f"{c8['pct']['dsp_packed']['VU13P_%']:.1f} / {c8['pct']['dsp_packed']['Apollo_%']:.1f} | {c8['lut']:,} / {c6['lut']:,} | "
                 f"{c8['pct']['lut']['VU13P_%']:.2f} | {c8['ff']:,} | {c8['clocks_optimistic']}-{c8['clocks_conservative']} |")
    L.append("\n| forest | comparators | LUTs | % VU13P | FFs | clocks |\n|---|---|---|---|---|---|")
    for k, v in K["forests"].items():
        L.append(f"| {k} | {v['comparators']:,} | {v['lut']:,} | {v['pct_lut']['VU13P_%']:.2f} | {v['ff']:,} | {v['clocks']} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(C.OUT, "summary_all.md"), "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
