## Reading of the complete scan (22 points, written 2026-11-17)

Criterion used below: a point is called separated from a reference when its change exceeds 2 errors in at least two of the
three detector scenarios (b efficiency at the 10 % light-jet fake rate). The three detector scenarios share test events,
single entries scatter by 0.03–0.04 from the trial spread, and 22 points × 3 input sets × 3 detector scenarios are many
comparisons: read trends, not single entries.

- **y is the only output that matters from the 4/4/4/4 floor.** Every y point from 6 bits up is separated from 4/4/4/4 in
  all three input sets (5 bits in two of the three); no x, beta or alpha point is, in any input set.
- **The y curve saturates at about 7 bits.** With "+ track quantities": 4 bits 0.621 / 0.593 / 0.577 (AAAA / AAAI / IAAA),
  5 bits 0.677 / 0.676 / 0.620, 6 bits 0.740 / 0.737 / 0.630, 7 bits 0.765 / 0.721 / 0.653, 8 bits to unquantized
  0.759–0.772 / 0.742–0.753 / 0.651–0.683, "unquantized, no cluster limit" 0.772 / 0.779 / 0.674. From 7 bits on no point is separated
  from "unquantized, no cluster limit" (y at 5 bits is, in every input set; 6 bits only with "+ track quantities"), and the points from
  7 bits to unquantized do not differ from each other beyond the scatter. AAAI stays 0.025–0.058 below "unquantized, no cluster limit"
  at every y point of this input set (1–2.6 errors each): a consistent small deficit there, not established.
- **x, beta, alpha:** all 14 points are separated from "unquantized, no cluster limit" (they keep the 4-bit y loss, −0.08 to −0.20) and
  none from 4/4/4/4, at any bit count. With "candidates only" the x and alpha points sit +0.02 to +0.06 above 4/4/4/4
  (1–2.5 errors each, same sign in all): a small effect is possible there, at the edge of what this scan resolves; it is
  not seen with the other two input sets.
- Entries to distrust: IAAA with track-quality heads at beta float, alpha float and alpha 7 bits (below 4/4/4/4 by
  0.06–0.10 with errors 0.05–0.08, three kept trials); AAAI "+ track quantities" at x 8 bits and beta 5 bits (errors
  0.07–0.08).
- Quality: all 198 tagger trainings have at least three kept trials (38 needed the top-up); none is short. The joint
  classifier test passed for every point. In these runs 8–14 % of the tracks are in the parametrization's
  truth-plus-residual state (4/4/4/4: 14 / 14 / 10 %; 4/7/4/4: 10 / 11 / 8 %; see `quant_shift.py`).
- SmartPixels angles are placeholders: nothing here says what alpha and beta of a real sensor would be worth, and "x, alpha,
  beta do not matter" holds for y at 4 bits only — the scan from 4/7/4/4 (`tagger_1d_scan_from_4744_prompt.md`) asks the
  question at the y optimum.
