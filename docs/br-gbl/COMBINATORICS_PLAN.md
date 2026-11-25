# Plan: what inner "top, second or skip" (9) catches, and the full matrix of outer × inner choices (pre-declared)

> Plain names since 2026-11-25 (see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md` and the addendum below); the frozen copies on WDMac keep the wording as declared.

Written 2026-11-25, 07:13-07:16 CST (clock read with `date`), **before any number of this study was computed.** The
physicist's question (2026-11-25): "What is the 3x3 catching that the 2x2 and displaced 2x2 is missing? Also, how much
loss are we taking from using the top-best in the outer layer pairs, for both prompt and displaced? Please study these
by considering more of the combinatorics, including (3x3, 2x2, top-only) x (3x3, 2x2, top-only) also in the outer-2
layers. Please fill in the entire matrix of options for those and the same set on inner-2 layers."

What had been looked at: everything in `DISPLACED_RANKER_PLAN.md`, `DISPLACED_2X2_PLAN.md` and their results
(TRAINING_STUDY.md sections "A second inner-surface ranker trained on displaced tracks" and "Inner top or second with the
displaced ranker"). Nothing of the matrix.

## Configuration (nothing retrained)

- Detector scenario AAAA, both angles, the study's quantization; input tracks `_OT`, output tracks `_BRGBL`.
- The reported chain: broken-line step 1 and final fit (ladder-bit tables, no disc bits), slots outer 8 / 4 / 8 / 4
  and inner 8 / 4 / 8 / 4, score threshold 0.1, common price 100, mixed training.
- Rankers: step-1 (outer) and step-2 (inner) ranker 50 trees × depth 3 (`rkmx_out_d3_n50c`); displaced inner ranker
  20 trees × depth 3 (seed 1, deployed). **None is retrained.** The step-2 rankers were trained on candidates built
  from the outer "top" step 1; in the other outer rows they see inputs from a different step-1 fit. This is declared and
  accepted: the question is what the hardware would do with these forests.
- The fit tables (step-1 and final) and the narrowed-window table are the existing ones (training files only).
- Files (`DRB_SPLIT=mixed`): training files for nothing new; **validation TTbar 8 + H→ττ 4** for the secondary price
  only; **test TTbar 9, 10 + H→ττ 5** for the reported numbers. TTbar 4, 6 and H→ττ 7, 8 are never read. The test
  files were used by the earlier studies; the physicist accepts that; nothing in this study is chosen on them.
- Truth only for labels, the true-own-cluster ceiling rows and columns, and evaluation.

## Part 1. What inner "top, second or skip" (9) catches (diagnosis on the existing outputs; no choice is made from it)

Outer "top" throughout. Inner "top, second or skip" (9) at price 100 against inner "top or second" (4), inner "top or second, plus the displaced ranker's top"
(5) and inner "top or second, plus the displaced ranker's top or second" (8), both at their frozen picks (t_d 0.3, P_d 100). On the test files
(combined, and TTbar and H→ττ where the counts allow), validation as a check:

- tracks where the kept combinations differ, by class: prompt, b/c daughters, displaced not b/c split by production
  radius (1-5 mm, 5-20 mm, 2-5 cm, beyond 5 cm);
- which combination inner "top, second or skip" kept: which of its two varied surfaces it left empty, and whether it used a second;
- truth on each of the two varied inner surfaces: own cluster in a slot ranked 1st, 2nd, or 3rd or lower by the prompt
  ranker's score; own cluster in the window but not in a slot; own cluster on the surface but outside the window; no
  own SmartPixels cluster on the surface;
- fixes / breaks: among the differing tracks, those whose residual inner "top, second or skip" makes smaller (fixes) or larger
  (breaks): prompt z0 for prompt tracks, d0 for b/c daughters and displaced tracks. Each group's contribution to the
  width differences = the other option's width recomputed with that group's estimates swapped to inner "top, second or skip"'s (prompt
  z0 core and 95 % width, b/c-daughter d0 core, displaced d0 core);
- why inner "top, second or skip"'s prompt z0 95 % width is larger than the options built on "top or second": the same swap, by its kept
  combination (empty surface / second / top).

## Part 2. The matrix

### Rows: the outer choice (step 1)

On **the two innermost used outer surfaces** of the step-1 top choice (score ≥ 0.1; order IL3, IL4, ID3, ID4), the
step-1 ranker's best, its second (whatever its score; the best where no second exists), or empty. Any further outer
surface keeps the top choice.

1. **top** (today);
2. **top or second:** best or second on each of the two surfaces (4 outer combinations);
3. **top, second or skip:** best, second or empty on each (9 outer combinations);
4. **true own clusters (ceiling):** on every outer surface the track's own cluster if it is in the step-1 outer slots
   (8 / 4 / 8 / 4), else empty.

**Tracks with fewer than two used outer surfaces:**
- step-1 class 0 (no outer cluster): only the "top" option; every row equals the "top" row;
- class 1: the options apply to the one surface (2 distinct combinations in "top or second", 3 in "top, second or skip"); the rest repeat.

### For each outer combination (as the hardware would do it; nothing retrained)

Refit step 1 (broken-line step-1 table), re-project to the inner surfaces, and rebuild the narrowed window and the
inner candidates: the same window table by step-1 class (number of outer clusters used), centred on that combination's
step-1 track; the same slots 8 / 4 / 8 / 4, nearest first. Then score them with the prompt step-2 ranker and the
displaced ranker.

**How the candidates are rebuilt:** from the stored superset candidate tables (every cluster in the OT-only 98 %
window, up to 64 / 32 / 64 / 32 per inner surface, with its position and direction), recomputing the differences
against the new step-1 track exactly as `partb.cands` does. No nano file is re-read.
- **Check, declared:** for the outer "top" step 1 the rebuilt candidates are compared with the stored ones (validation and
  test files). The matrix uses the rebuilt candidates in every row, including "top", for consistency.
- The pairing outer "top" × inner "top, second or skip" is also reported with the stored candidates (today's reported number); the difference
  is the rebuild error.

### Columns: the inner choice (step 2)

On the two innermost used inner surfaces of that outer combination's inner top choice (score ≥ 0.1):

1. **top;**
2. **top or second** (best / second);
3. **top, second or skip** (best / second / empty);
4. **true own clusters (ceiling):** on every inner surface the own cluster if it is among that outer combination's inner
   candidates in the slots, else empty;
5. **top or second, plus the displaced ranker's top** (5; t_d 0.3, the common price 100: the frozen pick of the follow-up with the displaced ranker for this pairing);
6. **top or second, plus the displaced ranker's top or second** (8; t_d 0.3, price 100; the per-surface empty rule of that follow-up).

The physicist asked for the three choices; **columns 5 and 6 were added by the coordinator**, because the question
names the displaced ranker's top or second ("displaced 2x2"). Columns 4 and row 4 are ceilings, not choices.

### The pick

Over all outer × inner combinations of the pairing (for example 9 × 9 = 81 for outer "top, second or skip" × inner "top, second or skip").

- **Cost:** χ² of the final fit + price × (surfaces left empty by choice).
- **Primary result:** the common price 100.
- **Surfaces left empty by choice:**
  - an outer surface on which the step-1 top choice (≥ 0.1) has a cluster and the outer combination has none;
  - plus an inner surface on which that outer combination's inner top choice (≥ 0.1) has a cluster and the inner
    combination has none.
  This is today's inner definition, applied to the outer surfaces in the same way.
- The true-own-cluster row and column carry no price on their own side.
- Ties go to the earlier candidate, ordered outer (best, best) first, then by (outer, inner) combination in the order
  best, second, empty.

**Secondary result, declared:** one price per pairing, tuned on validation, for the pairings with a skip option. Grid
{30, 50, 100, 200}. Admissible if prompt z0 and b/c-daughter d0 are at most +0.1 µm, and the 95 % width at most 1.05 ×,
of the same pairing at 100. The pick is the smallest displaced d0, counting points within 15 µm as tied and taking the
larger price. Reported beside the primary; not used for the answer.

### Per pairing, reported (test; TTbar, H→ττ, combined; errors from 200 event-bootstrap draws)

- b/c-daughter d0, prompt z0 (core and 95 % width), displaced d0, prompt d0;
- prompt-track 1/R, φ0 and tan λ cores;
- own-cluster fractions on the outer and on the inner surfaces: the share of (track, surface) pairs with an own cluster
  on which the kept cluster is the own one, and the share of kept clusters that are not own;
- the χ² tail share;
- paired differences against **today's pairing (outer "top" × inner "top, second or skip")**.

**Costs per pairing [E]:** fits per track, DSPs (fits and χ² at the largest pattern), LUTs (forest instances: one step-2
ranker and one displaced ranker per outer combination), clocks, per unit; the final tables' basis.

### The direct answer to "how much loss from the outer top choice"

Per inner column, for prompt (z0 core, 95 % width, d0) and displaced (d0) separately, with paired errors:
- outer "top" minus the outer true-own-cluster row;
- outer "top" minus the better of the outer "top or second" and "top, second or skip" rows (a minimum over two rows, stated as such).

## What is material, what changes the recommendation

- **A material difference** is one beyond 2 paired errors.
- **The recommendation (outer "top" × inner "top, second or skip" at price 100) changes only if** a non-ceiling pairing is better than
  today's on one of b/c-daughter d0, prompt z0 core, prompt z0 95 % width, displaced d0 or prompt d0 by more than 2
  paired errors, and not worse than today's by more than 2 paired errors on any other of them. Costs are compared after
  that.
- **Material deviations** (a ruling first): retraining any ranker or table; a test number entering a choice; changing
  the option definitions, the empty count, the price or the criterion after a matrix number is seen.
- **Minor** (documented): rebuild details and its measured mismatch; bootstrap count; extra report lines; the
  cost-estimate details; job splitting and lane waits.

## Run-time estimate (declared before running)

Everything after the tables is one job per outer combination and set, so each job stays under 1.4 GB:
- the tables once (about 1 minute);
- 10 outer variants (the 9 of "top, second or skip", which contain those of "top or second" and "top", plus the true-own-cluster row) × 2 sets;
- each job: step-1 refit, candidate rebuild, scoring, and 14 inner fits (the 9 of "top, second or skip", the true-own-cluster column, the
  displaced ranker's top and its 3 other top-or-second combinations); about 3-4 minutes on test and 2 on validation;
- then the 24 pairings' picks and evaluation (about 10 minutes).
- **Total about 1.5-2 hours of jobs, plus waits for the shared lane.** Outer "top, second or skip" × inner "top, second or skip" (81 fits per track,
  candidates rebuilt 9 times) is well within the 6-hour limit, so no cheaper form is proposed.

## Code and outputs

`scratch_local/direct_regression_bdt/combi.py`, next to `dranker.py`; runner `run_combi.sh`. Outputs:
`/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/{eval,logs}/cmb_AAAA_OT_BRGBL_*`.

## Addendum, 2026-11-25 09:22 CST: the "top or skip" option and plain names (written before any number of it)

The physicist's follow-up (09:20 CST): "The 2x2 is 2nd best inclusive, right? So what we did not study is just top
candidate vs skip in each layer". Written after the matrix result and before any number of the new option.

**Plain names, from now on.** Each option is named by what each surface of the pair may take, with the number of
combinations:

| name | combinations | old handle in this plan and earlier sections |
|---|---|---|
| top | 1 | top-only, top choice, chain 1 |
| top or second | 4 | 2 × 2 |
| **top or skip** (new) | 4 | — |
| top, second or skip | 9 | 3 × 3, chain 2 |
| top or second, plus the displaced ranker's top | 5 | A |
| top or second, plus the displaced ranker's top or second | 8 | B |
| true own clusters | — | TRUTH-ONLY ceiling |

A pairing of an outer and an inner option (formerly "cell") is named "outer option × inner option". Today's pairing:
outer "top" × inner "top, second or skip".

**The new option.** On each of the two surfaces of the pair, the top candidate or skip. That makes 4 combinations:
(top, top), (top, skip), (skip, top), (skip, skip), the subset {best, empty}² of the 9 already evaluated.
- **No new fits:** the stored per-combination files (`eval/cmb_AAAA_OT_BRGBL_{val,test}_o<outer>.npz`) hold the χ²,
  estimate, coordinate count, skip count and cluster flags of every combination. The new option is a re-selection:
  - outer: combinations 00, 02, 20, 22;
  - inner: p00, p02, p20, p22.
- **Rows and columns:** a new outer row and a new inner column, crossed with every existing row and column, the
  true-own-cluster ceilings and the two displaced-ranker options included.
- **Pick rule unchanged:** lowest χ² + 100 × (surfaces skipped by choice) over the pairing's outer × inner
  combinations; ties to the earlier one. The validation-tuned price per pairing remains the declared secondary, with
  the same grid and rule, now also for the new pairings.
- **The 0.1 threshold:** today's top choice already leaves a surface empty when its score is below 0.1. That stays
  inside every option: the pair is the two innermost surfaces where the top choice is above 0.1.
- **What counts as a skip by choice:** only a surface where the top choice (≥ 0.1) has a cluster and the combination
  leaves it empty, priced 100 each (outer and inner alike). A surface already empty because its top score is below 0.1
  is not counted and carries no price.
- **The declared rule** (better than today's pairing beyond 2 paired errors on one of b/c-daughter d0, prompt z0 core,
  prompt z0 95 % width, displaced d0 and prompt d0, and not worse beyond 2 on any of them; combined test) is applied to
  the new pairings in the same way.
- **Reported in addition:** for outer "top" × inner "top or skip" against today, the share of the inner "top, second
  or skip" gain over inner "top" that the skip option keeps, for prompt and displaced, with its DSP and LUT saving [E].
