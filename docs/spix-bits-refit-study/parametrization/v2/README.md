# SmartPixels quantization scenarios applied to today's tracks: parametrization, version 2

**Track collection: the extended (displaced-capable) one, a beyond-baseline track scenario. The baseline is the prompt
collection: see `../prompt_v2/` and `../../COLLECTIONS.md` (physicist, 2026-11-13).**

Built 2026-11-11/12 for PLAN.md section 7b after the physicist's rulings of 2026-11-11 (branch `spixbits` of
ngtagger-train). Local only. Version 1 (29 quantization scenarios, head outputs from tables) stays in the folder above.

**Status: shipped with labels.** On what the tagger reads per track, a classifier can no longer tell emulated from
real tracks beyond the pre-declared tolerance for 4 / 4 / 4 / 4 and 6 / 6 / 0 / 4 in all three detector scenarios; for
4 / 4 / 4 / 4 over the whole sensor it misses the tolerance by 0.02 in AAAA and AAAI. Widths are 1.6-2.0 % too wide in
the median (accepted by the physicist); single resolution bins are off by more, see "Closure". Code at commit 4f822ba.

Words: a *quantization scenario* is one choice of bits for the four SmartPixels cluster outputs, written
x / y / α / β in the SmartPixels frame (x along the 50 µm pitch, y along the 12.5 µm pitch, β the bending angle):
bits per output over the 2.4 mm sub-area (positions) or the link's range (angles); 0 = not sent. A *detector scenario*
is AAAA, AAAI or IAAA.

## What changed against version 1

1. **The six track-quality head outputs are no longer drawn from tables.** The heads' own inputs are emulated per
   track and the real head models are evaluated on them, so a head output is an exact function of the emulated track.
   Head models: retrained per detector scenario (20 trials, the best kept; `heads/retrained`), and the deployed ones
   (`heads/deployed`) for comparison.
2. **σ(d0), σ(z0) and the other covariance diagonals are a function of the track**, not a ratio with a random
   scatter per bin (see "Model").
3. **65 quantization scenarios** (version 1: 29), fitted on extended scan version 2, in which the cap of three
   clusters per 2.4 mm sub-area keeps the three of highest pT from the bending angle (PLAN.md 4c).
4. Files: the correctionlib file is now small; most of the content is in a file of tree models and donors that
   correctionlib cannot express. The helper reads both.

## Quantization scenarios covered (65; any other name raises an error, nothing is interpolated)

| names | x / y / α / β |
|---|---|
| `network_float` | all four at the network's resolution, not quantized |
| `alloc_4444`, `alloc_5533`, `alloc_6622`, `alloc_5623`, `alloc_4633`, `alloc_4723`, `alloc_5722`, `alloc_6703`, `alloc_6604`, `alloc_7702`, `alloc_8800` | the eleven 16-bit allocations, digits = bits (`alloc_6604`: bending angle only; `alloc_8800`: positions only) |
| `alloc_4444_wholesensor` | 4 / 4 / 4 / 4 with positions over the whole 9.6 mm sensor (step 600 µm) |
| `down_y_2b` … `down_y_10b`, `down_x_2b` … `down_x_8b` | one position at the given bits, the other three outputs unquantized |
| `down_alpha_2b` … `down_alpha_7b`, `down_alpha_notsent`, `down_beta_2b` … `down_beta_7b`, `down_beta_notsent` | one angle at the given bits (or not sent), the other three outputs unquantized |
| `up_x_5b` … `up_x_9b`, `up_x_float` | x from the 4 / 4 / 4 / 4 floor upwards to unquantized, the other three at 4 bits |
| `up_y_5b` … `up_y_11b`, `up_y_float` | the same for y |
| `up_alpha_5b` … `up_alpha_7b`, `up_alpha_float`, `up_beta_5b` … `up_beta_7b`, `up_beta_float` | the same for each angle |

Not available: the bending-angle-only family beyond 6 / 6 / 0 / 4 and the global-range twins (not requested).

## How to use it

```python
import spixbits_apply as SA          # beside this README; needs numpy, scipy, correctionlib (no scikit-learn)

cset, meta = SA.load("spixbits_AAAA.json.gz")
maps = SA.load_maps("spixbits_AAAA_maps.npz")
heads = SA.load_heads("heads/retrained", "AAAA")      # or "heads/deployed"
out = SA.apply(cset, meta, maps, "alloc_4444", heads,
               a=a,                    # (n, 5): rInv [1/cm], phi0 [rad], tanL, z0 [cm], d0 [cm]  (L1TSmartPixelsExtTrack)
               cov_diag=cov_diag,      # (n, 5): the covariance diagonal in the same order
               refit=refit,            # spixRefitPerformed
               clean_margin=SA.to_margin(head_clean),   # today's deployed clean head (only a quantity the tables are binned in)
               inputs=inputs,          # (n, 25): the heads' inputs 14-38 of today's track, order = meta["head_inputs_14_38"]
               ot_inputs=ot_inputs,    # (n, 13): the heads' inputs 1-13 (from the OT track)
               ot_a=ot_a, ot_cov_diag=ot_cov_diag,      # (n, 5) each: the OT track's parameters and covariance diagonal
               truth=truth,            # (n, 5): otTp_rInv, otTp_phi0, otTp_tanL, otTp_z0, otTp_d0; NaN where otTpIdx < 0
               ids=(run, lumi, event, track))           # track = index along axis 1 of the event's track collection
```

- All arrays are flattened over events (axis 0 = tracks). `out` holds the emulated `a`, `cov_diag`, `inputs` (the
  heads' inputs 14-38), `margins` (clean as a margin, then log σ̂ of d0, z0, tanL, 1/R, φ) and `changed`.
  `SA.to_p_clean(out["margins"][:, 0])` gives `head_clean`; `SA.full_covariance(cov_today, out["cov_diag"])` rebuilds
  the matrix with today's correlations.
- The heads' 38 inputs are those of heads_cmssw/SPEC.md; `eval_refitq/spixbits/heads.py` (`replay_columns`,
  `matrix`) builds them from the nano.
- The random draws depend on (run, lumi, event, track) only, never on the quantization scenario: two scenarios
  applied to the same track use the same draws, so they can be compared track by track.
- Use the files of the production's own detector scenario. The tables are changes relative to refit v3 with payload
  set v1.
- **Not recomputed:** the hardware words (`hw*`) and `spixCompactWord`.
- A track's refit can switch on or off (the emulated `spixRefitPerformed`); a track whose refit does not run carries
  the OT track's parameters and covariance, as the producer writes it.

## Model

Source: extended scan version 2 (canon_v5 TTbar files 5, 7, 8, 9, 10; 500 events per detector scenario; every
extended track, with or without a particle). Per track it stores today's result, the quantization scenario's result,
and the scenario's refit on today's clusters ("forced").

- **Which tracks change their clusters materially ("hit-choice part")**: a measured share per bin of today's pT,
  |η|, window, largest window multiplicity, clean-score tercile, and (for a track with a particle) today's pull class.
  Such a track takes parameters (the residual to its particle, in units of today's σ) and hit counts, layer mask and
  refit flag from a donor: one of the 4 hit-choice tracks nearest to it in today's pT, η, σ(d0), σ(z0), pull, window
  multiplicity, accepted hits and clean score.
- **All other tracks ("precision part")** keep their clusters; each parameter gets a noise drawn from the measured
  distribution of (forced − today) in units of the error the scenario adds on that track, scaled per bin so the 68 %
  width of the residual matches; d0, z0, tanL, 1/R, φ0 tied by a Gaussian copula.
- **Covariance diagonal and the heads' 13 continuous inputs (both parts)**: boosted regression trees of the track's
  own quantities (today's 38 head inputs, parameters, covariance, layer-mask bits; the emulated hit counts and mask;
  for the head inputs also the emulated parameters and covariance). Each has a second tree model for the size of its
  residual and the measured distribution of the standardized residual; the residuals of one block are tied by a
  Gaussian copula; a tree classifier gives the chance that an input is missing. Mean models are trained on two halves
  of the events and the residuals taken out of fold, so the scatter drawn is the scatter a new track would show.
- **Head outputs**: the head models on (inputs 1-13 from the OT track, the emulated inputs 14-38).

## Trials on 200 events (AAAA, extended scan version 1, cross-fit by event) that led here

Classifier (gradient-boosted, 5 folds by event) telling real tracks of a quantization scenario from emulated ones on
what the tagger reads per track (1/R, tanL, z0, d0, σ(d0), σ(z0), accepted hits, six head outputs); 0.5 = cannot tell.
Tolerance = 0.5 + a quarter of the same classifier's distance from 0.5 for "real scenario against today".

| step | 4 / 4 / 4 / 4 | 6 / 6 / 0 / 4 | 4 / 4 / 4 / 4 whole sensor |
|---|---|---|---|
| tolerance | 0.618 | 0.604 | 0.624 |
| version 1 (head outputs and σ from tables with scatter) | 0.88 | 0.81 | 0.93 (500 events) |
| head inputs from per-bin linear maps + real heads; σ a line in ln σ per layer mask | 0.77 | 0.70 | |
| … with the σ line made deterministic (no scatter) | 0.78 | | |
| tree maps, 100 trees of depth 4 | 0.644 | 0.616 | |
| tree maps, 200 trees of depth 6 for the covariance and the two near-deterministic inputs | 0.597 | 0.573 | 0.657 |
| + donors matched to the receiving track | 0.588 | | 0.633 |

These choices were made on 200 of the 500 events the final closure cross-fits (see "What it cannot carry").

## Closure (extended scan version 2; cross-fit by event: fitted on half the events, tested on the other, both ways; 500 events)

Pre-declared tolerance per check: the largest of 25 % of the quantization scenario's own change from today, a floor
(2 % for widths), and 3 sd. Numbers in `checks/param_closure_v2_<detector scenario>.json`, digest in
`checks/param_closure_v2_summary.json`.

| check | AAAA | AAAI | IAAA |
|---|---|---|---|
| classifier on the tagger's track inputs, retrained heads: 4/4/4/4 · 6/6/0/4 · whole sensor (tolerance) | 0.600 · 0.566 · **0.644** (0.619 · 0.605 · 0.624) | 0.589 · 0.566 · **0.645** (0.619 · 0.605 · 0.624) | 0.587 · 0.553 · 0.622 (0.616 · 0.581 · 0.623) |
| … the same with the deployed heads | 0.597 · 0.563 · **0.646** | 0.587 · 0.567 · **0.643** | 0.588 · 0.551 · **0.625** |
| … version 1 of the parametrization (its own 29 scenarios, scan version 1) | 0.892 · 0.827 · 0.925 | 0.895 · 0.818 · 0.926 | 0.905 · 0.833 · 0.939 |
| classifier on the four parameters only | 0.508 · 0.505 · 0.528 (pass) | 0.507 · 0.504 · 0.527 (pass) | 0.519 · 0.507 · 0.532 (pass) |
| classifier on every emulated column (all covariances, all 25 head inputs): reported, not a gate | 0.75 · 0.71 · 0.83 | 0.76 · 0.72 · 0.84 | 0.77 · 0.73 · 0.83 |
| d0 / z0 68 % width per resolution bin (6 bins of \|η\| × pT, × 2 parameters × 65 quantization scenarios = 780): passing | 705 (90 %) | 697 (89 %) | 616 (79 %) |
| … emulated within 5 % / 10 % of the real scenario | 85 % / 99 % | 86 % / 96 % | 76 % / 91 % |
| … median (emulated − real) / real | +1.7 % | +1.6 % | +2.0 % |
| … largest | 14 % | 17 % | 37 % |
| prompt share beyond 3 σ (260 checks): passing | 260 | 260 | 258 |
| prompt efficiency at fixed b/c efficiency, share with \|d0\|/σ > 3 (260): passing | 236 | 253 | 258 |
| quantization scenarios with every check passing | 18 of 65 | 9 of 65 | 1 of 65 |
| share of tracks in the hit-choice part, real / emulated, 4/4/4/4 | 0.180 / 0.177 | 0.182 / 0.180 | 0.134 / 0.134 |

Reading:
- **The joint test the physicist asked to fix:** from 0.82-0.94 to 0.55-0.65. Within tolerance for 4 / 4 / 4 / 4 and
  6 / 6 / 0 / 4 everywhere, and for the whole-sensor scenario in IAAA with the retrained heads; the whole-sensor
  scenario misses by 0.02 in AAAA and AAAI (and by 0.002 in IAAA with the deployed heads). That scenario has twice as
  many tracks in the hit-choice part (35 %), which is the less well emulated part (on 200 events: 0.73 on those tracks
  alone against 0.57 on the others). Retrained and deployed heads behave the same.
- **Not covered by the tolerance:** with every emulated column given to the classifier (all five covariances and all
  25 head inputs, which the tagger does not read directly) it still separates at 0.71-0.84. The emulated head inputs
  are draws with the right spread, not the track's own values.
- **Widths:** as in version 1 a little too wide; by the letter most quantization scenarios have one or two failing
  resolution bins (median 1 in AAAA and AAAI, 2 in IAAA), nearly all of them bins where the scenario changes the width
  by little and the 2 % floor is the tolerance. The large misses are one bin, z0 at |η| 1.1-1.8 and pT ≥ 5 GeV in
  IAAA (up to 213 µm emulated against 156 µm real), and z0 at |η| < 1.1, pT ≥ 5 GeV in AAAI (up to 17 %): do not read
  z0 differences between quantization scenarios in those bins from this tool. Elsewhere treat width differences
  below about 5 % as not resolved.
- **Head outputs:** medians within 0.1 (log units) of the real scenario for 98-99 % of the (scenario, head) pairs; the
  exceptions are the coarsest y (`down_y_2b`, `down_y_3b`: d0 and φ heads off by 0.2-0.7) and the whole-sensor scenario
  (up to 0.23).
- **Tracks sharing a jet:** pairs within ΔR < 0.4 are both in the hit-choice part 1.4-2.2 times more often than
  independent tracks (real); emulated 1.2-2.1. Jet-level spreads are somewhat too small.
- **Helper against the fit code** (`export_summary_<scenario>.json`, 20,000 tracks, four scenarios each): parameters
  within 1e-6 of today's σ, covariance within 1e-7, no head output differing by more than 0.01.

## Heads retrained per quantization scenario (added 2026-11-13)

A third head set: the six heads retrained on each sub-area quantization scenario's own tracks (64 quantization
scenarios × 3 detector scenarios; the whole-sensor scenario has none, by the physicist's ruling), and a five-file
"unquantized, no cluster limit" reference trained the same way. One file per quantization scenario and detector scenario:

```python
heads = SA.load_heads_npz("heads/per_quantization/alloc_4444_AAAA.npz")        # "quantization scenario best"
heads = SA.load_heads("heads/retrained", "AAAA")                               # "detector scenario best", as before
reference = SA.load_heads_npz("heads/per_quantization/implemented_now_AAAA.npz")   # five-file reference for today's tracks
```

`SA.apply(...)` takes either. Read before using them:
- They were trained on five TTbar files (338 training events), a quarter of the detector-scenario heads' sample and
  without H→ττ. Compare a tagger using them only with one using the five-file reference heads on today's tracks,
  never with the detector-scenario or deployed heads.
- They were trained on the same files this parametrization is fitted and closed on. Joint classifier test with them,
  on the 122 events they did not train on (tolerance in brackets): 4/4/4/4 0.565 / 0.557 / 0.560 (0.62), 6/6/0/4
  0.547 / 0.543 / 0.532 (0.60 / 0.60 / 0.58), 8/8/0/0 0.538 / 0.544 / 0.533 (0.545 / 0.543 / 0.535), network float
  0.518 / 0.521 / 0.508 (0.53 / 0.53 / 0.52) for AAAA / AAAI / IAAA: within tolerance except 8/8/0/0 in AAAI by 0.001.
  On all 500 events and against the detector-scenario heads: `checks/param_closure_v2_qheads_<detector scenario>.json`.
- What retraining per quantization scenario buys, and what it does not (most of the score loss with fewer bits is the
  tracks' own resolution): `../../results/ptcap/heads_per_quantization_scenario.md`.

## Deviations from PLAN.md 7b and the statistics review (listed as required)

- Not everything is a correctionlib table: the tree maps and the donor pool are arrays in `spixbits_<scenario>_maps.npz`,
  evaluated by the helper; the correctionlib file holds the shares, the parameter noise and the per-track draws.
- The share of the hit-choice part is conditioned on today's largest window multiplicity in four classes and, for a
  track with a particle, on today's pull class against the particle (truth), with shrinkage towards coarser bins.
- The hit-choice part holds only tracks that move by more than 1 σ of today's error in d0 or z0 beyond the precision
  part, or whose refit flag or layer mask changes; most cluster changes are swaps between a particle's two clusters on
  overlapping modules and stay in the precision part. The donor replaces the residual (adding the donor's change on
  top of the precision part was worse).
- Donors are matched by nearest neighbours in today's track quantities (truth pull among them), not drawn from a
  layer-mask class.
- The precision noise is in units of the error the scenario adds on the track, not of today's error.
- Not tested and not shipped: information additivity of the precision part and interpolation between scanned steps.
  Only directly run quantization scenarios exist.
- Hardware words are not recomputed. Heads are retrained per detector scenario on today's tracks, not per
  quantization scenario.

## What it cannot carry

- Everything built from the tracks before the tagger reads them stays as produced: particle-flow candidates, PUPPI
  weights, jets, vertex association.
- Tracks are drawn one by one; tracks sharing a jet change clusters together more often than independent draws give.
- Tables come from TTbar; use on another process is a transfer to be checked.
- The angles are placeholders (the barrel-trained network on barrel and discs, the CNN stand-in for clusters without
  angle truth); position-bit effects are the robust part. Nothing here was tuned to the angles' quality.
- The refit's seed model was fitted on prompt tracks; its limitation for particles born beyond IL1 is carried
  unchanged. Correlations between the fitted parameters stay today's.
- In-sample: the shipped tables are fitted on the same 500 events the closure cross-fits, and the model's design
  choices (table above) were made on 200 of them.
- The emulated chi2-like inputs and hit aggregates are right in distribution given the track, but they are draws: do
  not read a single track's emulated χ² as that track's.

## Files

| file | content |
|---|---|
| `spixbits_<scenario>.json.gz` | correctionlib: per-track draws, share of the hit-choice part, precision-part noise (description field: quantization scenarios, fit sample, commit, payload hash, kpt, tercile edges, input order) |
| `spixbits_<scenario>_maps.npz` | per quantization scenario: 67 tree models (covariance, head inputs, "input missing"), residual quantiles, ranges, copula factors, donor pool |
| `heads/retrained/`, `heads/deployed/` | the six head models per window as conifer JSON (layout of heads_cmssw/models) |
| `heads/per_quantization/<quantization scenario>_<detector scenario>.npz` | the heads retrained on that quantization scenario (both windows, compact form; `SA.load_heads_npz`) |
| `spixbits_apply.py` | reference helper |
| `export_summary_<scenario>.json` | sha256 of the files; helper against the fit code on 20,000 tracks |
| `checks/` | closure per detector scenario and its summary |
