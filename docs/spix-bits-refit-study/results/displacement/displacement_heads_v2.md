# Per-track displacement heads, second version

2026-11-14 (evening, CST). Asked by the physicist: "don't regress the production displacement (which is different from
the d0, that looks for point of closest approach to the origin), instead have a multi-classifier that targets 'inside
layer k' / 'outside layer k, inside layer k+1' / 'outside layer k+1, inside layer k+2' for valid layers in a scenario
(so IIII cannot do anything in this scenario, IAAA would effectively merge layer 1 and layer 2 for the first division
of softmax probabilities). Then this translates DIRECTLY to a range, mathematically, based on eta, and some variation
of that (min+max, median) could be passed to multi-class jet taggers and other downstream algos".

Code: branch `spixbits`; the definitions are in one file, `eval_refitq/spixbits/displacement.py` (surfaces, trajectory,
classes, per-surface inputs, class probabilities → radius range), used by the head training
(`displacement_heads.py`), by the jet tagger (`tagger_sp/quant_shift.py`) and, later, by the pair algorithm.
Numbers: `report_v2_<collection>.json`, `counts_v2_<collection>.json`, `trials_v2_<collection>.json` beside this file.
Models: `~/smartpixels/scratch_local/spixbits/displacement_heads/<collection>/models_v2/`; the prompt ones, with a copy
of `displacement.py`, in `parametrization/prompt_v2/heads/displacement_v2/`. The first version (five classes by fixed
radius, and a regression) is in `displacement_heads.md`; its regression is dropped from the code, its stored class
models are kept and read here for the comparison.

"Unquantized, no cluster limit" tracks only in this document. SmartPixels angles are placeholders: no design conclusion is drawn.
Words: *detector scenario* = AAAA, AAAI, IAAA (IIII has no SmartPixels surface to divide on: **no displacement head
for IIII**); *collection* = prompt (the baseline) or extended (beyond baseline).

## 0. Why the screen dropped so many tagger trials with the first version (asked first)

**Cause found, and it is not the displacement inputs.** A trial fails the screen when more than 1 % of its validation
jets share one output vector. In every failed trial looked at, of every input set, that shared vector is the uniform
one (0.125 for each of the 8 classes): the tagger's output layer keeps its ReLU (training policy), and for those jets
all eight outputs are zero. This is the known failure mode of the study, at the same level in all input sets of run 1:

| set of tagger inputs | trials failed by the screen (four detector scenarios together) |
|---|---|
| candidates only | 32 of 50 |
| + track quantities | 31 of 50 |
| + track quantities and track-quality heads | 33 of 50 |
| + displacement heads (first version) | 53 of 70 |

64 % against 76 %: not a significant difference (Fisher exact test p = 0.09). The "16, 15, 18 of 20" I reported were
counts out of 20 set beside counts out of 10. Ruled out as causes: the fill values (−1 and −5 sit outside the value
range as the −1 of the track-quality heads does, and the inputs pass a batch normalisation), the ln r column (the
failures have the same signature without it), the screen itself (it does what it is written to do; the zero-output
jets are real). Nothing was changed in the consumer: there is nothing specific to fix. What it means for the numbers:
with about 70 % of trials failing, a tagger training keeps 3–6 of 10–20 trials, and one with fewer than three kept
after the one top-up the policy allows is not quoted.

## 1. Definitions (all in `displacement.py`)

**Surfaces** (nominal, measured on the SmartPixels cluster table): barrel layers 1–4 at r = 2.85, 5.95, 10.33,
14.49 cm, |z| ≤ 20.2 cm; discs 1–4 at |z| = 25.3, 32.3, 41.2, 52.6 cm (each disc is two planes 0.6 cm either side),
3.1 ≤ r ≤ 16.1 cm. Letter k of a detector scenario switches barrel layer k and disc k together.

**Trajectory**: a straight line in (r, z) from the beam line, z(r) = z0 + tanL·r. A surface is *crossed* when the line
meets it inside the acceptance above.

**Classes**: order the crossed active surfaces of a trajectory by the radius of the crossing, r₁ < r₂ < … The class
of a particle is the number of them inside its production radius, capped at N = the number of active letters (AAAA:
N = 4, five classes; AAAI and IAAA: N = 3, four classes). Class 0 = produced inside the first crossed active surface;
class N = beyond the N-th. The label uses the particle's own true tanL, z0 and production radius — truth is the label
only; no truth column is an input (the refit-hit table's truth-only columns are refused by name).

How the three cases asked about are treated:
- **Forward region.** The classes follow what the trajectory crosses, not the barrel radii: at |η| ≈ 2.2 a track
  crosses layer 1 and then discs 1–4 at radii (z_disc − z0)/tanL. A forward trajectory crosses up to six active
  surfaces; the cap merges everything beyond its N-th into the last class. That merging is not small among displaced
  tracks (last column of the table below): **a choice to weigh** — the class counts 5 / 4 / 4 were asked for; without
  the cap the classes would run to 7 / 6 / 5 and the forward ranges would be finer.
- **Barrel–disc transition.** Nothing special: barrel layers and discs enter the same ordered list by crossing radius.
- **A trajectory that misses the acceptance of a surface** (beyond the end of a barrel layer, inside or outside a
  disc's radii) does not cross it, so that surface divides nothing for that track. A track with m < N crossed surfaces
  has classes 0…m only; its range jumps from r_m to the end of the open class. The acceptance edges are nominal:
  between |z| = 19 and 20.2 cm about half of the crossings have a hit, beyond 20.2 cm 1 %; on the discs between
  r = 16.1 and 17 cm 14–44 %. 99.4 % of the refit's accepted hits lie on surfaces this function calls crossed.
  Whether a crossing is on active sensor is **not available** in the refit-hit table (a crossing without a hit has
  no module identifier), so a gap inside the acceptance cannot be told from a missing hit.
- The class from the track's own (refit) tanL and z0 equals the class from the true trajectory for 99.9 % of the
  tracks (97–99 % of the displaced ones).

| collection | detector scenario | classes | matched tracks per class (all head-training tracks) | test tracks per class | K0S pions per class (test) | tracks with fewer than N crossed surfaces | displaced tracks merged by the cap |
|---|---|---|---|---|---|---|---|
| prompt | AAAA | 5 | 195,738 / 2,694 / 2,192 / 1,644 / 5,410 | 36,317 / 499 / 405 / 290 / 1,075 | 172 / 134 / 120 / 67 / 204 | 6.3 % | 25 % |
| prompt | AAAI | 4 | 195,738 / 2,694 / 2,252 / 6,994 | 36,317 / 499 / 416 / 1,354 | 172 / 134 / 123 / 268 | 0.2 % | 37 % |
| prompt | IAAA | 4 | 198,797 / 2,625 / 2,260 / 3,996 | 36,875 / 465 / 470 / 776 | 322 / 134 / 104 / 137 | 23.7 % | 3 % |
| extended | AAAA | 5 | 208,245 / 3,142 / 2,899 / 2,701 / 10,121 | 38,568 / 572 / 546 / 488 / 1,943 | 178 / 158 / 156 / 127 / 342 | 7.6 % | 18 % |
| extended | AAAI | 4 | 208,245 / 3,143 / 2,971 / 12,749 | 38,568 / 572 / 559 / 2,418 | 178 / 158 / 159 / 466 | 1.3 % | 29 % |
| extended | IAAA | 4 | 211,777 / 3,522 / 3,693 / 8,116 | 39,205 / 629 / 750 / 1,533 | 353 / 178 / 182 / 248 | 22.5 % | 2 % |

("Tracks with fewer than N crossed surfaces": IAAA is 24 % because a forward trajectory that misses barrel layer 1's
neighbours crosses only discs 2–4 or layers 2–3. "Merged by the cap": of the tracks in class 1 or higher.)

**Inputs** (104): the 38 inputs of the track-quality heads; the fitted |d0| and |d0|/σ(d0); and, new, per crossed
active surface in order from the inside (six slots): the crossing radius, barrel or disc, hit accepted or not, the
residuals in local x and y (cm), the pulls in x and y, the pulls of both angles, the number of clusters in the window;
plus the number of crossed surfaces, the innermost crossed surface without a hit, the number crossed before the first
accepted hit, and the radius of the first accepted hit. From `L1TSmartPixelsRefitHit` (prompt) /
`L1TSmartPixelsExtRefitHit` (extended). **Both tables are in the slim tagger tier**, with the same columns, for both
collections (checked on the files), so the tagger can use them.

**Training**: as the first version (same sample of 1,150 events with TTbar files 4 and 6 left out, same split, XGBoost
depth 3, 100 rounds, 20 trials, best by validation loss, one model per window of the fitted |d0| at 0.02 cm); softmax
over the classes. No trial failed. A **control** was trained the same way without the per-surface inputs (same
classes, 40 inputs), to tell what the new inputs add from what the new classes change. Lane jobs 18:14–18:17 and
18:18–18:20 CST, normal Docker check.

**Range** (section 4): class k of a track is the radius interval [r_k, r_k+1) of that track's own crossings (r₀ = 0;
the open last class ends at 60 cm; 99.99 % of matched prompt tracks are produced inside 48 cm).

## 2. Displaced against prompt: first version, second version, a cut on |d0|

Test tracks of the training files (files 4 and 6 unread), the same tracks for every column. Signal: produced beyond
the k-th crossed active surface; against: produced inside 1 cm. Entries: signal efficiency at 1 % (in brackets at
0.1 %) of the inside-1-cm tracks. Differences with a bootstrap over tracks (tracks of one event treated as
independent: the errors are lower bounds).

Prompt collection (baseline):

| detector scenario | signal | n | cut on \|d0\| | first version | second version | second − first | second − (second without per-surface inputs) |
|---|---|---|---|---|---|---|---|
| AAAA | beyond crossed surface 1, all particles | 2,269 | 0.326 (0.067) | 0.481 (0.100) | 0.472 (0.119) | -0.008 ± 0.009 | -0.005 ± 0.009 |
| AAAA | beyond crossed surface 1, K0S pions | 525 | 0.303 (0.065) | 0.501 (0.084) | 0.486 (0.143) | -0.015 ± 0.017 | -0.006 ± 0.017 |
| AAAA | beyond crossed surface 2, all particles | 1,770 | 0.385 (0.081) | 0.517 (0.118) | 0.529 (0.129) | +0.012 ± 0.012 | +0.002 ± 0.011 |
| AAAA | beyond crossed surface 2, K0S pions | 391 | 0.363 (0.084) | 0.499 (0.092) | 0.517 (0.146) | +0.018 ± 0.020 | +0.005 ± 0.019 |
| AAAA | beyond crossed surface 3, all particles | 1,365 | 0.437 (0.103) | 0.544 (0.155) | 0.557 (0.152) | +0.013 ± 0.013 | -0.004 ± 0.012 |
| AAAA | beyond crossed surface 3, K0S pions | 271 | 0.413 (0.114) | 0.502 (0.144) | 0.520 (0.155) | +0.018 ± 0.030 | -0.011 ± 0.024 |
| AAAA | beyond crossed surface 4, all particles | 1,075 | 0.483 (0.123) | 0.622 (0.193) | 0.649 (0.186) | +0.027 ± 0.018 | -0.007 ± 0.014 |
| AAAA | beyond crossed surface 4, K0S pions | 204 | 0.446 (0.142) | 0.588 (0.152) | 0.603 (0.196) | +0.015 ± 0.032 | +0.015 ± 0.022 |
| AAAI | beyond crossed surface 1, all particles | 2,269 | 0.327 (0.070) | 0.476 (0.101) | 0.461 (0.116) | -0.015 ± 0.011 | +0.003 ± 0.011 |
| AAAI | beyond crossed surface 1, K0S pions | 525 | 0.282 (0.059) | 0.459 (0.086) | 0.461 (0.128) | +0.002 ± 0.018 | +0.010 ± 0.016 |
| AAAI | beyond crossed surface 2, all particles | 1,770 | 0.385 (0.085) | 0.483 (0.107) | 0.499 (0.145) | +0.016 ± 0.011 | +0.015 ± 0.011 |
| AAAI | beyond crossed surface 2, K0S pions | 391 | 0.340 (0.079) | 0.419 (0.087) | 0.445 (0.136) | +0.026 ± 0.023 | +0.033 ± 0.022 |
| AAAI | beyond crossed surface 3, all particles | 1,354 | 0.438 (0.109) | 0.554 (0.158) | 0.552 (0.174) | -0.002 ± 0.012 | -0.002 ± 0.013 |
| AAAI | beyond crossed surface 3, K0S pions | 268 | 0.388 (0.112) | 0.481 (0.153) | 0.463 (0.172) | -0.019 ± 0.024 | -0.022 ± 0.022 |
| IAAA | beyond crossed surface 1, all particles | 1,711 | 0.399 (0.081) | 0.505 (0.137) | 0.510 (0.125) | +0.005 ± 0.013 | -0.013 ± 0.012 |
| IAAA | beyond crossed surface 1, K0S pions | 375 | 0.371 (0.083) | 0.461 (0.115) | 0.499 (0.123) | +0.037 ± 0.019 | -0.019 ± 0.020 |
| IAAA | beyond crossed surface 2, all particles | 1,246 | 0.455 (0.105) | 0.561 (0.156) | 0.577 (0.171) | +0.016 ± 0.016 | -0.024 ± 0.013 |
| IAAA | beyond crossed surface 2, K0S pions | 241 | 0.415 (0.124) | 0.531 (0.166) | 0.568 (0.162) | +0.037 ± 0.028 | -0.021 ± 0.026 |
| IAAA | beyond crossed surface 3, all particles | 776 | 0.488 (0.099) | 0.668 (0.218) | 0.754 (0.240) | +0.086 ± 0.017 | +0.005 ± 0.016 |
| IAAA | beyond crossed surface 3, K0S pions | 137 | 0.409 (0.102) | 0.591 (0.212) | 0.723 (0.226) | +0.131 ± 0.042 | +0.036 ± 0.039 |

Extended collection (beyond baseline):

| detector scenario | signal | n | cut on \|d0\| | first version | second version | second − first | second − (second without per-surface inputs) |
|---|---|---|---|---|---|---|---|
| AAAA | beyond crossed surface 1, all particles | 3,549 | 0.334 (0.080) | 0.474 (0.143) | 0.494 (0.132) | +0.021 ± 0.009 | +0.013 ± 0.008 |
| AAAA | beyond crossed surface 1, K0S pions | 783 | 0.272 (0.070) | 0.479 (0.137) | 0.511 (0.123) | +0.032 ± 0.013 | +0.027 ± 0.014 |
| AAAA | beyond crossed surface 2, all particles | 2,977 | 0.384 (0.095) | 0.529 (0.166) | 0.534 (0.154) | +0.005 ± 0.008 | +0.003 ± 0.008 |
| AAAA | beyond crossed surface 2, K0S pions | 625 | 0.325 (0.086) | 0.501 (0.154) | 0.517 (0.146) | +0.016 ± 0.013 | +0.014 ± 0.013 |
| AAAA | beyond crossed surface 3, all particles | 2,431 | 0.441 (0.112) | 0.587 (0.194) | 0.576 (0.188) | -0.011 ± 0.011 | -0.003 ± 0.011 |
| AAAA | beyond crossed surface 3, K0S pions | 469 | 0.388 (0.115) | 0.525 (0.188) | 0.533 (0.181) | +0.009 ± 0.018 | +0.019 ± 0.016 |
| AAAA | beyond crossed surface 4, all particles | 1,943 | 0.480 (0.125) | 0.639 (0.213) | 0.635 (0.213) | -0.005 ± 0.011 | -0.001 ± 0.010 |
| AAAA | beyond crossed surface 4, K0S pions | 342 | 0.444 (0.140) | 0.588 (0.219) | 0.599 (0.216) | +0.012 ± 0.022 | +0.009 ± 0.019 |
| AAAI | beyond crossed surface 1, all particles | 3,549 | 0.333 (0.080) | 0.460 (0.143) | 0.468 (0.134) | +0.008 ± 0.008 | +0.016 ± 0.008 |
| AAAI | beyond crossed surface 1, K0S pions | 783 | 0.267 (0.070) | 0.425 (0.115) | 0.455 (0.120) | +0.029 ± 0.012 | +0.023 ± 0.011 |
| AAAI | beyond crossed surface 2, all particles | 2,977 | 0.383 (0.095) | 0.511 (0.161) | 0.527 (0.158) | +0.016 ± 0.008 | +0.014 ± 0.007 |
| AAAI | beyond crossed surface 2, K0S pions | 625 | 0.320 (0.086) | 0.458 (0.136) | 0.493 (0.146) | +0.035 ± 0.013 | +0.032 ± 0.013 |
| AAAI | beyond crossed surface 3, all particles | 2,418 | 0.441 (0.112) | 0.578 (0.180) | 0.576 (0.184) | -0.002 ± 0.009 | -0.016 ± 0.009 |
| AAAI | beyond crossed surface 3, K0S pions | 466 | 0.391 (0.116) | 0.494 (0.174) | 0.504 (0.193) | +0.011 ± 0.016 | +0.002 ± 0.015 |
| IAAA | beyond crossed surface 1, all particles | 2,912 | 0.393 (0.099) | 0.528 (0.153) | 0.531 (0.136) | +0.002 ± 0.009 | +0.010 ± 0.010 |
| IAAA | beyond crossed surface 1, K0S pions | 608 | 0.345 (0.092) | 0.508 (0.138) | 0.508 (0.125) | +0.000 ± 0.015 | +0.013 ± 0.015 |
| IAAA | beyond crossed surface 2, all particles | 2,283 | 0.454 (0.117) | 0.601 (0.193) | 0.585 (0.158) | -0.016 ± 0.012 | +0.001 ± 0.012 |
| IAAA | beyond crossed surface 2, K0S pions | 430 | 0.419 (0.126) | 0.558 (0.188) | 0.553 (0.158) | -0.005 ± 0.017 | +0.002 ± 0.018 |
| IAAA | beyond crossed surface 3, all particles | 1,533 | 0.494 (0.149) | 0.669 (0.256) | 0.718 (0.228) | +0.048 ± 0.012 | +0.034 ± 0.013 |
| IAAA | beyond crossed surface 3, K0S pions | 248 | 0.460 (0.165) | 0.645 (0.270) | 0.730 (0.270) | +0.085 ± 0.025 | +0.085 ± 0.025 |

(The same comparison with the first version's own signal definition, "beyond barrel layer k by fixed radius", is in
the json; there the two agree within errors except for the outermost layer, where the first version is ahead by
0.03–0.09: each is best on the target it was trained for.)

Reading:
- **Against a cut on |d0|** both versions keep the gain reported for the first: 0.45–0.75 against 0.28–0.49 at 1 %.
- **Second against first: no visible change** in telling displaced from prompt. 18 of the 20 prompt-collection
  differences are within 2 of their (lower-bound) errors; the two exceptions are IAAA "beyond the third crossed
  surface" (+0.086 ± 0.017, K0S pions +0.131 ± 0.042), where the first version's nearest class boundary (the fixed
  radius 14.5 cm) is not the third crossed surface of a forward IAAA track. On the extended collection the same picture, with
  small positive shifts (+0.01 to +0.035) for the first two surfaces in AAAA and AAAI.
- **The per-surface inputs add nothing visible to this separation on the prompt collection** (last column: all
  within 2 errors, both signs), at "unquantized, no cluster limit": a null result for that question, reported as such. On the
  extended collection the last column is positive more often than not (+0.01 to +0.03, about 2 lower-bound errors;
  IAAA's third surface +0.034 ± 0.013, K0S pions +0.085 ± 0.025): a hint, not more.

## 3. Where the track was produced: what the per-surface inputs do add

The second question a class model answers is *which* gap, given that the track is displaced.

| collection | detector scenario | tracks | n | log loss with per-surface inputs | without | most probable class is the true one (given displaced): with | without |
|---|---|---|---|---|---|---|---|
| prompt | AAAA | true class >= 1 | 2,269 | 1.401 ± 0.024 | 1.496 ± 0.023 | 81.3 % | 77.0 % |
| prompt | AAAA | K0S pions, true class >= 1 | 525 | 1.233 ± 0.046 | 1.361 ± 0.041 | 84.8 % | 78.9 % |
| prompt | AAAI | true class >= 1 | 2,269 | 1.313 ± 0.025 | 1.382 ± 0.025 | 84.4 % | 82.3 % |
| prompt | AAAI | K0S pions, true class >= 1 | 525 | 1.170 ± 0.045 | 1.283 ± 0.044 | 87.2 % | 82.9 % |
| prompt | IAAA | true class >= 1 | 1,711 | 1.497 ± 0.031 | 1.613 ± 0.031 | 79.5 % | 76.4 % |
| prompt | IAAA | K0S pions, true class >= 1 | 375 | 1.445 ± 0.053 | 1.616 ± 0.054 | 79.5 % | 75.2 % |
| extended | AAAA | true class >= 1 | 3,549 | 1.208 ± 0.020 | 1.304 ± 0.019 | 82.5 % | 78.2 % |
| extended | AAAA | K0S pions, true class >= 1 | 783 | 1.101 ± 0.037 | 1.230 ± 0.035 | 85.1 % | 79.2 % |
| extended | AAAI | true class >= 1 | 3,549 | 1.092 ± 0.019 | 1.144 ± 0.020 | 86.4 % | 84.6 % |
| extended | AAAI | K0S pions, true class >= 1 | 783 | 1.021 ± 0.033 | 1.116 ± 0.033 | 88.0 % | 83.8 % |
| extended | IAAA | true class >= 1 | 2,912 | 1.222 ± 0.022 | 1.347 ± 0.021 | 83.8 % | 77.3 % |
| extended | IAAA | K0S pions, true class >= 1 | 608 | 1.217 ± 0.045 | 1.364 ± 0.042 | 82.1 % | 75.5 % |

Reading: on tracks produced beyond the first crossed surface the log loss falls by 0.05–0.17 (2–5 of its track-level
errors, every detector scenario, both collections), and the most probable class among the displaced ones is the true
one for 80–86 % of the tracks against 76–85 % without the per-surface inputs (K0S pions: 80–88 % against 75–84 %).
So: **the hit pattern along the track does not help to see *that* a track is displaced (d0 and the fit quality already
say that), it helps to say *where* it starts** — which is what the pair algorithm and a radius range need.

## 4. From class probabilities to a production-radius range

One function (`displacement.radius_range`), deterministic given the track's tanL and z0, the detector scenario and
the class probabilities:
1. the track's crossing radii give the class edges 0, r₁, …, r_N, 60 cm (barrel layers: their radii; discs:
   (z_disc − z0)/tanL);
2. the class probabilities are a distribution over these intervals; its 16 %, 50 % and 84 % points are quoted as
   **low, median, high**;
3. convention inside a class (proposed; to be confirmed): the radius is not taken flat between the edges but
   distributed as the true radii of the *training* tracks of that class and window are, in units of the fractional
   position between the edges (a table of 101 quantiles per class shipped with the models; a class with fewer than 50
   training tracks is taken flat). Reason: inside the first surface almost every track is produced within 100 µm of
   the beam line, and a flat convention would put the low point of a prompt track at half a centimetre.

Calibration on the test tracks — does the true radius fall below each quoted point as often as stated:

| collection | detector scenario | tracks | n | below low (stated 16 %) | below median (50 %) | below high (84 %) | inside low–high (68 %) |
|---|---|---|---|---|---|---|---|
| prompt | AAAA | all | 38,586 | 16.0 % | 50.5 % | 85.0 % | 68.9 % |
| prompt | AAAA | fitted d0 <= 0.02 cm | 33,279 | 16.0 % | 51.2 % | 85.3 % | 69.3 % |
| prompt | AAAA | fitted d0 > 0.02 cm | 5,307 | 16.3 % | 46.0 % | 83.2 % | 66.9 % |
| prompt | AAAA | true radius >= 1 cm | 2,849 | 0.1 % | 7.9 % | 60.5 % | 60.4 % |
| prompt | AAAA | median >= 1 cm | 2,479 | 18.7 % | 42.2 % | 82.4 % | 63.7 % |
| prompt | AAAA | K0S pions | 697 | 0.0 % | 10.5 % | 65.0 % | 65.0 % |
| prompt | AAAI | all | 38,586 | 16.1 % | 50.4 % | 84.9 % | 68.8 % |
| prompt | AAAI | fitted d0 <= 0.02 cm | 33,177 | 16.0 % | 51.1 % | 85.2 % | 69.3 % |
| prompt | AAAI | fitted d0 > 0.02 cm | 5,409 | 16.7 % | 46.2 % | 82.8 % | 66.1 % |
| prompt | AAAI | true radius >= 1 cm | 2,849 | 0.1 % | 6.4 % | 58.9 % | 58.9 % |
| prompt | AAAI | median >= 1 cm | 2,507 | 17.8 % | 42.4 % | 80.5 % | 62.7 % |
| prompt | AAAI | K0S pions | 697 | 0.0 % | 7.5 % | 63.7 % | 63.7 % |
| prompt | IAAA | all | 38,586 | 15.9 % | 50.6 % | 85.0 % | 69.1 % |
| prompt | IAAA | fitted d0 <= 0.02 cm | 31,555 | 15.9 % | 51.0 % | 85.1 % | 69.2 % |
| prompt | IAAA | fitted d0 > 0.02 cm | 7,031 | 15.7 % | 49.0 % | 84.2 % | 68.5 % |
| prompt | IAAA | true radius >= 1 cm | 2,849 | 0.1 % | 6.6 % | 52.7 % | 52.7 % |
| prompt | IAAA | median >= 1 cm | 1,854 | 16.3 % | 44.1 % | 82.3 % | 66.0 % |
| prompt | IAAA | K0S pions | 697 | 0.1 % | 7.7 % | 53.4 % | 53.2 % |
| extended | AAAA | all | 42,117 | 16.0 % | 50.1 % | 85.0 % | 69.0 % |
| extended | AAAA | fitted d0 <= 0.02 cm | 34,744 | 16.0 % | 51.1 % | 85.2 % | 69.2 % |
| extended | AAAA | fitted d0 > 0.02 cm | 7,373 | 16.0 % | 45.2 % | 84.3 % | 68.3 % |
| extended | AAAA | true radius >= 1 cm | 4,206 | 0.4 % | 11.9 % | 66.5 % | 66.1 % |
| extended | AAAA | median >= 1 cm | 3,885 | 17.2 % | 41.5 % | 84.6 % | 67.4 % |
| extended | AAAA | K0S pions | 961 | 0.1 % | 15.0 % | 70.0 % | 69.9 % |
| extended | AAAI | all | 42,117 | 16.0 % | 50.1 % | 85.0 % | 69.0 % |
| extended | AAAI | fitted d0 <= 0.02 cm | 34,606 | 16.0 % | 51.0 % | 85.2 % | 69.2 % |
| extended | AAAI | fitted d0 > 0.02 cm | 7,511 | 16.4 % | 45.6 % | 84.4 % | 68.0 % |
| extended | AAAI | true radius >= 1 cm | 4,206 | 0.3 % | 11.0 % | 66.1 % | 65.8 % |
| extended | AAAI | median >= 1 cm | 3,884 | 16.9 % | 41.1 % | 83.4 % | 66.6 % |
| extended | AAAI | K0S pions | 961 | 0.1 % | 14.0 % | 70.1 % | 70.0 % |
| extended | IAAA | all | 42,117 | 15.9 % | 50.2 % | 85.2 % | 69.3 % |
| extended | IAAA | fitted d0 <= 0.02 cm | 32,963 | 16.0 % | 50.9 % | 85.2 % | 69.2 % |
| extended | IAAA | fitted d0 > 0.02 cm | 9,154 | 15.8 % | 47.5 % | 85.4 % | 69.6 % |
| extended | IAAA | true radius >= 1 cm | 4,206 | 0.4 % | 9.9 % | 61.9 % | 61.5 % |
| extended | IAAA | median >= 1 cm | 3,261 | 16.1 % | 41.6 % | 85.7 % | 69.6 % |
| extended | IAAA | K0S pions | 961 | 0.3 % | 12.0 % | 62.0 % | 61.7 % |

Reading:
- **Over all tracks the range holds what it states**: 16.0 / 50.1–50.6 / 85.0–85.2 % below low / median / high, and
  68.8–69.3 % inside low–high, in every detector scenario and both collections; within each |d0| window to 5 points
  (the median of the |d0| > 0.02 cm window has 45–49 % of the true radii below it).
- **Among the tracks the head calls displaced** (quoted median ≥ 1 cm) the median is a little high: the true radius
  is below it for 41–44 % instead of 50 %, and inside low–high for 63–70 %.
- The lines selected on truth (true radius ≥ 1 cm, K0S pions) are **not** expected to give the stated fractions (a
  selection on the answer); they show how the range behaves for displaced particles: the true radius is above the
  quoted low point for 99.6–100 % and above the quoted high point for 30–47 % — the head under-states the radius of
  a good part of the truly displaced tracks, as the efficiencies of section 2 already say.
- Class probabilities are themselves calibrated to a few points (mean probability → observed fraction, P(class ≥ 1)):

- prompt AAAA: 0.001 → 0.001 (31,756); 0.018 → 0.019 (843); 0.056 → 0.045 (1,079); 0.202 → 0.173 (1,532); 0.442 → 0.443 (2,034); 0.718 → 0.747 (1,324)
- prompt AAAI: 0.001 → 0.001 (31,507); 0.018 → 0.014 (930); 0.056 → 0.053 (1,145); 0.202 → 0.161 (1,554); 0.447 → 0.443 (2,222); 0.706 → 0.754 (1,225)
- prompt IAAA: 0.001 → 0.001 (32,278); 0.017 → 0.016 (1,254); 0.060 → 0.049 (1,134); 0.191 → 0.165 (1,503); 0.441 → 0.464 (1,603); 0.715 → 0.747 (802)
- extended AAAA: 0.001 → 0.001 (33,151); 0.017 → 0.017 (879); 0.057 → 0.050 (1,132); 0.205 → 0.176 (1,921); 0.441 → 0.442 (2,430); 0.740 → 0.764 (2,386); 0.933 → 0.959 (218)
- extended AAAI: 0.001 → 0.001 (32,939); 0.017 → 0.019 (970); 0.056 → 0.050 (1,109); 0.206 → 0.166 (1,950); 0.442 → 0.442 (2,674); 0.734 → 0.764 (2,231); 0.933 → 0.951 (244)
- extended IAAA: 0.001 → 0.001 (33,664); 0.017 → 0.016 (1,293); 0.061 → 0.054 (1,215); 0.191 → 0.176 (1,934); 0.441 → 0.442 (2,061); 0.733 → 0.768 (1,720); 0.935 → 0.943 (230)

What the tagger and the pair algorithm get per track: ln of low, median, high (floored at 0.01 cm = 100 µm) and/or
the probabilities P(class ≥ k). Note for the tagger: for a track the head calls prompt, all three points sit at the
floor; the range quantities separate tracks only once P(class ≥ 1) passes 16 % (high), 50 % (median) or 84 % (low).
The probabilities carry the finer information.

## 5. In the jet tagger

"Unquantized, no cluster limit", prompt collection, slim tagger tier (8,500 common events, 1,693 test events), in the folder of
run 1 of the first pass (`…/tagger_slimtier_prompt/implemented_now_refheads_enlarged/`); run 1's trainings reused
unchanged (their numbers in the new summary are identical). Two new sets of tagger inputs, for AAAA, AAAI, IAAA only
(**none for IIII**: no displacement head there):

- **+ radius range**: track quantities, track-quality heads, and per constituent track ln of the low, median and high
  point of the production-radius range (floor 0.01 cm; −6 for a constituent without a track);
- **+ radius range and class probabilities**: the same plus P(class ≥ 1) … P(class ≥ 4) (the fourth is 0 in AAAI and
  IAAA; −1 without a track).

Same trial policy (10 trials, 10 more where fewer than 3 are kept, best three averaged). **Every one of the six new
tagger trainings ends with at least three kept trials** (4, 5, 4 and 4, 5, 3; AAAI needed the top-up for both).
Working points: 10 % and 1 % light-jet fake rate of each tagger's own test jets. Lane job 18:21–19:39 CST, normal
Docker check; its last step (the PDF) stopped on a table page that assumed an IIII counterpart for every input set;
fixed in `analyze.py` and the analysis alone rerun outside the lane (104 s; the summary came out identical).

Change against the input set with track-quality heads only (errors: bootstrap paired on the same test events ⊕ trial
spread):

| detector scenario | new inputs | b eff. at 10 % light fake rate | b eff. at 1 % | b-against-light AUC | c eff. at 10 % light-and-gluon fake rate | trials kept |
|---|---|---|---|---|---|---|
| AAAA | (heads only: 0.763 / 0.437 / 0.895 / 0.342) | | | | | 4 of 10 |
| AAAA | + radius range | +0.012 ± 0.012 | +0.053 ± 0.040 | +0.008 ± 0.005 | +0.045 ± 0.025 | 4 of 10 |
| AAAA | + range and probabilities | +0.016 ± 0.016 | +0.059 ± 0.051 | +0.007 ± 0.004 | +0.030 ± 0.026 | 4 of 10 |
| AAAI | (heads only: 0.776 / 0.502 / 0.904 / 0.389) | | | | | 3 of 10 |
| AAAI | + radius range | +0.005 ± 0.010 | +0.032 ± 0.040 | +0.006 ± 0.006 | +0.005 ± 0.017 | 5 of 20 |
| AAAI | + range and probabilities | +0.005 ± 0.008 | +0.036 ± 0.031 | +0.005 ± 0.004 | +0.009 ± 0.031 | 5 of 20 |
| IAAA | (heads only: 0.675 / 0.377 / 0.857 / 0.286) | | | | | 4 of 10 |
| IAAA | + radius range | +0.005 ± 0.019 | −0.000 ± 0.035 | +0.011 ± 0.009 | −0.006 ± 0.038 | 4 of 10 |
| IAAA | + range and probabilities | −0.009 ± 0.022 | −0.052 ± 0.037 | −0.000 ± 0.007 | −0.019 ± 0.021 | 3 of 10 |

The first version had given +0.050 ± 0.012 (AAAA), +0.032 ± 0.009 (AAAI), +0.019 ± 0.018 (IAAA) in b efficiency at
10 % and +0.024 ± 0.004, +0.015 ± 0.003, +0.014 ± 0.007 in AUC.

Reading:
- **The tagger gain of the first version did not survive the second.** With the second version every change is
  within 1–2 errors of zero: b efficiency at 10 % +0.005 to +0.016 in AAAA and AAAI, AUC +0.005 to +0.008
  (1–2 errors); IAAA compatible with zero, one entry negative. Adding the class probabilities to the range changes
  nothing visible. Taken alone this is a null result.
- **What changed between the versions, and the likely reason (not verified):** the heads tell displaced from prompt
  equally well in both versions (section 2), so that is not it. What the first version gave the tagger and the second
  does not is the regressed ln r, a continuous estimate *inside* the first surface. b-hadron daughters are produced
  millimetres to 2 cm from the beam line, i.e. almost all in class 0 of a classifier whose first boundary is barrel
  layer 1 at 2.85 cm (layer 2 at 5.95 cm for IAAA); for them the second version's range sits at its floor and the
  class probabilities say only "not beyond the first surface". The surface classes are the right quantity for K0S,
  Lambda and material interactions (and so for the pair algorithm), not for b tagging. The other possibility is that
  part of the first version's +0.03 to +0.05 was a fluctuation of its 4 kept trials.
- A direct test exists and was **not** run (the regression was to be dropped): the first version's class
  probabilities without ln r as tagger inputs (its jet caches are kept in `cache_jets_displacement_v1/`), about one
  hour in the lane. If the b-tagging gain is wanted back within the class design, the natural variation is a class
  boundary inside the first surface (for example at 1 mm and 1 cm): a question for the physicist, not done.
- Consequence for the next stage, as instructed: the displacement heads per quantization scenario are done at head
  level only; no tagger runs with them.

### The direct test, run 2026-11-15 (13:54–15:10 CST, lane, normal Docker check)

Two more sets of tagger inputs, each = track quantities + track-quality heads + one half of the first version's outputs
(computed by the first version's stored models; checked bit-identical to the values in the first version's jet caches):
(a) its four class probabilities P(r ≥ 2.85, 5.95, 10.3, 14.5 cm) **without** ln r; (b) its regressed ln r **alone**. Same
folder, earlier trainings reused and unchanged, same trial policy, change against the set with track-quality heads only
(paired bootstrap ⊕ trial spread). The readings were fixed in the pre-registration before the run.

| detector scenario | inputs added | b eff. at 10 % light fake rate | b eff. at 1 % | b-against-light AUC | c eff. at 10 % | trials kept |
|---|---|---|---|---|---|---|
| AAAA | (a) probabilities, no ln r | +0.018 ± 0.012 | +0.065 ± 0.036 | +0.011 ± 0.003 | +0.045 ± 0.026 | 3 of 10 |
| AAAA | (b) ln r alone | **+0.037 ± 0.015** | +0.116 ± 0.054 | **+0.022 ± 0.006** | +0.064 ± 0.033 | 3 of 10 |
| AAAI | (a) probabilities, no ln r | +0.006 ± 0.008 | +0.032 ± 0.039 | −0.002 ± 0.006 | +0.012 ± 0.026 | 4 of 10 |
| AAAI | (b) ln r alone | **+0.037 ± 0.013** | +0.085 ± 0.044 | **+0.017 ± 0.005** | +0.039 ± 0.019 | 7 of 20 |
| IAAA | (a) probabilities, no ln r | +0.020 ± 0.015 | +0.054 ± 0.032 | +0.015 ± 0.005 | +0.029 ± 0.016 | 4 of 10 |
| IAAA | (b) ln r alone | +0.024 ± 0.017 | +0.061 ± 0.036 | **+0.020 ± 0.006** | +0.035 ± 0.023 | 6 of 20 |
| (first version, both together) | | +0.050 ± 0.012 / +0.032 ± 0.009 / +0.019 ± 0.018 | | +0.024 ± 0.004 / +0.015 ± 0.003 / +0.014 ± 0.007 | | 4, 4, 6 |

Reading:
- **ln r alone reproduces the first version's gain with independent trials**: +0.037, +0.037, +0.024 in b efficiency at
  10 % (2.5, 2.8, 1.4 errors) and +0.017 to +0.022 in AUC (3–4 errors) in all three detector scenarios. The first version's
  result was therefore **not a fluctuation of its four kept trials**, and the gain is carried by the continuous radius
  estimate, as supposed above.
- The probabilities without ln r give less: AUC +0.011 ± 0.003 (AAAA) and +0.015 ± 0.005 (IAAA), nothing in AAAI; b
  efficiency at 10 % within 1.5 errors of zero everywhere. Compatible with the second version's result (same kind of
  information).
- This does not settle *why* ln r helps the tagger when |d0|/σ(d0), which the tagger already reads, separates tracks
  produced at 0.1–1 cm almost as well at head level (the design review's point): the tagger evidently uses the prepared
  combination better than the raw quantities. It does say that a tagger-facing output should resolve the region inside
  the first surface, whether as a regression or as boundaries there — the physicist's decision, not taken here.
- Errors contain the trial spread of 3–7 kept trials; the three detector scenarios share test events and are not
  independent.

Unchanged inputs: the 39 tagger inputs that were not to change are bit-identical to the first version's jet caches
in all 355 files (IIII 90, AAAA 87, AAAI 88, IAAA 90; 232,533 jets), as are labels, pT, η, event identity and test
flag (`~/smartpixels/scratch_local/spixbits/checks/tagger_displacement_v2_unchanged_inputs.json`). The link from the
first version's caches back to run 1's original caches (overwritten when the first version was added) was checked on
a subset of files only at that time; that part cannot be completed on all files any more.

Results: `…/implemented_now_refheads_enlarged/results_ttbar/` (steps "+ displacement heads: radius range" and
"… radius range and class probabilities"); the first version's results are kept in `results_ttbar_displacement_v1/`,
run 1's in `results_ttbar_first_pass/`.

## 6. Choices and limits to weigh

1. **The cap on the class count** (5 / 4 / 4 as asked) merges 25 % (AAAA), 37 % (AAAI), 3 % (IAAA) of the displaced
   prompt tracks' classes in the forward region. Without it: 7 / 6 / 5 classes. Not trained.
2. **Straight line in (r, z)** and nominal surface positions; soft acceptance edges (section 1).
3. **The convention inside a class** is taken from the training tracks (TTbar and H→ττ mix): it is a statement about
   that population. With a flat convention the range would be purely geometric but mis-stated for prompt tracks.
4. **The open last class ends at 60 cm.**
5. Same model size as the first version (depth 3, 100 rounds) although the input count went from 40 to 104; not
   tuned.
6. The tagger computes the head inputs on the fly from the files, the head training from its track caches (single
   precision): about 1 track in 10,000 gets a different probability (largest seen 0.05) where a value sits on a tree
   threshold. Checked on 6 files per detector scenario (111,830 tracks each).
7. Errors on head-level differences are track-level bootstraps (lower bounds). One "unquantized, no cluster limit" sample.
8. Fake tracks (no tracking particle) are not in the training or the figures; at application they get outputs like
   any track.
