# Ranking plus broken-line fit for initial track finding on the track-finding processors: results

Plan (written before any number): `PLAN.md` beside this file, with its deviations in section 10.
Code: `~/smartpixels/scratch_local/ot_tf_brgbl/`; outputs: `~/smartpixels/scratch_local/ot_tf_brgbl/out/`.
Marks: [M] measured on the canon_v5 AAAA files, [E] estimate, [L] looked up (source given).

Written 2026-11-25, 20:30 CST.

## Verdict: feasible

By the plan's declared rule (resources inside one Apollo at the 70 % LUT guide, latency inside the ~4 µs budget,
efficiency within 1 point of the hybrid at no more fakes), the ranking plus broken-line fit can do the initial track
finding on the track-finding processors from the hybrid's own prompt seeds. The numbers that carry it:

1. **Efficiency** for prompt particles on test TTbar 9, 10: **95.9 ± 0.1 % against the hybrid's 92.8 ± 0.1 %**
   (+3.05 ± 0.11 points), with **2.45 against 3.09 fake tracks** and **9.1 against 11.9 duplicate tracks per event**
   (50 trees × depth 3; operating point chosen on validation only). H→ττ: 96.0 against 93.3 %, 1.78 against 2.52
   fakes. Truncation explains little of the gap: with the hybrid's input caps this chain loses 0.1 point; the hybrid
   with its step caps off (emulated) gains 0.6.
2. **Seed rate**: 780 seeds per nonant-event at the 99.9 % point → **5 pipelines at 360 MHz (8 at 240 MHz)**, each
   with **46 forest instances** (slots summed over the 11 surfaces).
3. **Resources** for the part that replaces matching, track building, duplicate removal and the Kalman filter:
   **1.45M LUTs (42 % of the dual-VU13P Apollo) and 2,820 DSPs (11 %) at 360 MHz** with 50 × 3 forests in the
   high-cost LUT case (0.85M, 24 % in the low-cost case; 0.88M, 26 % with 20 × 3). At 240 MHz: 2.22M LUTs (64 %),
   4,512 DSPs (18 %).
4. **Latency**: about 3.0 µs end to end on the published step model against 3.9-4.6 µs for the hybrid-style chain
   on the same model (2.5-2.6 against 2.8-3.3 µs with the current firmware's merged steps) [E].

**Where it binds**: LUTs of the forest instances (seeds per clock × 46 slots). At 240 MHz with 50 × 3 forests in
the high-cost case the replacement alone takes 64 % of the Apollo; adding the seeding left in place (about 0.28M LUTs,
8 %, if the 28-sector tracklet 1.0 full-sector count of arXiv:1706.09225 Table 2 stands in for it [L, a stand-in])
puts it at about 72 %, just over the 70 % guide (marginal there); at 360 MHz, or with 20 × 3 forests, it is comfortable. DSPs, block RAM and
UltraRAM do not bind. The physics trade: better 1/R and φ0 than the hybrid, 8-12 % worse z0 and tan λ.

---

## 1. Seeds (stage 1) [M]

The hybrid's own eight prompt seed types, built by the copied CMSSW-checked tracklet emulation (`ot_chain.py`
CHAIN_VERSION 6 with its CMSSW_20_1 LUT dump), per nonant on every stub copy the DTCs deliver, with no truncation.

| sample | nonant-events | seeds per nonant-event: mean / 99 % / 99.9 % / largest | genuine / fake per nonant-event |
|---|---|---|---|
| sizing: TTbar 1, 2, 3, 5, 7, 8 | 5,400 | 307 / 570 / 780 / 881 | 96 / 211 |
| test: TTbar 9, 10 | 1,800 | 320 / 579 / 733 / 775 | 98 / 222 |
| H→ττ 1-5 | 2,250 | 293 / 514 / 664 / 710 | 90 / 204 |

- By seed type (sizing sample, mean / 99.9 %): L1L2 154 / 384, L3L4 49 / 145, L1D1 35 / 159, D1D2 19 / 66,
  L2L3 15 / 77, L5L6 15 / 60, L2D1 13 / 83, D3D4 9 / 41.
- With the hybrid's own input caps the mean is nearly the same (306 against 307), but the busiest nonant-events lose
  about 10 % of their seeds (99.9 % point 698 against 780). What that costs in efficiency is in section 5b (0.1 point
  for this chain).
- Prompt particles (in time, pT > 2 GeV, |η| < 2.4, |z0| < 15 cm, |d0| < 1 cm, ≥ 4 stubs on ≥ 4 surfaces) with at
  least one genuine seed: 98.7 % (99,861 particles); the hybrid's L1TTrack finds 92.5 % of the same particles.
- **Builder check:** 97.8 % of the hybrid's tracks have exactly their seed-layer stub pair among the builder's seeds of
  their seed type in their sector (96-99 % per type, all samples alike). The plan's material threshold was 90 %.

## 2. Projections, windows and slots (stage 2) [M]

- Crossings at the module edges read from the stub positions; every crossed surface other than the two seed
  surfaces is searched: 4.0 crossings per seed on average (validation).
- **Windows (after deviation 2 in the plan):** per seed type, surface, |η| bin of 0.2 and pT class of the seed, the
  99 % point of each residual of the own stubs of prompt particles (training TTbar 1, 2, 3, 5, 7). Typical
  half-widths in r-φ: 1-5 mm for inward and short projections (L2L3 → L1 1.2 mm, D3D4 → D1-D5 0.6-1.8 mm), up to
  several cm for L1L2 → L5, L6 and the far discs at low pT (the two-stub curvature error times the lever arm).
- **Containment on validation** (prompt particles, own stub available in the nonant): 96.2 % over all surfaces
  (94.4 % L3 to 97.5 % L2; L1L2 seeds 94.3 %, the others 96.2-98.0 %). Below the 99 % target, kept (deviation 3).
- **Slots** (smallest number with at most 0.1 % of own stubs lost to overflow on training files):

| surface | L1 | L2 | L3 | L4 | L5 | L6 | D1 | D2 | D3 | D4 | D5 | sum |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| slots | 7 | 5 | 3 | 3 | 4 | 5 | 3 | 4 | 4 | 5 | 3 | **46** |
| candidates per crossing, mean / 99 % / 99.9 % (validation, all seeds) | 1.24 / 8 / 13 | 0.71 / 5 / 8 | 0.33 / 3 / 6 | 0.55 / 5 / 12 | 0.64 / 7 / 17 | 0.63 / 7 / 14 | 0.58 / 4 / 10 | 1.15 / 11 / 19 | 0.98 / 8 / 13 | 1.34 / 10 / 15 | 0.76 / 4 / 7 | |
| crossings with more candidates than slots | 1.2 % | 0.7 % | 0.5 % | 2.2 % | 2.1 % | 1.5 % | 1.5 % | 6.1 % | 3.8 % | 5.1 % | 2.0 % | |

- Overflow cost on validation: own stubs lost to the slot cap 0.02-0.10 % per surface.

## 3. Rankers (stage 3) [M]

One forest per surface (11), applied to every slot, 19 inputs (residuals, normalized residuals and distance, slot
rank, window count, bend residual against the seed's curvature, module PS / tilted flags, stub r and |z|, the seed's
four parameters, its type and its two stubs' bend residuals); no truth input (names screened). Trained on all seeds of
the training files (fake seeds' candidates all labelled not own), at most 800,000 candidates per surface.

| forest | split nodes per forest | top choice is the own stub (validation, prompt seeds, own stub in the slots) | nearest candidate is the own stub | fake seeds whose top score passes 0.1 |
|---|---|---|---|---|
| 50 trees × depth 3 | 326-349 | 97.7 % (L1) to 99.7 % (L3); discs 98.6-99.3 % | 90.7-98.8 % | 11-35 % per surface |
| 20 trees × depth 3 | 137-140 | 97.4 % (L1) to 99.6 % (L3); discs 97.9-99.2 % | (same) | 16-51 % per surface |

- The forests matter most where the windows are crowded: L1 (+7 points over the nearest candidate), L2 (+4.7), D4
  (+3.1), L6 (+2.5).

## 4. Fit model calibration [M]

The broken-line model with the nominal material and sensor errors gave pull cores of 1.1-1.7. The declared scale fit
(`calib.py`, 3,002 training tracks, prompt particles with |d0| < 50 µm) chose OT material × 2.0, sensor errors × 1.25,
inner material × 1.0. After it: pT 2-4 GeV pull cores φ0 1.18, tan λ 1.37, z0 1.04, χ² / ndf against expectation
0.84; pT ≥ 10 GeV 1.13, 0.90, 0.88, 1.00. The OT scale of 2 agrees with the φ-averaged PS module material (4.2 % per
crossing against the 1.85 % module-centre value, D121 cross-check of 2026-09-23); the 1/R pulls (1.4-1.7) carry the
field-map scale of the particle's 1/R and are not used.

## 5. The chain against the hybrid's L1TTrack [M]

**Terms of the comparison.**
- Same events, same particle definition for both chains: prompt particle = in time, charged, pT > 2 GeV,
  |η| < 2.4, |z0| < 15 cm, |d0| < 1 cm at the point of closest approach, credited on ≥ 4 OT stubs on ≥ 4 surfaces
  (L1TrackNtupleMaker's OT-only rule). A track belongs to a particle by the same nano-only TTTrackAssociator rule
  (the unique particle credited on ≥ n − 1 of the n stubs, either cluster; ≥ 2 stubs with no credit veto), applied to
  both chains' stub lists. Fake = an output track with no particle; duplicate = every further track of a particle
  already found.
- **The operating point was picked on validation (TTbar 8) only**, by the declared rule (highest efficiency at fake
  tracks per event no higher than the hybrid's on that file), and frozen: score threshold 0.5, price 25 per skip,
  χ² / ndf < 20, for both forest sizes. Test: TTbar 9, 10 (200 events); second test: H→ττ 1-5 (250 events).
- The grid's edge: the chosen threshold (0.5) and price (25) are the grid's largest and smallest values, so a wider
  grid might do somewhat better; the grid was declared before and was not widened.
- **Truncation.** The hybrid's L1TTrack is the production output with all its truncations on (DTC truncation, input
  router 156, VM router 108 and 128, 15 stubs per VM bin, TrackletProcessor 108 steps and 127 tracklets, projection
  calculator 108, match processor 108, track builder 108, duplicate-removal input 108 and 32 comparators). This chain
  runs without truncation by construction: it is sized at the 99.9 % point (section 7). The same comparison with the
  hybrid's input caps applied to this chain is in section 5b.
- Errors: event bootstrap (200 draws), paired (both chains on the same resampled events).

**Efficiency, fakes and duplicates.**

| sample | chain | efficiency | fake tracks per event | duplicate tracks per event | tracks per event |
|---|---|---|---|---|---|
| validation TTbar 8 | hybrid L1TTrack | 92.23 ± 0.30 % | 2.86 ± 0.23 | 12.05 ± 0.68 | 188.1 |
| | this chain, 50 trees × depth 3 | 95.40 ± 0.15 % | 2.06 ± 0.16 | 9.19 ± 0.34 | 200.5 |
| | this chain, 20 trees × depth 3 | 95.25 ± 0.16 % | 2.65 ± 0.18 | 10.01 ± 0.33 | 201.2 |
| **test TTbar 9, 10** | hybrid L1TTrack | **92.81 ± 0.14 %** | **3.09 ± 0.18** | **11.91 ± 0.37** | 190.9 |
| | this chain, 50 × 3 | **95.85 ± 0.11 %** | **2.45 ± 0.17** | **9.09 ± 0.26** | 204.0 |
| | this chain, 20 × 3 | 95.67 ± 0.12 % | 2.92 ± 0.21 | 9.91 ± 0.26 | 204.5 |
| **H→ττ 1-5** | hybrid L1TTrack | **93.30 ± 0.14 %** | **2.52 ± 0.14** | **9.85 ± 0.25** | 173.5 |
| | this chain, 50 × 3 | **96.03 ± 0.10 %** | **1.78 ± 0.10** | **8.19 ± 0.19** | 185.6 |
| | this chain, 20 × 3 | 95.86 ± 0.10 % | 2.21 ± 0.13 | 8.85 ± 0.21 | 186.1 |

Paired differences, this chain minus the hybrid (test TTbar / H→ττ):
- 50 × 3: efficiency +3.05 ± 0.11 / +2.73 ± 0.11 points; fakes −0.64 ± 0.17 / −0.74 ± 0.12 per event; duplicates
  −2.83 ± 0.38 / −1.66 ± 0.22 per event.
- 20 × 3: efficiency +2.86 ± 0.11 / +2.56 ± 0.10 points; fakes −0.17 ± 0.18 / −0.31 ± 0.13; duplicates −2.00 ± 0.37 /
  −1.00 ± 0.23.
- Without the ≥ 4-stub rule in the denominator (all prompt particles in the acceptance): 79.3 % against 76.7 % (test).

**Efficiency against pT and |η|** (test TTbar; H→ττ alike within 1 point):

| pT [GeV] | 2-3 | 3-5 | 5-10 | 10-20 | 20-50 | ≥ 50 |
|---|---|---|---|---|---|---|
| hybrid | 92.2 | 94.0 | 93.7 | 93.9 | 94.0 | 93.1 |
| 50 × 3 | 96.0 | 95.8 | 95.0 | 94.3 | 97.0 | 96.6 |
| 20 × 3 | 95.8 | 95.7 | 95.0 | 94.5 | 97.3 | 95.4 |
| error (each chain) | 0.1-0.2 | 0.2 | 0.5 | 0.9-1.0 | 0.9-1.6 | 2-3 |

| \|η\| | 0-0.4 | 0.4-0.8 | 0.8-1.2 | 1.2-1.6 | 1.6-2.0 | 2.0-2.4 |
|---|---|---|---|---|---|---|
| hybrid | 92.4 | 92.1 | 90.6 | 92.6 | 94.5 | 95.3 |
| 50 × 3 | 97.1 | 96.6 | 94.3 | 93.6 | 96.4 | 97.2 |
| 20 × 3 | 96.9 | 96.4 | 93.9 | 93.4 | 96.4 | 97.2 |

The gain is largest at low pT and in the central barrel; the barrel-disc transition (0.8-1.6) gains least.

**Resolutions** on the prompt particles both chains find (test TTbar, 31,390 particles; core = half the 16-84 %
interval, 95 % = half the 2.5-97.5 % interval):

| parameter | hybrid core / 95 % | 50 × 3 core / 95 % | difference (50 × 3 − hybrid), core / 95 % |
|---|---|---|---|
| 1/R [1e-5 / cm] | 7.34 / 23.0 | 6.88 / 21.2 | −0.47 ± 0.06 / −1.79 ± 0.22 |
| φ0 [mrad] | 3.46 / 9.87 | 1.48 / 5.65 | −1.98 ± 0.03 / −4.22 ± 0.13 |
| tan λ [1e-3] | 7.14 / 29.5 | 8.00 / 31.4 | +0.87 ± 0.06 / +1.9 ± 0.3 |
| z0 [mm] | 2.11 / 7.08 | 2.28 / 7.69 | +0.17 ± 0.02 / +0.60 ± 0.07 |

- 20 × 3 gives the same widths within 0.01-0.06 of the 50 × 3 values. H→ττ: the same pattern (1/R −0.48, φ0 −2.08 mrad,
  tan λ +0.98e-3, z0 +0.18 mm in the core).
- The hybrid's φ0 core of 3.5 mrad is larger than I expected; it is the same per charge (3.59 / 3.60 mrad, with
  charge-odd medians of ±0.5 mrad), so it is not a sign error; it was not investigated further.
- This chain's z and tan λ are 8-12 % worse: its coefficient sets are averages over bins (84 % of tracks on sets
  from ≥ 20 training tracks, the rest on sets computed at the bin centre), and the tan λ pull core is 1.37 at low pT.

## 6. Latency and resources per track-finding processor

**What is replaced and what stays.** The seeding stays as it is: input router, VM router and the
TrackletProcessors (tracklet engines and calculators), whose seeds this chain takes. This chain replaces everything
after the seeding: projection calculators, match processors, track builders, duplicate removal and the Kalman
filter. The numbers below are for the replacement only.

**Architecture (fixed latency, no queues) [E].** As in every hybrid step, the seeds of one event are read from the
seeding step's memories over one 450 ns period, P per clock, into P identical pipelines; each pipeline takes one
seed per clock and holds forests for all 11 surfaces (any seed type can arrive). P = ⌈seeds at the 99.9 % point
(780) / clocks per period⌉: **8 at 240 MHz (108 clocks), 5 at 360 MHz (162 clocks)** [M seeds, E sizing]; 9 and 6
would cover the largest event seen (881). On test, the sized capacity is never exceeded (largest 775).

**Per-pipeline stages and clocks** [E, on the SmartPixels basis: `TRAINING_STUDY.md` "Stages per unit at 360 MHz"
rows 5, 6 / 9, 10, and the latency rules of `ALGORITHM.md` section 11: multiply stage 3, adder level / compare /
mux 1, choice-tree level 2, memory read 2]:

| stage | clocks at 360 MHz | at 240 MHz | DSPs per pipeline | LUTs per pipeline |
|---|---|---|---|---|
| seed read from the seeding memories, mux | 3 | 3 | 0 | small |
| projection to 11 surfaces, stub fetch from the per-surface stores, differences at each stub's position, bend prediction, keep the nearest 3-7 per surface (46 slots) | 29-41 | 19-27 | 110 (projection, 10 per surface) + 138 (3 per slot: differences, bend) | 58k (1.25k per slot) |
| ranking: 46 forest instances | 20-23 (50 × 3), 17-21 (20 × 3) | 13-15, 11-14 | 0 | 46 × 4.1k = 190k (50 × 3), 46 × 1.67k = 77k (20 × 3) [12 LUTs per trained split node, M nodes: 326-349 / 137-140] |
| top and second per surface (comparator tree over ≤ 7), least certain surface | 6 (+8 for the second base fit, in parallel) | 4 | 0 | few k |
| fit and choice: coefficient-set read, z = P x and χ² for two base fits, the single-surface removals by subtraction, choice over ≤ 12 options, every option's parameters in parallel, mux | 44-50 | 30-34 | 316 (at the 99.9 % fit size: 8 coordinates, 5 surfaces [M]) | 10k |
| output | 2-4 | 2-3 | 0 | small |
| **pipeline total** | **104-127 clocks = 0.29-0.35 µs** | **71-86 clocks = 0.30-0.36 µs** | **564** | **≈ 260k (50 × 3), ≈ 145k (20 × 3)** |

**Duplicate removal** [E]: a step of its own, like the hybrid's: the accepted tracks of an event (99.9 % point 175 per
nonant-event [M], largest 185) are read over one period, **two per clock** (one per clock would truncate at 360 MHz),
against a bank of 64 kept-track cells (99.9 % point of output tracks 55 [M]); each comparison is 13 × 13 stub-index
equalities and a count: about 0.8k LUTs per cell and input, 0.1-0.16M LUTs in all, latency one period + about 10
clocks.

**Memory** [E]: per-surface stub stores (≤ 492 stub copies per surface and nonant-event, largest seen [M]): one
512-deep block RAM per surface, two per pipeline for neighbouring cells, two events in flight: 44 block RAM per
pipeline. Coefficient sets: 1,730 from training tracks plus about 6,100-6,250 computed at bin centres were addressed
per file [M], about 2.2 kb each (K, P and the per-surface removal terms at ≤ 8 coordinates): about 61 UltraRAM per
copy, one copy per pipeline (two reads per seed, the two base fits). Window, bend and slot tables: about 10 block
RAM per pipeline.

**Totals per track-finding processor (dual-VU13P Apollo: 3,456k LUTs, 24,576 DSPs, 5,376 block RAM, 2,560
UltraRAM)** [E; LUTs in the high-cost case of 12 LUTs per split node, low-cost case (1.5 per node + 20 per tree) in
brackets]:

| clock | forests | pipelines | LUTs (% of the Apollo) | DSPs | block RAM | UltraRAM |
|---|---|---|---|---|---|---|
| 240 MHz | 50 × 3 | 8 | 2.22M, 64 % (1.26M, 36 %) | 4,512 (18 %) | ≈ 430 (8 %) | ≈ 490 (19 %) |
| 240 MHz | 20 × 3 | 8 | 1.32M, 38 % (0.93M, 27 %) | 4,512 (18 %) | ≈ 430 (8 %) | ≈ 490 (19 %) |
| 360 MHz | 50 × 3 | 5 | 1.45M, 42 % (0.85M, 24 %) | 2,820 (11 %) | ≈ 270 (5 %) | ≈ 305 (12 %) |
| 360 MHz | 20 × 3 | 5 | 0.88M, 26 % (0.64M, 19 %) | 2,820 (11 %) | ≈ 270 (5 %) | ≈ 305 (12 %) |

(The LUT totals include the duplicate removal and 10k per pipeline of fit and choice logic.)

**End-to-end latency** [E, against the published tracklet latency model, arXiv:1910.09970 Table 2, 9 sectors, 18
time slices, 240 MHz, steps of one 450 ns period each, links 150 ns]:

| | hybrid-style chain, published model [L] | with the Kalman filter in place of the tracklet fit [E] | this chain [E] |
|---|---|---|---|
| input link, VM router, tracklet engine, tracklet calculator | 154 + 467 + 471 + 529 = 1,621 ns | 1,621 ns | 1,621 ns (the same steps) |
| projection router, match engine, match calculator | 471 + 475 + 517 = 1,463 ns | 1,463 ns | — |
| track fit / Kalman filter | 558 ns (linearised χ² fit) | 894 ns (Kalman filter, 7 layers, 360 MHz; Schuh 2023, slide 19 [L]) | — |
| duplicate removal | 25 ns (streaming) | 25 ns (a full period in the hybrid's merge form: +450) | — |
| this chain's step (one period + pipeline) | — | — | 740-805 ns |
| this chain's duplicate removal (one period + 10 clocks) | — | — | 475 ns |
| output link | 154 ns | 154 ns | 154 ns |
| **total** | **3.92 µs** | **4.16-4.61 µs** | **2.99-3.06 µs** |

- The current firmware merges tracklet engine and calculator into one TrackletProcessor step, and the projection
  router, match engine and match calculator into one MatchProcessor step (arXiv:2110.02826 §3). The first merge
  shortens both chains alike (about one period); the second only the hybrid (about two periods). On that reading the
  hybrid with its Kalman filter is about 2.8 µs (streaming duplicate removal) to 3.3 µs (a full-period merge step), and
  this chain about 2.5-2.6 µs: about 0.2-0.7 µs shorter, not more. The step-level numbers above are a model, not a
  measurement of either firmware. The budget is about 4 µs for track
  finding and fitting (arXiv:1910.09970 §1; arXiv:1910.12668 p. 2) [L].
- Published hybrid resources [L], for scale: the tracklet 2.0 full sector on a VU7P (arXiv:1910.09970 Table 4):
  1,108 18-kb block RAM, 200 UltraRAM, 1,696 DSPs, 4.55 Mb distributed RAM ("about 2,000 DSPs, 2,800 18-kb block RAM,
  2.5 Mb of LUT RAM and adequate LUT resources", §5); the Kalman filter of the track finder: 1 % of the LUTs, 6 % of
  the block RAM and 3 % of the DSPs of a VU13P (Schuh 2023, slide 19). The LUT count of the hybrid's matching steps,
  which this chain replaces, is not published in these sources (the 28-sector tracklet 1.0 full sector: 279,733 logic
  and 151,191 memory LUTs, arXiv:1706.09225 Table 2).

## 5b. How much of each chain's efficiency is truncation [M]

Added at the coordinator's request; no choice depends on it.

**This chain with the hybrid's input caps.** The seeds rebuilt with the hybrid's input caps (input router 156 per DTC
link, VM router 108 and 128, 15 stubs per tracklet-engine and match-engine bin), and the projections offered only the
stub copies the hybrid's match-engine memories keep; the same forests, tables and operating point:

| sample | chain | no caps | with the hybrid's input caps |
|---|---|---|---|
| test TTbar 9, 10 | 50 × 3 | 95.85 ± 0.11 %, 2.45 fakes, 9.09 duplicates per event | 95.76 ± 0.11 %, 2.44 fakes, 9.04 duplicates |
| | 20 × 3 | 95.67 ± 0.12 %, 2.92, 9.91 | 95.57 ± 0.12 %, 2.90, 9.86 |
| H→ττ 1-5 | 50 × 3 | 96.03 ± 0.10 %, 1.78, 8.19 | 95.98 ± 0.10 %, 1.78, 8.22 |
| | 20 × 3 | 95.86 ± 0.10 %, 2.21, 8.85 | 95.80 ± 0.10 %, 2.21, 8.87 |

With the caps this chain is still +2.95 ± 0.10 points above the hybrid on test TTbar (+2.68 ± 0.10 on H→ττ), with
0.65 ± 0.17 (0.74 ± 0.12) fewer fake tracks per event.

**The hybrid with its step caps off.** The copied hybrid emulation (`ot_chain.py`: seeding, match processors clock by
clock, track builders, merge duplicate removal, the ported Kalman filter) on the test TTbar events, with this study's
particle definition and track-to-particle rule. "Caps off" lifts the step caps (input router, VM router, match
processor, track builder, duplicate-removal input and comparators) but keeps the fixed memory sizes; the
TrackletProcessor 108-step / 127-tracklet and projection-calculator caps are not emulated in either run.

| test TTbar 9, 10 (34,081 prompt particles) | efficiency | fake tracks per event | tracks per event |
|---|---|---|---|
| production L1TTrack | 92.81 % | 3.09 | 190.9 |
| emulated hybrid, caps on | 92.87 % | 3.13 | 191.1 |
| emulated hybrid, caps off | 93.46 % | 3.62 | 190.9 |

So the hybrid's step caps cost it about 0.6 points of efficiency (with 0.5 fewer fakes per event); the emulation with
caps on reproduces the production efficiency to 0.06 points. Against the hybrid without its step caps this chain is
still about 2.4 points higher with 1.2 fewer fake tracks per event. Most of the difference is the algorithm (seeds
followed to every crossed surface with ranked candidates and a fit choice), not truncation.

## 7. Choices made, each with its alternative

| choice | alternative | why |
|---|---|---|
| seeds from the copied, CMSSW-checked hybrid seeding emulation (exact LUTs, integer gates) | a float re-implementation of the tracklet cuts | reproduces 97.8 % of the hybrid's surviving seeds exactly |
| every crossed surface is searched (crossings from the stub positions) | only the hybrid's wired projection targets | more crossings at no extra forests (a pipeline holds forests for all 11 surfaces anyway) |
| one generic pipeline type (any seed type, forests for 11 surfaces) | pipelines specialised by seed family | simpler routing; specialised pipelines would need fewer instances each but more pipelines after rounding |
| one step (windows from the seed, as the hybrid's projections) | two steps (re-project after a first fit) | the declared rule: two steps only if a surface needed more than 8 slots; the most was 7 (L1) |
| windows: 99 % of prompt particles' own stubs per direction (deviation 2) | the planned 1.1 × 99.5 % of all genuine seeds | the planned rule grew with pT (displaced particles), to 20-24 cm in r-φ |
| fit: the seed's error modelled from its two stubs (shared noise and scattering with the residuals) | SmartPixels' independent empirical prior | a two-stub seed is not independent of the scattering seen by the projected stubs |
| options: top on every surface, the second on the least certain surface, at most one skip (≤ 2 × (1 + n) options by subtraction) | SmartPixels' pairs (top or skip on one pair, top / second / skip on another) | the OT track has 2-5 projected surfaces, not two pairs; the measured fit size is ≤ 8 coordinates on ≤ 5 surfaces |
| duplicate removal: share ≥ 3 stubs, keep by the hybrid's seed rank, then more stubs, then lower χ² / ndf; no merge, no refit | the hybrid's merge of stub lists and a refit | no second fit pass (latency, DSPs); duplicates already fall from 11.9 to 9.1 per event |
| operating point (score threshold 0.5, price 25, χ² / ndf < 20) by the declared validation rule | the grid's other points (the frontier is in `out/pick_n50_ttbar_f08.json`) | chosen at the hybrid's validation fake rate; the chosen threshold and price are grid edges |
| 50 × 3 forests recommended | 20 × 3 (−0.15 ± 0.05 points, +0.59 ± 0.12 fakes per event on validation; 40 % fewer LUTs) | the declared forest-size rule (2.8 paired errors apart) |
| LUT costs at 12 LUTs per trained split node (high-cost), low-cost case beside it | a synthesis | no build tools; the SmartPixels basis |

## 8. Deviations from the plan

All are recorded in `PLAN.md` section 10, each before the numbers it affects: (1) windows, slots and labels use the
stub's inner cluster; (2) windows resized on prompt particles at 99 % (the planned rule grew with pT); (3) containment
96 % instead of ≥ 99 % (minor, kept); (4) the declared material and noise scale fit (OT material × 2, noise × 1.25);
(5) a lane-guard incident: two training steps ran on after the guard stopped their wrapper (outputs deterministic,
kept; wrappers fixed); (6) two more guard stops at 1.41 GB in the final job, each followed by a fix and a rerun, with
one partial output kept under a new name; (7) the truncation comparisons of section 5b, added at the coordinator's
request; (8) the forest-size rule outcome. Not done: the optional 5-parameter fit; per-track coefficients as a
reference on the test files.

## 9. Files

- Plan and deviations: `~/smartpixels/doc-archive/ot-track-finding-br-gbl/PLAN.md`; this file: `RESULTS.md` beside it.
- Code (`~/smartpixels/scratch_local/ot_tf_brgbl/`): `seeds.py` (stage 1, uses the copied `hybrid/ot_chain.py`,
  `ot_dtc.py`, `cmssw_kf.py`, `luts/`), `seeds_report.py`, `own_resid.py` and `windows.py` (windows and bend table),
  `cands.py` and `slots.py` (stage 2), `rankers.py`, `rank_report.py` (stage 3), `fitmodel.py`, `calib.py`,
  `fittables.py` (stage 4), `chain.py` (choices, fit, options, duplicate removal, metrics), `pick.py`, `evaluate.py`,
  `size_cmp.py`, `hybrid_emul.py`, `cost.py`; lane wrappers `run_rest.py`, `run_both.py`, `childwrap.py`, `seq.py`,
  `multi.py`.
- Outputs (`~/smartpixels/scratch_local/ot_tf_brgbl/out/`): `stage1_report.json`, `slots.json`, `calib.json`,
  `rank_report_n50.json`, `rank_report_n20.json`, `scan_n50_ttbar_f08.json`, `pick_n50_ttbar_f08.json` (and n20),
  `eval_val.json`, `eval_test.json`, `eval_test_htt.json`, `evalcaps_test.json`, `evalcaps_test_htt.json`,
  `hybemul_ttbar_f09.json`, `hybemul_ttbar_f10.json`, `size_cmp_val.json`, `cost.json`; per-file seeds, candidates,
  scores and final records; the forests `rk_n50_S*.json`, `rk_n20_S*.json`; the coefficient tables `fittab.pkl`.

---

# Phase 2 (2026-11-25, from 22:10 CST)

Plan: `PLAN.md`, "Phase 2 addendum" and "the physicist's answers" (each written before the numbers it governs),
deviations 9-18. Marks as above. Written Thu Nov 26 00:41 CST.

## Phase-2 answer

1. **Windows at 99 %.** The phase-1 96.2 % came from sizing each direction at 99 % separately (98 % jointly) and from
   genuine seeds credited through an outer cluster only (contained at 44 %). Sized as smallest-area rectangles at
   99.5 % joint containment on position-genuine seeds (the physicist's (c)), validation containment is 99.36 %
   (every surface ≥ 99.07 %). **Headline, test TTbar 9, 10, price 50, fake-matched on validation to the 4-parameter
   hybrid: 95.98 ± 0.12 % against 92.83 % (+3.15 ± 0.11 points), 2.48 against 2.65 fake and 9.97 against 11.90
   duplicate tracks per event**; H→ττ +2.87 ± 0.10 points with fewer fakes and duplicates. Resolutions against the
   like-for-like (4-parameter) hybrid: φ0 8 % better, 1/R 13 %, tan λ 12 %, z0 8 % worse.
2. **The price of 99 %:** 78 slots (46 in phase 1): L2L3 → D2 and L1L2 → D4 each need 16. Capping those two at 8
   costs nothing measurable (95.98 % again, 2.47 fakes) and saves 0.43M LUTs.
3. **The hybrid reference had a 5-parameter fit:** canon_v5's L1TTrack was produced with `promptHnpar=5` (d0 free);
   that, not a convention error, made its φ0 core 3.45 mrad. The emulated 4-parameter hybrid (1.59 mrad) is the
   headline reference; both are shown.
4. **Resources, stage by stage at the real clock (part C):** the hybrid runs VM router to track builder at 240 MHz
   and the input router plus everything from the track multiplexer on at 360 MHz. Published per-stage numbers exist
   only for the Kalman filter (stand-in) and the track-quality BDT; the tracklet full sector is published as a whole.
   This chain's replacement of stages 5-11 at 360 MHz: 2.32M LUTs (67 %) with 50 × 3 forests and 78 slots, 1.89M (55 %)
   with D2 / D4 at 8, 1.35M (39 %) with 20 × 3; with the seeding upper bound, 79 % / 66 % / 51 % of the Apollo
   (70 % guide). The replaced span is ≈ 1.2-1.3 µs against ≈ 2.5-3.0 µs on the same step model.
5. **Displaced seeds:** the hybrid's front end ported to Python (all 15 dumped VM tables bit-identical; closure 99.96 %
   of the triplets behind L1TExtTrack kept, 99.2 % of its triplet tracks reproduced) gives the real rate: 595 seeds per
   nonant-event on average, 2,588 at 99.9 %, 6 % genuine. A seed filter (50 × 3) keeps 98 % of the displaced
   particles' genuine seeds at 73 per nonant-event (349 at 99.9 %): **3 pipelines at 360 MHz instead of 16-21**.
   Prompt + displaced seeds find **86.0 ± 0.9 % of the TTbar displaced particles against L1TExtTrack's 82.6 ± 0.9 %,
   with 15.2 against 60.4 fake tracks per event** (H→ττ 86.4 against 82.3 %), but the displaced-seed fit's d0, z0 and
   1/R are 30-70 % wider than the hybrid's 5-parameter Kalman filter. The displaced add-on costs ≈ 0.97M LUTs (28 %)
   with 50 × 3 forests, ≈ 0.56M (16 %) with 20 × 3; prompt + displaced fits the Apollo only with 20 × 3 forests
   (≈ 60-67 %).

## A. Windows at 99 % containment

### A1. Why phase 1 gave 96.2 % [M, validation TTbar 8, the phase-1 windows]

Two causes, nothing lost in the search itself (0.006 %):
- **The per-direction rule.** Each direction was sized at 99 % on its own, so the joint containment of seeds whose
  two stubs carry the particle's position ("position-genuine", 96.3 % of the crossings) was 98.0 %: 0.95 % lost in
  r-φ only, 0.87 % in the second coordinate only, 0.20 % in both.
- **Genuine seeds credited through an outer cluster only** (3.7 % of the crossings: a seed stub carries another
  particle's position, CMSSW's either-cluster rule still calls the seed genuine): contained at 43.6 %, failing mostly
  in the second coordinate (48 %).
- The other candidates do not explain it: by pT the containment falls slightly at high pT (96.3 % below 3 GeV,
  94.5 % above 10 GeV), so not a low-pT φ tail; by |η| it is flat (95.1-96.4 %); by seed type L1L2 is lowest (94.1 %
  against 96.0-97.9 %), through its larger share of outer-cluster-only seeds; the windows already use the inner
  cluster's position.

The declared max-norm rule met the containment line but inflated the r-φ windows with the z tail of the second class
(L1L2 → D2 2.3 → 21.7 cm); replaced before any chain number by the smallest-area rectangle at 99.5 % joint
containment on training (deviation 9).

### A2. The window versions [M]

| windows | sized on | validation containment: position-genuine / all genuine | per surface (the sized population) | slots per surface L1 L2 L3 L4 L5 L6 D1 D2 D3 D4 D5 = total | candidates per file |
|---|---|---|---|---|---|---|
| phase 1 | per direction 99 %, position-genuine | 98.0 % / 96.2 % | 94.4-97.5 % (all genuine) | 7 5 3 3 4 5 3 4 4 5 3 = 46 | ≈ 1.0M |
| phase 2, tag 4 | rectangle 99.5 %, all genuine seeds | — / 99.37 % | 99.04-99.52 %; every group passes | 8 6 4 4 6 8 4 15 4 11 4 = 74 | ≈ 3.1M |
| phase 2 (c), tag 5 | rectangle 99.5 %, position-genuine seeds | 99.36 % / 98.06 % | 99.07-99.49 %; L5 and D4 at pT 5-10 GeV miss the group line (98.3 ± 0.3, 98.2 ± 0.4 %) | 8 6 4 4 6 7 3 16 4 16 4 = 78 | ≈ 2.1M |

- The slot rule (≤ 0.1 % of own stubs lost to overflow on training) stops at its 16-slot ceiling on D2 and D4 with the
  (c) windows: validation overflow 0.39 % (D2) and 0.51 % (D4). The deep candidates are not the outer-cluster seeds
  (255 of 269 and 338 of 373 own stubs beyond rank 8 belong to position-genuine seeds): they are the long two-stub
  extrapolations, L2L3 → D2 (98 % of them; 31.6 candidates per crossing) and L1L2 → D4 (94 %; 23.8 per crossing),
  surfaces the hybrid also projects to. No two-step was built (coordinator).

### A3. The prompt chain against both hybrid references [M]

**Terms.** The same events (test TTbar 9, 10: 200 events; H→ττ 1-5: 250 events), the same prompt-particle definition
and track-to-particle rule as phase 1 (section 5). Two hybrid references:
- **hybrid, 4-parameter Kalman filter (production default, emulated)**: the copied hybrid emulation with all its caps
  on and the ported Kalman filter in its 4-parameter mode (d0 dropped from the state as KFParamsComb does for
  nHelixPar = 4). Closure of the port's 5-parameter mode against the nano's L1TTrack: efficiency within 0.05-0.08
  points on validation, test and H→ττ, fakes within 0.06 per event, the same resolutions; 98.5 % of the production
  tracks have the identical stub set (94 % of those identical parameters); the 5-parameter path is bit-identical to
  the port before the change. **The headline reference.**
- **hybrid, 5-parameter Kalman filter (canon_v5 nano)**: the nano's L1TTrack, produced with `promptHnpar=5` (side
  check below).
**Working point (the physicist's price 50):** 50 × 3, τ 0.6, price 50, χ² / ndf < 30, picked on validation only at the
4-parameter hybrid's fake rate there (2.57 per event); 20 × 3: τ 0.6, χ² / ndf < 20. The forest-size rule keeps 50 × 3
(20 × 3 is −0.69 ± 0.08 points on validation). Errors: paired event bootstrap.

| sample | chain | efficiency | fake tracks per event | duplicate tracks per event | tracks per event |
|---|---|---|---|---|---|
| validation TTbar 8 | hybrid, 4-parameter Kalman filter | 92.22 ± 0.32 % | 2.57 | 11.98 | 186.7 |
| | hybrid, 5-parameter Kalman filter | 92.23 ± 0.30 % | 2.86 | 12.05 | 188.1 |
| | this chain, 50 × 3 | 95.53 ± 0.17 % | 2.29 | 10.22 | 203.2 |
| **test TTbar 9, 10** | **hybrid, 4-parameter Kalman filter** | **92.83 ± 0.13 %** | **2.65** | **11.90** | 189.4 |
| | hybrid, 5-parameter Kalman filter | 92.81 ± 0.14 % | 3.08 | 11.91 | 190.9 |
| | **this chain, 50 × 3** | **95.98 ± 0.12 %** | **2.48** | **9.97** | 206.6 |
| | this chain, 20 × 3 | 95.29 ± 0.13 % | 2.31 | 11.29 | 204.7 |
| **H→ττ 1-5** | **hybrid, 4-parameter Kalman filter** | **93.37 ± 0.14 %** | **2.22** | **9.71** | 172.0 |
| | hybrid, 5-parameter Kalman filter | 93.30 ± 0.14 % | 2.52 | 9.85 | 173.5 |
| | **this chain, 50 × 3** | **96.23 ± 0.09 %** | **1.96** | **8.95** | 188.3 |
| | this chain, 20 × 3 | 95.49 ± 0.11 % | 1.80 | 10.08 | 186.4 |

Paired differences, this chain 50 × 3 minus the 4-parameter hybrid: test efficiency **+3.15 ± 0.11** points, fakes
**−0.17 ± 0.13**, duplicates **−1.93 ± 0.37** per event; H→ττ +2.87 ± 0.10, −0.26 ± 0.10, −0.76 ± 0.28. Against the
5-parameter hybrid: test +3.17 ± 0.11, −0.60 ± 0.14, −1.94 ± 0.36.

Efficiency against pT on test (4-parameter hybrid / this chain): 2-3 GeV 92.3 / 96.1; 3-5 93.9 / 96.0; 5-10 93.6 / 95.1;
10-20 93.9 / 94.6; 20-50 94.6 / 97.3; ≥ 50 94.3 / 96.6 %. Against |η|: 0-0.4 92.3 / 96.8; 0.4-0.8 92.1 / 96.5;
0.8-1.2 91.1 / 94.6; 1.2-1.6 92.7 / 93.8; 1.6-2.0 94.5 / 96.7; 2.0-2.4 94.8 / 97.6 %.

**Resolutions** (test, the prompt particles every chain finds; core = half the 16-84 % interval, 95 % = half the
2.5-97.5 % interval):

| parameter | hybrid, 4-parameter: core / 95 % | hybrid, 5-parameter: core / 95 % | this chain 50 × 3: core / 95 % | this chain − 4-parameter hybrid, core |
|---|---|---|---|---|
| 1/R [1e-5 / cm] | 6.09 / 20.7 | 7.33 / 23.0 | 6.89 / 21.4 | +0.80 ± 0.05 (+13 %) |
| φ0 [mrad] | 1.59 / 5.60 | 3.45 / 9.82 | 1.47 / 5.56 | −0.12 ± 0.01 (−8 %) |
| tan λ [1e-3] | 7.11 / 29.3 | 7.12 / 29.4 | 7.97 / 31.6 | +0.86 ± 0.06 (+12 %) |
| z0 [mm] | 2.10 / 7.03 | 2.10 / 7.06 | 2.27 / 7.64 | +0.17 ± 0.02 (+8 %) |

H→ττ: the same pattern (+0.82, −0.13 mrad, +1.03e-3, +0.20 mm in the core). Phase 1's "better 1/R and φ0" came
largely from comparing with the 5-parameter fit.

**The other lines, for the record** (test TTbar, 50 × 3):

| line | windows | efficiency | fakes | duplicates | against the 4-parameter hybrid: efficiency / fakes / duplicates |
|---|---|---|---|---|---|
| phase 1 (declared grid, price 25) | phase 1 | 95.85 % | 2.45 | 9.09 | (phase 1 compared with the 5-parameter hybrid only) |
| the declared rule's pick (price 15, against the 5-parameter hybrid's validation fakes) | tag 4 | 96.32 % | 3.17 | 14.16 | +3.49 ± 0.11 / +0.52 ± 0.16 / +2.26 ± 0.42 |
| price 50, at the 5-parameter hybrid's fakes (χ² / ndf < 50) | tag 4 | 96.28 % | 3.17 | 11.12 | +3.44 ± 0.11 / +0.52 ± 0.15 / −0.79 ± 0.40 |
| price 50, at the 4-parameter hybrid's fakes (χ² / ndf < 30) | tag 4 | 96.01 % | 2.65 | 10.12 | +3.18 ± 0.11 / 0.00 ± 0.14 / −1.79 ± 0.40 |
| **working point (as above)** | **(c), tag 5** | **95.98 %** | **2.48** | **9.97** | **+3.15 ± 0.11 / −0.17 ± 0.13 / −1.93 ± 0.37** |

On the (c) windows the unrestricted declared rule would pick price 5 (validation 96.04 %, 2.62 fakes, 21.5 duplicates);
not run on test.

### A4. Side check: the hybrid's φ0 core

- The convention is right: L1TTrack_phi is global (local + 2πs/9) at r = 0; the truth φ0 (L1TTrack_tp_phi0) agrees
  with L1TTP_phi0; the core falls with pT (4.22 / 2.85 / 1.84 / 0.97 mrad at 2-3 / 3-5 / 5-10 / 10-30 GeV), with
  charge-odd medians of ±0.8 mrad at low pT.
- **The comparison was not like for like (material, deviation 12):** canon_v5 was produced with
  `smartPixelsNanoParams(..., promptHnpar=5)` (`attachStubRebuildChain`, `L1Trigger/Phase3SmartPixels/python/
  customizeSmartPixels_cff.py`), so the nano's prompt L1TTrack is a 5-parameter Kalman filter fit with d0 free; the
  shipped default is Hnpar = 4. The free d0 is the 3.45 mrad: the 4-parameter hybrid has 1.59 mrad (and 1/R 6.09
  against 7.33e-5 / cm). Its efficiency is the same (+0.03 ± 0.04 points), with 0.44 fewer fakes per event on test.


## C. Preliminary resource comparison with the hybrid, stage by stage at its real clock

Device unit: the dual-VU13P Apollo = 3,456,000 LUTs, 6,912,000 flip-flops, 5,376 block RAM (36 kb), 2,560 UltraRAM,
24,576 DSPs, 96.6 Mb distributed RAM (AMD DS890, VU13P column, via `doc-archive/br-gbl/HARDWARE_ESTIMATE.md`).
Talk slides are cited by their footer number. "n.p." = not published in the sources found.

### C1. The hybrid's stages in order, with their clock today

| # | stage | FPGA (dual split) | clock today | source |
|---|---|---|---|---|
| 0 | DTC → TFP links, 48 × 25 Gb/s | in | 360 MHz payload, 9 words per bunch crossing | Schuh, DESY 2023, footer 6 [L]; `L1Trigger/TrackerDTC/python/Setup_cfi.py` DTC `Freq = 360` |
| 1 | InputRouter | 1 | 360 MHz (156 steps per 450 ns event) | `L1Trigger/TrackFindingTracklet/interface/Settings.h` `maxstep_` IR 156, "IR will run at a higher clock speed to handle input links running at 25 Gbits/s" (the same file: the 2023 "summer chain" firmware ran it at 108 steps, i.e. 240 MHz) |
| 2 | VMRouterCM | 1 | 240 MHz (108 steps) | `Settings.h` "Set to 108 to match firmware project 240 MHz clock"; arXiv:1910.09970 §3 (one common 240 MHz clock); Schuh footer 8 ("targeting 240 MHz") |
| 3 | TrackletProcessor (tracklet engine + calculator) | 1 | 240 MHz (TP 108) | `Settings.h` |
| 3d | TrackletProcessorDisplaced (extended chain only; triplets in one pass in CMSSW 20_1) | 1 | 240 MHz nominal (TPD 108), truncation off in the emulation (`maxstepoffset_extended_ = 10000`, "not implemented properly for displaced seeding") | `Settings.h` |
| 4 | tracklet parameters FPGA 1 → FPGA 2 | link | n.p. | PoS(LHCP2024)278 (tracklets in FPGA 1; projection, matching, fit, quality in FPGA 2) |
| 5 | ProjectionCalculator | 2 | 240 MHz (PC 108) | `Settings.h`; `src/TrackletEventProcessor.cc` step order |
| 6 | VMStubMERouter (stubs to the match engines) | 2 | 240 MHz [E: same domain, no cap of its own] | `src/TrackletEventProcessor.cc` |
| 7 | MatchProcessor (projection router + match engine + match calculator) | 2 | 240 MHz (MP 108) | `Settings.h` |
| 8 | TrackBuilder | 2 | 240 MHz (`TB.Freq = 240.0`, TB 108) | `L1Trigger/TrackFindingTracklet/python/Setup_cfi.py` |
| 9 | TrackMultiplexer: the 240 → 360 MHz crossing | 2 | 360 MHz out (2 tracks per 3 ticks in; ≤ 161 frames out) | `src/TrackMultiplexer.cc` ("emulate clock domain crossing"); `src/Setup.cc` `numFrames_` = 156 + 6 − 1 |
| 10 | DuplicateRemoval (32 comparison modules, ≥ 3 shared stubs) | 2 | 360 MHz | `python/Setup_cfi.py` DR; truncation at `numFrames` |
| 11 | KalmanFilter: in, workers (≤ 63 tracks each, 7 layers), out | 2 | 360 MHz | `src/KalmanFilter.cc` (truncation at `numFrames`); `python/Setup_cfi.py` KF |
| 12 | TrackQuality: BDT 60 trees × depth 3, two copies | 2 | 360 MHz | `plugins/ProducerTQ.cc`; PoS(VERTEX2023)022 §3.3 |
| 13 | TFP output: 2 channels on 3 × 2 links at 25 Gb/s | out | 360 MHz | `python/Setup_cfi.py` TFP `NumChannel = 2`; Schuh footer 6 |

So stages 2-8 (VM router to track builder) run at 240 MHz; the input router and everything from the track multiplexer
on run at 360 MHz.

### C2. The hybrid's numbers per stage

| # | stage | latency [ns] | LUTs | flip-flops | block RAM | UltraRAM | DSPs |
|---|---|---|---|---|---|---|---|
| 0 | input links | 154 [L: arXiv:1910.09970 Table 2] | transceivers | | | | |
| 1 | InputRouter | ≈ 450-470 [E: one 450 ns period, as every memory-to-memory step] | n.p. | n.p. | n.p. | n.p. | n.p. |
| 2 | VMRouterCM | 467 [L: Table 2] | see 2-8 | | | | |
| 3 | TrackletProcessor | ≈ 550 [E: Table 2 engine 471 + calculator 529, less the 450 ns a merged module saves, PoS(VERTEX2023)022 §3.1] | see 2-8 | | | | |
| 4 | FPGA 1 → 2 link | ≈ 150 [E: Table 2's link delay] | n.p. | | | | |
| 5 | ProjectionCalculator | ≈ 470 [E: one period] | see 2-8 | | | | |
| 6 | VMStubMERouter | off the seed path [E] | see 2-8 | | | | |
| 7 | MatchProcessor | ≈ 563 [E: Table 2 router 471 + engine 475 + calculator 517, less 2 × 450] | see 2-8 | | | | |
| 8 | TrackBuilder | ≈ 558 [E: Table 2's track-fit step as the stand-in] | see 2-8 | | | | |
| **2-8** | **VM router to track builder (the tracklet 2.0 full sector, VMR → duplicate removal)** | | **≈ 398k, 11.5 %** [E from L: twice the half-sector post-synthesis, 46 % of a Virtex-7 690T, arXiv:1910.09970 Table 3]; tracklet 1.0 full sector 430,924 (279,733 logic + 151,191 memory) [L: arXiv:1706.09225 Table 2] | **≈ 676k, 9.8 %** [E from L: Table 3, 39 %, twice] | **554 (1,108 × 18 kb), 10.3 %** [L: arXiv:1910.09970 Table 4, VU7P] | **200, 7.8 %** [L: Table 4] | **1,696, 6.9 %** [L: Table 4] |
| | (distributed RAM of 2-8) | | 4.55 Mb, 4.7 % [L: Table 4] | | | | |
| 9 | TrackMultiplexer | ≈ 30 [E: ~10 clocks] | n.p. | n.p. | n.p. | n.p. | n.p. |
| 10 | DuplicateRemoval | 25 (streaming) to 475 (a full period) [E: Table 2's purge-duplicate step] | n.p. | n.p. | n.p. | n.p. | n.p. |
| 11 | KalmanFilter | 894 [L, stand-in: Schuh footer 19, the Hough chain's Kalman filter on a VU13P at 360 MHz; the hybrid runs the same VHDL design fed by the track builder, footer 8]; "within 1 µs" [L: Brown, CTD 2022, slide 12] | 17.3k, 0.5 % [L stand-in: 1 % of a VU13P] | 34.6k, 0.5 % [L stand-in: 1 %] | 161, 3.0 % [L stand-in: 6 %] | 0 | 369, 1.5 % [L stand-in: 3 %] |
| 12 | TrackQuality | 3 clocks at 240 MHz = 12.5 ns [L: Brown 2022, slide 50]; 13 clocks in Brown, Fast ML 2023 = 36 ns at 360 MHz [E] | 3.3k, 0.1 % [L: 0.140 % of a VU9P per copy = 1,655, × 2 copies] | 1.3k [L: 0.027 % of a VU9P per copy] | 0 | 0 | 0 [L] |
| 13 | output links | 154 [L: Table 2] | transceivers | | | | |
| | **hybrid, prompt, published and estimated parts** | **measured 3.4 µs** for the first full-chain demonstrator (one seed type, one narrow slice, no merged modules, VU7P) [L: PoS(VERTEX2023)022 §4]; budget 4 µs [L: PoS(LHCP2024)278]; the step model above sums to 4.5-4.9 µs [E], so it overestimates (steps overlap in the firmware) | **≈ 0.42M, 12 %** | **≈ 0.71M, 10 %** | **715, 13.3 %** | **200, 7.8 %** | **2,065, 8.4 %** |
| | hybrid, prompt plus displaced (extended chain) | n.p. | n.p. | n.p. | n.p. | n.p. | n.p. |

Not published anywhere I found: the input router, the projection calculator, the VM-stub ME router, the track
multiplexer, the duplicate removal and the output, separately; the split of the tracklet full sector between seeding
(2-3) and matching to building (5-8); any number for the extended (displaced) chain.

### C3. This chain on the same table

Common parts keep the hybrid's clock and numbers: links, input router, VM router, TrackletProcessor (the seeds this
chain takes), the FPGA 1 → 2 link, track quality and output. This chain replaces stages 5-11 (projection calculator,
VM-stub ME router, MatchProcessor, track builder, track multiplexer, duplicate removal, Kalman filter). The pipelines
replace 240 MHz stages (5-8) and 360 MHz stages (9, 11), so both clocks are shown; this chain's duplicate removal
replaces the 360 MHz one and runs at 360 MHz. Seeds read at the 99.9 % point (780 per nonant-event [M]): 8 pipelines at
240 MHz, 5 at 360 MHz. Per pipeline [E, the phase-1 basis; nodes measured]:

| replacement stage (replaces) | clocks at 240 / 360 MHz | LUTs per pipeline, 46 / 74 slots | DSPs per pipeline, 46 / 74 | memory per pipeline |
|---|---|---|---|---|
| R1. seed read, projection to 11 surfaces, stub fetch, differences, bend, nearest k per surface (5, 6 and the matching part of 7) | 22-30 / 32-44 (46 slots); +1 / +2 at 74 (up to 15 per surface) | 57.5k / 92.5k (1.25k per slot) | 248 / 332 | 54 block RAM (stub stores, two events, neighbour cells; window and bend tables) |
| R2. ranking forests, one per slot (the match choice of 7) | 13-15 / 20-23 (50 × 3); 11-14 / 17-21 (20 × 3) | 50 × 3: 190k / 308k; 20 × 3: 77k / 124k (12 LUTs per trained split node) | 0 | 0 |
| R3. top and second per surface, coefficient-set read, two base fits, skips by subtraction, choice, output (8, 9, 11) | 36-41 / 52-60 (+1 at 74) | 10k | 316 | 61 / 75 UltraRAM (coefficient sets: 7,900 / 9,800 addressed sets, 2.2 kb each) |
| **pipeline** | **71-86 / 104-127 clocks (46 slots); 73-88 / 107-130 (74): 0.30-0.37 µs either clock** | | | |
| R4. duplicate removal, one per board, two tracks per clock (10) | 360 MHz: one period + 10 clocks = 478 ns | 160k per board (175-178 cells × 0.8k + 20k) | 0 | — |

Replacement totals per Apollo (LUTs: high-cost case; low-cost case in brackets):

| slots | forests | pipelines at | LUTs | DSPs | block RAM | UltraRAM | replaced span on the step model |
|---|---|---|---|---|---|---|---|
| 46 (phase 1) | 50 × 3 | 240 MHz (8) | 2.22M, 64 % (1.26M, 36 %) | 4,512, 18.4 % | 432, 8.0 % | 488, 19.1 % | 0.75-0.81 + 0.48 = 1.22-1.29 µs |
| 46 | 50 × 3 | 360 MHz (5) | 1.45M, 42 % (0.85M, 24 %) | 2,820, 11.5 % | 270, 5.0 % | 305, 11.9 % | 1.22-1.28 µs |
| 46 | 20 × 3 | 240 MHz (8) | 1.32M, 38 % (0.93M, 27 %) | 4,512, 18.4 % | 432, 8.0 % | 488, 19.1 % | 1.22-1.29 µs |
| 46 | 20 × 3 | 360 MHz (5) | 0.88M, 26 % (0.64M, 19 %) | 2,820, 11.5 % | 270, 5.0 % | 305, 11.9 % | 1.22-1.28 µs |
| 74 (phase 2) | 50 × 3 | 240 MHz (8) | 3.44M, 100 % (1.88M, 54 %) | 5,184, 21.1 % | 432, 8.0 % | 600, 23.4 % | 1.23-1.30 µs |
| 74 | 50 × 3 | 360 MHz (5) | 2.21M, 64 % (1.24M, 36 %) | 3,240, 13.2 % | 270, 5.0 % | 375, 14.6 % | 1.23-1.29 µs |
| 74 | 20 × 3 | 240 MHz (8) | 1.98M, 57 % (1.34M, 39 %) | 5,184, 21.1 % | 432, 8.0 % | 600, 23.4 % | 1.23-1.30 µs |
| 74 | 20 × 3 | 360 MHz (5) | 1.30M, 37 % (0.90M, 26 %) | 3,240, 13.2 % | 270, 5.0 % | 375, 14.6 % | 1.23-1.29 µs |
| **78 ((c), the working point)** | **50 × 3** | **360 MHz (5)** | **2.32M, 67 % (1.29M, 37 %)** | **3,300, 13.4 %** | **270, 5.0 %** | **520, 20.3 %** | **1.23-1.29 µs** |
| 78 | 50 × 3 | 240 MHz (8) | 3.61M, 104 % (1.97M, 57 %) | 5,280, 21.5 % | 432, 8.0 % | 832, 32.5 % | 1.23-1.30 µs |
| 78 | 20 × 3 | 360 MHz (5) | 1.35M, 39 % (0.93M, 27 %) | 3,300, 13.4 % | 270, 5.0 % | 520, 20.3 % | 1.23-1.29 µs |
| 78 | 20 × 3 | 240 MHz (8) | 2.06M, 60 % (1.40M, 40 %) | 5,280, 21.5 % | 432, 8.0 % | 832, 32.5 % | 1.23-1.30 µs |

At 78 slots: R1 97.5k LUTs and 344 DSPs per pipeline; R2 324k (50 × 3) or 131k (20 × 3); coefficient sets 13,600
addressed (1,793 from training tracks, 11,791 computed at bin centres): 104 UltraRAM per pipeline [E].

The hybrid's replaced span (stages 5-11) on the same step model: 470 + 563 + 558 + 30 + (25-475) + 894 =
2.54-2.99 µs [E]. Its published resources are only the Kalman filter's (17.3k LUTs, 161 block RAM, 369 DSPs); stages
5-8 are inside the full-sector total and 9-10 are not published.

**Totals per Apollo, prompt only.** The hybrid's published parts (C2) against this chain = the hybrid's total less its
Kalman filter plus the replacement, an **upper bound**, since it keeps the whole tracklet full sector (stages 2-8) as
if it were all seeding:

| chain | LUTs | DSPs | block RAM | UltraRAM |
|---|---|---|---|---|
| hybrid (stages 2-8, 11, 12) | ≈ 0.42M, 12 % | 2,065, 8.4 % | 715, 13.3 % | 200, 7.8 % |
| this chain, 74 slots, 50 × 3, 360 MHz | ≤ 2.61M, 76 % (1.64M, 47 %) | ≤ 4,936, 20.1 % | ≤ 824, 15.3 % | ≤ 575, 22.5 % |
| this chain, 74 slots, 20 × 3, 360 MHz | ≤ 1.70M, 49 % (1.30M, 38 %) | ≤ 4,936, 20.1 % | ≤ 824, 15.3 % | ≤ 575, 22.5 % |
| this chain, 74 slots, 50 × 3, 240 MHz | ≤ 3.85M, 111 % (2.28M, 66 %) | ≤ 6,880, 28.0 % | ≤ 986, 18.3 % | ≤ 800, 31.3 % |
| this chain, 74 slots, 20 × 3, 240 MHz | ≤ 2.38M, 69 % (1.74M, 50 %) | ≤ 6,880, 28.0 % | ≤ 986, 18.3 % | ≤ 800, 31.3 % |
| this chain, 46 slots, 50 × 3, 360 MHz | ≤ 1.85M, 54 % (1.25M, 36 %) | ≤ 4,516, 18.4 % | ≤ 824, 15.3 % | ≤ 505, 19.7 % |
| this chain, 46 slots, 20 × 3, 360 MHz | ≤ 1.29M, 37 % (1.04M, 30 %) | ≤ 4,516, 18.4 % | ≤ 824, 15.3 % | ≤ 505, 19.7 % |
| this chain, 46 slots, 50 × 3, 240 MHz | ≤ 2.62M, 76 % (1.66M, 48 %) | ≤ 6,208, 25.3 % | ≤ 986, 18.3 % | ≤ 688, 26.9 % |
| **this chain, 78 slots ((c)), 50 × 3, 360 MHz** | **≤ 2.72M, 79 % (1.69M, 49 %)** | **≤ 4,996, 20.3 %** | **≤ 824, 15.3 %** | **≤ 720, 28.1 %** |
| this chain, 78 slots, 20 × 3, 360 MHz | ≤ 1.75M, 51 % (1.33M, 39 %) | ≤ 4,996, 20.3 % | ≤ 824, 15.3 % | ≤ 720, 28.1 % |
| this chain, 78 slots, 50 × 3, 240 MHz | ≤ 4.01M, 116 % (2.37M, 69 %) | ≤ 6,976, 28.4 % | ≤ 986, 18.3 % | ≤ 1,032, 40.3 % |
| this chain, 78 slots, 20 × 3, 240 MHz | ≤ 2.47M, 71 % (1.80M, 52 %) | ≤ 6,976, 28.4 % | ≤ 986, 18.3 % | ≤ 1,032, 40.3 % |

- What binds: LUTs of the forest instances (pipelines × slots × nodes). The working point's 78 slots put the 50 × 3
  high-cost case at 79 % of the Apollo at 360 MHz (over the 70 % guide) and out of the device at 240 MHz; 20 × 3, or
  46 slots, or the low-cost LUT case stay inside (37-69 %). DSPs (≤ 28 %) and block RAM (≤ 18 %) do not bind;
  UltraRAM reaches 40 % at 240 MHz with 78 slots.
- Latency: this chain's replaced span is 1.2-1.3 µs against the hybrid's 2.5-3.0 µs on the same step model, so about
  1.2-1.8 µs shorter there; the model is pessimistic for the hybrid as a whole (4.5-4.9 µs against the measured
  3.4 µs), so only the difference is meaningful, and it is an estimate.
- Prompt plus displaced: no published number exists for the hybrid's extended chain. This chain's displaced add-on
  is in part B (B6).

## B. Displaced seeds (the hybrid's extended tracking)

### B1. The extended chain today (CMSSW 20_1 source, read only)

- **Seeds:** four triplet types, `L2L3L4` (8), `L4L5L6` (9), `L2L3D1` (10), `D1D2L2` (11), formed in one pass by
  `TrackletProcessorDisplaced` + `TripletEngineUnit` (20_1 removed the separate triplet engine of 15_0). The pairing
  uses only the inner / inner-third VM r-z tables and the φ reach of the wired VM memories; no bend table.
- **Cuts** (`TrackletCalculatorDisplaced`, `Settings.h`): |1/R| below the value at pT 1.91 GeV; |z0| < 27 cm
  (`disp_z0cut`); |d0| < 10 cm (`maxd0`, approximate and exact); the φcrit window at 55 cm with the d0 term
  (φcrit = φ0 − asin(0.5 r 1/R + d0 / r)). The exact helix is the three-point circle; r-z from points 1-2, or 1-3
  for L4L5L6, L2L3D1, D1D2L2.
- **Projections** (calculator's lists): L2L3L4 → L1, L5, L6, D1, D2; L4L5L6 → L1-L3; L2L3D1 → L1, D2-D4;
  D1D2L2 → L1, D3-D5. Matching by the same MatchProcessor.
- **Fit:** 5 parameters (`Hnpar = 5`): the TMTT Kalman filter with d0 free (prior σ 1 cm, |d0| < 10 cm from 4 stubs
  on, |z0| < 25.5 cm); the track word carries d0 in 13 bits over ±10 cm.
- **Truncation:** off in the emulation (`maxstepoffset_extended_ = 10000`).
- **In the canon_v5 AAAA nano:** `L1TExtTrack_*` (seed types 0-11, 1/R, φ, tan λ, z0, d0, φ sector) with
  `L1TExtTrackStub_trackIdx` / `otStubIdx`.

### B2. Samples [M]

No displaced sample is local. First look: the displaced particles of the TTbar files (`out/b2_counts.json`), the
declared definition (in time, charged, pT > 2 GeV, |η| < 2.4, |z0| < 30 cm, 0.1 ≤ |d0| < 10 cm, production radius
< 20 cm, ≥ 4 OT stubs on ≥ 4 surfaces):

| files | events | displaced particles | by \|d0\| [cm] 0.1-0.5 / 0.5-1 / 1-2 / 2-5 / 5-10 | by production radius [cm] < 0.5 / 0.5-1 / 1-2 / 2-5 / 5-10 / 10-20 |
|---|---|---|---|---|
| TTbar 1, 2, 3, 5, 7-10 | 800 | 6,370 | 3,877 / 1,579 / 651 / 239 / 24 | 8 / 49 / 129 / 979 / 1,633 / 3,572 |
| H→ττ 1-5 | 250 | 1,658 | 996 / 419 / 175 / 65 / 3 | 0 / 0 / 13 / 269 / 455 / 921 |

Median |d0| 3.8 mm (90 % below 1.3 cm), median production radius 10.7 cm: mostly material interactions and long-lived
hadron daughters; only 186 TTbar ones are produced below 2 cm. Test TTbar 9, 10 holds 1,619 of them. Proper samples
(D121 PU200 RelVals: displaced muon and electron guns, displaced SUSY), their EOS paths, a fetch script with a
stub-tier check and the canon_v5 nano command: `displaced_samples/` beside this file.

### B3. Displaced seeds: the hybrid's front end ported, and its rate [M]

Two emulations, per nonant on every stub copy the DTCs deliver, followed by the same calculator (exact three-point
helix and the cuts of B1, in float):
- **Upper side** (`dispseeds.py`): pairs within a φ reach of 1.3 × (0.5 Δr / R_min + 10 cm × |1/r1 − 1/r2| + 0.02) and an
  r-z line window to |z0| < 27 cm; no VM binning, no wiring.
- **The hybrid's front end, ported** (`dispfront.py`, deviation 16; the physicist: "Try (ii) because it would be
  needed anyway"; CMSSW read only): `TrackletLUT::initVMRTable` / `getVMRLookup` (the older, non-combined inner and
  innerthird tables, and the VM binning of the second / third stubs), the VM φ bins and the extended wiring of
  `data/seedWiring.json` (which second / third VM memories each TrackletProcessorDisplaced instance reads),
  VMStubsTEMemory's 15 stubs per bin, and TrackletProcessorDisplaced / TripletEngineUnit's bin logic. **The table
  builder reproduces all 15 VM tables in the CMSSW dump bit for bit** (inner, outer, disk and overlap encodings).
  The r-z windows are drawn through |z0| < 15 cm (the prompt `z0cut` that `getVMRLookup` uses), the main tightening.

**Closure (declared rule, TTbar 1, 2, 3, 5, 7, 8, 9, 10): passes.**

| seed type | B3 triplets behind L1TExtTrack tracks of the type, kept by the port (rule ≥ 99 %) | seed-stub reproduction of those tracks: port (B3) |
|---|---|---|
| L2L3L4 | 100.0 % of 33,821 | 99.73 % (99.73 %) |
| L4L5L6 | 99.91 % of 13,447 | 98.80 % (98.81 %) |
| L2L3D1 | 99.81 % of 6,765 | 97.27 % (90.54 %) |
| D1D2L2 | 100.0 % of 2,693 | 99.18 % (96.25 %) |
| all | 99.96 % | 99.17 % (98.16 %; rule ≥ 98.1 %) |

The processor's step budget (108 + 10,000 steps): 7 of 288,000 processor-events would exceed it (99.9 % point 3,396
triplets per processor and event, largest 28,173); not emulated.

| seeds per nonant-event | front end | mean | 99 % | 99.9 % | largest | genuine |
|---|---|---|---|---|---|---|
| sizing: TTbar 1, 2, 3, 5, 7, 8 (5,400 nonant-events) | upper side | 1,331 | 3,666 | 6,009 | 9,875 | 3.2 % |
| | **ported (the real rate)** | **595** | **1,662** | **2,588** | **5,210** | **6.1 % (36 per nonant-event)** |
| test: TTbar 9, 10 (1,800) | upper side | 1,394 | 3,774 | 6,451 | 7,018 | 3.2 % |
| | ported | 620 | 1,706 | 3,265 | 3,364 | 6.0 % |
| H→ττ 1-5 (2,250) | ported | 546 | 1,456 | 1,842 | 6,795 | 6.1 % |

- By type, ported, sizing (mean / 99.9 %): L2L3L4 454 / 2,148; L2L3D1 92 / 1,034; L4L5L6 37 / 303; D1D2L2 12 / 154.
- Displaced particles (declared definition) with a genuine triplet seed, ported: 67 % (|d0| 0.1-0.5 cm), 60 %
  (0.5-1), 65 % (1-2), 67 % (2-5), 60 % (5-10; 15 particles); prompt-like ones 72 % (the triplet layer combinations
  cover part of the acceptance). The upper side: 62-74 %.

### B3b. The seed filter before projection [M; cost E]

Declared before any number (PLAN.md, "the physicist's answers"). One forest for all four triplet types (seed type an
input), 50 trees × depth 3 (350 split nodes; 20 × 3: 140), inputs carried by the seed alone: the three stubs' r, z,
φ relative to the nonant, bend, PS and tilt flags; the triplet's 1/R, φ0, d0, tan λ, z0; each stub's bend residual
against the helix (1/R and d0); the r-z residual of the stub off the triplet's r-z line. Label: a genuine triplet.
Trained on the ported seeds of TTbar 1, 2, 3, 5, 7 (289,233 seeds: all 163,420 genuine, 5 % of the fakes weighted × 20);
threshold picked on validation TTbar 8 only by the declared rule (the smallest rate keeping ≥ 98 % of the genuine
seeds of the declared displaced particles).

| displaced particles' genuine seeds kept (validation) | threshold | seeds per nonant-event: mean / 99 % / 99.9 % / largest | all seeds kept | all genuine seeds kept | displaced particles keeping ≥ 1 genuine seed (of 498) |
|---|---|---|---|---|---|
| none (raw) | — | 594 / 1,623 / 3,387 / 5,210 | 100 % | 100 % | 100 % |
| 95 % | 0.088 | 51 / 127 / 201 / 238 | 8.5 % | 96.0 % | 98.6 % |
| 96 % | 0.064 | 55 / 147 / 232 / 277 | 9.3 % | 96.6 % | 99.2 % |
| 97 % | 0.043 | 61 / 186 / 278 / 335 | 10.3 % | 97.3 % | 99.6 % |
| **98 % (the rule)** | **0.024** | **73 / 245 / 349 / 447** | **12.4 %** | **98.0 %** | **99.8 %** |
| 99 % | 0.012 | 95 / 312 / 495 / 660 | 15.9 % | 98.7 % | 100 % |
| 99.5 % | 0.004 | 147 / 476 / 812 / 1,154 | 24.7 % | 99.3 % | 100 % |

20 × 3 at the rule: 100 / 309 / 524 / 693. Test (threshold frozen, 50 × 3): TTbar 9: 76 / 229 / 383 / 551 per
nonant-event, 98.1 % of 1,268 displaced genuine seeds kept, 99.6 % of 516 particles keep one; TTbar 10: 76 / 187 /
294 / 296, 97.8 % of 1,286, 98.8 % of 562; H→ττ 1-5: mean 62-68, 99.9 % point 159-578 (578 in one busy event of
file 3; largest 855), 94.0-98.9 % of the genuine seeds, 98.1-99.5 % of the particles.

- **Pipelines after the filter:** 3 at 360 MHz, 4 at 240 MHz (the test 99.9 % point 383 keeps 3 at 360 MHz).
- **Filter cost [E]:** it sees every raw seed: ⌈3,387 / 162⌉ = 21 instances at 360 MHz, one seed per clock each;
  21 × 4.2k = 88k LUTs (2.6 % of the Apollo) at 12 LUTs per split node (32k in the low-cost case; 35k with 20 × 3);
  about 8 DSPs per instance for the bend predictions and the r-z residual (≈ 170); latency 13-16 clocks (≈ 45 ns) plus
  compacting the survivors into the pipelines.

### B4. The chain on the surviving displaced seeds [M]

As declared (deviations 13, 16, 18): the ported front end's seeds after the filter; windows by the A2 rectangle at
99.5 % joint containment on training, sized on position-genuine triplet seeds (all three seed stubs' inner clusters
from the particle), with a |d0| class of the seed (< 1, 1-3, ≥ 3 cm); **new forests** per surface (both sizes;
the prompt inputs plus the seed's d0 and its three stubs' bend residuals), trained on the surviving seeds of TTbar 1,
2, 3, 5, 7 (not the prompt forests reused); the **5-parameter broken-line fit with d0 free** (the seed's error from
its three stubs, skips by subtraction, the prompt options), coefficient sets computed by the model at the key centre
(13,467 sets addressed, no training-track sets); acceptance ≥ 1 projected stub; price 50; τ and χ² / ndf on validation
at fakes ≤ L1TExtTrack's. Duplicate removal across both chains: a displaced-seed track sharing ≥ 3 stubs with a kept
prompt track is dropped, then the displaced ones among themselves (seed rank, more stubs, lower χ² / ndf).

- **Slots** (the phase-2 rule, cap 20): L1 7, L2 5, L3 3, L4 2, L5 2, L6 3, D1 3, D2 7, D3 3, D4 17, D5 3 = 55.
  Training containment of the surviving genuine seeds' own stubs: 96.6 % (L1) to 99.4 % (D2); L1, L6, L5, D5 below
  98 % (minor; the sizing population is the position-genuine seeds only).
- **Forests:** 50 × 3 with 268-348 split nodes per surface; 20 × 3 with 116-140.
- **Pick (validation TTbar 8, 795 displaced particles):** both sizes τ 0.6, χ² / ndf < 20 (the grid's loosest corner:
  the rule's fake limit, L1TExtTrack's 59.6 per event, does not bind). The validation frontier (50 × 3, this chain's
  prompt + displaced output): 82.6 % at 5.1 fakes per event (τ 0.9, < 6), 83.9 % at 7.3 (τ 0.8, < 6), 84.4 % at 11.4
  (τ 0.6, < 6), 85.4 % at 15.0 (the pick); L1TExtTrack 81.5 % at 59.6.

### B5. Against L1TExtTrack on the same events [M]

**Terms.** Displaced particle as declared (in time, charged, pT > 2 GeV, |η| < 2.4, |z0| < 30 cm, 0.1 ≤ |d0| < 10 cm,
production radius < 20 cm, ≥ 4 OT stubs on ≥ 4 surfaces); the study's track-to-particle rule on both chains' stub
lists. This chain's output = the prompt chain at its working point ∪ the displaced-seed tracks; L1TExtTrack = the
hybrid's extended chain as the canon_v5 nano stores it (all 12 seed types, 5-parameter fit, no track quality, no
truncation). Test TTbar 9, 10: **1,619 displaced particles** (994 / 388 / 161 / 67 / 9 in the |d0| bins below);
H→ττ 1-5: 1,658. The first |d0| bin (< 1 mm) is prompt-like and shown for continuity. Errors: binomial, per chain.

| sample | chain | displaced efficiency | fake tracks per event | duplicate tracks per event | tracks per event |
|---|---|---|---|---|---|
| test TTbar 9, 10 | L1TExtTrack (hybrid, extended) | 82.6 ± 0.9 % | 60.4 | 20.4 | 265.9 |
| | this chain, prompt tracks only | 72.1 ± 1.1 % | 2.48 | 9.97 | 206.6 |
| | **this chain, prompt + displaced seeds (50 × 3)** | **86.0 ± 0.9 %** | **15.2** | **18.0** | 239.1 (32.5 from displaced seeds) |
| | this chain, 20 × 3 displaced forests | 86.0 % | 20.7 | 18.2 | 245.0 |
| H→ττ 1-5 | L1TExtTrack | 82.3 % | 48.0 | 18.1 | 234.6 |
| | this chain, prompt only | 74.6 % | 1.96 | 8.95 | 188.3 |
| | **this chain, prompt + displaced (50 × 3)** | **86.4 %** | **12.1** | **15.6** | 215.3 |

**Efficiency against |d0|** (test TTbar; L1TExtTrack / this chain prompt + displaced / this chain prompt only):

| \|d0\| [cm] | < 0.1 | 0.1-0.5 | 0.5-1 | 1-2 | 2-5 | 5-10 |
|---|---|---|---|---|---|---|
| particles | 32,296 | 994 | 388 | 161 | 67 | 9 |
| L1TExtTrack | 96.1 | 88.3 ± 1.0 | 82.0 ± 2.0 | 67.7 ± 3.7 | 43.3 ± 6.1 | 44 ± 17 |
| this chain | 97.7 | 91.3 ± 0.9 | 86.6 ± 1.7 | 75.2 ± 3.4 | 37.3 ± 5.9 | 33 ± 16 |
| this chain, prompt only | 97.0 | 86.0 | 68.6 | 27.3 | 3.0 | 0 |

H→ττ: 89.2 / 92.6 (0.1-0.5 cm), 77.8 / 83.5 (0.5-1), 66.9 / 72.0 (1-2), 50.8 / 53.8 (2-5; 65 particles).

**Against production radius** (test TTbar, displaced particles; L1TExtTrack / this chain): 0.5-2 cm 95.2 / 95.2 (62);
2-5 cm 88.7 / 90.8 (238); 5-10 cm 84.8 / 90.5 (409); 10-15 cm 82.9 / 86.0 (415); 15-20 cm 76.0 / 78.8 (491).

**Resolutions** of the displaced particles both find, this chain's displaced-seed tracks against L1TExtTrack (test
TTbar, 282 particles; core / 95 % half-widths):

| parameter | L1TExtTrack | this chain (5-parameter broken line) |
|---|---|---|
| 1/R [1e-5 / cm] | 9 / 70 | 15 / 85 |
| d0 [mm] | 1.02 / 7.6 | 1.32 / 8.3 |
| z0 [mm] | 2.3 / 12.0 | 3.3 / 53 |

H→ττ (254 particles): 1/R 7 / 70 against 12 / 69; d0 0.71 / 6.3 against 1.21 / 8.8 mm; z0 2.5 / 6.8 against 4.6 / 57 mm.

- **Reading.** The union finds 3.4 points more displaced particles than L1TExtTrack on test TTbar (+4.2 on H→ττ) with a
  quarter of its fake tracks, and gains most at 0.5-2 cm |d0| and at 5-15 cm production radius; above 2 cm |d0| the
  samples are too small (76 particles) to rank the two. The prompt tracks already find 72 %: the displaced seeds add
  14 points, mostly at |d0| ≥ 0.5 cm.
- **The displaced-seed fit is the weak part:** 1/R, d0 and z0 cores are 30-70 % wider than the hybrid's 5-parameter
  Kalman filter, and the z0 95 % width is 4-8 times wider (wrong r-z stubs kept or the bin-centre coefficient sets of
  the d0 classes); no calibration was done for the 5-parameter model (the prompt scale fit was reused). Only 310 of
  the displaced particles this chain finds carry a displaced-seed track (a d0 measurement); the rest are found by
  prompt tracks with d0 fixed to 0.
- **Statistics:** the TTbar displaced particles are mostly secondaries from material and long-lived hadrons (median
  production radius 10.7 cm); a proper displaced sample (`displaced_samples/`) replaces them when the physicist
  brings it.

### B6. Extra cost and latency of the displaced seeds [E]

Per Apollo, at 360 MHz, on the ported, filtered rate (99.9 % point 349 per nonant-event: **3 pipelines**):

| part | LUTs (high-cost) | DSPs | block RAM | UltraRAM |
|---|---|---|---|---|
| seed filter, 21 instances (it sees the raw seeds), 50 × 3 | 88k (2.6 %) | ≈ 170 | 0 | 0 |
| 3 displaced pipelines, 55 slots, 50 × 3 forests (R1 69k + R2 207k + R3 10k each) | 0.86M (24.8 %) | ≈ 1,850 (7.5 %) | 162 (3.0 %) | ≈ 380 (14.8 %; 13,467 five-parameter sets) |
| duplicate-removal bank extended for the displaced tracks (≈ 30 cells) | 24k | 0 | 0 | 0 |
| **displaced add-on, 50 × 3** | **≈ 0.97M (28 %)** | **≈ 2,020 (8.2 %)** | **162 (3.0 %)** | **≈ 380 (14.8 %)** |
| displaced add-on, 20 × 3 (filter and forests) | ≈ 0.56M (16 %) | ≈ 2,020 | 162 | ≈ 380 |

Without the filter (B3 ported rate, 99.9 % 2,588-3,387): 16-21 pipelines, ≈ 4.6-6.0M LUTs at the same per-pipeline
cost. **Prompt + displaced, upper bound with the seeding (part C):** 50 × 3 everywhere, 78 prompt slots: ≈ 3.7M LUTs
(107 %, does not fit); 50 × 3 with D2 / D4 capped at 8: ≈ 3.3M (94 %); **20 × 3 everywhere, 78 slots: ≈ 2.3M (67 %);
20 × 3 with D2 / D4 at 8: ≈ 2.1M (60 %)**. DSPs ≤ 29 %, block RAM ≤ 19 %, UltraRAM ≤ 43 % in all of these.
Latency: the displaced seeds come from the TrackletProcessorDisplaced step in parallel with the prompt
TrackletProcessor; the filter adds ≈ 45 ns and the pipelines run beside the prompt ones, so the chain's latency grows
by about 50 ns plus the larger duplicate-removal input. **The hybrid's extended chain has no published resource or
latency number.**

## Phase 2: deviations, guard stops, disk

All in `PLAN.md`, written before the numbers they govern unless marked:
- 9: the window rule changed to the smallest-area rectangle after the A1 diagnosis (the max-norm rule inflated r-φ).
- 10: the two-step trigger (> 8 slots) reached and not built; slot caps now applied in the choice (phase 1 did not).
- 11: the operating point and duplicates; price 50 beside the declared price 15 (the physicist then chose 50).
- 12 (material): the nano's hybrid is a 5-parameter fit; the 4-parameter hybrid emulated as the headline reference.
- 13, 16, 18: the displaced chain as built, the ported front end with its closure rule, price 50 for displaced.
- 14: the operating point picked at the 4-parameter hybrid's fake rate.
- 15: (c) containment: two (surface, pT) groups below the group line, the target kept at 99.5 % (the physicist).
- 17: disk overrun to 2.39 GB of 2.3 approved (reported; 2.75 GB approved; the 12.5 GB free-space check per job).
- **Guard stops and reruns:** 50-tree training killed at 1.616 GB (features rebuilt in float32 on index subsets);
  20-tree training killed at 1.403 GB (trained three surfaces at a time); the validation scan killed at 1.419 GB
  (options freed between thresholds, float32); each followed by a fix and a rerun of the step, no partial output used.
  The final part B job peaked at 1.397 GB (under the line). A first part B launch stopped at once on missing filter
  scores of the training files (scored, relaunched; nothing written).
- **File roles:** only TTbar 1, 2, 3, 5, 7 (training), 8 (validation), 9, 10 (test) and H→ττ 1-5 were read.
- **Disk:** phase-2 output 2.52 GB under `out/` (of 2.75 GB approved); internal disk 14.3 GB free at the end.

## Phase 2: files

- Plan and results: this file and `PLAN.md`; displaced samples: `displaced_samples/` (README, fetch and nano scripts,
  the five public file lists).
- Code (`~/smartpixels/scratch_local/ot_tf_brgbl/`): windows and containment `diag_windows.py`, `windows_p2.py`,
  `check_containment.py`, `win_iter.py`; drivers `run_p2a.py`, `run_p2c1.py`, `run_p2c.py`, `run_p2alt.py`,
  `run_p2vs4.py`, `run_p2cap8.py`; the hybrid references `hybrid/cmssw_kf.py` (`set_npar`), `hyb4.py`, `run_p2h4.py`;
  shared `chain.py` (slot caps, override), `evaluate.py` (emulated references), `pick.py` (working point);
  displaced `b2_counts.py`, `dispseeds.py` (upper side), `dispfront.py` (the ported front end), `dfront_closure.py`,
  `dseeds_report.py`, `dfilter.py`, `fitmodel5.py`, `dchain.py`, `dchain_eval.py`, `run_p2b3.py`, `run_p2front.py`,
  `run_p2f.py`, `run_p2b.py`; `probes/table_closure.py` (the 15-table check).
- Outputs (`out/`): `diag_windows.json`, `containment_4.json`, `containment_5.json`, `containment_5_posgen.json`,
  `slots_p2.json`, `slots_p2c.json`, `slots_p2c_posgen_check.json`, `pick_n{50,20}_p2{,c}_ttbar_f08.json`,
  `eval_p2_{val,test,test_htt}.json`, `eval_p2_price50_*`, `eval_p2_hyb5_*` (closure), `eval_p2_hyb4_*`,
  `eval_p2_vs4price{5,50}_hyb4_*`, `eval_p2c_hyb4_*` (the headline), `eval_p2c_cap8_hyb4_*`, `cost_p2.json`,
  `cost_p2c.json`, `hyb5_closure_*.json`, `hyb{4,5}_*.npz`, `b2_counts.json`, `dseeds_report.json`,
  `dseedsP_report.json`, `dfront_closure.json`, `dfilter_report_dseedsP.json`, `slots_d.json`, `dpick.json`,
  `deval_test.json`, `deval_test_htt.json`, `drun_*.json`; per-file candidates `cands4_*`, `cands5_*`, seeds
  `dseeds_*`, `dseedsP_*`, filter scores `dfilt_score_dseedsP_*`, finals `final_p2*`, records `drec_*`.
