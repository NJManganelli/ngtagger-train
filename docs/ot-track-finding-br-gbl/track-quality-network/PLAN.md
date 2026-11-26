# A network for the track-finding processors' TrackQuality stage, and an OT-only clean-track forest: plan

Written Thu Nov 26 00:20 CST 2026 (`date`), before any number of this study was computed. Every model and table
here carries the postfix `_OT`: it reads the hybrid's tracks (`L1TTrack`) and their OT stubs, nothing else.

**The question (the physicist's words, verbatim):** "Work on a DNN replacement of the track quality BDT (ideal: the
same 6 resolution and start-radius heads, stretch goal the 5 parameter regressors too, low-target is a start-radius
head + d0 regression and resolution regression, with z0 next target; also an OT-only clean-tree, then give
measurements for latency cost, DSP cost, etc."

**What is built.** Today each track-finding processor (TFP: a dual-VU13P Apollo board) ends with a TrackQuality stage,
a small boosted decision tree (BDT) at 360 MHz that gives each track a genuine-versus-fake score. It is replaced by:
1. **network_OT**, one network with shared layers whose outputs mirror the SmartPixels track-MVA network
   (`doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md`): the widths (resolution estimates) of d0, z0, tanL,
   1/R and φ0, the start-radius output, and as the stretch goal corrections to the five track parameters;
2. **clean trees_OT**, a clean-track forest on the same inputs, as the SmartPixels clean MVA is kept as trees.

Targets in order: (1) low: start-radius output + d0 correction + d0 width; (2) next: z0 correction + z0 width added;
(3) ideal: the five widths + the start-radius output; (4) stretch: plus the five corrections; throughout, the clean
trees_OT against the hybrid's TrackQuality BDT.

**Terms (one sentence each).**
- **Width (head):** an output that estimates log σ̂ of a track parameter's error, trained by the Gaussian likelihood
  of the error (estimate − truth); scored as information.
- **Information:** the mean loss of a constant prediction minus the mean loss of the model, in nats per track, on test
  tracks; larger is better.
- **Start-radius output:** the probability that the track's particle was produced beyond radius R, for a set of radii
  R (the cumulative form); scored by its log-loss.
- **Correction (regression head):** an output added to a fitted track parameter; corrected = fit + output.
- **Clean track:** a track whose stubs all come from one simulated particle (`L1TTrack_genuine`), the label of the
  SmartPixels clean MVA for OT tracks.
- **Paired error:** the spread over 200 resamples of the test events (event bootstrap, seed 7), the same resamples for
  both models being compared, so that it is the error of their difference.
- **Surface:** one of the 11 OT detection surfaces: barrel layers L1-L6 and discs D1-D5 (either side).

Truth (the simulated particle and its credits) is used only for labels, targets, loss weights, and evaluation.

---

## 1. Tracks, files and roles

- **Tracks:** every `L1TTrack` of the canon_v5 nano, detector scenario AAAA (OT tracks do not depend on the IT
  scenario), with their stubs (`L1TTrackStub_trackIdx`, `L1TTrackStub_otStubIdx` → `L1TOTStub_*`). No track
  selection: the TFP processes every track.
- **Fact stated first:** canon_v5's `L1TTrack` is the prompt hybrid with a **5-parameter Kalman filter** (d0 free,
  `promptHnpar = 5`). Production uses 4 parameters (d0 = 0). A d0 correction matters most for 4-parameter tracks.
- **Roles (declared):** training TTbar 1, 2, 3, 5, 7; validation TTbar 8 (every choice); test TTbar 9, 10 (the
  verdicts); second test H→ττ 1-5 (no choice of any kind).
- **Never opened:** TTbar 4 and 6, H→ττ 7 and 8. The path function of this study refuses them before forming a path
  (copied from `scratch_local/ot_tf_brgbl/otcommon.nano_path`).
- **The 4-parameter line:** the OT study's emulated 4-parameter hybrid exists only on TTbar 8, 9, 10 and H→ττ 1-5 and
  stores per track its parameters, particle and stub count, not its stubs or χ² terms. Whether a 4-parameter line is
  feasible is answered in the interim message; its outputs are not used as a training source without the
  coordinator's word, and its emulation is not run here.

## 2. Inputs: the common list_OT (84 inputs)

Only what the TFP has at its TrackQuality stage. Every per-object quantity is forwarded the same way for every
surface. No "has-X" counts and no best / nearest / largest-of inputs.

**The hybrid's TrackQuality BDT inputs (read from the local CMSSW source, read only):** `L1FPGATrackProducer` (the
emulation that writes `L1TTrack_trkMVA1`) feeds `trklet::featureTransform` the seven features of
`l1tTTTracksFromTrackletEmulation_cfi.py`: tanl, z0_scaled (z0 / |minZ0|), bendchi2_bin, nstub, nlaymiss_interior,
chi2rphi_bin, chi2rz_bin. The firmware emulation (`TrackFindingTracklet/src/TrackQuality.cc`) reads six: nStubs, z0,
cot, χ²rφ, χ²rz, nGaps. The list below contains all of them (the χ² as their float values, of which the bins are a
monotone function; z0 unscaled, a constant scale).

**Track block (4):** 1/R (signed, `rInv`), φ0 relative to the sector (`localPhi`), tanL, z0. The d0 value is not in
the list: it teaches the clean and width outputs to penalise displaced tracks (the SmartPixels "trap"), and a
correction that sees it learns the beam-line prior instead of a measurement (the parameter-regression lesson).

**Fit block (5 + 7):** χ²rφ / ndf (`chi2XYRed`), χ²rz / ndf (`chi2ZRed`), bend χ² / stub (`chi2BendRed`), nstub,
nlaymiss_interior (CMSSW's definition from the hit pattern), and the 7 hit-pattern bits. nstub and nlaymiss_interior
are counts: they are kept because they are inputs of today's BDT (the superset rule) and cost a popcount of 7 bits.

**Seed type (8):** one bit per prompt seed type (L1L2, L2L3, L3L4, L5L6, D1D2, D3D4, L1D1, L2D1).

**Per surface (11 × 5, + 5):** for each surface s:
- `s_present`: the track has a stub on s (one bit; it is also the validity bit of the next four);
- `s_u`: r-φ residual of that stub against the fitted helix at the stub's radius, r_s · wrap(φ_s − φ_track(r_s)) [cm];
- `s_v`: r-z residual, z_s − z_track(r_s) [cm] (barrel and discs alike: the z residual at the stub's radius, as the
  Kalman filter's stub word carries it);
- `s_bend`: the stub's front-end bend (`L1TOTStub_bend`, sign flipped on the negative-z discs as CMSSW's bend χ² does);
- `s_dbend`: bend residual = bend − predicted bend, predicted = −k_class · (r_s · 1/R / 2) / c, with c = 1 (flat
  barrel), 0.886 |z|/r + 0.504 (tilted barrel), |z|/r (discs), CMSSW's `StubPtConsistency` form; k_class (sensor
  spacing / pitch) per (surface, PS or 2S, tilted, ring: 5 cm in r on discs, 10 cm in |z| on tilted barrel) is the
  median of −bend · c / (r · 1/R / 2) over all track stubs of the training files with |r · 1/R / 2| > 0.01 (no truth:
  the hardware's table from geometry);
- discs only, `s_ps`: the stub is on a PS module (one bit).
- Absent stub: every value 0 (exactly 0 after encoding) and `s_present` = 0.
- Helix with d0 (the 5-parameter track): φ_track(r) = φ0 − asin(r · 1/R / 2) − d0 / r (small-d0 form),
  z_track(r) = z0 + tanL · 2 asin(r · 1/R / 2) / (1/R). The d0 term's sign is fixed by the smaller r-φ residual
  spread on training-file stubs (a convention check, no truth).
- **Construction check (before training, reported):** Σ (s_dbend / 0.483)² / nstub against `chi2BendRed` on training
  tracks; and the r-φ / r-z χ² from the residuals against `chi2XYRed` / `chi2ZRed` (correlation; it need not be exact,
  the KF's own stub errors are not in the nano).

Binary inputs: 7 + 8 + 11 + 5 = 31 (a product with a binary input is an AND gate, no DSP).

**Late input of the start-radius output only:** |d0| of the track (`|L1TTrack_d0|`). The SmartPixels ruled form
puts |d0| beside the d0 variance; here the TFP's stage has no covariance, so |d0| alone goes in late and the trunk
carries the resolution information (side variant if time allows: |d0| beside the KF's d0 variance, labelled "if the
KF passed its covariance").

**Truth screen:** every input name is screened (`refuse_truth_inputs` of the OT study's pattern: tp, gen, genuine,
looselyGenuine, combinatoric, unknown, own, label, truth) and every nano column that feeds an input is checked for
"TRUTH-ONLY", "TrackingParticle" or "TTTrackAssociationMap" in its title (the nano's `L1TTrack_genuine` and
`tp*` titles carry no "TRUTH-ONLY", so the title screen alone would miss them). Truth columns are read only into a
separate truth array.

**Encoding for the network** (the SmartPixels `encoders.py`, copied): linear for 1/R, φ0, tanL, z0, the bends and the
counts; log1p (Mitchell's log2, a priority encoder and a shifter) for the three χ²; the signed log1p for the residuals
and bend residuals; a constant centre and a power-of-two scale, saturation at the 99.9 % point; absent values exactly
0 with their validity bit. Trees read the raw values.

## 3. Labels, targets and metrics (the SmartPixels definitions, `joint_heads.py`, `trackmva.py`, `standard_retrain_start.py`)

- **Matched:** `L1TTrack_tp_pt` > 0 (the track's particle, at most one stub not from it).
- **Clean label:** `L1TTrack_genuine` (trackmva's definition for OT tracks).
- **Width targets:** residuals r = track − truth: d0 and z0 [µm] (against `tp_d0`, `tp_z0`), tanL [10⁻⁵], 1/R
  [10⁻⁶ cm⁻¹] against q k / pT(particle) with k the median of 1/R · pT / q on clean matched training tracks, φ0 [µrad,
  wrapped] against `tp_phi0`; each winsorised at its 99.5 % |r| point on training tracks; loss F + r² e^(−2F) / 2,
  F = log σ̂; matched tracks.
- **One window:** trackmva's OT tracks have one window ("all"); so here. No d0 routing. Per-class diagnostics (below)
  are reported beside the pooled information.
- **Start radius:** r_prod = √(vx² + vy²) of the track's particle (tracks with a particle, `tpIdx` ≥ 0); thresholds
  R = 0.01, 0.03, 0.1, 0.3, 1.0, 2.85, 5.95, 10.33, 14.49 cm (the cumulative form of a scenario without SmartPixels
  surfaces: the fixed radii and the nominal IT barrel radii); target "r_prod > R" at each; metric the test log-loss per
  (track, threshold) pair.
- **Corrections:** t = truth − fit for d0 and z0 [µm] (stretch: tanL, 1/R, φ0 in the width units); the loss is
  Huber (δ = 1) of (output − t) / σ_track with σ_track the Kalman filter's own √cov (`L1TTrack_cov_*`), a loss weight
  only, never an input; t / σ_track clipped to ±20; matched tracks.
- **Classes for the corrections:** prompt (r_prod ≤ 0.1 cm), b/c daughters (`L1TTP_genFromB` or `genFromC`),
  displaced (r_prod > 0.1 cm), all matched. Metrics: core (half the 16-84 % interval), 95 % width and RMS of
  (estimate − truth), fit against corrected, paired.
- **Clean metrics:** information (logistic loss), AUC, efficiency of clean tracks at the cut that keeps 10 % of the
  non-clean tracks (also 1 % and 30 %). For the hybrid's BDT score `trkMVA1`, AUC and efficiencies directly; its
  information after an isotonic calibration fitted on training tracks (the most favourable monotone map for it).
  `hwMVAQuality` (the 3-bit word the hardware sends) reported beside it.
- **Errors:** paired event bootstrap, 200 resamples of the test events, seed 7. "Better / worse" = beyond 2 paired
  errors.

## 4. References

- **trees_OT per head**, the SmartPixels way:
  - widths: XGBoost hist, 100 trees, depth 3, learning rate 0.1, the Gaussian-likelihood objective with Fisher scoring
    (`joint_heads`' width head), base = log of the training spread;
  - start radius: the cumulative form, depth 4, 150 rounds, ln R an input with a falling monotone constraint, prompt
    tracks (r_prod < 0.01 cm) thinned to a quarter with weight 4;
  - corrections: the fit alone is the primary reference; XGBoost (100 × 3, pseudo-Huber on t / σ_track, σ_track as
    weight) as a second one;
  - 20 trials each (trial 0 deterministic; trials 1-19 row and column subsampling 0.8 with seed = trial), the best by
    validation loss.
- **clean trees_OT:** logistic, 100 × 3 and 100 × 4, 20 trials, best by validation loss. Compared with: the hybrid's
  BDT score `trkMVA1` (in the nano, checked), and the same recipe on only the seven inputs of today's BDT (which
  separates the training and label from the inputs).
- These trees are also the distillation teachers.

## 5. network_OT

- **Shape** (`qmodel.SharedNet`, copied): inputs → H1 → ReLU → H2 → ReLU (the trunk); widths and corrections linear
  from the trunk; the start-radius output: [trunk, |d0|] → K → ReLU → 9 knot values at the 9 thresholds, logits falling
  with R by construction (first knot minus a running sum of absolute values). No interpolation (every threshold is a
  knot). No output activation (the SmartPixels network has none; there is no upstream ReLU to keep).
- **Heads per target:** low = start + d0 width + d0 correction; next = + z0 width + z0 correction; ideal = five widths
  + start; stretch = five widths + start + five corrections.
- **Loss weights** (the ruled recipe): widths d0 6, z0 1, tanL 2, 1/R 4, φ 4; start 1; corrections 5 (summed Huber
  mean over the corrected parameters).
- **Distillation** (the ruled design): width and start targets mixed at share 0.5 with trees_OT's outputs (the teacher
  σ² capped at the residual cap); corrections on truth only. Share 0 is reported beside it at one size.
- **Sizes (the ladder):** (H1, H2, K) = (12, 12, 8), (26, 16, 12), (48, 24, 16): about 1,500, 3,000 and 6,000
  multiplications per track.
- **Training:** AdamW, learning rate 3·10⁻³ with a cosine fall and one warm-up pass, 80 passes, batches of 1,024, the
  validation-best pass kept; then quantization-aware training at 8 bits and at 6 bits, 25 passes each from the float
  network (learning rate 10⁻³); power-of-two scales per input, per weight column and per layer; biases and sums exact.
  5 seeds per configuration.
- **Trial rule:** non-finite trials are failed; a trial is outlying if its validation objective exceeds the median of
  the finite trials by more than 2 % of the median trial's gain over the constant prediction; the best remaining
  trial by validation objective is deployed (a best-3 ensemble reported if time allows). Launched and discarded trials
  are counted in the report.

## 6. Verdicts (declared now)

- **A head matches** its reference when it is not worse beyond 2 paired errors on test (TTbar 9, 10) at 8 bits.
  Float and 6 bits are reported. Validation verdicts are reported too; they favour the trees, whose trials were chosen
  on those tracks.
- **A correction passes** when it is worse than the fit in no class beyond 2 paired errors (core), and "improves"
  when it is also better in at least one class with neither the RMS nor the 95 % width worse there (the
  parameter-regression rule).
- **A target level is met** at a ladder size when every head of that level matches (widths, start) or passes
  (corrections). The recommended size is the smallest that meets it on test; that choice is test-informed and is
  labelled so; H→ττ 1-5 is then its untouched check.
- **The clean comparison:** clean trees_OT against `trkMVA1` on AUC, efficiency at 10 % non-clean kept, and the
  calibrated information, paired; reported, no pass line (it is the measurement asked for).

## 7. Costs (all [estimated] unless a tool measured them; marked)

- **Per copy:** multiplications per track (every weight once); those needing a DSP (not multiplying a binary input);
  DSP48E2 count at 8 and 6 bits both unpacked (one product per DSP) and with two products sharing an operand (÷ 1.75,
  the SmartPixels convention); LUTs by `cost.py`'s model (adder trees 2b + 2 bits per product, ReLU and rounding 2b per
  hidden neuron, AND gates b/2 per binary product, encoders 60 per log-encoded input and 2b per other, the start
  read-out), not multiplied by any tracks-per-clock factor; flip-flops by the same layer model (every adder-tree level
  and activation registered, plus the delay line of |d0| beside the trunk); block RAM (none expected: weights are
  constants in logic; the bend table is a few dozen constants).
- **Measured where a tool exists:** da4ml's constant-matrix solver on the quantized integer weights gives the adder
  count and depth if every multiplication went to LUTs (the alternative to DSPs); an hls4ml C++ build of the chosen
  network checks bit-exactness against this study's fixed-point model on test tracks (0 LSB required), if the
  compile stays under 1.4 GB.
- **Clocks at 360 MHz:** per layer a DSP multiply (3 clocks), the adder tree at one level per clock (conservative) or
  two (optimistic), 1 clock for ReLU and rounding; the encoders 4 / 2 clocks; the bend-residual product 3 clocks before
  them; the longest path.
- **Forests:** comparators (split nodes) × 12 LUTs, no DSPs; clocks = comparisons + the tree adder. The hybrid's BDT:
  its published size and cost (public sources, physics terms only) or stated as not found.
- **Per Apollo at the TFP's track rate:** tracks per nonant-event (one TFP per nonant, one event every 450 ns = 162
  clocks at 360 MHz) on the training and validation files: mean, 99 %, 99.9 %, largest; copies = ⌈99.9 % point / 162⌉
  for a copy that takes one track per clock, with the track-stream count of the TrackQuality stage read from the
  CMSSW setup; DSPs, LUTs, flip-flops and BRAM as % of one VU13P (1,728,000 LUTs, 3,456,000 flip-flops, 12,288
  DSP48E2, 2,688 BRAM36, 1,280 URAM) and of the Apollo (two VU13Ps).
- Context: the OT chain under study uses about 50-76 % of the Apollo's LUTs and 20-28 % of its DSPs; the physicist
  prefers LUT-heavy forests and DSP-heavy networks.

## 8. Jobs, disk, rules

- The shared lane: every job through `ngtagger-train-brgbl/eval_refitq/br_gbl/lane_run.sh` (guard 1.4 GB, 3 threads,
  one job at a time), each step in its own child (`childwrap.py` pattern); a dry run on a few events under
  `/usr/bin/time -l` before the first full run of every new script; when my job ends and another agent's job waits,
  it goes first.
- Disk: code and outputs in `~/smartpixels/scratch_local/ot_tf_tq_net/` (internal disk), at most 1 GB in all without
  asking; nothing written to /Volumes/WDMac except the lane guard's own lock and log lines; nothing deleted
  (superseded files moved aside).
- No git, no CMSSW edits, no EOS.

## 9. Material and minor deviations (declared)

- **Material** (back to the coordinator before continuing): a truth-derived input; a test file used for any training
  or trial choice; other file roles; another label, target or metric definition than section 3; another track
  collection as training source (the 4-parameter line included); a verdict rule changed after numbers.
- **Minor** (documented below, work continues): recipe settings chosen on validation (learning rate, passes, loss
  weights within a factor 2); sizes ±25 %; fewer trials (at least 3 per network configuration, 10 per tree); a target
  level or variant dropped for time (reported as not done); encoder details; the bend-table binning; cost-model
  constants (stated).

## 10. Deviations from this plan

Recorded as they happen, each before the numbers it affects were seen (times CST, from `date`).

1. **Correction forests: the loss is multiplied by the constant median(σ_track)² (minor; 00:33, after a 20,000-track
   dry run, before any full forest).** With the Huber loss in units of σ_track (σ ≈ 10²-10³ µm) a track's Hessian is
   about 10⁻⁵, so no split could reach XGBoost's minimum child weight of 1 and the forest stayed constant. A constant
   factor leaves every Newton step unchanged; it makes the minimum child weight count tracks, as for the other heads.
2. **Start-radius forest: its 20 trials run 5 per process, training rows in XGBoost's quantized matrix (minor; 00:41,
   before any result of it was read).** The first run was stopped by the lane guard at 1.51 GB after 10 trials (resident
   memory grew by about 70 MB per trial). Same trials, seeds, thinning and settings; the choice of the best trial is a
   separate step that reads the 20 saved validation losses. The stopped run's partial folder is kept in
   `out/superseded/trees/start_d4_n150_OT_killed_0040`.
3. **Reference bug, corrected after the first low-target evaluation (written 00:57 CST).** The start-radius forest
   was built on the common list without |d0|, although section 4 asks for it "the SmartPixels way" (whose start-radius
   trees read the d0 pair) and section 2 gives the network |d0| late. It is retrained on the common list + |d0| (the
   network's own extra input; |d0| / σ(d0) needs the KF covariance, which the stage does not have). Because the start
   forest is also the distillation teacher, every network distilled from it is retrained; the first evaluation
   (`out/superseded/eval_low_teacher_without_absd0.json`) is withdrawn and its distilled runs moved to
   `out/superseded/models/teacher_without_absd0/`. This changes a reference after numbers were seen, but towards the
   declared plan, not by a choice; flagged in the interim message.
4. **The d0 correction learns part of the beam-line prior (finding, 00:52-00:56; one diagnostic variant added).**
   Truth-free check: a forest predicts the fit's own d0 from the common list with R² 0.40 on validation, through the
   per-surface r-φ residuals of the outer barrel layers (their correlation with d0_fit 0.3-0.5 under every helix form
   tried: small-d0, exact circle, the KF's linear model; a Kalman filter leaves earlier stubs' residuals correlated
   with its final state). Truth diagnostic on test: b/c daughters with |true d0| > 100 µm are pulled toward zero
   (median signed error −17 µm for the fit, −94 µm corrected). Added, as a labelled diagnostic: the same correction
   with its loss weighted so that |true d0| is flat over 0-1 mm (100 µm bins + one open bin; truth as a loss weight
   only, allowed by section 3), for trees and for the network at the 1,500 size, to measure how much of the gain is a
   measurement. The declared runs are unchanged.
5. **Disk: slimmer prediction files from the ideal ladder's 6,000 size on (minor; coordinator's approval 01:17, option
   (a), up to 1.2 GB in total).** The output folder reached 0.99-1.00 GB (network runs about 10 MB each). From then on
   each run stores its predictions as float16: TTbar test tracks at float, 8 and 6 bits; validation and H→ττ tracks
   at 8 bits only. So the float and 6-bit verdicts of the ideal and stretch targets are on TTbar test only (the ideal
   1,500 and 3,000 runs, written before, have all). Before every job the driver checks that the internal disk has at
   least 12.5 GB free and stops otherwise. Earlier files are not rewritten; nothing deleted.
6. **The flat-|d0| diagnostic weights act on the d0 correction term only (minor; 01:18, before any next- or
   stretch-target flat run).** For the low target (one correction) this is what was run. For targets with several
   corrections the other parameters keep the natural population. Measured beside the natural form, as the
   coordinator asked, until the physicist chooses.
7. **Evaluation split per target (minor; 02:15).** Evaluating all 13 network configurations × 3 formats in one process
   passed the 1.4 GB guard (stopped at 1.46 GB, no output). They are evaluated per target (`eval_t_low`, `eval_t_next`,
   `eval_t_ideal`, `eval_t_stretch`), predictions held in float32; the bootstrap resamples are the same (seed 7), so
   the numbers are identical to a joint evaluation.
8. **The z0 width is the one head short of its tree in the next, ideal and stretch targets; one remedy tried (minor by
   section 9, "loss weights within a factor 2"; written 02:23, after those numbers, before the remedy's).** The ideal
   target at the 3,000 size with the z0 width's loss weight 2 instead of the ruled 1, 5 seeds, 8 bits only (disk).
   It is adopted only if its validation z0 verdict passes with no other head worse; reported either way.
   **Outcome (02:34):** with z0 weight 2 the validation z0 verdict passes (−0.0084 ± 0.0054 nats), so the declared
   rule adopts it; on test it fails z0 (−0.0164 ± 0.0051; weight 1: −0.0065 ± 0.0047) and on H→ττ (−0.0099 ± 0.0036;
   weight 1: −0.0122 ± 0.0040). Reported as found; no test-based switch. The z0 width is within 1-2 % of its tree's
   0.77 nats and sample-dependent at the 3,000 size.
