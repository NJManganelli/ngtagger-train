# FPGA resources and latency of the fisherCondensate models (estimate)

2026-11-21, 17:55 CST; z0-window update 19:00 CST. Desk estimate. Every number is labelled: **looked up** (with
source), **measured** (this study) or **estimated / assumed**. Arithmetic in
`~/smartpixels/scratch_local/fisher_condensate/hw_estimate.py` (`out/hw_estimate.json`; with the window,
`python hw_estimate.py windowed` → `out/hw_estimate_windowed.json`).

Names (2026-11-21): networks are described by what they are fed and their mean multiplications per track. Old labels,
once: "fit-free, full size / 12x / 5.6x / 2.5x" = network fed OT track + vertex + clusters, 1.1M / 116k / 56k / 25k;
"refit + classifier network" = network fed the refit's outputs; "refit + clusters to the classifier" = network fed the
refit's outputs and clusters.

## The answer first

| network (multiplications per track: mean, provisioned) | every track at link capacity (208 per processor per event): misses one VP1802-class device by / four by | fisherTracks z0 window, sized for 32 tracks per processor per event: one device / four devices |
|---|---|---|
| window search + Kalman refit (8 inner-tracker updates) | fits: ~2,900 DSPs, about 0.2 of one device (estimated) | fits (the refit: 244 DSPs) |
| fed OT track + vertex + clusters, 25k (49k at 27 cluster slots) | 6.6 / 1.7 | misses by 1.02 / fits (0.26) |
| fed OT track + vertex + clusters, 56k (128k) | 17.2 / 4.3 | misses by 2.6 / fits (0.66) |
| fed OT track + vertex + clusters, 116k (233k) | 31.2 / 7.8 | misses by 4.8 / 1.20 |
| fed OT track + vertex + clusters, 1.1M (3.4M at 52 slots) | 456 / 114 | misses by 70 / 17.5 |

- **The z0 window (fisherTracks, measured occupancy).** Tracks far from the GTT primary vertex are rejected downstream
  anyway, so fisherTracks evaluates only tracks within twice the GTT association cuts of the OT-only vertex.
  - That leaves 6.8 tracks per processor per event on average in TTbar (27 at the 99.9 % point, 42 at most).
  - Sized for 32, the network's arithmetic drops by 208 / 32 = 6.5.
  - The cost: a buffer and a truncation, which cut 0.01 % of TTbar processor-events.
  - Details in section 3a and `fishertracks_window.md`.
- **Where the logic runs.** All the logic discussed here runs in the SmartPixels system, which holds the clusters and
  receives finished tracks from the track-finding processors. Nothing is added to the track-finding processors, and
  they never see clusters.
- **The requirement.** At the link capacity the physicist gave (2 links × 104 tracks per processor every 450 ns), the
  SmartPixels-side logic must accept about 1.93 tracks per clock at 240 MHz.
- **The method.** With DSP-based arithmetic, a pipelined network then needs about 1.93 × (multiplications per track)
  multipliers busy every clock. The verdicts in the table use that rule, DSPs only, at 240 MHz.
- **If sized for the mean occupancy instead** (about 21 tracks per processor per event, with buffering and
  truncation), the requirement drops ten-fold. Then the 25k network fits (0.66 of one VP1802) and the 56k network
  needs 1.7 devices. That is a different design choice, not the physicist's numbers; the z0 window (section 3a) is
  the measured version of it, with a truncation rate attached.
- **The yardstick: the Kalman filter.** It uses 3 % of a VU13P's DSPs, 1 % of its LUTs and flip-flops, 6 % of its
  block RAM, and 894 ns at 360 MHz (looked up; alternative track-finding chain) [S1]. Its state updater uses 52-67 DSPs
  per stub update [S2].
- **Against it, the networks in this study need 245 to 17,800 times its DSPs at capacity.** The earlier size labels
  of the reduced networks compared against an earlier, too high, estimate of the Kalman cost (10^4 multiplications
  per track). The firmware uses about 300-400 per track.
- **The non-hardware-friendly parts can all be replaced by standard forms.** Those parts are softmax attention,
  variable cluster counts, divisions, LayerNorm, GELU and the covariance outputs. The cost is set by the per-cluster
  multiplications at two tracks per clock: the network must shrink by about two orders of magnitude, or move to
  low-precision LUT arithmetic plus several devices.

## 1. Yardsticks (looked up)

**Kalman filter in the Phase-2 track finder.**

| quantity | value | source |
|---|---|---|
| KF block on one VU13P at 360 MHz, alternative (Hough-transform) chain, prompt pT > 3 GeV | LUT 1 %, LUTRAM < 1 %, FF 1 %, BRAM 6 %, DSP 3 %; latency 894 ns | [S1], slide 19 |
| the same as counts (VU13P capacities below) | ~370 DSP, ~17k LUT, ~35k FF, ~160 BRAM36 | derived |
| baseline (tracklet + KF) firmware clock target | 240 MHz; KF written in VHDL | [S1], slide 8 |
| KF state updater, one stub per clock per worker | 52 DSP + 1.5 BRAM36 (4 parameters); 67 DSP + 2.0 BRAM36 (5 parameters); latency 91 ns on a VU9P at 440 MHz | [S2], tables 1-2 |
| KF workers per track-finding processor | "no more than 18", i.e. ≤ 936-1,206 DSPs | [S2] |
| KF on a KU115 (4 parameters) | 13 % BRAM, 3 % LUT, 17 % DSP | [S2] |
| stubs per track in the fit | 4-6 | [S2] |
| time multiplexing / sectors | 18; 9 phi nonants; one event per processor every 450 ns | [S2] |
| baseline-chain KF on a VU13P | not found | – |

**Devices.**

| device | LUT | FF | DSP | block RAM | source |
|---|---|---|---|---|---|
| Virtex UltraScale+ VU13P (16 nm) | 1,728,000 | 3,456,000 | 12,288 (DSP48E2) | 2,688 × 36 Kb (94.5 Mb), UltraRAM 1,280 (360 Mb) | [S3], consistent with [S4] |
| Versal Premium VP1802 (7 nm, first Versal generation) | 3,360,000 | – | 14,352 (DSP58) | not found | LUT [S5]; DSP from the AMD Versal Premium table via a search summary, not verified on the page [S6] |
| Versal Premium Series Gen 2, largest published ("up to") | 1,496,448 | – | 7,616 | "up to 327 Mb" (not confirmed as on-chip) | [S7] |

**Assumption ("two generations newer").**
- **The generations:** UltraScale+ (VU13P) → Versal (first generation, e.g. VP1802) → Versal Gen 2.
- **What the published "up to" figures show:** Versal Premium Gen 2 parts do not exceed the VP1802 in LUTs or DSPs.
  Two generations newer therefore buys newer DSP blocks (DSP58: wider multipliers, low-precision modes) and
  transceivers more than raw count.
- **What I use:** the VP1802 as the optimistic per-device capacity (14,352 DSP, 3.36 M LUT) and the Gen 2 family
  maximum as the conservative one (7,616 DSP, 1.50 M LUT). Devices with AI Engines (e.g. the VP2502 / VP2802, 472
  AI-Engine tiles [S5]) are a different, possibly better class for this arithmetic; not estimated here.
- **Packing:** I count one multiplier operation per DSP per clock. The "INT8 × 2" column assumes two ≤ 8-bit
  multiplications per DSP per clock (packing; an assumption, not checked against AMD's DSP58 modes).

## 2. Throughput requirement (the physicist's numbers)

| quantity | arithmetic | value |
|---|---|---|
| time per event per processor | 18 × 25 ns | 450 ns |
| clocks per event | 450 ns × 240 MHz (360 MHz) | 108 (162) |
| tracks per event per processor, link capacity | 2 links × 104 | 208 |
| tracks per clock, capacity | 208 / 108 (208 / 162) | **1.93 at 240 MHz** (1.28 at 360 MHz) |
| tracks per event per processor, measured mean | 187.4 prompt OT tracks per TTbar event at 200 pileup / 9 sectors | 20.8 (measured) |
| tracks per clock, mean | 20.8 / 108 | 0.19 |

- **Reading (my inference):** 104 tracks per link matches one track word per clock for 108 clocks at 240 MHz, less
  a few clocks of overhead.
- **Clock:** I take 240 MHz, the baseline track-finding firmware target [S1], as the SmartPixels-side clock.
- **The rule that follows:** at 1.93 tracks per clock no time-sharing is possible. A pipelined design with reuse
  factor R accepts one track every R clocks per instance, so it needs 1.93 R instances, each with M/R multipliers: 1.93
  M multipliers in total, whatever R.

## 3. Per-model estimate

Multiplications per track at the provisioned cluster count: 52 for the full-size family, 27 for the reduced one, i.e.
the maximum, because the hardware must provision fixed slots. Counted as in `networks.md` (measured from the models'
structure). DSPs = 1.93 × multiplications (estimated).

| model | multiplications per track | DSPs at capacity | fraction of one VU13P | × the KF's DSPs (370) | VP1802: 1 / 4 devices / 1 with INT8 × 2 | Gen 2 max: 1 / 4 / 1 with INT8 × 2 | DSPs at mean occupancy (0.19 per clock) |
|---|---|---|---|---|---|---|---|
| Kalman refit, 8 inner-tracker updates (estimated: 8 × 67 + candidate ranking) | 824 | 1,587 | 0.13 | 4 | 0.1 / – / – | 0.2 / – / – | 159 |
| window search (estimated, see 4) | 672 | 1,294 | 0.11 | 4 | 0.1 / – / – | 0.2 / – / – | 130 |
| fed OT track + vertex + clusters, 25k | 49,418 | 95,175 | 7.7 | 258 | 6.6 / 1.7 / 3.3 | 12.5 / 3.1 / 6.2 | 9,528 |
| fed OT track + vertex + clusters, 56k | 128,042 | 246,599 | 20 | 669 | 17.2 / 4.3 / 8.6 | 32.4 / 8.1 / 16.2 | 24,686 |
| fed OT track + vertex + clusters, 116k | 232,826 | 448,406 | 36 | 1,216 | 31.2 / 7.8 / 15.6 | 58.9 / 14.7 / 29.4 | 44,888 |
| fed OT track + vertex + clusters, 1.1M | 3,397,530 | 6.54 M | 533 | 17,750 | 456 / 114 / 228 | 859 / 215 / 430 | 0.66 M |
| fed the refit's outputs and clusters | 3,401,040 | 6.55 M | 533 | 17,768 | 456 / 114 / 228 | 860 / 215 / 430 | 0.66 M |
| fed the refit's outputs (the network alone, on top of the refit) | 50,440 | 97,144 | 7.9 | 264 | 6.8 / 1.7 / 3.4 | 12.8 / 3.2 / 6.4 | 9,725 |
| fed OT track + vertex only | 46,930 | 90,384 | 7.4 | 245 | 6.3 / 1.6 / 3.1 | 11.9 / 3.0 / 5.9 | 9,048 |

Entries are "does not fit by a factor X" where above 1. A truncation at 64 tracks per processor per event (0.59 per
clock) is a middle design:
- the 25k network: 29k DSPs, 2.0 VP1802;
- the 56k network: 76k DSPs, 5.3 VP1802.

**LUTs and flip-flops (estimated).**
- **LUT multipliers:** with quantization-aware training to ≤ 8 bits the multipliers can go to LUTs instead of DSPs, at
  about 50 LUTs per 8 × 8 multiplier (estimate). At capacity the 25k network then needs about 4.8 M LUTs (1.4 VP1802,
  2.8 VU13P); at mean occupancy 0.48 M.
- **Adders with DSP multipliers:** each multiply-accumulate also needs an adder-tree share of about 10-20 LUTs and as
  many flip-flops at 16-bit accumulation (estimate). The 25k network at capacity: 1-2 M LUTs and FFs.
- **The yardstick:** the KF uses about 17k LUTs [S1].

**Block RAM (estimated).** Weights stay in fabric registers for a fully pipelined design (6-130k parameters). Block
RAM goes to the cluster store (section 4) and to small exp / reciprocal / square-root lookup tables (1-2 BRAM each per
pipeline instance; with 1.93 R instances, 10-40 BRAM).

**Latency (estimated)**, hls4ml-style fully pipelined at 240 MHz.

| block | clocks | latency |
|---|---|---|
| window search | 50-80 | 0.2-0.33 µs |
| fed OT track + vertex + clusters, 25k | 50-70 | 0.2-0.3 µs |
| fed OT track + vertex + clusters, 116k | 70-100 | 0.3-0.4 µs |
| fed OT track + vertex + clusters, 56k | 100-150 | 0.4-0.6 µs |
| fed OT track + vertex + clusters, 1.1M | 150-250 | 0.6-1.0 µs |
| Kalman filter (looked up) | – | 894 ns at 360 MHz [S1] |

- **The rule:** a dense layer costs about 4-10 clocks (adder tree plus registers); a softmax about 10-15.
- **Calibration:** three-block transformers with 15-50 inputs reached 257-269 clocks at reuse 1 on a VU13P, at
  initiation intervals of 48-119 clocks, i.e. not one inference per clock [S8].
- **Not included:** the wait for the GTT primary vertex, which arrives up to 1 µs after the tracks (the physicist).
  The window search and the vertex-free per-cluster work can run in that time; the networks as trained cannot,
  because every cluster token reads z0 − z_vertex (`cases.md`, fisherTracks).

## 3a. With the fisherTracks z0 window

**What changes, and what does not.**
- **What does not change:** the links still deliver up to 208 tracks per processor every 450 ns. Receiving them,
  computing |z0 − z_vertex| and anything done before the window must keep up with 1.93 tracks per clock.
- **What changes:** behind the window, the network sees only the tracks inside it. The window is twice the GTT
  track-vertex association cuts, around the OT-only vertex.
- **Occupancy (measured):** TTbar, 7,200 processor-events (800 events × 9 sectors); H→ττ, 3,150.

  | | TTbar | H→ττ |
  |---|---|---|
  | all tracks per processor per event: mean / 99.9 % / max | 20.8 / 53 / 59 | 19.3 / 43 / 50 |
  | inside the window: mean / 99 % / 99.9 % / max | 6.8 / 21 / 27 / 42 | 5.4 / 16 / 22 / 27 |

- **The design it implies (my choice):**
  - a buffer of N in-window tracks per processor per event, filled in arrival order;
  - the tracks beyond N are truncated: they leave with their OT values, without network outputs.
- **How often it truncates (measured):**

  | N | TTbar: processor-events truncated / in-window tracks lost | H→ττ |
  |---|---|---|
  | 16 | 3.4 % / 1.9 % | 0.8 % / 0.4 % |
  | 24 | 0.25 % / 0.14 % | 0.06 % / 0.02 % |
  | 32 | 0.01 % / 0.02 % | 0 / 0 |
  | 48 | 0 / 0 | 0 / 0 |

  At 200 pileup on these samples only; busier events or higher pileup truncate more.

**DSPs with the window (estimated).** Tracks per clock = N / 108; DSPs = that × multiplications per track (provisioned
cluster slots).

| network | tracks per clock | DSPs | one VU13P | one VP1802 | four VP1802 | Gen 2 maximum, one device |
|---|---|---|---|---|---|---|
| fed OT track + vertex + clusters, 25k (49k), N = 32 | 0.30 | 14,642 | misses by 1.19 | misses by 1.02 | fits (0.26) | misses by 1.9 |
| the same, N = 24 | 0.22 | 10,982 | fits (0.89) | fits (0.77) | fits (0.19) | misses by 1.4 |
| fed OT track + vertex + clusters, 56k (128k), N = 32 | 0.30 | 37,938 | misses by 3.1 | misses by 2.6 | fits (0.66) | misses by 5.0 |
| the same, N = 24 | 0.22 | 28,454 | misses by 2.3 | misses by 2.0 | fits (0.50) | misses by 3.7 |
| fed OT track + vertex + clusters, 116k (233k), N = 32 | 0.30 | 68,985 | misses by 5.6 | misses by 4.8 | misses by 1.20 | misses by 9.1 |
| fed OT track + vertex + clusters, 1.1M (3.4M), N = 32 | 0.30 | 1.01 M | misses by 82 | misses by 70 | misses by 17.5 | misses by 132 |
| fed the refit's outputs (on top of the refit), N = 32 | 0.30 | 14,945 | misses by 1.22 | misses by 1.04 | fits (0.26) | misses by 2.0 |
| fed OT track + vertex only, N = 32 | 0.30 | 13,905 | misses by 1.13 | fits (0.97) | fits (0.24) | misses by 1.8 |
| Kalman refit, 8 updates, N = 32 | 0.30 | 244 | fits (0.02) | fits (0.02) | – | fits (0.03) |

- **Reading:** the window makes the smallest network a one-device question at N = 24-32, instead of 6.6 devices.
- **What it does not change:** the arithmetic per track. The next factors must still come from the forms of
  sections 5-6: fixed slots, low precision, LUT multipliers.
- **The window search:** it can run before the window on all tracks (1,294 DSPs at link capacity) or after it on the
  windowed ones (199 DSPs at N = 32). Running it before lets it use the microsecond before the vertex arrives.

## 4. Window search and clusters inside the SmartPixels system

Clusters never reach the track-finding processors. The window search runs where the clusters are, in the SmartPixels
system, on the tracks it receives.

- **Load (measured):**
  - 73.4k clusters per event at 200 pileup, i.e. about 8.2k per phi sector (all 8 surfaces);
  - inside some ±4-width window of a prompt OT track, about 420 per sector (3,743 per event over 30 events);
  - per track at most 22 candidates at IL1 in 90 % of windows (±4 widths), mean 13.
- **Per track (estimated, provisioning 32 candidates at IL1 and 16 on each other surface):**
  - a helix prediction per surface, about 12 multiplications with a lookup table for asin;
  - normalised residuals for every candidate (4 multiplications each);
  - a small sorting network to keep the nearest few;
  - that comes to about 670 multiplications, ~1,300 DSPs at capacity.
- **Memory (estimated):**
  - the sector's clusters at about 64 bits each are 0.5 Mbit, i.e. 15 BRAM36 per copy, about 45 with
    triple buffering;
  - reading 144 candidates per track at 1.93 tracks per clock needs about 280 cluster reads per clock, so 140 or more
    dual-port banks, organised by surface and phi bin;
  - about 150-300 BRAM36 (or the UltraRAM equivalent) in all.
- **Unknown (a question about the SmartPixels system, not about the track finder):**
  - how clusters are organised and addressed inside the SmartPixels system for a window lookup by track: binning by
    module, by phi or z bin, or by sensor region;
  - the depth of the per-bin buffers, and the truncation;
  - whether the cluster words carry angles at the bit widths of the quantization scenarios.

  The estimate above assumes a phi × z binned store per surface and sector.

**Another architecture, not costed.** The only design in which one processor sees stubs and clusters together is the
jointFit variant: a new SmartPixels joint track-finding processor that replaces today's track-finding processors. It is
a separate, replacement architecture and is not costed or folded in here; in all cases studied, today's processors send
finished tracks to the SmartPixels system.

## 5. Operations that are not hardware-friendly as they stand, and the standard replacements

| operation (where) | problem | standard replacement |
|---|---|---|
| softmax over clusters (gates, attention pooling, self-attention) | exp and division | exp lookup table, one sum, reciprocal lookup table, multiplies (the hls4ml softmax) [S8]; or sigmoid gates without normalisation; or max-pooling |
| self-attention among clusters (1.1M and 56k networks) | K² score products, softmax per query | drop it (the 25k form), or one message round with a single pooled query (the 116k form), or a small fixed K |
| variable number of clusters | hardware provisions slots | fixed slots per surface with a valid bit (the reduced models already cap at 27), padded and masked |
| LayerNorm (transformer blocks) | mean, variance, square root, division per token | fold into the weights (batch-norm style) after training, or a reciprocal-square-root lookup table [S8] |
| GELU | erf / tanh | ReLU, or a lookup table |
| covariance outputs: exp(ln σ), 0.98 · tanh(·) | transcendental functions | lookup tables; or output ln σ directly as the word the downstream consumer reads |
| input features: residual / width, u / r, pulls, d0 / σ | divisions | multiply by reciprocals stored per surface and pT bin, or per cluster from a lookup table |
| helix extrapolation: asin, atan2 | transcendental functions | small-angle polynomials or lookup tables, as the track-finder firmware does |
| nearest-K selection | sorting | a small bitonic network per surface |
| 32-bit floating point | cost | fixed point after quantization-aware training (6-10 bits) [S9] |

## 6. Hardware-compatible forms worth trying next (not trained now)

1. **Fixed slots per surface, a small shared per-cluster network, sum and max pooling, then a small MLP.**
   - *Why:* no softmax, no attention, cost linear in the slots.
   - *Caution:* in development the flat fixed-slot MLP failed (z0 stalled near 600 µm). Keep the track conditioning
     of each cluster and a learned per-surface combination.
2. **Quantization-aware training at 6-8 bits** [S9].
   - *Why:* moves multipliers to LUTs or packed DSPs, a factor 2-3 in DSPs.
   - *Effect at mean occupancy:* the 25k network's LUT form (0.48 M LUTs) would fit easily.
3. **BDT-based cluster scoring** (conifer, as the deployed track heads use).
   - *Why:* per surface, a small BDT scores each window cluster as the track's own. BDTs cost comparisons, not
     multiplications, and are already in L1 [S10].
   - *Pairing:* the best cluster per surface then feeds either a fixed linear combination or the Kalman update.
4. **Hybrid: the Kalman refit for d0 / z0 plus a small classifier on the window clusters for the origin
   probabilities.**
   - *Why:* the fit gets the cross-surface consistency for about 800 multiplications.
   - *Measured gain:* the network fed the refit's outputs and clusters shows the clusters carry heavy-flavour
     information beyond the refit (+0.05 per track, +0.034 in jets).
   - *Size:* the classifier could be a BDT or an MLP like the 25k network on fixed slots.
5. **Distil to the Kalman filter's hit choice.**
   - *Why:* use the network offline to tune the refit's candidate ranking; nothing new online.

## Sources

- [S1] T. Schuh, "CMS Phase-2 Trigger Upgrade Using a track finder at Level-1", 2 March 2023,
  https://indico.desy.de/event/36972/contributions/135042/attachments/80493/105230/CMSTrackTrigger.pdf (slides 8, 10, 19,
  21; text read from the PDF).
- [S2] T. James et al. (CMS), "Level-1 Track Finding with an all-FPGA System at CMS for the HL-LHC", arXiv:1910.12668
  (2019), https://ar5iv.labs.arxiv.org/html/1910.12668.
- [S3] XCVU13P attributes (LUT, FF, BRAM, UltraRAM, DSP, transceivers): https://boards.fpgadeveloper.com/boards/AXVU13P
  (a board vendor's page).
- [S4] AMD UltraScale+ FPGA product selection guide (VU13P column: 1,728K LUT, 3,456K FF, 94.5 Mb block RAM; read
  through search summaries, the PDF timed out): https://www.mouser.lt/pdfDocs/ultrascale-plus-fpga-product-selection-guide.pdf.
- [S5] iWave, Versal Premium VP1802 system on module ("up to 7,352K logic cells and 3,360K LUTs"; "472 AI Engine tiles
  ... in VP2502 & VP2802"): https://iwave-global.com/product/versal-premium-vp1802-system-on-module/.
- [S6] AMD Versal Premium Series page (14,352 DSP engines for the VP1802, read through a search summary only):
  https://www.amd.com/en/products/adaptive-socs-and-fpgas/versal/premium-series.html.
- [S7] CNX Software, "AMD Versal Premium Gen 2 ..." (2024-11-14; family figures "up to"):
  https://www.cnx-software.com/2024/11/14/amd-versal-premium-gen2-soc-fpga-family-features-arm-cortex-a72-r5f-cores-high-end-fpga-fabric-pcie-gen6-cxl-3-1-interfaces/.
- [S8] "Low Latency Transformer Inference on FPGAs for Physics Applications with hls4ml", arXiv:2409.05207 (VU13P;
  softmax via exp and reciprocal lookup tables; LayerNorm with a 1/√ lookup table; latency tables); and "Ultra Fast
  Transformers on FPGAs for Particle Physics Experiments", arXiv:2402.01047.
- [S9] hls4ml, J. Duarte et al., "Fast inference of deep neural networks in FPGAs for particle physics", JINST 13
  (2018) P07027, arXiv:1804.06913 (the reuse factor and DSP-per-multiplication model; quantization). Cited from
  knowledge, not re-fetched.
- [S10] conifer (BDTs on FPGAs), used for the deployed track-quality heads in this project (heads_cmssw); general
  reference: S. Summers et al., "Fast inference of Boosted Decision Trees in FPGAs for particle physics", JINST 15
  (2020) P05026. Cited from knowledge, not re-fetched.
