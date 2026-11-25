# Plan: the inner top or second plus the displaced ranker's top choice, and plus the displaced ranker's top or second (pre-declared)

> Plain names since 2026-11-25 (see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`); the file name keeps the old handle; the frozen copy on WDMac keeps the wording as declared.

Written 2026-11-24, 23:15-23:17 CST (clock read with `date`), **before any validation number of the two new inner options
and before any of their test numbers.** The physicist's follow-up of 2026-11-24 ("Inner 2x2 with displaced top, and
inner 2x2 with displaced 2x2 can both be studied") lifts, for this study, the earlier ruling that kept inner top or second out.

**What had been looked at when this was written:** everything in `DISPLACED_RANKER_PLAN.md` and its results
(TRAINING_STUDY.md, "A second inner-surface ranker trained on displaced tracks"), including the validation-only
diagnostic that gave the idea: the inner top or second plus the displaced top choice at the frozen (t_d, P_d), combined
validation set, against inner top, second or skip: prompt z0 +0.5 / +1.2 / +0.3 / +0.4 µm and displaced d0 −40 / −67 / −67 / −77 µm
for the four pairings. No other number of these chains was computed.

Provenance, plainly: the test files are the study's usual ones (TTbar 9, 10 + H→ττ 5), used before by the two
earlier displacement studies; the physicist judged that acceptable for algorithm studies (2026-11-24).

## Chain, files, rankers (nothing retrained)

- The reported chain: broken-line step 1 and final fit (ladder-bit tables), slots 8 / 4 / 8 / 4, score threshold 0.1,
  price 100, mixed training. Scenario AAAA; input tracks `_OT`, output tracks `_BRGBL`.
- Prompt side: 50 trees × depth 3 (`rkmx_out_d3_n50c`, recommended) and 50 trees × depth 4 (`rkmx_out_d4_n50c`).
- Displaced rankers: **the ones deployed in the previous study, unchanged** (single best trial, seed 1): beside
  50 trees × depth 3, the 20 trees × depth 3 and 50 trees × depth 3 forests; beside 50 trees × depth 4, the
  20 trees × depth 3 and 50 trees × depth 4 forests. No retraining: the training class, inputs and candidates are
  the ones these chains need.
- Roles (`DRB_SPLIT=mixed`): training files only for the forests and the fit tables (already done); **validation
  TTbar 8 + H→ττ 4 for every choice of this study**; test TTbar 9, 10 + H→ττ 5, quoted once. TTbar 4, 6 and H→ττ 7, 8
  are never read.
- Alignment by (file, event index, track index), asserted (all arrays from the same per-file tables).

## The two new inner options

- **Prompt inner top or second (both options):** the prompt ranker's best or second on each of the two innermost used inner surfaces
  of the top choice: 4 combinations, no empty option (as `fu3.all_options` with options 0 and 1; where no second
  exists, the "second" combination repeats the best).
- **Displaced top (inner top or second, plus the displaced ranker's top):** as in the previous study: outer surfaces as the top choice; on each inner surface the
  displaced ranker's best if its displaced score ≥ t_d, else empty.
- **Displaced inner top or second (inner top or second, plus the displaced ranker's top or second):** on the two innermost inner surfaces where the displaced best is kept (score ≥ t_d),
  the displaced best or the displaced second; every other inner surface as in the displaced top.
  - **How the displaced side leaves a surface empty (declared): its threshold, decided per surface by the best.** A
    surface whose displaced best is below t_d is empty in all four displaced combinations; where the best is kept,
    the "second" option places the displaced second whatever its score (as the inner top or second does), or repeats the
    best where there is no second. No separate empty option.
  - Why: the four displaced combinations then share one surface pattern, so their fits and χ² share terms exactly as
    the inner top or second's do (about 348 multiplications per pipeline at k = 8 instead of about 1,410 for four separate
    patterns). The (best, best) combination equals the displaced top.
- **Fit counts:** inner top or second, plus the displaced ranker's top = 4 + 1 = **5**; inner top or second, plus the displaced ranker's top or second = 4 + 4 = **8**; against inner top, second or skip's **9** (inner top, second or skip, plus the displaced ranker's top: 10;
  inner top, plus the displaced ranker's top: 2; top choice: 1).
- **Choice rule, unchanged:** lowest χ² + price × (surfaces left empty) over the chain's candidates; surfaces left empty
  = inner surfaces where the prompt top choice (0.1) has a cluster and the candidate has none; the prompt
  combinations at price 100 (they never leave one empty); the displaced combinations at their own price P_d (one P_d
  for all four in inner top or second, plus the displaced ranker's top or second). Ties go to the earlier candidate, in the order prompt (best, best), (best, second),
  (second, best), (second, second), then displaced (best, best), (best, second), (second, best), (second, second).
- **References on the same tracks:** inner top, inner top, second or skip (price 100; the paired reference),
  inner top, second or skip, plus the displaced ranker's top and inner top, plus the displaced ranker's top at the previous study's frozen picks, and the inner top or second alone.

## Tuning (validation only; per pairing, per displaced ranker, per chain)

Lesson of the previous study: a pick that is the minimum over 35 grid points carried +0.2 µm of validation optimism
into the test. So both a **smaller grid** and a **tighter bound**:

- **Grid:** t_d ∈ {0.2, 0.3, 0.5}; P_d ∈ {16, 30, 50, 100}: 12 points per chain (the previous picks all lay in
  t_d 0.2-0.5, P_d 16-50; P_d 100 is the "no own price" point).
- **Admissible** (combined validation set): prompt z0 core and b/c-daughter d0 core each at most **+0.1 µm** above
  inner top, second or skip, and prompt z0 95 % width at most **1.05 ×** inner top, second or skip's.
- **Pick:** the admissible point with the smallest displaced d0 core; **every admissible point within 15 µm of that
  minimum counts as tied**, and ties go to the larger P_d, then the larger t_d (the more conservative point).
- No grid-edge extension.
- **If no point is admissible:** the chain is quoted at the point with the smallest prompt z0 core (ties to the
  larger P_d, then the larger t_d), labelled "no admissible point", and judged by the same criterion.
- The picks are written to `eval/dr22_AAAA_OT_BRGBL_<ranker>_g_<size>_tune.json` before the test command runs; the
  test command reads them and changes nothing.

## Success criterion (test files, quoted once; per pairing, displaced ranker and option; against inner top, second or skip)

**Protected columns: prompt z0, b/c-daughter d0, prompt z0 95 % width.**

1. TTbar: b/c-daughter d0 core at most +2 paired errors and at most **+0.5 µm** above inner top, second or skip;
2. TTbar: prompt z0 core at most +2 paired errors and at most **+0.5 µm** above inner top, second or skip;
3. H→ττ: prompt z0 core at most +2 paired errors above inner top, second or skip;
4. TTbar: prompt z0 95 % width at most **1.10 ×** inner top, second or skip's;
5. **displaced gain:** combined (TTbar + H→ττ) displaced d0 core below inner top, second or skip by more than 2 paired errors.

- **Met** if 1-5 hold. **Second reading, declared (not the success criterion):** "equivalent at fewer DSPs" if 1-4
  hold and the combined displaced d0 is not worse than inner top, second or skip by more than 2 paired errors.
- **Headline:** the 50 trees × depth 3 prompt side (4 lines: 2 chains × 2 displaced rankers); the 50 trees × depth 4
  prompt side is judged the same way and reported beside it. 8 lines in all: one "met" alone is weak evidence.

## Reported

Per sample (TTbar test, H→ττ test, combined), all options on the same tracks, paired errors against inner top, second or skip:
b/c-daughter d0 (prompt d0 for H→ττ), prompt z0 core and 95 % width, displaced d0, prompt d0, and the training
class's d0 (displaced, not b/c); own IL1 cluster kept, wrong IL1 offers left out, own IL1 top choices dropped and
replaced; the χ² tail share; **how often each candidate group wins, per class** (prompt top, prompt with a second,
inner top, second or skip with an empty surface, displaced top, displaced with a second).

## Cost per unit (2 pipelines) [E]

Final-tables basis: fits 10 k and χ² n² + n per separate pattern at k = 8; the inner top or second's shared form (4 fits
10 (k + 2), 4 χ² n_o² + 5 n_o + 44); 12 LUTs per trained split node; coefficient reads (one fit + χ² set read:
54 words × 2 deep = 108 UltraRAM per pair of pipelines); clocks at 360 MHz = 240 MHz count × 1.5. Units per board
recomputed against the final tables for both devices.

## Deviations

- **Material** (a ruling before anything ships): any test file in a choice; truth or a track-MVA output as an input;
  retraining or replacing a displaced or prompt ranker; a change of the candidate definitions, the empty rule, the
  grid, the admissibility, the pick rule or the criterion after a validation number of the new inner options or a test
  number is seen; any change to the reference chains.
- **Minor** (ship documented, no extra review round): bootstrap count; extra report lines; float tolerance in the
  consistency checks; the cost-estimate details; retries of a job refused by the shared guard lock.

## Code and outputs

`scratch_local/direct_regression_bdt/dranker.py` (new commands `cand22`, `tune22`, `test22`, `report22`);
`run_dr22.sh`; outputs `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/{eval,logs}/dr22_AAAA_OT_BRGBL_*`.
