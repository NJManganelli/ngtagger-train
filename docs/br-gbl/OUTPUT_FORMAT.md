# Output track word of the SmartPixels board: three allocations (128, 160, 192 bits), one identical word for every destination

> **Correction 2026-11-27 (coordinator):** the 18,767 sets used here are not a bound. It is 3,023 barrel-only sets plus 8 × 1,968 disc sets counted on a sample. The geometrically reachable count is 38,761 (combinatorial ceiling 539,968). See `COEFFICIENT_TABLES.md`; a complete board-table design is being planned.


> Sets of cluster combinations carry plain names since 2026-11-25; see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

2026-11-24, 19:30 CST (clock read with `date`; the measurements of 18:40-19:05 are unchanged, the allocation is new).
Desk work plus cheap measurements on stored per-track arrays; nothing trained, no CMSSW change, nothing pushed.
Detector scenario AAAA, 200 pileup, study tier, placeholder angles and the stand-in cluster network: **no statement
here is about the real detector.**

> **Input-track mismatch, flagged 2026-11-24 22:29 CST.** Every track-MVA number in this document (clean-track MVA, the five predicted widths, the start-radius output, the shared network's size and cost) comes from models trained on **seedlessRefit (Kalman refit) tracks**: the `_seedlessRefit` models. The BR-GBL board feeds its track MVAs BR-GBL tracks, so these numbers do not describe it. They stay here as the benchmark. The `_BRGBL` models (the track MVAs and the joint network with the five regressed parameters, trained on BR-GBL tracks) are being trained; their numbers will replace these where they describe the board. From now on every track MVA names its input tracks: `_BRGBL`, `_seedlessRefit`, `_OT`, `_OTextended`.
>
> **Update 2026-11-25 07:10 CST: the `_BRGBL` models are trained** (`track-mvas-unattached-clusters/SHARED_NETWORK.md`, section "Track MVAs_BRGBL"). The output-word check on them: the MVA fields (clean logit 6 bits, widths 7, start-radius logits 5) change the information by at most 0.7 %, and the corrected parameters' cores and 95 % widths by at most 0.8 %. No field needs a new width. Which network the board carries awaits the physicist's ruling, so the track-MVA numbers below remain the `_seedlessRefit` benchmark.
>
> **Ruling 2026-11-26, 21:16 CST (the physicist, through the coordinator): the 192-bit word's covariance set number
> is 15 bits, taking 2 of the 5 reserved bits** (`CMSSW_PORT_PLAN.md`, question 7, option a).
> - The 13 bits below were sized for the 7,139 sets of the table before the z0 class. The final table addresses
>   7,543 sets, and a complete table is estimated at 10,194-18,767 (`ALGORITHM.md` 6b).
> - The 192 column of section 1 now reads: set number 15, reserved 3. The bit sum is
>   80 + 39 + 15 + 8 + 18 + 4 + 15 + 10 + 3 = 192.

Labels: **[M]** measured here on stored test outputs; **[W]** from `TTTrack_TrackWord.h` (the present 96-bit word);
**[L]** looked up, source given; **[E]** estimated (arithmetic or rough, said which); **[given]** by the physicist or by
the two studies this builds on.

**Rulings applied (physicist, 2026-11-24, after the first version of this note):**
1. No track-parameter field goes below today's width (1/R 15, φ0 12, tan λ 16, z0 12, d0 13). A field grows where
   the measurement says so.
2. Three complete allocations at 128 bits (2 link words), 160 bits (2.5 words: two tracks packed in 5 words, as
   today's 96-bit word packs two tracks in 3) and 192 bits (3 words). Each sums exactly to its total; any leftover
   is an explicit reserved field.
3. **One identical word for Correlator Layer 1, the GTT and the GMT.** The per-destination subsets of the first
   version are dropped.

## Answer first

1. **The three words** (section 1, full table):
   - **128 bits.** The track parameters at the measured need: 1/R 15, φ0 14, tan λ 16, z0 16, and d0 13 with a
     nonuniform code that matches a uniform 17-bit d0 in quality. Every MVA output at its measured sufficient width
     (information loss 0.06-0.93 % each), and the 8-bit surface pattern. No reserve.
   - **160 bits.** d0 17 bits uniform; every MVA output one bit above sufficient (losses 0.03-0.48 %); the OT χ² and
     hit-pattern fields as today (18 bits) for consumers that keep today's cuts; 1 bit reserved.
   - **192 bits.** As 160, plus tan λ 17, the chain's fit χ² (4), the covariance set number (13; it gives the fit's
     bin-averaged model covariance, not the per-track covariance) and the empty-surface reasons (10); 5 bits reserved.
2. **Links per destination** (208 tracks per 450 ns, both eta sectors in one stream; in brackets one eta sector per
   link) [E: payload arithmetic]:

   | word | 25 Gb/s | 56 Gb/s | 112 Gb/s |
   |---|---|---|---|
   | 128 | 3 [4] | 2 [2] | 1 [2] |
   | 160 | 4 [4] | 2 [2] | 1 [2] |
   | 192 | 4 [4] | 2 [2] | 1 [2] |

   Output links per unit for the three destinations at the ruled rates (Correlator Layer 1 and the GTT at 25 Gb/s,
   the GMT at 56 / 112 Gb/s): **128: 8 / 7 [10]; 160: 10 / 9 [10]; 192: 10 / 9 [10].**
3. **Which total I would choose (for the physicist to decide): 192.**
   - With one eta sector per link (the Apollo's convention) all three totals take the same links.
   - With both sectors packed, 160 and 192 take the same links, and 128 saves one 25 Gb/s link per destination
     (2 per unit).
   - So 160 never saves a link over 192. 192 adds the legacy quality fields, the fit χ², the covariance set number,
     the empty-surface reasons, one more tan λ bit and a 5-bit reserve, in plain 3-word alignment.
   - 128 is the choice if those 2 links per unit matter more than all that. It needs the nonuniform d0 decoder and
     keeps no reserve.
   - Caveat for 192: 52 tracks of 3 words fill the 156-word packet of a 25 Gb/s link exactly; nothing is left for
     framing.
4. **1/R stays at 15 bits; the range is widened to ±0.0072 cm⁻¹.**
   - The LSB becomes 4.39 × 10⁻⁷ cm⁻¹ against today's 3.66 × 10⁻⁷ (1.2 times coarser, still about 30 times finer than
     the measured need), with ≤ 0.03 % change in any class [M].
   - What it buys: today's clamp at ±0.006 cuts 0.73-0.77 % of improved tracks and narrows the prompt 95 % width by
     1.2-1.3 % [M].
   - Keeping today's LSB exactly needs 16 bits at ±0.012.
5. **trkMVA1 latency** [L]: 33 ns in firmware (Brown, CTD 2022), 13 clock cycles (Brown, Fast ML 2023), 3 clock
   cycles estimated by conifer (Savard, ICHEP 2022); **removing it saves about 35-55 ns [E]** (section 4a).
6. **Stubs instead of fitted tracks** [L + E]: about 0.95-1.1 µs leaves the track finder (the Kalman filter, about
   1 µs, the track-quality stage and the output formatting); the SmartPixels board adds about 50 ns; **net about
   0.85-1.0 µs saved**. It fits 3 input links per eta sector only instead of the fitted parameters; it is an
   architecture change (section 4b).

## 1. The three allocations

Allocation rule: track parameters at max(today's width, the measured need = sufficient + 1 bit); then the clean-track
MVA, the five predicted widths, the start-radius logits and the surface pattern; then, as room allows, the OT χ² and
hit-pattern fields, the fit χ², the covariance set number, the empty-surface reasons, reserve.

"Sufficient" and "need" are the measurements of section 1a (definitions in section 3). The cost column gives the
measured change at the allocated width [M], offset-averaged over 8 grid shifts. Track parameters show the core / 95 %
width change of (estimate − truth) on the test tracks (TTbar 9, 10 and H→ττ 5) for prompt / b/c-hadron daughters /
displaced, over the three stored estimates (seedlessRefit, the recommended chain, the 50 trees × depth 4 chain).
MVA outputs show the information loss in the prompt / displaced window, on the shared-network study's test events.
"High-pT central" = prompt tracks with pT ≥ 10 GeV at |η| < 0.8 (361 tracks; noise ±1-5 %).

| field | today [W] | sufficient [M] | need [M] | **128** | **160** | **192** | measured cost at the allocated width |
|---|---|---|---|---|---|---|---|
| valid | 1 | 1 | 1 | 1 | 1 | 1 | — |
| 1/R | 15 (±0.006) | 10 (±0.0072) | 11 | **15 (±0.0072)** | **15 (±0.0072)** | **15 (±0.0072)** | ≤ 0.03 % in every class and the high-pT central subset. Today's ±0.006 clamp: prompt 95 % −1.2 to −1.3 %, displaced core −0.4 to −1.0 % |
| φ0 | 12 | 13 | 14 | 14 | 14 | 14 | ≤ 0.1 % (core, every class; b/c within ±0.7 noise); high-pT central −0.2 to +0.5 ± 1.5-2.3 %. Today's 12: b/c core +2.7 to +3.4 %, high-pT central +17 to +21 % |
| tan λ | 16 | 15 | 16 | 16 | 16 | **17** | At 16: prompt ≤ 0.1 %, b/c −0.6 to +1.2 ± 0.9-1.3 %, high-pT central +5.6 to +8.0 ± 3.7-5.6 %. At 17: +0.6 % for that subset [E: analytic] |
| z0 | 12 | 15 | 16 | 16 | 16 | 16 | prompt ≤ 0.1 %, b/c +0.2 to +0.8 ± 0.7-1.0 %, displaced core ≤ 0.1 % (95 % −0.4 %: the ±20.47 cm clamp, as today). Today's 12: prompt +8 %, b/c +25 to +26 %, high-pT central +70 to +75 % |
| d0 | 13 uniform | 16 uniform / 12 nonuniform | 17 / 13 | **13 nonuniform** | 17 uniform | 17 uniform | 13 nonuniform (steps 1.25 µm to 1 mm, 5 to 3 mm, 20 to 1 cm, 80 to 3 cm, 320 to 16 cm): prompt −0.05 to +0.12 %, b/c +0.02 to +0.44 %, displaced ≤ 0.14 %, high-pT central +0.3 to +1.5 ± 1.3 %. 17 uniform: b/c −0.16 to +0.26 %, high-pT central +2.1 to +3.7 ± 2-3 %. Today's 13 uniform: prompt +5.5 to +5.9 %, b/c +20 to +23 % |
| clean-track MVA (logit) | 0 | 5 | 6 | 5 | 6 | 6 | 5: −0.31 % / −0.10 %; clean efficiency at 10 % non-clean kept 0.686 against 0.696 unquantized. 6: −0.22 % / −0.06 %, 0.693 |
| predicted d0 width (log σ̂) | 0 | 6 | 7 | 6 | 7 | 7 | 6: −0.93 % / −0.14 %. 7: −0.37 % / −0.08 % |
| predicted z0 width | 0 | 5 | 6 | 5 | 6 | 6 | 5: −0.88 % / −0.91 %. 6: −0.24 % / −0.03 % |
| predicted tan λ width | 0 | 5 | 6 | 5 | 6 | 6 | 5: −0.45 % / +0.27 %. 6: −0.48 % / +0.23 % (both within ±0.4 % errors) |
| predicted 1/R width | 0 | 6 | 7 | 6 | 7 | 7 | 6: −0.06 % / −0.66 %. 7: −0.06 % / −0.23 % |
| predicted φ0 width | 0 | 6 | 7 | 6 | 7 | 7 | 6: −0.65 % / −0.29 %. 7: −0.35 % / +0.55 % (displaced within error) |
| start radius beyond 0.01 cm (logit) | 0 | 4 | 5 | 4 | 5 | 5 | 4: −0.47 %. 5: −0.19 % |
| start radius beyond 0.1 cm (logit) | 0 | 4 | 5 | 4 | 5 | 5 | 4: −0.69 %. 5: −0.18 % |
| start radius beyond the first crossing (logit) | 0 | 4 | 5 | 4 | 5 | 5 | 4: −0.51 %. 5: −0.17 % |
| inner surface pattern (IL1-IL4, ID1-ID4 attached) | 0 | 7 (code) | 8 | 8 | 8 | 8 | plain bits, lossless |
| OT χ² r-φ, χ² r-z, bend χ² | 4 + 4 + 3 | 0 | 0 | 0 | 4 + 4 + 3 | 4 + 4 + 3 | as today; only for consumers that keep today's cut-based selections (the clean-track MVA already reads them) |
| OT hit pattern | 7 | 0 | 0 | 0 | 7 | 7 | as today, same reason |
| track-quality MVA (trkMVA1) | 3 | 0 | 0 | 0 | 0 | 0 | replaced by the clean-track MVA |
| other MVAs | 6 | 0 | 0 | 0 | 0 | 0 | replaced by the clean-track MVA (displaced window) and the start-radius logits |
| fit χ² of the chain (binned χ²/dof) | 0 | 0 | 0 | 0 | 0 | 4 | not stored per track; bins to be set on the chain's χ² |
| covariance set number: **the fit's bin-averaged model covariance** | 0 | — | 13 (15 since the z0 class) | 0 | 0 | **15** (ruling 2026-11-26; was 13) | not the per-track covariance; limits in section 1g |
| empty-surface reasons (8 "crossed" bits + 2 "left empty by the price rule") | 0 | — | 10 | 0 | 0 | 10 | |
| reserved | — | — | — | 0 | 1 | **3** (was 5) | |
| **total** | **96** | | | **128** | **160** | **192** | |

- **Bit sums:**
  - 128 = 75 (valid and track parameters) + 33 (clean-track MVA and the five widths) + 12 (start radius)
    + 8 (pattern);
  - 160 = 79 + 39 + 15 + 8 + 18 (OT fields) + 1;
  - 192 = 80 + 39 + 15 + 8 + 18 + 4 + 15 + 10 + 3 (ruling 2026-11-26; before it, 13 for the set number and 5
    reserved).
- **The nonuniform d0 code beats today's 13 bits at the same width**: b/c core +0.02 to +0.44 % against +20 to +23 %
  for today's uniform 13. It equals a uniform 17-bit d0 in quality (section 1c). The receiver needs a five-segment
  decoder (comparators and shifts) [E]. In 160 and 192 the uniform 17 is used because room allows; swapping in the
  nonuniform 13 frees 4 bits there (160: room for the fit χ²; 192: reserve 9).
- **128 with a uniform d0 instead** (17 bits) must take 4 bits from the MVA outputs. For example, the start-radius
  logits at 3 bits (losses 2.0 %, 1.7 %, 1.9 % [M]) and the surface pattern as a 7-bit code (lossless on the test
  tracks, 79 patterns).
- **Today's widths alone** (1/R 15, tan λ 16 and the rest at sufficient) with the MVA outputs at sufficient would
  also total 128: φ0 13, z0 15, d0 16 uniform, pattern as a 7-bit code. The 128 above gives φ0 and z0 one more bit
  each and the plain pattern instead, by using the nonuniform d0.
- **Not in any of the three:** the covariance written out (about 75-90 bits [E]), or its 10 correlations alone
  (about 50-60 [E]).

### Links per destination and per unit

| word | per destination, both eta sectors in one stream: 25 / 56 / 112 Gb/s | one eta sector per link: 25 / 56 / 112 Gb/s | per unit, three destinations, ruled rates (Correlator Layer 1, GTT at 25 Gb/s; GMT at 56 / 112 Gb/s) | per unit, all at 25 / 56 / 112 Gb/s |
|---|---|---|---|---|
| today, 96 | 2 / 1 / 1 | 2 / 2 / 2 | 5 / 5 [6] | 6 / 3 / 3 [6 / 6 / 6] |
| **128** | **3 / 2 / 1** | **4 / 2 / 2** | **8 / 7 [10]** | 9 / 6 / 3 [12 / 6 / 6] |
| **160** | **4 / 2 / 1** | **4 / 2 / 2** | **10 / 9 [10]** | 12 / 6 / 3 [12 / 6 / 6] |
| **192** | **4 / 2 / 1** | **4 / 2 / 2** | **10 / 9 [10]** | 12 / 6 / 3 [12 / 6 / 6] |
| earlier 256-bit word | 6 / 3 / 2 | 6 / 4 / 2 | 15 / 14 [16 / 14] | 18 / 9 / 6 [18 / 12 / 6] |

- [E: arithmetic] links = ⌈208 × bits / payload⌉ packed, 2 × ⌈104 × bits / payload⌉ per eta sector. The payload is
  9,984 bits per 450 ns per 25 Gb/s link (156 words of 64 bits) [given], scaled linearly to 22,364 at 56 Gb/s and
  44,728 at 112 Gb/s.
- The word-aligned counts are the same: 78 tracks of 2 words, 62 of 2.5 words (31 pairs) or 52 of 3 words per
  25 Gb/s link.
- **192 bits fill the 25 Gb/s packet exactly** (52 × 3 = 156 words per link, 104 per eta sector on 2 links), as the
  input links already do under the I/O ruling [given]; no word is left for framing.
- Links per unit: clusters 9 / 12 at 112 Gb/s + 4 track inputs + the outputs above: 128: 20-26; 160 and 192: 22-26
  (the earlier 256-bit budget: 27-32) [E].
- The earlier per-destination subsets (different words for Correlator Layer 1, the GTT and the GMT) are dropped by
  the physicist's ruling: the word must be identical for all destinations.

### 1a. Measured need per field (the measurements behind the allocations)

Definitions (section 3): **sufficient** = the smallest width at which quantization changes the core width and the
95 % width of (estimate − truth) by less than 1 % for the most precise class (b/c-hadron daughters for every track
parameter), keeping the stated range; for an MVA output, the smallest width at which the test information drops by
less than 1 % of the output's information (or by less than the paired error of the drop) in both windows.
**Need** = sufficient + 1 bit (the LSB halved; quantization then adds at most about 0.25 % to that class's core),
called "recommended" in the first version; the allocations of section 1 take max(today's width, need) for the track
parameters. "Resolution" gives core / 95 % half-widths of (estimate − truth) on the test tracks
(TTbar 9, 10 and H→ττ 5 combined; 40,936 prompt, 1,454 b/c-hadron daughters, 4,780 displaced) [M]: OT track as stored;
seedlessRefit as stored; the rank-then-fit chain's recommended selection (50 trees × depth 3 ranker, inner top, second or skip,
price 100; the stored per-track estimate of that ranker has the regression-fitted step 1). Units per field.

| field | meaning, units | initial bits [W] (range, LSB) | resolution it must carry [M]: prompt / b/c / displaced, core (95 %) | sufficient bits | need (sufficient + 1) | notes |
|---|---|---|---|---|---|---|
| valid | track present | 1 | — | 1 | 1 | |
| 1/R (`rInv`) | signed curvature, cm⁻¹ (pT [GeV] = 0.0114 / \|1/R\|) | 15 (±0.006, LSB 3.66 × 10⁻⁷) | 10⁻⁵ cm⁻¹. OT 8.2 (26) / 3.8 (19) / 14 (118); seedlessRefit 8.0 (29) / 5.0 (21) / 15 (125); recommended 6.9 (26) / 3.8 (18) / 15 (136). \|η\| < 0.8: 4.3 / 2.7; prompt pT ≥ 10 GeV at \|η\| < 0.8: 1.4 | **10** at ±0.0072 (LSB 1.4 × 10⁻⁵) [M at ±0.006 and ±0.012, analytic at ±0.0072] | 11 at ±0.0072 (LSB 7.0 × 10⁻⁶); **allocated 15 at ±0.0072** (ruling: not below today's 15; LSB 4.39 × 10⁻⁷) | **Range change proposed:** 0.73-0.77 % of improved tracks have \|1/R\| > 0.006 (fitted pT below 1.9 GeV; OT tracks 0 %); the clamp alone narrows the prompt 95 % width by 1.3 % [M]; at ±0.0064 0.09-0.10 % remain, at ±0.0072 0.02 %. Today's LSB is 5 bits finer than the measured need; it is kept (ruling) |
| φ0 (`phi`) | azimuth at closest approach, relative to the phi-sector centre, rad | 12 (±π/4, LSB 0.383 mrad) | mrad. OT 3.8 (11) / 1.9 (7.4) / 5.7 (43); seedlessRefit 1.19 (5.4) / 0.62 (5.1) / 3.5 (45); recommended 1.22 (5.6) / 0.62 (5.3) / 4.6 (55). \|η\| < 0.8: 0.78 / 0.49; prompt pT ≥ 10 GeV at \|η\| < 0.8: 0.19 | **13** (LSB 0.19 mrad) [M, analytic 13] | **14** (LSB 0.096 mrad) | Today: b/c core +3 % [M]. Range kept; the sector-local range actually used was not checked (one bit less if it stays within ±0.39 rad) |
| tan λ (`tanL`) | cot θ | 16 (±8, LSB 2.44 × 10⁻⁴) | 10⁻³. OT 8.2 (36) / 4.8 (18) / 9.5 (47); seedlessRefit 2.6 (19) / 1.1 (12) / 6.9 (62); recommended 2.7 (20) / 1.3 (18) / 8.5 (111). \|η\| < 0.8: 0.97 / 0.60; prompt pT ≥ 10 GeV at \|η\| < 0.8: 0.31 | **15** (LSB 4.9 × 10⁻⁴) [M, analytic 15] | **16** (unchanged) | Range kept (\|tan λ\| > 6: 0.02-0.03 %). The central high-pT subset (under 1 % of tracks) sees +2.5 % at 16 bits [E: analytic]; 17 bits would keep it under 1 % |
| z0 | longitudinal impact parameter, cm | 12 (±20.47, LSB 99.9 µm) | µm. OT 2,305 (8,390) / 1,705 (5,950) / 3,170 (15,700); seedlessRefit 90 (1,490) / 48 (1,450) / 997 (19,900); recommended 92 (1,180) / 54 (2,550) / 1,550 (27,100). \|η\| < 0.8: 41 / 33; \|η\| 1.6-2.4: 239 / 109; prompt pT ≥ 10 GeV at \|η\| < 0.8: 25 | **15** (LSB 12.5 µm) [M; prompt alone 14; analytic 14-15] | **16** (LSB 6.2 µm) | **Today's 12 bits widen the prompt core by 8 % and the b/c core by 26 %** [M, recommended chain]. Range kept (0.07 % beyond, saturated as today). A value-dependent code saves nothing (the width does not depend on \|z0\|) |
| d0 | signed transverse impact parameter, cm | 13 (±16, LSB 39.1 µm) | µm. OT 609 (1,640) / 344 (1,150) / 976 (8,580); seedlessRefit 36 (434) / 20 (656) / 418 (9,130); recommended 38 (330) / 22 (612) / 568 (10,240). \|η\| < 0.8: 25 / 18; prompt pT ≥ 10 GeV at \|η\| < 0.8: 8 | **16** uniform (LSB 4.9 µm) [M: b/c +0.7 to +1.0 %, noise ±0.4-0.7 %]; **12** with the nonuniform code below [M] | **17** uniform (LSB 2.4 µm); **13** nonuniform | **Today's 13 bits widen the b/c core by 21 % and the prompt core by 6 %** [M]. Judgement: at 16 bits the recommended chain's b/c core changes +1.04 ± 0.66 % (strictly above 1 %, within its noise); seedlessRefit (+0.66 %) and the 50 trees × depth 4 chain (+0.99 %) pass, so 16 is taken; the strict reading gives 17, which is the need anyway. Range kept at ±16 cm for the displaced (extended) collection; in these prompt-collection test files \|d0\| < 3 cm (0.01 % above 2 cm) |
| χ² r-φ | OT fit χ²/dof, 16 bins | 4 | — | 0 | 0 | The three OT χ² values, the stub count, the missing interior layers (hit pattern) and trkMVA1 are inputs of the clean-track MVA (the common input list), so their quality information reaches consumers through it; the fit they describe is not the fit whose parameters are sent. Keep (18 bits) only if a consumer keeps its present cut-based selection unretuned |
| χ² r-z | OT fit χ²/dof, 16 bins | 4 | — | 0 | 0 | as above |
| bend χ² | OT stub-bend χ²/dof, 8 bins | 3 | — | 0 | 0 | as above |
| OT hit pattern | layers with a stub | 7 | — | 0 | 0 | as above; the inner surface pattern takes its place for consumers that count hits |
| track-quality MVA (trkMVA1) | P(genuine), 8 bins | 3 | — | **0** | **0** | replaced by the clean-track MVA |
| other MVAs | two specialised selections | 6 | — | **0** | **0** | replaced by the clean-track MVA (its displaced window) and the start-radius outputs |
| **new:** inner surface pattern | attached cluster on IL1, IL2, IL3, IL4, ID1, ID2, ID3, ID4 | 0 | 79 distinct patterns on the test tracks, entropy 3.5 bits, 63 cover 99.9 % [M] | **7** (a code for the 79 patterns) | **8** (one bit per surface, no decoding table) | Optional, why a surface is empty: +8 "crossed" bits (attached / crossed but nothing above the score threshold / not crossed: 250 distinct, entropy 3.9 bits [M]) and +2 bits "left empty by the price rule" on the two innermost inner surfaces of the inner top, second or skip choice (not stored per track) |
| **new:** fit χ² (inner) | χ² of the chain's broken-line fit over the chosen clusters | 0 | not stored per track | 0 | 0 | The clean-track MVA reads the per-surface χ² terms. Optional 4 bits (the OT word's 16 χ²/dof bins) for monitoring or cut-based consumers |
| **new:** clean-track MVA | logit of P(clean track), 100 trees × depth 3 per window | 0 | information 0.0431 ± 0.0022 nats per track (prompt window), 0.483 ± 0.008 (displaced) [M] | **5** (logit, range −7.4 to 6.0) [M] | **6** | probability domain needs 8 bits [M]; at 6 bits the clean efficiency at 10 % of non-clean tracks kept is 0.693 against 0.696 [M] |
| **new:** predicted d0 width | log σ̂(d0), σ in µm | 0 | 0.189 ± 0.007 / 1.055 ± 0.046 nats (prompt / displaced window) [M] | **6** (1.91 to 9.57) | **7** | |
| **new:** predicted z0 width | log σ̂(z0), µm | 0 | 0.931 ± 0.026 / 1.271 ± 0.041 | **5** (2.68 to 11.37) | **6** | |
| **new:** predicted tan λ width | log σ̂(tan λ), units of 10⁻⁵ | 0 | 0.644 ± 0.027 / 0.514 ± 0.034 | **5** (3.21 to 9.74) | **6** | |
| **new:** predicted 1/R width | log σ̂(1/R), units of 10⁻⁶ cm⁻¹ | 0 | 0.471 ± 0.007 / 0.881 ± 0.069 | **6** (2.76 to 7.72) | **7** | 5 bits loses 1.6 ± 0.8 % in the displaced window [M] |
| **new:** predicted φ0 width | log σ̂(φ0), µrad | 0 | 0.166 ± 0.008 / 0.483 ± 0.067 | **6** (5.28 to 11.07) | **7** | 5 bits loses 1.01 % (prompt) [M] |
| **new:** start radius beyond 0.01 cm | logit of P(produced beyond 0.01 cm) | 0 | 0.169 ± 0.005 nats [M] | **4** (−5.54 to 4.75) | **5** | probability domain 5 bits |
| **new:** start radius beyond 0.1 cm | logit of P(produced beyond 0.1 cm) | 0 | 0.188 ± 0.004 | **4** (−6.81 to 3.52) | **5** | probability domain 6 bits |
| **new:** start radius beyond the first crossing | logit of P(produced beyond the track's first inner-surface crossing; 16.2 cm without a crossing) | 0 | 0.135 ± 0.004 | **4** (−8.77 to 1.57) | **5** | probability domain 8 bits |
| *optional:* covariance written out | 5 log variances + 10 correlations of the fitted parameters | 0 | — | about 75 [E: 5 bits each] | about 90 [E: 6 bits each] | The variances repeat what the five predicted widths carry better (section 1g); the 10 correlations alone: about 50 / 60 [E] |
| *optional:* the fit's bin-averaged model covariance | number of the fixed-coefficient set the track was fitted with | 0 | — | 13 (7,139 sets used) [given: set count] | 13 | **Not the per-track covariance**: constant per bin of the fit; limits in section 1g. With the receiver recomputing the \|η\| and pT bins from the sent tan λ and 1/R, 4 ladder bits + the surface pattern suffice, wrong at bin edges [E] |

All "[M]" sufficiency numbers are from quantizing the stored estimates or outputs on test tracks; the code and outputs
are listed at the end. The totals of this first version (122 bits sufficient, 137 with one bit of margin) are
superseded by the allocations of section 1; with today's widths as a floor the same content is 141 bits.

### 1b. How the resolution varies, and why the need has one bit of margin

- **|η| changes the answer by about one bit** [M, recommended chain]: z0 prompt core 41 µm at |η| < 0.8, 70 µm at
  0.8-1.6, 239 µm at 1.6-2.4; tan λ 0.97, 2.1, 7.2 × 10⁻³; d0 25, 35, 61 µm; φ0 0.78, 1.12, 2.0 mrad; 1/R 4.3, 5.4,
  13.5 × 10⁻⁵ cm⁻¹. The central (|η| < 0.8) b/c-hadron daughters are 1.2-2.2 times more precise than the class as a
  whole (d0 1.2, φ0 1.3, 1/R 1.4, z0 1.6, tan λ 2.2).
- **pT changes it by one or two bits**: prompt tracks above 10 GeV at |η| < 0.8 (361 of 40,936) have d0 8 µm, z0
  25 µm, φ0 0.19 mrad, 1/R 1.4 × 10⁻⁵ cm⁻¹, tan λ 0.31 × 10⁻³. At the need widths quantization adds, by the
  analytic rule, 0.4 % (d0), 0.3 % (z0), 1.1 % (1/R), 1.05 % (φ0) and 2.5 % (tan λ) to their cores [E].
- So the one-bit margin of the need covers central |η| for every parameter and the central high-pT subset to within about 1 %,
  except tan λ (2.5 %; 17 bits would cover it). It also leaves room for a better real-sensor resolution (a factor 2
  in width costs one bit).
- **The rank-then-fit chain's resolution is close to seedlessRefit's**, so the widths do not depend on which of the
  two is sent. 1/R is better than both stored fits (prompt 6.9 against 8.0 × 10⁻⁵ cm⁻¹).
- The 50 trees × depth 4 inner top, second or skip selection (broken-line chain) gives the same widths within 0.5 bit [M].

### 1c. Nonuniform codes for d0 and z0 (measured; not chosen)

**d0:** the precision needed falls with |d0|: tracks with |d0| < 0.01 cm (82 % of matched tracks) have cores of 10-31
µm, 0.01-0.1 cm 11-36 µm for b/c daughters and displaced, 0.1-0.3 cm about 0.5-1.5 mm, 0.3-1 cm 4-5 mm, 1-3 cm 10-16 mm
[M]. Piecewise-uniform codes, offset-averaged changes of the core width (95 % width changes all below 0.25 %) [M],
recommended chain:

| code (step up to each \|d0\|) | codes per sign | bits | prompt | b/c | displaced |
|---|---|---|---|---|---|
| uniform, LSB 9.8 µm | 16,384 | 15 | +0.4 % | +2.4 % | 0.0 % |
| uniform, LSB 4.9 µm | 32,768 | 16 | +0.2 % | +1.0 % | 0.0 % |
| uniform, LSB 2.4 µm | 65,536 | 17 | 0.0 % | −0.2 % | 0.0 % |
| 5 µm to 1 mm, 10 to 3 mm, 20 to 1 cm, 80 to 3 cm, 160 to 16 cm | 1,812 | 12 | +0.1 % | +1.3 % | +0.2 % |
| **2.5 µm to 1 mm, 10 to 3 mm, 40 to 1 cm, 160 to 3 cm, 640 to 16 cm** | 1,103 | **12** | 0.0 % | +0.7 % | +0.4 % |
| **1.25 µm to 1 mm, 5 to 3 mm, 20 to 1 cm, 80 to 3 cm, 320 to 16 cm** (the 128-bit allocation) | 2,206 | **13** | −0.05 % | +0.02 % | +0.14 % |
| 5 µm to 1 mm, 20 to 3 mm, 80 to 1 cm, 320 to 3 cm, 1,280 to 16 cm | 552 | 11 | +0.1 % | +1.9 % | +0.2 % |

- **A nonuniform d0 code saves 4 bits at the sufficient level (12 against 16) and at the need (13 against 17)**, at
  the same quality. The 13-bit code (measured, params3.py) changes the b/c core by +0.02 to +0.44 % over the three
  estimates and the high-pT central subset by +0.3 to +1.5 ± 1.3 %: as good as a uniform 17-bit d0, and far better
  than today's uniform 13 bits (+20 to +23 %). Cost: a five-segment decoder at each receiver (comparators and shifts) [E].
- Caveat: these prompt-collection files have no track beyond |d0| = 3 cm, so the steps above 3 cm are untested.
- **z0: no saving.** The width does not depend on |z0| (prompt core 87, 92, 98 µm at |z0| < 2, 2-5, 5-10 cm; 167 µm
  at 10-15 cm, 2 % of tracks) [M]. It depends on |η| instead, which in a fixed-width field saves nothing.
- Not measured: a tan λ code with steps growing with |tan λ| (its width grows about 7-fold from |η| < 0.8 to 1.6-2.4)
  might save 1-2 bits in the same way.

### 1d. MVA outputs: logit or probability

- Uniform steps between the 0.1 % and 99.9 % points of the **training** tracks' values (one range for both windows,
  since one field carries the track's own window), clamped outside, decoded at the step centre [M].
- **The logit domain is cheaper for every probability:** clean-track MVA 5 against 8 bits; start radius 4 against 5,
  6 and 8 bits. 97.7 % of prompt training tracks are clean, so in the probability domain the information sits in
  the last few percent below 1.
- **Predicted widths** (log σ̂): 5-6 bits. Rule of thumb: a step Δ in ln σ costs about Δ²/12 nats per track [E]; for
  d0 at 6 bits Δ = 0.12 gives 0.0012, measured 0.0018 (prompt).
- The network's internal 8-bit fixed point does not set these widths: its outputs are the adder-tree sums [given], and
  only the transmitted value is rounded here.
- Test tracks for the MVA outputs: **the shared-network study's own test events** (27,417 prompt-window and 4,848
  displaced-window tracks, 31,775 with a particle for the start radius). They come from its event-level split of
  TTbar 1, 2, 3, 5, 7, 8, 9, 10 and H→ττ 1, 2, 3; TTbar 9 and 10 also hold its training events. No track of TTbar 4,
  6 or H→ττ 7, 8 is in its files.

### 1e. The surface pattern

- On the test tracks [M], recommended chain (top choice after the score threshold 0.1):
  - 3.9 surfaces attached on average (4.2 crossed);
  - the attached pattern takes 79 distinct values (63 cover 99.9 %; entropy 3.5 bits);
  - the three-state pattern (attached / crossed but empty / not crossed) takes 250 distinct values (209 cover
    99.9 %; entropy 3.9 bits).
- A table code is possible: 7 bits for the attached pattern, or 8 bits for all 250 three-state patterns, but only
  lossless on these tracks.
- Plain bits need no table: 8 (attached) or 16 (two per surface).
- Recommended: the plain 8 bits; the empty-surface reasons optional.

### 1f. Ranges proposed

- **Only one: 1/R from ±0.006 to ±0.0072 cm⁻¹, at today's 15 bits.** The LSB becomes 4.39 × 10⁻⁷ cm⁻¹ (today
  3.66 × 10⁻⁷, 1.2 times coarser); measured change ≤ 0.03 % in every class, against the clamp's −1.2 to −1.3 % on the
  prompt 95 % width and −0.4 to −1.0 % on the displaced core today [M]. Today's LSB exactly would need 16 bits at
  ±0.012 (also ≤ 0.03 %).
- Kept: d0 at ±16 cm (the displaced collection; ±4 cm would save 2 bits for prompt tracks only), z0 at ±20.47 cm,
  tan λ at ±8, φ0 at ±π/4.

### 1g. Covariance (optional): what the set number carries, and which width predictor matches the residuals

**What the set number is.** The fixed-coefficient broken-line fit uses one coefficient set per bin:
- |η| of 0.1, 4 pT bins, the pattern of surfaces with a cluster, the ladder bits;
- 7,139 sets in all, 985 from training tracks and 6,154 computed from the model [given].

Its covariance is a model covariance, constant per bin. Sending the set number (13 bits), and holding the 7,139 ×
15 values at the receiver (about 1.7 Mbit, about 48 block RAMs of 36 kb [E]), gives the receiver **the fit's
bin-averaged model covariance, not the track's own covariance.**

**Limits:**
- the per-track covariance depends on where the track crosses each surface (the radius within a barrel layer varies
  by up to 30 % [given]), on its momentum and crossing angles within the bin, and, in a real system, on per-cluster
  errors if the sensor reports them;
- the bin model does not follow the track's actual errors: wrong cluster choices, non-Gaussian OT errors, the
  displaced tracks' larger errors;
- with the bins recomputed at the receiver from the improved tan λ and 1/R, tracks near bin edges get a neighbouring
  set [E].

**The relevant per-track uncertainty is carried by the five predicted widths** (the network's log σ̂ outputs, in the
table above). Which predictor matches the actual residual widths best was measured [M] where stored arrays exist:
- the residuals are seedlessRefit's on the shared-network study's test tracks (the residuals the network was trained
  for);
- the per-track covariance is the seedlessRefit Kalman solve's stored final variances;
- the "bin model" is those variances averaged over the training tracks of each bin of the table key (without the
  ladder bits, which the cache lacks);
- "bin empirical" is the training tracks' mean squared residual per bin;
- "scaled" variants have one factor per parameter and window fitted on training tracks.

The rank-then-fit chain stores neither a per-track covariance nor its bin model per track, so it could not be compared
directly.

Information against the window's constant width (nats per track, Gaussian loss of the tree report; paired against the
network) and the pull core width (half of 16-84 % of residual / σ; 1.00 = calibrated) in quintiles of each
predictor's σ:

| parameter, window | network | per-track covariance | per-track, scaled | bin model | bin model, scaled | bin empirical |
|---|---|---|---|---|---|---|
| d0, prompt | **0.189 ± 0.007**; pulls 0.87-0.96 | 0.117 (−0.072 ± 0.020); 0.98-1.04 | 0.152 (−0.037 ± 0.014) | 0.060 (−0.129 ± 0.011); 1.00-1.01 | 0.105 | 0.100 |
| z0, prompt | **0.931 ± 0.026**; 0.63-0.86 | −0.82 (−1.76 ± 0.25); 1.03-1.16, 95 % pulls 2.2-3.0 | 0.485 | −4.07; 1.03-1.12 | 0.072 | 0.214 |
| tan λ, prompt | **0.644 ± 0.027** | 0.322 (−0.32 ± 0.04) | 0.544 (−0.10 ± 0.02) | −0.70 | 0.210 | 0.374 |
| 1/R, prompt | **0.471 ± 0.007**; 0.94-1.06 | 0.271 (−0.200 ± 0.011) | 0.271 | 0.282 | 0.282 | 0.300 |
| φ0, prompt | **0.166 ± 0.008** | 0.108 (−0.058 ± 0.017) | 0.131 | 0.091 | 0.116 | 0.115 |
| d0, displaced | **1.055 ± 0.046** | −1,531 (pulls 11-37) | −0.12 | −656 | 0.02 | 0.10 |
| z0, displaced | **1.271 ± 0.041** | −11,520 | −0.36 | −6,174 | −0.36 | 0.37 |
| tan λ / 1/R / φ0, displaced | **0.51 / 0.88 / 0.48** | −101 / −6.0 / −56 | 0.12 / 0.26 / 0.13 | −105 / −5.2 / −46 | 0.01 / 0.28 / 0.13 | −0.07 / 0.41 / −0.69 |

- **The network's per-track widths predict the residual widths best for every parameter in both windows**, beyond
  many paired errors. For prompt d0 its quintiles span 20-59 µm predicted against 16-62 µm actual.
- **The per-track covariance orders prompt d0 tracks nearly as well** (actual core widths 16-61 µm across its
  quintiles) **and is better calibrated in its core** (pulls 0.98-1.04), but it carries less information: −0.07 nats
  for d0, −0.2 to −1.8 for the others (prompt). Its tails are long: 95 % pull half-widths 2.1-3.0 against 1.96 for a
  Gaussian. For displaced tracks its stated errors are too small by a factor 11-37.
- **The bin-averaged model is the weakest** (prompt d0 0.060 nats, a third of the network; for 1/R it equals the
  per-track covariance). The bins (|η|, pT, pattern) still sort the tracks (actual d0 widths 17-57 µm across its
  quintiles), but it loses the spread within a bin, and its scale is wrong for z0 and tan λ (factors 3.2 and 2.0).
- Caveats:
  - the network was trained to minimise exactly this loss, while the covariances are physics models of Gaussian
    errors, so the comparison favours the network by construction;
  - these are seedlessRefit residuals, not the chain's;
  - the correlations between parameters are carried only by a covariance; the network predicts no correlation;
  - for the hardware the network would be retrained on the chain's own residuals [given: the track MVAs were not
    trained on the fit's outputs].
- **Consequence for the table:**
  - the five predicted widths are in all three allocations;
  - the covariance stays optional: its set number is only in the 192-bit allocation;
  - its useful part is the 10 correlations (for a vertex fit in the GTT, for example), either written out (about
    50-60 bits [E]) or as the bin-averaged model through the 13-bit set number, with the limits above.

## 2. Per-destination subsets: dropped

The first version proposed different words for Correlator Layer 1, the GTT and the GMT. **They are dropped by the
physicist's ruling: the word is identical for all three destinations**; its links per destination and per unit are in
section 1.

## 3. "Sufficient": definition and measurement

**Track parameters.**
- Definition: the smallest width n (range kept at the word's or the proposed one; LSB = 2 × range / 2ⁿ;
  `TTTrack_TrackWord` digitisation: floor, two's-complement clamp, decoded at the step centre) at which the core
  width (half of 16-84 %) and the 95 % width (half of 2.5-97.5 %) of (estimate − truth) both change by less than 1 %.
  This holds for that width and every larger one scanned. The class is the most precise one (b/c-hadron daughters
  for every parameter); prompt and the |η| and pT subsets are also scanned.
- Measurement: quantizing the stored estimates of the test tracks (seedlessRefit, the recommended chain, the
  50 trees × depth 4 inner top, second or skip chain).
- **The grid offset is averaged over 8 random shifts.** The b/c class has 1,454 tracks; there one fixed grid moves
  the 16 % / 84 % order statistics by ±0.4-0.7 % depending on where it falls (measured spread over offsets). The
  offset average gives the expected change, and its spread gives the noise floor.
- **Analytic rule:** quantization adds LSB/√12 in quadrature, so a +1 % core needs LSB ≤ √(12 × (1.01² − 1)) × core =
  0.49 × core.
  - Agreement: exact on the recommended chain's prompt tracks (40,936) for every parameter; within one bit for the
    b/c class except d0 (measured 17, analytic 15: +1.04 ± 0.66 % at 16 bits, at the noise floor).
  - Disagreement: the displaced class's tan λ needs 14 measured against 12 analytic, since its core is that of a
    mixture with a sharp peak, not a Gaussian. It never binds.
  - For subsets below about 1,500 tracks the measurement cannot resolve 1 % (noise ±1-2 %), so the analytic rule is
    quoted for them.
- The 95 % width never binds: the tails are 4-30 times wider than the core.
- Exception, 1/R: the 95 % width changed by −1.2 to −1.3 % at every width, from the clamp at ±0.006 (section 1f);
  with the range widened it behaves like the others.

**MVA outputs.**
- Definition: the smallest width at which the test information (nats per track: the constant's loss minus the
  output's loss, the tree report's losses and windows) drops by less than 1 % of the output's information, **or** by
  less than the paired error of the drop (event bootstrap, 200 resamples, the same resamples quantized and float).
- Both windows must pass, since one field carries either window's value.
- The range is the training tracks' 0.1-99.9 % interval (the shared-network study's training events); values outside
  are clamped.
- The "or" made no difference anywhere: at each sufficient width the 1 % condition already held, and one bit below it
  the drop exceeded its paired error.
- Probabilities are measured in both domains (section 1d); the logit domain is cheaper every time.

## 4. Latency

### 4a. How much latency does trkMVA1 add? [L]

- **Where it runs:** the track-quality stage of the track finder, after the Kalman filter. The chain coded in this
  CMSSW area is duplicate removal → Kalman filter → track quality → output formatting
  (`L1Trigger/TrackFindingTracklet/interface/DataFormats.h`, `Process { dr, kf, tq, tfp }`; the track-quality
  parameters `WidthMVA = 3`, χ² widths 8 bits in `python/Setup_cfi.py`). The stage also forms the r-φ and r-z χ²
  from the Kalman-filter residuals (C. Brown: "Track Quality — χ² from KF residuals or use a BDT").
- **The model:** a boosted decision tree, 60 trees of depth 3, 8 inputs from the track word (Savard, PoS(ICHEP2022)962).
- **Latency:**
  - "Implemented in firmware, completes inference within 33 ns, small fraction (< 1 %) of total FPGA resource usage"
    (C. Brown, CTD 2022 slides);
  - "Conifer, 13 clock cycles, < 0.3 % resources of a VU13P" (C. Brown, Fast ML 2023 slides): 54 ns at 240 MHz,
    36 ns at 360 MHz [E], the clock is not stated;
  - "3 clock cycle latency, 0.14 % of LUT usage" estimated with conifer (Savard, ICHEP 2022);
  - the displaced-track model is 150 trees of depth 4 (Savard), presumably in parallel (not stated).
- **What removing it saves:** about 35-55 ns of the track finder's 4 µs budget [E]. Saved: the trees only; the χ²
  forming stays as long as anything needs the OT χ² values.
- **On the SmartPixels board:**
  - the ruled track MVAs read trkMVA1 and the OT χ² values as inputs (common input list);
  - if the track finder stops sending trkMVA1, the board can recompute the same trees from the fields of its
    192-bit input word, in parallel with its ranking and fit (about 0.4 µs of stages that do not need it), so no
    latency is added [E];
  - cost: about 0.3 % of a VU13P per copy (Brown), under 0.2 % of a VP1802 per copy [E];
  - alternatively the MVAs are retrained without it; the loss is expected to be small since its inputs are in the
    list (not measured).

### 4b. Stubs with the tracks instead of the fitted parameters

**Stub and seed words** [L: CMSSW area]:
- The DTC stub word for the hybrid chain is 36 bits for every module type (`L1Trigger/TrackerDTC/python/Setup_cfi.py`):
  - barrel PS: r 7, z 12, φ 14, bend 3;
  - barrel 2S: r 7, z 8, φ 17, bend 4;
  - disc PS: sign 1, r 11, z 7, φ 14, bend 3;
  - disc 2S: sign 1, r 6, z 7, φ 14, strip position 4 (`WidthsAlpha`), bend 4.
- At the duplicate-removal stage a stub is r 14, φ 16, z 15, dφ 9, dz 9 = 63 bits; the Kalman filter adds a layer
  number (3 bits for its 7 layers) (`L1Trigger/TrackFindingTracklet/python/Setup_cfi.py`).
- The tracklet seed: 1/(2R) 14, φ0 18, z0 11, cot θ 15 bits, plus 3 bits of seed type (the same file): 61 bits.
- Stubs per OT track on the test tracks [M]: 4 for 13.9 %, 5 for 29.6 %, 6 for 56.5 % (mean 5.43). The Kalman filter
  allows 7 layers.

**Does it fit the input links?**
- Per eta sector: 3 links × 9,984 bits per 450 ns = 29,952 bits for up to 104 tracks, i.e. **288 bits per track**
  (192 with 2 links) [E].

| format | bits per track (6 stubs) | fits 3 links per eta sector at 104 tracks? |
|---|---|---|
| seed + 6 × (36-bit DTC word + 3-bit layer) | 295 | no (30,680 bits); yes on average (mean 273), not in the worst case |
| seed + 6 × (DTC word without the bend, 33 bits + 3-bit layer) | **277** | **yes** (28,808 bits) |
| seed + 6 × the 66-bit Kalman-filter-stage stub | 457 | no: 5 links per eta sector |
| the 96-bit word + 6 × 36-bit stubs ("as well as") | 312 | no |
| fixed 7 stub slots (as in Schuh's track builder) × 36 bits + seed | 313 | no |

- So it fits only **instead of** the fitted parameters, with a compact stub word (no bend, layer number added),
  ≤ 6 stubs and the seed parameters. The stub uncertainties are then recomputed on the board from the module type
  (layer, r, z).
- Without the per-stub bends the board cannot form the bend χ², which the track MVAs read: the Apollo would add it to
  the seed word (3 bits, 280 bits per track, still within 288) [E].
- "As well as" needs a fourth link per eta sector, i.e. more than the Apollo's freed GMT links give.

**What leaves the track finder** [L + E]:
- the Kalman filter: "Kalman Filter written for FPGA, complete within 1 µs" (Brown, CTD 2022, the hybrid chain); 894
  ns at 360 MHz in Schuh's alternative chain on one VU13P (LUT 1 %, BRAM 6 %, DSP 3 %), which is "neither baseline nor
  backup" (Schuh); state updater 40-46 clocks per stub, 91-144 ns [given: earlier look-up];
- the track-quality stage: 33-54 ns (section 4a);
- the output formatting: a few clocks.
- **In all about 0.95-1.1 µs [E]** of a track-finding budget of 4 µs (arXiv:1910.09970: trajectory parameters within
  4 µs; Savard).
- Not removed: the tracklet seeding, projection and matching, the track builder, the multiplexer and the duplicate
  removal.

**The duplicate removal stays.** In the chain coded here it runs before the Kalman filter and merges candidates that
share stubs (`MinIdenticalStubs = 3`, `NumComparisonModules = 32`), so it needs no fitted parameters. It would move to
the SmartPixels board only if the stubs were sent before it. That would save its latency too, but would send the
duplicates over the links (more than 104 candidates per sector at times): not proposed.

**What the SmartPixels board would add** [E]:
- a fixed-coefficient fit of the OT stubs around the seed, before step 1, to give the OT track that defines the
  windows: one pass with about 12 measurements, about 60 multiplications, 15-18 clocks at 360 MHz (45-50 ns), scaled
  from the board's own one-pass fits;
- its coefficient tables per |η| bin, pT bin and OT stub pattern: a few thousand small sets [E];
- the tracklet project's own linearised fit with derivative tables per hit pattern (`FitTrack`, `TrackDerTable` in
  `TrackFindingTracklet`) is a fit of this kind; the hybrid baseline replaced it by the Kalman filter;
- the OT χ² values and trkMVA1 for the track MVAs, from that fit's residuals, in parallel (0 added latency);
- the final fit unchanged in form, with the OT track as its prior as now; or, fitting OT and inner measurements
  together, about 5 × 28 instead of 5 × 21 multiplications per option and one more adder level (+1-2 clocks), with
  tables multiplied by the OT patterns.
- **Net: about 0.85-1.0 µs less latency for the whole chain.** That is more than the SmartPixels board's own
  0.57-0.74 µs [given: recommended selection, `doc-archive/br-gbl/TRAINING_STUDY.md`].

**What it changes, for the physicist to weigh (an architecture change):**
- **The track finder no longer delivers fitted tracks.** Its output becomes seeds plus matched stubs after the
  duplicate removal. Every OT-only track quantity (parameters, χ², trkMVA1) is then made on the SmartPixels board.
  No consumer would have OT-only tracks without it: no fallback if the board is down.
- **The fit quality must be re-established.** The Kalman filter's per-stub errors, its handling of PS / 2S and
  tilted modules and its 5-parameter displaced fit (extended tracking) must be matched by the fixed-coefficient OT fit;
  its efficiency and fake-rate studies would be redone.
- The Apollo loses its Kalman-filter and track-quality firmware (resources freed; the Kalman filter of Schuh's chain
  took LUT 1 %, BRAM 6 %, DSP 3 % of a VU13P) and keeps everything up to the duplicate removal.
- The input links carry 277 instead of 96-192 bits per track: all 3 links per eta sector, i.e. the freed GMT links
  are needed.
- Not estimated: whether the tracklet seed is precise enough to linearise the OT fit for low-pT tracks, and the
  seed's precision for the step-1 windows.

**Sources [L]:**
- C. Savard, "Level-1 Track Quality Evaluation at CMS for the HL-LHC", PoS(ICHEP2022)962,
  https://pos.sissa.it/414/962/pdf
- C. Brown, "Track and Vertex Finding for the CMS Level-1 Trigger", CTD 2022 slides,
  https://indico.cern.ch/event/1103637/contributions/4821840/attachments/2453566/4204816/CB_Track_and_Vertex_Finding_for_the_CMS_Level-1_Trigger.pdf
- C. Brown, Fast ML 2023 slides,
  https://indico.cern.ch/event/1283970/contributions/5554370/attachments/2720758/4726769/CB_HarnessingTracks_FastML.pdf
- T. Schuh, "CMS – Track Trigger" slides,
  https://indico.desy.de/event/36972/contributions/135042/attachments/80493/105230/CMSTrackTrigger.pdf
- "FPGA-based tracking for the CMS Level-1 trigger using the tracklet algorithm", arXiv:1910.09970 (abstract)
- The CMSSW area `~/smartpixels/cmssw/work/quant_dev/CMSSW_20_1_0_pre1/src` (read only).
- The slides' text was read from the PDFs with a small text extractor (no PDF tool on this machine). The PDFs were
  saved by the fetch tool under the session's tool-results folder on the internal disk (about 18 MB in all); I did
  not choose that location.

## Choices made, and what each traded away

1. **Track parameters at max(today, need) in all three words**, need = sufficient + 1 bit (the ruling). Traded: the
   high-pT central subset keeps +5.6 to +8.0 ± 4-6 % on tan λ at 16 bits in the 128 and 160 words; 192 gives tan λ
   17 bits for it.
2. **1/R at 15 bits on ±0.0072** rather than 16 bits on ±0.012 (today's LSB exactly) or ±0.006 (today's range). The
   LSB is 1.2 times coarser than today's, measured as no change; it saves 1 bit against keeping the LSB and removes
   the clamp.
3. **d0: the nonuniform 13-bit code in the 128 word, uniform 17 in 160 and 192.** The nonuniform code is what lets
   128 hold every field at its sufficient width with φ0 and z0 at the need. In 160 and 192 the uniform code avoids a
   decoder at every receiver; the swap would free 4 bits in each.
4. **Fill order after the MVA outputs** (as suggested by the coordinator): OT χ² and hit pattern first (for
   consumers that keep today's cuts), then the fit χ², the covariance set number, the empty-surface reasons, the
   reserve. Another order (for example the covariance number before the OT fields in 160) is equally defensible;
   the bits are listed per field so they can be moved.
5. **My preference for 192** rests on the link counts (it costs the same links as 160 in every configuration and as
   128 when each link carries one eta sector). It is the physicist's choice; 128 saves 2 links per unit at 25 Gb/s
   with both eta sectors packed.
6. **The chain's stored estimate for the recommended ranker has the regression-fitted step 1** (the only per-track
   estimate of the 50 trees × depth 3 ranker); the 50 trees × depth 4 broken-line estimates give the same widths
   within 0.5 bit.
7. **The MVA ranges pooled over both windows** (one field). Per-window ranges would save up to a bit for d0 and z0,
   at the price of the receiver knowing the window from |d0|.
8. **Surface pattern as plain 8 bits** rather than a 7-bit code: one bit for no decoding table.
9. **The covariance comparison on seedlessRefit residuals**, because the chain stores no per-track covariance or
   network outputs; the chain's own bin model per track would need the rank-then-fit table builder (about a 1 GB
   job): not run.
10. **d0 sufficient taken as 16 bits uniform** although the recommended chain's b/c core changes +1.04 ± 0.66 % there;
    the allocations use 17 uniform or the nonuniform 13, so nothing depends on it.
11. **The MVA test tracks are the shared-network study's own test events**, not TTbar 9, 10 and H→ττ 5, because those
    files hold its training events. The parameter measurements use TTbar 9, 10 and H→ττ 5 as asked.

## Not done

- The chain's fit χ² and inner top, second or skip ejection flags are not stored per track: their bits are desk numbers.
- The explicit covariance widths (5-6 bits per entry) are estimates; no covariance is stored per track for the chain.
- The sector-local φ0 range actually used, and a tan λ code with growing steps: not checked.
- Whether each consumer uses each field: not checked (the word is identical for all destinations by ruling).
- Firmware: nothing synthesised; all latencies are looked up or estimated.

## Code, outputs, resources

- Code: `~/smartpixels/scratch_local/output_format/`:
  - `params.py` (resolution and the fixed-grid scan);
  - `params2.py` (the offset-averaged scan, ranges, nonuniform d0 codes);
  - `params3.py` (the track-parameter fields at the allocated widths: 1/R 15 bits at ±0.0072, the 13-bit nonuniform
    d0, today's widths);
  - `mva.py` (MVA outputs);
  - `pattern.py` (surface pattern);
  - `cov.py` (width predictors);
  - `report_params.py`, `report_params2.py` (printouts);
  - `RESUME.md`.
- Outputs: `/Volumes/WDMac/smartpixels_scratch/output_format/` (`params.json`, `params2.json`, `params3.json`,
  `mva.json`, `pattern.json`, `cov.json`, `logs/`; the first version of this note as
  `OUTPUT_FORMAT.before-allocations-2026-11-24.md`), 2.8 MB.
- **Read only:** the direct-regression study's `tables/` and `eval/` arrays; the shared-network study's code (imported
  with byte-code writing off), its `cache/` and the tree study's stored clean-tree test outputs. Nothing was written
  in either study's folders.
- **Resources:** seven jobs, one at a time, 3 threads, peak resident memory 0.04-0.36 GB under `/usr/bin/time -l`, each
  a few seconds to under a minute. Internal disk free 17,529 MB at the first job, 14,888 MB at the last; this study
  writes only to WDMac, so the drop is not from it.
