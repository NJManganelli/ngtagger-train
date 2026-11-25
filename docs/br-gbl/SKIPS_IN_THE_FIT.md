# Skips inside the BR-GBL fit, and how much of the outer-skip gain needs step 1 rerun (plan, then results)

Detector scenario AAAA; input tracks `_OT`, output tracks `_BRGBL`.

Plan drafted 2026-11-25 from 10:12 CST and written to this file at 10:25 CST (clock read with `date`), **before any number of this study was computed.**
The results are appended below the plan; the plan is not edited after the first number, except for addenda that are
dated and marked.

**What I had seen before writing it.** `COMBINATORICS_PLAN.md` up to its third addendum, and the other agent's
final-fit-only report (`eval/cmb_AAAA_OT_BRGBL_finalskip_report.md`). On the combined test files it reports that outer
"top or skip" in the final fit only × inner "top, second or skip" keeps 64 % of the step-1-rerun form's prompt z0 core
gain, 105 % of its prompt z0 95 % width gain, 68 % of its b/c-daughter d0 gain, 63 % of its prompt d0 gain and 86 % of
its displaced d0 gain, at +4,816 DSPs per unit and 352 UltraRAM per pair of pipelines (143 today). Those are test
numbers. **Nothing in this study is chosen on them:** every threshold, trigger and pick below is decided on the
validation files.

## The question

The physicist (relayed 2026-11-25): "is there a more elegant solution... i.e. can those skips be tested in parallel
during the actual fit, or is it necessary to lock it down in the cluster search because that's misdirecting the entire
track build?"

## Configuration (nothing retrained, no table rebuilt)

- Today's chain as in `COMBINATORICS_PLAN.md`:
  - broken-line step 1 and final fit, slots outer 8 / 4 / 8 / 4 and inner 8 / 4 / 8 / 4, score threshold 0.1;
  - common price 100, mixed training;
  - rankers 50 trees × depth 3 (`rkmx_out_d3_n50c`).
- The step-1 table and the final ladder-bit table are the existing ones (`eval/cmb_AAAA_OT_BRGBL_tables.pkl`, built from
  the training files only). The final-table sets are averaged over at least 20 training tracks per (|η| interval of 0.1,
  pT interval, ladder bits, surface pattern). Where there are fewer, the set is computed from the model at the interval
  centre.
- **Files** (`DRB_SPLIT=mixed`):
  - **validation** TTbar 8 + H→ττ 4: every choice of this study;
  - **test** TTbar 9, 10 + H→ττ 5: the reported numbers only;
  - TTbar 4, 6 and H→ττ 7, 8 are never read;
  - the training files are used only through the existing tables and rankers.
- Truth only for labels, evaluation and the mechanism breakdown of Part B, which makes no choice.
- The angles (inputs of the rankers) are placeholders. No real-detector conclusion is drawn.
- The other agent's files (`eval/cmb_AAAA_OT_BRGBL_*`) are read, never written. Its code (`combi.py`) is imported, not
  edited.
- **Option names** as in `COMBINATORICS_PLAN.md`: on each surface of a pair, "top", "top or second", "top or skip",
  "top, second or skip".
  - The outer pair is the two innermost outer surfaces with a step-1 top choice at or above 0.1 (order IL3, IL4, ID3,
    ID4).
  - The inner pair is the two innermost inner surfaces with an inner top choice at or above 0.1 (order IL1, IL2, ID1,
    ID2).
  - A skip by choice is priced 100. It counts only where the top choice has a cluster and the combination leaves it
    empty.

## Part A. Skips as closed-form removals from the full fit

### A1. The algebra

The final fit is linear with fixed coefficients. A track has k used surfaces and m = 2k coordinates x: the u and v
residuals of its clusters against the OT helix. Its coefficient set holds K (5 × m) and P (m × m, the precision of x,
as stored), so:

- estimate d = K x;
- χ² = xᵀ P x.

Write z = P x. It is already formed on the way to χ².

**Leaving out a set R of surfaces** (one surface = 2 coordinates; two surfaces = 4; up to four surfaces = 8 in the
options below). Let K_R be R's columns of K, P_RR the R block of P, and z_R the R part of z. When K and P come from one
consistent model (K = C_px P with P = C_xx⁻¹), the fit without R is exactly:

- d without R = d − K_R (P_RR)⁻¹ z_R;
- χ² without R = χ² − z_Rᵀ (P_RR)⁻¹ z_R.

**Why.** Given all coordinates, the parameters' conditional mean is d. Without R, it is d with x_R replaced by its
prediction from the other coordinates, x_R − (P_RR)⁻¹ z_R (the precision form of the conditional mean). The χ² line is
the Schur complement of the R block.

**What the two pieces are:**
- (P_RR)⁻¹ z_R is R's deletion residual: R's measurement minus its prediction from every other coordinate. Its
  covariance is (P_RR)⁻¹.
- z_Rᵀ (P_RR)⁻¹ z_R is the outlier statistic of R (2 degrees of freedom per surface).
- So "skip R rather than keep everything" is chosen exactly when R's outlier statistic exceeds 100 × (surfaces in R).
  The full choice is still the lowest χ² + price over all combinations.

**A second on a surface keeps the pattern.** d and z change by K_s Δx_s and P_(:,s) Δx_s. This is how
"top, second or skip" already shares a set.

**When the closed form equals the explicit fit, and when it does not.** It is exact for the model's per-track K and P
(checked below as a code check). With the tables there are three differences:

1. The table's K and P are averaged separately over training tracks. No single covariance gives both, and the formula
   then treats the pair as if it did.
2. The explicit fit without R uses the sub-pattern's own set. That set is averaged over the training tracks that have
   that pattern (another population), or is model-computed at the interval centre (often, for the patterns with skips).
3. Ladder bits: leaving out a barrel surface clears its ladder bit in the sub-pattern's key. The closed form keeps the
   base set, which is the same for the remaining surfaces.

So the two forms differ, and the size of the difference is measured, not assumed.

### A2. The forms compared

**Options** (each on validation and test):

- today's pairing: outer "top" × inner "top, second or skip". 9 fits, 5 of them with a skip;
- outer "top or skip" in the final fit only × inner "top, second or skip": 36 fits;
- outer "top or skip" in the final fit only × inner "top or skip": 16 fits.

**Forms** for each option:

1. **Explicit fits:** a separate fit per combination, each with its own pattern's set. These are the other agent's
   stored fits (`eval/cmb_AAAA_OT_BRGBL_{set}_finalskip.npz`).
2. **Closed-form removals for the choice and the estimate:**
   - the four base fits are computed with their sets: outer top, and inner top or second on each of the two inner pair
     surfaces;
   - every combination with skips comes from its base, which is the same combination with each skip replaced by the top
     cluster;
   - the base fits are recomputed here and checked against the stored ones.
3. **Closed-form removals for the choice, the explicit fit's estimate for the kept combination.** A diagnostic that
   separates the choice from the estimate. In hardware it would add a serial fit after the choice.
4. **Sum of the one-surface removals:** for a set R, the Δχ² and Δd are taken as the sums over R's surfaces. This is an
   approximation that would store constants for single surfaces only, the narrowest memory, and is reported as a
   diagnostic.

**Code check:** with the model's per-track sets (no table), the closed form against an explicit fit, for three
combinations on all tracks:
- one inner surface removed;
- one outer surface removed;
- all four pair surfaces removed.
They should agree to rounding: relative difference ≤ 1e-6 in d and χ².

### A3. Measured

**Per removal class** (one inner surface, two inner, one outer, two outer, outer and inner together; by number of
surfaces removed, 1 to 4), form 2 against form 1, over all fits of that class:
- |Δd|: median, 95 % and 99 % points per parameter (d0 and z0 in µm, 1/R in 1e-5/cm, φ0 in mrad, tan λ in 1e-3);
- |Δχ²|: median, 95 % and 99 % points;
- the share of fits with |Δχ²| > 10, a tenth of the price;
- split by whether the explicit fit sits on a model-computed set.

**The choice:** the share of tracks whose kept combination differs between form 2 and form 1, by class.

**The resolution columns** (TTbar, H→ττ, combined):
- prompt z0 core and 95 % width, b/c-daughter d0, prompt d0, displaced d0, displaced not b/c d0;
- prompt 1/R, φ0 and tan λ cores;
- errors from 200 event-bootstrap draws (seed 7, `combi.evaluate2`);
- paired differences of forms 2, 3 and 4 against form 1, and of each form against today's pairing.

**The reading (declared):**
- For each option, form 2 is equivalent to form 1 if none of the five decision columns differs by more than 2 paired
  errors on the combined test files. The five columns are b/c-daughter d0, prompt z0 core, prompt z0 95 % width,
  displaced d0 and prompt d0.
- Otherwise the columns where it is better or worse are named.
- This is the answer to "can the skips be done inside the fit". It selects nothing.

### A4. Cost [E]

The basis is the other agent's: per pipeline, at the largest pattern k = 8 (16 coordinates). Its counts for the
explicit forms are used as they are: fit 10 k, χ² (2k)² + 2k, and its UltraRAM rule (72-bit words per set, 4,096 sets
per UltraRAM).

**For the closed form:**
- the four base fits in the shared form;
- per removal of r surfaces:
  - Δχ² from the products of z over the up to 8 pair coordinates, formed once per base and shared by the removal sets;
  - Δd: 10 r multiplications.
- **Two layouts:**
  - every combination's estimate in parallel: more DSPs, no added clocks after the choice;
  - Δχ² for every combination, and the kept combination's estimate after the choice: fewer DSPs, a few added clocks.
- **Stored constants per set:**
  - (P_RR)⁻¹ and K_R (P_RR)⁻¹ for each removal set used;
  - or only the single-surface ones (form 4).
- **UltraRAM:** words per set × the depth of the base fits' set memory. The depth is the number of sets the base fits
  address, counted in the run.
- **Clocks at 360 MHz:** the added multiply and adder levels. Every layout is fixed latency, with no queue and no
  iteration.
- **LUTs:** the choice logic (the same number of combinations) and the muxes.
- **Units** per VP1802 and per VU13P on the consolidated budget's units-per-board basis.

**The second's ladder bit.** Where a second sits on the other ladder of a barrel surface, its base fit addresses a
different set. Each base fit uses the set the table returns for it. The share of tracks where the four base fits do not
share one set is reported (minor); the cost assumes one set per track.

### A5. Desk note (not measured)

Soft alternatives, with their latency cost and whether they are worth measuring:
- per-cluster weights in the style of deterministic annealing;
- a single robust reweighting step.

The note is written with the results.

## Part B. How much of the outer-skip gain needs step 1 rerun

### B1. Forms (inner "top, second or skip" and inner "top or skip"; price 100)

- today's pairing;
- outer "top or skip" in the final fit only, with explicit fits (the other agent's);
- the same with closed-form removals (Part A, form 2);
- outer "top or skip" with step 1 rerun (the other agent's per-combination files `o00`, `o02`, `o20`, `o22`).

**Reported:**
- the share of the step-1-rerun gain kept: (today − form) / (today − step-1-rerun form), per column, with a paired
  bootstrap error;
- quoted only where the step-1-rerun gain is beyond 2 paired errors;
- on validation and on test.

### B2. Mechanisms (truth for evaluation only; no choice is made from them)

**Per track and inner surface,** under today's step 1 and under each step 1 with an outer skip (02, 20, 22), whether:
- the track has an own cluster on the surface;
- it is in the narrowed window;
- it is in a slot, and its rank by the prompt step-2 score;
- it is offered to the final fit: it is the top choice at or above 0.1 or, on an inner pair surface, the second.

The candidates are rebuilt as `combi.recand` does and scored with the prompt step-2 ranker.

**Tracks whose kept estimates differ** between the step-1-rerun form and the final-fit-only form (inner "top, second or
skip"), grouped by the first match:

1. **Window or slots:** the rerun form keeps an own inner cluster that the final-fit-only form does not keep, and under
   today's step 1 that cluster is outside the narrowed window or beyond the slots.
2. **Ranking:** the same, but under today's step 1 the cluster is in a slot and is not offered. That is, it ranks below
   the top, or below the second on a pair surface, or the top's score is below 0.1.
3. **Offered but not chosen:** under today's step 1 the own cluster was offered, and the final-fit-only form did not
   keep it.
4. **The other way round:** the final-fit-only form keeps an own inner cluster that the rerun form does not. Split by
   the same three reasons, under the rerun form's step 1.
5. **Other:** the same own inner clusters are kept, and the difference is in the outer choice or in other particles'
   clusters.

**Each group's contribution** is the change in a width when only that group's tracks take the rerun form's estimate,
starting from the final-fit-only form. It is computed for the five decision columns, on validation and test.

**The direct rate.** For tracks whose outer top cluster on a pair surface is, and is not, the track's own: among the
(track, inner surface) pairs with an own cluster, the share offered to the final fit under today's step 1 and under the
step 1 without that outer surface.

### B3. Cheap remedies (only if the step-1 rerun matters)

**Trigger (declared).** The remedies are run only if, on the validation files, the step-1-rerun form beats the
final-fit-only form with explicit fits (both × inner "top, second or skip") beyond 2 paired errors on at least one of
the five decision columns. If not, no remedy is run.

**What each remedy keeps:**
- one cluster fetch: the OT-only window's clusters, fetched once;
- one step-1 fit and one inner candidate list, so one slot store copy;
- the same rankers and tables.

The final fit is outer "top or skip" × inner "top, second or skip" (36) on that one candidate list, at price 100. Outer
skips are counted against today's step-1 top choice. Inner skips are counted against the inner top choice of the
candidate list in use, as in the step-1-rerun form.

1. **The outer cluster checked against the OT-only projection, before step 1.**
   - Each outer pair surface's top cluster gets a χ² of its own against the OT track (the step-1 table's one-surface
     set).
   - A surface whose χ² is above c is left out of step 1; if both are above c, both are left out.
   - The step-1 track without them gives the projection, the narrowed window and the candidates.
2. **The step-1 projection without the worst outer surface.**
   - Today's step 1 is fitted first, then the removal χ² of each outer pair surface (closed form, from the step-1 set).
   - If the larger of the two exceeds c, the projection, window and candidates are those of the step-1 track without
     that surface.
   - That track is evaluated with the step-1 sub-pattern fit, which the step-1-rerun files hold. It differs from the
     closed form only through table averaging, whose size Part A measures for the final fit.
3. **The narrowed window widened to cover both projections.**
   - Applied to tracks where remedy 2's statistic exceeds c.
   - Each inner surface's window half widths grow by the shift between today's projection and the projection without
     the worst outer surface.
   - The centre, the slot order (nearest first within the widened window) and the ranker inputs stay those of today's
     projection.

**Grid:** c in {9.21, 13.8, 25, 50}, the 2-degree-of-freedom χ² at 99 % and 99.9 % plus two looser values. Each
remedy uses the same grid.

**The pick (validation, explicit final fits):**
- a point is admissible if no decision column is worse than the final-fit-only form's by more than 2 paired errors;
- per remedy, the c that minimises the mean over the five decision columns of (remedy / final-fit-only form);
- overall, the remedy with the lowest such mean.

**Test:** each remedy at its validation pick, against today's pairing, the final-fit-only form and the step-1-rerun
form, with paired errors, under:
- the declared rule of `COMBINATORICS_PLAN.md`: better than today beyond 2 paired errors on one decision column, worse
  beyond 2 on none;
- the rule against the final-fit-only form.

The overall pick is also computed in the closed form. Each remedy's cost is given [E].

## What is material, what is minor

**Material (a ruling first):**
- retraining or rebuilding any ranker or table;
- a test number entering a choice;
- changing the options, the removal sets, the price, the trigger, the grid or the pick after a number of this study is
  seen.

**Minor (documented):**
- the code check's tolerance;
- the bootstrap count;
- extra report lines;
- job splitting and lane waits;
- the cost-estimate details;
- the second's ladder-bit share and how it is handled.

## Jobs and run time (declared)

Every job runs on the shared lane, through the other agent's guard lock (`lane_run.sh` pattern), with ≤ 3 threads and
< 1.4 GB. New jobs stop if WDMac free space drops below 5 GB or internal free space below 12 GB.

1. **`skips.py base --set val|test`:**
   - today's step 1 and candidates (`combi.gather`, outer top);
   - the four base fits through a recording table, giving the closed-form removals for every removal set;
   - the code check;
   - about 3 minutes on validation and 5 on test.
2. **`skips.py step1 --set S --outer 00|02|20|22`:**
   - that combination's step 1, the rebuilt candidates and the prompt scores;
   - per-surface own-cluster status for Part B, and the candidate arrays for remedies 1 and 2;
   - about 2-3 minutes each, 8 jobs.
3. **`skips.py evala --set S`:** Part A picks and evaluation, about 2 minutes each.
4. **`skips.py mech --set S`:** Part B, about 2 minutes each.
5. **If triggered:**
   - `skips.py remedy --set val` over the grid: 36 explicit final fits per point, and remedy 3 needs its own candidate
     build;
   - then the test set at the picks;
   - about 40 minutes.

**Total about 1.5 hours of jobs, plus waits for the shared lane.**

**Outputs and code:**
- outputs: `/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/{eval,logs}/skips_AAAA_OT_BRGBL_*`;
- code: `~/smartpixels/scratch_local/br_gbl_skips/skips.py`.

## Addendum, 2026-11-25 10:32 CST (written before any number of this study)

The coordinator relayed the matrix agent's newest result (committed d97b1cf; the section "The outer skip in the final
fit only, and which clusters get dropped" of `TRAINING_STUDY.md`). Its best final-fit-only form is outer "top or skip,
never both" × inner "top, second or skip": 27 final fits, with step 1 and the inner candidates as today. It costs
+3,490 DSPs per unit (12 surface patterns against 4 today), which makes the DSPs bind on the VP1802 (2 units per board
instead of 3).

**Changes, all before any number:**
- **A fourth option in Part A**, compared in all four forms: outer "top or skip, never both" in the final fit only ×
  inner "top, second or skip" (27). The outer combinations are 00, 02 and 20.
- **The cost table leads with this option**, answering the coordinator's question: the DSPs of all single outer
  leave-outs (and the inner ones) from one fit by closed-form removal, against one set and one χ² per surface pattern.
  The selection and resolution changes are the Part A measurements already declared.
- **Part B1** also gives the share kept for this option, against the step-1-rerun form with inner "top, second or skip"
  (the matrix agent's reference for it).
- **Part B2** does not repeat the drag check: the inner top candidate is own 85.9 % against 91.3 %, and the kept outer
  second is own 87.0 % against 88.1 %. It splits the step-1-rerun gain into window or slot contents, step-2 scores and
  the fit, as declared.
- **Part B3 is unchanged**, and its final fit stays the declared 36 combinations.
- **One extra report line (minor):** the removal statistics of A3 for IL3 left out at |η| 1.6-2.0 against elsewhere. The
  matrix agent flagged that region as possibly a wrong measurement error or ladder-bit radius in the tables. It is
  reported only as far as this study's numbers touch it; there is no separate study.

---

# Results (2026-11-25, 10:33-10:58 CST)

All tables in full: `doc-archive/br-gbl/tables_skips_in_the_fit.md` (a copy of
`/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval/skips_AAAA_OT_BRGBL_report.md`). Numbers below are the combined
test files (TTbar 9, 10 + H→ττ 5), 200 event-bootstrap draws, paired errors, unless marked "validation". Nothing was
chosen on a test number. The validation files gave the same picture everywhere (tables file).

## The answer

**The skips can be done inside the fit, exactly.**
- One fit with all clusters gives every skip combination in closed form, from its own coefficient set plus a few
  constants per set. Fixed latency, no iteration.
- The selection and the resolution are the same as with separate sets per pattern: equal within errors on every
  column, and slightly better on some.
- The 27-fit form (outer "top or skip, never both" in the final fit only) costs about 2,490 DSPs per unit with every
  estimate in parallel, or about 1,830 with the kept estimate formed after the choice. That is against 5,830 with
  separate sets, and 2,340 for today. The DSP bind on the VP1802 disappears.
- The "sum of the one-surface removals" shortcut does not work. The surfaces are too correlated.

**Leaving the outer cluster in the search does misdirect it, but only in one place.** Of the step-1-rerun form's extra
gain over the final-fit-only form, the narrowed inner window is almost all of it. The window is centred on a step-1
track pulled by a wrong outer cluster, so the track's own inner cluster falls outside it. Step-2 scores and the final
fit add little.
- **How much of the gain that is:** about a third of the prompt z0 core gain, a third of the prompt d0 gain and a
  quarter to a third of the b/c-daughter d0 gain. None of the 95 % width gain needs it.
- **The cheap remedy:** after step 1, compute in closed form each outer pair surface's removal χ². When the larger one
  exceeds 25, use the step-1 track without that surface as the one projection for the inner search.
  - It recovers all of it within errors: 100-118 % of the step-1-rerun gain on the prompt z0, prompt d0 and
    b/c-daughter d0 cores, 111-113 % on the 95 % width, and 86-97 % (± 27-30 %) on displaced d0.
  - It keeps one fetch, one window, one slot store copy and one ranker instance.
  - Cost: about +72 DSPs per unit [E].

## A1. The code check and the consistency checks

- **Model per-track sets, closed form against an explicit fit:** largest relative difference ≤ 1e-11 in every
  parameter and in χ². Checked on all tracks of every file for one outer surface removed, one inner surface removed,
  and all four pair surfaces removed.
- **Base fits recomputed against the other agent's stored explicit fits:** largest difference 0.013 µm in d0 or z0
  (the stored fits are float32), χ² to 6e-8 relative. The step-1 classes are identical.
- **Every explicit fit's surfaces equal its base fit's minus the removed ones:** 0 exceptions.
- **The four base fits share one ladder code on 92.8 % of tracks.** On 7.2 % a second sits on the other ladder of a
  barrel surface, so its set differs. Each base fit used its own set here, as the explicit fits do. A hardware build
  would fetch that second set, or accept the top's set (minor; not measured).

## A2-A3. Closed-form removals against separate fits per pattern

**Per fit** (every fit with a removal, test; |difference|, median / 95 % / 99 % points). Selected rows; the full split
by set type is in the tables file.

| removed | surfaces | fits | z0, µm | d0, µm | χ² | share \|Δχ²\| > 10 |
|---|---|---|---|---|---|---|
| inner | 1 | 293,088 | 5.7 / 751 / 3,092 | 2 / 162 / 581 | 0.49 / 555 / 3,762 | 24.3 % |
| inner, explicit χ² < 100 | 1 | 213,438 | 2.3 / 225 / 631 | 1.2 / 81 / 237 | 0.24 / 19 / 66 | 8.5 % |
| outer | 1 | 337,278 | 1.4 / 443 / 2,177 | 0.77 / 100 / 348 | 0.2 / 1,711 / 12,973 | 26.7 % |
| outer, explicit χ² < 100 | 1 | 216,818 | 0.67 / 85 / 273 | 0.39 / 31 / 90 | 0.09 / 9.2 / 41 | 4.6 % |
| outer | 2 | 117,941 | 1.2 / 400 / 2,007 | 0.72 / 90 / 314 | 0.07 / 370 / 2,575 | 16.7 % |
| outer and inner | 2 | 304,068 | 1.3 / 435 / 2,342 | 0.68 / 118 / 472 | 0.07 / 127 / 1,056 | 13.5 % |
| outer and inner | 3 | 181,172 | 1.2 / 387 / 1,194 | 0.63 / 119 / 303 | 0.02 / 18 / 311 | 6.7 % |
| outer and inner | 4 | 26,006 | 0 / 712 / 1,265 | 0 / 231 / 422 | 0 / 2.6 / 7.5 | 0.7 % |

**What the per-fit table says:**
- The typical fit agrees to about a micron.
- The tails are large. The two forms use different coefficient sets:
  - the explicit sub-pattern set is model-computed for 59-94 % of the outer-skip patterns' tracks;
  - otherwise it is averaged over tracks that really have that pattern;
  - the closed form uses the base set, averaged over tracks that had the cluster.
- The tails sit in fits with wrong clusters left in, which are not kept. Among fits with χ² below the price, the
  |Δχ²| > 10 share is 3-9 %.

**The choice:** the kept combination differs on 0.34 % of tracks (today's pairing), 0.40 % (27), 0.43 % (36) and
0.42 % (16). It is 1.0-1.1 % for displaced tracks that are not b/c daughters, and 0.07-0.36 % for prompt tracks and
b/c daughters.

**The resolution** (test; change against the same option's explicit fits ± paired error, µm):

| option | form | prompt z0 core | prompt z0 95 % | b/c d0 | prompt d0 | displaced d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|---|
| today: outer top × inner top, second or skip | explicit fits | 92.1 | 1194 | 21.9 | 38.2 | 554 | 1372 |
| | closed-form removals | −0.09 ± 0.10 | −18 ± 15 | −0.12 ± 0.21 | **−0.09 ± 0.04** | −6 ± 8 | −10 ± 11 |
| | sum of the one-surface removals | +2.79 ± 0.27 | +655 ± 60 | +0.94 ± 0.46 | +0.76 ± 0.09 | +99 ± 28 | +115 ± 48 |
| outer top or skip, never both, in the final fit only × inner top, second or skip (27) | explicit fits | 90.6 | 813 | 21.1 | 37.7 | 507 | 1262 |
| | closed-form removals | −0.07 ± 0.12 | +0 ± 6 | −0.07 ± 0.20 | −0.06 ± 0.04 | −5 ± 6 | −13 ± 15 |
| | closed-form choice, explicit estimate | −0.01 ± 0.08 | +6 ± 5 | +0.00 ± 0.00 | +0.02 ± 0.03 | −3 ± 5 | +0 ± 8 |
| | sum of the one-surface removals | +82 ± 3 | +10,898 ± 182 | +11.4 ± 2.3 | +17.7 ± 0.5 | +461 ± 44 | +530 ± 84 |
| outer top or skip in the final fit only × inner top, second or skip (36) | explicit fits | 90.6 | 808 | 21.1 | 37.7 | 507 | 1266 |
| | closed-form removals | −0.07 ± 0.13 | +2 ± 6 | −0.07 ± 0.20 | −0.06 ± 0.04 | −5 ± 6 | −22 ± 15 |
| outer top or skip in the final fit only × inner top or skip (16) | explicit fits | 92.3 | 836 | 21.9 | 38.4 | 523 | 1280 |
| | closed-form removals | −0.12 ± 0.14 | −6 ± 7 | +0.07 ± 0.24 | −0.09 ± 0.05 | −3 ± 7 | −15 ± 16 |

**The declared reading** (combined test; five decision columns):
- the closed form is **equivalent** to the explicit fits for the 27-, 36- and 16-fit options, and equivalent or
  better for today's pairing (prompt d0 −0.09 ± 0.04; on validation b/c d0);
- "closed-form choice, explicit estimate" is equivalent everywhere;
- the sum of the one-surface removals is **worse** on all five columns for every option.

The sum fails because the removal statistics of two surfaces are strongly correlated: the same track parameters and
the multiple scattering couple them. The double-removal block (P_RR)⁻¹ is needed.

**IL3 at the end of the barrel** (the matrix agent's flag; an extra line, no separate study).
- In the 27-fit option, at |η| 1.6-2.0, IL3 is left out on 54 % of the 192 matched test tracks with IL3 in the outer
  pair, 93 % of them own clusters. That is the same with the closed form, which uses the full-pattern set, never the
  "without IL3" set: 54 %, 93 % own.
- Elsewhere IL3 is left out on 1.4 % of tracks, 38 % own.
- So the sub-pattern sets are not the cause. The full fit itself finds the own IL3 cluster inconsistent: its outlier
  statistic is above 100 on half of these tracks.
- That points at the full-pattern sets or the measurement model for IL3 there: the v (z) error of long, shallow-angle
  clusters at the barrel end, or the ladder-bit radius used for the model sets.
- Not checked further.

## A4. Cost [E]

**Basis.** The combinatorics study's: per pipeline at the largest pattern k = 8, one multiplication = one DSP, step 1
(20) and the projection update (40) per pipeline, 2 pipelines per unit. For the closed form:

| piece | formula |
|---|---|
| base fit | d = K x, z = P x and χ² = x·z: 352 |
| a second on one surface | ΔK x, ΔP x and χ²: 58 |
| a second on two surfaces | 100 |
| products of z over the pair coordinates a base's removals use | once per base fit |
| each removal set R of r surfaces | Δχ²_R = Σ B_ij z_i z_j with B_R = (P_RR)⁻¹, (2r)(2r+1)/2; Δd_R = G_R z_R with G_R = K_R B_R, 10 r |

Code: `scratch_local/br_gbl_skips/cost_skips.py`; output `eval/skips_AAAA_OT_BRGBL_cost.json`.

| option | separate sets (explicit) | closed form, every estimate in parallel | closed form, kept estimate after the choice (G_R stored) | removal sets per track (largest, surfaces) |
|---|---|---|---|---|
| today: outer top × inner top, second or skip | 2,344 | 1,452 | 1,372 | 5 (2) |
| **outer top or skip, never both, final fit only × inner top, second or skip (27)** | **5,832** | **2,488** | **1,828** | 23 (3) |
| outer top or skip, final fit only × inner top, second or skip (36) | 7,160 | 3,288 | 2,168 | 32 (4) |
| outer top or skip, final fit only × inner top or skip (16) | 7,160 | 1,920 | 1,360 | 15 (4) |

(DSPs per unit, with step 1 and the projection.)

**Coefficient memory** (UltraRAM per pair of pipelines; the base fits address 4,984 sets in validation and test
together, at most 6 surfaces, so one memory 2 × 4,096 deep):

| option | separate sets (one memory per pattern class) | closed form, one memory with B_R and G_R | closed form, one memory with B_R only (G_R formed after the choice, +(2r)² multiplications) |
|---|---|---|---|
| today | 143 | 98 | 78 |
| 27 | 299 | 222 | 122 |
| 36 | 352 | 326 | 166 |
| 16 | 352 | 326 | 166 |

**Clocks at 360 MHz [E]**, against the explicit form's final fit and choice (34-42 for 27):
- every estimate in parallel: Δχ² needs one more multiply stage and about one more adder level than χ² = x·z, so about
  +5 clocks, 39-47;
- the kept estimate after the choice: a mux and one more multiply and adder tree, about +9-11 clocks, 43-53;
- either is fixed latency, with no queue and no iteration.

**LUTs [E]:** the same number of combinations is compared (27: 5 levels), so the choice logic is as in the explicit
count (about 30k per unit for 27). The 12 per-pattern set lookups become one. There are no extra forests, fetches or
store copies.

**Units per board [E]** (the consolidated budget's basis as used in `TRAINING_STUDY.md`):
- **VP1802, 3 units on 4 pipelines.** The 27-fit closed form changes the final-fit DSPs per pipeline from 1,112
  (today) to 1,184 (parallel) or 854 (after the choice):
  - DSPs 49-55 % or 40-46 %, against 47-53 % today and 96-102 % with separate sets;
  - **3 units per board hold** (54 boards);
  - with remedy 2 (+36 per pipeline): 50-56 % or 41-47 %.
- **VU13P:** 2 units on 3 pipelines at 51-54 % DSPs (against 92-95 %). LUTs bind as today, so 1 unit, 2 at the lower
  estimates.

## A5. Desk note: soft weights instead of hard skips (not measured)

**Deterministic annealing** (per-cluster weights w = exp(−χ²_s/2T) / (exp(−χ²_s/2T) + exp(−c/2T)) over a falling T):
- **Every step is a refit with new weights,** and fractional weights are not in any fixed table. A step needs either a
  fresh inversion per track (16 × 16 at k = 8: of order 1,000 DSPs and 30+ clocks) or, for the pair surfaces only, a
  Woodbury update with weight-dependent inverses up to 8 × 8.
- **The latency:** typical schedules use 3-5 steps, each about one fit latency (15-18 clocks) plus the weight lookup.
  That is +50-100 clocks serial, or DSPs × 3-5 unrolled.
- **The hard closed-form choice is its low-temperature limit,** with the cut at the price.
- **Verdict:** outside the latency budget; not worth measuring.

**One robust reweighting step:**
- From the full fit, each pair surface's outlier statistic is already there (the closed form).
- Set a weight per surface, for example w = min(1, c / statistic), and apply one closed-form update. For one surface
  the update is exact: d(w) = d − K_s (Δ⁻¹ + P_ss)⁻¹ z_s, with Δ the added variance.
- **Cost:** one inverse of a 2-by-2 block (a reciprocal) per surface with a fractional weight. Several surfaces need the coupled
  block or an additive approximation, and A3 shows the additive approximation fails badly for removals.
- **Estimate:** about +100-200 DSPs and +10-15 clocks.
- **Expected gain:** small on the cores, where all-own tracks keep w ≈ 1. Possibly something in the 95 % widths and
  displaced tracks, from statistics between about 10 and 100.
- **Whether worth measuring:** only after the hard closed form is adopted, as a short study (validation, then test
  once). It is cheap offline with this machinery. A choice for the physicist, not a recommendation.

## B1. How much of the gain needs step 1 rerun

Share of the step-1-rerun form's gain over today kept; the gain itself in brackets (µm); combined test.

| option | form | prompt z0 core | prompt z0 95 % | b/c d0 | prompt d0 | displaced d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|---|
| step-1-rerun gain (36) | | [2.48 ± 0.26] | [370 ± 57] | [1.05 ± 0.50] | [0.73 ± 0.09] | [55 ± 20] | [141 ± 43] |
| 27, final fit only | explicit fits | 63 ± 6 % | 103 ± 3 % | 68 ± 18 % | 62 ± 7 % | 86 ± 25 % | 77 ± 21 % |
| 27, final fit only | closed-form removals | 65 ± 8 % | 103 ± 3 % | 75 ± 21 % | 70 ± 7 % | 95 ± 26 % | 86 ± 24 % |
| 36, final fit only | explicit fits | 64 ± 6 % | 105 ± 3 % | 68 ± 18 % | 63 ± 7 % | 86 ± 25 % | 75 ± 23 % |
| 36, final fit only | closed-form removals | 66 ± 8 % | 104 ± 3 % | 75 ± 21 % | 71 ± 7 % | 95 ± 25 % | 90 ± 25 % |

**What the step-1 rerun adds.** The final-fit-only form keeps about two thirds of the core gains and all of the 95 %
width gain. The rerun adds the remaining third on prompt z0 (+0.9 µm), prompt d0 (+0.3 µm) and b/c-daughter d0
(+0.3 µm). The 16-fit option's core gains are within 2 errors on prompt z0 and b/c d0, so no share is quoted there.

**The remedy trigger** (validation, the step-1-rerun form against the final-fit-only form, both × inner top, second or
skip; the declared rule):
- prompt z0 core −0.93 ± 0.29, beyond 2 errors;
- prompt d0 −0.26 ± 0.09, beyond 2 errors;
- b/c d0 −0.22 ± 0.43;
- prompt z0 95 % −17 ± 16;
- displaced d0 −5 ± 22.

**Triggered.**

## B2. Where the misdirection is (truth for evaluation only)

The step-1-rerun form and the final-fit-only form (× inner "top, second or skip") keep different estimates on 1,290
test tracks. Contribution = the change in the final-fit-only form's width when only that group takes the rerun form's
estimate. The number of class tracks is in brackets.

| group | tracks | prompt z0 core, 95 % | b/c d0 | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| **window or slots: own inner cluster outside today's narrowed window** | 235 | **−1.09, −42 (201)** | **−0.51 (24)** | **−0.28 (201)** | −18 (34) |
| window or slots: own in the window, not in a slot | 51 | −0.16, −10 (48) | +0.00 (1) | −0.07 (48) | −0.2 (3) |
| ranking: own in a slot, not offered (step-2 score) | 78 | −0.10, −5 (70) | −0.03 (1) | −0.07 (70) | −8 (8) |
| offered but not chosen (the final fit) | 15 | +0.02, −2 (13) | −0.03 (1) | −0.01 (13) | −3 (2) |
| other way round: own outside the rerun's window or slots | 106 | +0.17, +40 (98) | −0.01 (2) | +0.05 (98) | +4 (8) |
| other way round: own in a slot, not offered | 74 | +0.12, +19 (63) | +0.01 (3) | +0.03 (63) | +8 (11) |
| other way round: offered but not chosen | 49 | +0.11, +17 (44) | +0.00 (1) | +0.02 (44) | +2 (5) |
| other: the same own inner clusters kept | 682 | +0.08, +5 (288) | −0.01 (13) | +0.04 (288) | −2 (324) |
| all differing tracks | 1,290 | −0.90, +17 | −0.34 | −0.27 | −8 |

Validation gives the same ranking: window −1.30, −0.56, −0.32; ranking −0.08; offered but not chosen −0.01.

**The direct rate** (test; among (track, inner surface) pairs with an own cluster, the share offered to the final fit):

| outer pair surface, its top cluster | tracks | offered, today's step 1 | offered, step 1 without that surface | in a slot, today / without |
|---|---|---|---|---|
| first, own | 37,470 | 98.7 % | 96.2 % | 99.0 / 98.6 % |
| first, not own | 1,904 | **31.1 %** | **51.3 %** | 45.1 / 62.6 % |
| second, own | 27,287 | 98.8 % | 99.1 % | 98.9 / 99.7 % |
| second, not own | 708 | **37.8 %** | **75.3 %** | 46.7 / 84.5 % |

**Reading:**
- When the outer top cluster is wrong (about 5 % of tracks on the first pair surface), today's step 1 offers the own
  inner cluster on only a third of the surfaces.
- Mostly that is because the narrowed window, centred on the pulled step-1 track, no longer contains it.
- Step-2 scores are a small part of the loss, and the final fit's own choice almost none of it.
- This splits the matrix agent's drag check (inner top candidate own 85.9 % against 91.3 % after an outer second) into
  its parts. Only the window part is large.

## B3. Cheap remedies

All keep one cluster fetch, one step-1 fit, one window and one slot list. The final fit is the declared 36
combinations. The 27-fit final fit on the same candidates is an extra line, test only, no choice.

**Validation picks** (mean ratio of the five decision columns to the final-fit-only form; admissible = no decision
column worse beyond 2 errors):

| remedy | c (validation) | mean ratio |
|---|---|---|
| 1. outer cluster checked against the OT-only projection before step 1 | 25 (9.21 and 13.8 not admissible) | 0.994 |
| **2. step-1 projection without the worst outer surface** | **25** | **0.971 (overall pick)** |
| 3. narrowed window widened to cover both projections | 13.8 | 0.975 |

The full grids are in `eval/skips_AAAA_OT_BRGBL_remedy_picks.json`.

**Test, at the validation picks** (value; change against the final-fit-only form with the same final fit ± paired
error, µm):

| remedy, final fit, form | prompt z0 core | prompt z0 95 % | b/c d0 | prompt d0 | displaced d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|
| (reference) final fit only, 36, explicit | 90.6 | 808 | 21.1 | 37.7 | 507 | 1266 |
| (reference) step 1 rerun, 36 | 89.7 | 825 | 20.8 | 37.5 | 499 | 1230 |
| 1, 36, explicit | 90.6 (+0.06 ± 0.07) | 813 (+5 ± 5) | 21.1 (−0.07 ± 0.17) | 37.7 (−0.04 ± 0.02) | 511 (+3 ± 8) | 1252 (−14 ± 21) |
| **2, 36, explicit (the declared form)** | **89.3 (−1.26 ± 0.18)** | **778 (−30 ± 10)** | 20.8 (−0.37 ± 0.33) | **37.4 (−0.29 ± 0.06)** | 507 (−0 ± 11) | 1220 (−46 ± 28) |
| 2, 36, closed form | 89.2 (−1.38 ± 0.21) | 781 (−26 ± 11) | 20.8 (−0.36 ± 0.36) | 37.4 (−0.37 ± 0.07) | 500 (−7 ± 13) | 1208 (−57 ± 29) |
| 2, 27, explicit (against 27 explicit) | 89.3 (−1.26 ± 0.18) | 781 (−32 ± 11) | 20.9 (−0.27 ± 0.30) | 37.4 (−0.29 ± 0.06) | 507 (+0 ± 11) | 1231 (−32 ± 27) |
| **2, 27, closed form (against 27 explicit)** | **89.2 (−1.37 ± 0.21)** | **784 (−29 ± 12)** | 20.8 (−0.34 ± 0.35) | **37.4 (−0.36 ± 0.07)** | 501 (−6 ± 12) | 1213 (−49 ± 27) |
| 3, 36, explicit | 89.7 (−0.92 ± 0.15) | 755 (−53 ± 11) | 21.0 (−0.19 ± 0.21) | 37.5 (−0.23 ± 0.05) | 499 (−8 ± 10) | 1258 (−8 ± 27) |

**Against today's pairing,** remedy 2 with the 27-fit closed form gives:
- prompt z0 −2.92 ± 0.29 µm;
- 95 % width −410 ± 61;
- b/c-daughter d0 −1.06 ± 0.51;
- prompt d0 −0.81 ± 0.10;
- displaced d0 −53 ± 20;
- displaced not b/c −159 ± 41.

The declared form (36, explicit) is better than today beyond 2 paired errors on all five decision columns and worse on
none. It is better than the final-fit-only form beyond 2 errors on prompt z0 core, 95 % width and prompt d0, and worse
on none.

**Against the step-1-rerun form,** remedy 2 is:
- better on prompt z0 core (−0.36 ± 0.16 explicit, −0.44 ± 0.18 in the 27-fit closed form) and on the 95 % width
  (−47 ± 13);
- equal on b/c-daughter d0 and prompt d0;
- equal within errors on displaced d0 (+8 ± 13 explicit, +2 ± 14 closed form).

Share of the step-1-rerun gain kept:

| form | prompt z0 | prompt z0 95 % | b/c d0 | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| remedy 2, 36, explicit | 114 ± 8 % | 113 ± 4 % | 103 ± 18 % | 103 ± 7 % | 86 ± 27 % |
| remedy 2, 27, closed form | 118 ± 9 % | 111 ± 4 % | 100 ± 21 % | 111 ± 8 % | 97 ± 30 % |

TTbar and H→ττ separately agree in sign and size. In H→ττ, remedy 2's displaced d0 is +45 ± 52 against the rerun
form: 260 tracks, within errors.

**Remedy 3** recovers the core less well (prompt z0 core −0.92), but gives the best 95 % width (755). Remedy 1 (the
check against the OT-only projection) recovers nothing: the OT-only projection is too broad to tell a wrong outer
cluster.

**Costs [E]** (per pipeline; one fetch, one store copy and one ranker instance in each):

| remedy | DSPs per pipeline | memory | clocks at 360 MHz |
|---|---|---|---|
| 2 | about +36: Δχ² of the 2 outer pair surfaces from the step-1 fit's z and the downdated step-1 estimate | +26 numbers per step-1 set | about +8-12 between step 1 and the projection |
| 3 | about +80: the same, plus the projection shift at the 4 inner surfaces | — | about +10-14 |
| 1 | about +10 | a small one-surface table | — |

Remedy 3's widened windows hold about twice the clusters (26 against 13 per surface on average) for the 4.5 % of
tracks widened, with the same slots.

**Declared caveat.** For the moved tracks the projection is the step-1 sub-pattern fit, the rerun's step-1 files. A
hardware build would use the closed form on the step-1 set. A3 measured that difference for the final fit (equivalent),
not for step 1.

## Deviations (all minor, documented)

1. **The base job ran per file and was merged in set order,** for memory: the whole validation set peaked at 1.20 GB,
   so test would not have fitted. The merged file was checked against the stored fits.
2. **The first validation remedy job was killed at 1.445 GB** (copies kept between grid points). It was rerun after
   the fix, with the same declared content.
3. **A second validation rerun was killed at 1.434 GB.** That rerun only added the extra 27-fit remedy lines. So those
   lines exist on test only. The validation picks come from the declared 36-fit form and did not change.
4. **Extra report lines:**
   - removal statistics split into "no coordinate left" and "explicit χ² below 100";
   - the IL3 line;
   - the remedies with the 27-fit final fit;
   - remedy closed-form lines.
5. **The ladder-bit share of the base fits (7.2 %),** handled with each base fit's own set.

No material deviation. The plan was not edited after the first number, apart from the 10:32 addendum, which was
written before any number.

## Choices for the physicist

1. **Replace the separate per-pattern sets by closed-form removals from one full fit.**
   - For the 27-fit form, or for today's pairing, which it also makes cheaper (1,452 against 2,344 DSPs per unit).
   - The alternative is the separate sets (5,832 for 27; 2 units per VP1802 at the upper estimate).
   - What it trades: the per-fit numbers differ in the tails because the sets differ. The kept combination changes on
     0.4 % of tracks, and the resolution is unchanged within errors.
2. **Which closed-form layout:**
   - every estimate in parallel: 2,488 DSPs per unit for 27, about +5 clocks, 222 UltraRAM;
   - or the kept estimate after the choice: 1,828 DSPs, about +9-11 clocks, 122 UltraRAM if only (P_RR)⁻¹ is stored.
3. **Add remedy 2 (the step-1 projection without the worst outer surface when its removal χ² > 25).**
   - It recovers all of the step-1-rerun gain for about +72 DSPs per unit and about +8-12 clocks, with one fetch, one
     window and one store copy.
   - The alternative is the final fit only (two thirds of the core gain) or the step-1 rerun (all of it, at 9,360 DSPs
     and 4 step-2 instances).
   - What it trades: a few clocks before the inner search. The validation-picked c = 25 was the best of 4 grid values.
4. **The IL3 barrel-end region** (|η| 1.6-2.0, about 1 in 250 tracks): the full fit rejects own IL3 clusters there.
   Whether to look at the measurement error or the ladder-bit radius of the sets there is a separate question; I did
   not start it.
5. **Soft weights:** a short offline study of one robust reweighting step is possible. I do not recommend it before
   choice 1 is settled.

## Files

- **Code** (`~/smartpixels/scratch_local/br_gbl_skips/`):
  - `skips.py` (base, merge, step1, evala, mech, wide, remedy, evalr);
  - `skips_report.py`;
  - `cost_skips.py`;
  - `run_skips.sh`.
- **Outputs** (`/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval/`):
  - `skips_AAAA_OT_BRGBL_{val,test}_base.npz` (closed-form removals for every pair-surface subset, per base fit);
  - `..._step1_o{00,02,20,22}.npz`, `..._wide.npz`, `..._remedy.npz`;
  - `..._evala_*.json`, `..._mech_*.json`, `..._evalr_*.json`, `..._remedy_picks.json`, `..._cost.json`;
  - `..._report.md`.
- **Logs:** `/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/logs/` (the frozen plan copy, `jobs.log`, `run.log`).

---

# BUILD: the adopted chain as the new reference chain (plan, written 2026-11-25 14:53 CST, before any number of it)

The physicist's go-ahead (2026-11-25): "1. go ahead" (stages 4 and 7 as described in `ALGORITHM.md`, with the open
check, the validation numbers and the −1 rule) and "4. We need to take extreme care in adding additional latency, we are
near the threshold". Not in scope: retraining the inner forests, the IL3 barrel end, pair ranking, window sizes.

## What is built (Python, the reported chain's code, nothing retrained, no table rebuilt)

- **Code:** `scratch_local/br_gbl_skips/adopted_chain.py`. It imports `brgbl_chain.py` (model, coefficient tables and
  the per-track output layout) and uses the study's existing step-1 table (`eval/cmb_AAAA_OT_BRGBL_tables.pkl`, `T1`).
- **Stages 1-3** as today: the stored outer selection (`sel_rkmx_out_d3_n50c_*`), the step-1 fit recomputed with the
  step-1 table through a recorder, and checked against the stored step-1 files.
- **Stage 4 by subtraction:** for each kept outer cluster, its removal χ² from the step-1 fit's set. If the larger one
  is strictly above 25:
  - with 2 outer clusters, the projection is the step-1 track minus that cluster's subtraction, the χ² input is
    χ² − removal χ², and the number of outer clusters is 1, so the narrowed-window values for 1 are used;
  - with 1 outer cluster, the projection is the OT track, the number of outer clusters is 0, so the OT-only 98 % window
    is used, and **the step-1 χ² input is −1** (the trained value).
  - Ties go to the first pair surface.
- **Stage 5:** the inner candidates rebuilt for every track from the nano clusters with the projection of stage 4. This
  uses the same code as the combinatorics study's rebuild, and the unchanged tracks are checked against the stored
  candidates.
- **Stage 6:** the stored inner forests, with inputs from the chosen projection.
- **Stage 7 as adopted:**
  - four base fits (inner top or second on the inner pair, outer top), with the final ladder-bit table;
  - each of the 27 combinations' χ² by subtraction;
  - cost = χ² + 100 × (outer and inner skips by choice);
  - ties go to the earlier combination;
  - the winner's parameters by subtraction from its base fit.
- **Outputs, the new reference chain:**
  - Folder: `/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl/chain/AAAA_none_rkmx_out_d3_n50c_adopted/`.
  - Format: per role file, `<sample>_f<NN>.npz`, with the keys of today's `tracks_BRGBL` (`brgbl_chain.one_file`),
    plus `model_constants.npz` and a meta file.
  - The track-MVA input code reads it with `--ranker rkmx_out_d3_n50c_adopted`. Today's folder stays untouched.
  - Changed meanings (stated in the meta file):
    - `kept_comb` is 0-26 (9 × outer combination + inner combination);
    - `nskip` counts outer and inner skips by choice;
    - `chi2` is the subtraction χ².
  - Extra keys: `check_fired`, `check_surface`, `nouter_proj`, `chi2_proj`.
  - `sig_fix`, `var_tab` and `cxx_tab` keep today's definition: the kept surface pattern's own coefficient set. The
    parameters come from the subtraction on the base set. This is a declared approximation, minor.
- **Estimated size:** about 100 MB for the chain folder (today's is 98 MB) plus about 30 MB of check files. That is
  well under the 1.5 GB limit.

## The open check (declared before any number)

Stage 4 by subtraction (the adopted form) against stage 4 by the explicit step-1 refit without that surface (as
evaluated in the study). Both are run in the same job on the same tracks. Reported on the tracks where the check fires:

- the projection: |difference| per parameter (median, 95 % and 99 % points), and the χ² input;
- the inner candidates and slots: the share of (track, inner surface) pairs with identical slot lists (the same
  clusters in the same order) and identical window counts;
- the step-2 scores: the share with identical top and second choices, and the |score difference| of the top choice;
- the final resolution on the five decision columns (b/c-daughter d0, prompt z0 core, prompt z0 95 % width,
  displaced d0, prompt d0), paired, 200 event-bootstrap draws.

**The reading (declared):** the subtraction form is **equivalent** if none of the five decision columns differs from
the explicit-refit form by more than 2 paired errors on the **combined validation files**. Test is reported for
information. Otherwise the differing columns are named and the physicist decides.

## Validation and test numbers of the full adopted chain (declared)

- Against today's chain (`AAAA_none_rkmx_out_d3_n50c`: outer top × inner top, second or skip, separate sets), on the
  five decision columns plus displaced-not-b/c d0. Paired, 200 event-bootstrap draws (seed 7). TTbar, H→ττ and
  combined.
- **Validation is primary, test for reporting only.** The rule of `COMBINATORICS_PLAN.md` (better beyond 2 paired
  errors on one decision column, worse beyond 2 on none) is stated for both. Nothing is chosen.

## Checks (declared)

- the recomputed step-1 track equals the stored one;
- on tracks where the check does not fire, the rebuilt inner choices equal today's stored ones (share reported);
- on those tracks, the adopted final estimate equals this study's 27-combination subtraction form (`fs27|c` of
  `evala`).

## Cost and latency [E] (declared basis)

Per pipeline, at 360 MHz:
- **Clocks:** one multiply stage = 3 clocks; one adder level, compare or mux = 1 clock.
- **DSPs:** one multiplication = one DSP, at the largest pattern k = 8, step 1 at m = 4 coordinates.

For each arrangement I give its DSPs and the clocks it adds to the end-to-end path (OT track in, parameters out),
against today's chain:
- **Stage 7:**
  - every combination's parameters in parallel;
  - the winner's only, with K_R (P_RR)⁻¹ stored;
  - the winner's only, with K_R (P_RR)⁻¹ formed after the choice.
- **Stage 4:**
  - the serial subtraction;
  - the three projection tracks in parallel with the removal χ², then a mux;
  - arrangements that take stage 4 off the serial path. Candidates:
    - the without-surface tracks and removal χ² stored as direct linear and quadratic forms of the measurements, so
      they are ready with the step-1 fit;
    - projecting all three tracks and muxing after the projection.

## Material and minor

- **Material** (a ruling first): any retraining, table or window change; changing the 25, the −1 rule, the price, the
  combinations or the reading after a number is seen.
- **Minor** (documented): job splitting; tolerances of the checks; the `var_tab` approximation; extra report lines.

## Jobs

On the shared lane, alternating with the reviewer; ≤ 3 threads, < 1.4 GB per job. New jobs stop if WDMac drops below
5 GB.
- `adopted_chain.py --files ...`: 3-4 groups of files, about 2-4 minutes each.
- `adopted_eval.py`: evaluation, about 2 minutes per set.

## BUILD results (2026-11-25, 14:56-15:30 CST)

The adopted chain runs in Python as the new reference chain:
- outputs: `/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl/chain/AAAA_none_rkmx_out_d3_n50c_adopted/`, all 13 role
  files, today's `tracks_BRGBL` keys;
- code: `scratch_local/br_gbl_skips/adopted_chain.py`, evaluated by `adopted_eval.py`;
- check files: `/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/build/`;
- evaluations: `eval/adopted_{val,test}.json`.

**The declared checks, all passed:**
- the recomputed step-1 track equals the stored one on every file (largest difference 0.0);
- the number of outer clusters is identical;
- the coefficient sets are as before (915 final and 367 step-1 sets from training tracks);
- where the outer check does not fire, the rebuilt inner top and second choices equal the stored chain's on 100 % of
  tracks;
- the adopted estimate equals this study's 27-combination subtraction form on 100 % of those tracks (no difference
  > 0.01 µm).

**How often the check fires:** on 2.5 % of validation tracks (2.1 % from 2 → 1, 0.4 % from 1 → 0), on 2.4 % of
test tracks, and on 4,724 of the 193,276 tracks of all 13 files.

**Size and memory:** the chain folder is 99 MB and the check files 18 MB. One job per file peaked at 1.30 GB at
most. Today's folder is untouched.

### The open check: subtraction against the explicit step-1 refit

**Equivalent** by the declared reading. No decision column differs beyond 2 paired errors on the combined validation
files, nor on test.

| combined, adopted (subtraction) minus explicit refit, µm | b/c d0 | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|
| validation | +0.00 ± 0.00 | +0.01 ± 0.03 | +1.0 ± 2.3 | +0.0 ± 0.0 | +0.00 ± 0.01 | +7 ± 12 |
| test | +0.00 ± 0.00 | −0.00 ± 0.03 | −0.9 ± 1.8 | −4.5 ± 3.4 | −0.01 ± 0.01 | −1.7 ± 2.9 |

On the tracks where the check fires (671 validation, 1,093 test), the two forms differ as follows:
- **Projection:** |difference| median / 95 % / 99 % of 1.3 / 48 / 132 µm in d0 and 3.5 / 125 / 390 µm in z0
  (validation; test 1.2 / 55 / 168 and 2.8 / 123 / 289). The step-1 χ² input differs by 0.02 / 0.6 / 2.0.
- **Number of outer clusters:** identical.
- **Crossing decisions:** identical on 99.96-100 %.
- **Slot lists:** identical on 91 % of (track, inner surface) pairs; window counts identical on 93-94 %.
- **Top choice:** identical on 98.2 %; the second on 96.8-96.9 %. The top-choice score differs by 0.000 / 0.03 /
  0.10.
- **Kept estimate:** differs on 3-5 % of these tracks, so on about 0.1 % of all tracks.

### The full adopted chain against today's chain

The adopted chain is better than today's beyond 2 paired errors **on all five decision columns, on validation
(primary) and on test**, and worse on none. Changes against today ± paired error, µm:

| set | sample | b/c d0 | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|---|
| validation | combined | 21.39 (−2.58 ± 0.82) | 91.20 (−2.55 ± 0.37) | 793 (−404 ± 87) | 455 (−60 ± 29) | 38.04 (−0.89 ± 0.13) | 1148 (−207 ± 69) |
| validation | TTbar | 20.87 (−2.34 ± 0.86) | 90.41 (−2.37 ± 0.51) | 831 (−400 ± 103) | 381 (−55 ± 34) | 37.51 (−0.92 ± 0.15) | 1329 (−285 ± 117) |
| validation | H→ττ | — | 93.33 (−2.55 ± 0.81) | 746 (−324 ± 144) | 846 (−56 ± 100) | 38.92 (−0.87 ± 0.18) | 900 (−70 ± 109) |
| test | combined | 20.80 (−1.06 ± 0.51) | 89.22 (−2.92 ± 0.29) | 783 (−411 ± 61) | 497 (−58 ± 21) | 37.37 (−0.82 ± 0.10) | 1211 (−160 ± 41) |
| test | TTbar | 20.87 (−1.00 ± 0.45) | 88.75 (−2.85 ± 0.34) | 782 (−435 ± 72) | 439 (−59 ± 20) | 37.38 (−0.69 ± 0.09) | 1294 (−196 ± 50) |
| test | H→ττ | — | 92.11 (−2.95 ± 0.70) | 791 (−452 ± 142) | 843 (−12 ± 81) | 37.86 (−0.74 ± 0.19) | 867 (−48 ± 86) |

Today's chain, for reference:

| set | b/c d0 | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | displaced, not b/c, d0 |
|---|---|---|---|---|---|---|
| validation combined | 23.97 | 93.74 | 1196 | 515 | 38.93 | 1354 |
| test combined | 21.85 | 92.15 | 1194 | 554 | 38.19 | 1372 |

The 27-combination form without the outer check, on test: 90.52 / 813 / 21.07 / 502 / 37.68 (prompt z0 core, 95 %,
b/c d0, displaced d0, prompt d0). The outer check adds a further −1.3 µm in prompt z0 and −30 in the 95 % width.

### Latency and cost [E]

`ALGORITHM.md`, section 11, gives the full tables. In short, clocks added end to end against today's chain:

| | stage 4 arrangement | stage 7 layout | added clocks | DSPs per unit |
|---|---|---|---|---|
| lowest latency | the three projection tracks from direct forms, all projected, mux after the projection | every combination's parameters in parallel | **+8** | 2,768 |
| | direct forms, mux before the projection | parameters in parallel | +13 | 2,608 |
| as ruled for stage 7 | all three projected | winner only, K_R (P_RR)⁻¹ stored | +16 | 2,108 |
| | serial subtraction | winner only, K_R (P_RR)⁻¹ stored | +31 | 1,872 |

Today's chain uses 2,344 DSPs per unit.

**Deviations (minor):**
- the first ttbar 10 job was stopped by the memory guard, so the combinations are now built on demand; the refactor
  reproduced the first output file key for key;
- `var_tab`, `sig_fix` and `cxx_tab` follow the kept pattern's own set, as declared.
