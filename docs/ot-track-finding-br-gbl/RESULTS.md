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
