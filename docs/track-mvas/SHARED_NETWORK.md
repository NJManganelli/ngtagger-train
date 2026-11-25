# One shared network for the seven track MVAs: network_seedlessRefit, and network_BRGBL (from 2026-11-24 evening)

> Sets of cluster combinations carry plain names since 2026-11-25; see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`. The model directory `models_sep/brgbl_sep_*_inner3x3_*` keeps the old handle.

2026-11-24, 19:00 CST (work of 2026-11-22 and 2026-11-24). Placeholder angles and a stand-in cluster network: nothing
here is a statement about the detector. AAAA in full; the ruled design in all six detector scenarios. Numbers are **measured** unless marked
**[estimated]** (all costs). "Paired error": the tree report's event bootstrap on the same test tracks. It does not
include training randomness; the seed spread does.

Added 2026-11-24, 22:10 CST: regressing the five track parameters as a complement to the fixed-coefficient fit. See
the section "Regressing the five track parameters".

Added 2026-11-24, 23:59 CST: **the track MVAs_BRGBL**, trained on BR-GBL tracks, with the five corrections in the
joint network. See the section "Track MVAs_BRGBL", directly after the Final block. Postfixes from now on name the tracks a
model reads: `_BRGBL`, `_seedlessRefit`, `_OT`, `_OTextended`. Every earlier model, table and section here is
`_seedlessRefit` unless marked otherwise.

Rulings applied (physicist, 2026-11-22):
- the start-radius MVA reads the common list plus |d0| and |d0| / σ(d0), the only input difference from the other
  six; the six never see the pair;
- the combined design (distilled network + the clean MVA as small trees);
- three placements of the start-radius MVA;
- (superseded 2026-11-24) the earlier cost unit, "each time slice has two track pipelines at 1.93 tracks per clock".
  It is replaced by one eta sector (one or two input links). This document now gives multiplications per track,
  LUTs per copy of each forest, and clocks. DSPs and units per board are in
  `doc-archive/br-gbl/TRAINING_STUDY.md`, "Final resource tables".

## Final_seedlessRefit: network_seedlessRefit + trees_seedlessRefit (2026-11-24, 19:00 CST)

**The ruled design** (physicist, 2026-11-22 and 2026-11-24):
- **Clean-track MVA as trees** on the common list:
  - the present 100 trees × depth 3 per window (696 comparators each);
  - or 100 × 4, measured better at no latency cost.
  - Not chosen yet.
- **The other six in one shared network:** six outputs (d0, z0, tanL, 1/R, φ widths and the start-radius MVA).
  - The start-radius output reads |d0| beside the d0 variance after the shared layers; the five never see them.
  - Distilled from the trees at share 0.5.
  - 1,554 multiplications per track (1,338 needing a DSP), 8-bit fixed point.

**Measured: network_seedlessRefit against each scenario's seven present tree models_seedlessRefit, 13 comparisons, paired.** The start-radius reference is
its trees on the common list + the pair.

| scenario | float | 8 bits | 6 bits | better than the trees on | start-radius vs its trees (pair / former inputs) |
|---|---|---|---|---|---|
| AAAA | not worse | not worse | worse: displaced z0 (−0.073 ± 0.030) | prompt 1/R (+0.007 ± 0.002) | +0.0003 ± 0.0007 / −0.0008 ± 0.0005 |
| IAAA | worse: prompt d0 (−0.0023 ± 0.0008) | worse: prompt d0 (−0.0027 ± 0.0008) | worse: prompt d0 (−0.0032 ± 0.0009) | prompt 1/R (+0.006), prompt tanL (8, 6 bits) | +0.0003 ± 0.0005 / −0.0017 ± 0.0005 |
| AAII | not worse | not worse | not worse | prompt d0 (+0.004), prompt 1/R (+0.009), displaced d0 (+0.070) | −0.0000 ± 0.0006 / −0.0013 ± 0.0007 |
| AAAI | not worse | not worse | not run | prompt 1/R (+0.0076 ± 0.0012), prompt φ (+0.006 ± 0.002) | −0.0003 ± 0.0007 / −0.0015 ± 0.0006 |
| IAAI | worse: prompt d0 (−0.0028 ± 0.0009) | worse: prompt d0 (−0.0033 ± 0.0010) | not run | – | −0.0010 ± 0.0006 / −0.0014 ± 0.0006 |
| IIAA | worse: prompt d0 (−0.0031 ± 0.0007), prompt 1/R (−0.014 ± 0.002) | worse: prompt d0 (−0.0030 ± 0.0007), prompt 1/R (−0.013 ± 0.002) | not run | displaced d0 (+0.037 ± 0.016) | −0.0001 ± 0.0008 / −0.0023 ± 0.0007 |
| IAAA at about 3,000 multiplications (3,156; 2,480 needing a DSP) | not worse (prompt d0 −0.0014 ± 0.0007) | worse: prompt d0 (−0.0019 ± 0.0007) | not run | prompt 1/R, start-radius (+0.0013 ± 0.0005) | +0.0013 ± 0.0005 / −0.0007 ± 0.0005 |

- **With the 100 × 4 clean forest** the verdicts are the same in every scenario. It adds "better" on clean displaced
  in all six and on clean prompt in AAAA, IAAA and AAII (AAAA: +0.001 and +0.008).
- **Clean displaced-track check:** 0 by construction with the present trees. With 100 × 4 it is within errors in
  every scenario (prompt, particles at 0.1-1 mm: raw −0.019 to +0.047, corrected −0.023 to +0.024).
- **The scenarios without IL1 (IAAA, IAAI, IIAA) fail on prompt d0**, by −0.0023 to −0.0033 nats (about 2.5-3 % of
  that MVA's information). IIAA also fails on prompt 1/R (−0.013). The three with IL1 (AAAA, AAAI, AAII) pass at 8
  bits. This is an observation, not investigated.
- **IAAA capacity check** (the same design at about 3,000 multiplications, 3,156 per track of which 2,480 need a DSP):
  - prompt d0 improves from −0.0027 ± 0.0008 to −0.0019 ± 0.0007 at 8 bits, still beyond 2 errors;
  - in float it is −0.0014 ± 0.0007, within 2 errors;
  - so capacity explains part of the deficit, not all of it.
- **AAAA at 6 bits** fails on displaced z0, as found. The network-ensemble teacher is not rerun for it.
- **The start-radius output** matches its trees on the common list + the pair in all three scenarios. Against the
  trees with the former private inputs it is 0.0008-0.0017 short: beyond 2 errors in IAAA (every format) and in AAII
  in float. It reads |d0| beside the variance, not the ratio.

**Costs [estimated], per copy** (DSPs and units per board per eta sector: `doc-archive/br-gbl/
TRAINING_STUDY.md`, "Final resource tables"; the earlier per-time-slice figures below are superseded):

| block | multiplications per track (needing a DSP) | LUTs, one copy | clocks |
|---|---|---|---|
| six-output network, 8 bits | 1,554 (1,338) | about 33,600 (adder trees and activations) | 33-46 (start-radius path) |
| clean forest, present 100 × 3, both windows | 0 | 16,700 (1,392 comparators) | 12, beside the network |
| clean forest, 100 × 4, both windows | 0 | 34,700 (2,895 comparators) | 13, beside the network |
| for comparison: the present seven tree models | 0 | about 421,000 (8,367 comparators in the window forests + the start-radius forest at 12 thresholds) | 14 |

**What does not work (measured, AAAA):**
- a network clean output: short of the trees in the working point (class balance), and it fails the displaced-track
  check;
- the clean trees stacked on the network's outputs: they import the start-radius output's d0 information (−0.38 to
  −0.47 for clean tracks of particles 0.1-1 mm out);
- distillation only (share 1) at small sizes.

**Not done:**
- The ruled design at 6 bits with the network-ensemble teacher. That teacher passed AAAA at 6 bits in its pair-input
  form; it was not rerun with |d0| beside the variance.
- The FPGA build stages S0-S3 need a Linux host with Vivado/Vitis; they are listed in
  `doc-archive/fpga-build-scoping/SCOPING.md`, not attempted.

## Track MVAs_BRGBL: trained on tracks_BRGBL, the five parameter corrections in the joint network_BRGBL (2026-11-24, 22:30-23:59 CST)

**Why** (physicist, 2026-11-24, "a huge red flag"):
- The BR-GBL board design counted network_seedlessRefit and trees_seedlessRefit as its track-MVA stage. It quoted
  their output widths, information and resources.
- Both were trained on seedlessRefit tracks, which the BR-GBL board never produces.
- Here the track MVAs are trained on tracks_BRGBL, with inputs the board has.
- The existing models stay as the benchmark, relabelled `_seedlessRefit` in this document (labels only; no file
  renamed or overwritten).

Placeholder angles and a stand-in cluster network: nothing here is a statement about the detector. All numbers
**measured** except the costs **[estimated]**. Plan: `scratch_local/track_mva_shared_network/BRGBL_MVA_PLAN.md`
(written 22:36). It has three additions, each written before its trainings: follow-up 23:14, second step 23:26,
reference 23:47. Tables: `OUTB/tables_alpha_beta_AAAA_none_rkmx_out_d3_n50c_BRGBL.md`, with OUTB =
`/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl/`.

### Answer first_BRGBL

1. **tracks_BRGBL:** the recommended selection (ranker 50 trees × depth 3, broken-line step 1, inner top, second or skip, price
   100). It is recomputed on all 13 role files and checked:
   - against the price study's stored choices (48 arrays identical);
   - against its stored 9 combinations (the kept estimate equal to 10⁻¹⁵);
   - against its TTbar test line (b/c-daughter d0 / prompt z0 / displaced d0 cores 21.9 / 91.6 / 499 µm, exactly).
2. **trees_BRGBL** (the tree recipes unchanged, 20 trials) and **the six outputs of network_BRGBL**: the six are
   **not worse than trees_BRGBL on test at every size of the declared ladder and in both formats**.
   - They are better on prompt z0 width (+0.34 to +0.41 nats), prompt tanL and the start-radius loss (+0.0011 to
     +0.0019 from the 3,000 step).
   - On validation, displaced z0 is worse at 5 of 6 points. The trees' trials were chosen on those same validation
     tracks, so that comparison favours the trees.
3. **The six-output network_BRGBL alone at the ruled size (1,554 multiplications) does not pass against
   trees_BRGBL on test.** Prompt 1/R width −0.006 ± 0.002 nats and the start-radius loss −0.0014 ± 0.0005, both
   formats. So the ruled seedlessRefit design does not carry over to BR-GBL tracks unchanged.
   - Trained together with the five corrections (the declared joint form, any size), the same six pass (prompt 1/R
     −0.001 ± 0.002, start-radius −0.0002 ± 0.0004 at the 1,500 step). The correlated targets help the six, as the
     physicist expected.
4. **The five corrections inside the joint network: no single configuration passes both parts on test at 8 bits.**

   | configuration | multiplications (needing a DSP) | six against trees_BRGBL | five against the fit |
   |---|---|---|---|
   | declared, linear corrections (any size) | 1,714 (1,498) at the 1,500 step | pass | fail: b/c-daughter d0, z0, φ0 and tanL 40-190 % wider (their displaced-window correction is learned for badly fitted prompt tracks) |
   | F2, 3,000 step | 4,484 (3,824) | fail: prompt 1/R −0.007 ± 0.002 | **pass**: all five improved, none worse |
   | F2d (gradient stopped), 3,000 step | 4,484 (3,824) | **pass** | fail only on prompt z0 (+0.5 ± 0.2 %) |
   | F1, 6,000 step (the pick on validation, where it passes) | 6,614 (5,750) | pass | fail: z0 (prompt +0.8 %, b/c +6.3 %); passes in float |

   - With a private correction layer at the 1,500 step, the corrections take the trunk from the six: prompt 1/R
     −0.006 to −0.014 on test.
   - **Two declared models together pass both on test:** the declared joint network at the 1,500 step, with its
     linear correction outputs dropped in hardware (1,554 multiplications for its six), plus the separate correction
     network 16 × 16 (+1,888).
     - Together: 3,442 multiplications, 2,922 needing a DSP.
     - The six as in the first row. The five improve all five parameters, none worse (8 bits, TTbar test): d0
       −2.5 / +2.6 / −16.5 %, z0 +0.5 / +2.1 / −20.1 %, 1/R −16.5 / −16.7 / −26.9 %, φ0 −4.2 / −0.6 / −22.6 %, tanL
       +0.5 / +0.6 / −11.7 % (prompt / b/c daughters / displaced; −16.5 % displaced d0 etc. beyond 2 errors).
     - This is an observation on test. By the validation pick rule neither model is chosen: its six are worse on
       displaced z0 there, its five on prompt z0 (+0.9 %).
5. **The output word:** every _BRGBL output fits the 192-bit allocation at its width.
   - The MVA fields (clean logit 6 bits, widths 7, start logits 5) change their information by at most 0.7 % (of the
     validation pick's outputs).
   - The corrected parameters' cores and 95 % widths change by at most 0.8 % under the rounding; the fit alone up to
     1.2 %.
6. **The in-sample chain is a small effect.**
   - The own IL1 cluster is kept for 0.935 of the matched tracks on training files, 0.930 on validation and 0.932 on
     test.
   - The fit cores (train / validation / test): prompt z0 91.2 / 93.7 / 92.1 µm, b/c d0 21.5 / 24.0 / 21.9 µm.
   - The width pulls of trees_BRGBL agree within 1.5 % between training and validation.
   - Nothing was flagged.

### What was built

- **tracks_BRGBL** (`brgbl_chain.py`) → `OUTB/chain/AAAA_none_rkmx_out_d3_n50c/`, 193,276 tracks:
  - the step-2 forests applied again to the stored candidates of every file;
  - the 9 inner combinations and the kept one, kept with its clusters;
  - the final fit recomputed with a recorder: per track the coefficient set's covariance diagonal (the table entry,
    chapter 9's definition, built from the training files), the per-track model σ (a training weight only) and the
    table's Cov(x, x) diagonal;
  - the post-fit residuals, the kept clusters' angle differences to the fitted track, the board's crossings and
    windows, and the fitted track's crossing radii.
- **The common list_BRGBL** (`brgbl_inputs.py`), 81 inputs with both angles, one to one with the shared network's:
  - the OT block equal to the shared network's cache on its 11 files (largest relative difference 3 × 10⁻⁷);
  - the fit's parameters and shifts;
  - per surface: crossed, used, and sign(r)·(r/σ_noise)² of the post-fit residuals u, v and of the angle differences;
  - the window summaries;
  - Σ ln(table Cov(x, x) / σ_noise²);
  - the set covariance diagonal.
  - The definitions are in the plan, section 2. Every input is a board quantity; truth enters only the targets.
- **trees_BRGBL** (`brgbl_trees.py`):
  - the six heads per window (20 trials, the best by the validation width information): the clean-track
    trees_BRGBL (100 × 3) and the width teachers;
  - the start-radius forest (cumulative, 20 trials).
- **network_BRGBL** (`brgbl_net.py`): the ruled shape (|d0| beside the table d0 variance late into the start-radius
  output; distilled at 0.5 from the teachers_BRGBL), plus the five corrections:
  - declared: linear outputs of the trunk + the 4 signed shifts (z0, φ0, tanL, 1/R) late;
  - follow-up F1: a private hidden layer;
  - F2: F1 + the separate network's BR-GBL block late;
  - F2d: F2 with the corrections' gradient stopped at the shared layers.
  - Corrections loss: Huber δ = 1 of (correction − t) / σ_track, weight 5; no d0 value as an input.
- **The separate correction network_BRGBL** on the same tracks: reg_train.py's recipe with this chain as base.
- **The recipe as one command per scenario** (the angle × quantization sweep):
  `brgbl_mva.py all --detector AAAA --angles alpha_beta --quant none`. Today the chain exists for AAAA at full float
  only; brgbl_chain.py refuses other scenarios until the chain is rebuilt for them.

### The six outputs_BRGBL against trees_BRGBL (test, 8 bits)

Information, network minus trees, nats per track; start-radius: loss gain (positive = the network is better); `*`
beyond 2 paired errors (200 event resamples). The clean output is trees_BRGBL in both.

| network_BRGBL | multiplications (needing a DSP) | d0 p | z0 p | tanL p | 1/R p | φ0 p | d0 d | z0 d | tanL d | 1/R d | φ0 d | start-radius | verdict (11), test | validation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| declared, 1,500 step | 1,714 (1,498) | +0.007 ± 0.003 * | +0.376 ± 0.127 * | +0.050 ± 0.017 * | -0.001 ± 0.002 | +0.006 ± 0.004 | -0.010 ± 0.014 | +0.069 ± 0.052 | +0.012 ± 0.023 | +0.007 ± 0.031 | -0.001 ± 0.027 | -0.0002 ± 0.0004 | not worse; better: d0 prompt, z0 prompt, tanL prompt | worse: z0 displaced |
| declared, 3,000 step | 3,356 (2,888) | +0.002 ± 0.003 | +0.408 ± 0.129 * | +0.040 ± 0.023 | -0.000 ± 0.002 | -0.001 ± 0.003 | -0.016 ± 0.012 | +0.041 ± 0.053 | -0.001 ± 0.025 | +0.019 ± 0.035 | +0.008 ± 0.029 | +0.0011 ± 0.0004 * | not worse; better: z0 prompt, start | worse: z0 displaced |
| declared, 6,000 step | 6,286 (5,422) | +0.011 ± 0.005 * | +0.337 ± 0.125 * | +0.014 ± 0.016 | -0.002 ± 0.002 | +0.010 ± 0.004 * | -0.004 ± 0.011 | +0.060 ± 0.047 | +0.014 ± 0.019 | -0.006 ± 0.037 | +0.009 ± 0.028 | +0.0019 ± 0.0005 * | not worse; better: d0 prompt, z0 prompt, φ0 prompt, start | not worse |
| six-output network_BRGBL alone, 1,500 step | 1,554 (1,338) | +0.007 ± 0.004 * | +0.410 ± 0.130 * | +0.044 ± 0.021 * | -0.006 ± 0.002 * | +0.005 ± 0.003 | -0.007 ± 0.012 | +0.030 ± 0.052 | -0.006 ± 0.021 | -0.009 ± 0.033 | -0.037 ± 0.033 | -0.0014 ± 0.0005 * | worse: 1/R prompt, start; better: d0 prompt, z0 prompt, tanL prompt | worse: 1/R prompt, z0 displaced, start |
| F1 (K 16), 1,500 | 1,970 (1,754) | +0.004 ± 0.007 | +0.366 ± 0.122 * | +0.039 ± 0.021 | -0.013 ± 0.002 * | +0.005 ± 0.006 | -0.037 ± 0.014 * | +0.043 ± 0.058 | -0.019 ± 0.024 | -0.029 ± 0.041 | -0.040 ± 0.031 | +0.0005 ± 0.0004 | worse: 1/R prompt, d0 displaced; better: z0 prompt | worse: 1/R prompt, z0 displaced, tanL displaced |
| F1 (K 32), 1,500 | 2,386 (2,170) | +0.005 ± 0.006 | +0.368 ± 0.121 * | +0.008 ± 0.020 | -0.007 ± 0.003 * | +0.007 ± 0.005 | -0.017 ± 0.010 | -0.009 ± 0.063 | -0.041 ± 0.025 | +0.009 ± 0.023 | -0.013 ± 0.027 | -0.0001 ± 0.0005 | worse: 1/R prompt; better: z0 prompt | worse: 1/R prompt, z0 displaced, tanL displaced |
| F2 (K 16), 1,500 | 2,818 (2,602) | +0.003 ± 0.007 | +0.373 ± 0.132 * | +0.014 ± 0.022 | -0.012 ± 0.002 * | +0.004 ± 0.005 | -0.033 ± 0.014 * | -0.005 ± 0.060 | -0.024 ± 0.023 | -0.030 ± 0.028 | -0.028 ± 0.028 | -0.0002 ± 0.0005 | worse: 1/R prompt, d0 displaced; better: z0 prompt | worse: 1/R prompt, z0 displaced, tanL displaced |
| F1, 3,000 | 3,636 (3,168) | +0.002 ± 0.003 | +0.350 ± 0.119 * | +0.029 ± 0.022 | -0.009 ± 0.002 * | +0.006 ± 0.003 | -0.012 ± 0.013 | +0.020 ± 0.051 | -0.022 ± 0.023 | -0.013 ± 0.039 | -0.014 ± 0.026 | +0.0014 ± 0.0005 * | worse: 1/R prompt; better: z0 prompt, start | worse: 1/R prompt, z0 displaced |
| F1, 6,000 (validation pick) | 6,614 (5,750) | +0.010 ± 0.004 * | +0.369 ± 0.117 * | +0.015 ± 0.015 | +0.002 ± 0.002 | +0.005 ± 0.002 * | -0.020 ± 0.017 | -0.013 ± 0.080 | -0.037 ± 0.035 | +0.024 ± 0.037 | +0.003 ± 0.027 | +0.0017 ± 0.0005 * | not worse; better: d0 prompt, z0 prompt, φ0 prompt, start | not worse |
| F2, 3,000 | 4,484 (4,016) | +0.008 ± 0.004 * | +0.348 ± 0.120 * | +0.021 ± 0.021 | -0.007 ± 0.002 * | +0.006 ± 0.003 | -0.024 ± 0.017 | +0.057 ± 0.051 | -0.008 ± 0.025 | -0.022 ± 0.044 | -0.039 ± 0.033 | +0.0016 ± 0.0005 * | worse: 1/R prompt; better: d0 prompt, z0 prompt, start | worse: 1/R prompt, z0 displaced |
| F2, 6,000 | 7,462 (6,598) | +0.006 ± 0.003 * | +0.308 ± 0.129 * | +0.004 ± 0.018 | +0.001 ± 0.002 | +0.000 ± 0.004 | +0.003 ± 0.013 | +0.103 ± 0.056 | +0.038 ± 0.022 | +0.028 ± 0.032 | +0.006 ± 0.030 | +0.0019 ± 0.0004 * | not worse; better: d0 prompt, z0 prompt, start | worse: z0 displaced |
| F2d, 1,500 | 2,818 (2,602) | +0.006 ± 0.006 | +0.354 ± 0.119 * | +0.037 ± 0.022 | -0.006 ± 0.003 * | +0.008 ± 0.007 | -0.015 ± 0.012 | +0.017 ± 0.067 | -0.021 ± 0.020 | +0.001 ± 0.027 | -0.007 ± 0.028 | +0.0009 ± 0.0004 * | worse: 1/R prompt; better: z0 prompt, start | worse: 1/R prompt, z0 displaced, tanL displaced |
| F2d, 3,000 | 4,484 (4,016) | +0.003 ± 0.002 | +0.322 ± 0.123 * | +0.020 ± 0.023 | +0.004 ± 0.002 * | +0.005 ± 0.002 * | -0.011 ± 0.015 | +0.038 ± 0.038 | +0.000 ± 0.022 | +0.027 ± 0.027 | -0.003 ± 0.027 | +0.0014 ± 0.0004 * | not worse; better: z0 prompt, 1/R prompt, φ0 prompt, start | worse: z0 displaced |

**Absolute information, trees_BRGBL against trees_seedlessRefit (the benchmark, its own test events; not the same
tracks):**

| | d0 p | z0 p | tanL p | 1/R p | φ0 p | clean p | d0 d | z0 d | tanL d | 1/R d | φ0 d | clean d | start-radius loss |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| trees_BRGBL (TTbar 9, 10 + H→ττ 5) | 0.210 | 0.690 | 0.597 | 0.484 | 0.211 | 0.0554 | 1.119 | 1.247 | 0.870 | 0.954 | 0.603 | 0.386 | 0.1182 |
| trees_seedlessRefit (175 events) | 0.189 | 0.894 | 0.633 | 0.463 | 0.168 | 0.0431 | 1.058 | 1.301 | 0.523 | 0.893 | 0.289 | 0.483 | 0.1188 (common list + pair) |

network_seedlessRefit minus trees_seedlessRefit (the ruled design at 8 bits; Final block): not worse, better on prompt
1/R (+0.007). The regression of the five on the seedlessRefit base gained almost nothing (the earlier section).

### The five corrections_BRGBL against the fit alone (TTbar 9, 10, 8 bits)

Core change in %, prompt / b/c daughters / displaced; `*` beyond 2 paired errors. In brackets the validation verdict.

| network | multiplications (needing a DSP) | d0 | z0 | 1/R | φ0 | tanL | test: improved; worse | validation: pass? |
|---|---|---|---|---|---|---|---|---|
| joint declared, 1,500 step | 1,714 (1,498) | -1.0 * / +148.8 * / +8.8 | +0.7 / +97.4 * / +12.9 * | -5.5 * / -13.2 * / -9.2 * | -2.3 * / +57.9 * / +8.3 | -0.2 / +60.9 * / +0.8 | 1/R; d0 b/c daughters, z0 b/c daughters, z0 displaced, φ0 b/c daughters, tanL b/c daughters | no (d0 b/c daughters, z0 b/c daughters, z0 displaced, φ0 b/c daughters, tanL b/c daughters) |
| joint declared, 3,000 step | 3,356 (2,888) | -2.5 * / +141.8 * / +12.7 * | +0.6 / +187.4 * / +9.8 | -5.7 * / -12.6 * / -9.1 * | -3.1 * / +55.6 * / +6.9 | -0.2 / +75.1 * / +0.3 | 1/R; d0 b/c daughters, d0 displaced, z0 b/c daughters, φ0 b/c daughters, tanL b/c daughters | no (d0 b/c daughters, d0 displaced, z0 prompt, z0 b/c daughters, φ0 b/c daughters, tanL b/c daughters) |
| joint declared, 6,000 step | 6,286 (5,422) | -3.0 * / +170.3 * / +13.3 * | +0.5 / +173.0 * / +10.6 | -6.9 * / -12.5 * / -9.1 * | -3.9 * / +58.0 * / +9.4 * | -0.2 / +60.9 * / +1.6 | 1/R; d0 b/c daughters, d0 displaced, z0 b/c daughters, φ0 b/c daughters, φ0 displaced, tanL b/c daughters | no (d0 b/c daughters, d0 displaced, z0 prompt, z0 b/c daughters, z0 displaced, φ0 b/c daughters, tanL b/c daughters) |
| joint F1 (K 16), 1,500 | 1,970 (1,754) | -1.7 * / +11.8 * / -18.1 * | +0.4 / +3.0 / -23.4 * | -15.5 * / -18.8 * / -26.5 * | -3.4 * / +1.2 / -20.4 * | -1.0 * / +1.3 / -20.6 * | z0, 1/R, φ0, tanL; d0 b/c daughters | yes |
| joint F1 (K 32), 1,500 | 2,386 (2,170) | -2.3 * / +7.7 * / -15.5 * | +0.5 / +4.8 / -23.0 * | -15.7 * / -17.8 * / -24.2 * | -4.0 * / +1.6 / -25.2 * | -0.6 / +2.5 / -18.5 * | z0, 1/R, φ0, tanL; d0 b/c daughters | yes |
| joint F2 (K 16), 1,500 | 2,818 (2,602) | -3.5 * / +5.3 * / -17.1 * | +0.2 / +4.1 / -20.7 * | -10.5 * / -14.6 * / -20.5 * | -4.6 * / +0.5 / -18.8 * | -0.0 / +0.1 / -13.7 * | z0, 1/R, φ0, tanL; d0 b/c daughters | yes |
| joint F2d, 1,500 | 2,818 (2,602) | -4.1 * / +0.7 / -12.8 | +0.6 * / +2.3 / -23.8 * | -11.3 * / -16.8 * / -20.2 * | -5.4 * / -1.7 / -21.6 * | +0.2 / +0.6 / -13.2 * | d0, 1/R, φ0, tanL; z0 prompt | no (z0 prompt) |
| joint F1, 3,000 | 3,636 (3,168) | -2.0 * / +6.3 * / -16.2 * | +0.7 / +4.5 / -14.0 | -15.4 * / -14.4 * / -27.2 * | -3.8 * / +1.0 / -20.6 * | -0.0 / +2.1 / -17.0 * | 1/R, φ0, tanL; d0 b/c daughters | yes |
| joint F2, 3,000 | 4,484 (4,016) | -2.3 * / +2.6 / -17.4 * | +0.3 / +1.4 / -19.2 * | -13.3 * / -8.3 * / -23.9 * | -3.9 * / -3.1 / -18.8 * | -0.2 / -1.9 / -14.9 * | d0, z0, 1/R, φ0, tanL; none | yes |
| joint F2d, 3,000 | 4,484 (4,016) | -3.2 * / +2.2 / -14.9 * | +0.5 * / +1.5 / -18.4 * | -8.8 * / -2.5 / -18.4 * | -4.3 * / -1.9 / -18.2 * | +0.1 / +0.8 / -17.4 * | d0, 1/R, φ0, tanL; z0 prompt | yes |
| joint F1, 6,000 (validation pick) | 6,614 (5,750) | -2.1 * / +3.7 / -14.9 * | +0.8 * / +6.3 * / -15.6 * | -15.1 * / -15.8 * / -25.6 * | -3.5 * / +0.5 / -20.1 * | -0.2 / +3.4 / -13.9 * | d0, 1/R, φ0, tanL; z0 prompt, z0 b/c daughters | yes |
| joint F2, 6,000 | 7,462 (6,598) | -3.2 * / +6.7 * / -19.0 * | +1.0 * / +3.3 / -22.3 * | -15.2 * / -11.3 * / -26.0 * | -4.7 * / -0.4 / -20.7 * | +0.5 / -2.7 / -14.5 * | 1/R, φ0, tanL; d0 b/c daughters, z0 prompt | yes |
| separate 16 × 16 (+ the six-output network) | +1,888 (1,584) | -2.5 * / +2.6 / -16.5 * | +0.5 / +2.1 / -20.1 * | -16.5 * / -16.7 * / -26.9 * | -4.2 * / -0.6 / -22.6 * | +0.5 / +0.6 / -11.7 * | d0, z0, 1/R, φ0, tanL; none | no (z0 prompt) |
| separate 32 × 16, no angles | +3,104 (2,496) | -2.8 * / +8.7 * / -19.1 * | +0.4 * / +2.6 / -20.0 * | -19.5 * / -19.1 * / -31.2 * | -4.6 * / +1.4 / -23.1 * | +0.5 / -0.1 / -11.5 * | 1/R, φ0, tanL; d0 b/c daughters, z0 prompt | no (z0 prompt) |

The fit alone on these tracks (TTbar 9, 10; core): prompt d0 38.1 µm, prompt z0 91.6 µm, b/c-daughter d0 21.9 µm,
displaced d0 499 µm. That is the price study's price-100 line exactly (21.9 / 91.6 / 499 µm). Every value, error,
95 % width and RMS: `OUTB/tables_alpha_beta_AAAA_none_rkmx_out_d3_n50c_BRGBL.md`.

### Cost [estimated]

DSPs per unit = 2 pipelines × (multiplications needing a DSP) / packing at 8 bits (VP1802 DSP58 ÷ 3 to ÷ 2.5; VU13P
DSP48E2 ÷ 1.75). The board tables carry the six-output network at 1.93 × its multiplications, i.e. 861-1,033 /
1,476 per unit. Clocks: the 240 MHz layer model × 1.5.

| design | multiplications per track (needing a DSP) | DSPs per unit, VP1802 / VU13P | clocks at 360 MHz | test, 8 bits |
|---|---|---|---|---|
| six-output network_BRGBL alone | 1,554 (1,338) | 892-1,072 / 1,530 | 50-69 | the six fail (prompt 1/R, start-radius) |
| six-output part of the declared joint (1,500) + separate 16 × 16 (two networks) | 3,442 (2,922) | 1,948-2,338 / 3,340 | 50-69 (the separate one, 35-48, runs beside) | six pass; five pass |
| the same + separate 32 × 16 without angles | 4,658 (3,834) | 2,556-3,068 / 4,382 | 50-69 | five: b/c d0 and prompt z0 worse |
| joint F2, 3,000 step | 4,484 (3,824) | 2,550-3,060 / 4,372 | 53-72 | six fail (prompt 1/R); five pass |
| joint, declared (linear corrections), 1,500 step | 1,714 (1,498) | 1,000-1,200 / 1,712 | 50-69 | six pass; five fail (b/c) |
| joint F1, 1,500 step | 1,970 (1,754) | 1,170-1,404 / 2,006 | 50-69 | six fail (prompt 1/R) |
| joint F2d, 3,000 step | 4,484 (3,824) | 2,550-3,060 / 4,372 | 53-72 | six pass; five: prompt z0 +0.5 % |
| joint F1, 6,000 step (validation pick) | 6,614 (5,750) | 3,834-4,600 / 6,572 | 54-75 | six pass; five: z0 worse |

- **Against the separate correction network of the request** (+1,888 / +3,104 on the top choice): on this chain the
  same 16 × 16 adds 1,888 multiplications (1,584 needing a DSP) to the six-output network, and passes.
- **The joint forms at the 1,500 step add little** (+160 declared, +416 F1, +1,264 F2), but none passes.
  - The near-passing joint forms need the 3,000 or 6,000 trunk: +2,930 (F2 / F2d, 3,000) and +5,060 (F1, 6,000) over
    the 1,554.
  - They are not cheaper than the two networks (+1,888).
- **The 3,000 and 6,000 trunks also lengthen the six's path** by 3-6 clocks at 360 MHz.

### Output word (192-bit allocation) for the _BRGBL outputs

Information and its change from the rounding (test, nats per track): the validation pick's MVA outputs (F1, 6,000
step, 8 bits) and trees_BRGBL's clean output. Ranges are the 0.1-99.9 % points: the trees' on the training tracks,
the network's on the validation tracks.

| field | bits | prompt window: information / change | displaced window: information / change |
|---|---|---|---|
| clean logit (trees_BRGBL) | 6 | 0.0554 / −0.00007 (−0.12 %) | 0.3863 / −0.00033 (−0.09 %) |
| d0 width | 7 | 0.2198 / −0.00046 (−0.21 %) | 1.0988 / +0.0016 (+0.15 %) |
| z0 width | 7 | 1.0598 / −0.0022 (−0.21 %) | 1.2343 / −0.0007 (−0.06 %) |
| tanL width | 7 | 0.6115 / +0.0002 (+0.03 %) | 0.8324 / +0.0058 (+0.70 %) |
| 1/R width | 7 | 0.4861 / −0.0002 (−0.04 %) | 0.9784 / −0.0008 (−0.09 %) |
| φ0 width | 7 | 0.2163 / −0.0010 (−0.48 %) | 0.6062 / +0.0001 (+0.02 %) |
| start beyond 0.01 cm (logit) | 5 | 0.1651 / −0.00016 (−0.10 %), all tracks with a particle | |
| start beyond 0.1 cm (logit) | 5 | 0.1867 / −0.00022 (−0.12 %) | |
| start beyond the first crossing (logit) | 5 | 0.1326 / −0.00011 (−0.08 %) | |

- **Corrected parameters at their fields** (the same pick): the cores and 95 % widths change by −0.1 % to +0.8 %
  under the rounding (φ0 for b/c daughters the largest), about as for the fit (−0.3 % to +1.2 %).
- **Beyond the range:** z0 0.075 % (fit 0.067 %), 1/R 0.009 % (fit 0.022 %), d0 and tanL 0.
- So no field needs a new width.

### Choices the physicist might want to weigh

1. **The two-network design or a joint one.**
   - The joint forms that come close cost more (4,484-6,614 multiplications) than the two networks (3,442).
   - The forms of 1,500-step cost (1,714-2,818) either break b/c daughters (linear corrections) or the six (a private
     layer competes for the 12-wide trunk).
   - The two networks pass on test only when the six-output part is trained with the corrections as an auxiliary
     target: the declared joint's six. The six-output network trained alone fails on prompt 1/R and the start-radius
     loss.
   - A next step not run: the F2 / F2d forms between the 3,000 and 6,000 steps, or the six-output network alone at
     the 3,000 step.
   - What would change this: a joint form whose trunk carries the post-fit residuals as the separate network reads
     them (linear, signed), not only as signed χ². That would be a change of the common list for the six, so not done
     without a ruling.
2. **The six's validation verdicts are biased toward the trees.** The trees' 20 trials were chosen on the same
   validation tracks, so the validation pick rule is strict for every network. On test the six pass at every
   declared size.
3. **The joint pick on validation (F1, 6,000) fails on test at 8 bits** (z0). I report it as found, and do not
   switch to a test-based choice.
4. **The chain is in-sample on the training files** (accepted and quantified, section 7 of the plan). Out-of-fold
   choices would need both rankers, the windows, the candidates and the tables retrained per fold.
5. **The input mapping** (plan, section 2): per-surface pulls use the model's fitted measurement σ (a constant table),
   not a per-track residual covariance. Σ ln(S/σ²) uses the table's Cov(x, x) and has no angle part. The final
   variances are the coefficient set's covariance (a table), not per track.
6. **Not run:** the top choice as a second point (its separate-network numbers are in the previous section); 6 bits;
   other detector, angle and quantization scenarios (the recipe takes them as arguments; the chain must be rebuilt
   first); trees_BRGBL at other sizes (the clean MVA as 100 × 4).

### Files_BRGBL

- **Plan:** `scratch_local/track_mva_shared_network/BRGBL_MVA_PLAN.md`.
- **Code** (same folder):
  - `brgbl_chain.py`, `brgbl_inputs.py`, `brgbl_trees.py`, `brgbl_net.py`, `brgbl_eval.py`, `brgbl_report.py`;
  - `brgbl_mva.py` (the one-command recipe), `coop_guard.sh`, `run_brgbl.sh`;
  - `reg_train.py` and `reg_data.py` gained the chain-directory switch (`REG_CHAIN_DIR`, `REG_MODELS`,
    `REG_NAME_SUFFIX`).
- **Outputs (OUTB):**
  - `chain/AAAA_none_rkmx_out_d3_n50c/` (13 files + meta with the checks);
  - `cache/inputs_BRGBL_AAAA_none_rkmx_out_d3_n50c.{npz,json}`, `cache/lateblock_BRGBL_*.npz`;
  - `trees/{six,start}_alpha_beta_AAAA_none_rkmx_out_d3_n50c_BRGBL/`;
  - `models/net11*_BRGBL_seed*`, `models/net6_s1500_*_BRGBL_seed*` (the six-output network_BRGBL),
    `models_sep/brgbl_sep_*_inner3x3_d3_BRGBL_seed*`;
  - `eval_alpha_beta_AAAA_none_rkmx_out_d3_n50c_BRGBL.json`, `tables_alpha_beta_AAAA_none_rkmx_out_d3_n50c_BRGBL.md`;
  - `logs/`.
- **Jobs:**
  - one at a time under guard.py, at most 3 threads, peak resident memory at most 1.33 GB;
  - the guard killed two jobs above 1.4 GB, both rerun after slimming their loading: the first input-builder run
    (1.48 GB) and one F2 trial (1.40 GB);
  - the heavy lane respected; the other agents' light-job queue waited on for at most 6 s per job;
  - internal disk above 23 GB free;
  - nothing deleted except my own dry-run and killed-run folders;
  - TRAINING_STUDY.md not touched.

## Regressing the five track parameters: network_BRGBL on the top choice (separate, frozen trunk) and network_seedlessRefit (joint, separate) (2026-11-24, 21:00-22:10 CST)

**The question** (physicist, 2026-11-24): can a further-expanded shared network that also regresses d0, z0, tanL, 1/R
and φ0 directly, as a complement to the fixed-coefficient (non-per-track) broken-line fit, improve the resolution of
any of them significantly? A more accurate estimate for downstream algorithms, not a resolution estimate.
Placeholder angles and a stand-in cluster network: nothing here is a statement about the detector. All numbers
**measured** except the costs **[estimated]**. Plan: `scratch_local/track_mva_shared_network/REG_PLAN.md` (written 21:30,
amended 21:37, both before any test result); copied in the subsection "Pre-declared plan and amendments" below.

### Answer first

**Yes, on the fixed-coefficient fit: 1/R, φ0 and tanL improve significantly, d0 too at two of four sizes; z0 only for
displaced tracks.**
- **Base:** the reported BR-GBL chain (ranker 50 trees × depth 4, broken-line step 1, ladder-bit tables, top choice).
  Its fit alone reproduces the reported b/c-daughter d0 / prompt z0 / displaced d0 cores exactly: 22.8 / 92.8 /
  756 µm.
- **Network:** a separate parameter network beside the six-output network. It reads the OT track and the fit's own
  quantities (fit − OT shifts, χ², post-fit residuals, cluster positions inside their ladder group, ranker scores),
  never the d0 value. Its output is a correction added to the fit.
- **The two forms that meet the pre-declared criterion on all or all-but-one parameter:**
  - 16 × 16 with angles: 1,888 multiplications per track, 1,584 needing a DSP;
  - 32 × 16 without angles: 3,104 multiplications, 2,496 needing a DSP.
- **The gains are not driven by the placeholder angles.** The form without angles is the best on four of five
  parameters.

TTbar 9, 10 (the BR-GBL test files), 8 bits, core width (half the 16-84 % interval) of estimate − truth. Each cell
gives the fit alone, then corrected minus fit with its paired event-bootstrap error. `*` beyond 2 errors. Units: d0,
z0 µm; 1/R 10⁻⁵ cm⁻¹; φ0 mrad; tanL 10⁻³.

| parameter | prompt: fit | + 16 × 16 | + 32 × 16, no angles | b/c daughters: fit | + 16 × 16 | + 32 × 16, no angles | displaced: fit | + 16 × 16 | + 32 × 16, no angles | improved (16 × 16 / 32 × 16 n.a.) |
|---|---|---|---|---|---|---|---|---|---|---|
| d0 | 38.5 | −1.10 ± 0.16 * (−2.9 %) | −1.30 ± 0.17 * (−3.4 %) | 22.8 | +0.76 ± 0.52 (+3.3 %) | +0.95 ± 0.61 (+4.2 %) | 756 | −252 ± 45 * (−33 %) | −228 ± 52 * (−30 %) | yes / yes |
| z0 | 92.8 | +1.13 ± 0.38 * (+1.2 %) | +0.47 ± 0.30 (+0.5 %) | 55.5 | +2.0 ± 1.8 | +0.1 ± 1.2 | 1878 | −593 ± 119 * (−32 %) | −462 ± 121 * (−25 %) | no (prompt worse) / yes |
| 1/R | 7.10 | −0.46 ± 0.04 * (−6.5 %) | −1.33 ± 0.04 * (−18.7 %) | 3.96 | −0.00 ± 0.09 | −0.70 ± 0.13 * (−17.6 %) | 19.4 | −4.1 ± 0.7 * (−21 %) | −6.9 ± 0.7 * (−35 %) | yes / yes |
| φ0 | 1.23 | −0.046 ± 0.005 * (−3.7 %) | −0.062 ± 0.006 * (−5.0 %) | 0.648 | +0.01 ± 0.02 | −0.00 ± 0.02 | 5.97 | −1.73 ± 0.32 * (−29 %) | −1.97 ± 0.37 * (−33 %) | yes / yes |
| tanL | 2.70 | −0.01 ± 0.01 | −0.01 ± 0.01 | 1.34 | +0.00 ± 0.03 | −0.02 ± 0.03 | 11.6 | −3.2 ± 0.5 * (−28 %) | −3.4 ± 0.5 * (−29 %) | yes / yes |

- **The tails improve almost everywhere.** For 32 × 16 without angles, the 95 % widths are 21-33 % narrower for prompt
  d0, z0, 1/R, φ0 and tanL, 27-40 % for b/c daughters, and 32-55 % for displaced tracks (beyond 2 errors except b/c
  d0 and z0). The full RMS falls 11-34 % for prompt z0, 1/R, φ0 and tanL. Prompt d0 RMS is unchanged within errors.
  The b/c-daughter d0 RMS is +18 ± 14 % (within errors).
- **What does not improve:**
  - **b/c-daughter d0** is 3-10 % wider at every size: +0.8 to +2.2 µm, beyond 2 errors at 32 × 16 with angles and
    at 64 × 32. The kept trials average +1.0 to +1.5 µm.
  - **prompt z0** is 0.5-1.4 % wider: beyond 2 errors at 3 of 4 sizes. The kept trials average +0.7 to +1.0 µm.
  - This is not a pull of d0 toward 0. The median of residual × sign(true d0) of b/c daughters is +0.1 ± 0.6 µm
    for the fit and −0.1 to +0.2 µm corrected. The per-track solve's 4 µm in the prompt z0 core (TRAINING_STUDY.md, "The fit stage
    like for like") is not recovered.
- **Where the gain comes from, read from the pattern (not separately tested):**
  - Displaced tracks gain like an ejection of wrong clusters: displaced d0 756 → 505-528 µm. The inner top, second or skip at price
    100 reaches 466 µm with 2,220 DSPs per unit.
  - From 32 × 16 up, 1/R improves for every class, beyond both fits. On the 52 shared events: BR-GBL 7.13, seedlessRefit 7.98, BR-GBL +
    network 5.80. That looks like a per-track weighting of the OT curvature against the pixels, where the fixed fit
    uses a per-|η|-bin prior and four pT bins. Not tested.
- **H→ττ 5** (50 events) agrees in sign and size: 1/R prompt −0.51 to −1.5, φ0 prompt −0.04 to −0.06, displaced d0
  −320 to −400 µm. There are 25 b/c daughters, so no b/c-daughter number exists there.
- **On the seedlessRefit Kalman base the regression gains almost nothing.** All five parameters are within errors in
  every class, with two exceptions: displaced tanL −6 to −13 % (beyond 2 errors in 5 of 8 configurations × formats),
  and displaced φ0 +7 % (worse, one of 8). This holds for the jointly trained extension of the shared network and for
  a separate network alike. Read: the per-track Kalman fit leaves little for the network to add.
- **The six existing outputs:**
  - unchanged by construction in both BR-GBL forms (the separate network, and the shared form whose head reads the
    frozen trunk);
  - **worse in the jointly trained extension** (Kalman base), against the ruled network: the start-radius loss
    −0.0007 to −0.0029 and the prompt 1/R width information −0.007 to −0.018 nats, both beyond 2 errors in all 6
    configurations × formats.
  - The jointly trained forms at the ruled trunk also fail the 13 comparisons against the trees (displaced z0, the
    start-radius MVA). So a joint trunk is the wrong form here, and it buys nothing.
- **Cost [E], 8 bits, the separate network beside the six-output network:**
  - 16 × 16: +1,888 multiplications per track (1,584 needing a DSP). DSPs per unit (two pipelines), packed: VP1802
    1,056-1,268, VU13P 1,812. About 38,900 LUTs per copy.
  - 32 × 16 without angles: +3,104 (2,496). DSPs per unit: VP1802 1,664-1,998, VU13P 2,854. About 61,300 LUTs.
  - **No added latency.** Its path is 35-50 clocks at 360 MHz (23-33 at the optimistic bound), shorter than the
    six-output network's 50-69 (33-46), and both start after the fit.
- **The output word:** the corrected parameters fit today's 192-bit allocation unchanged.
  - The rounding changes the cores and 95 % widths by at most 0.3 %. φ0 for b/c daughters changes by up to 1 %, as
    for the fit itself.
  - Fewer values fall beyond the 1/R range (0.07-0.08 % against the fit's 0.16 %). z0 is beyond the range for
    0.06-0.07 % (fit 0.075 %).

### Pre-declared plan and amendments (summary of REG_PLAN.md)

- **Form:** target t = true − fit (the BR-GBL study's units), output = correction, corrected = fit + output. Two
  output sets picked by the window (|fit d0| ≤ 0.02 cm). Huber loss, mean over the five parameters, matched tracks.
  Why a correction:
  - the fit is already good, so the network spends its capacity on what it misses;
  - at initialization the output is the fit itself;
  - a correction is small and fits 8-bit fixed point; the parameters span decades.
- **Networks:**
  - (a) separate network on the BR-GBL fit, in the BR-GBL study's file roles: training TTbar 1, 2, 3, 5, 7 + H→ττ
    1, 2, 3; validation TTbar 8 + H→ττ 4; test TTbar 9, 10 + H→ττ 5. Sizes 16 × 16, 32 × 16 and 64 × 32 with angles,
    32 × 16 without;
  - (b) shared form on the BR-GBL fit: a head on the ruled network's frozen trunk (12 values) + the BR-GBL block.
    K = 16, 32. The shared network's split without any TTbar 9, 10 event in training or validation; test = its 52
    test events in TTbar 9, 10;
  - (c) joint extension on the Kalman base: the ruled network + a regression head on its trunk, trained together,
    regression weight 5. The ruled trunk with K = 16 and 32, and the 3,000 step with K = 16;
  - (d) separate network on the Kalman base, 32 × 16, the common 81 inputs.
  - Every configuration: 5 seeds, float and 8 bits (quantization-aware).
- **Criterion:**
  - Better / worse: the core of corrected minus fit beyond 2 paired errors (200 event resamples).
  - "Improved": better in at least one of prompt, b/c daughters and displaced; worse in none; and where better,
    neither the RMS nor the 95 % width worse beyond 2 errors.
  - The answer comes from (a) or (b) at 8 bits on the primary sample (TTbar 9, 10; the 52 events for (b)).
- **Trial choice:** non-finite (failed) and outlying trials (validation loss above the median by more than 0.02;
  joint: 0.05) are discarded; the best by validation loss counts.
- **Material deviations:** another base, target, form, criterion, primary sample or format; any test-track choice;
  any truth input; other file roles. **Minor deviations:** recipe settings checked on validation, sizes ±25 %, 3-5
  seeds.
- **Amendments, 21:37 CST, before any test result, from the validation recipe check** (`OUTR/recipe_check.json`):
  1. **No d0 value among the inputs:** the OT d0 and the fit's d0 shift are removed from (a) and (b); the refit's d0
     from (c) and (d).
     - With them the network learned the population's prior. Prompt tracks have a true d0 of about 0 (core 9 µm
       against the fit's 34 µm), so it pulled d0 toward 0, i.e. it imposed the beam line.
     - On validation: prompt d0 core × 0.41-0.93, φ0 × 0.44-0.92, 1/R × 0.77-0.89, and b/c-daughter d0 × 3.7-4.1.
     - That is not a better measurement for downstream algorithms. The d0-value form is kept as one labelled
       diagnostic (below).
  2. **The loss is normalized per track:** Huber of (correction − t) / σ_track. σ_track is the fit's own per-track
     σ (BR-GBL: chapter 9's C_fix, now computed for every file; Kalman: its final variances). It is a loss weight
     only, never an input. Reason: in the displaced window the scale was set by badly fitted tracks, and b/c
     daughters there got z0 × 5.3.
  3. **Huber δ = 1** (in units of σ_track), adopted by the pre-declared validation rule
     (`OUTR/recipe_check_A.json`: score −2.2 % against δ = 2).
  - (1) and (2) change what the network can do, so by the spirit of the list they are material. They were made before
    any test result, and I flag them here instead of stopping.

### What was built and checked (before any training)

- **The BR-GBL chain on every file** (`reg_brgbl_features.py`). The study stores the step-2 choice only for its
  validation and test roles. Here its stored step-2 forests are applied again to the stored candidates of all 13
  files, with partb.step2's own code. Check on the test files:
  - every stored choice array is identical;
  - the estimates equal `eval/fu5_est_rkmx_out_d4_n50c_1full.npz` (difference 0).
  - The chain's rankers and tables were made on its training files, so the fit is in-sample there; the networks of
    (a) train on those files. Stated, not corrected.
- **The join** (`reg_join.py`): the shared network's 176,539 tracks to the BR-GBL arrays by (sample, file, run, lumi,
  event, track index). Every track is found once. The seedlessRefit d0, OT pT, matched flag and true d0, z0 and tanL
  are identical in both sources.
- **Truth guard** (`reg_guard.py`):
  - the 28 nano source columns of the new inputs carry no TRUTH-ONLY mark (TTbar 9, H→ττ 5);
  - `trackmva.refuse_truth_inputs` passes (family "canonical", the canon_v5 table names);
  - the 96 input names pass the study's name screen.
  - Truth enters only the targets, the matched flag and the evaluation.
- **The frozen trunk** (`reg_trunk.py`): the ruled network's 8-bit trial (seed 3) and its float state. Its six
  outputs on the test tracks equal the stored ones (difference 0).

### Results_BRGBL (top choice): the BR-GBL fit (priority)

Core change in %, 8 bits; `*` beyond 2 paired errors. Columns: prompt / b/c daughters / displaced. Tables with
values, errors, 95 % widths and RMS: `OUTR/reg_tables.md`.

| network | multiplications (needing a DSP) | d0 | z0 | 1/R | φ0 | tanL | improved |
|---|---|---|---|---|---|---|---|
| (a) 16 × 16 | 1,888 (1,584) | −2.9 * / +3.3 / −33 * | +1.2 * / +3.5 / −32 * | −6.5 * / −0.1 / −21 * | −3.7 * / +1.8 / −29 * | −0.3 / +0.1 / −28 * | d0, 1/R, φ0, tanL |
| (a) 32 × 16, no angles | 3,104 (2,496) | −3.4 * / +4.2 / −30 * | +0.5 / +0.2 / −25 * | −18.7 * / −17.6 * / −35 * | −5.0 * / −0.5 / −33 * | −0.2 / −1.7 / −29 * | all five |
| (a) 32 × 16 | 3,616 (3,008) | −2.9 * / +9.5 * / −35 * | +1.4 * / +2.4 / −21 * | −16.5 * / −17.7 * / −34 * | −3.7 * / −2.6 / −33 * | −0.3 / +0.9 / −27 * | 1/R, φ0, tanL |
| (a) 64 × 32 | 8,256 (7,040) | −3.4 * / +7.0 * / −35 * | +0.9 * / +1.4 / −27 * | −16.7 * / −11.9 * / −33 * | −5.1 * / +3.9 / −34 * | −0.5 / −0.3 / −34 * | 1/R, φ0, tanL |
| (a) 32 × 16 with the d0 value (diagnostic) | 3,680 (3,072) | −3.4 * / +8.5 * / −30 * | +1.0 * / +1.5 / −25 * | −16.5 * / −8.4 * / −28 * | −5.5 * / +5.4 / −26 * | −0.1 / +0.3 / −26 * | (not in the criterion) |
| (b) frozen trunk, K = 16 (52 events) | 1,520 (1,328) for the head | −2.5 * / +2.9 / −28 * | +0.1 / +4.0 / −18 | −10.6 * / −21.4 * / −27 * | −4.3 * / +2.8 / −36 * | −0.4 / −1.4 / −29 * | d0, 1/R, φ0, tanL |
| (b) frozen trunk, K = 32 (52 events) | 3,040 (2,656) | −2.9 * / +2.8 / −35 * | −0.1 / +10.8 / −16 | −11.6 * / −18.0 * / −31 * | −5.1 * / −7.0 / −29 * | −1.8 / −1.8 / −26 * | d0, 1/R, φ0, tanL |

- **Float gives the same verdicts**, except 32 × 16 with angles, where d0 passes in float (b/c +6.3 %, within
  errors). Single cells differ by up to 8 points (b/c 1/R at 64 × 32: −19.9 % in float, −11.9 % at 8 bits;
  `reg_tables.md`).
- **Seed spread** (SD of the core change over the kept trials, 8 bits, TTbar):
  - prompt d0 0.03-0.16 µm, b/c d0 0.1-1.0, displaced d0 11-29;
  - prompt 1/R 0.08-0.19, prompt z0 0.25-0.40 µm.
  - Smaller than the effects, except b/c-daughter d0.
  - Kept trials: 5 of 5, except 32 × 16 without angles: 3 of 5, the other two outlying at +0.021 and +0.051 above the
    median validation loss (1.841).
- **The d0-value diagnostic** in the amended loss is much milder than in the first form (b/c d0 +8.5 % instead of
  × 4). It still loses half of the b/c 1/R gain (−8 % against −18 %), and its b/c d0 median pull toward 0 is
  −1.1 ± 0.8 µm (within errors; 0.2 ± 0.6 without the d0 value). Leaving the d0 value out costs nothing measurable.
- **The shared form (b)** gains like (a) at the same size on the same events.
  - On the 52 events, prompt 1/R: −0.76 (b, K = 16) against −0.46 (a, 16 × 16) and −1.33 (a, 32 × 16 without angles).
  - Its trunk was trained on the Kalman refit's inputs, which include the refit's tanL and 1/pT. So part of (b)'s
    1/R gain may be the second fit's information, which a BR-GBL board does not have. Not separable here.
- **On identical tracks** (the 52 events, 9,633 tracks; core):
  - after the network the BR-GBL chain matches or beats the Kalman refit on displaced tracks (displaced d0: BR-GBL
    962, Kalman 597, + 32 × 16 without angles 562 µm) and on 1/R (7.13 / 7.98 / 5.80);
  - it stays behind on prompt z0 (96.8 / 91.3 / 97.5 µm) and b/c-daughter d0 (23.3 / 19.0 / 23.5 µm; 402 tracks).
  - Every estimate is in the last table of `reg_tables.md`.

### Results_seedlessRefit: the Kalman base and the six existing outputs

Core change in %, 8 bits, the shared network's 175 test events (TTbar part); prompt / b/c daughters / displaced:

| network | multiplications (needing a DSP) | d0 | z0 | 1/R | φ0 | tanL |
|---|---|---|---|---|---|---|
| (c) joint, ruled trunk, K = 16 | 1,906 (1,690) in all | −0.2 / −0.0 / +11 | +0.2 / −2.7 / −8.8 | +0.1 / +0.0 / −0.0 | +0.0 / +0.4 / +7.0 * | +0.2 / −0.5 / −6.2 * |
| (c) joint, ruled trunk, K = 32 | 2,258 (2,042) | −0.2 / +0.1 / +2.2 | +0.2 / +1.1 / −0.5 | −0.0 / +0.1 / −0.6 | +0.2 / +0.1 / −0.9 | −0.2 / +0.5 / −2.2 |
| (c) joint, 3,000 trunk, K = 16 | 3,572 (3,104) | −0.1 / +0.6 / +3.2 | +0.0 / −0.0 / +7.7 | −0.0 / +0.2 / +0.2 | −0.1 / −0.0 / +2.4 | −0.2 / +0.3 / −4.0 |
| (d) separate, 32 × 16 | 3,264 (2,688) | −0.1 / +1.0 / +5.3 | +0.1 / +0.4 / +3.5 | +0.1 / −0.3 / +1.0 | +0.1 / +0.4 / −2.3 | +0.0 / −0.2 / −9.2 * |

**The six existing outputs of the joint form (network_seedlessRefit)** (`OUTR/six_check.md`; information, nats per track; clean = the present
trees). Against the ruled network's chosen trial:
- **prompt 1/R width:** −0.007 to −0.018, beyond 2 errors in all 6 configurations × formats;
- **start-radius loss:** −0.0007 to −0.0029, beyond 2 errors in all 6;
- **ruled trunk only:** displaced z0 −0.049 to −0.080 (beyond 2 errors at 3 of 4), prompt φ −0.002 to −0.005 (2 of 4).
- **Against the trees, the 13 comparisons:** the ruled trunk fails at both K and both formats (displaced z0 and the
  start-radius MVA everywhere; float K = 16 also displaced tanL; 8 bits K = 16 also prompt 1/R and φ and displaced
  1/R). The 3,000 trunk passes at 8 bits and fails on the start-radius MVA in float.
- The ruled network itself, evaluated here as the reference, reproduces its Final-block numbers: not worse, better on
  prompt 1/R.

So joint training trades the six outputs' quality for a regression that gains nothing on this base. A separate
network ((d), 3,264 multiplications) leaves the six untouched; it buys only displaced tanL.

### Cost [estimated]

`OUTR/cost.{json,md}`. Method: cost.py's layer model; LUTs for one copy; 8 bits. DSPs per unit = 2 pipelines ×
(multiplications needing a DSP) / packing: VP1802 DSP58 ÷ 3 to ÷ 2.5, VU13P DSP48E2 ÷ 1.75. Clocks: the 240 MHz count
× 1.5 (conservative), or unscaled (optimistic).

| network | added multiplications (needing a DSP) | DSPs per unit, VP1802 / VU13P | LUTs, one copy | clocks at 360 MHz, conservative / optimistic | longer than the six-output network (50-69 / 33-46)? |
|---|---|---|---|---|---|
| (a) 16 × 16 | 1,888 (1,584) | 1,056-1,268 / 1,812 | 38,900 | 35-48 / 23-32 | no |
| (a) 32 × 16, no angles | 3,104 (2,496) | 1,664-1,998 / 2,854 | 61,300 | 35-50 / 23-33 | no |
| (a) 32 × 16 | 3,616 (3,008) | 2,006-2,408 / 3,438 | 71,500 | 35-50 / 23-33 | no |
| (a) 64 × 32 | 8,256 (7,040) | 4,694-5,632 / 8,046 | 158,200 | 36-53 / 24-35 | no |
| (b) head on the frozen trunk, K = 16 | 1,520 (1,328) | 886-1,064 / 1,518 | 31,000 | 45-63 / 30-42 | no |
| (c) joint head, K = 16 | 352 (352) | 236-282 / 404 | 6,600 | 42-59 / 28-39 | no |
| for scale: the six-output network | 1,554 (1,338) | 892-1,072 / 1,530 | 33,600 | 50-69 / 33-46 | |

- **Both start after the fit.** The separate network runs beside the six-output network, so the chain's latency does
  not change.
- **The board tables** (`doc-archive/br-gbl/TRAINING_STUDY.md`, "Final resource tables") carry the six-output network
  at 1.93 × its multiplications, i.e. 861-1,033 / 1,476 per unit. Here it is two pipelines, 892-1,072 / 1,530.
  Units per board were not recomputed.

### Output word (192-bit allocation of `doc-archive/br-gbl/OUTPUT_FORMAT.md`)

`OUTR/word_check.md`. Fields: 1/R 15 bits at ±0.0072, φ0 14 at ±π/4 (its step only), tanL 17 at ±8, z0 16 at
±20.47 cm, d0 17 uniform at ±16 cm. Each correction is offset-averaged over 8 grid shifts.
- The corrected parameters need no new width.
- Rounding changes the cores and 95 % widths of prompt and displaced tracks by at most 0.3 %, as for the fit. For b/c
  daughters (1,429 tracks) it is up to 1 % in φ0 and 0.7 % in tanL, against +1.1 % in φ0 for the fit itself. The
  displaced 1/R 95 % width narrows by 0.4-2.5 % from the clamp (the fit 3.4 %).
- **Beyond the range:** 1/R 0.07-0.08 % (fit 0.16 %); z0 0.06-0.07 % (fit 0.075 %); d0 and tanL 0.
- The improved 1/R core (5.8 × 10⁻⁵ cm⁻¹ prompt, 3.3 for b/c daughters) is still 74-131 times the 15-bit step
  (4.4 × 10⁻⁷); OUTPUT_FORMAT.md's need rule gives 11 bits there.

### Choices the physicist might want to weigh

1. **No d0 value among the regression's inputs** (amendment 1). The alternative is to give it, as the start-radius MVA
   gets |d0|. Then the network learns the beam line for prompt-looking tracks: in the first form b/c-daughter d0 was
   × 4 on validation; in the amended form +8.5 %, with less of the b/c 1/R gain. I chose the measurement over the
   prior. If a beam-constrained output for prompt tracks is wanted, that is a separate output to define, not this
   one.
2. **The loss is normalized by the fit's own per-track σ** (amendment 2; a training weight only). The alternative was
   a per-window scale. It let the badly fitted tracks set the scale in the displaced window and ruined b/c z0 there
   (× 5.3 on validation).
3. **Huber δ = 1, chosen on validation** (−2.2 % on the pre-declared score against δ = 2). A plain squared loss
   (δ = 8) was worse there. It would aim at the RMS rather than the core.
4. **A separate parameter network on the BR-GBL base, and a frozen trunk for the shared form; no jointly trained trunk
   on this base.** The shared network's trunk reads the Kalman refit's tanL and 1/pT. Trained for this regression it
   would hand the BR-GBL fit a second fit's estimate. The clean alternative is a common list rebuilt from the BR-GBL
   chain, with the six retrained on it; that is a new track-MVA study, not done. On the Kalman base the joint form
   was tried, and it costs the six outputs.
5. **Which size:**
   - 16 × 16 (1,888 multiplications) is the cheapest that improves d0, 1/R, φ0 and tanL;
   - 32 × 16 without angles (3,104) is the only one that meets the criterion on all five, with twice the 1/R gain
     (−18.7 % against −6.5 %).
   - Larger (64 × 32) adds nothing and worsens b/c d0.
   - I do not choose.
6. **Angles:** the form without angles is as good or better. The angle inputs add 512 multiplications and slightly
   worsen b/c d0 (+9.5 % against +4.2 %). The angles are placeholders, so this says nothing about real-sensor angles.
7. **What the network does not fix:** b/c-daughter d0 (+3-10 %) and the prompt z0 core (+0.5-1.4 %). For those the
   per-track solve (about 4 µm in prompt z0) or the inner top, second or skip remain the levers. Not combined with the network here:
   **the network on top of the inner top, second or skip chain was not tried**, though it is the recommended selection.
8. **File roles:**
   - (a) uses the BR-GBL study's roles. Its training files are in-sample for the chain's rankers and tables.
   - (b) uses the shared network's split minus every TTbar 9, 10 event, and its test is only the 52 test events there
     (9,633 tracks).
   - (c) and (d) use the shared network's split, test 175 events.
   - Pooling (a) and (b) into one split would have needed rebuilding the six.
9. **Multiple testing:** about 60 category tests per format in (a). The improvements in prompt and displaced 1/R,
   prompt and displaced φ0, prompt and displaced d0, and displaced z0 and tanL hold beyond 2 errors at every size, so
   they are not isolated. The b/c-d0 and prompt-z0 losses have the same sign at every size, beyond 2 errors at two and
   three of the four sizes.
10. **Not run:** 6 bits (the ruled design already fails on AAAA at 6 bits); other detector scenarios (only AAAA);
    pruning; firmware.

### Files

- Plan: `scratch_local/track_mva_shared_network/REG_PLAN.md`. Code (same folder):
  - `reg_brgbl_features.py`, `reg_join.py`, `reg_guard.py`, `reg_trunk.py`, `reg_data.py`;
  - `reg_train.py` (separate and frozen forms), `reg_joint.py` (joint form), `reg_recipe.py`;
  - `reg_eval.py`, `reg_report.py`, `reg_six.py`, `reg_cost.py`, `reg_word.py`, `run_reg.sh`.
- Outputs: `/Volumes/WDMac/smartpixels_scratch/track_mva_param_regression/` (OUTR):
  - `brgbl/` (the chain per file, meta with the checks), `join_AAAA.{npz,json}`, `guard.json`, `trunk_*.{npz,json}`;
  - `models/<name>_seed<k>/` (record, predictions, states, 8-bit exports);
  - `recipe_check{,_A}.json`, `reg_eval.json`, `reg_tables.md`, `six_check.{json,md}`, `cost.{json,md}`,
    `word_check.{json,md}`;
  - `logs/` (job file and runner log; every job's guard line is in the study's `OUT/logs/guarded_runs.log`).
- Jobs: one at a time under guard.py, at most 3 threads. Peak resident memory at most 1.33 GB, except one dry run
  that the guard killed at 1.44 GB: the first dry run of the frozen form, before its data loading was slimmed. No full
  job was killed. The internal disk stayed above 23 GB free. Nothing in the tree study or the BR-GBL study was modified. In OUT, only guard.py's own lock file and log lines
  (`OUT/logs/guarded_runs.log`) were written. Superseded
  (kept): the three first-form recipe runs `brgbl_sep_h32x16_ang1_hub{1,2,8}_seed1`.

## Findings on AAAA_seedlessRefit (2026-11-22 to 24; cost units superseded where marked)

1. **The clean output of a network is the blocker. No cheap change fixes it, so the clean MVA stays as trees.**
   - **All-network design, prompt window:** 0.039-0.042 nats per track against the trees' 0.0431 (−0.001 to −0.005, at
     2-9 paired errors). AUC −0.011 to −0.028 (trees 0.905). Efficiency of clean tracks at 10 % of non-clean tracks
     kept: −0.05 to −0.12 (trees 0.696). The displaced window matches.
   - **Class balance (the main reason):** 97.7 % of the prompt training tracks are clean. The 10 % working point is set
     by the 2.3 % non-clean tail, which the trees cut sharply. In the displaced window (40.5 % clean) the network
     matches.
   - **Loss weighting (helps, does not close it):** weight 1, 4, 16 on the clean loss gives prompt AUC −0.057, −0.025,
     −0.014 to −0.024, and efficiency −0.25, −0.12, −0.09 to −0.12 (3,000 multiplications).
   - **Capacity and sharing (part of it):**
     - a clean-only network: −0.004 nats and AUC −0.025 at 451 multiplications; −0.001 nats, AUC −0.013 and
       efficiency −0.07 at 2,572;
     - a private hidden layer of 8 for the clean output: AUC −0.012 ± 0.004 and efficiency −0.05 to −0.08 at 3,350,
       still worse beyond 2 errors;
     - a 92,000-multiplication ensemble of networks still has AUC −0.009 and efficiency −0.07.
   - **Not the cause:** fixed point (float, 8 and 6 bits alike), and the sentinel handling (the only sentinels are the
     per-surface signed χ², exactly where "attached" = 0; zeroed value + that bit is the same information).
   - **Displaced-track check:** a network clean output also keeps fewer clean tracks of particles produced 0.1-1 mm out
     (all-in-one network −0.07 to −0.16 against the trees, beyond 2 errors at 11 of 12 sizes × formats). Part of it is its general
     deficit, part is a small leak (item 5).
2. **The clean MVA as smaller trees:** the present size, 100 trees of depth 3 per window (696 comparators each;
   16,700 LUTs per copy for both windows; 12 clocks) is where it stops matching.
   - 50 trees of depth 3, even with the learning rate doubled: prompt −0.0011 ± 0.0005 nats, efficiency −0.037 ±
     0.024.
   - 100 trees of depth 2: −0.0015 ± 0.0004, AUC −0.006 ± 0.002.
   - 25 trees: −0.005 to −0.008.
   - So the combined design keeps the present clean trees. Its clean MVA, inputs and displaced-track check are
     unchanged by construction (difference exactly 0, confirmed).
3. **Combined design: six-output network (five resolution MVAs + the start-radius MVA with the pair in its output)
   distilled from the trees, + the present clean trees.**
   - Teacher share 0.5: not worse than the seven tree models on all 13 comparisons from 1,554 multiplications at
     8 bits (and float); at 6 bits from 3,156. It is better on prompt 1/R and on the start-radius MVA.
   - Distillation only (share 1): passes only at 12,398. Truth only (share 0): from 3,156 at 8 and 6 bits.
   - Distilled instead from the ensemble of ten networks (2026-11-24 section): not worse at every size and format, down
     to 1,554 at 6 bits.
4. **The three placements of the start-radius MVA** (the d0 pair in every form). Test-loss gain against its trees on
   the common list + the pair (loss 0.1188; positive = better):

   | placement | gain | cost [estimated; per-time-slice DSP figures superseded: see the Final block] |
   |---|---|---|
   | (c) trees (2,225 comparators) | 0 (itself); with \|d0\| beside the variance instead of the ratio −0.0008 ± 0.0004 | at 12 thresholds per track in parallel and two copies (one per pipeline): about 641,000 LUTs, 14 clocks |
   | (b) own network, 428 multiplications | −0.0002 to −0.0005 (matches) | 688 DSPs |
   | (b) own network, 862 / 2,906 | +0.0011 to +0.0016 / +0.0009 to +0.0014 | 1,386 / 4,706 DSPs |
   | (a) output of the shared network, truth only | +0.0000 to +0.0013 (all-in-one and six-output) | about 30-90 DSPs for its inputs, plus its private layer |
   | (a) output of the shared network, distilled (share 0.5) | +0.0009 to +0.0031, beyond 2 errors at 1,554 / 8 bits and above | as above |

   - Against its trees with the former private inputs (0.1176): the pair trees are −0.0011 ± 0.0004. The 862
     network, and the distilled shared output from 3,000 up, recover it (+0.0000 to +0.0020).
   - **Five resolution outputs with or without the start-radius output in the joint training:** no consistent
     direction. Without distillation the changes go both ways at the seed-spread level (prompt d0 −0.010 to +0.004,
     tanL −0.031 to +0.016). With distillation (share 0.5) the prompt d0, 1/R and φ changes shrink to −0.004 to
     +0.005 (z0 and tanL −0.015 to +0.017, within their errors).
     The correlated-task benefit is not measurable here.
5. **The leak through the shared layers, and the remedies.**
   - **The leak:** with the start-radius output trained in the shared trunk, the clean output keeps about 3 % fewer
     clean tracks of particles produced 0.1-1 mm out. That is relative to its general level: six-only minus with
     start, prompt window, mean −0.03; 3 of 12 sizes × formats beyond 2 errors. It is about a tenth of the trees' trap
     with the pair in the clean MVA (−0.375).
   - **Gradient stopped at the shared layers** (0 extra multiplications): removes it (+0.015 to +0.081 against the
     joint form, beyond 2 errors at 3 of 6 points). It costs the start-radius loss 0.0022-0.0034, beyond 2 errors.
   - **|d0| and the d0 variance separately instead of |d0| / σ(d0)** (σ(d0) is exactly √ of the final d0 variance,
     already in the list): the same start-radius loss as the pair (−0.0003 to −0.0011 against the former inputs, n.s.).
     No division and no square root: the network forms the combination. It also leaks less (+0.027 to +0.085 against
     the pair form). But the clean output's general deficit stays (AUC −0.022 to −0.034).
   - **Clean MVA as trees** (items 2-3): the leak cannot reach the clean MVA at all. That is the remedy in every
     design below except the all-in-one network.
6. **Complete designs** (table below; costs in multiplications per track, LUTs per copy, clocks):
   - **Best on performance:** the six-output network + clean trees, distilled (share 0.5). It is not worse at every
     size from 1,554 at 8 bits and in float (at 6 bits from 3,156), and better on prompt 1/R and the start-radius MVA.
     With the ensemble teacher it passes from 1,554 at 6 bits as well.
   - **Best on cost:** the same design at 1,554 multiplications per track (1,338 needing a DSP). Its network LUTs are
     about 33,600 per copy, plus the clean forest at 16,700 per copy; 33-46 clocks.
   - **Lowest latency:** all trees (14 clocks, no multiplications). Its forests are about 421,000 LUTs per copy, with the
     start-radius forest at 12 thresholds.
   - **Lowest latency with networks:** the five-output network + clean trees + start-radius trees (23-32 clocks).
   - The all-in-one network passes the 13 only at 6,072 (8 and 6 bits) and fails the displaced-track check (−0.15 ±
     0.05).
   - I do not choose between them.

## Table of complete designs_seedlessRefit (AAAA; 13 comparisons against the seven present tree models_seedlessRefit)

Per design, teacher share and number format: the smallest ladder size that is not worse on any of the 13 (the
start-radius against its trees on the common list + the pair). The table also gives where it is better, and the
clean-output displaced-track check (efficiency difference for clean tracks of particles at 0.1-1 mm, prompt window,
paired). Costs [estimated], in the units ruled on 2026-11-24:
- multiplications per track (in brackets those needing a DSP: not those with a binary input);
- network LUTs for one fully pipelined copy (adder trees and activations, one track per clock);
- forest LUTs per copy at 12 per comparator: the clean forest of both windows, and the start-radius forest at its 12
  threshold evaluations per track;
- clocks at 240 MHz along the longer path.

DSPs and units per board follow from these: `doc-archive/br-gbl/TRAINING_STUDY.md`, "Final resource
tables". Every size and teacher share: `OUT/designs_AAAA.md`; this table: `OUT/designs_percopy_AAAA.md`. The earlier
per-time-slice version (`OUT/designs_compact_AAAA.md`) is superseded.

| design | teacher share | format | smallest size not worse: multiplications per track (needing a DSP) | better on | clean check, prompt 0.01-0.1 cm | network LUTs, one copy | forest LUTs, one copy | clocks |
|---|---|---|---|---|---|---|---|---|
| all trees | - | - | 0 | (reference) | 0 | 0 | six-MVA forests 100,404; clean part 16,704; start-radius 320,400 (12 thresholds) | 14 |
| all in one network | - | 8 bits | 6,072 (5,208) | 1/R prompt | -0.151 ± 0.049 * | 118,436 | - | 36-50 |
| all in one network | - | 6 bits | 6,072 (5,208) | 1/R prompt | -0.137 ± 0.045 * | 92,940 | - | 36-50 |
| all in one network | - | float | none passes | | | | | |
| five-output network + clean tree + start tree | 0 | 8 bits | 2,772 (2,304) | 1/R prompt | +0.000 ± 0.000 | 55,780 | clean 16,704 + start-radius 320,400 | 23-32 |
| five-output network + clean tree + start tree | 0 | 6 bits | 2,772 (2,304) | 1/R prompt | +0.000 ± 0.000 | 44,016 | clean 16,704 + start-radius 320,400 | 23-32 |
| five-output network + clean tree + start tree | 0 | float | 2,772 (2,304) | 1/R prompt | +0.000 ± 0.000 | 55,780 | clean 16,704 + start-radius 320,400 | 23-32 |
| five-output network + clean tree + start tree | 0.5 | 8 bits | 2,772 (2,304) | 1/R prompt, d0 displaced | +0.000 ± 0.000 | 55,780 | clean 16,704 + start-radius 320,400 | 23-32 |
| five-output network + clean tree + start tree | 0.5 | 6 bits | 2,772 (2,304) | 1/R prompt | +0.000 ± 0.000 | 44,016 | clean 16,704 + start-radius 320,400 | 23-32 |
| five-output network + clean tree + start tree | 0.5 | float | 2,772 (2,304) | 1/R prompt, d0 displaced | +0.000 ± 0.000 | 55,780 | clean 16,704 + start-radius 320,400 | 23-32 |
| five-output network + clean tree + start network (4x4x4) | 0 | 8 bits | 3,200 (2,661) | 1/R prompt | +0.000 ± 0.000 | 68,240 | clean 16,704 | 33-43 |
| five-output network + clean tree + start network (4x4x4) | 0 | 6 bits | 3,200 (2,661) | 1/R prompt | +0.000 ± 0.000 | 54,652 | clean 16,704 | 33-43 |
| five-output network + clean tree + start network (4x4x4) | 0 | float | 3,200 (2,661) | 1/R prompt | +0.000 ± 0.000 | 68,240 | clean 16,704 | 33-43 |
| five-output network + clean tree + start network (4x4x4) | 0.5 | 8 bits | 3,200 (2,661) | 1/R prompt, d0 displaced | +0.000 ± 0.000 | 68,240 | clean 16,704 | 33-43 |
| five-output network + clean tree + start network (4x4x4) | 0.5 | 6 bits | 3,200 (2,661) | 1/R prompt | +0.000 ± 0.000 | 54,652 | clean 16,704 | 33-43 |
| five-output network + clean tree + start network (4x4x4) | 0.5 | float | 3,200 (2,661) | 1/R prompt, d0 displaced | +0.000 ± 0.000 | 68,240 | clean 16,704 | 33-43 |
| six-output network + clean tree | 0 | 8 bits | 3,156 (2,688) | 1/R prompt | +0.000 ± 0.000 | 63,820 | clean 16,704 | 35-48 |
| six-output network + clean tree | 0 | 6 bits | 3,156 (2,688) | 1/R prompt | +0.000 ± 0.000 | 50,520 | clean 16,704 | 35-48 |
| six-output network + clean tree | 0 | float | none passes | | | | | |
| six-output network + clean tree | 0.5 | 8 bits | 1,554 (1,338) | 1/R prompt, start-radius | +0.000 ± 0.000 | 33,624 | clean 16,704 | 33-46 |
| six-output network + clean tree | 0.5 | 6 bits | 3,156 (2,688) | 1/R prompt, start-radius | +0.000 ± 0.000 | 50,520 | clean 16,704 | 35-48 |
| six-output network + clean tree | 0.5 | float | 1,554 (1,338) | 1/R prompt, start-radius | +0.000 ± 0.000 | 33,624 | clean 16,704 | 33-46 |
| six-output network + clean tree | 1 | 8 bits | 12,398 (10,670) | z0 prompt, 1/R prompt, start-radius | +0.000 ± 0.000 | 236,784 | clean 16,704 | 37-52 |
| six-output network + clean tree | 1 | 6 bits | 12,398 (10,670) | z0 prompt, start-radius | +0.000 ± 0.000 | 184,864 | clean 16,704 | 37-52 |
| six-output network + clean tree | 1 | float | none passes | | | | | |

- "five-output network + clean tree + start network": the 428-multiplication start-radius network (4x4x4). The larger
  start-radius networks are in `designs_AAAA.md`.
- Distilled from the ensemble of ten networks instead (2026-11-24 section below): the six-output network + clean
  trees is not worse at every size and format, from 1,554 multiplications at 6 bits.
- Not counted: flip-flops, the routing by |d0| (common to all designs), the DSP48's INT8 packing.

## All-network design_seedlessRefit with the d0 pair late (the ruled baseline), network_seedlessRefit minus the seven tree models_seedlessRefit (measured)

Information per MVA and window (nats per track), and the start-radius test-loss gain against its trees with the
former inputs (positive: the network is better). Paired event bootstrap; `*` beyond 2 errors. "DSP mults/track":
multiplications needing a DSP (the DSP count per unit: TRAINING_STUDY.md, "Final resource tables").

| size | format | DSP mults/track | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius vs former-input trees | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1,596 | float | 1,380 | -0.005 ± 0.001 * | -0.002 ± 0.001 | +0.027 ± 0.022 | +0.006 ± 0.010 | +0.003 ± 0.002 | -0.006 ± 0.004 | +0.001 ± 0.003 | -0.021 ± 0.032 | +0.006 ± 0.034 | -0.005 ± 0.028 | +0.001 ± 0.022 | +0.180 ± 0.181 | -0.0011 ± 0.0006 | worse: clean prompt |
| 1,596 | 8 bits | 1,380 | -0.004 ± 0.001 * | -0.002 ± 0.001 | +0.027 ± 0.023 | +0.006 ± 0.010 | +0.004 ± 0.002 * | -0.005 ± 0.004 | +0.001 ± 0.003 | -0.059 ± 0.054 | -0.007 ± 0.038 | -0.023 ± 0.036 | -0.006 ± 0.023 | +0.135 ± 0.148 | -0.0010 ± 0.0007 | worse: clean prompt; better: rinv prompt |
| 1,596 | 6 bits | 1,380 | -0.005 ± 0.001 * | -0.004 ± 0.002 | +0.021 ± 0.025 | -0.003 ± 0.010 | +0.004 ± 0.002 * | -0.006 ± 0.003 | +0.001 ± 0.003 | -0.074 ± 0.064 | +0.000 ± 0.034 | -0.015 ± 0.030 | -0.013 ± 0.023 | +0.042 ± 0.066 | -0.0010 ± 0.0007 | worse: clean prompt; better: rinv prompt |
| 3,206 | float | 2,738 | -0.004 ± 0.001 * | -0.004 ± 0.001 * | +0.025 ± 0.028 | -0.006 ± 0.008 | +0.005 ± 0.002 * | -0.008 ± 0.005 | -0.002 ± 0.004 | +0.009 ± 0.022 | -0.073 ± 0.047 | -0.070 ± 0.035 | +0.007 ± 0.021 | +0.223 ± 0.217 | -0.0012 ± 0.0006 * | worse: clean prompt, d0 prompt, start; better: rinv prompt |
| 3,206 | 8 bits | 2,738 | -0.003 ± 0.001 * | -0.002 ± 0.001 | +0.018 ± 0.022 | -0.012 ± 0.011 | +0.007 ± 0.002 * | -0.004 ± 0.004 | -0.000 ± 0.004 | +0.014 ± 0.021 | -0.037 ± 0.045 | -0.031 ± 0.022 | -0.004 ± 0.021 | +0.223 ± 0.216 | -0.0007 ± 0.0006 | worse: clean prompt; better: rinv prompt |
| 3,206 | 6 bits | 2,738 | -0.003 ± 0.001 * | -0.003 ± 0.001 * | +0.025 ± 0.025 | -0.005 ± 0.010 | +0.005 ± 0.002 * | -0.007 ± 0.005 | -0.000 ± 0.004 | -0.008 ± 0.031 | -0.065 ± 0.056 | -0.046 ± 0.022 * | -0.002 ± 0.022 | +0.197 ± 0.197 | -0.0007 ± 0.0006 | worse: clean prompt, d0 prompt, tanl displaced; better: rinv prompt |
| 6,072 | float | 5,208 | -0.002 ± 0.001 * | +0.000 ± 0.001 | +0.032 ± 0.028 | -0.026 ± 0.012 * | +0.004 ± 0.002 * | -0.002 ± 0.003 | +0.003 ± 0.004 | -0.029 ± 0.036 | -0.035 ± 0.037 | -0.033 ± 0.024 | -0.014 ± 0.027 | +0.232 ± 0.233 | -0.0009 ± 0.0007 | worse: clean prompt, tanl prompt; better: rinv prompt |
| 6,072 | 8 bits | 5,208 | -0.001 ± 0.001 | +0.001 ± 0.002 | +0.035 ± 0.031 | -0.006 ± 0.010 | +0.009 ± 0.002 * | -0.004 ± 0.004 | +0.001 ± 0.004 | -0.059 ± 0.040 | -0.050 ± 0.045 | -0.027 ± 0.020 | -0.021 ± 0.021 | +0.159 ± 0.177 | +0.0001 ± 0.0006 | not worse; better: rinv prompt |
| 6,072 | 6 bits | 5,208 | -0.001 ± 0.001 | -0.001 ± 0.003 | +0.027 ± 0.033 | -0.003 ± 0.011 | +0.006 ± 0.002 * | -0.005 ± 0.004 | +0.000 ± 0.004 | -0.062 ± 0.035 | -0.060 ± 0.046 | -0.036 ± 0.023 | -0.061 ± 0.037 | +0.151 ± 0.180 | -0.0004 ± 0.0006 | not worse; better: rinv prompt |
| 12,480 | float | 10,752 | -0.003 ± 0.001 * | -0.003 ± 0.002 | +0.020 ± 0.027 | +0.000 ± 0.012 | +0.009 ± 0.002 * | -0.005 ± 0.004 | +0.001 ± 0.004 | -0.001 ± 0.038 | -0.106 ± 0.067 | -0.035 ± 0.033 | -0.054 ± 0.051 | +0.223 ± 0.232 | -0.0007 ± 0.0007 | worse: clean prompt; better: rinv prompt |
| 12,480 | 8 bits | 10,752 | -0.003 ± 0.001 * | -0.006 ± 0.002 * | +0.019 ± 0.024 | -0.020 ± 0.018 | +0.012 ± 0.002 * | -0.010 ± 0.005 | -0.009 ± 0.004 * | -0.038 ± 0.047 | -0.213 ± 0.091 * | -0.082 ± 0.032 * | -0.072 ± 0.062 | +0.120 ± 0.163 | +0.0001 ± 0.0007 | worse: clean prompt, d0 prompt, clean displaced, z0 displaced, tanl displaced; better: rinv prompt |
| 12,480 | 6 bits | 10,752 | -0.003 ± 0.001 * | -0.002 ± 0.002 | +0.019 ± 0.027 | -0.012 ± 0.015 | +0.008 ± 0.002 * | -0.005 ± 0.002 * | -0.006 ± 0.004 | -0.024 ± 0.048 | -0.131 ± 0.085 | -0.062 ± 0.031 | -0.084 ± 0.071 | +0.139 ± 0.184 | -0.0002 ± 0.0006 | worse: clean prompt, phi prompt; better: rinv prompt |


## Detailed tables of the first ladder_seedlessRefit: the comparison form (no d0 pair anywhere) and side measurements (measured)

**Prompt window and the start-radius MVA: network_seedlessRefit minus trees_seedlessRefit** (information, nats per track; start-radius: loss gain, positive = the network is better; `*` beyond 2 paired errors)

| size (multiplications) | format | clean | d0 | z0 | tanL | 1/R | φ | start-radius |
|---|---|---|---|---|---|---|---|---|
| 1,580 | float | -0.004 ± 0.001 * | +0.000 ± 0.002 | +0.038 ± 0.028 | +0.008 ± 0.007 | +0.001 ± 0.002 | -0.003 ± 0.003 | -0.0013 ± 0.0006 * |
| 1,580 | 8 bits | -0.003 ± 0.001 * | +0.000 ± 0.002 | +0.035 ± 0.027 | +0.006 ± 0.007 | +0.002 ± 0.002 | -0.002 ± 0.003 | -0.0013 ± 0.0006 * |
| 1,580 | 6 bits | -0.002 ± 0.001 * | -0.002 ± 0.002 | +0.043 ± 0.029 | +0.011 ± 0.011 | -0.000 ± 0.002 | -0.004 ± 0.003 | -0.0022 ± 0.0007 * |
| 3,182 | float | -0.002 ± 0.001 * | +0.001 ± 0.002 | +0.012 ± 0.019 | -0.007 ± 0.006 | +0.008 ± 0.002 * | -0.002 ± 0.003 | -0.0007 ± 0.0006 |
| 3,182 | 8 bits | -0.002 ± 0.001 * | +0.001 ± 0.002 | +0.014 ± 0.019 | -0.008 ± 0.006 | +0.008 ± 0.002 * | -0.003 ± 0.003 | -0.0006 ± 0.0005 |
| 3,182 | 6 bits | -0.003 ± 0.001 * | +0.001 ± 0.002 | +0.033 ± 0.026 | +0.005 ± 0.009 | +0.004 ± 0.002 * | -0.003 ± 0.002 | -0.0018 ± 0.0006 * |
| 6,040 | float | -0.002 ± 0.001 * | -0.004 ± 0.002 | +0.014 ± 0.019 | -0.018 ± 0.013 | +0.009 ± 0.002 * | -0.007 ± 0.005 | -0.0002 ± 0.0006 |
| 6,040 | 8 bits | -0.002 ± 0.001 * | -0.002 ± 0.002 | +0.017 ± 0.019 | -0.020 ± 0.013 | +0.011 ± 0.002 * | -0.008 ± 0.005 | -0.0003 ± 0.0006 |
| 6,040 | 6 bits | -0.002 ± 0.001 * | -0.006 ± 0.003 * | +0.022 ± 0.028 | -0.023 ± 0.011 * | +0.007 ± 0.002 * | -0.007 ± 0.004 | -0.0005 ± 0.0006 |
| 12,432 | float | -0.003 ± 0.001 * | -0.000 ± 0.002 | +0.014 ± 0.025 | -0.002 ± 0.007 | +0.007 ± 0.002 * | -0.004 ± 0.002 | -0.0005 ± 0.0006 |
| 12,432 | 8 bits | -0.001 ± 0.001 | +0.002 ± 0.002 | +0.038 ± 0.029 | -0.001 ± 0.009 | +0.009 ± 0.002 * | -0.003 ± 0.003 | -0.0002 ± 0.0006 |
| 12,432 | 6 bits | -0.001 ± 0.001 | -0.003 ± 0.003 | +0.027 ± 0.031 | -0.024 ± 0.016 | +0.007 ± 0.002 * | -0.008 ± 0.005 | -0.0001 ± 0.0006 |

**Displaced window: network_seedlessRefit minus trees_seedlessRefit** (information, nats per track; start-radius: loss gain, positive = the network is better; `*` beyond 2 paired errors)

| size (multiplications) | format | clean | d0 | z0 | tanL | 1/R | φ | verdict (13 comparisons) |
|---|---|---|---|---|---|---|---|---|
| 1,580 | float | +0.001 ± 0.003 | -0.029 ± 0.028 | -0.005 ± 0.038 | +0.010 ± 0.024 | -0.018 ± 0.025 | +0.169 ± 0.211 | worse: clean prompt, start-radius |
| 1,580 | 8 bits | +0.000 ± 0.003 | -0.034 ± 0.031 | -0.004 ± 0.037 | +0.010 ± 0.023 | -0.016 ± 0.027 | +0.167 ± 0.212 | worse: clean prompt, start-radius |
| 1,580 | 6 bits | -0.001 ± 0.004 | -0.086 ± 0.086 | +0.021 ± 0.040 | -0.022 ± 0.041 | -0.008 ± 0.018 | +0.021 ± 0.079 | worse: clean prompt, start-radius |
| 3,182 | float | +0.003 ± 0.004 | -0.070 ± 0.052 | -0.118 ± 0.079 | -0.099 ± 0.054 | -0.087 ± 0.044 | +0.138 ± 0.168 | worse: clean prompt; better: 1/R prompt |
| 3,182 | 8 bits | +0.003 ± 0.004 | -0.099 ± 0.061 | -0.138 ± 0.091 | -0.117 ± 0.063 | -0.089 ± 0.044 * | +0.084 ± 0.132 | worse: clean prompt, 1/R displaced; better: 1/R prompt |
| 3,182 | 6 bits | +0.003 ± 0.003 | -0.166 ± 0.104 | -0.034 ± 0.061 | -0.129 ± 0.104 | -0.031 ± 0.036 | -0.026 ± 0.069 | worse: clean prompt, start-radius; better: 1/R prompt |
| 6,040 | float | +0.004 ± 0.005 | -0.134 ± 0.081 | -0.104 ± 0.044 * | -0.076 ± 0.060 | -0.082 ± 0.049 | +0.122 ± 0.174 | worse: clean prompt, z0 displaced; better: 1/R prompt |
| 6,040 | 8 bits | +0.003 ± 0.004 | -0.184 ± 0.084 * | -0.064 ± 0.040 | -0.055 ± 0.051 | -0.035 ± 0.033 | +0.050 ± 0.128 | worse: clean prompt, d0 displaced; better: 1/R prompt |
| 6,040 | 6 bits | +0.004 ± 0.003 | -0.058 ± 0.054 | -0.063 ± 0.042 | -0.026 ± 0.027 | +0.001 ± 0.021 | +0.160 ± 0.155 | worse: clean prompt, d0 prompt, tanL prompt; better: 1/R prompt |
| 12,432 | float | +0.003 ± 0.004 | -0.037 ± 0.048 | -0.063 ± 0.051 | -0.068 ± 0.049 | -0.077 ± 0.043 | +0.155 ± 0.144 | worse: clean prompt; better: 1/R prompt |
| 12,432 | 8 bits | +0.004 ± 0.003 | -0.005 ± 0.023 | -0.025 ± 0.035 | -0.053 ± 0.050 | -0.019 ± 0.024 | +0.205 ± 0.213 | NOT WORSE; better: 1/R prompt |
| 12,432 | 6 bits | -0.007 ± 0.004 * | -0.007 ± 0.029 | -0.032 ± 0.038 | -0.057 ± 0.046 | -0.023 ± 0.029 | +0.229 ± 0.227 | worse: clean displaced; better: 1/R prompt |

**Clean MVA, network_seedlessRefit minus trees_seedlessRefit: AUC and efficiency of clean tracks at the window's 10 % non-clean working point**

| size | format | AUC prompt | eff. prompt | AUC displaced | eff. displaced |
|---|---|---|---|---|---|
| 1,580 | float | -0.0277 ± 0.0055 * | -0.122 ± 0.040 * | -0.0002 ± 0.0008 | +0.001 ± 0.004 |
| 1,580 | 8 bits | -0.0272 ± 0.0055 * | -0.114 ± 0.040 * | -0.0003 ± 0.0008 | -0.001 ± 0.004 |
| 1,580 | 6 bits | -0.0164 ± 0.0046 * | -0.091 ± 0.031 * | -0.0013 ± 0.0009 | -0.002 ± 0.005 |
| 3,182 | float | -0.0170 ± 0.0043 * | -0.093 ± 0.033 * | +0.0000 ± 0.0009 | -0.003 ± 0.004 |
| 3,182 | 8 bits | -0.0170 ± 0.0043 * | -0.110 ± 0.031 * | -0.0000 ± 0.0009 | -0.002 ± 0.005 |
| 3,182 | 6 bits | -0.0228 ± 0.0044 * | -0.118 ± 0.028 * | -0.0005 ± 0.0009 | +0.002 ± 0.005 |
| 6,040 | float | -0.0186 ± 0.0046 * | -0.109 ± 0.033 * | +0.0009 ± 0.0009 | -0.002 ± 0.005 |
| 6,040 | 8 bits | -0.0190 ± 0.0048 * | -0.123 ± 0.037 * | +0.0001 ± 0.0010 | -0.005 ± 0.005 |
| 6,040 | 6 bits | -0.0175 ± 0.0049 * | -0.075 ± 0.031 * | +0.0003 ± 0.0009 | +0.000 ± 0.005 |
| 12,432 | float | -0.0183 ± 0.0046 * | -0.102 ± 0.036 * | -0.0006 ± 0.0009 | +0.005 ± 0.005 |
| 12,432 | 8 bits | -0.0112 ± 0.0038 * | -0.047 ± 0.033 | -0.0000 ± 0.0008 | -0.002 ± 0.005 |
| 12,432 | 6 bits | -0.0124 ± 0.0039 * | -0.060 ± 0.033 | -0.0011 ± 0.0009 | -0.009 ± 0.005 |

**Absolute test values_seedlessRefit (sample; error: event bootstrap): trees and the networks (float)**

| model | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius loss |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| trees | 0.0431 | 0.1885 | 0.8939 | 0.6328 | 0.4633 | 0.1679 | 0.4830 | 1.0582 | 1.3010 | 0.5231 | 0.8928 | 0.2892 | 0.1653 |
| 1,580, float | 0.0395 | 0.1889 | 0.9322 | 0.6411 | 0.4643 | 0.1653 | 0.4844 | 1.0296 | 1.2956 | 0.5330 | 0.8752 | 0.4581 | 0.1666 |
| 1,580, 8 bits | 0.0396 | 0.1886 | 0.9293 | 0.6391 | 0.4652 | 0.1654 | 0.4832 | 1.0240 | 1.2968 | 0.5332 | 0.8766 | 0.4562 | 0.1666 |
| 1,580, 6 bits | 0.0408 | 0.1867 | 0.9370 | 0.6441 | 0.4628 | 0.1643 | 0.4817 | 0.9720 | 1.3216 | 0.5009 | 0.8852 | 0.3102 | 0.1675 |
| 3,182, float | 0.0409 | 0.1897 | 0.9062 | 0.6255 | 0.4716 | 0.1655 | 0.4860 | 0.9883 | 1.1828 | 0.4238 | 0.8059 | 0.4273 | 0.1660 |
| 3,182, 8 bits | 0.0408 | 0.1895 | 0.9079 | 0.6245 | 0.4716 | 0.1653 | 0.4859 | 0.9592 | 1.1632 | 0.4061 | 0.8039 | 0.3731 | 0.1658 |
| 3,182, 6 bits | 0.0402 | 0.1894 | 0.9269 | 0.6379 | 0.4673 | 0.1652 | 0.4865 | 0.8926 | 1.2673 | 0.3944 | 0.8622 | 0.2635 | 0.1671 |
| 6,040, float | 0.0408 | 0.1842 | 0.9079 | 0.6146 | 0.4728 | 0.1607 | 0.4868 | 0.9244 | 1.1968 | 0.4470 | 0.8112 | 0.4116 | 0.1654 |
| 6,040, 8 bits | 0.0408 | 0.1864 | 0.9104 | 0.6131 | 0.4744 | 0.1601 | 0.4862 | 0.8740 | 1.2371 | 0.4682 | 0.8576 | 0.3389 | 0.1656 |
| 6,040, 6 bits | 0.0414 | 0.1822 | 0.9159 | 0.6100 | 0.4703 | 0.1607 | 0.4866 | 1.0005 | 1.2380 | 0.4975 | 0.8936 | 0.4494 | 0.1658 |
| 12,432, float | 0.0406 | 0.1882 | 0.9082 | 0.6307 | 0.4701 | 0.1640 | 0.4864 | 1.0207 | 1.2382 | 0.4553 | 0.8155 | 0.4439 | 0.1658 |
| 12,432, 8 bits | 0.0418 | 0.1902 | 0.9323 | 0.6320 | 0.4718 | 0.1654 | 0.4868 | 1.0535 | 1.2757 | 0.4701 | 0.8735 | 0.4939 | 0.1655 |
| 12,432, 6 bits | 0.0418 | 0.1851 | 0.9214 | 0.6092 | 0.4702 | 0.1599 | 0.4758 | 1.0515 | 1.2692 | 0.4662 | 0.8703 | 0.5185 | 0.1654 |
| start-radius trees, former inputs (with the d0 pair) |  |  |  |  |  |  |  |  |  |  |  |  | 0.1176 |

**Seed spread_seedlessRefit (SD over the kept trials of the test information / loss): networks against the trees' 20 trials**

| model | trials kept | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| trees | 20 | 0.0002 | 0.0013 | 0.0094 | 0.0027 | 0.0013 | 0.0016 | 0.0010 | 0.0082 | 0.0082 | 0.0058 | 0.0146 | 0.0686 | 0.0003 |
| 1,580, float | 4 of 5 | 0.0006 | 0.0023 | 0.0078 | 0.0044 | 0.0041 | 0.0028 | 0.0033 | 0.0573 | 0.0291 | 0.0298 | 0.0125 | 0.1377 | 0.0003 |
| 1,580, 8 bits | 4 of 5 | 0.0006 | 0.0029 | 0.0088 | 0.0038 | 0.0047 | 0.0024 | 0.0035 | 0.1121 | 0.0264 | 0.0302 | 0.0195 | 0.2257 | 0.0002 |
| 1,580, 6 bits | 4 of 5 | 0.0008 | 0.0019 | 0.0072 | 0.0091 | 0.0029 | 0.0032 | 0.0020 | 0.0273 | 0.0357 | 0.0285 | 0.0177 | 0.0705 | 0.0002 |
| 3,182, float | 5 of 5 | 0.0007 | 0.0023 | 0.0102 | 0.0102 | 0.0033 | 0.0027 | 0.0050 | 0.0390 | 0.0390 | 0.0295 | 0.0350 | 0.0862 | 0.0004 |
| 3,182, 8 bits | 4 of 5 | 0.0003 | 0.0009 | 0.0076 | 0.0052 | 0.0015 | 0.0009 | 0.0036 | 0.0648 | 0.0388 | 0.0297 | 0.0262 | 0.0774 | 0.0002 |
| 3,182, 6 bits | 4 of 5 | 0.0003 | 0.0012 | 0.0083 | 0.0050 | 0.0004 | 0.0013 | 0.0026 | 0.0690 | 0.0507 | 0.0344 | 0.0199 | 0.0965 | 0.0003 |
| 6,040, float | 5 of 5 | 0.0004 | 0.0015 | 0.0037 | 0.0087 | 0.0041 | 0.0013 | 0.0045 | 0.0537 | 0.0477 | 0.0285 | 0.0483 | 0.0736 | 0.0006 |
| 6,040, 8 bits | 5 of 5 | 0.0003 | 0.0011 | 0.0066 | 0.0032 | 0.0014 | 0.0014 | 0.0029 | 0.0693 | 0.0424 | 0.0226 | 0.0339 | 0.1356 | 0.0001 |
| 6,040, 6 bits | 5 of 5 | 0.0004 | 0.0022 | 0.0090 | 0.0190 | 0.0014 | 0.0023 | 0.0027 | 0.0967 | 0.0216 | 0.0252 | 0.0416 | 0.1780 | 0.0003 |
| 12,432, float | 5 of 5 | 0.0003 | 0.0021 | 0.0171 | 0.0148 | 0.0021 | 0.0033 | 0.0029 | 0.0246 | 0.0430 | 0.0204 | 0.0321 | 0.0411 | 0.0003 |
| 12,432, 8 bits | 5 of 5 | 0.0004 | 0.0019 | 0.0144 | 0.0069 | 0.0015 | 0.0031 | 0.0014 | 0.0527 | 0.0606 | 0.0239 | 0.0335 | 0.0737 | 0.0003 |
| 12,432, 6 bits | 3 of 5 | 0.0005 | 0.0026 | 0.0093 | 0.0072 | 0.0011 | 0.0010 | 0.0050 | 0.0058 | 0.0289 | 0.0116 | 0.0555 | 0.0342 | 0.0002 |

**Rounded after training against quantization-aware training (network_seedlessRefit minus trees_seedlessRefit, the 13 comparisons' verdict)**

| size | 8 bits, rounded after training | 8 bits, quantization-aware | 6 bits, rounded after training | 6 bits, quantization-aware |
|---|---|---|---|---|
| 1,580 | worse in 2 | worse in 2 | worse in 3 | worse in 2 |
| 3,182 | worse in 1, better in 1 | worse in 2, better in 1 | worse in 4, better in 1 | worse in 2, better in 1 |
| 6,040 | worse in 2, better in 1 | worse in 2, better in 1 | worse in 3, better in 1 | worse in 3, better in 1 |
| 12,432 | worse in 2, better in 1 | not worse, better in 1 | worse in 1 | worse in 1, better in 1 |

**Window form_seedlessRefit at about 3,000 multiplications (float; validation objective, the pre-declared choice uses the six only)**

| form | trials | six outputs: validation objective, best / median | start-radius output: validation loss term, best trial | network minus trees on test: worse / better |
|---|---|---|---|---|
| two output sets | 5 | 95.9294 / 95.9474 | 0.1596 | clean prompt / 1/R prompt |
| window as an input | 5 | 95.9698 / 96.0560 | 0.1269 | clean prompt, tanL displaced / 1/R prompt, start-radius |

**The d0 pair injected late (start-radius output only), _seedlessRefit: start-radius test loss gain** (positive: better)

| size | format | late minus the same network without it | late minus trees (common list) | late minus trees (former inputs, with the d0 pair) | without it: minus trees (common list) |
|---|---|---|---|---|---|
| 1,596 | float | +0.0479 ± 0.0018 * | +0.0465 ± 0.0017 * | -0.0011 ± 0.0006 | -0.0013 ± 0.0006 * |
| 1,596 | 8 bits | +0.0480 ± 0.0018 * | +0.0467 ± 0.0017 * | -0.0010 ± 0.0007 | -0.0013 ± 0.0006 * |
| 1,596 | 6 bits | +0.0489 ± 0.0019 * | +0.0467 ± 0.0017 * | -0.0010 ± 0.0007 | -0.0022 ± 0.0007 * |
| 3,206 | float | +0.0471 ± 0.0018 * | +0.0464 ± 0.0017 * | -0.0012 ± 0.0006 * | -0.0007 ± 0.0006 |
| 3,206 | 8 bits | +0.0475 ± 0.0017 * | +0.0470 ± 0.0017 * | -0.0007 ± 0.0006 | -0.0006 ± 0.0005 |
| 3,206 | 6 bits | +0.0487 ± 0.0018 * | +0.0469 ± 0.0017 * | -0.0007 ± 0.0006 | -0.0018 ± 0.0006 * |
| 6,072 | float | +0.0469 ± 0.0017 * | +0.0467 ± 0.0016 * | -0.0009 ± 0.0007 | -0.0002 ± 0.0006 |
| 6,072 | 8 bits | +0.0481 ± 0.0018 * | +0.0478 ± 0.0017 * | +0.0001 ± 0.0006 | -0.0003 ± 0.0006 |
| 6,072 | 6 bits | +0.0478 ± 0.0018 * | +0.0473 ± 0.0017 * | -0.0004 ± 0.0006 | -0.0005 ± 0.0006 |
| 12,480 | float | +0.0474 ± 0.0018 * | +0.0469 ± 0.0017 * | -0.0007 ± 0.0007 | -0.0005 ± 0.0006 |
| 12,480 | 8 bits | +0.0480 ± 0.0019 * | +0.0478 ± 0.0018 * | +0.0001 ± 0.0007 | -0.0002 ± 0.0006 |
| 12,480 | 6 bits | +0.0476 ± 0.0019 * | +0.0475 ± 0.0018 * | -0.0002 ± 0.0006 | -0.0001 ± 0.0006 |

**The d0 pair injected late, _seedlessRefit: the six track-quality outputs, late minus the same network without it** (information beyond 2 paired errors; clean-output efficiency at the 10 % working point by the particle's |d0|)

| size | format | MVAs changed beyond 2 errors | prompt, 0.01-0.1 cm | displaced, 0.01-0.1 cm | displaced, >= 0.1 cm |
|---|---|---|---|---|---|
| 1,596 | float | clean prompt -0.001 ± 0.000; d0 prompt -0.003 ± 0.001; φ prompt -0.003 ± 0.001 | -0.044 ± 0.047 | +0.005 ± 0.004 | +0.005 ± 0.007 |
| 1,596 | 8 bits | clean prompt -0.001 ± 0.000; d0 prompt -0.002 ± 0.001; φ prompt -0.002 ± 0.001 | +0.011 ± 0.044 | +0.004 ± 0.004 | +0.007 ± 0.006 |
| 1,596 | 6 bits | clean prompt -0.002 ± 0.001; z0 prompt -0.022 ± 0.008; 1/R prompt +0.004 ± 0.001 | -0.101 ± 0.037 * | +0.004 ± 0.004 | +0.000 ± 0.006 |
| 3,206 | float | clean prompt -0.002 ± 0.001; d0 prompt -0.005 ± 0.002; φ prompt -0.005 ± 0.002 | -0.066 ± 0.039 | +0.001 ± 0.005 | +0.000 ± 0.007 |
| 3,206 | 8 bits | d0 prompt -0.003 ± 0.001 | -0.052 ± 0.033 | +0.003 ± 0.005 | +0.002 ± 0.007 |
| 3,206 | 6 bits | d0 prompt -0.004 ± 0.002 | -0.016 ± 0.039 | -0.001 ± 0.005 | -0.007 ± 0.006 |
| 6,072 | float | 1/R prompt -0.005 ± 0.001; φ prompt +0.005 ± 0.002 | +0.005 ± 0.042 | +0.003 ± 0.005 | -0.007 ± 0.006 |
| 6,072 | 8 bits | clean prompt +0.001 ± 0.001; d0 prompt +0.003 ± 0.001; φ prompt +0.004 ± 0.001; d0 displaced +0.125 ± 0.057 | -0.022 ± 0.045 | +0.009 ± 0.005 | +0.000 ± 0.007 |
| 6,072 | 6 bits | none | -0.047 ± 0.039 | +0.000 ± 0.006 | +0.002 ± 0.007 |
| 12,480 | float | none | -0.005 ± 0.038 | -0.003 ± 0.004 | -0.021 ± 0.007 * |
| 12,480 | 8 bits | clean prompt -0.001 ± 0.001; d0 prompt -0.008 ± 0.002; φ prompt -0.007 ± 0.003; clean displaced -0.012 ± 0.003; z0 displaced -0.188 ± 0.081 | -0.058 ± 0.037 | -0.003 ± 0.005 | -0.007 ± 0.007 |
| 12,480 | 6 bits | clean prompt -0.002 ± 0.001 | -0.044 ± 0.040 | +0.006 ± 0.005 | +0.002 ± 0.007 |

**Leak check_seedlessRefit: clean-output efficiency for clean tracks at the window's 10 % working point, by the particle's |d0| (no d0 pair anywhere)**

| size | format | network minus trees: prompt, 0.01-0.1 cm | displaced, 0.01-0.1 cm | displaced, >= 0.1 cm | with the start-radius output minus without it: prompt, 0.01-0.1 cm | displaced, 0.01-0.1 cm | displaced, >= 0.1 cm |
|---|---|---|---|---|---|---|---|
| 1,580 | float | -0.118 ± 0.052 * | +0.004 ± 0.004 | -0.012 ± 0.009 | -0.016 ± 0.047 | +0.001 ± 0.004 | -0.002 ± 0.007 |
| 1,580 | 8 bits | -0.123 ± 0.050 * | +0.003 ± 0.004 | -0.014 ± 0.008 | -0.058 ± 0.044 | -0.005 ± 0.004 | -0.009 ± 0.007 |
| 1,580 | 6 bits | -0.036 ± 0.042 | +0.000 ± 0.005 | -0.007 ± 0.007 | +0.005 ± 0.034 | +0.001 ± 0.005 | +0.000 ± 0.008 |
| 3,182 | float | -0.077 ± 0.041 | -0.003 ± 0.006 | -0.016 ± 0.007 * | -0.016 ± 0.037 | +0.000 ± 0.005 | -0.014 ± 0.007 * |
| 3,182 | 8 bits | -0.090 ± 0.041 * | -0.001 ± 0.006 | -0.014 ± 0.008 | -0.041 ± 0.036 | -0.001 ± 0.005 | -0.012 ± 0.006 |
| 3,182 | 6 bits | -0.121 ± 0.038 * | +0.004 ± 0.005 | -0.007 ± 0.008 | -0.063 ± 0.030 * | +0.008 ± 0.005 | +0.002 ± 0.005 |
| 6,040 | float | -0.142 ± 0.042 * | +0.001 ± 0.005 | -0.009 ± 0.007 | -0.052 ± 0.038 | -0.003 ± 0.005 | +0.005 ± 0.008 |
| 6,040 | 8 bits | -0.129 ± 0.048 * | -0.006 ± 0.006 | -0.009 ± 0.007 | -0.038 ± 0.044 | -0.012 ± 0.005 * | +0.002 ± 0.007 |
| 6,040 | 6 bits | -0.090 ± 0.043 * | +0.000 ± 0.005 | -0.009 ± 0.008 | +0.014 ± 0.039 | -0.003 ± 0.005 | +0.002 ± 0.006 |
| 12,432 | float | -0.063 ± 0.041 | +0.008 ± 0.005 | +0.002 ± 0.008 | +0.014 ± 0.038 | +0.001 ± 0.004 | +0.019 ± 0.007 * |
| 12,432 | 8 bits | -0.077 ± 0.042 | +0.004 ± 0.006 | -0.014 ± 0.007 | +0.011 ± 0.039 | +0.003 ± 0.005 | +0.002 ± 0.006 |
| 12,432 | 6 bits | -0.068 ± 0.041 | -0.005 ± 0.006 | -0.023 ± 0.008 * | +0.027 ± 0.028 | -0.003 ± 0.006 | -0.007 ± 0.007 |

Clean test tracks per bin: prompt, 0.01-0.1 cm 365, displaced, 0.01-0.1 cm 781, displaced, >= 0.1 cm 426

**The six track-quality outputs_seedlessRefit with the start-radius output in the trunk's training, minus without it** (information; MVAs beyond 2 paired errors)

| size | format | MVAs changed beyond 2 errors |
|---|---|---|
| 1,580 | float | z0 displaced +0.061 ± 0.029; tanL displaced +0.091 ± 0.027 |
| 1,580 | 8 bits | none |
| 1,580 | 6 bits | clean prompt +0.001 ± 0.001; z0 prompt +0.041 ± 0.016; 1/R prompt -0.004 ± 0.001; z0 displaced +0.089 ± 0.029 |
| 3,182 | float | none |
| 3,182 | 8 bits | d0 prompt +0.005 ± 0.002; φ prompt +0.004 ± 0.002 |
| 3,182 | 6 bits | none |
| 6,040 | float | z0 displaced -0.108 ± 0.044 |
| 6,040 | 8 bits | none |
| 6,040 | 6 bits | clean prompt +0.002 ± 0.001; 1/R prompt +0.005 ± 0.002 |
| 12,432 | float | 1/R prompt +0.006 ± 0.002 |
| 12,432 | 8 bits | tanL prompt +0.019 ± 0.009; z0 displaced +0.094 ± 0.037 |
| 12,432 | 6 bits | none |

**Angle variants minus no angles_seedlessRefit: the clean MVA (information; AUC), networks against the trees** (paired)

| model | variant | clean prompt | clean displaced | AUC prompt | AUC displaced | other MVAs changed beyond 2 errors |
|---|---|---|---|---|---|---|
| trees | alpha | +0.000 ± 0.000 | +0.004 ± 0.001 * | +0.0009 ± 0.0021 | +0.0011 ± 0.0004 * | none |
| trees | beta | +0.005 ± 0.001 * | +0.015 ± 0.002 * | +0.0182 ± 0.0041 * | +0.0029 ± 0.0007 * | none |
| trees | alpha + beta | +0.004 ± 0.001 * | +0.015 ± 0.003 * | +0.0193 ± 0.0039 * | +0.0033 ± 0.0008 * | z0 prompt -0.045 |
| network 5,608, float | alpha | -0.000 ± 0.001 | -0.006 ± 0.003 | -0.0010 ± 0.0046 | -0.0012 ± 0.0009 | d0 prompt +0.007; z0 prompt +0.031; tanL prompt +0.024; φ prompt +0.006; z0 displaced -0.083 |
| network 5,608, float | beta | +0.004 ± 0.001 * | +0.010 ± 0.004 * | +0.0235 ± 0.0062 * | +0.0021 ± 0.0011 | φ prompt +0.003; d0 displaced -0.123 |
| network 6,040, float | alpha + beta | +0.004 ± 0.001 * | +0.010 ± 0.004 * | +0.0201 ± 0.0057 * | +0.0029 ± 0.0010 * | z0 displaced -0.117 |
| network 5,608, 8 bits | alpha | +0.000 ± 0.001 | +0.004 ± 0.003 | -0.0052 ± 0.0048 | +0.0002 ± 0.0008 | 1/R prompt -0.004 |
| network 5,608, 8 bits | beta | +0.004 ± 0.001 * | +0.017 ± 0.004 * | +0.0176 ± 0.0063 * | +0.0030 ± 0.0010 * | none |
| network 6,040, 8 bits | alpha + beta | +0.004 ± 0.001 * | +0.016 ± 0.004 * | +0.0138 ± 0.0062 * | +0.0030 ± 0.0010 * | 1/R prompt -0.004; φ prompt -0.004 |
| network 11,568, float | alpha | -0.000 ± 0.000 | +0.004 ± 0.003 | +0.0013 ± 0.0045 | +0.0002 ± 0.0006 | 1/R prompt -0.003 |
| network 11,568, float | beta | +0.004 ± 0.001 * | +0.014 ± 0.003 * | +0.0175 ± 0.0062 * | +0.0009 ± 0.0009 | none |
| network 12,432, float | alpha + beta | +0.004 ± 0.001 * | +0.019 ± 0.004 * | +0.0162 ± 0.0058 * | +0.0020 ± 0.0009 * | z0 prompt -0.027; 1/R prompt -0.005; 1/R displaced -0.047 |
| network 11,568, 8 bits | alpha | +0.000 ± 0.000 | +0.001 ± 0.003 | +0.0008 ± 0.0040 | -0.0003 ± 0.0008 | z0 prompt +0.017; 1/R prompt -0.006 |
| network 11,568, 8 bits | beta | +0.005 ± 0.001 * | +0.008 ± 0.003 * | +0.0237 ± 0.0051 * | +0.0015 ± 0.0008 | 1/R prompt -0.004 |
| network 12,432, 8 bits | alpha + beta | +0.005 ± 0.001 * | +0.014 ± 0.004 * | +0.0256 ± 0.0058 * | +0.0029 ± 0.0011 * | 1/R prompt -0.007 |


## Pre-declared criterion_seedlessRefit (written 2026-11-22, 09:10 CST, before the first full training; one amendment, 09:27)

1. **Comparison.** Network minus trees, on the same test tracks (the tree study's 175 test events per scenario), with
   the tree report's paired event bootstrap (200 resamples of the test events, the same resamples for both).
2. **The 13 comparisons of a network:**
   - the test information (nats per track) of each of the six track-quality MVAs (clean, d0, z0, tanL, 1/R, φ) in
     each window (prompt, displaced): 12;
   - the start-radius MVA's test loss in the cumulative form (the form with 150 trees, about 2,220 comparators): 1.
3. **"Not worse than the trees":** none of the 13 is worse than the trees by more than 2 paired errors.
   **"Better":** not worse, and at least one of the 13 better by more than 2 paired errors.
4. **The summary line:** for each number format (float, 8 bits, 6 bits), the smallest size of the ladder (about 1,500,
   3,000, 6,000 and 12,000 multiplications per track) that is not worse; and whether any size is better.
5. **Reported beside it, not part of the criterion:** the clean MVA's AUC and its efficiency at the window's 10 %
   non-clean working point; the start-radius MVA's key figures; the share of each change carried by one test track.
6. **Which network counts for a size and number format:** at least 3 seeded trials; a trial with a non-finite
   validation loss is failed; a trial whose validation objective is more than 0.05 nats per track above the median of
   its trials is outlying; both are discarded. Of the rest, the best by the validation objective of that number
   format (the joint training loss of the seven outputs on the validation events). The test events are never used
   for a choice.
7. **The window form** (the prompt / displaced window as an input, or as two output sets) is chosen once, at about
   3,000 multiplications, by the same validation objective, before the ladder; the ladder then uses it.
   - **Amended 09:27 CST, before the window-form trainings:** the choice uses the validation objective of the six
     track-quality outputs only. Reason, found while fixing the training recipe on validation tracks: with the window
     as an input, the window bit (|refit d0| > 0.02 cm) reaches the start-radius output through the shared trunk. For
     it, that bit is a d0-derived input its trees do not have, and it alone moved the start-radius validation loss by
     0.033 (one trial). Its effect is reported separately.
8. **The d0 late injection and the leak check** are measurements, not decisions.

**Verdict.** The criterion was applied unchanged to every form; the results are in "Answer first" and the tables:
- the all-network design without any d0 pair: only 12,432 at 8 bits passes (over the DSPs);
- with the ruled pair late: 6,072 at 8 and 6 bits passes;
- the combined designs pass from 1,554 (distilled, 8 bits) or 2,772-3,200 (five-output network + clean trees + a
  start-radius tree or network).

(The tables are in the sections above and below.)

## Augmentation and distillation from a larger network_seedlessRefit: pre-declared (written 2026-11-24, 00:10 CST, before any of these trainings)

All on the ruled baseline (the d0 pair late, all seven outputs, recipe r2), scenario AAAA.

1. **Which symmetries.**
   - φ rotation: no input carries φ (no φ0, no sector or module index). A rotation is the identity on the inputs and
     the targets, so it adds nothing; not trained.
   - η reflection (z → −z): the odd inputs are measured, not assumed (`symcheck.py`: per input, KS distance of
     x | tanL > 0 against x and against −x | tanL < 0). A classifier test must also pass: a classifier separating
     tanL > 0 tracks from reflected tanL < 0 tracks, targets included, reaches an AUC within 3 errors (+0.005) of 0.5.
     If it fails, no reflection training is run (train.py refuses).
   - Input noise: uniform within ±f standard deviations of each continuous encoded input (f = 0.1, 0.25, 0.5; at
     most 0.5 as asked). Not on the binary inputs, the integer counts or a zeroed sentinel.
2. **Choosing the augmentation (validation only).**
   - Candidates: R, N0.1, N0.25, N0.5, R+N0.25, float, seeds 1-3, at 3,000 and 6,000 multiplications.
   - Score: the median over the kept trials of the validation objective. The validation targets are the truth, so
     this is the same objective as the no-augmentation network's (its seeds 1-3).
   - Chosen: the lowest mean over the two sizes, if it beats the no-augmentation network by more than the larger of
     the two seed spreads at both sizes. Otherwise no augmentation is adopted, and that is the answer.
3. **The ladder with the chosen augmentation**: 4 sizes × 5 seeds, float, 8 and 6 bits. Judged by the pre-declared
   criterion above (13 comparisons against the trees, the ruled baseline). It is also compared paired against the
   no-augmentation network of the same size and format.
4. **The larger-network teacher.**
   - The teacher is the float ensemble of three networks with trunk 256, 64 and start-radius hidden width 48: about
     40,000 multiplications per track, not meant to fit a device. It uses the chosen augmentation (none if none).
   - Its outputs are averaged: P(clean), σ² and the start-radius probabilities.
   - The teacher itself is scored on test against the trees (reported, no choice).
5. **The students.**
   - The four ladder sizes, 5 seeds, the chosen augmentation, teacher share λ = 0.5 and 0.25.
   - The clean label is mixed too (y → (1 − λ) y + λ P_teacher(clean)). The earlier tree-teacher runs mixed only the
     widths and the start-radius curve.
   - Trial choice within a configuration: evaluate.py's rule, on that configuration's (mixed) validation objective.
   - Judged by the same 13-comparison criterion. Between λ values and against no distillation: reported, not chosen.
   - Caveat, known in advance: the teacher's outputs on the training tracks are in-sample.
6. **Amendment, 2026-11-24 00:50 CST, after the first teacher member and before any student.**
   - The 41,800-multiplication teacher overfits by pass 9 of 80. Its validation objective, 97.06, is worse than the
     6,000 network's 96.95, so it is likely a weak teacher. The pre-declared runs go ahead unchanged.
   - Added: a second teacher, the float ensemble of the ten truth-trained ladder networks at 6,000 and 12,000 (the
     ruled baseline, 5 seeds each), averaged the same way.
   - Its students: the same configurations as item 5, at λ = 0.5 only.
   - Both teachers' validation information is recorded before their students are read.

## Augmentation and distillation from a larger network_seedlessRefit: results (measured 2026-11-24)

Full tables: `OUT/augtables_AAAA.md` (from `augeval_AAAA_augT.json`, `augeval_AAAA_TnnE612.json`); symmetry checks
`OUT/symcheck{,2,3}_AAAA.json`; augmentation choice `OUT/choose_aug_AAAA.json`; teachers' validation `cache/AAAA_nn*_val.json`.

1. **η reflection is not a symmetry of these inputs, so it was not used (the pre-declared gate held).**
   - A classifier separates tanL > 0 tracks from reflected tanL < 0 tracks at AUC 0.788 ± 0.003, targets included.
     The control without reflection gives 1.000.
   - The cause: **trkMVA1, the upstream OT track MVA, is z-asymmetric.** On its own it separates the hemispheres at
     AUC 0.638 ± 0.004. Every other even input alone gives 0.500-0.505, the |signed χ²| as a group 0.502.
   - Without trkMVA1:
     - reflecting only tanL and r_tanL leaves AUC 0.538 ± 0.004;
     - reflecting with the parities measured from the marginals gives 0.594 ± 0.003 (the signed χ² of IL4, ID1 and ID2
       in y carry it).
     So the zero-centred signed χ² parities cannot be read from marginals. They need the module local-frame
     conventions of the geometry.
   - φ rotation is the identity on these inputs (no φ input), so it was not trained.
   - Worth a look upstream: an L1 OT track MVA that scores +z and −z tracks differently.
2. **Input noise: no gain, so no augmentation is adopted by the pre-declared rule.**

   | | 3,000 | 6,000 |
   |---|---|---|
   | none | 96.973 ± 0.021 | 96.948 ± 0.011 |
   | ±0.1σ | +0.017 | −0.022 |
   | ±0.25σ | +0.003 | +0.029 |
   | ±0.5σ | +0.094 | +0.093 |

   Validation objective, float, seeds 1-3: the no-augmentation network as median ± seed spread, each noise level as
   the change against it (lower is better). Only ±0.1σ at 6,000 is lower, and not by the margin required at both
   sizes. ±0.5σ hurts. On test (paired) the noisy networks gain a little start-radius loss (+0.001) and prompt 1/R. They
   do not fix prompt clean, and the clean displaced check stays at −0.04 to −0.18.
3. **Teachers.**
   - The 41,800-multiplication network overfits by pass 9 (single networks 96.98-97.06 on validation).
   - Its 3-member ensemble is not worse than the trees on the 13 comparisons (better on prompt 1/R).
   - The 10-network ensemble (6,000 and 12,000 ladder networks, about 92,000 multiplications in all) is better than
     the trees on prompt 1/R, displaced clean and displaced d0, and the start-radius loss is +0.0011 ± 0.0006.
   - **Even this ensemble keeps the network's clean-output problem:** prompt clean AUC −0.009 ± 0.004, efficiency at
     10 % −0.072 ± 0.035, clean check (particles at 0.1-1 mm) −0.090 ± 0.041. So the displaced-track penalty of a
     network's clean output is structural, not a matter of size or seed.
4. **All-network students (clean label distilled too).**
   - Teacher share 0.25: worse on prompt clean at every size.
   - Teacher share 0.5:
     - with the 10-network teacher, not worse on all 13 at 3,000, 6,000 and 12,000 in float, 8 and 6 bits (no
       distillation: only 6,000 at 8 and 6 bits);
     - against no distillation, prompt 1/R +0.002 to +0.011, start-radius +0.0005 to +0.0016;
     - **but the clean check stays at −0.04 to −0.12, beyond 2 errors in about half the cases**, as without
       distillation. The all-network design passes the 13 comparisons and still fails the displaced-track check.
5. **Six-output network + the present clean trees, distilled from the 10-network ensemble (λ = 0.5): not worse on all
   13 at every size and format, down to 1,554 multiplications at 6 bits** (better on prompt 1/R everywhere, and on
   start-radius at 12,000).
   - The clean check is 0 by construction, because the clean MVA is the present one.
   - Against the same design distilled from the trees: prompt 1/R +0.002 to +0.011 (beyond 2 errors at 10 of 12
     points). Start-radius −0.0003 to −0.0010: the tree teacher of the start-radius output is its trees with the
     former inputs, a strong target. The others are within errors.
   - At 1,500 the tree-teacher version failed (prompt d0 at 6 bits; displaced z0 and tanL with no distillation).
   - **[superseded 2026-11-24: per-time-slice costs; see the Final block]** Cost of the smallest passing point (designs.py's model): about 2,583 DSPs at 1.93 tracks per clock (0.21 of a
     VU13P; 0.18 of the 14,352 DSP58 of the Versal target, the Premium VP1802; corrected 2026-11-24 from a wrong comparison with the Prime VM1802). LUTs about 86,000 at 6 bits including two copies of the clean trees (69,000 as first written, with one copy);
     33-46 clocks.
   - The trial choice for distilled runs uses their mixed validation targets (as pre-declared), so their validation
     numbers are not comparable with the truth-trained ones.
6. **Not done:** IAAA and AAII; a reflection with geometry-derived parities and trkMVA1 left out or symmetrised
   (a different input list); pruning; firmware. The FPGA build path is scoped in
   `~/smartpixels/doc-archive/fpga-build-scoping/SCOPING.md`.

## Using the clean MVA's spare clocks (trees_seedlessRefit): pre-declared (written 2026-11-24, 17:40 CST, before any of these trainings)

Rulings applied (physicist, 2026-11-24):
- the clean MVA stays as trees;
- the start-radius MVA is the distilled output of the shared network;
- the network reads |d0| beside the d0 variance (no ratio).

Their question: the network takes 33-46 clocks and the clean trees about 12, so can the clean trees use the spare
clocks?

1. **Reference:** the present clean MVA (100 trees of depth 3 per window on the common list; the stored final-list
   models).
2. **Variants:**
   - (a) larger clean forests on the common list: 200 × 3, 400 × 3, 100 × 4, 200 × 4, 100 × 5 (trees × depth, per
     window).
   - (b) stacking: the clean forest (100 × 3, 200 × 3 and 100 × 4) with the network's outputs as extra inputs. These
     are the five log σ̂ of the track's own window, and three start-radius logits (P(produced beyond 0.01 cm), beyond
     0.1 cm, and beyond the first crossing).
   - (c) the same with the network's last hidden layer (its 12 values) instead of its outputs.
3. **Network for (b) and (c):** the ruled one. It has six outputs (the five resolution MVAs + start-radius), |d0| and
   the d0 variance late in the start-radius output, and teacher share 0.5 from the trees. Size: 1,554 multiplications
   (ladder step 1,500, the cost-optimal size), 8 bits, quantization-aware, 5 seeds, the trial chosen by the
   pre-declared rule. Its outputs on the training tracks are in-sample (no cross-fitting); stated, not corrected.
4. **Recipe of every forest:** the tree study's: learning rate 0.1, 20 trials (trial 0 deterministic, then subsample and
   column sampling 0.8), the best by the validation clean information, per window.
5. **Metrics, each variant minus the reference, paired:**
   - per window: clean information, AUC, efficiency of clean tracks at 10 % of non-clean tracks kept;
   - the displaced-track check: efficiency for clean tracks of particles at 0.01-0.1 cm and ≥ 0.1 cm, raw and minus
     the same inside 0.01 cm.
6. **"Improves":** clean information better beyond 2 paired errors in at least one window, not worse beyond 2 errors
   in the other, and no displaced-track value (raw or corrected) worse beyond 2 errors. Each variant is judged
   separately; nothing is chosen.
7. **Costs [estimated]:**
   - LUTs: 12 per comparator, both windows (written as two copies per time slice; per copy is half);
   - forest clocks: depth + ceil(log2 trees) + 2;
   - chain latency: (a) the larger of network and forest; (b) network + forest; (c) the network's shared layers +
     forest.
8. **Reported, not a criterion:** whether the prompt-window efficiency at 10 % keeps rising with forest size (the
   class-balance question).

## Using the clean MVA's spare clocks (trees_seedlessRefit): results (measured 2026-11-24, 17:48 CST)

Each variant minus the present clean MVA, paired, on the same test tracks (`*` beyond 2 errors). "check":
clean-output efficiency at the 10 % working point for clean tracks of particles produced 0.1-1 mm out (prompt window)
or ≥ 1 mm out (displaced window). "corrected": minus the same difference for particles inside 0.1 mm. LUTs: two
copies, 12 per comparator, both windows; one copy is half. Chain clocks [estimated]. The network's rebuilt fixed-point outputs
equal its stored test outputs exactly (`cache/AAAA_netfeatures_qat8.json`). Files: `OUT/cleaneval_AAAA.{md,json}`,
`OUT/cleantrees_AAAA_{big,stackout,stackhid}/`.

Present clean MVA (100 × 3 per window): prompt information 0.0431, AUC 0.9055, efficiency 0.696; displaced 0.4830, 0.9767, 0.963. Network for stacking: AAAA_alpha_beta_sets_s1500_d0latevar_hd0+z0+tanl+rinv+phi+start_kd0.5c_r2_seed3 (1,554 multiplications, 8 bits), its clocks 33-46, its shared layers 16-23.

| clean forest | trees × depth | info p | AUC p | eff. p | info d | AUC d | eff. d | check p 0.01-0.1 cm (raw / corrected) | check d ≥ 0.1 cm (raw / corrected) | improves | LUTs, two copies (one copy: half) | chain clocks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| retrained, common list | 100 x 3 | +0.0001 ± 0.0003 | -0.0014 ± 0.0016 | -0.006 ± 0.016 | -0.0001 ± 0.0009 | +0.0000 ± 0.0003 | +0.002 ± 0.003 | -0.003 ± 0.020 / +0.003 ± 0.013 | +0.000 ± 0.005 / -0.003 ± 0.007 | no | 33,360 | 12-12 |
| larger forest, common list | 200 x 3 | +0.0011 ± 0.0003 * | -0.0003 ± 0.0021 | -0.020 ± 0.024 | +0.0071 ± 0.0018 * | +0.0008 ± 0.0005 | +0.003 ± 0.004 | -0.022 ± 0.027 / -0.002 ± 0.018 | -0.005 ± 0.005 / -0.017 ± 0.008 * | no | 66,456 | 33-46 |
| larger forest, common list | 400 x 3 | +0.0012 ± 0.0004 * | -0.0034 ± 0.0025 | -0.039 ± 0.023 | +0.0096 ± 0.0025 * | +0.0013 ± 0.0007 | +0.001 ± 0.003 | -0.030 ± 0.030 / +0.009 ± 0.020 | +0.005 ± 0.005 / +0.003 ± 0.007 | yes | 131,664 | 33-46 |
| larger forest, common list | 100 x 4 | +0.0013 ± 0.0004 * | +0.0029 ± 0.0018 | +0.004 ± 0.018 | +0.0076 ± 0.0015 * | +0.0007 ± 0.0004 | +0.005 ± 0.003 | -0.019 ± 0.023 / -0.023 ± 0.015 | +0.007 ± 0.005 / -0.002 ± 0.007 | yes | 69,480 | 33-46 |
| larger forest, common list | 200 x 4 | +0.0013 ± 0.0004 * | +0.0005 ± 0.0022 | -0.002 ± 0.025 | +0.0111 ± 0.0024 * | +0.0014 ± 0.0007 | +0.005 ± 0.004 | +0.027 ± 0.026 / +0.030 ± 0.026 | +0.005 ± 0.006 / -0.003 ± 0.008 | yes | 134,424 | 33-46 |
| larger forest, common list | 100 x 5 | +0.0010 ± 0.0004 * | +0.0007 ± 0.0020 | -0.008 ± 0.029 | +0.0095 ± 0.0021 * | +0.0013 ± 0.0006 * | +0.006 ± 0.003 * | +0.003 ± 0.033 / +0.011 ± 0.022 | +0.012 ± 0.006 / +0.003 ± 0.008 | yes | 129,240 | 33-46 |
| + the network's 8 outputs | 100 x 3 | -0.0003 ± 0.0005 | +0.0021 ± 0.0033 | -0.011 ± 0.028 | +0.0025 ± 0.0026 | -0.0003 ± 0.0008 | +0.002 ± 0.004 | -0.466 ± 0.047 * / -0.461 ± 0.033 * | -0.016 ± 0.009 / -0.019 ± 0.011 | no | 33,384 | 45-58 |
| + the network's 8 outputs | 200 x 3 | +0.0007 ± 0.0004 | +0.0043 ± 0.0031 | +0.001 ± 0.026 | +0.0076 ± 0.0030 * | +0.0003 ± 0.0009 | +0.005 ± 0.005 | -0.384 ± 0.042 * / -0.390 ± 0.032 * | -0.012 ± 0.009 / -0.021 ± 0.010 * | no | 66,120 | 46-59 |
| + the network's 8 outputs | 100 x 4 | +0.0007 ± 0.0005 | +0.0059 ± 0.0030 | +0.012 ± 0.024 | +0.0087 ± 0.0027 * | +0.0009 ± 0.0008 | +0.005 ± 0.004 | -0.436 ± 0.050 * / -0.454 ± 0.041 * | -0.009 ± 0.009 / -0.021 ± 0.011 * | no | 68,760 | 46-59 |
| + the network's last hidden layer | 100 x 3 | -0.0008 ± 0.0005 | -0.0054 ± 0.0027 | -0.024 ± 0.023 | +0.0013 ± 0.0024 | +0.0001 ± 0.0008 | +0.000 ± 0.004 | -0.014 ± 0.032 / +0.010 ± 0.020 | -0.007 ± 0.007 / -0.009 ± 0.009 | no | 33,312 | 28-35 |
| + the network's last hidden layer | 200 x 3 | +0.0002 ± 0.0005 | -0.0040 ± 0.0028 | -0.037 ± 0.025 | +0.0051 ± 0.0027 | +0.0002 ± 0.0008 | +0.004 ± 0.004 | -0.014 ± 0.031 / +0.024 ± 0.021 | -0.005 ± 0.006 / -0.015 ± 0.008 | no | 65,856 | 29-36 |
| + the network's last hidden layer | 100 x 4 | +0.0003 ± 0.0006 | -0.0066 ± 0.0029 * | -0.044 ± 0.022 | +0.0049 ± 0.0027 | +0.0005 ± 0.0009 | +0.000 ± 0.004 | -0.008 ± 0.032 / +0.036 ± 0.020 | -0.012 ± 0.007 / -0.021 ± 0.010 * | no | 68,640 | 29-36 |

1. **Gain of each variant.**
   - **(a) Larger forest beside the network.** It gains clean information in both windows: prompt +0.0010 to +0.0013
     nats (2.5-3.7 errors, about +3 % of 0.043), displaced +0.007 to +0.011.
     - 400 × 3, 100 × 4, 200 × 4 and 100 × 5 meet the pre-declared "improves"; 200 × 3 fails on the corrected
       displaced check (−0.017 ± 0.008).
     - The cheapest that improves is 100 × 4: about 34,700 LUTs per copy against 16,700 today (+18,000 per copy).
     - Its forest takes 13 clocks, inside the network's 33-46, so no added latency.
     - Larger forests cost 129,000-134,000 LUTs for no further gain.
   - **(b) Stacking on the network's outputs:** no measurable gain (prompt −0.0003 to +0.0007), and it fails the
     displaced-track check (below). It also lengthens the chain to 45-59 clocks.
   - **(c) Stacking on the network's last hidden layer:** no gain (prompt −0.0008 to +0.0003; AUC −0.004 to −0.007).
     100 × 4 is worse on the corrected displaced check (−0.021 ± 0.010). It would fit the spare clocks (28-36), but
     there is nothing to gain.
2. **Do trees hit the class-balance limit too? Yes, in the working point.**
   - The prompt efficiency at 10 % does not rise with forest size: −0.039 to +0.004 against today, all within errors,
     and the AUC ±0.003.
   - The extra trees improve the log-loss information (the calibration of the 97.7 % clean bulk), not the separation
     at the 2.3 % non-clean tail that sets the working point.
   - In the displaced window (40.5 % clean) the efficiency rises a little (+0.001 to +0.006; 100 × 5 beyond 2 errors).
3. **Does stacking import d0 information? Yes, on the outputs; no, on the hidden layer.**
   - **On the outputs:** the clean trees given the network's outputs keep far fewer clean tracks of particles produced
     0.1-1 mm out, −0.38 to −0.47 raw, beyond 2 errors at every shape. Corrected it is the same (−0.39 to −0.46), so
     it is a displaced-specific penalty, not a general one.
     - This is the trees' trap again (−0.375 with the d0 pair in the clean MVA).
     - The carrier is the start-radius output, which reads |d0| beside its variance. Stacking on the five resolution
       estimates without the start-radius logits was not measured.
     - The displaced window's ≥ 1 mm check is also lower (corrected −0.019 to −0.021, beyond 2 errors at 200 × 3 and
       100 × 4).
   - **On the hidden layer:** the shared layers never see the pair. The prompt check is clean: raw −0.008 to −0.014,
     corrected +0.010 to +0.036, both within errors. The displaced corrected check is −0.009 to −0.021 (beyond 2
     errors at 100 × 4 only): the small leak of the joint training seen before.
4. **Plainly:** the one way the spare clocks help is a larger clean forest on the common list beside the network,
   for example 100 × 4. It buys about +3 % prompt clean information and about +1.6 % displaced, no working-point gain,
   and +18,000 LUTs per copy, at no added latency. Stacking on the network's outputs brings back the d0 trap.
   Stacking on its hidden layer brings nothing.

## The ruled design_seedlessRefit in the other detector scenarios: pre-declared (written 2026-11-24, 18:15 CST, before any of these trainings)

1. **Design:**
   - **The six-output network** (the five resolution MVAs + start-radius), at ladder step 1,500. Every scenario has
     the same 81 inputs (the inputs of an absent surface are constant and enter as 0), so it is about 1,554
     multiplications per track.
   - **The d0 inputs:** |d0| and the d0 variance enter only the start-radius output.
   - **Distillation:** at share 0.5 from that scenario's trees, the six from final_alpha_beta_<scen> and the
     start-radius from start_present_<scen>, as for AAAA.
   - **Clean MVA:** the scenario's present clean trees (100 × 3 per window), and a 100 × 4 forest retrained with the
     tree study's recipe (20 trials, best by validation).
2. **Trials:** 5 seeds; float, and 8 and 6 bits quantization-aware. The trial is chosen by the pre-declared rule.
3. **Comparisons:**
   - The 13 comparisons against that scenario's seven present tree models.
   - The start-radius output against start_finald0_alpha_beta_<scen> (its trees on the common list + the pair), and
     also reported against start_present_<scen>.
   - The criterion is unchanged: not worse = none of the 13 worse by more than 2 paired errors.
4. **Displaced-track check:** for the clean MVA, raw and corrected. It is 0 by construction with the present trees and
   measured for 100 × 4.
5. **Reproduction first:** each scenario's tree baselines are reproduced from the stored models before training
   (repro.py), and the tree teacher is checked against the stored test outputs (teacher.py).
6. **Order:** IAAA, AAII, then AAAI, IAAI, IIAA.

- **Amendment, 18:27 CST (coordinator), before these trainings:**
  - AAAI, IAAI and IIAA are run at 8 bits (with float), not 6, with the same design, criterion and checks.
  - **IAAA capacity check:** the same design at ladder step 3,000, 8 bits, 5 seeds. Only the prompt d0 difference and
    the multiplication count are reported.
  - The AAAA 6-bit failure is recorded as found; the ensemble teacher is not rerun.

## The ruled design_seedlessRefit in the other detector scenarios: results (measured 2026-11-24)

Reproduction first: repro.py gives difference 0 for IAAA, AAII, AAAI, IAAI and IIAA (the stored tree models re-predicted, every metric),
and the tree teacher equals the stored test outputs (0). Trials: 5 seeds each, none discarded. Per scenario, the
ruled design minus its seven present tree models (`OUT/scenario_<scen>.{md,json}`):

**AAAA_seedlessRefit** — the ruled design_seedlessRefit minus the seven present tree models_seedlessRefit (information per MVA and window; start-radius: test-loss gain against its trees on the common list + the pair, loss 0.1188; `*` beyond 2 paired errors)

| format | clean MVA | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| float | present 100 × 3 | +0.000 ± 0.000 | +0.001 ± 0.002 | +0.037 ± 0.034 | +0.010 ± 0.007 | +0.007 ± 0.002 * | -0.003 ± 0.003 | +0.000 ± 0.000 | -0.002 ± 0.010 | -0.029 ± 0.026 | -0.014 ± 0.017 | -0.010 ± 0.028 | +0.197 ± 0.195 | +0.0002 ± 0.0007 | not worse; better: 1/R prompt | -0.0009 ± 0.0005 | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| float | 100 × 4 | +0.001 ± 0.000 * | +0.001 ± 0.002 | +0.037 ± 0.034 | +0.010 ± 0.007 | +0.007 ± 0.002 * | -0.003 ± 0.003 | +0.008 ± 0.001 * | -0.002 ± 0.010 | -0.029 ± 0.026 | -0.014 ± 0.017 | -0.010 ± 0.028 | +0.197 ± 0.195 | +0.0002 ± 0.0007 | not worse; better: clean prompt, 1/R prompt, clean displaced | -0.0009 ± 0.0005 | -0.019 ± 0.023 / -0.023 ± 0.015 | +0.007 ± 0.005 / -0.002 ± 0.007 |
| 8 bits | present 100 × 3 | +0.000 ± 0.000 | +0.001 ± 0.002 | +0.037 ± 0.033 | +0.011 ± 0.007 | +0.007 ± 0.002 * | -0.002 ± 0.003 | +0.000 ± 0.000 | -0.003 ± 0.010 | -0.030 ± 0.027 | -0.009 ± 0.018 | -0.012 ± 0.027 | +0.194 ± 0.196 | +0.0003 ± 0.0007 | not worse; better: 1/R prompt | -0.0008 ± 0.0005 | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 8 bits | 100 × 4 | +0.001 ± 0.000 * | +0.001 ± 0.002 | +0.037 ± 0.033 | +0.011 ± 0.007 | +0.007 ± 0.002 * | -0.002 ± 0.003 | +0.008 ± 0.001 * | -0.003 ± 0.010 | -0.030 ± 0.027 | -0.009 ± 0.018 | -0.012 ± 0.027 | +0.194 ± 0.196 | +0.0003 ± 0.0007 | not worse; better: clean prompt, 1/R prompt, clean displaced | -0.0008 ± 0.0005 | -0.019 ± 0.023 / -0.023 ± 0.015 | +0.007 ± 0.005 / -0.002 ± 0.007 |
| 6 bits | present 100 × 3 | +0.000 ± 0.000 | +0.000 ± 0.002 | +0.029 ± 0.028 | +0.001 ± 0.010 | +0.004 ± 0.002 * | -0.005 ± 0.003 | +0.000 ± 0.000 | -0.011 ± 0.013 | -0.073 ± 0.030 * | -0.012 ± 0.022 | -0.017 ± 0.017 | +0.146 ± 0.141 | -0.0005 ± 0.0007 | worse: z0 displaced; better: 1/R prompt | -0.0016 ± 0.0007 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 6 bits | 100 × 4 | +0.001 ± 0.000 * | +0.000 ± 0.002 | +0.029 ± 0.028 | +0.001 ± 0.010 | +0.004 ± 0.002 * | -0.005 ± 0.003 | +0.008 ± 0.001 * | -0.011 ± 0.013 | -0.073 ± 0.030 * | -0.012 ± 0.022 | -0.017 ± 0.017 | +0.146 ± 0.141 | -0.0005 ± 0.0007 | worse: z0 displaced; better: clean prompt, 1/R prompt, clean displaced | -0.0016 ± 0.0007 * | -0.019 ± 0.023 / -0.023 ± 0.015 | +0.007 ± 0.005 / -0.002 ± 0.007 |

**IAAA_seedlessRefit** — the ruled design_seedlessRefit minus the seven present tree models_seedlessRefit (information per MVA and window; start-radius: test-loss gain against its trees on the common list + the pair, loss 0.1391; `*` beyond 2 paired errors)

| format | clean MVA | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| float | present 100 × 3 | +0.000 ± 0.000 | -0.002 ± 0.001 * | +0.013 ± 0.009 | +0.015 ± 0.008 | +0.006 ± 0.001 * | -0.001 ± 0.002 | +0.000 ± 0.000 | +0.020 ± 0.022 | -0.119 ± 0.060 | +0.001 ± 0.019 | +0.036 ± 0.029 | +0.013 ± 0.020 | +0.0003 ± 0.0005 | worse: d0 prompt; better: 1/R prompt | -0.0017 ± 0.0005 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| float | 100 × 4 | +0.001 ± 0.000 * | -0.002 ± 0.001 * | +0.013 ± 0.009 | +0.015 ± 0.008 | +0.006 ± 0.001 * | -0.001 ± 0.002 | +0.009 ± 0.001 * | +0.020 ± 0.022 | -0.119 ± 0.060 | +0.001 ± 0.019 | +0.036 ± 0.029 | +0.013 ± 0.020 | +0.0003 ± 0.0005 | worse: d0 prompt; better: clean prompt, 1/R prompt, clean displaced | -0.0017 ± 0.0005 * | +0.003 ± 0.032 / +0.010 ± 0.019 | +0.000 ± 0.008 / -0.000 ± 0.008 |
| 8 bits | present 100 × 3 | +0.000 ± 0.000 | -0.003 ± 0.001 * | +0.013 ± 0.009 | +0.015 ± 0.007 * | +0.006 ± 0.001 * | -0.001 ± 0.002 | +0.000 ± 0.000 | +0.019 ± 0.021 | -0.127 ± 0.064 | +0.001 ± 0.019 | +0.036 ± 0.029 | +0.014 ± 0.020 | +0.0003 ± 0.0005 | worse: d0 prompt; better: tanL prompt, 1/R prompt | -0.0017 ± 0.0005 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 8 bits | 100 × 4 | +0.001 ± 0.000 * | -0.003 ± 0.001 * | +0.013 ± 0.009 | +0.015 ± 0.007 * | +0.006 ± 0.001 * | -0.001 ± 0.002 | +0.009 ± 0.001 * | +0.019 ± 0.021 | -0.127 ± 0.064 | +0.001 ± 0.019 | +0.036 ± 0.029 | +0.014 ± 0.020 | +0.0003 ± 0.0005 | worse: d0 prompt; better: clean prompt, tanL prompt, 1/R prompt, clean displaced | -0.0017 ± 0.0005 * | +0.003 ± 0.032 / +0.010 ± 0.019 | +0.000 ± 0.008 / -0.000 ± 0.008 |
| 6 bits | present 100 × 3 | +0.000 ± 0.000 | -0.003 ± 0.001 * | +0.010 ± 0.009 | +0.015 ± 0.008 * | +0.003 ± 0.002 | -0.001 ± 0.002 | +0.000 ± 0.000 | +0.014 ± 0.022 | -0.141 ± 0.071 | -0.001 ± 0.019 | +0.035 ± 0.029 | +0.003 ± 0.018 | -0.0001 ± 0.0006 | worse: d0 prompt; better: tanL prompt | -0.0021 ± 0.0006 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 6 bits | 100 × 4 | +0.001 ± 0.000 * | -0.003 ± 0.001 * | +0.010 ± 0.009 | +0.015 ± 0.008 * | +0.003 ± 0.002 | -0.001 ± 0.002 | +0.009 ± 0.001 * | +0.014 ± 0.022 | -0.141 ± 0.071 | -0.001 ± 0.019 | +0.035 ± 0.029 | +0.003 ± 0.018 | -0.0001 ± 0.0006 | worse: d0 prompt; better: clean prompt, tanL prompt, clean displaced | -0.0021 ± 0.0006 * | +0.003 ± 0.032 / +0.010 ± 0.019 | +0.000 ± 0.008 / -0.000 ± 0.008 |

**AAII_seedlessRefit** — the ruled design_seedlessRefit minus the seven present tree models_seedlessRefit (information per MVA and window; start-radius: test-loss gain against its trees on the common list + the pair, loss 0.1411; `*` beyond 2 paired errors)

| format | clean MVA | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| float | present 100 × 3 | +0.000 ± 0.000 | +0.005 ± 0.002 * | +0.040 ± 0.036 | +0.004 ± 0.005 | +0.009 ± 0.002 * | +0.002 ± 0.001 | +0.000 ± 0.000 | +0.070 ± 0.023 * | -0.016 ± 0.025 | +0.035 ± 0.040 | -0.003 ± 0.016 | +0.310 ± 0.224 | -0.0001 ± 0.0006 | not worse; better: d0 prompt, 1/R prompt, d0 displaced | -0.0013 ± 0.0006 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| float | 100 × 4 | +0.002 ± 0.000 * | +0.005 ± 0.002 * | +0.040 ± 0.036 | +0.004 ± 0.005 | +0.009 ± 0.002 * | +0.002 ± 0.001 | +0.007 ± 0.001 * | +0.070 ± 0.023 * | -0.016 ± 0.025 | +0.035 ± 0.040 | -0.003 ± 0.016 | +0.310 ± 0.224 | -0.0001 ± 0.0006 | not worse; better: clean prompt, d0 prompt, 1/R prompt, clean displaced, d0 displaced | -0.0013 ± 0.0006 * | +0.008 ± 0.022 / +0.005 ± 0.013 | +0.011 ± 0.007 / +0.013 ± 0.009 |
| 8 bits | present 100 × 3 | +0.000 ± 0.000 | +0.004 ± 0.002 * | +0.040 ± 0.037 | +0.003 ± 0.005 | +0.009 ± 0.002 * | +0.002 ± 0.001 | +0.000 ± 0.000 | +0.070 ± 0.023 * | -0.016 ± 0.024 | +0.035 ± 0.040 | -0.006 ± 0.015 | +0.309 ± 0.225 | -0.0000 ± 0.0006 | not worse; better: d0 prompt, 1/R prompt, d0 displaced | -0.0013 ± 0.0007 | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 8 bits | 100 × 4 | +0.002 ± 0.000 * | +0.004 ± 0.002 * | +0.040 ± 0.037 | +0.003 ± 0.005 | +0.009 ± 0.002 * | +0.002 ± 0.001 | +0.007 ± 0.001 * | +0.070 ± 0.023 * | -0.016 ± 0.024 | +0.035 ± 0.040 | -0.006 ± 0.015 | +0.309 ± 0.225 | -0.0000 ± 0.0006 | not worse; better: clean prompt, d0 prompt, 1/R prompt, clean displaced, d0 displaced | -0.0013 ± 0.0007 | +0.008 ± 0.022 / +0.005 ± 0.013 | +0.011 ± 0.007 / +0.013 ± 0.009 |
| 6 bits | present 100 × 3 | +0.000 ± 0.000 | +0.004 ± 0.002 * | +0.039 ± 0.041 | +0.004 ± 0.006 | +0.006 ± 0.002 * | +0.001 ± 0.001 | +0.000 ± 0.000 | +0.067 ± 0.022 * | -0.023 ± 0.024 | +0.030 ± 0.039 | -0.026 ± 0.017 | +0.294 ± 0.215 | -0.0003 ± 0.0007 | not worse; better: d0 prompt, 1/R prompt, d0 displaced | -0.0015 ± 0.0007 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 6 bits | 100 × 4 | +0.002 ± 0.000 * | +0.004 ± 0.002 * | +0.039 ± 0.041 | +0.004 ± 0.006 | +0.006 ± 0.002 * | +0.001 ± 0.001 | +0.007 ± 0.001 * | +0.067 ± 0.022 * | -0.023 ± 0.024 | +0.030 ± 0.039 | -0.026 ± 0.017 | +0.294 ± 0.215 | -0.0003 ± 0.0007 | not worse; better: clean prompt, d0 prompt, 1/R prompt, clean displaced, d0 displaced | -0.0015 ± 0.0007 * | +0.008 ± 0.022 / +0.005 ± 0.013 | +0.011 ± 0.007 / +0.013 ± 0.009 |


**AAAI_seedlessRefit**, 1,554 multiplications per track (1,242 needing a DSP) — the ruled design_seedlessRefit minus the seven present tree models_seedlessRefit (information per MVA and window; start-radius: test-loss gain against its trees on the common list + the pair, loss 0.1261; `*` beyond 2 paired errors)

| format | clean MVA | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| float | present 100 × 3 | +0.000 ± 0.000 | +0.002 ± 0.001 | +0.059 ± 0.046 | +0.009 ± 0.006 | +0.008 ± 0.001 * | +0.006 ± 0.002 * | +0.000 ± 0.000 | +0.012 ± 0.014 | +0.007 ± 0.026 | +0.025 ± 0.021 | +0.014 ± 0.011 | +0.191 ± 0.161 | -0.0003 ± 0.0007 | not worse; better: 1/R prompt, phi prompt | -0.0015 ± 0.0006 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| float | 100 × 4 | +0.001 ± 0.000 | +0.002 ± 0.001 | +0.059 ± 0.046 | +0.009 ± 0.006 | +0.008 ± 0.001 * | +0.006 ± 0.002 * | +0.006 ± 0.001 * | +0.012 ± 0.014 | +0.007 ± 0.026 | +0.025 ± 0.021 | +0.014 ± 0.011 | +0.191 ± 0.161 | -0.0003 ± 0.0007 | not worse; better: 1/R prompt, phi prompt, clean displaced | -0.0015 ± 0.0006 * | +0.047 ± 0.030 / +0.024 ± 0.020 | +0.003 ± 0.008 / +0.003 ± 0.009 |
| 8 bits | present 100 × 3 | +0.000 ± 0.000 | +0.002 ± 0.001 | +0.058 ± 0.044 | +0.008 ± 0.005 | +0.008 ± 0.001 * | +0.006 ± 0.002 * | +0.000 ± 0.000 | +0.011 ± 0.015 | +0.011 ± 0.026 | +0.025 ± 0.022 | +0.015 ± 0.012 | +0.167 ± 0.142 | -0.0003 ± 0.0007 | not worse; better: 1/R prompt, phi prompt | -0.0015 ± 0.0006 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 8 bits | 100 × 4 | +0.001 ± 0.000 | +0.002 ± 0.001 | +0.058 ± 0.044 | +0.008 ± 0.005 | +0.008 ± 0.001 * | +0.006 ± 0.002 * | +0.006 ± 0.001 * | +0.011 ± 0.015 | +0.011 ± 0.026 | +0.025 ± 0.022 | +0.015 ± 0.012 | +0.167 ± 0.142 | -0.0003 ± 0.0007 | not worse; better: 1/R prompt, phi prompt, clean displaced | -0.0015 ± 0.0006 * | +0.047 ± 0.030 / +0.024 ± 0.020 | +0.003 ± 0.008 / +0.003 ± 0.009 |

**IAAI_seedlessRefit**, 1,554 multiplications per track (1,146 needing a DSP) — the ruled design_seedlessRefit minus the seven present tree models_seedlessRefit (information per MVA and window; start-radius: test-loss gain against its trees on the common list + the pair, loss 0.1493; `*` beyond 2 paired errors)

| format | clean MVA | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| float | present 100 × 3 | +0.000 ± 0.000 | -0.003 ± 0.001 * | +0.015 ± 0.015 | +0.009 ± 0.008 | -0.001 ± 0.002 | -0.002 ± 0.002 | +0.000 ± 0.000 | +0.014 ± 0.025 | +0.018 ± 0.051 | +0.009 ± 0.029 | +0.035 ± 0.030 | -0.004 ± 0.017 | -0.0010 ± 0.0006 | worse: d0 prompt | -0.0014 ± 0.0006 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| float | 100 × 4 | +0.001 ± 0.000 | -0.003 ± 0.001 * | +0.015 ± 0.015 | +0.009 ± 0.008 | -0.001 ± 0.002 | -0.002 ± 0.002 | +0.008 ± 0.001 * | +0.014 ± 0.025 | +0.018 ± 0.051 | +0.009 ± 0.029 | +0.035 ± 0.030 | -0.004 ± 0.017 | -0.0010 ± 0.0006 | worse: d0 prompt; better: clean displaced | -0.0014 ± 0.0006 * | +0.006 ± 0.032 / +0.005 ± 0.018 | -0.002 ± 0.008 / -0.008 ± 0.008 |
| 8 bits | present 100 × 3 | +0.000 ± 0.000 | -0.003 ± 0.001 * | +0.015 ± 0.015 | +0.009 ± 0.008 | -0.001 ± 0.002 | -0.003 ± 0.002 | +0.000 ± 0.000 | +0.017 ± 0.024 | +0.016 ± 0.050 | +0.009 ± 0.029 | +0.032 ± 0.027 | -0.001 ± 0.015 | -0.0007 ± 0.0007 | worse: d0 prompt | -0.0012 ± 0.0006 | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 8 bits | 100 × 4 | +0.001 ± 0.000 | -0.003 ± 0.001 * | +0.015 ± 0.015 | +0.009 ± 0.008 | -0.001 ± 0.002 | -0.003 ± 0.002 | +0.008 ± 0.001 * | +0.017 ± 0.024 | +0.016 ± 0.050 | +0.009 ± 0.029 | +0.032 ± 0.027 | -0.001 ± 0.015 | -0.0007 ± 0.0007 | worse: d0 prompt; better: clean displaced | -0.0012 ± 0.0006 | +0.006 ± 0.032 / +0.005 ± 0.018 | -0.002 ± 0.008 / -0.008 ± 0.008 |

**IIAA_seedlessRefit**, 1,554 multiplications per track (1,146 needing a DSP) — the ruled design_seedlessRefit minus the seven present tree models_seedlessRefit (information per MVA and window; start-radius: test-loss gain against its trees on the common list + the pair, loss 0.1716; `*` beyond 2 paired errors)

| format | clean MVA | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| float | present 100 × 3 | +0.000 ± 0.000 | -0.003 ± 0.001 * | -0.001 ± 0.008 | +0.011 ± 0.007 | -0.014 ± 0.002 * | -0.001 ± 0.002 | +0.000 ± 0.000 | +0.037 ± 0.016 * | +0.020 ± 0.033 | +0.022 ± 0.013 | +0.018 ± 0.023 | +0.029 ± 0.018 | -0.0001 ± 0.0008 | worse: d0 prompt, 1/R prompt; better: d0 displaced | -0.0023 ± 0.0007 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| float | 100 × 4 | +0.000 ± 0.001 | -0.003 ± 0.001 * | -0.001 ± 0.008 | +0.011 ± 0.007 | -0.014 ± 0.002 * | -0.001 ± 0.002 | +0.008 ± 0.001 * | +0.037 ± 0.016 * | +0.020 ± 0.033 | +0.022 ± 0.013 | +0.018 ± 0.023 | +0.029 ± 0.018 | -0.0001 ± 0.0008 | worse: d0 prompt, 1/R prompt; better: clean displaced, d0 displaced | -0.0023 ± 0.0007 * | +0.009 ± 0.032 / -0.009 ± 0.015 | +0.017 ± 0.011 / +0.012 ± 0.009 |
| 8 bits | present 100 × 3 | +0.000 ± 0.000 | -0.003 ± 0.001 * | -0.002 ± 0.008 | +0.011 ± 0.007 | -0.013 ± 0.002 * | -0.001 ± 0.002 | +0.000 ± 0.000 | +0.036 ± 0.015 * | +0.018 ± 0.032 | +0.020 ± 0.013 | +0.021 ± 0.023 | +0.030 ± 0.018 | -0.0002 ± 0.0008 | worse: d0 prompt, 1/R prompt; better: d0 displaced | -0.0024 ± 0.0007 * | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 8 bits | 100 × 4 | +0.000 ± 0.001 | -0.003 ± 0.001 * | -0.002 ± 0.008 | +0.011 ± 0.007 | -0.013 ± 0.002 * | -0.001 ± 0.002 | +0.008 ± 0.001 * | +0.036 ± 0.015 * | +0.018 ± 0.032 | +0.020 ± 0.013 | +0.021 ± 0.023 | +0.030 ± 0.018 | -0.0002 ± 0.0008 | worse: d0 prompt, 1/R prompt; better: clean displaced, d0 displaced | -0.0024 ± 0.0007 * | +0.009 ± 0.032 / -0.009 ± 0.015 | +0.017 ± 0.011 / +0.012 ± 0.009 |

**IAAA_seedlessRefit capacity check (about 3,000 multiplications, 8 bits and float):**

**IAAA_seedlessRefit**, 3,156 multiplications per track (2,480 needing a DSP) — the ruled design_seedlessRefit minus the seven present tree models_seedlessRefit (information per MVA and window; start-radius: test-loss gain against its trees on the common list + the pair, loss 0.1391; `*` beyond 2 paired errors)

| format | clean MVA | clean p | d0 p | z0 p | tanL p | 1/R p | φ p | clean d | d0 d | z0 d | tanL d | 1/R d | φ d | start-radius | verdict (13) | start vs former inputs | clean check p 0.01-0.1 cm (raw / corr.) | clean check d ≥ 0.1 cm (raw / corr.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| float | present 100 × 3 | +0.000 ± 0.000 | -0.001 ± 0.001 | +0.011 ± 0.008 | +0.009 ± 0.007 | +0.009 ± 0.001 * | +0.001 ± 0.001 | +0.000 ± 0.000 | +0.025 ± 0.023 | -0.039 ± 0.024 | -0.009 ± 0.021 | -0.028 ± 0.064 | +0.024 ± 0.020 | +0.0013 ± 0.0005 * | not worse; better: 1/R prompt, start | -0.0007 ± 0.0005 | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| float | 100 × 4 | +0.001 ± 0.000 * | -0.001 ± 0.001 | +0.011 ± 0.008 | +0.009 ± 0.007 | +0.009 ± 0.001 * | +0.001 ± 0.001 | +0.009 ± 0.001 * | +0.025 ± 0.023 | -0.039 ± 0.024 | -0.009 ± 0.021 | -0.028 ± 0.064 | +0.024 ± 0.020 | +0.0013 ± 0.0005 * | not worse; better: clean prompt, 1/R prompt, clean displaced, start | -0.0007 ± 0.0005 | +0.003 ± 0.032 / +0.010 ± 0.019 | +0.000 ± 0.008 / -0.000 ± 0.008 |
| 8 bits | present 100 × 3 | +0.000 ± 0.000 | -0.002 ± 0.001 * | +0.008 ± 0.008 | +0.008 ± 0.006 | +0.008 ± 0.001 * | +0.000 ± 0.002 | +0.000 ± 0.000 | +0.026 ± 0.022 | -0.032 ± 0.023 | -0.010 ± 0.020 | -0.023 ± 0.063 | +0.023 ± 0.018 | +0.0014 ± 0.0005 * | worse: d0 prompt; better: 1/R prompt, start | -0.0006 ± 0.0005 | +0.000 ± 0.000 / +0.000 ± 0.000 | +0.000 ± 0.000 / +0.000 ± 0.000 |
| 8 bits | 100 × 4 | +0.001 ± 0.000 * | -0.002 ± 0.001 * | +0.008 ± 0.008 | +0.008 ± 0.006 | +0.008 ± 0.001 * | +0.000 ± 0.002 | +0.009 ± 0.001 * | +0.026 ± 0.022 | -0.032 ± 0.023 | -0.010 ± 0.020 | -0.023 ± 0.063 | +0.023 ± 0.018 | +0.0014 ± 0.0005 * | worse: d0 prompt; better: clean prompt, 1/R prompt, clean displaced, start | -0.0006 ± 0.0005 | +0.003 ± 0.032 / +0.010 ± 0.019 | +0.000 ± 0.008 / -0.000 ± 0.008 |


## Step 1: the tree baselines_seedlessRefit, reproduced exactly (measured)

- **Same events, split and test tracks:** the tree study's files (TTbar 1, 2, 3, 5, 7-10, H->tautau 1-3; TTbar 4 and
  6 and H->tautau 7 and 8 never read), its split by event identity and its per-window evaluation problems. 176,539
  tracks: 131,187 for training, 13,087 for validation, 32,265 for test (175 events).
- **Inputs rebuilt here** with the tree code's own functions (standard_retrain.new_features, final list), one file at
  a time.
- **The stored boosters re-predicted on these inputs give the stored test outputs exactly** (largest difference 0, all
  four angle variants, both windows, and the start-radius cumulative curves).
- **The tree report's metrics, recomputed with its own code from the stored outputs, are identical** to
  report_final/results.json and start_report_final/start_results.json: every metric, value and bootstrap error,
  difference 0.
- For example: prompt clean 0.0431 ± 0.0022 nats, AUC 0.9055; prompt d0 0.1885; start-radius loss 0.1653 (common list)
  and 0.1176 (former inputs).
- Truth guard: the input names are screened; the 44 nano columns that feed the inputs carry no "TRUTH-ONLY" in their
  title (one TTbar and one H->tautau file checked per scenario); truth is used only for targets and evaluation.

## What the network_seedlessRefit is

- **Inputs:** exactly the common final list (81 for AAAA with both angles), plus the d0 pair only in the late-injection
  networks.
- **Encoding, one fixed monotone map per input** (a network, unlike a tree, is not indifferent to monotone transforms):
  - Mitchell's piecewise-linear log2 for the nine OT fit errors and final variances. It is the exponent from a
    leading-zero count plus the mantissa bits as the fraction: a priority encoder and a shifter, no lookup table.
  - log2(1 + x / ε) for the chi2s, the refit shifts and the largest window; the signed form for the 32 per-surface
    signed chi2 and the 1/pT shift; −log2(1 − x) for the OT trkMVA1, which crowds near 1. ε is a power of two (a
    shift).
  - Then a constant centre (folded into the first layer's bias), a power-of-two scale and saturation at the input's
    99.9 % point.
- **Missing values, the hardware-plain way:**
  - the only sentinel inputs of the final list are the 32 per-surface signed chi2 (−1e9);
  - their sentinel sits exactly where that surface's "attached" input is 0 (checked: all four dimensions, every
    surface);
  - so each surface's validity bit is its "attached" input, already in the list, and the value is set to 0 after
    centring;
  - no other input carries a sentinel. The 0.13 % of tracks without a refit have 0 in the refit inputs and their own
    bit (refit performed).
- **Shape:**
  - trunk: inputs → H1 → ReLU → H2 → ReLU;
  - six outputs: linear from the trunk plus a direct linear path from the nine variance inputs, in two output sets (12
    outputs; the window picks one set);
  - start-radius output: the trunk (plus the d0 pair when injected late) → K → ReLU → 13 values;
    - they are the logits of P(produced beyond R) at fixed radii: 0.01, 0.03, 0.1, 0.3, 1 cm, the four barrel radii
      (2.85, 5.95, 10.33, 14.49 cm) and 4.2, 8.0, 12.3, 16.2 cm;
    - each logit is the first minus a running sum of absolute values, so the curve falls with R by construction;
    - between radii it is read linearly in ln R: one multiplication per disc crossing; the fixed thresholds and the
      barrel crossings fall on the radii.
- **Sizes** (H1, H2, K; multiplications per track, all weights counted):

| ladder step | H1, H2, K | multiplications | of which with a binary input (an AND gate, no DSP) |
|---|---|---|---|
| about 1,500 | 12, 12, 8 | 1,580 | 216 |
| about 3,000 | 26, 16, 12 | 3,182 | 468 |
| about 6,000 | 48, 24, 16 | 6,040 | 864 |
| about 12,000 | 96, 32, 24 | 12,432 | 1,728 |

  With the d0 pair late: +2 K (1,596; 3,206; 6,072; 12,480).
- **Targets and losses, read from the tree code:**
  - clean: the logistic loss on joint_heads.targets' clean label;
  - d0, z0, tanL, 1/R, φ: the Gaussian negative log-likelihood of the residual with the window's winsorisation, matched
    tracks only. The output is log σ̂ in the trees' units;
  - start-radius: the cumulative form, the log-loss of "produced beyond R?" at each of the track's thresholds (the five
    fixed ones and its crossing radii), all tracks with a particle, no window. The trees thin prompt tracks to a quarter
    with weight 4; that is an unbiased subsample of the same sum, so here every threshold enters with weight 1.
  - The test metrics are the trees' own: information per window (constant's loss minus the model's), and the
    start-radius MVA's test loss.
- **Training:** the joint loss summed over the seven outputs, with per-MVA weights (clean 16, d0 6, 1/R 4, φ 4, tanL 2,
  z0 1, start-radius 1). AdamW, learning rate 3e-3 with a cosine fall, 80 passes, batches of 1,024 tracks, the
  validation-best pass kept. Five seeded trials per configuration.
- **Fixed point: quantization-aware training at 8 and 6 bits**, 25 passes from the float network, and also the float
  network rounded after training.
  - Inputs, weights and hidden activations are b-bit fixed point with power-of-two scales: per input, per input column
    of each layer, per layer.
  - Biases and sums are exact (the adder tree's width); the outputs are the sums, not rounded again.
  - The evaluation is exact (float64 on fixed-point values).
- **Pruning:** not done.

## The ladder_seedlessRefit against the trees_seedlessRefit (measured)

See "All-network design with the d0 pair late" (the ruled baseline) and "Detailed tables of the first ladder" above.

## The d0 question_seedlessRefit: the d0 pair late, in the start-radius output only (measured)

- **The start-radius output recovers its old performance at every size.** Against its trees with the former private
  inputs (0.1176) it is within −0.0012 to +0.0001 (all-in-one network). Against its trees on the common list + the
  pair (0.1188) it is +0.0001 to +0.0013. The other placements are in "Answer first", item 4.
- **The six outputs with the pair late, minus the same network without it:** 26 of 144 comparisons are beyond 2
  errors, 20 of them losses (prompt clean, d0, φ: −0.001 to −0.008). They are of the order of the seed spread, which
  the paired errors do not include. See "Detailed tables", the late-injection table.
- **|d0| and the d0 variance instead of the pair (3,206 and 6,072):** the start-radius loss is within −0.0003 to −0.0011
  of the former-input trees, the same as the pair. Cost: the d0 variance is already in the common list, so only |d0|
  is new, and no division or square root is needed.
  - As an explicit input |d0| / σ(d0) needs a division and a square root, or a difference of two log lookups.
  - Mitchell's log2 of |d0| minus half that of the variance is a priority encoder, a shifter and an adder per input:
    a few clocks, about 150 LUTs [estimated].

## Leak check_seedlessRefit: does the start-radius loss teach the trunk to penalise displaced tracks? (measured)

The quantity: (network minus trees) in clean-output efficiency at the 10 % working point for clean tracks of
particles produced 0.1-1 mm out, minus the same for particles inside 0.1 mm. It is taken in the prompt window (365
tracks), paired (`posthoc_AAAA.json`), and corrects for the clean output's general deficit.

| form | 12 sizes × formats: range | negative | beyond 2 errors |
|---|---|---|---|
| no d0 pair, minus trees | −0.034 to +0.056 | 7 | 0 |
| pair late (baseline), minus trees | −0.058 to +0.039 | 9 | 1 (−0.058 ± 0.027, 6,072 float) |
| with the start-radius output in the trunk's training, minus six-only | −0.061 to +0.019 | 10 | 3 |
| gradient stopped, minus pair late (3,206 and 6,072: 6 points) | +0.015 to +0.081 | 0 | 3 |
| \|d0\| + variance, minus pair late (6 points) | +0.027 to +0.085 | 0 | 4 |

Plainly: a small leak of about −0.03, a tenth of the trees' trap. Stopping the gradient or using |d0| + variance
removes it. The first costs the start-radius loss 0.002-0.003; the second costs nothing measurable. With the clean MVA
as trees the question does not arise.

## Cost_seedlessRefit (estimated)

**[superseded 2026-11-24: per-time-slice costs; see the Final block]** The DSP column and the × 1.93 factor below are in the old per-time-slice unit. The multiplications, the per-copy
LUTs (divide the LUT columns by 1.93) and the clocks still hold.

Model (`cost.py`): one fully pipelined instance takes one track per clock; DSPs = 1.93 × the multiplications that need
one (a product with a binary input is an AND gate). LUTs:
- adder trees in LUTs: one adder per product, about 2b + 2 bits wide, 1 LUT per bit;
- ReLU, rounding and saturation 2b per hidden neuron;
- the input encoders: about 60 LUTs per log-encoded input (53 of 81), 2b for the others;
- the start-radius read-out: 48 adders of 24 bits;
- all × 1.93.

Clocks at 240 MHz: per layer a 3-clock multiply, the adder tree at two levels (optimistic) or one level (conservative)
per clock, 1 clock for ReLU and rounding, the encoders 2-4 clocks; along the longer path (the start-radius output:
four layers, the running sum and the interpolation).

| network (multiplications: all / needing a DSP) | bits | DSPs at 1.93 tracks per clock (share of 12,288) | LUTs, adder trees in LUTs | clocks | LUTs, sums in DSP cascades of 8 | clocks | LUTs if the multiplications also go to LUTs |
|---|---|---|---|---|---|---|---|
| 1,580 / 1,364 | 8 | 2,633 (0.21) | 66,000 | 33-46 | 18,000 | 60-68 | 105,000-145,000 |
| 1,580 / 1,364 | 6 | 2,633 (0.21) | 53,000 | 33-46 | 16,000 | 60-68 | 74,000-85,000 |
| 3,182 / 2,714 | 8 | 5,239 (0.43) | 124,000 | 35-48 | 28,000 | 61-70 | 203,000-281,000 |
| 3,182 / 2,714 | 6 | 5,239 (0.43) | 98,000 | 35-48 | 23,000 | 61-70 | 140,000-161,000 |
| 6,040 / 5,176 | 8 | 9,990 (0.81) | 227,000 | 36-50 | 44,000 | 61-70 | 377,000-527,000 |
| 6,040 / 5,176 | 6 | 9,990 (0.81) | 179,000 | 36-50 | 36,000 | 61-70 | 258,000-298,000 |
| 12,432 / 10,704 | 8 | 20,659 (1.68) | 458,000 | 37-52 | 81,000 | 62-72 | 768,000-1,078,000 |
| 12,432 / 10,704 | 6 | 20,659 (1.68) | 358,000 | 37-52 | 64,000 | 62-72 | 523,000-606,000 |
| trees (6 × 2 windows + start-radius) | - | 0 | about 127,000 (10,592 comparators at 12 LUTs: 8,367 in the two window forests + 2,225 start-radius; **corrected 2026-11-24**, the earlier 50,000-80,000 counted one window) — the start-radius forest is evaluated at each of a track's thresholds (9.3 on average, up to 11, + the first crossing), so fully parallel it is about 12 × its count: about 415,000 LUTs in all (`fpga-build-scoping/SCOPING.md`); that is one copy, and a time slice with two full-rate pipelines needs two: about 830,000-842,000 | 12-23 | | | |

- The d0 pair late adds 2 K multiplications (16-48), about 30-90 DSPs; the clocks do not change.
- **Within 12,288 DSPs:** 6,040 multiplications (0.81) is the largest step; 12,432 needs 1.7 times the device.
- **At 6 bits** the multiplications could go to LUTs as constant-coefficient multipliers. That frees the DSPs but costs
  about 1.5-3 times the trees' LUTs already at 1,580.
- **Latency:** every network is about 1.5-3 times the trees' 12-23 clocks. The start-radius path (four layers plus its
  read-out) is the longest; the six outputs alone take about 23-32 clocks at 3,182.
- **Not counted:** flip-flops of the pipeline, the routing by |d0| (the same as for the trees), and the DSP48's INT8
  packing (two products sharing one operand per DSP at 8 bits or fewer, which would halve the DSPs).

## Shared trunk against seven separate networks_seedlessRefit (measured, one size)

At about 3,000 multiplications (float, 8 and 6 bits):
- **Seven separate networks of the same total (3,211) are worse than the shared one** on prompt clean (−0.002 ± 0.001),
  d0 (−0.008 ± 0.004) and φ (−0.011 ± 0.002).
- **Seven separate networks at 5.8 times the multiplications (18,314)** match the shared one on prompt clean and d0.
  They are worse on prompt φ (−0.007 ± 0.002) and better on prompt 1/R (+0.005 ± 0.002).
- So for the prompt MVAs the shared trunk is worth about a factor 6 in multiplications. In the displaced window the
  separate networks are higher on average (+0.04 to +0.09) but within errors.

## Angle variants_seedlessRefit at 6,040 and 12,432 multiplications (measured)

The network reads the angles as the trees do (no d0 pair, 6,040 and 12,432; paired against the same network
without angles):
- **β carries the clean gain:** prompt +0.004 to +0.006 nats, AUC +0.014 to +0.026; displaced +0.008 to +0.019.
- **α adds about 0:** prompt −0.000 to +0.001.
- **Trees:** β +0.0045, α +0.0003 (prompt); β +0.015 (displaced).
- Angles are placeholders: no detector conclusion.

## Choices I made and what each traded away (network_seedlessRefit)

1. **Two output sets, not the window as an input** (the pre-declared rule, amended before those trainings).
   - What the window input would give: the start-radius output a 1-bit |d0|. That gains 0.03 in its loss, but it is
     d0 information its trees do not have, and the trunk would see d0.
   - On the six outputs it was slightly worse on validation (95.970 against 95.929, best trials) and worse on test in
     prompt clean and displaced tanL.
   - Traded away: 6 output weights per window (H2 × 6 more multiplications than one set).
2. **Loss weights per MVA** (clean 16, d0 6, 1/R 4, φ 4, tanL 2, z0 1, start-radius 1), fixed on validation tracks
   before the ladder.
   - With equal weights (the plain sum of the seven log-likelihoods) the prompt clean MVA was about 0.006 nats short of
     the trees on validation instead of about 0.002.
   - Traded away: some z0 and tanL (validation changes of −0.01 to +0.01, within their errors). Selection and early
     stopping use the weighted objective.
3. **A direct linear path from the nine variances to the six outputs** (+108 multiplications).
   - Validation: prompt d0 and tanL closer to the trees by about 0.001-0.005, prompt 1/R better.
   - Traded away: 108 multiplications at every size.
4. **Monotone input encoders** (Mitchell's log2 and its variants).
   - They cost the encoder LUTs (about 3,200 per instance) and 2-4 clocks.
   - Not measured: raw inputs. An exact log2 from a lookup table instead of Mitchell's changed prompt d0 by +0.001 on
     validation (one trial each); I kept Mitchell's (no table).
5. **The start-radius MVA in its cumulative form only, read through 13 fixed radii.**
   - The trees place their ln R splits anywhere. Here a disc crossing between two radii is read by interpolation.
   - The quantile form (450 trees) is not done.
6. **Quantization-aware training from the float network** (25 passes) as the fixed-point result. The rounded-after-
   training numbers are in the tables; they are worse at 6 bits.
7. **Five trials per configuration, best by validation, outliers at +0.05 of the weighted objective.**
   - The 0.05 was fixed before the weights, so on the weighted objective it is strict: it discarded 1-2 of 5 trials
     in 5 of the 12 ladder configurations.
   - That narrows the seed spread shown, not the choice of the best trial.
8. **The recipe was fixed on validation only**, from a dozen single-trial trainings at 3,000 multiplications (learning
   rate, passes, batch size, weights, the direct path, the window form). The test tracks were first used for the
   ladder.

## What was not done (network_seedlessRefit)

- **IAAA and AAII:** not done. The code runs per detector scenario unchanged: build the cache, the reproduction
  check, then the ladder (about 25 minutes per scenario, one job at a time; see RESUME.md).
- **Pruning:** not done.
- **The start-radius quantile form:** not done; the cumulative form throughout.
- **Firmware:** no synthesis (hls4ml or Vivado). Every cost is a desk estimate. The build path is scoped in
  `~/smartpixels/doc-archive/fpga-build-scoping/SCOPING.md`.
- **Raw input words:** the fixed-point format of the raw input words before the encoders is not modelled. The trees'
  comparisons likewise use the nano's floats.
- **Remedies at 1,500 and 12,000:** the stopped gradient and |d0| + variance were trained at 3,000 and 6,000 only (3
  seeds each).
- **Seed noise in network-against-network comparisons:** the paired errors do not include it. The seed spreads are in
  the tables, to be read beside them.
- **Distillation caveat:** the teachers' outputs on the training tracks are in-sample. The trees' σ̂ was winsorised at
  each window's residual cap: uncapped, the z0 teacher reaches σ = 1 m for a few tracks and the training was unstable.
  Those runs are kept in `models_superseded/distill_uncapped/`.

## Files (network_seedlessRefit)

- Code: `~/smartpixels/scratch_local/track_mva_shared_network/` (file roles and how to continue: `RESUME.md`):
  - `snet.py`, `build_cache.py`, `repro.py`, `encoders.py`, `qmodel.py`, `train.py`;
  - `teacher.py` (the trees' outputs for distillation), `cleantrees.py` (the clean MVA alone, smaller);
  - `evaluate.py`, `posthoc.py`, `combined.py`, `designs.py`, `designs_compact.py`, `report.py`, `report2.py`,
    `write_tables.py`, `cost.py`;
  - 2026-11-24 additions (augmentation, network teachers): `symcheck*.py`, `choose_aug.py`, `nnteacher.py`,
    `augeval.py`, `augreport.py`;
  - `guard.py` and the runners `run_cmds*.sh` (one job at a time, done markers in `OUT/logs/DONE_*`).
- Outputs: `/Volumes/WDMac/smartpixels_scratch/track_mva_shared_network/`:
  - `cache/` (inputs, teachers), `repro_AAAA.json`, `models/<name>_seed<k>/`;
  - `eval_AAAA.json`, `posthoc_AAAA.json`, `combined_AAAA.json`, `designs_AAAA.{json,md}`, `designs_compact_AAAA.md`;
  - `cleantrees_AAAA{,_eta}/`, `augeval_*.json`, `augtables_AAAA.md`, `tables_AAAA.md`, `cost.json`;
  - `logs/` (every job's guard line: peak memory, wall time, disk).
- The tree study was only read: nothing in `ngtagger-train-twolayer` or `standard_retrain/` was written.
- Jobs: one at a time, at most 3 threads, peak resident memory at most 1.32 GB, no job killed. The internal disk
  stayed above 18 GB free. Nothing was deleted; dry runs end in `_dry`; superseded runs are in `models_superseded/`.
