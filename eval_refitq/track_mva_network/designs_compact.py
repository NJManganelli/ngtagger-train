"""Compact table of complete designs from OUT/designs_<scen>.json (no evaluation: reads only).

  python designs_compact.py --scen AAAA -> OUT/designs_compact_<scen>.md
Per design, teacher share and number format: the smallest size of the ladder that is not worse than the seven present
tree models on any of the 13 comparisons, with its multiplications, DSPs per time slice (1.93 x the DSP multiplications:
each time slice has its own two track pipelines; every track is processed, none truncated), time slices per board at
12,288 DSPs, LUTs and clocks [estimated]. Correction against designs.py: a start-radius forest is evaluated at every
threshold of the track (9.3 on average, up to 11, plus the first crossing), so fully parallel it is 12 copies: its LUTs
here are 12 x 12 x its comparators (fpga-build-scoping/SCOPING.md). Two copies of every forest per time slice
(corrected 2026-11-24): a fully unrolled forest takes one track per clock and a time slice has two full-rate track
pipelines (1.93 tracks per clock). The network LUTs of cost.py are already for both pipelines (x 1.93), like its DSPs.
"""
from __future__ import annotations

import argparse
import json

import snet

DSP_BOARD = 12288
COPIES = 2                                          # forests per time slice: one per track pipeline
ORDER = ["all in one network", "five-output network + clean tree + start tree",
         "five-output network + clean tree + start network", "six-output network + clean tree"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    D = json.load(open(snet.OUT / f"designs_{a.scen}.json"))
    st_comp = D["start_trees"]["start_finald0_alpha_beta"]["comparators"]
    CB = json.load(open(snet.OUT / f"combined_{a.scen}.json"))
    clean_comp = sum(CB["clean_trees"]["present"]["comparators"].values())
    # designs.py counted each forest once (and the start-radius forest at one threshold): add the missing copies
    extra_start = (COPIES * 12 - 1) * 12 * st_comp
    extra_clean = (COPIES - 1) * 12 * clean_comp
    tr = [e for e in D["designs"] if e["design"] == "all trees"][0]
    six_comp = tr["comparators"] - st_comp
    L = ["| design | teacher share | format | smallest size not worse (multiplications) | better on | clean check, prompt 0.01-0.1 cm | "
         "DSPs per time slice | time slices per board (12,288 DSPs) | LUTs per time slice | clocks |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    all_lut = COPIES * 12 * (six_comp + 12 * st_comp)
    L.append(f"| all trees (six × 2 windows + the start-radius forest at 12 thresholds; two copies) | - | - | {six_comp:,} + 12 × {st_comp:,} comparators | "
             f"(reference) | 0 | 0 | not limited by DSPs | {all_lut:,} | {tr['clocks']} |")
    lut_rows = {"all trees": all_lut}
    for name in ORDER:
        for kd in ("-", "0", "0.5", "1"):
            for st in ("qat8", "qat6", "float"):
                rows = [e for e in D["designs"] if e["design"] == name and e.get("stage") == st and str(e.get("teacher_share", "-")) == kd]
                if not rows:
                    continue
                ok = [e for e in rows if e["verdict"]["not_worse"]]
                if not ok:
                    L.append(f"| {name} | {kd} | {st} | none of {sorted({e['size'] for e in rows})} | | | | | | |")
                    continue
                m = lambda e: e["mults"]["dense"] if isinstance(e["mults"], dict) else e["mults"]    # noqa: E731
                e = min(ok, key=m)
                lut = e["lut"] + (extra_start if "start tree" in name else 0) + (extra_clean if "clean tree" in name else 0)
                chk = e["displaced_check"]["prompt|0.01_0.1"]
                star = " *" if abs(chk[0]) > 2 * chk[1] else ""
                lab = name + (f" ({e['start_net']})" if "start_net" in e else "")
                L.append(f"| {lab} | {kd} | {st} | {m(e):,} (ladder step {e['size']:,}) | {', '.join(e['verdict']['better']) or '-'} | "
                         f"{chk[0]:+.3f} ± {chk[1]:.3f}{star} | {e['dsp']:,} | {DSP_BOARD // e['dsp']} | {lut:,} | {e['clocks'][0]}-{e['clocks'][1]} |")
    (snet.OUT / f"designs_compact_{a.scen}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
