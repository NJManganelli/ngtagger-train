# Proposal: a start-radius head (third version of the displacement head)

2026-11-17, 08:30 CST. A proposal for the physicist; nothing here has been built or run. It follows the first
version (`displacement_heads.md`), the second (`displacement_heads_v2.md`, with the direct test in its section 5),
the design review (`REVIEW_displacement_head_design.md`) and the pair-finder first step
(`~/smartpixels/doc-archive/l1-flow-bphys-study/results/pair_finder_first_step.md`).

Words: *start radius* r = transverse radius at which the track's charged particle was produced. *Detector scenario*
= AAAA, AAAI, IAAA, IIII. SmartPixels angles in the present files are placeholders: no design conclusion.

## 1. What the head estimates, and how it differs from d0

- d0 and d0/sigma(d0): the closest approach to the beam line of the helix projected inward. A property of the
  helix. It says nothing about where on the helix the particle begins.
- Start radius: where along the helix the particle begins. A track pointing straight back to the beam line can
  have d0 = 0 and a start radius of 10 cm.
- The two are related (a decay daughter usually has both) and complementary (the daughter emitted along the
  parent's flight direction has a small d0 and a large start radius).

Where the information on the start radius comes from, as far as the evidence goes:

- **Beyond the first crossed surface:** from the hits. A surface crossed without a compatible own cluster, and
  compatible clusters on the surfaces after it. This is detector information d0 does not have. Measured: K0S
  efficiency at 1 random pair per event 0.63 with the head against 0.39 with d0 significance (prompt, AAAA).
- **Inside the first crossed surface:** no hit pattern can tell 1 mm from 1 cm. What the head has there is d0,
  z0, their errors, the chi2 terms and the kinematics, mapped onto the true start radius by training. Measured:
  at head level ln r is barely better than |d0|/sigma for tracks produced at 0.1-1 cm (AUC 0.878 against 0.857),
  yet the tagger gains from it (b efficiency at 10 % light-jet fake rate +0.037 +- 0.015 / +0.037 +- 0.013 /
  +0.024 +- 0.017 for AAAA / AAAI / IAAA with ln r alone). Why the tagger uses the prepared quantity better than
  the raw ones is not understood; section 5 has the test for it.

## 2. Target

The continuous start radius: t = ln(max(r, r_floor)).

- A continuous target removes the label problem at the surfaces. Barrel layer 1 spans 2.75-3.75 cm, so "inside
  or outside layer 1" was a coin flip for about 11 % of displaced labels; the true radius itself is unambiguous.
- r_floor: 0.01 cm proposed (first version: 0.1 cm). b-hadron decays sit at 0.01-2 cm; a floor of 0.1 cm merges
  the lower decade of them with primary tracks.
- No cap on forward surfaces; nothing to cap in a continuous target.
- Tracks without a matched particle (3,138 prompt, 64,411 extended in the head sample) have no start radius.
  They are left out of the training and stay with the existing "clean" head. Rates are quoted over all tracks,
  with those tracks counted as background.
- IIII gets a head too. With a continuous target it is well defined there (outer-tracker inputs and d0 only) and
  is the baseline for what SmartPixels adds.

## 3. Output: the distribution of the start radius, not one number

The first version's single regressed value had a width of 0.9-1.1 in ln r among displaced tracks, as wide as the
spread of the truth: one number hides that the answer is "between these two surfaces".

Proposed main form — one model for the cumulative distribution:

- One binary model answers "was this particle produced beyond radius R?", with R given as an input.
- It is evaluated at a list of thresholds per track: fixed radii inside the first surface (for example 0.03, 0.1,
  0.3, 1 cm) and the track's own crossing radii of the active surfaces (functions of eta and z0: barrel radii;
  (z_disc - z0)/tanL for discs).
- Read from the resulting curve: low / median / high start radius (16 / 50 / 84 % points), and the probability
  of "beyond surface k" for each crossed surface. The deterministic part (a particle between surfaces a and b
  lies between r_a(eta) and r_b(eta)) is built in through the thresholds; the dependence on pT, eta and the fit
  quality inside a gap or inside the first surface is learned.
- The curve is forced to fall monotonically with R.
- This is the design review's recommendation ("one binary model applied at every crossed surface") extended
  below the first surface, which is what the tagger result asks for.

Baseline to build first, because it is minutes of work and is known to carry the tagger gain: plain regression of
t at three quantiles (16 / 50 / 84 %) with the same inputs.

Outputs handed downstream, the same for both forms: low, median, high of ln r per track.

## 4. Inputs

- As now: the 38 inputs of the track-quality heads (13 for IIII), fitted |d0| and |d0|/sigma(d0).
- Per crossed surface, in order from the inside, given relative to the threshold (inside or outside R, distance
  to R): hit accepted or not; absolute pulls in x and y; pulls of the two angles; chi2 increment; margin to the
  runner-up cluster; price of skipping the hit; projection uncertainty. The last four are stored and unused today.
- Projection from the outer tracker alone: filled in the slim tagger tier, empty in the study tier. Used when
  training on the slim tier (step 2).
- Not stored anywhere today, needs one replay pass (step 3): the nearest cluster that was not accepted, and the
  fitted d0 and z0 before each inner hit was added. This is the "chi2 against the outermost compatible hits" tell.
- One model per detector scenario and collection; no split into two d0 windows.

## 5. What to quote

1. "Produced beyond the first crossed surface" against three separate backgrounds, at 10 % and 1 % of each:
   particles produced between 0.1 cm and the first surface; prompt particles with fitted |d0| > 0.02 cm; tracks
   without a particle.
2. Resolution and coverage of the start radius by true-radius band, including inside the first surface
   (0.01-0.1, 0.1-1, 1 cm to the first surface): width of median minus truth in ln r; how often the truth lies in
   the quoted low-high range, split by the quoted range.
3. The complementarity test: separation of start-radius bands inside narrow slices of |d0|/sigma(d0), and the
   reverse. If the head only re-expresses d0, this is flat.
4. K0S pions and per |eta| region. Errors from an event bootstrap with the training spread included.
5. Jet tagger: gain over "track quantities + track-quality heads", against the first version's ln r alone.
6. Kept for continuity: the pair finder's efficiency at 1 random pair per event, recomputed once with the new
   outputs (no further pair-finder development; paused).

## 6. Steps and cost

| step | what | needs | cost |
|---|---|---|---|
| 1 | quantile regression and the cumulative model on the study tier, stored columns, "unquantized, no cluster limit", four detector scenarios, prompt and extended; figures 1-4 | nothing new | about an hour, minutes of CPU |
| 2 | training on the slim tagger tier (start radius is on its track table; about seven times the tracks), outputs for the tagger from models that did not see the event; tagger run with low / median / high | step 1 | about 3 h in the lane |
| 3 | replay pass recording the nearest non-accepted cluster and d0, z0 before each inner hit; retrain | steps 1-2 showing a limit | one "unquantized, no cluster limit" replay pass; time not measured |
| 4 | the head at 4/7/4/4 and 4/4/4/4 (retrained per quantization scenario; a head reading per-surface pulls does not transfer) | step 2 | about 2 h per quantization scenario |

## 7. Decisions for the physicist

1. Main form: cumulative model with thresholds (proposed), or the three-quantile regression only.
2. Floor of the target: 0.01 cm (proposed) or 0.1 cm.
3. A head for IIII: yes (proposed) or no.
4. Step 3 now, or only if steps 1-2 show a limit (proposed).
