Verbatim copy of `~/smartpixels/.serena/memories/smartpixels-cluster-cnn-angles.md`, lines 1-5 and 60-231 (the file is dated 2026-10-02 01:16 CST), copied 2026-11-24; not rewritten.

# READ ORDER (2026-09-28): this file is chronological. The CURRENT truth = the sections "PURPOSE (user, CRITICAL)", "METRIC CONVENTION",
# "FINAL TARGET CLARIFICATION", "USER APPROVED (2026-09-28)", "EMULATOR v1", "SANITY PLOT", "DISC PROBLEM" and the last USER 2026-09-28 entry.
# Earlier sections (inflation k=1.5, "5 deg", payload comparisons) are SUPERSEDED; the payload numbers there are OPTIMISTIC (units bug, work queue).
# Frames: CMS alpha = dump spec cotB x1.882742 (the Lorentz/bending axis; PixelAV tan(theta_L) ~0.31-0.325 vs CMSSW Phase-2 0.202);
# CMS beta = dump spec cotA x6.528905. The CMSSW angleSource="cnn" (cb26c49) and cnn_nano_v2 use the REJECTED factorised model.

## !!! ANGLE CONFUSION (parent, 2026-09-27) -- a headline problem, previously under-reported as "sign accuracy"
Figures: cluster_cnn/figs/angle_confusion_by_surface.png (IL1-4, ID1-4; 18 bins; row-normalised), angle_confusion_fine*.png,
sign_confusion_3class.png; CSV results/angle_confusion_by_surface.csv. Scripts sign_confusion*.py, angle_confusion_*.py.
Opposite sign GIVEN |true| > 10 deg (fraction of clusters with |true| > 10 in brackets):
- barrel cotBeta: IL1 45% (94%), IL2 17% (91%), IL3 23% (88%), IL4 28% (85%) -> an X/mirror pattern: |beta| OK, the sign flips ->
  gross errors ~2|beta|. The 3-class view: 30% of ALL barrel clusters are wrong-sign AND |beta| > 5 on both sides. Payload: 0%.
  The CNN NEVER predicts |beta| < ~8 deg.
- barrel cotAlpha: IL1 (3D, no LA) 39% (43%) folded (predicts +); IL2-IL4 6.5-8% (fine).
- DISC cotBeta: predictions COLLAPSE to a near-constant (~ -15 deg on ID1/2, ~ -5 on ID3/4) regardless of truth -> disc beta
  effectively UNMEASURED (the earlier "8.2 deg sigma_MAD" was misleading). Disc cotAlpha collapses to ~0 (harmless: only 2-3% have
  |true| > 10).
Options (user decision): a module-orientation / prompt-pointing prior (the earlier "pos" variant gave beta sign 0.93-0.995 but
biases unlinked toward prompt = pessimistic); sign-folded use (|beta| only) downstream; investigate the disc-beta collapse
(100 um radial pitch x 150 um thick -> < 1 px length below ~35 deg, but the collapse persists at 60-80 deg -> likely a model/training
issue). The calibration agent was informed.

## USER DIRECTIVES (2026-09-27) after the confusion finding -- binding for CNN v2
- The magnitude + sign factorisation (atan|f| + BCE sign) was NOT surfaced and is REJECTED: it creates mirror flips (the worst
  outcome at large angles). Production models must INCLUSIVELY regress the signed angle (a target offset only with references).
- Parametrise on the module: at least ORIENTATION; preferred = chip-local frame (u, v, w projections of the global directions and B),
  plus layer/disk and sensor type. If not learnable -> separate models per subsystem (IL1 3D, IL2-4, ID1-4).
- Report the input level (4-bit dual-slope digi ADC vs electrons; is pre-ADC charge obtainable?).
- ANY production-relevant design choice (loss, target, frame, heads) must be surfaced for approval BEFORE adoption.
- The current cnn_nano_v2 angles come from the rejected factorised model -> they will need regenerating after v2.
- !!! PURPOSE (user, 2026-09-27, CRITICAL): the Phase-2 sensor will NEVER have an ML angle regression. The CNN is ONLY a
  conservative STAND-IN for the SmartPixels outputs (x, y, cotA, cotB), so that the real SmartPixels outperforms it. Figure of merit
  = EMULATION FIDELITY: ~50% worse than SmartPixels (user: "about 5 degrees in bending"). Truth and unrealistic detector info
  (pre-ADC charge, PSimHit, orientation/position) are ALLOWED. Constraints kept: angles for EVERY cluster incl. unlinked; no
  linked/unlinked tell; signed inclusive regression. OPEN: the payload alpha sigma_MAD near normal ~1.2 deg -> 1.5x = ~1.8 deg, NOT 5 deg;
  the user must settle which target (a ratio or an absolute ~5 deg).
- CONTINUOUS RESOLUTION PLOTS (parent 2026-09-27): cluster_cnn/figs/resolution_vs_angle_continuous_q68.png (68% quantile of |pred-true|
  about ZERO, bias/flips included; USE THIS) and _continuous.png (sigma_MAD about the median -- HIDES flips/bias: at alpha < -15 deg
  sigma_MAD reads 3-6 deg while the gross-error fraction is 100%). Near normal: payload alpha 1.2 deg (1.5x = 1.8), CNN 2.1-3.9;
  payload beta 1.75 (1.5x = 2.6), CNN ~15 deg at every layer; CNN beta up to 40-165 deg; CNN alpha fails completely for
  alpha < -15 deg (IL2-4) and < -5 deg (IL1). Payload beyond the PixelAV range = truth + edge-sigma smear (optimistic).
- !!! METRIC CONVENTION (user 2026-09-27): SmartPixels compares with RMS; the ~5 deg target = RMS of the GAUSSIAN CORE. PRIMARY =
  core RMS (iterative 3-sigma clip, RMS about ZERO so bias counts) + the fraction outside the core; DE-EMPHASISE MAD; show CONTINUOUS
  curves vs true angle (cluster_cnn/resolution_vs_angle_coreRMS.py -> figs/resolution_vs_angle_continuous_coreRMS.png).
  Baseline CNN core RMS near normal: alpha IL1 4.1 / IL2 1.9 / IL3 2.5 / IL4 3.1 deg (payload 1.2, 1.5x = 1.8); beta ~15-16 all
  layers (payload 1.73, 1.5x = 2.6); alpha 11-37 deg for alpha < -10. NB balanced sign flips end up INSIDE the clipped core (large
  core RMS, small tail fraction).
- USER 2026-09-27: residual DISTRIBUTIONS by |eta| required (cluster_cnn/residuals_by_eta.py -> figs/residuals_by_eta_IL234.png).
  FOCUS IL2-IL4 first; IL1 (3D) likely needs a different approach, deferred. cotBeta = an order of magnitude off (the critical problem).
  Base model IL2-4: beta |eta| < 0.5 = flat +-50 deg plateau, no core; higher |eta| = a sharp core + MIRROR side-peaks at +-2|beta|
  (full RMS 30-57 deg vs payload 0.2-1.5); alpha core 3-5 deg vs payload 1.1-1.5 (x3). The 3-sigma clip fails with heavy mirror
  peaks (IL3/IL4 "core" 44-57 deg) -> seed the core estimator at the mode, or use a Gaussian fit.

## CNN v2 STUDY RESULT (2026-09-27/28, subagent; NOT exported; awaiting user approval)
Code cluster_cnn/v2_*.py; results/v2_*.csv|json; figs/v2_residuals_eta_<variant>.png, v2_res_vs_angle_main_{A,B}.png, v2_confusion_main.png.
Models WDMac cluster_cnn_v2/models/{barrel,disc}_pos_hubsig (recommended). Metric: a mode-seeded Gaussian core (the 3-sigma clip latches onto mirrors).
- TARGET: SmartPixels core RMS (payload ~= the dump to 5-20% inside its range) alpha ~1.1-1.3 deg near normal -> 1.5x = 1.6-2.0;
  beta 1.7 near normal / 0.7-1.0 at 30-47 deg -> 1.05-2.7. The dump's FULL RMS alpha 2.45 / beta 1.87 (tails 2-3% beyond 5 deg, which the payload
  lacks). "~5 deg" matches NO SmartPixels metric (1.5x the dump full RMS = 3.7).
- FLIPS: barrel local y = -z, u/w flip with zOutward; the prompt sign(cotBeta) = zOutward x sign(z) (truth agrees 86-94.5%). The old CNN lacked
  orientation+side; its IL2-4 sign cue (~0.82) is likely the Lorentz tilt (fixes the product sign only; untested). The factorised head is NOT the
  root cause (signed GNLL -> hedged shoulders, still full RMS 24-47). Discs: the sign is 100% set by side x facing; no image info.
- VARIANTS (equal budget): best = "pos, hubsig" (Huber on signed atan(cot) + detached GNLL sigma; inputs in the local frame: z-hat & r-hat projections
  on u/v/w, sign(z), origin->hit unit vector, r, z, localX/Y, is3D, layer/disk; ADC/16): barrel alpha IL2/3/4 core 2.5/3.0/3.5 deg (~2x payload);
  barrel beta 8.9-11.5 (6-13x; >10 deg errors 24-26%); disc beta 0.57-2.1 (meets/beats 1.5x, via the prompt prior), disc opposite sign 0.3-1%.
  Separate barrel/disc models; a per-layer split = no gain; cot target slightly worse; MDN ~ Huber. BARREL = INFORMATION-LIMITED plateau.
- INPUT: pxQ = an exact LUT of the 4-bit dual-slope pxAdc (the lowest level stored). A finer ADC = config + re-digitisation; analog = C++.
- HYBRID ("truth feeding"): classes barrel 69.5% consistent-linked / 18.2% linked-bad-truth / 12.3% unlinked (disc 71/10.5/18.5). Unlinked
  truth ~absent (PSimHit 1.5%). UNIFORM hybrid: pseudo-truth = TP truth if consistent, else CNN + a residual drawn from linked in the same cell;
  then EVERY cluster = pseudo-truth + 1.5 x payload shift -> linked exactly at the target. Tell (AUC gain over CNN mean+sigma): Gaussian
  draw +0.013, binned residual table +0.004, nearest-neighbour +0.001. The naive hybrid (no uniform draw) = a big tell (disc 0.927).
  Prompt-prior cost: unlinked get prompt-like angles (disc 94% within 3 deg of prompt vs 31% truth) -> pessimistic.
- RECOMMENDED: the uniform hybrid (pos-hubsig fallback + binned residual table); if truth feeding is rejected: pos-hubsig alone.
  IL1: pos fixes the sign (alpha 2% / beta 8% wrong), alpha 2.07, beta 13.8 deg; a dedicated fix would need hit doublets.
- APPROVAL NEEDED: the head (Huber + detached sigma), the inputs (position/prompt prior), separate barrel/disc models, the hybrid scale k = 1.5 on the
  whole payload shift (the bias is scaled too) vs bias + 1.5 sigma N, no tails (Gaussian payload), discs using the BARREL payload JSON, the
  prompt prior for unlinked, the metric.
- !!! TARGET DEFINITION (user 2026-09-28): the target = the SmartPixels "MLP Full" RESIDUAL DISTRIBUTION (full shape, including its heavy
  tails, which reach +-60 deg at ~1e-4 of the peak), inflated x1.5. NOT the Gaussian payload. The user's plot uses PixelAV axes (swapped vs
  CMS: their R_alpha = CMS beta). Residuals should be DRAWN from the MLP Full dump (conditioned on angle/cell), scaled 1.5.
  The dumps are NOT local: CERNBox smartpix-box regression_outputs/dataset_3src_16x16_50x12P5/{full-precision/2t-mlp_FULL-vars.parquet,
  20t-mlp_FULL-vars.parquet, model-quantized/2t-mlp_FULL-model_quantized-vars.parquet,
  model-quantized_input-digitized/2t-mlp_FULL-model_quantized-input_digitized-vars.parquet} (smart-pixels-ml/summary-plots/Readme.md).
  summary-plots/residuals.json full_mlp [bias, width, width2]: no-quant alpha 0.12/1.29/1.18, beta -0.26/1.51/1.75, x -0.41/6.52/6.48 um,
  y 0.05/1.58/1.62 um; input-dig alpha -0.68/0.97/1.93, beta 0.40/2.01/1.90. Local only: 2t-{Conv1D_Full,Conv2D_Max,Mlp_Slim}-2bit dumps.
- USER DECISION 2026-09-28: the MLP Full dumps are unavailable/stale -> the TARGET reference = the Conv1D_Full-2bit dump (local,
  ngtagger-train/2t-Conv1D_Full-2bit_optimized-vars.parquet; the "favoured" model): its FULL residual distribution (tails incl.) x1.5, drawn
  jointly (dalpha, dbeta [+ x, y option]) per angle cell, in the CMS frame (a pure swap). The uniform hybrid is being rebuilt on this empirical library
  (the CNN v2 agent continued).
- !!! FINAL TARGET CLARIFICATION (user 2026-09-28): the TARGET = the distribution in the user's IMAGE (red "MLP Full" R_x, R_y, R_alpha, R_beta;
  PixelAV axes, swap for CMS) inflated x1.5. The Conv1D_Full parquet (2t, 2-bit; the user says the new quantised version) is ONLY a MAPPING
  (angle dependence + joint residual structure), quantile/width-corrected so the integrated emulated residuals match 1.5 x image.
  Image: ~/Desktop/Screenshot 2026-09-26 at 16.12.13.png (the agent digitises it -> CSV + an overlay proof).

## EMULATOR v1 (2026-09-28, subagent; NOT exported; awaiting approval). cluster_cnn/v2_{digitise_target,emulate,emu_validate}.py,
emu_target/ (digitised image CSV + overlay), figs/emu_*.png, WDMac cluster_cnn_v2/preds/emu_barrel_pos_hubsig.parquet, emu_qmaps.npz.
- The target = the digitised image (29 bins of 4.13 deg / 2.58 um; R_x 28 x 10.55 um) edges x1.5; CMS alpha <- R_beta, beta <- R_alpha, x <- -R_y, y <- -R_x.
- Pseudo-truth: class T (TP + helix within 1 cm) = truth; class C = pos-hubsig CNN + a joint residual from a class-T donor (surface, 5 deg alpha,
  10 deg beta cell). Positions: CPE for all (helix/PSimHit unusable/signal-only). Response: 1 of the 32 nearest dump rows in (alpha, beta),
  a monotone Q map pinned at the target bin edges; applied in degrees with wrapping.
- Marginals reproduce 1.5 x image (alpha full RMS 6.93 vs 7.16; beta 8.41 vs 8.47; > 10 deg 0.062/0.111 vs 0.072/0.119).
  Phase-2 class T: alpha core 6.5-7.9 / full 9-10.9 deg; beta core 3.5-22.6 / full 13-20.5 deg. pos-hubsig alone BEATS the target (the emulator
  degrades it). Class C is 1.3-2x broader. x/y are CPE-limited (5.3/21 um core), not SmartPixels-like. Leak +0.007 barrel / +0.002 disc.
- APPROVALS: dump rescale + payload regeneration; digitisation; Q (assumes the image sample has the dump's angle distribution); 1.5 x the
  full residual (bias incl.) vs bias + 1.5 x spread (alpha 10.0 vs 7.6 deg); 32-NN conditioning; extrapolation (degrees vs E2 cot);
  CPE positions; degrees + wrapping; binned class-C donors (training-event donors in production).
- DIRECT CHECK (parent 2026-09-28): cluster_cnn/image_vs_dump.py -> figs/image_vs_dump_vs_target.png, PixelAV axes: the digitised MLP-Full image
  (1x) vs the RESCALED Conv1D_Full dump (1x) vs the 1.5x target. Full RMS image / dump: R_x 8.85/6.96 um, R_y 2.44/2.44 um, R_alpha(=CMS beta)
  5.65/6.41 deg (the dump has entries beyond the image's +-60 plotted range), R_beta(=CMS alpha) 4.77/3.78 deg (the dump's tails are lower beyond ~15 deg).
  Fraction > 10 deg: R_alpha 0.069/0.066, R_beta 0.028/0.016. Cores match well. The image full RMS excludes anything beyond the plotted range.
- USER APPROVED (2026-09-28): scaling = BIAS KEPT + 1.5 x SPREAD; outside coverage = nearest dump rows; x/y = CMSSW CPE as-is.
- SANITY PLOT (parent): cluster_cnn/emu_simple_check.py -> figs/emu_simple_check.pdf (a new run v2_emulate_bs.py -> WDMac preds/emu_bs_barrel_pos_hubsig.parquet
  with emu*_Cpath_bs). Class T == the target REWEIGHTED to the Phase-2 angles exactly (IL2-4 alpha core 4.1 vs 4.2, beta 6.6 vs 6.8; discs beta 17.6 vs
  18.1). The "worse than the dump" widths are the ANGLE MIX: Phase-2 sits where SmartPixels itself is poor (beta 10-30 deg, bimodal). Class C route
  ~2x broader with flat tails (IL2-4 beta full RMS 22.5, 47% > 10 deg; alpha 13.7, 29%); discs C ~= T.
- DISC PROBLEM (user question): the dump is a barrel sensor (B perpendicular to E, Lorentz drift tan ~0.32 in CMS alpha); discs have E || B (no drift).
  The disc "target" (beta core 18 deg) is therefore questionable.
- USER 2026-09-28: NO PixelAV disc production anytime soon -> discs use OPTION 1 = EFFECTIVE-INCIDENCE MAPPING (query the barrel dump at the
  Lorentz-shifted cotAlpha; beta unchanged; disc results provisional). TIGHTEN CLASS C if possible (the tell must stay clean). The agent is prototyping
  both in Python (no CMSSW yet); the next step after approval = the CMSSW implementation per the parent's plan (the pseudo-truth classes + dump
  response + static sigma LUT; cnn_nano_v3; then refit calibration + study 20).

## EMULATOR v2 PROTOTYPE (2026-09-28, subagent; NOT committed; awaiting approval). cluster_cnn/v2_emu_classC.py, v2_emu_check2.py,
v2_emu_tradeoff_plot.py; figs/emu_check2.pdf, emu_classC_tradeoff.pdf; results/emu_classC_*.csv|json, emu_check2.csv;
WDMac cluster_cnn_v2/preds/emu_cc.parquet.
- DISC effective-incidence mapping (PROVISIONAL): PixelAV Lorentz offset c = -0.312 in CMS cotAlpha (coverage midpoint -0.3117; width-profile
  symmetry -0.32; part.93 0.325). Discs: cotA_eq = cotA_disc + c; beta unchanged; the alpha response applied in COT. Disc class T alpha full
  RMS 8.05 -> 6.57 deg (core 5.4 -> 5.0). Disc BETA unchanged: full RMS ~18 deg, 63% > 10 deg, NO Gaussian core (disc beta 5-30 deg sits in
  the dump's bimodal region = a property of the SmartPixels model).
- CLASS C: recommended (b) knn = pos-hubsig CNN + a donor residual from the 10 nearest class-T clusters (standardised observables: CNN alpha, beta,
  sigma_alpha, sigma_beta, sizeX, sizeY, log charge, r, |z|, localX, localY; per surface; the other event half -> training events in production). Tell
  +0.0009 barrel / -0.0001 disc (old binned +0.0086/+0.004). IL2-4 closure alpha 12.65 deg full / 23.9% > 10; beta 22.0 / 45.9%
  (T: alpha 6.9/6.9%, beta 14.4/31%). The floor = CNN error (beta 13.2) (+) response (14.4): no-donor beta 19.3 but tell +0.027. The ensemble adds
  nothing; the donor-scale knob trades width for the tell.
- APPROVALS: c = -0.312; disc alpha response in cot; knn donor (11 observables, 10 NN); donor scale 1.
- USER 2026-09-28: approved (1) disc c = -0.312 (a LOOKUP key only) and (3) the knn class-C donor; (4) lambda = 1 explained (the tell trade-off).
  (2) REJECTED the mixed construction (degrees on the barrel, cot on the discs): ONE CONVENTION EVERYWHERE -- the output = cotA/cotB in the CMS
  module-LOCAL frame (the refit projector's frame for innovation/chi2); residuals applied in COT on ALL surfaces
  (out = ps_cot + bias_cot + 1.5 (r_cot - bias_cot)); validation vs the 1.5 x image in degrees; verify the emitted cot vs projector predictions
  (innovation centred, barrel + disc). The agent is re-deriving.
- EMULATOR v3 = ONE CONVENTION (2026-09-28; cluster_cnn/v2_emu_cot.py, v2_emu_frame_check.py; figs/emu_check2.pdf, emu_classC_tradeoff.pdf,
  emu_frame_check.pdf; *_degspace = superseded; WDMac preds/emu_cot.parquet): emitted cot = ps_cot + bias + 1.5 (r - bias) on ALL surfaces; the lookup is
  the ONLY place degrees appear (32-NN in (atan alpha, atan beta); discs use atan(cotA + c)). No wrapping. Class T still == the reweighted target
  (IL2-4 alpha 6.60 vs 6.58 deg; beta 14.78 vs 14.84). knn class C: tell +0.0003 barrel / -0.0004 disc; IL2-4 alpha 12.7 / beta 22.7 deg.
  ISSUE: IL1 class C beta full RMS 23.9 -> 29.7 because cot donor residuals near grazing can cross +-infinity (now counted as a ~180 deg error) -> needs a policy.
  FRAME CHECK: the independent Python projector reproduces the producer tpLocalCot exactly (0.0000 deg); innovations centred for alpha (-0.06..-0.86 deg)
  and barrel beta (+-0.9 deg). DISC beta: a facing-dependent bias (+8.4 deg for beta < 0, -2.3 for beta > 0) from the SmartPixels model's own shrink +
  asymmetric sign flips (46% vs 26%) = a property of the dump, carried via the ASSUMPTION that the chip response lives in the CMS local frame
  (PixelAV z_pix = -w_cms; the collection side is fixed relative to local w on every module) -- needs user confirmation.
- !!! CORRECTIONS (user, 2026-09-28): (1) the cot-SPACE ARITHMETIC was a TRANSFORM FAILURE (cot diverges at grazing -> +-inf crossings). The rule =
  ONE OUTPUT convention (local-frame cot); the arithmetic in ANGLE space (atan), SATURATE at +-(90 - eps), NEVER wrap; convert to cot only at output.
  The agent is re-deriving (the cot version kept as *_cotspace). (2) The "disc beta facing-dependent asymmetry / frame assumption" story was WRONG
  framing. DRAWN (cluster_cnn/disc_beta_drawing.py -> figs/disc_beta_drawing.pdf): the SmartPixels model itself predicts ~0 (+-5 deg) for true
  |beta| < ~25 deg (a PLATEAU, near alpha_eq and near alpha = 0 alike); disc beta (5-30 deg, sign = facing x side) inherits it -> residual ~ -beta_true
  (median residual +8..+12 deg for beta < 0, -5..-8 for beta > 0). The dump is sparse there (~50-140 rows per 5 deg bin within an alpha band).
- DRAWING v2 (user request, 2026-09-28): cluster_cnn/disc_beta_drawing2.py -> figs/disc_beta_drawing2.pdf. The dump alpha bands (-25..-10, -5..5) are
  statistically compatible -> AVERAGED (N = 18k). Disc facing defined vs the IP (+ = local w away from the IP: sign(axZz) == sign(z)); the - facing
  panel is mirrored. + and - facing agree everywhere EXCEPT inside the plateau (|beta| < ~20 deg): there the emitted beta sits at a few deg of
  FIXED LOCAL-FRAME sign, so after mirroring the two facings differ by <= 0.15 column fraction (a plateau-centre offset, not sign flips). Everything
  else is compatible.
- EMULATOR v4 = ANGLE-SPACE (2026-09-28; the CURRENT prototype): cluster_cnn/v2_emu_angle.py, v2_emu_transform_audit.py (check/tradeoff/frame scripts take
  EMU=ang|cot); WDMac preds/emu_ang.parquet; figs emu_check2 / emu_classC_tradeoff / emu_frame_check / emu_transform_audit (.pdf); results/emu_check2_constructions.csv.
  angle_out = angle_pseudo + bias_deg + 1.5 (r_deg - bias_deg), saturate at +-(90 - 0.01), cot only at output; discs look up alpha_eq = atan(cotA - 0.312).
  Class T == the reweighted target on EVERY surface (IL2-4 alpha 6.89/6.86, beta 15.06/15.07; IL1 beta 11.86/11.84; ID alpha 6.59/6.29 (core 4.55/4.35),
  ID beta 18.2/18.0). knn class C: tell +0.0006 barrel / -0.0003 disc; IL2-4 alpha 12.9 / beta 23.0. The transform adds NO sign flips (the audit: saturation
  0.05-0.07%; every sign change traces to 32 opposite-side dump rows at |beta| >= 53 deg). IL1 class C beta at |beta| > 84: 50-130 deg from the CNN pseudo-truth on the
  wrong side of grazing (not the transform); IL1 C beta core 1.7, full 29.5. Choices: eps 0.01; class-C pseudo-truth saturated alike; the 32 outlier dump rows kept.
- DRAWING v2 UPDATE (user: "difference against the average, not each other"): disc_beta_drawing2.pdf now = row 1: each facing (unmirrored) minus the 1x dump
  average (structure = the 1.5x inflation itself); row 2: each facing minus the 1.5x TARGET average (the dump, bias kept + 1.5 spread, angle space) -> NO
  coherent structure for either facing, only cell-level noise (max 0.11-0.12 column fraction; the dump has ~70-120 rows per 3 deg column at small |beta|).
  => + and - facing are each compatible with the target.
- CLASS C vs T EMITTED ANGLES (parent 2026-09-28): cluster_cnn/classC_vs_T_angles.py -> figs/classC_vs_T_angles.pdf (+ table pages; results/classC_vs_T_angles.csv).
  Class C emitted alpha has ~10x heavier tails beyond |alpha| ~20 deg than class T (IL2-4 rms 21-23 vs 14.5 deg; > 60 deg 1.4-2.2% vs 0.24%); the CNN estimate for
  unlinked is confined to alpha ~[-22, +33] deg -> the tails come from the donor + response. Beta: C ~ T in the barrel (IL2-4 rms 38-42 vs 44), discs C tails ~10x T.
  Saturation (clamp at +-(90 - 0.01)): T <= 0.064%, C <= 0.15% except IL1 C beta 0.79%. NB the producer's existing |cot| > 12 validity gate (> 85.2 deg) would turn
  saturated outputs into "no angle" -> recommend a saturation flag in the nano + a per-job monitor so the clamp cannot silently hide failures.
- USER 2026-09-28: ACCEPT the class-C tails as-is. The discs WILL be poor estimates; live with it. The clamp is probably fine (plus the saturation flag/monitor
  proposed by the parent, pending implementation).
