# Statistics review: section 7b, applying a bit allocation to an existing production

Statistics reviewer, 2026-11-11. I reviewed section 7b only; the rest of revision 1 was out of scope. Read-only, and
no jobs were run.

What I checked against:
- PLAN.md, sections 5-9 (only for what 7b uses);
- `tagger_sp/common.py` and `slimtier.py`, for the tagger's track collection;
- the column list of the local slim-tier file `~/smartpixels/taggertier.root`;
- `trackmva.py`;
- my round-1 review (`stats-review-01.md`).

## Verdict: APPROVE-WITH-CHANGES

Emulating allocations from today's tracks is sound and cheap, and per-track paired changes are the right source. Four
parts of the section need replacing before it can carry jet-tagging studies:
- the model of the change;
- how the quantities of one track move together;
- the population the tables are fitted on;
- the closure rule.

Every replacement below fits inside correctionlib's own means:
- hashed random numbers (`hashprng`);
- `transform` nodes;
- `binning` nodes on a uniform draw u, with per-bin linear formulas.

The added effort is about 1 day on top of the section's 2 days. The lane cost is the extended-collection arms of
finding 3.

How to read the tags:
- **HIGH:** must be in the plan before 7b is built.
- **MEDIUM:** adopt it, or ship the deviation documented.
- **LOW:** optional; one line each.

---

## 1. HIGH: model the two observed parts of the change, not a fitted core + tail mixture

**Why q' = q + δ with δ ~ core Gaussian ⊕ f_t × wide Gaussian is neither adequate nor well identified:**
- **The mixture is weakly identified.** With a small f_t, the fit trades f_t against σ_t, and it is unstable in thin
  cells. With the plan's cell axes (allocation × pT × |η| × innermost layer × accepted hits × window, about 300 cells
  per allocation), 36,000 fit tracks give about 120 tracks per cell.
- **The label is observed, so nothing needs fitting.** The scan already gives the label of every track: section 6
  refits each arm on today's clusters.
  - The precision part per track is Δ_prec = q(arm, today's clusters forced) − q(today).
  - The hit-choice part is Δ_choice = q(arm) − q(arm, forced). It is exactly 0 for tracks whose accepted clusters did
    not change.
- **The precision part is not Gaussian.** Quantization errors are bounded and uniform-like. Where one layer dominates,
  a uniform error has a 68 % width of 1.18 × its RMS. A Gaussian matched on the RMS misses the 68 % width by about
  15 %; matched on the width, it gives tails the arm does not have. Either way the 10 % closure fails.
- **The precision part is correlated with today's residual.** The weights move away from degraded layers, so
  Cov(r_today, Δ_prec) < 0. Adding an independent draw from the marginal of Δ therefore overstates the width.
- **The hit-choice part depends on today's track.**
  - A "fix" (today had a wrong cluster and the arm the right one) has Δ ≈ −r_today.
  - Drawn independently and added to another track, a fix becomes a new tail.
  - Arms with network angles but quantized positions both fix and break tracks relative to today.

**An empirical-quantile draw is the right tool and fits in correctionlib.** Use u from `hashprng` (`stdflat`), then a
`binning` on u whose bins carry linear formulas in u (a piecewise-linear inverse CDF).

**Requested model (paste):**

> **1. State.** A track is "changed" with probability p(cell): its accepted clusters, or whether its refit ran, differ
> from today's. The share is observed directly (no fit). It is drawn from u_state.
>
> **2. Same clusters (precision only).**
> - q' = q + λ_q(cell) · σ_today(q) · ε_q, for each of d0, z0, tan λ, 1/R and φ0.
> - ε_q comes from the empirical inverse CDF of Δ_prec / σ_today. Use all tracks of the forced refits, not only those
>   whose clusters stayed the same.
> - λ_q is set by a 1-D root find so that W68(r_today + λ σ ε) = W68(r_arm, forced) per cell. That corrects for
>   Cov(r_today, Δ_prec); λ ≈ 1 when |corr| < 0.1.
> - The hits and the layer mask are unchanged, by definition of this state.
>
> **3. Changed.** Draw one donor from the cell's changed tracks with the track's rank draw u_rank (finding 2), and
> take the donor's changes.
> - Tracks with a matched particle: q' = truth + σ_today,track × (r_arm / σ_today)_donor. The residual is replaced,
>   which handles fixes and breaks alike.
> - Tracks without a matched particle: q' = q + σ_today × (Δ / σ_today)_donor, with donors taken from unmatched
>   changed tracks.
>
> **4. No mixture likelihood anywhere.**
> - Knots: u = 0.01, 0.025, 0.05, 0.1, …, 0.9, 0.95, 0.975, 0.99, clamped at the ends.
> - If a parametric form is kept anyway: σ_c = W68 / 0.9945 on unchanged tracks, f_t = the observed changed share,
>   σ_t = W68 of the changed tracks.
>
> **5. Minimum counts.** Counts are of today's population, so they do not depend on the arm; freeze them before any arm
> is read.
> - p(cell): n ≥ 1,000 tracks, so that p has a relative sd ≤ 15 % at p ≥ 4 %.
> - λ: n ≥ 400 per (|η| × pT × window).
> - Kernel shape: pooled per (|η|, window), n ≥ 2,000 (≥ 20 tracks beyond the 1 % knots).
> - Changed donors: ≥ 200 per pooled cell (|η| × window); with fewer, use only the 5-95 % knots.
> - Pooling order: today's clean-score tercile → today's window multiplicity → pT → |η|.
>
> **6. Cell axes for the precision part.** Drop "accepted hits" and "innermost layer hit". σ_today already carries the
> hit pattern, and the axes multiply cells beyond the statistics.

## 2. HIGH: one latent draw per track, so that the parameter, its predicted width, the χ² and the clean score move together

**The problem.** A tagger learns from the joint behaviour of one track. A new d0 tail on a track that keeps a high
clean score and today's χ² creates a "good-quality displaced prompt track" that does not exist in the actual arm. That
shifts light-jet mistags.

The plan has two weaknesses here:
- d0 and z0 are independent unless |corr| > 0.1, and there is no coupling to the scores;
- the predicted width is "moved consistently with the parameter's own smear". That is an assumption: deployed heads
  trained at today's precision need not widen their prediction (see finding 5).

**Requested rule (paste):**

> **Draws.** u_state, u_rank, u_z, u_s = `hashprng` (`stdflat`) of (run, lumi, event, track key, salt), with one salt
> per role. The allocation is not in the hash, so all allocations share the draws (common random numbers). With nested
> shares p, a track changed at a finer allocation is then also changed at a coarser one.
>
> **Changed state.** The donor picked by u_rank supplies every quantity: residuals, Δ log predicted widths,
> Δ logit clean, Δ log χ² sums, and the arm's hits, mask and window. The joint behaviour is then the donor's, exactly.
> In correctionlib this is K equal-probability bins on u_rank per quantity; the same u picks the same donor in every
> quantity.
>
> **Same state:**
> - **d0** from ε_d0 = F⁻¹(u_rank).
> - **z0** from a Gaussian copula. With z_r and z_2 standard-normal `hashprng` draws (u_rank = Φ(z_r)), the z0 draw
>   uses u_z = Φ(ρ_dz · z_r + √(1 − ρ_dz²) · z_2). Φ comes from `erf` in a formula node. ρ_dz is the normal-score
>   correlation of (Δd0, Δz0) in the cell; set it to 0 if |ρ_dz| < 0.1.
> - **Scores** (natural variable: logit clean, log width, log χ²): s' = a + b·s + σ_s·η, where η is the score's
>   standardized empirical residual.
>   - If the score residual's Spearman correlation with |Δd0|/σ in the cell is ≥ 0.1, take η's draw from u_rank,
>     conditioned on |2 u_rank − 1| in the three intervals [0, 0.5), [0.5, 0.9), [0.9, 1].
>   - Otherwise take η's draw from u_s.

## 3. HIGH: build the tables on the tagger's own track collection, and condition on today's reconstructed values only

**Facts:**
- **The tagger reads the extended collection.** `tagger_sp` uses `canonical_ext`, and the slim tier holds
  `L1TSmartPixelsExtTrack`. The jet constituents point into it.
- **The scan does not.** Section 6 runs on the prompt collection. The extended collection and the deployed-head scores
  exist only for the about 10 arms of section 7, item 4. Groups 1-2 would therefore be applied to a different track
  population, and group 3 cannot be built for most allocations.
- **The cells use truth.** The section 6 population and its cells use the matched particle's pT and |η|. The tagger
  sees every extended track, including unmatched ones, which have no particle values.

**Requested rule (paste):**

> **Collection.**
> - Every 7b table is fitted on the extended collection, from arms run on it, with the deployed heads scored on each.
> - Only allocations run this way are shipped.
> - If the extended replay does not close (section 7, item 1), 7b is not shipped for jet tagging.
>
> **Fit population.** Every refitted extended track, matched or not. Unmatched tracks get their own state shares and
> donors.
>
> **Conditioning variables:** today's reconstructed values only:
> - pT (2-3, 3-5, ≥ 5 GeV);
> - |η| (3 cells);
> - window, by today's d0;
> - today's innermost-window multiplicity (`spixMaxWindowMult` ≤ 1, ≥ 2): a density proxy, since hit-choice changes
>   concentrate in jet cores;
> - today's clean-score tercile: separates fixes from breaks;
> - for donors, today's layer-mask class (the top 3 masks, and "other").
>
> **Truth** (`otTp_d0`, `otTp_z0`, present in the slim tier) enters only in the residual replacement of matched
> changed tracks.
>
> **Baseline identity.** The tables are changes from canon_v5's v3 "implemented now", while the slim tier is a separate
> grid production. Before use, today's slim-tier tracks and canon_v5's must agree within 3 sd per cell (different
> events, same process) in:
> - W68 of the d0 and z0 residuals;
> - the pull widths;
> - the quantiles of every head output;
> - the payload hash.

## 4. HIGH: closure that matches "the tagger's inputs are realistic"

**The problems:**
- **The tolerance is as large as the effect.** A 10 % tolerance on W68 equals the "+10 %" the study decides on. An
  emulation can pass while turning a within-10 % allocation into a +20 % one.
- **"Tails only, minor" is backwards for b-tagging.** The prompt fake-displaced tail sets the light-jet mistag rate.
- **Too few test events.** 200 events give few cells with ≥ 1,000 tracks: prompt tracks of ≥ 5 GeV in the two forward
  |η| cells hold about 400-500.
- **Marginal checks miss joint errors.** A marginal-only closure passes when the joint behaviour of finding 2 is
  wrong.

**Requested rule (paste):**

> **Cross-fit by event.**
> - fold = hash(run, lumi, event) mod 2 over the five scan files.
> - Fit the tables on one fold and test on the other, both ways, and pool both test folds: 500 test events.
> - The shipped tables are refitted on all events.
> - This replaces the 5, 7, 8 / 9, 10 split.
>
> **Material checks,** per shipped allocation, scenario, and d0 and z0:
> - **Core.** On the six primary cells (3 |η| × pT 2-5 and ≥ 5 GeV), material if
>   |W68_emul − W68_act| > max(0.25 · |W68_act − W68_today|, 0.02 · W68_act, 3 sd).
> - **Prompt tail.** The share with |q − truth| > 3 σ_today, on |η|-inclusive prompt tracks of pT 2-5 and ≥ 5 GeV.
>   Material if |Δshare| > max(0.25 · |share_act − share_today|, 0.1 · share_act, 3 sd).
> - The sd comes from the paired event bootstrap, which includes the emulation's own draw.
>
> **Joint test: a classifier two-sample test,** for three allocations per scenario: 4/4/4/4, 6/6/0/4, and the coarsest
> position allocation shipped.
> - Features: every emulated tagger input, plus today's window and the track's origin class.
> - Classifier: the heads' HGB recipe, 5-fold by event (both copies of a track in the same fold), labelling actual-arm
>   against emulated.
> - Its AUC_e is compared with the AUC_0 of actual arm against today.
> - Material if (AUC_e − 0.5) > max(0.25 · (AUC_0 − 0.5), 0.01, 3 sd). The sd is never below the Mann-Whitney value,
>   about 0.0024 at 24,000 tracks per side.
> - Judged only where AUC_0 − 0.5 ≥ 0.02. On a failure, report the top three features by permutation importance.
>
> **End-to-end checks,** emulated against actual:
> - prompt efficiency at b/c-daughter efficiency 50, 70 and 90 % by |d0|/σ(d0);
> - the prompt share with |d0|/σ > 3.
> - Material if either differs by more than max(25 % of the arm's change from today, 3 sd).
>
> **Minor:** everything else (thin cells, b/c and displaced cells, W95, head-score shapes). Head-score shapes are
> compared as the median and the 16/84 % quantiles of log width, not the mean.
>
> **Optional, closest to the use:** on canon_v5 test events, put the actual arm's extended-track values into the jet
> constituents and compare the deployed tagger's ROC with the emulated inputs.

## 5. MEDIUM: additivity: information adds for the precision part; the hit-choice part is not additive

**The problems:**
- **Variance is the wrong quantity to add.** With weights that follow the errors, it is information (inverse
  variance) that adds. For two outputs acting on one parameter (x and α on z0; y and β on d0) the summed variances
  understate the joint loss, because variance is convex in lost information.
- **Tail fractions do not add.** Positions and angles substitute for each other in the ranking: with coarse positions
  the angles do the ranking, and with both coarse the ranking collapses. The 16-bit allocations, with all four coarse
  at once, will fail an additive tail model by construction.
- **The test is not posed.** "Additive fails → ship direct" says nothing about the allocations that were not run,
  which is exactly where the additive tables would be used.

**Requested rule (paste):**

> **Precision part.** 1/V_alloc = 1/V_A − Σ_k (1/V_A − 1/V_k), per track, from the forced refits' C_d0d0 and C_z0z0.
> The KF covariance has no sampling noise, so the test is sharp.
> - The test set is the 11 16-bit allocations, the bending-angle family and the up-scan points (others at 4), which
>   test the interactions directly.
> - Pass if the per-track C_pred/C_meas has a median within 1 ± 0.05 and an 84 % quantile ≤ 1.15 in every primary
>   cell.
> - Report the variance-additive form beside it.
>
> **Hit-choice part.** Report the independence prediction 1 − Π(1 − p_k) and its ratio to the direct share, but do
> not ship it. Shares and donors come only from allocations run directly.
>
> **Allocations not run directly** are not shipped for jet tagging.
>
> **Between scanned steps of one output:**
> - the precision part is interpolated in information form, within a factor 2 in step;
> - p is interpolated linearly in logit p against log2(step) between the two neighbouring scanned points;
> - labelled "interpolated";
> - never beyond the scan, and never in angle bits.

## 6. MEDIUM: scores, counts, hardware words and covariance

- **Linear maps.** The linear map in the natural variable is adequate in the same-cluster state.
  - Fit it with Huber regression (or ordinary least squares, since outliers go to the changed state); n ≥ 400 per
    cell.
  - Use the empirical residual shape rather than a Gaussian: logit clean is skewed near saturation.
  - Show b and σ_s per cell.
- **Deployed heads.** Their predicted widths and clean score follow the deployed heads' measured response on the arm,
  never an imposed scaling with the parameter's smear. If deployed heads do not widen their prediction, that mismatch
  is what a tagger using them sees.
- **Window crossings.** A same-state track whose emulated d0 crosses 200 µm takes its head outputs from the map of
  the other window. That is a second map, indexed by the arm's window, pooled over cells.
- **Counts and mask.** In the same state, hits and mask are unchanged exactly. In the changed state they come from the
  donor, with donors restricted to today's mask class. Never use independent per-bit flip probabilities: they break
  the consistency of hits, mask and χ².
- **Hardware words.** Recompute every hardware word (hwD0, hwZ0, hwTanl, hwRinv, hwPhi, hwMVA*, spixCompactWord) from
  the emulated floats with the producer's digitization. A stale word must never sit beside a changed float.
- **Covariance.** Scale the diagonal by the per-track median of C_arm / C_today (per cell, same state), and keep the
  correlation matrix: C'_ij = ρ_ij √(C'_ii C'_jj). Scaling only the diagonal can make C non-positive-definite when the
  arm is better than today.

## 7. MEDIUM: what it cannot carry: understated or missing

- **Correlation inside a jet is understated as "not modelled". Quantify it.**
  - From the actual arm, κ = P(both changed) / P(changed)², for track pairs within ΔR < 0.4 of the same jet axis.
  - Also the share of changed tracks whose new cluster belongs to another track of the same jet.
  - Report κ before and after conditioning on window multiplicity, with every result.
  - The per-jet count of changed tracks then has its variance understated by about a factor
    1 + (κ − 1)(n_trk − 1)p.
- **Transfer.** The tables come from TTbar canon_v5. Applying them to H→ττ, or to a slim-tier production, needs the
  baseline identity of finding 3, plus one shipped allocation run on two H→ττ files, with p and W68 agreeing within
  3 sd.
- **Cell edges.** A tagger retrained on emulated inputs can learn the table's pT and |η| edges. Interpolate scale
  tables (λ, a, b) linearly in log pT and |η| between cell centres (formula contents). Keep categorical cells only for
  window, multiplicity and tercile.
- **Retrained heads are not emulated.** Group 3 is the deployed heads' response only. Retraining heads per allocation
  would need all 38 head inputs, which 7b does not emulate.
- **In-sample.** The tables are in-sample for the scan events that also enter the tagger. With hundreds of tracks per
  cell the effect is negligible: state it, minor.

---

## LOW

- **correctionlib mechanics:** a `transform` node replaces the input u with `hashprng`; the inverse CDF is a `binning`
  on u (flow "clamp") with "[0]+[1]*u" formula contents; donors are K equal bins on u.
- **Track key:** the track's index along axis 1 of the production's extended collection. A draw only needs to be stable,
  not equal to the scan's.
- **Refit flips:** today's passthrough tracks (refit not performed) that the arm refits, and the reverse, belong to the
  changed state.
- **Provenance:** store in the file the allocation list, scenario, scan commit and payload hash. Reject an allocation
  not in the file; never fall back silently to the nearest one.
- **Error ratio:** use the per-track median of C_arm / C_today per cell, not the ratio of cell means.
- **Displaced window:** today's displaced window holds a few percent of tracks; pool its cells over pT from the start.
- **Placeholder angles:** the angle-driven parts of p and of the donors inherit the placeholder angles (7b, last
  "cannot carry" point). Read position-only allocations (8/8/0/0, the y and x scans) as the robust results, as the
  plan already says.
