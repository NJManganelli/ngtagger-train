"""The table of complete designs with costs in the units of 2026-11-24 (physicist): multiplications per track, LUTs per
copy of each block, clocks; no DSPs or units per board (those: doc-archive/direct-regression-bdt/TRAINING_STUDY.md,
"Final resource tables"). Reads OUT/designs_<scen>.json and combined_<scen>.json only.

  python designs_percopy.py --scen AAAA -> OUT/designs_percopy_<scen>.md
Per design, teacher share and format: the smallest ladder size not worse on any of the 13 comparisons. Network LUTs per
copy = cost.py's adder-tree and activation LUTs of one fully pipelined instance (one track per clock); forest LUTs per
copy = 12 per comparator (the start-radius forest at its 12 threshold evaluations per track).
"""
from __future__ import annotations

import argparse
import json

import snet

ORDER = ["all in one network", "five-output network + clean tree + start tree",
         "five-output network + clean tree + start network", "six-output network + clean tree"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    D = json.load(open(snet.OUT / f"designs_{a.scen}.json"))
    CB = json.load(open(snet.OUT / f"combined_{a.scen}.json"))
    st = D["start_trees"]["start_finald0_alpha_beta"]["comparators"]
    cl = sum(CB["clean_trees"]["present"]["comparators"].values())
    tr = [e for e in D["designs"] if e["design"] == "all trees"][0]
    six = tr["comparators"] - st
    L = ["| design | teacher share | format | smallest size not worse: multiplications per track (needing a DSP) | better on | "
         "clean check, prompt 0.01-0.1 cm | network LUTs, one copy | forest LUTs, one copy | clocks |",
         "|---|---|---|---|---|---|---|---|---|",
         f"| all trees | - | - | 0 | (reference) | 0 | 0 | six-MVA forests {12 * six:,}; clean part {12 * cl:,}; start-radius {12 * 12 * st:,} (12 thresholds) | {tr['clocks']} |"]
    for name in ORDER:
        for kd in ("-", "0", "0.5", "1"):
            for stg in ("qat8", "qat6", "float"):
                rows = [e for e in D["designs"] if e["design"] == name and e.get("stage") == stg and str(e.get("teacher_share", "-")) == kd]
                if not rows:
                    continue
                ok = [e for e in rows if e["verdict"]["not_worse"]]
                fmt = {"qat8": "8 bits", "qat6": "6 bits", "float": "float"}[stg]
                if not ok:
                    L.append(f"| {name} | {kd} | {fmt} | none passes | | | | | |")
                    continue
                m = lambda e: e["mults"]["dense"] if isinstance(e["mults"], dict) else e["mults"]    # noqa: E731
                e = min(ok, key=m)
                forest = (12 * cl if "clean tree" in name else 0) + (12 * st if "start tree" in name else 0)
                net_lut = round((e["lut"] - forest) / 1.93)
                f_txt = "-" if name == "all in one network" else (f"clean {12 * cl:,}" + (f" + start-radius {12 * 12 * st:,}" if "start tree" in name else ""))
                chk = e["displaced_check"]["prompt|0.01_0.1"]
                lab = name + (f" ({e['start_net']})" if "start_net" in e else "")
                better = ", ".join(e["verdict"]["better"]).replace("rinv", "1/R").replace("start", "start-radius") or "-"
                L.append(f"| {lab} | {kd} | {fmt} | {m(e):,} ({round(e['dsp'] / 1.93):,}) | {better} | "
                         f"{chk[0]:+.3f} ± {chk[1]:.3f}{' *' if abs(chk[0]) > 2 * chk[1] else ''} | {net_lut:,} | {f_txt} | "
                         f"{e['clocks'][0]}-{e['clocks'][1]} |")
    (snet.OUT / f"designs_percopy_{a.scen}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
