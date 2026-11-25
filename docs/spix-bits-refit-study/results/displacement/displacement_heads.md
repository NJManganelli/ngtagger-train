# Per-track displacement heads, first-line version

> Superseded for the definitions by the second version, `displacement_heads_v2.md` (2026-11-14 evening): classes by
> crossed active surfaces, no regression, no head for IIII. The numbers below stand as the first version's results.

2026-11-14. Asked by the physicist: "couldn't this be another variation of the track heads? … a 'displaced track'
classifier and even regression could be outputs … add that to the tagger as a firstline implementation (which we can
then pass into a track-pair algo just downstream)". Code: branch `spixbits`, `eval_refitq/spixbits/displacement_heads.py`;
numbers: `report_<collection>.json`, `counts_<collection>.json` beside this file; models
`~/smartpixels/scratch_local/spixbits/displacement_heads/<collection>/models/` (prompt ones also in
`parametrization/prompt_v2/heads/displacement/`). Angles are placeholders; no design conclusion is drawn.

Words: *detector scenario* = IIII (no SmartPixels layers), AAAA, AAAI, IAAA; *collection* = prompt (the baseline:
`L1TTrack` → `L1TSmartPixelsTrack`) or extended (beyond baseline, displaced-capable).

## 1. Checks before training

**(a) The target exists for every head-training track.** The transverse production radius of the track's tracking
particle, r = hypot(tp_vx, tp_vy), is stored on both track tables. Head-training sample ("unquantized, no cluster limit", canon_v5
TTbar files 1–3, 5, 7–10 and seven H→ττ files; 1,150 events; the same tracks in every detector scenario):

| | prompt collection | extended collection |
|---|---|---|
| tracks | 210,816 | 291,519 |
| with a tracking particle (all have a radius) | 207,678 | 227,108 |
| r < 2.85 cm (inside barrel layer 1); of which r < 1 cm | 195,727; 192,640 | 208,231; 204,762 |
| 2.85–5.95 cm | 2,780 | 3,220 |
| 5.95–10.3 cm | 2,772 | 3,464 |
| 10.3–14.5 cm | 1,767 | 2,522 |
| ≥ 14.5 cm | 4,632 | 9,671 |
| training / validation / test tracks with a particle (files 4 and 6 not counted) | 153,026 / 16,066 / 38,586 | 167,360 / 17,631 / 42,117 |
| pions of a true K0S → π⁺π⁻ per band | 891 / 767 / 818 / 526 / 801 | 942 / 877 / 1,048 / 766 / 1,687 |

The split is the heads' (844 / 91 / 215 events). The extended collection holds 1.6 times more tracks produced beyond
barrel layer 1 (18,877 against 11,951), mostly beyond 14.5 cm. A track without a particle (3,138 prompt, 64,411
extended) has no radius: it is left out of training and figures, stays with the existing "clean" head, and at
application gets outputs like any track.

**(b) The inputs can be evaluated on the slim tagger tier with no new column.** The 38 head inputs (13 for IIII) are
already computed from the slim tier's prompt tables for the first pass (`tagger_sp/quant_shift.py`); the
displacement heads read the same matrix.

**(c) Which inputs carry "a hit was expected but is missing or poorly matched", and what is not there.**
- In the 38 inputs: `spixLayerHitMask` (which SmartPixels layers have an accepted hit), `spixNCrossings` (layers the
  track crosses), `spixNAcceptedHits`, `spixRefitPerformed`, `spixMaxWindowMult`, `spixAnyWindowTruncated`; the χ²
  terms `spixChi2IncXTot`, `spixChi2IncYTot`, `spixChi2IncAlphaTot`, `spixChi2ITAtRefit`, `spixShiftChi2`,
  `spixLogDetRatio`; the aggregates over accepted hits (number of hits with an angle, χ² per hit in position and
  angle, mean window multiplicity, largest and second-largest angle pull, largest position pull); and from the OT
  track: stubs, missing interior stubs, its three reduced χ² and `trkMVA1`. The refit's d0 itself is withheld from
  the heads (they see it only through the prompt / displaced window).
- Not in the 38 and available from the per-hit table `L1TSmartPixelsRefitHit` (present on the slim tier too, for the
  prompt chain: 53 columns): **per layer** — crossed or not, hit accepted or not, the residual and pull in x and y,
  the angle pull, the window multiplicity; so "the innermost crossed layer has no hit", "the first accepted hit is at
  layer k", and per-layer angle agreement. A second version would add: the innermost crossed layer without an
  accepted hit, the number of crossed inner layers before the first accepted hit, the pulls of the first accepted hit,
  and the angle pull per layer. The crossing list itself (layers crossed without a hit candidate) is only partly in
  the hit table (it lists hits considered); the mask and the crossings count give the difference.
- Not added here, as instructed.

## 2. What was trained

- Same machinery and policy as the heads retrained per detector scenario: XGBoost (hist, depth 3, 100 rounds),
  one model per window (SmartPixels detector scenarios: |d0| ≤ 0.02 cm and beyond; IIII: one window), 20 trials (the
  first deterministic, the others with row and column subsampling), the best by validation loss; no trial failed.
  No truth column is an input. 28 models per collection.
- **Band classifier:** five classes by production radius — inside barrel layer 1 (< 2.85 cm), 2.85–5.95, 5.95–10.3,
  10.3–14.5, ≥ 14.5 cm — used as the four cumulative probabilities P(r ≥ 2.85), P(r ≥ 5.95), P(r ≥ 10.3),
  P(r ≥ 14.5).
- **Radius regression:** ln(max(r, 0.1 cm)), squared error (below 1 mm every track counts as prompt).
- **Two input variants** (a choice I made; say if only one is wanted): "heads inputs" = exactly the 38 (13) inputs;
  "+ d0" = those plus the track's own |d0| and |d0| / σ(d0), which the tagger already reads. The first cannot be
  compared fairly with a cut on d0, because the heads do not see d0.

## 3. Results on test tracks

Test tracks of the training files only (TTbar files 4 and 6 are read by nothing here). Signal = tracks whose particle
was produced beyond the layer named; background = tracks produced inside 1 cm (35,737 prompt, 37,911 extended test
tracks; this includes b and c daughters, which have a real d0). Each entry: efficiency at 1 % background
mis-assignment / at 0.1 % (AUC).

**Produced beyond barrel layer 2 (r ≥ 5.95 cm)** — 1,753 prompt / 2,965 extended test tracks:

| collection, detector scenario | cut on \|d0\| | cut on \|d0\| / σ | heads inputs | + d0 |
|---|---|---|---|---|
| prompt, IIII | 0.36 / 0.08 (0.884) | 0.28 / 0.06 (0.836) | 0.38 / 0.12 (0.871) | 0.46 / 0.13 (0.913) |
| prompt, AAAA | 0.39 / 0.08 (0.967) | 0.25 / 0.05 (0.940) | 0.46 / 0.11 (0.981) | **0.52 / 0.12 (0.982)** |
| prompt, AAAI | 0.39 / 0.09 (0.966) | 0.26 / 0.06 (0.941) | 0.46 / 0.13 (0.979) | 0.49 / 0.11 (0.981) |
| prompt, IAAA | 0.40 / 0.08 (0.962) | 0.28 / 0.04 (0.939) | 0.44 / 0.10 (0.975) | 0.50 / 0.13 (0.979) |
| extended, IIII | 0.39 / 0.10 (0.919) | 0.39 / 0.08 (0.897) | 0.24 / 0.06 (0.847) | 0.52 / 0.16 (0.940) |
| extended, AAAA | 0.39 / 0.10 (0.970) | 0.32 / 0.06 (0.952) | 0.41 / 0.10 (0.977) | **0.53 / 0.17 (0.982)** |
| extended, AAAI | 0.38 / 0.10 (0.970) | 0.33 / 0.06 (0.954) | 0.42 / 0.12 (0.977) | 0.51 / 0.16 (0.981) |
| extended, IAAA | 0.39 / 0.10 (0.967) | 0.34 / 0.07 (0.953) | 0.37 / 0.07 (0.972) | 0.52 / 0.15 (0.980) |

**Produced beyond barrel layer 3 (r ≥ 10.3 cm)** — 1,268 prompt / 2,349 extended:

| collection, detector scenario | cut on \|d0\| | heads inputs | + d0 |
|---|---|---|---|
| prompt, IIII | 0.45 / 0.11 (0.911) | 0.47 / 0.16 (0.914) | 0.56 / 0.19 (0.944) |
| prompt, AAAA | 0.45 / 0.11 (0.970) | 0.54 / 0.15 (0.984) | 0.57 / 0.16 (0.985) |
| prompt, AAAI | 0.46 / 0.12 (0.969) | 0.56 / 0.19 (0.985) | 0.58 / 0.17 (0.985) |
| prompt, IAAA | 0.46 / 0.10 (0.968) | 0.53 / 0.15 (0.984) | 0.55 / 0.15 (0.985) |
| extended, IIII | 0.46 / 0.12 (0.941) | 0.30 / 0.07 (0.882) | 0.61 / 0.20 (0.962) |
| extended, AAAA | 0.46 / 0.12 (0.974) | 0.47 / 0.13 (0.982) | 0.61 / 0.20 (0.985) |
| extended, AAAI | 0.46 / 0.12 (0.974) | 0.49 / 0.14 (0.982) | 0.60 / 0.19 (0.985) |
| extended, IAAA | 0.46 / 0.12 (0.973) | 0.44 / 0.09 (0.980) | 0.59 / 0.19 (0.985) |

**Pions of true K0S** (same background; 391 test pions beyond layer 2 and 242 beyond layer 3 on the prompt
collection, 625 and 440 on the extended one), "+ d0" variant against the |d0| cut, efficiency at 1 % / 0.1 %:

| collection, detector scenario | beyond layer 2: \|d0\| cut → + d0 | beyond layer 3: \|d0\| cut → + d0 |
|---|---|---|
| prompt, AAAA | 0.37 / 0.08 → 0.50 / 0.09 | 0.40 / 0.12 → 0.52 / 0.15 |
| prompt, AAAI | 0.35 / 0.08 → 0.42 / 0.09 | 0.40 / 0.13 → 0.50 / 0.17 |
| prompt, IAAA | 0.37 / 0.08 → 0.45 / 0.11 | 0.42 / 0.12 → 0.51 / 0.15 |
| prompt, IIII | 0.28 / 0.07 → 0.37 / 0.10 | 0.36 / 0.11 → 0.45 / 0.16 |
| extended, AAAA | 0.33 / 0.09 → 0.50 / 0.15 | 0.41 / 0.12 → 0.54 / 0.20 |
| extended, AAAI | 0.32 / 0.09 → 0.46 / 0.14 | 0.42 / 0.12 → 0.51 / 0.18 |
| extended, IAAA | 0.34 / 0.09 → 0.50 / 0.13 | 0.43 / 0.13 → 0.54 / 0.19 |
| extended, IIII | 0.34 / 0.09 → 0.46 / 0.14 | 0.43 / 0.13 → 0.54 / 0.20 |

With a few hundred K0S pions per entry the binomial error on an efficiency near 0.5 is 0.02–0.03, and on one near
0.1 about 0.015–0.02.

**Which band (confusion, "+ d0" variant, share of the true band's test tracks assigned to each band by the largest
probability):** tracks produced inside layer 1 are assigned there 99 % of the time. Of tracks produced at
2.85–5.95 cm, AAAA and AAAI assign 33–34 % to the right band and about 60 % to "inside layer 1"; IAAA (no barrel
layer 1) 10–13 %; IIII none. Of tracks produced at 5.95–10.3 cm: 16–36 % right in the SmartPixels detector
scenarios, none in IIII. The band 10.3–14.5 cm is almost never chosen (0–10 %). Beyond 14.5 cm: 45–51 % right on the
prompt collection, 66–67 % on the extended one, the rest assigned to "inside layer 1".

**Radius regression:** 68 % width of (predicted − true) in ln r, for tracks produced beyond 1 cm: 0.88–1.00 with the
heads' inputs and 1.01–1.12 with d0 added (IIII: 1.10–1.18 and 1.30–1.46), against a spread of the true ln r of
0.93–1.00 in that sample. For tracks beyond layer 2 it is 0.81–0.96 against a true spread of 0.51–0.52. **The
regression does not resolve the radius**: it separates "prompt" from "displaced" (93 % of the tracks sit at the
floor, where it is within 0.01–0.06) and says little more. The classifier's cumulative probabilities are the usable
output.

## 4. Reading

1. **The displacement heads beat a cut on d0, moderately.** With d0 among the inputs, at 1 % mis-assignment of
   tracks produced inside 1 cm they keep 49–53 % of tracks produced beyond barrel layer 2 in the SmartPixels detector
   scenarios, against 38–40 % for a cut on |d0|; at 0.1 % mis-assignment 11–17 % against 8–10 %. For K0S pions the
   same: 42–50 % against 32–37 %.
2. **What SmartPixels adds over the outer tracker alone (IIII)** is large in the overall separation (AUC 0.98 against
   0.91–0.94) but small at the tight working points on the extended collection (0.52 / 0.16 for IIII against
   0.51–0.53 / 0.15–0.17): there the gain comes from d0 and the outer-tracker inputs. On the prompt collection IIII is
   lower (0.46 against 0.49–0.52).
3. **Without d0 the heads' inputs alone are about as good as the d0 cut** in the SmartPixels detector scenarios
   (0.37–0.46 against 0.38–0.40 at 1 %), i.e. the hit pattern and χ² terms carry displacement information of their
   own; in IIII on the extended collection they are much worse than the d0 cut (0.24 against 0.39).
4. **Efficiencies near 50 % at 1 % are not high.** Half of the tracks produced beyond layer 2 look like tracks from
   inside 1 cm to these inputs (a displaced track pointing back to the beam line has a small d0 and, with no
   per-layer information, an unremarkable hit pattern). This is where the second version's per-layer inputs
   (section 1c) would be expected to act.
5. **Prompt against extended:** the same performance per track; the extended collection simply has more displaced
   tracks (2,965 against 1,753 test tracks beyond layer 2).

## 5. Limits and choices

- Background "inside 1 cm" includes heavy-flavour daughters with a real d0; nothing here separates "displaced like a
  K0S" from "displaced like a b daughter".
- TTbar and H→ττ, "unquantized, no cluster limit" only; no quantization scenario (out of scope).
- Band edges at the barrel layer radii for all tracks, also in the discs.
- Unmatched tracks are left out; the figures are per matched track.
- One trial policy number is not reported per head here (the validation-loss spread over the 20 trials is 0.0002–
  0.001, far below every difference in the tables).
- The tagger reads the "+ d0" variant (section 6).

## 6. In the jet tagger

A fourth set of tagger inputs: candidates + track quantities + track-quality heads + **displacement heads** (per
constituent track: P(r ≥ 2.85), P(r ≥ 5.95), P(r ≥ 10.3), P(r ≥ 14.5 cm) and the regressed ln r, from the "+ d0"
variant; −1 / −5 for a constituent without a track). "Unquantized, no cluster limit", prompt collection, slim tagger tier (8,500
common events, 1,693 test events), in the folder of run 1 of the first pass
(`…/tagger_slimtier_prompt/implemented_now_refheads_enlarged/`; lane job 2026-11-14 11:48–12:44 CST, normal Docker
check). Run 1's twelve tagger trainings were reused unchanged (their numbers in the new summary are identical); four
new tagger trainings were run with the same trial policy (10 trials, 10 more where fewer than 3 are kept; best three
averaged). Working point: 10 % light-jet fake rate of each tagger itself. The displacement heads were trained on the
study-tier files, the tagger on the slim tier: different files of different productions. (Corrected 2026-11-15: the two tiers
carry the same run / lumi / event numbers for different physics events, so the identity numbers must never be used to
compare or join them; nothing here does.)

b tagging against light jets, with heads only → with displacement heads as well:

| detector scenario | b efficiency at 10 % light fake rate | change | b-against-light AUC | change | trials kept |
|---|---|---|---|---|---|
| AAAA | 0.763 → 0.814 | **+0.050 ± 0.012** | 0.895 → 0.919 | **+0.024 ± 0.004** | 4 of 20 |
| AAAI | 0.776 → 0.808 | **+0.032 ± 0.009** | 0.904 → 0.918 | **+0.015 ± 0.003** | 4 of 20 |
| IAAA | 0.675 → 0.695 | +0.019 ± 0.018 | 0.857 → 0.871 | +0.014 ± 0.007 | 6 of 10 |
| IIII | 0.295 → 0.360 | +0.065 ± 0.042 | 0.678 → 0.706 | +0.028 ± 0.021 | **2 of 20** |

Errors: event bootstrap paired on the same test events (0.007–0.011 in efficiency, 0.002–0.004 in AUC) and trial
spread in quadrature. c tagging (efficiency at 10 % light-and-gluon fake rate): AAAA 0.342 → 0.419 (+0.077 ± 0.024),
AAAI 0.389 → 0.425 (+0.037 ± 0.016), IAAA 0.286 → 0.318 (+0.032 ± 0.020), IIII 0.165 → 0.123 (−0.041 ± 0.035).
SmartPixels minus IIII with this input set: +0.454 ± 0.037 (AAAA), +0.448 ± 0.038 (AAAI), +0.335 ± 0.038 (IAAA) in b
efficiency — as with the other input sets (+0.47 / +0.48 / +0.38), within errors.

Reading:
- **Not a null result.** Where the track-quality heads added nothing visible, the displacement heads raise the b
  efficiency in AAAA and AAAI by 0.03–0.05 (3–4 errors) and the AUC by 0.015–0.024 (4–6 errors); in IAAA the gain is
  one to two errors. Against the best set without them ("+ track quantities": 0.772 / 0.779 / 0.674) the gain is
  +0.042 / +0.029 / +0.021.
- Why this is plausible although the tagger already reads d0 and σ(d0) per constituent: a b-hadron daughter is a
  track produced millimetres to centimetres from the beam line, which is what the heads were trained to recognise
  from d0 together with the hit pattern and χ² terms; the tagger gets that combination ready-made. It is the same
  information, better prepared — not new detector information.
- **IIII is not usable as it stands:** only 2 of 20 trials passed the screen (the policy asks for three), so its
  +0.065 ± 0.042 and the SmartPixels-minus-IIII step for this input set rest on two trials.
- The τ classes are too thin to read (errors 0.04–0.08).
- One "unquantized, no cluster limit" run on TTbar; no quantization scenario; the screen dropped 15–18 of 20 trials for three of
  the four new tagger trainings, more than for the other input sets (4–7 of 10): worth watching if this input set is
  kept.

Results: `…/implemented_now_refheads_enlarged/results_ttbar/` (summary, selection, PDF; the fourth input set's steps
are "+ displacement heads"); run 1's original results are kept in `results_ttbar_first_pass/`.

