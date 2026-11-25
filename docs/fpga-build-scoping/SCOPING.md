# Building and testing the SmartPixels L1 models on FPGA toolchains: scoping plan

> Sets of cluster combinations carry plain names since 2026-11-25; see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

2026-11-24. The resource and budget numbers (sections 0, 5 and 6) were revised at 18:44 CST by the direct-regression
study. The build plan (the header, section 0 items 1 and 4, sections 1-4 and 7-9) was rewritten between 18:45 and 19:01 CST for
the **emulation-only path**, by the physicist's ruling of 2026-11-24: no Vitis or Vivado build tools for now; only
HLS, hls4ml and emulation.

> **Input-track mismatch, flagged 2026-11-24 22:29 CST.** Every track-MVA number in this document (clean-track MVA, the five predicted widths, the start-radius output, the shared network's size and cost) comes from models trained on **seedlessRefit (Kalman refit) tracks**: the `_seedlessRefit` models. The BR-GBL board feeds its track MVAs BR-GBL tracks, so these numbers do not describe it. They stay here as the benchmark. The `_BRGBL` models (the track MVAs and the joint network with the five regressed parameters, trained on BR-GBL tracks) are being trained; their numbers will replace these where they describe the board. From now on every track MVA names its input tracks: `_BRGBL`, `_seedlessRefit`, `_OT`, `_OTextended`.
>
> **Update 2026-11-25 07:10 CST: the `_BRGBL` models are trained** (`track-mvas-unattached-clusters/SHARED_NETWORK.md`, section "Track MVAs_BRGBL"). No single joint network with the 11 outputs passes the pre-declared criterion on test at 8 bits. The six-output network at today's 1,554 multiplications, trained alone on BR-GBL tracks, is worse than the BR-GBL trees. The six outputs of the joint network (1,554) plus a separate 16 × 16 correction network (+1,888; 3,442 multiplications, 2,922 needing a DSP) pass both parts on test, but the validation pick rule does not choose them. Which network the board carries awaits the physicist's ruling; until then the track-MVA rows below remain the `_seedlessRefit` benchmark.

What was run on this Mac:
- Python API, version and model-structure checks, and one da4ml cost trace;
- **two blocks emulated bit-accurately in C++** (clang++ with the open ap_fixed headers): the clean-track trees and
  the final broken-line fit (top choice), sections 4.4 and 4.5.

Nothing was synthesised. Nothing was trained. Every model and every other study's code was read only.

**Labels.** Every number carries one of these:
- **[M]** measured here today (Python checks on the stored models; the C++ emulation results).
- **[L]** looked up, with the source.
- **[D]** a desk number from the write-ups (each is itself [M] or [E] there; the write-up is cited).
- **[E]** an estimate made here.

**Notation for forest sizes** (both documents, from 2026-11-24): in words the first time, e.g. "50 trees of depth 3";
after that always trees first, then depth: "50 trees × depth 3". The clean-track forests are 100 trees of depth 3
or 100 trees of depth 4 per window ("100 trees × depth 3", "100 trees × depth 4").

**Write-ups this plan rests on:**
- `doc-archive/br-gbl/TRAINING_STUDY.md` (TS), with `HARDWARE_ESTIMATE.md` (HE) beside it.
- `doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md` (SN).

---

## 0. Answer first

1. **Tool path per block, for the emulation-only path** (sections 3 and 4).

   | block | tool | status |
   |---|---|---|
   | ranker trees and the clean-track trees | **conifer 1.9 xilinxhls backend:** the forest built by hand from the booster JSON, thresholds pre-rounded up to the input grid, the generated HLS C++ compiled with clang++ against the open ap headers | clean-track trees **done, 0 LSB** (section 4.4); rankers next |
   | broken-line fit and the choice | **hand-written HLS C++** (ap_int / ap_fixed codes, constant shifts, II = 1 pragmas). The coefficients are table data, so hls4ml and da4ml do not apply. | top choice **done, 0 LSB** (section 4.5); χ² and the inner top, second or skip next |
   | six-output network | **hls4ml** (Vitis backend, Latency strategy) from a plain Keras rebuild of `export_qat8.json` with every type set by hand. It keeps the trained half-to-even rounding (`AP_RND_CONV`) and puts the products on DSPs, as the recommended chain does. **da4ml** is the cross-check and the LUT-only alternative; it is bit-exact only with half-up rounding. | not started (the rounding question, section 8) |
   | encoders, start-radius read-out, projection, slot filling, store, interleave, output | hand-written HLS C++ with integer Python models | not started |

   The earlier version of this plan chose da4ml as the network's primary path and Vitis HLS / Vivado for C simulation
   and synthesis. The ruling and the rounding question changed both (section 3.3).

2. **Device fit at a glance** (consolidated 2026-11-24; the full tables are in TS, "Final resource tables", and
   section 6 here):
   - **Both devices side by side**, the VP1802 and the VU13P (by ruling the VP1802 stands in, conservatively, for
     a board one or two generations newer); **360 MHz from input to output** on both; the board feeds Correlator
     Layer 1, the GTT and the GMT.
   - **Unit = one nonant in one time slice** (both eta sectors, one cluster store). Track inputs: 4 links at
     25 Gb/s (104 tracks of up to 192 bits per eta sector). Outputs: 208 tracks per destination; **the word size
     per destination is a parameter** (to be set by `OUTPUT_FORMAT.md`), with 256 bits as the baseline.
   - **Links per unit at 256 bits:**
     - VP1802: clusters at 112 Gb/s (9 / 12 for 12,000 / 16,000), CL1 and GTT 6 + 6 at 25 Gb/s, GMT 3 or 2 at 56 or
       112 Gb/s: **27-32 of 120**;
     - VU13P: everything at 25 Gb/s (no PAM4): clusters 39 / 52, outputs 6 + 6 + 6: **61 / 74 of 128**.
   - **Per unit** [D: TS]: lean (20 trees of depth 3 ranker, top-choice fit) 514-656k LUTs; recommended
     (50 trees × depth 3, inner top, second or skip) 745-887k; best resolution (50 trees of depth 4, inner top, second or skip) 1.09-1.23M.
   - **Units per board (boards in the system):**

     | selection | VP1802 | VU13P |
     |---|---|---|
     | lean | 4 (41); 4-6 with shorter output words | 2 (81); 1 at 16,000 clusters on 25 Gb/s cluster links |
     | **recommended** | **3 (54)**, 3 units sharing 4 pipelines by a fixed 360 MHz interleave | **1 (162)** |
     | best resolution | 2 (81) | 1 (162), marginal |

     What binds: links for the lean selection at 256 bits, LUTs otherwise (then DSPs for best resolution).
   - **Latency on the board:** 0.50-0.75 µs (recommended 0.57-0.74 µs interleaved), the same into all three
     destinations and on both devices. Links not included: about 0.1-0.25 µs more, **an unsourced estimate**;
     more for the VP1802's PAM4 GMT link.
   - Distributed arithmetic in LUTs remains the cheap DNN path on both parts. First da4ml number: the 1.5k network,
     8 bits, trunk + six outputs, is about 19.7k LUT-equivalents per instance [M, da4ml cost model] (section 3.3).

3. **Three findings that change the desk numbers or the test plan** (all [M] today):
   - **The start-radius BDT is evaluated once per threshold: 9.3 times per track on average, up to 11, plus S1.** The desk counts its 2,220 comparators once. Built in parallel, it is about 12 times that (section 3.4).
   - **The SharedNet QAT rounds with `torch.round` (half to even). da4ml 0.4.1 offers only TRN and RND (half up).** Bit exactness fails on exact ties unless one side changes (section 4.3).
   - **conifer 1.9's xgboost converter cannot read the six-target track-MVA boosters** (`num_target = 6`, vector base score). Their trees are interleaved exactly like a 6-class model, so a hand-built conifer ensemble dict with `n_classes = 6` works (section 3.4).

4. **The build route.**
   - **Now, on this Mac:** every conversion, the Python integer references and the C++ emulation of every block,
     with clang++ and the open ap headers (section 1).
   - **RTL simulation** of conifer's VHDL or da4ml's Verilog needs GHDL or Verilator: a Homebrew install, asked of the
     physicist and not answered. Nothing is installed.
   - **Synthesis, C simulation with the Xilinx libraries, co-simulation and place-and-route are out of scope by the
     ruling.** When build tools exist, they need a Linux x86-64 host with Vivado / Vitis and a licence for both parts:
     - up to 2025.2, the Enterprise edition (the free Standard edition covers neither part) [L];
     - from 2026.1, the Core tier or above for the VU13P [L]. The tier for Versal Premium was not read (section 5).

5. **The documents agree on the device and its figures.** TS and `fisher-condensate/explained/hardware.md` compare
   against the **Versal Premium VP1802**. Its figures are the vendor table's, given by the physicist (2026-11-24): 3,360,896
   LUTs; 6,721,792 flip-flops; 4,941 block RAM (174 Mb); 2,549 UltraRAM (717 Mb); 14,352 DSP58; 4 SLRs. The track rate is
   reconciled in TS: "1 track every 2 clocks" is the 128-bit format counted in 360 MHz link-word clocks, and 1.93 tracks
   per 240 MHz clock was both 96-bit links of a slice, so the two statements are consistent. The final
   tables carry the VP1802 and the VU13P side by side (ruling of 2026-11-24).

---

## 1. The emulation-only path: tools here, what it can and cannot verify

**Rewritten 2026-11-24, 18:45 CST, under the physicist's ruling of the same day:** no Vitis or Vivado build tools
for now; only HLS, hls4ml and emulation. Sections 1-4 and 7-9 now describe that path. Blocks that would normally be
hand VHDL are written as synthesizable-style HLS C++ (static sizes, ap_fixed types, no dynamic memory, loops with fixed
bounds, the pragmas one would use). They compile and run bit-accurately with clang++ today and can be synthesised later.
Two blocks are done, both 0 LSB against their Python integer models on every test track: the clean-track trees
(section 4.4) and the final broken-line fit, top choice (section 4.5).

### 1.1 What can and cannot be verified here

**Can be verified (all on this Mac, with clang++ and the open ap_fixed / ap_int headers):**
- **Bit-accurate C++ emulation of every block against its Python model:**
  - per block, on stored test inputs;
  - end to end, on the test tracks (TTbar 9, 10 and H→ττ 5 of the mixed chain; the track-MVA test tracks of the
    shared-network study).
- **The physics cost of every chosen width:** the quantised Python reference against the float model, as resolution
  in µm, information in nats and decisions at the working point.
- **Deterministic behaviour of the selection blocks** (slot filling, the sort into the store, the fixed-slot
  interleave). A clock-level C++ model shows identical slot contents and order, no two tracks in one slot, and a
  fixed delay counted in the model's own clocks.

**Cannot be verified here.** These stay desk estimates from TS, "Final resource tables":
- resources (LUTs, flip-flops, DSPs, block RAM, UltraRAM), timing closure at 240 or 360 MHz, latency and initiation
  interval in clocks as built, routing, SLR crossings, power;
- **whether the HLS C++ synthesises as intended.** clang++ ignores the pragmas, so "synthesizable style" is a coding
  discipline that review can check, not a tool;
- C simulation with the Xilinx libraries, C/RTL co-simulation and post-route simulation;
- RTL simulation of the VHDL / Verilog that conifer and da4ml can already write. It becomes possible with the
  installs of section 1.3, if approved.

### 1.2 What is installed, checked today [M]

Environment: `/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default`, Python 3.12, macOS arm64.

| package | version | role in the emulation path (checked) |
|---|---|---|
| hls4ml | 0.1.0.dev2616+gffe9da089: the CMS-L1T-Jet-Tagging fork, branch `jet_tagger_hls4ml_update`, commit ffe9da0 (`direct_url.json`) | `hls_model.compile()/predict()` builds the generated C++ with ap types. **Its `templates/vivado/ap_types/` is the copy of the open ap_fixed / ap_int headers used for every compile here** (da4ml ships a second copy). It has the distributed-arithmetic strategy; its `[da]` extra pins `da4ml>=0.4,<0.5`. |
| conifer | 1.9 | **xilinxhls backend:** `write()` produces the unrolled HLS C++ project. That C++ compiles and runs with clang++ against hls4ml's ap headers (done today). Its `compile()` adds a pybind11 bridge (pybind11 3.0.4 is installed) built at `-O3`; not run, because of compile memory (section 4.4). **The `cpp` backend cannot compile here as installed:** it needs nlohmann json, and conifer's bundled `external/json` and `external/ap_types` folders are absent (only `external/hls/hls_stream.h` is there). The `vhdl` backend writes VHDL; simulating it needs GHDL. |
| da4ml | 0.4.1 | `trace` (FixedVariableArray, comb_trace, to_pipeline), `codegen.hls` (HLS C++), `codegen.rtl` (Verilog, VHDL). Rounding in `quantize`/`relu`: **TRN and RND only** (`fixed_variable.py`, line 365). RTL emulation (`RTLModel.compile`) needs Verilator or GHDL, and macOS edits to its makefile (`nproc`, `-Wl,--no-undefined`). |
| HGQ2 | 0.1.9 (imports as `hgq`) | not needed on the route chosen in section 3.3 |
| keras / torch / xgboost | 3.15.0 / 2.13.0 / 3.3.0 | the float models |
| compilers | Apple clang 16.0.0 (`/usr/bin/g++` is clang) | **No GHDL, Icarus, Verilator or Yosys.** Homebrew is installed (`/opt/homebrew/bin/brew`). |

**Compile memory, a limit specific to this Mac** [M]. Compiling one unrolled 100-tree conifer forest (the trees'
translation unit) peaks at:
- 0.77 GB at `-O0`;
- 1.27-1.51 GB at `-O1`;
- 1.82 GB at `-O2` (whole testbench).

Under the 1.4 GB rule only `-O0` is safe for every forest. Its run time is about 23 s per 1,000 tracks, against
2.1 s at `-O1`, with outputs identical between the two.

### 1.3 Installs that would add RTL simulation (for the physicist to approve; nothing was installed)

| install (Homebrew) | what it adds | used for |
|---|---|---|
| GHDL (`brew install ghdl`; I have not checked that the formula builds on arm64) | VHDL simulation | conifer's VHDL backend, the form the 12-LUTs-per-node desk value comes from, with its own testbench: the same scores as the HLS C++, shown by simulation |
| Verilator (`brew install verilator`) | Verilog simulation, C++ model of the RTL | da4ml's Verilog for the LUT-only network (`RTLModel.compile`), and any hand Verilog later |
| Icarus Verilog (`brew install icarus-verilog`) | event-driven Verilog simulation | an alternative to Verilator (slower) |
| Yosys | generic synthesis with LUT counts | a rough non-Xilinx LUT count of the VHDL / Verilog. Not comparable to Vivado; I would not use it for the budget. |

My suggestion: GHDL first. One clean-track forest's VHDL against today's C++ would take about 1 day [E]. Add
Verilator only if the LUT-only network becomes a candidate.

---

## 2. The models in the chain, as stored [M]

| block of the chain | model and file(s) | objective | outputs | trees | split nodes | inputs (used) | missing-value directions |
|---|---|---|---|---|---|---|---|
| ranking round 1 (outer surfaces), recommended 50 trees × depth 3 | `direct_regression_bdt/models/rkmx_out_d3_n50_{IL3,IL4,ID3,ID4}.ubj` | binary:logistic | 1 | 50 per surface | 340 (IL3), 321 (ID4); the other two not counted | 32 (26 used on IL3, 19 on ID4) | all `default_left = 0` on the two read |
| ranking round 2 (inner surfaces), recommended | `step2_rkmx_out_d3_n50c_slots8-4-8-4_{IL1,IL2,ID1,ID2}.ubj` (regression-fitted step 1; broken-line step-1 versions `_g_` exist only for 50 trees × depth 4 and 20 trees × depth 3) | binary:logistic | 1 | 50 | 348 (IL1), 335 (ID2); the other two not counted | 39 (25 used on IL1, 26 on ID2) | all `default_left = 0` on the two read |
| ranker alternatives | `rkmx_out_d4_n50_*` (562-686 split nodes per surface), `rkmx_out_d3_n20_*` (136-140), `step2_rkmx_out_d4_n50c_slots8-4-8-4_*` (631-684) | binary:logistic | 1 | 50 / 20 / 50 | as given | 32 / 32 / 39 | all `default_left = 0` (missing goes right) |
| **clean-track trees (done, section 4.4)** | output 0 of `standard_retrain/models/final_alpha_beta_AAAA/booster_{prompt,displaced}.json`, i.e. the trees with `tree_info == 0` | the clean logistic loss (stored as reg:squarederror, `num_target = 6`) | 1 used of 6 | **100 of depth 3 per window** | **696 per window** | 81 (prompt 60, displaced 63) | all right; the test inputs hold no NaN; the −1e9 sentinel (538k test input values) goes left by value |
| track MVAs, network (ruled design) | `track_mva_shared_network/models/AAAA_alpha_beta_sets_s1500_d0latevar_hd0+z0+tanl+rinv+phi+start_kd0.5c_r2_seed3/export_qat8.json` | — | 12 window outputs + 13 start-radius values | — | — | 81 + \|d0\| and the d0 variance (start-radius output only) | none: sentinels are zeroed and gated by the "attached" bits (`encoders.py`) |
| not in the ruled chain | the other five outputs of the six-target boosters (4,190 / 4,177 split nodes with clean); the start-radius forest `start_present_AAAA/booster_cumulative.json` (2,186 split nodes, 54 inputs with mixed missing directions) | | | | | | |

Facts used later [M]:
- **Six-target window boosters:** 600 trees each, `num_target = 6` with 100 trees per output, interleaved per output
  (`tree_info` 0, 1, ..., 5, 0, ...). That is the layout conifer uses for multi-class.
- **Ruled network:** 1,554 multiplications per track (1,338 needing a DSP), hidden width 12, 8 bits. The rebuilt
  fixed-point outputs equal the stored test outputs exactly (`cache/AAAA_netfeatures_qat8.json`).
  - Why this network [D: SN]: the six-output network plus the present clean-track trees, distilled at teacher share
    0.5, is not worse than the seven tree models on all 13 comparisons from 1,554 multiplications at 8 bits.
  - With the ten-network ensemble as teacher it passes at 6 bits too.
  - An all-in-one network fails the clean displaced-track check, so the clean MVA stays as trees.
- **Export contents (6k example, 8 bits):**
  - `in_int` per input;
  - `act_int` per hidden layer;
  - `w_frac` per input column, spread over 4 bits inside a layer, so one weight type per layer needs 12 bits;
  - `W_int` in [−128, 127];
  - biases stored as floats, to be re-quantised to the accumulator step as `qmodel._qlin` does.
- **`preds.npz` is float32**, so it is not a bit-exact golden reference. The integer reference is.
- **Clean-track trees:**
  - leaves lie in [−3.04, 0.15] (prompt) and [−0.26, 0.25] (displaced);
  - base scores 3.7685 and −0.3838;
  - score bounds |base| + Σ max |leaf| are 30.8 and 12.4;
  - the threshold ranges per input span up to 4 decades: the final variances, e.g. final_var_rInv thresholds run
    from 1.5e-10 to 5.1e-8.
- **Rankers:** 40-78 % of the split nodes read per-track inputs only; distinct (input, threshold) pairs are 73-82 % of
  the step-1 nodes (resource questions, kept for later).

---

## 3. Per block: tool for the emulation and conversion work

### 3.0 The chain, block by block

Per track, after the clusters are stored, in processing order (TS stage numbers in brackets):

| block | tool for the emulation | Python reference | status |
|---|---|---|---|
| track and cluster link unpack (1a, 1b) | hand HLS C++ (bit slicing) | the word formats; **not defined yet** (question 4, section 8) | not started |
| cluster sort into the store: sorted list plus start and count per bin (4) | hand HLS C++, clock-level model of the sorter | a Python stable sort by (bin, position, cluster index) | not started |
| projection of the OT track to the 8 surfaces (5) | hand HLS C++ (helix terms from tables) | the study's projection in `partb.py` (float); an integer model to write | not started |
| window fetch, differences, keep the nearest 8 / 4 (slot filling) (5, 8) | hand HLS C++: a fixed sorting network with one pinned tie rule | the study's nearest-K selection (numpy `argsort`; its tie rule must be pinned and shared) | not started |
| ranking rounds 1 and 2, then top-1 / top-2 per surface and the score threshold (6, 9) | **conifer xilinxhls C++** (one forest per surface; the slot copies are the same logic) + hand HLS C++ for the top-2 and threshold | xgboost on the quantised inputs | method verified on the clean-track trees |
| first-stage broken-line fit (7) and step-2 projection update (8) | hand HLS C++ (table lookup, multiply-accumulate) | the study's fit; an integer model to write | started: section 3.2 |
| final broken-line fit, top choice or inner top, second or skip with χ² plus penalty (10) | hand HLS C++ | the study's fit and choice; an integer model | **top choice done, 0 LSB (section 4.5)**; χ², the inner top, second or skip and the pointer ROM not started |
| fixed-slot interleave of two track streams at 360 MHz (only with the 360 MHz option) | hand HLS C++, clock-level model | TS's fixed assignment (8 links into 9 slots per 3 clocks) | not started |
| track MVAs: input encoders, six-output network, start-radius read-out (11b) | encoders and read-out in hand HLS C++; **network in hls4ml** (section 3.3) | `encoders.py`, `qmodel.py` (integer form to write) | not started |
| track MVAs: clean-track trees (11a) | **conifer xilinxhls C++** | xgboost on the quantised inputs | **done, 0 LSB (section 4.4)** |
| window choice by \|d0\|, output formatting (12) | hand HLS C++ | trivial | not started |

### 3.1 Trees (rankers and the clean-track trees): conifer's HLS backend, compiled with clang++

**Route** (done for the clean-track trees, section 4.4):
1. **Hand-built conifer ensemble from the booster's JSON**, not conifer's converter.
   - The JSON holds the float32 thresholds and leaves exactly.
   - The converter cannot read the six-target boosters (`num_target = 6`, vector base score).
   - Using one route for every forest keeps them uniform.
2. **Quantise.**
   - Inputs: one width W per forest (conifer has one input type), with a power-of-two binary point per input. That is
     free in hardware: it is which bits feed the comparator. In conifer it is a pre-scaling of each input and its
     thresholds.
   - Inputs that are never negative use all 2^W codes (top bit inverted).
   - Values beyond the range saturate. This is exact for trees when every threshold lies inside the range.
   - Thresholds are **pre-rounded up** to the input grid (t_code = ceil(t · 2^frac)). For a grid input x,
     x < t ⟺ x_code < t_code.
   - Leaves and the base score are rounded to nearest on the score grid. The score integer bits come from the bound
     |base| + Σ max |leaf|, so no partial sum can overflow and summation order does not matter.
3. **conifer `write()`** with `Unroll: True`. The input and threshold type is `ap_fixed<W,W,AP_TRN,AP_SAT>`
   (integer codes), the score type `ap_fixed<Ws,Is>`.
4. **A stand-alone C++ testbench** (`fpga_emulation/clean_tb.cpp`) calls the HLS top function itself on the
   integer input codes. It is compiled with clang++ at `-O0` against hls4ml's ap headers.
5. **Compare** with the Python integer model of the same quantised forest (0 LSB required) and with the float model
   (reported).

**For the rankers** (next, section 7):
- 8 forests: 4 outer surfaces in round 1, 4 inner in round 2.
- One emulated forest per surface, looped over its slots (the hardware copies are identical).
- The slot inputs and their order come from the slot-filling block: the tie rule is the bit-exactness hazard there,
  not the trees.
- The input-width question is the same as for the clean-track trees (section 4.4). The acceptance line for the
  rankers is physics (own-cluster rates, µm), not the decision agreement at one working point.

**Kept for later (synthesis questions, not emulation):**
- comparator sharing across slot copies;
- the 12-LUTs-per-node desk value;
- HLS run time for large unrolled forests;
- the VHDL backend. conifer can write the VHDL now; simulating it needs GHDL (section 1.3).

### 3.2 The broken-line fit and the choice: hand-written HLS C++

**What it is** (TS "Follow-up 2, continued"; `fu3.FullTable`, `fu2c.LadderTable`, `fu5.py`):
- **The key.** It is (|η| bin of 0.1 with the ladder / disc code, pT bin of 4, surface pattern of 8 bits) and selects
  one of 7,139 coefficient sets [D].
- **Per set:** the fit coefficients (5 × up to 16) and the χ² matrix. η < 0 is mirrored by sign flips.
- **The fit** = coefficients · residuals; **χ²** = rᵀ P r.
- **Inner top, second or skip:** 9 combinations of top, second or empty on the two innermost surfaces. The kept one has the lowest
  χ² + 100 × (empty surfaces).
- **The one-shot form equals the sequential update** to 3 × 10⁻⁷ µm [D], so the one-shot form is built.

**Tool: hand HLS C++.**
- The coefficients are table data, so every product is variable × variable. hls4ml and da4ml do not apply.
- The kernel is a ROM lookup (a dense pointer ROM plus packed coefficient ROMs), a multiply-accumulate over at most
  16 residuals per output, and a quadratic form.
- It uses ap_fixed residuals and coefficients, `#pragma HLS PIPELINE II=1`, fully partitioned per-pattern arrays, and
  a fixed argmin with ties to the lowest index.

**Conversion work:**
1. **Export the table.** `FullTable` builds the model-computed sets lazily, so an exporter runs the frozen chain once
   and dumps every set used with its key.
2. **An integer reference in numpy (int64):** quantised residuals × quantised coefficients, the same products and
   sums as the C++.
3. **Scan the residual and coefficient widths** (14-24 bits; DSP58 takes 27 × 24) against the float fit, in µm.
4. **Scope.** The fit block is the table, the multiply-accumulate, the χ² and the choice. The projection and the
   step-2 update are separate blocks with their own C++ (section 3.0).

**Status (2026-11-24, 18:57 CST).** Items 1 and 2 are done for the top choice, and the HLS C++ kernel runs: section
4.5.
- The exporter rebuilds the study's tables from the training files and dumps, per test track, the residuals, the set
  used and the float fit. It reproduces the study's stored estimates exactly.
- `hls/bl_fit.cpp`: 5 × 16 products of 18 × 18 bits, constant per-entry shifts onto one accumulator, round, saturate,
  and the η mirror. That is 80 DSP products per fit [E], matching TS's 160 per two pipelines.
- The set index is computed in Python. The pointer ROM from key to set is the next piece, then the χ².

### 3.3 Track MVAs, the six-output network: hls4ml (primary), da4ml (cross-check)

**Choice: hls4ml.** This replaces the earlier plan's da4ml-first route. Three reasons:
1. **Rounding.** The trained model rounds half to even (`torch.round` in `qmodel.fq`). ap_fixed's `AP_RND_CONV` is
   exactly that, so hls4ml's C++ reproduces the model as trained.
   - da4ml 0.4.1 has only TRN and RND (half up). It is bit-exact only after the Python reference moves to half up,
     which means re-evaluation and possibly a short fine-tune (question 2, section 8).
   - Ties are frequent: about a third of tracks have at least one [E].
2. **The recommended chain puts the network on DSPs** (TS stage 11b, packed). That is hls4ml's Latency strategy.
   da4ml is the LUT-only distributed-arithmetic alternative.
3. **The emulation is the same kind as for the trees:** `hls_model.compile()` builds the generated C++ with the
   same ap headers.

**Route:**
1. **Rebuild the network as a plain Keras-3 functional model** carrying the exported values: W_int · 2^−w_frac, with
   the biases re-quantised to the accumulator step.
2. **Set every type by hand from the export.** The export already defines them, so hls4ml's `bit_exact` pass is not
   needed, and that pass supports only TRN / RND anyway.
   - Inputs: integer codes, with each input's scale folded into the first layer's weights.
   - Weights: one type per layer, wide enough for the per-column exponents (12-16 bits).
   - Accumulators exact.
   - Hidden activations `ap_ufixed<8, act_int, AP_RND_CONV, AP_SAT>`.
   - The outputs are the accumulators.
   - `io_parallel`, Latency strategy, Vitis backend. HGQ2 is not needed. The PyTorch front-end is not usable: the
     custom `fq` would be seen as float.
3. **Check:** hls4ml C++ against a new int64 numpy reference of `qmodel`, 0 LSB on all 25 outputs of every test
   track. The reference itself is checked against the stored outputs in float64.
4. **Compile memory.** hls4ml's build script compiles at `-O3`. Lower it in the generated project if a short
   measured run exceeds 1.4 GB.

**da4ml cross-check:**
- Trace `export_qat8.json` into a `Solution` and run it in numpy.
- It equals the reference only with half-up rounding on both sides.
- It also gives a C++ form (`codegen.hls`) and the RTL (Verilator to simulate).

**Hand HLS C++ around the network** (no tool provides these):
- the input encoders: Mitchell log2 from the upstream integer word, with mantissa truncation as the shifter does it;
- the start-radius read-out: segment by comparison with 13 fixed radii, the fraction from a ROM, one multiplication;
- the window mux.

Each gets an integer Python model, replacing `encoders.apply` on float64 and the float32 `interp_index`.

### 3.4 Track MVAs, the clean-track trees: done

The custom route of 3.1 on output 0 of the six-target boosters gives 0 LSB on every test track (section 4.4). The
six-class dictionary (`n_classes = 6`, trees 6i + j) remains the route if the all-trees design comes back. The
start-radius forest is not in the ruled chain.

**If the all-trees design comes back, its cost is not the earlier 50-80k LUTs:**
- the two window forests have 8,367 comparators [M], and with the start-radius forest's 2,225 that is 10,592,
  about 127k LUTs at 12 per comparator for one evaluation [E];
- the start-radius forest is evaluated at each of a track's thresholds: 9.3 on average, up to 11, plus the first
  crossing [M]. Fully parallel that is about 415k LUTs per copy [E];
- 54 of its inputs send missing values in mixed directions [M].

---

## 4. Bit-exactness criteria and test plan

### 4.1 Three checks per block

| check | what is compared | tolerance |
|---|---|---|
| conversion | the float model against the float model after conversion (for example the extracted trees summed in float32 against xgboost's stored margins; torch float against the Keras rebuild) | trees ≤ 1e-5 in the margin; network ≤ 1e-6 relative |
| quantisation (physics) | the quantised Python reference against the float model; widths **chosen on validation tracks**, reported once on test tracks | per block, table 4.2 |
| emulation | the HLS C++ compiled with clang++ and the ap headers against the quantised Python reference | **0 LSB on every test track**; selections: identical contents and order |
| not possible here | C simulation with Xilinx libraries, C/RTL co-simulation, post-route simulation; RTL simulation only after the installs of 1.3 | — |

Test vectors are written once as **integer codes** (`.i32` files), so the C++ and the Python reference read
identical inputs. TTbar 4, 6 and H→ττ 7, 8 are never read. The direct-regression tables folder also holds
`cand_htt_f07/f08` files from an earlier split; they are not to be read either.

### 4.2 Criteria per block

| block | Python reference | emulation criterion | quantisation (physics) criterion |
|---|---|---|---|
| clean-track trees | xgboost on the quantised inputs, leaves summed as integers | 0 LSB | ≥ 99.9 % same decisions at the float model's 10 % working point and \|Δ information\| < 0.0005 nats, both windows, validation (**met: section 4.4**) |
| rankers | the same | 0 LSB; identical top-1 / top-2 per surface | IL1 top-1 own-cluster rate within 0.1 points; prompt z0 core within 0.3 µm (paired) |
| network | int64 numpy model of `qmodel` (half-to-even rounding, clamp) | 0 LSB on all 25 outputs | information per MVA within 0.0005 nats; start-radius loss within 0.0005 |
| input encoders | integer model of the priority encoder and shifter | 0 LSB | inside the network's criterion |
| start-radius read-out | ROM model of the fraction | 0 LSB | inside the start-radius loss criterion |
| broken-line fit | int64 model of the table products and χ² | 0 LSB on the 5 corrections and the χ² | core widths within 0.2 µm (d0, z0); the per-track \|Δ\| in µm and in LSB reported |
| choice (χ² + 100 × empty) | argmin, ties to the lowest index | the same choice on every track | ≥ 99.9 % the same as the float choice |
| slot filling, sort, interleave | Python with the pinned tie rule (distance, then cluster index) | identical contents and order on every track; no two tracks in one slot; fixed delay per link | own-cluster rates equal to the float chain's |
| whole chain | the Python chain on the same quantised blocks | every stage as above | headline (b/c d0, prompt z0, displaced d0 core widths) within paired errors of the float chain |

### 4.3 The blockers found earlier, and how each is handled in emulation

1. **conifer cannot read the six-target boosters.** Handled: the hand-built dictionary from the JSON (output 0 for the
   clean-track trees).
   - The extracted trees, summed in float32, reproduce the stored test margins exactly (largest difference 0) [M].
   - conifer's float Python model agrees to within 4.8e-6 [M].
2. **`torch.round` rounds half to even; da4ml offers TRN / RND.** Handled by the choice of hls4ml with
   `AP_RND_CONV` (section 3.3): no change to the model. da4ml stays a cross-check that needs the reference moved to
   half up (question 2).
3. **Tree thresholds need pre-rounding.** Handled and verified [M]: thresholds rounded up to the input grid. On all
   32,265 test tracks, xgboost's own traversal of the grid inputs with the original float thresholds reaches the same
   leaf in every tree as the integer traversal.
4. **The start-radius features send missing values in mixed directions.** Not in the ruled chain: the start-radius MVA
   is the network's distilled output.
   - If the start-radius trees return, first count NaN per input on the test inputs (an evaluation only); conifer has
     no per-node default direction.
   - For the clean-track trees: every node sends missing right; the test inputs hold no NaN; the −1e9 sentinel
     saturates to the most negative code and goes left, as in xgboost (verified by the 0-LSB result).

Other traps, unchanged:
- `preds.npz` and the stored margins are float32, so the integer references are the golden outputs;
- the encoders' mantissa truncation;
- the read-out fraction (float32 in Python, ROM in hardware);
- tie rules in every selection (CMS's `L1TSC4NGJetID` uses `std::stable_sort` for this).

### 4.4 First result: the clean-track trees, bit-accurate in C++ [M]

**Formats.** The rule was written down at 18:27 CST, before any scan (`fpga_emulation/RESUME.md`), and the choice was
made on validation tracks only. The rule: the smallest input width W and score fraction Fs such that, in both windows,
at least 99.9 % of tracks keep their decision at the float model's 10 % working point and the clean information
changes by less than 0.0005 nats. Fs was chosen with float inputs, W with float leaves, and the pair was then checked
jointly (prompt validation: 99.91 %, +1.3e-5 nats; displaced: 100 %).
- **Inputs:** 18 bits, with a per-input binary point set by the range of both windows' thresholds (the finest that
  keeps every threshold inside). Never-negative inputs use all 2^18 codes. Values beyond the range saturate.
- **Thresholds:** rounded up to the grid.
- **Score:** `ap_fixed<18,6>`, with leaves and base rounded to nearest on 2^−12.

One amendment, made before the second scan:
- The declared list was 8-16 bits with signed codes everywhere, and no entry passed (16 bits: 99.59 % of prompt
  decisions kept).
- So never-negative inputs got the full code range, and the list was extended to 24 bits.

**Result on the AAAA test tracks** (conifer 1.9 xilinxhls C++, HLS top function, clang++ `-O1`, hls4ml's ap headers):

| window | test tracks | C++ against the Python integer model | same decision at the float model's 10 % working point | decisions changed | largest score difference | where no leaf changed | information change | efficiency at 10 % |
|---|---|---|---|---|---|---|---|---|
| prompt | 27,417 | **0 LSB, 0 tracks differ** | **99.953 %** | 13 | 0.596 (a changed leaf) | 0.0023 | +2.7e-5 nats | 0.6963 → 0.6964 |
| displaced | 4,848 | **0 LSB, 0 tracks differ** | **99.979 %** | 1 | 0.302 | 0.0020 | −2.1e-6 nats | 0.9627 → 0.9627 |

**The 14 changed decisions, explained** (`clean_thr_W18_Fs12/agreement.md`):
- 7 are inputs within one LSB of a threshold, changing a leaf by up to 0.34 in the logit. Mostly these are
  final_var_z0 and final_var_d0, whose linear grids cover 4 decades; trkMVA1 and ID3_schi2X once each.
- 7 are score rounding: the float margin lies within 0.0007 of the cut, and 100 leaf roundings move it across.
- 526 prompt and 17 displaced test tracks (1.9 % / 0.35 %) reach at least one different leaf. Most of those changes
  do not cross the working point.

**Input width against the decisions** (prompt validation tracks, 11,232; displaced 1,855; information change in
brackets):

| input bits | 8 | 10 | 12 | 14 | 16 | **18** | 20 | 22 | 24 |
|---|---|---|---|---|---|---|---|---|---|
| prompt, threshold-range binary points | 66.1 % (−5.9e-3) | 85.1 % (−2.6e-3) | 96.7 % (+1.1e-4) | 99.25 % (+1.6e-4) | 99.76 % (+1e-6) | **99.93 % (+1.4e-5)** | 99.97 % | 99.98 % | 100 % |
| prompt, training-range binary points | 71.0 % | 86.1 % | 91.7 % | 98.5 % | 99.5 % | 99.8 % | 99.95 % | 99.97 % | 99.99 % |
| displaced, threshold-range | 99.6 % | 99.95 % | 99.95 % | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % |

Score bits with float inputs: 8 and 10 fractional bits keep 99.77 % and 99.76 % of the prompt decisions; 12 keep
99.98 %.

**What it means:**
- **The emulation path works end to end for a conifer forest:** export, quantise, generate the HLS C++, compile with
  open headers, and get 0 LSB.
- **The width is a physics choice, not an emulation one.**
  - The information tolerance is met from 12 bits.
  - The prompt working point sits in a dense part of the score distribution: it keeps 70 % of the 97.7 % clean
    tracks. Decisions there react to logit changes of a few 10⁻³.
  - Log-domain codes for the wide-range inputs (the network's Mitchell encoders already make them) would likely need
    fewer bits. Not measured.
- **Files:** code in `~/smartpixels/scratch_local/fpga_emulation/`:
  - `extract_clean_inputs.py`;
  - `clean_trees_fixed.py` (scan, export, Python integer model);
  - `clean_tb.cpp` and `build_clean_tb.sh`;
  - `compare_clean.py`.
- **Outputs:** in `/Volumes/WDMac/smartpixels_scratch/fpga_emulation/`:
  - `clean_scan_val.json`;
  - `clean_thr_W18_Fs12/`, holding the conifer projects, codes, references, `agreement.{json,md}`.
- **Machine rules:** every job ran alone with at most 3 threads. Two compiles exceeded the 1.4 GB rule: −O2 at
  1.82 GB for 57 s, and −O1 for the displaced forest at 1.51 GB for 17 s. Nothing was killed; the build script now
  defaults to −O0 (0.77 GB). conifer's own pybind bridge (`compile()`, −O3) was not run for that reason.

### 4.5 Second result: the final broken-line fit, top choice, bit-accurate in C++ [M]

**Chain.** The reported chain's final fit:
- broken-line step 1, ranker `rkmx_out_d4_n50c`, inner slots 8/4/8/4, score threshold 0.1;
- fixed ladder-bit tables (`fu4.build`: 915 sets from the training files, the rest computed from the model);
- top choice on every surface.

Test tracks: TTbar 9, 10 and H→ττ 5. 45,773 of 46,454 tracks have a fit; they use 4,190 coefficient sets (3,275 of
them model-computed).

**Exporter check:** the dumped residuals and sets, refitted in float64, equal the study's stored top-choice estimate
(`eval/fu5_est_rkmx_out_d4_n50c_1full.npz`) exactly (largest difference 0).

**Formats**, fixed before any comparison:
- residuals: 18-bit codes, rounded to nearest; U with 15 fractional bits (±4 cm, LSB 0.31 µm), V with 13 (±16 cm,
  LSB 1.22 µm); none saturated;
- coefficients: 18-bit codes with one binary point per (output, coordinate entry), from the largest |coefficient| of
  that entry over the sets;
- products floored onto an accumulator with 6 guard bits;
- outputs rounded half up. d0 and z0 have 18 fractional bits (LSB 0.038 µm).

| output | C++ against the Python integer model | C++ against the float fit: RMS | 99.9 % of tracks within | largest | largest, in output LSB |
|---|---|---|---|---|---|
| d0 | **0 LSB, 0 tracks differ** | 0.21 µm | 0.97 µm | 3.9 µm | 102 |
| z0 | **0 LSB, 0 tracks differ** | 1.19 µm | 10.8 µm | 20.0 µm | 524 |
| 1/R | **0 LSB** | 2.0e-7 cm⁻¹ | 1.3e-6 | 2.2e-6 | 9,437 (LSB 2.3e-10) |
| φ0 | **0 LSB** | 4.1e-6 rad | 1.7e-5 | 6.3e-5 | 1,056 |
| tan λ | **0 LSB** | 1.9e-5 | 1.2e-4 | 2.7e-4 | 1,142 |

**Where the differences from the float fit come from:**
- They are the rounding of the residuals. Coefficient rounding alone gives z0 RMS 0.16 µm and largest 4.0 µm.
- The worst z0 tracks use the discs only: the z0 coefficients on the disc r residuals reach −21 and +16, so one
  residual LSB of 1.22 µm becomes up to 26 µm of z0.
- With the disc r residuals at 15 fractional bits (they stay below 2.7 cm here), z0 drops to RMS 0.68 µm, 99.9 %
  within 3.2 µm, largest 9.8 µm (`fit_top_rkmx_out_d4_n50c_discv15/`).
- d0 is set by the IL1 / IL2 U residuals: coefficients up to 15 times an LSB of 0.31 µm.

**Physics, measured** (fitc.evaluate, 200 event resamples, paired; combined test sample):

| | core width of the float fit | C++ minus float |
|---|---|---|
| b/c-daughter d0 | 22.66 ± 1.22 µm | +0.02 ± 0.08 µm |
| prompt z0 | 93.19 ± 1.17 µm | −0.01 ± 0.11 µm (disc r at 15 bits: +0.02 ± 0.11) |
| displaced d0 | 803 ± 72 µm | −0.10 ± 0.16 µm |

All three are inside the 0.2 µm criterion of 4.2, within their errors.

**Machine:** every job of this result ran under `fpga_emulation/guard.py` (kills above 1.4 GB, compiles included).
Peaks: 0.98 GB for the dump (73 s), 0.45 GB for the physics check, 0.17 GB for the compile.

**Files:**
- code: `fit_dump.py`, `fit_fixed.py`, `fit_physics.py`, `hls/bl_fit.{h,cpp}`, `hls/bl_fit_tb.cpp`;
- outputs: `fit_dump_rkmx_out_d4_n50c_top.npz`, `fit_top_rkmx_out_d4_n50c{,_discv15}/` (codes, coefficient memory,
  generated formats header, references, `agreement.{json,md}`, `physics.json`).

---

## 5. What runs where

**On this Mac** (no installs needed unless marked):
- every conversion: conifer dicts, threshold pre-rounding, the multi-target split, the HGQ2 re-instantiation, the da4ml traces;
- the table export and the integer reference models;
- da4ml cost sweeps over all 8 DNN sizes and formats. Estimated minutes each: the 1.5k model took 33 s. Run them through the guard, one at a time;
- conifer `cpp` backend emulation, using clang and the bundled ap headers;
- `hls_model.compile()/predict()`, which builds a C++ shared object with the Xilinx ap_types (L2);
- the GBL HLS C++ compiled with plain clang against the ap headers. The csim-equivalent excludes Xilinx-specific libraries (`hls_stream`, pragmas are ignored);
- *with Homebrew Verilator and GHDL (installs; ask first):* L4-style RTL simulation of da4ml RTL and conifer VHDL. da4ml's makefile needs `N_JOBS` set and the Linux-only `-Wl,--no-undefined` removed on macOS.

**Needs a Linux x86-64 host with AMD tools:**
- Vitis HLS csim (Xilinx libraries), csynth, cosim;
- Vivado OOC synthesis, placement and routing; timing; power;
- all utilisation and Fmax numbers.

Requirements:
- **OS:** a supported Linux (RHEL/Alma 8-9 or Ubuntu 22.04/24.04, per the UG973 release notes; check the chosen version's list).
- **Tool version:**
  - Pick one release for both parts and pin it in every project script.
  - I suggest **2024.2 or 2025.1** (Vitis HLS still shipped as `vitis_hls`; hls4ml and conifer scripts expect that name). Check whether the chosen release still provides the `vitis_hls` command or only `v++ -c --mode hls` / `vitis-run`.
  - 2026.1 changes licensing (below).
- **Licence** [L]:
  - **Up to 2025.2:** the free Standard edition supports neither part; Virtex UltraScale+ and Versal Prime are Enterprise-only, and the VP1802 is not in the Standard list either [E: check] (UG973 2025.2, "Supported Devices": https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Supported-Devices, as indexed; the page has since moved).
  - **From 2026.1:** tiers. "Virtex UltraScale+ FPGA Devices: Basic None, Core All, Pro All, Enterprise/Gold All"; "Versal Prime Series Devices: Basic None, Core None, Pro All, Enterprise/Gold All" (https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Device-Availability-by-Subscription-Tier).
  - 2026.1 also refuses to start without a valid licence file (https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Supported-Devices-and-Features).
  - A secondary report says the free Basic tier is Windows-only (https://www.tomshardware.com/software/linux/amd-leaves-linux-fpga-users-in-the-lurch-with-controversial-vivado-licensing-update-new-tier-model-restricts-future-free-versions-to-windows; not checked against AMD).
  - **So the VU13P needs Enterprise (≤ 2025.2) or Core+ (2026.1); the VP1802 needs Enterprise (≤ 2025.2) and, from 2026.1, the tier in the Versal Premium row (not read).** The VU13P being outside the free edition is confirmed.
  - A lab or site floating licence (Q4) is the usual answer.
- **Device files:** install only "Virtex UltraScale+" and "Versal Premium" (plus Kintex US+ for quick tests). That keeps the install to tens of GB instead of more than 100 [E].
- **Host size** [E, from general experience]:
  - single-forest and single-network OOC runs: 16-32 GB RAM, 30-90 min each;
  - a full 48-forest pipeline at 50 trees × depth 4 (about 355k LUTs [D, half of 710k]): 64 GB, 3-8 h for synth + P&R;
  - a whole-unit fill (0.5-1.2M LUTs; a third to three quarters of a VU13P): 128 GB, 8-24 h;
  - Vitis HLS of fully unrolled large forests or the 6k/12k DNN in Latency strategy: hours and 30-60 GB. The DA RTL path avoids HLS.
  - 16-32 cores help synth and P&R only partly; run several OOC jobs in parallel instead.

**Versal flow differences (VP1802 versus VU13P).** Both devices are in the final tables (ruling of 2026-11-24).
- **Part strings.** `xcvu13p-flga2577-2-e` and, for the VP1802, `xcvp1802-lsvc4072-2MP-e-S` [from memory: the VPK180 kit's part; not checked].
  - Confirm the exact string with `get_parts xcvp1802*` on the host; in Vitis HLS use `set_part` or `--part`.
- **DSP.**
  - DSP48E2: 27 × 18 multiplier, 48-bit accumulator.
  - Versal DSP58: 27 × 24 multiplier, 58-bit accumulator, an INT8 mode that is a three-element dot product of 9-bit × 8-bit operands into the post-adder [L: AMD AM004, Design Entry, https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Design-Entry], and a different cascade.
  - Effects: a 24-bit coefficient fits one DSP58 (the GBL coefficient-width scan should include 24); 8-bit DNN products could pack more than 2 per DSP58. hls4ml's Latency strategy does not do that packing by itself.
- **CLB.** Versal has 2 flip-flops per LUT (as on UltraScale+) and a different carry chain (LOOKAHEAD8 vs CARRY8). So da4ml's LUT-equivalent cost calibrates differently per family: calibrate both in S1.
- **SLRs.** The VU13P and the VP1802 have 4 SLRs each [given by the physicist, 2026-11-24]. A design that fills more than one SLR needs crossing registers (Laguna on UltraScale+); include one full-pipeline run that spans 2 SLRs. The number of super long lines per SLR boundary was not found in the documents looked up (AMD UG949 and UG909 say to read `NUM_TOP_SLLS` in Vivado); read it on the host before S3. The working layout (TS): 2-4 units per VP1802 (recommended: 3 units sharing 4 per-track pipelines over the 4 SLRs); 1-2 per VU13P (recommended: one unit over 3-4 SLRs; lean: 2 units sharing 3 pipelines). Units and the pipelines that serve two units straddle SLR boundaries. Include one run in which a pipeline spans 2 SLRs and reads two units' cluster stores.
- **CIPS, NoC, PMC.** Not needed for OOC synthesis or OOC P&R of a module (`synth_design -mode out_of_context`, then `opt`, `place`, `route`). A bitstream or PDI would need a CIPS block design, which is not in scope.
- **hls4ml.** Use the `Vitis` backend; vivado_hls cannot target Versal.
- **conifer.** `xilinxhls` picks `vitis_hls` automatically. The VHDL backend is part-agnostic: just set `XilinxPart`.
- **Clocks.** **360 MHz (2.778 ns) from input to output is the design clock** (ruling of 2026-11-24). Also run 240 MHz, to find the margin and as the fallback. Record WNS and the Fmax implied by WNS at both. TS's clock counts at 360 MHz are its 240 MHz counts × 1.5 (the same time in ns); a design that closes at 360 MHz with its 240 MHz counts would be a third faster.

---

## 6. Device resources and a first fit comparison

The final tables carry **both devices side by side** (ruling of 2026-11-24). By ruling the VP1802 stands in,
conservatively, for a board one or two generations newer.

| resource | VU13P (xcvu13p-flga2577-2-e) | VP1802 (xcvp1802-lsvc4072-2MP-e-S, string from memory) |
|---|---|---|
| LUTs | 1,728,000 [given by the physicist; L: DS890 v4.10 Table 15 via HE; also UltraScale+ selection guide, https://www.mouser.lt/pdfDocs/ultrascale-plus-fpga-product-selection-guide.pdf] | 3,360,896 [vendor figure, given by the physicist; agrees with the earlier search extract] |
| flip-flops | 3,456,000 [given; L] | 6,721,792 [vendor figure, given by the physicist] |
| DSP | 12,288 DSP48E2 [given; L] | **14,352 DSP58** [vendor figure, given by the physicist] |
| block RAM | 2,688 × 36 Kb = 94.5 Mb [given; L] | 4,941 × 36 Kb = 174 Mb [vendor figure, given by the physicist] |
| UltraRAM | 1,280 blocks, 360 Mb [given; L] | 2,549 blocks, 717 Mb [vendor figure, given by the physicist] |
| transceivers | **128 GTY, up to 32.75 Gb/s NRZ, no PAM4** [L via HE]. 128 is the VU13P's own count in the product table (and the family's highest); what a given board and package bring out was not checked. TS runs every VU13P link at 25 Gb/s, with 32.75 Gb/s cluster links as the upper case | **device:** 140 GTM lanes ("140 (70)": 140 lanes at up to 58 Gb/s PAM4, or 70 channels at 112 Gb/s, two lanes per channel [E: my reading of the notation]) plus GTYP (count not read). **Board:** 30 QSFP modules = **120 links**, each 25 Gb/s NRZ or 56 / 112 Gb/s PAM4 [given by the physicist]; 120 is the number that counts. If my reading of "140 (70)" is right, 4 units' 36-56 links at 112 Gb/s take 72-112 GTM lanes, and 8-36 of their 64 links at 25 Gb/s must sit on GTYP transceivers: check the board's lane map |
| SLRs | 4 [given by the physicist] | 4 [given by the physicist] |
| ratio VP1802 / VU13P | — | LUT 1.94, DSP 1.17 [E] |

The quad placement of the transceivers per SLR was not found; TS assumes them spread evenly (32 per SLR on the
VU13P, 30 of the board's 120 links per SLR on the VP1802).

**Fit, per configuration** (shares of each device; desk numbers [D] unless marked; per unit = 2 per-track
pipelines; per-pipeline logic counts are the same at 240 and 360 MHz; ✗ = does not fit or exceeds 70 % of the LUTs,
HE's routability rule of thumb):

| configuration (one unit = 2 pipelines) | LUTs | DSPs | VU13P | VP1802 |
|---|---|---|---|---|
| ranker two-step 20 trees × depth 3, 48 forests per unit, high-cost | 159k | 0 | 9 % | 5 % |
| ranker two-step 50 trees × depth 3 (smallest within 1 µm of 50 trees × depth 4) | 386k | 0 | 22 % | 11 % |
| ranker two-step 50 trees × depth 4, high-cost / low-cost | 710k / 185k | 0 | 41 % / 11 % | 21 % / 6 % |
| ranker one-stage 236 slots 20 trees × depth 3 | 779k | 0 | 45 % | 23 % |
| ranker one-stage 50 trees × depth 4 / 200 trees × depth 4 / 200 trees × depth 6 | 3.66M / 14M / 37M | 0 | ✗ (212 % / 820 % / 2,170 %) | ✗ (109 % / 417 % / 1,100 %) |
| GBL top choice / inner top or second / inner top, second or skip, at k = 8, per unit | small | 280 / 816 / 2,340 | 2 % / 7 % / 19 % of the DSPs | 2 % / 6 % / 16 % of the DSPs |
| GBL coefficient memory, 7,139 sets | — | — | ≤ 28 Mb of 455 Mb | ≤ 28 Mb; **ports**: about 54 UltraRAM wide per read, × 4 for inner top, second or skip [E] |
| track MVA trees as in SN (one window + start once) | 50-80k | 0 | 3-5 % | 1.5-2.5 % |
| track MVA trees, both windows + start × 12 thresholds [E, section 3.4] | about 415k | 0 | 24 % | 12 % |
| DNN 1.5k / 3k / 6k / 12k on DSPs, not packed (2 pipelines, one track per clock each) | 66k / 124k / 227k / 458k (8 b) | 2,633 / 5,239 / 9,990 / 20,659 | 21 % / 43 % / 81 % / **168 % ✗** of the DSPs | 18 % / 37 % / 70 % / **144 % ✗** of the DSPs |
| DNN 1.5k, 8 b, DA (trunk + six, per instance) | 19.7k LUT-eq [M, da4ml] → about 38k for 2 pipelines [E] | 0 | about 2 % | about 1 % |
| DNN 6k / 12k, DA | not measured; ≈ 4 × / 8 × the 1.5k if linear in MACs → about 150k / 300k for 2 pipelines [E, crude] | 0 | about 9 % / 17 % | about 4.5 % / 9 % |

**Reading.**
- **A unit fits either device;** the VU13P holds 1-2 units, the VP1802 2-4 (6.1).
- **DSPs** are the tighter resource for the inner top, second or skip fit with a large DSP network. A DSP DNN at 6k plus GBL
  inner top, second or skip is about 100 % of the VU13P's DSPs and 86 % of the VP1802's for one unit, so that combination still wants
  II = 2 sharing (Q8) or a DA DNN.
- **DSP packing** of the 8-bit network: two INT8 products per DSP48E2 (about ÷ 1.75 in practice) on the VU13P; the
  DSP58's INT8 dot-product mode (TS applies ÷ 2.5-3) on the VP1802. S1b measures both.
- **Links** (TS, "Final resource tables"):
  - VP1802: with the clusters on 112 Gb/s and 256-bit outputs a unit needs 27-32 of the board's 120 links. They
    bind the lean selection at 4 units; logic binds the other two.
  - VU13P: everything at 25 Gb/s, so a unit needs 61 / 74 of the 128 transceivers at 256-bit outputs (49-74 over
    the word sizes). The links allow 2 units at 12,000 clusters and 1 at 16,000 unless the outputs are short or the
    cluster links run at 32.75 Gb/s.
- The 12-LUTs-per-node and 1.5-LUTs-plus-20 bounds differ 4-fold. **Measuring the true per-node cost in S1 is the
  single most valuable number in this plan** for the ranker decision.

### 6.1 Per-unit budget, consolidated (VP1802 and VU13P, 360 MHz, outputs to CL1, the GTT and the GMT; rulings of 2026-11-24)

Summary of TS, "Final resource tables" (consolidated part; every resource number there is an estimate [E]; the
earlier versions are kept there as recorded studies):

- **Unit:** one nonant in one time slice, both eta sectors, one cluster store (no eta duplication).
- **Output word per destination: a parameter**, to be set by the output-format study (`OUTPUT_FORMAT.md`). The
  baseline is 256 bits. At 25 Gb/s one destination needs 2 / 3 / 4 / 6 links for 96 / 128 / 192 / 256-bit words
  (208 tracks; 53,248 bits against 9,984 per link at 256 bits). This "6 per destination" is not the Apollo's 6,
  which is 2 links of 104 tracks × 96 bits for each of its three destinations.
- **Links per unit** (12,000 / 16,000 clusters):

  | link | VP1802 | VU13P |
  |---|---|---|
  | clusters in | 9 / 12 at 112 Gb/s | 39 / 52 at 25 Gb/s (30 / 40 at 32.75 Gb/s, upper case) |
  | tracks in (2 per eta sector; 104 tracks of up to 192 bits per eta sector) | 4 at 25 Gb/s | 4 at 25 Gb/s |
  | out to CL1 and to the GTT, at 256 bits | 6 + 6 at 25 Gb/s | 6 + 6 at 25 Gb/s |
  | out to the GMT, at 256 bits | 3 at 56 or 2 at 112 Gb/s | 6 at 25 Gb/s |
  | **total at 256 bits** | **27-29 / 30-32** of 120 | **61 / 74** of 128 |
  | total over the word sizes | 18-28 | 49-61 / 62-74 (40-62 with 32.75 Gb/s cluster links) |

- **Clock:** 360 MHz throughout on both devices. TS's stage clocks are its 240 MHz counts × 1.5 (the same time in
  ns).
- **Per-track pipelines:** 2 per unit. A fixed-slot interleave puts 2 units on 3 pipelines, 3 units on 4 and 4 units
  on 6, at fixed latency (+3 clocks).
- **Per unit:**

  | selection | LUTs | DSPs, VP1802 / VU13P | block RAM | UltraRAM, VP1802 / VU13P |
  |---|---|---|---|---|
  | lean: 20 trees × depth 3 ranker, top choice, table preprocessing, packed network, clean trees | 514-656k | 1,301-1,673 / 1,916-2,116 | 168-843 | 116-138 / 110-130 |
  | recommended: 50 trees × depth 3, inner top, second or skip | 745-887k | 3,361-3,733 / 3,976-4,176 | 168-843 | 186-208 / 180-200 |
  | best resolution: 50 trees × depth 4, inner top, second or skip, arithmetic preprocessing, network not packed | 1.09-1.23M | 5,596-6,350 on both | 130-157 | 186-208 / 180-200 |

- **Units per board** (LUTs to 70 %; 162 units in the system):

  | selection | VP1802: units (binds), boards | VU13P: units (binds), boards |
  |---|---|---|
  | lean | 4 at 256-bit outputs (3 at 16,000 clusters with the GMT at 56 Gb/s); 4-6 with shorter words (links; LUTs with shorter words); 41 boards (27-54) | 2, interleaved on 3 pipelines (links, then LUTs); 1 at 16,000 clusters on 25 Gb/s cluster links unless all words are 96 bits; 81 boards (162) |
  | recommended | **3**, on 4 pipelines (LUTs); **54 boards** | **1** (LUTs; 2 interleaved only at the lower estimates); **162 boards** (81) |
  | best resolution | 2 (3 at the lower estimates) (LUTs, then DSPs); 81 boards (54) | 1, at 63-71 % of the LUTs (marginal at the upper estimate); 162 boards |

- **Latency into CL1, the GTT and the GMT** (board only, the same for all three destinations and both devices): lean
  0.50-0.67 µs, recommended 0.57-0.74 µs, best resolution 0.58-0.75 µs (interleaved; 0.56-0.74 µs for the
  recommended selection without the interleave); 0.33-0.49 µs if the 240 MHz clock counts close unchanged at 360 MHz.
  - Link serialisers and fibre are not included: about 0.1-0.25 µs more, **an unsourced estimate** from general
    experience.
  - On the VP1802 the PAM4 GMT link's error correction adds more (unsourced; not estimated).
  - End to end about 0.7-1.0 µs for the recommended selection, against the ~1.2 µs gap.
- The helix projection, candidate fetch and keep-nearest selection of HE are included (about 120k LUTs per unit in
  TS's stage table), as are the coefficient-table UltraRAM (40-110 per pipeline pair) and the link and output logic.

---

## 7. Staged work plan (emulation only)

Smallest and most decisive first. Every stage ends in a short results note with [M] labels, a RESUME entry in
`fpga_emulation/`, and the stage's C++ and Python reference kept for the end-to-end test. Effort is in working days of
one person [E]. Compute is the Mac under the machine rules: minutes per job, one job at a time. Compile memory is the
only binding resource: one translation unit per forest at `-O0`.

| stage | content | effort | status |
|---|---|---|---|
| 1. clean-track trees | conifer export of output 0 of both windows' boosters, formats chosen on validation, HLS C++ testbench, 0-LSB check and the agreement with the float model on the test tracks | 0.5 | **done** (section 4.4) |
| 2. broken-line fit, top choice | export of the coefficient sets with their keys; integer reference; HLS C++ (lookup, multiply-accumulate, χ²); width scan against the float fit in µm and LSB | 2-3 | **the fit done, 0 LSB** (section 4.5); still to do: the key-to-set pointer ROM, the χ², a residual-width scan (about 1-1.5 days) |
| 3. inner top, second or skip and the choice | its nine combinations with shared terms, χ² + 100 × empty, argmin with pinned ties; agreement of the choice | 2 | not started |
| 4. rankers | 8 forests (round 1 outer, round 2 inner) via the route of 3.1; input widths against own-cluster rates and µm; top-1 / top-2 and score threshold in hand HLS C++ | 2-3 | not started |
| 5. six-output network | integer reference of `qmodel`; the Keras rebuild with explicit types; hls4ml `compile()` C++; 0 LSB on 25 outputs; then the encoders and the start-radius read-out in hand HLS C++ with integer models | 4-6 | not started (decision on rounding first: question 2) |
| 6. projection, window fetch, slot filling, step-2 update | integer projection model; the nearest-8 / 4 selection as a fixed sorting network with the pinned tie rule; identical slot contents against the Python chain | 4-6 | not started |
| 7. cluster store | the sort into the store (sorted list plus start and count per bin) as a clock-level model: contents, the 108-216-clock busy time per event, fetch addresses | 2-3 | not started |
| 8. fixed-slot interleave (only with the 360 MHz option) | clock-level model of 8 links into 9 slots per 3 clocks; no collision, fixed delay per link | 1-2 | not started |
| 9. the chain end to end | C++ chain on the test tracks against the Python chain built from the same quantised blocks; headline widths against the float chain | 3-4 | not started |
| 10. optional, after approval of the installs | RTL simulation: conifer VHDL with GHDL against stage 1; da4ml Verilog with Verilator against stage 5's reference (with half-up rounding) | 2-3 | not started |
| 11. optional | CMSSW-style emulator libraries (`hls4mlEmulatorExtras` pattern; conifer 1.7 API in CMSSW) | 3-5 | not started |

**Total: about 21-33 person-days for stages 1-9, plus 5-8 for the optional ones [E].**

Stages 2-5 are independent of one another. Stage 9 needs all of 2-7.

**Later, when build tools exist** (not scheduled by the ruling), the synthesis plan of the earlier version is kept as
a list, about 25-30 person-days and 300-600 host-hours [E]. In order:
- one forest of each size, out-of-context, on both parts at 240 and 360 MHz (LUTs per node, the most valuable single
  number for the ranker decision);
- one network in each strategy (calibrates da4ml's cost against Vivado);
- one broken-line fit unit with its table memories (memory ports);
- the integration of one pipeline across 2 SLRs.

The emulation stages above give each of these its testbench and golden outputs.

---

## 8. Questions for the physicist, and risks

**Choices (concrete options):**
1. **Input width of the trees.** Three options:
   - (a) 18 bits: ≥ 99.9 % of decisions unchanged, met;
   - (b) 12-14 bits: physics tolerance met (information within 0.0005 nats), but 96.7-99.3 % of prompt decisions
     unchanged at the working point;
   - (c) log-domain codes for the wide-range inputs, shared with the network's encoders: probably fewer bits, needs
     the thresholds mapped through the encoder, not measured.

   My suggestion: (a) for the emulation now, (c) measured in stage 4. The same question comes back for the rankers.
2. **Rounding of the network.** Two options:
   - (a) keep half to even: the hls4ml route, no model change;
   - (b) move the reference to half up: also allows da4ml; re-evaluation and possibly a short fine-tune.

   My suggestion: (a).
3. **Installs** (Homebrew, section 1.3). Three options:
   - (a) none;
   - (b) GHDL only, for conifer's VHDL;
   - (c) GHDL and Verilator, adding da4ml's Verilog.

   My suggestion: (b).
4. **Upstream word formats** (OT track word, refit outputs, covariances, cluster words). Two options:
   - (a) define them now (they set the encoders and the unpack blocks);
   - (b) emulate from the nano floats quantised as in 4.4 until they exist.

   My suggestion: (b), then (a) before stage 9.
5. **Residual formats of the broken-line fit.** Three options:
   - (a) 18 bits as declared (U 15, V 13 fractional bits): z0 RMS 1.2 µm, largest 20 µm, core widths unchanged;
   - (b) the same with the disc r residuals at 15 fractional bits (free: a different binary point): z0 RMS 0.7 µm,
     largest 9.8 µm;
   - (c) 20-bit residuals: about 4 times smaller again [E]; still one DSP operand (27 × 18 takes them on the 27-bit
     side).

   My suggestion: (b) now, and a scan in stage 2.
6. **The working-point constant of the clean-track trees.** Two options:
   - (a) defined on the float model, as today;
   - (b) re-derived on the emulated scores. It moves the prompt efficiency at 10 % by +0.0001.

**The earlier plan's eight open questions, as they stand now** (numbered as in the earlier version):

| | question | now |
|---|---|---|
| 1 | which hls4ml: the installed CMS-L1T-Jet-Tagging fork (distributed arithmetic, da4ml 0.4.x) or mainline 1.3 or later (da4ml 0.5.x) | **open, not urgent:** the fork serves the emulation; choose at synthesis time |
| 2 | the upstream bit formats of the inputs (OT track word, refit outputs, covariances, cluster words) | **open:** choice 4 above |
| 3 | the network's rounding: half up (da4ml) or half to even (hls4ml with `AP_RND_CONV`) | **open:** choice 2 above |
| 4 | the Linux host, the licence and the tool release | **deferred by the ruling** (no build tools for now); the licence facts are in section 0 item 4 and section 5 |
| 5 | the target device | **answered:** the Versal Premium VP1802 as the stand-in for a newer board, with the VU13P side by side; 360 MHz from input to output (section 0) |
| 6 | the broken-line fit's scope | **proposed here:** the fit block is the table, the multiply-accumulate, the χ² and the choice. The projection and the step-2 update are their own blocks. For the physicist to confirm. |
| 7 | the start-radius MVA as trees (replicated per threshold, sentinels) | **answered by ruling:** it is the network's distilled output; the trees are not in the chain |
| 8 | the throughput target per block | **answered:** fixed latency and no queues; one track per clock per pipeline, with the fixed-slot interleave as an option (TS "Final resource tables") |

**Risks:**
- **Synthesizability is not checked by any tool here.** clang++ ignores the pragmas. A block that is bit-exact in C++
  can still miss II = 1, need restructuring, or take hours in Vitis HLS (large unrolled forests). Until a build host
  exists, latency and resources stay desk estimates.
- **The desk-to-silicon gap on trees** (12 LUTs per node from an 18-bit benchmark) cannot be narrowed here. An 18-bit
  input width, if kept, is at the benchmark's width, not below it.
- **Compile memory on this Mac** limits forests to one per translation unit at `-O0`. The 50-tree rankers are
  smaller than the 100-tree clean forest; hls4ml's `-O3` default must be checked on a short run.
- **Tie rules** in the selection blocks: the Python chain's `argsort` order must be pinned before the C++ is compared,
  or the end-to-end test shows differences that are not errors.
- **CMSSW parity:** conifer 1.7 in CMSSW against 1.9 here (API break at 1.8). The hls4ml emulator libraries are
  versioned by file name only.

---

## 9. Sources

- AMD UG973 (Vivado release notes), device availability by tier (2026.1), for the later build host: https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Device-Availability-by-Subscription-Tier
- AMD UG973, 2026.1 licence-required note: https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Supported-Devices-and-Features
- AMD UG973 2025.2 "Supported Devices" (Standard against Enterprise; seen via search index): https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Supported-Devices
- Secondary report on the 2026.1 tiers: https://www.tomshardware.com/software/linux/amd-leaves-linux-fpga-users-in-the-lurch-with-controversial-vivado-licensing-update-new-tier-model-restricts-future-free-versions-to-windows
- AMD AM004, Versal DSP engine, Design Entry (DSP58 INT8 mode): https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Design-Entry
- conifer tree benchmark (12 LUTs per node; HLS run-time limits): arXiv:2002.02534, as quoted in `HARDWARE_ESTIMATE.md`
- Installed sources read today (2026-11-24):
  - conifer: `conifer/converters/xgboost.py`, `conifer/backends/xilinxhls/{writer.py, firmware/BDT_unrolled.h, hls-template/firmware/*, hls-template/bridge.cpp}`, `conifer/backends/cpp/include/conifer.h`, `conifer/backends/common.py`, `conifer/model.py`, `conifer/utils/misc.py`;
  - da4ml: `da4ml/trace/fixed_variable.py`, `da4ml/codegen/{hls,rtl}`;
  - hls4ml: `hls4ml/templates/vivado/ap_types/`, `hls4ml-*.dist-info/direct_url.json`.
- Notes on hls4ml bit-exactness and CMSSW's use of hls4ml / conifer: `~/.claude/agent-memory/hls4ml-fpga-expert/hls4ml-bit-exact-and-cmssw.md`.
- This work: `~/smartpixels/scratch_local/fpga_emulation/` (code, `RESUME.md`) and
  `/Volumes/WDMac/smartpixels_scratch/fpga_emulation/` (outputs).
