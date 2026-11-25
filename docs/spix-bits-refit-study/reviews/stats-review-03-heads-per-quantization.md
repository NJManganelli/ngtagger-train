# Statistics review: track-quality heads retrained per quantization scenario

Statistics reviewer, 2026-11-13. One round; read-only. I did not interfere with the running job: I only read its
finished trial records.

What I read:
- `ngtagger-train-spixbits`, branch `spixbits`:
  - `eval_refitq/spixbits/retrain_heads_q.py` (12bf486);
  - `PREREG_heads_q.txt` (654d102);
  - `retrain_heads.py`;
  - `ext_scan.py`, lines 95-160 (the targets and inputs);
  - `heads.py`;
  - `eval_refitq/tagger_sp/joint_heads.py`.
- `parametrization/v2/README.md` and PLAN.md section 7.

Evidence: the 21 finished records in `scratch_local/spixbits/heads_retrained_per_quantization/trials/`. They cover
7 quantization scenarios × 3 detector scenarios, with 24 window records for the selection statistics.

## Verdict: sound as a measurement; the planned conclusion needs a different currency

**What is sound:**
- The split is by event identity, with test events untouched by training and selection.
- (a) and (b) are paired on the same test tracks and the same targets.
- The reference goes through the same selection procedure.
- Truth columns are kept out of the inputs.

**What must change.** The quantity behind "retraining recovers X of the score loss at N bits" — the information gain
over each scenario's own constant — is not comparable across quantization scenarios. The finished records show it
rising with fewer bits in the displaced window. Two HIGH items fix the reading, not the run. Nothing needs to be
retrained, except a cheap recalibration baseline from the stored reference boosters.

---

## HIGH 1: "information" is relative to each scenario's own constant, so (c) is not a ceiling and X is undefined

**Where it comes from:**
- `joint_heads.py:183-191, 257-260`: information = loss(constant) − loss(heads). The constant (log std of the winsorised
  residual) comes from each scenario's own training tracks.
- `retrain_heads_q.py:167`: `Problem(D["y"], D["R"], tr)` is built per scenario.

This is a scale-free measure of how much per-track heterogeneity the heads predict. It is not a measure of score
quality in physical units. Quantization changes that heterogeneity itself:
- **Prompt window:** the constant's d0 width rises from e^3.72 = 41 µm (today) to e^4.27 = 71 µm at 4/4/4/4 (AAAA).
- **Displaced window:** information rises as bits fall. Own minus today, (a) − (c), regression sum:
  - +0.27 nats at AAAA 4/4/4/4;
  - +0.33 at AAAI 4/4/4/4;
  - +0.50 at IAAA 4/4/4/4.
- Even the stale reference heads gain there: (b) − (c) = +0.20 / +0.27 / +0.50.
- In the prompt window, IAAA 8/8/0/0 and AAAI 8/8/0/0 also have (a) > (c): +0.02 and +0.12.

So X = (a − b) / (c − b) has a negative or near-zero denominator in the displaced window, and can exceed 1 in the
prompt window.

**Requested reading (paste):**

> **Same problem.** Compare (a) with (b), and with (b′) of HIGH 2, only on the scenario's own targets:
> - G = info(a) − info(b) = L(b) − L(a), nats per track, per head and window;
> - this is what `own_minus_reference_*` already holds.
>
> **Against today.** Use the absolute per-track loss, never information:
> - L_abs = mean over matched test tracks of [ log σ̂ + r² / (2 σ̂²) ] per width head; the cross-entropy for the clean
>   head;
> - the same common winsorisation cap for a scenario and for today: the larger of the two training caps per head and
>   window;
> - report L_abs(a), L_abs(b), L_abs(c), and the constant's own change ΔL_const = L_const(scenario) − L_const(today),
>   which is the change of the global width;
> - for the d0 head, also as an effective width W_eff = exp(L_abs − ½) in µm.
>
> **"Recovers X".** X = (L_abs(b) − L_abs(a)) / (L_abs(b) − L_abs(c)), always stated with the remainder
> L_abs(a) − L_abs(c). That remainder includes the resolution loss that no retraining can recover.
>
> **Name the head.** Quote the head that the scanned output drives: d0 for the y and β scans, z0 for the x and α
> scans. Do not quote the five-head sum.

## HIGH 2: (b) is largely a calibration offset; add a recalibrated reference (b′) before crediting retraining

**The size of the gap:**
- (a) − (b) is +1.10 nats at AAAI 8/8/0/0 (prompt), +0.47 at IAAA 8/8/0/0, and +0.32 at AAAA and AAAI 4/4/4/4.
- At 8/8/0/0 the reference heads read −999 for angle inputs they never saw. At 4/4/4/4 they predict today's widths for
  residuals about 1.7× wider.
- One constant per head and window removes most of a scale mismatch. If that is most of X, then "retraining recovers
  X" overstates what learned structure buys. A per-link constant is much cheaper than retraining.

**Requested (paste), computed from the stored reference boosters and the scenario's training tracks:**

> **(b′): the reference heads with a one-parameter recalibration per head and window,** fitted by the heads' own loss
> on the scenario's training tracks:
> - width heads: σ̂′² = σ̂² + κ with κ ≥ 0 (quantization adds variance), and σ̂′ = σ̂·e^c as the alternative; choose
>   between the two on validation;
> - clean head: a logit offset.
>
> **Report the split** G = [L(b) − L(b′)] (recalibration) + [L(b′) − L(a)] (retraining proper).

The cost is one 1-D fit per head, with no new boosters.

## MEDIUM 3: the best of 20 on 40 validation events has no skill; report the trial mean beside it

**Evidence** from the finished records:
- the Spearman correlation between validation score and test score across the 20 trials has median 0.00 (prompt;
  range −0.49 to +0.46) and 0.11 (displaced);
- the chosen trial's mean test rank is 8.6 (prompt) and 10.1 (displaced), against 10.5 for a random pick;
- the chosen trial beats the trial mean on test by +0.003 ± 0.007 nats (prompt) and −0.001 ± 0.044 (displaced).

**What this means:**
- **No selection bias.** The test events are independent of the selection, so the reported test numbers are unbiased
  for the chosen model.
- **No selection gain either.** The single model carries its trial noise: sd 0.005-0.02 nats (prompt) and 0.02-0.06
  (displaced).
- **Jitter along scans.** Points of a bit-scan will move by that much from point to point.

**Requested:**
- Keep the physicist's single-best model for deployment.
- For every curve, report also the mean of the test information over the 20 trials, as the stable estimator of "a
  retrained head at N bits". Do the same for (b) over the reference's 20 trials.
- The fairness of (a) against (b) is not at issue: each is selected on its own validation, exactly as deployment would.

## MEDIUM 4: uncertainty and reading across about 64 scenarios

- **Size.** On 122 test events, the paired event-bootstrap sd of (a) − (b) has median 0.025 nats (prompt; range
  0.011-0.053) and 0.063 (displaced; 0.036-0.162). At twice the sd, differences of about 0.05 nats (prompt) and 0.13
  (displaced) are resolvable for the five-head sum.
- **Multiplicity.** 64 × 3 × 2 windows × (sum, clean) is about 770 comparisons. Under the pre-registered 2σ
  single-point rule (`PREREG_heads_q.txt:12-13`), about 35 are "resolved" by chance.
- **What the bootstrap misses.** It covers the test sample only. The trial sd covers seeds on a fixed training sample.
  Neither covers the training sample itself (338 events).
- **What is stored.** `boot_diff` (`retrain_heads_q.py:137-149`) returns only the sd. Curve-level inference is
  therefore impossible later, although the same 122 test events, and the same seeded weights (line 144), are shared by
  every scenario.

**Requested (paste):**

> **Store, per scenario and window,** the per-test-event sums of the per-track losses, and their counts per head, for:
> - own best;
> - reference best;
> - the own and reference trial means;
> - the constant.
>
> That is about 30 kB per scenario, so the outputs stay under 0.1 GB.
>
> **Read curves, not points.** For each one-at-a-time scan, the 16-bit list and the bending family, per detector
> scenario and window: in each replica (the same event weights for all scenarios), fit the paired difference against
> bits, or against log2(step), by weighted least squares.
> - A trend is claimed only if its slope differs from 0 by more than 3 sd. That is about 130 tests, so about 0.4 are
>   expected by chance.
> - Single points are descriptive, with their bands.
> - For "bits at which retraining stops mattering", use round 1's rule: running maximum from the finest value inside
>   each replica, then the 90 % quantile.
>
> **Total uncertainty:** √(sd_boot² + sd_trial² + sd_train²), not the larger of the first two.
> - sd_train is sized once: retrain trial 0 on 5 event-bootstrap resamples of the training events, for "implemented
>   now" and for 4/4/4/4, in both windows.

## MEDIUM 5: windows routed by each scenario's own |d0| change the populations being compared

`retrain_heads_q.py:164` routes tracks by the scenario's own |d0|.
- (a) and (b) see the same tracks.
- (c) sees today's routing. In IAAA 4/4/4/4 the displaced test window grows from 12,435 to 13,892 tracks, and the
  prompt one shrinks from 19,112 to 17,655.

**Requested:**
- Report, beside the per-window numbers, the track-weighted average over both windows on the fixed matched test
  population.
- Report the 2 × 2 migration counts per origin (prompt, b/c, other).
- Label the per-window comparisons with (c) as different populations.

## MEDIUM 6: clean head and the stand-in classes

- **The base rate moves.** The clean head's information is bounded by the label entropy, and the clean fraction
  changes per scenario. Report info / H(clean fraction), or AUC with the clean fraction beside it.
- **A truth-correlated cue from the emulation.**
  - Class-C clusters (no angle truth) keep their CNN angles and are never correct hits. Class-T clusters get network
    draws.
  - So the heads can learn "CNN-like angle pulls mean a wrong hit". The cue exists in today's tracks too, but its size
    changes with the scenario.
  - Requested: report, beside every clean-head number, the class-C share of wrong accepted hits per scenario (already
    measured in section 6). Draw no conclusion from a clean-head change carried by class C.

## MEDIUM 7: leakage: none in the reported test numbers; one caution for downstream use

- **Inputs.** They are the OT track's 13 (`HD.matrix` on nano branches screened by `refuse_truth`) plus the replay's 25
  (`heads.replay_columns`, reco only). No truth column is an input.
- **Targets.** They use the OT track's particle; that is correct as a target.
- **The clean label** (`ext_scan.py:150-154`): an accepted hit whose cluster's dominant particle is not the OT track's
  particle. This matches the deployed "otlink" rule. A track without a refit counts as clean if it is genuine, also as
  deployed.
- **The five files shared with the parametrization** do not leak into these test numbers.
- **Caution for downstream use.** If these models are evaluated inside the parametrization closure (heads on real
  against emulated inputs), use the tagger's test events only. On training events, a head has seen the real scenario
  version of the very track whose emulated copy it scores.

---

## LOW (one round only)

- **k_bend** is re-measured per scenario (`retrain_heads_q.py:125-127`), so it absorbs a scenario's global 1/R scale
  bias. Pass the "implemented now" value to every scenario.
- **Winsorisation caps** are per scenario (`joint_heads.py:174`). That is fine within (a)/(b); use the common cap of
  HIGH 1 for anything against today.
- **The pilot** looked at test numbers (`PREREG_heads_q.txt:14-15`). The recipe was not changed afterwards, so state it
  and move on.
- **Downstream comparisons:** any tagger study with these heads compares them with the five-file reference heads,
  never with the full-sample deployed or per-detector-scenario heads. The sample-size handicap is about ×4.
- **Ensemble:** the mean margin over the 20 trials would be more stable than the single best. This is not requested
  against the ruling; record it only if the deployment choice is revisited.
- **Trial sd:** `np.std` uses ddof 0; ddof 1 is about 2.5 % larger. Negligible.
