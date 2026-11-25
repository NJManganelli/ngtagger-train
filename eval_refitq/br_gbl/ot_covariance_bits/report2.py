"""Markdown tables for the write-up from ceiling_<set>.json (reads only this study's summary JSON).

  python -B report2.py --set val|test
"""
from __future__ import annotations

import argparse
import json
import os

OUT = "/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits"
PN = ["d0", "z0", "1/R", "phi0", "tanL"]
PD = {"d0": "d0 [µm]", "z0": "z0 [µm]", "1/R": "1/R [1e-5/cm]", "phi0": "φ0 [mrad]", "tanL": "tan λ [1e-3]"}
CLS = ["prompt", "b/c", "displaced"]
from covbits import LNAME as LN  # noqa: E402


def nd(p):
    return 2 if p in ("1/R", "phi0", "tanL") else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    a = ap.parse_args()
    o = json.load(open(os.path.join(OUT, f"ceiling_{a.set}.json")))
    W, D = o["widths"], o["diffs"]
    L = []
    for kind in ("true own clusters", "the chain's choice"):
        for ln, ref in (("pred", "bin"), ("predc", "binc"), ("predlvlc", "lvlc"), ("ownc", "binc"), ("binc", "bin"), ("lvlc", "binc"),
                        ("lvl10", "binc"), ("predc", "lvl10")):
            L += [f"**{kind}: '{LN[ln].split(', ', 1)[1]}' − '{LN[ref].split(', ', 1)[1]}', {a.set}** (paired errors)", "",
                  "| parameter | class | reference: core / 95 % | difference: core | difference: 95 % width |", "|---|---|---|---|---|"]
            for p in PN:
                for c in CLS:
                    mk = f"{p} {c}"
                    b = W[mk][f"{kind}: {LN[ref]}"]
                    r = D[mk][f"{kind}: {LN[ln]} || {kind}: {LN[ref]}"]
                    L.append(f"| {PD[p]} | {c} | {b['core']:.{nd(p)}f} / {b['w95']:.{max(nd(p) - 1, 0)}f} | "
                             f"{r['core']:+.{nd(p)}f} ± {r['core_err']:.{nd(p)}f} | {r['w95']:+.{nd(p)}f} ± {r['w95_err']:.{nd(p)}f} |")
            L.append("")
    print("\n".join(L))


if __name__ == "__main__":
    main()
