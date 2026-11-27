# BR-GBL: cluster ranking and broken-line fit on the SmartPixels board — algorithm description

Detector scenario AAAA; input tracks `_OT` (outer-tracker L1 tracks); output tracks `_BRGBL`.
Written 2026-11-25 from the code (Python study code; appendix A gives the file and function for each statement).
Updated 2026-11-25, 22:30-22:50 CST, to the final configuration (`FIX_PACKAGE.md`, "Final run").
Where a document and the code disagree, this description follows the code; appendix B lists the disagreements and
appendix C the open questions. Study results appear only where they explain a fixed choice (section 8 points to them).

**Status in one line.** Every stage runs as described in the Python reference chain: `br_gbl_fixes/fixchain.py`,
line "final", built 2026-11-25. Its outputs are in `br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_final/`; it is
`adopted_chain.py` with the fix package and the final outer layout.
- None of it is in firmware yet.
- Section 10 gives the status per stage.

**Update 2026-11-26 (evening), the CMSSW port's reference** (`CMSSW_PORT_PLAN.md` package 1; `PORT_LOG.md`). The
line "port" of `fixchain.py` is the final line with one design change: **the hardware read widths are switched on**
(stage 1).
- It also sorts the cluster store by φ with a stable sort. That affects only clusters of exactly equal φ, and it is
  kept because the reference run has it.
- Its numbers equal the final line's within the paired errors (`PORT_LOG.md`).
- The CMSSW port is closed against it approximately, at physics scale. The physicist's ruling: "Bit exactness is only
  going to be a valid target for C++ to hls/VHDL/hardware design, not against the python prototypes which are taken
  as strong approximators".

**Correction 2026-11-27 (CST), the coefficient-set counts** (`COEFFICIENT_TABLES.md`, which explains the tables in
full; `COEFFICIENT_SET_DESIGN_REVIEW.md`).
- Sections 6b, 11 and appendix C.4 called 18,767 an upper bound on the sets. It is not one: it is the 4,991 sets one
  sample addressed before the z0 class, with the disc ones multiplied by the 8 classes.
- The first count of what a track can address is the exporter's: **38,761 reachable keys** [M]. It is a sampled
  enumeration, and 5 addressed keys lie outside it. Every combination of the key's fields is 539,968.
- Section 11's memory table lacked that count. At 38,761 sets a copy needs about 1,110 UltraRAM, against the 555 the
  budget drew [E].
- Corrected in 6b, 11 and appendix C.4.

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
- **Number of outer clusters kept by step 1:** 0, 1 or 2, the number of outer surfaces with a kept choice: a top
  choice at score 0.1 or more on IL3 and IL4, the disc pair ranker's members on ID3 and ID4 (stage 2). The code calls
  it the step-1 class.
- **Coefficient set:** the fixed numbers (K and P, section 6) the fit uses for one combination of |η| interval, pT
  interval, surface pattern, ladder bits and z0 class. That combination is the set's **key**.
- **Set number:** the key's place in the exported list of reachable keys (section 6b); the CMSSW port numbers the
  sets this way.
- **z0 class:** which of 8 equal-population intervals the OT track's z0 × sign(η) falls in (3 bits). It enters the
  coefficient-set address only for patterns with a disc cluster (section 6b).
- **Surface pattern:** the 8-bit mask of the surfaces that have a cluster in a fit.
- **Ladder bit:** for a barrel layer, whether the cluster sits on the layer's inner or outer ladder radius (section 2).
- **Outer pair / inner pair:** the two innermost outer (inner) surfaces that have a kept choice (inner: a top choice
  with score at least 0.1).
- **Combination:** one choice of clusters for the final fit (on each pair surface: top, second or nothing).
- **Skip by choice:** a pair surface whose kept choice exists but which the combination leaves empty; each costs the
  **price**, 50 χ² units.
- **Removal χ²:** how much a fit's χ² drops when one surface's cluster is removed; with 2 coordinates per surface it is
  a 2-degree-of-freedom outlier statistic.
- **Outer check:** the adopted rule that removes, for the inner search only, the outer cluster with the larger removal
  χ² when that exceeds 100 (stage 4).
- **Disc pair ranker:** one forest scoring candidate pairs (a cluster or none on ID3) × (a cluster or none on ID4); the
  best pair gives both discs' choices (stage 2).

---

## 1. Inputs and outputs

### 1a. OT track word: fields used

| field | ranking forests (both rounds) | step-1 fit and final fit | windows | binning of tables |
|---|---|---|---|---|
| d0, z0, 1/R, φ0, tan λ | yes (raw) | yes: the helix the differences are taken against; the fit corrects these | the projection | z0: the z0 class (3 bits, disc patterns) |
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
  - The set number is 15 bits by the ruling of 2026-11-26; numbering the 38,761 reachable sets takes 16. Its width,
    or its removal, is open (`COEFFICIENT_TABLES.md`, "Open decisions").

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
- These medians are used to build model-computed coefficient sets, and for the barrel crossing rule.
- There are no disc bits in this chain (a disc sub-plane option exists in the code and is off).

**Crossing** (the real sensor edges; fix 2, `FIX_PACKAGE.md`). A track crosses a surface when both of these hold:
- the helix reaches the surface's active area:
  - barrel: |z| of the helix is below the module end, 19.94 cm (IL1) or 20.07 cm (IL2-IL4), at either of the layer's
    two ladder median radii;
  - disc: the helix radius at z = sign(tan λ) × |z_disc| is between 3.0 and 16.5 cm;
- the window has a defined size at the track's |η| and pT.
- Against the earlier rule (|z| < 20.5 cm at the nominal radius; discs 3-16 cm), each TTbar file gains about 190-260
  disc crossings per disc and loses 15-130 barrel crossings per layer [M, `FIX_PACKAGE.md`].

The helix is the OT track's for the outer search, and the step-1 track's (or the outer check's) for the inner search.

**Position differences** (the same for every stage; the reference helix depends on the stage):
- u = r × (φ_cluster − φ_helix at the cluster's radius), in cm;
- v, for the windows and the rankings: z_cluster − z_helix at the cluster's radius (barrel), or r_cluster − r_helix at
  the cluster's z (disc), in cm;
- v, in the fits (step 1, outer check, final fit): z_cluster − z_helix at the cluster's radius on every surface
  (fix 3). On a disc it is Δz at the cluster's radius, exactly linear in the parameters. In hardware it is
  −tan λ × Δr per disc candidate, formed while the rankings run [E].

**Angle differences** (ranking only):
- dct = cluster direction cot θ − track tan λ, clipped to ±50;
- dph = cluster direction azimuth − track direction azimuth at the cluster's radius.

**Pairs.**
- **Outer pair:** the outer surfaces with a kept choice (stage 2), in the order IL3, IL4, ID3, ID4.
  - Geometry allows at most two crossed outer surfaces: IL3 and IL4, or ID3 and ID4, or one of them.
  - A track crossing IL3 or IL4 within |z| < 20.07 cm is too steep in r to reach ID3 or ID4 inside r = 3-16.5 cm.
    On all 13 role files, 0 tracks of the barrel pair type cross a disc [M, `FIX_PACKAGE.md`, final run].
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
- **Window:** the OT-only window, 99 % on the outer surfaces (IL3, IL4, ID3, ID4) and 98 % on the inner ones.
  - **Shape and centre:** a rectangle |u| < W_u, |v| < W_v around the OT helix's crossing.
  - **Size:** per direction d, W_d = f_d × √(a_d² + (b_d / pT)²).
    - a_d and b_d are per surface and |η| interval of 0.1 (26 intervals, the last open above 2.5).
    - f_d is per surface, |η| interval and pT class (below 5, 5-10, at least 10 GeV).
  - **Sizing:** to hold the target share of the own clusters (98 % or 99 %), plus a margin of 0.25 % and one binomial
    error of the sample (the error capped at 0.25 %).
    - Below 5 GeV, (f_u, f_v) is the smallest-area pair.
    - For 5-10 and at least 10 GeV, a quantile per direction over the class, with neighbouring |η| intervals merged
      until there are 300 own clusters.
    - Sized on TTbar 1, 2, 3, 5 under the crossing rule of section 2.
  - **Table files:**
    - the outer surfaces' 99 % values: `br_gbl_fixes/cache/windows_new.json`, refit 2026-11-25 by today's procedure;
    - the procedure, run under the earlier crossing rule, reproduces `windows.json` exactly [M, `FIX_PACKAGE.md`];
    - the inner surfaces keep `/Volumes/WDMac/smartpixels_scratch/window_occupancy/windows.json` (98 %).
  - **Search:** clusters are pre-selected by φ within W_u / max(r_ref − 1 cm, 1 cm) + 0.02 rad of the projection,
    then tested against the rectangle.
- **Keep-nearest** on the outer surfaces:
  - **Distance:** √((u / σ_u)² + (v / σ_v)²), with σ_d = √(a_d² + (b_d / pT)²) the 99 % table's 68 % width.
  - **Kept:** the nearest 5 (IL3) and 3 (IL4) for the single scorers, and the nearest 4 (ID3) and 4 (ID4) for the
    disc pair ranker. Only these can become a choice.
  - **Read widths (hardware) [E]:** 32 (IL3), 16 (IL4), 48 (ID3), 32 (ID4) clusters. The 99 % window holds more than
    that on 0.26 %, 0.04 %, 0.32 % and 0.09 % of matched validation crossings [M].
    - The final line reads every cluster, so those tracks are not degraded in its numbers.
    - **The port line reads them as the board does** (2026-11-26): the first N window clusters in φ order, from the
      window's lower φ edge, on each outer surface; keep-nearest runs on those. The window count stays uncapped.
  - **Ties:** the earlier cluster in the φ-sorted list (port line: the φ sort is stable, so equal φ goes in
    cluster-table order).
  - **Overflow:** clusters beyond the kept count are dropped, nearest first kept. The 99 % window holds more clusters
    than that on 29.9 % (IL3), 20.4 % (IL4), 77.6 % (ID3) and 67.0 % (ID4) of matched validation crossings. The mean
    counts are 4.9, 2.5, 10.4 and 7.1 [M, the final run's stage-1 cache].
  - **Window count:** the number of clusters inside the window (not capped) is kept per surface.
- **Where the stored tables differ:**
  - The study's candidate tables store more: the nearest 64, 32, 16, 4, 64, 32, 16, 8 on IL1, IL2, IL3, IL4, ID1,
    ID2, ID3, ID4 (`drb.SLOTS`).
  - The final chain rebuilds stage 1 from the clusters (`fixchain.fetch_file`) with the same stored counts.
- **Also needed from this fetch:** the nearest cluster (slot 0) on every surface, for the "next surface" inputs of
  the outer ranking. It is the nearest cluster in the OT-only window and does not depend on the caps.
- **Also formed here, in parallel with the fetch [E]:**
  - the z0 class: 7 comparisons of z0 × sign(η) against the class boundaries (section 6b);
  - the crossing tests at both ladder radii.
- **Out:**
  - per outer surface, the 5 / 3 / 4 / 4 nearest clusters;
  - per surface, the slot-0 cluster;
  - the window counts;
  - the z0 class.
- **Branches:**
  - surface not crossed: no slots, no window count;
  - empty window: no slots, count 0.

### Stage 2. Outer ranking (IL3, IL4, ID3, ID4)

- **In:** the stage-1 nearest clusters (5 / 3 / 4 / 4), the OT track.
- **IL3 and IL4: single scorers.**
  - **Forests:** one per surface, applied to each kept cluster: 50 trees, depth 3, logistic output.
    - `br_gbl_fixes/cache/wide99new_{IL3,IL4}.ubj`, trained on the nearest 16 and 4 of the 99 % window under the new
      crossing rule.
    - Applied to the nearest 5 and 3, so there is no retraining for those caps.
  - **Inputs (32):**
    - the slot's 4 differences u, v, dct, dph against the OT helix;
    - the 22 OT inputs;
    - the surface's window count;
    - 5 inputs from the next surface: the nearest cluster (slot 0) of the next surface, in the order IL1, IL2, IL3,
      IL4, ID1, ID2, ID3, ID4, that has a slot-0 cluster. They are its u and v, the slot's u and v minus those, and
      that surface's index (0-7). When there is none: −1e9 for the four differences and −1 for the index.
    - "Next" is index order, so IL4's next surface can be an inner disc (ID1).
  - **Choice:** the top choice per surface, the highest score (ties go to the nearer slot), kept only if its score is
    at least 0.1.
- **ID3 and ID4: the disc pair ranker** (nearest 4 × nearest 4; the physicist, 2026-11-25). It replaces the single
  scorers on both discs, also for tracks that cross one disc only.
  - **Candidates:** (one of the nearest 4 on ID3, or none) × (one of the nearest 4 on ID4, or none), without the
    empty pair: up to 24.
    - A disc the track does not cross is a "not crossed" member.
    - Only tracks of the disc pair type (the innermost crossed outer surface is a disc) get candidates.
  - **Inputs, per candidate:**
    - per member: its four differences, slot index, a present / none / not-crossed flag, and its surface's window
      count;
    - the 22 OT inputs;
    - Δu and Δv between the members;
    - the chord's slope against the OT in r-φ and in r-z, using a stored 1 / (r₂ − r₁);
    - each member's direction against the chord (φ and cot θ);
    - the pair type and the region, which the forest does not use.
  - **Forest:** 50 trees × depth 3, logistic (`br_gbl_fixes/cache/pairdisc_4x4_new.ubj`). Its label: both members
    right (an own cluster, or none where the track has no own cluster among the slots, or not crossed).
  - **Choice:**
    - the best-scored candidate's members, if its score is at least **0.3**;
    - otherwise neither disc gets a cluster;
    - there is no second choice on the discs.
  - **Ranking level [M]** (validation, matched disc-pair tracks): the right disc pair on 92.4 %, against 88.9 % for
    single scorers at 16 / 8 on the same window and 92.7 % for the nearest 6 × 4 (`FIX_PACKAGE.md`, final run).
- **Instances:** 32 forest instances per pipeline (5 + 3 + 24; today's chain 24).
- **Out:** per outer surface, 0 or 1 cluster: **one cluster per surface at most**.
- **Branches:**
  - no IL3 / IL4 slot at or above 0.1: that surface has no outer cluster and does not count as a skip;
  - the disc pair's best score below 0.3: neither disc has an outer cluster, and neither counts as a skip;
  - no crossed outer surface: 0 outer clusters.
- IL3's and IL4's second-ranked clusters are computed by the code but not used.

### Stage 3. Step-1 fit (outer clusters only)

- **In:**
  - the OT track;
  - u and v of the kept outer clusters against the OT helix (0, 1 or 2 surfaces), v as the fits' Δz on discs;
  - their r and z (ladder bits only);
  - the z0 class.
- **Computation:** the broken-line fit of section 6, with the step-1 coefficient table (outer surfaces only), in one
  pass and one set lookup. The set address includes the z0 class when the pattern has a disc.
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
- **Rule:** if the larger removal χ² is above **100** (strictly; the retune, physicist 2026-11-25), remove that
  cluster **for the projection only**:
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
- **Crossing:** decided with the projection track, by the rule of section 2.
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
  3. Cost = χ² + 50 × (number of skips by choice), counted on both pairs (price 50, the retune).
  4. Pick the lowest cost. A later combination wins only if strictly lower, so ties go to the earlier combination.
  5. Only for the winner: its parameters = base fit's estimate − K_R (P_RR)⁻¹ z_R (R = the skipped surfaces).
- **The outer clusters left out by the outer check are still offered here.** A skip by choice is counted against
  step 1's outer choices, not against the projection. Keeping such a cluster costs nothing; leaving it out costs 50.
- **The coefficient sets** are addressed with the z0 class on patterns with a disc cluster (section 6b). The disc
  coordinates are Δz (section 2).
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
| slot contents | nearest 8 / 4 / 8 / 4 to the step-1 projection | nearest 8 / 4 / 8 / 4 to the new projection, in its window | nearest 8 / 4 / 8 / 4 to the OT projection (distance normalized to the OT-only 98 % window's half-widths) |
| ranking inputs: the 4 slot differences | against the step-1 track | against the new projection | against the OT track |
| ranking inputs: the 5 corrections | step-1 − OT | new projection − OT | 0 |
| ranking inputs: number of outer clusters | step-1's (0, 1 or 2) | 1 | 0 |
| ranking inputs: step-1 χ² | step-1 χ² | χ² − removal χ² | −1 (rule: the trained value for no outer cluster) |
| ranking inputs: window count and next-surface inputs | in the step-1 window | in the new window | in the OT-only window |
| final fit: outer cluster left out by the check | — | still offered (top or skip, never both) | still offered (top or skip) |
| price | counts skips against step 1's outer choices | the same: keeping it 0, leaving it out 50 | the same |
| fit differences of every cluster | against the OT helix | unchanged | unchanged |

---

## 5. Where the numbers per surface stand (clusters per layer, in one table)

| surface | window | slots ranked (overflow dropped) | clusters into step 1 | clusters offered to the final fit | clusters in the output |
|---|---|---|---|---|---|
| IL3, IL4 (outer) | OT-only 99 % | nearest 5 / 3, single scorers | 0 or 1 (top, if at least 0.1) | that one, kept or left out (at most one of the two left out) | 0 or 1 |
| ID3, ID4 (outer) | OT-only 99 % | nearest 4 × nearest 4, disc pair ranker | 0 or 1 each (the best pair's members, if its score is at least 0.3) | the same | 0 or 1 |
| IL1, IL2, ID1, ID2 on the inner pair | narrowed (OT-only when no outer cluster) | 8 / 4 / 8 / 4 | — | top, second or none | 0 or 1 |
| IL1, IL2, ID1, ID2 not on the pair (3rd and 4th inner surface with a top choice) | the same | 8 / 4 / 8 / 4 | — | top only | 1 |

**Two things hold for every surface:**
- At most one cluster per surface enters any fit.
- The slot-0 clusters of the OT-only window serve only as the outer ranking's next-surface inputs. The study's stored
  candidate tables keep more slots (64 / 32 / 16 / 4 / 64 / 32 / 16 / 8), which the chain does not rank.
- On the outer surfaces "top" in the final fit means the kept choice: the single scorer's top on IL3 and IL4, the
  pair's member on ID3 and ID4.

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
  off, and model-computed disc sets use the mean |z| of the training own clusters per disc.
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
  - **Prior covariance of e:** per |η| interval of 0.1 (26), C = A + B / pT². It is a robust covariance with 3
    trimming passes at the 90 % point, in pT bins of 2, 2.5, 3, 4, 5, 7, 10, 20 GeV, mirrored for η < 0.
    - The trimming factor is corrected: the variance × 0.6535 / 0.8487 (fix 4).
    - **At pT ≥ 10 GeV only, the 1/R width is re-levelled** by the covariance study's base-scale ratio per (|η|, pT)
      group (`OT_COVARIANCE_BITS.md`, `calib.pkl`; factors 0.51-1.26, 5-95 %).
  - **Multiple scattering:** from the refit payload's material description (`material.json`).
    - Highland's log term is taken on the material crossed so far (cumulative; `r10_errors.CumMaterial`).
    - The scattering variance is scaled by a global factor fitted on the training files: 1.072 in the final line
      (fix 4).
  - **Measurement error:** per surface, |η| interval of 0.4 (7) and coordinate, from the reviewer's regression
    (`r10_errors.regress`) with the scattering scale held fixed (fix 4).
    - **No floor;** the regression keeps a 2 µm guard. In the final line the values span 2-40 µm (u) and 2-249 µm (v).
    - If an interval has fewer than 100 tracks, all |η| are pooled.
  - **The disc coordinate is Δz at the cluster's radius** (fix 3). The mirror flips it for η < 0 on discs as on the
    barrel.

### 6b. Coefficient sets: binning, lookup, and the model-computed ones

- **Key:** (|η| interval of 0.1, capped at 2.5 and above; pT interval; surface pattern; 4-bit ladder code; z0 class).
  - pT intervals: below 3 (2 GeV and below included), 3-5, 5-10, at least 10 GeV.
  - **z0 class (fix 1; 3 bits on disc patterns, physicist 2026-11-25):**
    - w = z0 × sign(η), in the mirror frame;
    - 8 equal-population intervals of w over the matched training tracks, with boundaries −5.05, −3.00, −1.45,
      −0.07, 1.30, 2.89, 4.94 cm;
    - the code is ladder bits + 16 × (class + 1);
    - patterns without a disc cluster carry no class (field 0).
    - It is formed at stage 1, so it adds no clock [E].
    - The gains stop at 3 bits: 3 → 4 is within 1 paired error in all five columns [M, `FIX_PACKAGE.md`, the z0
      bits].
- **Content:** K (5 × m) and P (m × m) with m = 2 × (surfaces in the pattern).
  - Each training track's K and P come from the model with its true own clusters (matched tracks, training files).
  - They are then averaged separately over the tracks in that key.
- **Mirror:** stored for η > 0 and sign-flipped for η < 0. The v of every surface (a z-type coordinate on all of them
  in the fits) and the z0 and tan λ rows change sign.
- **A set from training tracks** needs at least 20 tracks in its key. In the final line the final table has 1,201
  such sets and the step-1 table 522 (today's chain before the fixes: 915 and 367).
- **Model-computed sets:**
  - Every other key gets a set computed from the model at the key's centre: |η| at the interval centre, pT of 2.4,
    3.8, 6.8 or 15.0 GeV, zero d0.
  - z0 is the class's median w: −6.72, −3.88, −2.21, −0.78, 0.60, 2.04, 3.76, 6.58 cm. Without a class it is the
    median over all tracks.
  - Barrel clusters sit at the ladder median radius at that z0.
  - Disc clusters sit at the training own clusters' mean |z| per disc: 25.44, 32.34, 41.25, 52.63 cm. That is not the
    nominal disc z, which put them on the third of four sub-planes (defect 6). The disc radius is taken at that z0.
  - K and P are averaged over both charges.
  - The Python code makes them on first use: lazy evaluation of the same function, so a set is the same whenever it
    is made. The CMSSW port's C++ makes every reachable set once, when the module is constructed (`PORT_LOG.md`,
    2026-11-26 22:45); a key outside the list is made for the track that needs it and counted.
  - Nothing in a set is fitted per set: the model's ingredients are fitted once, globally (section 6a).
- **How many sets** (corrected 2026-11-27; `COEFFICIENT_TABLES.md`, "How many sets", explains each count):
  - addressed by the base fits in validation and test: 7,543 in the final line (6,342 model-computed), 7,548 in the
    port line, against 4,984 before the fixes (`SKIPS_IN_THE_FIT.md`) [M];
  - the incidence estimate of what such files would address: 10,194 [E, `FIX_PACKAGE.md`, "Memory"]. It is a
    lower-bound estimator of the addressed count, not a size of the table;
  - addressed on all 13 role files: 11,963 (10,370 by the base fits, the rest the kept patterns' own sets) [M,
    `PORT_LOG.md`];
  - **reachable by geometry: 38,761** [M, the exporter, `CMSSW_PORT_PLAN.md` 2b]. The enumeration is sampled (a grid
    of OT tracks, fixed margins for the projection track), and 5 addressed keys lie outside it, so it is not a strict
    ceiling;
  - every combination of the fields, with at most two outer surfaces per pattern: 539,968 [arithmetic].
  - **18,767 is not a bound.** It is the 4,991 sets one sample addressed before the z0 class, with the disc ones
    multiplied by 8. The memory estimates of section 11 used it as one.
- **Invalid sets:** 4 model-computed sets have a P that is not positive definite or a negative variance (|η| 1.0-1.1,
  pT below 3 GeV, z0 class 7; patterns ID3, ID1 + ID3, ID2 + ID3, ID1 + ID2 + ID3). Their centre track meets ID3's
  plane at a radius of about 28 cm, outside the disc. The port line never uses an invalid set (`PORT_LOG.md`, ruled
  2026-11-27); 0 tracks of the 13 role files address one [M].
- **The table is used as given:** the per-track model (cluster radii, exact pT) is not used in the board's fit.
- **The full explanation** (what is looked up, how a set is filled, worked examples on test tracks, the counts,
  occupancy, what changes the count, the cost and the open options): `COEFFICIENT_TABLES.md`.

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
  - K_R (P_RR)⁻¹ for the same sets, stored (the nominal layout computes every combination's parameters in parallel,
    physicist 2026-11-25).
- **Computed for all 27:**
  - z for the four base fits;
  - the products z_i z_j over the pair coordinates;
  - each removal χ² = Σ (P_RR)⁻¹_ij z_i z_j;
  - the costs; the minimum;
  - in the nominal layout, also every combination's parameters (base K x − K_R (P_RR)⁻¹ z_R), muxed by the choice.
- **The DSP-light layout** (kept for the VU13P demonstrator) computes the parameters for the winner only, after the
  choice.
- **Step 1 with the outer check:**
  - stored per step-1 set: in the nominal arrangement, the direct forms (K′_s, L_s for its 2 outer surfaces, 56
    numbers); in the serial one, (P₁,ss)⁻¹ and K₁,s (P₁,ss)⁻¹ (26 numbers);
  - computed: the 2 removal χ², a comparison, and the projected tracks (section 11).
- **Memory:** section 11, "Coefficient memory".

---

## 7. Fixed constants

| constant | value | where |
|---|---|---|
| score threshold (single scorers, both rankings) | 0.1 | stages 2, 6 |
| disc pair ranker threshold (best pair's score) | 0.3 (validation rule, final run) | stage 2 |
| price per skip by choice | 50 (χ² units; the retune) | stage 7 |
| outer-check threshold (larger removal χ²) | 100, strictly greater (the retune) | stage 4 |
| outer combinations | (top, top), (top, skip), (skip, top) | stage 7 |
| stored candidate slots IL1-ID4 (study tables only; not ranked by the chain) | 64, 32, 16, 4, 64, 32, 16, 8 | stage 1 |
| outer clusters ranked IL3, IL4 (single scorers); ID3 × ID4 (pair ranker) | nearest 5, 3; nearest 4 × nearest 4 (24 pairs) | stage 2 |
| outer read widths (hardware) IL3, IL4, ID3, ID4 | 32, 16, 48, 32 clusters | stage 1 |
| inner slots IL1, IL2, ID1, ID2 | 8, 4, 8, 4 | stage 5 |
| OT-only window | 99 % (outer surfaces) or 98 % (inner) own containment + 0.25 % margin; |η| intervals 0.1 × 26; factor pT classes < 5, 5-10, ≥ 10 GeV | stages 1, 5 (n = 0) |
| narrowed window | 98.25 % own containment; n = 1, 2; |η| 0.2 × 13; pT < 3, 3-5, ≥ 5 GeV; 300 own clusters per (n, |η|, pT) value (pooled), ≥ 50 | stage 5 |
| φ pre-selection | W_u / max(r_ref − 1 cm, 1 cm) + 0.02 rad | stages 1, 5 |
| barrel nominal radii; module ends | 2.85, 5.95, 10.33, 14.50 cm; \|z\| 19.94 (IL1), 20.07 cm (IL2-IL4) at either ladder median radius | crossing |
| disc \|z\|, radius range | 25.65, 32.65, 41.57, 52.97 cm; 3.0-16.5 cm | crossing |
| model-set disc \|z\| | 25.44, 32.34, 41.25, 52.63 cm (training mean) | model sets |
| ladder split radii | 3.1, 6.25, 10.6, 14.75 cm | ladder bit |
| ladder median radii | IL1 2.778 / 3.303, IL2 5.913 / 6.419, IL3 10.232 / 10.750, IL4 14.423 / 14.931 cm | model sets; barrel crossing |
| coefficient-set binning | |η| 0.1 (26); pT < 3, 3-5, 5-10, ≥ 10 GeV; 8-bit pattern; 4-bit ladder code; 3-bit z0 class on patterns with a disc | stages 3, 7 |
| z0 class boundaries (z0 × sign(η)) | −5.05, −3.00, −1.45, −0.07, 1.30, 2.89, 4.94 cm | stages 1, 3, 7 |
| set from training tracks | ≥ 20 tracks | stages 3, 7 |
| model-set pT values; z0 | 2.4, 3.8, 6.8, 15.0 GeV; the class's median z0 | stages 3, 7 |
| prior | per |η| 0.1, A + B / pT², trimming factor 0.6535 / 0.8487; 1/R re-levelled at pT ≥ 10 GeV | fit |
| scattering | Highland, cumulative log term, × 1.072 (fitted) | fit |
| measurement error | per surface × |η| 0.4 (7) × coordinate; regression without floor, 2 µm guard; pooled if < 100 tracks | fit |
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
| OT-only 98 % window (`windows.json`), inner surfaces | TTbar 1, 2, 3, 5 | own clusters (containment) | window-occupancy study (`doc-archive/track-mvas-unattached-clusters/window_occupancy/README.md`) |
| OT-only 99 % window, outer surfaces (`br_gbl_fixes/cache/windows_new.json`) | TTbar 1, 2, 3, 5, under the crossing rule of section 2 | own clusters (containment) | the matrix agent's window study (`TRAINING_STUDY.md`, "Wider outer windows"); refit in `FIX_PACKAGE.md`, step 6 |
| IL3 and IL4 single scorers (`br_gbl_fixes/cache/wide99new_{IL3,IL4}.ubj`, applied to the nearest 5 and 3) | training files; matched tracks' candidates on the nearest 16 / 4 of the 99 % window | own cluster | the matrix agent's recipe (`owpr.py wtrain`); slot counts `TRAINING_STUDY.md`, "Outer slot counts for the 99 % window" |
| disc pair ranker (`br_gbl_fixes/cache/pairdisc_4x4_new.ubj`) | training files; all candidate pairs of matched disc-pair tracks (620,884 rows) | both members right | the matrix agent's recipe (`owslots.py train_pair`); 4 × 4 by the physicist; threshold by the validation rule (`FIX_PACKAGE.md`, final run) |
| step-1 coefficient table | training files; true own clusters on the outer surfaces of matched tracks | truth − OT | follow-up 2 (broken-line tables); z0 class and model sets `FIX_PACKAGE.md` |
| prior, measurement errors, final coefficient table | training files; true own clusters of matched tracks | truth − OT | follow-up 2; the error and prior fixes `FIT_MODEL_REVIEW.md` and `FIX_PACKAGE.md` |
| narrowed-window table | training files; own clusters against the reported chain's step-1 projection | own clusters (containment) | `TRAINING_STUDY.md`, the two-step method ("Narrowed window") and "The narrowed window" |
| inner ranking forests (`step2_rkmx_out_d3_n50c_g_slots8-4-8-4_*`) | training files; candidates in the narrowed-window slots of matched tracks | own cluster | `TRAINING_STUDY.md`, the two-step method ("Step 2") |
| score threshold 0.1 | validation file (TTbar 8), outward-aware rankers | — | `TRAINING_STUDY.md`, the one-stage ranking method ("Score threshold"; chosen on validation after test numbers had been seen, marked † there) |
| price 50 and outer-check threshold 100 | validation files, grid of prices 25-400 × thresholds 13.8-200 on the fixed chain | — | `FIX_PACKAGE.md`, the retune (picked by the declared rule; adopted by the physicist: displaced d0 over prompt z0 tails) |
| inner slots 8 / 4 / 8 / 4 | own-cluster rates and resolution | — | `TRAINING_STUDY.md`, the two-step results, "Slots [M]" (8 / 4 / 8 / 4 nearest first: the same resolution as 128 / 32 / 32 / 32; used in every later study) |
| 27 combinations (outer top or skip, never both, in the final fit only) | test-file comparison of declared options | — | `COMBINATORICS_PLAN.md`, second addendum; TRAINING_STUDY.md "The outer skip in the final fit only" |
| z0 class form (3 bits, disc patterns only) | validation and test bits scan | — | `FIX_PACKAGE.md`, "The z0 bits" and the final run |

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

All stages run in the Python reference chain `br_gbl_fixes/fixchain.py`, line "final" (2026-11-25). No stage is in
firmware.

| stage | status |
|---|---|
| 1. fetch, OT-only window, slots | **final (2026-11-25):** the 99 % window refit for the outer surfaces, the new crossing rule, keep-nearest 5 / 3 / 4 / 4 (ID3 read width 48), the z0 class formed here. Rebuilt from the clusters (`fixchain.fetch_file`) |
| 2. outer ranking | **final:** single scorers on IL3 and IL4 (`wide99new`, caps 5 and 3); the disc pair ranker on the nearest 4 × 4, threshold 0.3, retrained on the new geometry |
| 3. step-1 fit | **final:** the step-1 table with the z0 class on disc patterns, Δz on discs, the fixed errors and prior |
| 4. outer check | adopted 2026-11-25 (subtraction; equivalent to the explicit refit), threshold **100** after the retune. Arrangement (physicist): nominally direct forms with all three tracks projected and the mux after the projection; the serial subtraction is kept as the DSP-light alternative for one unit on the VU13P demonstrator (section 11) |
| 5. projection, narrowed window, slots | built (candidates rebuilt from the clusters with stage 4's projection), with the new crossing rule; the narrowed-window table unchanged |
| 6. inner ranking | built (the stored forests, trained without the outer check; retraining is open question 5) |
| 7. final fit and choice, 27 combinations by subtraction | adopted 2026-11-25; **final:** z0 class on disc patterns, Δz on discs, price **50**. Layout (physicist): nominally every combination's parameters in parallel; the winner's parameters only, K_R (P_RR)⁻¹ stored, is kept as the DSP-light alternative for the VU13P demonstrator (section 11). The Python reference gives the same numbers for both |
| 8. output | built: today's `tracks_BRGBL` layout, for all 13 role files in the final line (the training files with in-sample tables, for a later MVA retraining) |

**Validation and test of the whole chain [M]** (`FIX_PACKAGE.md`, "Final run results"). The final configuration
against the chain before the fixes (the adopted chain of 2026-11-25 morning), paired, combined TTbar + H→ττ:

| column | validation | test |
|---|---|---|
| b/c-daughter d0 | −0.85 ± 1.24 µm | **−1.59 ± 0.53 µm** |
| prompt z0 core | **−4.81 ± 0.83 µm** | **−4.52 ± 0.60 µm** |
| prompt z0 95 % width | **−172 ± 30 µm** | **−136 ± 18 µm** |
| prompt d0 | **−1.79 ± 0.23 µm** | **−1.76 ± 0.17 µm** |
| displaced d0 | −91 ± 47 µm | **−102 ± 22 µm** |
| prompt 1/R at pT ≥ 10 GeV | **−0.42 ± 0.11** × 1e-5/cm | **−0.40 ± 0.09** × 1e-5/cm |

- Bold: beyond 2 paired errors.
- IL3 is left out at the barrel end (|η| 1.6-2.0, IL3 in the outer pair) on 17 % / 15 % of those tracks, against
  60 % / 55 % before.
- **The cost comparisons:**
  - with 2 bits instead of 3, b/c d0 is +1.5 ± 0.6 on validation, and prompt z0 core +0.7 ± 0.3 and prompt d0
    +0.18 ± 0.09 on test;
  - the 4 × 4 pair ranker costs about +20 µm in the prompt z0 95 % width against the 6 × 4, and saves 5 clocks;
  - the outer slots 5 / 3 against 8 / 4 change nothing.
- The earlier result (the adopted chain against the chain before it) is in `SKIPS_IN_THE_FIT.md`, BUILD results.

## 11. Cost and latency per stage [E]

**Estimates, per unit (2 pipelines), at 360 MHz.**
- Sources: `TRAINING_STUDY.md` "Final resource tables" (stages 1-3, 5, 6 and today's stage 7); `SKIPS_IN_THE_FIT.md`,
  section BUILD (stages 4 and 7 as adopted); `eval/skips_AAAA_OT_BRGBL_cost.json`.
- The final configuration's changes: `FIX_PACKAGE.md`, "Final run results" (latency, memory, resources) and the
  matrix agent's outer-slot costs (`TRAINING_STUDY.md`, "Cost per layout").
- Latency basis for the added clocks: one multiply stage = 3 clocks; one adder level, compare or mux = 1 clock; one
  level of the choice tree = 2 clocks.
- Step 1 has at most 4 coordinates. The final fit is counted at the largest pattern, 8 surfaces = 16 coordinates.
- **"Added end to end"** counts clocks added on the path from the OT track in to the fitted parameters out, against
  today's chain. Stage 4 delays the start of the projection, so every clock it adds is on that path.

| stage | clocks | DSPs | LUTs | UltraRAM |
|---|---|---|---|---|
| 1. projection (8 surfaces), fetch, differences, nearest 8 / 4 (before the fixes) | 29-41 | 160 | 60k | – |
| 1. final: 99 % outer window, keep-nearest 5 / 3 / 4 / 4 with read widths 32 / 16 / 48 / 32, z0 class, crossing at two radii | 30-42 (+1) | 168 | about 80k | – |
| 2. outer ranking, 50 × depth 3 (before the fixes: 24 instances per pipeline) | 20-23 | 0 | 190k | – |
| 2. final: single scorers IL3 5, IL4 3; disc pair ranker 4 × 4 (24 candidates); 32 instances per pipeline | 27-30 (+7) | 96 (pair inputs) + 40 (disc Δz) | 256k | – |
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
- The UltraRAM column is for the sets before the z0 class. With the final class, see "Coefficient memory" below.
- The Python reference chain gives the same numbers for every layout and arrangement. They differ only in hardware.

### End to end, the combinations to choose from

| stage 4 | stage 7 | added clocks | DSPs per unit | VP1802 DSPs (3 units on 4 pipelines) |
|---|---|---|---|---|
| all three tracks projected | parameters in parallel (**nominal**, physicist 2026-11-25) | **+8** (about 22 ns) | 2,768 | 53-59 % |
| direct forms, mux before the projection | parameters in parallel | +13 | 2,608 | 51-57 % |
| all three tracks projected | winner only, K_R (P_RR)⁻¹ stored (the morning's ruling, replaced) | +16 | 2,108 | 44-50 % |
| serial subtraction | winner only, K_R (P_RR)⁻¹ stored (**kept on the side** for the VU13P demonstrator) | +31 | 1,872 | 40-46 % |

### The final configuration, end to end [E]

Per stage against the chain before the adoption (the baseline of this section), with the nominal layout
(`FIX_PACKAGE.md`, "Latency per stage"):

| stage | what changes | added clocks |
|---|---|---|
| 1 | keep-nearest: the deepest network is ID3's nearest 4 of 48 (15 compare levels, against 14 for today's nearest 8 of 32); class, crossing and window values in parallel | +1 |
| 2 | the disc pair ranker: pair inputs (one multiply stage, +3), the same forest depth, a choice over 24 (5 levels against 3, +4); Δz in parallel | +7 |
| 3 | class bits in the address (banked by class) | 0 (read 0-1) |
| 4 | all three tracks projected | +1 |
| 5, 6 | unchanged | 0 |
| 7 | every combination's parameters in parallel; one copy per SLR, banked by class | +7 (read 0-1) |
| **total** (against the chain before the adoption; +8 against the adopted chain) | | **+16** (+16-18 with the reads; about 45-50 ns) |

- **The DSP-light layout:** stage 4 +16 and stage 7 +15, so **+39** end to end. On the VU13P with the split copy
  it is **+41**, plus 0-2 for the reads.
- **The alternatives the physicist did not take:**
  - the 6 × 4 pair ranker, +5 more (+21);
  - an ID3 read width of 32, −1 (with 0.32 % of ID3 crossings overflowing a 48-wide read and about 1.5 % a 32-wide
    one).

### Coefficient memory [E on counted sets]

- **The model:**
  - 111 words of 72 bits per final-table set (442 eighteen-bit numbers at 6 surfaces, with K_R (P_RR)⁻¹ stored);
  - 4,096 sets per UltraRAM deep, so UltraRAM per copy = 111 × depth;
  - the step-1 table in block RAM36 (22 words per set).
- **Four counts of the sets** (corrected 2026-11-27):
  - addressed in validation and test;
  - an incidence estimate of what such files would address;
  - "4,991, disc ones × 8": the 4,991 sets one sample addressed before the z0 class, with the 1,968 disc-pattern sets
    multiplied by the 8 classes (3,023 + 8 × 1,968 = 18,767). It was called "every set" and an upper bound; it is
    neither;
  - **reachable:** every key a track can reach by geometry, the exporter's 38,761. It is the only one of the four
    that describes what a complete board table must hold (5 addressed keys lie outside it). Enumerated for the final
    form only.

| class form | sets: addressed / estimated / 4,991 with disc ones × 8 / **reachable** | UltraRAM per copy | VP1802, one copy per SLR (4 copies), worst SLR with residents | VU13P, copy split over two SLRs, per SLR with residents |
|---|---|---|---|---|
| **3 bits on disc patterns (final)** | 7,543 / 10,194 / 18,767 / **38,761** | 222 / 333 / 555 / **1,110** | 44-46 / 61-64 / 96-99 / **183-186 %** | 40-44 / 58-62 / 92-96 / **179-183 %** |
| 2 bits on disc patterns | 6,241 / 8,181 / 10,895 / not enumerated | 222 / 222 / 333 | 44-46 / 44-46 / 61-64 % | 40-44 / 40-44 / 58-62 % |
| 2 bits on every set | 9,799 / 13,992 / 19,964 / not enumerated | 333 / 444 / 555 | 61-64 / 79-81 / 96-99 % | 58-62 / 75-79 / 92-96 % |
| before the fixes | 4,984 | 222 | 44-46 % | 75-79 % (whole copy) |

- **The reachable column** [E on the measured count]: 38,761 sets = 10 depth units of 4,096, so 111 × 10 = 1,110
  UltraRAM per copy; with the residents, (1,110 + 57-74) / 637 on the VP1802 and (555 + 18-30) / 320 per SLR for the
  VU13P's split copy. **Neither placement fits**; the budget of 555 per copy was drawn on the 18,767.
- The options (a fixed-depth table with an address map, a coarser key, a parametrization, or no table) and the
  word's set-number field are open: `COEFFICIENT_TABLES.md`, "Open decisions"; `COEFFICIENT_SET_DESIGN_REVIEW.md`.

- **Residents per SLR:** the raw cluster buffer and the store.
  - VP1802: 57-74 UltraRAM per SLR, from 3 units over 4 SLRs.
  - VU13P: 18-30, from one unit over 3-4 SLRs.
- **The VP1802 (one copy per SLR, the physicist's choice):** no SLR crossing. The read gains 0-1 clock if banked by
  class.
- **The VU13P demonstrator (the copy split by width over two SLRs):**
  - each pipeline reads 3,996 bits per clock from the other SLR;
  - about +2 clocks on stage 7 (address over, data back), since the set address is complete only after the inner
    choice.
- **Block RAM** can add at most one depth unit (4,096 sets, 888 block RAM36) per VP1802 SLR, at the lower
  preprocessing estimate.

### Resources of the final configuration [E]

- **VP1802 nominal, 3 units on 4 pipelines** (percentages of one VP1802 holding 3 units):
  - DSPs about 55-61 %: the nominal layout's 53-59 %, plus 72 per pipeline (48 pair inputs, 20 disc Δz,
    4 crossing);
  - LUTs about 54-67 % against the 70 % guide: the matrix agent's 53-66 % for this outer layout with the adopted fit
    layout, plus about 40k for the wider keep-nearest networks;
  - UltraRAM per SLR as in the memory table.
- **VU13P demonstrator, one unit, DSP-light layout plus the split copy** (percentages of one VU13P holding one unit):
  - DSPs about 29-31 %: the DSP-light 28-30 % below, plus 144 per unit;
  - LUTs about 50-58 %: 45-53 %, plus 64k for the outer forests (24 → 32 instances per pipeline) and about 20k for
    keep-nearest;
  - UltraRAM per SLR 40-44 / 58-62 / 92-96 % on the three bases;
  - latency +41 (+41-43 with the reads).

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
| outer slots 8 / 4 / 8 / 4 before the fixes (stored tables 64 / 32 / 16 / 4 / 64 / 32 / 16 / 8); the final's 5 / 3 and the pair's 4 × 4 in `fixchain.OCAP_FINAL`, `PAIR_KINDS` | `rank.py`: `resel` (160-180, caps applied as score −1 beyond the cap); `run_rankscan.sh` (18); WDMac `logs/rankscan.log` line 513 (`resel --name rkmx_out_d3_n50 --caps 64,32,8,4,64,32,8,4 --out rkmx_out_d3_n50c`); `drb.SLOTS` (29) |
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
| pick: lowest χ² + price × skips (price 50 in the final, `fixchain.final_fit_all`), ties to the earlier | `combi.py`: `pick_keys` (720-738); `fu3.py`: `choose` (136-148) |
| fit model, prior, measurement error, material | `fu2.py`: docstring (1-26), `Material` (79), `fit_prior` (175), `prior` (200), `Model.fit_noise` (261-285), `Model._estimate` (297-340) |
| set binning, mirror | `fu2b.py`: `PT4` (23), `Table.keys`, `Table.flips` (34-43); `fu2c.py`: `SPLIT_R` (19), `with_code` (49-58) |
| model-computed sets, the 20-track rule | `fu3.py`: `PT_REP`, `DISC_Z` (31-32), `FullTable.make` (43-68), `FullTable.__call__` (70-97) |
| removal by subtraction, removal χ² | `br_gbl_skips/skips.py`: `Rec.removals` (114-125), `closed_forms` (475) |
| outer check as evaluated | `br_gbl_skips/skips.py`: `projection_choice` (827-840), `remedy_fits` (843), `base` (step-1 removal χ² `stat2`) |
| 27-combination enumeration | `combi.py`: `FS_OUT` (618) with outer `00`, `02`, `20` and `FS_IN`; `skips.py`: `OPTS["fs27"]` |
| set counts (915, 367), ladder medians, measurement errors | the tables pickle `eval/cmb_AAAA_OT_BRGBL_tables.pkl`, read 2026-11-25 (`br_gbl_skips/logs/algorithm_counts.log`) |
| track-MVA inputs | `track_mva_shared_network/brgbl_inputs.py`: `features` (61-131) |
| costs | `br_gbl_skips/cost_skips.py`: `cost` (43) |
| **the Python reference chain before the fixes (all stages as adopted)** | `br_gbl_skips/adopted_chain.py`: `build` (step-1 and final tables), `outer_top` (stage 2's kept clusters), `stage4` (the outer check by subtraction, the −1 rule, the explicit refit for the open check), `recand` (stage 5), `inner_choices` (stage 6), `Combinations` and `final_fit` (stage 7: 4 base fits, 27 combinations, price, ties, the winner's parameters), `outputs` (stage 8, today's `tracks_BRGBL` keys) |
| **the CMSSW port's reference** (2026-11-26) | `fixchain.py`: `LINES["port"]`, `READ_FINAL`, `fetch_file(read=...)`, the cluster-table indices (`cidx`, `oC`), `run_file(keep=...)`; `adopted_chain.py`: `PHI_SORT`, the cluster-table index through stages 5-8; `br_gbl_port/` (exporter, per-stage dump, comparison, conifer JSON writer) |
| **the final Python reference chain** (it imports `adopted_chain.py` and switches the fixes on per line) | `br_gbl_fixes/fixchain.py`: `LINES["final"]` (the configuration); `crossing` (section 2's rule); `fetch_file` (stage 1 from the clusters, the 99 % outer window, the single scorers with caps 5 / 3, the disc pair ranker's choice); `pair_choice` (stage 2, discs); `ZClass` and `with_code` (the z0 class and the address code); `ZFull.make` and `ZCov` (model-computed sets at the class's z0 and the disc's mean z); `pred_dz`, `to_dz` and `flips_dz` (disc Δz and its mirror); `prior_fixed` (the 1/R re-levelling); `build` (the error regression, cumulative scattering, prior factor; run in its own process); `final_fit_all` (stage 7 with all 27 combinations kept for the retune); `run_file` (stages 3-8 per file) |
| disc pair ranker's rows, labels, inputs | `br_gbl_fixes/fixpair.py` (copied from `direct_regression_bdt/owpr.py` and `owslots.py`); training and threshold `fixchain.trainpair` |
| the window refit | `fixchain.pairs99` (today's procedure under the new crossing rule; `--check-old` reproduces `windows.json`) |
| evaluation and memory | `br_gbl_fixes/fixeval.py` (columns, paired errors, the retune), `evalbatch.py`, `fixmem.py` (the three memory bases) |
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
   - At |η| 1.6-2.0, with IL3 in the outer pair, the chain before the fixes left IL3 out on 60 % (validation) and
     55 % (test) of those tracks. Most of the left-out clusters were the track's own.
   - **The z0 class resolves most of it [M]:** 30 % at 2 bits, 17 % / 15 % with the final 3-bit class
     (`FIX_PACKAGE.md`). The coefficient sets' z0 was the main cause.
   - **Still open:**
     - the remaining 15-17 %, of which 74-81 % are own clusters;
     - removing the measurement-error floors raised the share at 2 bits (24 → 35 %). The error model of the long
       barrel-end clusters has not been looked at.
2. **Fetch size of the inner search.** The code searches every SmartPixels cluster of the surface in the narrowed
   window. Whether a hardware fetch of the narrowed window (or of the OT-only window, capped at 64 / 32 / 64 / 32)
   always contains all of them has not been counted.
3. **Seconds on another ladder:** on 7.2 % of test tracks a second sits on the other ladder of a barrel surface, so
   the four base fits do not share one coefficient set. Either fetch the second set, or use the top's set for both;
   neither has been measured.
4. **The complete-table count** (corrected 2026-11-27).
   - The hardware table must hold every key a track can address. The studies counted the sets addressed in
     validation and test (7,543 for the final).
   - An incidence estimate gives 10,194; it estimates what such files would address, not the table. The 18,767 is
     a sample count times 8, not an upper bound.
   - **The count of what a track can reach is the exporter's 38,761** (`CMSSW_PORT_PLAN.md` 2b). It is a sampled
     enumeration: 5 keys addressed on the role files lie outside it. The only strict ceiling of today's key is the
     539,968 combinations.
   - At 38,761 a copy needs about 1,110 UltraRAM against the 555 budgeted (section 11) [E].
   - **Open:** how the board table holds the keys (every reachable key, a fixed depth with an address map filled
     offline, a coarser key or a parametrization) and the width or removal of the word's set number.
     `COEFFICIENT_TABLES.md` lists the options with their evidence.
5. **The inner forests with the outer check:** they were trained without it. Whether retraining on the checked
   projection helps has not been tested.
6. **Why a track leaves several own clusters on one surface** (44 % of ID3 crossings, 35 % of ID4, 3-4 % of IL3 and
   IL4).
   - Module overlaps are consistent with the code's description of four disc sub-planes and two barrel ladder radii.
   - Split clusters within one module are another possibility.
   - Not checked.
   - Related: whether to use both (two measurements on one surface) or a disc sub-plane bit. Neither is in the
     algorithm.
7. **Own clusters beyond the kept nearest on the outer surfaces** (the 99 % window, matched validation crossings;
   `FIX_PACKAGE.md`, slot curve) [M]:
   - IL3's nearest 5 lose the own cluster on 0.08 % of crossings, and IL4's nearest 3 on 0.03 %;
   - the pair ranker's nearest 4 lose it on 1.23 % of ID3 crossings and 0.55 % of ID4 crossings.
   - The inner surfaces' overflow (IL1 49 % of crossings beyond the 8 slots) is not re-checked.
8. **The SLR boundary's line count** for the VU13P demonstrator's split copy.
   - Each pipeline reads 3,996 bits per clock across the boundary, at an estimated +2 clocks.
   - The per-boundary count of long lines on the VU13P (and the VP1802, if a split is ever needed there) has not
     been checked against it.

Closed on 2026-11-25:
- **by the build:**
  - the open check: the subtraction is equivalent to the explicit step-1 refit;
  - the −1 rule for the step-1 χ² input, now a stated rule in stage 4;
  - the validation numbers of the full adopted chain.
- **by the physicist's decisions and the fix package** (`FIX_PACKAGE.md`):
  - **the OT covariance in the fit:** 0 bits.
    - Measured in `OT_COVARIANCE_BITS.md`: the per-track ceiling moves none of the five decision columns.
    - Its one real effect, prompt 1/R at pT ≥ 10 GeV, was a defect of the binned prior. The 1/R re-levelling now in
      the prior repairs it.
    - The rankers and track MVAs still use the covariance.
  - **K_R (P_RR)⁻¹ is stored** (the nominal layout).
  - **The measurement-error floors** (the old open question 1's second half): removed; the errors come from the
    reviewer's regression.
  - **The review's defects 1-7:** fixed. The z0 class is 3 bits on disc patterns, and the price and outer-check
    threshold are retuned to 50 and 100.
  - **The outer layout:**
    - the 99 % window;
    - IL3 5 and IL4 3;
    - the disc pair ranker on the nearest 4 × 4;
    - ID3 read width 48.
  - **The memory placement:** one copy per SLR on the VP1802; the split copy for the VU13P demonstrator.

## Appendix D. Not covered yet (added by the coordinator, 2026-11-25)

- **Fixed-point formats** of every internal quantity (differences, forest inputs, z, P, the removal products, the
  costs). They come with the HLS emulation; today's numbers are float (notruncfloat) except the quantized inputs of
  section 9.
- **Board layout:** pipelines per unit, units per board, time slices and stream interleaving are in
  `TRAINING_STUDY.md`, "Final resource tables", and `doc-archive/fpga-build-scoping/SCOPING.md`, not here.
- **Event handling:** how the cluster store is filled and addressed per event (UltraRAM, raw form before sorting) is
  in `CLUSTER_PREPROCESSING.md`.
