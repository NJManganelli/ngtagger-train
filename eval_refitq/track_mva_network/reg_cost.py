"""Desk cost [estimated] of the track-parameter regression outputs, in the units of the 2026-11-24 rulings: multiplications
per track (all; needing a DSP), DSPs per pipeline and per unit (two pipelines) with the study's packing at 8 bits
(VP1802 DSP58: 3-element dot products, / 2.5-3; VU13P DSP48E2: two INT8 products, / 1.75), LUTs per copy and clocks
with cost.py's model (adder trees in LUTs; per dense layer a 3-clock multiply, the adder tree at two or one level per
clock, 1 clock ReLU; encoders 2-4 clocks) at 240 MHz, scaled x 1.5 for 360 MHz (the conservative reading of
br-gbl/TRAINING_STUDY.md) and unscaled (the optimistic bound).

  python -B reg_cost.py -> OUTR/cost.json, OUTR/cost.md
"""
from __future__ import annotations

import glob
import json
import math
import os

import encoders as EN
import reg_data as RD          # noqa: F401  (registers this study's encoder kinds)

BITS = 8
SIX_CLOCKS_240 = (33, 46)       # the ruled six-output network (SHARED_NETWORK.md)
TRUNK_CLOCKS_240 = (16, 23)     # its shared layers (encoders + two layers)
SIX_DSP_MULTS = 1338


def layer_clocks(fan, hidden, lpc):
    return 3 + math.ceil(math.ceil(math.log2(fan + 1)) / lpc) + (1 if hidden else 0)


def mlp(dims, n_bin, n_log, n_lin, encoders=True):
    L = list(zip(dims[:-1], dims[1:]))
    dense = sum(a * b for a, b in L)
    dsp = dense - n_bin * dims[1]
    add = dense * (2 * BITS + 2)
    act = sum(b * 2 * BITS for a, b in L[:-1])
    gates = n_bin * dims[1] * BITS / 2
    enc = (n_log * 60 + n_lin * 2 * BITS) if encoders else 0
    clocks = []
    for lpc in (2, 1):
        c = (2 if lpc == 2 else 4) if encoders else 0
        c += sum(layer_clocks(a, j < len(L) - 1, lpc) for j, (a, b) in enumerate(L))
        clocks.append(c)
    return {"dense": dense, "dsp_mults": dsp, "luts": round(add + act + gates + enc), "clocks_240": clocks}


def dsps(m):
    return {"VP1802 per pipeline": [math.ceil(m / 3), math.ceil(m / 2.5)], "VU13P per pipeline": math.ceil(m / 1.75),
            "VP1802 per unit": [2 * math.ceil(m / 3), 2 * math.ceil(m / 2.5)], "VU13P per unit": 2 * math.ceil(m / 1.75),
            "not packed, per unit": 2 * m}


def at360(c):
    return {"conservative (x 1.5)": [math.ceil(1.5 * x) for x in c], "optimistic (unscaled)": list(c)}


def main():
    out = {}
    for path in sorted(glob.glob(os.path.join(RD.OUTR, "models", "*_A_seed1", "record.json"))):
        rec = json.load(open(path))
        name = rec["name"].rsplit("_seed", 1)[0]
        if "hub2" in name or "hub8" in name:
            continue
        if name.startswith("kalman_joint"):
            h2 = rec["trunk"][-1]
            m = mlp([h2, rec["reg_hidden"], 10], 0, 0, 0, encoders=False)
            path_c = [TRUNK_CLOCKS_240[i] + m["clocks_240"][i] for i in range(2)]
            e = {"form": "joint: head on the trunk", "added": m, "network total dense": rec["mults"]["dense"],
                 "network total DSP mults": rec["mults"]["dsp"], "regression path clocks 240": path_c}
        else:
            names = rec["inputs"]
            enc = rec["encoders"]
            n_h = sum(1 for n in names if n.startswith("trunk_h"))
            kinds = [EN.kind_of(n) for n in names[n_h:]]
            n_bin = int(sum(enc["binary"]))
            n_log = sum(1 for k, b in zip(kinds, enc["binary"]) if k != "lin" and not b)
            n_lin = len(kinds) - n_bin - n_log
            m = mlp([rec["n_in"]] + rec["hidden"] + [10], n_bin, n_log, n_lin)
            if n_h:                                      # the frozen head reads the trunk: after its shared layers
                path_c = [max(TRUNK_CLOCKS_240[i], 4 if i else 2) + m["clocks_240"][i] - (2 if i == 0 else 4) for i in range(2)]
                e = {"form": "frozen trunk + late BR-GBL block", "added": m, "regression path clocks 240": path_c}
            else:
                e = {"form": "separate network", "added": m, "regression path clocks 240": m["clocks_240"]}
        e["DSPs at 8 bits"] = dsps(e["added"]["dsp_mults"])
        e["clocks at 360 MHz"] = at360(e["regression path clocks 240"])
        e["longer than the six-output network (33-46 at 240 MHz)"] = [e["regression path clocks 240"][i] > SIX_CLOCKS_240[i] for i in range(2)]
        out[name] = e
    out["_reference"] = {"six-output network": {"dense": 1554, "dsp_mults": SIX_DSP_MULTS, "clocks_240": SIX_CLOCKS_240,
                                                "DSPs at 8 bits": dsps(SIX_DSP_MULTS), "clocks at 360 MHz": at360(SIX_CLOCKS_240)},
                         "fixed-coefficient fit, top choice (TRAINING_STUDY.md)": {"DSPs per pipeline": 80, "clocks 360": "15-18"}}
    json.dump(out, open(os.path.join(RD.OUTR, "cost.json"), "w"), indent=1)
    L = ["| network | form | added multiplications per track (needing a DSP) | DSPs per unit, VP1802 / VU13P (packed, 8 bits) | "
         "LUTs, one copy | clocks at 360 MHz, conservative / optimistic | longer than the six-output network? |", "|---|---|---|---|---|---|---|"]
    for k, e in out.items():
        if k.startswith("_"):
            continue
        a, dd, c = e["added"], e["DSPs at 8 bits"], e["clocks at 360 MHz"]
        L.append(f"| {k} | {e['form']} | {a['dense']:,} ({a['dsp_mults']:,}) | {dd['VP1802 per unit'][0]:,}-{dd['VP1802 per unit'][1]:,} / "
                 f"{dd['VU13P per unit']:,} | {a['luts']:,} | {c['conservative (x 1.5)'][0]}-{c['conservative (x 1.5)'][1]} / "
                 f"{c['optimistic (unscaled)'][0]}-{c['optimistic (unscaled)'][1]} | "
                 f"{'yes' if all(e['longer than the six-output network (33-46 at 240 MHz)']) else ('partly' if any(e['longer than the six-output network (33-46 at 240 MHz)']) else 'no')} |")
    open(os.path.join(RD.OUTR, "cost.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
