# Learning curve of the track-quality heads, and 3x the tree complexity

2026-11-21 CST (runs 11:34-12:24). Answer to the physicist's two questions: what would the six track-quality heads gain from
2x, 3x or 5x the training sample, and what would they gain from about three times the tree complexity? Placeholder angles
and a stand-in cluster CNN: numbers only, no design conclusion. Code: ngtagger-train `twolayer-heads`,
`eval_refitq/tagger_sp/learning_curve.py` and `learning_curve_report.py`. Outputs:
`/Volumes/WDMac/smartpixels_scratch/two_layer_heads/learning_curve/` (`curves.json` plus one record per window).
Extrapolations are marked "estimate"; everything else is measured.

## Conclusions

1. **More data: today's model is flat almost everywhere.** There are 126 cases (6 heads x 21 combinations of scenario,
   collection and window). In 111 the predicted gain at 5x the training events is below the head's test-sample error
   (flat). 12 are between (slow), and 3 are still rising: the φ head in the displaced window of AAAA (prompt
   collection), AAAI (extended) and AAAA's replay notruncfloat inputs. The median predicted gain is 0.24 of the
   test-sample error at 2x and 0.39 at 5x. (estimates from measured curves)
2. **In physical units:**
   - Prompt d0 width, AAAA extended: 34.95 µm now, 34.84 µm at 5x (test-sample error 0.24 µm). IIAA: 87.77 to 87.73 µm.
   - Displaced d0 width, AAAA extended: 2171 to 2125 µm (−2 %; test-sample error 60 µm).
   - Clean-head AUC, prompt window: +0.002 to +0.006 at 5x (test-sample error 0.006 to 0.010). (estimates)
3. **The power-law fits hold up.** Fitted to the fractions 1/8 to 3/4 only, the curve predicts the full-sample point
   within 2 errors in 124 of 126 cases (median 0.7 errors). The exception is AAAA extended prompt 1/R at +5.9 errors:
   the full-sample point lies above the curve, so a pure power law does not describe that curve.
4. **Quantized inputs are not hungrier.** On the enlarged prompt sample, AAAA at trunc4444 (4/4/4/4) has 1 case of 12
   that is not flat. The notruncfloat replay inputs on the same events have 3 (d0, 1/R and φ, displaced window).
5. **3x tree complexity clearly helps one head: 1/R in the prompt window.**
   - AAAA and IAAA, both collections, and AAAA's replay notruncfloat: +0.005 to +0.015 nats per track with every 3x
     shape. That is a 0.5-1.4 % narrower 1/R width (mostly 1.0-1.4 %), 5-15 paired errors, up to about twice the
     test-sample error.
   - IIAA (both collections) and AAAA at trunc4444: only at depth 4 or 5 (0.4-0.9 % narrower). Depth 3 x 300 rounds
     gives nothing there; there it chose the learning rate 0.033, whereas it chose 0.1 where it gains.
   - Everywhere else the changes are small and go both ways. Medians over 96 cases (paired errors; more than 2 errors
     better / worse):

     | shape | median change | better | worse |
     |---|---|---|---|
     | depth 3, 300 rounds | +0.0003 nats | 22 | 5 |
     | depth 4, about 141 rounds | +0.0007 nats | 26 | 8 |
     | depth 5, about 69 rounds | −0.005 nats | 20 | 10 |

     Depth 5's losses are mostly the z0 head in the displaced window (up to −0.06 nats).
6. **Data against capacity.** At 5x the data (estimate), the 3x shapes' advantage over today's model grows a little:
   median +0.0006, +0.0011 and +0.0057 nats for the three shapes, and none is worse by more than 2 errors. Depth 5
   is data-limited (worse than today now, better at 5x). Reading: the prompt 1/R head is capacity-limited now; the
   other heads are limited by neither capacity nor data at the precision this test sample resolves.
7. **Resources** (estimates; section "Resources" below):
   - Today: about 4,200 comparators per window (6 heads x 100 trees x 7 nodes), 8,400 per collection. Roughly 50-65 k
     LUT6 per window and 6-10 clock cycles.
   - The 3x shapes: 3.0x the comparators by construction; about 2.5-3x the LUTs; 1-2 more clock cycles.
8. **Not included: the start-radius head.** Its training job peaks above 1.5 GB, so it has to go through the lane. The
   same curve (cumulative form, 21 fits per scenario and collection, AAAA/IAAA/IIAA x both collections) would take
   about 35-40 lane minutes. Not run; it is waiting for a go.

## What was done

- **Recipe:** retrain_heads.py's deterministic trial 0, i.e. `joint_heads.fit` at lambda 0, XGBoost hist, depth 3,
  100 rounds, learning rate 0.1, no subsampling, six heads jointly per window. It is trained on nested subsets of the
  **training events**: fractions 1/8, 1/4, 1/2, 3/4 and 1, with 5 random event orders per fraction (each nested over
  the fractions).
  - The validation and test events are fixed.
  - TTbar files 4 and 6 stay out of training and evaluation, as in the recipe.
  - Each subset model is trained with its own winsorisation cap and constants, as the recipe would be at that size.
- **Scoring:** every model is scored on the same test events with the full sample's loss definition (cap, constant,
  bending constant):
  - per head, the information over the constant (nats per track, as in seed_spread.md);
  - the width heads' effective width W = exp(L − 1/2) and their 1-sigma coverage;
  - the clean head's AUC.
- **Samples:**
  - Nano inputs (notruncfloat), prompt and extended collections: AAAA, AAAI, IAAA (844 training events) and IIAA
    (703); IIII's outer-tracker heads (prompt).
  - The replay's inputs on the enlarged prompt sample (scan p2x, 844 training events): AAAA notruncfloat and trunc4444.
  - Test events: 215 (175 for IIAA).
- **Truth-leak guard:** the input titles were screened with `refuse_truth_inputs` on one source file per sample (on
  top of the screen at cache build).
- **Fit:** information(N) = I_inf − β (N / N_now)^−c, with β ≥ 0, c from 0.1 to 2 (grid), and I_inf and β by least
  squares, fitted to all 21 points. Gain at s x the sample: β (1 − s^−c).
- **Uncertainty:** 200 joint bootstrap resamples of the test events and of the 5 subsets per fraction. This gives the
  ± on gains and the leave-last-out check.
- **Verdict** (pre-declared):
  - flat: gain at 5x below the test-sample error of that head's information now;
  - still rising: gain at 2x above it;
  - slow: in between.
- **Capacity shapes:** about 3x today's comparators (internal nodes summed over every tree), fixed at the full
  sample on the validation events only, then trained unchanged at every subset:
  - depth 3 with 300 rounds;
  - depth 4 and depth 5, with the round count where the measured node total reaches 3x (140-142 and 68-70 rounds).
  - Learning rate: chosen per shape from a grid (0.02 / 0.033 / 0.05 / 0.1 at depth 3; 0.03 / 0.05 / 0.1 / 0.2 at depth
    4 and 5) by the recipe's rule, the five width heads' summed validation information.
  - Scope: AAAA, IAAA, IIAA (both collections) and the two replay samples. AAAI and IIII have today's model only.
- **Machine:** each run took 0.4-7 min outside the lane (peak 0.55-0.84 GB, 4 threads, low priority beside the lane's
  jobs). 39 min in all.

## Resources: the proxy and today's model (estimates; not a synthesis)

- **Proxy:** comparators, the internal nodes summed over every tree. A fully unrolled BDT (conifer's style) has one
  comparator per internal node; it then selects one leaf per tree and sums the leaves per output. Resources scale with
  the node count; latency follows the depth (leaf select) and log2 of the tree count (the adder tree).
- **Mapping:** XGBoost's `one_output_per_tree` adds one tree per head per round, so the six heads never share a tree.
  The CMSSW export splits each window's booster into six single-output conifer models. In hardware that is six BDTs
  side by side on the same inputs, for each of the two windows (prompt and displaced, chosen per track by |d0|).
- **Today, measured:** 4,190-4,200 comparators per window (full trees: 6 x 100 x 7 = 4,200), 600 trees and 4,800
  leaves per window. Two windows: about 8,400 comparators per collection.
- **Rule of thumb** (assuming 16-bit fixed-point inputs, thresholds and leaves, UltraScale+ LUT6 with carry chains):

  | part | assumption | per window |
  |---|---|---|
  | comparators | 4-8 LUT6 each (a comparison against a constant) | 17-34 k |
  | leaf select | about 2 LUT6 per output bit at depth 3 (32 per tree) | about 19 k |
  | sums | 99 adders of about 18 LUT6 per output | about 11 k |
  | **total** | to within about a factor 2 | **about 50-65 k LUT6** (100-130 k for both windows) |

  Latency: one comparison level, 1-2 leaf-select levels and ceil(log2 100) = 7 adder levels, i.e. 6-10 clock cycles
  (25-40 ns at 240 MHz).
- **The 3x shapes** (same rule):

  | shape | comparators | leaf select | adders | LUTs, total | latency |
  |---|---|---|---|---|---|
  | depth 3, 300 rounds | 3x | 3x | 3x | about 3x | +2 adder levels |
  | depth 4, about 141 rounds | 3x | about 2.8x (16 leaves per tree) | 1.4x | about 2.6-3x | +1 adder level, about +1 leaf-select level |
  | depth 5, about 69 rounds | 3x | about 2.8x | 0.7x | about 2.5-3x | about +1-2 leaf-select levels |

  So 1-2 more clock cycles in each case.

## Tables

### Table 1: gains of today's model at 2x, 3x and 5x the training events (estimates)

Information over the constant, nats per track, on the fixed test events. "now": the full training sample ± the test-sample error (event bootstrap). Gains: the fitted curve's rise from now, ± the joint bootstrap (test events and event subsets). c: the fitted exponent. Leave-last-out: the full-sample point minus the prediction of the fit to the fractions below 1, in units of its error. Verdict: flat = gain at 5x below the test-sample error; still rising = gain at 2x above it; slow = between.

| scenario | inputs | window | head | now | gain 2x | gain 3x | gain 5x | c | leave-last-out | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| AAAA | extended | displaced | clean | 0.3121 ± 0.0069 | +0.0004 ± 0.0003 | +0.0005 ± 0.0005 | +0.0007 ± 0.0008 | 0.80 | +0.9 | flat |
| AAAA | extended | displaced | d0 | 0.8042 ± 0.0337 | +0.0130 ± 0.0085 | +0.0175 ± 0.0128 | +0.0212 ± 0.0176 | 0.94 | -0.7 | flat |
| AAAA | extended | displaced | z0 | 1.1712 ± 0.0302 | +0.0085 ± 0.0073 | +0.0110 ± 0.0110 | +0.0127 ± 0.0150 | 1.24 | -1.7 | flat |
| AAAA | extended | displaced | tanl | 0.5054 ± 0.0212 | +0.0054 ± 0.0046 | +0.0067 ± 0.0067 | +0.0075 ± 0.0087 | 1.56 | +0.9 | flat |
| AAAA | extended | displaced | rinv | 0.7058 ± 0.0545 | +0.0239 ± 0.0249 | +0.0321 ± 0.0382 | +0.0387 ± 0.0537 | 0.96 | -0.9 | flat |
| AAAA | extended | displaced | phi | 0.3079 ± 0.0813 | +0.0121 ± 0.0243 | +0.0154 ± 0.0368 | +0.0177 ± 0.0510 | 1.34 | -0.4 | flat |
| AAAA | extended | prompt | clean | 0.0512 ± 0.0022 | +0.0004 ± 0.0003 | +0.0006 ± 0.0004 | +0.0007 ± 0.0006 | 0.68 | -0.7 | flat |
| AAAA | extended | prompt | d0 | 0.1814 ± 0.0054 | +0.0018 ± 0.0011 | +0.0025 ± 0.0018 | +0.0032 ± 0.0026 | 0.62 | -1.5 | flat |
| AAAA | extended | prompt | z0 | 0.8225 ± 0.0491 | +0.0067 ± 0.0100 | +0.0090 ± 0.0156 | +0.0107 ± 0.0224 | 1.00 | +1.8 | flat |
| AAAA | extended | prompt | tanl | 0.5981 ± 0.0301 | +0.0052 ± 0.0045 | +0.0073 ± 0.0071 | +0.0091 ± 0.0102 | 0.72 | -1.7 | flat |
| AAAA | extended | prompt | rinv | 0.4497 ± 0.0065 | +0.0006 ± 0.0006 | +0.0009 ± 0.0009 | +0.0011 ± 0.0013 | 0.78 | +5.9 | flat |
| AAAA | extended | prompt | phi | 0.1593 ± 0.0065 | +0.0008 ± 0.0005 | +0.0010 ± 0.0008 | +0.0012 ± 0.0010 | 1.04 | -1.2 | flat |
| AAAA | prompt | displaced | clean | 0.4613 ± 0.0075 | +0.0010 ± 0.0010 | +0.0013 ± 0.0015 | +0.0016 ± 0.0021 | 0.96 | +1.6 | flat |
| AAAA | prompt | displaced | d0 | 1.0485 ± 0.0378 | +0.0197 ± 0.0158 | +0.0280 ± 0.0249 | +0.0361 ± 0.0359 | 0.58 | -0.8 | flat |
| AAAA | prompt | displaced | z0 | 1.2805 ± 0.0363 | +0.0296 ± 0.0200 | +0.0407 ± 0.0312 | +0.0504 ± 0.0445 | 0.80 | -0.5 | slow |
| AAAA | prompt | displaced | tanl | 0.5345 ± 0.0301 | +0.0072 ± 0.0067 | +0.0089 ± 0.0092 | +0.0099 ± 0.0112 | 1.66 | +1.1 | flat |
| AAAA | prompt | displaced | rinv | 0.8729 ± 0.0545 | +0.0118 ± 0.0100 | +0.0157 ± 0.0147 | +0.0186 ± 0.0196 | 1.06 | -0.2 | flat |
| AAAA | prompt | displaced | phi | 0.5322 ± 0.0343 | +0.0538 ± 0.0320 | +0.0811 ± 0.0506 | +0.1116 ± 0.0735 | 0.26 | -1.9 | still rising |
| AAAA | prompt | prompt | clean | 0.0369 ± 0.0021 | +0.0005 ± 0.0003 | +0.0007 ± 0.0005 | +0.0009 ± 0.0007 | 0.54 | -0.7 | flat |
| AAAA | prompt | prompt | d0 | 0.1844 ± 0.0056 | +0.0012 ± 0.0007 | +0.0016 ± 0.0011 | +0.0020 ± 0.0015 | 0.84 | -0.8 | flat |
| AAAA | prompt | prompt | z0 | 0.8531 ± 0.0605 | +0.0073 ± 0.0101 | +0.0098 ± 0.0158 | +0.0118 ± 0.0227 | 0.98 | +0.4 | flat |
| AAAA | prompt | prompt | tanl | 0.6060 ± 0.0331 | +0.0037 ± 0.0042 | +0.0050 ± 0.0066 | +0.0060 ± 0.0094 | 0.92 | -1.3 | flat |
| AAAA | prompt | prompt | rinv | 0.4564 ± 0.0065 | +0.0010 ± 0.0006 | +0.0014 ± 0.0010 | +0.0019 ± 0.0014 | 0.46 | -1.0 | flat |
| AAAA | prompt | prompt | phi | 0.1641 ± 0.0061 | +0.0017 ± 0.0009 | +0.0024 ± 0.0015 | +0.0031 ± 0.0021 | 0.56 | -0.9 | flat |
| AAAA | replay notruncfloat | displaced | clean | 0.4615 ± 0.0078 | +0.0011 ± 0.0011 | +0.0015 ± 0.0017 | +0.0019 ± 0.0025 | 0.96 | +1.5 | flat |
| AAAA | replay notruncfloat | displaced | d0 | 1.0473 ± 0.0367 | +0.0278 ± 0.0168 | +0.0404 ± 0.0266 | +0.0533 ± 0.0387 | 0.46 | -1.2 | slow |
| AAAA | replay notruncfloat | displaced | z0 | 1.2781 ± 0.0397 | +0.0234 ± 0.0155 | +0.0319 ± 0.0239 | +0.0391 ± 0.0335 | 0.86 | +0.2 | flat |
| AAAA | replay notruncfloat | displaced | tanl | 0.5287 ± 0.0327 | +0.0094 ± 0.0072 | +0.0116 ± 0.0102 | +0.0128 ± 0.0130 | 1.66 | +0.2 | flat |
| AAAA | replay notruncfloat | displaced | rinv | 0.8731 ± 0.0568 | +0.0326 ± 0.0175 | +0.0467 ± 0.0277 | +0.0607 ± 0.0403 | 0.54 | -1.1 | slow |
| AAAA | replay notruncfloat | displaced | phi | 0.5254 ± 0.0402 | +0.0434 ± 0.0519 | +0.0587 ± 0.0800 | +0.0715 ± 0.1133 | 0.90 | -0.8 | still rising |
| AAAA | replay notruncfloat | prompt | clean | 0.0370 ± 0.0020 | +0.0008 ± 0.0003 | +0.0012 ± 0.0005 | +0.0017 ± 0.0007 | 0.30 | -1.1 | flat |
| AAAA | replay notruncfloat | prompt | d0 | 0.1850 ± 0.0056 | +0.0013 ± 0.0011 | +0.0018 ± 0.0018 | +0.0022 ± 0.0026 | 0.78 | +0.4 | flat |
| AAAA | replay notruncfloat | prompt | z0 | 0.8540 ± 0.0578 | +0.0075 ± 0.0062 | +0.0100 ± 0.0092 | +0.0119 ± 0.0125 | 1.02 | +0.2 | flat |
| AAAA | replay notruncfloat | prompt | tanl | 0.6084 ± 0.0336 | +0.0101 ± 0.0044 | +0.0152 ± 0.0071 | +0.0208 ± 0.0104 | 0.28 | -0.6 | flat |
| AAAA | replay notruncfloat | prompt | rinv | 0.4578 ± 0.0060 | +0.0005 ± 0.0008 | +0.0006 ± 0.0012 | +0.0008 ± 0.0017 | 1.12 | +0.8 | flat |
| AAAA | replay notruncfloat | prompt | phi | 0.1642 ± 0.0069 | +0.0015 ± 0.0015 | +0.0021 ± 0.0024 | +0.0026 ± 0.0034 | 0.78 | -0.2 | flat |
| AAAA | replay trunc4444 | displaced | clean | 0.4124 ± 0.0067 | +0.0018 ± 0.0010 | +0.0025 ± 0.0016 | +0.0032 ± 0.0022 | 0.78 | +0.7 | flat |
| AAAA | replay trunc4444 | displaced | d0 | 1.0820 ± 0.0427 | +0.0058 ± 0.0058 | +0.0076 ± 0.0087 | +0.0089 ± 0.0119 | 1.16 | -1.2 | flat |
| AAAA | replay trunc4444 | displaced | z0 | 1.3298 ± 0.0605 | +0.0117 ± 0.0096 | +0.0151 ± 0.0140 | +0.0176 ± 0.0184 | 1.24 | +1.2 | flat |
| AAAA | replay trunc4444 | displaced | tanl | 0.5323 ± 0.0284 | +0.0066 ± 0.0077 | +0.0080 ± 0.0108 | +0.0087 ± 0.0137 | 1.82 | +0.4 | flat |
| AAAA | replay trunc4444 | displaced | rinv | 0.9051 ± 0.0403 | +0.0266 ± 0.0164 | +0.0381 ± 0.0260 | +0.0494 ± 0.0377 | 0.54 | -0.4 | slow |
| AAAA | replay trunc4444 | displaced | phi | 0.5256 ± 0.0331 | +0.0186 ± 0.0200 | +0.0246 ± 0.0309 | +0.0294 ± 0.0437 | 1.04 | -1.4 | flat |
| AAAA | replay trunc4444 | prompt | clean | 0.0364 ± 0.0019 | +0.0007 ± 0.0003 | +0.0010 ± 0.0005 | +0.0014 ± 0.0007 | 0.42 | -1.3 | flat |
| AAAA | replay trunc4444 | prompt | d0 | 0.0383 ± 0.0013 | +0.0004 ± 0.0002 | +0.0006 ± 0.0004 | +0.0007 ± 0.0005 | 0.86 | -0.4 | flat |
| AAAA | replay trunc4444 | prompt | z0 | 0.6237 ± 0.0248 | +0.0102 ± 0.0093 | +0.0139 ± 0.0146 | +0.0171 ± 0.0209 | 0.84 | -0.6 | flat |
| AAAA | replay trunc4444 | prompt | tanl | 0.5629 ± 0.0229 | +0.0019 ± 0.0019 | +0.0024 ± 0.0027 | +0.0028 ± 0.0036 | 1.22 | -0.5 | flat |
| AAAA | replay trunc4444 | prompt | rinv | 0.4692 ± 0.0108 | +0.0006 ± 0.0007 | +0.0008 ± 0.0012 | +0.0010 ± 0.0016 | 0.92 | +0.1 | flat |
| AAAA | replay trunc4444 | prompt | phi | 0.1131 ± 0.0043 | +0.0007 ± 0.0005 | +0.0009 ± 0.0008 | +0.0011 ± 0.0011 | 0.90 | +1.2 | flat |
| AAAI | extended | displaced | clean | 0.2854 ± 0.0071 | +0.0013 ± 0.0004 | +0.0020 ± 0.0006 | +0.0028 ± 0.0009 | 0.14 | -0.9 | flat |
| AAAI | extended | displaced | d0 | 0.7634 ± 0.0296 | +0.0173 ± 0.0114 | +0.0234 ± 0.0175 | +0.0286 ± 0.0246 | 0.88 | +0.3 | flat |
| AAAI | extended | displaced | z0 | 1.0811 ± 0.0311 | +0.0113 ± 0.0107 | +0.0147 ± 0.0162 | +0.0173 ± 0.0222 | 1.14 | -0.9 | flat |
| AAAI | extended | displaced | tanl | 0.4763 ± 0.0213 | +0.0031 ± 0.0034 | +0.0037 ± 0.0050 | +0.0041 ± 0.0067 | 1.84 | +0.4 | flat |
| AAAI | extended | displaced | rinv | 0.7008 ± 0.0431 | +0.0187 ± 0.0179 | +0.0243 ± 0.0265 | +0.0286 ± 0.0356 | 1.16 | +0.3 | flat |
| AAAI | extended | displaced | phi | 0.3370 ± 0.0466 | +0.0525 ± 0.0499 | +0.0753 ± 0.0779 | +0.0977 ± 0.1119 | 0.54 | -0.6 | still rising |
| AAAI | extended | prompt | clean | 0.0532 ± 0.0022 | +0.0004 ± 0.0003 | +0.0005 ± 0.0004 | +0.0007 ± 0.0006 | 0.72 | +1.9 | flat |
| AAAI | extended | prompt | d0 | 0.1814 ± 0.0055 | +0.0015 ± 0.0010 | +0.0022 ± 0.0015 | +0.0027 ± 0.0022 | 0.72 | -0.2 | flat |
| AAAI | extended | prompt | z0 | 0.9309 ± 0.0641 | +0.0432 ± 0.0128 | +0.0671 ± 0.0206 | +0.0959 ± 0.0306 | 0.10 | +0.1 | slow |
| AAAI | extended | prompt | tanl | 0.5974 ± 0.0319 | +0.0058 ± 0.0041 | +0.0083 ± 0.0065 | +0.0109 ± 0.0095 | 0.52 | -2.0 | flat |
| AAAI | extended | prompt | rinv | 0.4619 ± 0.0067 | +0.0006 ± 0.0004 | +0.0009 ± 0.0006 | +0.0010 ± 0.0008 | 0.84 | -1.0 | flat |
| AAAI | extended | prompt | phi | 0.1609 ± 0.0052 | +0.0017 ± 0.0011 | +0.0023 ± 0.0017 | +0.0029 ± 0.0024 | 0.68 | +1.1 | flat |
| AAAI | prompt | displaced | clean | 0.4361 ± 0.0070 | +0.0020 ± 0.0010 | +0.0028 ± 0.0017 | +0.0036 ± 0.0024 | 0.64 | -0.9 | flat |
| AAAI | prompt | displaced | d0 | 0.9975 ± 0.0358 | +0.0136 ± 0.0106 | +0.0187 ± 0.0166 | +0.0231 ± 0.0237 | 0.82 | +0.3 | flat |
| AAAI | prompt | displaced | z0 | 1.1658 ± 0.0365 | +0.0267 ± 0.0248 | +0.0362 ± 0.0382 | +0.0443 ± 0.0540 | 0.88 | -1.0 | slow |
| AAAI | prompt | displaced | tanl | 0.4980 ± 0.0276 | +0.0038 ± 0.0045 | +0.0046 ± 0.0062 | +0.0051 ± 0.0075 | 1.82 | +1.0 | flat |
| AAAI | prompt | displaced | rinv | 0.8436 ± 0.0579 | +0.0201 ± 0.0129 | +0.0276 ± 0.0200 | +0.0343 ± 0.0284 | 0.78 | -1.0 | flat |
| AAAI | prompt | displaced | phi | 0.5175 ± 0.0311 | +0.0052 ± 0.0137 | +0.0064 ± 0.0210 | +0.0071 ± 0.0296 | 1.68 | +1.1 | flat |
| AAAI | prompt | prompt | clean | 0.0413 ± 0.0021 | +0.0003 ± 0.0003 | +0.0004 ± 0.0004 | +0.0005 ± 0.0006 | 0.80 | +0.2 | flat |
| AAAI | prompt | prompt | d0 | 0.1860 ± 0.0057 | +0.0009 ± 0.0008 | +0.0011 ± 0.0012 | +0.0014 ± 0.0016 | 1.04 | -0.1 | flat |
| AAAI | prompt | prompt | z0 | 0.9708 ± 0.0728 | +0.0436 ± 0.0177 | +0.0667 ± 0.0282 | +0.0934 ± 0.0414 | 0.18 | -1.8 | slow |
| AAAI | prompt | prompt | tanl | 0.6108 ± 0.0361 | +0.0039 ± 0.0041 | +0.0053 ± 0.0065 | +0.0065 ± 0.0094 | 0.84 | -0.3 | flat |
| AAAI | prompt | prompt | rinv | 0.4713 ± 0.0069 | +0.0008 ± 0.0008 | +0.0011 ± 0.0012 | +0.0014 ± 0.0018 | 0.70 | -0.7 | flat |
| AAAI | prompt | prompt | phi | 0.1633 ± 0.0060 | +0.0009 ± 0.0007 | +0.0013 ± 0.0010 | +0.0015 ± 0.0014 | 0.96 | -0.9 | flat |
| IAAA | extended | displaced | clean | 0.4276 ± 0.0061 | +0.0008 ± 0.0003 | +0.0012 ± 0.0005 | +0.0017 ± 0.0007 | 0.18 | +0.5 | flat |
| IAAA | extended | displaced | d0 | 0.9437 ± 0.0312 | +0.0083 ± 0.0041 | +0.0107 ± 0.0059 | +0.0125 ± 0.0075 | 1.22 | -1.2 | flat |
| IAAA | extended | displaced | z0 | 1.2358 ± 0.0371 | +0.0121 ± 0.0137 | +0.0155 ± 0.0208 | +0.0179 ± 0.0289 | 1.30 | -0.0 | flat |
| IAAA | extended | displaced | tanl | 0.4655 ± 0.0208 | +0.0069 ± 0.0035 | +0.0087 ± 0.0047 | +0.0098 ± 0.0058 | 1.50 | +0.6 | flat |
| IAAA | extended | displaced | rinv | 0.6600 ± 0.0583 | +0.0329 ± 0.0214 | +0.0449 ± 0.0325 | +0.0552 ± 0.0450 | 0.84 | +0.2 | flat |
| IAAA | extended | displaced | phi | 0.3995 ± 0.0297 | +0.0098 ± 0.0087 | +0.0126 ± 0.0128 | +0.0146 ± 0.0172 | 1.28 | -0.8 | flat |
| IAAA | extended | prompt | clean | 0.0473 ± 0.0022 | +0.0003 ± 0.0002 | +0.0004 ± 0.0004 | +0.0005 ± 0.0006 | 0.84 | -0.4 | flat |
| IAAA | extended | prompt | d0 | 0.0991 ± 0.0026 | +0.0007 ± 0.0005 | +0.0009 ± 0.0007 | +0.0011 ± 0.0011 | 0.80 | +1.1 | flat |
| IAAA | extended | prompt | z0 | 0.7199 ± 0.0204 | +0.0029 ± 0.0039 | +0.0039 ± 0.0061 | +0.0046 ± 0.0086 | 1.04 | +1.2 | flat |
| IAAA | extended | prompt | tanl | 0.6148 ± 0.0237 | +0.0038 ± 0.0032 | +0.0052 ± 0.0051 | +0.0066 ± 0.0074 | 0.74 | +0.6 | flat |
| IAAA | extended | prompt | rinv | 0.3994 ± 0.0064 | +0.0023 ± 0.0006 | +0.0035 ± 0.0010 | +0.0050 ± 0.0015 | 0.10 | -0.5 | flat |
| IAAA | extended | prompt | phi | 0.1122 ± 0.0033 | +0.0008 ± 0.0006 | +0.0011 ± 0.0009 | +0.0013 ± 0.0013 | 0.82 | +0.5 | flat |
| IAAA | prompt | displaced | clean | 0.4404 ± 0.0070 | +0.0029 ± 0.0008 | +0.0045 ± 0.0013 | +0.0062 ± 0.0020 | 0.22 | -0.2 | flat |
| IAAA | prompt | displaced | d0 | 1.1338 ± 0.0389 | +0.0054 ± 0.0073 | +0.0069 ± 0.0111 | +0.0081 ± 0.0154 | 1.24 | -0.6 | flat |
| IAAA | prompt | displaced | z0 | 1.3659 ± 0.0455 | +0.0176 ± 0.0160 | +0.0226 ± 0.0243 | +0.0262 ± 0.0337 | 1.26 | -0.3 | flat |
| IAAA | prompt | displaced | tanl | 0.5034 ± 0.0260 | +0.0080 ± 0.0060 | +0.0099 ± 0.0082 | +0.0111 ± 0.0102 | 1.60 | +1.6 | flat |
| IAAA | prompt | displaced | rinv | 0.7543 ± 0.0875 | +0.0360 ± 0.0209 | +0.0535 ± 0.0331 | +0.0723 ± 0.0480 | 0.34 | +0.0 | flat |
| IAAA | prompt | displaced | phi | 0.5292 ± 0.0307 | +0.0131 ± 0.0165 | +0.0176 ± 0.0255 | +0.0211 ± 0.0361 | 0.98 | -1.0 | flat |
| IAAA | prompt | prompt | clean | 0.0310 ± 0.0019 | +0.0001 ± 0.0002 | +0.0002 ± 0.0003 | +0.0002 ± 0.0004 | 1.22 | +0.5 | flat |
| IAAA | prompt | prompt | d0 | 0.1017 ± 0.0026 | +0.0004 ± 0.0004 | +0.0006 ± 0.0006 | +0.0007 ± 0.0009 | 1.02 | +1.4 | flat |
| IAAA | prompt | prompt | z0 | 0.7536 ± 0.0231 | +0.0021 ± 0.0033 | +0.0027 ± 0.0050 | +0.0032 ± 0.0070 | 1.24 | +1.0 | flat |
| IAAA | prompt | prompt | tanl | 0.6184 ± 0.0272 | +0.0086 ± 0.0036 | +0.0132 ± 0.0056 | +0.0188 ± 0.0082 | 0.12 | -0.3 | flat |
| IAAA | prompt | prompt | rinv | 0.4058 ± 0.0067 | +0.0005 ± 0.0005 | +0.0007 ± 0.0007 | +0.0009 ± 0.0010 | 0.96 | -0.2 | flat |
| IAAA | prompt | prompt | phi | 0.1136 ± 0.0032 | +0.0008 ± 0.0007 | +0.0011 ± 0.0012 | +0.0013 ± 0.0017 | 0.84 | +0.5 | flat |
| IIAA | extended | displaced | clean | 0.5477 ± 0.0036 | +0.0002 ± 0.0003 | +0.0002 ± 0.0004 | +0.0003 ± 0.0006 | 1.12 | -0.8 | flat |
| IIAA | extended | displaced | d0 | 0.9280 ± 0.0276 | +0.0149 ± 0.0095 | +0.0205 ± 0.0149 | +0.0256 ± 0.0213 | 0.76 | -0.5 | flat |
| IIAA | extended | displaced | z0 | 1.1887 ± 0.0441 | +0.0174 ± 0.0207 | +0.0227 ± 0.0311 | +0.0268 ± 0.0430 | 1.12 | -0.8 | flat |
| IIAA | extended | displaced | tanl | 0.4893 ± 0.0276 | +0.0194 ± 0.0218 | +0.0255 ± 0.0328 | +0.0302 ± 0.0449 | 1.10 | -0.6 | slow |
| IIAA | extended | displaced | rinv | 0.6984 ± 0.0521 | +0.0189 ± 0.0147 | +0.0258 ± 0.0226 | +0.0319 ± 0.0315 | 0.82 | -0.3 | flat |
| IIAA | extended | displaced | phi | 0.4932 ± 0.0205 | +0.0182 ± 0.0124 | +0.0250 ± 0.0192 | +0.0309 ± 0.0270 | 0.80 | -0.3 | slow |
| IIAA | extended | prompt | clean | 0.0473 ± 0.0030 | +0.0009 ± 0.0005 | +0.0013 ± 0.0008 | +0.0016 ± 0.0011 | 0.52 | -0.5 | flat |
| IIAA | extended | prompt | d0 | 0.0545 ± 0.0022 | +0.0003 ± 0.0002 | +0.0004 ± 0.0003 | +0.0005 ± 0.0005 | 1.24 | +1.5 | flat |
| IIAA | extended | prompt | z0 | 0.8916 ± 0.0193 | +0.0015 ± 0.0024 | +0.0019 ± 0.0037 | +0.0022 ± 0.0051 | 1.38 | +0.1 | flat |
| IIAA | extended | prompt | tanl | 0.6535 ± 0.0188 | +0.0056 ± 0.0027 | +0.0082 ± 0.0043 | +0.0110 ± 0.0064 | 0.42 | -1.0 | flat |
| IIAA | extended | prompt | rinv | 0.3403 ± 0.0103 | +0.0003 ± 0.0005 | +0.0004 ± 0.0008 | +0.0005 ± 0.0010 | 1.58 | +0.1 | flat |
| IIAA | extended | prompt | phi | 0.0909 ± 0.0042 | +0.0015 ± 0.0011 | +0.0021 ± 0.0017 | +0.0027 ± 0.0024 | 0.66 | -0.3 | flat |
| IIAA | prompt | displaced | clean | 0.3148 ± 0.0067 | +0.0001 ± 0.0002 | +0.0001 ± 0.0003 | +0.0002 ± 0.0004 | 1.80 | +0.8 | flat |
| IIAA | prompt | displaced | d0 | 1.0278 ± 0.0291 | +0.0011 ± 0.0038 | +0.0013 ± 0.0057 | +0.0014 ± 0.0079 | 1.78 | +1.0 | flat |
| IIAA | prompt | displaced | z0 | 1.2463 ± 0.0575 | +0.0269 ± 0.0291 | +0.0359 ± 0.0447 | +0.0430 ± 0.0629 | 1.00 | -0.7 | flat |
| IIAA | prompt | displaced | tanl | 0.5518 ± 0.0327 | +0.0169 ± 0.0142 | +0.0218 ± 0.0207 | +0.0253 ± 0.0275 | 1.24 | +0.3 | flat |
| IIAA | prompt | displaced | rinv | 0.7937 ± 0.0579 | +0.0294 ± 0.0132 | +0.0446 ± 0.0210 | +0.0620 ± 0.0306 | 0.22 | -0.3 | slow |
| IIAA | prompt | displaced | phi | 0.5532 ± 0.0249 | +0.0060 ± 0.0086 | +0.0078 ± 0.0132 | +0.0092 ± 0.0186 | 1.14 | +0.9 | flat |
| IIAA | prompt | prompt | clean | 0.0301 ± 0.0023 | +0.0011 ± 0.0004 | +0.0018 ± 0.0006 | +0.0025 ± 0.0010 | 0.18 | -0.1 | slow |
| IIAA | prompt | prompt | d0 | 0.0543 ± 0.0023 | +0.0003 ± 0.0002 | +0.0004 ± 0.0003 | +0.0005 ± 0.0004 | 1.20 | +0.1 | flat |
| IIAA | prompt | prompt | z0 | 0.9088 ± 0.0205 | +0.0023 ± 0.0028 | +0.0029 ± 0.0040 | +0.0033 ± 0.0053 | 1.40 | +0.3 | flat |
| IIAA | prompt | prompt | tanl | 0.6623 ± 0.0200 | +0.0040 ± 0.0034 | +0.0056 ± 0.0053 | +0.0071 ± 0.0077 | 0.70 | -0.0 | flat |
| IIAA | prompt | prompt | rinv | 0.3457 ± 0.0101 | +0.0006 ± 0.0009 | +0.0007 ± 0.0014 | +0.0008 ± 0.0020 | 1.34 | +0.4 | flat |
| IIAA | prompt | prompt | phi | 0.0926 ± 0.0043 | +0.0015 ± 0.0013 | +0.0020 ± 0.0020 | +0.0026 ± 0.0029 | 0.70 | -0.2 | flat |
| IIII | prompt | all | clean | 0.0956 ± 0.0031 | +0.0003 ± 0.0002 | +0.0004 ± 0.0003 | +0.0005 ± 0.0005 | 0.82 | -0.9 | flat |
| IIII | prompt | all | d0 | 0.7053 ± 0.0157 | +0.0011 ± 0.0008 | +0.0016 ± 0.0012 | +0.0021 ± 0.0017 | 0.62 | +0.5 | flat |
| IIII | prompt | all | z0 | 0.7313 ± 0.0224 | +0.0036 ± 0.0034 | +0.0047 ± 0.0050 | +0.0056 ± 0.0068 | 1.18 | -0.5 | flat |
| IIII | prompt | all | tanl | 0.6602 ± 0.0201 | +0.0045 ± 0.0028 | +0.0061 ± 0.0043 | +0.0073 ± 0.0058 | 0.92 | -0.4 | flat |
| IIII | prompt | all | rinv | 0.7047 ± 0.0240 | +0.0194 ± 0.0106 | +0.0292 ± 0.0167 | +0.0400 ± 0.0243 | 0.28 | -0.9 | slow |
| IIII | prompt | all | phi | 0.5642 ± 0.0159 | +0.0021 ± 0.0020 | +0.0029 ± 0.0032 | +0.0036 ± 0.0045 | 0.80 | +0.4 | flat |

### Table 2: physical readouts of today's model against the training sample

Per fraction of the training events: the mean over the 5 event subsets (± their sd); "now" ± the test-sample error; 2x and 5x from the fitted curves (estimates: d0 W from the d0 head's information curve, AUC from its own curve). Coverage: the fraction of matched tracks with |r| < sigma_hat (0.683 for a calibrated Gaussian).

| scenario | inputs | window | readout | 1/8 | 1/4 | 1/2 | 3/4 | now | 2x (est.) | 5x (est.) |
|---|---|---|---|---|---|---|---|---|---|---|
| AAAA | extended | displaced | clean AUC | 0.9899 ± 0.0001 | 0.9904 ± 0.0002 | 0.9907 ± 0.0001 | 0.9908 ± 0.0000 | 0.9910 ± 0.0008 | 0.9911 | 0.9912 |
| AAAA | extended | displaced | d0 W (um) | 2546.69 ± 91.90 | 2330.34 ± 23.11 | 2206.49 ± 17.11 | 2182.29 ± 15.91 | 2170.78 ± 60.12 | 2142.66 | 2125.17 |
| AAAA | extended | displaced | d0 coverage | 0.757 ± 0.007 | 0.777 ± 0.004 | 0.787 ± 0.002 | 0.790 ± 0.001 | 0.793 ± 0.006 | — | — |
| AAAA | extended | prompt | clean AUC | 0.8788 ± 0.0043 | 0.8825 ± 0.0037 | 0.8858 ± 0.0014 | 0.8877 ± 0.0014 | 0.8888 ± 0.0058 | 0.8915 | 0.8946 |
| AAAA | extended | prompt | d0 W (um) | 35.37 ± 0.09 | 35.16 ± 0.09 | 34.99 ± 0.04 | 34.95 ± 0.02 | 34.95 ± 0.24 | 34.89 | 34.84 |
| AAAA | extended | prompt | d0 coverage | 0.707 ± 0.003 | 0.714 ± 0.003 | 0.718 ± 0.001 | 0.721 ± 0.001 | 0.722 ± 0.002 | — | — |
| AAAA | prompt | displaced | clean AUC | 0.9671 ± 0.0006 | 0.9694 ± 0.0008 | 0.9704 ± 0.0003 | 0.9709 ± 0.0003 | 0.9714 ± 0.0022 | 0.9717 | 0.9719 |
| AAAA | prompt | displaced | d0 W (um) | 1604.10 ± 64.43 | 1508.13 ± 53.19 | 1431.95 ± 14.71 | 1412.80 ± 14.98 | 1405.71 ± 42.91 | 1378.30 | 1355.87 |
| AAAA | prompt | displaced | d0 coverage | 0.713 ± 0.009 | 0.734 ± 0.004 | 0.747 ± 0.002 | 0.752 ± 0.003 | 0.752 ± 0.007 | — | — |
| AAAA | prompt | prompt | clean AUC | 0.8498 ± 0.0050 | 0.8556 ± 0.0048 | 0.8611 ± 0.0037 | 0.8639 ± 0.0011 | 0.8630 ± 0.0077 | 0.8662 | 0.8695 |
| AAAA | prompt | prompt | d0 W (um) | 35.41 ± 0.03 | 35.18 ± 0.04 | 35.03 ± 0.02 | 34.99 ± 0.02 | 34.99 ± 0.25 | 34.95 | 34.92 |
| AAAA | prompt | prompt | d0 coverage | 0.707 ± 0.003 | 0.714 ± 0.003 | 0.718 ± 0.001 | 0.721 ± 0.001 | 0.721 ± 0.002 | — | — |
| AAAA | replay notruncfloat | displaced | clean AUC | 0.9669 ± 0.0006 | 0.9692 ± 0.0013 | 0.9705 ± 0.0004 | 0.9708 ± 0.0002 | 0.9713 ± 0.0023 | 0.9716 | 0.9718 |
| AAAA | replay notruncfloat | displaced | d0 W (um) | 1634.60 ± 72.10 | 1536.03 ± 52.66 | 1429.04 ± 23.72 | 1415.65 ± 13.34 | 1406.79 ± 44.55 | 1368.20 | 1333.78 |
| AAAA | replay notruncfloat | displaced | d0 coverage | 0.711 ± 0.006 | 0.728 ± 0.004 | 0.746 ± 0.003 | 0.749 ± 0.003 | 0.751 ± 0.007 | — | — |
| AAAA | replay notruncfloat | prompt | clean AUC | 0.8455 ± 0.0066 | 0.8538 ± 0.0021 | 0.8609 ± 0.0011 | 0.8638 ± 0.0008 | 0.8623 ± 0.0077 | 0.8653 | 0.8680 |
| AAAA | replay notruncfloat | prompt | d0 W (um) | 35.41 ± 0.06 | 35.18 ± 0.07 | 35.07 ± 0.02 | 34.99 ± 0.03 | 34.97 ± 0.28 | 34.92 | 34.89 |
| AAAA | replay notruncfloat | prompt | d0 coverage | 0.707 ± 0.002 | 0.715 ± 0.002 | 0.719 ± 0.001 | 0.721 ± 0.001 | 0.722 ± 0.002 | — | — |
| AAAA | replay trunc4444 | displaced | clean AUC | 0.9505 ± 0.0011 | 0.9538 ± 0.0006 | 0.9556 ± 0.0007 | 0.9565 ± 0.0006 | 0.9572 ± 0.0023 | 0.9579 | 0.9584 |
| AAAA | replay trunc4444 | displaced | d0 W (um) | 1480.13 ± 54.51 | 1392.37 ± 19.01 | 1340.05 ± 7.44 | 1339.17 ± 8.90 | 1340.80 ± 49.61 | 1333.02 | 1328.91 |
| AAAA | replay trunc4444 | displaced | d0 coverage | 0.710 ± 0.008 | 0.727 ± 0.005 | 0.749 ± 0.003 | 0.754 ± 0.004 | 0.758 ± 0.006 | — | — |
| AAAA | replay trunc4444 | prompt | clean AUC | 0.8031 ± 0.0041 | 0.8146 ± 0.0027 | 0.8205 ± 0.0011 | 0.8228 ± 0.0009 | 0.8232 ± 0.0085 | 0.8247 | 0.8257 |
| AAAA | replay trunc4444 | prompt | d0 W (um) | 69.10 ± 0.04 | 68.93 ± 0.03 | 68.84 ± 0.01 | 68.80 ± 0.02 | 68.79 ± 0.32 | 68.76 | 68.74 |
| AAAA | replay trunc4444 | prompt | d0 coverage | 0.653 ± 0.002 | 0.660 ± 0.001 | 0.664 ± 0.000 | 0.665 ± 0.000 | 0.666 ± 0.003 | — | — |
| AAAI | extended | displaced | clean AUC | 0.9887 ± 0.0003 | 0.9892 ± 0.0002 | 0.9897 ± 0.0001 | 0.9899 ± 0.0001 | 0.9900 ± 0.0008 | 0.9903 | 0.9906 |
| AAAI | extended | displaced | d0 W (um) | 2737.48 ± 104.18 | 2461.55 ± 57.67 | 2316.71 ± 33.80 | 2274.86 ± 22.40 | 2241.52 ± 58.34 | 2203.13 | 2178.21 |
| AAAI | extended | displaced | d0 coverage | 0.753 ± 0.007 | 0.772 ± 0.004 | 0.780 ± 0.003 | 0.785 ± 0.001 | 0.785 ± 0.006 | — | — |
| AAAI | extended | prompt | clean AUC | 0.8819 ± 0.0042 | 0.8864 ± 0.0028 | 0.8891 ± 0.0017 | 0.8906 ± 0.0010 | 0.8922 ± 0.0057 | 0.8938 | 0.8953 |
| AAAI | extended | prompt | d0 W (um) | 35.49 ± 0.11 | 35.25 ± 0.06 | 35.09 ± 0.02 | 35.04 ± 0.04 | 35.01 ± 0.26 | 34.96 | 34.92 |
| AAAI | extended | prompt | d0 coverage | 0.707 ± 0.002 | 0.714 ± 0.002 | 0.718 ± 0.001 | 0.720 ± 0.001 | 0.721 ± 0.002 | — | — |
| AAAI | prompt | displaced | clean AUC | 0.9650 ± 0.0004 | 0.9675 ± 0.0007 | 0.9692 ± 0.0004 | 0.9698 ± 0.0005 | 0.9699 ± 0.0022 | 0.9705 | 0.9709 |
| AAAI | prompt | displaced | d0 W (um) | 1683.92 ± 65.26 | 1564.21 ± 29.87 | 1494.35 ± 9.51 | 1476.63 ± 7.47 | 1459.52 ± 43.39 | 1439.74 | 1426.25 |
| AAAI | prompt | displaced | d0 coverage | 0.705 ± 0.008 | 0.725 ± 0.004 | 0.738 ± 0.004 | 0.744 ± 0.002 | 0.744 ± 0.007 | — | — |
| AAAI | prompt | prompt | clean AUC | 0.8610 ± 0.0064 | 0.8671 ± 0.0040 | 0.8718 ± 0.0028 | 0.8746 ± 0.0014 | 0.8743 ± 0.0073 | 0.8770 | 0.8796 |
| AAAI | prompt | prompt | d0 W (um) | 35.54 ± 0.16 | 35.29 ± 0.02 | 35.14 ± 0.04 | 35.12 ± 0.03 | 35.09 ± 0.27 | 35.06 | 35.05 |
| AAAI | prompt | prompt | d0 coverage | 0.706 ± 0.002 | 0.714 ± 0.002 | 0.718 ± 0.002 | 0.720 ± 0.001 | 0.721 ± 0.002 | — | — |
| IAAA | extended | displaced | clean AUC | 0.9875 ± 0.0001 | 0.9877 ± 0.0001 | 0.9879 ± 0.0000 | 0.9881 ± 0.0001 | 0.9881 ± 0.0007 | 0.9883 | 0.9886 |
| IAAA | extended | displaced | d0 W (um) | 1969.65 ± 9.93 | 1778.86 ± 3.38 | 1691.32 ± 14.32 | 1676.82 ± 10.30 | 1674.82 ± 47.03 | 1660.96 | 1653.99 |
| IAAA | extended | displaced | d0 coverage | 0.784 ± 0.006 | 0.801 ± 0.003 | 0.810 ± 0.002 | 0.813 ± 0.002 | 0.814 ± 0.005 | — | — |
| IAAA | extended | prompt | clean AUC | 0.9033 ± 0.0033 | 0.9090 ± 0.0027 | 0.9111 ± 0.0012 | 0.9137 ± 0.0010 | 0.9144 ± 0.0061 | 0.9158 | 0.9170 |
| IAAA | extended | prompt | d0 W (um) | 67.07 ± 0.09 | 66.84 ± 0.07 | 66.71 ± 0.04 | 66.66 ± 0.02 | 66.61 ± 0.37 | 66.56 | 66.53 |
| IAAA | extended | prompt | d0 coverage | 0.666 ± 0.002 | 0.669 ± 0.002 | 0.671 ± 0.001 | 0.673 ± 0.000 | 0.673 ± 0.003 | — | — |
| IAAA | prompt | displaced | clean AUC | 0.9593 ± 0.0012 | 0.9606 ± 0.0004 | 0.9623 ± 0.0001 | 0.9629 ± 0.0004 | 0.9633 ± 0.0022 | 0.9644 | 0.9658 |
| IAAA | prompt | displaced | d0 W (um) | 1225.27 ± 31.75 | 1143.23 ± 28.55 | 1107.23 ± 6.28 | 1098.31 ± 2.39 | 1099.36 ± 33.21 | 1093.46 | 1090.53 |
| IAAA | prompt | displaced | d0 coverage | 0.744 ± 0.008 | 0.760 ± 0.003 | 0.773 ± 0.003 | 0.776 ± 0.002 | 0.779 ± 0.006 | — | — |
| IAAA | prompt | prompt | clean AUC | 0.8751 ± 0.0040 | 0.8816 ± 0.0037 | 0.8857 ± 0.0030 | 0.8865 ± 0.0013 | 0.8870 ± 0.0078 | 0.8880 | 0.8887 |
| IAAA | prompt | prompt | d0 W (um) | 67.02 ± 0.06 | 66.76 ± 0.07 | 66.66 ± 0.02 | 66.60 ± 0.02 | 66.56 ± 0.38 | 66.53 | 66.51 |
| IAAA | prompt | prompt | d0 coverage | 0.665 ± 0.001 | 0.669 ± 0.001 | 0.671 ± 0.002 | 0.672 ± 0.001 | 0.673 ± 0.003 | — | — |
| IIAA | extended | displaced | clean AUC | 0.9872 ± 0.0003 | 0.9876 ± 0.0002 | 0.9878 ± 0.0001 | 0.9879 ± 0.0001 | 0.9879 ± 0.0007 | 0.9879 | 0.9879 |
| IIAA | extended | displaced | d0 W (um) | 1380.19 ± 34.31 | 1285.50 ± 16.36 | 1228.97 ± 13.54 | 1210.87 ± 7.77 | 1203.34 ± 33.68 | 1185.59 | 1172.91 |
| IIAA | extended | displaced | d0 coverage | 0.774 ± 0.008 | 0.789 ± 0.004 | 0.799 ± 0.004 | 0.804 ± 0.001 | 0.809 ± 0.004 | — | — |
| IIAA | extended | prompt | clean AUC | 0.9198 ± 0.0067 | 0.9269 ± 0.0028 | 0.9297 ± 0.0034 | 0.9323 ± 0.0022 | 0.9326 ± 0.0069 | 0.9340 | 0.9350 |
| IIAA | extended | prompt | d0 W (um) | 88.37 ± 0.09 | 88.02 ± 0.06 | 87.86 ± 0.03 | 87.83 ± 0.03 | 87.77 ± 0.45 | 87.75 | 87.73 |
| IIAA | extended | prompt | d0 coverage | 0.636 ± 0.003 | 0.639 ± 0.002 | 0.640 ± 0.002 | 0.641 ± 0.001 | 0.641 ± 0.004 | — | — |
| IIAA | prompt | displaced | clean AUC | 0.9598 ± 0.0003 | 0.9618 ± 0.0003 | 0.9623 ± 0.0004 | 0.9625 ± 0.0004 | 0.9626 ± 0.0020 | 0.9626 | 0.9626 |
| IIAA | prompt | displaced | d0 W (um) | 895.49 ± 8.41 | 855.75 ± 7.04 | 850.29 ± 9.68 | 841.92 ± 6.89 | 839.91 ± 20.07 | 839.01 | 838.71 |
| IIAA | prompt | displaced | d0 coverage | 0.728 ± 0.008 | 0.745 ± 0.004 | 0.755 ± 0.002 | 0.759 ± 0.002 | 0.761 ± 0.005 | — | — |
| IIAA | prompt | prompt | clean AUC | 0.8901 ± 0.0070 | 0.9014 ± 0.0013 | 0.9073 ± 0.0050 | 0.9113 ± 0.0029 | 0.9133 ± 0.0101 | 0.9164 | 0.9189 |
| IIAA | prompt | prompt | d0 W (um) | 88.27 ± 0.09 | 87.93 ± 0.04 | 87.79 ± 0.04 | 87.75 ± 0.03 | 87.72 ± 0.47 | 87.70 | 87.68 |
| IIAA | prompt | prompt | d0 coverage | 0.635 ± 0.003 | 0.637 ± 0.002 | 0.639 ± 0.001 | 0.640 ± 0.001 | 0.641 ± 0.004 | — | — |
| IIII | prompt | all | clean AUC | 0.9633 ± 0.0019 | 0.9644 ± 0.0013 | 0.9665 ± 0.0003 | 0.9668 ± 0.0002 | 0.9668 ± 0.0026 | 0.9679 | 0.9693 |
| IIII | prompt | all | d0 W (um) | 626.47 ± 1.47 | 623.85 ± 0.81 | 622.25 ± 1.03 | 621.54 ± 0.84 | 620.96 ± 4.60 | 620.26 | 619.68 |
| IIII | prompt | all | d0 coverage | 0.673 ± 0.003 | 0.678 ± 0.004 | 0.681 ± 0.001 | 0.682 ± 0.001 | 0.683 ± 0.003 | — | — |

### Table 3: about 3x the comparators, at the full training sample

Per window: the shape (fixed at the full sample on the validation events), its comparator count (internal nodes summed over every tree of the six outputs) and its ratio to today's, the learning rate chosen, and per head the test information minus today's model's, ± the paired event bootstrap; then the same difference at 2x and 5x the sample from the two fitted curves (estimates, ± joint bootstrap).

| scenario | inputs | window | shape | comparators | ratio | learning rate | clean now | d0 now | z0 now | tanl now | rinv now | phi now | d0 at 2x | d0 at 5x | clean at 5x |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AAAA | extended | displaced | today: depth 3, 100 rounds | 4,198 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | extended | displaced | depth 3, 300 rounds | 12,590 | 3.00 | 0.05 | +0.0030 ± 0.0003 | -0.0160 ± 0.0305 | +0.0580 ± 0.0094 | -0.0192 ± 0.0191 | -0.0202 ± 0.0150 | -0.0514 ± 0.0584 | -0.0087 ± 0.0393 | -0.0058 ± 0.0600 | +0.0035 ± 0.0006 |
| AAAA | extended | displaced | depth 4, 141 rounds | 12,638 | 3.01 | 0.05 | +0.0007 ± 0.0003 | -0.0047 ± 0.0109 | -0.0206 ± 0.0073 | +0.0041 ± 0.0059 | +0.0234 ± 0.0164 | +0.0106 ± 0.0153 | -0.0051 ± 0.0118 | -0.0060 ± 0.0161 | +0.0007 ± 0.0006 |
| AAAA | extended | displaced | depth 5, 69 rounds | 12,599 | 3.00 | 0.1 | +0.0040 ± 0.0005 | -0.0128 ± 0.0156 | -0.0300 ± 0.0161 | -0.0249 ± 0.0162 | -0.0443 ± 0.0297 | -0.0487 ± 0.0318 | +0.0161 ± 0.0253 | +0.0382 ± 0.0539 | +0.0055 ± 0.0011 |
| AAAA | extended | prompt | today: depth 3, 100 rounds | 4,196 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | extended | prompt | depth 3, 300 rounds | 12,573 | 3.00 | 0.1 (grid edge) | +0.0010 ± 0.0003 | -0.0007 ± 0.0020 | -0.0110 ± 0.0108 | -0.0135 ± 0.0061 | +0.0123 ± 0.0008 | -0.0019 ± 0.0015 | +0.0001 ± 0.0023 | +0.0004 ± 0.0028 | +0.0020 ± 0.0007 |
| AAAA | extended | prompt | depth 4, 141 rounds | 12,555 | 2.99 | 0.1 | +0.0010 ± 0.0003 | -0.0020 ± 0.0015 | -0.0505 ± 0.0332 | -0.0084 ± 0.0055 | +0.0111 ± 0.0012 | -0.0012 ± 0.0009 | -0.0009 ± 0.0018 | -0.0003 ± 0.0025 | +0.0009 ± 0.0006 |
| AAAA | extended | prompt | depth 5, 69 rounds | 12,565 | 2.99 | 0.1 | +0.0008 ± 0.0003 | -0.0019 ± 0.0015 | -0.0424 ± 0.0168 | -0.0052 ± 0.0074 | +0.0100 ± 0.0014 | -0.0008 ± 0.0014 | -0.0026 ± 0.0022 | -0.0035 ± 0.0034 | +0.0007 ± 0.0006 |
| AAAA | prompt | displaced | today: depth 3, 100 rounds | 4,197 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | prompt | displaced | depth 3, 300 rounds | 12,591 | 3.00 | 0.033 | -0.0001 ± 0.0004 | +0.0007 ± 0.0013 | -0.0050 ± 0.0039 | -0.0037 ± 0.0023 | +0.0016 ± 0.0070 | +0.0026 ± 0.0052 | -0.0035 ± 0.0056 | -0.0084 ± 0.0132 | +0.0001 ± 0.0011 |
| AAAA | prompt | displaced | depth 4, 140 rounds | 12,547 | 2.99 | 0.05 | +0.0026 ± 0.0009 | -0.0159 ± 0.0097 | -0.0559 ± 0.0133 | -0.0142 ± 0.0080 | +0.0187 ± 0.0187 | +0.0007 ± 0.0152 | -0.0265 ± 0.0192 | -0.0372 ± 0.0375 | +0.0035 ± 0.0020 |
| AAAA | prompt | displaced | depth 5, 70 rounds | 12,631 | 3.01 | 0.1 | +0.0113 ± 0.0015 | -0.0122 ± 0.0111 | -0.0572 ± 0.0201 | -0.0280 ± 0.0147 | -0.0317 ± 0.0330 | -0.0292 ± 0.0300 | -0.0106 ± 0.0231 | -0.0123 ± 0.0447 | +0.0140 ± 0.0033 |
| AAAA | prompt | prompt | today: depth 3, 100 rounds | 4,191 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | prompt | prompt | depth 3, 300 rounds | 12,564 | 3.00 | 0.1 (grid edge) | +0.0010 ± 0.0002 | +0.0000 ± 0.0014 | -0.0253 ± 0.0211 | -0.0157 ± 0.0072 | +0.0145 ± 0.0010 | -0.0017 ± 0.0013 | +0.0009 ± 0.0013 | +0.0014 ± 0.0014 | +0.0017 ± 0.0007 |
| AAAA | prompt | prompt | depth 4, 141 rounds | 12,529 | 2.99 | 0.1 | +0.0003 ± 0.0003 | -0.0010 ± 0.0017 | -0.0194 ± 0.0186 | -0.0120 ± 0.0056 | +0.0139 ± 0.0015 | -0.0021 ± 0.0018 | -0.0005 ± 0.0021 | -0.0004 ± 0.0027 | +0.0004 ± 0.0006 |
| AAAA | prompt | prompt | depth 5, 69 rounds | 12,541 | 2.99 | 0.1 | -0.0002 ± 0.0003 | -0.0015 ± 0.0014 | -0.0211 ± 0.0145 | -0.0088 ± 0.0059 | +0.0118 ± 0.0022 | -0.0043 ± 0.0030 | -0.0006 ± 0.0018 | -0.0000 ± 0.0028 | -0.0004 ± 0.0007 |
| AAAA | replay notruncfloat | displaced | today: depth 3, 100 rounds | 4,198 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | replay notruncfloat | displaced | depth 3, 300 rounds | 12,597 | 3.00 | 0.033 | -0.0003 ± 0.0005 | +0.0051 ± 0.0023 | -0.0008 ± 0.0038 | -0.0033 ± 0.0026 | -0.0010 ± 0.0084 | +0.0063 ± 0.0088 | +0.0063 ± 0.0067 | +0.0097 ± 0.0156 | +0.0002 ± 0.0011 |
| AAAA | replay notruncfloat | displaced | depth 4, 141 rounds | 12,636 | 3.01 | 0.05 | +0.0032 ± 0.0009 | -0.0182 ± 0.0051 | -0.0520 ± 0.0126 | -0.0083 ± 0.0146 | +0.0111 ± 0.0187 | +0.0027 ± 0.0247 | -0.0369 ± 0.0163 | -0.0567 ± 0.0374 | +0.0038 ± 0.0018 |
| AAAA | replay notruncfloat | displaced | depth 5, 70 rounds | 12,629 | 3.01 | 0.1 | +0.0102 ± 0.0016 | -0.0196 ± 0.0079 | -0.0496 ± 0.0204 | -0.0181 ± 0.0203 | -0.0138 ± 0.0248 | -0.0322 ± 0.0329 | -0.0185 ± 0.0213 | -0.0221 ± 0.0452 | +0.0122 ± 0.0029 |
| AAAA | replay notruncfloat | prompt | today: depth 3, 100 rounds | 4,194 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | replay notruncfloat | prompt | depth 3, 300 rounds | 12,568 | 3.00 | 0.1 (grid edge) | +0.0008 ± 0.0003 | +0.0002 ± 0.0013 | -0.0154 ± 0.0130 | -0.0084 ± 0.0042 | +0.0136 ± 0.0008 | -0.0018 ± 0.0015 | +0.0010 ± 0.0013 | +0.0014 ± 0.0019 | +0.0019 ± 0.0008 |
| AAAA | replay notruncfloat | prompt | depth 4, 142 rounds | 12,612 | 3.01 | 0.1 | +0.0002 ± 0.0003 | -0.0011 ± 0.0016 | -0.0362 ± 0.0178 | -0.0098 ± 0.0068 | +0.0121 ± 0.0015 | -0.0022 ± 0.0017 | -0.0002 ± 0.0023 | +0.0002 ± 0.0035 | +0.0003 ± 0.0008 |
| AAAA | replay notruncfloat | prompt | depth 5, 69 rounds | 12,516 | 2.98 | 0.1 | -0.0004 ± 0.0003 | -0.0044 ± 0.0020 | -0.0263 ± 0.0130 | -0.0069 ± 0.0076 | +0.0113 ± 0.0019 | -0.0030 ± 0.0025 | -0.0036 ± 0.0025 | -0.0033 ± 0.0036 | -0.0009 ± 0.0008 |
| AAAA | replay trunc4444 | displaced | today: depth 3, 100 rounds | 4,195 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | replay trunc4444 | displaced | depth 3, 300 rounds | 12,587 | 3.00 | 0.033 | -0.0010 ± 0.0005 | +0.0031 ± 0.0029 | -0.0119 ± 0.0059 | +0.0016 ± 0.0023 | +0.0084 ± 0.0053 | +0.0035 ± 0.0038 | +0.0006 ± 0.0042 | -0.0010 ± 0.0068 | -0.0017 ± 0.0012 |
| AAAA | replay trunc4444 | displaced | depth 4, 141 rounds | 12,620 | 3.01 | 0.05 | +0.0019 ± 0.0009 | -0.0172 ± 0.0101 | -0.0639 ± 0.0128 | -0.0037 ± 0.0069 | +0.0021 ± 0.0082 | -0.0112 ± 0.0199 | -0.0180 ± 0.0102 | -0.0184 ± 0.0124 | +0.0018 ± 0.0016 |
| AAAA | replay trunc4444 | displaced | depth 5, 70 rounds | 12,632 | 3.01 | 0.1 | +0.0085 ± 0.0016 | -0.0234 ± 0.0164 | -0.0623 ± 0.0219 | -0.0308 ± 0.0207 | -0.0093 ± 0.0137 | -0.0396 ± 0.0317 | -0.0116 ± 0.0167 | -0.0034 ± 0.0207 | +0.0101 ± 0.0028 |
| AAAA | replay trunc4444 | prompt | today: depth 3, 100 rounds | 4,192 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| AAAA | replay trunc4444 | prompt | depth 3, 300 rounds | 12,586 | 3.00 | 0.033 | +0.0000 ± 0.0002 | +0.0000 ± 0.0001 | +0.0053 ± 0.0019 | +0.0047 ± 0.0019 | -0.0001 ± 0.0006 | +0.0000 ± 0.0002 | +0.0000 ± 0.0001 | +0.0000 ± 0.0002 | -0.0004 ± 0.0005 |
| AAAA | replay trunc4444 | prompt | depth 4, 141 rounds | 12,601 | 3.01 | 0.05 | +0.0003 ± 0.0002 | +0.0006 ± 0.0002 | -0.0034 ± 0.0034 | +0.0032 ± 0.0019 | +0.0048 ± 0.0012 | -0.0007 ± 0.0007 | +0.0008 ± 0.0003 | +0.0009 ± 0.0005 | -0.0000 ± 0.0006 |
| AAAA | replay trunc4444 | prompt | depth 5, 70 rounds | 12,625 | 3.01 | 0.1 | +0.0004 ± 0.0003 | +0.0004 ± 0.0003 | -0.0261 ± 0.0096 | -0.0027 ± 0.0026 | +0.0076 ± 0.0029 | -0.0019 ± 0.0011 | +0.0010 ± 0.0005 | +0.0014 ± 0.0008 | +0.0007 ± 0.0008 |
| IAAA | extended | displaced | today: depth 3, 100 rounds | 4,197 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IAAA | extended | displaced | depth 3, 300 rounds | 12,597 | 3.00 | 0.033 | -0.0003 ± 0.0002 | +0.0027 ± 0.0031 | -0.0000 ± 0.0047 | +0.0027 ± 0.0027 | +0.0093 ± 0.0087 | +0.0045 ± 0.0031 | +0.0031 ± 0.0044 | +0.0037 ± 0.0071 | -0.0001 ± 0.0005 |
| IAAA | extended | displaced | depth 4, 140 rounds | 12,581 | 3.00 | 0.05 | +0.0010 ± 0.0004 | -0.0060 ± 0.0075 | -0.0362 ± 0.0274 | +0.0029 ± 0.0064 | -0.0237 ± 0.0186 | +0.0036 ± 0.0046 | -0.0050 ± 0.0092 | -0.0044 ± 0.0115 | +0.0007 ± 0.0008 |
| IAAA | extended | displaced | depth 5, 68 rounds | 12,530 | 2.99 | 0.1 | +0.0053 ± 0.0007 | -0.0175 ± 0.0131 | -0.0211 ± 0.0223 | -0.0242 ± 0.0145 | -0.0606 ± 0.0316 | -0.0361 ± 0.0199 | -0.0086 ± 0.0167 | -0.0043 ± 0.0223 | +0.0076 ± 0.0012 |
| IAAA | extended | prompt | today: depth 3, 100 rounds | 4,197 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IAAA | extended | prompt | depth 3, 300 rounds | 12,572 | 3.00 | 0.1 (grid edge) | +0.0008 ± 0.0003 | +0.0012 ± 0.0004 | -0.0008 ± 0.0044 | -0.0020 ± 0.0032 | +0.0107 ± 0.0007 | +0.0012 ± 0.0006 | +0.0021 ± 0.0005 | +0.0027 ± 0.0008 | +0.0012 ± 0.0006 |
| IAAA | extended | prompt | depth 4, 141 rounds | 12,582 | 3.00 | 0.1 | +0.0005 ± 0.0004 | +0.0011 ± 0.0007 | -0.0110 ± 0.0054 | -0.0018 ± 0.0058 | +0.0111 ± 0.0009 | +0.0003 ± 0.0009 | +0.0018 ± 0.0009 | +0.0021 ± 0.0013 | +0.0009 ± 0.0009 |
| IAAA | extended | prompt | depth 5, 69 rounds | 12,654 | 3.02 | 0.1 | +0.0011 ± 0.0004 | +0.0014 ± 0.0006 | -0.0183 ± 0.0100 | +0.0032 ± 0.0063 | +0.0112 ± 0.0010 | +0.0011 ± 0.0007 | +0.0017 ± 0.0009 | +0.0018 ± 0.0014 | +0.0018 ± 0.0010 |
| IAAA | prompt | displaced | today: depth 3, 100 rounds | 4,200 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IAAA | prompt | displaced | depth 3, 300 rounds | 12,598 | 3.00 | 0.033 | -0.0007 ± 0.0004 | +0.0039 ± 0.0029 | +0.0020 ± 0.0052 | -0.0002 ± 0.0027 | +0.0159 ± 0.0072 | -0.0004 ± 0.0038 | +0.0054 ± 0.0048 | +0.0067 ± 0.0081 | -0.0019 ± 0.0013 |
| IAAA | prompt | displaced | depth 4, 140 rounds | 12,555 | 2.99 | 0.05 | +0.0016 ± 0.0008 | +0.0088 ± 0.0147 | -0.0205 ± 0.0118 | +0.0078 ± 0.0070 | +0.0204 ± 0.0124 | -0.0007 ± 0.0075 | +0.0103 ± 0.0146 | +0.0118 ± 0.0177 | -0.0011 ± 0.0021 |
| IAAA | prompt | displaced | depth 5, 69 rounds | 12,606 | 3.00 | 0.1 | +0.0074 ± 0.0014 | +0.0003 ± 0.0145 | -0.0099 ± 0.0144 | -0.0189 ± 0.0162 | -0.0428 ± 0.0186 | -0.0233 ± 0.0221 | +0.0106 ± 0.0166 | +0.0183 ± 0.0263 | +0.0062 ± 0.0033 |
| IAAA | prompt | prompt | today: depth 3, 100 rounds | 4,190 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IAAA | prompt | prompt | depth 3, 300 rounds | 12,550 | 3.00 | 0.1 (grid edge) | +0.0001 ± 0.0003 | +0.0009 ± 0.0005 | -0.0065 ± 0.0093 | -0.0047 ± 0.0041 | +0.0104 ± 0.0008 | +0.0007 ± 0.0005 | +0.0019 ± 0.0006 | +0.0026 ± 0.0009 | +0.0002 ± 0.0004 |
| IAAA | prompt | prompt | depth 4, 140 rounds | 12,540 | 2.99 | 0.05 | +0.0007 ± 0.0003 | +0.0008 ± 0.0004 | +0.0029 ± 0.0033 | +0.0012 ± 0.0045 | +0.0049 ± 0.0009 | +0.0004 ± 0.0006 | +0.0008 ± 0.0005 | +0.0008 ± 0.0007 | +0.0009 ± 0.0004 |
| IAAA | prompt | prompt | depth 5, 69 rounds | 12,563 | 3.00 | 0.1 | +0.0004 ± 0.0003 | +0.0011 ± 0.0005 | -0.0160 ± 0.0085 | -0.0071 ± 0.0060 | +0.0108 ± 0.0010 | +0.0007 ± 0.0008 | +0.0017 ± 0.0007 | +0.0021 ± 0.0010 | +0.0005 ± 0.0005 |
| IIAA | extended | displaced | today: depth 3, 100 rounds | 4,200 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IIAA | extended | displaced | depth 3, 300 rounds | 12,595 | 3.00 | 0.05 | +0.0044 ± 0.0003 | -0.0024 ± 0.0091 | +0.0276 ± 0.0088 | -0.0107 ± 0.0116 | -0.0079 ± 0.0080 | -0.0021 ± 0.0053 | +0.0024 ± 0.0135 | +0.0038 ± 0.0253 | +0.0045 ± 0.0006 |
| IIAA | extended | displaced | depth 4, 140 rounds | 12,568 | 2.99 | 0.05 | +0.0011 ± 0.0004 | -0.0014 ± 0.0080 | +0.0106 ± 0.0113 | +0.0108 ± 0.0071 | +0.0179 ± 0.0087 | -0.0004 ± 0.0089 | -0.0051 ± 0.0120 | -0.0087 ± 0.0195 | +0.0012 ± 0.0006 |
| IIAA | extended | displaced | depth 5, 69 rounds | 12,623 | 3.01 | 0.1 | +0.0054 ± 0.0006 | -0.0397 ± 0.0252 | +0.0097 ± 0.0201 | -0.0078 ± 0.0135 | -0.0302 ± 0.0182 | -0.0383 ± 0.0179 | -0.0305 ± 0.0319 | -0.0251 ± 0.0435 | +0.0066 ± 0.0013 |
| IIAA | extended | prompt | today: depth 3, 100 rounds | 4,196 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IIAA | extended | prompt | depth 3, 300 rounds | 12,595 | 3.00 | 0.033 | +0.0002 ± 0.0003 | -0.0000 ± 0.0001 | +0.0041 ± 0.0030 | +0.0032 ± 0.0022 | -0.0003 ± 0.0005 | +0.0009 ± 0.0007 | -0.0001 ± 0.0002 | -0.0001 ± 0.0002 | -0.0000 ± 0.0008 |
| IIAA | extended | prompt | depth 4, 141 rounds | 12,606 | 3.00 | 0.05 | +0.0009 ± 0.0003 | +0.0002 ± 0.0003 | +0.0002 ± 0.0027 | +0.0012 ± 0.0023 | +0.0038 ± 0.0015 | +0.0005 ± 0.0010 | +0.0005 ± 0.0004 | +0.0007 ± 0.0006 | +0.0016 ± 0.0010 |
| IIAA | extended | prompt | depth 5, 69 rounds | 12,508 | 2.98 | 0.1 | +0.0008 ± 0.0005 | +0.0004 ± 0.0005 | -0.0071 ± 0.0061 | -0.0026 ± 0.0038 | +0.0082 ± 0.0022 | +0.0004 ± 0.0013 | +0.0014 ± 0.0008 | +0.0021 ± 0.0013 | +0.0036 ± 0.0013 |
| IIAA | prompt | displaced | today: depth 3, 100 rounds | 4,199 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IIAA | prompt | displaced | depth 3, 300 rounds | 12,599 | 3.00 | 0.033 | +0.0005 ± 0.0004 | +0.0056 ± 0.0020 | +0.0113 ± 0.0076 | +0.0038 ± 0.0030 | +0.0020 ± 0.0039 | +0.0063 ± 0.0029 | +0.0069 ± 0.0041 | +0.0077 ± 0.0079 | +0.0006 ± 0.0005 |
| IIAA | prompt | displaced | depth 4, 141 rounds | 12,639 | 3.01 | 0.05 | +0.0032 ± 0.0007 | +0.0125 ± 0.0064 | +0.0397 ± 0.0169 | +0.0167 ± 0.0080 | -0.0046 ± 0.0076 | +0.0029 ± 0.0048 | +0.0130 ± 0.0066 | +0.0132 ± 0.0093 | +0.0035 ± 0.0009 |
| IIAA | prompt | displaced | depth 5, 69 rounds | 12,547 | 2.99 | 0.1 | +0.0048 ± 0.0010 | +0.0059 ± 0.0056 | +0.0236 ± 0.0164 | -0.0130 ± 0.0167 | -0.0281 ± 0.0189 | -0.0269 ± 0.0140 | +0.0113 ± 0.0094 | +0.0143 ± 0.0167 | +0.0056 ± 0.0014 |
| IIAA | prompt | prompt | today: depth 3, 100 rounds | 4,194 | 1.00 | 0.1 | 0 | 0 | 0 | 0 | 0 | 0 | | | |
| IIAA | prompt | prompt | depth 3, 300 rounds | 12,573 | 3.00 | 0.033 | +0.0004 ± 0.0003 | +0.0003 ± 0.0002 | +0.0026 ± 0.0024 | +0.0041 ± 0.0017 | -0.0002 ± 0.0007 | +0.0004 ± 0.0004 | +0.0003 ± 0.0002 | +0.0003 ± 0.0003 | -0.0004 ± 0.0009 |
| IIAA | prompt | prompt | depth 4, 141 rounds | 12,559 | 2.99 | 0.05 | +0.0007 ± 0.0004 | +0.0013 ± 0.0004 | -0.0003 ± 0.0039 | +0.0008 ± 0.0034 | +0.0048 ± 0.0014 | +0.0022 ± 0.0009 | +0.0018 ± 0.0007 | +0.0022 ± 0.0012 | +0.0007 ± 0.0009 |
| IIAA | prompt | prompt | depth 5, 70 rounds | 12,603 | 3.01 | 0.1 | -0.0002 ± 0.0004 | +0.0006 ± 0.0005 | -0.0093 ± 0.0056 | -0.0049 ± 0.0053 | +0.0091 ± 0.0031 | +0.0013 ± 0.0010 | +0.0015 ± 0.0008 | +0.0021 ± 0.0013 | +0.0011 ± 0.0011 |

## Figures

One figure per detector scenario. Rows: collection and window. Columns: the six heads. y: test information minus
today's model at the full sample (nats per track). Grey band: ± the test-sample error now. Filled points: today's
model (mean ± sd over the 5 event subsets). Open squares, triangles and diamonds: the 3x shapes (means). Solid lines:
the fits. Dashes and open circles at 2x, 3x and 5x: the extrapolation (estimate, ± joint bootstrap).

![AAAA](figures/learning_curve_AAAA.png) ([SVG](figures/learning_curve_AAAA.svg))

![AAAA_quantized](figures/learning_curve_AAAA_quantized.png) ([SVG](figures/learning_curve_AAAA_quantized.svg))

![AAAI](figures/learning_curve_AAAI.png) ([SVG](figures/learning_curve_AAAI.svg))

![IAAA](figures/learning_curve_IAAA.png) ([SVG](figures/learning_curve_IAAA.svg))

![IIAA](figures/learning_curve_IIAA.png) ([SVG](figures/learning_curve_IIAA.svg))

![IIII](figures/learning_curve_IIII.png) ([SVG](figures/learning_curve_IIII.svg))

## Caveats

- **Fixed recipe:** depth 3 and 100 rounds; the 3x shapes probe capacity at one budget, not the best model at any size.
- **Learning-rate grid edge:** depth 3 x 300 rounds chose 0.1, the top of its grid, in 5 prompt windows (AAAA and
  IAAA, both collections, and AAAA's replay notruncfloat). Those are the windows where it gains most on 1/R, so a
  higher rate might gain more there.
- **Rate chosen once:** the learning rate is chosen at the full sample and kept at the subsets. That may slightly
  handicap the larger shapes at small samples.
- **Test sample:** 175-215 test events limit what is resolvable. The flat verdicts are relative to that error; paired
  comparisons resolve smaller differences, and those are what tables 1 and 3 quote.
- **Extrapolation:** it assumes the same sample mix (TTbar plus H->tautau), the same event split and a power law.
  The exponent is poorly constrained where the curve is flat, which the bootstrap errors include.
- **Placeholder angles and the stand-in CNN:** the curves describe these inputs only.
