# Track MVAs_BRGBL: trained on BR-GBL tracks, with the five parameter corrections in the joint network (plan)

> Plain names since 2026-11-25; see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

Written 2026-11-24 22:36 CST (clock read with `date`), before any model of this plan was trained, before any
validation width of a new model and before any test number. Results go into a new section of
`doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md` titled with the _BRGBL postfix. Code: `brgbl_*.py` in
this folder. Outputs: `/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl/` (OUTB).

The physicist's rulings (2026-11-24): the BR-GBL chain needs its track MVAs trained on BR-GBL tracks; every model,
folder, table, file and heading carries a postfix naming the tracks it reads (`_BRGBL`, `_seedlessRefit`, `_OT`,
`_OTextended`); the existing models stay as the `_seedlessRefit` benchmark; the five regressed parameters are outputs
of the joint network.

## 1. The chain (tracks_BRGBL)

- **The recommended selection:**
  - ranker 50 trees × depth 3 (`rkmx_out_d3_n50c`), broken-line step 1 (`_g`);
  - slots 8 / 4 / 8 / 4, score threshold 0.1;
  - Inner top, second or skip (best / second / empty on the two innermost used inner surfaces), price 100;
  - final fit on the ladder-bit tables with model-computed sets.
  - The step-2 choice comes from the saved step-2 forests applied to the stored candidates of every file (the price
    study's and partb.step2's code path); the 9 combinations come from fu3.all_options, the kept one from fu3.choose.
- **Checks** before any use:
  - the choice equals the price study's stored choices (`pcond_choice_*_g_slots8-4-8-4_{val,test,...}.npz`);
  - the kept estimate equals choose(·, 100, 3) on its stored 9 combinations (`pcond_combos_*_{val,test}.npz`);
  - its price-100 cores on TTbar test equal the reported 21.9 / 91.6 / 499 µm.
- **Every OT track of the 13 role files.** Roles by file, the chain's: training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3;
  validation TTbar 8 + H→ττ 4; test TTbar 9, 10 + H→ττ 5, quoted once. TTbar 4, 6 and H→ττ 7, 8 are never read.
- **Not the top choice as a second point:** the recommended selection is the inner top, second or skip, and a network on the top
  choice is already measured (the previous section).

## 2. Inputs: the common list_BRGBL (alpha_beta: 81, one to one with the shared network's)

Every input is a quantity the BR-GBL board has, and relative to the BR-GBL track. No truth.

| group | the shared network's (seedlessRefit) | _BRGBL |
|---|---|---|
| OT track (13) | inv_pt, tanL, abs_eta, nStubs, nmiss_interior, chi2XYRed, chi2ZRed, chi2BendRed, trkMVA1, sig_kf_rinv, sig_kf_phi, sig_kf_tanl, sig_kf_z0 | the same (the OT track; checked equal to the shared network's cache on its 11 files) |
| fitted track (5) | r_inv_pt, r_tanL, \|Δz0\|, \|ΔtanL\|, Δ(1/pT) (refit − OT) | the same of the BR-GBL fit (pT = 0.0114257 / \|1/R\|) |
| fit summary (10) | refit performed, any window truncated, crossings, accepted hits, largest window, χ² totals x / y / α / β, Σ ln(S_v / σ²) | fit performed (≥ 1 cluster used); any window with more candidates than slots; surfaces crossed; clusters used; largest window; Σ of the per-surface signed-χ² magnitudes of u / v / dφ (α-like) / dcotθ (β-like); Σ over used u, v coordinates of ln(table Cov(x, x) diagonal / σ_noise²) |
| per surface × 8 (48) | crossed, attached, signed χ² x / y / α / β | crossed (the board's projection: OT-only for IL3, IL4, ID3, ID4; step 1 for IL1, IL2, ID1, ID2), used in the kept combination, sign(r) (r / σ_noise)² of the post-fit residuals u, v and of the angle differences to the fitted track (dφ = cluster direction azimuth − fitted direction at the cluster's radius; dcotθ = cluster cotθ − fitted tanL); SENTINEL where not used |
| final covariance (5) | the refit's final variances (1/R, φ, tanL, z0, d0) | the coefficient set's covariance diagonal (the table entry: mean over the set's training tracks of the covariance of the estimate made with the set's coefficients; model-computed sets at the bin centre) |

- **Windows and unattached clusters:** the window contents enter as the shared list does: largest window, any window
  truncated, and per surface crossed but not used. The windows are the board's: OT-only for the outer surfaces, the
  narrowed step-1 windows for the inner ones.
- **σ_noise** is the model's fitted per-surface, per-|η|-bin (0.4) measurement σ (fu2.Model.sig), a constant table.
- **The angles' Σ ln term has no angle part:** the fit has no angle coordinates.
- **Start-radius output only (late, as ruled):** |d0_fit| and the table d0 variance. Its tree teacher reads |d0_fit|
  and |d0_fit| / σ_tab(d0), with the same σ.
- **Correction outputs only (late):** the signed fit − OT shifts of z0, φ0, tanL and 1/R. **No d0 value**
  (amendment 1 of the regression plan), so neither |d0| nor the d0 shift.
- **Angle variants** (`--angles`): none / alpha / beta / alpha_beta drop or keep the angle inputs as the tree study
  does. This run: alpha_beta.
- **Truth guard:** the input names pass snet.truth_screen. The nano source columns were already screened
  (`reg_guard.py`); the chain adds only its own reconstructed quantities.

## 3. Targets

- **clean_BRGBL:** OT track genuine and no used cluster that is not the OT track's particle's (the shared study's
  "otlink" definition, with the chain's used clusters).
- **Widths:** fit − truth in the tree study's units (d0, z0 µm; tanL 10⁻⁵; 1/R 10⁻⁶ cm⁻¹; φ0 µrad). 1/R truth: the
  BR-GBL tables' tp_rInv (the k_bend form of joint_heads is not used); matched tracks; windows |fit d0| ≤ / > 0.02 cm.
- **Start radius:** the production radius, cumulative form. Thresholds: the five fixed ones, then the BR-GBL track's
  crossing radii (the final fit's helix, crossed surfaces, ascending, up to 6).
- **Corrections:** true − fit in the BR-GBL units (d0, z0 µm; 1/R 10⁻⁵ cm⁻¹; φ0 mrad; tanL 10⁻³), matched tracks.

## 4. Trees_BRGBL (the recipes unchanged)

- **Six heads jointly, per window:** joint_heads at λ = 0; XGBoost hist, depth 3, 100 rounds; 20 trials (0
  deterministic, then subsample and column sampling 0.8); the best by the validation information of the five widths.
  This gives the clean-track trees_BRGBL (100 × 3 per window, its clean output) and the width teachers_BRGBL.
- **Start-radius forest_BRGBL:** the cumulative form, depth 4, 150 rounds, 20 trials, prompt tracks thinned to a
  quarter with weight 4, the best by validation loss, on the common list_BRGBL + |d0| + |d0| / σ_tab(d0).

## 5. The joint network_BRGBL

- **Shape:**
  - the ruled shape: trunk (H1, H2) on the common list_BRGBL;
  - two output sets (the window picks one) of [5 widths + 5 corrections], linear from the trunk;
  - the skip from the 9 variance inputs into the widths, as ruled;
  - the start-radius output: trunk + |d0| and its table variance late → K → the 13 knots;
  - the 4 signed shifts late, linear into the corrections.
- **Losses:**
  - the six: recipe r2's weights (d0 6, tanL 2, 1/R 4, φ 4, z0 1, start 1), distilled at share 0.5 from the
    teachers_BRGBL (σ² capped at the window's residual cap);
  - the five: Huber δ = 1 of (S_w g − t) / σ_track, weight 5, matched tracks. σ_track is the fit's per-track model σ
    (C_fix), a training weight only.
- **Training:** 80 passes, AdamW 3e-3 cosine; quantization-aware 8 bits, 25 passes; 5 seeds per size.
- **Sizes (the shared ladder):**

  | step | trunk | K | multiplications |
  |---|---|---|---|
  | 1,500 | 12, 12 | 8 | the ruled 1,554 + the corrections' outputs |
  | 3,000 | 26, 16 | 12 | |
  | 6,000 | 48, 24 | 16 | |

- **Trial choice:** failed (non-finite) and outlying (validation joint loss more than 0.05 above the median) are
  discarded; the best by validation loss counts.
- **Comparison (cost and performance):** the separate correction network on the same tracks: 16 × 16 with angles
  and 32 × 16 without angles, the regression plan's recipe with this chain's fit as base, 5 seeds.

## 6. Comparisons and criterion

- **Six outputs_BRGBL against trees_BRGBL, the analogue of the 13:**
  - the information of the five widths in each window (10) and the start-radius loss (1), paired event bootstrap,
    200 resamples;
  - the clean output is the trees_BRGBL in both, so its difference is 0 by construction.
  - **Not worse** = none of the 11 worse than trees_BRGBL by more than 2 paired errors.
- **Five corrections against the fit alone,** per class (prompt, b/c-hadron daughters, displaced): core, 95 %
  width, RMS, paired event bootstrap. **Pass** = no parameter's core worse than the fit in any class beyond 2 paired
  errors, and at least one parameter improved (better beyond 2 errors in at least one class, without its RMS or 95 %
  width worse there). Each parameter's verdict is reported.
- **A size passes** if both hold.
- **The declared pick is the smallest size that passes on validation** (TTbar 8 + H→ττ 4). The test verdicts of
  every size are reported, quoted once, without choosing on them.
- **Benchmark:** network_seedlessRefit and trees_seedlessRefit as they are, on their own test events (175), quoted
  beside, labelled; they are not on the same tracks.
- **Output word:** the 192-bit allocation (OUTPUT_FORMAT.md):
  - the information lost by the _BRGBL MVA outputs at their allocated widths (clean logit 6, widths 7, start logits
    5; uniform steps between the training tracks' 0.1 and 99.9 % points);
  - and the corrected parameters at their fields (1/R 15, φ0 14, tanL 17, z0 16, d0 17).

## 7. In-sample chain on the training files (pre-declared handling: accept and quantify)

The chain's rankers, windows and tables were made on the training files, so its choices there are cleaner than on new
files. I accept this, and quantify it on validation:
1. own-cluster rates (IL1 kept own) and the fit's cores per class: training files against validation files;
2. the trees_BRGBL and network_BRGBL information: training against validation tracks;
3. the pull calibration of the widths (residual / σ̂, core) on validation: flagged if it is more than 5 % from the
   training value.

Out-of-fold choices are not done. They would mean retraining both rankers, the windows, the step-2 candidates and the
coefficient tables per fold.

## 8. The recipe as one command per scenario

    brgbl_mva.py all --detector AAAA --angles alpha_beta --quant none

- The stages: chain → inputs → trees → start forest → teachers → networks → evaluation.
- The detector scenario and the quantization scenario select the chain's outputs. Today only AAAA at full float
  exists for the BR-GBL chain.
- The angle scenario selects the input variant.

## 9. Deviations

- **Material:** another chain or selection; another input list than declared here (a definition fix documented
  before the results is minor); other targets; another criterion, roles or test set; any truth input; any choice on
  test tracks.
- **Minor:** tree trials 10-20 (for time); sizes within ±25 %; 3-5 seeds; recipe details checked on validation; the
  separate comparison networks dropped for time; added diagnostics, reported as such.

## Follow-up (written 2026-11-24 23:14 CST, after the declared ladder's result and before any of these trainings)

**The declared result:** no size of section 5 passes. The six are not worse than the trees_BRGBL on test at any size,
but on validation displaced z0 is worse at 5 of 6 size × format points. The five fail at every size: b/c-daughter
d0, z0, φ0 and tanL are 40-190 % wider on test.

**The cause, read on validation only:** it sits in the displaced window (|fit d0| > 0.02 cm).
- That output set is dominated by badly fitted prompt tracks (median correction 300 µm in d0).
- A linear output of the 12-wide trunk cannot tell them from the well-measured b/c daughters in the same window
  (d0 × 2.9, z0 × 6.9 there).
- In the prompt window b/c daughters are unchanged (0.87-1.02).

**Follow-up configurations** (labelled as such; the same recipe, criterion and pick rule, trunk 12, 12 and K = 8 as
the 1,500 step; 3 seeds each):
- **F1, K_r = 16 and 32:** the corrections through a private hidden layer K_r → ReLU → 10, reading [trunk's last
  hidden layer, the 4 late shifts], as the start-radius output has its own layer.
- **F2, K_r = 16:** F1 whose private layer also reads, late, the separate network's BR-GBL block without angles (the
  post-fit residuals u and v, the cluster offsets inside the ladder group or disc sub-plane, the ranker's top and
  second scores, the used and ladder bits, the fit χ², the fit − OT shifts of z0, φ0, tanL and 1/R; no d0 value).
  This is the input form that made the separate network pass.
- **Pick:** the smallest passing configuration on validation, by multiplications. The test is quoted once for each.

## Follow-up, second step (written 2026-11-24 23:26 CST, after the first step's result and before these trainings)

**The first step's result:** no configuration passes.
- With a private layer the corrections now pass on test in float. F1, K_r = 16 and F2 improve all five, worse in none;
  at 8 bits b/c-daughter d0 is worse.
- But the six get worse against the trees_BRGBL on test (prompt 1/R width, displaced d0) and on validation (prompt
  1/R, displaced z0 and tanL): at the 12-wide trunk the corrections take the trunk's capacity from the six.

**Second step** (the same recipe, criterion and pick rule, 3 seeds each):
- F1 and F2 (K_r = 16) at the next sizes: the 3,000 step (26, 16; K 12) and the 6,000 step (48, 24; K 16).
- **F2d:** F2 with the corrections' gradient stopped at the shared layers (the trunk is trained by the six alone, as
  the regression study's frozen-trunk form, but in one training), at the 1,500 and 3,000 steps.
- **Pick:** the smallest passing configuration on validation, by multiplications. Test quoted once for each.

## Reference added (written 2026-11-24 23:47 CST, before its trainings)

**The six-output network_BRGBL alone** (the ruled shape, no corrections, their loss weight 0): 1,500 step, 5 seeds. It
is the six of the two-network design (six-output network + separate correction network), which needs its own six
reference. Judged by the same six-output criterion; it is not a candidate for the joint pick.
