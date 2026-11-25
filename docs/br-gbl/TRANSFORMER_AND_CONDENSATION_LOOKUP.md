# Transformers, attention and object condensation in trigger firmware: what is published, and what could fit

> In this file N is a number of slots, not a set of cluster combinations; for those see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

2026-11-21, 22:00 CST (clock read with `date`). Desk lookup: nothing trained, no code, nothing built.

**Labels on every number:**
- **looked up**: source (arXiv number or URL) and the place in it; list at the end;
- **estimated**: with the arithmetic;
- **local file**: read from one of the three local documents (path given);
- **from memory, unverified**: not re-opened.

**How the sources were read.** Web pages were read through an automated page reader that returns extracted text and
tables, not by eye. Table values below are as that reader returned them. Where a paper gives numbers only in figures,
that is said. Section 6 lists everything that could not be opened or confirmed.

Clocks are **240 MHz (4.17 ns)** unless stated. "Pipeline" means one copy of the per-track logic that accepts one new
track every clock; a processor needs **2 pipelines, one per link** (local file:
`br-gbl/HARDWARE_ESTIMATE.md`, section 3). The device is one Virtex UltraScale+ VU13P: 1,728,000 LUTs,
12,288 DSPs (local file, same document, section 1).

## Answer first

1. **Published transformers in firmware now exist at trigger latency, but only small ones at very low precision.**
   - One block, 8-64 tokens of 3 features, one head: 44-140 ns, 47-279 thousand LUTs, no DSPs, a new input every clock
     (looked up: arXiv:2510.24784, Table 1).
   - One block, 64-128 tokens of 17 features, width 16, a linear-in-tokens attention substitute: 140-147 ns at a 7 ns
     clock, 444-532 thousand LUTs on a VU13P (26-31 %) (looked up: arXiv:2611.00086, Table 2).
   - The earlier hls4ml transformers (3 blocks, 15-100 tokens, with softmax and layer normalisation as lookup tables)
     take 1.9-3.5 µs and accept a new input only every 48-212 clocks (looked up: arXiv:2409.05207, Tables II-IV).
   - All the sub-microsecond results get there by learned per-weight bit widths (most weights below 3 bits, many
     removed) and multiplier-free arithmetic. All are classifiers of jets. None regresses a quantity to a part in a
     thousand.
2. **Of the three forms asked about, at one track per clock per link on one VU13P:**

   | form | fits one device? (estimated) | latency of the whole chain (estimated) |
   |---|---|---|
   | (a) one encoder block, self-attention over all 116 barrel slots | **no**: 10-50 devices at width 8-16 | – |
   | (a) the same after cutting to 16 slots, width 8 | yes (0.2-0.8 of the LUTs) | 0.25-0.42 µs |
   | (b) cross-attention only, 116 slots, width 8 | **yes** at low or middle precision cost (0.2-0.5 of the LUTs); no at 8-bit unpruned (1.6) | **0.19-0.35 µs** |
   | (b) the same, width 16 | only at the published low-precision cost (0.5); otherwise 1.6-5.8 devices | 0.19-0.35 µs |
   | (c) layer-sequenced, 2 stages (outer two layers, then inner two), width 8-16 | **yes** (0.1-0.5 of the LUTs) | **0.30-0.48 µs** |
   | (c) layer-sequenced, 4 barrel stages, width 8-16 | yes (0.05-0.5 of the LUTs) | 0.53-0.85 µs |

   Within about one device and under roughly 0.5 µs: **(b), and the 2-stage (c)**. The 4-stage (c) fits the device but
   not the 0.5 µs. Form (a) does not fit at the stated slot counts at any width worth training.
3. **All tracks and clusters of a sector as context: not at these latencies.** Self-attention over about 8,400 tokens
   needs 10^7 multipliers busy every clock (estimated). The largest published firmware token or node counts at or
   near a microsecond are 128 (jets) and 28-32 (graphs); designs with 448-739 nodes take 2-3 µs and accept a new graph
   only every 0.3-0.9 µs (looked up). Any whole-event form also waits for the whole track packet: up to 0.43 µs
   before the first calculation (estimated).
4. **Object condensation is the tool for a different problem.** Its job is to find an unknown number of objects among
   hits. Here the objects are given (the outer-tracker tracks) and each brings its window. What is left of the method
   is a per-cluster "belongs to this track" score and a per-track property readout, which is form (b). It is the
   natural tool for finding tracks that have no outer-tracker track and for deciding which of several tracks owns a
   shared cluster. One firmware implementation of its inference-time selection step exists (Belle II calorimeter
   trigger, 32 inputs, 130 ns for that step; looked up: arXiv:2607.09347). None was found for tracking.

---

## 1. Transformers in FPGA firmware for trigger-latency use

**Conclusion.** There are two generations. The first (hls4ml, 2023-2024) is a faithful transformer with lookup-table
softmax and layer normalisation: about 2 µs, and not one input per clock. The second (2025-2026) reaches 44-147 ns at
one input per clock by training every bit width, removing multipliers, dropping layer normalisation, and (for more
than about 32 tokens) replacing tokens-squared attention with a low-rank or projected form.

### 1.1 The published designs

| design | model | device, clock | LUT / DSP / FF / block RAM | latency | new input every clock? | source |
|---|---|---|---|---|---|---|
| hls4ml transformer, first paper | 15 tokens × 6 features; 3 blocks; 2 heads; feed-forward widths 8 and 6; 9,135 parameters; 10 integer + 10 fractional bits; no layer normalisation | VU13P, 6.58 ns | given only in figures | 2.077 µs | **no**: one output every 49 clocks (322 ns) | arXiv:2402.01047, sections 2-4 |
| hls4ml transformer, journal version, b-tagging | 15 tokens × 6; width 64; 3 blocks; 9,135 parameters; heads not stated | VU13P, 6.57 ns | only in figures 12-14 | 266-269 clocks, 2.06-2.08 µs | **no**: every 48-49 clocks | arXiv:2409.05207, Tables I and III |
| the same, anomaly detection on engine sensor data | 50 tokens × 1; width 16; 3 blocks; 3,244 parameters | VU13P, 7.42 ns | only in figures | 257 clocks, 1.908 µs | **no**: every 119 clocks | same, Tables I and II |
| the same, gravitational waves | 100 tokens × 2; width 32; 2 blocks; 3,394 parameters | VU13P, 6.58 ns | only in figures | 532-537 clocks, 3.5 µs | **no**: every 210-212 clocks | same, Tables I and IV |
| sub-microsecond transformer, standard attention | 8 / 16 / 32 / 64 tokens × 3 features; one head; width and number of blocks not found | XCU250 (a VU13P-class device); clock not found | 246k / 279k / 180k / 47k LUTs; 0 DSP | 104 / 98 / 83 / 44 ns | **yes** (initiation interval 1) | arXiv:2510.24784, Table 1 |
| the same, projected ("Linformer") attention | 8 / 16 / 32 / 64 tokens × 3 | same | 230k / 246k / 267k / 202k LUTs; 0 DSP | 110 / 103 / 140 / 78 ns | **yes** | same |
| low-rank attention substitute, ten-class jets | 64 or 128 tokens × 17 features; width 16; 1 block; 2 heads of rank 2; feed-forward 16 → 32 → 16; no normalisation; average pooling; 3.1-3.4 thousand parameters; 0.157 / 0.314 million multiplications | VU13P, 7.0 ns | 443,904 LUTs (25.7 %), 187,774 flip-flops, 8 DSP, 0 block RAM / 532,275 LUTs (30.8 %), 232,498 flip-flops, 3 DSP | 21 clocks, 147 ns / 20 clocks, 140 ns | not stated (the stated aim is one input per clock) | arXiv:2611.00086, section 2, Tables 1-2 |

**For scale, attention-free designs on the same jet benchmark, all with a new input every clock and no DSPs:**

| design | tokens × features | LUTs | latency | source |
|---|---|---|---|---|
| per-token network + global sum ("JEDI-linear"), permutation invariant | 8 / 16 / 32 / 64 / 128 × 16 | 72k / 99k / 147k / 192k / 243k | 67 / 72 / 79 / 93 / 110 ns | arXiv:2508.15468, Table I (VU13P, after place and route) |
| the same, tokens in a fixed order | 16 / 32 / 64 / 128 × 16 | 38k / 62k / 84k / 93k | 52 / 60 / 67 / 77 ns | same, Table II |
| token-mixing MLP | 16 / 32 / 64 / 128 × 16 | 102k / 87k / 126k / 151k | 71 / 65 / 65 / 77 ns | same, Table II |
| Deep Sets with learned bit widths | 8 / 16 / 32 / 64 × 3 | 177k / 205k / 256k / 191k | 49 / 53 / 53 / 44 ns | arXiv:2510.24784, Table 1 |
| Deep Sets, uniform 8-bit-style quantization | 8 / 16 / 32 × 3 | 386k / 747k / 903k LUTs and 626 / 555 / 434 DSPs | 95 / 115 / 130 ns; a new input every 2-3 clocks | arXiv:2508.15468, Table I |
| pairwise interaction network (tokens-squared edges) | 30 × 16 / 50 × 16 | 865k LUTs + 8,776 DSPs / 855k + 8,945 | 290 ns / 650 ns; a new input every 30 / 100 clocks | arXiv:2209.14065, Table 2 (U250, 200 MHz) |

### 1.2 The questions asked

- **hls4ml support.** The current hls4ml (version 1.3.0) lists multi-head attention as "experimental": supported only
  from the HGQ2 front end (learned bit widths) and only for the Vivado/Vitis back end; not from Keras, PyTorch or ONNX.
  Layer normalisation and linear attention are not listed (looked up: hls4ml documentation, "Status and Features").
  The papers using it are the three in the table: arXiv:2402.01047, arXiv:2409.05207, arXiv:2510.24784.
- **"Ultrafast" or tiny transformers for Level-1-style jet tagging.** arXiv:2510.24784 and arXiv:2611.00086 are the two
  with firmware numbers. Three more propose cheaper attention for the same use but have **no firmware numbers**:
  a spatially aware linear transformer (arXiv:2510.23641: only GPU timing found), a patch-based attention
  (arXiv:2605.21789: operation counts only; its conclusion leaves synthesis to future work), and a transformer with a
  tiny variant for FPGAs (arXiv:2601.17215: abstract only read).
- **Anomaly detection.** No transformer for Level-1 anomaly detection with firmware numbers was found. The only
  anomaly-detection transformer with numbers is the engine-sensor benchmark above (1.9 µs, one input per 119 clocks).
  A CERN openlab project reports a transformer anomaly detector for CMS "simulated and verified" in 2025 without
  hardware numbers (search summary only, page not opened).
- **Attention-free or linear-attention substitutes in firmware.** Two: the projected attention of arXiv:2510.24784
  (keys and values projected from n tokens to k < n; k not found) and the rank-2 projection of arXiv:2611.00086. Both
  are linear in the tokens. The per-token-network-plus-sum designs in the second table are the attention-free limit.
- **Quantization-aware attention.** Two routes are published.
  - Uniform: quantizers for attention, softmax and layer normalisation added to QKeras; 6 integer bits sufficed for
    the b-tagging model after such training against 10 without (looked up: arXiv:2409.05207, section on
    quantization).
  - Per-weight learned bit widths with a resource term in the loss ("effective bit operations": the product of the two
    operand widths, summed over multiplications; about one LUT each, or 55 per DSP, on UltraScale+; looked up:
    arXiv:2405.00645, sections 3.3 and 5.2). arXiv:2510.24784 trains every model to 350,000 such operations;
    arXiv:2611.00086 to about 500,000.
  - A failure mode is documented for the second route: the training silently sets attention bit widths to zero. In
    arXiv:2510.24784 the 64-token standard-attention model "repeatedly collapsed" to a Deep Set (hence its 47k LUTs).
    In arXiv:2611.00086, 7,015 of 80,868 bit-width parameters were at zero, all in attention; a minimum width on the
    attention path was worth 3.1 points of accuracy.

### 1.3 What limits them

- **Tokens squared.** Standard attention needs n² score products and n² weighted values. In arXiv:2510.24784 the LUT
  budget was fixed, so more tokens meant fewer bits: the standard-attention model lost to the projected one from 32
  tokens up (77.0 against 78.4 %, 77.9 against 79.8 %) (looked up: Table 1).
- **Those products are variable × variable.** Multiplier-free arithmetic works for a variable times a fixed weight.
  Score and weighting products are two variables each and need a real multiplier in LUTs or a DSP (estimated; the
  counting rule is from arXiv:2405.00645, section 3.3).
- **Softmax.** In hls4ml: one exponential lookup table per score, one sum, one reciprocal lookup table, one
  multiplication per score (looked up: arXiv:2409.05207). How the sub-microsecond designs implement it was not found.
- **Layer normalisation.** In hls4ml: mean and variance arithmetic plus a reciprocal-square-root lookup table (looked
  up: arXiv:2409.05207). Both sub-microsecond designs avoid it: arXiv:2611.00086 has none in the quantized path;
  arXiv:2402.01047 left it out.
- **One input per clock.** The hls4ml transformers loop over tokens, which is why they accept an input only every
  48-212 clocks. At one track per clock that would need 48-212 copies.

## 2. What could fit one VU13P at one track per clock per link

**Conclusion.** Self-attention among all of a track's cluster slots misses one device by a factor 10-50 at the stated
slot counts, because of 13,456 slot pairs. Cross-attention from the track alone is linear in the slots and fits at
width 8, and at width 16 only if training reaches the published low-precision cost. The layer-sequenced form fits
with room to spare, because its later windows need few slots; its price is sequential latency, about 30-45 clocks per
stage.

### 2.1 Assumptions (all estimated unless marked)

- **Throughput:** 2 pipelines per processor, each taking one track per clock, reuse factor 1, nothing shared between
  the two (local file: `HARDWARE_ESTIMATE.md`, section 3).
- **Slots:** barrel 4 / 16 / 32 / 64 from the outermost to the innermost layer, N = 116 in the outer-tracker-only
  window. Discs add slots: the earlier local assumption was 88 disc slots next to 61 barrel slots (local file:
  `HARDWARE_ESTIMATE.md`, section 5); 116 + 88 = 204 is shown once as the barrel-plus-disc case.
- **Per slot:** 4 differences against the track, plus a valid bit.
- **Width d, heads h:** d = 8, 16, 32; h = 2 at width 8, otherwise 4.
- **Two kinds of multiplication:**
  - *fixed-weight* (every dense layer): becomes shifts and adds in LUTs;
  - *variable × variable* (attention scores, and attention weights times values): a LUT multiplier or one DSP each.
- **Three cost cases:**

  | case | fixed-weight multiplication | variable × variable | basis |
  |---|---|---|---|
  | low | 3 LUTs | 36 LUTs (6 × 6 bits) or 1 DSP | looked up, then divided: 443,904 LUTs / 157,000 multiplications = 2.8 (arXiv:2611.00086); "most non-zero weights use fewer than 3 bits" (arXiv:2508.15468) |
  | middle | 12 LUTs | 50 LUTs or 1 DSP | estimated: 6-bit data × 4-bit weights, half of the weights removed: 24 × 0.5 |
  | high | 48 LUTs | 64 LUTs (8 × 8 bits) or 1 DSP | estimated: 8-bit data × 6-bit weights, nothing removed; one LUT per bit product (arXiv:2405.00645, section 5.2) |

  The low case is what jet classifiers reached. A regression of d0 to about 10 µm from millimetre-wide differences
  needs 8-10 significant bits on the dominant inputs (estimated: 4 mm / 10 µm = 400 steps, 9 bits), so the middle
  and high cases are the more likely ones for the layers that carry the differences.
- **Budget:** half of the LUTs for the network (864,000), as for the trees (local file: `HARDWARE_ESTIMATE.md`,
  section 1). The rest holds links, cluster store, projection and slot filling.
- **Not counted:** exponential and reciprocal lookup tables, adders beyond those inside the per-multiplication
  figures, the track's own input layer beyond 16 inputs.
- **DSP-only arithmetic is out for every form.** Even the smallest case, (b) at width 8, needs 57,000 multipliers
  (4.7 devices of DSPs) if every multiplication takes a DSP. Fixed-weight multiplications must be in LUTs.

### 2.2 Multiplications per track, as formulas

N = slots, d = width, h = heads. C = fixed-weight, V = variable × variable.

| form | C | V |
|---|---|---|
| (a) one encoder block over all slots | N·(4d + 8d²) + 3d² + 16d | N²·(2d + h) |
| (b) cross-attention only, the track as the single query | N·(4d + 3d²) + 7d² + 16d | N·(2d + h) |
| (c) layer-sequenced, stage s with N_s slots | Σ_s [N_s·(4d + 3d²) + 6d²] + 16d | Σ_s N_s·(2d + h) |

- **(a):** per slot: input layer 4d; query, key and value projections 3d²; output projection d²; feed-forward
  d → 2d → d, 4d². Per pair of slots: d for the score, d for the weighted value, h for the softmax scaling. Pooling
  and outputs 3d².
- **(b):** per slot: input layer 4d and one hidden layer d²; key and value projections 2d². Per slot and the one
  query: 2d + h. Once per track: query, output projection, feed-forward and outputs, 7d².
- **(c):** per stage as (b), plus a small update network for the track state and its conversion to the five track
  parameters that steer the next projection, 6d².
- **Devices:** LUTs = 2 pipelines × (C × LUTs per fixed-weight multiplication + V × LUTs per variable one), divided
  by 1,728,000.

### 2.3 Form (a): one encoder block, self-attention over all slots

**Conclusion.** No at N = 116. It becomes a one-device question only at 16 slots or fewer, which means selecting
clusters before the network: the step the attention was meant to do.

| slots N | width d | C | V | VU13Ps of LUTs, low / middle / high (estimated) |
|---|---|---|---|---|
| 116 | 8 | 63,424 | 242,208 | 10 / 15 / 21 |
| 116 | 16 | 246,016 | 484,416 | 21 / 31 / 50 |
| 116 | 32 | 968,704 | 915,008 | 41 / 66 / 122 |
| 52 | 16 | 110,848 | 97,344 | 4.4 / 7.2 / 13 |
| 27 | 16 | 58,048 | 26,244 | 1.3 / 2.3 / 5.2 |
| 16 | 16 | 34,816 | 9,216 | 0.50 / 1.02 / 2.6 |
| 16 | 8 | 9,024 | 4,608 | 0.22 / 0.39 / 0.84 |

- **Published cross-check:** standard attention with 16-32 tokens took 180-279 thousand LUTs per pipeline (looked up:
  arXiv:2510.24784), i.e. 0.21-0.32 of a VU13P for two pipelines; the 16-slot, width-8 line gives 0.22-0.39.
- **The local network for reference:** the trained 1.1-million-multiplication network is this form at N = 52,
  d = 64 (local file: `fisher-condensate/explained/networks.md`, section 3).
- **Latency if cut to 16 slots:** network 35-60 clocks (the published 21 clocks at 7 ns are 147 ns, i.e. 35 clocks at
  240 MHz), plus 25-38 clocks before and after (section 2.6): 60-98 clocks, **0.25-0.42 µs**. The cut to 16 slots
  adds a selection (15-28 clocks if it is a sort; local file: `HARDWARE_ESTIMATE.md`, section 5.4) not included.

### 2.4 Form (b): cross-attention only

**Conclusion.** Yes at width 8 (0.2-0.5 of the LUTs in the low and middle cases). At width 16, only in the low case.
The cost is almost entirely the per-slot fixed-weight layers, N·3d²; the attention itself is small enough for DSPs.

| slots N | width d | C | V | VU13Ps of LUTs, low / middle / high (estimated) | V in DSPs instead, both pipelines |
|---|---|---|---|---|---|
| 116 | 8 | 26,560 | 2,088 | **0.18 / 0.49** / 1.6 | 4,176 (34 %) |
| 116 | 16 | 98,560 | 4,176 | **0.52** / 1.6 / 5.8 | 8,352 (68 %) |
| 116 | 32 | 378,880 | 7,888 | 1.6 / 5.4 / 22 | 15,776 (128 %) |
| 204 (with discs) | 8 | 46,272 | 3,672 | 0.31 / 0.86 / 2.8 | 7,344 (60 %) |
| 204 (with discs) | 16 | 171,776 | 7,344 | 0.90 / 2.8 / 10 | 14,688 (120 %) |
| 61 | 16 | 52,800 | 2,196 | 0.27 / 0.86 / 3.1 | 4,392 (36 %) |

- **Published cross-check:** this is the per-token-network-plus-global-sum class with one learned weighting. At 128
  tokens of 16 features that class takes 93-243 thousand LUTs per pipeline and 77-110 ns (looked up:
  arXiv:2508.15468, Tables I-II), i.e. 0.11-0.28 of a VU13P for two pipelines; the rank-2 attention at 128 tokens
  takes 532 thousand LUTs per pipeline (looked up: arXiv:2611.00086), 0.62 for two.
- **Latency of the network:** per-slot input and hidden layers 6-8 clocks; key and value projections 3; scores 3;
  softmax over 116 (exponential table 2, adder tree of 7 levels 3-4, reciprocal table 2, multiplication 2) 9-10;
  weighted sum 6; three layers after pooling 9: **36-39 clocks; taken as 20-45** with the published 77-147 ns (18-35
  clocks) as the lower anchor.
- **Whole chain:** 25-38 clocks before and after + 20-45 = 45-83 clocks, **0.19-0.35 µs**.
- **Sorting is not needed:** attention weights each slot by content, not position. Slots can be filled in store
  order (5-7 clocks instead of a 15-clock sort; local file: `HARDWARE_ESTIMATE.md`, section 5.4).
- **What it gives up:** clusters do not see each other. A cluster on one layer cannot be preferred because it lines up
  with a cluster on another layer; only the track's query relates them. The local reduced networks of this type
  (25 thousand multiplications: per-cluster network and one gate) did not match the Kalman refit (local file:
  `networks.md`, section 4).

### 2.5 Form (c): layer-sequenced

**Conclusion.** Resources are not the constraint: 0.05-0.5 of the LUTs at width 8-16 in the low and middle cases.
Latency is: about 35-56 clocks for the first stage and 29-46 for each later one. Two stages land at 0.30-0.48 µs;
four barrel stages at 0.53-0.85 µs.

**Slots per stage.** After the first stage the window comes from the updated track and is narrower. Its slot count S
is not known; the Kalman refit's own windows hold other clusters in 4-7 % of barrel crossings and 2 further slots
cover 98.8-99.8 % (local file: `HARDWARE_ESTIMATE.md`, section 9.3), so S = 4-8 is taken, with S = 16 as a cautious
case and "no narrowing" as the worst.

| arrangement | slots per stage | width | C | V | VU13Ps of LUTs, low / middle / high (estimated) |
|---|---|---|---|---|---|
| 4 stages | 4, 4, 4, 4 | 8 / 16 | 5,248 / 19,712 | 288 / 576 | 0.03 / 0.09 / 0.31 and 0.09 / 0.31 / 1.1 |
| 4 stages | 4, 8, 8, 8 | 8 / 16 | 7,936 / 29,696 | 504 / 1,008 | 0.05 / 0.14 / 0.48 and 0.15 / 0.47 / 1.7 |
| 4 stages, no narrowing | 4, 16, 32, 64 | 8 / 16 | 27,648 / 102,912 | 2,088 / 4,176 | 0.18 / 0.50 / 1.7 and 0.53 / 1.7 / 6.0 |
| 2 stages | 20 (4 + 16), then 8 (4 + 4) | 8 / 16 | 7,168 / 26,624 | 504 / 1,008 | 0.05 / 0.13 / 0.44 and 0.13 / 0.43 / 1.6 |
| 2 stages | 20, then 16 (8 + 8) | 8 / 16 | 8,960 / 33,280 | 648 / 1,296 | 0.06 / 0.16 / 0.55 and 0.17 / 0.54 / 1.9 |
| 2 stages | 20, then 32 (16 + 16) | 8 / 16 | 12,544 / 46,592 | 936 / 1,872 | 0.08 / 0.22 / 0.77 and 0.24 / 0.76 / 2.7 |

The variable × variable products are 1,000-3,700 for both pipelines in every narrowed line, so they fit in DSPs
(8-30 %).

**Sequential latency per stage** (clocks; the non-network terms are those of the local tree study, local file:
`HARDWARE_ESTIMATE.md`, sections 9.2 and 9.4):

| term | first stage | each later stage |
|---|---|---|
| projection | 10-15 (from scratch) | 5-6 (linear update of the outer-tracker-only projection) |
| cluster fetch and window comparison | 3-4 | 3-4 |
| differences | 2 | 2 |
| packing into slots, unordered | 2-5 (4 slots); 5-7 (20 slots) | 1-4 |
| attention over the stage's slots + state update + conversion to track parameters | 18-30 | 18-30 |
| **stage total** | **35-56** (4 stages); **38-58** (2 stages) | **29-46** |

| arrangement | arithmetic | whole chain (estimated) |
|---|---|---|
| 2 stages | 3-6 in + 38-58 + 29-46 + 2-4 out | **72-114 clocks, 0.30-0.48 µs** |
| 4 barrel stages | 3-6 + 35-56 + 3 × (29-46) + 2-4 | **127-204 clocks, 0.53-0.85 µs** |
| for comparison: tree forms, 2 steps / 8 layers | local file, section 9.4 | 67-95 clocks / 180-275 clocks |
| for comparison: Kalman refit, 8 stages | local file, section 9.4 | 349-682 clocks, 1.45-2.8 µs |

- The network part of a stage (18-30 clocks) is longer than a forest (10-14) and shorter than the Kalman ranking
  plus update (28-63) (local file, section 9.2).
- A track that crosses discs needs disc stages as well. Whether barrel and disc layers can share stages by
  pseudorapidity is not established (local file, section 9.4, the "6 stages" remark).
- The state update is where precision is at risk: its error enters the next projection, as for the layer-by-layer
  trees (local file, section 9.6).

### 2.6 The part that is not the network (the same for all forms)

Receive and clock-domain crossing 3-6; projection 10-15; fetch 3-4; differences 2; unordered packing 5-7; output 2-4:
**25-38 clocks** (local file: `HARDWARE_ESTIMATE.md`, section 5.5, with packing in place of sorting). It also takes
about 50-150 thousand LUTs per processor (estimated: half of the sorted figure of 100-300 thousand, same section).

**The innermost layer forward does not fit its slots in any form:** at |η| ≥ 1.3 the outer-tracker-only window holds
52-73 clusters on average there, 119-257 at the 99 % point (local file, section 5), against 64 slots. This is the
strongest structural argument for the layer-sequenced form, whose innermost window is drawn from an updated track.

## 3. All tracks and clusters of an event or sector as context

**Conclusion.** Not within reach at these latencies, by five orders of magnitude for full attention and one to two
for the cheapest sensible reduction; and no published firmware is near these token counts below a microsecond.

**Tokens** (local file: `fisher-condensate/explained/hardware.md`, sections 2 and 4, measured there): 20.8 tracks per
sector per event on average, 208 at link capacity; 8,200 clusters per sector per event, of which about 420 lie in some
track's window.

**Scaling** (estimated; width 16, 4 heads, 2d + h = 36 variable × variable products per pair; one event per 108
clocks):

| variant | pairs per event | multipliers busy every clock | against one VU13P |
|---|---|---|---|
| self-attention over all tracks and clusters, worst case | (208 + 8,200)² = 7.1 × 10⁷ | 2.4 × 10⁷ | 1,900 devices of DSPs |
| the same at the mean track count | (21 + 8,200)² = 6.8 × 10⁷ | 2.3 × 10⁷ | the same: the clusters dominate |
| each track attends to all clusters of the sector | 208 × 8,200 = 1.7 × 10⁶ | 5.7 × 10⁵ | 46 devices of DSPs; 12-21 of LUTs |
| each track attends to its window only | 208 × 116 | this is form (b) | section 2.4 |
| tracks attend to each other only | 208² = 4.3 × 10⁴ | 14,400 | 1.2 devices of DSPs; 0.3-0.5 of LUTs |

- **A latency floor that no resources remove:** a calculation that uses all tracks of the event cannot start before
  the last track has arrived. The packet lasts 104 clocks (local file: `HARDWARE_ESTIMATE.md`, section 3), so the
  first track waits up to 0.43 µs before anything is computed.
- **Track-to-track attention alone** is the one variant of plausible size (0.3-0.5 of the LUTs for the pair products
  at width 16). It costs that 0.43 µs wait plus its own depth, and it gives each track the other tracks, not the
  other tracks' clusters.

**Published firmware by token or node count (looked up):**

| design | tokens or nodes | latency | new input every | source |
|---|---|---|---|---|
| jet taggers of section 1 | 128 | 77-147 ns | 1 clock | arXiv:2508.15468, arXiv:2611.00086 |
| hls4ml transformer | 100 | 3.5 µs | 210 clocks (1.4 µs) | arXiv:2409.05207, Table IV |
| tracking graph network, fully unrolled | 28 nodes, 56 edges | 295 ns | 1 clock, using 99.9 % of a VU9P's DSPs | arXiv:2112.02048, Table 1 |
| tracking graph network, looped | 448 nodes, 896 edges | 2.35 µs | 0.87 µs | same |
| the same, largest shown | 1,344 nodes, 2,688 edges | above 4 µs from about 896 nodes | – | same, sections 6.3 and 7.2 |
| tracking graph network, layer-wise parallel | 739 nodes, 1,252 edges | 2.07-3.17 µs | 0.31-0.48 µs | arXiv:2306.11330, Table I |
| calorimeter graph network with object condensation | 32 | 1.05-3.17 µs | 16 clocks at 127 MHz | arXiv:2602.15118, arXiv:2607.09347 |

Nothing published handles thousands of tokens, or 200 tracks with their clusters, in under a microsecond. The
tracking graph networks reach hundreds of nodes with a 528-parameter network, graph construction done outside the
firmware, and several microseconds.

## 4. Object condensation and graph networks for tracking

**Conclusion.** Object condensation answers "how many objects are there, and which hits belong to which?" In this
problem both are largely given. What survives is a per-cluster ownership score and a per-object property readout,
which is cross-attention from a known track (form (b)). The method would be the natural tool if the question became
finding tracks the outer tracker did not find, or sharing clusters among tracks.

### 4.1 What the method needs at inference

| step | what it is | source |
|---|---|---|
| per-hit outputs | a condensation score β between 0 and 1; coordinates in a learned clustering space; the object's properties as predicted from that hit | arXiv:2002.03605, section 2 |
| selection | keep hits with β above about 0.1; sort them by β; take the highest as an object; assign to it all hits within a distance t_d (0.7-0.8 used); accept the next only if it is at least t_d from every accepted one; repeat | same, section 3 |
| object properties | read from the accepted hit | same |
| stated cost of that step | "does not add any significant overhead" to the network | same, section 6 |
| the tracking pipeline, graph construction | k = 10 nearest neighbours in an 8-dimensional learned space (a 256-wide, 5-layer network per hit); about 468,000 edges per event | arXiv:2312.03823, section 3.1 |
| the tracking pipeline, network | 5 rounds of message passing, width 192, about 1.9 million parameters; output: 24 clustering coordinates and one condensation score per hit | same, section 3.2 |
| the tracking pipeline, final clustering | DBSCAN in the 24-dimensional space (radius 0.53, minimum 1 point) | same, section 3.3 |
| scope | pixel layers only, pileup 200, particles above 0.9 GeV; no trigger or firmware use stated; timing given only on a GPU | same, sections 2 and 4 |

The earlier pipeline paper (arXiv:2309.16754) compares object condensation with edge classification followed by
connected components (abstract only read).

### 4.2 What has been demonstrated in firmware

| design | size | resources | latency, throughput | graph construction / final step in firmware? | source |
|---|---|---|---|---|---|
| interaction network for tracking, fully unrolled | 28 nodes, 56 edges; 528 parameters; one round | VU9P at 200 MHz: 99.9 % of DSPs, 66 % of LUTs | 59 clocks, 295 ns; a new graph every clock | no / no: output is one score per edge | arXiv:2112.02048, Table 1, sections 6 and 8 |
| the same, looped | 448 nodes, 896 edges | 56.6 % of DSPs, 25 % of LUTs | 2.35 µs; a new graph every 0.87 µs | no / no | same |
| the same, sector graphs | truncated at 113 nodes and 196 edges per sector (16 sectors, 2 GeV), 5 % of graphs truncated | – | – | built in a preceding geometric step | same, section 3.1 |
| earlier hls4ml tracking network | 112 nodes, 148 edges per sector; shown for 28 nodes, 37 edges | Kintex UltraScale KU115; only in figures | 0.65-1 µs; a new graph every 8 clocks | not stated / no | arXiv:2012.01563, sections 3-4 |
| layer-wise parallel tracking network | 739 nodes, 1,252 edges | VU9P at 200 MHz; block RAM the limit; counts only in a figure | 2.07-3.17 µs; a new graph every 0.31-0.48 µs | not stated / no | arXiv:2306.11330, Table I |
| **calorimeter trigger with object condensation (Belle II), first version** | 32 inputs at most (truncated from 576 cells); two dynamic-graph blocks, 8 neighbours, 16-bit | XCVU190: all DSPs, 51 % of LUTs, 82 % of logic blocks | 3.168 µs; a new event every 16 clocks at 127 MHz | **yes / yes** | arXiv:2602.15118, sections 5.3, 6.1-6.3 |
| **the same, compressed** | one block, 8 bits per layer | LUTs and flip-flops about halved, DSPs unused | 1,053 ns: preprocessing 385, network 507, **condensation-point selection 130**, postprocessing 31 | **yes / yes** | arXiv:2607.09347, sections IV-V |
| the same network as reusable firmware blocks | 32 / 64 / 128 inputs | Versal VCK190, "most available resources"; 128 inputs at 16 bits failed to implement | under 10 µs; a new event every 16 / 32 / 128 clocks | **yes / yes** | arXiv:2507.05099, Table I |
| locally constrained graph building (Belle II drift chamber) | – | – | "constant time", meets that trigger's limits (no numbers in the abstract) | **yes** / – | arXiv:2307.07289, abstract only |

- **Does the inference-time clustering step have a firmware implementation? Yes, one family.** The Belle II
  calorimeter trigger selects condensation points in firmware: an all-pairs distance comparison builds isolation
  masks, and candidates are accepted in order of priority, a few per clock; it "uses relatively few resources" and
  takes 130 ns for 32 inputs (looked up: arXiv:2602.15118, section 6.1.2 and Algorithm 1; arXiv:2607.09347, section
  V-A). Its graph building is an all-pairs nearest-neighbour search with a sort, quadratic in the inputs.
- **For tracking: none found.** No firmware implementation of object condensation for tracking, and none of DBSCAN
  on a per-hit clustering space, turned up in two searches. That is an absence in what was searched, not a proof.
- **The gap in scale:** the firmware exists at 32 hits; the tracking pipeline works on events with several hundred
  thousand edges.

### 4.3 How it relates to the present problem

Here the objects are known beforehand: each outer-tracker track is one object, and it brings its own window of
clusters.

| part of object condensation | in the present problem |
|---|---|
| graph construction over all hits | **overhead**: the window lookup by track already says which clusters can belong to which track |
| message passing among hits | **partly doing work**: it would let clusters on different layers support each other. This is exactly what self-attention among a track's slots (form (a)) or the layer sequence (form (c)) provides, inside one window instead of over the event |
| condensation score per hit (which hit represents the object) | **overhead**: the representative exists, it is the track. No hit needs to be elected |
| clustering-space coordinates per hit | **reduces to one number per cluster and track**: "does this cluster belong to this track". The local networks already have it as the own-cluster score (local file: `networks.md`, section 2) |
| property readout at the condensation point | **doing work**, in another place: the readout is at the track (attention pooling, or the track state), not at a hit |
| the final selection step (sort by score, exclusion distance) | **overhead**: the number of objects and their seeds are given |
| a loss that pulls an object's hits together and pushes other objects' hits away | **could do work in training only**: as an extra training term for the own-cluster score. It costs nothing at inference. Whether it helps is a training question |

**Where it would be the natural tool:**
- **finding tracks that have no outer-tracker track** (for example below the outer tracker's momentum threshold, or
  starting beyond its acceptance): the number of objects is then unknown, and no window exists to start from. This is
  the problem object condensation was built for. Its cost is the event-wide graph, which section 3 shows is out of
  reach at these latencies with published firmware;
- **clusters shared between tracks:** per-track windows decide independently, so two tracks can claim the same
  cluster. A method with one representation per cluster, compared against several tracks, resolves that by
  construction. A much cheaper partial version exists: compare the own-cluster scores of the tracks whose windows
  contain the cluster.

## 5. One-page comparison

| form | what it must compute | scaling with slots N | latency class | resources against one VU13P, 2 pipelines | the main unknown that only training can answer |
|---|---|---|---|---|---|
| tree ranking + fixed-coefficient fit | a small scoring forest per slot; the best per layer; a linear step with stored coefficients | N (forests), then a comparator tree | 0.2-0.35 µs (estimated from the terms in the local file `HARDWARE_ESTIMATE.md`, sections 5-6) | 0.12-0.34 of the LUTs + about 320 DSPs (estimated; same) | whether a per-slot score without cross-layer information picks the right cluster often enough |
| one-block transformer over all slots | per slot 8d² fixed-weight; per pair of slots 2d + h variable products; softmax per slot | **N²** | published: 44-147 ns for 8-128 tokens, one device (looked up); here 0.25-0.42 µs if cut to 16 slots (estimated) | **10-50 devices** at 116 slots; 0.2-0.8 at 16 slots, width 8 (estimated) | whether cluster-to-cluster attention is what the earlier full-size network was missing; whether it survives 6-8-bit training without the attention path collapsing |
| cross-attention only | per slot 3d² fixed-weight and 2d + h variable products; one softmax | N | 0.19-0.35 µs (estimated); published relatives 77-147 ns at 128 tokens (looked up) | 0.2-0.5 at width 8; 0.5-5.8 at width 16 (estimated) | whether a single weighting by the track reaches the Kalman refit's resolution; the local 25-thousand-multiplication network of this type did not |
| layer-sequenced, 2 stages | per stage as cross-attention, then a state update and a new projection | Σ N_s, with later N_s small | 0.30-0.48 µs (estimated) | 0.05-0.5 at width 8-16 (estimated) | the precision of the first update (it sets the second window), and the slot count S of the second window |
| layer-sequenced, 4 barrel stages | the same, four times | Σ N_s | 0.53-0.85 µs (estimated) | 0.03-0.5 (estimated) | whether a learned update per layer matches a Kalman update; whether errors accumulate over the stages |
| all tracks and clusters as context | attention over 8,400 tokens per sector, or tracks × clusters | (tracks + clusters)², or tracks × clusters | at least 0.43 µs of waiting, then the network; published firmware: 2-3 µs at 450-740 nodes (looked up) | 46 to 1,900 devices (estimated) | whether event context improves a single track's parameters at all |
| object condensation | event-wide graph, message passing, per-hit score and coordinates, selection step | hits × neighbours, plus hits² for graph building in the one published firmware | published: 1.05-3.17 µs for 32 hits (looked up) | all DSPs and half the LUTs of an XCVU190 for 32 hits (looked up) | not the present problem; for tracks without an outer-tracker track: whether pixel clusters alone support it at trigger level |

Kalman refit for reference: 1.45-2.8 µs, about 1,900 DSPs (15 %), few LUTs (local file: `HARDWARE_ESTIMATE.md`,
section 9).

## 6. What could not be verified

- **arXiv:2510.24784 (sub-microsecond transformers):** the clock, the width, the number of blocks, the projection
  dimension, the softmax implementation, and whether the numbers are after place and route were not found in the HTML
  text; the PDF could not be converted to text here. Only its Table 1 and section 2-3 statements are used.
- **arXiv:2611.00086:** whether it accepts a new input every clock is not stated; its LUT figures are used as if it
  did.
- **arXiv:2402.01047 and arXiv:2409.05207:** LUT, DSP, flip-flop and block RAM counts are only in figures; none
  quoted. The number of heads in the journal version is not stated.
- **arXiv:2510.23641, arXiv:2601.17215:** no firmware numbers found; the first from a search summary and its
  abstract, the second from its abstract only. **arXiv:2605.21789:** the first 100,000 characters read; no synthesis.
- **A transformer for Level-1 anomaly detection with firmware numbers:** not found. The CERN openlab project is known
  from a search summary only.
- **Belle II trigger papers:** absolute LUT, DSP and flip-flop counts are only in figures. Three end-to-end latencies
  are published (3,168 ns, 1,846 ns, 1,053 ns) for different versions; the 1,846 ns one (arXiv:2607.03153) is not
  used above. arXiv:2605.10612 (the same network on a Versal device with AI Engine tiles: 7.15 µs, 2.94 million
  events per second) is from its abstract only.
- **arXiv:2002.03605:** the clustering-space dimension used for its particle-flow example is not stated in the text
  read. **arXiv:2309.16754, arXiv:2307.07289:** abstracts only.
- **Object condensation for tracking in firmware:** not found in two searches. A 2024 Scientific Reports paper on a
  graph-computing track trigger (40 MHz, 250 ns) appeared in a search summary and was not opened; whether it relates
  is unknown.
- **Every estimate in section 2** rests on the three cost cases, which differ 16-fold for fixed-weight
  multiplications. Which case a network trained on this problem lands in is not knowable at a desk. Lookup tables for
  the softmax and routing of 116 × 4 inputs are not costed.
- **Nothing here says any form reaches the Kalman refit's resolution.** The one trained network of form (a) at width
  64 did not (local file: `networks.md`).

## Sources

**Opened (through the page reader), with what was read:**
- arXiv:2402.01047, "Ultra Fast Transformers on FPGAs for Particle Physics Experiments" (sections 2-5), at
  https://ar5iv.labs.arxiv.org/html/2402.01047.
- arXiv:2409.05207, "Low Latency Transformer Inference on FPGAs for Physics Applications with hls4ml" (Tables I-IV,
  softmax and layer-normalisation sections), at https://arxiv.org/html/2409.05207.
- arXiv:2510.24784, "Sub-microsecond Transformers for Jet Tagging on FPGAs" (sections 2-3, Table 1), at
  https://arxiv.org/html/2510.24784v1.
- arXiv:2611.00086, "SCRAMJet: An Ultra Low Latency JetClass-Scale Transformer for the HL-LHC Level-1 Trigger"
  (sections 2-5, Tables 1-2), at https://arxiv.org/html/2611.00086.
- arXiv:2508.15468, "JEDI-linear: Fast and Efficient Graph Neural Networks for Jet Tagging on FPGAs" (Tables I-II), at
  https://arxiv.org/html/2508.15468.
- arXiv:2209.14065, "LL-GNN: Low Latency Graph Neural Networks on FPGAs for High Energy Physics" (Tables 1-2; first
  100,000 characters), at https://arxiv.org/html/2209.14065v5.
- arXiv:2405.00645, high-granularity quantization (sections 3.3 and 5.2; first 100,000 characters), at
  https://arxiv.org/html/2405.00645.
- arXiv:2605.21789, "Patch Hierarchical Attention Transformer for Efficient Particle Jet Tagging" (Tables 2-3,
  conclusion; first 100,000 characters), at https://arxiv.org/html/2605.21789.
- hls4ml documentation, version 1.3.0, "Status and Features": https://fastmachinelearning.org/hls4ml/intro/status.html.
- arXiv:2002.03605, J. Kieseler, object condensation (sections 2-6), at https://ar5iv.labs.arxiv.org/html/2002.03605.
- arXiv:2312.03823, "High Pileup Particle Tracking with Object Condensation" (sections 2-4), at
  https://arxiv.org/html/2312.03823.
- arXiv:2112.02048, "Graph Neural Networks for Charged Particle Tracking on FPGAs" (sections 3-8, Table 1), at
  https://ar5iv.labs.arxiv.org/html/2112.02048.
- arXiv:2012.01563, "Accelerated Charged Particle Tracking with Graph Neural Networks on FPGAs" (sections 2-5), at
  https://ar5iv.labs.arxiv.org/html/2012.01563.
- arXiv:2306.11330, "Low Latency Edge Classification GNN for Particle Trajectory Tracking on FPGAs" (sections II-V,
  Tables I, III), at https://ar5iv.labs.arxiv.org/html/2306.11330.
- arXiv:2602.15118, "Real-time graph neural networks on FPGAs for the Belle II electromagnetic calorimeter" (sections
  5.3-6.4; characters 0-200,000), at https://arxiv.org/html/2602.15118.
- arXiv:2607.09347, "Commissioning and Low Latency Operation of the Graph Neural Network Electromagnetic Calorimeter
  Trigger at the Belle II Experiment" (sections II-V), at https://arxiv.org/html/2607.09347.
- arXiv:2507.05099, "Real-Time Graph-based Point Cloud Networks on FPGAs via Stall-Free Deep Pipelining" (sections
  II-V, Table I), at https://arxiv.org/html/2507.05099v1.
- arXiv:2607.03153, "RTL Fault Injection of a Deployed Graph Neural Network Trigger for Belle II" (section III-A), at
  https://arxiv.org/html/2607.03153.

**Abstract only:** arXiv:2601.17215, arXiv:2309.16754, arXiv:2307.07289, arXiv:2605.10612.

**Search summary only:** arXiv:2510.23641; the CERN openlab project page
(https://openlab.cern/anomaly-detection-for-ultra-low-latency-event-selection-at-the-lhc-cms-experiment/); the 2024
Scientific Reports graph-computing track trigger (https://dx.doi.org/10.1038/s41598-024-60319-9).

**Local files read:**
- `/Users/nmangane/smartpixels/doc-archive/fisher-condensate/explained/networks.md`
- `/Users/nmangane/smartpixels/doc-archive/fisher-condensate/explained/hardware.md` (its remark on newer device
  generations not used)
- `/Users/nmangane/smartpixels/doc-archive/br-gbl/HARDWARE_ESTIMATE.md`
