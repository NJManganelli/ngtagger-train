"""Costs of network_OT and the forests (PLAN.md section 7), per copy and per Apollo; [estimated] unless marked measured.

  python -B cost.py [--nets PREFIX ...] -> out/cost.json, out/cost.md

Network model (shared-network cost.py's, per copy, no tracks-per-clock factor):
  multiplications per track = every weight once; those needing a DSP = without the products with a binary input
  DSP48E2: unpacked (one product per DSP) and packed (two 8-bit products sharing an operand: / 1.75)
  LUTs: adder trees (2b + 2 bits per product, 1 LUT per bit); ReLU / rounding / saturation 2b per hidden neuron;
        AND gates b / 2 per product with a binary input; encoders 60 per log-encoded input, 2b per other non-binary;
        the start read-out (8 absolute values + an 8-adder running sum, 24 bits); the bend residual's 11 products
        (one per surface: 1/R x a table constant) are DSPs, its subtraction 11 x 16 LUTs
  FFs: every adder output registered once (2b + 2 bits per product), every hidden activation (b bits) and every
        encoded input (b bits) for the 3 clocks of the multiply, the late |d0| delayed beside the trunk (b bits x clocks)
  BRAM: none (weights are constants in logic; the bend table is a few dozen constants in LUTs)
  clocks at 360 MHz: per dense layer a 3-clock DSP multiply, the adder tree at 1 (conservative) or 2 (optimistic)
        levels per clock, 1 clock for ReLU / rounding (hidden layers); the bend product 3 clocks and the encoders
        4 / 2 clocks before the trunk; the start read-out ceil(log2 9) adder levels + 1; the longest path
  da4ml (measured): the constant-matrix solver on the 8-bit integer weights: adders and their bits if every
        multiplication went to LUTs, and its adder depth
Forests: comparators x 12 LUTs, FFs ~ comparators + leaf-sum bits, no DSPs; clocks 12 (100 x 3) / 13 (100 x 4).
Per Apollo: copies = ceil(tracks per nonant-event at the 99.9 % point / 162) (one track per clock; one event per
TFP every 450 ns at 360 MHz); devices: VU13P 1,728,000 LUTs, 3,456,000 FFs, 12,288 DSP48E2, 2,688 BRAM36, 1,280 URAM.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encoders as EN  # noqa: E402
import tqcommon as C  # noqa: E402

VU13P = {"LUT": 1_728_000, "FF": 3_456_000, "DSP": 12_288, "BRAM36": 2_688, "URAM": 1_280}
CLOCKS_PER_EVENT = 162           # 450 ns at 360 MHz
PACK = 1.75
NK = 9


def net_layers(rec):
    H1, H2 = rec["trunk"]
    L = [("trunk0", rec["n_in"], H1, True), ("trunk1", H1, H2, True)]
    if rec["widths"]:
        L.append(("widths", H2, len(rec["widths"]), False))
    if rec["corrections"]:
        L.append(("corrections", H2, len(rec["corrections"]), False))
    if rec["start"]:
        L += [("start1", H2 + 1, rec["start_hidden"], True), ("start2", rec["start_hidden"], NK, False)]
    return L


def net_cost(rec, bits, n_log, n_lin):
    L = net_layers(rec)
    n_bin = rec["n_binary_inputs"]
    H1 = rec["trunk"][0]
    dense = sum(a * b for _, a, b, _ in L)
    dsp_m = dense - n_bin * H1 + 11                    # + the bend residual's products
    add = (dense - n_bin * H1) * (2 * bits + 2) + n_bin * H1 * (bits + 2)
    act = sum(b * 2 * bits for _, a, b, h in L if h)
    gates = n_bin * H1 * bits / 2
    enc = n_log * 60 + n_lin * 2 * bits + 11 * 16
    ro = (8 + 8) * 24 if rec["start"] else 0
    lut = add + act + gates + enc + ro

    def lat(lpc):
        def layer(fan, hidden):
            return 3 + math.ceil(math.ceil(math.log2(fan + 1)) / lpc) + (1 if hidden else 0)
        pre = 3 + (4 if lpc == 1 else 2)
        trunk = sum(layer(a, h) for nm, a, b, h in L if nm.startswith("trunk"))
        outs = [layer(a, h) for nm, a, b, h in L if nm in ("widths", "corrections")]
        st = sum(layer(a, h) for nm, a, b, h in L if nm.startswith("start"))
        if rec["start"]:
            st += math.ceil(math.ceil(math.log2(NK)) / lpc) + 1
        return pre + trunk + max(outs + [st])

    trunk_clk = lat(1) - 7
    ff = (add + sum(b * bits for _, a, b, h in L if h) + rec["n_in"] * bits * 3 + (bits * trunk_clk if rec["start"] else 0))
    return {"bits": bits, "mults_dense": dense, "mults_dsp": dsp_m, "dsp_unpacked": dsp_m, "dsp_packed": math.ceil(dsp_m / PACK),
            "lut": round(lut), "ff": round(ff), "bram36": 0, "clocks_conservative": lat(1), "clocks_optimistic": lat(2),
            "lut_breakdown": {"adder_trees": round(add), "activations": act, "and_gates": round(gates), "encoders": enc,
                              "start_readout": ro}}


def da4ml_cost(export):
    """Measured with da4ml (cost = adder bits, about LUTs; depth = adder levels): every layer as a constant matrix of
    its exact fixed-point weights (8-bit integer codes x the column's power-of-two exponent), inputs on their own
    fixed-point grids (encoded inputs: signed b bits; hidden activations: unsigned b bits after ReLU)."""
    try:
        from da4ml.cmvm import solve
        from da4ml.cmvm.types import QInterval
    except Exception as e:                     # noqa: BLE001
        return {"error": repr(e)}
    b = export["q"]
    fin0 = b - np.asarray(export["in_int"])
    fd = b - np.asarray(export["d0_int"])
    act = export["act_int"]
    out, tot_cost = {}, 0.0
    for name, e in export["layers"].items():
        Wint = np.asarray(e["W_int"], np.float64)              # (n_out, n_in)
        fw = np.asarray(e["w_frac"], np.float64)
        K = (Wint * 2.0 ** (-fw[None, :])).T                   # (n_in, n_out)
        if name == "trunk0":
            q = [QInterval(-2.0 ** (b - 1 - f), (2.0 ** (b - 1) - 1) * 2.0 ** -f, 2.0 ** -f) for f in fin0]
        elif name in ("trunk1", "widths", "corrections"):
            src = "trunk1" if name != "trunk1" else "trunk0"
            f = b - act[src]
            q = [QInterval(0.0, (2.0 ** b - 1) * 2.0 ** -f, 2.0 ** -f)] * K.shape[0]
        elif name == "start1":
            f = b - act["trunk1"]
            q = [QInterval(0.0, (2.0 ** b - 1) * 2.0 ** -f, 2.0 ** -f)] * (K.shape[0] - 1)
            q.append(QInterval(-2.0 ** (b - 1 - fd[0]), (2.0 ** (b - 1) - 1) * 2.0 ** -fd[0], 2.0 ** -fd[0]))
        else:                                                  # start2
            f = b - act["start1"]
            q = [QInterval(0.0, (2.0 ** b - 1) * 2.0 ** -f, 2.0 ** -f)] * K.shape[0]
        try:
            sol = solve(K, qintervals=q, adder_size=1, search_all_decompose_dc=False)
            c, l = float(sol.cost), float(max(sol.latency))
        except Exception as ex:                # noqa: BLE001
            out[name] = {"error": repr(ex)}
            continue
        out[name] = {"adder_bits": c, "adder_depth": l, "shape": list(K.shape)}
        tot_cost += c
    out["total_adder_bits"] = tot_cost
    return out


def tracks_per_nonant(Z, extra=None):
    m = np.isin(Z["role"], (0, 1)) & (Z["sample"] == 0)
    if extra is not None:
        m &= extra
    key = Z["evkey"][m] * 10 + Z["phiSector"][m].astype(np.int64)
    _, cnt = np.unique(key, return_counts=True)
    nev = len(np.unique(Z["evkey"][m]))
    full = np.zeros(nev * 9, int)
    full[:len(cnt)] = cnt                       # nonant-events without tracks count as 0
    q = np.quantile(full, [0.5, 0.99, 0.999])
    return {"nonant_events": int(len(full)), "mean": float(full.mean()), "median": float(q[0]), "q99": float(q[1]),
            "q999": float(q[2]), "max": int(full.max()), "n_over_162": int((full > CLOCKS_PER_EVENT).sum()),
            "share_over_162": float((full > CLOCKS_PER_EVENT).mean())}


def pct(x, k):
    return {"VU13P_%": 100 * x / VU13P[k], "Apollo_%": 100 * x / (2 * VU13P[k])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nets", nargs="*", default=[])
    ap.add_argument("--da4ml", action="store_true", help="also run da4ml's solver on each 8-bit network (memory-heavy)")
    ap.add_argument("--out", default="cost")
    a = ap.parse_args()
    z = np.load(os.path.join(C.OUT, C.FEAT))
    Z = {k: z[k] for k in ("role", "sample", "evkey", "phiSector") + (("chain",) if "chain" in z.files else ())}
    names = list(z["names"]) + ["abs_d0"]
    rate = tracks_per_nonant(Z)
    copies = max(1, math.ceil(rate["q999"] / CLOCKS_PER_EVENT))
    res = {"rate": rate, "copies_per_apollo": copies, "nets": {}, "forests": {}}
    if "chain" in Z:                       # _OTBRGBL: the separate layout's networks see one chain each
        res["rate_per_chain"] = {nm: tracks_per_nonant(Z, Z["chain"] == ch) for ch, nm in ((0, "prompt"), (1, "displaced"))}
        C.log("rate per chain", json.dumps(res["rate_per_chain"]))
    for pre in a.nets:
        runs = sorted(r for r in glob.glob(os.path.join(C.OUT, "models", pre + "_seed*")) if os.path.exists(os.path.join(r, "record.json")))
        if not runs:
            continue
        rec = json.load(open(os.path.join(runs[0], "record.json")))
        kinds = [EN.kind_of(n) for n in rec["inputs"]]
        enc = json.load(open(os.path.join(runs[0], "encoders.json")))["enc"]
        n_log = sum(k != "lin" for k in kinds) + 1                        # + |d0|
        n_lin = sum(k == "lin" and not b for k, b in zip(kinds, enc["binary"]))
        e = {"trunk": rec["trunk"], "K": rec["start_hidden"], "widths": rec["widths"], "corrections": rec["corrections"],
             "n_in": rec["n_in"], "n_binary": rec["n_binary_inputs"], "n_log": n_log, "n_lin": n_lin}
        for bits in (8, 6):
            c = net_cost(rec, bits, n_log, n_lin)
            c["per_apollo"] = {k: c[kk] * copies for k, kk in (("dsp_packed", "dsp_packed"), ("dsp_unpacked", "dsp_unpacked"),
                                                                 ("lut", "lut"), ("ff", "ff"))}
            c["pct"] = {"dsp_packed": pct(c["dsp_packed"] * copies, "DSP"), "dsp_unpacked": pct(c["dsp_unpacked"] * copies, "DSP"),
                        "lut": pct(c["lut"] * copies, "LUT"), "ff": pct(c["ff"] * copies, "FF")}
            exp = os.path.join(runs[0], f"export_qat{bits}.json")
            if a.da4ml and bits == 8 and os.path.exists(exp):
                c["da4ml_measured"] = da4ml_cost(json.load(open(exp)))
            e[f"b{bits}"] = c
        res["nets"][pre] = e
    for t in sorted(glob.glob(os.path.join(C.OUT, "trees", f"clean_*{C.TAG}"))):
        rec = json.load(open(os.path.join(t, "record.json")))
        nodes = rec["split_nodes"]
        clk = 12 if rec["depth"] == 3 else 13
        lut = nodes * 12
        ff = nodes + rec["rounds"] * 12
        res["forests"][os.path.basename(t)] = {"comparators": nodes, "lut": lut, "ff": ff, "dsp": 0, "clocks": clk,
                                              "per_apollo_lut": lut * copies, "pct_lut": pct(lut * copies, "LUT"),
                                              "pct_ff": pct(ff * copies, "FF")}
    json.dump(res, open(os.path.join(C.OUT, f"{a.out}.json"), "w"), indent=1)
    C.log(json.dumps({"rate": rate, "copies": copies}))


if __name__ == "__main__":
    main()
