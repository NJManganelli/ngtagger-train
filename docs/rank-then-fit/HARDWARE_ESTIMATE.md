# Regressing track parameters directly with boosted decision trees: FPGA resources and latency

2026-11-21, 21:15 CST (clock read with `date`). Desk study: nothing trained, no code changed, nothing built.

**Labels on every number:**
- **[L]** looked up (source and place given, list at the end);
- **[F]** read from a local file (path given);
- **[E]** estimated (arithmetic given).

Clocks are **240 MHz (4.17 ns)** unless stated. "Processor" means one SmartPixels processing device serving one phi
nonant in one of the 18 time slices, fed by 2 links. "Pipeline" means one copy of the per-track logic that accepts one
new track every clock.

## Answer first

1. **A standard boosted-decision-tree (BDT) firmware accepts one new track every clock, and one copy per link is
   exactly what the arrival pattern needs.**
   - conifer (both its HLS and VHDL forms), fwXmachina and TreeLUT are all fully unrolled with an initiation interval
     of 1 clock [L].
   - 96-bit track words: 2 tracks per 3 link words at 360 MHz is exactly 1 track per 240 MHz clock while the packet
     lasts: 104 tracks in 104 clocks, then 4 idle clocks per 450 ns [E from L].
   - 128-bit track words (with covariance): 0.75 tracks per 240 MHz clock while the packet lasts; **78 tracks per link
     per 450 ns instead of 104** [E from L].
   - Either way: **2 pipelines per processor, one per link.** Two links cannot share one pipeline (1.93 or 1.44
     tracks per clock), and the unrolled implementations have no reuse setting that would make a half-rate pipeline
     cheaper.
2. **The BDT is fast: 12-23 clocks (50-96 ns)** for 100-2000 trees of depth 3-10 [E from L]. Its latency does not
   depend on the number of inputs [L].
3. **What fits one VU13P, with half of its LUTs given to the trees** (2 pipelines; per regressed output and link):

   | depth | high-cost case: trees per output for 2 / 5 / 7 outputs | low-cost case: 2 / 5 / 7 outputs |
   |---|---|---|
   | 3 | 2,250 / 900 / 640 | 6,750 / 2,700 / 1,930 |
   | 4 | 1,125 / 450 / 320 | 4,900 / 1,960 / 1,400 |
   | 6 | 280 / 110 / 80 | 1,860 / 740 / 530 |
   | 8 | 70 / 28 / 20 | 530 / 210 / 150 |
   | 10 | 17 / 7 / 5 | 138 / 55 / 39 |

   - High-cost case: 12 LUTs per tree node (conifer VHDL, 18 bits, measured) [L].
   - Low-cost case: about 1.5 LUTs per node plus 20 per tree (the fwXmachina level, with sparse trees and thresholds
     on a grid) [E from L].
   - The two cases differ by a factor 3-8. Which one applies to trees trained on this problem is not known at a desk.
4. **The part that is not the BDT costs more latency than the BDT, and its slot filling is the dominant term.**
   - One-step form: about 35-50 clocks before the trees (projection 10-15, cluster fetch 3-4, differences 2, sorting
     32 slots 15), up to 60 if 64-128 candidates are sorted down to 32 [E].
   - **Whole one-step chain: about 48-66 clocks (0.20-0.28 µs)**, 79 at most (0.33 µs) [E]. That is inside the
     1 µs ideal.
   - For comparison: the track finder's Kalman filter takes 894 ns at 360 MHz for 7 layers [L]; the earlier local
     estimate of the SmartPixels refit is 600-900 clocks (2.5-3.8 µs) [F].
5. **The open question is precision, not speed.** A sum of leaf constants reproduces a linear dependence only as a
   staircase.
   - Regressing d0 to about 10 µm of staircase error from residuals spanning ±2 to ±5 mm needs about 300-700
     thresholds per dominant input [E]: several hundred to a few thousand depth-3 trees per output.
   - A fixed-coefficient linear step does the same with about 160 multiplications and 10-40 clocks [E, L].
   - Unsorted slots make it much worse: trees split on one input at a time and are not permutation invariant.
6. **The 32-slot IL1 assumption holds only centrally.** In the 98 % window, IL1 holds 6-10 clusters on average at
   |η| ≤ 0.9 but 52-73 at |η| ≥ 1.3 [F]. Forward IL1 needs a selection before the slots, a narrower window, or more
   slots.
7. **The four forms compared (section 9):**

   | form | sequential stages | latency [E] | main resource [E] |
   |---|---|---|---|
   | one-step (all surfaces from the OT-only window) | 1 | 48-66 clocks, 0.20-0.28 µs | trees (LUTs) + 100-300k LUTs of slot filling |
   | two-step (outer two layers, then inner two) | 2 | 67-95 clocks, 0.28-0.40 µs | 5 more regressed outputs in step 1; slot filling 5 times smaller |
   | layer-by-layer BDT | 8 (6 if barrel and disc share stages) | 180-275 clocks, 0.75-1.15 µs (138-211, 0.58-0.88 µs) | 40 forests per pipeline: 0.26-1.5M LUTs per processor |
   | Kalman refit | 8 (6) | 349-682 clocks, 1.45-2.8 µs (263-514, 1.1-2.1 µs) | about 1,900 DSPs per processor (15 %), few LUTs |

   - **The physicist's expectation on the layer-by-layer BDT form is confirmed in structure and only partly in
     numbers.** It has the same sequential depth, the same projections and the same fetches as the Kalman filter, plus
     slot filling. It replaces only the candidate ranking and the state update.
   - That replaced part is 11-20 clocks per stage instead of 28-63 [E], with no DSP arithmetic and no division. The
     price is 40 forests and no covariance.
   - Whether its precision per update matches the Kalman filter's cannot be settled at a desk (experiment 6 in
     section 10).

## 1. Reference device

**The unit is one AMD Virtex UltraScale+ VU13P** [L: AMD DS890 v4.10 (21 May 2026), Table 15 "Virtex UltraScale+ FPGA
Feature Summary", VU13P column; the PDF was opened and its text extracted locally]:

| resource | VU13P |
|---|---|
| CLB LUTs | 1,728,000 |
| CLB flip-flops | 3,456,000 |
| DSP slices | 12,288 |
| block RAM | 2,688 blocks of 36 Kb, 94.5 Mb |
| UltraRAM | 1,280 blocks, 360.0 Mb |
| distributed RAM, maximum | 48.3 Mb |
| GTY transceivers | 128 |
| system logic cells | 3,780,000 |

- The track-finding processor hosts up to two VU13P [L: Schuh, slide 7].
- Newer and larger devices are expected by the time such a system is built; every result below scales with the LUT
  count.

**Fractions used below:** 25 % = 432k LUTs, 50 % = 864k, 100 % = 1,728k. I take **50 % as the most the trees should
get** [E]. The rest holds:
- the link and framework infrastructure (size not looked up; unsure);
- the cluster store and window lookup;
- the projection arithmetic;
- the slot filling (100-300k LUTs in the one-step form, section 6).

Designs above about 70 % LUT use are usually hard to route at 240 MHz (general experience, not a looked-up number).

## 2. How BDTs are implemented in firmware, and how they pipeline

**Conclusion.** Every published low-latency implementation is fully unrolled: all comparisons of all trees exist as
logic, the leaf values are summed in an adder tree, and a new input enters every clock.
- Resources grow linearly with the number of trees and as 2^depth.
- Latency grows by one clock per depth level and with log2 of the number of trees.
- The number of inputs affects neither [L].

### 2.1 The implementations

| implementation | example | resources | latency | new input every clock? | source |
|---|---|---|---|---|---|
| conifer, VHDL | 100 estimators × 5 classes = 500 trees, depth 4, 16 inputs, 18 bits, VU9P, 200 MHz | 96,148 LUTs, 42,802 flip-flops, 0 DSP, 0 block RAM | 12 clocks, 60 ns | yes ("fully pipelined", initiation interval 1) | [L] arXiv:2002.02534 §2, §3.1, §3.3, Table 1 |
| conifer, VHDL, fitted model | n_e estimators (5 trees each), depth d, 18 bits | LUTs = 22·n_e + 53·n_e·2^d | +1 clock per depth level; logarithmic in n_e | yes | [L] same, §3.3-3.4 |
| conifer, clock scan | same benchmark | – | 6 clocks at 100 MHz to 29 at 500 MHz; 52 ns (250 MHz) to 62.2 ns (450 MHz) | yes | [L] same, §3.5 |
| conifer, HLS | 20 trees, depth 5 (Vitis HLS schedule) | "identical resources to the VHDL" within limits | 7 clocks; "latency within 10-100 ns is achievable" | yes (initiation interval 1) | [L] Summers, FPGA Developers' Forum 2024, slides 13-16 |
| conifer, HLS limits | – | LUTs rise sharply above about 150 estimators; latency and synthesis time jump at depth 6; 21 hours of synthesis for 200 estimators, 27 hours at depth 10 | – | – | [L] arXiv:2002.02534 §3.3 |
| conifer, forest processing unit | memory-based: nodes in block RAM, "tree engines" walk the trees | example: 8 engines × 512 nodes hold 128 trees of depth 4 in 8 block RAMs | 3 clocks per node visited; an engine walks its trees one after another; latency depends on the data | **no** | [L] conifer documentation, "Forest Processing Unit"; Summers 2024, slides 17-23 |
| fwXmachina, classification (flattened trees, lookup per cell) | 100 trees, depth 4, 4 inputs, 8 bits, VU9P, 320 MHz | 717 LUTs, 147 flip-flops, 5.5 block RAM, 2 DSP (after implementation) | 3 clocks, 9.4 ns | yes (interval 1) | [L] arXiv:2104.03408 §5.1, Table 1 |
| fwXmachina, regression (parallel decision paths) | 40 trees, depth 5, 8 inputs × 16 bits, 16-bit output, VU9P, 320 MHz | 1,675 LUTs, 1,460 flip-flops, 0 DSP, 0 block RAM | 6 clocks, 18.75 ns | yes | [L] arXiv:2207.05602 §5, Table 3 |
| the same, deeper | 40 trees depth 6 / 20 trees depth 7 / 10 trees depth 8 | 4,566 / 4,568 / 2,556 LUTs; 0 / 4.5 / 5 block RAM | 9 / 15 / 21 clocks (28-66 ns) | yes | [L] same |
| fwXmachina, deep regression trees | 20 trees, depth 10, 8 inputs × 16 bits, VU9P | "O(0.1 %)" of the device, no DSP, no block RAM | below 10 ns | not read (abstract only) | [L] arXiv:2409.20506, abstract |
| fwXmachina, tree autoencoder | 30 trees, depth 6, 8 inputs × 8 bits / 30 trees, depth 4, 56 inputs; VU9P, 200 MHz | 63k LUTs, 15k flip-flops, 8 DSP / 109k LUTs, 15k flip-flops, 56 DSP | 6 clocks, 30 ns | yes | [L] arXiv:2304.03836, Table 1 |
| TreeLUT (classification, few-bit inputs and leaves) | 300 trees, depth 5, 4-bit inputs, 3-bit leaves, VU9P | 4,478 LUTs, 597 flip-flops, no DSP, no block RAM | 2.5 ns at 791 MHz | yes (initiation interval 1) | [L] arXiv:2501.01511, Tables 2 and 5 |
| CMS track-quality BDT (track finder) | 60 trees, depth 3, conifer | below 0.3 % of a VU13P, i.e. below 5,200 LUTs [E] | 13 clocks (clock not stated) | – | [L] Brown, Fast ML for Science 2023, slides 3-6 |
| CMS electron identification BDT (correlator) | conifer | 3.1 % of the LUTs of a VU13P (54k [E]) | below 100 ns (below 50 ns in another talk) | – | [L] Brown 2023, slides 11-14; Summers 2024, slide 3 |
| CMS vertex finding and association | a neural network (hls4ml), **not a BDT** | below 30 % of a VU13P | below 100 ns | – | [L] Brown 2023, slides 7-10 |
| ATLAS calorimeter-trigger tau BDT | conifer | no numbers found | – | – | [L] Summers 2024, slide 3 (mention only) |

- hls4ml itself converts neural networks. The BDT work of that community is conifer; TreeLUT and its follow-up FQTree
  (arXiv:2608.12140, seen only in a search summary, not read) come from the LUT-network community.
- **Not found:** a tau BDT or a vertex-association BDT in CMS Level-1 with published firmware numbers. The published
  vertex association is a neural network.

### 2.2 Per-node costs

| basis | arithmetic | LUTs per tree node |
|---|---|---|
| conifer VHDL benchmark, 18 bits | 96,148 LUTs / 7,500 thresholds | 12.8 [E from L] |
| conifer fit, per tree, 18 bits | (22 + 53·2^d) / 5 trees per estimator = 4.4 + 10.6·2^d | about 11 [E from L] |
| CMS track-quality BDT | below 5,200 LUTs / (60 trees × 7 nodes) | below 12.3 [E from L] |
| fwXmachina regression, 16 bits, depth 5 / 6 / 8 | 1,675 / (40 × 31); 4,566 / (40 × 63); 2,556 / (10 × 255) | 1.4 / 1.8 / 1.0, per node of a full tree [E from L] |
| TreeLUT, 4-bit inputs, 3-bit leaves | 4,478 / (300 × 31) | 0.5 [E from L] |

- The conifer fit counts estimators of 5 trees each (5-class benchmark) [L: §3.3]. Dividing by 5 is my reading; it
  reproduces Table 1 to 10 % (87k against 96k).
- **Why the spread of about 10** [E; my reasoning, not stated in the sources]:
  - a 16-bit comparison against an arbitrary constant needs about 4-8 LUTs on its own, so 1-2 LUTs per node is only
    possible when most nodes of the full tree do not exist or share comparators;
  - the fwXmachina trees are sparse (10-25 % of the 2^D paths populated at depth 10 [L: arXiv:2207.05602 §3.1]) and
    trained with thresholds on a grid, so identical comparisons are shared;
  - TreeLUT shares every identical comparison across trees by construction and uses 4-bit inputs [L].
- **Bit width:** conifer LUTs rise roughly linearly with the width [L: arXiv:2002.02534 §3.5]. At 12 bits the
  high-cost figure would be about 8 LUTs per node, at 16 bits about 11 [E].

**The two cost cases used below [E]:**
- high-cost: 12·2^d LUTs per tree (conifer-like, 16-18 bit inputs, full trees, leaf selection and adders included);
- low-cost: 1.5·2^d + 20 LUTs per tree (fwXmachina-like sparse trees; the 20 is one adder of the summing tree).

**Latency model [E from L]:** clocks = depth + ⌈log2(trees)⌉ + 2.
- Check: conifer, depth 4, 100 trees per class: 4 + 7 + 1 = 12 [L]; CMS track quality, depth 3, 60 trees: 13 quoted
  against 11 from the model.
- HLS and fwXmachina results are shorter (6-7 clocks at depth 5).

### 2.3 The questions asked

- **Does a standard fully unrolled BDT accept one new track per clock?** Yes [L: conifer §3.1; fwXmachina "interval 1
  tick"; TreeLUT].
- **One track every R clocks: is there a saving?** No, in these implementations.
  - conifer's unrolled forms have no reuse setting; at one track every R clocks the same logic idles.
  - A saving needs a different architecture: memory-based traversal (the forest processing unit). There, a node costs
    3 clocks and trees on one engine are walked one after another [L].
  - Example [E]: 128 trees of depth 4 on 8 engines is 16 trees × 4 nodes × 3 clocks = 192 clocks per track per
    engine set. At one track per clock that needs 192 copies, so nothing is saved, and the latency is 16 times the
    unrolled 12 clocks.
  - With the arrival pattern of section 3, R is 1 anyway.
- **Does the number of inputs change resources or latency?** Not in the BDT itself [L: arXiv:2002.02534 §3.3-3.4;
  arXiv:2207.05602 §3.1]. Two cautions:
  - the fwXmachina autoencoder with 56 inputs used more LUTs and DSPs than with 8 (different depth too) [L], so in
    that architecture the input count is not entirely free;
  - 600-850 inputs of 16 bits are a 10-14 kbit bus per track to be routed to every comparator. No source covers that
    many inputs; routing is unsure.
  - A memory-based traversal would pay for inputs directly: each node needs a multiplexer over all inputs.
- **Regression against classification [E]:**
  - classification can use 2-5-bit leaves (TreeLUT) and ends in one comparison;
  - regression needs leaf values a few bits finer than the output, since the rounding errors of T leaves add:
    q·√(T/12), i.e. 9 output steps for T = 1000 leaves rounded to the output's own step. So about 4 extra bits,
    16-18-bit leaves, and adders 18-28 bits wide;
  - the adder tree is then about 20 LUTs and 20 flip-flops per tree, a quarter of a depth-3 tree in the high-cost case;
  - each regressed output needs its own forest, so cost is linear in the number of outputs. Trees with vector leaves
    (one structure, several outputs) exist in training libraries; whether conifer supports them I did not check.
- **Very deep trees (depth 6-10):** a full tree has 2^depth − 1 nodes, so each level doubles the cost; conifer's HLS
  form degrades at depth 6 [L]. Published alternatives:
  - parallel decision paths with sparse trees (fwXmachina: depth 10, 20 trees in O(0.1 %) of a VU9P) [L];
  - memory-based traversal (forest processing unit), slow as above [L];
  - evaluating the whole BDT in advance into one large memory addressed by a few compressed inputs, as the CMS endcap
    muon track finder does for its transverse-momentum assignment (from memory, not re-fetched; not usable with
    hundreds of inputs).

## 3. Arrival pattern on the links

**Conclusion.** One pipeline per link, running at 240 MHz and taking one track per clock, is exactly matched to the
96-bit format while the packet lasts and has 25 % slack with the 128-bit format. Two pipelines per processor at worst
case, no more, no fewer.

**Looked up:**

| fact | value | source |
|---|---|---|
| link words | 64 bits | [L] EMP framework guide, "Backend links" |
| 25 Gb/s links | 9 words per bunch crossing, payload clock 360 MHz | [L] same |
| 16 Gb/s links | 6 words per bunch crossing, payload clock 240 MHz | [L] same |
| packets | contiguous data words; a check word in a filler word after each packet; idle words in the gaps; with time multiplexing, one packet holds one collision | [L] same |
| 18-fold time multiplexing at 25 Gb/s, example | 18 × 9 − 6 = 156 words per packet (gap of 6) | [L] same, worked example |
| track links into the Global Track Trigger (CMSSW) | 9 frames per bunch crossing, input gap 6, track time multiplexing 18, 18 track channels; code comment "nTracks * (3/2)" | [L] cms-sw/cmssw `L1Trigger/DemonstratorTools/interface/GTTInterface.h` |
| track finder processing | 240 MHz, time multiplexing 18, "108 clock cycles" per event | [L] arXiv:2110.02826 §3 |
| track finder output | "3×2 links @25 gbps downstream" per processor | [L] Schuh, slide 7 |
| line encoding (64b/66b) | not stated on the pages read | – |

**Agreement with the physicist's facts** (360 MHz arrival; 2 tracks of 96 bits across 3 link words; firmware at
240 MHz with clock-domain crossings):
- the 360 MHz payload clock, the 64-bit words and the 3/2 packing are all confirmed [L];
- 156 words × 64 bits / 96 bits = **104 tracks**, exactly the quoted capacity [E from L];
- one difference, not a contradiction: one talk says "3×2 links" out of a track-finding processor [L], against 2 links
  per processor here. I did not resolve what the factor 3 is.

**The two formats over one 450 ns period** (162 link clocks at 360 MHz, 108 processing clocks at 240 MHz) [E from L]:

| | 96-bit track word | 128-bit track word (with covariance) |
|---|---|---|
| packing | 2 tracks per 3 link words | 1 track per 2 link words |
| track rate while the packet lasts | 360 MHz × 2/3 = 240 M tracks per second | 360 MHz / 2 = 180 M tracks per second |
| the same per 240 MHz clock | **1.00** | **0.75** |
| tracks per link per period (156-word packet) | 156 × 2/3 = **104** | 156 / 2 = **78** |
| processing clocks holding tracks / idle | 104 / 4 | 104 (78 used) / 4 |
| mean tracks per 240 MHz clock over the period | 104 / 108 = 0.963 | 78 / 108 = 0.722 |
| slack of a one-track-per-clock pipeline | none in the packet; 4 clocks (3.7 %) per period | 25 % in the packet; 30 clocks (28 %) per period |
| two links together | 1.93 per clock | 1.44 per clock |
| pipelines needed | 1 per link, 2 per processor | 1 per link, 2 per processor |

- **Consequence to flag (not a recommendation):** with 128-bit words one link carries 78 tracks per period, 26 fewer
  than the 104 of the 96-bit format; 2 links carry 156 instead of 208. Keeping 208 tracks per processor would need
  208 × 2 = 416 words against 312 available on two links, i.e. a third link (3 × 78 = 234).
- With no gap at all the limits would be 108 and 81 tracks [E].
- **The clock-domain crossing** (360 → 240 MHz, unpacking 3 words into 2 tracks) needs only a shallow buffer for the
  96-bit format, because the two rates are equal while the packet lasts. Its latency is a few clocks; I have no
  looked-up number (3-6 clocks assumed below, unsure).
- **Bracketing cases if the links were different:**
  - on 16 Gb/s links (240 MHz payload, 108 words per period, 102 with the same gap), a link would carry 68 tracks of
    96 bits or 51 of 128 bits, 0.63 or 0.47 per clock [E];
  - if the trees ran at 360 MHz instead, the 96-bit format would need 0.67 of a pipeline per link.

  In every case one pipeline per link suffices and one for both links does not.

## 4. Size of BDT that fits

**Conclusion.** In the high-cost case, half a VU13P holds a few hundred depth-4 trees per output for 5-7 outputs, or
about a thousand for 2 outputs; depth 8 and above is out of reach except for a few tens of trees. In the low-cost
case every budget is 3-8 times larger. Latency is 12-23 clocks throughout.

**Assumptions [E]:**
- 2 pipelines per processor, each with one forest per regressed output;
- LUTs = 2 × outputs × trees × (LUTs per tree), with the two cost cases of section 2.2;
- inputs 16 bits (12 bits would cut the high-cost case by about a quarter), leaves 16-18 bits;
- latency = depth + ⌈log2(trees)⌉ + 2 clocks;
- marks: the share of one VU13P's 1,728,000 LUTs that the trees alone take: ≤25%, ≤50%, ≤100%, or "over".

**LUTs per tree and the total number of trees one VU13P holds** (all outputs and both pipelines together) [E]:

| depth | high-cost LUTs per tree | trees in 25 % / 50 % / 100 % | low-cost LUTs per tree | trees in 25 % / 50 % / 100 % |
|---|---|---|---|---|
| 3 | 96 | 4,500 / 9,000 / 18,000 | 32 | 13,500 / 27,000 / 54,000 |
| 4 | 192 | 2,250 / 4,500 / 9,000 | 44 | 9,800 / 19,600 / 39,300 |
| 5 | 384 | 1,125 / 2,250 / 4,500 | 68 | 6,350 / 12,700 / 25,400 |
| 6 | 768 | 562 / 1,125 / 2,250 | 116 | 3,720 / 7,450 / 14,900 |
| 7 | 1,536 | 281 / 562 / 1,125 | 212 | 2,040 / 4,075 / 8,150 |
| 8 | 3,072 | 140 / 281 / 562 | 404 | 1,070 / 2,140 / 4,280 |
| 9 | 6,144 | 70 / 140 / 281 | 788 | 548 / 1,096 / 2,192 |
| 10 | 12,288 | 35 / 70 / 140 | 1,556 | 277 / 555 / 1,110 |

Divide by 2 × the number of outputs for trees per output per pipeline (the table in "Answer first").

**LUTs for 2, 5 and 7 regressed outputs** [E]:

| depth | trees per output | BDT latency [clocks / ns] | high-cost, 2 outputs | high-cost, 5 | high-cost, 7 | low-cost, 2 outputs | low-cost, 5 | low-cost, 7 |
|---|---|---|---|---|---|---|---|---|
| 3 | 100 | 12 / 50 | 38k ≤25% | 96k ≤25% | 134k ≤25% | 13k ≤25% | 32k ≤25% | 45k ≤25% |
| 3 | 200 | 13 / 54 | 77k ≤25% | 192k ≤25% | 269k ≤25% | 26k ≤25% | 64k ≤25% | 90k ≤25% |
| 3 | 500 | 14 / 58 | 192k ≤25% | 480k ≤50% | 672k ≤50% | 64k ≤25% | 160k ≤25% | 224k ≤25% |
| 3 | 1000 | 15 / 62 | 384k ≤25% | 960k ≤100% | 1.3M ≤100% | 128k ≤25% | 320k ≤25% | 448k ≤50% |
| 3 | 2000 | 16 / 67 | 768k ≤50% | 1.9M over | 2.7M over | 256k ≤25% | 640k ≤50% | 896k ≤100% |
| 4 | 100 | 13 / 54 | 77k ≤25% | 192k ≤25% | 269k ≤25% | 18k ≤25% | 44k ≤25% | 62k ≤25% |
| 4 | 200 | 14 / 58 | 154k ≤25% | 384k ≤25% | 538k ≤50% | 35k ≤25% | 88k ≤25% | 123k ≤25% |
| 4 | 500 | 15 / 62 | 384k ≤25% | 960k ≤100% | 1.3M ≤100% | 88k ≤25% | 220k ≤25% | 308k ≤25% |
| 4 | 1000 | 16 / 67 | 768k ≤50% | 1.9M over | 2.7M over | 176k ≤25% | 440k ≤50% | 616k ≤50% |
| 4 | 2000 | 17 / 71 | 1.5M ≤100% | 3.8M over | 5.4M over | 352k ≤25% | 880k ≤100% | 1.2M ≤100% |
| 5 | 100 | 14 / 58 | 154k ≤25% | 384k ≤25% | 538k ≤50% | 27k ≤25% | 68k ≤25% | 95k ≤25% |
| 5 | 200 | 15 / 62 | 307k ≤25% | 768k ≤50% | 1.1M ≤100% | 54k ≤25% | 136k ≤25% | 190k ≤25% |
| 5 | 500 | 16 / 67 | 768k ≤50% | 1.9M over | 2.7M over | 136k ≤25% | 340k ≤25% | 476k ≤50% |
| 5 | 1000 | 17 / 71 | 1.5M ≤100% | 3.8M over | 5.4M over | 272k ≤25% | 680k ≤50% | 952k ≤100% |
| 5 | 2000 | 18 / 75 | 3.1M over | 7.7M over | 10.8M over | 544k ≤50% | 1.4M ≤100% | 1.9M over |
| 6 | 100 | 15 / 62 | 307k ≤25% | 768k ≤50% | 1.1M ≤100% | 46k ≤25% | 116k ≤25% | 162k ≤25% |
| 6 | 200 | 16 / 67 | 614k ≤50% | 1.5M ≤100% | 2.2M over | 93k ≤25% | 232k ≤25% | 325k ≤25% |
| 6 | 500 | 17 / 71 | 1.5M ≤100% | 3.8M over | 5.4M over | 232k ≤25% | 580k ≤50% | 812k ≤50% |
| 6 | 1000 | 18 / 75 | 3.1M over | 7.7M over | 10.8M over | 464k ≤50% | 1.2M ≤100% | 1.6M ≤100% |
| 6 | 2000 | 19 / 79 | 6.1M over | 15.4M over | 21.5M over | 928k ≤100% | 2.3M over | 3.2M over |
| 7 | 100 | 16 / 67 | 614k ≤50% | 1.5M ≤100% | 2.2M over | 85k ≤25% | 212k ≤25% | 297k ≤25% |
| 7 | 200 | 17 / 71 | 1.2M ≤100% | 3.1M over | 4.3M over | 170k ≤25% | 424k ≤25% | 594k ≤50% |
| 7 | 500 | 18 / 75 | 3.1M over | 7.7M over | 10.8M over | 424k ≤25% | 1.1M ≤100% | 1.5M ≤100% |
| 7 | 1000 | 19 / 79 | 6.1M over | 15.4M over | 21.5M over | 848k ≤50% | 2.1M over | 3.0M over |
| 7 | 2000 | 20 / 83 | 12.3M over | 30.7M over | 43.0M over | 1.7M ≤100% | 4.2M over | 5.9M over |
| 8 | 100 | 17 / 71 | 1.2M ≤100% | 3.1M over | 4.3M over | 162k ≤25% | 404k ≤25% | 566k ≤50% |
| 8 | 200 | 18 / 75 | 2.5M over | 6.1M over | 8.6M over | 323k ≤25% | 808k ≤50% | 1.1M ≤100% |
| 8 | 500 | 19 / 79 | 6.1M over | 15.4M over | 21.5M over | 808k ≤50% | 2.0M over | 2.8M over |
| 8 | 1000 | 20 / 83 | 12.3M over | 30.7M over | 43.0M over | 1.6M ≤100% | 4.0M over | 5.7M over |
| 8 | 2000 | 21 / 88 | 24.6M over | 61.4M over | 86.0M over | 3.2M over | 8.1M over | 11.3M over |
| 9 | 100 | 18 / 75 | 2.5M over | 6.1M over | 8.6M over | 315k ≤25% | 788k ≤50% | 1.1M ≤100% |
| 9 | 200 | 19 / 79 | 4.9M over | 12.3M over | 17.2M over | 630k ≤50% | 1.6M ≤100% | 2.2M over |
| 9 | 500 | 20 / 83 | 12.3M over | 30.7M over | 43.0M over | 1.6M ≤100% | 3.9M over | 5.5M over |
| 9 | 1000 | 21 / 88 | 24.6M over | 61.4M over | 86.0M over | 3.2M over | 7.9M over | 11.0M over |
| 9 | 2000 | 22 / 92 | 49.2M over | 122.9M over | 172.0M over | 6.3M over | 15.8M over | 22.1M over |
| 10 | 100 | 19 / 79 | 4.9M over | 12.3M over | 17.2M over | 622k ≤50% | 1.6M ≤100% | 2.2M over |
| 10 | 200 | 20 / 83 | 9.8M over | 24.6M over | 34.4M over | 1.2M ≤100% | 3.1M over | 4.4M over |
| 10 | 500 | 21 / 88 | 24.6M over | 61.4M over | 86.0M over | 3.1M over | 7.8M over | 10.9M over |
| 10 | 1000 | 22 / 92 | 49.2M over | 122.9M over | 172.0M over | 6.2M over | 15.6M over | 21.8M over |
| 10 | 2000 | 23 / 96 | 98.3M over | 245.8M over | 344.1M over | 12.4M over | 31.1M over | 43.6M over |

- Flip-flops are not the limit: conifer used 0.45 flip-flops per LUT [L: Table 1], and the device has 2 per LUT.
- DSPs and block RAM: none for the trees [L].
- The low-cost column for depth 9-10 is still above what fwXmachina publishes for sparse deep trees (20 trees of
  depth 10 in about 0.1 % of a VU9P [L]); how sparse trained trees are here is not known.

## 5. The part that is not the BDT

**Conclusion.** Forming the inputs takes about 35-50 clocks in the one-step form, against 13-20 for the trees. The
dominant term is filling the slots in order of distance (15 clocks for 32 slots, 21-28 if 64-128 candidates are sorted
down). It also costs 100-300k LUTs per processor, a tenth to a fifth of the device. The projection is the second term.

**Slots assumed for the one-step form:**
- barrel, from the physicist: IL4 4, IL3 9, IL2 16, IL1 32, together 61;
- discs, my assumption from the 90 % points of the occupancy tables at |η| ≥ 2.1 [F:
  `track-mvas-unattached-clusters/window_occupancy/tables.md`, 98 % window: ID4 8, ID3 14-15, ID2 27-29, ID1 33-41]:
  ID4 8, ID3 16, ID2 32, ID1 32, together 88;
- total 149 slots, 596 differences, about 600 inputs with the track's parameters and covariance.

**What the occupancy tables say about these slot counts** [F: same file and its `README.md`, 98 % window]:

| surface | slots | clusters in the window, central (\|η\| ≤ 0.9): mean / 99 % point | forward: mean / 99 % point |
|---|---|---|---|
| IL4 | 4 | 1.1-1.2 / 3 | 1.4 / 6 (\|η\| 1.3-1.5) |
| IL3 | 9 | 1.3-1.7 / 4-5 | 3.0-3.3 / 15-17 |
| IL2 | 16 | 2.3-3.3 / 6-11 | 7-15 / 36-92 |
| IL1 | 32 | 5.9-10.2 / 14-36 | **52-73 / 119-257** |
| ID4 / ID3 | 8 / 16 | – | 1.8-4.4 / 6-14 and 2.7-8.3 / 9-25 |
| ID2 / ID1 | 32 / 32 | – | 4.4-16 / 17-45 and 5-25 / 24-58 |

- **IL1 at |η| ≥ 1.3 does not fit 32 slots:** the mean is already 52-73.
- In the 99 % window everything is 3-5 times fuller [F].

### 5.1 Projecting the track to 8 surfaces

- **Arithmetic [E].**
  - Barrel layer at radius r: φ = φ0 − r/(2R) (1 multiplication by a constant), z = z0 + r·tan λ (1). The cubic term
    of the arcsine is negligible: at 2 GeV and r = 16 cm, r/(2R) = 0.046 and the term is 1.6 × 10⁻⁵ rad, about 3 µm.
  - Disc at fixed z: r = (z − z0)/tan λ needs a reciprocal (lookup plus 1-2 multiplications), then φ as above.
  - Local module frame and predicted angles: a module lookup by position, then about 4-8 multiplications.
  - Together about 10 multiplications per surface: 80 DSPs per pipeline, 160 per processor (1.3 % of 12,288).
- **Latency [E]:** reciprocal lookup 2, two multiplication stages of 3 each, module lookup 2, local frame 3: **10-15
  clocks**, all surfaces in parallel.
- **Reference [L]:** the tracklet demonstrator's tracklet calculation (seed parameters plus projections, with an
  inverse) took 43 clocks at 240 MHz, its projection router 5 (arXiv:1706.09225, Table 1).

### 5.2 Fetching the clusters in the window

**How existing trigger firmware does it [L]:**

| system | organisation | latency | serial or parallel |
|---|---|---|---|
| tracklet algorithm (demonstrator, 240 MHz, 6-fold time multiplexing) | stubs in "virtual modules" (cells in φ and z); projections routed to cells; the match engine pairs a projection with the stubs of its cell; the match calculator keeps the best | projection router 5, match engine 6, match calculator 16 clocks of step latency, **plus a 150 ns processing window per step**; steps stop at the time limit and truncate | serial, one item per clock (arXiv:1706.09225 §2-3.3, Table 1) |
| the same in the 240 MHz, 18-fold design | the same modules | each module has 108 clocks per event | serial (arXiv:2110.02826 §3) |
| Hough-transform chain (360 MHz, VU13P) | stubs filled into a 32 × 16 array per sector; 4 × 4 mini-arrays refine | Hough transform 706 ns; each mini transform 67 ns; track builder 572 ns | streams, one stub per clock (Schuh, slides 15-18) |
| ATLAS Fast Tracker, data organizer | hits stored in arrival order, with a pointer memory and a count memory per coarse strip; two copies alternate between events | "minimum latency", no number | serial per road (arXiv:2101.05078 §3.5) |

- **None of these fetches 32 clusters for one track in one clock.** They read one item per clock and rely on a
  processing window per event plus truncation. That is a latency that grows with the content, which is what the
  latency constraint excludes.

**What a 4 / 9 / 16 / 32-slot fetch at one track per clock implies [E]:**
- A block RAM has 2 ports, so 32 clusters per clock cannot be read one by one. The store must hand out whole cells:
  - cells in φ and z per surface; one memory word holds all K clusters of a cell (about 40 bits each: two positions
    and two angles);
  - the window covers a few neighbouring cells, read in the same clock from as many copies of the memory;
  - the clusters are written before the tracks arrive (the track finder takes about 4 µs), so filling is not on the
    latency path.
- Latency: cell address 1, memory read 2, window comparison (2 comparators per cluster) 1: **3-4 clocks**.
- Memory: 8.2k clusters per nonant per event [F: `fisher-condensate/explained/hardware.md` §4] × 40 bits ≈ 0.33 Mb;
  with a capacity margin of 4, 4-9 copies for the neighbouring cells, 2 pipelines and a few events in flight, some
  tens of Mb. That fits the 94.5 Mb of block RAM plus 360 Mb of UltraRAM. Very uncertain.
- New truncation: a cell holds at most K clusters; dense cells lose clusters.
- **Unknown:** how the SmartPixels system organises and addresses its clusters, and how they arrive [F: same file,
  "Unknown"].

### 5.3 Differences

- 4 differences per slot against the projection: 61 barrel slots → 244 subtractions; with the 88 disc slots, 596.
- A 16-bit subtraction is about 16 LUTs and 1 clock: 3.9k LUTs for the barrel, 9.5k for all, 19k per processor
  (1.1 %) [E].

### 5.4 Filling the slots

**Sorting networks [L for the optimal sizes: "Sorting network", Wikipedia; E for the two constructions, from their
standard formulas]:**

| elements | best known: compare-exchanges / depth | odd-even merge sort | bitonic sort |
|---|---|---|---|
| 4 | 5 / 3 | 5 / 3 | 6 / 3 |
| 8 | 19 / 6 | 19 / 6 | 24 / 6 |
| 16 | 60 / 9 | 63 / 10 | 80 / 10 |
| 32 | 185 / 14 | 191 / 15 | 240 / 15 |
| 64 | – | 543 / 21 | 672 / 21 |
| 128 | – | 1,471 / 28 | 1,792 / 28 |

- One compare-exchange on a 64-bit record (four 12-16-bit differences plus a distance key): a key comparator of
  about 8 LUTs plus 64 LUTs of multiplexers, about 70 LUTs, 1 clock [E].
- **Sorted by distance [E]:**
  - if exactly as many candidates as slots are read (4, 9, 16, 32 and 32, 32, 16, 8): about 724 compare-exchanges,
    51k LUTs per pipeline, 101k per processor (6 %); depth **15 clocks** (the 32-slot surfaces);
  - if twice as many candidates are read and the nearest kept (64 for a 32-slot surface): about 2,160
    compare-exchanges, 151k LUTs per pipeline, 302k per processor (17 %); depth **21 clocks**; 28 for 128 candidates;
  - the distance key itself: free if it is the larger of the two scaled position differences; 2 multiplications per
    candidate and 3 clocks if it is a sum of squares.
  - Sorting also does the compaction (clusters outside the window get the largest key).
- **Unordered (arrival or cell order) [E]:** the in-window clusters must still be packed into the slots, a prefix sum
  plus multiplexers: about 5-7 clocks, and about half the LUTs of a sort.
- **Only the nearest per surface:** a comparator tree, ⌈log2 M⌉ = 5-7 clocks, M − 1 compare-selects.

**Consequence of unordered slots for a BDT.** A tree splits on one input at a time, and a forest is a sum of such
trees. It is not permutation invariant.
- If the track's own cluster can sit in any of 32 slots, the same dependence must be learnt 32 times, once per slot.
- "Which slot holds the right cluster" depends on all the other slots. A tree can express that only through deep
  chains of splits.
- Sorting by distance puts the most likely cluster in the first slot, so the first slot carries most of the
  regression. The order is then fixed by the chosen distance (which weights of r-φ, z and the angles); the trees can
  only correct it slot by slot.

### 5.5 Latency budget of the non-BDT part, one-step form [E]

| step | clocks |
|---|---|
| receive, unpack, cross from 360 to 240 MHz | 3-6 (unsure) |
| projection to 8 surfaces | 10-15 |
| cluster fetch and window comparison | 3-4 |
| differences | 2 |
| **slot filling, sorted** | **15** (32 slots); 21-28 with 64-128 candidates |
| output formatting | 2-4 |
| **total without the trees** | **35-46**; up to 59 |
| trees (200-2000 per output, depth 3-7) | 13-20 |
| **whole chain** | **48-66 clocks, 0.20-0.28 µs**; 79 at most (0.33 µs) |

- Dominant term: the slot filling; second: the projection.
- With unordered slots the chain is 8-10 clocks shorter.

**Against the Kalman filter [L]:**
- state updater: 40 clocks (91 ns, VU9P at 440 MHz) to 55 clocks (125 ns, KU115 at 440 MHz), 46 clocks (144 ns) at
  320 MHz; 52 DSPs + 1.5 block RAM (4 parameters) or 67 DSPs + 2.0 block RAM (5 parameters) per updater; one stub per
  clock per worker (arXiv:1910.12668 §4.1, Tables 1-2);
- the complete Kalman filter of the Hough-transform chain: 894 ns at 360 MHz (322 clocks) for 7 layers, with 1 % of
  the LUTs, 6 % of the block RAM and 3 % of the DSPs of a VU13P (Schuh, slide 19).

So the whole non-BDT part of the one-step form costs about as much time as one Kalman state update, and the whole
chain about two.

## 6. Regression precision with trees

**Conclusion.** A forest reproduces a linear dependence as a staircase. One percent of the input range costs about 30
steps per input. Regressing d0 to about 10 µm from residuals spanning millimetres needs a few thousandths of the
range, i.e. several hundred steps per dominant input, and the count multiplies when the slope depends on η or pT. A
fixed-coefficient linear step has no such limit and costs about 160 multiplications.

**The argument [E].**
- A staircase with L equal steps over a range X approximates y = a·x with a largest error a·X/(2L) and an RMS error
  a·X/(L·√12).
  - 1 % of the range in RMS: L = 1/(0.01·√12) ≈ 29 steps; 1 % at worst: 50 steps.
- A forest of T trees of depth d that all split on one input has at most T·(2^d − 1) different thresholds: 7 per
  depth-3 tree. So 1 % in one input is 4-7 depth-3 trees if the thresholds interleave perfectly.
- A correction that is linear in m inputs is additive, so each input gets its own staircase and the errors add in
  quadrature.
- **d0:**
  - the r-φ window half-widths are 1-5 mm [F: `window_occupancy/tables.md`, W_u medians 0.8-4.7 mm], so the range X is
    4-10 mm for the widest surfaces;
  - target: 10 µm RMS of staircase error in d0, shared among about 8 inputs that matter (r-φ residuals on the crossed
    surfaces, curvature, φ0): 10/√8 ≈ 3.5 µm each;
  - with a slope near 1 for the innermost surface: step = 3.5 × √12 ≈ 12-14 µm, i.e. **290-700 steps per dominant
    input** (4 mm / 14 µm to 10 mm / 14 µm), 0.14-0.35 % of the range;
  - 8 inputs × 290-700 = 2,300-5,600 thresholds: **330-800 depth-3 trees for d0 alone**, with perfect interleaving.
  - Fewer where the residuals concentrate (thresholds can follow the density): perhaps a factor 2-3.
  - More in practice: boosting places thresholds greedily and with a learning rate, each tree adding a fraction of the
    correction: a factor of several. So the order is **several hundred to a few thousand depth-3 trees per output**.
- **A slope that depends on η or pT** is a product (slope(η) × residual). Trees must then tile the plane: steps in the
  residual × cells in η, e.g. 300 × 20 = 6,000 leaves per input, which is depth 5 and above.
- **Unsorted slots** add the selection on top (section 5.4).

**Published examples.**
- fwXmachina's regression (missing transverse momentum, 40 trees of depth 5, 16-bit output): the resolution is
  "comparable to input variables" [L: arXiv:2207.05602 §5]. It is an estimate at the 10 % level, not a
  percent-level fit.
- The linearised fitter of arXiv:1809.01467 reaches a relative pT resolution of about 0.5 %, degrading to about 1.6 %
  when its linearisation is truncated to first order [L: §4]. So precision at the percent level already asks for
  care with a linear step.
- I found no published tree regression of track parameters at the 0.1-1 % level.

**The hardware alternative for the step "once the clusters are chosen": a linear fit with stored coefficients.**
parameter_i = constant_i + Σ_j A_ij × (coordinate_j − reference_j), with A stored per region of η, pT and pattern of
crossed surfaces.

| implementation | size | resources | latency | source |
|---|---|---|---|---|
| linearised fitter with transformed coordinates | 6 layers, 6 φ + 6 z coordinates → 4 parameters (transverse and longitudinal fits separate); 14 regions × 2 pT ranges; 2,830 constants, 19,810 with the six 5-hit combinations | 166 DSPs per fitter (6 % of a KU060), below 5 % of the LUTs and flip-flops | 39 clocks at 500 MHz (78 ns), including the coarse first estimate; one new fit per clock | [L] arXiv:1809.01467 §3-6 |
| tracklet demonstrator's linearised χ² fit | seed parameters corrected with pre-calculated derivatives and the projection-stub differences | not given per module | 26 clocks at 240 MHz (108 ns) | [L] arXiv:1706.09225 §2, Table 1 |
| ATLAS Fast Tracker | 8 layers: 11 coordinates → 5 parameters and 6 χ² terms; 12 layers: a 16 × 16 constant matrix; constants per sector, about 13,000 and 28,000 sectors per tower; about 25 Mb of constants per fitter | Arria V and Kintex-7 devices at 70-90 % use | not stated in the part read | [L] arXiv:2101.05078 §2, §3.5, §3.8 (first 100,000 characters read) |
| pattern recognition with associative memories followed by a principal-component fit (CMS track-trigger R&D) | – | – | – | **not opened**: no source with firmware numbers found |

**For 8 surfaces × up to 4 measurements → 5 parameters [E]:**
- 32 coordinates × 5 parameters = 160 multiplications per pipeline, 320 DSPs per processor (2.6 %); uncertainties
  come as constants per region at no cost;
- a χ² of the choice costs 27 × 32 = 864 more multiplications if formed in full;
- coefficients: 160 × 18 bits per region; with 32 regions of η and pT and up to 256 patterns of crossed surfaces,
  24 Mb at most (far fewer patterns occur);
- latency: coefficient lookup 2, multiplication 3, adder tree 5: about 10-12 clocks; the published fitters take 26-39.

**The two forms, side by side (context, no recommendation):**

| | trees regress the parameters directly | trees score or select clusters; a fixed-coefficient linear step gives the parameters |
|---|---|---|
| trees | one forest per output, several hundred to a few thousand trees each [E] | one small scoring forest per slot, the same for every slot of a surface: permutation invariant by construction |
| selection | implicit, by slot order | the best score per surface: a comparator tree, 5 clocks for 32 slots, instead of a 15-clock sort |
| precision | staircase, set by the number of leaves | set by bit widths and by the validity of the linearisation |
| LUTs | section 4 | 149 scoring forests per pipeline: at 20 trees of depth 3, 0.29M LUTs per pipeline in the high-cost case (34 % of a VU13P per processor), 0.10M in the low-cost case [E] |
| DSPs | none | about 160 per pipeline |
| uncertainties | must be regressed (more outputs) | constants per region |
| latency after the differences | sort 15 + trees 13-20 | trees 9-10 + selection 5 + linear step 10-12, or 26-39 by the published fitters |

## 7. Variant: the two-step form (the fallback if regressing from all surfaces at once fails)

**Conclusion.** Two nested regressions add about 25-35 clocks (0.10-0.15 µs) to the one-step chain and stay well
inside 1 µs. They shrink the slot filling about five-fold. They add 5 regressed outputs, because step 1 must deliver
all five track parameters to steer step 2. How many slots step 2 needs is not known at a desk.

**The form.**
- Step 1: regress an updated track from IL3, IL4, ID3, ID4 in the OT-only window.
- Step 2: project the updated track to IL1, IL2, ID1, ID2, fetch in a narrower window, finish the regression.

**Slots.**
- Step 1: IL4 4 and IL3 9 (the physicist); ID4 8 and ID3 16 (my reading of the 90 % points [F]); 37 slots, 148
  differences.
- Step 2: **not known.** Given below as S slots on each of IL1, IL2, ID1, ID2, for S = 2, 4, 8.

**Latency [E].**

| step | clocks | note |
|---|---|---|
| receive and unpack | 3-6 | |
| step 1: projection, fetch, differences | 10-15 + 3-4 + 2 | as section 5 |
| step 1: slot filling | 10 | the largest surface has 16 slots |
| step 1: trees | 13-18 | |
| step 2: projection of the updated track | 5-6 | as a linear update, see below; 10-15 if recomputed in full |
| step 2: fetch, differences | 3-4 + 2 | |
| step 2: slot filling | 1 / 3 / 6 for S = 2 / 4 / 8 | twice the candidates: 3 / 6 / 10 |
| step 2: trees | 13-18 | |
| output | 2-4 | |
| **total** | **67-95 clocks, 0.28-0.40 µs** | one-step: 48-66 |

**What must wait for step 1, and what can run in parallel.**
- Must wait: the narrow-window comparison, the differences, the slot filling and the trees of step 2.
- Can run during step 1:
  - the OT-only projection to the inner surfaces. The step-2 projection is then that projection plus fixed
    coefficients times the parameter changes: about 40 multiplications (5 parameters × 2 coordinates × 4 surfaces),
    a multiplication and a short adder tree, 5-6 clocks instead of 10-15;
  - reading the inner surfaces' cells around the OT-only projection. This hides the 3-4 clocks of the fetch, but the
    candidates are then those of the wide window (up to 64-128 on IL1) and must be cut down to S afterwards, which
    costs more than it saves. Re-addressing the store with the updated track is the simpler choice.

**Resources against the one-step form [E].**

| item | one-step | two-step |
|---|---|---|
| forests per pipeline | one per final output: 2, 5 or 7 | step 1: 5 (all parameters, to steer step 2) + step 2: 2, 5 or 7 |
| trees per forest | several hundred to a few thousand (section 6); unknown | unknown; each step has fewer and less ambiguous inputs, which may or may not allow smaller forests |
| inputs | about 600 | step 1: about 150 + track; step 2: 16·S + track (32 / 64 / 128 differences for S = 2 / 4 / 8) |
| slot filling, compare-exchanges per pipeline | 724 (51k LUTs) to 2,160 (151k LUTs) | step 1: 5 + 25 + 60 + 19 = 109 (8k LUTs); step 2: 4 / 20 / 76 for S = 2 / 4 / 8 (0.3k / 1.4k / 5.3k LUTs) |
| subtractions per pipeline | 596 | 148 + 16·S |
| projection DSPs per pipeline | about 80 | about 80 + 40 |
| cluster store | all 8 surfaces read once | the same; each surface is still read once |

- At equal trees per forest, the two-step form needs (5 + n)/n times the tree LUTs: 3.5 times for 2 final outputs,
  2 times for 5, 1.7 times for 7. It gains only if its forests can be smaller by more than that factor.
- It removes the largest sorting networks and the IL1 forward occupancy problem, provided the narrower window is
  nearly empty.

**Where it sits.** The one-step form has no sequential update, the two-step form has one, the Kalman refit has up to
eight. Each sequential update costs about 25-35 clocks here.

## 8. Variant: the layer-by-layer BDT form

**The form.** A BDT updates the track from one surface's clusters; the updated track is projected to the next surface;
the next BDT takes over; up to 8 surfaces. Its costs are in the comparison of section 9.

## 9. Four forms compared, stage by stage

**Conclusion.** The layer-by-layer BDT form keeps everything that makes the Kalman refit slow in structure (8
sequential stages, each with a projection, a fetch and a selection) and replaces only the ranking-plus-update
arithmetic. That arithmetic is about 11-20 clocks with trees against 28-63 with Kalman algebra, so the form comes out
about 2-2.5 times faster than the Kalman refit and free of DSPs. It still takes 0.6-1.15 µs, needs 40 forests per
pipeline, and has no covariance. The one-step and two-step forms are 3-4 and 2-3 times faster again.

### 9.1 What one stage must do

| step of a stage | Kalman refit | BDT stage | replaced by the BDT? |
|---|---|---|---|
| projection of the current estimate | state and 5 × 5 covariance to the surface, Jacobian, predicted covariance S [F: `INPUT_COSTS.md` §1.3] | parameters only | **no** (the BDT form drops the covariance transport) |
| cluster fetch in the window | a window from the predicted covariance, 4σ, per track [F] | a window stored per η and pT; it cannot follow the individual track | **no** |
| slot filling / selection | χ² of each candidate (a 4 × 4 solve per candidate in the local refit [F]), then best and runner-up: a comparator tree | differences, then ordered slots: a sorting network | **no**; the BDT form needs more here once there are more than 2 slots |
| the update | residual, its covariance, a reciprocal, the gain, new state and covariance; four sequential scalar updates in the local refit [F: §1.3]; 52-67 DSPs, 40-55 clocks per stub in the track finder [L] | tree evaluation, 5 forests (all parameters, to steer the next stage) | **yes** |
| by-products | covariance, χ² increments, pulls: free [F: §1.2] | none; uncertainties and quality need further forests | – |

### 9.2 Per-stage terms [E unless marked]

| term | clocks | resources per pipeline |
|---|---|---|
| P, projection from scratch | 10-15 | about 10 DSPs per surface |
| P′, projection as a linear update of the OT-only projection | 5-6 | about 10 DSPs per surface |
| C, covariance transport (Kalman only) | inside P | about 20-30 more DSPs per surface |
| F, fetch and window comparison | 3-4 | block RAM or UltraRAM; 2 comparators per candidate |
| D, differences | 2 | 4 subtractors (64 LUTs) per slot |
| S, ordered slots | 1 / 3 / 6 / 10 / 15 for 2 / 4 / 8 / 16 / 32 slots | 1 / 5 / 19 / 60 / 185 compare-exchanges of about 70 LUTs |
| R, Kalman ranking | χ² per candidate 3-6, minimum 1-3: 6-8 | about 6 DSPs per candidate |
| K, Kalman state update | 22-55 | 52-67 DSPs, 1.5-2 block RAM [L] |
| B, tree evaluation | 10-14 for 60-500 trees of depth 3-4; 13-20 for larger forests | section 4 |

- K: the looked-up 40-55 clocks are at 320-440 MHz (91-144 ns) [L]. At 240 MHz the same time is 22-35 clocks; the
  range 22-55 covers both readings.
- The local estimate for one crossing of the SmartPixels refit, with its look-ahead and four scalar updates, is
  100-150 clocks [F: `INPUT_COSTS.md` §1.4]; the ranges here are firmware-like and lower.
- The track finder's complete Kalman filter: 894 ns for 7 layers at 360 MHz [L], i.e. 128 ns or 31 clocks at 240 MHz
  per layer. It has at most 4 stubs per layer and no window search.

### 9.3 Windows and slots per stage

| form | stage | window | slots |
|---|---|---|---|
| one-step | 1 | OT-only | 4 / 9 / 16 / 32 barrel, 8 / 16 / 32 / 32 discs (IL1 forward does not fit) [F, E] |
| two-step | 1 | OT-only, outer two layers | 4 / 9, 8 / 16 |
| two-step | 2 | from the step-1 track | **a parameter S**; to be measured |
| layer-by-layer BDT | 1 | OT-only, outermost surface | 4 (IL4) or 8 (ID4) |
| layer-by-layer BDT | 2-8 | from the previous stage's track | **a parameter S**; to be measured |
| Kalman refit | 1 | OT-only (seed covariance) | best and runner-up among the candidates |
| Kalman refit | 2-8 | 4σ of the predicted covariance | measured: clusters other than the attached one are absent in 93-96 % of barrel crossings and 52-59 % of disc crossings; 2 further slots cover 98.8-99.8 % (barrel) and 88.5-98.8 % (discs) [F: `INPUT_COSTS.md` §4] |

- The Kalman refit's measured window is the best available proxy for S in the BDT forms: about 2-4 slots.
- A proxy only: a BDT stage has no per-track covariance, so its window is wider than the Kalman one for the same
  containment.

### 9.4 Total latency

**Formula:** total = T_in + Σ over stages (projection + F + D + selection + update) + T_out, with T_in = 3-6 and
T_out = 2-4 clocks.

| form | stages | per stage | total [E] |
|---|---|---|---|
| one-step | 1 | P + F + D + S(32) + B = 10-15 + 3-4 + 2 + 15 + 13-20 | **48-66 clocks, 0.20-0.28 µs** |
| two-step | 2 | stage 1: P + F + D + S(16) + B = 38-49; stage 2: P′ + F + D + S(2-8) + B = 24-36 | **67-95 clocks, 0.28-0.40 µs** |
| layer-by-layer BDT | 8 | stage 1: P + F + D + S(4-8) + B = 28-41; stages 2-8: P′ + F + D + S(2-8) + B = 21-32 each | **180-275 clocks, 0.75-1.15 µs** |
| the same with 6 stages | 6 | the same | 138-211 clocks, 0.58-0.88 µs |
| Kalman refit | 8 | P with C + F + D + R + K = 10-15 + 3-4 + 2 + 6-8 + 22-55 = 43-84 | **349-682 clocks, 1.45-2.8 µs** |
| the same with 6 stages | 6 | the same | 263-514 clocks, 1.1-2.1 µs |
| reference: track finder's Kalman filter, 7 layers | 7 | 128 ns per layer | 894 ns [L] |
| reference: earlier local estimate of the refit | 4-6 crossings | 100-150 clocks | 600-900 clocks, 2.5-3.8 µs [F] |

- "6 stages": a track crosses 4-6 surfaces, so barrel and disc surfaces could share stages by η. Whether the firmware
  can be arranged so is not established.
- Assumptions: B = 10-14 clocks in the layer-by-layer form (small forests), 13-20 in the others.

### 9.5 Total resources at one track per clock per link (2 pipelines per processor) [E]

| form | trees | DSPs | slot filling and differences | block RAM |
|---|---|---|---|---|
| one-step | 2 × n forests, n = 2, 5 or 7 final outputs | 160 (projection) | 100-300k LUTs + 19k | cluster store |
| two-step | 2 × (5 + n) forests | 240 | about 20-30k LUTs | cluster store |
| layer-by-layer BDT | 2 × 8 × 5 = 80 forests (+ 2 × the uncertainty outputs at the end). At 100 trees of depth 3: 768k LUTs high-cost (44 %), 256k low-cost (15 %); at depth 4: 1.54M (89 %), 352k (20 %) | 160 | about 20-45k LUTs for S = 2-8 | cluster store |
| Kalman refit | none | 2 × 8 × (67 + 20-30 + 6 × 4 candidates) ≈ 1,800-1,950, 15 % of 12,288; the earlier local figure is 1,587 [F: `hardware.md` §3] | comparator trees only, a few k LUTs | cluster store + about 32 block RAMs |

- LUTs of the Kalman refit: a few tens of thousands, scaled from the track finder's 1 % of a VU13P [L].

### 9.6 What the numbers say about the layer-by-layer BDT form

**Where it saves against the Kalman refit:**
- no matrix arithmetic, no reciprocal or division, no DSPs in the update: about 1,300-1,500 DSPs per processor;
- the ranking plus update takes 11-20 clocks (S + B) instead of 28-63 (R + K): 17-43 clocks per stage, 140-340 over
  8 stages;
- no covariance transport in the projection.

**Where it does not:**
- the same sequential depth: 8 stages (or 6);
- the same projections and fetches: 10-12 clocks per stage (P′ + F + D) that no tree removes, 80-96 clocks over
  8 stages before any update is counted;
- slot filling is added. Equal to the Kalman filter's best-and-runner-up at 2 slots, more above;
- 80 forests per processor: 0.26-1.5M LUTs at only 100 trees each, against a few tens of thousands of LUTs;
- no covariance. The next window cannot adapt to the track, and the final uncertainties need their own forests;
- each stage's update is linear in the residual (gain × residual), which is exactly what a staircase reproduces
  worst (section 6). The staircase error of one stage enters the next stage's projection, so errors accumulate over
  8 stages. The Kalman arithmetic is exact to its bit widths.

**So the expectation is confirmed in structure.** The comparison of the track with the clusters is repeated at every
layer, and the form inherits the Kalman filter's sequential shape. In latency it is better by about a factor 2-2.5
(0.6-1.15 µs against 1.1-2.8 µs), which brings it to the edge of the 1 µs ideal without margin. In resources it trades
DSPs for a much larger number of LUTs.

**What would have to be true for it to be worth having:**
1. forests of about 100 trees of depth 3-4 per parameter and stage reproduce the Kalman update's precision (measured:
   experiment 6);
2. or the trees choose clusters better than a χ² ranking does, e.g. with non-Gaussian residual tails or with the
   angles, by enough to outweigh item 1;
3. and the Kalman update cannot itself be brought down to a comparable time.

On item 3, one option would remove most of the Kalman cost without trees: stored gains per stage and region of η and
pT (the gain of a Kalman filter depends on the covariances and geometry, not on the measured values, when the
measurement errors are parametrised). The update is then a few multiplications, about 4-6 clocks with no reciprocal
[E]. This is the layer-by-layer cousin of the linear step of section 6; it is context, not costed in detail.

**The desk numbers cannot settle** the precision per stage, and therefore not whether the form is "no better than the
Kalman filter" in physics performance. Experiment 6 does.

## 10. What cannot be answered at a desk: concrete experiments

1. **Trees and depth for a given resolution, one-step form.** Train d0 and z0 regressions on the OT track plus slot
   differences for trees ∈ {100, 300, 1000, 3000} × depth ∈ {3, 4, 6, 8}. Report the core and full RMS of
   (estimate − true) against the Kalman refit's on the same tracks.
2. **Sorted against unsorted slots.** The same with slots in cell order, sorted by one distance, and sorted by the
   refit's own ranking, for the 4 / 9 / 16 / 32 slot counts and for half of them.
3. **How sparse the trained trees are, and how many thresholds repeat.** Count the populated nodes and the distinct
   (input, threshold) pairs of the trained forests. This decides between the high-cost and low-cost cases, a factor
   3-8 in LUTs. Then synthesise one forest with conifer for a VU13P.
4. **Input and leaf bit widths.** Quantise the inputs to 8, 10, 12, 16 bits and the leaves to 12, 16, 18 bits; find
   the resolution loss.
5. **Linear step against trees, "once the clusters are chosen".** With the true cluster in each slot, fit stored
   coefficients per η, pT and pattern of crossed surfaces; compare the resolution with the tree regression of
   experiment 1 at equal inputs. Then repeat with the cluster chosen by a per-slot scoring forest.
6. **Layer-by-layer BDT against the Kalman update.** For one stage (IL4 → IL3) and then for all stages chained, train
   5-parameter updates with 100 and 300 trees of depth 3-4; compare the resolution after each stage and at the end
   with the Kalman refit's, in the same windows.
7. **Occupancy of the narrower windows.** For the two-step form: the number of clusters on IL1, IL2, ID1, ID2 in a
   98 % window around the step-1 track (needs a trained step 1, or the refit restricted to the outer two layers as a
   stand-in). For the layer-by-layer form: the same after each stage. This gives S.
8. **IL1 forward.** How the one-step regression behaves at |η| ≥ 1.3 with 32 slots when the window holds 52-73
   clusters on average: resolution against slot count, and against a pre-selection.
9. **Uncertainty outputs.** Whether regressed uncertainties are usable (pull widths), and at what tree cost.
10. **Cluster store.** With the SmartPixels system's actual cluster format and arrival: cell sizes, clusters lost to
    the cell capacity, memory, and the fetch latency in a firmware test.
11. **Routing of about 600 inputs.** Place and route one pipeline with its full input bus at 240 MHz.

## Sources

**Looked up and opened:**
- AMD, "UltraScale Architecture and Product Data Sheet: Overview", DS890 v4.10, 21 May 2026, Table 15:
  https://docs.amd.com/v/u/en-US/ds890-ultrascale-overview (PDF text extracted locally).
- S. Summers et al., "Fast inference of Boosted Decision Trees in FPGAs for particle physics", arXiv:2002.02534
  (§2, §3.1-3.5, Table 1), read at https://ar5iv.labs.arxiv.org/html/2002.02534.
- conifer documentation: https://ssummers.web.cern.ch/conifer/ and https://ssummers.web.cern.ch/conifer/fpu.html.
- S. Summers, "Under the Canopy: Exploring Conifer for Low-Latency Decision Forests on FPGAs", FPGA Developers' Forum,
  12 June 2024, slides 3, 13-23:
  https://indico.cern.ch/event/1381060/contributions/5923280/attachments/2875746/5037307/conifer_fdf.pdf.
- T. M. Hong et al., arXiv:2104.03408 (classification; first 100,000 characters of the ar5iv page read).
- B. Carlson et al., arXiv:2207.05602 (regression, parallel decision paths; §3-5, Tables 2-3).
- arXiv:2304.03836 (decision-tree autoencoder; Table 1).
- P. Serhiayenka et al., "Nanosecond hardware regression trees in FPGA at the LHC", arXiv:2409.20506 (abstract only).
- "TreeLUT", arXiv:2501.01511 (Tables 2 and 5).
- C. Brown, "Harnessing charged particle tracks in the Phase-2 CMS Level-1 Trigger with ultrafast Machine Learning",
  Fast ML for Science 2023, slides 3-14:
  https://indico.cern.ch/event/1283970/contributions/5554370/attachments/2720758/4726769/CB_HarnessingTracks_FastML.pdf.
- T. Schuh, "CMS Phase-2 Trigger Upgrade Using a track finder at Level-1", 2 March 2023, slides 6-8, 12-21:
  https://indico.desy.de/event/36972/contributions/135042/attachments/80493/105230/CMSTrackTrigger.pdf.
- T. James for CMS, arXiv:1910.12668 (§2-4.1, Tables 1-2), read at https://ar5iv.labs.arxiv.org/html/1910.12668.
- B. R. Yates for CMS, "A CMS Level-1 Track Finder for the HL-LHC", arXiv:2110.02826 (§3).
- "FPGA-Based Tracklet Approach to Level-1 Track Finding at CMS for the HL-LHC", arXiv:1706.09225 (§2-3.3, Tables 1-2).
- EMP framework guide, "Backend links": https://serenity.web.cern.ch/emp-fwk/firmware/backend-links.html.
- cms-sw/cmssw, `L1Trigger/DemonstratorTools/interface/GTTInterface.h` (master):
  https://raw.githubusercontent.com/cms-sw/cmssw/master/L1Trigger/DemonstratorTools/interface/GTTInterface.h.
- E. Clement et al., "A High-performance Track Fitter for Use in Ultra-fast Electronics", arXiv:1809.01467 (§1-6).
- ATLAS, "The ATLAS Fast TracKer system", arXiv:2101.05078 (§2, §3.4-3.8; first 100,000 characters).
- "Sorting network", https://en.wikipedia.org/wiki/Sorting_network (table of optimal networks).

**Could not be opened or not found:**
- AMD's Virtex UltraScale+ product page (timed out) and the product selection guide PDF (timed out); the data sheet
  above was used instead.
- CMS-TDR-021: not fetched.
- The line encoding (64b/66b) of the link protocol: not on the pages read.
- arXiv:1705.04321: the page returned was not the time-multiplexed track-finder demonstrator paper; not used.
- Firmware numbers for an associative-memory plus principal-component fit, for an ATLAS Fast Tracker fit (rate,
  latency), and for a CMS tau or vertex-association BDT: not found.
- The 13-clock track-quality figure and the electron-identification figures come from conference slides, not from a
  firmware note.

**From memory, not re-fetched:** the endcap muon track finder's BDT evaluated in advance into a large memory; the
formulas for odd-even merge sort and bitonic sort.

**Local files read:**
- `/Users/nmangane/smartpixels/doc-archive/track-mvas-unattached-clusters/INPUT_COSTS.md`
- `/Users/nmangane/smartpixels/doc-archive/track-mvas-unattached-clusters/window_occupancy/README.md` and `tables.md`
- `/Users/nmangane/smartpixels/doc-archive/fisher-condensate/explained/hardware.md`
