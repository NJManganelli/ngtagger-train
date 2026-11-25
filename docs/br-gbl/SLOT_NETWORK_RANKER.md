# A small neural network per slot as the ranker of the rank-then-fit form: training study

> Sets of cluster combinations carry plain names since 2026-11-25 ("inner top, second or skip (9)" and so on); see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

2026-11-22, clock read with `date` (CST): started 06:17, pre-declaration 06:33 (amended 06:44, before the first full
training), first full training 06:44, last result 08:44, written 08:30-08:50. Python only; detector scenario AAAA; TTbar
200 pileup, study tier; the tree study's split (training TTbar 1, 2, 3, 5, 7; validation TTbar 8; test TTbar 9, 10).
TTbar 4 and 6 and H→ττ 7 and 8 were not read. H→ττ 1-5 enter only through the tree study's coefficient-table
builder, exactly as in the tree study. **The rerun on the tables with H→ττ mixed in (which another agent is building
now) is a later step; nothing here uses them.**

Labels: **[M]** measured here, **[E]** estimated (desk arithmetic, given). All rates and widths are on the test files
TTbar 9 and 10, on the same tracks as the tree study (1,429 b/c-hadron daughters, 33,506 prompt, 4,060 displaced
matched tracks), unless marked "validation".

## Answer first

1. **No network that fits in the device's DSPs ranks as well as the 4 × 50 forests by the pre-declared test. The
   failing number is displaced d0; everything else matches from 102 multiplications per slot.** [M]
   - From 102 multiplications per slot at 8 bits the per-slot network is within 0.3 points of the 4 × 50 forests or
     above them on every own-cluster rate (IL1 top-1 0.951 against 0.947, at no |η| benchmark more than 0.3 points
     lower), and equal or better in
     b/c-daughter d0 (23.0 against 22.8 µm top choice, 21.5 against 21.4 µm inner top, second or skip) and in prompt z0 (90.8
     against 92.6 µm, and a 95 % width of 1,001 against 1,394 µm).
   - Displaced d0 is wider by 107-123 µm (2.5-2.6 paired errors): 864 against 742 µm with the top choice, 580 against
     473 µm with the inner top, second or skip.
   - Only the two largest sizes pass all six width conditions, and not consistently: 394 per slot at 8 bits and 198
     per slot at 6 bits pass; 198 at 8 bits and 394 at 6 bits fail on displaced d0 with the top choice (+129 ± 58 and
     +122 ± 50 µm). Those sizes need 24,800 and 46,500 DSPs per processor [E], 2.0 and 3.8 times the 12,288 of a
     VU13P.
2. **The 3 × 20 forests are matched from 56 multiplications per slot, at 8 bits and at 6 bits.** [M]
   - This size needs **8,256 DSPs per processor (67 % of 12,288)** at one track per clock per link [E].
   - The catch is the adders. As an adder tree in LUTs they cost about 193k LUTs per processor [E], more than the
     3 × 20 forests themselves (159k high-cost, 58k low-cost). As multiply-add cascades inside the DSP slices they
     cost about 8k LUTs [E].
   - Latency: 14 clocks per network evaluation with the adder tree [E], against 10 for a 3 × 20 forest. The two-step
     chain (two evaluations in sequence) becomes 8 clocks longer than with the 3 × 20 forests (110-146 clocks); with
     the DSP cascade 26 clocks longer.
   - 28 per slot does not match the 3 × 20 forests: b/c-daughter d0 with the top choice is +5.2 ± 1.6 µm.
3. **Why displaced tracks lose** [M] (network of 102 per slot, 8 bits, against the 4 × 50 forests, displaced matched
   test tracks):
   - the network uses the own cluster less often on every surface (IL2 0.896 against 0.918, ID1 0.872 against 0.900);
   - where a displaced track has no own cluster, it uses a wrong one more often on the discs (ID1 37 % against 28 %,
     ID2 42 % against 34 %, ID3 53 % against 45 %);
   - on prompt tracks it is equal or better on every surface.
   The training slots are about 89 % from prompt tracks. The forests generalise to the displaced minority better
   than these networks; nothing here was tuned for it (the threshold stayed at 0.1).
4. **Fixed point costs little at 8 bits and something at 6 bits** [M].
   - On the validation file the 8-bit networks are within 0.1 points of their floating-point trials (median 0.0,
     80 % of the 120 trials within ±0.1); in the chain floating point and 8 bits agree within errors.
   - From 8 to 6 bits (network in both steps), sizes 56 and 102 lose 0.3-0.9 points on IL1 and 1-4 µm in the
     top-choice widths; 198 and 394 lose 0.2-0.4 points and up to 2 µm.
   - The verdict numbers use 12-bit inputs. **8-bit inputs cost nothing measurable** (102 per slot, step 2 behind
     the forests' step 1); 6-bit inputs cost about 1 point on IL1 and 1-3 µm.
5. **One shared network per step (with a surface input) is worse** than one per surface: at 102 per slot IL1
   1.6 points lower and displaced d0 108 µm wider with the top choice, in the same placement [M].
6. **The tree evaluation reproduces exactly** [M]: the saved forests rescored on this study's input caches give the
   stored choices on 100 % of (track, surface) entries; the rates and every width and error of the tree study's
   summary table come out identical (section "Reproduction").

## The table: sizes against the trees (network in both steps, test files)

Rates and widths [M]. Widths: core width in µm, top choice / inner top, second or skip at price 100, fixed broken-line tables with
the ladder bit; in brackets the paired difference to the 4 × 50 forests with its event-bootstrap error (200
replicas). "Worst IL1 |η|": the lowest difference to the 4 × 50 forests over the seven |η| benchmarks, in points.
DSPs, LUTs and clocks [E] (section "Cost"); LUTs = adders and activations as an adder tree in LUTs, multiplications
in DSPs; clocks = one network evaluation with that adder tree.

| ranker | IL1 top-1 | worst IL1 \|η\| | b/c-daughter d0 | prompt z0 | displaced d0 | DSPs per processor | LUTs per processor | clocks | matches 4 × 50 | matches 3 × 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 × 20 forests | 0.934 | | 25.1 ± 1.4 / 22.9 ± 1.1 | 98.8 ± 1.3 / 94.2 ± 1.1 | 967 ± 79 / 548 ± 56 | about 0 | 159k high-cost / 58k low-cost | 10 | | |
| 4 × 50 forests | 0.947 | | 22.8 ± 1.3 / 21.4 ± 1.0 | 92.6 ± 1.0 / 91.0 ± 1.0 | 742 ± 78 / 473 ± 56 | about 0 | 710k / 185k | 12 | | |
| network 28, 8 bits | 0.933 | −3.2 | 30.3 (+7.4 ± 1.7) / 23.5 (+2.0 ± 0.8) | 97.2 (+4.6 ± 0.7) / 92.7 (+1.7 ± 0.5) | 933 (+191 ± 58) / 628 (+155 ± 41) | 4,128 (34 %) | 97k | 13 | no | no |
| network 56, 8 bits | 0.943 | −1.1 | 25.0 (+2.2 ± 0.7) / 22.5 (+1.1 ± 0.5) | 94.1 (+1.5 ± 0.5) / 91.7 (+0.7 ± 0.4) | 892 (+150 ± 51) / 579 (+106 ± 40) | 8,256 (67 %) | 193k | 14 | no | **yes** |
| network 102, 8 bits | 0.951 | −0.3 | 23.0 (+0.2 ± 0.7) / 21.5 (+0.1 ± 0.5) | 90.8 (−1.9 ± 0.5) / 90.2 (−0.8 ± 0.4) | 864 (+122 ± 47) / 580 (+107 ± 42) | 12,672 (103 %) | 287k | 21 | no (displaced d0) | yes |
| network 198, 8 bits | 0.953 | 0.0 | 22.2 (−0.6 ± 0.7) / 21.5 (+0.1 ± 0.5) | 90.0 (−2.6 ± 0.4) / 89.6 (−1.4 ± 0.4) | 871 (+129 ± 58) / 535 (+62 ± 34) | 24,768 (202 %) | 557k | 22 | no (displaced d0, top choice) | yes |
| network 394, 8 bits | 0.953 | −0.5 | 22.6 (−0.2 ± 0.6) / 21.6 (+0.2 ± 0.5) | 89.3 (−3.3 ± 0.5) / 89.4 (−1.6 ± 0.4) | 795 (+53 ± 43) / 534 (+61 ± 38) | 46,464 (378 %) | 1,023k | 23 | **yes** | yes |
| network 28, 6 bits | 0.929 | −3.2 | 33.2 (+10.4 ± 2.2) / 24.2 (+2.7 ± 0.9) | 99.1 (+6.5 ± 0.7) / 92.8 (+1.8 ± 0.4) | 944 (+202 ± 55) / 645 (+172 ± 42) | 4,128 (34 %) | 97k | 13 | no | no |
| network 56, 6 bits | 0.940 | −1.3 | 26.4 (+3.6 ± 0.8) / 22.7 (+1.3 ± 0.6) | 95.2 (+2.6 ± 0.5) / 92.0 (+1.0 ± 0.4) | 875 (+133 ± 47) / 590 (+117 ± 40) | 8,256 (67 %) | 193k | 14 | no | **yes** |
| network 102, 6 bits | 0.942 | −1.3 | 25.7 (+2.8 ± 0.8) / 22.5 (+1.1 ± 0.7) | 94.4 (+1.8 ± 0.5) / 92.2 (+1.1 ± 0.4) | 899 (+157 ± 47) / 566 (+92 ± 41) | 12,672 (103 %) | 287k | 21 | no | yes |
| network 198, 6 bits | 0.951 | −0.2 | 22.1 (−0.7 ± 0.7) / 21.5 (+0.1 ± 0.5) | 90.9 (−1.7 ± 0.4) / 90.6 (−0.4 ± 0.4) | 831 (+89 ± 53) / 510 (+37 ± 33) | 24,768 (202 %) | 557k | 22 | **yes** | yes |
| network 394, 6 bits | 0.949 | −0.6 | 23.5 (+0.7 ± 0.8) / 21.6 (+0.2 ± 0.5) | 91.5 (−1.2 ± 0.4) / 90.5 (−0.5 ± 0.4) | 864 (+122 ± 50) / 500 (+27 ± 31) | 46,464 (378 %) | 1,023k | 23 | no (displaced d0, top choice) | yes |

- seedlessRefit as stored, same tracks: 19.8 ± 0.7, 89.4 ± 1.1, 365 ± 49 µm [M].
- Sizes: 6 → 4 → 1 (28), 6 → 8 → 1 (56), 6 → 8 → 6 → 1 (102), 6 → 16 → 6 → 1 (198), 6 → 24 → 10 → 1 (394) per
  slot, plus a once-per-(track, surface) part of the first layer (section "Cost"). "6 bits" / "8 bits" = weights and
  hidden activations; inputs 12 bits.
- The forests' LUTs are the tree study's (scoring forests of both steps, both pipelines; 12 LUTs per trained node /
  1.5 per node plus 20 per tree) and their clocks the hardware document's formula (depth + ⌈log2 trees⌉ + 2) [E]. The
  hardware document's 12-23 clocks are for 100-2,000 trees.

## Pre-declared, before the first network training (2026-11-22 06:33 CST)

(Kept as written at 06:33; the amendment of 06:44 follows it. Known at 06:33: the reproduction of the tree rankers'
rates and widths on the test files, no network involved, and the input distributions of the validation file.)

**What is compared.** Two-step form, slots 8 / 4 / 8 / 4 on the outer and on the inner surfaces, score threshold 0.1,
fixed broken-line coefficient tables with the ladder bit, inner top, second or skip with "empty" at the frozen price of 100: the
tree study's chain, imported unchanged. Only the scorer changes: the scoring forests of both steps are replaced by
small fully connected networks, one per surface (four per step), fed exactly the forests' slot inputs. Test files
TTbar 9 and 10, the same tracks as the trees.

**"Matches the trees"** (separately for the 4 × 50 and for the 3 × 20 forests; for one network size at one bit
width; network better is always allowed):
1. Own-cluster top-1 rate on IL1 (step 2): not lower than the trees' by more than 1.0 point at any of the seven |η|
   benchmarks (0.0, 0.4, 0.8, 1.4, 1.8, 2.2, 2.4, i.e. the tree study's intervals |η| < 0.1, 0.3-0.5, 0.7-0.9,
   1.3-1.5, 1.7-1.9, 2.1-2.3, ≥ 2.3); and on each of the other seven surfaces (all |η| together) not lower by more
   than 1.0 point.
2. The three core widths (b/c-hadron-daughter d0, prompt z0, displaced d0) not wider than the trees' by more than
   twice the paired event-bootstrap error (200 replicas over the test events), both for the top choice and for the
   inner top, second or skip at price 100: six numbers.
- "Matches" = 1 and 2. The answer for each tree size is the smallest network size that matches, per bit width.
- The verdict is taken on the **full network chain**: network step 1 → step-1 fit → narrowed window re-sized from
  the network's own step 1 (as the tree study did for each forest) → step-2 candidates → network step 2 → final fit.
  Screening numbers in which the network's step 2 runs on the narrowed window of the 4 × 50 forests' step 1 are
  marked as such and carry no verdict.

**Threshold rule.** The networks are trained with the same logistic loss on the same labelled slots as the forests,
so their output passed through the logistic function is on the same probability scale. The threshold stays at the
frozen 0.1 on that probability (in hardware: one comparison of the network output against the constant
ln(0.1 / 0.9) = −2.197). Not retuned. The share of crossings left empty by the threshold on the validation file is
reported for networks and forests.

**Trials.** Per size and surface: 3 seeds trained in floating point; each seed then fine-tuned with fixed-point
arithmetic in the forward pass (quantization-aware) at each bit width. Per surface network and bit width, the trial
with the highest own-cluster top-1 rate on the validation file (TTbar 8; crossings of matched tracks with an own
cluster, all |η|) is kept. A trial is discarded as failed if its validation loss is not finite or its validation
top-1 rate is more than 1 point below the median of its siblings. Spread = largest minus smallest of the kept
trials. The epoch kept within a trial is the one with the lowest validation loss.

**Bit widths** (fixed point, powers of two only, no normalisation layer):
- inputs: each input multiplied by a fixed power of two (chosen from the training files: the 99 % point of |x| lands
  in (0.5, 1]), then saturated to [−2, 2); stored at 12 bits (and, as a reported variant, at the activation width);
- weights: signed, one power-of-two scale per layer (the largest weight representable), at 8 and at 6 bits;
- hidden activations after the ReLU: unsigned, one power-of-two scale per layer (calibrated once on training slots),
  at 8 and at 6 bits;
- biases and sums at full width (the accumulator holds every product exactly); the output is compared unrounded;
- floating point as a reference.

**Sizes,** named by multiplications per slot evaluation. The first layer is split exactly into a per-slot part (6
inputs: the slot's four differences and its two differences to the nearest cluster of the next surface outward) and
a per-(track, surface) part (the OT track inputs, the number of clusters in the window, the outer cluster's own
differences and surface, and in step 2 the step-1 outputs), which is the same for every slot of that surface and is
computed once. Sizes 6 → 4 → 1 (28 per slot), 6 → 8 → 1 (56), 6 → 8 → 6 → 1 (102), 6 → 16 → 6 → 1 (198),
6 → 24 → 10 → 1 (394). The dense count (every input multiplied in every slot) is reported too.

**One shared network per step with a surface input** is trained as a side variant (floating point and 8 bits,
screening only); the verdict is on the per-surface networks.

**Amendment, 06:44 CST, still before the first full training** (the criterion above is unchanged). Dry runs on
IL1 of step 2 (validation loss only, TTbar 8) showed that the input scaling declared above leaves the networks
under-trained: the own cluster's differences sit at 1-3 % of the range set by the 99 % point, the first layer has to
grow weights of 30-40 to resolve them, and after 60 epochs the validation loss was still falling (0.091). Changed:
- **input formats:** each input is multiplied by the power of two that puts the **median** of |x| in (0.5, 1], and
  gets its own number of integer bits so that the 99.9 % point of the scaled value is representable (saturating
  above). At 12 bits this keeps the slot differences at 1-5 µm steps with no saturation of the window. Same dry
  run: validation loss 0.063;
- **weights:** one power-of-two exponent per input column of each layer instead of one per layer (in hardware a
  fixed alignment of that product in the adder tree, no extra logic beyond a wider adder), so that the large
  weights on the slot differences do not round the small weights on the OT inputs to zero;
- **epochs:** 60 in floating point (cosine learning rate 3 × 10⁻³ → 3 × 10⁻⁵, Adam), 10 for the quantization-aware
  fine-tuning (10⁻³ → 10⁻⁵); batch = training slots / 100, between 512 and 4,096.
- Also fixed now: one process per surface, size and seed (memory; see "Resources").

Correction to the amendment's wording, measured afterwards [M]: at 12 bits the r-φ difference steps are 2.4 µm
(range ±0.5 cm), the z (barrel) or r (disc) difference steps 10-39 µm (ranges ±2 to ±8 cm); 0.1 % of values
saturate by construction.

**Empty slots and missing own clusters.** Empty slots are not evaluated (the network scores filled slots only; a
surface with no filled slot gets no cluster). Training uses the filled slots of matched tracks, as the forests did;
a crossing with no own cluster contributes only negative slots; the "nearest cluster of the next surface outward"
input, when there is none, is 0 together with a binary "has outer cluster" input (the forests read the same fact
from their −1e9 marker).

## Verdict against the pre-declared criterion [M]

| bit width | smallest size that matches the 4 × 50 forests | smallest size that matches the 3 × 20 forests |
|---|---|---|
| 8 bits (inputs 12) | **394 per slot** (198 fails displaced d0 with the top choice by +129 ± 58 µm; 102 fails displaced d0 in both lines) | **56 per slot** (28 fails: b/c-daughter d0 top choice +5.2 ± 1.6 µm) |
| 6 bits (inputs 12) | **198 per slot** (but 394 fails displaced d0 with the top choice, +122 ± 50 µm) | **56 per slot** (28 fails: b/c-daughter d0 top choice +8.2 ± 2.1 µm, IL1 at 0.0 −1.1 points, displaced d0 inner top, second or skip +98 ± 47 µm) |

- Every failure against the 4 × 50 forests at 8 bits from 102 per slot, and at 6 bits from 198 per slot, is
  displaced d0, at 2.2-2.6 paired errors.
  At 198 and 394 the verdict flips with the bit width in both directions: the pass or fail there rests on one
  number at the edge of the line, not on a size.
- Every failure below 102 per slot also includes the headline numbers (b/c-daughter d0, prompt z0) or IL1 rates.
- Failures, listed: 28 at 8 bits against 4 × 50: IL1 at 0.4-2.4 −1.0 to −3.2 points, and all six widths; 56 at 8 bits:
  IL1 at 0.0 −1.1, b/c-daughter d0 +2.2 ± 0.7 / +1.1 ± 0.5, prompt z0 top +1.5 ± 0.5, displaced d0 +150 ± 51 /
  +106 ± 40; 56 at 6 bits and 102 at 6 bits: IL1 at up to three benchmarks −1.1 to −1.3 points, headline widths +1 to
  +4 µm, displaced d0 +92 to +157 µm.

## Reproduction of the tree evaluation (before any network training) [M]

- **Scores:** the tree study's saved forests (`models/rk_out_d{3,4}_n{20,50}_<surface>.ubj` for step 1,
  `models/step2_rk_out_d*_n*c_slots8-4-8-4_<surface>.ubj` for step 2) applied to this study's input caches give the
  tree study's stored choices (`sel_..c`, `partb_choice_..c`) on 100.0 % of (track, surface) entries: top-1 cluster,
  top score and second cluster, all eight surfaces, validation and test files, both sizes.
- **Rates, two-step IL1 top-1:** 4 × 50 0.947 (|η| benchmarks 0.972, 0.971, 0.962, 0.924, 0.926, 0.940, 0.944);
  3 × 20 0.934 (0.967, 0.966, 0.954, 0.896, 0.904, 0.924, 0.925); IL2 0.958 and 0.950. Identical to TRAINING_STUDY.md.
- **Chain** (tables rebuilt with the tree study's code: 985 sets from training tracks, ladder radii 2.78 / 3.30,
  5.91 / 6.42, 10.23 / 10.75, 14.42 / 14.93 cm): 4 × 50 top choice 22.8 ± 1.3 (539), 92.6 ± 1.0 (1394), 742 ± 78;
  inner top, second or skip 21.4 ± 1.0 (537), 91.0 ± 1.0 (1035), 473 ± 56; 3 × 20 top choice 25.1 ± 1.4 (1008), 98.8 ± 1.3 (3248),
  967 ± 79; inner top, second or skip 22.9 ± 1.1 (763), 94.2 ± 1.1 (1909), 548 ± 56; regression-fitted comparison lines 26.2 / 102.7
  / 670 and 27.9 / 109.6 / 800. Identical to the tree study's summary table, errors included.
- **My copy of the step-1 fit, window sizing and step-2 candidate code** (needed for the network's own windows), run
  with the 4 × 50 forests' stored step-1 choices: step-1 parameters identical on all eight TTbar files (largest
  difference 0), window table identical, step-2 candidate lists of TTbar 9 identical in every field.

## What was done

**Inputs** (exactly the forests' slot inputs; screened). Step 1 (outer surfaces): the slot's four differences (r-φ,
z or r, cot θ, direction azimuth) against the OT-only projection, the 22 OT inputs, the number of clusters in the
window, and against the nearest cluster of the next surface outward its two differences, the slot's two differences
minus those, and which surface it is (32 inputs, `rank.features`). Step 2 (inner surfaces): the same against the
step-1 projection, plus the five step-1 corrections, the step-1 class and the step-1 fit χ² (39 inputs,
`partb.feats2`). No slot position, no cluster size or charge. Network-only change: the −1e9 marker becomes 0 plus a
binary "has outer cluster" input. Truth screen: every input branch's nano title checked for "TRUTH-ONLY" and every
input name for truth-like tokens (TTbar 1 titles; `cache/input_screen.json`); truth is only the own-cluster label
and the evaluation.

**Networks.** One per surface (four per step), ReLU, logistic loss on the filled slots of matched tracks (the
forests' training slots: every one-stage slot of the outer surfaces in step 1, the 8 / 4 / 8 / 4 slots of the
narrowed window in step 2). 60 epochs, Adam, cosine learning rate from 3 × 10⁻³; quantization-aware fine-tuning 10
epochs per bit width from each floating-point trial; fixed-point formats as in the amendment. Quantized scores were
evaluated in float64, where every fixed-point product and sum is exact; the step-1 networks were re-evaluated from
their exported integer weights in plain numpy and gave the same outer choices on 100 % of entries.

**Ties.** With quantized outputs two slots can score equal; the earlier (nearer) slot wins, as a comparator tree that
keeps the earlier input on equality would.

**Two evaluations.**
- **Network in both steps** (the verdict): per size and bit width, the kept step-1 networks choose the outer
  clusters on every TTbar file; the tree study's step-1 fit runs on them; the narrowed window is re-sized from this
  step 1's own-cluster residuals on the training files (the tree study's procedure, code copied); the step-2
  candidates are rebuilt from the nano files (TTbar 1, 2, 3, 5, 7, 8, 9, 10); step-2 networks (3 seeds, floating
  point plus the one bit width) are trained on them; then the tree study's final chain.
- **Step-2 networks behind the 4 × 50 forests' step 1** (screening): the forests' own step 1 and window, only the
  step-2 scorer replaced. This isolates the step-2 ranking and was also used for the 8-bit and 6-bit input variants.
- Why the first is needed: rankers disagree on the outer choice of 11-13 % of tracks (3 × 20 against 4 × 50: 11.2 %;
  every network against 4 × 50: 12.3-13.1 %), and the window and the step-2 inputs follow the step-1 track.

## Results in detail (network in both steps, test files) [M]

### Own-cluster rates

IL1, top-1 / top-2, by |η| benchmark (denominator: crossings of matched tracks with an own cluster on IL1):

| ranker | all | 0.0 | 0.4 | 0.8 | 1.4 | 1.8 | 2.2 | 2.4 |
|---|---|---|---|---|---|---|---|---|
| crossings | 33,919 | 1,475 | 2,876 | 2,855 | 2,905 | 2,981 | 2,630 | 1,409 |
| seedlessRefit's attached is own | 0.924 | 0.961 | 0.956 | 0.949 | 0.900 | 0.910 | 0.886 | 0.887 |
| 3 × 20 forests | 0.934 / 0.950 | 0.967 / 0.972 | 0.966 / 0.973 | 0.954 / 0.965 | 0.896 / 0.924 | 0.904 / 0.932 | 0.924 / 0.940 | 0.925 / 0.936 |
| 4 × 50 forests | 0.947 / 0.956 | 0.972 / 0.974 | 0.971 / 0.973 | 0.962 / 0.967 | 0.924 / 0.942 | 0.926 / 0.944 | 0.940 / 0.947 | 0.944 / 0.954 |
| network 28, 8 bits | 0.933 / 0.950 | 0.963 / 0.971 | 0.961 / 0.972 | 0.948 / 0.962 | 0.892 / 0.926 | 0.912 / 0.935 | 0.926 / 0.937 | 0.930 / 0.944 |
| network 56, 8 bits | 0.943 / 0.955 | 0.961 / 0.966 | 0.966 / 0.970 | 0.953 / 0.964 | 0.918 / 0.940 | 0.924 / 0.943 | 0.939 / 0.948 | 0.935 / 0.947 |
| network 102, 8 bits | 0.951 / 0.958 | 0.974 / 0.975 | 0.972 / 0.974 | 0.967 / 0.971 | 0.930 / 0.944 | 0.928 / 0.943 | 0.945 / 0.951 | 0.941 / 0.952 |
| network 198, 8 bits | 0.953 / 0.959 | 0.974 / 0.975 | 0.972 / 0.973 | 0.964 / 0.967 | 0.936 / 0.947 | 0.938 / 0.947 | 0.943 / 0.950 | 0.944 / 0.957 |
| network 394, 8 bits | 0.953 / 0.958 | 0.967 / 0.969 | 0.973 / 0.974 | 0.964 / 0.966 | 0.939 / 0.947 | 0.939 / 0.946 | 0.944 / 0.949 | 0.943 / 0.952 |
| network 28, 6 bits | 0.929 / 0.950 | 0.957 / 0.968 | 0.958 / 0.973 | 0.945 / 0.966 | 0.892 / 0.927 | 0.903 / 0.931 | 0.922 / 0.934 | 0.923 / 0.941 |
| network 56, 6 bits | 0.940 / 0.954 | 0.963 / 0.970 | 0.964 / 0.971 | 0.950 / 0.962 | 0.915 / 0.941 | 0.915 / 0.938 | 0.935 / 0.948 | 0.932 / 0.943 |
| network 102, 6 bits | 0.942 / 0.954 | 0.969 / 0.972 | 0.966 / 0.970 | 0.958 / 0.964 | 0.914 / 0.936 | 0.919 / 0.942 | 0.931 / 0.946 | 0.931 / 0.947 |
| network 198, 6 bits | 0.951 / 0.958 | 0.970 / 0.972 | 0.972 / 0.974 | 0.965 / 0.967 | 0.932 / 0.945 | 0.928 / 0.945 | 0.940 / 0.949 | 0.944 / 0.955 |
| network 394, 6 bits | 0.949 / 0.957 | 0.971 / 0.973 | 0.970 / 0.973 | 0.959 / 0.965 | 0.933 / 0.945 | 0.931 / 0.945 | 0.939 / 0.946 | 0.938 / 0.952 |

Every surface, all |η|, top-1 / top-2 (outer surfaces: step 1; inner: step 2):

| ranker | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 |
|---|---|---|---|---|---|---|---|---|
| 3 × 20 forests | 0.934 / 0.950 | 0.950 / 0.963 | 0.974 / 0.981 | 0.977 / 0.983 | 0.950 / 0.960 | 0.947 / 0.963 | 0.944 / 0.968 | 0.919 / 0.963 |
| 4 × 50 forests | 0.947 / 0.956 | 0.958 / 0.964 | 0.977 / 0.981 | 0.978 / 0.983 | 0.957 / 0.964 | 0.954 / 0.967 | 0.955 / 0.971 | 0.933 / 0.966 |
| network 28, 8 bits | 0.933 / 0.950 | 0.952 / 0.962 | 0.969 / 0.980 | 0.975 / 0.982 | 0.956 / 0.963 | 0.952 / 0.964 | 0.953 / 0.970 | 0.932 / 0.964 |
| network 56, 8 bits | 0.943 / 0.955 | 0.954 / 0.962 | 0.973 / 0.981 | 0.975 / 0.982 | 0.957 / 0.964 | 0.954 / 0.965 | 0.952 / 0.971 | 0.936 / 0.968 |
| network 102, 8 bits | 0.951 / 0.958 | 0.958 / 0.965 | 0.974 / 0.981 | 0.977 / 0.982 | 0.959 / 0.965 | 0.956 / 0.966 | 0.956 / 0.973 | 0.937 / 0.968 |
| network 198, 8 bits | 0.953 / 0.959 | 0.960 / 0.964 | 0.977 / 0.981 | 0.978 / 0.983 | 0.958 / 0.965 | 0.957 / 0.968 | 0.955 / 0.972 | 0.940 / 0.969 |
| network 394, 8 bits | 0.953 / 0.958 | 0.960 / 0.964 | 0.976 / 0.982 | 0.978 / 0.983 | 0.959 / 0.965 | 0.957 / 0.966 | 0.958 / 0.973 | 0.940 / 0.968 |
| network 28, 6 bits | 0.929 / 0.950 | 0.947 / 0.962 | 0.967 / 0.981 | 0.975 / 0.982 | 0.949 / 0.961 | 0.951 / 0.962 | 0.951 / 0.970 | 0.930 / 0.965 |
| network 56, 6 bits | 0.940 / 0.954 | 0.955 / 0.963 | 0.971 / 0.980 | 0.975 / 0.982 | 0.956 / 0.965 | 0.953 / 0.965 | 0.950 / 0.971 | 0.932 / 0.967 |
| network 102, 6 bits | 0.942 / 0.954 | 0.954 / 0.962 | 0.970 / 0.980 | 0.976 / 0.982 | 0.953 / 0.963 | 0.951 / 0.965 | 0.954 / 0.971 | 0.938 / 0.969 |
| network 198, 6 bits | 0.951 / 0.958 | 0.960 / 0.965 | 0.976 / 0.981 | 0.977 / 0.983 | 0.959 / 0.965 | 0.956 / 0.967 | 0.957 / 0.973 | 0.938 / 0.968 |
| network 394, 6 bits | 0.949 / 0.957 | 0.960 / 0.964 | 0.974 / 0.981 | 0.978 / 0.983 | 0.959 / 0.965 | 0.956 / 0.966 | 0.957 / 0.972 | 0.938 / 0.969 |

- From 102 per slot at 8 bits every surface is within 0.3 points of the 4 × 50 forests or above them; IL1 is at or
  above seedlessRefit's attached cluster at every |η| from 56 per slot.
- At |η| 1.3-1.9 the networks of 198 and 394 per slot (8 bits) are 1.2-1.5 points above the 4 × 50 forests on IL1.

### Widths, with paired differences to the 3 × 20 forests

Core width ± error (95 % width), µm; Δ = network minus 3 × 20 forests, paired error. The same against the 4 × 50
forests is in the main table; its 95 % widths: 4 × 50 top choice b/c-daughter d0 539, prompt z0 1,394, displaced d0
10,350; inner top, second or skip 537, 1,035, 9,821.

| ranker | line | b/c-daughter d0 | Δ | prompt z0 | Δ | displaced d0 | Δ |
|---|---|---|---|---|---|---|---|
| 3 × 20 forests | top choice | 25.1 ± 1.4 (1008) | — | 98.8 ± 1.3 (3248) | — | 967 ± 80 (10224) | — |
| 3 × 20 forests | inner top, second or skip | 22.9 ± 1.1 (763) | — | 94.2 ± 1.1 (1909) | — | 548 ± 56 (10277) | — |
| network 28, 8 bits | top choice | 30.3 ± 2.1 (765) | +5.2 ± 1.6 | 97.2 ± 1.3 (1913) | −1.6 ± 0.7 | 933 ± 73 (9648) | −33 ± 66 |
| network 28, 8 bits | inner top, second or skip | 23.5 ± 1.2 (656) | +0.5 ± 0.7 | 92.7 ± 1.1 (1362) | −1.5 ± 0.5 | 628 ± 72 (9396) | +81 ± 44 |
| network 56, 8 bits | top choice | 25.0 ± 1.3 (604) | −0.1 ± 0.8 | 94.1 ± 1.0 (1470) | −4.6 ± 0.7 | 892 ± 77 (10320) | −74 ± 63 |
| network 56, 8 bits | inner top, second or skip | 22.5 ± 1.1 (588) | −0.4 ± 0.5 | 91.7 ± 1.0 (1153) | −2.5 ± 0.5 | 579 ± 69 (9559) | +32 ± 44 |
| network 102, 8 bits | top choice | 23.0 ± 1.2 (561) | −2.1 ± 0.8 | 90.8 ± 1.0 (1001) | −8.0 ± 0.8 | 864 ± 87 (10718) | −102 ± 65 |
| network 102, 8 bits | inner top, second or skip | 21.5 ± 1.0 (508) | −1.4 ± 0.6 | 90.2 ± 1.0 (949) | −4.0 ± 0.5 | 580 ± 71 (10704) | +32 ± 44 |
| network 198, 8 bits | top choice | 22.2 ± 1.3 (550) | −2.9 ± 0.9 | 90.0 ± 1.0 (871) | −8.8 ± 0.8 | 871 ± 93 (10814) | −95 ± 62 |
| network 198, 8 bits | inner top, second or skip | 21.5 ± 1.1 (489) | −1.4 ± 0.6 | 89.6 ± 1.0 (854) | −4.5 ± 0.5 | 535 ± 64 (10430) | −13 ± 33 |
| network 394, 8 bits | top choice | 22.6 ± 1.3 (544) | −2.4 ± 0.8 | 89.3 ± 1.0 (794) | −9.5 ± 0.8 | 795 ± 79 (10610) | −172 ± 58 |
| network 394, 8 bits | inner top, second or skip | 21.6 ± 1.1 (589) | −1.3 ± 0.5 | 89.4 ± 1.0 (856) | −4.7 ± 0.5 | 534 ± 64 (10128) | −14 ± 36 |
| network 28, 6 bits | top choice | 33.2 ± 2.6 (821) | +8.2 ± 2.1 | 99.1 ± 1.4 (2056) | +0.4 ± 0.7 | 944 ± 76 (9594) | −23 ± 65 |
| network 28, 6 bits | inner top, second or skip | 24.2 ± 1.3 (678) | +1.2 ± 0.8 | 92.8 ± 1.0 (1405) | −1.4 ± 0.4 | 646 ± 73 (9343) | +98 ± 47 |
| network 56, 6 bits | top choice | 26.4 ± 1.6 (628) | +1.3 ± 0.9 | 95.2 ± 1.1 (1668) | −3.6 ± 0.6 | 875 ± 78 (10134) | −92 ± 66 |
| network 56, 6 bits | inner top, second or skip | 22.7 ± 1.0 (600) | −0.2 ± 0.5 | 92.0 ± 1.0 (1253) | −2.1 ± 0.4 | 590 ± 70 (9512) | +43 ± 42 |
| network 102, 6 bits | top choice | 25.7 ± 1.6 (665) | +0.6 ± 0.9 | 94.4 ± 1.1 (1350) | −4.4 ± 0.7 | 899 ± 70 (10879) | −68 ± 63 |
| network 102, 6 bits | inner top, second or skip | 22.5 ± 1.2 (640) | −0.4 ± 0.7 | 92.2 ± 1.0 (1150) | −2.0 ± 0.4 | 566 ± 62 (10388) | +18 ± 48 |
| network 198, 6 bits | top choice | 22.1 ± 1.1 (521) | −2.9 ± 0.9 | 90.9 ± 1.0 (909) | −7.8 ± 0.7 | 831 ± 93 (10708) | −136 ± 63 |
| network 198, 6 bits | inner top, second or skip | 21.5 ± 1.0 (502) | −1.4 ± 0.5 | 90.6 ± 1.0 (911) | −3.5 ± 0.5 | 510 ± 58 (10302) | −38 ± 36 |
| network 394, 6 bits | top choice | 23.5 ± 1.3 (615) | −1.6 ± 0.9 | 91.5 ± 1.0 (916) | −7.3 ± 0.7 | 864 ± 89 (11059) | −102 ± 66 |
| network 394, 6 bits | inner top, second or skip | 21.6 ± 1.0 (541) | −1.3 ± 0.6 | 90.5 ± 1.1 (913) | −3.7 ± 0.5 | 500 ± 59 (10247) | −47 ± 32 |

- **The networks narrow the prompt-z0 tails most:** from 102 per slot at 8 bits the 95 % width of prompt z0 is
  794-1,001 µm with the top choice, against 1,394 (4 × 50), 3,248 (3 × 20) and seedlessRefit's 1,502.
- Against the 3 × 20 forests the displaced d0 differences are within 2 paired errors at every size (the 3 × 20 forests
  are weak there too).

### Displaced tracks: where the networks lose [M]

Network 102 per slot, 8 bits, network in both steps, against the forests (displaced matched test tracks; top choice
after the threshold): share of crossings with an own cluster where it is used / share of crossings without an own
cluster where a cluster is used anyway (number of such crossings).

| | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 |
|---|---|---|---|---|---|---|---|---|
| network | 0.899 / 0.247 | 0.896 / 0.270 | 0.922 / 0.349 | 0.927 / 0.242 | 0.872 / 0.370 | 0.858 / 0.424 | 0.843 / 0.533 | 0.776 / 0.510 |
| 4 × 50 forests | 0.905 / 0.269 | 0.918 / 0.242 | 0.939 / 0.331 | 0.936 / 0.227 | 0.900 / 0.284 | 0.878 / 0.341 | 0.859 / 0.449 | 0.790 / 0.585 |
| 3 × 20 forests | 0.891 / 0.459 | 0.908 / 0.425 | 0.938 / 0.466 | 0.940 / 0.277 | 0.899 / 0.520 | 0.880 / 0.571 | 0.864 / 0.565 | 0.790 / 0.665 |
| crossings without own cluster | 2,237 | 1,111 | 504 | 260 | 1,014 | 830 | 662 | 480 |

- On prompt tracks the same network uses the own cluster as often or more often on every surface (IL1 0.949
  against 0.943) and wrong clusters less often (IL1 17.7 % against 20.0 %, IL3 8.8 % against 14.2 %).
- The 3 × 20 forests attach wrong clusters to displaced tracks far more often than the network and still reach
  548 µm with the inner top, second or skip. So it is not one number that decides displaced d0: the network loses own clusters
  (−0.6 to −2.8 points on every surface) and attaches more wrong ones on the discs.
- Not explored: training with displaced tracks weighted up, or a threshold per surface; either would leave the
  pre-declared frozen chain.

### Threshold and seeds

Share of crossings (matched tracks, at least one filled slot) left empty by the threshold 0.1, validation file:
forests step 1 / step 2: 3 × 20 0.017 / 0.053, 4 × 50 0.023 / 0.062; networks 0.025-0.032 / 0.061-0.071 (28 per slot
the highest). The probability scale holds to within these shifts; 0.1 was not retuned.

Trials (validation top-1 of the kept trial; spread of the kept trials on validation / test, points; seeds
discarded by the rule):

| ranker | IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 |
|---|---|---|---|---|---|---|---|---|
| network 28, 8 bits | 0.931; 0.1 / 0.0; seed 2 discarded | 0.953; 1.1 / 0.9 | 0.971; 2.5 / 2.8; seed 0 discarded | 0.978; 0.1 / 0.1; seed 2 discarded | 0.954; 0.3 / 0.2 | 0.950; 0.0 / 0.1 | 0.950; 0.1 / 0.3 | 0.934; 0.8 / 0.7 |
| network 56, 8 bits | 0.942; 0.4 / 0.2 | 0.957; 0.6 / 0.5 | 0.974; 0.2 / 0.2 | 0.978; 0.3 / 0.3 | 0.955; 0.1 / 0.0 | 0.953; 0.2 / 0.2 | 0.952; 0.2 / 0.2 | 0.936; 1.1 / 0.7 |
| network 102, 8 bits | 0.948; 0.3 / 0.4 | 0.959; 0.1 / 0.1 | 0.975; 0.1 / 0.2 | 0.979; 0.0 / 0.1 | 0.956; 0.0 / 0.1 | 0.955; 0.2 / 0.3 | 0.955; 0.2 / 0.3 | 0.938; 0.4 / 0.3 |
| network 198, 8 bits | 0.951; 0.3 / 0.4 | 0.961; 0.0 / 0.0 | 0.978; 0.2 / 0.1 | 0.980; 0.1 / 0.1 | 0.959; 0.1 / 0.1 | 0.957; 0.1 / 0.1 | 0.959; 0.2 / 0.2 | 0.937; 0.1 / 0.1 |
| network 394, 8 bits | 0.951; 0.2 / 0.2 | 0.961; 0.1 / 0.1 | 0.978; 0.1 / 0.1 | 0.980; 0.1 / 0.0 | 0.957; 0.1 / 0.1 | 0.957; 0.1 / 0.1 | 0.957; 0.2 / 0.2 | 0.941; 0.1 / 0.2 |
| network 28, 6 bits | 0.931; 0.5 / 0.0; seed 2 discarded | 0.951; 1.1 / 0.9 | 0.971; 3.9 / 4.0 | 0.977; 0.1 / 0.2; seed 2 discarded | 0.948; 0.3 / 0.1 | 0.951; 0.3 / 0.4 | 0.948; 0.2 / 0.3 | 0.933; 0.9 / 0.6 |
| network 56, 6 bits | 0.938; 0.3 / 0.6 | 0.957; 0.3 / 0.3 | 0.973; 0.1 / 0.3 | 0.978; 0.3 / 0.3 | 0.953; 0.4 / 0.4 | 0.952; 0.4 / 0.2 | 0.950; 0.0 / 0.1 | 0.931; 0.5 / 0.5 |
| network 102, 6 bits | 0.938; 0.4 / 0.5 | 0.956; 0.2 / 0.2 | 0.972; 0.1 / 0.3 | 0.979; 0.0 / 0.1 | 0.954; 0.5 / 0.4 | 0.953; 0.2 / 0.2 | 0.955; 0.3 / 0.0 | 0.934; 0.3 / 0.6 |
| network 198, 6 bits | 0.949; 1.0 / 1.0 | 0.960; 0.0 / 0.2 | 0.977; 0.3 / 0.5 | 0.979; 0.1 / 0.0 | 0.957; 0.2 / 0.3 | 0.956; 0.2 / 0.2 | 0.955; 0.2 / 0.4 | 0.938; 0.5 / 0.3 |
| network 394, 6 bits | 0.947; 0.7 / 0.4 | 0.961; 0.2 / 0.1 | 0.975; 0.2 / 0.3 | 0.980; 0.1 / 0.0 | 0.955; 0.1 / 0.1 | 0.955; 0.0 / 0.0 | 0.956; 0.7 / 0.4 | 0.940; 0.5 / 0.2 |

- Trials launched: step 1, 60 in floating point (4 surfaces × 5 sizes × 3 seeds), each fine-tuned at four bit
  widths; step 2, 60 behind the forests' step 1 (each fine-tuned at four bit widths) and 120 in the network-in-both-
  steps chains (10 configurations × 4 surfaces × 3 seeds, each fine-tuned at its one bit width). Discarded by the
  rule: only at 28 per slot (the three cases in the table). At IL3, 28 per slot, two of three seeds trained 3 points
  below the third; the rule (1 point below the median) cannot flag a minority of one good trial, so the spread is
  reported as it is.
- From 56 per slot the test spread is at most 1.0 point on every surface, mostly 0.0-0.4.

## Step-2 networks behind the forests' step 1 (screening, no verdict) [M]

Only the step-2 scorer is replaced; step 1, its fit and the narrowed window are the 4 × 50 forests' own, so the
step-2 candidates and inputs are exactly those the forests' step 2 saw. Test files; widths as in the main table,
core width (difference to the 4 × 50 forests ± paired error), top choice / inner top, second or skip. Last column: the same size's
step-1 networks on their own (outer surfaces, test files), for the record.

| step-2 scorer (step 1: 4 × 50 forests) | IL1 top-1 / worst \|η\| against 4 × 50 | IL2 / ID1 / ID2 top-1 | b/c-daughter d0 | prompt z0 | displaced d0 | step-1 networks alone: IL3 / IL4 / ID3 / ID4 top-1 |
|---|---|---|---|---|---|---|
| 4 × 50 forests | 0.947 | 0.958 / 0.957 / 0.954 | 22.8 / 21.4 | 92.6 / 91.0 | 742 / 473 | 0.977 / 0.978 / 0.955 / 0.933 |
| network 102, floating point | 0.947 / −0.9 (2.4) | 0.957 / 0.958 / 0.955 | 24.8 (+2.0 ± 0.8) / 21.7 (+0.2 ± 0.3) | 91.9 (−0.7 ± 0.3) / 91.1 (+0.1 ± 0.3) | 905 (+163 ± 46) / 524 (+51 ± 27) | 0.975 / 0.977 / 0.956 / 0.938 |
| network 102, 8 bits | 0.947 / −1.1 (2.4) | 0.957 / 0.957 / 0.954 | 24.2 (+1.4 ± 0.8) / 21.8 (+0.3 ± 0.4) | 91.9 (−0.7 ± 0.4) / 91.1 (+0.1 ± 0.3) | 936 (+194 ± 47) / 516 (+43 ± 26) | 0.974 / 0.977 / 0.956 / 0.937 |
| network 102, 8 bits, inputs 8 bits | 0.946 / −1.0 (2.4) | 0.957 / 0.957 / 0.954 | 24.3 (+1.5 ± 0.7) / 21.5 (+0.1 ± 0.4) | 92.4 (−0.2 ± 0.4) / 91.1 (+0.1 ± 0.3) | 899 (+157 ± 45) / 515 (+42 ± 24) | 0.973 / 0.977 / 0.956 / 0.937 |
| network 198, 6 bits | 0.949 / −1.4 (2.4) | 0.959 / 0.956 / 0.956 | 22.9 (+0.1 ± 0.6) / 21.8 (+0.4 ± 0.3) | 91.2 (−1.5 ± 0.4) / 90.7 (−0.3 ± 0.3) | 725 (−17 ± 50) / 468 (−5 ± 23) | 0.976 / 0.977 / 0.957 / 0.938 |
| network 198, 6 bits, inputs 6 bits | 0.938 / −1.8 (1.8) | 0.958 / 0.954 / 0.953 | 24.2 (+1.3 ± 0.7) / 21.7 (+0.3 ± 0.3) | 94.5 (+1.9 ± 0.4) / 91.5 (+0.5 ± 0.3) | 845 (+103 ± 49) / 492 (+19 ± 25) | 0.972 / 0.977 / 0.956 / 0.938 |
| network 394, 8 bits | 0.952 / −0.4 (2.4) | 0.960 / 0.958 / 0.957 | 22.0 (−0.8 ± 0.6) / 21.5 (+0.0 ± 0.4) | 90.1 (−2.5 ± 0.4) / 90.6 (−0.4 ± 0.3) | 784 (+42 ± 56) / 445 (−29 ± 23) | 0.976 / 0.978 / 0.958 / 0.940 |

- **Floating point and 8 bits are the same** within errors (102 per slot).
- **8-bit inputs cost nothing measurable** (102 per slot: 24.3 / 92.4 / 899 µm against 24.2 / 91.9 / 936 µm with
  12-bit inputs, IL1 0.946 against 0.947). So the cheaper LUT multiplications and the packing of two 8-bit products
  per DSP slice (section "Cost") are open. **6-bit inputs cost** (198 per slot, 6 bits: IL1 −1.1 points, prompt z0
  top choice +3.3 µm against 12-bit inputs).
- Behind the forests' step 1, 198 per slot (6 bits) and 394 per slot (8 bits) pass all six width conditions;
  198 misses the IL1 condition at |η| 2.4 (−1.4 points). At 102 per slot displaced d0 is within two paired errors
  with the inner top, second or skip (+43 ± 26 µm) but not with the top choice (+194 ± 47 µm).
- The step-2 network of 102 per slot reaches IL1 0.947 here and 0.951 behind its own step 1 and window: the
  network's own step 1 does not hurt its step 2; the displaced-d0 loss is present in both placements.
- The step-1 networks alone are within 0.5 points of the 4 × 50 forests on IL3 and IL4, and above them on ID3
  (+0.1 to +0.3) and ID4 (+0.4 to +0.7).

## One shared network per step with a surface input (side variant, screening) [M]

One network per step for the four surfaces, with four binary surface inputs; floating point and 8 bits; sizes 102 and
198; step 2 behind the 4 × 50 forests' step 1 (as in the previous section). Same columns as the previous table.

| step-2 scorer (step 1: 4 × 50 forests) | IL1 top-1 / worst \|η\| against 4 × 50 | IL2 / ID1 / ID2 top-1 | b/c-daughter d0 | prompt z0 | displaced d0 | step-1 network alone: IL3 / IL4 / ID3 / ID4 top-1 |
|---|---|---|---|---|---|---|
| 4 × 50 forests | 0.947 | 0.958 / 0.957 / 0.954 | 22.8 / 21.4 | 92.6 / 91.0 | 742 / 473 | 0.977 / 0.978 / 0.955 / 0.933 |
| shared network 102, 8 bits | 0.931 / −3.3 (1.8) | 0.952 / 0.958 / 0.956 | 24.4 (+1.6 ± 0.8) / 22.0 (+0.6 ± 0.5) | 95.1 (+2.5 ± 0.5) / 92.1 (+1.1 ± 0.3) | 1044 (+302 ± 50) / 542 (+69 ± 29) | 0.970 / 0.973 / 0.953 / 0.934 |
| shared network 198, 8 bits | 0.939 / −2.2 (2.4) | 0.954 / 0.958 / 0.956 | 22.7 (−0.1 ± 0.6) / 21.6 (+0.2 ± 0.4) | 93.1 (+0.5 ± 0.4) / 91.2 (+0.2 ± 0.3) | 1056 (+314 ± 50) / 542 (+69 ± 26) | 0.972 / 0.972 / 0.956 / 0.934 |

- **One network per surface is better:** at 102 per slot, in the same placement, the shared network is 1.6 points
  lower on IL1 (0.931 against 0.947), 3.2 µm wider in prompt z0 and 108 µm wider in displaced d0 with the top
  choice (1,044 against 936 µm). At 198 per slot it is still below every per-surface network from 56 per slot on IL1.
- It would save the per-surface copies of the OT-input part of the context: about 1,800 of the 12,672 DSPs per
  processor at 102 per slot [E]. Not worth the loss here.
- Memory: these step-2 trainings (all four surfaces' slots in one process) peaked at 1.28-1.32 GB; my guard (1.3 GB)
  stopped three of the six, so step 2 has two trials at 102 and one at 198 per slot. Below the 1.4 GB rule.

## Cost [E]

**Counting.** One track per clock per link, 2 pipelines per processor, the two-step form with 8 / 4 / 8 / 4 slots in
each step: 48 slot evaluations per pipeline, every multiplication one DSP slice per clock.
- Per slot: the 6 per-slot inputs into the first layer, then the hidden layers and the output.
- Once per (track, surface): the first layer's context part, the same for every slot of that surface: 19 numeric
  inputs in step 1 and 26 in step 2 (the step-1 outputs added), times the first layer's width. The 8 binary inputs
  (7 hit-pattern bits, "has outer cluster") select a weight into the sum (a multiplexer and an adder), no
  multiplication.
- This split of the first layer is exact (the same arithmetic as a dense layer, regrouped). Without it, a dense layer
  multiplies every input in every slot: the "dense" column.

| size | layers | multiplications per slot (dense, step 1 / step 2) | context per (track, surface), step 1 / 2 | per pipeline | DSPs per processor (share of 12,288) | LUTs, adders and activations: adder tree (share of 1.73 M) / sums in DSP cascade | LUTs if every multiplication is in LUTs, 8 bits / 6 bits | clocks per network: adder tree / DSP cascade | two-step chain against 4 × 50 / 3 × 20 forests, clocks |
|---|---|---|---|---|---|---|---|---|---|
| 28 | 6 → 4 → 1 | 28 (136 / 164) | 76 / 104 | 2,064 | 4,128 (34 %) | 97k (6 %) / 4k | 81-161k / 41-98k | 13 / 19 | +2 / +6 (cascade +14 / +18) |
| 56 | 6 → 8 → 1 | 56 (272 / 328) | 152 / 208 | 4,128 | 8,256 (67 %) | 193k (11 %) / 8k | 161-323k / 81-196k | 14 / 23 | +4 / +8 (cascade +22 / +26) |
| 102 | 6 → 8 → 6 → 1 | 102 (318 / 374) | 152 / 208 | 6,336 | 12,672 (103 %) | 287k (17 %) / 13k | 228-455k / 116-249k | 21 / 34 | +18 / +22 (cascade +44 / +48) |
| 198 | 6 → 16 → 6 → 1 | 198 (630 / 742) | 304 / 416 | 12,384 | 24,768 (202 %) | 557k (32 %) / 21k | 446-893k / 228-492k | 22 / 42 | +20 / +24 (cascade +60 / +64) |
| 394 | 6 → 24 → 10 → 1 | 394 (1,042 / 1,210) | 456 / 624 | 23,232 | 46,464 (378 %) | 1,023k (59 %) / 33k | 809-1,619k / 417-850k | 23 / 54 | +22 / +26 (cascade +84 / +88) |

- **Adders and activations:** one adder per product (bias and context included) at 20 LUTs (the hardware document's
  "a 16-bit subtraction is about 16 LUTs", widened to 20 bits for the accumulation; the per-column weight exponents
  need this width), 10 LUTs per ReLU with saturation and rounding. Alternatively the sums go into the DSP slices'
  post-adders as multiply-add cascades: about no adder LUTs, one clock per term.
- **An 8-bit multiplication in LUTs:** the weights are constants, so a product is a sum of shifted copies of the input,
  one per non-zero signed digit of the weight (on average about 2.7 for 8 bits, at most 4): 1-3 additions of 16-20
  bits, i.e. **20-40 LUTs with a 12-bit input** (8-bit weight), **10-25 LUTs** with a 6-bit weight; an 8-bit
  activation times an 8-bit weight 15-30 LUTs. With a 6-bit input and a 6-bit weight each of the 12 product bits is
  a function of 6 input bits, one LUT6 each: at most 12 LUTs. These use the hardware document's adder cost, not a
  synthesis.
- **Latency:** per layer a multiplication (3 clocks), the adder tree (one level per clock: ⌈log2 terms⌉) and ReLU
  with rounding (1). The OT-input part of the context can be formed during the projection and the fetch; its late
  part (number of clusters in the window, the outer cluster's values) has about 5 terms, as short as the per-slot
  sum, so the context adds no clock. Forests: 10 clocks (3 × 20) and 12 (4 × 50). The chain runs a network
  twice in sequence, so the difference counts twice; the tree study's two-step chain is 110-131 clocks with the top
  choice and 123-146 with the inner top, second or skip.
- **Mixed placements for the sizes that do not fit:**
  - 102 per slot with the first layer and the context in DSPs and the hidden layers in LUTs: 7,488 DSPs (61 %) and
    5,184 multiplications of 8 × 8 bits in LUTs, 78-156k LUTs, plus the 287k of adders.
  - 198 per slot: its first layer and context alone need 14,976 DSPs (122 %); everything in LUTs at 6 bits is
    228-492k LUTs of multiplications plus 557k of adders, 0.79-1.05 M LUTs (45-61 %), against the 4 × 50 forests'
    710k high-cost and 185k low-cost.
  - Two 8-bit multiplications that share one operand fit one DSP48E2 slice (AMD white paper WP486, "Deep learning with
    INT8 optimization"; from memory, not re-read now). Every per-slot input is multiplied by all first-layer weights,
    so with 8-bit inputs the first layer could pack two per slice. Not with 12-bit inputs. Not costed further.
- The forests use almost no DSPs. A network trades their LUTs for DSPs only if its sums also go into the DSP
  slices; with adder trees in LUTs, the network of 56 per slot needs more LUTs than the 3 × 20 forests (193k against
  159k / 58k) on top of 8,256 DSPs.

## Choices made, and what each traded away

1. **The first layer split into a per-slot part and a once-per-(track, surface) part.** Exact; it changes only the
   count: 28-394 multiplications per slot instead of 136-1,210 dense. Traded away: nothing in performance; the
   physicist's "inputs → 4 → 1" counting assumed fewer inputs per slot, so my ladder is by per-slot work.
2. **Input formats from the median, per input** (the amendment, before the first full training). Traded away: one
   common input format; each input has its own binary point, which in firmware it has anyway.
3. **One weight exponent per input column** instead of one per layer. Traded away: adder width (alignment of products
   with different exponents), counted at 20 LUTs per adder.
4. **"8 bits" and "6 bits" mean weights and hidden activations; inputs at 12 bits** in the verdict. Traded away:
   cheaper LUT multiplications and DSP packing with 8-bit inputs. The 8-bit and 6-bit input variants are measured
   with the step-2 networks behind the forests' step 1 only.
5. **Threshold 0.1 frozen**, not retuned for the networks (pre-declared). Traded away: a possible gain on displaced
   tracks from a threshold chosen per network.
6. **Kept trial per surface network,** independently (different seeds per surface). Traded away: nothing measured;
   it is the per-network form of the training policy (best by validation).
7. **Window re-sized from each network's own step 1,** as the tree study did per forest. Traded away: one common
   window table; the comparison is chain against chain.
8. **In the network-in-both-steps chains the step-2 networks were fine-tuned only at that chain's bit width.** Traded
   away: floating-point and 8-bit-input chains (not built).
9. **Coefficient tables with H→ττ 1-5,** exactly as the tree study built them. Traded away: a TTbar-only table; it
   keeps the comparison with the trees exact.
10. **60 epochs at a fixed learning rate schedule,** checked on IL1 only (learning rates 10⁻² and 3 × 10⁻² converged
    worse). Traded away: a per-size tuning; at 198-394 per slot the validation loss was still falling slowly.
11. **My own guard (lock and log under this study's directory)** using the tree study's measuring functions:
    the tree study's lock would have written into its directory and blocked the other agent.

## Choices for the physicist

1. **3 × 20-level ranking on DSPs:** network of 56 per slot, 8 bits: 8,256 DSPs per processor (67 %). Then:
   - (a) sums as an adder tree in LUTs: about 193k LUTs, chain 8 clocks longer than with the 3 × 20 forests; or
   - (b) sums in DSP multiply-add cascades: about 8k LUTs, chain 26 clocks longer.
   Against keeping the 3 × 20 forests: 159k LUTs (high-cost) or 58k (low-cost), no DSPs.
2. **4 × 50-level ranking:** keep the 4 × 50 forests (710k / 185k LUTs, no DSPs); or take the network of 102 per slot
   at 8 bits, which equals or beats them in every own-cluster rate, in b/c-daughter d0 and in prompt z0 (and its 95 %
   width), but is 107-123 µm wider in displaced d0. It needs 12,672 DSPs (103 %), or 7,488 DSPs with its hidden
   layers in LUTs (78-156k LUTs more), plus 287k LUTs of adder tree or a DSP cascade (chain +18 or +44 clocks).
   With 8-bit inputs (measured to cost nothing) the packing of two 8-bit products per DSP slice could bring its
   first layer to about half its DSPs; that packing is from memory and not costed in detail.
3. **Displaced tracks:** accept the loss, or ask for one more measurement: training with displaced tracks weighted up,
   and a threshold per surface chosen on the validation file. Both leave the frozen chain; about 1 hour [E].
4. **Next step regardless:** the rerun on the tables with H→ττ mixed in, once the other agent's tables are final.

## What was not done

- The rerun on the tables with H→ττ mixed in (later step). H→ττ 7 and 8 untouched.
- Synthesis: no hls4ml or Vivado run; every DSP, LUT and clock number is a desk estimate.
- Network-in-both-steps chains in floating point and with 8-bit or 6-bit inputs (only behind the forests' step 1).
- The shared network in the network-in-both-steps chain; the shared network has 1-2 step-2 trials (memory) and
  was tried at two sizes only.
- Retuning the threshold or the leave-out price for networks; displaced-track weighting; more than 3 seeds.
- DSP packing of two 8-bit products per slice, and the second option on all four layers (as in the tree study).
- No detector conclusion: the angle differences are inputs as in the forests; the angles are placeholders and the
  cluster network is a stand-in for the sensor.

## Resources [M]

- **Machine rule broken twice, in the first 20 minutes, on new scripts:** the input-cache builder peaked at 1.73 GB
  (its statistics step over all training slots, not in the dry run) and the first dry run of the training script at
  1.46 GB by the guard's poll (1.81 GB by its own peak counter), because the dry run still loaded every training slot.
  Both were killed by my guard (limit then 1.4 GB). Since then every new script was dry-run under a guard of 1.0-1.3
  GB first. Six further kills at my lower guard limits, all below 1.4 GB: 1.12 GB (limit 1.0), 1.33 and 1.30 GB
  (limit 1.3; a memory test and the first evaluation of all configurations in one process, then split into one
  process per configuration), and 1.31, 1.32, 1.31 GB (three shared-network step-2 trainings).
- Peaks of completed jobs: per-surface trainings 0.46-1.12 GB, shared-network step-2 trainings 1.28-1.29 GB,
  evaluations 0.95-1.17 GB, candidate rebuilds 0.89-0.99 GB.
- One job at a time throughout; 325 guarded jobs (log `logs/guarded_runs.log`).
- Internal disk free 23,818-24,152 MB, read before every job. Outputs 2.1 GB on WDMac
  (`/Volumes/WDMac/smartpixels_scratch/slot_network_ranker/`). Nothing deleted; dry runs carry `_dry`.
- Between 07:23 and 08:02 no job of mine ran (the logs have no entry); times above are as read with `date`.

## Code and data

- Code: `/Users/nmangane/smartpixels/scratch_local/slot_network_ranker/`
  - `snr.py` (definitions, file roles, input slots, choices, rates), `build_cache.py` (input caches, truth screen),
    `qnet.py` (networks, fixed-point formats, training), `train_nets.py` (one surface, size, seed per call),
    `fullchain.py` (network step 1, step-1 fit, window, step-2 candidates; partb's code copied with this study's
    paths and TTbar files only), `check_chain.py`, `chain.py` (the tree study's final chain), `repro.py`,
    `select_eval.py` (selection on validation, test rates, chain, paired bootstrap), `diag_displaced.py`, `cost.py`,
    `report.py`, `guard.py`, and the drivers `run_hybrid.sh`, `run_full.sh`, `run_eval.sh`, `run_outer.sh`,
    `run_shared.sh`.
  - The tree study's code is imported, not modified.
- Data: `cache/` (input caches), `models/` (networks with integer weights and formats, chain tables), `chain/`
  (network step-1 fits, windows, step-2 candidates), `eval/` (scores, training logs, `select_eval_full_<size>_<bits>.json`,
  `select_eval_outer_*.json`, `repro_trees.json`, `check_chain.json`, `diag_displaced_102_w8a8i12.json`), `logs/`.
