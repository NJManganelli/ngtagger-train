# Standard track MVAs with the final input list (seven MVAs)

2026-11-22, 08:53 CST. Placeholder angles and a stand-in cluster network: nothing
here is a statement about the detector.

**The final list.** The confirmed new list plus the five variances of the refitted track's final covariance (1/R, φ,
tanL, z0, d0; physicist, 2026-11-22). It has 81 inputs with both angles (AAAA), 72 with one angle, 63 without angles.
- **One list for all seven track MVAs:** the clean MVA, the five width MVAs (d0, z0, tanL, 1/R, φ) and the start-radius
  MVA, which now belongs to the group (physicist, 2026-11-22).
- **Recipe, events and split:** canon_v5 TTbar 1, 2, 3, 5, 7-10 and H->tautau 1-3, the tagger study's split by event
  identity, 20 trials, the best by validation. TTbar 4 and 6 never read.
- **Material criterion, unchanged and pre-declared:** an MVA worse than its present inputs by more than 2 paired errors.

## Final (2026-11-22, 18:01 CST): the input lists of the seven track MVAs, and the start-radius MVA on its own list

**The final input lists** (physicist, 2026-11-22):
- **The six track-quality MVAs** (clean; widths of d0, z0, tanL, 1/R, φ): the common final list. That is the confirmed
  new list plus the five final variances of the refitted track (1/R, φ, tanL, z0, d0). It has 81 inputs with both
  angles, 72 with one angle, 63 without; per detector scenario, in four angle variants.
- **The start-radius MVA:** the common final list plus |d0| and |d0| / σ(d0). It has 83 inputs with both angles, plus
  ln R in its cumulative form.
  - This pair is its only difference from the other six, which never receive it.
  - σ(d0) is the SmartPixels track's own (`cov_d0_d0`).
- **Pooled forms closed:** one set of models per detector scenario.

**The start-radius MVA on its own list** (20 trials; the same recipe and events; both angles). Columns: test loss with
its present inputs, with the common list, and with its own list; then the gain of its own list against each (positive:
its own list is better; paired errors; `*` beyond 2 errors); the share of the gap closed; the change from |d0| alone
beside the final d0 variance instead of the pair; and the AUC change against the present inputs for 0.1-1 cm against
inside 0.01 cm.

| scenario | form | present | common | own | own − present | own − common | gap closed | \|d0\| + variance − pair | AUC, own − present |
|---|---|---|---|---|---|---|---|---|---|
| AAAA | cumulative | 0.1176 | 0.1653 | 0.1188 | −0.0011 ± 0.0004 * | +0.0465 ± 0.0018 * | 98 % | −0.0008 ± 0.0004 | −0.001 ± 0.003 |
| AAAA | quantiles | 0.1540 | 0.2181 | 0.1550 | −0.0010 ± 0.0004 * | +0.0631 ± 0.0025 * | 98 % | −0.0024 ± 0.0006 * | −0.010 ± 0.004 * |
| AAAI | cumulative | 0.1249 | 0.1751 | 0.1261 | −0.0012 ± 0.0005 * | +0.0490 ± 0.0018 * | 98 % | −0.0008 ± 0.0004 | −0.006 ± 0.003 * |
| AAAI | quantiles | 0.1567 | 0.2197 | 0.1587 | −0.0020 ± 0.0005 * | +0.0610 ± 0.0026 * | 97 % | −0.0021 ± 0.0006 * | +0.001 ± 0.003 |
| IAAA | cumulative | 0.1371 | 0.1918 | 0.1391 | −0.0020 ± 0.0005 * | +0.0527 ± 0.0020 * | 96 % | −0.0009 ± 0.0005 | +0.002 ± 0.004 |
| IAAA | quantiles | 0.1695 | 0.2391 | 0.1695 | −0.0000 ± 0.0004 | +0.0695 ± 0.0028 * | 100 % | −0.0029 ± 0.0006 * | +0.005 ± 0.003 |
| AAII | cumulative | 0.1398 | 0.1922 | 0.1411 | −0.0012 ± 0.0004 * | +0.0511 ± 0.0020 * | 98 % | −0.0003 ± 0.0004 | +0.001 ± 0.003 |
| AAII | quantiles | 0.1676 | 0.2270 | 0.1686 | −0.0009 ± 0.0004 * | +0.0584 ± 0.0023 * | 98 % | −0.0021 ± 0.0005 * | +0.007 ± 0.002 * |
| IAAI | cumulative | 0.1488 | 0.2055 | 0.1493 | −0.0004 ± 0.0006 | +0.0562 ± 0.0020 * | 99 % | −0.0013 ± 0.0005 * | −0.011 ± 0.004 * |
| IAAI | quantiles | 0.1741 | 0.2380 | 0.1736 | +0.0004 ± 0.0003 | +0.0644 ± 0.0026 * | 101 % | −0.0030 ± 0.0006 * | −0.009 ± 0.006 |
| IIAA | cumulative | 0.1694 | 0.2178 | 0.1716 | −0.0022 ± 0.0005 * | +0.0462 ± 0.0020 * | 95 % | −0.0014 ± 0.0005 * | +0.005 ± 0.004 |
| IIAA | quantiles | 0.1911 | 0.2467 | 0.1934 | −0.0023 ± 0.0005 * | +0.0533 ± 0.0027 * | 96 % | −0.0026 ± 0.0006 * | +0.002 ± 0.004 |

- **The d0 pair closes 95-101 % of the 0.05-0.07 gap.**
- **A residual remains: 0.0004-0.0023, beyond 2 paired errors in 9 of 12 scenario-forms.**
  - By the pre-declared criterion this is material, at about 2-5 % of the original gap.
  - Its size matches the small groups of the earlier diagnosis (projection widths, skip price, slot summaries: up to
    0.003 each).
  - The ruling makes the pair the only gap, so nothing more was added.
- **|d0| beside the final d0 variance does not replace |d0| / σ(d0).** It is worse by 0.0003-0.0030, beyond 2 errors
  in 8 of 12. The trees do not recover the ratio from two separate inputs.
- **Angles barely matter to it on its own list:** within ±0.0008 against no angles.
- Trees: depth 4, 150 trees (about 2,200 comparators) in the cumulative form and 450 (about 6,740) in the quantile
  form, as before.
- All tables: `standard_retrain/start_tables.md`.

**Cost classes** (INPUT_COSTS.md):
- **|d0|:** free in the refit (the refitted state, with the sign dropped).
- **|d0| / σ(d0):** "needs division, square root or log", so many clocks.
  - As ln|d0| − ½ ln var(d0), with var(d0) already in the common list, it needs two lookups and an adder: the
    "multiply or lookup" class, a few clocks.
  - The separate-input substitute does not work (above).
- **Downstream:** two extra inputs for one MVA. The producer that evaluates the track MVAs forms them for the
  start-radius MVA only; the other six never receive them.

## Answer first

1. **The six track-quality MVAs on the final list are never worse than the 38 inputs** by more than 2 paired errors, in
   any of the six detector scenarios. The material criterion does not fire for them.
   - The clean MVA gains beyond 2 errors in 8 of 12 scenario-windows: prompt AUC +0.006 to +0.036; efficiency at 10 %
     of non-clean tracks kept +0.05 to +0.16.
   - Prompt d0 is now at or above the 38: +0.001 to +0.004 nats per track, beyond 2 errors in AAAI, IAAA, IAAI and
     IIAA.
   - The other width MVAs agree within errors.
   - Comparators are the same as with the 38 inputs: 600 trees per window, depth 3, 4,173-4,191 comparators (at most
     4,200). Latency does not change.
2. **The displaced φ instability (step 1) is one track, not an extreme variance.**
   - It shows as −0.23, −0.40 and −0.32 nats in AAAA, AAAI and AAII, with errors of the same size.
   - One test track, the same event in all three scenarios, carries 90-112 % of each change. Without it the changes
     are +0.03, +0.00 and −0.03.
   - Its final φ variance is at the 3.5th percentile of its window, inside the range. A fixed-point saturation of the
     variances does not act on it, so I added none (before and after below).
3. **The final d0 variance causes no significant penalty on displaced tracks in any of the six scenarios (step 2).**
   - The check is the clean MVA's efficiency for clean tracks of displaced particles, with and without it, paired. No
     change is a loss beyond 2 errors; the largest loss is −0.011 ± 0.006 (AAII, displaced window, |d0| ≥ 0.1 cm).
   - **Verdict in every scenario: keep it.**
   - It improves prompt d0 (+0.001 to +0.004, beyond 2 errors in five scenarios).
   - It costs: IIAA displaced z0 −0.024 ± 0.007, and prompt 1/R or φ in AAAI and IAAI at −0.001 to −0.002.
4. **Angle variants (step 3):**
   - β carries the prompt clean-MVA gain: +0.005 to +0.008 nats in AAAA, AAAI and AAII; AUC +0.019 to +0.024 with both
     angles against none. α adds nothing in prompt.
   - In the displaced window both help: α +0.004 to +0.008, β +0.004 to +0.015, both +0.008 to +0.017.
   - The width MVAs mostly agree across variants.
5. **Pooled forms (step 4):**
   - **One model for all six scenarios at equal budget loses to the dedicated ones:** the clean MVA in 10 of 12
     scenario-windows, d0 in 4, z0 in 3, 1/R in 3.
   - **At 3x it matches or beats the dedicated 1x models on most MVAs:** 1/R beats in 5 and loses in 2, tanL loses in
     4.
   - Against dedicated models also at 3x, it loses the clean MVA in 7 of 12.
   - Dedicated models at 3x themselves gain on the clean MVA (11 of 12) and prompt 1/R. They lose displaced width
     MVAs in several scenarios: tanL in 5, 1/R in 4, z0 in 3 (over-fitting of the small displaced samples).
   - **One model for all scenarios and all angle variants loses the clean MVA in 47 of 48 scenario-variant-windows**,
     and d0, z0 or 1/R in 15-18 each.
   - No pooled form replaces the dedicated models.
6. **The start-radius MVA on the common list: MATERIAL in every scenario** (superseded by the ruling: its final
   list adds the d0 pair, which closes 95-101 % of the gap; see the top section). Its test loss is worse than with its
   present inputs by 0.048-0.057 (cumulative form) and 0.056-0.070 (quantile form), 21-28 paired errors.
   - Its present |d0| and |d0| / σ(d0) carry 97-100 % of that.
   - Those same two quantities cause the displaced-track trap in the six: the clean MVA's efficiency for clean tracks
     of particles produced 0.1-1 mm from the beam line drops by 0.19-0.49, and by 0.05 in IIAA.
   - The consistency rule and the d0 rule conflict here; the choice is the physicist's (section 5). Nothing was added
     to the common list.
   - Its pooled forms lose to its dedicated models too: the scenario model at 1x in all 12 scenario-form pairs; at 3x
     in 7 of 12; the scenario-and-angle model in all 48. Angles change its loss by at most ±0.0016.
7. **The design rule** (one input list for all seven MVAs): today's deviations, and what must change downstream
   (export, the CMSSW producer that evaluates the track MVAs, the refit producer, the nano columns), are listed in the
   section "The design rule". Nothing was changed there.

## At a glance: final list (both angles) minus the 38 inputs

Change of test information per MVA, nats per track (positive: the final list is better). Paired event bootstrap, 175
test events per scenario; `*` marks a change beyond 2 errors. Last column: inputs / depth / trees / comparators of the
final model, per window.

| scenario | window | clean | d0 | z0 | tanL | 1/R | φ | inputs / depth / trees / comparators |
|---|---|---|---|---|---|---|---|---|
| AAAA | prompt | +0.006 ± 0.001 * | +0.001 ± 0.002 | -0.036 ± 0.028 | -0.004 ± 0.009 | +0.002 ± 0.002 | +0.002 ± 0.003 | 81 / 3 / 600 / 4190 |
| AAAA | displaced | +0.021 ± 0.004 * | +0.009 ± 0.021 | -0.012 ± 0.021 | -0.024 ± 0.029 | +0.021 ± 0.024 | -0.229 ± 0.224 | 81 / 3 / 600 / 4177 |
| AAAI | prompt | +0.006 ± 0.001 * | +0.004 ± 0.002 * | -0.049 ± 0.052 | +0.006 ± 0.007 | -0.001 ± 0.002 | -0.004 ± 0.003 | 81 / 3 / 600 / 4191 |
| AAAI | displaced | +0.013 ± 0.003 * | +0.002 ± 0.020 | +0.015 ± 0.021 | -0.037 ± 0.026 | +0.008 ± 0.018 | -0.399 ± 0.348 | 81 / 3 / 600 / 4184 |
| IAAA | prompt | -0.000 ± 0.001 | +0.004 ± 0.001 * | -0.003 ± 0.008 | +0.012 ± 0.012 | -0.001 ± 0.001 | +0.000 ± 0.001 | 81 / 3 / 600 / 4191 |
| IAAA | displaced | +0.006 ± 0.003 * | -0.000 ± 0.011 | +0.018 ± 0.025 | -0.003 ± 0.018 | +0.002 ± 0.016 | -0.010 ± 0.017 | 81 / 3 / 600 / 4177 |
| AAII | prompt | +0.008 ± 0.001 * | +0.002 ± 0.003 | +0.025 ± 0.079 | +0.010 ± 0.010 | -0.002 ± 0.001 | -0.003 ± 0.002 | 81 / 3 / 600 / 4185 |
| AAII | displaced | +0.014 ± 0.003 * | -0.030 ± 0.022 | +0.012 ± 0.036 | -0.062 ± 0.042 | +0.007 ± 0.019 | -0.317 ± 0.248 | 81 / 3 / 600 / 4173 |
| IAAI | prompt | +0.002 ± 0.001 * | +0.004 ± 0.001 * | -0.004 ± 0.015 | -0.006 ± 0.010 | -0.001 ± 0.001 | +0.001 ± 0.001 | 81 / 3 / 600 / 4189 |
| IAAI | displaced | +0.005 ± 0.003 | -0.019 ± 0.021 | -0.076 ± 0.047 | -0.045 ± 0.025 | -0.002 ± 0.018 | +0.001 ± 0.015 | 81 / 3 / 600 / 4180 |
| IIAA | prompt | +0.000 ± 0.001 | +0.002 ± 0.000 * | +0.002 ± 0.007 | -0.001 ± 0.007 | +0.002 ± 0.002 | -0.001 ± 0.001 | 81 / 3 / 600 / 4182 |
| IIAA | displaced | +0.002 ± 0.001 | -0.001 ± 0.008 | -0.031 ± 0.020 | -0.011 ± 0.011 | -0.006 ± 0.015 | -0.026 ± 0.015 | 81 / 3 / 600 / 4184 |

The start-radius MVA (seventh), final list minus its present inputs: test-loss gain (positive: final better) per form.

| scenario | cumulative form | quantile form | inputs / depth / trees / comparators (cumulative; quantile) |
|---|---|---|---|
| AAAA | −0.0477 ± 0.0017 * | −0.0641 ± 0.0025 * | 82 / 4 / 150 / 2,216; 81 / 4 / 450 / 6,744 |
| AAAI | −0.0502 ± 0.0018 * | −0.0630 ± 0.0025 * | 82 / 4 / 150 / 2,229; 81 / 4 / 450 / 6,745 |
| IAAA | −0.0547 ± 0.0020 * | −0.0696 ± 0.0028 * | 82 / 4 / 150 / 2,225; 81 / 4 / 450 / 6,738 |
| AAII | −0.0524 ± 0.0020 * | −0.0593 ± 0.0023 * | 82 / 4 / 150 / 2,210; 81 / 4 / 450 / 6,745 |
| IAAI | −0.0567 ± 0.0021 * | −0.0639 ± 0.0026 * | 82 / 4 / 150 / 2,208; 81 / 4 / 450 / 6,744 |
| IIAA | −0.0484 ± 0.0021 * | −0.0555 ± 0.0027 * | 82 / 4 / 150 / 2,218; 81 / 4 / 450 / 6,747 |

Its present inputs: 127 (cumulative) / 116 (quantile), at the same depth and nearly the same comparators.

## 1. The displaced φ instability

- **One test track carries the change.** In AAAA's displaced window, with the new list plus the final variances, the
  φ MVA's test loss rises by 656 nats in total over 4,437 tracks. One track carries 912 of them (139 %); the next
  largest carries 1 %.
- **What the track is.**
  - pT 7.6 GeV, η −0.19, four attached clusters, clean.
  - Its particle was produced 1.8 mm from the beam line: true d0 −0.180 cm, the refit's −0.246 cm.
  - The refit is off by 30 mrad in φ and 0.66 mm in d0. Its own covariance says 0.47 mrad and 14 µm: 64 and 47
    standard deviations.
- **Why it dominates.** With the final variances the φ MVA trusts that covariance: it predicts σ̂ = 0.67 mrad instead
  of 2.2 mrad. The Gaussian loss of a 45σ residual is about 1,000 nats.
- **The variance is not extreme.** Its final φ variance is at the 3.5th percentile of the displaced window. The
  training range is 2.6e-8 to 4.5e-5 rad² (0.1-99.9 %).
- **Before and after a fixed-point saturation.** I saturated the five variances at the power of two above their
  99.9 % point (2.4e-7, 6.1e-5, 9.8e-4, 0.0625 and 0.0039, in the units of 1/R², rad², 1, cm², cm²):
  - The same track still carries 120 % of the change (1,350 nats).
  - The φ information is 0.351 before and 0.245 after, within the trial spread (the best trial differs).
  - The saturation does not act on this effect, so I did not add it. The variances' range belongs to the bit
    allocation.
- **Without the one track, the final variances improve the displaced φ MVA** by +0.058 nats per track.
- **In the final models** the same track drives the displaced φ entries of AAAA, AAAI and AAII (table above). The
  reports give, for every change, the share carried by its single largest track and the change without it.
- **Underneath** is a refit that converged confidently to a wrong solution on a genuinely displaced particle. That is a
  refit question; I did not open it, as ruled.

## 2. The d0 question: does the final d0 variance penalise displaced tracks?

The final list with and without the final d0 variance, both angles, 20 trials each.
- Columns 2, 4 and 5: the clean MVA's efficiency for clean tracks at the window's 10 % non-clean working point, by the
  particle's |d0|, with minus without. The number of clean test tracks is in brackets.
- The prompt window has at most 5 tracks at ≥ 0.1 cm and is left out.
- Column 3: the change of the d0 MVA's information in the prompt window.

| scenario | prompt, 0.01-0.1 cm | prompt d0 MVA | displaced, 0.01-0.1 cm | displaced, ≥ 0.1 cm | other changes beyond 2 errors | verdict |
|---|---|---|---|---|---|---|
| AAAA | +0.019 ± 0.023 (365) | +0.002 ± 0.001 * | -0.001 ± 0.002 (781) | -0.002 ± 0.005 (426) | rinv prompt +0.002 ± 0.001 * | keep |
| AAAI | +0.027 ± 0.032 (365) | +0.004 ± 0.001 * | +0.000 ± 0.003 (752) | -0.003 ± 0.005 (375) | clean prompt +0.001 ± 0.000 *; rinv prompt -0.001 ± 0.000 *; phi prompt -0.002 ± 0.001 * | keep |
| IAAA | -0.005 ± 0.027 (368) | +0.001 ± 0.001 * | +0.001 ± 0.005 (852) | +0.015 ± 0.007 * (536) | none | keep |
| AAII | +0.017 ± 0.020 (358) | +0.001 ± 0.001 | +0.004 ± 0.003 (692) | -0.011 ± 0.006 (278) | none | keep |
| IAAI | -0.011 ± 0.027 (361) | +0.002 ± 0.001 * | +0.004 ± 0.003 (828) | +0.002 ± 0.008 (485) | rinv prompt -0.002 ± 0.001 * | keep |
| IIAA | +0.017 ± 0.051 (346) | +0.001 ± 0.000 * | -0.001 ± 0.006 (939) | -0.003 ± 0.009 (746) | z0 displaced -0.024 ± 0.007 * | keep |

**Verdict.** No significant penalty in any scenario: no efficiency loss reaches 2 errors (the one starred efficiency
change is a gain), so the final d0 variance stays. It is the d0 quantity that does not depend on the d0 value.

**The d0 value itself is different.** |d0| and |d0| / σ(d0), the two d0 quantities the start-radius MVA reads today,
were added to the six MVAs for its candidate question (section 5). Five trials each; the displaced-track check:

| scenario | prompt, 0.01-0.1 cm | displaced, ≥ 0.1 cm | d0 MVA information (prompt) |
|---|---|---|---|
| AAAA | −0.375 ± 0.046 | −0.012 ± 0.006 | +0.381 ± 0.009 |
| AAAI | −0.389 ± 0.031 | −0.008 ± 0.006 | +0.381 ± 0.008 |
| IAAA | −0.193 ± 0.046 | −0.039 ± 0.009 | +0.393 ± 0.010 |
| AAII | −0.492 ± 0.038 | −0.011 ± 0.008 | +0.383 ± 0.009 |
| IAAI | −0.188 ± 0.042 | −0.031 ± 0.011 | +0.386 ± 0.014 |
| IIAA | −0.052 ± 0.024 | −0.067 ± 0.018 | +0.341 ± 0.026 |

- This is the trap of the WITHHELD rule:
  - the clean MVA's efficiency for clean tracks of particles produced 0.1-1 mm from the beam line drops by 0.19-0.49
    in five scenarios, and by 0.05 in IIAA;
  - the d0 MVA "gains" +0.34-0.39 nats by learning that large |d0| means a large residual.
- **By the physicist's rule (a d0 input is dropped if it causes a significant penalty), |d0| and |d0| / σ(d0) are
  dropped from the common list.**

## 3. Angle variants on the final list

Clean MVA, change of test information against no angles (paired), and the AUC change with both angles:

| scenario | window | α | β | α + β | AUC, α + β |
|---|---|---|---|---|---|
| AAAA | prompt | +0.000 ± 0.000 | +0.005 ± 0.001 | +0.004 ± 0.001 | +0.019 ± 0.004 |
| AAAI | prompt | −0.000 ± 0.000 | +0.005 ± 0.001 | +0.005 ± 0.001 | +0.022 ± 0.005 |
| IAAA | prompt | +0.000 ± 0.000 | +0.002 ± 0.001 | +0.001 ± 0.001 | +0.009 ± 0.004 |
| AAII | prompt | +0.001 ± 0.000 | +0.008 ± 0.001 | +0.008 ± 0.001 | +0.024 ± 0.005 |
| IAAI | prompt | +0.000 ± 0.000 | +0.002 ± 0.001 | +0.002 ± 0.001 | +0.015 ± 0.004 |
| IIAA | prompt | −0.000 ± 0.000 | +0.000 ± 0.000 | +0.000 ± 0.000 | +0.008 ± 0.004 |
| AAAA | displaced | +0.004 ± 0.001 | +0.015 ± 0.002 | +0.015 ± 0.003 | +0.003 ± 0.001 |
| AAAI | displaced | +0.004 ± 0.001 | +0.015 ± 0.003 | +0.017 ± 0.003 | +0.004 ± 0.001 |
| IAAA | displaced | +0.007 ± 0.001 | +0.009 ± 0.002 | +0.014 ± 0.002 | +0.004 ± 0.001 |
| AAII | displaced | +0.004 ± 0.001 | +0.014 ± 0.003 | +0.016 ± 0.003 | +0.006 ± 0.001 |
| IAAI | displaced | +0.008 ± 0.002 | +0.010 ± 0.002 | +0.016 ± 0.003 | +0.005 ± 0.001 |
| IIAA | displaced | +0.007 ± 0.001 | +0.004 ± 0.001 | +0.008 ± 0.001 | +0.003 ± 0.001 |

Width MVAs:
- Of the 36 comparisons per width MVA, at most 7 change beyond 2 errors (1/R: 2 gains, 5 losses).
- The largest losses with angles are AAAA prompt z0 (α + β, −0.045 ± 0.020) and AAII displaced 1/R (α, −0.037 ±
  0.016).
- Against the 38 inputs, the final list without angles loses the clean MVA beyond 2 errors in IAAA, IAAI and IIAA
  (−0.001 to −0.011), and tanL in IAAI displaced (−0.041 ± 0.019; with α alone −0.027 ± 0.013). The 38 inputs read α
  quantities.

## 4. Pooled forms

| form | clean | d0 | z0 | tanL | 1/R | φ |
|---|---|---|---|---|---|---|
| one model for six scenarios, 1x, minus dedicated 1x | 10 lose, 2 match | 4 lose | 3 lose | 12 match | 3 lose | 12 match |
| the same at 3x, minus dedicated 1x | 3 beat, 9 match | 12 match | 1 beats | 4 lose | 5 beat, 2 lose | 2 beat |
| the same at 3x, minus dedicated 3x | 7 lose | 1 beats | 2 beat | 12 match | 1 beats, 2 lose | 4 beat |
| dedicated 3x minus dedicated 1x | 11 beat | 1 loses | 3 lose | 5 lose | 5 beat, 4 lose | 2 lose |
| one model for six scenarios x four variants, minus dedicated (48) | 47 lose | 17 lose | 18 lose | 1 loses | 15 lose | 1 loses |

Counts out of 12 scenario-windows (48 for the last row); the rest match within 2 paired errors.
- Scenario model: 89 inputs, depth 3, 600 trees, 4,199 comparators.
- At 3x: depth 4, 846 trees, 12,597 comparators. One clock more per depth level.
- Scenario-and-angle model: 91 inputs. Measured peaks: 2.8 GB (scenario model, 1x and 3x) and 6.5 GB (scenario and
  angle, run alone).
- **Disk and swap after the 6 GB job:** 24,122 MB free (24,184 before), swap 1,686 MB of 3,072 MB, unchanged.

## 5. The start-radius MVA (seventh) on the common list

**Setup** (`standard_retrain_start.py`).
- Its own target, loss and tree shape: depth 4, 150 rounds; thresholds at 0.01, 0.03, 0.1, 0.3 and 1 cm and the
  track's crossing radii; prompt tracks thinned to a quarter.
- The common final list as inputs, plus ln R in the cumulative form, where it is part of the target and the model is
  constrained to fall with it.
- 20 trials, the best by validation loss; the same events and split.
- **Baseline:** its present inputs, 127 in the cumulative form and 116 in the quantile form, retrained the same way.
- **Metric:** the test loss of each form (log-loss per threshold row; pinball loss at 16/50/84 %), paired event
  bootstrap, plus its own report's figures.

**MATERIAL: the common list is worse than its present inputs in every scenario, by 21-28 paired errors.**

| scenario | form | loss, present | loss, final | gain (present − final) | AUC 0.1-1 cm vs inside 0.01 cm | comparators (final / present) |
|---|---|---|---|---|---|---|
| AAAA | cumulative | 0.1176 | 0.1653 | −0.0477 ± 0.0017 | −0.251 ± 0.010 | 2,216 / 2,186 |
| AAAA | quantiles | 0.1540 | 0.2181 | −0.0641 ± 0.0025 | −0.278 ± 0.010 | 6,744 / 6,744 |
| AAAI | cumulative | 0.1249 | 0.1751 | −0.0502 ± 0.0018 | −0.259 ± 0.009 | 2,229 / 2,197 |
| AAAI | quantiles | 0.1567 | 0.2197 | −0.0630 ± 0.0025 | −0.280 ± 0.010 | 6,745 / 6,746 |
| IAAA | cumulative | 0.1371 | 0.1918 | −0.0547 ± 0.0020 | −0.158 ± 0.009 | 2,225 / 2,206 |
| IAAA | quantiles | 0.1695 | 0.2391 | −0.0696 ± 0.0028 | −0.152 ± 0.010 | 6,738 / 6,736 |
| AAII | cumulative | 0.1398 | 0.1922 | −0.0524 ± 0.0020 | −0.248 ± 0.010 | 2,210 / 2,194 |
| AAII | quantiles | 0.1676 | 0.2270 | −0.0593 ± 0.0023 | −0.269 ± 0.009 | 6,745 / 6,745 |
| IAAI | cumulative | 0.1488 | 0.2055 | −0.0567 ± 0.0021 | −0.156 ± 0.009 | 2,208 / 2,221 |
| IAAI | quantiles | 0.1741 | 0.2380 | −0.0639 ± 0.0026 | −0.195 ± 0.011 | 6,744 / 6,737 |
| IIAA | cumulative | 0.1694 | 0.2178 | −0.0484 ± 0.0021 | −0.092 ± 0.010 | 2,218 / 2,219 |
| IIAA | quantiles | 0.1911 | 0.2467 | −0.0555 ± 0.0027 | −0.102 ± 0.010 | 6,747 / 6,748 |

- Depth 4 throughout. Trees: 150 in the cumulative form, 450 in the quantile form (three outputs).
- The other figures of its report are in `standard_retrain/start_tables.md`.
- Its "half width" figure shrinks with the common list. That only happens because its medians collapse towards
  "prompt": it is not an improvement.

**Which present input carries the missing information.** I added each group of its present inputs to the common list
alone, deterministic fit, change of the test loss against the common list (paired). The results (AAAA and IAAA, both
forms):

| group added | AAAA cumulative | AAAA quantiles | IAAA cumulative | IAAA quantiles |
|---|---|---|---|---|
| **\|d0\| and \|d0\| / σ(d0)** | **−0.0465 ± 0.0016** | **−0.0630 ± 0.0027** | **−0.0524 ± 0.0019** | **−0.0699 ± 0.0029** |
| all present inputs | −0.0479 ± 0.0017 | −0.0635 ± 0.0026 | −0.0542 ± 0.0019 | −0.0697 ± 0.0029 |
| R-relative inputs | −0.0009 ± 0.0002 | (none in this form) | −0.0010 ± 0.0003 | (none) |
| slot projection widths x, y | −0.0011 ± 0.0004 | −0.0023 ± 0.0008 | −0.0005 ± 0.0004 | −0.0033 ± 0.0008 |
| slot skip price | −0.0007 ± 0.0003 | −0.0004 ± 0.0007 | −0.0004 ± 0.0003 | −0.0030 ± 0.0008 |
| slot summaries | −0.0008 ± 0.0003 | −0.0025 ± 0.0007 | −0.0008 ± 0.0004 | −0.0032 ± 0.0007 |
| slot \|pull\| β | −0.0007 ± 0.0003 | −0.0015 ± 0.0005 | −0.0002 ± 0.0003 | −0.0012 ± 0.0008 |
| slot runner-up margin | −0.0002 ± 0.0002 | −0.0001 ± 0.0001 | +0.0000 ± 0.0002 | −0.0002 ± 0.0001 |
| every other group | ≤ 0.0009 | ≤ 0.0016 | ≤ 0.0010 | ≤ 0.0017 |

(Negative: the group improves the loss.)
- **The two d0 quantities carry 97-100 % of the gap; every other group carries at most 5 %.** In the present model's
  trees they take 67 % (cumulative) and 89 % (quantile) of the gain.

**The candidates for the common list, by INPUT_COSTS.md's classes:**
- **|d0|:** free in the refit (the refitted state, an absolute value).
- **|d0| / σ(d0):** needs a division and a square root, so many clocks.
  - As d0² / var(d0) it needs a multiply and a division.
  - As ln|d0| − ½ ln var(d0) it needs two lookups and an adder: a few clocks.
  - var(d0) is already in the common list as a final variance, but trees cannot form the ratio from two inputs.
- **Projection widths:** the variance H C Hᵀ is free in the refit (its prediction step); the width needs a square root.
  Gain ≤ 0.003.
- **Skip price:** free in the refit (a table value per crossing). Gain ≤ 0.003.
- **Runner-up margin:** free in the refit; the decision across clusters is already made by the refit (`selChi2Margin`).
  Gain ≈ 0.
- **|pull β| per surface:** already in the common list as the signed χ² in β, a monotonic transform per surface. The
  slots differ only in being ordered from the inside. Gain ≤ 0.0015.

**The conflict for the physicist.** By the consistency rule, adding |d0| and |d0| / σ(d0) for the start-radius MVA
puts them into the six as well. Section 2 measured what that costs there:
- the clean MVA's efficiency for clean tracks of particles produced 0.1-1 mm from the beam line drops by 0.19-0.49
  (prompt window; 0.05 in IIAA);
- and at ≥ 1 mm by 0.01-0.07 (displaced window, beyond 2 errors in four scenarios).

That is the significant penalty under which the physicist's rule drops a d0 input. The two rules cannot both hold for
the start-radius MVA:
1. **Common list without d0:** the start-radius MVA loses 0.048-0.070 in loss (above).
2. **d0 in the common list:** the clean MVA's trap (section 2).
3. **An exception:** the d0 pair for the start-radius MVA only. That is a private input set, which the ruling excludes.

I added nothing to the common list.

**Angle variants for the start-radius MVA** (cumulative form, gain against no angles): all within ±0.0014. Beyond 2
errors only with β in AAAI and AAII (+0.0008 to +0.0014). The angles barely matter to it on the common list.

**3x tree budget, dedicated:** the cumulative form loses 0.0009-0.0014 in loss (over-fitting); the quantile form gains
0.0006-0.0031.

**Pooled forms of the start-radius MVA** (test-loss gain against the dedicated models, per scenario and form; 12
comparisons, 48 for the last row):

| form | cumulative | quantiles |
|---|---|---|
| one model for six scenarios, 1x | 6 lose (−0.0014 to −0.0026) | 6 lose (−0.0023 to −0.0148) |
| the same at 3x (depth 5, 218 rounds) | 4 match, 2 lose | 1 matches, 5 lose (to −0.0067) |
| one model for six scenarios × four variants | 24 lose | 24 lose (to −0.0157) |

- Tree sizes: 150 / 450 trees at depth 4 (2,241 / 6,750 comparators), and 218 / 654 at depth 5 (6,579 / 20,203).
- Measured peaks: 3.9 GB (scenario model, 1x and 3x) and 7.7 GB (scenario and angle model, run alone).
- **Disk and swap after the 7.7 GB job:** 23,864 MB free, swap 1,654 MB of 3,072 MB.
- No pooled form replaces the dedicated start-radius models either.

## The design rule (one input list for all seven track MVAs) and where today's code deviates from it

**What "equal footing" changed for the start-radius MVA.**
- **Inputs:**
  - **Before:** the 38 inputs, |d0| and |d0| / σ(d0); six per-surface slots ordered from the inside (crossing radius,
    barrel or disc, hit accepted, |pull| x, y, α, β, χ² increment, runner-up margin, skip price, projection widths x
    and y); four summaries; and in the cumulative form the R-relative inputs.
  - **Now:** the common final list, plus ln R in the cumulative form.
  - ln R is not an extra input: it is part of that form's target ("produced beyond R?"), and the model is constrained
    to fall with it.
- **Baseline:** its present input set, retrained like for like on the same events, split and 20 trials. Before, it had
  5 trials and seven H->tautau files.
- **Where its code and models live:**
  - Before: `eval_refitq/spixbits/start_radius.py`, models under `~/smartpixels/scratch_local/spixbits/start_radius/<collection>/` (and the
    two-layer study's copy).
  - Now: `eval_refitq/tagger_sp/standard_retrain_start.py`, beside the six (`standard_retrain.py`), models under
    `/Volumes/WDMac/smartpixels_scratch/standard_retrain/start_models/`.
  - It keeps its own target, loss, threshold set, tree shape (depth 4, 150 rounds), no d0 windows, and selection by
    validation loss.

**Deviations from the rule in today's code (listed, not changed):**
- `spixbits/start_radius.py`, its reports and its consumers still use the start-radius MVA's own input set (above).
  This includes `oof_*.npz` for the pair finder and the tagger.
- `tagger_sp/joint_heads.features`, `retrain_heads.py`, `export_heads.py` and the deployed models use the 38 inputs.
  So do `spixbits/heads.py` (its Python replay of the CMSSW MVAs) and the per-quantization-scenario retraining.
- Recipe differences inside the group of seven (not input differences):
  - tree shape: depth 3 and 100 rounds, joint, for the six; depth 4 and 150 rounds, alone, for the start-radius MVA;
  - d0 windows for the six (by the refit's |d0|) and none for the start-radius MVA;
  - selection by validation information for the six, by validation loss for the start-radius MVA.
- The pooled forms add scenario flags (surface exists, angle delivered). These are the same for all seven.

**What would have to change downstream to carry the start-radius MVA the same way (list only; no CMSSW change made):**
1. **Export.** `tagger_sp/export_heads.py` and its `MANIFEST.json` / `heads_cmssw/SPEC.md` know six MVAs per window.
   - The start-radius MVA needs a model file per form and a stated read-out: the 16/50/84 % quantiles; for the
     cumulative form, P(r > R) evaluated at the thresholds and its running minimum.
   - The common list's feature definition needs a new spec version.
2. **The CMSSW producer that evaluates the track MVAs:**
   `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackHeadsTableProducer.cc`, configured by
   `addSmartPixelsTrackHeads` / `TRACK_HEADS` in `l1tPh3SmartPixelsNanoFlavours_cff.py`.
   - It must form the final list instead of the 38: the per-surface crossed, attached and signed χ² from the refit-hit
     table; the β total; the final variances from the track table; the running sum of ln(Sv/σ²).
   - It must also evaluate the start-radius MVA, with the threshold loop for the cumulative form. Today it has six
     heads, and models only for the extended (5-parameter) family.
   - It must form |d0| and |d0| / σ(d0) (or ln|d0| − ½ ln var(d0) by two lookups) for the start-radius MVA only. These
     are its two extra inputs.
   - The six never receive them.
3. **The refit producer** (`L1SmartPixelsTrackProducer.cc` / `SmartPixelsRefitV3.cc`) must store the running sum of
   ln(Sv/σ²) per track (or per crossing, Sv). The nano has neither today; it exists only in the Python replay.
4. **Nano columns:**
   - the start-radius outputs as `head_` columns of the SmartPixels track table (the three quantiles, and P(beyond the
     first crossed surface));
   - with `writeFeatures`, the final list's new inputs;
   - the precision of each (the full-float rule for changed columns).
5. **Consumers:** the pair finder and the tagger read today's start-radius outputs and would need them from the new
   models.

## Process notes

- Every training read only the files above; TTbar 4 and 6 were never read.
- Local commits on twolayer-heads: f019f8b, ef07e79, 0972e6c, f68b41d, af42154, 22838f2 (with the earlier 716148a,
  7cb7b66, 4cd91dd, 4945552). Nothing pushed.
- Lane jobs (all alone in the lane, one at a time, 3 minutes apart):
  - the scenario model at 1x and 3x (2.8 GB);
  - the scenario-and-angle model (6.5 GB);
  - three start-radius dedicated jobs (2.4-2.8 GB);
  - the start-radius diagnostic (3.9 GB);
  - the start-radius scenario model (3.9 GB) and the start-radius scenario-and-angle model (7.7 GB).
  - The free disk was read before each and stayed at 23.9-24.2 GB; swap stayed at 1.65-1.69 GB of 3.07 GB.
- **One rule deviation:** the d0 diagnostic of section 2 (`standard_retrain_d0pair_diag.py`) peaked at 2.1 GB and ran
  outside the lane. I had estimated it below 1.5 GB. It ran beside a 1.8 GB lane job; swap and disk did not move.
- Dry runs of the start-radius MVA (`start_models_dry*`, `start_report_dry`) are kept.
- QuantileDMatrix in place of DMatrix for the start-radius MVA gives the same trees, checked on deterministic and
  seeded trials, at lower memory.

# History: the 76-input list and the diagnostics of 2026-11-21


2026-11-21, 21:58 CST; the final-variance diagnostic added at 22:15 CST. Plan and criteria: `PLAN.md`, section "Standard track MVAs: retraining with the confirmed
inputs". They were fixed at 20:52 CST and revised at 21:09 and 21:12, before the training runs. Placeholder angles and
a stand-in cluster network: nothing here is a statement about the detector.

## Answer first

1. **MATERIAL, so I stopped before the next steps.** The new list (76 inputs, both angles) is worse than the 38
   inputs by more than 2 paired errors on at least one width head in five of the six detector scenarios (all except
   IIAA).
   - The loss is mainly the **prompt d0 head**: −0.009 to −0.010 nats per track in AAAA, AAAI and AAII; −0.002 in IAAA
     and IAAI. In width that is +0.3 µm on about 35 µm (+1 %) in AAAA.
   - Smaller losses: prompt 1/R in AAAI, IAAA and AAII; prompt φ in AAAI and AAII; prompt z0 in IAAI.
   - **The cause is the removed input #31, the log-determinant ratio.** Added back alone, in one deterministic fit,
     it restores AAAA's prompt d0 (0.177 → 0.187 nats, against 0.188 with the 38) and z0 (0.890 → 0.917). No other
     removed input moves d0 by more than 0.001. The running sum of ln(Sv/σ²), its cheaper substitute, does not carry
     this information.
2. **The new list improves the clean head**, beyond 2 paired errors in 9 of the 12 scenario-windows and never worse.
   - Prompt AUC +0.007 to +0.030, e.g. AAAA 0.874 → 0.899 (+0.024 ± 0.006).
   - Efficiency of clean tracks at 10 % of non-clean tracks kept: +0.04 to +0.13 (AAAA +0.13 ± 0.03).
   - Information +0.000 to +0.019 nats per track.
   - The gain comes from β: the β χ² total and the per-surface β χ², which the 38 never had.
3. **Angle variants:** β carries the clean-head gain, and α adds little.
   - Prompt clean-head information against no angles: β +0.005 to +0.007 in AAAA, AAAI and AAII; α ±0.001.
   - Displaced: α +0.003 to +0.009, β +0.003 to +0.016, both +0.008 to +0.020.
   - The width heads mostly agree within 2 errors across variants. The exceptions are gains with β on the displaced
     z0 and d0 heads of IAAA, AAII and (z0) AAAI, from +0.013 to +0.060.
   - Without angles, the new list is close to the 38 on the clean head and loses the same d0 information.
4. **One model for all six scenarios loses to the dedicated ones** on more than one head in every scenario:
   - the clean head in 10 of 12 scenario-windows;
   - d0 in 10 of 12;
   - several displaced z0 and tanL heads, the worst being AAAA displaced z0, −0.141 ± 0.039.
   - By the pre-declared capacity rule, this calls for the 3x tree-budget rerun. It is **not run**, because of the
     material stop.
   - The model for all scenarios and all angle variants (6 GB) is **not run** either.
5. **The geometric crossings change nothing measurable** (AAAA, IIAA): every head matches within 2 paired errors;
   the largest change is 0.009 ± 0.009. In AAAA the prompt trees are identical. I keep the nano's definition.
6. **Latency is the same for every form:** 100 trees per head, 600 per window, depth 3, 4,180-4,197 comparators
   (at most 4,200). This holds with 38, 58, 67, 76 or 84 inputs.

## Diagnostic, 22:15 CST: the refit's final variances as candidates (does not change the confirmed list)

**Answer.**
1. Adding the five variances of the refit's final covariance (form A) to the new list restores the prompt d0
   information of the 38 inputs.
   - AAAA: 0.177 → 0.189 nats, against 0.189 with the 38.
   - IAAA: 0.101 → 0.107, which beats the 38 by +0.005 ± 0.001.
   - #31 restores AAAA as well, but recovers less in IAAA (+0.003).
2. **None of the terms between the running sum and #31, added alone, recovers anything.** What #31 carries is the
   absolute size of the final covariance.
3. **No sign of the displaced-track trap** with A: the clean head keeps displaced particles' clean tracks as well as,
   or better than, the new list (below).

Recipe: standard_retrain's, but 5 trials (the deterministic fit and seeds 1-4) for every form, the 38 included.
Evaluation: each scenario's test tracks, paired event bootstrap.

Forms:
- A: the new list plus the five final variances (nano `L1TSmartPixelsTrack_cov_*`: 1/R, φ, tanL, z0, d0).
- B: A plus the five OT variances.
  - Four of them are monotonic transforms of inputs #10-13, which the trees already have.
  - The fifth is the square of σ_KF(d0), which the WITHHELD rule names.
  - Trees cannot form a ratio of two inputs, so B lets them compare only through separate splits.

| scenario, window | form | d0 | z0 | clean | tanL | 1/R | φ |
|---|---|---|---|---|---|---|---|
| AAAA prompt | (i) 38 inputs | 0.189 ± 0.006 | 0.929 ± 0.028 | 0.037 | 0.635 | 0.458 | 0.168 |
| | (ii) new list | 0.177 ± 0.006 | 0.890 ± 0.037 | 0.042 | 0.629 | 0.455 | 0.164 |
| | (iii) new + #31 | 0.188 ± 0.006 | 0.909 ± 0.034 | 0.043 | 0.637 | 0.459 | 0.165 |
| | A: new + final variances | 0.189 ± 0.007 | 0.894 ± 0.046 | 0.043 | 0.633 | 0.463 | 0.168 |
| | B: A + OT variances | 0.190 ± 0.007 | 0.906 ± 0.045 | 0.043 | 0.636 | 0.463 | 0.164 |
| IAAA prompt | (i) 38 inputs | 0.103 ± 0.003 | 0.772 ± 0.020 | 0.033 | 0.647 | 0.410 | 0.115 |
| | (ii) new list | 0.101 ± 0.003 | 0.759 ± 0.023 | 0.033 | 0.635 | 0.407 | 0.114 |
| | (iii) new + #31 | 0.103 ± 0.003 | 0.763 ± 0.025 | 0.033 | 0.639 | 0.406 | 0.114 |
| | A: new + final variances | 0.107 ± 0.003 | 0.776 ± 0.022 | 0.033 | 0.644 | 0.406 | 0.115 |
| | B: A + OT variances | 0.107 ± 0.003 | 0.770 ± 0.023 | 0.034 | 0.643 | 0.407 | 0.114 |
| AAAA displaced | (i) / (ii) / (iii) / A / B | 1.045 / 1.045 / 1.068 / 1.059 / 1.063 | 1.316 / 1.307 / 1.315 / 1.284 / 1.307 | 0.462 / 0.479 / 0.482 / 0.484 / 0.483 | 0.549 / 0.551 / 0.528 / 0.512 / 0.526 | 0.852 / 0.883 / 0.856 / 0.873 / 0.898 | 0.518 / 0.499 / 0.498 / 0.351 / 0.350 |
| IAAA displaced | (i) / (ii) / (iii) / A / B | 1.130 / 1.137 / 1.140 / 1.130 / 1.139 | 1.390 / 1.391 / 1.394 / 1.408 / 1.402 | 0.444 / 0.450 / 0.449 / 0.450 / 0.449 | 0.502 / 0.502 / 0.497 / 0.499 / 0.499 | 0.753 / 0.776 / 0.773 / 0.755 / 0.759 | 0.524 / 0.524 / 0.523 / 0.514 / 0.508 |

Paired changes, prompt d0 / z0:

| | AAAA d0 | AAAA z0 | IAAA d0 | IAAA z0 |
|---|---|---|---|---|
| (iii) − (ii) | +0.011 ± 0.002 | +0.019 ± 0.013 | +0.003 ± 0.001 | +0.003 ± 0.003 |
| A − (ii) | +0.011 ± 0.003 | +0.004 ± 0.023 | +0.007 ± 0.001 | +0.016 ± 0.006 |
| B − (ii) | +0.012 ± 0.002 | +0.016 ± 0.020 | +0.006 ± 0.001 | +0.010 ± 0.006 |
| A − (i) | −0.000 ± 0.003 | −0.035 ± 0.030 | +0.005 ± 0.001 | +0.003 ± 0.006 |

Other heads, against (ii):
- Prompt changes are within ±0.010. Example: AAAA 1/R with A is +0.008 ± 0.004.
- Displaced d0 and z0 agree within errors.
- **AAAA displaced φ with A or B: −0.148 ± 0.182.** This is not significant, but the error is four times that of the
  new list. A few test tracks dominate, presumably through extreme final φ variances. It needs a look before A is
  used.
- Seed spread of prompt d0 is 0.0002-0.0015 for all forms.

**Why the running sum does not carry what #31 carries (from the refit code):**
- **What #31 is.** It is ln det C_OT − ln det C_final (`L1SmartPixelsTrackProducer.cc:2620-2644`). C_OT is the
  snapshot taken after the weak d0 prior (`:1790-1799`).
- **What the refit does to C.**
  - It starts from C_OT plus the seed model dC(|η|, p) (`SmartPixelsRefitV3.cc:941-954`, `seedCov = smooth`).
  - It charges material before each prediction, then runs the sequential scalar updates. Each update multiplies
    det C by σ²/Sv.
  - After the last update it charges the inner material (`:1125-1126`).
- **The split.** So #31 = U + S + M + I:
  - U is the running sum;
  - S = −ln det(1 + C_OT⁻¹ dC), the seed model;
  - M is the material between updates;
  - I is the material after the last update.
- **Measured** with wrappers around the replay, on all 176,539 tracks per scenario. The split closes to 1e-14, and the
  replay's #31 equals CMSSW's to 4e-5 (median).

| scenario | U | S (seed model) | M (between updates) | I (after the last update) | #31 − U |
|---|---|---|---|---|---|
| AAAA | +38.6 ± 8.3 | −10.3 ± 2.2 | −13.3 ± 5.7 | −6.9 ± 2.9 | −30.5 ± 6.9 |
| IAAA | +29.9 ± 6.6 | −10.3 ± 2.2 | −6.3 ± 3.9 | −12.2 ± 3.3 | −28.8 ± 6.0 |

(mean ± SD over tracks)

- **The weak d0 prior is not part of the difference.** It acts on 0 tracks here: the OT tracks are 5-parameter
  (`otNPar = 5`) and every OT d0 variance is positive (at most 0.063 cm², below the 0.25 cm² floor). It also sits
  inside C_OT, which both quantities start from.
- **No single term carries the information.** Added alone to the new list, S, M or I changes prompt d0 by at most
  0.001. The final covariance (A) restores it fully.
- So what #31 carries is ln det C_final itself. Its correlation with ln σ²_final(d0) is −0.76 in AAAA and −0.88 in
  IAAA. Recovering it from U needs all of S, M and I.
- U alone measures only the information each update adds relative to a prediction that is already inflated and
  charged with material.

**The WITHHELD rule** (`trackmva.py:57-66` and `183`). It withholds every d0-derived quantity from the heads, including
σ_KF(d0), "because they buy AUC by penalising genuinely displaced tracks".
- The final d0 variance does not depend on the d0 value. It depends on the hit pattern and the geometry, as σ_KF(d0)
  does.
- By the letter of the rule, it is σ_KF(d0)'s refit analogue. #31 in the deployed 38 was not held to the rule,
  although it is largely ln det C_final.
- B adds σ_KF(d0)² itself and so breaks the rule as written.
- Evidence on the concern. The clean head's efficiency for clean tracks at the window's 10 % non-clean working point,
  by the particle's |d0|, A − (ii) (paired):

| scenario, window | \|d0\| < 0.01 cm | 0.01-0.1 cm | ≥ 0.1 cm |
|---|---|---|---|
| AAAA prompt | +0.019 ± 0.019 (26,421 tracks) | +0.038 ± 0.024 (365) | (2 tracks) |
| AAAA displaced | +0.010 ± 0.006 (670) | +0.005 ± 0.004 (781) | +0.007 ± 0.006 (426) |
| IAAA prompt | −0.015 ± 0.021 (25,186) | −0.003 ± 0.028 (368) | (1 track) |
| IAAA displaced | +0.003 ± 0.004 (2,216) | +0.004 ± 0.006 (852) | +0.009 ± 0.006 (536) |

- With A, displaced particles' clean tracks are kept as well as or better than with the new list. No change reaches 2
  errors, so A shows no measurable trap.
- B shows a hint in IAAA prompt, 0.01-0.1 cm: −0.049 ± 0.032.

## Headline: new list (both angles) against the 38 inputs

Change of test information, nats per track (positive: the new list is better). Paired event-bootstrap error (200
resamples of the test events, 175 per scenario). `*` marks a change beyond 2 paired errors.

| scenario | window | clean | d0 | z0 | tanL | 1/R | φ |
|---|---|---|---|---|---|---|---|
| AAAA | prompt | +0.004 ± 0.001 * | −0.010 ± 0.002 * | −0.046 ± 0.027 | −0.003 ± 0.005 | −0.002 ± 0.002 | −0.002 ± 0.002 |
| AAAA | displaced | +0.019 ± 0.004 * | −0.008 ± 0.008 | −0.020 ± 0.022 | −0.012 ± 0.012 | +0.004 ± 0.020 | −0.035 ± 0.024 |
| AAAI | prompt | +0.005 ± 0.001 * | −0.009 ± 0.002 * | −0.079 ± 0.055 | −0.002 ± 0.008 | −0.003 ± 0.002 * | −0.003 ± 0.001 * |
| AAAI | displaced | +0.011 ± 0.004 * | −0.013 ± 0.009 | +0.038 ± 0.022 | +0.008 ± 0.008 | +0.011 ± 0.016 | +0.001 ± 0.011 |
| IAAA | prompt | +0.001 ± 0.000 | −0.002 ± 0.001 * | −0.017 ± 0.012 | +0.006 ± 0.005 | −0.003 ± 0.001 * | −0.000 ± 0.001 |
| IAAA | displaced | +0.005 ± 0.002 * | +0.005 ± 0.007 | +0.001 ± 0.016 | −0.002 ± 0.011 | −0.013 ± 0.015 | +0.002 ± 0.012 |
| AAII | prompt | +0.006 ± 0.001 * | −0.010 ± 0.002 * | −0.083 ± 0.063 | −0.004 ± 0.004 | −0.004 ± 0.001 * | −0.004 ± 0.001 * |
| AAII | displaced | +0.011 ± 0.003 * | +0.003 ± 0.010 | +0.021 ± 0.031 | +0.003 ± 0.006 | −0.010 ± 0.011 | +0.001 ± 0.007 |
| IAAI | prompt | +0.001 ± 0.001 * | −0.002 ± 0.001 * | −0.023 ± 0.011 * | +0.001 ± 0.003 | −0.000 ± 0.001 | −0.000 ± 0.001 |
| IAAI | displaced | +0.003 ± 0.003 | −0.012 ± 0.007 | −0.014 ± 0.017 | −0.011 ± 0.009 | −0.047 ± 0.034 | +0.001 ± 0.009 |
| IIAA | prompt | +0.000 ± 0.001 | −0.001 ± 0.000 | −0.017 ± 0.012 | −0.008 ± 0.005 | +0.003 ± 0.003 | −0.000 ± 0.001 |
| IIAA | displaced | +0.003 ± 0.001 * | +0.018 ± 0.008 * | +0.007 ± 0.012 | −0.001 ± 0.008 | −0.005 ± 0.012 | −0.000 ± 0.006 |

Clean head, new list minus the 38 (paired):

| scenario | window | AUC | efficiency at 10 % non-clean kept | at 1 % |
|---|---|---|---|---|
| AAAA | prompt | +0.024 ± 0.006 | +0.131 ± 0.034 | +0.054 ± 0.040 |
| AAAI | prompt | +0.027 ± 0.006 | +0.084 ± 0.025 | +0.142 ± 0.086 |
| IAAA | prompt | +0.007 ± 0.004 | +0.042 ± 0.033 | +0.020 ± 0.073 |
| AAII | prompt | +0.030 ± 0.006 | +0.128 ± 0.030 | +0.025 ± 0.055 |
| IAAI | prompt | +0.015 ± 0.005 | +0.092 ± 0.047 | +0.126 ± 0.108 |
| IIAA | prompt | +0.008 ± 0.004 | +0.082 ± 0.030 | +0.040 ± 0.052 |
| all six | displaced | +0.001 to +0.005 (beyond 2 errors in 5 of 6) | 0.000 to +0.018 | −0.017 to +0.089 |

Prompt widths in AAAA, 38 inputs → new list: d0 34.7 → 35.1 µm (+0.35 ± 0.07), z0 101.0 → 105.8 µm (+4.8 ± 3.0); tanL,
1/R and φ change by less than 0.3 %.

## Seed spread

SD over the 20 trials of the test information, per head, over all 30 dedicated models:

| window | clean | d0 | z0 | tanL | 1/R | φ |
|---|---|---|---|---|---|---|
| prompt | 0.0002-0.0004 | 0.0002-0.0009 | 0.003-0.030 | 0.002-0.005 | 0.0005-0.0015 | 0.0003-0.0010 |
| displaced | 0.0004-0.0012 | 0.003-0.009 | 0.006-0.015 | 0.003-0.008 | 0.005-0.020 | 0.003-0.018 |

- The spread is at or below the paired bootstrap errors of the headline table. The prompt d0 loss (0.010) is ten
  times the largest prompt d0 seed spread, so the starred entries are not seed effects.
- All values: `standard_retrain/tables.md`, section "Seed spread".

## Which inputs the trees use (new list, both angles; fraction of each head's total gain)

| group | AAAA prompt: clean / d0 / z0 | AAAA displaced: clean / d0 / z0 | IIAA prompt: clean / d0 / z0 |
|---|---|---|---|
| OT track and its fit errors | 0.35 / 0.48 / 0.35 | 0.14 / 0.70 / 0.47 | 0.67 / 0.57 / 0.25 |
| refit counts and flags | 0.31 / 0.11 / 0.45 | 0.45 / 0.18 / 0.22 | 0.08 / 0.03 / 0.02 |
| χ² totals (x, y, α, β) | 0.17 / 0.02 / 0.02 | 0.12 / 0.02 / 0.02 | 0.08 / 0.03 / 0.04 |
| per-surface signed χ² (x, y, α, β) | 0.12 / 0.29 / 0.14 | 0.22 / 0.07 / 0.23 | 0.08 / 0.22 / 0.41 |
| per-surface crossed, attached | 0.00 / 0.00 / 0.00 | 0.04 / 0.00 / 0.00 | 0.00 / 0.00 / 0.06 |
| running sum ln(Sv/σ²) | 0.02 / 0.02 / 0.00 | 0.01 / 0.01 / 0.02 | 0.05 / 0.04 / 0.21 |
| refitted track | 0.02 / 0.08 / 0.03 | 0.02 / 0.02 / 0.05 | 0.04 / 0.11 / 0.02 |

- **Which per-surface inputs the trees use** (AAAA): in prompt, the IL1 signed χ² in x, y and β, about 0.02 each of
  the mean gain over the six heads. Every other per-surface input is below 0.007.
- In displaced, the largest are on IL3 (x, α, β) and IL4 (y, α, β), 0.011-0.020 each.
- The crossed and attached flags are nearly unused. All per head, scenario and window: `standard_retrain/tables.md`.

## Pooled against dedicated (one model for all six scenarios, both angles, eight surface-exists flags)

Verdict per head, pooled minus dedicated, test information (paired). The full table is in `standard_retrain/tables.md`.

| scenario | prompt | displaced |
|---|---|---|
| AAAA | loses clean (−0.002 ± 0.001), d0 (−0.009 ± 0.002); matches 4 | loses clean, d0, z0 (−0.141 ± 0.039); matches 3 |
| AAAI | loses clean, d0; matches 4 | loses clean, z0, tanL; matches 3 |
| IAAA | loses d0; matches 5 | loses clean, d0, z0, tanL; matches 2 |
| AAII | loses clean, d0; matches 4 | loses clean, d0, tanL; matches 3 |
| IAAI | loses d0, tanL; matches 4 | loses clean, tanL; matches 4 |
| IIAA | loses clean, d0, 1/R; matches 3 | loses clean, d0, z0, φ; matches 2 |

It never beats the dedicated models. Its measured peak was 2.4 GB (1.06 M training rows, 7 minutes).

## Diagnosis of the material loss (one deterministic fit each; not the 20-trial recipe)

The new list plus one removed group at a time, test information on d0 / z0 (`standard_retrain/diagnosis_removed_inputs_dry.json`):

| added to the new list | AAAA prompt | AAAA displaced | IIAA prompt |
|---|---|---|---|
| nothing | 0.177 / 0.890 | 1.045 / 1.307 | 0.054 / 0.891 |
| #23 layer-hit mask | 0.177 / 0.900 | 1.038 / 1.302 | 0.054 / 0.896 |
| #29 χ² at the final helix | 0.177 / 0.880 | 1.036 / 1.302 | 0.054 / 0.899 |
| #30 shift χ² | 0.177 / 0.891 | 1.051 / 1.301 | 0.054 / 0.889 |
| **#31 log-determinant ratio** | **0.187 / 0.917** | 1.067 / 1.308 | 0.054 / 0.897 |
| #32-38 per-hit aggregates | 0.178 / 0.894 | 1.030 / 1.316 | 0.054 / 0.889 |

For comparison, with the 38 inputs (best of 20): AAAA prompt 0.188 / 0.930; IIAA prompt 0.054 / 0.907.

## Inputs, sources and checks (unchanged since 21:22)

**Inputs:**
- 66 study-tier files: canon_v5 TTbar 1, 2, 3, 5, 7-10 and H->tautau 1-3, 176,539 tracks per scenario, 175 test
  events per scenario. TTbar 4 and 6 were never read.

**Sources:**
- #1-27 and the β total: the nano track tables, through the head caches.
- Per surface: the nano refit-hit table (`chi2Inc*` × sign of `pull*`).
- The running sum of ln(Sv/σ²): the replay only, from its own covariance arithmetic. It costs 31 s per 100-event
  file, 34 CPU-minutes for all six scenarios. It closes against ln det C to 8e-10.
- A second replay run for the geometric crossings reproduced every other input exactly.

**Checks, on every track of every file:**
- The per-surface signed χ² sum to the totals within the nano's 12-bit storage step (largest 1.22e-4 relative).
- Attached equals the link table, 100 %.
- Counts, crossings and the layer-hit mask match the track table.
- The rows are aligned with the caches.
- The truth screen passes.

**Sentinel:** −1e9 where no cluster is attached. A dimension the refit did not apply takes 0, the refit's own
increment (0.005 % of attached clusters for α, 0.03 % for β in AAAA).

**Crossed flags:** tracks without an attached cluster (0.1 % in AAAA, 13.2 % in IIAA) have no crossing record in the
nano, so the main version has crossed = 0 for them. The second version uses the replay's geometric crossings (on
average 4.1 surfaces per such track in AAAA, 2.3 in IIAA). For tracks with an attached cluster the two versions are
identical.

## Choices for the physicist

1. **The d0 loss.**
   - (a) Accept it: prompt d0 width +1 % for the scenarios with IL1, against the clean-head gain above.
   - (b) Restore #31, the log-determinant ratio: +45 clocks on the critical path (INPUT_COSTS.md, a determinant
     after the refit and two logs).
   - (c) Look for a cheaper input that carries the same information, for example the refit's own d0 variance. That
     is not built and not costed.
2. **The pooled forms** (the 6 GB model on all scenarios and angle variants, and the 3x reruns) are best run after
   the list is settled, because they would be retrained on the new list anyway. They are ready to launch.
3. **Crossed flags:** no decision needed. The geometric version measures the same.

## Status of the jobs, disk and deviations

- Disk and swap at 21:57 CST: internal 22.6 GB free; swap 1.75 of 3.07 GB. The 6 GB job was not started.
- I stopped the first run at 21:21 (stop rule) and resumed at 21:38. Two kinds of record from the stopped run were
  overwritten:
  - the partial model folders, as planned;
  - its three dedicated logs, because the script wrote them with `>`. The script now appends.
- Code (worktree `ngtagger-train-twolayer`, branch twolayer-heads, local commits): 716148a, 7cb7b66, 4cd91dd, 4945552.
- Outputs: `/Volumes/WDMac/smartpixels_scratch/standard_retrain/`
  - `inputs/`, `inputs_geocross/`;
  - `models/` (33 models);
  - `report_dedicated/` (`results.json`, `tables.md`);
  - `check.json`, `diagnosis_removed_inputs_dry.json`.
- Copies of the tables, the check and the diagnosis: `standard_retrain/` beside this file.
