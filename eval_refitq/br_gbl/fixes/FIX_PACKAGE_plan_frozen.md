# The fit review's fix package in the adopted chain, with the z0 class at 0, 2, 3 and 4 bits (plan, then results)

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
