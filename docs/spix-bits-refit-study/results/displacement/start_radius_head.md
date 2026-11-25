# Start-radius head (third version of the displacement head): steps 1 and 2

2026-11-17. Specification: `PROPOSAL_start_radius_head.md` (physicist: go ahead, proposed options). Code: branch
`spixbits`, `eval_refitq/spixbits/start_radius.py`; shared definitions in `displacement.py` (thresholds, threshold-relative
inputs, read-out of the curve). Numbers: `start_radius_report_<collection>.json`, `start_radius_trials_<collection>.json`
beside this file. The earlier heads (first and second version) are untouched.

**What the head asks.** d0/σ(d0) asks for the closest approach of the projected helix to the beam line; the start radius
asks where along the helix the charged particle began. Related and complementary: figure 3 below is the test of that.

Study tier, stored columns only, "unquantized, no cluster limit", detector scenarios IIII, AAAA, AAAI, IAAA, prompt and extended
collection; the heads' sample (1,150 events; TTbar files 4 and 6 enter no fit and no number), split by event identity.
SmartPixels angles are placeholders: no design conclusion.

## What was built

- Target t = ln(max(r, 0.01 cm)). Tracks without a matched particle are left out of the training and counted as a
  background in the rates.
- **Quantile form (baseline):** one model, regression of t at the 16 / 50 / 84 % quantiles.
- **Cumulative form (main):** one binary model "produced beyond radius R?" with R among the inputs, trained on every track
  at its thresholds: 0.01 (the floor; the target has a point mass there), 0.03, 0.1, 0.3, 1 cm and the track's own crossing
  radii of the active surfaces (IIII: the nominal barrel radii 2.85, 5.95, 10.3, 14.5 cm instead). The curve over the
  thresholds is read at its 16 / 50 / 84 % points (linear in ln R between thresholds; beyond the last threshold up to
  60 cm). Monotone in R: the model is constrained to fall with ln R at fixed other inputs, and the read-out takes a running
  minimum (the other threshold-relative inputs also move with R, so the constraint alone does not guarantee it).
- Inputs, both forms: the 38 inputs of the track-quality heads (13 for IIII), fitted |d0|, |d0|/σ(d0); per crossed active
  surface from the inside (six slots): crossing radius, barrel or disc, hit accepted, absolute pulls in x, y and of the two
  angles, and the four stored quantities not read before: the hit's χ² increment (sum of its four terms), the margin to the
  runner-up cluster, the price of skipping the hit, the projection uncertainty in x and y. Cumulative form in addition,
  relative to the threshold: per surface ln(crossing radius / R), and the numbers of crossed surfaces inside R, of those
  without a hit, of accepted hits inside R and outside R. IIII has no per-surface inputs.
- One model per detector scenario and collection, no split in d0 windows. XGBoost depth 4, 150 rounds; 5 trials each (the
  best by validation loss is the model; the others give the training spread). Cumulative training: tracks produced inside
  0.01 cm thinned to a quarter with weight 4.
- Errors: bootstrap over the test events (200) ⊕ spread over the 5 trials.
- Run off the lane beside the scan (about 10 minutes, two threads); it peaked at 2.5 GB of memory, above the 1.5 GB
  guideline for work beside a lane job.

"First surface" = the first crossed active surface of the track's own trajectory (IIII: barrel layer 1's nominal radius as
a stand-in, so IIII's "beyond the first surface" is "beyond 2.85 cm").

## Results

### Prompt collection (baseline)

Test tracks 39,163 in 215 events; without a particle 577; by true start radius (AAAA): 0.01-0.1 cm 791, 0.1-1 cm 1,155, 1 cm to the first surface 580, beyond the first surface 2,269 (IAAA: beyond its first surface 1,712).

**Figure 1 — produced beyond the first crossed surface, efficiency at 10 % (1 %) of each background:**

| detector scenario | background | cumulative form | quantile form | \|d0\|/σ(d0) |
|---|---|---|---|---|
| IIII | 0.1 cm to first surface | 0.61 ± 0.01 (0.27 ± 0.04) | 0.44 ± 0.02 (0.21 ± 0.03) | 0.35 ± 0.02 (0.07 ± 0.02) |
| IIII | prompt, fitted d0 > 0.02 cm | 0.72 ± 0.01 (0.35 ± 0.02) | 0.65 ± 0.04 (0.31 ± 0.02) | 0.54 ± 0.01 (0.21 ± 0.01) |
| IIII | no particle | 0.20 ± 0.04 (0.02 ± 0.02) | 0.30 ± 0.02 (0.02 ± 0.04) | 0.03 ± 0.00 (0.00 ± 0.00) |
| AAAA | 0.1 cm to first surface | 0.80 ± 0.02 (0.35 ± 0.04) | 0.52 ± 0.02 (0.28 ± 0.06) | 0.24 ± 0.02 (0.05 ± 0.02) |
| AAAA | prompt, fitted d0 > 0.02 cm | 0.33 ± 0.02 (0.08 ± 0.02) | 0.37 ± 0.02 (0.06 ± 0.01) | 0.17 ± 0.01 (0.03 ± 0.01) |
| AAAA | no particle | 0.28 ± 0.04 (0.06 ± 0.02) | 0.31 ± 0.05 (0.05 ± 0.02) | 0.10 ± 0.01 (0.01 ± 0.00) |
| AAAI | 0.1 cm to first surface | 0.81 ± 0.02 (0.30 ± 0.04) | 0.45 ± 0.02 (0.22 ± 0.03) | 0.24 ± 0.02 (0.06 ± 0.02) |
| AAAI | prompt, fitted d0 > 0.02 cm | 0.34 ± 0.02 (0.08 ± 0.01) | 0.36 ± 0.03 (0.06 ± 0.01) | 0.18 ± 0.01 (0.03 ± 0.01) |
| AAAI | no particle | 0.28 ± 0.04 (0.07 ± 0.03) | 0.27 ± 0.04 (0.01 ± 0.02) | 0.10 ± 0.01 (0.01 ± 0.00) |
| IAAA | 0.1 cm to first surface | 0.80 ± 0.02 (0.21 ± 0.06) | 0.39 ± 0.02 (0.19 ± 0.02) | 0.24 ± 0.02 (0.04 ± 0.01) |
| IAAA | prompt, fitted d0 > 0.02 cm | 0.55 ± 0.02 (0.14 ± 0.02) | 0.47 ± 0.02 (0.11 ± 0.02) | 0.35 ± 0.02 (0.05 ± 0.01) |
| IAAA | no particle | 0.34 ± 0.04 (0.06 ± 0.03) | 0.34 ± 0.03 (0.05 ± 0.02) | 0.08 ± 0.01 (0.01 ± 0.00) |

**Figure 4 — the same at 10 % of the background "0.1 cm to the first surface", cumulative form (in brackets \|d0\|/σ):**

| detector scenario | K0S pions | \|η\| < 1.1 | 1.1–1.8 | 1.8–2.4 |
|---|---|---|---|---|
| IIII | 0.55 ± 0.03 (0.27 ± 0.03) | 0.47 ± 0.04 (0.24 ± 0.04) | 0.56 ± 0.04 (0.39 ± 0.04) | 0.69 ± 0.04 (0.49 ± 0.04) |
| AAAA | 0.80 ± 0.03 (0.21 ± 0.03) | 0.81 ± 0.03 (0.11 ± 0.03) | 0.75 ± 0.03 (0.28 ± 0.04) | 0.75 ± 0.04 (0.35 ± 0.04) |
| AAAI | 0.83 ± 0.03 (0.20 ± 0.03) | 0.84 ± 0.03 (0.15 ± 0.03) | 0.76 ± 0.04 (0.28 ± 0.04) | 0.79 ± 0.06 (0.36 ± 0.04) |
| IAAA | 0.80 ± 0.03 (0.21 ± 0.03) | 0.86 ± 0.03 (0.20 ± 0.03) | 0.66 ± 0.04 (0.32 ± 0.03) | 0.78 ± 0.04 (0.21 ± 0.03) |

**Figure 2 — resolution and coverage by true start radius** (half-width = half the 16–84 % spread of quoted median minus truth, in ln r; coverage = truth inside the quoted low–high, stated 68 %):

| detector scenario | form | 0.01–0.1 cm: half-width, coverage | 0.1–1 cm | 1 cm to the first surface | beyond the first surface |
|---|---|---|---|---|---|
| IIII | cumulative | 0.78 ± 0.03, 0.19 ± 0.01 | 0.88 ± 0.03, 0.29 ± 0.02 | 2.05 ± 0.34, 0.28 ± 0.02 | 3.44 ± 0.03, 0.52 ± 0.01 |
| IIII | quantiles | 0.78 ± 0.03, 0.22 ± 0.02 | 0.88 ± 0.03, 0.28 ± 0.02 | 1.69 ± 0.33, 0.27 ± 0.02 | 3.14 ± 0.06, 0.40 ± 0.01 |
| AAAA | cumulative | 0.87 ± 0.03, 0.29 ± 0.02 | 2.05 ± 0.04, 0.65 ± 0.02 | 2.49 ± 0.06, 0.76 ± 0.03 | 3.22 ± 0.06, 0.81 ± 0.01 |
| AAAA | quantiles | 0.87 ± 0.03, 0.28 ± 0.02 | 1.94 ± 0.04, 0.62 ± 0.02 | 2.40 ± 0.08, 0.66 ± 0.03 | 2.82 ± 0.05, 0.60 ± 0.01 |
| AAAI | cumulative | 0.84 ± 0.03, 0.29 ± 0.02 | 2.01 ± 0.04, 0.65 ± 0.02 | 2.46 ± 0.05, 0.73 ± 0.03 | 3.26 ± 0.05, 0.80 ± 0.01 |
| AAAI | quantiles | 0.85 ± 0.03, 0.28 ± 0.02 | 1.91 ± 0.04, 0.62 ± 0.02 | 2.33 ± 0.07, 0.67 ± 0.02 | 2.91 ± 0.08, 0.59 ± 0.01 |
| IAAA | cumulative | 0.83 ± 0.03, 0.19 ± 0.01 | 2.21 ± 0.05, 0.51 ± 0.02 | 2.73 ± 0.06, 0.66 ± 0.02 | 3.48 ± 0.03, 0.77 ± 0.01 |
| IAAA | quantiles | 0.84 ± 0.03, 0.18 ± 0.01 | 2.05 ± 0.04, 0.49 ± 0.02 | 2.72 ± 0.04, 0.63 ± 0.02 | 3.05 ± 0.07, 0.55 ± 0.01 |

Coverage split by the quoted median, cumulative form (truth inside low–high; truth below the median, stated 50 %):

| detector scenario | quoted median 0.01–0.02 cm | 0.02–0.1 cm | 0.1–1 cm | 1–60 cm |
|---|---|---|---|---|
| IIII | 0.01 ± 0.00; 0.91 ± 0.00 | 0.33 ± 0.05; 0.48 ± 0.05 | 0.43 ± 0.05; 0.58 ± 0.04 | 0.69 ± 0.02; 0.52 ± 0.02 |
| AAAA | 0.01 ± 0.00; 0.95 ± 0.00 | 0.54 ± 0.05; 0.37 ± 0.05 | 0.64 ± 0.02; 0.54 ± 0.02 | 0.68 ± 0.01; 0.51 ± 0.01 |
| AAAI | 0.01 ± 0.00; 0.95 ± 0.00 | 0.45 ± 0.06; 0.43 ± 0.06 | 0.62 ± 0.02; 0.51 ± 0.02 | 0.67 ± 0.01; 0.48 ± 0.01 |
| IAAA | 0.01 ± 0.00; 0.94 ± 0.00 | 0.38 ± 0.04; 0.49 ± 0.04 | 0.56 ± 0.02; 0.51 ± 0.03 | 0.67 ± 0.01; 0.49 ± 0.01 |

**Figure 3 — complementarity, produced at 0.1–1 cm against produced inside 0.01 cm** (area under the curve; 0.5 = no separation, below 0.5 = separation with the opposite sign; head = its quoted high point, cumulative form):

| detector scenario | all tracks: head | all tracks: \|d0\|/σ | head inside \|d0\|/σ < 1 | 1–2 | 2–4 | 4–8 | > 8 | reverse: \|d0\|/σ inside quoted median 0.01–0.02 cm | 0.02–0.1 | 0.1–1 | 1–60 cm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IIII | 0.69 ± 0.01 | 0.57 ± 0.01 | 0.67 ± 0.01 | 0.68 ± 0.02 | 0.69 ± 0.02 | 0.51 ± 0.03 | 0.41 ± 0.06 | 0.53 ± 0.01 | 0.44 ± 0.10 | 0.54 ± 0.05 | 0.66 ± 0.03 |
| AAAA | 0.83 ± 0.01 | 0.86 ± 0.01 | 0.59 ± 0.02 | 0.64 ± 0.03 | 0.69 ± 0.02 | 0.33 ± 0.02 | 0.15 ± 0.01 | 0.72 ± 0.02 | 0.46 ± 0.08 | 0.51 ± 0.04 | 0.56 ± 0.03 |
| AAAI | 0.83 ± 0.01 | 0.86 ± 0.01 | 0.58 ± 0.02 | 0.61 ± 0.03 | 0.70 ± 0.02 | 0.35 ± 0.03 | 0.14 ± 0.01 | 0.73 ± 0.02 | 0.47 ± 0.07 | 0.53 ± 0.03 | 0.60 ± 0.03 |
| IAAA | 0.79 ± 0.01 | 0.77 ± 0.01 | 0.64 ± 0.02 | 0.71 ± 0.02 | 0.68 ± 0.02 | 0.24 ± 0.02 | 0.20 ± 0.02 | 0.65 ± 0.01 | 0.30 ± 0.06 | 0.49 ± 0.03 | 0.48 ± 0.03 |

**Figure 3 — complementarity, produced beyond the first surface against 0.1 cm to the first surface** (area under the curve; 0.5 = no separation, below 0.5 = separation with the opposite sign; head = its quoted high point, cumulative form):

| detector scenario | all tracks: head | all tracks: \|d0\|/σ | head inside \|d0\|/σ < 1 | 1–2 | 2–4 | 4–8 | > 8 | reverse: \|d0\|/σ inside quoted median 0.01–0.02 cm | 0.02–0.1 | 0.1–1 | 1–60 cm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IIII | 0.76 ± 0.01 | 0.72 ± 0.01 | 0.50 ± 0.02 | 0.58 ± 0.02 | 0.72 ± 0.02 | 0.78 ± 0.02 | 0.81 ± 0.03 | 0.65 ± 0.01 | 0.57 ± 0.12 | 0.52 ± 0.08 | 0.42 ± 0.03 |
| AAAA | 0.91 ± 0.00 | 0.67 ± 0.01 | 0.73 ± 0.04 | 0.80 ± 0.04 | 0.87 ± 0.02 | 0.91 ± 0.01 | 0.93 ± 0.01 | 0.74 ± 0.02 | 0.48 ± 0.09 | 0.46 ± 0.05 | 0.39 ± 0.02 |
| AAAI | 0.91 ± 0.01 | 0.67 ± 0.01 | 0.70 ± 0.04 | 0.77 ± 0.04 | 0.86 ± 0.02 | 0.90 ± 0.02 | 0.93 ± 0.01 | 0.74 ± 0.02 | 0.54 ± 0.08 | 0.44 ± 0.05 | 0.40 ± 0.02 |
| IAAA | 0.90 ± 0.01 | 0.70 ± 0.01 | 0.64 ± 0.04 | 0.72 ± 0.05 | 0.92 ± 0.02 | 0.91 ± 0.01 | 0.91 ± 0.01 | 0.72 ± 0.02 | 0.61 ± 0.05 | 0.60 ± 0.06 | 0.47 ± 0.02 |

### Extended collection (beyond baseline)

Test tracks 53,891 in 215 events; without a particle 11,774; by true start radius (AAAA): 0.01-0.1 cm 840, 0.1-1 cm 1,242, 1 cm to the first surface 657, beyond the first surface 3,549 (IAAA: beyond its first surface 2,910).

**Figure 1 — produced beyond the first crossed surface, efficiency at 10 % (1 %) of each background:**

| detector scenario | background | cumulative form | quantile form | \|d0\|/σ(d0) |
|---|---|---|---|---|
| IIII | 0.1 cm to first surface | 0.69 ± 0.01 (0.33 ± 0.03) | 0.57 ± 0.01 (0.32 ± 0.03) | 0.55 ± 0.02 (0.18 ± 0.04) |
| IIII | prompt, fitted d0 > 0.02 cm | 0.79 ± 0.01 (0.39 ± 0.02) | 0.77 ± 0.03 (0.36 ± 0.02) | 0.70 ± 0.01 (0.30 ± 0.01) |
| IIII | no particle | 0.22 ± 0.03 (0.06 ± 0.01) | 0.30 ± 0.04 (0.02 ± 0.01) | 0.00 ± 0.00 (0.00 ± 0.00) |
| AAAA | 0.1 cm to first surface | 0.82 ± 0.02 (0.37 ± 0.03) | 0.56 ± 0.02 (0.38 ± 0.04) | 0.39 ± 0.02 (0.12 ± 0.02) |
| AAAA | prompt, fitted d0 > 0.02 cm | 0.41 ± 0.02 (0.11 ± 0.01) | 0.36 ± 0.03 (0.10 ± 0.01) | 0.25 ± 0.01 (0.04 ± 0.01) |
| AAAA | no particle | 0.21 ± 0.02 (0.04 ± 0.01) | 0.28 ± 0.05 (0.02 ± 0.01) | 0.01 ± 0.00 (0.00 ± 0.00) |
| AAAI | 0.1 cm to first surface | 0.81 ± 0.02 (0.36 ± 0.03) | 0.54 ± 0.01 (0.33 ± 0.03) | 0.42 ± 0.02 (0.13 ± 0.02) |
| AAAI | prompt, fitted d0 > 0.02 cm | 0.42 ± 0.02 (0.13 ± 0.01) | 0.39 ± 0.02 (0.11 ± 0.02) | 0.27 ± 0.01 (0.05 ± 0.01) |
| AAAI | no particle | 0.17 ± 0.03 (0.03 ± 0.01) | 0.24 ± 0.04 (0.02 ± 0.01) | 0.01 ± 0.00 (0.00 ± 0.00) |
| IAAA | 0.1 cm to first surface | 0.80 ± 0.01 (0.33 ± 0.04) | 0.55 ± 0.01 (0.34 ± 0.03) | 0.44 ± 0.02 (0.17 ± 0.01) |
| IAAA | prompt, fitted d0 > 0.02 cm | 0.59 ± 0.02 (0.17 ± 0.02) | 0.56 ± 0.01 (0.16 ± 0.01) | 0.41 ± 0.02 (0.11 ± 0.01) |
| IAAA | no particle | 0.21 ± 0.02 (0.06 ± 0.01) | 0.40 ± 0.07 (0.04 ± 0.01) | 0.00 ± 0.00 (0.00 ± 0.00) |

**Figure 4 — the same at 10 % of the background "0.1 cm to the first surface", cumulative form (in brackets \|d0\|/σ):**

| detector scenario | K0S pions | \|η\| < 1.1 | 1.1–1.8 | 1.8–2.4 |
|---|---|---|---|---|
| IIII | 0.65 ± 0.02 (0.50 ± 0.02) | 0.75 ± 0.02 (0.71 ± 0.02) | 0.59 ± 0.03 (0.53 ± 0.04) | 0.69 ± 0.04 (0.51 ± 0.05) |
| AAAA | 0.83 ± 0.02 (0.33 ± 0.03) | 0.89 ± 0.02 (0.49 ± 0.02) | 0.72 ± 0.04 (0.41 ± 0.04) | 0.77 ± 0.04 (0.38 ± 0.04) |
| AAAI | 0.81 ± 0.03 (0.35 ± 0.03) | 0.87 ± 0.02 (0.55 ± 0.02) | 0.71 ± 0.04 (0.42 ± 0.04) | 0.79 ± 0.04 (0.38 ± 0.04) |
| IAAA | 0.80 ± 0.03 (0.40 ± 0.03) | 0.90 ± 0.02 (0.61 ± 0.03) | 0.68 ± 0.03 (0.45 ± 0.03) | 0.78 ± 0.04 (0.25 ± 0.03) |

**Figure 2 — resolution and coverage by true start radius** (half-width = half the 16–84 % spread of quoted median minus truth, in ln r; coverage = truth inside the quoted low–high, stated 68 %):

| detector scenario | form | 0.01–0.1 cm: half-width, coverage | 0.1–1 cm | 1 cm to the first surface | beyond the first surface |
|---|---|---|---|---|---|
| IIII | cumulative | 0.78 ± 0.03, 0.19 ± 0.02 | 0.88 ± 0.03, 0.32 ± 0.02 | 2.29 ± 0.17, 0.34 ± 0.02 | 3.47 ± 0.02, 0.63 ± 0.01 |
| IIII | quantiles | 0.78 ± 0.03, 0.22 ± 0.01 | 0.88 ± 0.03, 0.32 ± 0.02 | 1.88 ± 0.19, 0.31 ± 0.02 | 3.29 ± 0.03, 0.50 ± 0.01 |
| AAAA | cumulative | 0.86 ± 0.03, 0.27 ± 0.02 | 2.08 ± 0.05, 0.66 ± 0.02 | 2.47 ± 0.05, 0.78 ± 0.02 | 3.20 ± 0.11, 0.83 ± 0.01 |
| AAAA | quantiles | 0.84 ± 0.03, 0.26 ± 0.02 | 1.90 ± 0.04, 0.63 ± 0.02 | 2.17 ± 0.16, 0.69 ± 0.02 | 2.80 ± 0.08, 0.65 ± 0.01 |
| AAAI | cumulative | 0.87 ± 0.03, 0.26 ± 0.02 | 2.05 ± 0.04, 0.67 ± 0.02 | 2.46 ± 0.04, 0.77 ± 0.02 | 3.20 ± 0.08, 0.83 ± 0.01 |
| AAAI | quantiles | 0.83 ± 0.04, 0.25 ± 0.02 | 1.88 ± 0.04, 0.64 ± 0.02 | 2.14 ± 0.13, 0.70 ± 0.03 | 2.68 ± 0.10, 0.64 ± 0.01 |
| IAAA | cumulative | 0.83 ± 0.03, 0.19 ± 0.01 | 2.33 ± 0.05, 0.52 ± 0.02 | 2.83 ± 0.05, 0.68 ± 0.02 | 3.42 ± 0.04, 0.82 ± 0.01 |
| IAAA | quantiles | 0.85 ± 0.02, 0.18 ± 0.01 | 2.04 ± 0.05, 0.50 ± 0.02 | 2.63 ± 0.05, 0.65 ± 0.01 | 2.49 ± 0.11, 0.61 ± 0.01 |

Coverage split by the quoted median, cumulative form (truth inside low–high; truth below the median, stated 50 %):

| detector scenario | quoted median 0.01–0.02 cm | 0.02–0.1 cm | 0.1–1 cm | 1–60 cm |
|---|---|---|---|---|
| IIII | 0.02 ± 0.00; 0.90 ± 0.00 | 0.33 ± 0.05; 0.51 ± 0.05 | 0.44 ± 0.04; 0.52 ± 0.03 | 0.71 ± 0.01; 0.54 ± 0.01 |
| AAAA | 0.02 ± 0.00; 0.94 ± 0.00 | 0.52 ± 0.05; 0.39 ± 0.03 | 0.60 ± 0.02; 0.55 ± 0.02 | 0.73 ± 0.01; 0.53 ± 0.01 |
| AAAI | 0.02 ± 0.00; 0.94 ± 0.00 | 0.41 ± 0.04; 0.46 ± 0.04 | 0.62 ± 0.02; 0.54 ± 0.02 | 0.71 ± 0.01; 0.52 ± 0.01 |
| IAAA | 0.02 ± 0.00; 0.93 ± 0.00 | 0.39 ± 0.05; 0.44 ± 0.06 | 0.54 ± 0.03; 0.55 ± 0.02 | 0.71 ± 0.01; 0.51 ± 0.01 |

**Figure 3 — complementarity, produced at 0.1–1 cm against produced inside 0.01 cm** (area under the curve; 0.5 = no separation, below 0.5 = separation with the opposite sign; head = its quoted high point, cumulative form):

| detector scenario | all tracks: head | all tracks: \|d0\|/σ | head inside \|d0\|/σ < 1 | 1–2 | 2–4 | 4–8 | > 8 | reverse: \|d0\|/σ inside quoted median 0.01–0.02 cm | 0.02–0.1 | 0.1–1 | 1–60 cm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IIII | 0.69 ± 0.01 | 0.57 ± 0.01 | 0.67 ± 0.01 | 0.68 ± 0.02 | 0.71 ± 0.02 | 0.47 ± 0.03 | 0.44 ± 0.05 | 0.55 ± 0.01 | 0.41 ± 0.07 | 0.54 ± 0.06 | 0.53 ± 0.04 |
| AAAA | 0.82 ± 0.01 | 0.85 ± 0.01 | 0.57 ± 0.02 | 0.61 ± 0.02 | 0.70 ± 0.02 | 0.32 ± 0.02 | 0.18 ± 0.01 | 0.71 ± 0.02 | 0.50 ± 0.06 | 0.42 ± 0.03 | 0.48 ± 0.02 |
| AAAI | 0.82 ± 0.01 | 0.85 ± 0.01 | 0.58 ± 0.02 | 0.61 ± 0.02 | 0.70 ± 0.02 | 0.32 ± 0.02 | 0.17 ± 0.01 | 0.72 ± 0.02 | 0.41 ± 0.06 | 0.45 ± 0.03 | 0.49 ± 0.03 |
| IAAA | 0.78 ± 0.01 | 0.76 ± 0.01 | 0.64 ± 0.02 | 0.72 ± 0.02 | 0.69 ± 0.02 | 0.24 ± 0.02 | 0.26 ± 0.02 | 0.66 ± 0.01 | 0.28 ± 0.07 | 0.42 ± 0.03 | 0.37 ± 0.03 |

**Figure 3 — complementarity, produced beyond the first surface against 0.1 cm to the first surface** (area under the curve; 0.5 = no separation, below 0.5 = separation with the opposite sign; head = its quoted high point, cumulative form):

| detector scenario | all tracks: head | all tracks: \|d0\|/σ | head inside \|d0\|/σ < 1 | 1–2 | 2–4 | 4–8 | > 8 | reverse: \|d0\|/σ inside quoted median 0.01–0.02 cm | 0.02–0.1 | 0.1–1 | 1–60 cm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IIII | 0.82 ± 0.01 | 0.80 ± 0.01 | 0.48 ± 0.02 | 0.55 ± 0.02 | 0.66 ± 0.02 | 0.77 ± 0.02 | 0.83 ± 0.02 | 0.68 ± 0.01 | 0.79 ± 0.11 | 0.57 ± 0.07 | 0.65 ± 0.02 |
| AAAA | 0.92 ± 0.00 | 0.75 ± 0.01 | 0.69 ± 0.04 | 0.80 ± 0.04 | 0.84 ± 0.03 | 0.91 ± 0.01 | 0.93 ± 0.01 | 0.76 ± 0.02 | 0.54 ± 0.09 | 0.54 ± 0.04 | 0.56 ± 0.02 |
| AAAI | 0.92 ± 0.00 | 0.76 ± 0.01 | 0.68 ± 0.05 | 0.72 ± 0.04 | 0.86 ± 0.02 | 0.91 ± 0.01 | 0.93 ± 0.01 | 0.77 ± 0.02 | 0.69 ± 0.06 | 0.55 ± 0.05 | 0.59 ± 0.02 |
| IAAA | 0.92 ± 0.00 | 0.78 ± 0.01 | 0.60 ± 0.04 | 0.70 ± 0.04 | 0.89 ± 0.02 | 0.91 ± 0.01 | 0.92 ± 0.01 | 0.76 ± 0.01 | 0.83 ± 0.07 | 0.68 ± 0.04 | 0.67 ± 0.01 |

## Reading

1. **Beyond the first surface (figure 1).** Against the neighbouring background — particles produced between 0.1 cm and
   the first surface — the cumulative form keeps 0.80–0.82 (AAAA, AAAI, IAAA, both collections) of the tracks produced
   beyond the first surface at 10 % of that background, where |d0|/σ keeps 0.24 (prompt collection; 0.39–0.44 extended):
   this is the hit pattern at work. IIII, without SmartPixels: 0.61 against 0.35 (prompt; extended 0.69 against 0.55).
   At 1 %: 0.21–0.37 against 0.04–0.17. The quantile form is clearly weaker here (0.39–0.56 at 10 %).
   The two harder backgrounds stay hard: prompt particles with fitted |d0| > 0.02 cm (0.33–0.59 at 10 % in the SmartPixels
   scenarios, 1.4–2 times |d0|/σ) and tracks without a particle (0.28–0.34 at 10 %; on the extended collection 0.17–0.21).
   The IIII numbers against the "prompt with |d0| > 0.02 cm" background are not comparable with the others: with
   outer-tracker tracks that background is ordinary resolution, not a mis-measured tail.
2. **Resolution (figure 2).** The quoted median is not a sharp estimate of the radius: the spread of median minus truth is
   0.8–0.9 in ln r for particles at 0.01–0.1 cm (they are quoted at the floor: coverage 0.19–0.29), about 2 in ln r (a
   factor 7) at 0.1–1 cm with coverage 0.51–0.67 for a stated 0.68, and 2.5–3.5 beyond 1 cm, where a part of the truly
   displaced tracks is quoted at the floor. The cumulative form covers better than the quantile form beyond 1 cm (0.66–0.83
   against 0.55–0.70) at the price of wider ranges. Split by the quoted median, the truth lies below the quoted median for
   about half of the tracks only where the head quotes a displaced value; see the table.
3. **Complementarity (figure 3), the key test.**
   - *0.1–1 cm against prompt:* over all tracks the head (0.78–0.83) does not beat |d0|/σ (0.76–0.86). But inside slices
     of |d0|/σ the head's curve is **not flat**: 0.57–0.72 for |d0|/σ below 4, and **0.14–0.35 above 4**, i.e. a strong
     separation with the opposite sign — among tracks with a large |d0|/σ, the ones the head places far out are the
     mis-measured prompt tracks, the ones it places at millimetres are the real decay daughters. So the head does carry
     information |d0|/σ does not, and it is information of the kind the physicist's framing names: where the track starts,
     against how far the projected helix passes. In the reverse direction |d0|/σ also keeps information inside slices of
     the quoted median (0.65–0.73 where the head quotes the floor): neither replaces the other.
   - *Beyond the first surface against 0.1 cm to the first surface:* head 0.90–0.92 against |d0|/σ 0.67–0.78 over all
     tracks, 0.60–0.93 in every |d0|/σ slice; the reverse (|d0|/σ inside slices of the quoted median) is near or below 0.5
     except where the head quotes the floor. Here the head adds most, as expected from the hits.
   - IIII: the same pattern, weaker (0.67–0.71 inside |d0|/σ slices below 4 for the first pair; 0.48–0.83 for the second):
     part of the information is in the outer-tracker fit quantities, part needs the SmartPixels hits.
4. **K0S pions and |η| (figure 4):** K0S pions as all particles (0.80–0.83 at 10 % in the SmartPixels scenarios); per |η|
   region in the table.
5. **Which form:** the cumulative form is better on figure 1 and on coverage; the two are close on figure 3. The quantile
   form's median sits at the floor for most tracks (more than half of any group of similar tracks is prompt), so its high
   point is the informative output; the same holds, less strongly, for the cumulative form.

## Not verified, and what could not be built as written

- No comparison with the first and second version on these figures of merit (their targets differ); the tagger comparison
  with the first version's ln r is step 2.
- How often the read-out's running minimum changes a curve was not measured.
- Slices of figure 3 hold 90–500 signal tracks each (27–65 in the highest |d0|/σ slice of IIII): errors as quoted.
- "Projection from the outer tracker alone" is empty in the study tier, as the proposal says: not an input here; it enters
  in step 2 (slim tier).
- IIII's thresholds beyond 1 cm are the nominal barrel radii: a choice of mine where the proposal's "the track's own
  crossing radii" has nothing to offer.
- The χ² increment is given as the sum of its four stored terms (x, y, two angles), not as four inputs.
- Figure 6 (pair finder at 1 random pair per event with the new outputs) is computed with step 2's lane job.

---

# Step 2: trained on the slim tagger tier, and in the jet tagger (2026-11-17, lane 19:34–21:16 CST, normal Docker check)

Code: `eval_refitq/tagger_sp/start_radius_slim.py`, `start_radius_step2.sh`; tagger input sets "trackstart" (cumulative
form) and "trackstartq" (quantile form). Numbers: `start_radius_slim_check.json` beside this file;
`/Volumes/WDMac/smartpixels_scratch/start_radius_slim/<detector scenario>/outputs.json`; tagger results in
`…/tagger_slimtier_prompt/implemented_now_refheads_enlarged/results_ttbar/`.

## The head on the slim tier

Prompt collection, the reference with nothing quantized and every cluster available ("implemented now" until
2026-11-17), all usable slim-tier files (1.63–1.68 million tracks per detector scenario, 1.5 % without a particle), five
folds by event identity: every track is scored by a model trained on the other four folds. Nothing is read from the study
tier and nothing is joined to it (the two tiers carry the same event numbers for different events). Inputs as step 1 plus,
per crossed surface, the accepted hit's distance from the outer-tracker-only projection in units of its uncertainty and
that uncertainty (stored on this tier only). One model per fold, trial 0 (no trial choice); tracks produced inside
0.01 cm thinned to one in eight in the cumulative training.

Out-of-fold figures (no errors computed here: 1.6 million tracks, statistical errors below 0.005; no K0S flag on this
tier), cumulative form [in brackets |d0|/σ(d0)]:

| detector scenario | beyond the first surface at 10 % (1 %) of "0.1 cm to the first surface" | at 10 % of prompt with fitted \|d0\| > 0.02 cm | at 10 % of tracks without a particle | truth inside low–high at 0.1–1 cm / beyond the first surface | area under the curve, 0.1–1 cm against prompt: head, \|d0\|/σ; inside \|d0\|/σ slices < 1, 1–2, 2–4, 4–8, > 8 | beyond the first surface against 0.1 cm to it: head, \|d0\|/σ |
|---|---|---|---|---|---|---|
| IIII | 0.60 (0.20) [0.35 (0.06)] | 0.70 [0.54] | 0.25 [0.04] | 0.29 / 0.49 | 0.69, 0.58; 0.66, 0.67, 0.69, 0.50, 0.47 | 0.74, 0.72 |
| AAAA | 0.80 (0.27) [0.22 (0.04)] | 0.33 [0.17] | 0.32 [0.09] | 0.66 / 0.79 | 0.84, 0.88; 0.53, 0.59, 0.69, 0.33, 0.12 | 0.91, 0.64 |
| AAAI | 0.81 (0.26) [0.22 (0.04)] | 0.33 [0.17] | 0.31 [0.09] | 0.66 / 0.78 | 0.84, 0.88; 0.53, 0.59, 0.70, 0.34, 0.12 | 0.91, 0.64 |
| IAAA | 0.80 (0.25) [0.21 (0.03)] | 0.53 [0.33] | 0.32 [0.08] | 0.52 / 0.75 | 0.79, 0.79; 0.62, 0.68, 0.68, 0.26, 0.18 | 0.90, 0.68 |

These reproduce step 1 on the study tier (0.80–0.81 at 10 %; the same complementarity pattern, including the opposite
sign above |d0|/σ = 4), with seven times the tracks and models that never saw the scored event.

**How often the running minimum changes a curve** (asked): raw cumulative curves that rise somewhere between two
thresholds: AAAA 18.4 %, AAAI 15.4 %, IAAA 12.1 % of tracks; by more than 0.01 in probability: 4.7 %, 4.1 %, 4.2 %; by
more than 0.1: 0.09 %, 0.12 %, 0.08 %. IIII: none (without threshold-relative per-surface inputs the model's constraint in
ln R alone makes the curve fall). So the constraint does not make the curve monotone by itself where per-surface inputs
move with R, the read-out's running minimum is needed for about one track in six, and it changes a probability
noticeably for one track in a thousand.

## In the jet tagger

Two new input sets on top of "track quantities + track-quality heads": the low / median / high ln r of the cumulative
form, and of the quantile form (−6 for a constituent without a track). All four detector scenarios, folder of run 1,
earlier trainings reused and unchanged (checked), same trial policy; every new training has at least three kept trials
(AAAA needed the top-up for both sets). Change against the set with track-quality heads only (paired bootstrap ⊕ trial
spread):

| detector scenario | inputs added | b eff. at 10 % light fake rate | b eff. at 1 % | b-against-light AUC | c eff. at 10 % | trials kept |
|---|---|---|---|---|---|---|
| AAAA | start radius, cumulative form | **+0.042 ± 0.012** | +0.099 ± 0.039 | **+0.027 ± 0.004** | +0.081 ± 0.024 | 4 of 20 |
| AAAA | start radius, quantile form | **+0.046 ± 0.014** | +0.125 ± 0.035 | **+0.027 ± 0.004** | +0.096 ± 0.037 | 4 of 20 |
| AAAA | (first version's ln r alone) | +0.037 ± 0.015 | +0.116 ± 0.054 | +0.022 ± 0.006 | +0.064 ± 0.033 | 3 of 10 |
| AAAI | start radius, cumulative form | **+0.026 ± 0.010** | +0.032 ± 0.039 | **+0.015 ± 0.004** | +0.052 ± 0.021 | 5 of 10 |
| AAAI | start radius, quantile form | **+0.031 ± 0.009** | +0.043 ± 0.040 | **+0.017 ± 0.003** | +0.042 ± 0.032 | 3 of 10 |
| AAAI | (first version's ln r alone) | +0.037 ± 0.013 | +0.085 ± 0.044 | +0.017 ± 0.005 | +0.039 ± 0.019 | 7 of 20 |
| IAAA | start radius, cumulative form | +0.037 ± 0.016 | +0.078 ± 0.033 | **+0.019 ± 0.006** | +0.029 ± 0.025 | 4 of 10 |
| IAAA | start radius, quantile form | +0.036 ± 0.017 | +0.045 ± 0.032 | **+0.018 ± 0.005** | +0.038 ± 0.021 | 4 of 10 |
| IAAA | (first version's ln r alone) | +0.024 ± 0.017 | +0.061 ± 0.036 | +0.020 ± 0.006 | +0.035 ± 0.023 | 6 of 20 |
| IIII | start radius, cumulative form | +0.022 ± 0.030 | +0.001 ± 0.019 | +0.020 ± 0.018 | +0.024 ± 0.034 | 3 of 10 |
| IIII | start radius, quantile form | +0.067 ± 0.035 | +0.015 ± 0.015 | +0.038 ± 0.020 | +0.030 ± 0.034 | 4 of 10 |

Absolute b efficiency at 10 %: AAAA 0.763 → 0.805 / 0.809; AAAI 0.776 → 0.802 / 0.807; IAAA 0.675 → 0.712 / 0.712;
IIII 0.295 → 0.316 / 0.362. Start radius against the first version's ln r alone, paired: AAAA +0.005 ± 0.011
(cumulative), +0.009 ± 0.013 (quantile); AAAI −0.011 ± 0.013, −0.006 ± 0.012; IAAA +0.013 ± 0.013, +0.012 ± 0.014; AUC
within ± 0.005 in all. SmartPixels minus IIII with the start radius among the inputs: +0.49 / +0.49 / +0.40 (cumulative),
as with the other input sets.

Reading:
- **The start-radius head gives the tagger a gain** in every SmartPixels detector scenario: +0.03 to +0.05 in b
  efficiency at 10 % (2.3–3.5 errors) and +0.015 to +0.027 in AUC (3–7 errors).
- **It equals the first version's ln r alone within errors** — not larger, as hoped, and not smaller. The first
  version's ln r came from a head trained on the study tier (1,150 events); this head is trained on the tier it is used
  on, out of fold, with a wider input list and a floor ten times lower. None of that moved the tagger further.
- **The two forms are equal in the tagger** (differences 0.00–0.01, errors 0.01–0.02). At head level the cumulative
  form is the better one for "beyond the first surface" (figure 1) and for coverage; that is the reason to keep it, not
  the tagger.
- **IIII:** +0.02 ± 0.03 (cumulative) and +0.07 ± 0.04 (quantile), i.e. nothing established without SmartPixels hits;
  the quantile entry is 1.9 errors.
- Why the tagger uses the prepared quantity better than d0 and σ(d0) is still not explained by these runs; step 1's
  complementarity test shows that the head does carry information beyond |d0|/σ(d0), which is at least consistent.
- Errors contain the trial spread of 3–5 kept trials; the detector scenarios share test events.

## Figure 6: the pair finder, recomputed once (study tier, out-of-fold cumulative form; no other pair-finder work)

Efficiency for true K0S with both pions tracked at 1 random pair per event, all 1,150 events, prompt collection:
min over the two tracks of the start-radius head's P(beyond the first surface): AAAA 0.63 (137/217), AAAI 0.64
(138/217), IAAA 0.58 (126/217) — the same as with the second version's P(class ≥ 1) (0.63 / 0.64 / 0.57) and above
|d0|/σ (0.39). At 10 per event 0.90, at 0.1 per event 0.10 (AAAA). The quoted median as the scan variable is weaker
(0.52–0.56). Extended collection: 0.12–0.13 at 1 per event (second version 0.13–0.14): unchanged, still limited by
tracks without a particle.

## Choices of mine in steps 1 and 2 (to confirm)

1. IIII has no crossed SmartPixels surface: "first surface" is barrel layer 1's nominal radius as a stand-in, and its
   thresholds beyond 1 cm are the nominal barrel radii.
2. The floor itself (0.01 cm) was added to the thresholds: the target has a point mass there.
3. The χ² increment enters as the sum of its four stored terms, not as four inputs.
4. The radius of a quantile beyond the last threshold is read up to 60 cm; ln r reaches the tagger floored at 0.01 cm.
5. Step 2 trains one model per fold without a trial choice; the outer-tracker-only projection enters as two numbers per
   surface (distance in units of its uncertainty, and the uncertainty).

## Not done

Step 3 (replay pass with the nearest non-accepted cluster and d0, z0 before each inner hit) and step 4 (per quantization
scenario) are not started.

