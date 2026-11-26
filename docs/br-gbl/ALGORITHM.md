# BR-GBL: cluster ranking and broken-line fit on the SmartPixels board — algorithm description

Detector scenario AAAA; input tracks `_OT` (outer-tracker L1 tracks); output tracks `_BRGBL`.
Written 2026-11-25 from the code (Python study code; appendix A gives the file and function for each statement).
Where a document and the code disagree, this description follows the code; appendix B lists the disagreements and
appendix C the open questions. Study results appear only where they explain a fixed choice (section 8 points to them).

**Status in one line.** Every stage runs as described in the Python reference chain (`adopted_chain.py`, built
2026-11-25; outputs `track_mva_brgbl/chain/AAAA_none_rkmx_out_d3_n50c_adopted/`). Two parts are adopted, built in
Python and not yet in firmware: the outer check (stage 4) and the final fit with 27 combinations computed from one
full fit by subtraction (stage 7). Section 10 gives the status per stage.

**Known defects, found by the independent review of 2026-11-25 and not yet fixed** (`FIT_MODEL_REVIEW.md`; this
description still documents the chain as it is):
1. The coefficient sets ignore z0. The model-computed sets are made at z0 = 0 (section 6b), which causes the IL3
   barrel-end skips. Against per-track coefficients this costs prompt z0 core 5.0 µm overall and 38 µm at |η| ≥ 2.
2. The crossing rules don't match the sensors. The barrel modules end at |z| = 20.07 cm (19.94 on IL1), not 20.5,
   and outer-ladder clusters sit beyond the nominal radius. The discs are active out to about 16.5 cm, not 16.
3. The measurement errors (section 6a) sit at the 5 µm floor on 41 of 56 r-φ values, and the scattering is about
   7 % low. This affects the χ² scale, and so the price and the outer-check threshold, but not the resolution.
4. The prior's robust covariance divides by 0.6535 instead of 0.8487, so the prior is about 14 % too wide.
5. The disc difference v (Δr at the cluster's z) is non-linear in tan λ. Δz at the cluster's radius is exactly linear.
6. The model-computed disc sets sit on the third of the four disc sub-planes.
7. The prior's 1/R width is 2-3 times too wide at high pT in the barrel (found by the covariance study,
   `OT_COVARIANCE_BITS.md`). At pT of 10 GeV and above the chain makes prompt 1/R worse than the OT track
   alone: 1.91 against 1.44 × 1e-5/cm. Re-levelling only the 1/R prior in the pT ≥ 10 GeV bins repairs most of it
   (−0.26 ± 0.10); re-levelling all five parameters costs +23 ± 10 µm in the prompt z0 95 % width.

The fix package (defects 1-7, then the price and the outer-check threshold retuned) was accepted by the physicist on
2026-11-25, with the z0 class studied at 2, 3 and 4 bits against the fit's local memory.

**Status, 2026-11-25 evening.** The package is built and measured step by step in `FIX_PACKAGE.md`.
- **Gains:** all seven steps against today's chain, on test: prompt z0 core −3.8 µm, z0 95 % width −161 µm,
  prompt d0 −1.6 µm, displaced d0 −109 µm.
- **Latency:** the five fixes cost 0 clocks.
- **The z0 class:** the gains stop at 3 bits.
- **Physicist's decisions (2026-11-25):**
  - 0 covariance bits in the fit;
  - outer slots IL3 5 and IL4 3;
  - on the discs, the pair ranker over the nearest 4 clusters on each of ID3 and ID4. It replaces the ID3 and ID4
    single scorers. ID3 16 and ID4 9 are the counts to use if it is ever dropped.
- **Still open:**
  - the class form (2 or 3 bits, every set or disc patterns only);
  - the retune;
  - the coefficient memory's placement;
  - ID3's read width.
- **Next:** once those are settled, the sections below are updated per `FIX_PACKAGE.md` "What ALGORITHM.md would
  need", and one final re-validation line is run on the chosen configuration. Until then sections 1-11 describe
  today's chain.

---

## 0. Terms (each in one sentence)

- **SmartPixels cluster:** one cluster of the SmartPixels inner tracker, sent to the board with its global position
  and global direction.
- **OT track:** the L1 track from the outer tracker; its five helix parameters are d0, z0, 1/R, φ0 and tan λ.
- **Matched track / own cluster:** an OT track matched to a simulated particle; a SmartPixels cluster made by that
  particle is the track's own cluster. Truth is used only for training labels, table building and evaluation; the
  algorithm itself never reads it.
- **Surface:** one of the eight inner-tracker detection surfaces IL1-IL4 (barrel layers) and ID1-ID4 (discs); the
  **outer surfaces** are IL3, IL4, ID3, ID4 and the **inner surfaces** IL1, IL2, ID1, ID2.
- **Crossing:** a track crosses a surface when its helix reaches that surface's active area (section 2).
- **Projection:** the point where a helix crosses a surface; the **differences** of a cluster are its position (and
  direction) minus the projection's.
- **Window:** a rectangle in the two position differences around a projection; only clusters inside it are considered.
- **Slot:** one place in a fixed-size per-surface list of candidate clusters, filled nearest first.
- **Score:** a ranking forest's output in [0, 1] for one slot, "this is the track's own cluster".
- **Top choice / second:** on a surface, the slot with the highest score / the next highest.
- **Number of outer clusters kept by step 1:** 0, 1 or 2 (how many outer surfaces have a top choice with score at
  least 0.1); the code calls it the step-1 class.
- **Coefficient set:** the fixed numbers (K and P, section 6) the fit uses for one combination of |η| interval, pT
  interval, surface pattern and ladder bits.
- **Surface pattern:** the 8-bit mask of the surfaces that have a cluster in a fit.
- **Ladder bit:** for a barrel layer, whether the cluster sits on the layer's inner or outer ladder radius (section 2).
- **Outer pair / inner pair:** the two innermost outer (inner) surfaces that have a top choice with score at least 0.1.
- **Combination:** one choice of clusters for the final fit (on each pair surface: top, second or nothing).
- **Skip by choice:** a pair surface whose top choice (score at least 0.1) exists but which the combination leaves
  empty; each costs the **price**, 100 χ² units.
- **Removal χ²:** how much a fit's χ² drops when one surface's cluster is removed; with 2 coordinates per surface it is
  a 2-degree-of-freedom outlier statistic.
- **Outer check:** the adopted rule that removes, for the inner search only, the outer cluster with the larger removal
  χ² when that exceeds 25 (stage 4).

---

## 1. Inputs and outputs

### 1a. OT track word: fields used

| field | ranking forests (both rounds) | step-1 fit and final fit | windows | binning of tables |
|---|---|---|---|---|
| d0, z0, 1/R, φ0, tan λ | yes (raw) | yes: the helix the differences are taken against; the fit corrects these | the projection | — |
| pT (from 1/R) and η (from tan λ) | (through 1/R and tan λ) | yes: prior covariance, coefficient-set lookup | yes: window size | yes |
| covariance diagonal: σ²(1/R), σ²(φ), σ²(tan λ), σ²(z0), σ²(d0) | yes (raw, 5 inputs) | **no** (the prior is a fixed table per |η| and pT; a per-track option exists in the code and is off) | no | no |
| χ² r-φ, χ² r-z, bend χ² (reduced) | yes | no | no | no |
| number of stubs, hit pattern (7 bits), trkMVA1 | yes | no | no | no |

These are the 22 OT inputs of both ranking rounds (`drb.OT_FEAT`): the 5 parameters, the 5 covariance diagonal terms,
3 χ², the number of stubs, trkMVA1 and the 7 hit-pattern bits.

### 1b. SmartPixels cluster fields used

| field | used for |
|---|---|
| surface id (1-4 barrel, 11-14 disc) | which surface |
| global r, φ, z | the position differences u, v; the ladder bit (barrel r); the fit's coordinates |
| global direction azimuth and global direction cot θ | the two angle differences (ranking inputs only) |

- The chain reads global quantities only. The nano builds the global direction from the cluster's local angles
  (cot α, the bending-plane angle; cot β, the non-bending angle) and the module frame; local coordinates are not read
  directly (the quantization scenarios recompute global positions from quantized local ones, section 9).
- No cluster size, charge or time enters.

### 1c. Outputs

Per track the chain produces:
- the five fitted parameters (OT parameters plus the kept combination's correction), its χ² and number of
  coordinates;
- per surface: crossed (yes/no), the cluster kept (none or one), and whether it was left empty by the price rule;
- the kept clusters' differences and positions (u, v, r, z) and angles;
- the coefficient set used (its address);
- per surface: the number of clusters in the window, and whether the window held more clusters than slots.

They feed:
- **The track MVAs_BRGBL.** Their inputs are listed in `scratch_local/track_mva_shared_network/BRGBL_MVA_PLAN.md`,
  section 2: 81 inputs with both angles. They include the OT fields, the fitted parameters, per-surface crossed and
  attached flags, per-surface residuals of the kept clusters against the fitted track divided by the model's
  measurement error (positions and angles), window counts and truncation flags, and the coefficient set's model
  variances.
- **The output word.** See `OUTPUT_FORMAT.md`, section 1. It carries the five parameters, the MVA outputs and the
  8-bit attached-surface pattern. The 192-bit allocation also has a binned fit χ², the coefficient set number and the
  empty-surface reasons (8 crossed bits and 2 "left empty by the price rule").

---

## 2. Geometry

**The surfaces.**
- IL1-IL4 are the four barrel layers of the SmartPixels inner tracker, at nominal radii 2.85, 5.95, 10.33 and
  14.50 cm.
- ID1-ID4 are four forward discs on each side, at nominal |z| = 25.65, 32.65, 41.57 and 52.97 cm. A track uses the
  disc on the side of the sign of its tan λ.
- Each barrel layer has two ladder radii.

**Ladder bit.** For a barrel cluster, 1 if its radius is above 3.1 (IL1), 6.25 (IL2), 10.6 (IL3) or 14.75 cm (IL4),
else 0.
- The four bits form a 4-bit ladder code; a surface without a cluster contributes 0.
- The median radii of the training tracks' own clusters per ladder group are:
  - IL1: 2.778 / 3.303 cm;
  - IL2: 5.913 / 6.419 cm;
  - IL3: 10.232 / 10.750 cm;
  - IL4: 14.423 / 14.931 cm.
- These medians are used only to build model-computed coefficient sets.
- There are no disc bits in this chain (a disc sub-plane option exists in the code and is off).

**Crossing.** A track crosses a surface when both of these hold:
- the helix reaches the surface's active area:
  - barrel: |z| of the helix at the nominal radius is below 20.5 cm;
  - disc: the helix radius at z = sign(tan λ) × |z_disc| is between 3 and 16 cm;
- the window has a defined size at the track's |η| and pT.

The helix is the OT track's for the outer search, and the step-1 track's (or the outer check's) for the inner search.

**Position differences** (the same for every stage; the reference helix depends on the stage):
- u = r × (φ_cluster − φ_helix at the cluster's radius), in cm;
- v = z_cluster − z_helix at the cluster's radius (barrel), or r_cluster − r_helix at the cluster's z (disc), in cm.

**Angle differences** (ranking only):
- dct = cluster direction cot θ − track tan λ, clipped to ±50;
- dph = cluster direction azimuth − track direction azimuth at the cluster's radius.

**Pairs.**
- **Outer pair:** the two innermost outer surfaces with a top choice at score 0.1 or more, in the order IL3, IL4, ID3,
  ID4.
  - Geometry allows at most two crossed outer surfaces: IL3 and IL4, or ID3 and ID4, or one of them.
  - A track crossing IL3 or IL4 within |z| < 20.5 cm is too steep in r to reach ID3 or ID4 inside r = 3-16 cm. On
    the test files, 0 % of matched tracks have more than 2 outer clusters.
  - So the outer pair is all of step 1's outer clusters: 0, 1 or 2 surfaces.
- **Inner pair:** the two innermost inner surfaces with a top choice at score 0.1 or more, in the order IL1, IL2, ID1,
  ID2.
  - In the barrel-disc transition (|η| about 1.25-1.95 for a prompt track) a track can cross IL1, IL2, ID1 and ID2.
    Then the pair is the first two with a top choice, normally IL1 and IL2.
  - The other inner surfaces with a top choice keep their top choice in every combination.
  - A pair has 0, 1 or 2 surfaces.

---

## 3. The stages

Every stage is fixed latency, with no queue and no iteration. One track flows through stages 1-8.

### Stage 1. Fetch around the OT projection (all 8 surfaces)

- **In:** the OT track; the SmartPixels clusters of the event (cluster store).
- **Window (the OT-only 98 % window):**
  - **Shape and centre:** a rectangle |u| < W_u, |v| < W_v around the OT helix's crossing.
  - **Size:** per direction d, W_d = f_d × √(a_d² + (b_d / pT)²).
    - a_d and b_d are per surface and |η| interval of 0.1 (26 intervals, the last open above 2.5).
    - f_d is per surface, |η| interval and pT class (below 5, 5-10, at least 10 GeV).
  - **Sizing:** to hold 98 % of the own clusters plus a margin of 0.25 % and one binomial error of the sample (the
    error capped at 0.25 %).
    - Below 5 GeV, (f_u, f_v) is the smallest-area pair.
    - For 5-10 and at least 10 GeV, a quantile per direction over the class, with neighbouring |η| intervals merged until there are 300
      own clusters.
    - Sized on TTbar 1, 2, 3, 5 and checked on held-out files. Table file:
      `/Volumes/WDMac/smartpixels_scratch/window_occupancy/windows.json`.
  - **Search:** clusters are pre-selected by φ within W_u / max(r_ref − 1 cm, 1 cm) + 0.02 rad of the projection,
    then tested against the rectangle.
- **Slots the chain uses: the nearest 8 (IL3), 4 (IL4), 8 (ID3), 4 (ID4).** Only these are scored and can become
  the top choice.
  - **Distance:** √((u / σ_u)² + (v / σ_v)²), with σ_d = √(a_d² + (b_d / pT)²) the window table's 68 % width.
  - **Ties:** the earlier cluster in the φ-sorted list.
  - **Overflow:** clusters beyond the slot count are dropped, nearest first kept. The OT-only window held more
    clusters than these slots on 0.8 % (IL3), 0.4 % (IL4), 20.0 % (ID3) and 29.2 % (ID4) of crossings (the matrix
    agent's outer-cluster study, 2026-11-25).
  - **Window count:** the number of clusters inside the window (not capped) is kept per surface.
- **Where the stored tables differ:**
  - The study's candidate tables store more: the nearest 64, 32, 16, 4, 64, 32, 16, 8 on IL1, IL2, IL3, IL4, ID1,
    ID2, ID3, ID4 (`drb.SLOTS`).
  - The chain's 8 / 4 / 8 / 4 on the outer surfaces come from re-selecting the trained forests with the caps 64, 32,
    8, 4, 64, 32, 8, 4 (`rank.py resel`; the ranker name `rkmx_out_d3_n50c` ends in that letter for these caps).
  - The inner-surface caps 64 / 32 in that list concern outer-ranking scores on inner surfaces, which the chain does
    not use.
- **Also needed from this fetch:** the nearest cluster (slot 0) on every surface, for the "next surface" inputs of
  the outer ranking. It is the nearest cluster in the OT-only window and does not depend on the caps.
- **Out:**
  - per outer surface, the 8 / 4 / 8 / 4 slots for ranking;
  - per surface, the slot-0 cluster;
  - the window counts.
- **Branches:**
  - surface not crossed: no slots, no window count;
  - empty window: no slots, count 0.

### Stage 2. Outer ranking (IL3, IL4, ID3, ID4)

- **In:** the stage-1 slots (up to 8 / 4 / 8 / 4), the OT track.
- **Forest:** one per outer surface, applied to each of its slots: 50 trees, depth 3, logistic output. There are 24
  instances per pipeline, one per slot.
- **Inputs (32):**
  - the slot's 4 differences u, v, dct, dph against the OT helix;
  - the 22 OT inputs;
  - the surface's window count;
  - 5 inputs from the next surface: the nearest cluster (slot 0) of the next surface, in the order IL1, IL2, IL3,
    IL4, ID1, ID2, ID3, ID4, that has a slot-0 cluster. They are its u and v, the slot's u and v minus those, and that
    surface's index (0-7). When there is none: −1e9 for the four differences and −1 for the index.
  - "Next" is index order, so IL4's next surface can be an inner disc (ID1).
- **Choice:** the top choice per surface, the highest score (ties go to the nearer slot). It is kept only if its score
  is at least 0.1.
- **Out:** per outer surface, 0 or 1 cluster: **one cluster per surface at most**.
- **Branches:**
  - no slot at or above 0.1 on a surface: that surface has no outer cluster and does not count as a skip;
  - no crossed outer surface, or no top choice at 0.1 anywhere: 0 outer clusters.
- The second-ranked outer cluster is computed by the code but not used by the adopted chain.

### Stage 3. Step-1 fit (outer clusters only)

- **In:**
  - the OT track;
  - u, v of the kept outer clusters against the OT helix (0, 1 or 2 surfaces);
  - their r and z (ladder bits only).
- **Computation:** the broken-line fit of section 6, with the step-1 coefficient table (outer surfaces only), in one
  pass and one set lookup.
- **Out:**
  - the step-1 track = OT parameters + correction (5 numbers);
  - the step-1 χ²;
  - the number of outer clusters kept by step 1 (0, 1 or 2).
- **Branch:** with 0 outer clusters the step-1 track is the OT track and the χ² is set to −1 (the code's "no fit"
  value, which the inner ranking was trained with).

### Stage 4. Outer check (adopted 2026-11-25; built in the Python reference chain)

- **In:** the step-1 fit's intermediate values z₁ = P₁ x₁, its χ², and its set's constants.
- **Computation:** for each kept outer cluster s, its removal χ² Δχ²_s = z₁,sᵀ (P₁,ss)⁻¹ z₁,s, from its 2-coordinate
  block (section 6c). Take the larger.
- **Rule:** if the larger removal χ² is above 25 (strictly), remove that cluster **for the projection only**:
  - the projection track becomes the step-1 track minus K₁,s (P₁,ss)⁻¹ z₁,s;
  - the χ² becomes χ²₁ − Δχ²_s;
  - the number of outer clusters drops by 1.
  - Otherwise the step-1 track is used unchanged.
- **Branches:**
  - **0 outer clusters:** nothing to check.
  - **1 outer cluster:**
    - its removal χ² equals the step-1 χ² (removing it leaves no coordinates);
    - if it fires, the projection becomes the OT track and the number of outer clusters becomes 0;
    - **rule:** the step-1 χ² input is then −1, the value the inner forests were trained with for "no outer
      cluster" (the subtraction itself would give 0);
    - stage 5 then uses the OT-only 98 % window.
  - **2 outer clusters:**
    - at most one is removed, the one with the larger removal χ²;
    - ties go to the first pair surface (IL3 before IL4, ID3 before ID4);
    - the number of outer clusters becomes 1, so stage 5 uses the narrowed-window table's values for 1.
- **Out:** the projection track, its χ², the number of outer clusters (all three feed stages 5-6).
- **Equivalence with the explicit refit (the open check, closed 2026-11-25).** Stage 4 by subtraction was run against
  the explicit step-1 fit without that surface (its own sub-pattern set) on the same tracks.
  - Projection: median differences of 1 µm in d0 and 3 µm in z0.
  - Slot lists identical on 91 % of (track, inner surface) pairs; top choice identical on 98 %.
  - No decision column differs beyond 2 paired errors on validation or test (`SKIPS_IN_THE_FIT.md`, BUILD results).

### Stage 5. Projection and narrowed window (IL1, IL2, ID1, ID2)

- **In:** the projection track (stage 4), the number of outer clusters n (0, 1 or 2), the OT pT and |η|.
- **Crossing:** decided with the projection track (section 2).
- **Window:** a rectangle |u| < W_u, |v| < W_v around the projection track's crossing.
  - **n = 0:** the OT-only 98 % window of stage 1.
  - **n = 1 or 2:** W_u and W_v from the narrowed-window table (`eval/partb_windows_rkmx_out_d3_n50c_g.json`).
    - It is indexed by n (1, or 2), the |η| interval of 0.2 (13 intervals, the last open above 2.4), and the pT class
      (below 3, 3-5, at least 5 GeV).
    - Each (n, |η| interval, pT class) value is the smallest-area rectangle holding 98.25 % of the training tracks' own clusters (in units of their
      68 % widths), against the step-1 projection of the reported chain.
    - Where fewer than 300 own clusters fall in one, pT is pooled first, then |η| is widened until 300; each value needs at
      least 50.
- **Search:** the same φ pre-selection as stage 1. Every SmartPixels cluster of the surface inside the rectangle is a
  candidate (see appendix C on whether the fetch can supply all of them).
- **Slots the chain uses:** nearest 8 (IL1), 4 (IL2), 8 (ID1), 4 (ID2) (`pricecond.SLOTS` = "8-4-8-4").
  - Distance: √((u / W_u)² + (v / W_v)²), normalized to the window's own half-widths (not to the 68 % widths of
    stage 1).
  - Ties go to the earlier cluster in the φ-sorted list.
  - **Overflow:** clusters beyond the slot count are dropped, nearest first kept. The narrowed window held more
    clusters than the slots on 49.0 % (IL1), 25.1 % (IL2), 20.3 % (ID1) and 27.7 % (ID2) of crossings (the matrix
    agent's outer-cluster study).
  - The number of clusters inside the window (not capped) is kept per surface, as an input.
  - The study's narrowed-window candidate files store every cluster in the window; the 8 / 4 / 8 / 4 cut is applied
    when they are read (`partb.load2`) or rebuilt (`combi.recand`).
- **Differences computed per slot:**
  - u, v, dct, dph against the **projection** track (ranking inputs);
  - u, v against the **OT** helix (fit inputs);
  - the cluster's r and z.
- **Branches:**
  - surface not crossed by the projection track: no window, no slots;
  - empty window: no slots, count 0.

### Stage 6. Inner ranking (IL1, IL2, ID1, ID2)

- **Forest:** one per inner surface, applied to each slot: 50 trees, depth 3, logistic. There are 24 instances per
  pipeline.
- **Inputs (39):**
  - the slot's 4 differences against the projection track;
  - the 22 OT inputs;
  - the 5 step-1 corrections (projection track minus OT: d0, z0, 1/R, φ0, tan λ);
  - the number of outer clusters (n);
  - the step-1 χ² (−1 when n = 0);
  - the surface's narrowed-window count;
  - 5 next-surface inputs: the nearest cluster (slot 0) of the next inner surface, in the chain IL1 → IL2 → ID1 → ID2,
    that has one. They are its u and v, the slot's u and v minus those, and its index. When there is none: −1e9 and
    −1.
- **Choice:**
  - the top choice per surface (ties go to the nearer slot) is used if its score is at least 0.1;
  - the second (whatever its score) is offered to the final fit only on the inner pair surfaces.
- **Out:** per inner surface, top (if at least 0.1) and second (if it exists).
- **Branches:**
  - no slot at or above 0.1: the surface has no cluster, is not in the pair and does not count as a skip; the next
    surface with a top choice moves into the pair;
  - no second on a pair surface: the "second" option equals the top option (a duplicate, resolved by the tie rule).

### Stage 7. Final fit and choice (adopted form: 27 combinations, one full fit; built in the Python reference chain)

- **Combinations (27):**
  - outer: on the outer pair, (top, top), (top, skip), (skip, top), in this order; never both skipped;
  - × inner: on the inner pair, {top, second, skip} × {top, second, skip}, in the order (top, top), (top, second),
    (top, skip), (second, top), …, (skip, skip).
  - Every other surface with a top choice keeps its top choice.
- **Reduced cases:**
  - with 1 outer pair surface the two outer skip options coincide;
  - with 0 they are all "top";
  - the same holds on the inner side;
  - a missing second makes "second" equal "top";
  - duplicates are resolved by the tie rule, so the earlier combination wins.
- **Fits and selection** (section 6 gives the formulas):
  1. Four base fits with every pair cluster present: inner (top, top), (top, second), (second, top),
     (second, second), with the outer pair's top choices. They share one coefficient set when the seconds sit on the
     same ladders (92.8 % of test tracks; appendix C).
  2. For each of the 27 combinations, its χ² = the base fit's χ² − the removal χ² of the skipped surfaces.
  3. Cost = χ² + 100 × (number of skips by choice), counted on both pairs.
  4. Pick the lowest cost. A later combination wins only if strictly lower, so ties go to the earlier combination.
  5. Only for the winner: its parameters = base fit's estimate − K_R (P_RR)⁻¹ z_R (R = the skipped surfaces).
- **The outer clusters left out by the outer check are still offered here.** A skip by choice is counted against
  step 1's outer top choices, not against the projection. Keeping such a cluster costs nothing; leaving it out costs
  100.
- **Out:** the winner's parameters, χ², number of coordinates, kept clusters, attached pattern and coefficient set.

### Stage 8. Output

- The outputs of section 1c go to the track MVAs_BRGBL and to the output word.
- Crossed flags come from stage 1 (outer surfaces) and stage 5 (inner surfaces).
- "Left empty by the price rule" marks the skips by choice of the winner.

---

## 4. What changes downstream when the outer check fires

| item | outer check does not fire | fires, 2 → 1 outer cluster | fires, 1 → 0 outer clusters |
|---|---|---|---|
| projection to IL1, IL2, ID1, ID2 | step-1 track | step-1 track without that cluster (subtraction) | the OT track |
| inner crossing decision | with the step-1 track | with the new projection | with the OT track |
| narrowed window | n = 1 or 2: the table's values for n; n = 0: the OT-only 98 % window | the table's values for n = 1 | OT-only 98 % window |
| slot contents | nearest 8 / 4 / 8 / 4 to the step-1 projection | nearest 8 / 4 / 8 / 4 to the new projection, in its window | nearest 8 / 4 / 8 / 4 to the OT projection (distance normalized to the OT-only window's half-widths) |
| ranking inputs: the 4 slot differences | against the step-1 track | against the new projection | against the OT track |
| ranking inputs: the 5 corrections | step-1 − OT | new projection − OT | 0 |
| ranking inputs: number of outer clusters | step-1's (0, 1 or 2) | 1 | 0 |
| ranking inputs: step-1 χ² | step-1 χ² | χ² − removal χ² | −1 (rule: the trained value for no outer cluster) |
| ranking inputs: window count and next-surface inputs | in the step-1 window | in the new window | in the OT-only window |
| final fit: outer cluster left out by the check | — | still offered (top or skip, never both) | still offered (top or skip) |
| price | counts skips against step 1's top choices | the same: keeping it 0, leaving it out 100 | the same |
| fit differences of every cluster | against the OT helix | unchanged | unchanged |

---

## 5. Where the numbers per surface stand (clusters per layer, in one table)

| surface | window | slots ranked (overflow dropped) | clusters into step 1 | clusters offered to the final fit | clusters in the output |
|---|---|---|---|---|---|
| IL3, IL4, ID3, ID4 (outer) | OT-only 98 % | 8 / 4 / 8 / 4 | 0 or 1 (top, if at least 0.1) | that one, kept or left out (at most one of the two left out) | 0 or 1 |
| IL1, IL2, ID1, ID2 on the inner pair | narrowed (OT-only when no outer cluster) | 8 / 4 / 8 / 4 | — | top, second or none | 0 or 1 |
| IL1, IL2, ID1, ID2 not on the pair (3rd and 4th inner surface with a top choice) | the same | 8 / 4 / 8 / 4 | — | top only | 1 |

**Two things hold for every surface:**
- At most one cluster per surface enters any fit.
- The slot-0 clusters of the OT-only window serve only as the outer ranking's next-surface inputs. The study's stored
  candidate tables keep more slots (64 / 32 / 16 / 4 / 64 / 32 / 16 / 8), which the chain does not rank.

### 5a. Several own clusters on one surface

A track often leaves two or more own clusters among the slots of one surface: on 44 % of ID3 crossings, 35 % of ID4,
and 3-4 % of IL3 and IL4 (the matrix agent's outer-cluster study; the 44 % also in `TRAINING_STUDY.md`, "The outer skip
in the final fit only"). The algorithm treats them as follows:

- **One cluster per surface is kept.**
  - In step 1, the top choice only.
  - In the final fit, one of top, second or none on an inner pair surface; top or none on an outer pair surface.
  - A second own cluster on the same surface is never fitted together with the first. Its information is not used,
    and no fit pattern or coefficient set has two clusters on one surface.
- **On an inner pair surface the two own clusters can be the top and the second,** so the choice between them goes to
  the lowest χ². On an outer surface the forest's order alone decides.
- **Training labels:** every own cluster in the slots is labelled own, so the forests learn both as positives, and
  "right" has two answers there.
- **The table-building and sizing pieces use one own cluster per surface:**
  - the coefficient tables and the measurement errors use the nearest own cluster in the stored slots (`fu2.load`:
    the lowest slot wins);
  - the narrowed windows use the own cluster closest to the step-1 projection by (u / 0.05)² + (v / 0.5)²
    (`partb.pairs`);
  - the OT-only windows use the nearest own cluster.
- **The next-surface inputs** use the nearest cluster of the next surface, whichever own cluster that is.
- **Ladder bit:** on a barrel layer the two own clusters can sit on different ladders, so the kept one decides the
  ladder bit and hence the coefficient set. There is no disc equivalent in this chain: the disc sub-plane bits are
  off, and model-computed disc sets use the nominal disc z.
- **Why it happens is not stated by the code or the documents.** The code describes each disc as four sub-planes in
  |z| (`fu2c.ZPLANE`, 24.4-26.2 cm for ID1) and each barrel layer as two ladder radii. That is consistent with module
  overlaps, a track crossing two modules of one surface, but it has not been checked (appendix C).

---

## 6. The fit (step 1 and final fit)

### 6a. Model

- **Measured per cluster:** u and v against the **OT helix** (2 coordinates per surface); no angles in any fit.
- **The OT track enters** in four ways:
  - as the helix the differences are taken against;
  - as the starting estimate, whose error is the prior covariance;
  - through its pT and |η|, which pick the prior and the coefficient set;
  - and its parameters are what the fit corrects: estimate = OT + correction.
- **Linear Gaussian model** (the General-Broken-Lines conditional mean):
  - x_s = D_s e − D_s Σ (scatterers inside s) G_j θ_j + noise_s, with e = OT − truth;
  - the correction (truth − OT) = K x, with K = Cov(target, x) Cov(x, x)⁻¹.
- **Ingredients, all fitted on the training files:**
  - **Prior covariance of e:** per |η| interval of 0.1 (26), C = A + B / pT². A robust covariance with 3 trimming
    passes at the 90 % point, in pT bins of 2, 2.5, 3, 4, 5, 7, 10, 20 GeV; mirrored for η < 0.
  - **Multiple scattering:** from the refit payload's material description (`material.json`; Highland formula).
  - **Measurement error:** per surface, |η| interval of 0.4 (7) and coordinate. It is the core width of the own
    clusters' differences against the true helix (pT above 4 GeV), minus the model's scattering variance.
    - The floor is 5 µm.
    - If an interval has fewer than 100 tracks, all |η| are pooled.
    - Many (surface, |η|) values sit at the floor, including IL3 v at |η| 1.6-2.0 (appendix C).

### 6b. Coefficient sets: binning, lookup, and the model-computed ones

- **Key:** (|η| interval of 0.1, capped at 2.5 and above; pT interval; surface pattern; 4-bit ladder code).
  - pT intervals: below 3 (2 GeV and below included), 3-5, 5-10, at least 10 GeV.
- **Content:** K (5 × m) and P (m × m) with m = 2 × (surfaces in the pattern).
  - Each training track's K and P come from the model with its true own clusters (matched tracks, training files).
  - They are then averaged separately over the tracks in that key.
- **Mirror:** stored for η > 0 and sign-flipped for η < 0. Barrel v and the z0 and tan λ rows change sign.
- **A set from training tracks** needs at least 20 tracks in its key. The final table has 915 such sets (of 4,406 keys
  seen in training; patterns of 1-6 surfaces) and the step-1 table 367.
- **Model-computed sets:**
  - Every other key gets a set computed from the model at the key's centre: |η| at the interval centre, pT of 2.4,
    3.8, 6.8 or 15.0 GeV, zero d0 and z0.
  - Barrel clusters sit at the ladder median radius; disc clusters at |z| = 25.65, 32.65, 41.57, 52.97 cm.
  - K and P are averaged over both charges.
  - The code makes them on first use. In the validation and test files the 27-combination form with separate sets
    addresses 8,137 sets, 7,222 of them model-computed (`eval/cmb_AAAA_OT_BRGBL_finalskip_report.md`). The adopted
    subtraction form needs only the four base fits' sets: 4,984 in validation and test together (`SKIPS_IN_THE_FIT.md`,
    the cost section).
- **The table is used as given:** the per-track model (cluster radii, exact pT) is not used in the board's fit.

### 6c. Estimate, χ², and removal by subtraction

- **Estimate:** correction d = K x; parameters = OT + d.
- **χ²:** χ² = xᵀ P x with z = P x. There are m degrees of freedom; a fit with no coordinates has χ² 0 (and −1 as the
  step-1 χ² input, stage 3).
- **Removing the surfaces R** (2 coordinates each; K_R, P_RR, z_R are R's columns and block):
  - d without R = d − K_R (P_RR)⁻¹ z_R;
  - χ² without R = χ² − z_Rᵀ (P_RR)⁻¹ z_R.
  - It is exact for a consistent model.
  - With the averaged tables it differs from a separate fit with the sub-pattern's own set. The selection and the
    resolution are the same within errors: the kept combination changes on 0.4 % of tracks
    (`SKIPS_IN_THE_FIT.md`).
  - The sum of single-surface removals is **not** a valid shortcut. The surfaces are correlated, so the block inverse
    is needed.
- **A second on a pair surface keeps the pattern:** d and z change by K_s Δx_s and P_:,s Δx_s.

### 6d. What is stored and what is computed (final fit, adopted layout)

- **Stored per set:**
  - K and P;
  - for each removal set R used by the 27 combinations, (P_RR)⁻¹. There are 11 sets: {o1}, {o2}, {s1}, {s2},
    {s1, s2}, {o1, s1}, {o1, s2}, {o2, s1}, {o2, s2}, {o1, s1, s2}, {o2, s1, s2}, where o = outer pair and
    s = inner pair. The largest is 6 × 6.
  - Optionally K_R (P_RR)⁻¹ for the same sets. This is not ruled (appendix C).
- **Computed for all 27:**
  - z for the four base fits;
  - the products z_i z_j over the pair coordinates;
  - each removal χ² = Σ (P_RR)⁻¹_ij z_i z_j;
  - the costs; the minimum.
- **Computed for the winner only:** its base fit's K x and the subtraction K_R (P_RR)⁻¹ z_R.
- **Step 1 with the outer check:**
  - stored per step-1 set: (P₁,ss)⁻¹ and K₁,s (P₁,ss)⁻¹ for its 2 outer surfaces (26 numbers);
  - computed: the 2 removal χ², a comparison, and one subtraction.

---

## 7. Fixed constants

| constant | value | where |
|---|---|---|
| score threshold (both rankings) | 0.1 | stages 2, 6 |
| price per skip by choice | 100 (χ² units) | stage 7 |
| outer-check threshold (larger removal χ²) | 25, strictly greater | stage 4 |
| outer combinations | (top, top), (top, skip), (skip, top) | stage 7 |
| stored candidate slots IL1-ID4 (study tables only; not ranked by the chain) | 64, 32, 16, 4, 64, 32, 16, 8 | stage 1 |
| outer slots ranked IL3, IL4, ID3, ID4 | 8, 4, 8, 4 | stage 2 |
| inner slots IL1, IL2, ID1, ID2 | 8, 4, 8, 4 | stage 5 |
| OT-only window | 98 % own containment + 0.25 % margin; |η| intervals 0.1 × 26; factor pT classes < 5, 5-10, ≥ 10 GeV | stages 1, 5 (n = 0) |
| narrowed window | 98.25 % own containment; n = 1, 2; |η| 0.2 × 13; pT < 3, 3-5, ≥ 5 GeV; 300 own clusters per (n, |η|, pT) value (pooled), ≥ 50 | stage 5 |
| φ pre-selection | W_u / max(r_ref − 1 cm, 1 cm) + 0.02 rad | stages 1, 5 |
| barrel nominal radii, \|z\| limit | 2.85, 5.95, 10.33, 14.50 cm; 20.5 cm | crossing |
| disc \|z\|, radius range | 25.65, 32.65, 41.57, 52.97 cm; 3-16 cm | crossing; model sets |
| ladder split radii | 3.1, 6.25, 10.6, 14.75 cm | ladder bit |
| ladder median radii | IL1 2.778 / 3.303, IL2 5.913 / 6.419, IL3 10.232 / 10.750, IL4 14.423 / 14.931 cm | model sets |
| coefficient-set binning | |η| 0.1 (26); pT < 3, 3-5, 5-10, ≥ 10 GeV; 8-bit pattern; 4-bit ladder code | stages 3, 7 |
| set from training tracks | ≥ 20 tracks | stages 3, 7 |
| model-set pT values | 2.4, 3.8, 6.8, 15.0 GeV | stages 3, 7 |
| prior | per |η| 0.1, A + B / pT² | fit |
| measurement error | per surface × |η| 0.4 (7) × coordinate; floor 5 µm; pooled if < 100 tracks | fit |
| ranking forests | 50 trees, depth 3, learning rate 0.3, min child weight 20, subsample 0.8, 256 bins, logistic, seed 1 | stages 2, 6 |
| missing-input codes | −1e9 (differences), −1 (surface index), −1 (step-1 χ² with no outer cluster) | stages 2, 6 |
| dct clip | ±50 | stages 2, 6 |

---

## 8. Trained and derived pieces

**Files** (`DRB_SPLIT=mixed`):
- training: TTbar 1, 2, 3, 5, 7 and H→ττ 1, 2, 3;
- validation: TTbar 8 and H→ττ 4;
- test: TTbar 9, 10 and H→ττ 5;
- TTbar 4, 6 and H→ττ 7, 8 are never read.

Truth is used only as labels and targets.

| piece | trained or derived on | label / target | where its settings were chosen |
|---|---|---|---|
| OT-only 98 % window (`windows.json`) | TTbar 1, 2, 3, 5 | own clusters (containment) | window-occupancy study (`doc-archive/track-mvas-unattached-clusters/window_occupancy/README.md`) |
| outer ranking forests (`rkmx_out_d3_n50`, ranked on 8 / 4 / 8 / 4 slots) | training files; candidates of matched tracks, at most 800,000 per surface | own cluster | `TRAINING_STUDY.md`, the one-stage ranking method ("Step 1, ranking": inputs, sizes); 50 × depth 3 chosen as the recommended selection in the final resource tables |
| step-1 coefficient table | training files; true own clusters on the outer surfaces of matched tracks | truth − OT | follow-up 2 (broken-line tables) |
| prior, measurement errors, final coefficient table | training files; true own clusters of matched tracks | truth − OT | follow-up 2 |
| narrowed-window table | training files; own clusters against the reported chain's step-1 projection | own clusters (containment) | `TRAINING_STUDY.md`, the two-step method ("Narrowed window") and "The narrowed window" |
| inner ranking forests (`step2_rkmx_out_d3_n50c_g_slots8-4-8-4_*`) | training files; candidates in the narrowed-window slots of matched tracks | own cluster | `TRAINING_STUDY.md`, the two-step method ("Step 2") |
| score threshold 0.1 | validation file (TTbar 8), outward-aware rankers | — | `TRAINING_STUDY.md`, the one-stage ranking method ("Score threshold"; chosen on validation after test numbers had been seen, marked † there) |
| price 100 | validation file (TTbar 8); kept by the later price studies | — | `TRAINING_STUDY.md`, the one-stage ranking method (the 9-combination option, price chosen on validation); `PRICE_CONDITION_PLAN.md`; the combinatorics study's validation-tuned secondary prices (all kept 100) |
| slots 8 / 4 / 8 / 4 | own-cluster rates and resolution | — | `TRAINING_STUDY.md`, the two-step results, "Slots [M]" (8 / 4 / 8 / 4 nearest first: the same resolution as 128 / 32 / 32 / 32; used in every later study) |
| 27 combinations (outer top or skip, never both, in the final fit only) | test-file comparison of declared options | — | `COMBINATORICS_PLAN.md`, second addendum; TRAINING_STUDY.md "The outer skip in the final fit only" |
| outer-check threshold 25 | validation files, grid 9.21, 13.8, 25, 50 | — | `SKIPS_IN_THE_FIT.md`, results, the section on cheap fixes for the outer projection (its validation-picks table) |

---

## 9. Angles and quantization

**Where the angles enter.**
- Only in the ranking inputs dct and dph, in both rounds, and in the track MVAs.
- Never in step 1, the outer check or the final fit.

**Which angle is which:**
- dph is the bending-plane input (SmartPixels β; CMS local cot α);
- dct is mostly the non-bending angle (SmartPixels α; CMS local cot β).

**Angle-availability scenarios** (`ANGLE_QUANT_PLAN.md` section 1; results `ANGLE_QUANT_SCENARIOS.md`):

| scenario | what changes |
|---|---|
| both angles | as above |
| bending only | dct is removed (missing in every slot) |
| non-bending only | dph is removed; the cluster cap keeps three at random |
| neither | both removed; random cap |

- An absent angle is replaced by the straight-line angle from the origin before the remaining input is formed.
- The forests of both rounds are retrained per scenario.
- The fits and tables are unchanged when the clusters sent are the same.

**Quantization scenarios** (notruncfloat = today, truncfloat, trunc4744, trunc4444). They change:
- the positions: local position grids of 150 µm and 18.75 µm, or both 150 µm;
- the angles: 4-bit codes;
- the cap: 3 clusters per 2.4 mm sub-area per event.

Global positions and directions are recomputed from the quantized local values. Per scenario, the measurement errors,
coefficient tables, narrowed windows and forests are re-derived by the same code; the OT-only window stays.

The angles are placeholders from a stand-in network. No real-detector conclusion is drawn from them.

---

## 10. Status per stage

| stage | status |
|---|---|
| 1. fetch, OT-only window, slots | built in the Python reference chain (unchanged from the studies) |
| 2. outer ranking | built (unchanged) |
| 3. step-1 fit | built (recomputed with the step-1 table; equal to the stored step 1) |
| 4. outer check | **adopted and built in Python, 2026-11-25** (subtraction; equivalent to the explicit refit). Firmware not built. Arrangement (physicist, 2026-11-25): nominally direct forms with all three tracks projected and the mux after the projection; the serial subtraction is kept as the DSP-light alternative for a single unit on the VU13P demonstrator (section 11) |
| 5. projection, narrowed window, slots | built (candidates rebuilt from the clusters with stage 4's projection) |
| 6. inner ranking | built (the stored forests, trained without the outer check; retraining is open question 6) |
| 7. final fit and choice, 27 combinations by subtraction | **adopted and built in Python, 2026-11-25.** Layout (physicist, 2026-11-25, replacing the morning's winner-only ruling): nominally every combination's parameters in parallel; the winner's parameters only, K_R (P_RR)⁻¹ stored, is kept as the DSP-light alternative for the VU13P demonstrator (section 11). The Python reference gives the same numbers for both |
| 8. output | built: today's `tracks_BRGBL` layout, for every role file |

**Validation and test of the whole chain** (`SKIPS_IN_THE_FIT.md`, BUILD results). It is better than the previous
reference chain (outer top × inner top, second or skip, separate sets) beyond 2 paired errors on all five decision
columns, on validation and on test. Combined validation, change against the previous chain:
- b/c-daughter d0 −2.6 ± 0.8 µm;
- prompt z0 core −2.6 ± 0.4 µm;
- prompt z0 95 % width −404 ± 87 µm;
- displaced d0 −60 ± 29 µm;
- prompt d0 −0.9 ± 0.1 µm.

---

## 11. Cost and latency per stage [E]

**Estimates, per unit (2 pipelines), at 360 MHz.**
- Sources: `TRAINING_STUDY.md` "Final resource tables" (stages 1-3, 5, 6 and today's stage 7); `SKIPS_IN_THE_FIT.md`,
  section BUILD (stages 4 and 7 as adopted); `eval/skips_AAAA_OT_BRGBL_cost.json`.
- Latency basis for the added clocks: one multiply stage = 3 clocks; one adder level, compare or mux = 1 clock; one
  level of the choice tree = 2 clocks.
- Step 1 has at most 4 coordinates. The final fit is counted at the largest pattern, 8 surfaces = 16 coordinates.
- **"Added end to end"** counts clocks added on the path from the OT track in to the fitted parameters out, against
  today's chain. Stage 4 delays the start of the projection, so every clock it adds is on that path.

| stage | clocks | DSPs | LUTs | UltraRAM |
|---|---|---|---|---|
| 1. projection (8 surfaces), fetch, differences, nearest 8 / 4 | 29-41 | 160 | 60k | – |
| 2. outer ranking, 50 × depth 3 | 20-23 | 0 | 190k | – |
| 3. step-1 fit | 15-18 | 40 | 2k (and 10 block RAM) | – |
| 4. outer check | see the arrangements below | see below | see below | (block RAM, step-1 table) |
| 5. projection update, fetch, differences, nearest 8 / 4 | 27-32 | 80 | 60k | – |
| 6. inner ranking, 50 × depth 3 | 20-23 | 0 | 196k | – |
| 7. final fit and choice, today (9 combinations, separate sets) | 33-41 | 2,220 | 10k | 110 (143 on the combinatorics study's count) |
| 7. adopted | see the layouts below | see below | about 30k | see below |

### Stage 4 arrangements (the outer check)

In every arrangement the step-1 fit's estimate and z₁ = P₁ x₁ are formed in parallel, with the same depth.

| arrangement | what is computed | added end to end | DSPs per unit | stored per step-1 set | extra LUTs |
|---|---|---|---|---|---|
| serial subtraction | removal χ² from z₁, the decision, then the one subtraction for the chosen surface | **+16** | +44 | 26 numbers ((P₁,ss)⁻¹, K₁,s (P₁,ss)⁻¹) | small |
| three tracks in parallel, then a mux | both subtractions in parallel with the removal χ²; the decision selects | **+11** | +64 | 26 | small |
| direct forms of the measurements | the two without-surface tracks as K′_s x₁ (K′_s = K₁ − K₁,s (P₁,ss)⁻¹ P₁,s:), ready with the step-1 fit; the removal χ² as \|L_s x₁\|² with L_s = chol((P₁,ss)⁻¹) P₁,s:; decision, then a mux | **+6** | +120 | 56 | small |
| **direct forms, all three tracks projected, mux after the projection** | as above, and three projection units run in parallel; the decision (ready about 6 clocks after the step-1 estimate) arrives before the projections end | **+1** | +280 (two more projection units) | 56 | +10-20k |

The last arrangement takes stage 4 off the serial path. The window values for n and n − 1 are looked up in parallel and
muxed with the projection.

### Stage 7 layouts (27 combinations by subtraction)

| layout | added end to end | DSPs per unit (with step 1 and projection) | UltraRAM per pair of pipelines |
|---|---|---|---|
| today (9 combinations, separate sets) | 0 | 2,344 | 143 |
| 27 combinations with separate sets (for comparison) | +2 (one more choice level) | 5,832 | 299 |
| **subtraction, every combination's parameters in parallel** | **+7** (the removal χ² is about 5 clocks behind a direct χ², plus one choice level) | 2,488 | 222 (K_R (P_RR)⁻¹ stored) |
| subtraction, the winner's parameters only, K_R (P_RR)⁻¹ stored | **+15** (+8 after the choice: mux, multiply, sum, subtract) | 1,828 | 222 |
| subtraction, the winner's parameters only, formed after the choice | **+21** (+14 after the choice: two multiply stages) | 1,900 | 122 |

- A direct χ² for every combination, with no added latency, exists as quadratic forms stored per removal set. It costs
  about what separate sets cost, so it is not listed.
- The Python reference chain gives the same numbers for every layout and arrangement. They differ only in hardware.

### End to end, the combinations to choose from

| stage 4 | stage 7 | added clocks | DSPs per unit | VP1802 DSPs (3 units on 4 pipelines) |
|---|---|---|---|---|
| all three tracks projected | parameters in parallel (**nominal**, physicist 2026-11-25) | **+8** (about 22 ns) | 2,768 | 53-59 % |
| direct forms, mux before the projection | parameters in parallel | +13 | 2,608 | 51-57 % |
| all three tracks projected | winner only, K_R (P_RR)⁻¹ stored (the morning's ruling, replaced) | +16 | 2,108 | 44-50 % |
| serial subtraction | winner only, K_R (P_RR)⁻¹ stored (**kept on the side** for the VU13P demonstrator) | +31 | 1,872 | 40-46 % |

**Unit** = one nonant in one time slice = both eta-sector streams of one track finder = 1.33 tracks per clock
(2 pipelines, each two-thirds used). The VP1802 percentages are for 3 units on the board sharing 4 pipelines through
the fixed-slot interleave (6 streams × 2/3 = 4 tracks per clock; `TRAINING_STUDY.md`, "The interleave at 360 MHz").
Per-track logic cannot be shared beyond that: every pipeline takes one track per clock.

**VU13P demonstrator, one unit** (coordinator's scaling of `TRAINING_STUDY.md`'s recommended unit, 3,976-4,176 DSPs,
LUTs 43-51 %): DSPs 32-34 % today, about 36-37 % with the nominal layout, about 28-30 % with the DSP-light one. LUTs
bind there, not DSPs: about 45-53 % with either layout (+20k for the choice over 27, +10-20k for the projected
tracks). The fits' DSP counts are taken as equal on the DSP48E2 and the DSP58.

Today the VP1802 sits at 47-53 %. How the percentages were obtained:
- they scale that range by the added DSPs per pipeline, with the VP1802 at about 14,300 DSPs (the figure implied by
  `TRAINING_STUDY.md`'s own percentages);
- a projection unit is taken as 40 DSPs per pipeline (stage 5's 80 per unit).

LUTs are about as today plus 20k (choice over 27), and 10-20k more per unit for the projected-tracks arrangement. LUTs
do not bind on the VP1802.

---

## Appendix A. Code references

Paths are relative to `~/smartpixels/scratch_local/`. Line numbers are as of 2026-11-25.

| statement | file: function (line) |
|---|---|
| surfaces, names, fetch slots, file roles, OT inputs, parameter order | `direct_regression_bdt/drb.py`: `SURF`, `NAME`, `SLOTS` (27-29), `SPLIT` mixed (43-47), `OT_IN`, `OT_FEAT` (49-53), `PARAMS` (54) |
| nominal geometry, crossing, differences | `track_mvas_unattached_clusters/window_occupancy.py`: `BARREL_R` … `DISC_R` (41-44), `residuals` (71), `crossing` (81) |
| OT-only window, its sizing | `window_occupancy.py`: `window` (233), `min_area_factors` (161), `MARGIN`, `PT_CLASSES` (49-50); `windows.json` |
| fetch, slot fill (68 % distance), window count, cluster fields | `direct_regression_bdt/build_table.py`: `CL_IN` (35), `build` (98-147); `build_cand.py`: `build` (46-91) |
| outer ranking inputs, next surface in index order, top and second, forest settings | `rank.py`: `nearest_uv` (44), `features` (58), `top2` (84), `train` (106-140) |
| outer slots 8 / 4 / 8 / 4 (stored tables 64 / 32 / 16 / 4 / 64 / 32 / 16 / 8) | `rank.py`: `resel` (160-180, caps applied as score −1 beyond the cap); `run_rankscan.sh` (18); WDMac `logs/rankscan.log` line 513 (`resel --name rkmx_out_d3_n50 --caps 64,32,8,4,64,32,8,4 --out rkmx_out_d3_n50c`); `drb.SLOTS` (29) |
| inner slots 8 / 4 / 8 / 4 | `pricecond.py`: `SLOTS` (39); `combi.py`: `SLOTD`, `recand` (`keep = rk < SLOTD`); `partb.load2` (427) |
| one own cluster per surface in tables and windows | `fu2.load` (136-139: lowest own slot wins); `partb.pairs` (212-216); `window_occupancy.own_pairs` (97) |
| disc sub-planes, off | `fu2c.py`: `DISC_BITS`, `ZSPLIT`, `ZPLANE` (42-46) |
| top choice at 0.1, outer pair order | `combi.py`: `outer_arrays` (371-414); `partb.py`: `THR` (34) |
| step-1 fit with its own table | `partb.py`: `step1_gbl` (66-108); `combi.py`: `tables` (224), `gather` (417-499) |
| number of outer clusters, χ² −1 when no fit | `combi.py`: `gather` (`nouter = nc1 // 2`, `nan_to_num(chi1, nan=-1.0)`) |
| narrowed-window table and its sizing | `partb.py`: `N_ETA2`, `PT_CL` (37), `window_fit` (225-265), `win` (271-280), `pairs` (184-222) |
| narrowed-window search, slots (window-normalized distance), differences | `combi.py`: `recand` (258-331); `partb.py`: `cands` (283-357) |
| inner ranking inputs, chain IL1 → IL2 → ID1 → ID2 | `partb.py`: `feats2` (436-456), `load2` (423-433), `step2` (459-487) |
| inner pair, second offered whatever its score, skip count | `combi.py`: `inner_sources` (502-566); `fu3.py`: `all_options` (100-133) |
| pick: lowest χ² + 100 × skips, ties to the earlier | `combi.py`: `pick_keys` (720-738); `fu3.py`: `choose` (136-148) |
| fit model, prior, measurement error, material | `fu2.py`: docstring (1-26), `Material` (79), `fit_prior` (175), `prior` (200), `Model.fit_noise` (261-285), `Model._estimate` (297-340) |
| set binning, mirror | `fu2b.py`: `PT4` (23), `Table.keys`, `Table.flips` (34-43); `fu2c.py`: `SPLIT_R` (19), `with_code` (49-58) |
| model-computed sets, the 20-track rule | `fu3.py`: `PT_REP`, `DISC_Z` (31-32), `FullTable.make` (43-68), `FullTable.__call__` (70-97) |
| removal by subtraction, removal χ² | `br_gbl_skips/skips.py`: `Rec.removals` (114-125), `closed_forms` (475) |
| outer check as evaluated | `br_gbl_skips/skips.py`: `projection_choice` (827-840), `remedy_fits` (843), `base` (step-1 removal χ² `stat2`) |
| 27-combination enumeration | `combi.py`: `FS_OUT` (618) with outer `00`, `02`, `20` and `FS_IN`; `skips.py`: `OPTS["fs27"]` |
| set counts (915, 367), ladder medians, measurement errors | the tables pickle `eval/cmb_AAAA_OT_BRGBL_tables.pkl`, read 2026-11-25 (`br_gbl_skips/logs/algorithm_counts.log`) |
| track-MVA inputs | `track_mva_shared_network/brgbl_inputs.py`: `features` (61-131) |
| costs | `br_gbl_skips/cost_skips.py`: `cost` (43) |
| **the Python reference chain (all stages as adopted)** | `br_gbl_skips/adopted_chain.py`: `build` (step-1 and final tables), `outer_top` (stage 2's kept clusters), `stage4` (the outer check by subtraction, the −1 rule, the explicit refit for the open check), `recand` (stage 5), `inner_choices` (stage 6), `Combinations` and `final_fit` (stage 7: 4 base fits, 27 combinations, price, ties, the winner's parameters), `outputs` (stage 8, today's `tracks_BRGBL` keys) |
| its evaluation and checks | `br_gbl_skips/adopted_eval.py`; outputs `eval/adopted_{val,test}.json`, check files `/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/build/` |

## Appendix B. Disagreements between documents and code (the code is followed)

1. **Which inner pair gets the options.** `TRAINING_STUDY.md`, the one-stage and two-step method sections, describe the 9 combinations on "the two
   least certain surfaces" (lowest top score; closest two scores). The code of the reported chain uses the two
   innermost inner surfaces with a top choice (`fu3.all_options`, `combi.inner_sources`).
2. **"Next surface outward" for the outer ranking.** The one-stage ranking method in `TRAINING_STUDY.md` says "the crossed barrel layers in order, then the crossed
   discs". The code uses index order IL1 … ID4 over surfaces with a slot-0 cluster, so IL4's (and IL3's) next surface
   can be an **inner** disc (ID1, ID2). The two agree on the order but not on "outward".
3. **Window target.** `partb.Q_DIR = 0.991` is defined, but the narrowed windows are sized with 0.9825 (98.25 %) in
   `window_fit`.
4. **Step-1 χ² with no outer cluster.** No document states the −1 code; the code sets it, and the inner forests were
   trained with it.
5. **Outer-check write-up wording.** `SKIPS_IN_THE_FIT.md` describes the outer check's projection in its plan text as "the
   step-1 track without that surface" and its cost as a subtraction. The evaluation used the explicit step-1 refit
   (stated there as a caveat).

## Appendix C. Open questions

1. **IL3 at the barrel end** (the physicist: "something is wrong here, we need to understand what").
   - At |η| 1.6-2.0 the final fit leaves out an own IL3 cluster on about half of the tracks that have one. It does so
     with the subtraction too, so the sub-pattern sets are not the cause.
   - The full fit's measurement error for IL3 v in that |η| interval is the 5 µm floor (11.1 µm at 1.2-1.6, 20.8 µm
     at 0-0.4). Many other (surface, |η|) values are also at the floor.
   - The floor means the fitted core width is below the model's scattering width there. The cause is not established:
     the scattering model, the error fit, or the ladder radius.
2. **Fetch size of the inner search.** The code searches every SmartPixels cluster of the surface in the narrowed
   window. Whether a hardware fetch of the narrowed window (or of the OT-only window, capped at 64 / 32 / 64 / 32)
   always contains all of them has not been counted.
3. **Seconds on another ladder:** on 7.2 % of test tracks a second sits on the other ladder of a barrel surface, so
   the four base fits do not share one coefficient set. Either fetch the second set, or use the top's set for both;
   neither has been measured.
4. **Storage of K_R (P_RR)⁻¹:** whether to store it (more memory, fewer DSPs and clocks) or compute it after the
   choice. This has not been ruled.
5. **Which coefficient sets the hardware table holds.** The key space (26 × 4 × 16 ladder codes × patterns) is much
   larger than the sets addressed in the studies (8,137 in validation and test for 27 combinations). How the table
   covers keys never seen is not decided.
6. **The inner forests with the outer check:** they were trained without it. Whether retraining on the checked
   projection helps has not been tested.
7. **Why a track leaves several own clusters on one surface** (44 % of ID3 crossings, 35 % of ID4, 3-4 % of IL3 and
   IL4).
   - Module overlaps are consistent with the code's description of four disc sub-planes and two barrel ladder radii.
   - Split clusters within one module are another possibility.
   - Not checked.
   - Related: whether to use both (two measurements on one surface) or a disc sub-plane bit. Neither is in the
     algorithm.
8. **Overflow beyond the slots** (ID3 20 %, ID4 29 %, IL1 49 % of crossings): whether the dropped clusters ever
   include the own cluster is in the matrix agent's study (the "slots" column of its loss table: 0.0-0.3 % on the
   outer surfaces). It is not re-checked here for the inner surfaces.
9. **The OT track's covariance is not used by the fit** (section 1a): the prior is a fixed table per |η| and pT; a
   per-track option exists in the code and is off. **Measured 2026-11-25** (`OT_COVARIANCE_BITS.md`): carrying the
   track word's covariance diagonal into the fit changes none of the five decision columns (per-track ceiling, test,
   all within 2 paired errors); its information saturates at about 4 bits per term (a joint 2-bit code carries
   76 %). The one real effect, prompt 1/R at pT ≥ 10 GeV, is mostly a defect of the binned prior (defect 7):
   re-levelling those bins at 0 bits gives −0.26 ± 0.10 × 1e-5/cm, and the covariance adds −0.05 ± 0.08 on top.
   The study recommended 0 bits in the fit. **Physicist's decision, 2026-11-25: 0 bits.** The rankers and track MVAs
   still use the covariance.

Closed on 2026-11-25 by the build:
- the open check: the subtraction is equivalent to the explicit step-1 refit;
- the −1 rule for the step-1 χ² input, now a stated rule in stage 4;
- the validation numbers of the full adopted chain.

## Appendix D. Not covered yet (added by the coordinator, 2026-11-25)

- **Fixed-point formats** of every internal quantity (differences, forest inputs, z, P, the removal products, the
  costs). They come with the HLS emulation; today's numbers are float (notruncfloat) except the quantized inputs of
  section 9.
- **Board layout:** pipelines per unit, units per board, time slices and stream interleaving are in
  `TRAINING_STUDY.md`, "Final resource tables", and `doc-archive/fpga-build-scoping/SCOPING.md`, not here.
- **Event handling:** how the cluster store is filled and addressed per event (UltraRAM, raw form before sorting) is
  in `CLUSTER_PREPROCESSING.md`.
