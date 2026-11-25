# Track-quality heads retrained per quantization scenario

2026-11-13. Task from the physicist: "retrain the heads per quantization scenario as well"; whole-sensor scenario left
out ("let's focus on the subarea quantization scenario"). Reading rules: `reviews/stats-review-03-heads-per-quantization.md`
(adopted before any table was written). Code: branch `spixbits`, `eval_refitq/spixbits/retrain_heads_q.py`,
`heads_q_eval.py`, `heads_q_tables.py`, `param_closure_q.py`. Full tables: `heads_per_quantization_scenario_tables.md`;
every number: `heads_per_quantization_scenario.json`.

Words: a *quantization scenario* is one choice of bits for the SmartPixels cluster outputs x / y / α / β (β = the
bending angle); a *detector scenario* is AAAA, AAAI or IAAA. *Head* = one of the six per-track quality models the
tagger reads: clean, and the predicted width (log σ̂) of the d0, z0, tanL, 1/R, φ residual.

## Answer in short

1. **The track-quality scores lose with fewer bits mainly because the tracks themselves get worse, and no retraining
   brings that back.** Prompt window, d0 head, effective d0 width (what the head's loss corresponds to as an rms):
   35 µm today → 36 µm with y unquantized → 38 µm at 7 bits → 42 µm at 6 → 52 µm at 5 → 69 µm at 4 bits in y (AAAA
   and AAAI; IAAA 66 → 66 → 68 → 72 → 79 → 91 µm). These are with heads retrained on each scenario.
   **The series is the same, to 0.1–0.2 µm, whether the other three outputs sit at 4 bits or are unquantized:** the
   d0 head's width is set by the y bits alone. AAAA at 4 / 5 / 6 / 7 bits in y and unquantized y: 68.55 / 51.73 /
   42.44 / 38.01 / 36.27 µm with x, α, β at 4 bits (4/4/4/4 and the up-scan in y), and 68.58 / 51.83 / 42.52 / 38.11 /
   36.19 µm with x, α, β unquantized (the down-scan in y). So "68.6 µm" is both the 4/4/4/4 allocation and "y at 4 bits,
   the rest unquantized"; the table below is the down-scan, as its heading says.
2. **Retraining on the scenario's own tracks recovers little of the loss in the d0 head: 10–22 % at 4 to 6 bits in y**
   when the other outputs are unquantized (AAAA 11–12 %, AAAI 12–16 %, IAAA 10–22 %), 4–11 % at 4/4/4/4, and up to
   about a third near full resolution where there is almost nothing to recover. At 4/4/4/4: own heads 68.6 µm, today's heads on those tracks 70.6 µm, today 35.1 µm (AAAA): 4 % recovered,
   0.67 nats per track remain.
3. **Most of what today's heads lose on a coarse scenario is a wrong overall width, which one constant per head
   repairs.** y at 2 bits (AAAA, prompt, d0 head): today's heads are 0.337 nats worse than retrained ones; a single
   added-variance constant recovers 0.333 of that, retraining proper 0.004. For the 16-bit allocations the two parts
   are of similar, small size (4/4/4/4, AAAA: 0.006 + 0.023 nats).
4. **The z0 head gains more from retraining where x is coarse** (4/4/4/4, AAAA: 136 µm own, 162 µm today's heads,
   103 µm today: 39 % recovered, half of it by the constant), but its uncertainty is ten times the d0 head's
   (± 0.06–0.07 nats in AAAA and AAAI), so single z0 points are mostly not resolved.
5. **When an angle is not sent at all (… / … / 0 / …), today's heads read a value they never saw, and what they then do
   is a lottery over training seeds** (trial-to-trial spread of the z0 head up to 1.0 nats per track in AAAA/AAAI at
   8/8/0/0). Heads for such a scenario must be retrained or at least recalibrated; a number for "today's heads on that
   scenario" has no stable meaning.
6. **Displaced window: nothing is resolved.** Only 1–4 of 64 quantization scenarios per detector scenario show a
   retraining gain beyond twice the uncertainty, as many as chance gives.
7. **Parametrization:** with the per-quantization-scenario heads the joint classifier test behaves as with the
   per-detector-scenario heads (table at the end).

## What was trained

- 64 sub-area quantization scenarios of the displaced-track ("extended collection") scan version 2 × 3 detector
  scenarios × 2 windows (prompt: |d0| ≤ 0.02 cm of the scenario's own refit; displaced), and a reference on today's
  ("unquantized, no cluster limit") tracks of the same events. Recipe of the per-detector-scenario retraining: the deployed heads'
  training code at coupling 0, six heads jointly, 20 trials (trial 0 deterministic, 1–19 with row and column
  subsampling 0.8), the single best by validation information summed over the five width heads. No trial failed.
- Inputs: the scenario's own replayed 38 head inputs; no truth column. Targets: residuals against the OT track's
  particle; clean = the OT track is genuine and no accepted hit belongs to another particle.
- **Sample, the main limitation:** canon_v5 TTbar files 5, 7, 8, 9, 10 = 500 events per detector scenario, split by
  the tagger study's event identity into 338 training, 40 validation, 122 test events (prompt window about 57,000 /
  6,500 / 20,000 tracks; displaced 33,000 / 4,000 / 11,500). That is about a quarter of the per-detector-scenario
  heads' sample, and **no H→ττ exists per quantization scenario**. Every comparison here is against the five-file
  reference trained the same way, never against the full-sample heads.
- Models: `~/smartpixels/scratch_local/spixbits/heads_retrained_per_quantization/models/<quantization
  scenario>_<detector scenario>.npz` (195 files, 36 MB; written through the conifer form and checked against the
  booster to 1.4e-5), copied to `parametrization/v2/heads/per_quantization/`.

## How it is read (statistics review 3)

For each quantization scenario, on the 122 test events:
- **a** = its own heads on its inputs; **b** = the five-file reference heads on its inputs; **b′** = b with one constant
  per head fitted on the scenario's training tracks (added variance or a scale for the width heads, whichever is better
  on validation; a logit offset for clean); **c** = the reference on today's inputs.
- a, b, b′ are compared on the scenario's own targets: G = L(b) − L(a) in nats per track = recalibration
  [L(b) − L(b′)] + retraining proper [L(b′) − L(a)].
- Against today only the absolute loss is used (log σ̂ + r² / 2σ̂², residuals capped at the larger of the two training
  caps), quoted as an effective width W = exp(L − ½) in µm. "Information" (the loss gain over each scenario's own
  constant) is **not** comparable between quantization scenarios and is not used: in the displaced window it rises as
  bits fall.
- Recovered share X = (L(b) − L(a)) / (L(b) − L(c)), always with the rest L(a) − L(c), which contains the resolution
  loss no retraining can recover.
- The head named is the one the scanned output drives: d0 for y and β, z0 for x and α.
- Uncertainty of G = √(test-event bootstrap² + trial-to-trial² + training-sample²); the last from 5 resamples of the
  training events, sized once per detector scenario and window on "unquantized, no cluster limit" and 4/4/4/4. Typical totals:
  d0 head 0.004 nats (prompt), 0.04 (displaced); z0 head 0.06 (prompt, AAAA and AAAI; 0.01–0.02 in IAAA), 0.05
  (displaced). Trends are claimed only as a slope of G against bits beyond 3 sd over 200 bootstrap replicas with the
  same event weights for every scenario; single points are descriptive.

## Prompt window, d0 head: y scans (the other outputs unquantized)

Each entry: W a / b / c in µm; G ± total (recalibration + retraining proper); recovered share X.

| y bits | AAAA | AAAI | IAAA |
|---|---|---|---|
| 2 | 104.1 / 145.9 / 35.3; +0.337 ± 0.022 (0.333 + 0.004); 24 % | 104.2 / 165.6 / 35.4; +0.463 ± 0.040 (0.456 + 0.007); 30 % | 112.5 / 146.5 / 66.8; +0.264 ± 0.016 (0.258 + 0.006); 34 % |
| 3 | 89.6 / 110.4 / 35.1; +0.209 ± 0.013 (0.197 + 0.011); 18 % | 89.7 / 118.4 / 35.2; +0.277 ± 0.018 (0.266 + 0.011); 23 % | 102.9 / 124.4 / 66.4; +0.189 ± 0.010 (0.183 + 0.006); 30 % |
| 4 | 68.6 / 75.1 / 35.1; +0.090 ± 0.007 (0.070 + 0.021); 12 % | 69.3 / 78.8 / 35.2; +0.128 ± 0.008 (0.114 + 0.014); 16 % | 91.1 / 99.4 / 66.3; +0.088 ± 0.005 (0.083 + 0.005); 22 % |
| 5 | 51.8 / 54.3 / 35.0; +0.047 ± 0.004 (0.027 + 0.020); 11 % | 52.0 / 55.0 / 35.1; +0.057 ± 0.005 (0.043 + 0.014); 13 % | 79.4 / 81.9 / 66.3; +0.031 ± 0.003 (0.028 + 0.003); 15 % |
| 6 | 42.5 / 43.6 / 35.0; +0.025 ± 0.004 (0.012 + 0.013); 11 % | 42.5 / 43.7 / 35.1; +0.026 ± 0.004 (0.018 + 0.008); 12 % | 71.8 / 72.4 / 66.3; +0.009 ± 0.002 (0.008 + 0.001); 10 % |
| 7 | 38.1 / 38.6 / 35.0; +0.012 ± 0.003 (0.003 + 0.008); 12 % | 38.1 / 38.6 / 35.1; +0.013 ± 0.003 (0.004 + 0.009); 14 % | 68.5 / 68.7 / 66.3; +0.004 ± 0.002 (0.003 + 0.001); 11 % |
| 8 | 36.8 / 37.2 / 35.0; +0.012 ± 0.004 (0.004 + 0.008); 19 % | 36.8 / 37.2 / 35.1; +0.012 ± 0.004 (0.005 + 0.007); 20 % | 66.7 / 67.0 / 66.3; +0.004 ± 0.002 (0.000 + 0.003); 34 % |
| 10 | 36.2 / 36.7 / 35.0; +0.013 ± 0.004 (0.005 + 0.009); 27 % | 36.3 / 36.8 / 35.1; +0.014 ± 0.003 (0.006 + 0.008); 30 % | 66.4 / 66.6 / 66.3; +0.002 ± 0.002 (0.000 + 0.002); 51 % |
| unquantized | 36.2 / 36.7 / 35.0; +0.013 ± 0.004 (0.005 + 0.008); 28 % | 36.3 / 36.7 / 35.1; +0.011 ± 0.004 (0.006 + 0.005); 24 % | 66.5 / 66.5 / 66.3; +0.001 ± 0.002 |

- The gain of retrained over today's heads grows as y gets coarser: slope −0.034 ± 0.001 (AAAA), −0.048 ± 0.001 (AAAI),
  −0.030 ± 0.001 (IAAA) nats per bit, all claimed. Almost all of the growth is the recalibration part.
- With the other three outputs at 4 bits (the up-scan from 4/4/4/4) the own heads' widths are the same as in the table
  within 0.2 µm (AAAA: 68.6 / 51.7 / 42.4 / 38.0 µm at 4 / 5 / 6 / 7 bits in y, 36.2–36.4 µm from 9 bits on, against
  35.0 µm today; AAAI 69.3 / 51.8 / 42.5 / 38.0; IAAA 90.9 / 79.2 / 71.6 / 68.2). What differs is today's heads on those
  tracks, so G is smaller and its slope too (−0.004 ± 0.001, −0.004 ± 0.0005, −0.003 ± 0.0004 nats per bit, claimed).

## Prompt window, z0 head: x scans

| x bits (others unquantized) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 2 | 247.5 / 431.7 / 105.9; +0.556 ± 0.074 (0.497 + 0.059); 40 % | 258.0 / 546.8 / 114.9; +0.751 ± 0.101 (0.682 + 0.069); 48 % | 387.6 / 654.4 / 191.0; +0.524 ± 0.040 (0.459 + 0.065); 43 % |
| 3 | 171.6 / 237.8 / 103.4; +0.325 ± 0.066 (0.281 + 0.044); 39 % | 180.9 / 268.0 / 113.8; +0.390 ± 0.062 (0.341 + 0.049); 46 % | 294.3 / 372.4 / 187.1; +0.235 ± 0.022 (0.173 + 0.063); 34 % |
| 4 | 133.4 / 149.9 / 103.4; +0.115 ± 0.063 (0.094 + 0.021); 31 % | 143.9 / 161.9 / 113.8; +0.119 ± 0.059 (0.120 − 0.001); 33 % | 235.6 / 256.1 / 184.7; +0.083 ± 0.014 (0.061 + 0.023); 26 % |
| 5 | 117.0 / 120.3 / 103.4; +0.028 ± 0.063 | 126.0 / 126.5 / 113.8; +0.006 ± 0.060 | 201.3 / 205.1 / 183.6; +0.019 ± 0.012 |
| 6 | 107.7 / 109.4 / 103.4; +0.014 ± 0.063 | 112.1 / 115.6 / 113.8; +0.027 ± 0.061 | 188.9 / 191.6 / 183.6; +0.014 ± 0.015 |
| 8 | 107.2 / 107.9 / 103.4; +0.005 ± 0.064 | 113.3 / 112.2 / 113.8; −0.009 ± 0.061 | 182.8 / 187.0 / 183.6; +0.023 ± 0.013 |

- Slope of G: −0.084 ± 0.004 (AAAA), −0.113 ± 0.008 (AAAI), −0.073 ± 0.002 (IAAA) nats per bit, claimed. From 5 bits in x
  upwards nothing is resolved in the z0 head.
- From the 4/4/4/4 floor upwards in x, own heads give 136 / 122 / 113 / 112 µm at 4 / 5 / 6 / 7 bits (AAAA; today 103 µm);
  the slope of G is claimed only in AAAI (−0.024 ± 0.007).

## Prompt window: the eleven 16-bit allocations

d0 head, then z0 head. Each entry: W a / b / c in µm; G ± total; recovered share.

| x/y/α/β | AAAA d0 | AAAI d0 | IAAA d0 | AAAA z0 | AAAI z0 | IAAA z0 |
|---|---|---|---|---|---|---|
| 4/4/4/4 | 68.6 / 70.6 / 35.1; +0.029 ± 0.003; 4 % | 69.3 / 71.6 / 35.2; +0.034 ± 0.004; 5 % | 90.9 / 94.7 / 66.3; +0.040 ± 0.004; 11 % | 136 / 162 / 103; +0.18 ± 0.07; 39 % | 147 / 175 / 114; +0.18 ± 0.07; 40 % | 235 / 238 / 186; +0.01 ± 0.02 |
| 5/5/3/3 | 51.8 / 53.6 / 35.0; +0.034 ± 0.004; 8 % | 52.0 / 53.4 / 35.1; +0.026 ± 0.004; 6 % | 79.3 / 80.6 / 66.3; +0.016 ± 0.002; 8 % | 123 / 135 / 104; +0.09 ± 0.07 | 131 / 140 / 114; +0.07 ± 0.07 | 209 / 204 / 184; −0.03 ± 0.02 |
| 6/6/2/2 | 42.6 / 43.4 / 35.0; +0.020 ± 0.004; 9 % | 42.6 / 43.6 / 35.1; +0.022 ± 0.003; 10 % | 71.8 / 72.1 / 66.3; +0.005 ± 0.002; 6 % | 109 / 113 / 105; +0.04 ± 0.06 | 117 / 119 / 115; +0.01 ± 0.06 | 192 / 196 / 185; +0.02 ± 0.02 |
| 5/6/2/3 | 42.6 / 43.8 / 34.9; +0.028 ± 0.004; 12 % | 42.6 / 43.4 / 35.0; +0.019 ± 0.003; 9 % | 71.8 / 72.0 / 66.3; +0.002 ± 0.002 | 121 / 125 / 105; +0.03 ± 0.07 | 122 / 130 / 114; +0.06 ± 0.06 | 206 / 208 / 184; +0.01 ± 0.01 |
| 4/6/3/3 | 42.4 / 45.6 / 35.0; +0.072 ± 0.006; 27 % | 42.5 / 44.7 / 35.1; +0.051 ± 0.004; 21 % | 71.7 / 71.8 / 66.3; +0.001 ± 0.002 | 135 / 146 / 104; +0.07 ± 0.06 | 146 / 155 / 114; +0.06 ± 0.06 | 237 / 249 / 184; +0.05 ± 0.01; 16 % |
| 4/7/2/3 | 38.4 / 40.2 / 35.0; +0.047 ± 0.005; 34 % | 38.2 / 39.6 / 35.1; +0.038 ± 0.004; 31 % | 68.2 / 68.4 / 66.3; +0.003 ± 0.002 | 137 / 145 / 105; +0.06 ± 0.06 | 143 / 159 / 115; +0.11 ± 0.06 | 239 / 255 / 184; +0.07 ± 0.01; 21 % |
| 5/7/2/2 | 38.3 / 38.7 / 35.0; +0.011 ± 0.004; 11 % | 38.1 / 38.6 / 35.1; +0.012 ± 0.003; 13 % | 68.4 / 68.3 / 66.3; −0.001 ± 0.002 | 121 / 121 / 105; 0.00 ± 0.07 | 122 / 127 / 117; +0.04 ± 0.07 | 209 / 210 / 184; 0.00 ± 0.02 |
| 6/7/0/3 | 38.3 / 38.7 / 34.9; +0.012 ± 0.004; 12 % | 38.3 / 38.7 / 35.1; +0.010 ± 0.003; 10 % | 68.2 / 68.4 / 66.3; +0.003 ± 0.002 | 110 / 109 / 103; −0.01 ± 0.06 | 116 / 120 / 116; +0.04 ± 0.06 | 194 / 196 / 184; +0.01 ± 0.01 |
| 6/6/0/4 | 42.7 / 43.7 / 35.0; +0.022 ± 0.004; 10 % | 42.7 / 43.7 / 35.1; +0.023 ± 0.004; 10 % | 71.9 / 72.2 / 66.3; +0.005 ± 0.002; 5 % | 110 / 112 / 104; +0.02 ± 0.06 | 118 / 120 / 116; +0.01 ± 0.06 | 193 / 197 / 185; +0.02 ± 0.01 |
| 7/7/0/2, 8/8/0/0 | in the tables file; the "today's heads" column is unstable there (point 5 above) | | | | | |

Reading: with retrained heads the d0 head's width follows the y bits (4 → 69 µm, 5 → 52, 6 → 43, 7 → 38 in AAAA / AAAI)
and the z0 head's the x bits (4 → 135–147 µm, 5 → 121–131, 6 → 109–118), whatever the angle bits. The angle bits
show in neither head beyond the uncertainty (α and β up- and down-scans in the tables file: no claimed slope).

## Clean head (reported, no conclusion drawn)

Information over the label's entropy on the test tracks (clean fraction beside it), own / today's heads / today's
heads with a logit offset:

| | AAAA | AAAI | IAAA |
|---|---|---|---|
| today, prompt (clean fraction 0.97) | 0.40 | 0.40 | 0.44 |
| 4/4/4/4, prompt | 0.34 / 0.28 / 0.30 (0.963) | 0.34 / 0.31 / 0.32 (0.964) | 0.39 / 0.39 / 0.39 (0.973) |
| 6/6/0/4, prompt | 0.39 / 0.36 / 0.37 (0.967) | 0.38 / 0.36 / 0.37 (0.967) | 0.45 / 0.44 / 0.44 (0.974) |
| 8/8/0/0, prompt | 0.39 / 0.35 / 0.37 (0.968) | 0.39 / 0.34 / 0.36 (0.966) | 0.44 / 0.38 / 0.39 (0.974) |
| today, displaced (clean fraction 0.13 / 0.13 / 0.23) | 0.80 | 0.78 | 0.79 |
| 4/4/4/4, displaced | 0.76 / 0.71 / 0.74 (0.139) | 0.75 / 0.73 / 0.74 (0.133) | 0.80 / 0.79 / 0.79 (0.307) |

The clean head can use "this hit's angle looks like the CNN stand-in's" as a cue for a wrong hit (clusters without
angle truth keep CNN angles and are never the particle's own hit), and the size of that cue changes with the
quantization scenario. The share of such clusters among wrong accepted hits is not stored per hit in the
displaced-track scan, so it is not given here; no conclusion is drawn from clean-head changes.

## Windows are different populations

Tracks are routed by each scenario's own |d0|, so the windows of a scenario and of today hold different tracks. Test
tracks moving from today's prompt window to the scenario's displaced one / back (of 31,547): 4/4/4/4: 541 / 409 (AAAA),
592 / 418 (AAAI), 2,126 / 669 (IAAA); y at 2 bits: 4,697 / 407, 4,795 / 426, 7,498 / 659. The comparisons with today
(column c, X, rest) per window are therefore between different populations; the tables file also gives both windows
together on the fixed set of matched test tracks (4/4/4/4, d0 head, both windows: 129 / 133 / 74 µm in AAAA).
In the displaced window the effective widths are millimetres (d0 head about 1.7–2.2 mm) and move by less than their
uncertainty, except where coarse y pushes many prompt tracks into it (y at 2 bits: 0.8–0.9 mm).

## Best of 20 against the 20-trial mean

The reviewer found on the first 21 records that choosing the best of 20 on 40 validation events has no skill
(validation–test rank correlation 0.00 prompt, 0.11 displaced): the single best stays the deployed model as the
physicist ruled, and is unbiased on the test events, but carries its trial noise. The tables' json holds G between the
20-trial means beside every G (`G_trial_means`); for the d0 head in the prompt window the two agree within 0.005 nats
in AAAA, 0.04 in AAAI and 0.02 in IAAA (4/4/4/4, AAAA: 0.029 single best, 0.030 trial means); for the z0 head they differ
by up to 0.55 nats where an angle is not sent (point 5 of the short answer), and by up to 0.08 elsewhere.

## Parametrization with the per-quantization-scenario heads

Classifier AUC, real quantization scenario against its emulation (parametrization version 2, cross-fit), on what the
tagger reads per track; tolerance in brackets; bold = beyond tolerance. Each entry: with the heads retrained on that
quantization scenario · with the heads retrained per detector scenario.

| quantization scenario, events | AAAA | AAAI | IAAA |
|---|---|---|---|
| network float, 122 test events | 0.518 (0.529) · 0.514 (0.520) | 0.521 (0.525) · 0.518 (0.522) | 0.508 (0.523) · 0.507 (0.520) |
| network float, all 500 events | **0.537** (0.536) · **0.542** (0.529) | **0.539** (0.533) · **0.535** (0.530) | 0.523 (0.531) · 0.519 (0.529) |
| 4/4/4/4, 122 test events | 0.565 (0.618) · 0.567 (0.618) | 0.557 (0.619) · 0.558 (0.618) | 0.560 (0.615) · 0.560 (0.615) |
| 4/4/4/4, all 500 events | 0.601 (0.619) · 0.600 (0.619) | 0.586 (0.619) · 0.589 (0.619) | 0.583 (0.616) · 0.587 (0.616) |
| 6/6/0/4, 122 test events | 0.547 (0.604) · 0.540 (0.603) | 0.543 (0.603) · 0.537 (0.604) | 0.532 (0.577) · 0.529 (0.578) |
| 6/6/0/4, all 500 events | 0.567 (0.605) · 0.566 (0.605) | 0.570 (0.605) · 0.566 (0.605) | 0.558 (0.582) · 0.553 (0.581) |
| 8/8/0/0, 122 test events | 0.538 (0.545) · 0.541 (0.620) | **0.544** (0.543) · 0.547 (0.621) | 0.533 (0.535) · 0.527 (0.610) |
| 8/8/0/0, all 500 events | **0.569** (0.551) · 0.568 (0.621) | **0.576** (0.549) · 0.578 (0.621) | **0.552** (0.541) · 0.551 (0.612) |

- The per-quantization-scenario heads were trained on training events of the same five files, where a head has seen
  the real scenario's version of the very track whose emulated copy it scores. The rows that count for them are the
  **test-event rows**: within tolerance everywhere except 8/8/0/0 in AAAI, by 0.001.
- The AUC itself is the same with either head set (differences ≤ 0.007). What changes at 8/8/0/0 is the tolerance:
  it is a quarter of how far the real scenario is from today, and with heads retrained on 8/8/0/0 the scenario looks
  much closer to today than with the detector-scenario heads (which read missing angles they never saw), so the
  tolerance falls from 0.62 to 0.54–0.55.
- On 122 events the classifier also has a quarter of the tracks to learn from, so its AUC is lower than on 500 for
  that reason as well (the detector-scenario heads, which never saw any of these events' quantized versions, show the
  same drop). The test-event rows are therefore a weaker test, not only a cleaner one.
- Network float on all events misses by 0.001–0.013 in AAAA and AAAI: its tolerance is the tightest (the scenario is
  close to today).
Numbers: `~/smartpixels/scratch_local/spixbits/checks/param_closure_v2_qheads_<detector scenario>.json`, copied to
`parametrization/v2/checks/`.

## What could not be done as the review asked, and why

- **Own heads' 20-trial mean in per-event form and with the common cap:** only the best trial's model was stored per
  quantization scenario (the reference keeps all 20). The own trial mean and spread are exact on the scenario's own
  problem (the stored per-trial test information is a loss difference against one constant); there are no per-event
  sums for it, and against today the best trial's value is used.
- **One bending constant for every scenario:** the models were trained with each scenario's own (range over all
  scenarios 0.011409–0.011432 GeV/cm, ± 0.1 %); the targets were not re-derived.
- **Class-C share of wrong accepted hits beside the clean head:** not stored per hit in the displaced-track scan.
- **"Bits at which retraining stops mattering" by the running-maximum rule:** not computed; slopes and bands only.
- **The pilot** (3 trials, IAAA, 4/4/4/4) looked at test numbers before the run; the recipe was not changed afterwards.
- The training-sample term of the uncertainty comes from 5 resamples on two scenarios and is applied to all.

## Limitations

- Five files, TTbar only, 122 test events; a quarter of the full heads' training sample. A tagger study with these
  heads must compare them with the five-file reference heads, never with the deployed or per-detector-scenario heads.
- The angles are placeholders (the barrel-trained network everywhere, CNN stand-in for clusters without angle truth):
  the position-bit results are the robust part; nothing was tuned to the angles.
- Not covered: the whole-sensor scenario (left out by ruling), the bending-angle-only family beyond 6/6/0/4.
