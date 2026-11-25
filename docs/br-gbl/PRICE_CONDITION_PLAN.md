# Plan: a leave-out price that depends on how displaced the track looks (pre-declared)

> Plain names since 2026-11-25 (see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`); the frozen copies on WDMac keep the wording as declared.

Written 2026-11-24, 21:42-21:45 CST (clock read with `date`), **before any validation-set width of the conditional
forms was computed and before any test-set result of this study was computed or read.** What had been looked at
when this was written: the first-stage quantities on the TRAINING files only (`eval/pcond_explore_rkmx_out_d4_n50c_g.json`),
and consistency checks: the recomputed first stage equals the stored one (largest difference 0.0 cm on all 13 role
files, both rankers); the step-2 choices recomputed from the saved forests equal partb's stored choice files array
for array (50 trees × depth 4: TTbar and H→ττ test; 50 trees × depth 3: TTbar validation).

## Chain and files

- The reported chain: broken-line step 1 and final fit (ladder-bit tables, no disc bits), slots 8 / 4 / 8 / 4, score
  threshold 0.1, high price 100, mixed training. Rankers: **50 trees × depth 4** (`rkmx_out_d4_n50c`, best
  resolution) and **50 trees × depth 3** (`rkmx_out_d3_n50c`, recommended selection). For 50 trees × depth 3 the
  broken-line step-1 chain is built new (step 1, windows, candidates, step-2 forests: training files only, exactly
  as it was built for 50 trees × depth 4).
- Roles (`DRB_SPLIT=mixed`): training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3; **validation TTbar 8 + H→ττ 4 (every
  choice of this study)**; test TTbar 9, 10 + H→ττ 5 (quoted once). TTbar 4, 6 and H→ττ 7, 8 are never read.
- All arrays come from the same per-file tables; alignment by (file, event, track) is asserted in the code.

## The condition (hardware inputs only)

- **Variable: z = |d0₁| / σ₁**, with d0₁ the first-stage fit's d0 (OT seed + up to two outer clusters) and σ₁ the
  first-stage fit's d0 uncertainty **as a table entry**: per step-1 coefficient key (|η| bin of 0.1, 4 pT bins,
  outer-surface pattern, ladder bits of IL3 and IL4), the mean model variance over the training tracks with that key
  (at least 20 tracks; no truth enters, it is the fit model's own variance). A key with fewer than 20 training tracks
  takes the model value for the track (it stands for a model-computed entry, as the coefficient sets do; 1.4-2.0 %
  of tracks). A track without an outer cluster has d0₁ = the OT d0 and σ₁ = the prior's.
- Why this variable (training files only, 50 trees × depth 4): at z ≥ 5 it flags 2.2 % of prompt, 38 % of displaced
  and 22 % of b/c-daughter tracks; at z ≥ 3, 4.3 %, 53 % and 34 %. The tabulated σ₁ is within −15 % / +27 % of the
  per-track model value (5-95 %), and the flagged shares agree with the per-track σ within 1 point (a table with 8 pT
  bins would agree within 0.5 point; the 4-bin key is taken because it rides on the existing step-1 coefficient
  read).
- **Not used**, and why: the first-stage χ² (among tracks with z < 5 it flags only 8 % of displaced at 2.3 % of
  prompt); the OT seed's own |d0| over its prior σ (fewer displaced tracks at the same prompt share: 26 % against
  38 % at about 2 % of prompt); pT as a separate axis (σ₁ already carries it). Never truth, never the track MVAs.

## The forms and their parameters

- **Form 1, inner top, second or skip:** kept combination = lowest χ² + price × (surfaces left empty), with
  **price = P_lo if z ≥ c, else 100**. Grid: c ∈ {2, 3, 4, 5, 6, 8, 10, 15}; P_lo ∈ {0, 4, 9.21, 16, 30, 50}
  (48 points). P_lo = 0 leaves the two innermost used inner surfaces empty for flagged tracks.
- **Form 2, top choice:** the inner score threshold is **t_hi if z ≥ c, else 0.1** (outer surfaces keep 0.1).
  Grid: c as above; t_hi ∈ {0.2, 0.3, 0.5, 0.7, 0.9, no inner cluster} (48 points).
- References on the same tracks: uniform price 100 and uniform price 16 (Form 1); top choice at 0.1 and the top
  choice with the picked t_hi for every track (Form 2); seedlessRefit.

## Tuning (validation only)

- On the **combined validation set** (TTbar 8 + H→ττ 4), 200 event-bootstrap draws, paired:
  - **admissible** = prompt z0 core and b/c-daughter d0 core each within **+1 paired error** of the uniform
    reference (price 100 for Form 1, threshold 0.1 for Form 2) — the study's rule 2;
  - **pick** = the admissible point with the **smallest displaced d0 core**; a tie goes to the larger cut.
- If the pick lies on the edge of the cut grid (2 or 15), the grid is extended once by one step outward (1.5 or 20)
  on the validation set and the rule applied again.
- If no point is admissible, no conditional form is recommended for that ranker and form; the test table then
  carries the references only.
- The pick is written to `eval/pcond_tune_<ranker>_g.json` before the test command runs; the test command reads it
  and changes nothing.

## Success criterion (test files, quoted once; per ranker; Form 1 is the headline)

1. **Prompt protected:**
   - TTbar test: Δ prompt z0 core (conditional − price 100) ≤ +2 paired errors and ≤ +1.0 µm;
   - TTbar test: Δ b/c-daughter d0 core ≤ +2 paired errors;
   - H→ττ test: Δ prompt z0 core ≤ +2 paired errors.
2. **Displaced gain:** on the combined test sample (TTbar + H→ττ), Δ displaced d0 core (conditional − price 100)
   below −2 paired errors, **and** at least half of the uniform price 16's gain on the same tracks
   (Δ_conditional ≤ 0.5 × Δ_16, when Δ_16 < 0).
- **Met** if 1 and 2 hold for both rankers; **partly met** if for one; **not met** otherwise. Form 2 is judged the
  same way against the top choice at 0.1 and the uniform t_hi.

## Deviations

- **Material** (would need a ruling before anything ships): any test file in a choice; a change of the variable,
  the forms, the grids, the admissibility or the pick rule after a test number is seen; truth or a track-MVA output in
  the condition; a change of the reference chain (slots, threshold 0.1, high price 100, tables, forests).
- **Minor** (ship documented, no extra review round): the σ₁ table details (key, the 20-track floor, the fall-back);
  the grid-edge extension above; the bootstrap count; extra report lines; float tolerance in the consistency checks.

## Reported columns

Per sample (TTbar test, H→ττ test, combined): b/c-daughter d0 (prompt d0 in its place for H→ττ, 25 b/c daughters),
prompt z0 core and 95 % width, displaced d0, prompt d0; own cluster kept on IL1, wrong IL1 offers left out, own IL1
top choices dropped; the χ² tail share (kept combination's χ² probability below 1 %, matched tracks); the share of
tracks flagged; paired changes against price 100 and price 16.

## Design for one more candidate (no training)

The final choice is written as an argmin over a list of candidates, each with its fit, its χ², its surfaces left
empty, an optional offset and an optional "exists for this track" mask (`choose_general` in `pricecond.py`). A
second inner ranker's top choice would be one more entry; the price, the condition and the other nine candidates
stay as they are. Not trained, not evaluated.

## Code and outputs

`scratch_local/direct_regression_bdt/pricecond.py` (`s1var`, `choice`, `explore`, `combos`, `tune`, `test`),
`run_pcond_a.sh`; outputs `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/eval/pcond_*`.

## Addendum, 2026-11-24 21:51 CST: one extra line, declared after the 50 trees × depth 4 validation curve

Written after reading the **validation** curve of 50 trees × depth 4 (`logs/pcond_tune_rkmx_out_d4_n50c.log`),
**before** reading the validation curve of 50 trees × depth 3 and before any test number of this study.

- **What the curve shows:** the declared admissibility (prompt z0 within +1 paired error of price 100) admits only
  points whose prompt cost is about zero, because the paired error shrinks with the number of tracks the condition
  touches (0.0-0.2 µm). The declared pick for 50 trees × depth 4 is cut 10, low price 4: displaced d0 −8 ± 18 µm on
  validation, i.e. no gain. Points with a small, measurable prompt cost carry most of the uniform price 16's gain
  (for example cut 5, low price 9.21: prompt z0 +0.4 ± 0.2 µm, displaced d0 −48 ± 24 µm, against price 16's
  +9.0 ± 0.8 and −67 ± 34).
- **The declared pick, rule and success criterion stay as written and give the verdict.**
- **Extra line (reported beside it, labelled "not pre-declared"):** admissible = prompt z0 core within **+0.5 µm** of
  price 100 (half the success criterion's 1.0 µm bound) and b/c-daughter d0 within +1 paired error, on the combined
  validation set; pick = the smallest displaced d0 core; ties to the larger cut. The same for Form 2 against the top
  choice at 0.1. Applied to both rankers the same way. Its test numbers are quoted once, beside the declared pick,
  and judged against the same success criterion, with the label kept.
- Deviation class: an extra report line (minor by the list above); it does not replace the declared pick.
