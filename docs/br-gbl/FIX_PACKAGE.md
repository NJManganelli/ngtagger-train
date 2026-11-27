# The fit review's fix package in the adopted chain, with the z0 class at 0, 2, 3 and 4 bits (plan, then results)

> **Correction 2026-11-27 (coordinator):** the 18,767 sets used here are not a bound. It is 3,023 barrel-only sets plus 8 × 1,968 disc sets counted on a sample. The geometrically reachable count is 38,761 (combinatorial ceiling 539,968). See `COEFFICIENT_TABLES.md`; a complete board-table design is being planned.


Detector scenario AAAA; input tracks `_OT`, output tracks `_BRGBL`.

Plan written 2026-11-25 from 17:12 CST, **before any number of this study** (clock read with `date`). The results
are appended below the plan; the plan is not edited after the first number except by dated addenda.

**Read before writing:**
- `FIT_MODEL_REVIEW.md`: the defects and their measured sizes;
- `OT_COVARIANCE_BITS.md`: the code-in-the-address lessons, `table3.py`;
- the current `ALGORITHM.md`;
- the reviewer's `r10_errors.py` (the error regression and the cumulative Highland term).

No number of this study had been computed.

## The rulings

The physicist (2026-11-25):
- "The fix package is accepted, but extend the z0 bits to a few more in at least one parallel case, as long as it's
  reasonable in terms of memory usage in the FPGA (i.e. don't exceed local BRAM where the LUT logic would live...
  this may be hard to do without exact tooling, so just use reasonable estimates to guess if 2bits is already maxing
  things out or we could do 3, 4 bits and if the gains asymptotically peter off)".
- "We need to take extreme care in adding additional latency, we are near the threshold." Every fix below states its
  clock effect.
- **Layout:**
  - nominal: direct forms, all three tracks projected, the mux after the projection, plus every combination's
    parameters in parallel (+8 clocks);
  - kept on the side: serial subtraction plus winner only with K_R (P_RR)⁻¹ stored (+31 clocks).
  - Both store K_R (P_RR)⁻¹, so the table memory is the same for both.
  - The Python chain gives the same numbers for both.

## What is built

A new chain module, `scratch_local/br_gbl_fixes/fixchain.py`. It is the adopted chain (`br_gbl_skips/adopted_chain.py`)
with every fix switchable.

**It reads the nano itself for stage 1.** The stored candidate tables were built with today's crossing rule, and fix 2
changes that rule. So stage 1 is recomputed from the clusters:
- the OT-only 98 % window, the 68 %-width distance and the stored slot counts, exactly as `build_cand.py` and
  `build_table.py` do;
- then the stored outer forests (`rkmx_out_d3_n50`) with the caps 8 / 4 / 8 / 4, as `rank.py resel` does.

The training files' true own clusters, which feed the coefficient tables and the error fits, come from the same code.
Both are cached per crossing rule on the internal disk.

**Check (declared).** The module with no fix switched on must reproduce today's adopted chain, run as the first line
below:
- the stored outer selection;
- step 1;
- the 915 final and 367 step-1 training sets;
- the fitted parameters on the validation files.

### The fixes, as switches

**1. The z0 class in the coefficient-set address.**
- **The class variable:** w = z0 × sign(η) of the OT track, in the mirror frame the tables already use. The OT z0
  arrives in the track word at stage 1, so the class is formed by comparators in parallel with today's address.
  **0 clocks.**
- **Class boundaries (declared):** equal-population quantiles of w over the matched training tracks:
  - 2 bits: the quartiles;
  - 3 bits: the octiles;
  - 4 bits: the sixteenths.
- **Tables that get it:** the step-1 table and the final-fit table. **The narrowed-window table does not:** window
  sizes are out of scope.
- **Model-computed sets** are built at each class's z0 instead of z0 = d0 = 0. The class's z0 is the median of w of
  its training tracks.
  - Barrel clusters sit at the ladder median radius, at that z0.
  - Disc clusters sit at the disc's mean |z| over the training own clusters, not on the third sub-plane. That fixes
    defect 6.
  - The disc radius is computed at that z0.
- **The rule for a sparse (bin, class) key** (fewer than 20 training tracks), both reported in the bits scan:
  - **model** (nominal): the model-computed set above;
  - **copy:** the key gets the 0-bit training set of its bin when that has 20 tracks, else the model-computed set.
- **Memory:** the address gains b bits, and the sets grow by a factor below 2^b (counted).
- **Read latency:** 0-1 clock if the deeper memory is banked [E].

**2. Crossing rules at the real sensor edges.**
- **Barrel:** crossed if |z| of the OT (or projection) helix is below the layer's module end at either ladder radius
  (the training medians, `fu2c.SPLIT_R` groups). The module ends are 19.94 cm (IL1) and 20.07 cm (IL2-IL4).
  - The window search keeps its reference radius (the nominal one) and the differences at each cluster's own radius,
    as today.
- **Discs:** crossed if the helix radius at the nominal disc z is within 3.0-16.5 cm (today 3.0-16.0).
- **Unchanged:** a crossing also needs the window to be defined at that |η| and pT.
- **It applies everywhere a crossing is decided:**
  - stage 1 (the OT-only fetch, the outer slots, the next-surface inputs, the window counts);
  - stage 5 (the inner crossing with the projection track);
  - the crossed flags in the output;
  - the training tracks' true clusters for the tables.
- **What is retrained (declared): nothing.**
  - The forests' inputs are defined per candidate and do not change form. The 16-16.5 cm band only adds candidates of
    the same kind.
  - The tables are rebuilt for every line anyway, from the new crossing's true clusters.
  - The windows stay (out of scope).
  - Reported: the number of crossings added and removed, and how many of the band's crossings lack a window.
- **Clock effect:** **0 clocks.** One multiply-add per barrel surface (z at the other ladder radius) runs in parallel
  with today's crossing test, and the disc bound is a constant.

**3. The disc difference taken as Δz at the cluster's radius** instead of Δr at its z, in the fits (step 1 and
final). v′ = z_cluster − z_helix(r_cluster), the barrel's form.
- The model's derivatives use the barrel form for discs, and the measurement errors are re-fitted with this
  coordinate (fix 4's regression, or today's extraction when fix 4 is off).
- **The windows and the rankers keep Δr:** their tables and training use it, and they are out of scope.
- **Clock effect: 0 clocks.** z_helix at the cluster's radius is one multiply-add, in parallel with today's
  differences. The projection's 1/tan λ stays, because the windows still use Δr, so the division it would save is
  not saved.

**4. Measurement and prior fixes** (table contents only, **0 clocks**):
- **Measurement errors without the floors:** the reviewer's regression (`r10_errors.regress`, with the scattering
  scale held fixed). It keeps the regression's own 2 µm guard.
- **Scattering +7 %:**
  - Highland's log term on the material crossed so far (`r10_errors.CumMaterial`);
  - the scattering variance scaled by the global factor fitted under that term (the reviewer's 1.07, refitted here
    on the training files with this line's coordinates).
- **The prior's trimming factor 0.8487:** prior variance × 0.6535 / 0.8487.
- **The 1/R prior re-levelled at pT ≥ 10 GeV only:** for tracks of pT ≥ 10 GeV, the 1/R prior σ is multiplied by
  the covariance study's base-scale ratio for its (|η|, pT) group (`OT_COVARIANCE_BITS.md`, `calib.pkl`, read only).
  The other four parameters and the lower pT bins are unchanged.

**5. The price and the outer-check threshold retuned on validation** (constants, **0 clocks**).
- **Grid:**
  - price 25, 50, 100, 200, 400;
  - threshold 13.8, 25, 50, 100, 200.
- **Base:** the configuration of line "fixes 1-4" (2 bits).
- **Rule (declared):**
  - a point is admissible if none of the five decision columns is worse than "fixes 1-4" by more than 2 paired errors
    on combined validation;
  - the pick is the admissible point with the smallest mean, over the five columns, of (point / "fixes 1-4");
  - if no point improves the mean, the old values (100, 25) stay.
- Test is computed once, at the pick.

### Lines (validation primary, test for reporting)

| line | what it is |
|---|---|
| rebuild | no fix (the check above); must equal today's adopted chain |
| fix 1 | z0 class at 2 bits, model rule, model sets at the class z0, disc model sets at the mean sub-plane z |
| fixes 1-2 | + crossing rules |
| fixes 1-3 | + disc Δz |
| fixes 1-4 | + errors without floors, scattering +7 %, prior 0.8487, 1/R prior at pT ≥ 10 GeV |
| **fixes 1-5 (nominal)** | + the retuned price and threshold; z0 at 2 bits, model rule |
| bits: 0 | the nominal configuration with one z0 class (its model sets at the class's median z0, disc sets at the mean sub-plane z) |
| bits: 3, 4 | the nominal configuration at 3 and 4 bits, model rule |
| bits: 2, 3, 4, copy rule | the same with the copy rule for sparse keys |

**Increments:** each line in the order of the table against the line above it, paired. The bits scan is against
"bits: 0" and step by step (2 → 3, 3 → 4).

**The optional restriction** of the class to geometry-dependent patterns (with a disc or at a barrel end) is **not
built.** Its memory effect is estimated from the counted sets: the class applied only to keys whose pattern contains a
disc.

### Metrics

- **The five decision columns:** b/c-daughter d0, prompt z0 core, prompt z0 95 % width, prompt d0, displaced d0. Also
  displaced-not-b/c d0.
- **The IL3 barrel-end skip rate:** among matched tracks at |η| 1.6-2.0 with IL3 in the outer pair, the share whose
  kept fit leaves IL3 out, its own share, and the count of such tracks (fix 2 changes the count).
- **Prompt 1/R core at pT ≥ 10 GeV.**
- Errors from 200 event-bootstrap draws (seed 7), paired between lines. The lines share the same tracks.

**Readings (declared):**
- **The gains peter off** at b bits if the step b → b + 1 is within 1 paired error on all five decision columns on
  combined validation (2 → 3, then 3 → 4).
- **A fix "buys" something** if its increment is beyond 2 paired errors on a decision column on validation. Test is
  reported beside.

### Memory against local BRAM and UltraRAM [E]

**Counted per line:** the sets the base fits address (final table) and the step-1 sets addressed, in validation and
test.

**Words per set:**
- 18-bit numbers, 72-bit words, 4,096 sets per UltraRAM deep;
- the base set has K, and P symmetric;
- plus (P_RR)⁻¹ and K_R (P_RR)⁻¹ for the 11 removal sets, at the largest pattern addressed;
- UltraRAM = words per set × ⌈sets / 4,096⌉ per pair of pipelines (dual port);
- the step-1 sets add K₁, P₁ and the outer check's direct-form constants (56 numbers).

**Per-SLR budget, from the coordinator:**
- **VP1802:** 637 UltraRAM and 1,235 block RAM36 per SLR, with 3 units on 4 pipelines over 4 SLRs.
- **VU13P:** 320 UltraRAM and 672 block RAM36 per SLR, with one unit over 3-4 SLRs.
- **Other residents subtracted:** raw cluster buffer 45-60 UltraRAM per unit (VP1802) or 39-52 (VU13P); store 31-38
  UltraRAM per unit; preprocessing tables 160-830 block RAM per unit.
- **Assumption (declared):** each pair of pipelines keeps its coefficient memory in its own SLR, the "local" memory
  where its fit logic lives. A block RAM36 counts as 1/8 of an UltraRAM in capacity.

**Answered per bit count:** whether it fits the SLR beside the other residents. **2 bits counts as "exhausting"** the
local memory if 3 bits no longer fits.

### Desk-only side item (no runs)

The keep-nearest stage's latency for the 99 % outer window: the nearest 16 among up to 34 clusters on ID3, slots
8 / 4 / 16 / 8, against today's. It uses the sorting-network depths of `HARDWARE_ESTIMATE.md` 5.4.

### Outputs

- **Format:** per line, the validation and test files in today's `tracks_BRGBL` format under
  `scratch_local/br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_<line>/`. The nominal line also gets all 13 role files,
  for a later MVA retraining.
- **Side files:** for the retune, the 27 combinations' χ² and estimates on validation.
- **Caches:** the stage-1 fetch per crossing rule.
- **Estimated size:** about 40 MB per line and about 120 MB for the caches, about 0.8 GB in total. I ask the
  coordinator before passing 1.5 GB.
- **Nothing is deleted,** including replaced intermediates.

### What is material, what is minor

- **Material** (a ruling first): any retraining; a window change; a test number in a choice; changing the class
  boundaries, the grids or the readings after a number is seen.
- **Minor** (documented):
  - job splitting;
  - the 2 µm guard of the regression;
  - tolerances of the rebuild check;
  - extra report lines;
  - the memory model's details.

### Rules

- Lane `lane_run.sh`: one heavy job at a time, ≤ 3 threads, < 1.4 GB per job.
- Disk: internal stop at 12 GB free, WDMac floor 5 GB.
- Truth only for labels and evaluation. TTbar 4, 6 and H→ττ 7, 8 are never read.
- No git. I do not edit `ALGORITHM.md`.

## Addendum, 2026-11-25 17:20 CST (before any number): the 99 % outer window and the disc pair ranker

The physicist adopted the 99 % outer window and approved the disc pair ranker to follow the fixes: "Agreed to
re-validate things after fixes are in to ensure latency and gains still hold up." Both become the last cumulative
steps, after the retune.

**6. The 99 % OT-only window on IL3, IL4, ID3 and ID4.**
- **Window values:** refit by today's procedure (the window-occupancy fit, as the matrix agent reproduces it in
  `owpr.py windows`, copied, not touched) under the new crossing rules. The own pairs are TTbar 1, 2, 3, 5, and the
  16-16.5 cm disc band gets window values. The inner surfaces keep the 98 % window.
- **Slots: 8 / 4 / 16 / 8** on IL3, IL4, ID3, ID4 until the matrix agent's per-region sizing arrives. Then the counts
  it hands over replace these, as an addendum before any number of them.
- **Outer forests retrained** with the matrix agent's recipe (`owpr.py wtrain`, copied):
  - 50 trees × depth 3, today's inputs, the window count on the new window;
  - training rows on the 16 / 4 / 16 / 8 nearest, the training files;
  - on the refit window and the new crossing.
- **Everything else** as the nominal line. The tables are rebuilt from the new fetch's true clusters.
- **Clock effect:** the keep-nearest stage (the desk estimate); ID3's 16 slots add 8 forest instances per pipeline
  (LUTs, 0 clocks); the choice over 16 on ID3 adds 1 comparator level.

**7. The disc pair ranker on ID3 + ID4,** with single scorers kept on IL3 and IL4, as its own line.
- **Inputs:** the matrix agent's counts, forests and threshold.
- **Retrained** with its recipe (`owpr.py ptrain`, copied) under the fixed crossing rules and the refit window, since
  the band changes its candidates at |η| 1.6-2.0. The threshold is chosen by its declared validation rule.
- **Clock effect:** the matrix agent's estimate (+2-4 clocks), re-stated.
- If the handover has not arrived when lines 1-6 are done, this line is reported as pending.

**Re-validation:** the cumulative table and the summed clock effects cover all seven steps.

## Addendum, 2026-11-25 17:33 CST (before any number): the class on disc patterns only, and two memory placements

**The z0 class only where it changes the geometry** becomes three measured lines instead of an estimate. The reason
is the coordinator's memory arithmetic: 2 bits on every set may nearly fill an SLR, and 3-4 bits would then need the
class restricted.
- **Lines:** bits 2, 3 and 4 with the class applied only to the sets whose surface pattern contains a disc cluster.
  Barrel-only patterns keep one set per bin.
- **Model-computed sets:** a barrel-only pattern's set is made at the median z0 of all training tracks.
- **Address:** the class field is 0 for no class and class + 1 otherwise. This only renumbers the full lines' sets;
  their contents and results do not change.
- **Clock effect: 0.** The pattern is part of today's address already, so "has a disc" is one OR of four bits.
- **Rules:** the same readings, and the peter-off rule applies to these lines as well.

**Memory, two placements** (both devices, per SLR, for every bit line):
1. **One copy per pair of pipelines,** dual-port, as today's tables. On the VP1802, 3 units on 4 pipelines span 4
   SLRs, so a pair straddles an SLR boundary and one pipeline reads the coefficient word across it. I give that
   word's width in bits per clock.
2. **One copy per SLR,** local to the pipeline that reads it: 4 copies on the VP1802, 3-4 on the VU13P for one unit.

**Per-SLR budget:**
- the coordinator's figures (UltraRAM and block RAM per SLR);
- minus the cluster buffer and store per SLR: on the VP1802, 3 units over 4 SLRs, 57-74 UltraRAM; on the VU13P,
  one unit over 3-4 SLRs, 18-30;
- minus the preprocessing block RAM, spread the same way;
- spare block RAM counted at 8 block RAM36 per UltraRAM of capacity.

## Addendum, 2026-11-25 18:45 CST (before any number of steps 6 and 7)

The matrix agent's slot sizing is now in `TRAINING_STUDY.md` ("Outer slot counts for the 99 % window, with and
without the disc pair ranker", its table "For the build agent"):
- the rule's counts IL3 5, IL4 3, ID3 16, ID4 9;
- the disc pair ranker at nearest 6 × 4 (34 candidates, threshold 0.3), or 4 × 4.

The physicist has not chosen among them yet. So:
- **Step 6 stays at 8 / 4 / 16 / 8**, as the coordinator's message planned and as declared.
  - The rule's counts rank equally (the matrix agent: 93.49 against 93.54 %). They save 3 instances per pipeline,
    which is LUTs and no clocks.
  - The matrix agent sized them on today's crossing rule, so I re-read the slot curve on the refit window under the
    new rule and report it beside step 6. That is validation only, with nothing chosen from it.
- **Step 7 uses the rule's pick, nearest 6 × 4,** retrained under the new rule on the refit window.
  - Its threshold is picked by the matrix agent's rule: the best right-pair share on validation disc-pair tracks over
    0.1-0.5.
  - **IL3 and IL4 keep step 6's single scorers at 8 / 4,** so that the increment isolates the disc pair ranker. The
    matrix agent's layout pairs it with IL3 5 and IL4 3; that saving is again LUTs only.
  - The chain takes the pair's members only if its score reaches the threshold, and then neither disc keeps a second
    choice. That is how the matrix agent built its selections for the chain (`owslots.py layoutsel`).
- **Clock effects, with one basis** (`ALGORITHM.md`: a compare or mux level is 1 clock, a choice-tree level 2 clocks,
  a multiply stage 3 clocks). I give the matrix agent's own figures beside mine where it used a different basis.

**Two corrections made before this addendum, both found from numbers. They are deviations.**
- **The disc mirror under fix 3.**
  - Fix 3 makes the disc difference a z-type coordinate, so for η < 0 it changes sign like the barrel's.
  - The tables' mirror (`fu2b.Table.flips`) flipped it on barrel surfaces only. The first fixes 1-3 line was
    therefore far worse on validation: prompt z0 95 % width +8,518 ± 193 µm.
  - It is corrected (`flips_dz`). The affected runs (fixes 1-3, fixes 1-4 and the four threshold runs) and the first
    retune pick are moved, not deleted, to `scratch_local/br_gbl_fixes/superseded_flip/`.
- **The build runs in its own process.**
  - The allocator kept the training data's memory after the build. The first fixes 1-4 run was stopped by the
    1.35 GB guard on its fourth file.
  - A test on TTbar 10 gives every output equal to the in-process build.

# Results (2026-11-25, 17:30-20:15 CST)

## Answer first

1. **The fix package works. The z0 class carries most of it.** Validation increments, each against the line before
   (test beside); µm, prompt 1/R in 10⁻⁵ cm⁻¹:
   - **z0 class, 2 bits, with the disc-z model sets:**
     - prompt z0 core −2.5 ± 0.6 (test −1.9 ± 0.5), its 95 % width −81 ± 20 (−82 ± 12), prompt d0 −1.27 ± 0.20
       (−1.34 ± 0.14);
     - IL3 left out at the barrel end (|η| 1.6-2.0) on 30 % of the tracks instead of 60 % (test 19 % instead of 55 %).
   - **Crossing rules:** prompt z0 core −0.50 ± 0.24 on validation, nothing on test. It is a geometry correction: per
     TTbar file, about 190-260 disc crossings are added per disc and 15-130 barrel crossings removed per layer.
   - **Disc Δz:** prompt z0 core −0.95 ± 0.52 and 95 % −28 ± 16 on validation (1.8 errors, so it "buys" nothing by
     the declared reading). Test repeats it beyond 2 errors (−0.96 ± 0.36, −28 ± 9).
   - **Errors and prior:** prompt 1/R at pT ≥ 10 GeV −0.42 ± 0.08 on both (1.90 → 1.48; the OT track alone has 1.44).
     The five decision columns stay within 1 paired error on validation.
   - **Retune:** the declared rule picks price 50 and threshold 100 by a mean-ratio margin of 0.02 %, which is nil. On
     test the pick trades prompt z0 (core +0.31 ± 0.15, 95 % +28 ± 12) for displaced d0 (−40 ± 15). My
     recommendation is to keep price 100 and threshold 25 (choice 2).
2. **The 99 % window and the disc pair ranker keep their gains after the fixes.**
   - **99 % window:** validation prompt z0 core −0.55 ± 0.27 and 95 % −49 ± 19. Test −0.83 ± 0.21, −51 ± 12 and
     prompt d0 −0.21 ± 0.07, against the matrix agent's pre-fix −1.2 ± 0.3, −48 ± 15 and −0.2 ± 0.1.
   - **Disc pair ranker, 6 × 4:**
     - validation 95 % width −48 ± 15; test −28 ± 11 and displaced d0 −38 ± 17;
     - at the ranking level, retrained on the new geometry, the right disc pair on 92.7 ± 0.3 % of validation disc
       tracks against 88.9 ± 0.3 % for the single scorers.
   - **With the class at 3 bits on disc patterns** (the extra line), against today's chain: validation prompt z0
     core −4.82 ± 0.83, 95 % −189 ± 33, prompt d0 −1.91 ± 0.22, b/c d0 −0.96 ± 1.20, displaced d0 −93 ± 47.
     - Test: b/c d0 −1.59 ± 0.53, −4.55 ± 0.61, −158 ± 18, −1.77 ± 0.17, −114 ± 21, all five beyond 2 errors.
     - IL3 is left out at the barrel end on 17 % of those tracks (test 15 %), against 60 % (55 %) today.
   - **All seven steps against today's chain (paired):**
     - validation: prompt z0 core −5.05 ± 0.79, 95 % −179 ± 33, prompt d0 −1.69 ± 0.24, displaced d0 −103 ± 48,
       b/c d0 +0.37 ± 1.00; prompt 1/R at pT ≥ 10 GeV −0.47 ± 0.09;
     - test: −3.77 ± 0.62, −161 ± 18, −1.59 ± 0.16, −109 ± 23, b/c −1.10 ± 0.52; 1/R −0.44 ± 0.09.
     - The five fixes alone give validation −4.13 ± 0.75, −81 ± 24, −1.47 ± 0.23, −44 ± 29 (test −2.99 ± 0.61,
       −82 ± 15, −1.43 ± 0.16, −55 ± 21).
3. **z0 bits: the gains peter off at 3 bits, and 3 bits on disc patterns only is the form to take.**
   - **The declared rule:**
     - 2 → 3 is not within 1 error: b/c d0 −1.42 ± 0.61 on validation;
     - 3 → 4 is within 1 paired error on all five columns, on validation and on test (nominal form; the other two
       forms move nothing beyond 2 errors).
   - **What 3 bits buy beyond 2:**
     - one decision column beyond 2 errors on each set, a different one each: b/c d0 on validation, prompt z0 core
       −0.69 ± 0.29 on test;
     - the clearest effect: IL3 left out at the barrel end drops from 41 to 19 % of those tracks (test 38 → 13 %).
   - **The class on disc patterns only equals the class on every set,** at 2 bits (every column within 1 error on
     validation) and at 3 bits. Its sets: 222-555 UltraRAM per copy at 3 bits, against 444-1,110.
   - **The copy rule is no better than the model sets here,** and it loses part of the 3-bit gain on test. The model
     sets now sit at each class's z0 and the disc's real z, which was the covariance study's problem with them.
4. **Memory: your arithmetic holds.**
   - **2 bits on every set:** 555 UltraRAM per copy, 612-629 of a VP1802 SLR's 637 (96-99 %) with the cluster buffer
     and store.
   - The sets the chain actually addresses at 2 bits need 333 (61-64 %); the estimated complete table needs 444
     (79-81 %).
   - **3 and 4 bits on every set do not fit one whole copy per SLR** on any basis but the sample count. They fit in
     one of two ways:
     - **the class only on the sets with a disc cluster:**
       - 3 bits: 333 UltraRAM per copy on the estimated complete table (61-64 % of an SLR), 555 on every set
         (96-99 %);
       - 4 bits: 444-999;
     - **one copy per pair of pipelines split by width over the pair's two SLRs:** 3 bits on every set 61-64 % of an
       SLR on the estimated complete table.
   - **So 3 bits on disc patterns only,** the form the bits scan recommends, fits one whole copy per VP1802 SLR, at
     about the cost of 2 bits on every set.
   - **VU13P:** today's 222 already fill 75-79 % of an SLR. Every form with a class needs the split over two SLRs:
     - 2 bits on every set: 58-96 %;
     - 2 or 3 bits on disc patterns: 58-62 % on the estimate, 92-96 % on every set at 3 bits.
   - Details and the cross-SLR word under "Memory".
5. **Latency: the fixes add 0 clocks. The two outer steps add clocks.** Basis: `ALGORITHM.md` (compare level 1 clock,
   choice level 2, multiply stage 3).
   - **99 % window at 8 / 4 / 16 / 8: +8.**
     - The keep-nearest stage on ID3 takes the nearest 16 among up to 35 (the 99 % point; 74 at 99.9 %): 20 compare
       levels against today's 14, so +6.
     - The choice over 16 slots is one more level: +2.
     - Capping ID3's read at 32 clusters makes it +3. The 99 % window holds more than 32 clusters on 1.5 % of ID3
       crossings.
   - **Disc pair ranker 6 × 4: +5 more (+13 against today).** At 4 × 4 it costs the same as the 99 % window alone
     (+8).
   - **With the nominal fit layout's +8:** +16 without the pair ranker, +21 with it at 6 × 4, +16 with it at 4 × 4,
     against today's chain.

## Cumulative steps [M]

**Basis:**
- TTbar and H→ττ combined. Core and 95 % widths as in the earlier studies (µm; prompt 1/R in 10⁻⁵ cm⁻¹).
- Each row is the increment against the row before, with its paired event-bootstrap error (200 draws). Bold means
  beyond 2 paired errors.
- "IL3 left out at the barrel end": among matched tracks at |η| 1.6-2.0 with IL3 in the outer pair, the share whose
  kept fit leaves IL3 out. The count of such tracks is in brackets.
- Steps 5-7 run with the retuned price 50 and threshold 100.

**Validation (primary):**

| line (cumulative) | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R, pT ≥ 10 GeV | IL3 left out at the barrel end |
|---|---|---|---|---|---|---|---|
| today's adopted chain, rebuilt (values) | 21.39 ± 1.79 | 91.20 ± 1.47 | 793 ± 45 | 38.04 ± 0.34 | 455 ± 76 | 1.92 ± 0.12 | 60 ± 5 % (96) |
| + 1. z0 class, 2 bits | +0.13 ± 0.80 | **−2.48 ± 0.64** | **−81 ± 20** | **−1.27 ± 0.20** | −35 ± 20 | −0.05 ± 0.07 | 30 ± 5 % (96) |
| + 2. crossing rules | +0.02 ± 0.25 | **−0.50 ± 0.24** | −4 ± 9 | −0.14 ± 0.07 | +3 ± 11 | +0.01 ± 0.03 | 32 ± 5 % (91) |
| + 3. disc Δz | +0.20 ± 0.28 | −0.95 ± 0.52 | −28 ± 16 | +0.04 ± 0.05 | +1 ± 8 | +0.02 ± 0.04 | 24 ± 4 % (91) |
| + 4. errors and prior | +0.05 ± 0.56 | −0.27 ± 0.30 | −0 ± 10 | −0.08 ± 0.14 | +10 ± 15 | **−0.42 ± 0.08** | 35 ± 5 % (91) |
| + 5. retune (price 50, threshold 100) | +0.16 ± 0.47 | +0.07 ± 0.21 | +31 ± 16 | −0.02 ± 0.07 | −24 ± 23 | −0.03 ± 0.02 | 41 ± 5 % (91) |
| + 6. 99 % window, 8 / 4 / 16 / 8 | +0.01 ± 0.25 | **−0.55 ± 0.27** | **−49 ± 19** | −0.10 ± 0.08 | −18 ± 22 | +0.03 ± 0.03 | 41 ± 5 % (92) |
| + 7. disc pair ranker, 6 × 4 | −0.22 ± 0.42 | −0.38 ± 0.23 | **−48 ± 15** | −0.11 ± 0.07 | −42 ± 33 | −0.03 ± 0.04 | 41 ± 5 % (92) |
| all seven (values) | 21.76 ± 1.76 | 86.14 ± 1.25 | 614 ± 27 | 36.35 ± 0.33 | 352 ± 65 | 1.46 ± 0.13 | |

**Test:**

| line (cumulative) | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R, pT ≥ 10 GeV | IL3 left out at the barrel end |
|---|---|---|---|---|---|---|---|
| today's adopted chain, rebuilt (values) | 20.80 ± 0.86 | 89.22 ± 1.15 | 783 ± 28 | 37.37 ± 0.28 | 497 ± 47 | 1.80 ± 0.13 | 55 ± 4 % (192) |
| + 1. z0 class, 2 bits | −0.23 ± 0.42 | **−1.92 ± 0.49** | **−82 ± 12** | **−1.34 ± 0.14** | +8 ± 12 | −0.05 ± 0.06 | 19 ± 3 % (192) |
| + 2. crossing rules | −0.16 ± 0.10 | −0.09 ± 0.17 | −7 ± 6 | −0.03 ± 0.05 | −3 ± 9 | −0.01 ± 0.02 | 23 ± 3 % (189) |
| + 3. disc Δz | +0.11 ± 0.14 | **−0.96 ± 0.36** | **−28 ± 9** | +0.02 ± 0.04 | +3 ± 5 | +0.04 ± 0.04 | 17 ± 3 % (189) |
| + 4. errors and prior | −0.51 ± 0.35 | −0.35 ± 0.25 | +7 ± 7 | −0.13 ± 0.10 | −23 ± 13 | **−0.42 ± 0.08** | 30 ± 3 % (189) |
| + 5. retune (price 50, threshold 100) | −0.09 ± 0.22 | **+0.31 ± 0.15** | **+28 ± 12** | +0.05 ± 0.06 | **−40 ± 15** | −0.00 ± 0.02 | 38 ± 4 % (189) |
| + 6. 99 % window, 8 / 4 / 16 / 8 | −0.15 ± 0.20 | **−0.83 ± 0.21** | **−51 ± 12** | **−0.21 ± 0.07** | −16 ± 16 | +0.00 ± 0.02 | 39 ± 4 % (187) |
| + 7. disc pair ranker, 6 × 4 | −0.07 ± 0.15 | +0.05 ± 0.14 | **−28 ± 11** | +0.05 ± 0.05 | **−38 ± 17** | +0.00 ± 0.01 | 39 ± 4 % (187) |
| all seven (values) | 19.70 ± 0.76 | 85.45 ± 0.97 | 623 ± 20 | 35.78 ± 0.27 | 388 ± 47 | 1.36 ± 0.09 | |

**The extra line** (addendum 20:00): all seven steps with the class at 3 bits on disc patterns only, against all
seven with 2 bits on every set, and against today's chain (paired):

| set | comparison | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R, pT ≥ 10 GeV | IL3 left out at the barrel end |
|---|---|---|---|---|---|---|---|---|
| validation | 3 bits on disc patterns − 2 bits | **−1.33 ± 0.64** | +0.23 ± 0.35 | −10 ± 8 | −0.22 ± 0.13 | +10 ± 12 | +0.02 ± 0.05 | 41 → 17 % |
| | against today's chain | −0.96 ± 1.20 | **−4.82 ± 0.83** | **−189 ± 33** | **−1.91 ± 0.22** | −93 ± 47 | **−0.44 ± 0.10** | 60 → 17 % |
| | values | 20.43 ± 1.71 | 86.37 ± 1.37 | 604 ± 26 | 36.13 ± 0.32 | 362 ± 67 | 1.48 ± 0.14 | |
| test | 3 bits on disc patterns − 2 bits | −0.49 ± 0.30 | **−0.78 ± 0.30** | +2 ± 6 | **−0.18 ± 0.09** | −5 ± 8 | +0.03 ± 0.03 | 39 → 15 % |
| | against today's chain | **−1.59 ± 0.53** | **−4.55 ± 0.61** | **−158 ± 18** | **−1.77 ± 0.17** | **−114 ± 21** | **−0.40 ± 0.09** | 55 → 15 % |
| | values | 19.21 ± 0.66 | 84.67 ± 1.01 | 625 ± 21 | 35.60 ± 0.26 | 383 ± 46 | 1.40 ± 0.10 | |

On test, this line is better than today's chain beyond 2 paired errors in all five decision columns.

**Readings:**
- **The declared rule** (beyond 2 paired errors on a decision column, validation) says these buy something: the z0
  class, the crossing rules (just: 2.1 errors), the 99 % window and the pair ranker.
  - The disc Δz is at 1.8 errors on validation and beyond 2 on test.
  - The errors-and-prior fix moves no decision column. It does what it was for: prompt 1/R at high pT.
- **Displaced-not-b/c d0** (not a decision column):
  - the z0 class −107 ± 50 on validation, +4 ± 24 on test;
  - the pair ranker −47 ± 56 on validation, −155 ± 51 on test.
- **The IL3 barrel end:**
  - The z0 class halves the share of tracks that leave IL3 out. Of the IL3 clusters left out on test, 92 % were the
    track's own in today's chain and 81 % with the class (validation 86 % and 81 %).
  - The errors-and-prior fix brings the share back up (24 → 35 % on validation, 17 → 30 % on test), and the lower price
    of the retune raises it further (41 %). Without the floors, those long barrel-end clusters get small errors, and a
    skip becomes cheaper than their χ².
  - After all seven steps, 89 % of the left-out IL3 clusters are still the track's own. The 3-bit class removes most
    of it (see "The z0 bits"; choice 6).
- **The retune:**
  - The grid's best admissible point is price 50, threshold 100, by a mean ratio of 0.99985 against 1.0000 for today's
    values.
  - It moves prompt z0 95 % by +31 ± 16 and displaced d0 by −24 ± 23 on validation, so it is a trade, not a gain. Test
    shows the same trade beyond 2 errors.
  - Eight points of the grid are admissible: price 50 with thresholds 50-200, and price 100 at every threshold.
  - **The price trades prompt tails against displaced d0:**
    - price 25: prompt z0 95 % +98 to +134 and displaced d0 −53 to −73;
    - price 200-400: displaced d0 +43 to +144, prompt z0 95 % −2 to −18.
  - **The threshold hardly matters at price 100:** every change is within 1.5 paired errors.

## The z0 bits [M]

**Lines:** all five fixes (the retuned price 50 and threshold 100, today's 98 % window), with the class at 0, 2, 3 and
4 bits in three forms:
- model-computed sparse sets on every set (nominal);
- the class only on patterns with a disc cluster;
- the copy rule.

The 2-bit model line is the cumulative "+ 5. retune" line.

**The class on every set, model-computed sparse sets.** Values at 0 bits, then the increment of each step:

| set | z0 bits | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R, pT ≥ 10 GeV | IL3 left out at the barrel end |
|---|---|---|---|---|---|---|---|---|
| validation | 0 (values) | 21.19 | 89.15 | 799 | 38.11 | 433 | 1.58 | 74 % |
| | 0 → 2 | +0.77 ± 0.89 | **−2.08 ± 0.61** | **−88 ± 23** | **−1.54 ± 0.23** | −22 ± 21 | −0.13 ± 0.08 | 41 % |
| | 2 → 3 | **−1.42 ± 0.61** | −0.05 ± 0.35 | −4 ± 10 | −0.18 ± 0.14 | −4 ± 12 | +0.06 ± 0.04 | 19 % |
| | 3 → 4 | +0.45 ± 0.54 | −0.00 ± 0.33 | +1 ± 8 | −0.10 ± 0.12 | +1 ± 13 | −0.00 ± 0.04 | 18 % |
| test | 0 (values) | 20.22 | 88.42 | 783 | 37.43 | 451 | 1.44 | 65 % |
| | 0 → 2 | −0.31 ± 0.38 | **−2.20 ± 0.44** | **−82 ± 15** | **−1.50 ± 0.16** | −9 ± 14 | −0.09 ± 0.05 | 38 % |
| | 2 → 3 | −0.33 ± 0.30 | **−0.69 ± 0.29** | −1 ± 7 | −0.12 ± 0.09 | −1 ± 8 | +0.03 ± 0.03 | 13 % |
| | 3 → 4 | +0.21 ± 0.28 | +0.18 ± 0.23 | −0 ± 5 | −0.08 ± 0.09 | +6 ± 7 | −0.03 ± 0.03 | 12 % |

**The class on disc patterns only** (paired, validation / test):

| comparison | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | IL3 left out |
|---|---|---|---|---|---|---|
| 2 bits: disc patterns − every set | +0.10 ± 0.19 / −0.04 ± 0.16 | −0.09 ± 0.09 / +0.05 ± 0.08 | −2 ± 2 / +0 ± 1 | +0.01 ± 0.03 / +0.00 ± 0.03 | −0 ± 6 / +6 ± 3 | 42 / 38 % |
| 2 → 3, disc patterns | **−1.38 ± 0.63** / −0.43 ± 0.31 | −0.04 ± 0.36 / **−0.82 ± 0.28** | −4 ± 10 / −0 ± 7 | −0.15 ± 0.13 / −0.15 ± 0.09 | −0 ± 11 / −4 ± 9 | 20 / 13 % |
| 3 → 4, disc patterns | +0.63 ± 0.60 / +0.13 ± 0.26 | −0.08 ± 0.33 / +0.17 ± 0.22 | −0 ± 8 / −1 ± 5 | −0.11 ± 0.10 / −0.12 ± 0.09 | −3 ± 13 / +8 ± 6 | 20 / 12 % |

At 3 bits the values equal the class on every set within 0.15 µm in the cores and 2 µm in the 95 % width. Only
displaced d0 differs more (validation 410.8 against 406.7, test 443.9 against 441.1).

**The copy rule:**
- 2 bits, copy − model: every column within 1 error on validation; test prompt z0 95 % +6 ± 4.
- 2 → 3, copy: nothing beyond 2 (validation b/c d0 −0.97 ± 0.56; test prompt z0 core −0.45 ± 0.28, against −0.69
  with model sets).
- 3 → 4, copy: test prompt z0 core +0.45 ± 0.23, and the 95 % width drifts up (validation +8 ± 8).

**Readings:**
- **The gains peter off at 3 bits** by the declared rule.
  - In the nominal form, 3 → 4 is within 1 paired error on all five columns on both sets. 2 → 3 is not.
  - In the other two forms nothing moves beyond 2 errors from 3 to 4. The largest moves are 1.3 errors (disc-only,
    test displaced d0) and 2.0 errors the wrong way (copy rule, test prompt z0 core).
- **3 bits on disc patterns only** take the whole 3-bit gain. They cost 7,981 addressed and about 11,400 estimated
  sets, against 14,214 and 22,197 on every set (see "Memory").
- **The IL3 barrel end responds to the class more than any decision column.** That points to the coefficient sets'
  z0 as a main cause of the physicist's "something is wrong" there: near the module end, the hit pattern and the
  geometry change with z0 even inside a 2-bit class.
  - The disc-only class reaches those tracks too (20 % against 19 %), because their patterns include the inner discs.
  - The clusters still left out at 3 bits are mostly the track's own: 82 % on validation, 84 % on test (89-93 % at
    2 bits). These are 17 of 91 and 25 of 189 tracks.
- **The sparse rule matters less than in the covariance study.** Model-computed sets at the right z0 and disc z are as
  good as copies of training sets here, even at 95 % model-computed (4 bits).

## Memory [E on counted sets]

**Model:**
- A final-table set is 442 eighteen-bit numbers at the largest pattern the base fits address (6 surfaces): K, P and
  the 11 removal sets' (P_RR)⁻¹ and K_R (P_RR)⁻¹. That is 111 words of 72 bits, one 7,992-bit word per read.
- An UltraRAM holds 4,096 sets deep, so UltraRAM per copy = 111 × depth.
- The step-1 table is 22 words per set (K₁, P₁ and the outer check's 56 numbers), in block RAM36 (512 deep).
- The class does not change the word, only the depth.

**Three counts of the final table's sets:**
- **addressed:** the sets the base fits address in validation and test, the convention of the earlier studies;
- **complete, estimated:** an incidence estimate over the 5 validation and test files (Chao2: the addressed count
  plus a term from the sets seen in only one or two files). It is a lower-bound estimator;
- **every set:** today's 4,991 sets × 2^bits, the coordinator's basis. With the class on disc patterns only, the
  barrel-only sets (3,023 of today's 4,991) are not multiplied.

| z0 bits | class on | addressed | complete, estimated | every set | UltraRAM per copy (depth): addressed / estimated / every set | step-1 sets, addressed / estimated |
|---|---|---|---|---|---|---|
| 0 | — | 5,046 | 6,437 | 4,991 | 222 (2) / 222 (2) / 222 (2) | 598 / 615 |
| 2 | every set | 10,190 | 14,707 | 19,964 | 333 (3) / 444 (4) / 555 (5) | 1,810 / 1,941 |
| 3 | every set | 14,214 | 22,197 | 39,928 | 444 (4) / 666 (6) / 1,110 (10) | 3,136 / 3,483 |
| 4 | every set | 19,882 | 32,799 | 79,856 | 555 (5) / 999 (9) / 2,220 (20) | 5,267 / 6,161 |
| 2 | disc patterns | 6,620 | 8,956 | 10,895 | 222 (2) / 333 (3) / 333 (3) | 815 / 851 |
| 3 | disc patterns | 7,981 | 11,361 | 18,767 | 222 (2) / 333 (3) / 555 (5) | 1,069 / 1,136 |
| 4 | disc patterns | 9,961 | 15,178 | 34,511 | 333 (3) / 444 (4) / 999 (9) | 1,507 / 1,620 |

- **Even at 0 bits, the estimated complete table is 1.28 × the sample count** (6,437 against 5,046). The convention
  hides that today as well; at 0 bits it stays within depth 2.
- **The copy rule addresses the same sets.** Of them, 1,499, 3,732 and 8,402 (2, 3, 4 bits) are copies of a 0-bit
  set. With an address indirection they would need no storage; that is not counted.
- **The model-computed share grows fast:** 86 % of the addressed sets at 2 bits, 89 % at 3 and 95 % at 4. At 4 bits
  the training sets drop to 919 (1,526 at 3 bits), because every class splits the training tracks.
- The 99 % window and the pair ranker change the counts by under 4 %.

**Per SLR: the worst SLR's UltraRAM with the cluster buffer and store.** VP1802: 637 per SLR, residents 57-74.
VU13P: 320, residents 18-30. Each entry gives a whole copy, then a copy split by width over two SLRs. Over 100 % is
bold.

VP1802:

| count | 0 bits | 2 | 3 | 4 | 2, disc | 3, disc | 4, disc |
|---|---|---|---|---|---|---|---|
| addressed | 44-46 / 26-29 % | 61-64 / 35-38 % | 79-81 / 44-46 % | 96-99 / 53-55 % | 44-46 / 26-29 % | 44-46 / 26-29 % | 61-64 / 35-38 % |
| complete, estimated | 44-46 / 26-29 % | 79-81 / 44-46 % | **114-116** / 61-64 % | **166-168** / 87-90 % | 61-64 / 35-38 % | 61-64 / 35-38 % | 79-81 / 44-46 % |
| every set | 44-46 / 26-29 % | 96-99 / 53-55 % | **183-186** / 96-99 % | **357-360** / **183-186** % | 61-64 / 35-38 % | 96-99 / 53-55 % | **166-168** / 87-90 % |

VU13P:

| count | 0 bits | 2 | 3 | 4 | 2, disc | 3, disc | 4, disc |
|---|---|---|---|---|---|---|---|
| addressed | 75-79 / 40-44 % | **110-113** / 58-62 % | **144-148** / 75-79 % | **179-183** / 92-96 % | 75-79 / 40-44 % | 75-79 / 40-44 % | **110-113** / 58-62 % |
| complete, estimated | 75-79 / 40-44 % | **144-148** / 75-79 % | **214-217** / **110-113** % | **318-322** / **162-166** % | **110-113** / 58-62 % | **110-113** / 58-62 % | **144-148** / 75-79 % |
| every set | 75-79 / 40-44 % | **179-183** / 92-96 % | **352-356** / **179-183** % | **699-703** / **352-356** % | **110-113** / 58-62 % | **179-183** / 92-96 % | **318-322** / **162-166** % |

**The two placements:**
- **One copy per pair of pipelines (dual port), as today:**
  - VP1802: 2 copies (4 pipelines); VU13P: 1 copy (one unit).
  - **Whole copy in one SLR:** the worst SLR holds a whole copy (the first figure above). The other pipeline reads the
    whole word across the boundary: **7,992 bits per clock**, plus 1,584 bits if the step-1 table is shared the same
    way.
  - **Split by width over the pair's two SLRs:** each SLR holds half the words (the second figure). Each pipeline
    reads **3,996 bits per clock** from the other SLR.
  - That crossing is a large share of an SLR boundary's long lines. I do not have the per-boundary counts of these
    two devices; on UltraScale+ parts they are of order 10⁴ [unverified].
- **One copy per SLR, local to the pipeline that reads it:**
  - VP1802: 4 copies; VU13P: 3-4.
  - Per SLR it is the same as the whole copy (the first figure), with no crossing.
  - On the device, at 2 bits on every set: 4 × 555 = 2,220 of the VP1802's 2,548, 96-99 % with the residents.

**Block RAM as a supplement:**
- After preprocessing and the step-1 table, a VP1802 SLR has about 520-1,030 block RAM36 to spare at 2 bits, and
  less at 3-4 bits: the step-1 table takes 88, 154 and 286 at the estimated complete counts. A VU13P SLR has 310-540.
- One depth unit of the final table (4,096 sets) in block RAM takes 888 block RAM36 (111 wide × 8 deep). Block RAM
  therefore adds at most one depth unit per VP1802 SLR, at the lower preprocessing estimate, and less than half a
  unit on the VU13P.
- That is just enough to bring 3 bits' estimated complete whole copy into one VP1802 SLR. That copy is over by 86-103
  UltraRAM, one depth unit.

**Answers:**
- **Does 2 bits exhaust the local memory?**
  - VP1802: no on the chain's own counts (61-81 % for a whole copy). On every set it nearly does (96-99 %), which
    confirms your arithmetic: 555 per copy, 612-629 per SLR.
  - VU13P: 2 bits fit no whole copy in an SLR. Split over two SLRs they need 58-96 %.
- **Do 3 and 4 bits fit?**
  - With the class on every set: 3 bits only split over two SLRs (VP1802 61-64 % estimated complete, 96-99 % every
    set). 4 bits only split, and only on the estimated count (87-90 %).
  - With the class on disc patterns only:
    - 3 bits fit a whole copy (61-64 % estimated, 96-99 % every set);
    - 4 bits fit a whole copy on the estimate (79-81 %), but every set only split (87-90 %).
  - **So the restriction, or the split, is what makes 3-4 bits possible.** Whether they are worth it is the bits
    scan above.
- **Read latency:**
  - The class bits are known at stage 1. Banked by class, the read gains one multiplexer level: **0-1 clock**.
  - A deeper UltraRAM cascade (depth 3-5 against 2) can add about 1 clock per added cascade register stage [E].
  - **A split copy adds the SLR crossing to stage 7's read: about +2 clocks** (address over, data back) [E]. The set
    address is complete only after the inner choice (pattern, ladder bits), so the crossing cannot be hidden. A whole
    copy costs the same for the pipeline that reads across.
  - **One copy per SLR adds no crossing.**

## Latency, every step [E]

Basis: `ALGORITHM.md` (a compare or mux level 1 clock, a choice-tree level 2 clocks, a multiply stage 3 clocks).

| step | what the board does differently | added clocks end to end | other cost |
|---|---|---|---|
| 1. z0 class | 3, 7 or 15 comparisons of the OT z0 at stage 1; the address gains the class bits | **0** (read: 0-1 if banked) | memory, above |
| 2. crossing rules | z at the second ladder radius (one multiply-add per barrel layer, beside today's test); a constant disc bound | **0** | 4 DSPs per pipeline |
| 3. disc Δz | Δz = −tan λ · Δr per disc candidate, formed while the rankings run | **0** | about 36 DSPs per pipeline (one per disc slot: 16 / 8 outer, 8 / 4 inner); or +3 clocks for the chosen clusters only |
| 4. errors and prior | table contents | **0** | 0 |
| 5. retune | constants | **0** | 0 |
| 6. 99 % window, 8 / 4 / 16 / 8 | ID3: nearest 16 among up to 35; choice over 16 | **+8** (+6 keep-nearest, +2 choice); +3 with ID3's read capped at 32 | +12 forest instances per pipeline (matrix agent: +48k LUTs) |
| 7. disc pair ranker, 6 × 4 | ID3 nearest 6, ID4 nearest 4; choice over 34 pairs; pair inputs | **+5 on top of step 6** (keep-nearest −2, choice +4, inputs +3) | matrix agent: +2.1 % of a VP1802 per unit, +136 DSPs |
| 7, at 4 × 4 (not run here) | ID3 nearest 4; choice over 24 | **0 on top of step 6** (−5, +2, +3) | matrix agent: −0.2 %, +96 DSPs |

**The keep-nearest stage (desk), as asked: the nearest 16 among up to 34 on ID3, slots 8 / 4 / 16 / 8.**
- **Form:** sorted output by groups and pruning merges. Sort groups of k (odd-even: 4, 8, 16 elements in 3, 6, 10
  levels). Then merge two sorted k-lists, keeping the lower k, in 1 + log₂ k levels.
- **The window counts** (validation, matched crossings; 99 % point / 99.9 % / largest) are measured here on the new
  geometry:
  - today's 98 % window: IL3 7 / 15 / 48, IL4 3 / 5 / 9, ID3 21 / 29 / 38, ID4 14 / 18 / 27;
  - the 99 % window: IL3 22 / 38 / 203, IL4 9 / 16 / 23, ID3 35 / 74 / 96, ID4 24 / 32 / 48.
- **Today:** ID3 takes the nearest 8 of 32 inputs: 6 + 2 × 4 = **14 levels**, the deepest surface.
- **99 % at 8 / 4 / 16 / 8:**
  - ID3 takes the nearest 16 of 48 inputs: 10 + 2 × 5 = **20 levels (+6)**;
  - IL3 and ID4 the nearest 8 of 32 (14);
  - IL4 the nearest 4 of 16 (9).
  - The rule's counts (5 / 3 / 16 / 9) give the same +6, since ID3's 16 sets it.
- **The pair layouts:**
  - 6 × 4: ID3 the nearest 6 of 48, 6 + 3 × 4 = 18 (+4 against today);
  - 4 × 4: ID3 the nearest 4 of 48, 3 + 4 × 3 = 15 (+1).
- **Capping ID3's read at 32 inputs:** the nearest 16 of 32 takes 10 + 5 = 15 levels (+1). The 99 % window holds
  more than 32 clusters on 1.5 % of ID3 crossings. The own cluster is lost there only if it is among the unread ones.
- Full odd-even sorts (32 → 15 levels, 64 → 21) give the same differences within 1.
- **The alternative that removes the increase:** select by comparison rank.
  - All pairwise compares, a count per cluster, then a scatter into the slots: about 5-7 clocks for any count.
  - For ID3 at 48 inputs that is about 1,100 comparators plus 16 slot multiplexers, roughly +20-25k LUTs per pipeline
    [E].
  - It would also cut today's 14 levels.

**The choice and the pair inputs:**
- **Choice levels:** 8 slots take 3 levels, 16 take 4, 24 take 5, 34 take 6.
- The matrix agent counts about 1 clock per level (its "+1" for 16 slots, "+1-2" for 24 pairs). On its basis, step 6
  is +7 and step 7 +1-2 on top.
- **Pair inputs:** a subtraction and a multiplication by a stored 1 / (r₂ − r₁) per candidate, one multiply stage:
  +3 (the matrix agent: +1-2).

**Against today's chain, with the nominal fit layout's +8:**

| layout | ID3 read 48 | ID3 read 32 |
|---|---|---|
| fixes 1-5 only | +8 | +8 |
| + 99 % window, 8 / 4 / 16 / 8 | **+16** | +11 |
| + disc pair ranker 6 × 4 | **+21** | +17 |
| + disc pair ranker 4 × 4 instead | **+16** | +15 |
| kept on the side (serial subtraction, winner only), + 99 % window + pair 6 × 4 | +44 | +40 |

## The 99 % window and the pair ranker, re-validated [M]

**The refit window:**
- **The check first:** the copied procedure, run under today's crossing rule, gives the stored own pairs exactly (the
  same count per surface) and today's window file to a largest parameter difference of 0.0 on every surface at 98 %
  and 99 %. That is the matrix agent's check, repeated.
- **Under the new rule** the own pairs change by −21 to −81 per barrel layer and +547 to +791 per disc (of 15-66k per
  surface).
- **Barrel windows are unchanged** (median ratio 1.000 over |η| cells).
- **Disc windows change in their outer |η| groups,** where the band 16-16.5 cm adds pairs. The low-|η| edge group
  covers many cells: ID3's v half-width at pT 2.5 GeV is 0.55 of the old value in the median cell, and ID4's is 3.1
  times it.
- **The forests are retrained** on the refit window under the new rule. Rows: 320k (IL3), 119k (IL4), 353k (ID3),
  153k (ID4).

**The slot curve on the new window** (validation, matched crossings; own cluster beyond the nearest k, % of crossings;
only the stored slots are visible: 16 / 4 / 16 / 8):

| surface | k = 1 | 2 | 3 | 4 | 5 | 6 | 8 | 12 | 14 |
|---|---|---|---|---|---|---|---|---|---|
| IL3 | 4.27 | 0.72 | 0.26 | 0.13 | 0.08 | 0.05 | 0.03 | 0.007 | 0.0 |
| IL4 | 1.65 | 0.21 | 0.03 | 0.0 | | | | | |
| ID3 | 10.42 | 4.38 | 2.16 | 1.23 | 0.89 | 0.65 | 0.37 | 0.10 | 0.01 |
| ID4 | 6.97 | 2.39 | 1.04 | 0.55 | 0.27 | 0.14 | 0.0 | | |

- **Below the store it matches the matrix agent's curve on today's geometry,** once its own-beyond-16 tail is taken
  out. For example ID3 at k = 12 is 0.10 here, against its 0.19 − 0.09.
- **The rule's IL3 5 and IL4 3 hold** (0.08 and 0.03 % ≤ 0.1 %).
- **ID3 16 and ID4 9 cannot be re-read here:** the store hides the tail beyond 16 and 8.

**The pair ranker, retrained:**
- 802k rows, 340 split nodes.
- **Threshold scan** (validation, right disc pair on 9,086 matched disc-pair tracks):

  | threshold | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 |
  |---|---|---|---|---|---|
  | right pair | 92.23 % | **92.69 %** | 92.54 % | 92.48 % | 92.27 % |

  - The rule picks 0.2 (the matrix agent picked 0.3 on today's geometry; 0.2-0.4 are within one error).
- **The single scorers at 16 / 8** on the same tracks: 88.91 ± 0.33 %. The gain is +3.8 points, against the matrix
  agent's +4.5 on test before the fixes.

## Deviations from the plan

**Material (each needs a look):**
- **The disc mirror under fix 3** (in the 18:45 addendum). My first implementation flipped the disc Δz for η < 0 on
  barrel surfaces only. It was found from the first validation number and corrected. Every affected run was repeated,
  and the superseded ones are kept in `superseded_flip/`.
- **The retune's pick is a trade, not a gain.** I followed the declared rule, so price 50 and threshold 100 run in
  steps 5-7. Choice 2 asks you to revert it.
- **Step 7 keeps IL3 and IL4 at 8 / 4,** not the matrix agent's 5 / 3 (in the 18:45 addendum).

**Minor:**
- **The build runs in its own process** (memory). It gives outputs equal to the in-process build on TTbar 10.
- **Side files** (all 27 combinations) are written only for the retune's base line and its threshold runs, to save
  disk.
- **The estimated complete table** (Chao2) is a memory-model detail added after the first counts, as a third basis
  between the sample count and every set.
- **The rebuilt chain addresses 4,991 base-fit sets,** against 4,984 in `SKIPS_IN_THE_FIT.md` (+0.1 %). χ² is stored
  as float32 in the final fit; the rebuild equals today's chain on every key, with χ² within 8 × 10⁻⁴.
- **The window counts at the 99 % points** are re-measured here (ID3 35, not 34).
- **The pair ranker's training rows** come from my own stage-1 fetch, in a child process per file. The recipe is the
  matrix agent's: the same keep fraction from the first file's candidate count, rng seed 3, 50 trees × depth 3.
- **The nominal line on the training files** has in-sample tables. Those files are for a later MVA retraining, not
  for evaluation.
- **The shared lane:**
  - My job driver started each job within milliseconds of the last and won the lock race for about two hours
    (17:35-19:51, apart from short gaps).
  - At the coordinator's request (about 19:50) I held back my last queued job and my waiting evaluation launcher,
    which had not started. They went behind the OT track-finding agent's job, which took the lane at 19:51:18.
  - To do that I removed the last line from my own queue file (in place, kept unchanged in `logs/jobs_g.txt`; the
    full list is in `logs/jobs_c_full.txt`). I also stopped the evaluation launcher and started it again behind that
    job.
  - That OT job stopped at the 1.4 GB guard at 19:55:34. My evaluations (28 s) and then my last training-file job
    took the lane while it was being requeued.
  - At the coordinator's second request I held my extra line until the OT job held the lock again, at 19:59:25.
  - That job stopped at the guard again at 20:02:03, and my waiting extra line took the lane (20:02-20:05).
  - From then on I alternated, as the coordinator asked. My last step (the extra line's evaluation) waited until the
    OT agent's next job held the lock (20:05:27-20:10:13), then ran.
  - To make that step wait I rewrote the not-yet-run tail of my own running launcher in place
    (`logs/run_h.sh`; the version as started is `logs/run_h_as_started.sh`).
  - Nothing that was running was stopped, and nothing was deleted.
- **Disk:** 1.4 GB of outputs on the internal disk (1,390 MB), under the 1.5 GB limit. The plan estimated 0.8 GB; the 9 bit-scan
  lines and the superseded runs (193 MB) make the difference.
- **Memory peaks:** every job stayed under the lane's 1.4 GB; the highest was 1.369 GB (4 bits, copy rule, build and
  file processes together).

## Files

- **Code** in `~/smartpixels/scratch_local/br_gbl_fixes/`:
  - `fixchain.py`: the chain with the fixes as switches, stage 1 from the nano, the window refit, the forest and
    pair-ranker training;
  - `fixpair.py`: the pair ranker's rows, labels and inputs, copied from `owpr.py` and `owslots.py`;
  - `fixeval.py`: the columns, paired errors and the retune;
  - `evalbatch.py`: several comparisons in one lane job;
  - `fixmem.py`: the memory tables.
- **Chain outputs** (the `tracks_BRGBL` keys plus `otop_used`, `otop_own`, `check_fired`, `check_surface`), one
  directory per line under `chain/AAAA_none_rkmx_out_d3_n50c_<line>/`, with `meta_*.json` and the set inventories:
  - `rebuild` (today's chain);
  - cumulative `fix1`, `fix12`, `fix123`, `fix1234`, `fix12345` (all five fixes, 2 bits; also on the 8 training
    files);
  - `win99` (+ 99 % window) and `pair99` (+ pair ranker);
  - `pair99b3r` (all seven with the class at 3 bits on disc patterns, the extra line);
  - the bit scan: `bits0`, `bits3`, `bits4` (model sets), `bits2r`, `bits3r`, `bits4r` (class on disc patterns
    only), `bits2c`, `bits3c`, `bits4c` (copy rule);
  - the retune's threshold runs `fix1234_thr{13.8,50,100,200}`;
  - the memory probes `fix1234_probe`, `fix1234_probe2` (TTbar 10).
- **Caches** in `cache/`:
  - the stage-1 fetches `fetch_{old,new,new99,new99p}_<file>.npz`;
  - the refit window `windows_new.json`, and its check under today's rule `windows_check_old.json` (with
    `_info.json`);
  - the retrained outer forests `wide99new_{IL3,IL4,ID3,ID4}.ubj`;
  - the pair ranker `pairdisc_6x4_new.ubj` with `pairdisc_6x4_new.json` (threshold, scan, slot curve).
- **Evaluations** in `eval/`: `cmp_*.json`, `retune_pick.json`, `memory.json`.
- **Logs** in `logs/`; the plan as frozen before the first number is in `logs/FIX_PACKAGE_plan_frozen.md`.

## Addendum, 2026-11-25 20:00 CST (after the bits scan, before its number): one extra line

The bits scan shows 3 bits on disc patterns only equal to 3 bits on every set. So one extra line combines that class
with steps 6 and 7: all seven steps, with the class at 3 bits on disc patterns. It is reported beside the cumulative
table and does not replace any declared line.

## Choices for the physicist (each with the alternative)

1. **The z0 class: 3 bits on disc patterns only** (my recommendation).
   - It gives the 3-bit gain: IL3 left out at the barrel end 41 → 20 % (test 38 → 13 %), b/c d0 −1.4 ± 0.6
     (validation), prompt z0 core −0.8 ± 0.3 (test). It needs 222-555 UltraRAM per copy.
   - Or 2 bits on disc patterns only: the nominal 2-bit gain for 222-333.
   - Or 2 bits on every set, as declared: the same gain for 333-555.
   - 4 bits buy nothing more in any form.
2. **The retune: keep price 100 and threshold 25** (my recommendation).
   - The declared rule's pick, price 50 and threshold 100, is a trade with nil net gain on validation. It is worse on
     test prompt z0 (+0.31 ± 0.15 core, +28 ± 12 in the 95 % width) and better on displaced d0 (−40 ± 15).
   - Or adopt the pick, if displaced d0 matters more to you than the prompt z0 tails.
   - Steps 5-7 here ran with the pick. Reverting it changes them back by about the step-5 row.
3. **The memory placement on the VP1802:**
   - one copy per SLR: no crossing, 4 copies, 61-64 % (3 bits on disc patterns, estimated complete) to 96-99 % (every
     set) of each SLR;
   - or one copy per pair split over its two SLRs: half the UltraRAM per SLR, but 3,996 bits per clock across each
     boundary and about +2 clocks on stage 7.
   - On the VU13P only the split, or 0-bit tables, fit an SLR beside the residents.
4. **ID3's read width in the 99 % window:**
   - 48 inputs: +6 clocks;
   - or 32 inputs: +1, losing the clusters beyond the 32nd on the 1.5 % of ID3 crossings with more;
   - or a comparison-rank selection: about 6 clocks for any count, at +20-25k LUTs per pipeline [E].
5. **The disc pair ranker:**
   - at 6 × 4, as run: +5 clocks on top of the 99 % window, test prompt z0 95 % −28 ± 11 and displaced d0 −38 ± 17;
   - or 4 × 4 (not run here; the matrix agent: 0.22 points lower at the ranking level): no clocks on top of the 99 %
     window;
   - or keep the single scorers on the discs.
6. **The IL3 barrel end after the error fix:**
   - the class at 3 bits resolves most of it;
   - or also look at the error model for long barrel-end clusters (the floors had hidden it): not done.

## What ALGORITHM.md would need (for the coordinator, after the physicist's ruling)

Per section of `ALGORITHM.md`, if the package is adopted as run (choices 1-5 change the details marked):

- **2. Geometry:**
  - barrel crossing: |z| of the helix below 19.94 cm (IL1) or 20.07 cm (IL2-IL4) at either ladder median radius
    (the training medians, 2.78 / 3.30, 5.91 / 6.42, 10.23 / 10.75, 14.42 / 14.93 cm);
  - disc crossing: helix radius at the nominal disc z within 3.0-16.5 cm (was 16.0).
- **Stage 1:**
  - **Outer surfaces:** the 99 % OT-only window refit under the new crossing rule
    (`scratch_local/br_gbl_fixes/cache/windows_new.json`, today's procedure). The inner surfaces keep the 98 % window.
  - **Slots:** 8 / 4 / 16 / 8 (or the counts the physicist picks).
  - **The window counts and the keep-nearest form,** with the read width on ID3 (choice 4).
  - **The z0 class:** formed from the OT z0 × sign(η) by comparisons against the class boundaries (training
    quantiles; at 2 bits −3.00, −0.07, 2.89 cm).
- **Stage 2:**
  - the outer forests `br_gbl_fixes/cache/wide99new_{IL3,IL4,ID3,ID4}.ubj` (50 × depth 3, trained on the nearest
    16 / 4 / 16 / 8);
  - if the pair ranker is adopted, on ID3 + ID4:
    - `br_gbl_fixes/cache/pairdisc_6x4_new.ubj` with threshold 0.2;
    - its candidates, inputs and selection rule as in `TRAINING_STUDY.md`'s "For the build agent";
    - no second choice on the discs.
- **Stages 3 and 7, coefficient address:**
  - the key gains the class: code = ladder bits + 16 × (class + 1), with 0 = no class;
  - with the disc-only form, the class only on patterns with a disc cluster;
  - both the step-1 and the final table; the narrowed-window table does not.
- **6a, the model:**
  - the disc measurement in the fits is Δz at the cluster radius, z_cluster − z_helix(r_cluster). The windows and
    rankers keep Δr;
  - the mirror flips it for η < 0 on discs as on the barrel.
- **6a, errors:**
  - the measurement errors without floors (the reviewer's regression, 2 µm guard);
  - scattering with Highland's log term on the material crossed so far, scaled by 1.069 (fitted);
  - the prior trimming factor 0.8487 (prior × 0.6535 / 0.8487);
  - the 1/R prior σ re-levelled at pT ≥ 10 GeV by the covariance study's base-scale ratio per (|η|, pT) group.
- **6b, model-computed sets:**
  - made at each class's median z0 (2 bits: −5.08, −1.48, 1.30, 4.94 cm), with the barrel at the ladder medians;
  - discs at the mean training |z| per disc (25.44, 32.34, 41.25, 52.63 cm), not on the third sub-plane.
- **7. Fixed constants:** the price and the outer-check threshold, 100 and 25, or 50 and 100 (choice 2).
- **11. Cost and latency:**
  - **0 clocks** for the five fixes. Plus about 36 DSPs per pipeline for Δz on the disc slots, and 4 for the barrel
    crossing.
  - **The 99 % window:** +8 clocks (+3 with ID3's read at 32).
  - **The pair ranker:** +5 at 6 × 4, 0 at 4 × 4, on top of the window.
  - **The coefficient memory** per class form and placement, from "Memory" above. 3 bits on disc patterns: 333
    UltraRAM per copy on the estimated complete table, 555 on every set.
- **Appendix C, open questions:**
  - the IL3 barrel end after the error fix (choice 6);
  - the complete-table count (the estimate here is a lower bound);
  - the SLR boundary's line count, for the split placement.

# Final run

## Addendum, 2026-11-25 22:05 CST (before any number of the final run): the physicist's rulings and the final lines

**The rulings (the physicist, 2026-11-25, through the coordinator):**
- fixes 1-4 as built, with the mirror correction;
- the z0 class at 3 bits on disc patterns only. The 2-bit forms run as cost comparisons;
- the retune's pick: price 50, outer-check threshold 100 ("Displaced d0 improvement is generally a better win than
  z0 for downstream algorithms");
- the coefficient memory: one copy per SLR on the VP1802. The split copy is kept for the VU13P demonstrator;
- ID3's read width: all 48;
- outer slots IL3 5 and IL4 3;
- the disc pair ranker on the nearest 4 × 4, replacing the ID3 / ID4 single scorers completely;
- the nominal fit layout. The DSP-light one is kept for the VU13P demonstrator.

**What runs:**
- **Stage 1-2 inputs:**
  - the refit 99 % window and the retrained forests `wide99new_IL3` and `wide99new_IL4`, re-selected with the caps
    5 and 3. They were trained on the nearest 16 and 4, so no retraining is needed;
  - the pair ranker on ID3 + ID4 at the nearest 4 × 4 (24 candidates):
    - retrained on the new geometry with the matrix agent's recipe (`owslots.py train_pair`, as copied for 6 × 4);
    - its threshold picked on validation by the same rule as for 6 × 4 (the best right-pair share over 0.1-0.5);
    - `outer_windows_pair/slots_pair_disc_4x4.ubj` is the old-geometry reference, read only.
- **On the discs:** every track's ID3 and ID4 choices come from the pair ranker or are empty, including tracks that
  cross one disc only. There is no second choice on the discs. Tracks of the barrel pair type that also cross a disc
  are counted; their disc choice is left empty.
- **Lines:**
  1. **final:** all of the above with the 3-bit class on disc patterns.
  2. **final, 2 bits on disc patterns** (cost comparison).
  3. **final, 2 bits on every set** (cost comparison).
- **Comparisons (paired):**
  - line 1 against today's chain (rebuilt), validation then test;
  - line 1 against all seven steps with the 3-bit disc class (the extra line), which shows the effect of 5 / 3, the
    4 × 4 and the stage-1 caps together;
  - lines 2 and 3 against line 1.
  - The same columns and errors as before.
- **Ranking level (4 × 4):** the right disc pair on matched validation disc-pair tracks, against the single scorers
  at 16 / 8 and the 6 × 4.
- **Costs:**
  - latency per stage against today, end to end, for line 1 with the nominal layout, and the total with the
    DSP-light one [E];
  - memory per SLR for lines 1-3: the VP1802 with one copy per SLR, the VU13P with the split copy and its boundary
    bits per clock and clocks;
  - one resource line each for the VU13P demonstrator (one unit) and the VP1802 nominal (3 units on 4 pipelines).
- **ID3's read width of 48** is a hardware limit the Python chain does not model, since it reads every cluster in the
  window. I count the crossings with more than 48 clusters.

**Material** (a ruling first): any further retraining beyond the 4 × 4 forest; changing the threshold rule; using a
test number in a choice.

**Minor** (documented): job splitting, report lines, cost-estimate details, the count of barrel-pair tracks with a
disc crossing.

## Addendum, 2026-11-25 22:23 CST (after the final line's first numbers, before this line's): one split line

The final line against the extra line moves the prompt z0 95 % width by about +20 µm. That difference holds two
changes: the outer slots 5 / 3 instead of 8 / 4, and the 4 × 4 pair ranker instead of 6 × 4. The retune is the same
in both.

One minor report line separates them: the final configuration with IL3 and IL4 at 8 / 4 (and the 4 × 4 discs).
- Final minus it is the effect of 5 / 3.
- It minus the extra line is the effect of the 4 × 4 with its threshold 0.3.

Nothing is chosen from it.

## Final run results (2026-11-25, 22:05-22:55 CST)

### Answer first

1. **The final configuration holds up: on test it beats today's chain beyond 2 paired errors in all five decision
   columns.** Paired, final minus today's chain (the adopted chain before the fixes, rebuilt), combined TTbar + H→ττ:
   - test: b/c d0 −1.59 ± 0.53, prompt z0 core −4.52 ± 0.60, prompt z0 95 % −136 ± 18, prompt d0 −1.76 ± 0.17,
     displaced d0 −102 ± 22; prompt 1/R at pT ≥ 10 GeV −0.40 ± 0.09;
   - validation: −0.85 ± 1.24, −4.81 ± 0.83, −172 ± 30, −1.79 ± 0.23, −91 ± 47 (1.96 errors); 1/R −0.42 ± 0.11;
   - IL3 left out at the barrel end on 17 % (validation) and 15 % (test) of those tracks, against 60 % and 55 % today.
2. **Against the extra line, the final costs about 20 µm in the prompt z0 95 % width.** The extra line had 8 / 4 and
   the 6 × 4 pair ranker; the retune is the same in both.
   - validation +17 ± 9 and prompt d0 +0.12 ± 0.05; test +22 ± 7;
   - the other columns within 1.4 errors.
   - **The split line puts all of it on the 4 × 4:**
     - 5 / 3 instead of 8 / 4 changes nothing (every column within ±0.02 µm, the 95 % width +0 ± 2 / +2 ± 2);
     - 4 × 4 instead of 6 × 4: 95 % width +17 ± 9 (validation) and +20 ± 7 (test), prompt d0 +0.11 ± 0.05
       (validation).
     - That is the price of the 5 clocks the 4 × 4 saves against the 6 × 4 (+16 against +21 end to end).
3. **The 2-bit forms cost resolution:**
   - 2 bits on disc patterns against 3: validation b/c d0 +1.50 ± 0.63, 95 % width +16 ± 8; test prompt z0 core
     +0.67 ± 0.28 and prompt d0 +0.18 ± 0.09;
   - IL3 left out at the barrel end on 41 % instead of 17 % (test 39 % instead of 15 %);
   - 2 bits on every set equals 2 bits on disc patterns within 0.15 µm in the cores and 1 µm in the widths.
4. **The 4 × 4 pair ranker at the ranking level** (validation, 9,086 matched disc-pair tracks):
   - right disc pair 92.35 ± 0.28 % at its threshold 0.3 (the rule's pick, as on today's geometry), against
     92.69 ± 0.27 % for the 6 × 4 and 88.91 ± 0.33 % for the single scorers at 16 / 8;
   - the matrix agent on today's geometry: 93.26 %, 0.22 points below its 6 × 4.
5. **Latency [E]:**
   - **+16 clocks end to end** with the nominal layout, plus 0-2 for the class-banked table reads.
     - The baseline is `ALGORITHM.md` section 11's: the chain before the adoption, with 9 combinations and no outer
       check.
     - That is +8 on top of the adopted chain the gains are measured against.
   - with the DSP-light layout +39, plus 2 more for the split copy's SLR crossing on the VU13P.
6. **Memory [E on counted sets]:**
   - **VP1802, one copy per SLR (4 copies, no crossing):** the final's 3-bit disc class needs 222 / 333 / 555
     UltraRAM per copy on the three bases. That is 44-46 % / 61-64 % / 96-99 % of an SLR with the cluster buffer and
     store.
   - **VU13P, the copy split over two SLRs:** 40-44 % / 58-62 % / 92-96 % per SLR. Each pipeline reads 3,996 bits
     per clock across the boundary, at about +2 clocks.

### The numbers [M]

**Final against today's chain and against the extra line** (paired; bold beyond 2 paired errors):

| set | line or difference | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | displaced, not b/c, d0 | prompt 1/R, pT ≥ 10 GeV | IL3 left out at the barrel end |
|---|---|---|---|---|---|---|---|---|---|
| validation | today's chain (values) | 21.39 ± 1.79 | 91.20 ± 1.47 | 793 ± 45 | 38.04 ± 0.34 | 455 ± 76 | 1,148 ± 168 | 1.92 ± 0.12 | 60 ± 5 % (96) |
| | final (values) | 20.55 ± 1.83 | 86.39 ± 1.34 | 621 ± 29 | 36.25 ± 0.33 | 364 ± 64 | 952 ± 130 | 1.50 ± 0.14 | 17 ± 4 % (92) |
| | final − today | −0.85 ± 1.24 | **−4.81 ± 0.83** | **−172 ± 30** | **−1.79 ± 0.23** | −91 ± 47 | **−196 ± 93** | **−0.42 ± 0.11** | |
| | final − extra line | +0.12 ± 0.25 | +0.02 ± 0.18 | +17 ± 9 | **+0.12 ± 0.05** | +2 ± 13 | −13 ± 29 | +0.02 ± 0.02 | 17 → 17 % |
| test | today's chain (values) | 20.80 ± 0.86 | 89.22 ± 1.15 | 783 ± 28 | 37.37 ± 0.28 | 497 ± 47 | 1,211 ± 99 | 1.80 ± 0.13 | 55 ± 4 % (192) |
| | final (values) | 19.21 ± 0.66 | 84.70 ± 0.98 | 647 ± 25 | 35.61 ± 0.26 | 395 ± 48 | 1,076 ± 93 | 1.40 ± 0.10 | 15 ± 3 % (186) |
| | final − today | **−1.59 ± 0.53** | **−4.52 ± 0.60** | **−136 ± 18** | **−1.76 ± 0.17** | **−102 ± 22** | **−136 ± 56** | **−0.40 ± 0.09** | |
| | final − extra line | +0.00 ± 0.04 | +0.04 ± 0.13 | **+22 ± 7** | +0.01 ± 0.03 | +12 ± 9 | +35 ± 23 | +0.00 ± 0.00 | 15 → 15 % |

- **Per sample, test, final − today:**
  - TTbar: b/c d0 −1.60 ± 0.58, prompt z0 core −4.48 ± 0.59, 95 % −147 ± 22, prompt d0 −2.00 ± 0.17, displaced d0
    −104 ± 27;
  - H→ττ: prompt z0 core −5.62 ± 1.49, 95 % −109 ± 70, prompt d0 −1.37 ± 0.36, displaced d0 −93 ± 83.
- **The own share of the IL3 clusters still left out at the barrel end:** 81 % (validation) and 74 % (test).

**The cost comparisons against the final** (paired):

| set | line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R, pT ≥ 10 GeV | IL3 left out at the barrel end |
|---|---|---|---|---|---|---|---|---|
| validation | 2 bits on disc patterns − final | **+1.50 ± 0.63** | −0.01 ± 0.35 | **+16 ± 8** | +0.14 ± 0.12 | −10 ± 10 | −0.02 ± 0.05 | 41 % |
| | 2 bits on every set − final | **+1.40 ± 0.64** | +0.13 ± 0.35 | +15 ± 8 | +0.15 ± 0.12 | −10 ± 10 | −0.02 ± 0.05 | 41 % |
| test | 2 bits on disc patterns − final | +0.37 ± 0.26 | **+0.67 ± 0.28** | −1 ± 5 | **+0.18 ± 0.09** | +6 ± 8 | −0.03 ± 0.03 | 39 % |
| | 2 bits on every set − final | +0.43 ± 0.29 | **+0.73 ± 0.29** | −1 ± 5 | +0.17 ± 0.09 | +6 ± 8 | −0.03 ± 0.03 | 39 % |

**Fetch counts on the final geometry** (all 13 files):
- 0 barrel-pair tracks cross a disc, so the 4 × 4 handles every disc crossing.
- ID3 crossings with more than 48 clusters in the 99 % window: 214 of 63,358 (0.34 %).
  - A 48-wide read drops clusters there. The Python chain reads them all, so these tracks are not degraded in its
    numbers.
  - The own cluster is lost only if it is among the clusters beyond the 48th read.

### Memory per SLR [E on counted sets]

Bases as before:
- the sets the base fits address in validation and test;
- the estimated complete table (Chao2 over the 5 files);
- every set (today's 4,991 with the class multiplied in, barrel-only patterns not multiplied for the disc form).

| line | sets: addressed / estimated / every set | UltraRAM per copy (depth) | VP1802, one copy per SLR: worst SLR with residents | VU13P, split over two SLRs: per SLR with residents | step-1 sets, addressed / estimated |
|---|---|---|---|---|---|
| final (3 bits, disc patterns) | 7,543 / 10,194 / 18,767 | 222 (2) / 333 (3) / 555 (5) | 279-296 (44-46 %) / 390-407 (61-64 %) / 612-629 (96-99 %) | 129-141 (40-44 %) / 185-197 (58-62 %) / 296-308 (92-96 %) | 855 / 894 |
| 2 bits, disc patterns | 6,241 / 8,181 / 10,895 | 222 (2) / 222 (2) / 333 (3) | 44-46 % / 44-46 % / 61-64 % | 40-44 % / 40-44 % / 58-62 % | 709 / 740 |
| 2 bits, every set | 9,799 / 13,992 / 19,964 | 333 (3) / 444 (4) / 555 (5) | 61-64 % / 79-81 % / 96-99 % | 58-62 % / 75-79 % / 92-96 % | 1,719 / 1,860 |

- **Residents per SLR:**
  - VP1802: 57-74 UltraRAM (3 units' cluster buffers and stores over 4 SLRs);
  - VU13P: 18-30 (one unit over 3-4 SLRs).
- **VP1802, one copy per SLR:**
  - 4 copies, no SLR crossing;
  - on the device at the final's every-set count: 4 × 555 = 2,220 of 2,548 UltraRAM.
- **VU13P demonstrator, the split copy:**
  - each pipeline reads 3,996 bits per clock from the other SLR (half of the 7,992-bit set word);
  - about +2 clocks on stage 7 (address over, data back), since the address is complete only after the inner choice;
  - the step-1 table: 22 words per set, 1-2 deep in block RAM36 at these counts (44 block RAM36 per copy).
- **2 bits on disc patterns fits today's 222 UltraRAM** on the estimated complete table. It is the cheapest form, at
  the resolution cost above.

### Latency per stage, the final with the nominal layout [E]

End to end, against the baseline of `ALGORITHM.md` section 11 (the chain before the adoption: 9 combinations, no outer
check), so the nominal stage 4 and 7 layout's +8 is included. Basis: a compare or mux level 1 clock, a choice-tree
level 2, a multiply stage 3.

| stage | what changes | added clocks |
|---|---|---|
| 1. fetch, window, keep-nearest | IL3 nearest 5 of 32 read (14 compare levels); IL4 nearest 3 of 16 (9); ID3 nearest 4 of 48 (15); ID4 nearest 4 of 32 (12). The deepest is ID3's 15, against today's 14 (ID3 nearest 8 of 32). The z0 class comparisons, the crossing rule and the 99 % window values run in parallel | **+1** |
| 2. outer ranking | IL3 and IL4 single scorers (choice over 5 and 3: 3 and 2 levels). Discs: the pair inputs (a subtraction and a multiplication by a stored 1 / (r₂ − r₁): one multiply stage), the same forest depth, a choice over 24 (5 levels against today's 3). The disc Δz is formed in parallel | **+7** (+3 inputs, +4 choice) |
| 3. step-1 fit | the class bits in the address (banked by class); Δz already formed | **0** (read 0-1) |
| 4. outer check | nominal arrangement (all three tracks projected) | **+1** |
| 5. projection, narrowed window | unchanged | **0** |
| 6. inner ranking | unchanged (inner disc Δz formed in parallel) | **0** |
| 7. final fit | nominal layout (every combination's parameters in parallel); one copy per SLR, banked by class | **+7** (read 0-1) |
| **total** | | **+16** (+16-18 with the reads) |

- **The DSP-light layout** (serial subtraction, winner only): stage 4 +16 and stage 7 +15 instead of +1 and +7. That
  is +39 end to end, +41 on the VU13P with the split copy's crossing, plus 0-2 for the reads.
- **On the matrix agent's basis** (about 1 clock per choice level, +1-2 for the pair inputs), stage 2 is +3-4 and the
  total +12-13.

### Resources [E]

- **VU13P demonstrator, one unit, DSP-light layout plus the split memory:**
  - **DSPs:** about 28-30 % of the VU13P today with the DSP-light layout (`ALGORITHM.md` section 11, the
    coordinator's scaling). The final adds 144 per unit:
    - 96 for the 4 × 4 pair inputs (the matrix agent's count);
    - 40 for Δz on the 20 disc slots per pipeline (4 + 4 outer, 8 + 4 inner);
    - 8 for the barrel crossing at the second ladder radius.
    - That is +1.2 % of 12,288, giving **29-31 %**.
  - **LUTs:** 45-53 % today with either layout. The outer forests go from 24 to 32 instances per pipeline (+64k per
    unit, +3.7 %, the matrix agent's table), and the wider keep-nearest networks add about +20k (+1.2 %). That gives
    **50-58 %**.
  - **UltraRAM per SLR:** 40-44 % (addressed), 58-62 % (estimated complete), 92-96 % (every set).
  - All percentages are of one VU13P holding one unit.
- **VP1802 nominal, 3 units on 4 pipelines:**
  - **DSPs:** 53-59 % with the nominal layout today (`ALGORITHM.md` section 11). The final adds 72 per pipeline (48
    pair inputs, 20 Δz, 4 crossing): 288 for 4 pipelines, +2.0 % of about 14,300. That gives **55-61 %**.
  - **LUTs:** the matrix agent's board figure for this outer layout (singles 5 / 3, disc pair 4 × 4, with the adopted
    fit layout) is 53-66 %. The keep-nearest networks add about 40k (+1.2 %), giving **54-67 %** against the 70 %
    guide.
  - **UltraRAM:** one copy per SLR, 44-46 % / 61-64 % / 96-99 % of each SLR on the three bases.
  - All percentages are of one VP1802 holding 3 units.

**The split line** (addendum 22:23; paired):

| set | difference | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|---|
| validation | final (5 / 3) − the same with 8 / 4 | +0.00 ± 0.00 | −0.02 ± 0.04 | +0 ± 2 | +0.01 ± 0.01 | +0 ± 0 | +0 ± 0 |
| | 8 / 4 with the 4 × 4 − the extra line (8 / 4 with the 6 × 4) | +0.12 ± 0.25 | +0.03 ± 0.18 | +17 ± 9 | **+0.11 ± 0.05** | +2 ± 13 | −13 ± 29 |
| test | final (5 / 3) − the same with 8 / 4 | +0.00 ± 0.00 | +0.01 ± 0.03 | +2 ± 2 | +0.01 ± 0.01 | +0 ± 1 | +3 ± 6 |
| | 8 / 4 with the 4 × 4 − the extra line | +0.00 ± 0.04 | +0.02 ± 0.13 | **+20 ± 7** | +0.00 ± 0.03 | +12 ± 8 | +32 ± 23 |

### Lane waits (alternating, as asked)

- 22:13:24-22:15:37: an OT-agent job held the lane before my second comparison line; it stopped at its guard.
- 22:19:51-22:19:58: another OT-agent job went before my evaluations.
- 22:27:35-22:27:42: and again before the split line's evaluation.
- 22:33:07-22:37:29 and 22:41:20-22:50:04: OT-agent jobs went before my two training-file runs of the final line.
- Between my jobs the OT agent's short window jobs ran when they were waiting; none of mine ran while one waited.

### Deviations (final run)

- **The extra split line** (addendum 22:23, minor) was added after the first final numbers. It only attributes the
  difference to the extra line.
- **The final minus the extra line holds no retune effect.** Both ran with price 50 and threshold 100, so the
  comparison shows 5 / 3 and the 4 × 4. The retune's own effect is the "+ 5. retune" row of the cumulative tables.
- **The 4 × 4 threshold is 0.3 by the rule** (0.2 for the 6 × 4); 0.2-0.4 are within one error.
- **The scattering scale refitted on the final's training data is 1.072** (1.069 for the 98 % window lines). Its
  measurement errors reach the regression's 2 µm guard at the lowest values.
- **The final line also ran on the 8 training files** (minor: the plan's "all 13 role files" for the nominal line,
  for a later MVA retraining; in-sample tables).
  - Each such run rewrites the line's `model_constants.npz` with identical content.
  - A first driver for it mistakenly started with the 4 × 4 training step again. That step stopped on its own guard
    in 1.3 s ("trained already; nothing is overwritten"); the forest is unchanged (file time 22:06). The driver is
    kept as `logs/run_final_train_mistaken.sh`.
- **Disk:** the final run wrote about 330 MB (fetch caches, the lines, the training files), well under the 1 GB to ask
  about.
  Total outputs are now 1,717 MB. That passes the first task's 1.5 GB, but the coordinator's limit for this run was
  per new output.

### Files (final run)

In `~/smartpixels/scratch_local/br_gbl_fixes/`:
- `chain/AAAA_none_rkmx_out_d3_n50c_final/` (the final line, all 13 role files);
- `chain/AAAA_none_rkmx_out_d3_n50c_final2r/` and `..._final2/` (the 2-bit comparisons);
- `chain/AAAA_none_rkmx_out_d3_n50c_final84/` (the split line);
- `cache/pairdisc_4x4_new.ubj` and `.json` (the 4 × 4 pair ranker, its threshold scan and ranking-level numbers);
- `cache/fetch_new99qs53_*` (the final's stage 1) and `cache/fetch_new99q_*` (the split line's);
- `eval/cmp_{val,test}_{final,final_cost,split}.json`;
- the frozen plan, `logs/FIX_PACKAGE_final_plan_frozen.md`;
- the drivers `logs/run_final.sh`, `logs/run_split.sh` and `logs/run_final_train2.sh`;
- `logs/ALGORITHM_before_final.md`, a copy of `ALGORITHM.md` before this run's edits;
- `logs/fixchain_before_final.py` (the module before the final run's options).

### ALGORITHM.md, applied (2026-11-25, 22:30-22:55 CST)

The "What ALGORITHM.md would need" list is applied to `ALGORITHM.md` with the final choices (the coordinator reviews
and commits). The sections changed:
- the header and status paragraphs;
- 0, 1a, 2;
- stages 1-5 and 7 (stages 1 and 2 rewritten);
- sections 4, 5, 5a, 6a, 6b, 6d, 7, 8, 10 (rewritten) and 11 (new: "The final configuration, end to end",
  "Coefficient memory", "Resources of the final configuration");
- appendix A (new rows) and appendix C (rewritten, with the closed items).

Sections 9, appendix B and appendix D are unchanged.
