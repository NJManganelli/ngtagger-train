# Statistics review, round 1: SmartPixels output bits and the track refit (PLAN.md draft 0)

Statistics reviewer, 2026-11-11. Read-only: I ran no replay and opened nothing on WDMac.

My sources for the numbers below:
- `sp_registry/results`: P0.2's per-cell harmed-fraction errors, the WP-C scan table, the v3 closure, and the v3 known-bad effects.
- `ngtagger-train/eval_refitq/models/auc_seed_std.json`, `src/ngtagger/train/trackmva.py` and `eval_refitq/tagger_sp/common.py`.
- `doc-archive/spix-output-bits/quant_bits.py` and `README.md`.
- A local 25-event PU200 nano (`cmssw/work/spix_v8_pu200.root`, older geometry, IL1 clusters only), for the structure of the cluster positions.
- Toy simulations, in the session scratchpad (`ratio_sim*.py`).

## Verdict: APPROVE-WITH-CHANGES

The design suits a descriptive scan: one vehicle, arms paired on the same events and tracks, common random numbers, an
event bootstrap, and estimation rather than tests. Four items must change in the plan text before implementation. As
written, they would either stop the study on a correct replay, or make the headline numbers undefined or wrongly
labelled.

None of the changes needs new production. All of them together cost about 1.5-2 h of lane time and about 1 h of head
fits.

How to read the tags:
- **HIGH:** must be in the plan before implementation.
- **MEDIUM:** adopt it, or ship the deviation documented (minor).
- **LOW:** optional; one line each.

---

## 1. HIGH: one fixed track population for every arm (sections 6 and 7)

**The problem.** "Refit tracks matched to a tracking particle" depends on the arm.
- In the replay, a track whose refit does not run keeps its OT state (`arms.finish`: `out["a"] = ctx["a"]`,
  `refit = False`). Coarse arms refit fewer tracks.
- If "matched" uses the refit track's cluster-majority owner, the match also changes when wrong hits are accepted.

Dropping those tracks removes the worst tracks of the degraded arm. That survivor bias flatters coarse bits. Each ratio
would also sit on its own intersection of tracks. The points of one curve would then not be on the same tracks, and the
monotonic readout (finding 3) would compare different populations.

**Requested rule (paste):**

> **Population, fixed for every arm of a scenario.**
> - Members: the OT tracks of the refitted collection (the prompt collection; the extended one for section 7) with an
>   OT-associator tracking particle (`L1TTrack_tpIdx >= 0`, as in `fom.track_truth` and P0.2), TP pT ≥ 2 GeV and
>   |η_TP| < 2.4.
> - Cells: by the particle's |η|, pT and origin.
> - Pairing key: (run, lumi, event, the OT track's index along axis 1).
>
> **Delivered values.** For arm a, the delivered d0 and z0 are the refit output where the refit ran, and the OT track's
> values otherwise. The residual is r_a = delivered − TP.
>
> **Estimators.** On this population:
> - every width W_p(a; C) = Q_p{ |r_a,i| : i ∈ C } (p = 0.68, 0.95);
> - every ratio W_p(a; C) / W_p(ref; C);
> - every bootstrap replica.
>
> **Reported beside each arm:**
> - the refit fraction f_a on the population;
> - the "both refit" view (widths on the tracks refit in both a and ref, with its share), as the precision-only
>   reading.

Section 7 uses the same population, with truth "otlink" as in `tagger_sp`.

## 2. HIGH: the first check in section 8 cannot pass on a correct replay

As written, the check is MATERIAL if any crossing chooses another cluster, or if a state differs from canon_v5's stored
result by more than 1e-6 σ.

**Why a correct replay fails it:**
- **The nano stores float32.** The 1e-6 σ closure (worst 9.2e-7 σ, `wpc.v3.closure-aaaa-f03-100ev`) compared against
  the double-precision dump, with the dump's inputs. Here the replay starts from the nano's float32 OT helix. The
  `closure_v3.py` docstring measures that this alone moves the refit state by up to about 5e-4 σ (φ0). Rounding the
  stored output to float32 adds about 1 ulp.
- **There is no near-tie allowance.** Input rounding changes committing scores by much more than the frozen
  eps = 3.9e-5 (that value was frozen with the dump's inputs). So near-ties will appear.

**Requested rule (paste):**

> **Selection.** As in `closure_v3.py`:
> - each track is judged at its first disagreement;
> - a near-tie is a first disagreement whose committing-score margin is ≤ max(eps, 1e-6 (1 + |score|));
> - eps is re-frozen on file 4 (the development events) **with the nano's inputs**, as 10 × the largest
>   score difference on agreeing commits, before any scan file is read;
> - MATERIAL if any first disagreement is not a near-tie, or if near-ties exceed 0.1 % of crossings.
>
> **Arithmetic,** on tracks with identical choices, against the float32 nano:
> - MATERIAL if |Δa_i| > 1e-3 σ_i + 2 ulp_f32(a_i) for any parameter;
> - MATERIAL if any stored covariance element has |ΔC_ij| > 1e-3 √(C_ii C_jj) + 2 ulp_f32(C_ij).

Known-bad scale: every arithmetic known-bad of the v3 port moved the state or the covariance by at least about
1e6 × 1e-6, that is about 1 in these normalised units (`v3cmssw.knownbad-effects-f04-10ev`). The inner-material
known-bad moved only the covariance, which is why the covariance term is required. The selection known-bads change
choices.

Section 7, item 1 (acceptance of the extended collection) uses the same rule.

## 3. HIGH: "bits needed to stay within +10 %": exact rule, monotonicity, no value found, multiplicity

**The problems:**
- **Too many readouts.** It is not fixed which width (68 % or 95 %), which of d0 and z0, which reference arm or which
  cells are read. Four choices × 36 cells × 3 scenarios give many readouts. The worst cell is the number a design would
  use, and the maximum of noisy readouts is biased toward more bits.
- **"Constrained to be monotonic" is not specified.** Isotonic averaging (pool-adjacent-violators) can let a noisy dip
  at a coarse bit count pass.
- **No rule when no scanned value passes.**
- **The 95 % half-width is too noisy and too fragile.**
  - As a paired ratio it is about 2× noisier than the 68 % one. Toy with 8 % tails at 4× the core width, at a true
    ratio of 1.10: sd ≈ 2/√n against 0.95/√n.
  - In v3's forward tracks it sits where the core meets the tail: the WP-C scan gives a harmed fraction of 4.6 % on
    disc-going tracks, and quantiles jump where two populations meet.

**Requested rule (paste):**

> **What is read, per output v:**
> - anchor A: the float arm of the down-scan ("network, float"; for the bending-angle family, "bending-angle only,
>   float");
> - quantity: d0 for y and β, z0 for x and α;
> - statistic: W68 only (W95 is plotted but never read);
> - scanned values b_1 < … < b_K; for α and β, "not sent" is b = 0.
>
> **In each bootstrap replica r, with the same replica weights for every arm:**
> - R_r(b) = W68_r(b) / W68_r(A);
> - R̃_r(b) = max over b' ≥ b of R_r(b'), the running maximum from the finest scanned value;
> - b*_r = min{ b : R̃_r(b) ≤ 1.10 }, and b*_r = "> b_K" if R_r(b_K) > 1.10.
>
> **Bits needed in a cell** = the 90 % quantile of b*_r over the replicas, with the median beside it. This is
> identical to "the upper 90 % bound of the running-maximum curve is below 1.10". The running maximum never lets a
> coarser value pass when a finer one fails.
>
> **When no value passes,** that is b*_r = "> b_K" in more than 10 % of the replicas: report "more than b_K bits", with
> R(b_K) and its upper 90 % bound. Never extrapolate beyond the scan. If b*_r = b_1 in at least 90 % of the replicas,
> report "b_1 or fewer".
>
> **The design number** is a statement about every cell of a family F. Take F = prompt tracks, 3 |η| cells × pT 2-5
> and ≥ 5 GeV: 6 cells, each with ≥ 1,000 tracks (finding 5). Report the 90 % quantile over replicas of
> max over c ∈ F of b*_{c,r}. This is simultaneous over the 6 cells and needs no further correction.
>
> **Other cells** (the 12-cell split, b/c daughters, displaced tracks) are read per cell and labelled "per cell, not
> simultaneous".
>
> **Non-monotonic curves.** If the raw R(b+1) − R(b) exceeds 2 paired sd, report it as a non-monotonic feature (minor,
> documented); do not smooth it away. It can be real: skip prices and gates are not recalibrated per arm.
>
> **Two bases.** Give every readout at today's position base (measured) and at the network's base (finding 4, model
> based).

Multiplicity elsewhere: the bands on descriptive curves need no correction.

## 4. HIGH: the σ_eff extrapolation is not short; fix the form, the points, the band and the limits

Numbers at IL1 (σ_base: y 3.8 µm, x 15.6 µm; network: y 2.0 µm, x 7.6 µm):

| axis | σ_base² | σ_net² | gap Δs | step²/12 spanned by the fine points | Δs / span |
|---|---|---|---|---|---|
| y | 14.4 µm² | 4.0 µm² | 10.4 µm² | 7.3 (steps ≤ 9.4 µm) / 29.3 (≤ 18.8 µm) | 1.43 / 0.36 |
| x | 243 µm² | 57.8 µm² | 186 µm² | 117 (steps ≤ 37.5 µm) / 469 (≤ 75 µm) | 1.58 / 0.40 |

**How far the extrapolation goes:**
- The target is 28 % (y) and 24 % (x) of today's single-hit variance.
- In σ_eff (not squared), the distance is 2.1× (y) and 2.4× (x) the span of the points with steps ≤ 9.4 µm (y) and
  ≤ 37.5 µm (x).
- It is "short" only if the points out to 18.8 µm (y) and 75 µm (x) are still in the precision regime.

**Why it matters.** Two results rest on this extrapolation:
- the "network, float" values;
- the bits needed at the network's base.

For the second, the README finds that y needs 10-11 bits to stay within +10 % of the single-hit resolution at 2.0 µm.
The direct scan on today's 3.8 µm base will report fewer bits.

**The physics behind the forms.** With fixed clusters and weights that follow the assumed error, the d0 variance is
concave in each hit's variance (of the form (1/v_hit + 1/v_rest)⁻¹). So a straight line in s, fitted at s ≥ s_base,
overestimates W at s_net. That end is pessimistic. A covariance forecast with the network's errors gives the
optimal-weight end.

**Requested rule (paste):**

> **Variable.** s = σ_base,IL1² + step²/12 for the scanned axis (every SmartPixels layer is quantized with the same
> step).
>
> **Fit points.** The quantized and Gaussian-noise arms of that axis's down-scan that meet both conditions:
> - at least 98 % of tracks have the anchor's accepted clusters;
> - the step is ≤ 18.8 µm (y) or ≤ 75 µm (x).
>
> **Form A (primary).** W68² = a + b·s, by weighted least squares (weights 1 / bootstrap variance), refitted in every
> replica.
>
> **Form B (covariance forecast), 2 extra arms.** The replay's forced refit on the anchor's accepted clusters:
> - the position-error table is scaled to the network (y × 2.0/3.8, x × 7.6/15.6 on every SmartPixels layer, from the
>   README's IL1/ID1 values);
> - the positions are unchanged;
> - W_B = W68(anchor; c) × median over i ∈ c of √(C_d0d0,i(network) / C_d0d0,i(anchor)); z0 likewise.
>
> **Curvature check.** Fit W68² = a + b·s + c·s². If |c| > 2 bootstrap sd, drop form A.
>
> **Reported value.**
> - W_net = form A.
> - Its band runs from min(A, B) to max(A, B), widened by the 68 % bootstrap band.
> - Drawn hatched and labelled "extrapolated (model)"; never drawn as a measured point.
> - The measured "network, float (today's positions)" stays beside it, as the upper bound.
>
> **When the extrapolation is not defensible,** report only the interval from W_B to W(anchor). That is the case if
> any of these holds:
> - fewer than 3 fit points;
> - significant curvature;
> - Gaussian-noise points off the quantized curve by more than 3 paired sd;
> - correct-hit pull widths outside 1 ± 0.15 at a fit point;
> - |W_A − W_B| larger than the measured change of W over the fit points.
>
> **Insensitive cells.** Where b is consistent with 0 (low pT, scattering dominated), W_net = W(anchor), stated as "no
> measurable sensitivity".
>
> **Bits needed at the network's base.**
> - In each replica: the smallest step with W_A(s_net + step²/12) / W_A(s_net) ≤ 1.10.
> - The numerator is a measured point whenever step²/12 ≥ s_base − s_net, that is step ≥ 11.2 µm (y) or ≥ 47 µm (x).
> - Form B gives the model band. Labelled "model based".

## 5. MEDIUM: thin cells need a minimum count and a pooling rule (section 6)

**Expected population per scenario on the 500 scan events.** I backed these out of P0.2's per-cell errors on the
harmed fraction (800 AAAA events, binomial). They are a lower bound: the plan's 90,000 total suggests up to about 1.5×
more.

| prompt tracks | 2-3 GeV | 3-5 GeV | 5-10 GeV | > 10 GeV |
|---|---|---|---|---|
| \|η\| 0-1.1 | 18,200 | 7,300 | 2,000 | 790 |
| \|η\| 1.1-1.8 | 11,400 | 4,200 | 880 | 370 |
| \|η\| 1.8-2.4 | 10,300 | 3,100 | 820 | 195 |

Other origins:
- b/c daughters: about 2,200 in total (2-5 GeV about 1,060; ≥ 5 GeV about 1,160), so about 20-300 per cell of the
  12-cell split.
- Displaced inside IL1: about 2,500 in total.
- Born beyond IL1: about 4,100 in total.

**Precision.** From the toy above (event clustering ignored, which is a small effect for widths):
- W68 on its own: relative sd ≈ 1.0/√n; W95: ≈ 2.4/√n.
- Paired ratio at R ≈ 1.10: W68 ≈ 0.95/√n; W95 ≈ 2/√n.
- Even at R ≈ 1.01 the paired W68 ratio has sd 0.5/√n. Pairing helps quantile ratios only about 1.6×, because single
  tracks cross the quantile.

**Requested rule (paste):**

> **Counts.** Counts are of the fixed population, so they do not depend on the arm. Freeze them from the scan files
> before any arm is read.
>
> **Thresholds per cell:**
> - a bits-needed readout needs n ≥ 1,000 (paired sd ≈ 0.03 at R = 1.1);
> - a W68 curve with bands needs n ≥ 200 (±7 %);
> - a W95 curve needs n ≥ 1,000 (±8 %).
>
> **Pooling order for short cells:**
> 1. pT > 10 GeV into 5-10 GeV, giving "≥ 5 GeV";
> 2. then 3-5 GeV into 2-3 GeV;
> 3. then |η| 1.1-1.8 with 1.8-2.4.
>
> **b/c daughters and displaced tracks.** |η| inclusive, in pT 2-5 and ≥ 5 GeV (P0.2's split); pT inclusive if still
> short.

Cells too thin for the 12-cell split:
- prompt tracks above 10 GeV at |η| > 1.1 (about 200-370);
- borderline: prompt 5-10 GeV at |η| > 1.1, and prompt above 10 GeV in the central cell (about 800-900);
- every b/c-daughter and displaced cell.

**The event is the right resampling unit.** Events are independent draws. Resampling them keeps together everything
that couples tracks: shared clusters, pile-up density, and the residual draws tied to clusters.

## 6. MEDIUM: today's rec-hit positions form a comb, and the module-edge grid aliases with it

**What the local PU200 nano shows** (IL1, 219,183 clusters):
- 25 % of clusters are one pixel wide in CMS local x (25 µm pitch, the SmartPixels y), and 20 % in local y (100 µm, the
  SmartPixels x).
- Every one of them sits within ±0.05 pitch of the pixel centre.
- 30 % (local x) and 25 % (local y) of all IL1 clusters lie within ±0.05 pitch of a centre.

**Why the grid aliases:**
- 2.4 mm is 96 × 25 µm and 24 × 100 µm, so the sub-area grid is locked to the pixel grid.
- The pixel centre 37.5 µm (y) or 150 µm (x) from the edge is a multiple of every finer step.
- So at y steps ≤ 37.5 µm and x steps ≤ 150 µm, one third of the comb positions fall exactly on a cell edge. Their error
  is ±step/2, decided by float32 rounding.

**Consequences:**
- The RMS of the quantization error on the comb is 0.319 × step (+10.5 %). Over all clusters it is +2.8 to +3.3 %. The
  2 % MATERIAL quantizer check therefore fails on real input.
- At y 75 µm and x 300 µm the comb's RMS is −5.7 %.
- The Gaussian-noise controls sit on exactly these steps (y 37.5 µm; x 150 and 37.5 µm).
- If rounding goes one way, the comb points carry a bias of ±step/6: about 6 µm on IL1 z at x step 150 µm. That is
  small.

**Requested change:**
- Emulate a continuous network output with a grid phase per cluster:
  φ_c = hash(run, lumi, event, detId, cluster index) / 2⁶⁴ ∈ [0, 1), the same in every arm and every step, and
  `q = x0 + (floor((x − x0)/step − φ_c) + φ_c + ½) · step`.
- The quantization error is then exactly uniform on (−step/2, step/2) for every cluster, so R² = R_table² + step²/12 and
  σ_eff are exact.
- The quantizer's code check runs on synthetic uniform input: 10⁵ values per step give an RMS sd of 0.14 %, so 2 % is
  resolved. The RMS on real input is reported only.
- Angles are continuous (truth plus a residual) and need no phase.
- First check the comb on canon_v5's D121 geometry on file 4 (a few seconds).

## 7. MEDIUM: fit the ranges and the angle-error table in-sample on all ten files, with a count rule

**Why 200 events are too few.** On the local nano, IL1 has about 207 target clusters per event (charged, pT ≥ 2 GeV, TP
charge fraction ≥ 0.5).
- That is about 500-2,000 per link in 200 events, so only 1-5 clusters lie beyond each 0.25 % edge.
- This is why the README's edges "rest on a few displaced tracks".
- With k clusters beyond an edge, the edge's true tail coverage has a relative sd of 1/√k.

**Fitting on the scan files as well is preferable** under the conventions. In-sample, the target population's flagged
fraction comes out exactly 0.5 % instead of 0.5 ± 0.1 %, which does not touch any conclusion. Having 5× the clusters
does.

**Requested rule (paste):**

> **Sample.** Fit the ranges and the angle-error table on all ten files (1,000 events, in-sample).
>
> **Minimum per link, or per pool of links.** k ≥ 20 target clusters beyond each edge, that is n ≥ 8,000. The flagged
> fraction is then 0.5 ± 0.08 %.
>
> **Pooling order:**
> 1. the ±z mirror of the same ring and orientation, with the sign of the z-odd angle flipped (α in the SmartPixels
>    frame); accepted if the two halves' edges agree within 2 bootstrap sd;
> 2. the other orientation, with its sign convention;
> 3. the neighbouring ring in |η|.
>
> Each member link decodes with the pool's range, mapped back to its own frame. With 1,000 events most IL1 links (about
> 2,400-10,000 clusters each) need step 1 or 2.
>
> **Angle-error table.**
> - At least 400 clusters per (link pool, interval of reported cot): W68 to ±5 %, the mean to ±0.05 W68.
> - Merge neighbouring cot intervals first.
> - The quantization term is the measured variance of (decoded − input) per link pool and bit count, not step²/12. The
>   two differ at 2-3 bits, where the angle density inside one code is peaked.

## 8. MEDIUM: heads: size the training noise, and choose quantities whose labels do not move

**Facts:**
- **Model.** The heads are sklearn HistGradientBoosting (`trackmva.py`, `random_state = 1`). Above 10,000 tracks they
  early-stop on a random 10 % validation split, so the fit depends on the seed even with fixed data.
- **Test sample.** The tagger split has 200 ttbar test events (`tagger_sp/common.py`).
- **Expected size of the training noise.** In the older refitq XGBoost study (`models/auc_seed_std.json`, 8 split
  seeds), the AUC sd across seeds was 0.011-0.013. The paired difference between configurations on the same split had
  sd 0.0014-0.0026 (correlation 0.985-0.993). Sharing the split removes 80-90 % of the spread, and the rest is the scale
  to expect for one fit per arm.
- **The NN tagger is not a guide.** Its seed spread (0.013-0.068) does not carry over to these models.

**Requested rule (paste):**

> **Same in every arm:** event split, validation events, folds and `random_state`.
>
> **Training noise.** Retrain "implemented now" and the 16-bit arm with `random_state` 1, 2 and 3. sd_train(Δ) = the sd
> over seeds of the arm difference, per quantity, window and scenario.
>
> **Test noise.** sd_boot(Δ) from a paired event bootstrap over the 200 test events, with the same weights for every
> arm.
>
> **Quoting.**
> - Quote Δ ± √(sd_boot² + sd_train²). A difference counts as resolved only if |Δ| exceeds twice that.
> - If sd_train > sd_boot for a quantity, report it as the 3-seed mean in every head arm.
> - Optional, if sd_boot in the displaced window is too large: `trackmva`'s outer 5-fold cross-fit over files 3-10
>   gives 4× the test tracks.
>
> **Quantities:**
> - **Clean AUC per window,** with the clean fraction beside it. The label is set per arm, and more wrong hits can raise
>   the AUC.
> - **d0acc and z0acc:** report their target threshold (the arm's own 68.3 % of the clean |residual|, which is itself a
>   resolution number). Do not compare their AUCs.
> - **Width heads.** Coverage only as a sanity flag, outside 0.683 ± 0.03: heads retrained per arm and scored out of
>   fold are calibrated close to 0.683 by construction. The headline quantities are:
>   - the NLL gain over one global width (`nll_global − nll_sd0`, already in `evaluate()`);
>   - σ68 of the d0 residual among the 50 % and the 20 % of tracks with the smallest predicted width.
>
>   Keep the actual 68 % residual in quartiles of predicted width.
> - **Window migration:** a 2 × 2 table per origin (prompt; b/c with true |d0| > 200 µm; other), on the fixed
>   population.

## 9. MEDIUM: the checks of section 8 need a statistic and a stated precision

- **Gaussian noise against quantized at equal σ_eff, "beyond the band".**
  - The problem: 4 points × d0/z0 × 36 cells × 3 scenarios against a 68 % band flags about 30 % by chance, so the check
    fires by construction.
  - Requested: on prompt tracks per |η| cell, pT inclusive, D = W68(noise) / W68(quantized) − 1 with its paired
    bootstrap sd. Minor if |D| > max(0.03, 3 sd).
  - That is 72 comparisons, with about 0.2 false flags expected.
  - W95 is not compared: Gaussian tails beyond step/2 differ by design.
- **Emulated angle widths against the README.**
  - Precision: the README's ratios are good to ±3 %, and a per-location width to about 1-2 %.
  - Requested: minor if |D| > 5 % and > 2 sd; material if |D| > 10 % and > 3 sd.
  - Use the README's population: pT ≥ 2 GeV, charge fraction ≥ 0.5, |η| ± 0.1, both z sides.
- **The 2 % quantizer check:** on synthetic input (finding 6).
- **Pull widths, 1 ± 0.15:** resolvable, at ≤ 6 % precision with a few hundred correct hits per surface.
- **Planted defects:**
  - *x and y swapped:* detected almost surely. Pre-declare the reading: at step 150 µm, the d0 W68 ratio of the x scan
    exceeds 1.3 and that of the y scan stays below 1.1.
  - *Errors not following the quantization:* pre-declare the reading at y step 37.5 µm, where the expected IL1 y pull
    width is √(1 + 117/14.4) ≈ 3.0. At steps ≤ 4.7 µm the change is ≤ 6 % and cannot be seen, which is harmless there.
  - *One draw per event:* the width checks cannot detect it, because the distribution of residuals over all clusters
    does not change. Use either of:
    - the share of distinct (rα, rβ) values among an event's class-T clusters, which must be ≥ 0.99 (the defect gives a
      single value);
    - the within-event correlation of α residuals between clusters of different tracks, which must satisfy |ρ| < 0.05.
  - *Add, draws not shared across arms:* an assertion that every cluster's residual is bit-identical between "network,
    float" and every arm.

## 10. MEDIUM: "same accepted clusters against the rest" is a selected split; use a forced decomposition

**The problem.** The ratio on the "same clusters" tracks is paired, but the subset is chosen by the outcome:
- the "same" subset holds easy, isolated tracks; the rest holds hard ones;
- so neither ratio is the precision effect or the hit-choice effect on the population;
- and quantiles do not add.

**Requested change:**
- **Reference for the split:** the curve's anchor (network, float for down-scans; the 16-bit cluster for up-scans;
  "implemented now" for the fixed points).
- **"Same":** the same ordered list of (surface, accepted cluster or skip).
- **Preferred, a forced decomposition** at the five fixed points and at each bits-needed point (about 10-15 arms, about
  1 h in one stream):
  - refit arm a with the reference's accepted clusters forced (`refit_forced`);
  - R_total = R_precision × R_choice, with R_precision = W(a, forced) / W(ref) and R_choice = W(a) / W(a, forced);
  - all on the "both refit" tracks of the fixed population, with the same replicas.
- Keep the share of "same" tracks as a descriptive number.

---

## LOW

- **Bootstrap weights:** one multinomial weight matrix keyed by (run, lumi, event), shared by every arm and all three
  scenarios (the scenario files hold the same events).
- **1,000 replicas:** enough for 68 % bands and 90 % bounds (the Monte Carlo error on the 90 % percentile is about
  0.05 sd). Use ≥ 4,000 only for a bound beyond 99 %.
- **One draw replica is enough:** draws are independent per cluster and resampled with their events, so their noise is
  inside the event bootstrap. Optional: a second hash seed at "network, float" and the 16-bit point; it must agree within
  2 paired sd.
- **Residual draw:** hash-uniform among the ≥ 20 network clusters of the same true-angle cell (`quant_bits.py`'s
  `draw()`), not the single nearest network cluster. A nearest-cluster draw makes the residual a function of the angle,
  identical for one track's hits on neighbouring layers.
- **"Displaced":** born 100 µm-2.75 cm from the beam line and not a b/c daughter (P0.2's origin 2). Report tracks born
  beyond IL1 apart: they have no IL1 hit, and they are about 60 % of the non-b/c displaced tracks.
- **Pull width:** Q68(|pull|) / 0.9945, per surface and per measured quantity. A bits-needed value read from an arm
  outside 1 ± 0.15 carries that flag.
- **The eight 16-bit allocations:** report the fraction of replicas in which each allocation is best, beside the
  ranking by point estimate.
- **Tail readout:** if one is wanted, the RMS of the smallest 95 % of |r| is about 3× more precise than W95 as a paired
  ratio (toy: sd 0.020 against 0.058 at n = 1,000).
- **Model family wording:** the plan and brief say XGBoost, but the heads are sklearn HistGradientBoosting
  (`trackmva.py`). Correct the wording.
- **Truth leak:** the converter from replay output to head inputs must apply `refuse_truth_inputs`'s screen to its
  output columns.
- **Duplicate events:** check that no (run, lumi, event) repeats across files 1-10 before bootstrapping.
- **Extra known-bad:** decode a link with the opposite z side; the flagged fraction at those links must exceed 2 %.
- **Width definition:** state which "68 % half-width" the angle-error table uses. The plan's is a quantile of |r| about
  zero, while `quant_bits.py`'s `w68` is the shortest-interval half-width; they differ for skewed residuals.
- **The |d0| AUC (b/c daughters against prompt):** use the same paired replicas. It saturates on long-lived daughters,
  so add it for b/c daughters with true |d0| < 200 µm.

## What I did not check

- No replay output exists for this study yet. The cell counts are lower bounds from P0.2's registry errors.
- The comb fractions come from an older-geometry nano and must be confirmed on canon_v5 file 4.
- Toy precisions assume i.i.d. tracks with 8 % tails at 4× the core width. A design effect, if any, enlarges them; the
  event bootstrap measures it.
