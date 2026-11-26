"""Desk estimate of latency and resources per track-finding processor (PLAN.md section 8), from the measured inputs:
seeds per nonant-event (stage 1), slots per surface (slots.json), trained split nodes per forest, fit sizes and
per-nonant track counts (final_*.npz), coefficient sets addressed, stubs per nonant and surface.

  python -B cost.py      -> out/cost.json and printed tables.   [E] estimate, [M] measured, [L] looked up.
Basis (cited in the report):
- forest LUTs: 12 LUTs per trained split node (TRAINING_STUDY.md "Cost", the high-cost case of HARDWARE_ESTIMATE.md
  2.2); low-cost case 1.5 per node + 20 per tree;
- forest latency at 360 MHz: 50 x 3: 20-23 clocks, 20 x 3: 17-21 (TRAINING_STUDY.md stages 6 and 9);
- projection + fetch + differences + nearest slots: 29-41 clocks at 360 MHz, 10 DSPs per surface, 1.25k LUTs per slot
  (TRAINING_STUDY.md stage 5: 60k LUTs, 160 DSPs per unit of 2 pipelines, 8 surfaces, 24 slots);
- latency basis: multiply stage 3 clocks; adder level / compare / mux 1; choice-tree level 2; memory read 2
  (ALGORITHM.md section 11).
"""
from __future__ import annotations

import json
import math
import os

import numpy as np

import otcommon as C

APOLLO = {"LUT": 2 * 1_728_000, "DSP": 2 * 12_288, "BRAM36": 2 * 2_688, "URAM": 2 * 1_280}
LUT_GUIDE = 0.70


def forest_luts(nodes, ntrees, case="high"):
    return 12 * nodes if case == "high" else 1.5 * nodes + 20 * ntrees


def main():
    st1 = json.load(open(os.path.join(C.OUT, "stage1_report.json")))
    n999 = st1["sizing (TTbar 1,2,3,5,7,8)"]["seeds"]["q999"]
    nmax = st1["sizing (TTbar 1,2,3,5,7,8)"]["seeds"]["max"]
    slots = json.load(open(os.path.join(C.OUT, f"slots{C.T}.json")))
    names = ["L1", "L2", "L3", "L4", "L5", "L6", "D1", "D2", "D3", "D4", "D5"]
    k = {nm: slots[nm]["slots"] for nm in names}
    ksum = sum(k.values())
    # fit sizes and track counts from the validation final file
    fin = {}
    for nt in (50, 20):
        fin.update(dict(np.load(os.path.join(C.OUT, f"{C.FINAL}_n{nt}_ttbar_f08.npz"), allow_pickle=True)))
    out = {"inputs": {"seeds_q999": n999, "seeds_max": nmax, "slots": k, "slots_sum": ksum}}
    rows = []
    for nt in (50, 20):
        nodes = json.load(open(os.path.join(C.OUT, f"rk_n{nt}{C.T}_nodes.json")))
        nodes = {int(a): b for a, b in nodes.items()}
        ndf = fin[f"n{nt}_ndf_hist"]
        cdf = np.cumsum(ndf) / ndf.sum()
        m999 = int(np.searchsorted(cdf, 0.999))
        nk = fin[f"n{nt}_nk_hist"]
        nk_valid = nk[2:]
        cdfk = np.cumsum(nk_valid) / nk_valid.sum()
        n999k = int(np.searchsorted(cdfk, 0.999)) + 2
        out_tr = fin[f"n{nt}_out_per_nonant"]
        acc_tr = fin[f"n{nt}_acc_per_nonant"]
        dr_cells = int(np.quantile(acc_tr, 0.999))
        lut_inst = sum(k[names[s - 1]] * forest_luts(nodes.get(s, 0), nt) for s in range(1, 12))
        lut_inst_low = sum(k[names[s - 1]] * forest_luts(nodes.get(s, 0), nt, "low") for s in range(1, 12))
        for f_mhz, clocks in ((240, 108), (360, 162)):
            npipe = math.ceil(n999 / clocks)
            npipe_max = math.ceil(nmax / clocks)
            # fit DSPs per pipeline (nominal layout: every option's parameters in parallel), m and surfaces at 99.9 %
            m, ns = m999, n999k
            nps = max(0, m - ns)                  # PS surfaces (2 coordinates)
            n2s = ns - nps
            removal = nps * 6 + n2s * 2
            corr = nps * 8 + n2s * 4
            fit_dsp = 2 * (m * m + m + 4 * m + removal + corr)
            proj_dsp = 10 * 11 + 2 * ksum + 1 * ksum       # projection, differences, bend prediction
            dsp_pipe = fit_dsp + proj_dsp
            lut_pipe = lut_inst + 1250 * ksum + 10_000      # forests + slot filling + fit / choice logic
            lut_pipe_low = lut_inst_low + 1250 * ksum + 10_000
            dr_luts = dr_cells * 800 + 20_000
            r = {"ntrees": nt, "MHz": f_mhz, "pipelines": npipe, "pipelines_at_max_event": npipe_max,
                 "forest_instances": npipe * ksum, "LUT_forests": npipe * lut_inst, "LUT_total": npipe * lut_pipe + dr_luts,
                 "LUT_total_lowcost": npipe * lut_pipe_low + dr_luts, "DSP_total": npipe * dsp_pipe,
                 "fit_coords_q999": m, "fit_surfaces_q999": ns, "DSP_fit_per_pipe": fit_dsp,
                 "DR_cells": dr_cells, "tracks_out_per_nonant_q999": int(np.quantile(out_tr, 0.999))}
            r["LUT_frac"] = r["LUT_total"] / APOLLO["LUT"]
            r["LUT_frac_lowcost"] = r["LUT_total_lowcost"] / APOLLO["LUT"]
            r["DSP_frac"] = r["DSP_total"] / APOLLO["DSP"]
            rows.append(r)
    out["rows"] = rows
    json.dump(out, open(os.path.join(C.OUT, f"cost{C.T}.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
