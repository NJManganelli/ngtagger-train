# The OT track's own covariance in the BR-GBL fit: usable information and bits — pre-study

Detector scenario AAAA; input tracks `_OT`; output tracks `_BRGBL`. Started 2026-11-25. Plan first (written before
any number was looked at); results are appended below it, answer first.

The physicist (2026-11-25): "For using the track covariance, consider how we could do an optimized implementation, I
think this was previously costed pretty high in latency. But the incoming traack covariane can only come in so many
bits, so LUTs can encode it, right? Measure how many bits saturate the usable information from the covariance matrix
as a pre-study". Also: "We need to take extreme care in adding additional latency, we are near the threshold". And:
"In parallel, study how much the real track covariance vs binned lookup changes the resolutions, so we have a better
idea of potential gain of carrying that through in an optimized way".

Code: `~/smartpixels/scratch_local/ot_covariance_bits/`. Outputs: `/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits/`.
Every data job runs through the shared lane (`direct_regression_bdt/lane_run.sh`), under 1.4 GB and 3 threads.

---

## 0. Order of work

Set by the coordinator on 2026-11-25, after the task was given:
1. **Fit-level ceiling first** (section 3): the fit with the track's own covariance against the binned prior.
   An interim report goes to the coordinator as soon as it is done.
2. Then the fit-free information and the bit budgets (section 4).
3. Then the hardware-like form with the code in the table address (section 5).
4. Then the cost comparison (section 6).

## 1. Terms (each in one sentence)

- **OT error e:** the OT track's parameter minus the true parameter, per parameter (d0, z0, 1/R, φ0, tan λ), on
  matched tracks only.
- **Own σ:** the square root of one of the five covariance diagonal terms the OT track carries
  (σ²(d0), σ²(z0), σ²(1/R), σ²(φ0), σ²(tan λ)); the off-diagonal terms are not in the data.
- **Bin prior:** today's prior covariance of e, per |η| interval of 0.1, as A + B / pT², fitted on training tracks
  (`fu2.fit_prior`); its diagonal gives the **bin σ**.
- **Table bin:** one |η| interval of 0.1 (26, the last open above 2.5) × one pT interval of the coefficient table
  (below 3, 3-5, 5-10, at least 10 GeV): 104 bins. This is the binning the fit's coefficient sets already have.
- **σ ratio:** own σ divided by bin σ, per parameter; it removes the |η| and pT trend the bin already knows.
- **Code:** a small integer formed from the own σ terms (or from other fields of the track word), meant as an extra
  part of the coefficient-table address.
- **Predicted spread:** for a group of training tracks (one table bin and one code), the width of their OT error;
  the code's value to the fit is how much this differs between codes of one table bin.

## 2. Data and rules

- Files (`DRB_SPLIT=mixed`): training TTbar 1, 2, 3, 5, 7 and H→ττ 1, 2, 3; validation TTbar 8 and H→ττ 4; test
  TTbar 9, 10 and H→ττ 5. TTbar 4, 6 and H→ττ 7, 8 are never read.
- Truth fits tables and calibrations on training files only, labels the own clusters, and evaluates. No algorithm
  input reads truth: the codes and the per-track priors are functions of the OT track word only (its own σ terms,
  |η|, pT, the hit pattern, the number of stubs), with constants fitted on training files.
- Choices (code ranges, bit allocations, the bit budgets carried to section 5) are made on validation; test numbers
  are for reporting only.
- Track classes as in the chain's reports: prompt (production radius ≤ 1 mm), b/c-hadron daughters, displaced
  (production radius > 1 mm).
- Errors: event bootstrap, 200 draws, the chain's draws (`pricecond.draws_of`); differences are paired (the same
  draws for both lines).

## 3. Fit-level ceiling: the track's own covariance against the bin prior (done first)

**Per-track priors.** Only the five diagonal terms exist, so every per-track prior keeps the bin prior's correlation
matrix and changes the five variances: C_track = F C_bin F, F = diag(f_d0, …, f_tanλ).
- **Bin prior** (today): f = 1.
- **Own σ, rescaled** (follow-up 2's form, `fu2.prior(per_track=True)`): f = calib(|η| interval) × own σ / bin σ,
  calib = the training median of bin σ / own σ per |η| interval of 0.1 (`fu2.fit_calib`). It trusts the own σ as the
  track's width and fixes only its overall level.
- **Predicted spread** (the second form): f = s(own σ) / s̄, with s(own σ) the width of the OT error that training
  tracks of the same table bin show as a smooth function of their own σ (per table bin and parameter: log s =
  a + b x + c x², x = log own σ, maximum likelihood with a Student-t shape, section 4), and s̄ the same bin's width
  without the own σ.
  - **Why it is defensible:** it uses the own σ only as far as it predicts the actual spread on training tracks.
    It needs no assumption that the track finder's covariance is calibrated, and it reduces to the bin prior where
    the own σ carries nothing.
  - It is also the float limit of the code-in-the-address form: a code with infinitely many values per table bin.
  - A table bin with fewer than 300 training tracks pools its pT intervals; an |η| interval with fewer than 300
    pools with its neighbour.
- **Not built:** the five variances with zero correlations. The bin's correlations (for example d0 with φ0, z0 with
  tan λ) are real, and setting them to zero is not a covariance any track finder produces.
- **What the missing off-diagonals limit:** every per-track prior here moves the five widths, never the
  correlations. If the track finder's covariance carries track-dependent correlations (for example through the lever
  arm of the stubs actually used), that part of its information is out of reach. Section 4 adds one indication: how
  much the measured correlation of the OT errors varies between hit patterns and own-σ groups within a table bin.

**Coefficients.** To isolate the prior, the ceiling lines use **per-track coefficients** (K and P computed for each
track from the model with its exact cluster radii and pT, `fu2.Model._estimate`): bin prior, own σ rescaled,
predicted spread. Today's **fixed table** (the tables pickle `eval/cmb_AAAA_OT_BRGBL_tables.pkl`, with its
model-computed sets) is the reference line "today". The difference per-track bin prior − fixed table is the known
geometry effect (follow-up 2), not the covariance.

**Clusters, two kinds.**
- **(a) True own clusters**, as follow-up 2: the nearest own cluster in the stored slots on every surface
  (`fu2.load`).
- **(b) The chain's choice**, today's reported chain: outer top × inner "top, second or skip" (9 combinations),
  price 100, from the stored chain choice files (`eval/pcond_choice_rkmx_out_d3_n50c_g_slots8-4-8-4_*.npz`:
  outer top, inner top and second, scores), combined as `fu3.all_options` and chosen by lowest χ² + 100 × skips,
  ties to the earlier combination.
  - **Each prior chooses with its own χ²**, so the χ² normalisation decides which clusters are kept.
  - Diagnostic: the choice made with the bin prior's χ², the estimate with the per-track prior. It separates the
    gain from the choice and the gain from the estimate.
  - The share of tracks whose kept combination changes, and the own-cluster kept rates, are reported.
  - **Not changed:** step 1 and the inner candidates (their windows and ranking inputs come from today's step-1
    fit). A per-track prior in step 1 would move the projection slightly; that needs the candidates rebuilt and
    rescored and is not measured here.
  - Check before any result: the fixed-table line must reproduce the stored combination fits
    (`eval/cmb_AAAA_OT_BRGBL_{val,test}_o00.npz`, `p00` … `p22`).

**Columns.**
- **The five decision columns:** b/c-daughter d0 core, prompt z0 core, prompt z0 95 % width, prompt d0 core,
  displaced d0 core.
- **Also:** prompt 1/R, φ0 and tan λ cores.
- **Full grid:** all five parameters × prompt, b/c, displaced × core and 95 % width.
- **Where the gain sits:** the differences of the decision columns and the three prompt cores per |η| interval of
  0.4 (0-0.4, …, 2.0-2.4, above 2.4) and per pT interval (below 3, 3-10, above 10 GeV), each with its paired error.
- Core = half the 16-84 % interval; 95 % width = half the 2.5-97.5 % interval.
- Validation and test both reported; no choice is made in this section.

**Material or minor (declared now).** A per-track prior changes the answer if it moves any of the five decision
columns by at least 2 paired errors on test. Smaller moves are reported as "no measurable change". Deviations in the
reproduction check smaller than 0.01 µm on 99.9 % of tracks are minor.

## 4. Fit-free information

**Per parameter j and track,** t = e_j / bin σ_j, on matched tracks.

**Likelihood model.** t follows a Student-t shape of fixed ν_j with a scale s per group of tracks.
- ν_j is fitted once on the training tracks pooled (bin prior, one scale per table bin) from the grid
  1.5, 2, 3, 4, 6, 10, 30, and then held fixed.
- **Why Student-t:** the OT error has heavy tails (wrong stubs), so a Gaussian likelihood would be decided by a few
  tracks. A Student-t is a scale mixture of Gaussians: it is the likelihood of "a width that varies from track to
  track", which is what a per-track covariance claims to predict.
- Scales are fitted by maximum likelihood on training files. A group needs 50 training tracks:
  - an ordered code (a quantized σ) merges with its neighbouring code in the same table bin until it has 50;
  - an unordered code (hit pattern, clusters of the joint code) falls back to its table bin's scale.

**The information figure.** ΔI_j = the mean over validation (and, for reporting, test) tracks of
log p_code(t) − log p_bin(t), in millibits per track.
- **Positive:** the code predicts the spread better than the table bin alone.
- Because both scales are fitted on training files and evaluated on held-out files, a code that only fits noise
  scores zero or below.
- **The total** is the sum over the five parameters. That treats the five widths as separately predicted; the
  correlations are the bin's either way.
- **Also reported:** the rms over tracks of log(s_code / s_bin). This is the typical fraction by which the code moves
  a track's predicted width (0.1 = ±10 %). For a calibrated code ΔI ≈ that rms squared, in nats.

**Spread follows own σ?** Per table bin and parameter, the training and validation tracks are split into own-σ
quintiles (by σ ratio). Reported:
- the core width of e in each quintile, divided by the bin's;
- the ratio top / bottom quintile;
- the slope of log(core width) against log(median own σ) over the quintiles, averaged over bins weighted by tracks
  (1 = the spread scales with the own σ, 0 = no relation);
- calibration curves: core width / bin σ against own σ / bin σ, in deciles of the σ ratio pooled over table bins,
  per parameter, with the line "spread = own σ × calib" for comparison.

**Codes.**
- **0 bits:** the table bin (the reference, ΔI = 0 by construction).
- **Per term, k = 1 … 8 bits, global log scale:** code = floor(2^k (log own σ − lo) / (hi − lo)), clipped to
  0 … 2^k − 1. lo and hi are the 0.1 % and 99.9 % points of log own σ over all OT tracks of the training files. This
  is the form "the covariance arrives in so many bits".
- **Per term, k = 1 … 8 bits, relative to the table bin:** 2^k equal-population groups of the σ ratio per table bin,
  with edges from training. The same bits spent only on what the bin does not know. In hardware the edges are a small
  per-bin threshold table.
- **The float reference** for parameter j:
  - the smooth model of section 3 (own term: a + b x + c x² per table bin);
  - and the same with all five log own σ as linear terms.
  - "Float" is the better of the two on validation.
- **Joint codes of B = 1 … 8 bits total over the five terms:**
  - bits allocated to the five bin-relative per-term codes, greedily on validation (each step adds one bit to the
    term that raises the total ΔI most);
  - the first principal component of the five log σ ratios (training), quantized relative to the bin at B bits;
  - k-means with 2^B centres on the five standardized log σ ratios (training), B = 1 … 6.
- **Free proxies** already in the track word, as codes with 0 extra bits: the number of stubs; the 7-bit hit
  pattern; both together. Also the covariance codes **beyond** each proxy: the groups (table bin, proxy, code)
  against (table bin, proxy).
- **Extra free proxies** (labelled as such): the three reduced χ² of the track word, each in its 4 bins of today's
  track word if those edges are in the code, else in training quartiles.

**Saturation (declared now).**
- A budget saturates a parameter when its ΔI is within one statistical error of the float ΔI (paired event
  bootstrap on validation).
- The saturation point is the smallest such budget, per parameter, per code family and in total.
- Where even the float ΔI is within one error of zero, the answer is "no usable information" for that parameter.

**Off-diagonal indication** (not a code): within table bins, the correlation of the OT errors d0-φ0, d0-1/R, φ0-1/R
and z0-tan λ, per hit pattern and per own-σ group (robust, trimmed). Reported: its spread across groups against the
bootstrap spread.

## 5. Fit-level, hardware-like form: the code in the table address

**The table.** For each bit budget section 4 points to on validation (at most three budgets; always including the
smallest budget that saturates the total, and 0 bits as the check):
- the key is (|η| interval, pT interval, surface pattern, ladder code, covariance code);
- each training track's K and P come from the model with its true own clusters and the prior of its code: C_bin
  with the variances scaled by the code's predicted spread from section 4, s(bin, code) / s(bin);
- K and P are averaged per key;
- a key with fewer than 20 training tracks gets a model-computed set, as `fu3.FullTable`, at the key's centre and
  with the code's prior scaling;
- 0 bits must reproduce today's table.

**Measured:**
- (a) true own clusters and (b) the chain's choice (9 combinations, price 100, each table with its own χ²), the
  same columns as section 3, against today's table (paired);
- the sets addressed in validation and test per budget, and the share of tracks on model-computed sets.

**Table growth:**
- sets addressed × codes;
- UltraRAM on the basis of `SKIPS_IN_THE_FIT.md`, cost section: 72-bit words per set at 18 bits per number, 4,096
  sets per UltraRAM, depth = the sets the base fits address. Given for today's chain and the adopted
  27-combination form.

## 6. Cost comparison [E]

- **The code in the address:**
  - The code is formed from bits that arrive with the track, through comparisons against a small per-bin threshold
    table, while stages 1-2 run (about 49-64 clocks before the first fit needs its address).
  - Clocks added to the critical path: stated, expected 0. The address grows by the code bits; the UltraRAM read
    latency does not change with depth inside one cascade.
  - Cost: memory (section 5) and the comparators' LUTs.
- **A per-track computation of K on the board:**
  - the full form (build the coordinates' covariance and invert it per track);
  - the cheapest exact form for a diagonal rescaling of the prior;
  - DSPs and clocks, marked as estimates.
- **The earlier costing.** It is in `TRAINING_STUDY.md`, follow-up 2, cost: "Per-track coefficients need a matrix
  solve: building the 16 × 16 covariance of the coordinates (about 6,800 multiplications) and solving it (about 1,400
  more and 16 divisions), sequential." And: "Per-track use of the OT covariance would force that matrix solve and buys
  nothing". `SKIPS_IN_THE_FIT.md` A5 gives "a fresh inversion per track (16 × 16 at k = 8: of order 1,000 DSPs and
  30+ clocks)". No clock count for the per-track covariance was found in `HARDWARE_ESTIMATE.md` or
  `fpga-build-scoping/SCOPING.md`.

## 7. What is not done here

- Step 1 with a per-track prior (it would need the inner candidates rebuilt and rescored).
- The off-diagonal terms (not in the data).
- Any retraining of the ranking forests.
- The 27-combination adopted form at fit level. The chain measured is today's reported chain; the cost is given for
  both.

## 8. Amendments after the plan (dated; nothing above was changed)

**2026-11-25, after the first ceiling run (validation and test both seen):**
- **Two 0-bit lines were added to section 3**, because at pT ≥ 10 GeV today's chain makes 1/R worse than the OT track
  alone, and the per-track priors repair it. Part of that could be the binned prior's level rather than information
  in the covariance.
  - **Bin prior, corrected:** the independent fit review (`FIT_MODEL_REVIEW.md`, finding 8) found that
    `fu2.robust_cov` divides the trimmed covariance by 0.6535. The right factor for a 5-dimensional Gaussian trimmed
    at its 90 % point is 0.8487, so the prior is 14 % too wide in σ. The corrected prior is the prior as is ×
    0.6535 / 0.8487 in variance (σ × 0.8775), applied in this study's scripts only.
  - **Bin prior, corrected and levelled per table bin:** each table bin's variances are scaled so that its OT-error
    scale (Student-t, training) equals the median over table bins. This is a 0-bit change of the table contents.
  - Every per-track prior is reported on the prior **as is** and on the **corrected** prior. The predicted spread is
    also reported on the levelled prior.
  - A per-track prior's gain is quoted against the bin prior of the same form. The coordinator asked that a gain from
    the covariance must not be confused with fixing the table's width.
- **Per-track coefficients against per-track coefficients** wherever possible (the coordinator, after the fit review
  found that model-computed sets ignore z0). The ceiling lines already did this; section 5 compares tables with tables,
  both with that defect.
- **Correction to section 6:** the earlier latency costing does exist. It is in `TRAINING_STUDY.md`, "The fit stage
  like for like" (the physicist's question of 2026-11-24). The fit review (finding 8) adds a cost for the 5 × 5
  information form.

---

## Results

(appended below, answer first)

### R0. Answer (first)

- **How many bits saturate.** The diagonal's usable information about the OT track's actual error is used up at
  **about 4 bits per term** on a log scale (20 bits), or **2 bits for all five terms jointly**.
  - At 4 bits per term, d0, 1/R and φ0 reach their own-term float within one paired error; z0 and tan λ stay about
    5 millibits short.
  - The joint 2-bit code (4 k-means centres) carries 76 % of the float information: 157 of 208 millibits per track
    on test.
  - More bits lose at this training size (about 1,100 training tracks per table bin).
  - The number of stubs or the hit pattern, already in the track word, carry 53-55 % at no extra bits.
  - By the strict declared rule (within one paired error of the float that uses all five terms) no discrete code
    saturates (R2).
- **What it gains in the chain: nothing in the five decision columns.**
  - **As a float per-track prior** (the ceiling; per-track coefficients on both sides, so the table's z0 defect does
    not enter), test, chain's choice, corrected prior, in b/c d0, prompt z0, its 95 % width, prompt d0 and displaced
    d0: +0.2 ± 0.3, +0.1 ± 0.1, +2 ± 13, −0.1 ± 0.1 and +0.5 ± 15 µm. The prior as is gives the same within errors,
    and so do the true own clusters.
  - **As a 1- or 2-bit code in the table address:** within errors, when a sparse (bin, code) key copies the 0-bit
    set. It is worse with fu3's model-computed sets (+0.9 ± 0.3 µm prompt z0, +110 ± 33 µm its 95 % width at
    2 bits), because the split moves tracks onto model-computed sets.
  - **The raw own σ (follow-up 2's form) is worse:** +241 ± 45 µm in the prompt z0 95 % width, through the χ² choice.
- **The only effects are in 1/R.**
  - At pT ≥ 10 GeV today's fit makes 1/R worse than the OT track alone (1.91 against 1.44, ×1e-5/cm), because the
    binned 1/R prior is 2-3 times too wide there. The covariance repairs that (−0.31 ± 0.07), and so does a 0-bit
    re-levelling of those table bins (−0.26 ± 0.10; the covariance adds −0.05 ± 0.08 on top).
  - The correct trimming factor of the prior (0.8487; fit review) gives −0.22 to −0.26 in prompt 1/R at all pT, also
    at 0 bits.
  - What the covariance keeps beyond the 0-bit fixes is the b/c-daughter 1/R core: −0.16 ± 0.08 on 3.5, about
    4.5 %, not a decision column.
- **What it costs.**
  - **The code in the address** adds **0 clocks** to the critical path, plus 0-1 clock for reading the deeper memory
    if it is banked. It is formed from bits that arrive with the track, during stages 1-2.
    - Logic: a few comparators, a few hundred LUTs.
    - Memory: × 1.5 (1 bit) to × 2.2 (2 bits) in sets. In the adopted 27-combination form the UltraRAM per pair of
      pipelines goes 222 / 122 → 222 / 122 (1 bit) or 333 / 183 (2 bits).
  - **A per-track computation of K on the board:**
    - +20-90 clocks and about +200-300 DSPs per pipeline for the 5 × 5 information form [E];
    - +130-340 clocks and 1,500-5,500 DSPs for the full per-track solve. That is most likely the earlier costing the
      physicist meant: `TRAINING_STUDY.md`, "The fit stage like for like", 0.47-1.04 µs.
- **Reading for the decision:**
  - Do not carry the covariance into the fit; 0 bits.
  - Fix the binned prior instead, at 0 bits and 0 clocks: the trimming factor, and the 1/R level at pT ≥ 10 GeV
    (level 1/R only, since levelling all five parameters cost +23 ± 10 µm in the chain's prompt z0 95 % width).
  - This study says nothing about the ranking forests' and track MVAs' use of the covariance terms. That use is what
    requires the 128-bit track word (`TRAINING_STUDY.md`, the link-format section).

### R1. Fit-level ceiling: the track's own covariance against the binned prior (done first)

**What was run.**
- Every line but "today" uses per-track coefficients: K and P are computed for each track from the model. The lines
  therefore differ only in the prior, and the z0 = 0 defect of the model-computed table sets (fit review, finding 1)
  does not enter any covariance comparison.
- Two kinds of cluster:
  - (a) the true own clusters;
  - (b) the chain's choice: outer top × inner "top, second or skip" (9 combinations), price 100, each line choosing
    with its own χ². Step 1 and the inner candidates are today's.
- **Check:** today's line reproduces the stored combination fits (`cmb_AAAA_OT_BRGBL_{val,test}_o00.npz`) on every
  track: 0 tracks differ by more than 0.01 µm in d0 or z0, in all 9 combinations and all four file groups.
- **Prior forms.** Each per-track prior keeps the bin's correlations and changes the five variances:
  - **bin prior as is:** today's A + B / pT², with fu2's trimming factor;
  - **bin prior corrected:** the same × 0.6535 / 0.8487 in variance (σ × 0.878; fit review, finding 8);
  - **corrected and levelled per table bin:** each table bin's OT-error scale brought to the median bin's (0 bits);
  - **levelled in the pT ≥ 10 GeV bins only:** the corrected prior, with the levelling applied only in the
    pT ≥ 10 GeV table bins. It is composed from the two lines above; that is exact, because each track's fit depends
    only on its own prior. It was added after the levelled line hurt 1/R below 10 GeV.
  - **own σ rescaled:** follow-up 2's form, the track's own σ times a calibration per |η| interval, on the prior as
    is or on the corrected one;
  - **predicted spread:** the spread that training tracks with the same own σ show in the same table bin, on the
    prior as is, corrected, or corrected and levelled.
- Test files: TTbar 9, 10, H→ττ 5, 46,454 tracks. Errors are event-bootstrap (200 draws); differences are paired.
  Validation (TTbar 8, H→ττ 4, 27,269 tracks) agrees within its errors unless stated.

**The decision columns and the three prompt cores (test; core ± error, µm except 1/R in 1e-5/cm, φ0 in mrad,
tan λ in 1e-3).**

| clusters | prior | b/c d0 | prompt z0 | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R | prompt φ0 | prompt tan λ |
|---|---|---|---|---|---|---|---|---|---|
| — | the OT track alone | 344 ± 14 | 2305 ± 20 | 8390 ± 103 | 609 ± 5 | 976 ± 31 | 8.19 ± 0.07 | 3.76 ± 0.02 | 8.19 ± 0.08 |
| true own | fixed table (today) | 20.0 ± 0.7 | 86.2 ± 1.0 | 567 ± 12 | 37.0 ± 0.3 | 233 ± 18 | 7.08 ± 0.07 | 1.20 ± 0.01 | 2.51 ± 0.03 |
| true own | bin prior as is | 19.3 ± 0.6 | 82.1 ± 0.9 | 501 ± 10 | 34.9 ± 0.2 | 211 ± 16 | 6.88 ± 0.07 | 1.13 ± 0.01 | 2.40 ± 0.03 |
| true own | predicted spread, as is | 19.2 ± 0.7 | 82.1 ± 0.9 | 502 ± 10 | 34.9 ± 0.2 | 213 ± 16 | 6.83 ± 0.06 | 1.14 ± 0.01 | 2.40 ± 0.03 |
| true own | own σ rescaled, as is | 19.3 ± 0.6 | 82.1 ± 0.9 | 502 ± 10 | 35.0 ± 0.2 | 210 ± 16 | 7.23 ± 0.07 | 1.14 ± 0.01 | 2.40 ± 0.03 |
| true own | bin prior corrected | 19.5 ± 0.7 | 82.1 ± 0.9 | 500 ± 10 | 34.8 ± 0.2 | 207 ± 16 | 6.62 ± 0.05 | 1.13 ± 0.01 | 2.40 ± 0.03 |
| true own | predicted spread, corrected | 19.4 ± 0.7 | 82.1 ± 0.9 | 502 ± 10 | 34.9 ± 0.2 | 212 ± 16 | 6.61 ± 0.06 | 1.13 ± 0.01 | 2.40 ± 0.03 |
| true own | own σ rescaled, corrected | 19.4 ± 0.7 | 82.1 ± 0.9 | 502 ± 10 | 35.1 ± 0.3 | 210 ± 15 | 7.01 ± 0.06 | 1.14 ± 0.01 | 2.40 ± 0.03 |
| true own | corrected, levelled per table bin | 19.4 ± 0.6 | 82.0 ± 0.9 | 500 ± 10 | 34.9 ± 0.2 | 210 ± 15 | 6.83 ± 0.06 | 1.14 ± 0.01 | 2.40 ± 0.03 |
| true own | predicted spread, corrected and levelled | 19.6 ± 0.7 | 82.1 ± 0.9 | 501 ± 10 | 35.0 ± 0.2 | 215 ± 16 | 6.79 ± 0.06 | 1.14 ± 0.01 | 2.40 ± 0.03 |
| chain's choice | fixed table (today) | 21.9 ± 1.0 | 92.1 ± 1.2 | 1194 ± 81 | 38.2 ± 0.3 | 554 ± 54 | 6.88 ± 0.06 | 1.22 ± 0.01 | 2.67 ± 0.03 |
| chain's choice | bin prior as is | 21.1 ± 0.9 | 86.9 ± 1.0 | 996 ± 75 | 35.8 ± 0.2 | 550 ± 49 | 6.73 ± 0.06 | 1.15 ± 0.01 | 2.55 ± 0.03 |
| chain's choice | predicted spread, as is | 21.1 ± 1.0 | 86.9 ± 1.0 | 995 ± 72 | 35.8 ± 0.2 | 550 ± 52 | 6.68 ± 0.06 | 1.15 ± 0.01 | 2.55 ± 0.03 |
| chain's choice | own σ rescaled, as is | 20.9 ± 0.9 | 87.1 ± 1.0 | 1036 ± 76 | 36.0 ± 0.2 | 561 ± 52 | 7.09 ± 0.06 | 1.16 ± 0.01 | 2.55 ± 0.03 |
| chain's choice | bin prior corrected | 21.0 ± 0.9 | 86.8 ± 1.0 | 999 ± 77 | 35.9 ± 0.2 | 535 ± 48 | 6.51 ± 0.05 | 1.15 ± 0.01 | 2.55 ± 0.03 |
| chain's choice | predicted spread, corrected | 21.2 ± 0.9 | 87.0 ± 1.0 | 1001 ± 73 | 35.8 ± 0.2 | 535 ± 54 | 6.49 ± 0.05 | 1.15 ± 0.01 | 2.55 ± 0.03 |
| chain's choice | own σ rescaled, corrected | 21.7 ± 1.0 | 87.7 ± 1.0 | 1240 ± 96 | 36.2 ± 0.2 | 570 ± 56 | 6.91 ± 0.06 | 1.17 ± 0.01 | 2.57 ± 0.03 |
| chain's choice | corrected, levelled per table bin | 21.0 ± 0.9 | 86.9 ± 1.0 | 1019 ± 77 | 35.8 ± 0.2 | 546 ± 50 | 6.70 ± 0.06 | 1.15 ± 0.01 | 2.55 ± 0.03 |
| chain's choice | predicted spread, corrected and levelled | 22.2 ± 1.1 | 87.1 ± 1.0 | 1042 ± 77 | 36.0 ± 0.2 | 565 ± 57 | 6.68 ± 0.05 | 1.16 ± 0.01 | 2.56 ± 0.03 |

**The covariance's effect: per-track prior − the bin prior of the same form (test, paired).**

| clusters | comparison | b/c d0 | prompt z0 | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R | prompt φ0 | prompt tan λ |
|---|---|---|---|---|---|---|---|---|---|
| true own | predicted spread − bin, as is | −0.1 ± 0.2 | +0.0 ± 0.1 | +1.2 ± 0.9 | −0.1 ± 0.1 | +2.8 ± 3.6 | −0.05 ± 0.02 | +0.00 ± 0.00 | +0.00 ± 0.00 |
| true own | predicted spread − bin, corrected | −0.1 ± 0.2 | +0.0 ± 0.1 | +2.2 ± 1.1 | +0.1 ± 0.1 | +4.7 ± 3.8 | −0.01 ± 0.02 | −0.00 ± 0.00 | +0.00 ± 0.00 |
| true own | predicted spread − bin, corrected and levelled | +0.3 ± 0.3 | +0.0 ± 0.1 | +1.2 ± 1.1 | +0.1 ± 0.1 | +5.1 ± 4.0 | −0.04 ± 0.02 | +0.00 ± 0.00 | +0.00 ± 0.00 |
| true own | own σ rescaled − bin, as is | −0.0 ± 0.3 | +0.0 ± 0.1 | +1.3 ± 1.1 | +0.1 ± 0.1 | −0.5 ± 4.0 | +0.35 ± 0.03 | +0.01 ± 0.00 | −0.00 ± 0.00 |
| true own | own σ rescaled − bin, corrected | −0.0 ± 0.3 | +0.1 ± 0.1 | +1.9 ± 1.4 | +0.3 ± 0.1 | +2.6 ± 4.7 | +0.39 ± 0.03 | +0.01 ± 0.00 | +0.00 ± 0.00 |
| chain's choice | predicted spread − bin, as is | −0.1 ± 0.3 | +0.0 ± 0.1 | −1.5 ± 12.7 | +0.0 ± 0.1 | +0.1 ± 14.1 | −0.04 ± 0.02 | +0.00 ± 0.00 | +0.00 ± 0.00 |
| chain's choice | predicted spread − bin, corrected | +0.2 ± 0.3 | +0.1 ± 0.1 | +1.9 ± 13.3 | −0.1 ± 0.1 | +0.5 ± 15.2 | −0.02 ± 0.02 | −0.00 ± 0.00 | +0.00 ± 0.00 |
| chain's choice | predicted spread − bin, corrected and levelled | +1.2 ± 0.6 | +0.2 ± 0.1 | +22.9 ± 16.5 | +0.1 ± 0.1 | +19.3 ± 16.0 | −0.02 ± 0.02 | +0.00 ± 0.00 | +0.01 ± 0.00 |
| chain's choice | own σ rescaled − bin, as is | −0.2 ± 0.3 | +0.3 ± 0.1 | +39.3 ± 18.3 | +0.2 ± 0.1 | +10.2 ± 14.5 | +0.36 ± 0.03 | +0.01 ± 0.00 | +0.00 ± 0.00 |
| chain's choice | own σ rescaled − bin, corrected | +0.7 ± 0.4 | +0.9 ± 0.2 | +240.7 ± 44.7 | +0.4 ± 0.1 | +34.8 ± 19.4 | +0.39 ± 0.03 | +0.01 ± 0.00 | +0.02 ± 0.01 |

**The table's own fixes, 0 bits (test, paired).**

| clusters | comparison | b/c d0 | prompt z0 | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R | prompt φ0 | prompt tan λ |
|---|---|---|---|---|---|---|---|---|---|
| true own | corrected − as is | +0.1 ± 0.2 | −0.1 ± 0.1 | −0.7 ± 0.7 | −0.1 ± 0.1 | −3.1 ± 3.1 | −0.26 ± 0.02 | −0.00 ± 0.00 | −0.00 ± 0.00 |
| true own | levelled − corrected | −0.1 ± 0.2 | −0.0 ± 0.0 | +0.0 ± 0.7 | +0.1 ± 0.1 | +2.6 ± 3.7 | +0.21 ± 0.02 | +0.00 ± 0.00 | +0.00 ± 0.00 |
| chain's choice | corrected − as is | −0.1 ± 0.2 | −0.0 ± 0.1 | +3.0 ± 9.2 | +0.0 ± 0.1 | −15.5 ± 9.6 | −0.22 ± 0.02 | +0.00 ± 0.00 | +0.00 ± 0.00 |
| chain's choice | levelled − corrected | +0.0 ± 0.3 | +0.1 ± 0.1 | +19.4 ± 10.4 | −0.0 ± 0.1 | +10.8 ± 11.1 | +0.18 ± 0.02 | +0.00 ± 0.00 | +0.00 ± 0.00 |

**The 0-bit table fix that matches the covariance in 1/R:** the corrected prior, levelled in the pT ≥ 10 GeV table
bins only (composed from the two lines above; test, paired).

| clusters | comparison | b/c d0 | prompt z0 | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R | prompt 1/R at pT ≥ 10 GeV | b/c 1/R |
|---|---|---|---|---|---|---|---|---|---|
| true own | levelled at high pT − corrected | −0.1 ± 0.2 | −0.0 ± 0.0 | +0.0 ± 0.0 | −0.0 ± 0.0 | +0.6 ± 1.2 | −0.00 ± 0.00 | −0.41 ± 0.10 | −0.03 ± 0.06 |
| true own | predicted spread, corrected − levelled at high pT | +0.0 ± 0.3 | +0.0 ± 0.1 | +2.2 ± 1.1 | +0.1 ± 0.1 | +4.0 ± 3.8 | −0.01 ± 0.02 | +0.05 ± 0.07 | −0.16 ± 0.06 |
| chain's choice | levelled at high pT − corrected | +0.2 ± 0.2 | +0.1 ± 0.0 | +22.9 ± 9.7 | +0.0 ± 0.0 | +8.5 ± 7.1 | −0.00 ± 0.00 | −0.26 ± 0.10 | +0.01 ± 0.06 |
| chain's choice | predicted spread, corrected − levelled at high pT | −0.0 ± 0.3 | +0.0 ± 0.1 | −21.0 ± 14.4 | −0.1 ± 0.1 | −8.0 ± 15.2 | −0.02 ± 0.02 | −0.05 ± 0.08 | −0.16 ± 0.08 |

- **High-pT prompt 1/R:** the high-pT levelling recovers what the covariance recovered, at 0 bits. On top of it the
  predicted spread adds +0.05 ± 0.07 and −0.05 ± 0.08.
- **Side effect of the levelling:** it levels all five parameters, and it widens the chain's prompt z0 95 % width by
  +23 ± 10 µm through the high-pT tracks' χ². A table fix should level 1/R only (not measured).
- **b/c-daughter 1/R** is the one place where the predicted spread gains beyond any 0-bit table tried here:
  −0.16 ± 0.06 (true own) and −0.16 ± 0.08 (chain's choice) on a core of 3.5 (about 4.5 %). Validation:
  −0.09 ± 0.12 and −0.28 ± 0.12.
  - It is not a decision column, and its breakdown by pT and |η| was not made (the breakdowns cover the decision
    columns and the prompt cores).

**Where 1/R moves: prompt 1/R core by pT interval (test, 1e-5/cm).**

| clusters | pT | OT alone | today | bin as is | bin corrected | levelled | predicted spread, corrected | own σ, as is |
|---|---|---|---|---|---|---|---|---|
| true own | below 3 GeV (29,047 tracks) | 9.49 | 8.08 | 7.89 | 7.60 | 7.85 | 7.61 | 8.41 |
| true own | 3-10 GeV (11,076) | 5.51 | 4.73 | 4.57 | 4.40 | 4.38 | 4.36 | 4.60 |
| true own | at least 10 GeV (813) | 1.44 | 1.78 | 1.77 | 1.81 | 1.41 | 1.46 | 1.40 |
| chain's choice | below 3 GeV | 9.49 | 7.89 | 7.74 | 7.46 | 7.74 | 7.50 | 8.27 |
| chain's choice | 3-10 GeV | 5.51 | 4.55 | 4.44 | 4.24 | 4.25 | 4.23 | 4.48 |
| chain's choice | at least 10 GeV | 1.44 | 1.91 | 1.90 | 1.86 | 1.60 | 1.55 | 1.56 |

- At pT ≥ 10 GeV the fit makes 1/R worse than the OT track alone: 1.78-1.91 against 1.44.
- The cause is the binned prior's 1/R width there. In the central barrel at pT ≥ 10 GeV, the Student-t scale of
  (OT − truth) / bin σ is 0.22-0.32, against 0.6-0.7 at low pT. The prior is 2-3 times too wide.
- Any of the following repairs it: the predicted spread, the own σ, or the 0-bit levelling.
- The paired difference "predicted spread, corrected − bin corrected" for prompt 1/R at pT ≥ 10 GeV is −0.27 ± 0.06
  (true own) and −0.31 ± 0.07 (chain's choice). Below 10 GeV it is −0.04 to +0.04 ± 0.03, and no |η| interval of
  0.4 moves by 2 errors in the chain's choice.
- b/c-daughter 1/R core (a high-pT population): −0.19 ± 0.08 (true own) and −0.15 ± 0.09 (chain's choice).
- d0, z0, φ0, tan λ: no column of the full grid moves by 2 paired errors in any class, for the predicted spread on
  either prior level. The only exception, displaced z0 core with true own clusters (+18 ± 10 µm, worse), is under
  2 errors.

**What the χ² normalisation does (the chain's choice, test, matched tracks).**

| prior | kept combination differs from the same form's bin prior | own kept, inner | kept cluster not own, inner |
|---|---|---|---|
| bin prior as is | — | 0.9420 | 0.0262 |
| predicted spread, as is | 0.7 % | 0.9421 | 0.0268 |
| own σ rescaled, as is | 1.1 % | 0.9418 | 0.0275 |
| bin prior corrected | — | 0.9418 | 0.0255 |
| predicted spread, corrected | 0.8 % | 0.9420 | 0.0261 |
| own σ rescaled, corrected | 1.6 % | 0.9395 | 0.0282 |

- **Choosing with the bin prior's χ² but estimating with the per-track prior** separates the two parts:
  - the estimate part of "predicted spread, corrected" is +0.2 ± 0.3 / +0.1 ± 0.1 / +1.0 ± 7.2 / −0.1 ± 0.1 /
    +5.7 ± 10.0 (b/c d0, prompt z0, its 95 % width, prompt d0, displaced d0);
  - the choice part is the rest, also within errors.
- **"Own σ rescaled, corrected" loses through the choice.** Its χ² keeps a wrong combination more often: prompt z0
  95 % width +241 ± 45 µm, of which +240 comes from the choice. The raw own σ is 1.3-3.5 times too small (fit
  review), and the calibration per |η| interval does not repair the pT trend.

**Validation** (the same comparisons, 27,269 tracks):
- "Predicted spread − bin, corrected", chain's choice: −0.1 ± 0.4, −0.3 ± 0.1, −11 ± 31, −0.1 ± 0.1, −1.8 ± 15
  in the five decision columns; prompt 1/R +0.02 ± 0.03. The prompt z0 core is −0.3 ± 0.1 on validation and
  +0.1 ± 0.1 on test, so there is no consistent gain.
- "Own σ rescaled − bin, corrected", chain's choice: prompt z0 +0.9 ± 0.3, its 95 % width +273 ± 72.

**What the missing off-diagonals limit.** Every per-track prior here keeps the bin's correlations. Section R2 shows
that the measured correlations of the OT errors do vary between hit patterns and own-σ groups. That part of a full
covariance is out of reach with the diagonal, so this ceiling is the diagonal's ceiling.

**Reading.**
- **Predicted spread on the prior as is or corrected:** no decision column moves by 2 paired errors, on either
  cluster kind. By the material rule of section 3 that is "no measurable change".
- **Predicted spread on the levelled prior:** the chain's b/c d0 is +1.2 ± 0.6 µm (2 errors, worse; validation not
  significant). Nothing gains.
- **Its only real effect is in 1/R at pT ≥ 10 GeV, a binned-prior defect.** A 0-bit level change of those table bins
  gives the same (see the composed line). Beyond that only the b/c-daughter 1/R remains (−0.16, about 4.5 %).
- **The raw own σ (follow-up 2's form) is materially worse** than the bin prior in the chain's choice: prompt z0
  +0.3 ± 0.1 µm (prior as is) and +0.9 ± 0.2 µm (corrected), and its 95 % width +39 ± 18 and +241 ± 45 µm. The
  cause is the χ² choice.
- Follow-up 2's earlier "nothing" (true own clusters, decision columns) is confirmed and extended: to the chain's
  choice, to all five parameters and their tails, and to both prior levels.

### R2. Fit-free information of the covariance diagonal

**Set-up.**
- Matched tracks with all five terms. Every OT track in these files carries a non-zero covariance, and the terms
  are continuous (about 114,000 distinct values per term in 120,000 training tracks).
- t = (OT − truth) / bin σ per parameter, with a Student-t likelihood. ν was fitted on training: d0 2, z0 3, 1/R 3,
  φ0 3, tan λ 2, i.e. heavy tails.
- Scales are fitted on training, and ΔI is evaluated on test (45,716 tracks). Validation gives the same within its
  errors; the bit allocation was chosen on validation.
- ΔI is the reduction of the expected negative log-likelihood against the table bin alone, in millibits per track.
- For scale: a code that moves every track's predicted width by a typical ±r (rms of the log) is worth about r²
  nats, i.e. 1,443 r² millibits.

**Does the spread follow the own σ?** Yes, but not one to one, and mostly in the top decile.

| parameter | slope of log(core width) against log(own σ), within table bins | core width, top / bottom own-σ quintile |
|---|---|---|
| d0 | 0.61 ± 0.06 | 1.70 |
| z0 | 1.07 ± 0.06 | 1.78 |
| 1/R | 0.50 ± 0.05 | 1.53 |
| φ0 | 0.48 ± 0.05 | 1.47 |
| tan λ | 0.72 ± 0.05 | 1.49 |

(Test files. A slope of 1 means that the spread scales with the own σ, 0 that there is no relation. Training gives
the same.)

**Calibration curve** (test): core width of (OT − truth) / bin σ in deciles of own σ / bin σ.

| parameter | decile 1 | 3 | 5 | 7 | 9 | 10 |
|---|---|---|---|---|---|---|
| d0 | 0.32 → 0.68 | 0.43 → 0.77 | 0.49 → 0.81 | 0.57 → 0.84 | 0.74 → 1.00 | 1.12 → 1.49 |
| z0 | 0.43 → 0.74 | 0.54 → 0.78 | 0.62 → 0.80 | 0.67 → 0.86 | 0.76 → 0.97 | 1.20 → 1.67 |
| 1/R | 0.19 → 0.71 | 0.27 → 0.70 | 0.31 → 0.74 | 0.37 → 0.79 | 0.52 → 0.91 | 0.69 → 1.12 |
| φ0 | 0.25 → 0.75 | 0.33 → 0.81 | 0.38 → 0.84 | 0.43 → 0.86 | 0.59 → 0.97 | 0.77 → 1.29 |
| tan λ | 0.24 → 0.79 | 0.35 → 0.81 | 0.45 → 0.79 | 0.53 → 0.84 | 0.64 → 0.88 | 0.88 → 1.29 |

- In each entry the first number is the median own σ / bin σ of the decile and the second the measured core / bin σ.
- The raw own σ is 1.3-3.7 times smaller than the actual spread.
- Over the lower eight deciles the spread hardly changes (0.68-0.90) while the own σ doubles. The information sits
  in the top decile. This agrees with the fit review's finding 8.

**The information, per code (test, ΔI in millibits per track; ± event bootstrap).**

| code | bits added to the address | d0 | z0 | 1/R | φ0 | tan λ | total |
|---|---|---|---|---|---|---|---|
| float: smooth model, own term | (float) | 33.5 ± 1.9 | 59.4 ± 2.5 | 31.6 ± 2.4 | 28.8 ± 2.1 | 24.1 ± 1.4 | 177.5 ± 7.5 |
| float: smooth model, all five terms | (float) | 42.9 ± 2.2 | 59.5 ± 2.6 | 43.5 ± 2.5 | 38.2 ± 2.3 | 23.3 ± 1.5 | 207.5 ± 8.5 |
| per term, global log scale, k = 1 | 5 | 8.2 | 24.6 | 4.9 | 2.8 | 9.6 | 50.1 ± 3.0 |
| k = 2 | 10 | 25.9 | 42.8 | 13.9 | 14.0 | 16.8 | 113.5 ± 4.8 |
| k = 3 | 15 | 31.1 | 50.9 | 27.0 | 25.8 | 19.5 | 154.2 ± 6.2 |
| k = 4 | 20 | 34.8 | 54.2 | 34.7 | 29.8 | 19.6 | 173.1 ± 7.0 |
| k = 5 | 25 | 34.6 | 54.4 | 36.6 | 28.8 | 19.2 | 173.5 ± 7.3 |
| k = 6 | 30 | 33.2 | 53.7 | 34.6 | 27.2 | 19.2 | 167.9 ± 7.4 |
| k = 8 | 40 | 29.4 | 51.4 | 32.4 | 22.7 | 15.1 | 150.9 ± 7.4 |
| per term, relative to the table bin, k = 3 | 15 | 29.8 | 48.2 | 31.7 | 27.6 | 16.3 | 153.5 ± 6.8 |
| per term, relative to the table bin, k = 4 | 20 | 32.3 | 51.1 | 35.5 | 28.3 | 17.2 | 164.4 ± 7.1 |
| joint, k-means, 1 bit | 1 | 27.1 | 37.8 | 27.5 | 25.7 | 13.7 | 131.8 ± 6.8 |
| joint, k-means, 2 bits | 2 | 33.2 | 46.4 | 31.9 | 29.2 | 16.6 | 157.3 ± 7.1 |
| joint, k-means, 3 bits | 3 | 29.6 | 42.1 | 29.7 | 24.9 | 13.7 | 139.9 ± 6.7 |
| joint, first principal component, 2 bits | 2 | 23.0 | 32.0 | 24.3 | 22.2 | 10.8 | 112.3 ± 5.8 |
| joint, first principal component, 4 bits | 4 | 36.2 | 44.4 | 35.0 | 31.8 | 13.9 | 161.4 ± 8.0 |
| joint, bits allocated on validation, 4 bits (all on the z0 term) | 4 | 32.8 | 48.7 | 26.7 | 25.8 | 16.5 | 150.6 ± 7.1 |
| free: number of stubs (4, 5, 6) | 0 in the word, 2 in the address | 22.3 | 21.4 | 34.3 | 25.7 | 6.5 | 110.2 ± 6.6 |
| free: hit pattern (7 bits, 42 values seen) | 0 in the word, 7 in the address | 26.0 | 28.5 | 29.2 | 23.4 | 7.3 | 114.5 ± 5.7 |
| extra, free: reduced χ² r-φ in quartiles | 0 in the word, 2 in the address | 108.2 | 16.9 | 59.8 | 97.9 | 7.0 | 289.9 ± 7.4 |
| extra, free: reduced χ² r-z, in quartiles | 0 / 2 | 0.8 | 0.0 | 1.9 | 0.8 | −0.1 | 3.3 ± 2.0 |
| extra, free: bend χ², in quartiles | 0 / 2 | −0.3 | −0.1 | 0.4 | −0.0 | −0.8 | −0.8 ± 1.5 |

Per-parameter errors of the code entries are 0.5-2.6 (full table: `info_test.json` and `info_val.json`).

- **The five σ move together.** The first principal component of the five log σ ratios holds 78 % of their variance,
  with nearly equal weights (0.49, 0.43, 0.44, 0.48, 0.41).
  - A joint 2-bit code (k-means, 4 centres) carries 76 % of the float information. The single best per-term budget
    (4 bits on each term, 20 bits) carries 83 %.
  - A single bit carries 63 %, if it is placed well (k-means splits off the wide tail). The same bit at the median
    (first principal component, 1 bit) carries only 26 %.
- **More bits lose.** Above 4-5 bits per term, or 2 bits jointly, ΔI falls. Each (table bin, code) scale is
  estimated from fewer training tracks (about 1,100 matched training tracks per table bin), so the codes start to
  fit noise. The float smooth model, with three numbers per bin and parameter, is the efficient use of the same
  sample.
- **Saturation by the declared rule** (within one paired error of the float): no discrete code reaches the float (all five terms), per parameter or in total, on validation or test.
  - Secondary comparison: each per-term code against the float that uses only the same term (declared after the
    first look, because a per-term code cannot use the other terms). **4 bits per term on the global log scale
    saturate d0, 1/R and φ0**, on validation and test alike.
  - z0 and tan λ stay 5 millibits short of their own-term float at every k. The smooth model beats any binned code
    there.
  - **In practice the information is used up at 4 bits per term (20 bits) or 2 bits jointly (76 % of the float);
    beyond that, more bits lose at this training size.**
- **The free proxies already carry about half.** The number of stubs or the hit pattern alone carry 110-115
  millibits, 53-55 % of the float.
  - Beyond the number of stubs, the covariance adds +20 ± 2 (1 bit per term), +33 ± 2 (2 bits) and +41 ± 3 (3 bits).
  - Beyond the hit pattern the measured addition is +0.5 ± 0.8 and +0.2 ± 1.1. That is a limit of the training sample:
    a (table bin, hit pattern) group holds about 30 training tracks, below the 50 a code needs for its own scale. It
    is not evidence that the hit pattern holds everything.
- **The track word's reduced χ² r-φ predicts the OT error better than the covariance does** (290 against 208
  millibits; d0 and φ0 most). It is not the subject of this study. Section R3 tests it once in the table address as
  a free 2-bit code.

**Off-diagonal indication.**
- Within table bins, the correlation of the OT errors changes between hit patterns and between own-σ quintiles more
  than statistics allow: χ² per subgroup 1.4-5.8 on test, 2.3-7.9 on training (1 would be statistics only).
- The size of the change is small: the rms change of the correlation is 0.02-0.03 for d0-φ0 and z0-tan λ, and
  0.05-0.06 for d0-1/R and φ0-1/R.
- A full covariance could carry this; the diagonal cannot. At these sizes it is unlikely to matter more than the
  diagonal's widths, which moved nothing in R1. This is not measured.

### R3. The code in the table address (hardware-like form)

**What was built.**
- Coefficient tables whose address is (|η| interval, pT interval, surface pattern, ladder code, covariance code).
  - Each training track's K and P come from the model with its true own clusters and its code's prior. That prior
    is the bin prior with each variance scaled by the code's predicted spread, s(table bin, code) / s(table bin),
    fitted on training.
  - K and P are averaged per key.
- Today's step 1 and inner candidates; the chain's choice (9 combinations, price 100) with each table's own χ²; and
  the true own clusters.
- **Codes carried from R2** (chosen on validation):
  - the joint 2-bit code (k-means), the best joint code at 3 bits or fewer;
  - the joint 1-bit code;
  - the first principal component at 4 bits, the best joint code overall;
  - as free codes: the number of stubs (3 values, 0 extra bits in the word);
  - the reduced χ² r-φ in quartiles (2 bits, the extra proxy).
- **Prior form:** the corrected prior throughout. The 2-bit k-means code is also built on the prior as is.
- **Two rules for a sparse (bin, code) key** (fewer than 20 training tracks):
  - **model-computed:** as asked, fu3's rule, a set computed at the key centre with the code's prior;
  - **copy:** added after the first result, because the model-computed rule moved tracks from training-averaged sets
    onto model-computed ones (see below). The key gets the 0-bit training set of its bin when one exists, and a
    model-computed set otherwise.
- **Checks:**
  - the rebuilt 0-bit table (prior as is) reproduces today's 915 training sets to a relative 1 × 10⁻¹¹;
  - it reproduces today's fits on every track (0 tracks differ by more than 0.01 µm, validation and test,
    both kinds of cluster);
  - its base fits address 4,984 sets in validation and test, the count in `SKIPS_IN_THE_FIT.md`.
- Both rules share the z0 = 0 model-set defect (fit review, finding 1). Every comparison below is table against
  table, so the defect is in both lines.

**Result (test, the chain's choice; code table − the 0-bit table of the same prior form, paired).**

| code (address bits) | sparse rule | b/c d0 | prompt z0 | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R | kept combination changed | chain's kept tracks on model-computed sets |
|---|---|---|---|---|---|---|---|---|---|
| none (0), corrected | — | 22.1 ± 1.1 | 92.1 ± 1.2 | 1189 ± 82 | 38.1 ± 0.3 | 532 ± 48 | 6.63 ± 0.05 | — | 19-22 % |
| k-means 1 bit (1) | model-computed | +0.0 ± 0.3 | +0.3 ± 0.2 | +59 ± 23 | +0.2 ± 0.1 | +3.7 ± 12.5 | +0.01 ± 0.02 | 1.1 % | 25-27 % |
| k-means 2 bits (2) | model-computed | −0.1 ± 0.4 | +0.9 ± 0.3 | +110 ± 33 | +0.3 ± 0.1 | +3.5 ± 13.9 | +0.07 ± 0.03 | 2.2 % | 34-37 % |
| first principal component, 4 bits (4) | model-computed | +0.7 ± 0.5 | +3.1 ± 0.4 | +243 ± 41 | +1.2 ± 0.1 | +14.8 ± 17.2 | +0.24 ± 0.03 | 3.8 % | 78-79 % |
| number of stubs (2; 0 in the word) | model-computed | +0.1 ± 0.3 | +0.4 ± 0.3 | +37 ± 22 | +0.2 ± 0.1 | +14.5 ± 12.9 | +0.02 ± 0.02 | 1.5 % | 30-32 % |
| χ² r-φ quartiles (2; 0 in the word) | model-computed | +0.5 ± 0.5 | +4.6 ± 0.4 | +859 ± 76 | +2.2 ± 0.1 | +102 ± 27 | +0.74 ± 0.04 | 4.2 % | 39-41 % |
| **k-means 1 bit (1)** | **copy** | −0.0 ± 0.2 | −0.1 ± 0.2 | +3.1 ± 14.3 | +0.0 ± 0.1 | +1.9 ± 10.8 | −0.04 ± 0.02 | 0.9 % | 19-22 % |
| **k-means 2 bits (2)** | **copy** | −0.3 ± 0.3 | −0.1 ± 0.3 | +14 ± 19 | −0.1 ± 0.1 | −2.6 ± 10.8 | −0.03 ± 0.02 | 1.6 % | 19-22 % |
| χ² r-φ quartiles (2) | copy | +0.1 ± 0.4 | +3.3 ± 0.4 | +641 ± 61 | +1.5 ± 0.1 | +70 ± 24 | +0.59 ± 0.04 | 3.3 % | 21-23 % |
| k-means 2 bits, prior as is (2) | model-computed | +0.2 ± 0.4 | +0.8 ± 0.3 | +102 ± 32 | +0.3 ± 0.1 | −4.5 ± 12.2 | +0.03 ± 0.02 | — | — |

(The first entry gives the 0-bit table's own values; the others are differences. The "prior as is" entry is against
the 0-bit table as is, which is today's table.)

- **True own clusters,** same tables (test): k-means 2 bits, copy rule: −0.1 ± 0.2, +0.3 ± 0.2, −0.2 ± 3.0,
  −0.1 ± 0.1, −1.1 ± 3.4; prompt 1/R −0.06 ± 0.02. With the model-computed rule: +0.0 ± 0.3, +0.8 ± 0.3, +1.0 ± 3.1,
  +0.2 ± 0.1, −0.2 ± 4.0.
- **Validation agrees:**
  - chain's choice, k-means 2 bits, copy rule: −0.7 ± 0.6, +0.1 ± 0.3, −29 ± 33, −0.2 ± 0.1, −7.7 ± 18.6;
  - model-computed rule: +0.9 ± 0.5 in prompt z0;
  - first principal component, 4 bits: +3.1 ± 0.6 and +267 ± 63;
  - χ² r-φ, copy rule: +3.1 ± 0.4 and +583 ± 104.
- **Reading:**
  - With the copy rule, the 1- and 2-bit covariance codes move no decision column by 2 paired errors on test, for
    either cluster kind. Prompt 1/R moves by −0.03 to −0.06 ± 0.02. That is the table-form image of R1's ceiling.
  - Validation shows two 2-error moves in the gaining direction that test does not repeat, both for 2 bits: prompt
    d0 −0.2 ± 0.1 (chain's choice) and the prompt z0 95 % width −10 ± 5 µm (true own clusters).
  - With fu3's model-computed rule they make the chain worse (prompt z0 +0.3 to +3.1 µm, its 95 % width +59 to
    +243 µm). The cause is the table rule, not the covariance: every added code splits training-averaged sets, and
    the share of kept tracks on model-computed sets grows from 19-22 % to 34-37 % (2 bits) and 78-79 % (4 bits).
  - **The χ² r-φ code is worse under both rules** (+3.3 µm prompt z0 core, +641 µm in its 95 % width, +0.59 in 1/R
    with the copy rule). A wider prior for tracks with a large χ² r-φ is the wrong model of their error: R2 shows
    those tracks' errors are larger, but they are presumably also biased by a wrong stub, which a width cannot
    describe. This is not followed further here.
- **No bit budget gains, so none saturates.** Measurement 1's saturation (4 bits per term, 2 bits jointly) is the
  point beyond which more bits carry no more information. At the fit it does not matter: 1 and 2 bits give nothing,
  and 4 bits only lose through the sparse sets.

**Table growth** (sets the base fits address in validation and test; UltraRAM per pair of pipelines on the basis of
`SKIPS_IN_THE_FIT.md`: 72-bit words of 18-bit numbers, 4,096 sets per UltraRAM, depth = ceil(sets / 4,096)).

| code | codes | base-fit sets addressed | of them model-computed | all 9 combinations' sets | UltraRAM, adopted 27-combination form, with K_R (P_RR)⁻¹ / only (P_RR)⁻¹ stored | UltraRAM, today's chain (separate sets) [E: scaled by sets] |
|---|---|---|---|---|---|---|
| none (today) | 1 | 4,984 | 4,069 | 6,830 | 222 / 122 (depth 2) | 143 |
| k-means 1 bit | 2 | 7,352 | 6,275 | 11,079 | 222 / 122 (depth 2) | about 230 |
| number of stubs | 3 | 9,175 | 7,941 | 14,654 | 333 / 183 (depth 3) | about 310 |
| k-means 2 bits | 4 | 11,167 | 9,812 (7,765 with the copy rule, 2,047 copies) | 18,777 | 333 / 183 (depth 3) | about 390 |
| χ² r-φ quartiles | 4 | 11,437 | 9,986 | 19,511 | 333 / 183 (depth 3) | about 410 |
| first principal component, 4 bits | 16 | 24,347 | 23,674 | 51,207 | 666 / 366 (depth 6) | about 1,070 |

- The memory grows by less than the number of codes, because not every code occurs in every key: × 1.5 for 1 bit,
  × 2.2 for 2 bits, × 4.9 for 4 bits in the base-fit sets.
- For scale: a VU13P has 1,280 UltraRAM and a VP1802 2,549 (`SCOPING.md`); a board holds 2-4 pairs of pipelines.
- The set counts are the sets addressed in these files, as in the earlier studies. The full key space is larger
  (`ALGORITHM.md` appendix C, item 7).

### R4. Cost comparison [E unless marked]

**The earlier costing the physicist most likely meant** is in `TRAINING_STUDY.md`, "The fit stage like for like: fixed
coefficients, a per-track broken-line solve, and the Kalman refit" (the physicist's question of 2026-11-24). Quoted:
- "per-track broken-line solve, dense LDLᵀ (17 × 17) | 2,000-2,800 [multiplications] | 17 (+12 in parallel)
  [sequential reciprocals] | about 2,100-2,900 / 3,100-4,300 [DSPs per pipeline, VP1802 / VU13P] | 294-374 clocks,
  0.82-1.04 µs (DSP58)";
- the banded form: "168-212 clocks, 0.47-0.59 µs if the two directions decouple";
- with the inner top, second or skip: "about 4,700-5,500 / about 7,000-8,200" DSPs per pipeline;
- "Latency is set by the pivot chain, not by the multiplications. Each of the 17 pivots needs the previous one's
  reciprocal and one or two dependent multiply-subtracts: 14-18 clocks per pivot on DSP58".

Follow-up 2's cost note, from the same document: "Per-track use of the OT covariance would force that matrix solve
and buys nothing".

`HARDWARE_ESTIMATE.md` and `fpga-build-scoping/SCOPING.md` have no costing of the per-track covariance in the fit.
They cost the Kalman update and the fixed tables.

| form | what the board computes per track | added clocks on the critical path | DSPs per pipeline | memory | what it buys (R1, R3) |
|---|---|---|---|---|---|
| **today: fixed table** | a table read, K x and xᵀ P x per combination | — | 1,110 for the 9 combinations (stage 7 as built) | 143 UltraRAM per pair of pipelines (today), 122-222 (adopted 27-combination form) | — |
| **code in the address** | a few comparisons of the incoming σ terms against a small per-bin threshold table, giving B bits; the address grows by B | **0** (the code is ready during stages 1-2, 49-64 clocks before step 1 and over 100 before the final fit; see below) | 0 | measured (R3): sets × 1.5 (1 bit), × 2.2 (2 bits); UltraRAM of the adopted form 222 / 122 → 222 / 122 (1 bit) or 333 / 183 (2 bits) per pair of pipelines | nothing measurable at 1 or 2 bits (R3) |
| **information form, 5 × 5** (fit review, finding 8) | per set: H = D′ᵀN⁻¹D′ and D′ᵀN⁻¹; per track: C_trk⁻¹ from 5 reciprocals of the σ terms (off the critical path), then one 5 × 5 symmetric solve per distinct pattern (4 in today's 9 combinations) and the χ² per combination | **+20-40** (the fit review's estimate) **to +70-90** (5 dependent pivots at 14-18 clocks each, the basis of "The fit stage like for like") | about +200-300 (4 parallel solves of about 40 multiply-adds and 5 reciprocals at 2-3 DSPs each) | per set D′ᵀN⁻¹ and the scattering smoother in place of K, plus H (15 numbers): about today's size | nothing in the decision columns (R1) |
| **full per-track solve** | the broken-line system per track | +130-340 (168-374 clocks against today's 33-41 for stage 7) | 1,500-2,900 (top choice), 4,700-5,500 (9 combinations) | none | the per-track geometry (−4 µm prompt z0), not the covariance (R1) |

**The code's clocks, in detail.**
- The σ terms arrive in the track word, as do tan λ and 1/R. The table bin (|η| interval, pT interval) is already
  formed in stage 1 for the windows.
- A k-bit code per term is k comparisons of the raw σ² against per-bin thresholds (monotone, so no square root or log
  is needed). The thresholds come from a table of 104 bins × (2^k − 1) values.
- A joint 2-bit code (k-means) needs a log of each term (a small LUT on the leading bits) and 6 linear comparisons
  between the 4 centres. That is a few hundred LUTs and 3-4 clocks.
- Both run in parallel with stages 1-2. The step-1 fit needs its coefficient address 49-64 clocks after the track
  arrives, the final fit over 100 clocks after. So no clock is added.
- **Read latency of the deeper memory:**
  - built as 2^B banks selected by the code, which is known early, the read path gains one multiplexer level:
    0-1 clock;
  - built as one longer UltraRAM cascade, the read latency can grow with the cascade length: about 1 clock per
    added pipeline stage of the cascade.
  - The banked layout keeps it at 0-1. Neither is measured.

**What decides.** Every form that uses the covariance costs memory (the code) or clocks and DSPs (the solves), and
none of them improves a decision column (R1, R3). Two 0-bit fixes of the table do what the covariance did for 1/R:
- the corrected trimming factor: prompt 1/R −0.22 to −0.26 (×1e-5/cm), at all pT;
- the level of the pT ≥ 10 GeV bins: −0.26 to −0.41 there.

They cost no clock and no memory. The one gain the covariance keeps beyond them is the b/c-daughter 1/R core
(−0.16 ± 0.07 on 3.5, R1), which is not a decision column.

### R5. Choices made along the way, checks, limits, files

**Choices I made that you may want to weigh** (each with its alternative):
- **Two 0-bit lines added after the first ceiling run** ("corrected" and "levelled"; section 8).
  - Without them, the high-pT 1/R gain would have been credited to the covariance.
  - The alternative was to report the plan's lines only.
- **The high-pT-only levelling is composed** from two runs, not rerun. That is exact for per-track fits, because each
  track's result depends only on its own prior.
- **Table form, a second sparse rule ("copy")** next to fu3's model-computed rule.
  - The model-computed rule as asked makes every code look harmful, and the harm comes from the set rule.
  - Both are reported. A hardware table would need a rule decided either way.
- **Saturation:** the declared rule (against the float that uses all five terms) is never met. I added the per-term
  comparison against the own-term float, declared after the first look, and give it as secondary.
- **The reduced χ² r-φ** was tested as a free code because it carries more information than the covariance (290
  against 208 millibits). In the fit it is clearly worse. It is reported, not followed.
- **Step 1 was left at today's prior** in every line. A per-track prior there would move the projection and the
  inner candidates (rebuild and rescore, not done). The final fit is where the χ² choice happens.

**Checks passed:**
- today's fixed-table line equals the stored combination fits on every track (validation and test, 9 combinations);
- the rebuilt 0-bit table equals today's (915 sets, 1 × 10⁻¹¹), and so do its fits on every track;
- 4,984 base-fit sets, as in `SKIPS_IN_THE_FIT.md`;
- every OT track in these files has all five covariance terms.

**Limits:**
- Only the diagonal (no off-diagonals in the data).
- About 1,100 training tracks per table bin. This limits the discrete codes, the (table bin, hit pattern) groups,
  and so "beyond the hit pattern".
- One detector scenario (AAAA); the SmartPixels angles are not in any fit.
- The fixed-point formats of the codes and of the per-track solve are not emulated.
- Lane use: the 4-bit table build held the shared lane for 15 minutes, the other jobs 1-6 minutes each.

**Files.**
- Code in `~/smartpixels/scratch_local/ot_covariance_bits/`:
  - `ocb.py` (helpers, the Student-t model, codes);
  - `covbits.py` (calibration, the ceiling fits and their evaluation);
  - `infobits.py` (the fit-free information);
  - `table3.py` (code tables and their evaluation);
  - `report1.py`, `report2.py` (tables);
  - `run_t0.sh`, `run_t3f.sh`, `run_eval3.sh` (lane job runners).
- Outputs in `/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits/` (about 125 MB):
  - `calib.pkl`;
  - `ceiling_{val,test}.{json,md}` (the ceiling; supersedes the first run's `eval2_*` and `fit2_*`, which lack the
    corrected and levelled lines);
  - `ceiling_<role>.npz`;
  - `info_{val,test}.json`, `info_alloc_val.json`;
  - `fit3_<code>_<role>.npz` and `fit3_<code>_info.json`;
  - `eval3_{corr,copy,asis}_{val,test}.{json,md}`;
  - logs in `logs/`.
