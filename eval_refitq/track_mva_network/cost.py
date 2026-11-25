"""Desk cost of the shared networks [estimated], per size and number format, against the trees.

  python cost.py -> OUT/cost.json and markdown tables on stdout

Counting (one network instance; a fully pipelined instance takes one track per clock):
- multiplications per track: every weight once (dense, the recipe's skip from the nine variances included); "DSP"
  without the products with a binary input (16 crossed / attached flags: an AND gate); plus the cumulative form's reads
  between knots (disc crossings: up to 6 x 2);
- DSPs at 1.93 tracks per clock, one multiplication per DSP per clock: 1.93 x the DSP multiplications (the task's rule;
  two instances at one track per clock each would need 2 x);
- LUTs, architecture A (adder trees in LUTs, lowest latency): an adder tree of fan-in N has N adders with the bias; their
  average width is about 2b + 2 bits (2b at the leaves, 2b + log2 N at the root), 1 LUT per bit; an AND gate of b/2
  LUTs per product with a binary input; ReLU, rounding and saturation 2b per hidden neuron; the input encoders (Mitchell
  log2: priority encoder and shifter, about 60 LUTs per log-encoded input; centring and saturation 2b per other
  non-binary input); the start-radius read-out (12 absolute values, a 13-term parallel prefix sum of 24 adders, 12
  interpolation adders, 24 bits each); x 1.93;
- architecture B (sums in the DSPs' own post-adders, cascades of 8): adder LUTs / 8, +8 clocks per layer;
- LUTs if every multiplication went to LUTs instead (constant-coefficient multipliers, 15-30 LUTs at 8 bits, 8-12 at 6
  bits: the previous study's figures), x 1.93 (architecture A otherwise);
- latency, clocks at 240 MHz, the longer of the two paths (trunk -> six outputs; trunk -> start-radius hidden -> knots
  -> prefix sum -> interpolation): per dense layer a 3-clock DSP multiply, the adder tree at one level per clock
  (conservative) or two (optimistic), 1 clock for ReLU and rounding; the input encoders 4 / 2 clocks.
Trees (the task's figures): 4,180 + 2,220 comparators, about 50-80 thousand LUTs at 12 LUTs per comparator, 12-23
clocks, no DSPs.
"""
from __future__ import annotations

import json
import math

import encoders as EN
import snet

SIZES = {1500: ((12, 12), 8), 3000: ((26, 16), 12), 6000: ((48, 24), 16), 12000: ((96, 32), 24)}
TRACKS_PER_CLOCK = 1.93
N_KNOTS = 13
N_SKIP = 9
LUT_MULT = {8: (15, 30), 6: (8, 12)}
CASCADE = 8


def layers(n_in, trunk, n_q, K, n_d0=0):
    H1, H2 = trunk
    out = [("trunk0", n_in, H1, True), ("trunk1", H1, H2, True)]
    if n_q:
        out.append(("six", H2 + N_SKIP, n_q, False))
    if K:
        out += [("start1", H2 + n_d0, K, True), ("start2", K, N_KNOTS, False)]
    return out


def cost(size, bits, n_in, n_bin, n_log, n_q=12, d0=False, trunk=None, K=None, start=True):
    tr, k = SIZES.get(size, (trunk, K))
    tr, k = trunk or tr, K or k
    k = k if start else 0
    L = layers(n_in, tr, n_q, k, 2 if d0 else 0)
    dense = sum(a * b for _, a, b, _ in L) + (12 if k else 0)
    dsp_m = dense - n_bin * tr[0]
    add = sum(a * b for _, a, b, _ in L) * (2 * bits + 2)
    act = sum(b * 2 * bits for _, a, b, h in L if h)
    gates = n_bin * tr[0] * bits / 2
    enc = n_log * 60 + (n_in - n_bin - n_log) * 2 * bits
    ro = (12 + 24 + 12) * 24 if k else 0
    lutA = TRACKS_PER_CLOCK * (add + act + gates + enc + ro)
    lutB = TRACKS_PER_CLOCK * (add / CASCADE + act + gates + enc + ro)
    lut_mult = [round(lutA + TRACKS_PER_CLOCK * dsp_m * x) for x in LUT_MULT[bits]]

    def lat(lpc, cascade=0):
        def layer(fan, hidden):
            tree = math.ceil(math.log2(fan / cascade + 1)) if cascade else math.ceil(math.log2(fan + 1))
            return 3 + cascade + math.ceil(tree / lpc) + (1 if hidden else 0)
        enc_c = 4 if lpc == 1 else 2
        trunk_c = sum(layer(a, h) for nm, a, b, h in L if nm.startswith("trunk"))
        six_c = sum(layer(a, h) for nm, a, b, h in L if nm == "six")
        st_c = sum(layer(a, h) for nm, a, b, h in L if nm.startswith("start"))
        if k:
            st_c += math.ceil(math.ceil(math.log2(N_KNOTS)) / lpc) + 3 + 1
        return enc_c + trunk_c + max(six_c, st_c)

    return {"size": size, "bits": bits, "trunk": list(tr), "start_hidden": k, "d0_late": d0, "mults_dense": dense,
            "mults_dsp": dsp_m, "dsp": math.ceil(TRACKS_PER_CLOCK * dsp_m), "dsp_share_of_12288": TRACKS_PER_CLOCK * dsp_m / 12288,
            "lut_A": round(lutA), "lut_B_cascade8": round(lutB), "lut_if_multiplies_in_luts": lut_mult,
            "clocks_A": [lat(2), lat(1)], "clocks_B": [lat(2, CASCADE), lat(1, CASCADE)]}


def main():
    rec = json.load(open(snet.MODELS / "AAAA_alpha_beta_sets_s3000_d0none_hall_r2_seed1" / "record.json"))
    names = rec["inputs"]
    n_log = sum(EN.kind_of(n) != "lin" for n in names)
    n_bin = int(rec["n_binary_inputs"])
    rows = [cost(s, b, len(names), n_bin, n_log) for s in SIZES for b in (8, 6)]
    rows += [cost(s, b, len(names), n_bin, n_log, d0=True) for s in SIZES for b in (8, 6)]
    json.dump({"rows": rows, "n_log_inputs": n_log, "n_binary_inputs": n_bin}, open(snet.OUT / "cost.json", "w"), indent=1)
    print(f"inputs {len(names)}, binary {n_bin}, log-encoded {n_log}")
    print("| size: multiplications per track (dense / DSP) | bits | DSPs at 1.93 tracks per clock (share of 12,288) | LUTs, adder trees in LUTs | clocks | LUTs, sums in DSP cascades of 8 | clocks | LUTs if the multiplications go to LUTs |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows[:8]:
        print(f"| {r['mults_dense']:,} / {r['mults_dsp']:,} | {r['bits']} | {r['dsp']:,} ({r['dsp_share_of_12288']:.2f}) | {r['lut_A']:,} | "
              f"{r['clocks_A'][0]}-{r['clocks_A'][1]} | {r['lut_B_cascade8']:,} | {r['clocks_B'][0]}-{r['clocks_B'][1]} | "
              f"{r['lut_if_multiplies_in_luts'][0]:,}-{r['lut_if_multiplies_in_luts'][1]:,} |")


if __name__ == "__main__":
    main()
