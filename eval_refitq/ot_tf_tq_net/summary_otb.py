"""Compact _OTBRGBL summary: per target, chain, layout and size (8 bits) the verdicts on test / H->tautau / validation
against trees_OTBRGBL, and the shared-minus-separate verdict.   TQ_OUT=out_OTBRGBL python -B summary_otb.py
-> out_OTBRGBL/summary_otb.md
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report_otb as RP  # noqa: E402
import tqcommon as C  # noqa: E402


def layout_cmp(S, key, chain):
    """Heads where the shared network is worse / better than the separate one beyond 2 paired errors."""
    worse, better = [], []
    sep = key.replace("[shared]", f"[{chain}]")
    for p, e in S["widths"].items():
        v = e.get(key + " minus " + sep)
        if v:
            (worse if v[0] < -2 * v[1] else better if v[0] > 2 * v[1] else []).append(f"{RP.PN[p]} width")
    v = S["start"].get(key + " gain over " + sep)
    if v:
        (worse if v[0] < -2 * v[1] else better if v[0] > 2 * v[1] else []).append("start radius")
    for p, e in S["corrections"].items():
        for c in RP.CLS:
            v = e.get(c, {}).get(key + " minus " + sep)
            if v:
                d, er = v[0]
                (worse if d > 2 * er else better if d < -2 * er else []).append(f"{RP.PN[p]} {c}")
    return worse, better


def main():
    L = ["# _OTBRGBL summary (8 bits; verdicts against trees_OTBRGBL of the same layout; '-' = passes)\n"]
    for name in ("lowcs", "nextcs", "idealcs", "stretchcs"):
        p = os.path.join(C.OUT, f"evalotb_{name}.json")
        if not os.path.exists(p):
            continue
        R = json.load(open(p))
        L.append(f"\n## {name}\n")
        L.append("| chain | network [layout] | multiplications (DSP) | test | H→ττ | validation | shared minus separate (test): worse / better |")
        L.append("|---|---|---|---|---|---|---|")
        for cn in ("prompt", "displaced"):
            for key, v in R["nets"].items():
                if v["stage"] != "qat8" or v["layout"] not in ("shared", cn):
                    continue
                cells = []
                for s in ("test", "test_htt", "val"):
                    w, b = RP.verdict(R["chains"][cn][s], key, cn)
                    cells.append(("worse: " + ", ".join(w)) if w else "-")
                lc = ""
                if v["layout"] == "shared":
                    w, b = layout_cmp(R["chains"][cn]["test"], key, cn)
                    lc = f"{', '.join(w) or 'none'} / {', '.join(b) or 'none'}"
                L.append(f"| {cn} | {key.split('|')[0]} | {v['mults']['dense']:,} ({v['mults']['dsp']:,}) | " + " | ".join(cells) + f" | {lc} |")
    txt = "\n".join(L) + "\n"
    open(os.path.join(C.OUT, "summary_otb.md"), "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
