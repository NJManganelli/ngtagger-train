# Plan: wider outer windows, a pair ranker beside today's outer scorers, and the region question (pre-declared)

Written 2026-11-25 15:05 CST, before any number of this study.

- **The starting point** is the section "Where the track's own cluster ends up on the outer surfaces under today's
  step 1" of `TRAINING_STUDY.md`, with its tables in `tables_outer_own_cluster.md`.
- **The physicist (2026-11-25):**
  - "Yes, widen the outer windows, and yes, pair ranker should run in parallel. I hope that ranker can in fact replace
    the individual scorers, so test also the IL3 / IL4 region symmetrically. Also, are the rankers dependent on which
    region they're in (barrel, endcap, overlap)?"
  - Earlier: "We need to take extreme care in adding additional latency, we are near the threshold".
- **Files:**
  - training: TTbar 1, 2, 3, 5, 7 and H→ττ 1, 2, 3;
  - validation, for every choice: TTbar 8 and H→ττ 4;
  - test, for reporting only: TTbar 9, 10 and H→ττ 5. TTbar 4, 6 and H→ττ 7, 8 are never read.
- **Truth** is used only for labels, window sizing (as today: the own clusters of the training files) and evaluation.
- **The angles are CNN placeholders;** nothing here is a real-detector conclusion.

## Today's step 1, as the reference

- **Outer scorers:** one forest per surface (50 trees × depth 3, `rkmx_out_d3_n50`), trained on the stored slots of the
  98 % OT-only window (16 / 4 / 16 / 8 on IL3 / IL4 / ID3 / ID4).
- **Chain slots:** the nearest 8 / 4 / 8 / 4 (re-selection `rkmx_out_d3_n50c`). The top choice is kept at score ≥ 0.1.
- **Forest instances:** 24 per pipeline on the outer surfaces (8 + 4 + 8 + 4).
- **The chain reference is the adopted final-fit-only form I have:** outer "top or skip, never both" in the final fit
  only × inner "top, second or skip" (27 final fits), at price 100.
  - Step 2, its forests and narrowed windows, and the coefficient tables stay as today throughout.
  - The skips-in-the-fit agent's new reference (the outer check plus 27 combinations by subtraction) is not used until
    its outputs exist. Every chain number says which form it uses.

## A. Wider OT-only windows on IL3, IL4, ID3, ID4

**Window grid:** containment targets 98 % (today), 99 %, 99.5 % and 99.8 %, sized like today's windows.
- They use today's own-cluster pairs of TTbar 1, 2, 3, 5 and today's procedure: the shape
  sqrt(a² + (b / pT)²) per direction, per surface and |η| interval of 0.1, and the factors per pT class.
- The margin is the same: target + 0.25 % + one binomial error, capped at 99.95 %.
- 99 % is already in today's windows file. 99.5 % and 99.8 % are fitted with the same code into a new file of my own;
  today's file is not touched. The refit of 98 % and 99 % must reproduce today's file; if it does not, that is
  reported and today's values are used.

**Candidates:**
- **Outer surfaces:** rebuilt from the nano files for the widest window. Every cluster inside it is kept, nearest
  first (today's distance), with a flag per target and the window count per target.
- **Inner surfaces:** they keep today's candidates. They enter the outer scorers only through the nearest cluster of
  the next surface, as today.

**Reported per target** (validation and test; matched crossings; binomial errors):
- the window column of the loss table: the own cluster outside the window;
- the window counts (mean, 95 %, 99 %) and the overflow beyond today's slots, 8 / 4 / 8 / 4;
- the own cluster beyond the slots with today's slots, and with 16 / 8 / 16 / 8;
- **whether IL4 and ID4 lose own clusters to their 4 slots.**
- A surface's slots grow only if, at the chosen target, the own cluster beyond the slots exceeds 0.2 % of crossings on
  validation. They then grow to the next of 8 or 16.

**Choice of the target (validation):**
- The target with the most own clusters among the slots (today's slots, or the grown ones by the rule above), summed
  over the four surfaces' crossings.
- A tie within one binomial error goes to the narrower window.

**Retraining:**
- The outer forests are retrained on the chosen window as today: 50 trees × depth 3, the same inputs (the window count
  is the new window's), the same training parameters, rows and seed.
- They are then applied with the chain's slots; the top choice is kept at score ≥ 0.1.
- Reported against today, on validation and test:
  - the own cluster kept, per surface, by |η| (bins of 0.4), pT (below 3, 3-5, above 5 GeV) and class (prompt, b/c
    daughters, displaced not b/c produced beyond 5 cm);
  - the loss table (no own cluster / outside the window / beyond the slots / below 0.1 / ranked lower).

**Carrying the chain through:**
- step 1 takes the new outer choice; the step-1 fit, the inner candidates (rebuilt from the nano files), step 2 and
  the final fit follow as today;
- the 27-fit final-fit-only form at price 100;
- test, TTbar, H→ττ and combined, 200 event-bootstrap draws, paired against today's same form;
- the five decision columns: b/c-daughter d0, prompt z0 core and 95 % width, displaced d0, prompt d0.
- **Decision rule (as before):** better than today beyond 2 paired errors on one column, worse beyond 2 on none.

**Latency and cost [E]:**
- a wider window adds no clocks by itself (the comparison against a larger width);
- if slots grow, the added forest instances per pipeline (LUTs at today's nodes per forest);
- the choice's comparator tree over 16 instead of 8 slots is one level deeper, about 1 clock at 360 MHz.

## B. A pair ranker beside today's outer scorers, meant to replace them (ranking level first)

**Pair types, symmetric:**
- the barrel pair (IL3 + IL4) and the disc pair (ID3 + ID4), built and trained the same way;
- every track is assigned to the pair type of its innermost crossed outer surface;
- a track that crosses only one surface of its pair has the other member "not crossed".
- (Today no track has a barrel and a disc surface as its two innermost crossed outer surfaces. If some do on the new
  windows, they go to the pair type of the first one and are reported separately.)

**Runs in parallel:** the candidates come from the nearest slots of the window chosen in A, never from today's scores.

**Candidate set, per track:**
- (slot or none on the first surface) × (slot or none on the second), without (none, none);
- **primary: the nearest 4 × the nearest 4.** That is (4 + 1) × (4 + 1) − 1 = 24 candidates per pair type, today's
  count of 24 outer forest instances;
- a track crossing only one surface: its nearest 4 slots, each with the other member "not crossed" (4 candidates);
- **reported, not chosen:** the ceiling of all slots × all slots (8 / 4 / 8 / 4: (9 × 5) − 1 = 44 candidates).

**Choice:** the highest-scored candidate. If that score is below a threshold t, the track gets (none, none).
- t is chosen on validation from {0.02, 0.05, 0.1, 0.2, 0.3}: the one with the highest share of right pairs over all
  tracks crossing an outer surface.

**Label** (truth, training only). A member is right when:
- it is an own cluster (any own cluster counts: on the discs a track often has two);
- or it is "none" on a crossed surface where none of the candidate slots holds an own cluster;
- or the surface is not crossed.
A candidate is right when both members are right.

**Inputs per candidate** (no truth):
- **each member:** its four differences to the OT track (u, v and both angle differences), its slot index (nearest
  order), a present / none / not-crossed flag, and its surface's window count;
- **the OT inputs:** today's 22;
- **pair consistency, when both members are present:**
  - the residual differences u2 − u1 and v2 − v1: the chord against the OT track in r-φ and in r-z (barrel) or r (discs);
  - the chord's direction against the OT direction: (u2 − u1) / (r2 − r1) in r-φ, and in r-z the chord's
    (z2 − z1) / (r2 − r1) against the OT tan λ;
  - each member's measured angles against the chord: its φ direction difference minus (u2 − u1) / (r2 − r1), and its
    cot θ minus the chord's (z2 − z1) / (r2 − r1).
  Sentinels when a member is absent.
- **the pair type** (barrel or disc) as an input in the shared forest;
- **the region** (C) as an input.

**Forests:**
- **Primary:** one forest shared by both pair types (the pair type an input): 24 instances per pipeline, the same as
  today.
- **Secondary:** one forest per pair type (48 instances).
- **Size:** today's 50 trees × depth 3. 100 trees × depth 3 (the same depth, so the same clocks) is trained only if
  the 50-tree form is below today's individual scorers on validation. Nothing deeper than depth 3.
- **Training:** today's parameters (hist, eta 0.3 for 50 trees and 0.1 for 100, min_child_weight 20, subsample 0.8,
  seed 1), at most 1.2 M rows (tracks thinned at random), 3 threads, under 1.4 GB.

**Reported at the ranking level** (validation for the choices, test quoted):
- **the right-pair rate:** all tracks crossing an outer surface, per pair type, and on tracks with an own cluster on
  both surfaces (comparable with the ceilings 98.2 % (IL3 + IL4) and 97.0 % (ID3 + ID4) for top 4 × top 4);
- per surface, the member-right rate;
- by |η| (bins of 0.4, and the barrel-disc transition region of C), pT and class;
- **against:**
  - today's individual scorers (top choice at ≥ 0.1 per surface, judged with the same "right" definition);
  - the individual scorers retrained on A's window;
  - the ceilings: nearest 4 × nearest 4, top 4 × top 4 by today's score, all slots × all slots.

**Cost and latency [E]:**
- forest instances per pipeline against today's 24, and their LUTs at the trained node counts;
- the clocks of the choice over 24 candidates (5 comparator levels) against today's per-surface choice over 8
  (3 levels), with the pair-input arithmetic (a subtraction and a multiplication by a stored 1 / (r2 − r1));
- the forest's own depth is today's.
- A plain statement whether it can replace the single scorers at equal or lower latency.

**The chain part of B** (step 1 taking the pair ranker's choice, the 27-fit form, the five columns) comes after the
hand-back of A, C and the ranking level of B, as the coordinator asked.

## C. Do the outer scorers depend on the region?

**Region of a track,** from the surfaces it crosses (all eight, OT helix):
- barrel only;
- disc only;
- transition (at least one barrel and at least one disc surface).

**Reported:**
- today's own cluster kept per outer surface and region;
- the share of training clusters (candidate rows of matched tracks) per surface and region;
- whether an explicit region input helps the single scorers. The A retraining is done twice, with and without a region
  input (0 / 1 / 2), and compared on validation by own cluster kept per surface and region.
- **Separate forests per region** are judged from the region shares: a region with under 5 % of a surface's training
  rows cannot support its own forest.
- The pair ranker takes the region input if the single-scorer test shows a gain beyond 2 errors on validation in any
  region.

## What is material

- **Material (a ruling first):** a test number entering a choice; changing the target grid, the choice rules, the
  candidate set, the label or the decision rule after seeing a number.
- **Minor (documented):** job splitting, the row thinning, reporting details, and the window refit's reproduction
  tolerance.

## Disk and run time (estimated before running)

- **Outer candidates for the widest window:** about 13 files × 5-10 MB. The retrained forests and selections are small.
  The pair candidates are built in memory per file, not stored. The chain files are about 20 MB per set.
- **Total under 0.5 GB,** all on the internal disk under `scratch_local/direct_regression_bdt/outer_windows_pair/`
  (22 GB free; the stop is 12 GB). Nothing large goes to WDMac.
- **Jobs:**
  - window refit, 1 minute;
  - candidate rebuild, 13 files at under 1 minute each;
  - window study, minutes;
  - two outer retrainings, under 1 minute each;
  - the chain, about 10 minutes;
  - pair candidates and training, 10-20 minutes.
  One heavy job at a time on the shared lane.

## Outputs

- **Code:** `scratch_local/direct_regression_bdt/owpr.py` (outer windows and pair ranker), with its runners.
- **Write-up:** a section in `TRAINING_STUDY.md`, with its tables in `tables_outer_windows_pair_ranker.md`.
- **What `ALGORITHM.md` would need** is listed for the coordinator; I do not edit that file.
