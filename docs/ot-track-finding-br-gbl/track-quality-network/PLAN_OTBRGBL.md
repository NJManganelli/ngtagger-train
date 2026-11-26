# The track-quality network and the clean forest on the OT ranking + broken-line chain's own tracks: plan (_OTBRGBL)

Written Thu Nov 26 11:32-11:34 CST 2026 (`date`), before any number of this study was computed. Every model, table,
heading and output file of this study carries the postfix **`_OTBRGBL`**: it reads the tracks of the OT ranking +
broken-line chain of `doc-archive/ot-track-finding-br-gbl/` (its prompt chain and its displaced chain), and nothing
else. The finished `_OT` study (`PLAN.md` beside this file; it read the hybrid's `L1TTrack`) stays as it is, a
reference only; nothing in it is redone.

**The goal (the physicist, 2026-11-26):** "the goal is to take the latency improvements of the ranking + broken-line
fit and improve over the KF with the track-MVAs". The comparison is **the hybrid's Kalman filter + its TrackQuality
BDT alone**, not the `_OT` network.

**Terms** as in `PLAN.md` (width, information, start-radius output, correction, clean track, paired error, surface).
New ones:
- **Prompt chain:** the OT study's prompt end state (the rule's line 3': the charge bit in the coefficient key with
  its fallback, the D1D2 / D3D4 sets charge-averaged, and the field correction after the fit; τ 0.6, χ² / ndf < 30,
  price 50, 50 × 3 rankers). Its fit has **4 parameters (1/R, φ0, tan λ, z0; d0 = 0)**.
- **Displaced chain:** the OT study's displaced chain (ported front end, seed filter, triplet seeds, 5-parameter
  broken-line fit with d0 free), recorded at its **loose point τ 0.3, no χ² cut**, so that a cut on the clean output can
  reach both of the OT study's working points ((a) τ 0.3, no χ² cut; (b) τ 0.9, χ² / ndf < 3). Its parameters are
  recorded without and with the displaced field correction. **The default is the field-corrected set** (the
  physicist, 2026-11-26, relayed about 11:33: "In BR-GBL it's a yes, in the hybrid algo it's a no"): the inputs, targets
  and resolution comparisons of the displaced chain use the corrected parameters; the uncorrected set is carried as
  extra columns only (not an input, not a headline).
- **Chosen stub's score:** the ranking forest's score of the stub the chain kept on a surface.
- **Layout (i) separate:** one network and one clean forest per chain. **Layout (ii) shared:** one network and one
  clean forest for both chains, the seed type (12 types: 8 prompt, 4 triplet; it carries which chain) as an input.

Truth is used only for labels, targets, loss weights and evaluation.

---

## 1. Tracks, files, roles

- **Source:** the OT agent's records of both chains on all 13 files (canon_v5 AAAA nano). Per track: parameters, seed
  type, per-surface stub index, the u / v residuals of the chain's own fit, the chosen stub's score, the skip and
  second-choice flags, the χ² terms, the hit pattern; truth in a separate array; a README of the columns. The record
  format is adapted to when the README exists (code only; definitions as below).
- **Check, stated in the results:** the training tracks are the chain's tracks. Per file, the record's track count,
  seed types and parameters are compared with the OT study's own stored outputs of the same end state and point
  (`final_p2c_cap8_qxf2_*` for the prompt chain, the displaced loose point's records); the stub indices are checked
  against `L1TOTStub` (layer, position), and every stub index points to a stub of the right surface.
- **Roles (unchanged):** training TTbar 1, 2, 3, 5, 7; validation TTbar 8 (every choice); test TTbar 9, 10 (the
  verdicts); second test H→ττ 1-5 (no choice of any kind). **Never opened:** TTbar 4, 6, H→ττ 7, 8 (the path function
  refuses them).
- **The chains' own training-file caveat:** the chains' rankers and coefficient tables were built on the same training
  files, so the chain is in-sample there (as for the SmartPixels BR-GBL track MVAs). Stated, not corrected.

## 2. Inputs (the common list_OTBRGBL, per chain), the `PLAN.md` section 2 rules adapted

Only what the chain has at the end of its fit. Per-surface quantities forwarded the same way for every surface; no
"has-X" counts; no best / nearest / largest-of inputs.

**Track block:** 1/R, φ0 relative to the nonant centre, tan λ, z0 (the chain's output parameters, after the field
correction on both chains). **No d0 value in the shared layers** (the `_OT` lesson: it teaches the clean and width outputs to
penalise displaced tracks, and a correction that sees it learns the beam-line prior). The displaced chain's fitted
|d0| goes late into the start-radius output only (as in `_OT`); the prompt chain has no fitted d0, so there its
start-radius output reads the shared layers only (in the shared layout the late input is 0 for prompt tracks, and
the seed-type bits say which chain).

**Fit block:** the chain's χ² r-φ / ndf and χ² r-z / ndf (as recorded), the bend χ² (Σ bend residual² / 0.483² over
the track's stubs / their number, the CMSSW definition, from the per-surface bend residuals below), the number of
stubs, nlaymiss_interior (CMSSW's definition on the record's hit pattern), the hit-pattern bits. This is a superset of
today's BDT's seven inputs (tanl, z0_scaled, bendchi2_bin, nstub, nlaymiss_interior, chi2rphi_bin, chi2rz_bin); the
two counts are kept because today's BDT has them (a popcount).

**Seed type:** one bit per type (prompt chain 8; displaced chain 4; shared layout 12).

**Per surface s of the 11 (L1-L6, D1-D5):**
- `present`: the track has a stub on s (also the validity bit of the stub quantities below);
- `u`, `v`: the stub's post-fit residuals from the chain's own fit (r-φ, and r-z where the chain measures it), as
  recorded; absent: 0;
- `bend`: the stub's front-end bend (`L1TOTStub_bend`, sign flipped on negative-z discs, CMSSW's convention);
- `dbend`: bend − predicted bend from the chain's 1/R (the `_OT` bend table: k per module class from training-file
  track stubs, no truth; checked again here against the χ² it implies);
- `score`: the chosen stub's ranking score (as recorded; absent: 0);
- `skip`: the chain skipped s by choice (one bit); `second`: the chain kept its second choice on s (one bit);
- discs only: `ps` (PS module, one bit).
These are decisions and outputs the chain already makes per surface, forwarded as they are; none is a best-of choice
made for the MVA.

**Ablation (declared):** the network without the 11 `score` inputs, at the low target's smallest size, every layout.

**Truth screen:** every input name through `refuse_truth_inputs` (tp, gen, genuine, looselyGenuine, combinatoric,
unknown, own, label, truth); every record column that feeds an input checked against the README (and every nano
column by its title: "TRUTH-ONLY", "TrackingParticle", "TTTrackAssociationMap"). Truth columns are read only into the
truth array.

**Encoding for the network:** `PLAN.md`'s (`encoders.py`): linear for 1/R, φ0, tan λ, z0, bends, counts; log1p for
the χ² terms; signed log1p for the residuals and bend residuals; −log2(1 − x) for the scores (crowded near 1); a
power-of-two scale, saturation at the 99.9 % point; absent values exactly 0 with their validity bit.

## 3. Labels, targets, metrics (the SmartPixels / `_OT` definitions)

- **Particle of a track:** the nano-only TTTrackAssociator emulation of the OT study (`otcommon.track_tp`: the unique
  particle credited on ≥ n − 1 of the n stubs, ≥ 2 stubs without a credit veto). **Matched** = it has one.
- **Clean label:** every stub of the track is genuine (both clusters from one particle) and from that one particle
  (TTTrackAssociationMap's "genuine", emulated from the stub truth columns).
- **Width targets:** residuals track − truth: d0, z0 [µm]; tan λ [10⁻⁵]; 1/R [10⁻⁶ cm⁻¹] against q k / pT with k
  from clean matched training tracks; φ0 [µrad, wrapped]. Winsorised at the 99.5 % |r| point of training tracks; loss
  F + r² e^(−2F) / 2; matched tracks. **Prompt chain d0:** the fit's d0 is 0, so the d0 width estimates the spread of
  the true d0 around the network's own d0 estimate where one exists in the target level, else around 0.
- **Start radius:** r_prod of the particle; the 9 thresholds 0.01, 0.03, 0.1, 0.3, 1.0, 2.85, 5.95, 10.33, 14.49 cm;
  log-loss per (track, threshold).
- **Corrections:** t = truth − fit, Huber (δ = 1) of (output − t) / σ_track, σ_track a loss weight only (the chain's
  own σ where recorded, else the training spread per seed type and |η| bin of 0.4); t / σ clipped to ±20. **On the
  prompt chain d0 = 0 in the fit, so the d0 output is a real d0 estimate** (target = true d0).
- **d0 forms:** both measured, as in `_OT`: the natural mix, and the loss weighted so that |true d0| is flat over
  0-1 mm (100 µm bins + one open bin; d0 term only). Each with the `_OT` diagnostics: R² of predicting the fit's own d0
  from the inputs (displaced chain), the slope of the d0 output on the fit's d0, and the pull toward zero (median of
  (estimate − true) × sign(true) for |true d0| > 100 µm).
- **Classes:** prompt (r_prod ≤ 0.1 cm), b/c daughters, displaced (r_prod > 0.1 cm), all matched.
- **Errors:** paired event bootstrap, 200 resamples, seed 7.

## 4. Models

- **trees_OTBRGBL** per head and per layout, the SmartPixels recipe (`PLAN.md` section 4: widths 100 × 3 Gaussian
  likelihood; start radius cumulative depth 4 × 150 with the same late |d0| input as the network; corrections 100 × 3
  Huber in σ units, loss scaled by median σ²). **10 trials** each (trial 0 deterministic), best by validation loss.
- **clean trees_OTBRGBL:** logistic, 100 × 3 and 100 × 4, 10 trials, per layout; plus the same recipe on only today's
  seven BDT inputs (the decomposition).
- **network_OTBRGBL:** `_OT`'s shape and recipe (trunk H1, H2 ReLU; linear widths and corrections; start radius
  K → 9 knots falling by construction; distillation share 0.5 from trees_OTBRGBL; AdamW 3·10⁻³ cosine, 80 passes,
  QAT 8 and 6 bits 25 passes; power-of-two scales). Ladder (12, 12, 8), (26, 16, 12), (48, 24, 16). Targets: low
  (start + d0 width + d0 output), next (+ z0 width + z0 correction), ideal (five widths + start), stretch (+ five
  corrections). Loss weights as `_OT` (d0 6, z0 1, tan λ 2, 1/R 4, φ 4, start 1, corrections 5).
- **Trials: 3 seeds per network configuration** (reduced from 5 for time and disk; reported). Trial rule as `_OT`
  (non-finite = failed; outlying = validation objective above the median by more than 2 % of the median's gain over
  the constant prediction; the best remaining by validation objective).

## 5. Verdicts per head and target (declared now)

- **Widths and start radius:** not worse than trees_OTBRGBL beyond 2 paired errors on test TTbar 9, 10, at 8 bits
  (float and 6 bits reported; validation and H→ττ reported).
- **Corrections (z0, tan λ, 1/R, φ0, and d0 on the displaced chain):** worse than the chain's fit in no class beyond 2
  paired errors (core), and "improves" when also better in a class with neither the RMS nor the 95 % width worse
  there.
- **The prompt chain's d0 estimate** (no fit d0 to compare with): it passes when, on particles both find, its core is
  not worse than the hybrid's 5-parameter Kalman filter d0 (`L1TTrack_d0`) beyond 2 paired errors in the b/c-daughter
  and displaced classes, and its pull toward zero is reported per form. The prompt class is reported, not in the
  rule (d0 = 0 is already right there).
- **A target level is met** at a size and layout when every head of it passes. The recommended size is the smallest
  that meets it on test (test-informed, labelled so); H→ττ is its untouched check.
- **Layouts:** the shared layout (ii) is "as good" when, at the same size, no head of either chain is worse than the
  separate layout (i) beyond 2 paired errors; both are reported with their costs (the separate layout is two networks
  in hardware).
- **Score ablation:** reported as the change per head; no pass line.

## 6. Comparisons against the baseline (the hybrid's Kalman filter + its TrackQuality BDT alone)

**Baselines (checked), exactly as the nano gives them, with no correction of any kind** (no field correction; the
physicist: "in the hybrid algo it's a no"):
- prompt: `L1TTrack` (the 5-parameter Kalman filter, `promptHnpar = 5`; labelled so everywhere) with `trkMVA1`
  (today's TrackQuality BDT);
- displaced: `L1TExtTrack` (5-parameter, extended seeding) with its `trkMVA1`. Checked (format only): the column is
  filled (2,107 distinct values in 10 events of TTbar 1, 0.005-0.9999); `trkMVA2` and `trkMVA3` are 0. In the
  producer (`L1FPGATrackProducer.cc`) the BDT runs whenever the fit is not a fake fit; the extended producer is a clone
  of the prompt one with the same model file, so **`L1TExtTrack_trkMVA1` is the prompt-trained TrackQuality BDT applied
  to the extended tracks**, not a displaced-trained model. Stated with every displaced comparison.

**1. Selection.** Per-particle efficiency against fakes per event, after a cut on the clean output (chain + clean
forest), against the hybrid after a cut on `trkMVA1` (hybrid + BDT); duplicates per event beside them.
- Prompt: the OT study's prompt-particle denominator (in time, charged, pT > 2 GeV, |η| < 2.4, |z0| < 15 cm, |d0| < 1 cm,
  credited on ≥ 4 OT stubs on ≥ 4 surfaces), its track-to-particle rule, fakes = tracks with no particle.
- Displaced: the OT study's displaced-particle definition (part B2) and its output (prompt-chain tracks ∪ displaced
  chain tracks, its duplicate removal), against `L1TExtTrack`; efficiency also against |d0| and production radius.
- **Curves:** each side's cut scanned (clean output: 0 to 1 in steps of 0.02, and every distinct value of `trkMVA1`'s
  cut grid at the same steps), on test, with paired errors at the points below.
- **Matched-fake points (chosen on validation, applied on test):** (P0) the hybrid with no cut against the chain at the
  clean-output cut that gives the hybrid's validation fakes per event; (P1, P2) the hybrid at the `trkMVA1` cuts that
  keep 50 % and 25 % of its uncut validation fakes, against the chain at the same validation fakes. Displaced: the same
  three points against `L1TExtTrack`, and the chain's own two working points (a), (b) reproduced by a clean cut.
- In both, the chain is used at its recorded point (prompt τ 0.6, χ² / ndf < 30; displaced loose).

**2. Resolution.** Cores (half 16-84 %) and 95 % half-widths of (estimate − truth), after this study's corrections,
against the hybrid's parameters (`L1TTrack`, labelled 5-parameter; `L1TExtTrack`), on particles both find (each
side's best-matched track), per class; paired. The chain's side uses its field-corrected parameters (both chains);
the hybrid's side is the nano's, uncorrected. Also the chain's fit alone (before this study's corrections), so the
corrections' share is visible. The 4-parameter hybrid emulation is not used (not a baseline the physicist named).

**3. Widths and start radius** (no counterpart in the baseline): information against trees_OTBRGBL (section 5) and
**calibration**: the pull (estimate − truth) / σ̂: its core (half 16-84 %, ideal 1) and 95 % half-width (ideal 1.96),
per parameter and class, network and trees; the start-radius output's calibration as the observed fraction produced
beyond R in bins of predicted probability (deciles), per threshold group.

**4. Costs and latency.** Chain + network against hybrid + today's BDT, per Apollo:
- the chain: the OT study's per-stage latencies and resources (RESULTS.md phase 2 section C and the phase-3 cost rows:
  the replaced span 1.23-1.29 µs + 11 ns for the field correction, against the hybrid's 2.54-2.99 µs on the same step
  model; displaced part B6) — quoted, not recomputed;
- today's BDT: 3 clocks at 240 MHz (12.5 ns) or 13 clocks at 360 MHz (36 ns), 2 copies, 3.3k LUTs, 0 DSPs [L, as
  quoted there];
- network and clean forest: `_OT`'s cost model (multiplications, DSPs packed and unpacked, LUTs, flip-flops, clocks
  at 360 MHz; da4ml for the all-LUT alternative; the ap_fixed bit-exactness check on the deployed network);
- copies per Apollo from the chain's own output rate: tracks per nonant-event at the 99.9 % point against 162 clocks
  (one track per clock per copy); per layout (separate = both networks present);
- totals as % of one VU13P and of the Apollo; the latency sum: chain span + network clocks against hybrid span +
  BDT clocks.

## 7. Jobs, disk, rules

- Lane: one heavy job at a time, ≤ 3 threads, < 1.4 GB, dry runs first; the driver yields to waiting jobs (the OT
  agent's fair queue alternation) and checks ≥ 12.5 GiB free on the internal disk before every job (stops otherwise).
- **No heavy job before the coordinator says the records exist.**
- Disk budget 1.0 GB, in a new folder `~/smartpixels/scratch_local/ot_tf_tq_net/out_OTBRGBL/` (internal disk);
  predictions stored float16 (TTbar test at all formats; validation and H→ττ at 8 bits only). Nothing written into
  `out/models` or `out/superseded` (links to WDMac), nothing to WDMac except the lane guard's lock and log lines.
  Nothing deleted; superseded files moved aside.
- Code: the `_OT` scripts reused with the output folder, the feature file and the postfix as parameters (default
  unchanged, so the `_OT` study is untouched); one new feature builder for the record format. `_OT` files are never
  overwritten.
- No git, no CMSSW edits, no EOS.

## 8. Material and minor deviations (declared)

- **Material** (back to the coordinator first): training on tracks that are not the chains' (including the KF tracks or
  the 4-parameter emulation); a truth-derived input; a test file used for any choice; other file roles; another
  label, target, baseline or metric definition than sections 3 and 6; a verdict rule changed after numbers; the
  uncorrected displaced parameters used as inputs or headline, or any correction applied to the hybrid baseline.
- **Minor** (documented, work continues): record-format adaptations that keep the definitions; an input the records
  do not carry (named, left out, reported); recipe settings chosen on validation (loss weights within a factor 2);
  sizes ±25 %; trials 3-5 per network, ≥ 10 per tree; a target level, layout or point dropped for time (reported);
  encoder details; cost-model constants.

## 9. Deviations from this plan

Recorded as they happen, each before the numbers it affects were seen (times CST, from `date`).

1. **The clean label's emulation (minor; 12:05 CST, before any study number).** Section 3 declares TTTrackAssociationMap's
   "genuine", emulated from the stub truth, and in brackets "both clusters from one particle". A construction check on
   validation TTbar 8 against the nano's own `L1TTrack_genuine` (18,809 L1TTrack tracks): the both-clusters forms agree
   on 92.5 % (`L1TOTStub_tpIdx`) and 97.2 % (inner = outer = particle) of the tracks, the either-cluster form on
   **99.1 %** (it never calls a non-genuine track clean). So the emulation used is: matched, and every stub (seed stubs
   included) has the particle on its inner or outer cluster; it equals the records' `label_clean`. The same rule is
   applied to the hybrid's tracks wherever they are compared. Probe: `probe_clean.py`.
2. **Bend residual (minor):** the records' `bendres` (the chain's own, from the seed's 1/R and the chain's bend table)
   is forwarded instead of recomputing it with the `_OT` table: it is the quantity the chain's hardware has.
3. **Residual form (declared choice):** `u_fit`, `v_fit` (against the fitted helix; they include the
   multiple-scattering displacement), as section 2 says ("post-fit residuals"); `u_seed`, `v_seed` are not forwarded.
   `v` is 0 for 2S stubs (not measured). `best_score` is not forwarded (a best-of quantity; the chosen stub's score is).
4. **In-sample (accepted by the physicist):** the training files are in-sample for the chain's forests, seed filter,
   tables and field correction.
5. **The displaced records' duplicate removal ran against the 62-slot phase-2 prompt chain** (point (a)), not the
   prompt end state whose records are used here as the prompt side (the OT agent: minor, small). The displaced
   selection comparison therefore uses prompt end-state tracks ∪ displaced records, without a second duplicate
   removal between them; the point-(a) numbers are not reproduced exactly (reported).
6. **Operations (minor; 12:02-12:19, before any network number).** The per-file builder first held every `L1TTP`
   particle (about 130,000 per event) and was stopped by the guard at 1.49-1.70 GB; it now keeps the denominators'
   particles only and reads the nano 10 events at a time. The shared layout's start-radius forest computes its
   validation loss one threshold at a time (`trees2.py`; the same trials and settings; peak 1.38 GB). The network's
   fixed-point calibration sample is min(50,000, training tracks) (the displaced chain has 36,850). Counts: prompt
   209,484 and displaced 75,095 tracks (the README's per-file counts; its totals carry a typo).
7. **Two flaws in the declared correction recipe, fixed under new names (written 12:35 CST, after the first low-target
   numbers, before any number of the fixed runs; flagged to the coordinator).**
   (a) On the prompt chain the fit's d0 is 0, so section 3's loss unit "the training spread per seed type and |η| bin"
   is the spread of the true d0 itself: about 10 µm (the beam spot; 90 % of the bins 9.8-13.3 µm). With the declared
   clip of t / σ at ±20, the prompt chain's d0 target was clipped at about ±200 µm, for trees and networks alike: such an
   output cannot be the "real d0 estimate" section 3 asks for. **Fix:** on prompt-chain tracks the d0 loss unit is a
   constant 500 µm, the scale of an OT-only d0 measurement (the 5-parameter KF's prompt core in `_OT`: 607 µm), so the
   clip covers ±1 cm. Forests `*_s500_*`.
   (b) The network's corrections were linear outputs in physical units starting at 0; on the displaced chain they
   stayed near 0 (−2 to −7 µm in the displaced chain's prompt-class d0 core) where the forest moved 2.1 mm: the weights
   cannot grow to millimetre-scale outputs within the recipe's steps. **Fix:** each correction output is multiplied
   by the same loss unit (a constant table per seed type and |η| bin, one table multiply per corrected parameter in
   hardware), so the network learns t / σ, the loss's own unit. Networks `*_cs_*` (they also use (a)).
   The first low-target runs (unscaled, 10 µm unit) stay on disk and in the tables as the declared form; the ideal
   target has no corrections and is unaffected.
8. **Disk and formats (minor; 12:57).** The ideal and stretch runs store their 8-bit predictions only (float16), to
   stay within the 1.0 GB budget; their verdicts are at 8 bits (the declared headline format); float and 6 bits are
   reported for the low target. The next and stretch targets are run in the deviation-7 form only (`_cs`); the
   declared form exists for the low target. Trials: 3 seeds per network configuration, 10 per tree (declared).
9. **Additions at the coordinator's request (13:00, before their numbers):** (i) the d0 (and other parameters')
   resolution after selection, both sides cut at the matched points of section 6.1 (`resolution_after_selection` in
   `cmp_*.json`); (ii) the track rate per chain for the separate layout (`rate_per_chain` in `cost_all_OTBRGBL.json`).
10. **Finding, not re-run (15:15):** the separate prompt-chain ideal networks (no d0 output) took their validation-best
    pass at 1-11 of 80: on the prompt chain the d0 width without a d0 estimate is the spread of the true d0 (heavy
    tails), which dominates the early-stopping objective, so the other heads are under-trained (the 7,144 network is
    worse than its trees on four widths and the start radius). The shared ideal network, whose objective is diluted
    by the displaced tracks, trains normally. A remedy (a lower d0 weight on the prompt chain, or early stopping on
    the other heads) is a recipe choice for the physicist; not done.
