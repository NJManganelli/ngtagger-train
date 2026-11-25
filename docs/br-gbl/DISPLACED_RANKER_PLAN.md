# Plan: a second inner-surface ranker trained on displaced tracks (pre-declared)

> Plain names since 2026-11-25 (see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`); the frozen copy on WDMac keeps the wording as declared.

Written 2026-11-24, 22:16-22:22 CST (clock read with `date`), **before any displaced ranker was trained, before any
validation width of the new inner options was computed and before any test number of this study.** What had been looked at
when this was written: the class composition of the TRAINING files only (`eval/dr_look_rkmx_out_d3_n50c_g.json`,
table below), and the price study's results (TRAINING_STUDY.md, "A leave-out price that depends on how displaced the
track looks"), whose test quote on TTbar 9, 10 and H→ττ 5 showed the b/c-daughter effect that motivates the class
choice below.

## Chain, files and pairing

- The reported chain: broken-line step 1 and final fit (ladder-bit tables, no disc bits), slots 8 / 4 / 8 / 4, score
  threshold 0.1, price 100, mixed training. Nothing of it is retrained or changed.
- **Prompt side (pairings):** 50 trees × depth 3 (`rkmx_out_d3_n50c`, the recommended selection; required) and
  50 trees × depth 4 (`rkmx_out_d4_n50c`, best resolution; run because it is cheap: training takes seconds).
- The displaced ranker runs on **the same fetched candidates** as the prompt step-2 ranker of its pairing (the cand2
  tables: same step-1 fit, projection, window, slots), with **the same inputs** (`partb.feats2`: the cluster's four
  differences, the OT track, the step-1 fit with its χ² and number of outer clusters, the window count, the
  next-surface differences). No new projection, no new window, no new input. Truth is never an input.
- Roles (`DRB_SPLIT=mixed`): training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3 (training of the displaced forests);
  **validation TTbar 8 + H→ττ 4 (trial choice and every tuning choice)**; test TTbar 9, 10 + H→ττ 5, quoted once at
  the end. TTbar 4, 6 and H→ττ 7, 8 are never read.
- Alignment: every array comes from the same per-file tables (cand2, the track tables, the stored nine
  combinations); the code asserts equality of (file, event index, track index) between them. No cross-source pairing
  by order is needed.

## Classes and the training sample

Training files, prompt chain 50 trees × depth 3 (`eval/dr_look_rkmx_out_d3_n50c_g.json`):

| class (TTbar training files) | tracks | own IL1 cluster | no own cluster on any inner surface | production radius 1-5 mm / 5-20 mm / 2-5 cm / > 5 cm |
|---|---|---|---|---|
| prompt (≤ 1 mm) | 81,591 | 96 % | 0.1 % | — |
| b/c-hadron daughters | 3,554 (2,957 above 1 mm) | 94 % | 0.5 % | 39 / 38 / 6 / 0.6 % |
| displaced (> 1 mm), all | 9,942 | 45 % | 34 % | 21 / 19 / 16 / 45 % |
| **displaced (> 1 mm), not b/c: the training class** | **6,985** | **24 %** | **49 %** | 10 / 8 / 19 / 64 % |

(H→ττ training files: 2,145 tracks in the training class, 29 % with an own IL1 cluster; 75 b/c daughters.)

- **Training sample:** matched tracks with production radius > 1 mm that are **not** b/c-hadron daughters, from the
  training files only (9,130 tracks; about 110,000 inner-surface candidates). One forest per inner surface (IL1, IL2,
  ID1, ID2), trained on every candidate in that surface's slots of a training-class track, **label = the track's own
  cluster** (as the prompt step-2 ranker; tracks without an own cluster contribute only negatives, which is how the
  ranker learns to score wrong offers low).
- **b/c-hadron daughters are excluded** from the displaced ranker's training. They stay, as before, in the prompt
  ranker's training sample, which is unchanged. Why:
  - on the inner surfaces they behave like prompt tracks (94 % own IL1 cluster, against 96 % for prompt and 24 % for
    the training class): their inner clusters are usually right and carry their d0;
  - 30 % of the TTbar displaced class are b/c daughters; mixing them in would teach the ranker two opposite answers
    for tracks that look displaced, which is exactly what made the displacement-dependent price fail;
  - "treated as prompt" is the same thing here, since the prompt ranker already serves them and is unchanged;
    "weighted separately" would add a weight to tune on a validation set that has only 735 b/c daughters (the price
    study showed that validation set is nearly blind to the b/c cost).
- Consequence, stated: τ daughters and other short-lived non-b/c decays with production radius above 1 mm stay in
  the training class (9.5 % of it at 1-5 mm in TTbar, 14 % in H→ττ).

## The displaced candidate

- **Inner surfaces (IL1, IL2, ID1, ID2):** the displaced ranker's top-scoring candidate if its displaced score is
  ≥ t_d, else **empty**. This is its own score threshold, the same t_d on all four inner surfaces.
- **Outer surfaces:** as the top choice (step-1 choices above 0.1), identical for every candidate.
- **Fit:** the same broken-line ladder-bit tables and fit as the nine combinations of inner top, second or skip (its own surface pattern).
- **Surfaces left empty** (for the price) = inner surfaces on which the prompt top choice (threshold 0.1) has a
  cluster and the displaced candidate has none. This is inner top, second or skip's definition (an empty option is counted where the
  top choice offers a cluster). A cluster the displaced candidate adds where the prompt top choice has none costs no
  price; its χ² terms count.
- **Choice rule, unchanged:** lowest χ² + price × (surfaces left empty), applied to all candidates; ties go to the
  earlier candidate, so a displaced candidate identical to the top choice never "wins".
- **Its own price (declared):** the displaced candidate's empty surfaces are priced at P_d, the nine others keep
  100. P_d = 100 is in the grid, so "no own price" is one of the tuned points. No other offset or bias.

## The four inner options (outer top; same tracks)

1. **top choice** (threshold 0.1 everywhere);
2. **inner top, second or skip** at price 100 (today's recommended form);
3. **inner top, second or skip, plus the displaced ranker's top (10):** the nine combinations of inner top, second or skip plus the displaced candidate;
4. **top + displaced top:** the top choice and the displaced candidate, two fits.

## Sizes, seeds, trials

- **Sizes:** with the 50 trees × depth 3 prompt chain: 20 trees × depth 3 and 50 trees × depth 3. With the
  50 trees × depth 4 prompt chain: 20 trees × depth 3 and 50 trees × depth 4.
- **Training parameters:** those of the prompt step-2 forests (`partb.step2`): hist, max_bin 256, eta 0.3,
  min_child_weight 20, subsample 0.8, binary logistic, 3 threads; only the seed changes.
- **Seeds:** 1, 2, 3 per configuration (12 trials in all).
- **Trial performance:** the pooled validation log-loss of the displaced forests on the training class's candidates
  of the validation files (TTbar 8 + H→ττ 4), all four surfaces together. It is not a width of a chain.
- **Discard:** a trial that failed (non-finite predictions) or whose validation log-loss is more than 1 % above the
  median of its configuration's trials.
- **Deploy: the single best trial** (lowest validation log-loss). Not the best-3 average: averaging three forests
  triples the forest LUTs, and the size would no longer be the declared size.

## Tuning (validation only; per pairing, per size, per chain)

- **Grid:** t_d ∈ {0.1, 0.2, 0.3, 0.5, 0.7}; P_d ∈ {0, 4, 9.21, 16, 30, 50, 100} (35 points per chain).
- On the **combined validation set**, 200 event-bootstrap draws:
  - **inner top, second or skip, plus the displaced ranker's top:** admissible = prompt z0 core and b/c-daughter d0 core each at most **+0.3 µm** above inner top, second or skip;
  - **inner top, plus the displaced ranker's top:** admissible = prompt z0 core and b/c-daughter d0 core each at most **+0.3 µm** above inner top;
  - **pick** = the admissible point with the smallest displaced d0 core; ties to the larger P_d, then the larger t_d.
- (A fixed µm bound, not "+1 paired error": the price study showed that the paired error shrinks with the number of
  tracks touched, which made its rule admit only points with no effect at all.)
- If the pick lies on the edge of the t_d grid (0.1 or 0.7), the grid is extended once by one step outward (0.05 or
  0.9) on validation and the rule applied again.
- If no point is admissible, that chain is not recommended for that size; the test table then carries chains 1
  and 2 only for it.
- The picks are written to `eval/dr_tune_<ranker>_g_<size>.json` before the test command runs; the test command
  reads them and changes nothing.

## Success criteria (test files, quoted once; per pairing and size)

**Protected columns: b/c-daughter d0 and prompt z0.**

- **The add-on criterion: inner top, second or skip, plus the displaced ranker's top as an add-on to inner top, second or skip** — met if all hold:
  1. TTbar: b/c-daughter d0 core at most +2 paired errors and at most **+0.5 µm** above inner top, second or skip;
  2. TTbar: prompt z0 core at most +2 paired errors and at most **+0.5 µm** above inner top, second or skip;
  3. H→ττ: prompt z0 core at most +2 paired errors above inner top, second or skip;
  4. combined (TTbar + H→ττ): displaced d0 core below inner top, second or skip by more than 2 paired errors.
- **The upgrade criterion: inner top, plus the displaced ranker's top as an upgrade of inner top** — the same four conditions against inner top.
- **The replacement criterion: inner top, plus the displaced ranker's top as a replacement of inner top, second or skip (the physicist's question: drop inner top, second or skip back to two fits)** — met if
  all hold:
  1. TTbar: b/c-daughter d0 core at most **+1.0 µm** above inner top, second or skip;
  2. TTbar: prompt z0 core at most **+1.0 µm** above inner top, second or skip;
  3. H→ττ: prompt z0 core at most **+1.0 µm** above inner top, second or skip;
  4. TTbar: prompt z0 95 % width at most **1.10 ×** inner top, second or skip's;
  5. combined: displaced d0 core not worse than inner top, second or skip by more than 2 paired errors.
  (The allowed loss of 1.0 µm is a tolerance, declared because dropping inner top, second or skip saves DSPs; inner top today is
  1.8-2.6 µm worse than inner top, second or skip in prompt z0.)
- **Headline:** the 50 trees × depth 3 pairing (recommended selection), both displaced sizes. "Drop inner top, second or skip" is
  supported if the replacement criterion is met there for at least one displaced size; "inner top, second or skip, plus the displaced ranker's top (10)" is supported if the add-on criterion is met there. The
  50 trees × depth 4 pairing is judged the same way and reported beside it.
- Multiplicity, stated: up to 12 verdict lines; a single "met" at 2 paired errors among them is weaker evidence than
  the same result for both sizes.

## Reported columns

Per sample (TTbar test, H→ττ test, combined), all four inner options on the same tracks, paired errors against inner top, second or skip:
b/c-daughter d0 (prompt d0 in its place for H→ττ, 25 b/c daughters), prompt z0 core and 95 % width, displaced d0,
prompt d0; own cluster kept on IL1, wrong IL1 offers left out, own IL1 top choices dropped (and, extra, replaced by
another cluster); how often the displaced candidate wins, per class (prompt, b/c daughters, displaced, displaced not
b/c); the χ² tail share (kept combination's χ² probability below 1 %, matched tracks). Extra line: d0 core of the
training class (displaced, not b/c).

## Cost per unit (2 pipelines) [E], per chain

- **LUTs:** the displaced forests at the final tables' 12 LUTs per trained split node, × slots (8 / 4 / 8 / 4 = 24
  forests per pipeline) × 2 pipelines, from the deployed trial's node counts; plus the top-1 selection and threshold
  on each inner surface (small).
- **DSPs for the fits and χ²:** the final tables' formulas at the largest pattern (k = 8 surfaces): a fit 10 k, a
  χ² n² + n with n = 2k coordinates (the quadratic form, its own pattern, nothing shared).
- **Coefficient UltraRAM:** one more coefficient-set read per track for the displaced candidate.
- **Clocks at 360 MHz:** the displaced ranker runs beside the prompt one (the deeper of the two sets the stage);
  the final choice as in the final tables, with one more candidate.

## Deviations

- **Material** (a ruling before anything ships): any test file in a choice; truth or a track-MVA output as an input;
  a change of the training class, the candidate definition, the grids, the admissibility, the pick rule or a success
  criterion after a validation width of the new inner options or a test number is seen; deploying an average of trials
  instead of the declared single best; any change to the reference chains (prompt rankers, slots, threshold 0.1,
  price 100, tables).
- **Minor** (ship documented, no extra review round): the trial-discard details; the grid-edge extension above; the
  bootstrap count; extra report lines; float tolerance in the consistency checks; the cost-estimate details.

## Code and outputs

`scratch_local/direct_regression_bdt/dranker.py` (`look`, `train`, `select`, `cand`, `tune`, `test`, `report`);
outputs `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/{models,eval,logs}/dr_*`.
