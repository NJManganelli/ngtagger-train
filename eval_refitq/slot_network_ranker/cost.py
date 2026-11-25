"""Desk cost of the per-slot networks [estimated]: multiplications, DSPs, LUTs for adders and activations, the LUT
alternative for the multiplications, and latency, at one track per clock per link (2 pipelines per processor).

Counting (two-step form, slots 8 / 4 / 8 / 4 in each step: 48 slot evaluations per pipeline):
- per slot: the 6 per-slot inputs into the first layer, then the hidden layers and the output;
- per (track, surface), once: the first layer's context part (the same for every slot of the surface): 19 numeric
  inputs in step 1, 26 in step 2 (step-1 outputs added), times the first layer's width; the 8 binary inputs (7 hit
  pattern bits, "has outer cluster") select a weight (a multiplexer and an adder), no multiplication;
- dense count (every input multiplied in every slot, as a plain dense layer would) for reference.
LUT figures use the hardware document's adder cost (a 16-bit subtraction about 16 LUTs: 1 LUT per bit), 20-bit
accumulation adders, 10 LUTs per ReLU with saturation and rounding to the activation width.
"""
from __future__ import annotations

import json
import math

SIZES = {"28": (4,), "56": (8,), "102": (8, 6), "198": (16, 6), "394": (24, 10)}
N_SLOT, CTX_NUM, CTX_BIN, N_IN_DENSE = 6, {1: 19, 2: 26}, 8, {1: 33, 2: 40}
SLOTS_PER_STEP, SURF_PER_STEP, PIPES, DSP_DEVICE, LUT_DEVICE = 24, 4, 2, 12288, 1_728_000
ADD_LUT, RELU_LUT = 20, 10
TREE_CLOCKS = {"3x20": 3 + 5 + 2, "4x50": 4 + 6 + 2}                      # depth + ceil(log2 trees) + 2 (hardware document)
LUT_MULT = {"w8 x i12": (20, 40), "w6 x i12": (10, 25), "w8 x i8": (15, 30), "w6 x i6": (8, 12), "a8 x w8": (15, 30),
            "a6 x w6": (8, 12)}


def per_slot(h):
    dims = (N_SLOT,) + h + (1,)
    return sum(a * b for a, b in zip(dims[:-1], dims[1:]))


def dense(h, step):
    dims = (N_IN_DENSE[step],) + h + (1,)
    return sum(a * b for a, b in zip(dims[:-1], dims[1:]))


def latency(h):
    """Clocks of one network: per layer a DSP multiply (3), the adder tree (one level per clock), ReLU and rounding
    (1, hidden layers). First layer: 6 products + the context term."""
    terms = [N_SLOT + 1] + [x + 1 for x in h]
    clk = 0
    for j, n in enumerate(terms):
        clk += 3 + math.ceil(math.log2(n)) + (1 if j < len(terms) - 1 else 0)
    return clk


def latency_cascade(h):
    """Clocks with the sums done inside the DSP slices (multiply-add cascade, no adder LUTs): per layer one clock
    per term after a 3-clock multiply, plus ReLU and rounding (1)."""
    terms = [N_SLOT + 1] + [x + 1 for x in h]
    return sum(3 + n + (1 if j < len(terms) - 1 else 0) for j, n in enumerate(terms))


def cost(size):
    h = SIZES[size]
    ps = per_slot(h)
    ctx = {s: CTX_NUM[s] * h[0] for s in (1, 2)}
    mult_pipe = 2 * SLOTS_PER_STEP * ps + SURF_PER_STEP * (ctx[1] + ctx[2])
    dsp = PIPES * mult_pipe
    # LUTs: one adder per product into its sum (+ the context term per first-layer neuron), ReLU per hidden neuron
    lut_slot = ADD_LUT * ps + RELU_LUT * sum(h)                          # one adder per product (bias/context included)
    lut_ctx = {s: ADD_LUT * (CTX_NUM[s] + CTX_BIN) * h[0] for s in (1, 2)}
    lut_pipe = 2 * SLOTS_PER_STEP * lut_slot + SURF_PER_STEP * (lut_ctx[1] + lut_ctx[2])
    lut = PIPES * lut_pipe
    first = N_SLOT * h[0]
    hidden_mults = ps - first
    lut_mult = {}
    for wb, (lo, hi) in (("8 bits, 12-bit inputs", (20, 40)), ("6 bits, 12-bit inputs", (10, 25))):
        ha = LUT_MULT["a8 x w8"] if wb.startswith("8") else LUT_MULT["a6 x w6"]
        n1 = PIPES * (2 * SLOTS_PER_STEP * first + SURF_PER_STEP * (ctx[1] + ctx[2]))
        n2 = PIPES * 2 * SLOTS_PER_STEP * hidden_mults
        lut_mult[wb] = [n1 * lo + n2 * ha[0], n1 * hi + n2 * ha[1]]
    return {"hidden": list(h), "per_slot": ps, "per_slot_dense": {str(s): dense(h, s) for s in (1, 2)},
            "context_per_track_surface": {str(s): ctx[s] for s in (1, 2)}, "per_pipeline": mult_pipe,
            "per_processor": dsp, "dsp_share": dsp / DSP_DEVICE,
            "per_processor_dense": PIPES * SLOTS_PER_STEP * (dense(h, 1) + dense(h, 2)),
            "lut_adders_activations": lut, "lut_adders_share": lut / LUT_DEVICE,
            "lut_if_all_multiplies_in_luts": lut_mult, "clocks_per_network": latency(h),
            "chain_clocks_minus_trees": {k: 2 * (latency(h) - v) for k, v in TREE_CLOCKS.items()},
            "lut_activations_only_dsp_cascade": PIPES * 2 * SLOTS_PER_STEP * RELU_LUT * sum(h),
            "clocks_per_network_dsp_cascade": latency_cascade(h),
            "chain_clocks_minus_trees_dsp_cascade": {k: 2 * (latency_cascade(h) - v) for k, v in TREE_CLOCKS.items()}}


if __name__ == "__main__":
    out = {s: cost(s) for s in SIZES}
    print(json.dumps(out, indent=1))
