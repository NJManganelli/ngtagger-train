# Physics review, round 1: SmartPixels output bits and the track refit (PLAN.md draft 0)

Reviewer: physics (CMSSW / L1T), 2026-11-11. Review only; nothing was implemented or run in a CMSSW area.

Checked read-only against:
- ngtagger-train `main` at 47d265a (`eval_refitq/replay/`, `eval_refitq/combinatorics/`, `src/ngtagger/train/trackmva.py`);
- the CMSSW_20_1_0_pre1 arm area (`L1Trigger/Phase3SmartPixels`, `DPGAnalysis/Phase3SmartPixelsNanoAOD`);
- the D121 module geometry file `cmssw/work/otstub_arm/spix_module_geometry_D121.json`;
- the network predictions on the SD card (`predictions_full_mlp_4-quantized.parquet`);
- one local 25-event PU200 nano (`cmssw/work/spix_v7_pu200.root`).

WDMac is not mounted, so nothing on canon_v5 was opened (see the last section).

## Verdict: APPROVE-WITH-CHANGES

The plan is right on the points that matter most:
- the Python replay as the vehicle;
- the frame mapping;
- rejecting "true helix + network residual" for the main arms;
- per-link angle ranges with a global comparison;
- widening the window by the quantization variance;
- draws tied to the cluster;
- labelling the near-full-resolution point as an extrapolation.

Three HIGH changes are needed before implementation. They are mechanical and need no further review round.
- As planned, the position error would silently not follow the quantization, and the error lookup reads the cluster size,
  which the chip does not send.
- The two honesty checks would flag correct errors as wrong, for a shape reason alone.
- The first material check cannot pass on nano inputs, so it would stop the study at its first step.

I pre-declare these three as material if left undone. Every MEDIUM can ship as a documented deviation if the physicist
prefers. LOWs are one line each.

## Answers to the nine questions

**1. Frame mapping (section 2): correct.**
- Positions and pitches:
  - SmartPixels x (50 µm pitch) = CMS local y: pitchY 100 µm in the D121 file; global z on the barrel, −r̂ on the discs.
  - SmartPixels y (12.5 µm pitch) = CMS local x: pitchX 25 µm; r-φ.
- Angles: α = CMS cot β and β = CMS cot α. This is a pure swap with no sign flip, whereas position residuals swap *and
  negate* (`PixelAVAngleResponseSpec.md:61-77`).
- What each output drives:
  - y drives d0 and φ0. x drives z0 and tan λ; on the discs it acts through r, multiplied by |cot θ| (LOW).
  - β drives the hit choice in r-φ, α the hit choice in z.
- Signs that matter:
  - Every barrel module has ey = −ẑ (all 864 modules in the D121 file). So the local B_y is −3.81 T everywhere, and the
    network's signed (Lorentz-dependent) response transfers to the local frame without mirroring.
  - The barrel facing alternates (ex = ±φ̂ with ez = ∓r̂, 50/50 on every layer and z side). That flips the sign of local
    cot α for a given global direction. On the discs, local cot β = −s_x·dr/dz flips with the facing too.
  - So the link key must contain the facing. `quant_bits.py:137`'s link does (ring × 4 + z side × 2 + zOutward); keep
    that definition.
- For the position grid the sign does not matter where cells tile exactly (IL1). Elsewhere it moves a 0.25-mm sliver
  (LOW).

**2. Section 4a.**
- The argument is right. The only position truth is the production helix (no SimHit in the nano). Below ~15 GeV, d0 is
  dominated by scattering:
  - the IL1 module (x/X0 0.0185, `arms.py:49`) contributes θ0·r_IL1 ≈ 47 µm·GeV/pT;
  - the beam pipe (0.00228, `arms.py:46`) contributes about 11 µm·GeV/pT;
  - the hit resolution contributes about 3-4 µm.
- So hits on the helix would come out far too good. Today's positions are a sound substitute wherever the step dominates
  (≤ 7 bits y, ≤ 5 bits x sub-area).
- The σ_eff master curve is exact only in variance and only for a fixed set of hits (a linear fit sees second moments).
  It is not exact in 68 % / 95 % widths (HIGH finding 2), and not where the hit choice changes. As specified it also mixes
  scattering-inclusive and scattering-free resolutions (MEDIUM finding 4).
- No per-cluster construction can remove today's sensor error while keeping the particle's actual scattering: the two are
  not separable cluster by cluster. Better than a single extrapolation:
  - a direct network-float point where scattering is negligible (barrel, pT ≥ 50 GeV);
  - a model-based scaling on fixed-hit refits.

  Quote the float-network position value as a bracket of those two and the stand-in (finding 4).

**3. Section 4b.**
- The construction is fine: true local cot plus a joint α/β residual per true-angle cell. Scattering, about 1 mrad, is
  negligible against the residual, e.g. 4.3° ≈ 75 mrad in β.
- Three things are not fine:
  - Under/overflow → "unusable" biases v3's hit choice toward flagged clusters, which are mostly wrong (finding 6).
  - The new table must reach both the barrel and the disc code paths; the disc path otherwise overwrites it (finding 5).
  - The table should be keyed at the predicted cot, not the reported one (finding 5).
- Class C left untouched is right. Judging it with the network's narrower σ is a bounded stand-in effect: report it by
  class (finding 5).
- Where the code changes: `arms.measurements` (`arms.py:394-438`), `_disc_measurements` (`arms.py:452-477`) and the
  window's m² (`ot_projection.py:733-738`). `angle_import` and `disc_angles` need no change if they are bypassed.

**4. Section 4c.**
- Adding the quantization variance to the window is right as the primary. Add only Δ²/12, in the window m² and in
  `measurements()` (finding 1).
- What else assumes small or Gaussian cluster errors:
  - the absolute, size-keyed R lookup (finding 1);
  - the skip price, today's 99 % point of a non-χ² correct-hit χ² (finding 9);
  - the +1 fill and the arm-keyed price for missing dimensions (finding 6);
  - exact ties between clusters in one cell (LOW).
- The forward gate and leave-one-out are off in v3 (`arms.py:959-960`; `RefitV3Design.md:62-63`), so they need nothing.
- "published" vs "rtables": v3 uses "rtables" (`arms.py:151`). A hook placed after the lookup serves both.
- Keeping the seed model and the material is right: they describe the OT state and the material, not the IT measurement
  precision.
- Keeping the skip prices is acceptable for a sensitivity study, with one diagnostic and one bound (finding 9).

**5. Bending-angle-only.**
- Yes: SmartPixels β-only = CMS cot α only = the code's angle "alpha".
- It runs by configuration with no code change: `v3(cfg, use=use_set(("rank","update"), ("alpha",)))` gives the dims key
  "xya", whose skip price exists.
- Pitfalls are the naming, how "not sent" is implemented, and the heads' α features (finding 10).

**6. Arms.**
- Missing:
  - the global twin of every 16-bit allocation (a standing constraint; finding 11);
  - a control that isolates the new angle-table recipe (finding 14);
  - a direct network-float point (finding 4);
  - y-heavy allocations (LOW).
- Wasted: position steps below today's base resolution (LOW).
- Whole sensor:
  - The D121 modules are 16.8 × 21.6 mm (IL1), 16.8 × 43.45 mm (IL2, inner disc rings) and 33.85 × 43.45 mm (IL3, IL4,
    outer disc rings).
  - A 9.6-mm "whole sensor" therefore means a mosaic of virtual SmartPixels chips over each module, with the chip
    identity free. That is consistent with the step equivalence, so it is a reasonable labelling.
  - The alternative's "about 3 more bits" holds on IL1 only (LOW).
- What the scan cannot answer:
  - losses if a sub-area sends one cluster per crossing (finding 13; at IL1, 52 % of clusters share their 2.4-mm cell);
  - the real angle quality;
  - correlated position and angle residuals;
  - clusters that straddle a cell edge.

**7. Section 6 metrics.**
- Population and origin: reuse `fom.track_truth`.
- d0 sign: add a pre-check on heavy-flavour daughters (LOW).
- "Correct" must mean the particle's crossing cluster, not any cluster it owns (finding 7).
- The "same clusters" split should become a forced-refit decomposition (finding 8).
- The OT-only d0 line is meaningless for prompt (4-parameter) tracks (LOW).
- The |d0| AUC moves little; add a tail fraction (LOW).
- Split the top pT bin (LOW).

**8. Section 7 (heads).**
- Running the replay on the extended collection is feasible but costs more than planned: the table names are hard-coded,
  and the seed model was fitted on prompt particles only.
- The three "missing" inputs are simple functions of replay output. They are also the main carriers of position precision
  into the heads, so compute them instead of retraining without them (finding 12).
- With that, plus multi-trial retraining, the comparison answers the question. It gives both what today's heads do on
  coarser clusters and what retrained heads can recover.

**9. Section 8.**
- Check 1 must be redefined (finding 3), and the honesty checks moved to RMS (finding 2).
- Add planted defects: the code-frame α/β swap for the bending-only arm, a flipped facing bit in the link key, and a
  negated network residual.
- Add "reads nothing the chip does not send": cluster size, published σ and class set to NaN in the consumer must leave
  the output bit-identical.
- Pre-declare each planted defect's expected size (findings 1, 10, LOW).

## Findings

### HIGH

**1. Position errors: the quantization variance would be a no-op, and v3's lookup reads the cluster size, which the chip
does not send.**

Evidence:
- v3 inherits `pos_err="rtables"` (`arms.py:151`, `:165-168`). In `measurements()` the position σ are replaced by the R
  lookup, `sig[:, :2] = Rt[:, :2]` (`arms.py:404-409`).
- The R tables hold absolute widths in cm. They are indexed by the cluster's `sizeX` / `sizeY` and |predicted cot|
  (`refit_calibration_fit.py:245-248`, `:285-291`).
- So an emulation step that writes the quantized error into the cluster's `sigX` / `sigY` (PLAN.md:68-69, "supplies the
  matching errors") changes nothing in the ranking, the two-layer χ² or the update. The planted defect "errors not
  following the quantization" becomes the default behaviour.
- R² = R_table² + step²/12 (PLAN.md:92) inherits the size key. That breaks the standing constraint: each output is encoded
  alone, with no cluster size.
- The window m² reads the cluster positions directly. It uses the prediction covariance only (`ot_projection.py:731-738`)
  and is not reached through `measurements()`.

Requested change:
- (a) One hook in `arms.measurements()` after the lookup, adding Δx²/12 and Δy²/12 to σx² and σy². This reaches the
  ranking (`arms.py:715`), the two-layer χ² (`:628-633`, `:916`) and the update (`:612`) together.
  - The same Δ²/12 goes on the diagonal of `Suv` at `ot_projection.py:733` for the primary window.
  - Only Δ²/12, never R_table, so that every float arm keeps v3's window bit for bit (check 2).
- (b) For every arm except "implemented now", a size-blind R: the R table marginalised over cluster size within each
  |predicted cot| bin (count-weighted over its fit population), plus Δ²/12. Run "implemented now" once with the size-blind
  R as well, to show what the size information is worth today.
- (c) A guard check: in SmartPixels arms, set `sizeX`, `sizeY`, `sigAlpha`, `sigBeta` and `tpEmuClass` to NaN in the
  consumer's cluster columns after the emulation step. The output must be bit-identical, which proves the consumer reads
  nothing the chip does not send.

**2. The honesty and master-curve checks use 68 % widths, which a uniform error moves by shape alone.**

Evidence:
- A uniform error on ±Δ/2 has RMS 0.289Δ, 68 % half-width 0.34Δ (as in `../spix-output-bits/README.md:55-56`) and 95 %
  half-width 0.475Δ. Those are 1.18 and 1.65 times its RMS, against 1.00 and 1.96 for a Gaussian.
- Where Δ/√12 exceeds the prediction width (IL1, and IL2 after the outer updates, at 4-5 sub-area bits), a correct-hit
  position pull has a 68 % width of about 1.10-1.18 even with a correct error model. The 1 ± 0.15 flag (PLAN.md:119-120,
  :221) would fire on honest errors.
- For d0 at coarse steps the IL1 and IL2 positions dominate, so the residual is trapezoid-like. At equal variance its 68 %
  width is up to about 10 % above the Gaussian arm's and its 95 % width about 15 % below.
  - The "Gaussian noise vs quantization at equal σ_eff" check (PLAN.md:88-89, :220) would then reject σ_eff for a shape
    reason.
  - Free-running arms also differ in hit choice: bounded errors against tails, and identical positions for clusters that
    share a cell.

Requested change:
- (a) Judge honesty by the RMS of the pulls within ±5, which does not clip a bounded error. Report the 68 % width beside
  it, with its expectation for uniform ⊗ Gaussian at each hit's own S and Δ.
- (b) Read the σ_eff check in the RMS of the d0 and z0 residuals on forced refits (same clusters; finding 8). Report the
  68 % and 95 % differences as the expected shape effect, pre-declared from a toy with the replay's gains.
- (c) State in the write-up that quantized arms have shorter d0 tails than Gaussian ones at the same RMS.

**3. The first check (PLAN.md:216) cannot pass on nano inputs.**

Evidence:
- The replay closes to 1e-6 σ only against the CMSSW double dump. With the nano's float32 rInv and φ0 alone the states
  differ by up to ~5e-4 σ (`closure_v3.py:21-24`).
- The stored refit state is float at best. z0 ≈ 5 cm in float32 is ≈ 3e-6 cm, about 1e-3 of a 20 µm σ.
- "Any crossing chooses another cluster" is stricter than the tool's own rule. There, a first disagreement fails only with
  a margin above the frozen eps, and near-ties are capped at 0.1 % of crossings (`closure_v3.py:8-14`).
- As written, the study stops at its first check for an arithmetic reason.

Requested change: use `closure_v3.py --inputs nano`'s criteria for check 1.
- Selection: the near-tie rule with its frozen eps and the 0.1 % cap.
- States on tracks with identical choices: below the float32-input floor, pre-declared from file 4 (of order 1e-3 σ).
- Keep 1e-6 σ only for a run against a double dump, if one exists for canon_v5.

### MEDIUM

**4. The near-full-resolution reading mixes definitions. Add a direct point and a model-based point.**

Evidence:
- σ_base = 3.8 / 15.6 µm (PLAN.md:80) is the rec hit minus the production helix, beam-pipe scattering included.
- The sensor alone is 3.1 / 12.3 µm (`../phase2-il1-resolution/README.md:48-50`). The network's 2.0 / 7.6 µm is measured
  against its own truth, with no scattering.
- Mixing them overstates the distance to extrapolate: a variance gap of 10.4 µm² instead of 5.6 µm² in y.
- σ_base is also not one number:
  - At IL1 the r-φ sensor term runs from 1.65 µm (|cot α| 0.12-0.20, two-pixel sharing) to 6.7 µm at normal incidence
    (README:36, :44). So for some clusters today's rec hit is *better* than the network.
  - IL2-IL4 and the discs have their own values.
- A single IL1 σ_eff does not fix the pattern of per-hit variances the fit sees.

Requested change:
- (a) Define σ_eff per arm and per layer as the measured RMS (within ±5 × the 68 % width) of (emulated position − helix).
  Measure it on barrel clusters with p ≥ 40 GeV, where the helix residual is sensor-dominated, instead of computing it from
  the formula.
- (b) A direct network-float point: truth helix + drawn network position residual on barrel-only tracks, read only at
  pT ≥ 50 GeV, where the scattering term is ≤ 1 µm. Statistics permitting.
  - Map the residual as dx_CMS = −dy_SP, dy_CMS = −dx_SP (`PixelAVAngleResponseSpec.md:67-70`).
- (c) A model-based estimate at every pT: on forced refits, scale the observed width by σ_KF(d0; R_net) / σ_KF(d0;
  R_today) from the replay's own covariance. That keeps the actual path, and Q supplies the scattering.
- Quote the float-network position value as the bracket of (b)/(c) and the stand-in.

**5. Angle errors: the disc path overwrites them, the key should be the predicted cot, and class C needs reporting.**

Evidence:
- v3's barrel angle errors are a centre and a width in units of the cluster's published σ (`sigAlpha` / `sigBeta`), taken
  at the predicted incidence (`angle_import.py:8-13`, `:97-118`; `arms.py:418-428`).
- On the discs, `_disc_measurements` runs after the barrel block whenever `disc_model` is on, as in v3. It overwrites the
  disc clusters' angle and σ (`arms.py:433-434`, `:463-477`):
  - with "table", the old disc entries times the published σ;
  - otherwise, the published σ.
- So a new table wired only into the barrel block is silently replaced on the discs, by a per-cluster σ the chip does not
  send.

Requested change:
- (a) Wire the new table in one of two ways, then run the planted "errors not following" defect separately on the barrel
  and on the discs.
  - One new error mode that sets (cot − mean, σ) for the barrel and the discs in one place and bypasses both old paths.
  - The minimal route: the emulation step writes the new σ into `sigAlpha` / `sigBeta` and the mean-corrected cot into
    `localCotAlpha` / `localCotBeta`, and the arm runs with `ang_err="published"`. The barrel then takes these σ
    (`arms.py:398-403`), and the disc else-branch keeps them at k = 1.
- (b) Fit σ and mean against the *true* cot (class T) and look them up at the *predicted* cot, as v3 does. Keying on a
  cluster's own reported angle gives a wrong cluster with an extreme reported angle its own, usually wider, σ, which
  shrinks its pull.
  - If the reported key stays (it allows the minimal route), show that σ varies by less than about 20 % across reported-cot
    bins within a link.
- (c) Class C:
  - The class-T table applied class-blind is right: the refit never reads the class (`RefitV3Design.md:17-19`). But it
    judges the CNN stand-in's angles with the network's narrower σ, so the network arms reject class-C candidates harder
    than today.
  - Report per arm the class-C share of in-window candidates and of accepted hits.
  - Split the change in wrong hits from "implemented now" to "network, float" by class. A gain carried by class C is a
    stand-in effect.

**6. Under/overflow as "unusable" favours flagged clusters, which are mostly wrong, in v3's scoring.**

Evidence:
- A flagged angle drops out of the candidate's χ². The two-layer score uses that χ² (`gate_stat` over the usable
  dimensions, `arms.py:628-633` via `:916-917`) against a skip price keyed on the *arm's* dimensions, not the candidate's
  (`arms.py:930-931`; `RefitV3Design.md:55-56`).
- In-window ranking adds +1 per unusable dimension (`arms.py:501`; `NEUTRAL = 1.0`, `ot_refit_projection.py:100`). That is
  neutral for a correct cluster but erases the large angle χ² a wrong cluster would carry.
- Flagged clusters are rarely the correct one:
  - 0.5 % of target clusters by construction;
  - 1.3-3.1 % of matched clusters at any pT (`../spix-output-bits/README.md:63`);
  - probably more among wrong in-window candidates, which are softer.
- Today's |cot| ≤ 12 cap reaches only 0.1-0.3 % of clusters.

Requested change:
- (a) On file 4 at the 16-bit point, report the flagged fraction of in-window correct and wrong candidates.
- (b) Run choice 6 as two arms, both consumer-side:
  - "unusable, with the skip price keyed on the candidate's usable dimensions" (the xy / xya / xyb cut tables exist,
    `cuts.py:155`);
  - "clamped: the code decoded at the range edge, with σ = one step".
- Give the physicist the result together with choice 6.

**7. "Correct cluster" also counts the particle's other clusters on the module.**

Evidence:
- Own and wrong are decided by the cluster's dominant particle against the track's (`scanb.py:309`; `fom.py:83-90`).
- So the particle's second clusters on the same module count as correct: delta rays and fragments, 3.3-5.5 % of own
  clusters at IL1-IL4 on canon_v3, median about 1 mm from the crossing.
- Their emulated class-T angle is the particle's true angle plus a residual, so no angle can reject them. A real network
  would not give a delta-ray deposit its parent's direction.
- Windows of 4·√(S + Δ²/12) are about 0.2 mm wide at 4 sub-area bits and about 0.7 mm at 4 whole-sensor bits. There these
  clusters become competitive, and the attachment metric would count them correct while d0 suffers.

Requested change:
- Define "correct" as the particle's crossing cluster: one per (particle, module), nearest its helix crossing in pitch
  units. `refit_calibration_fit.primary_mask` (`:227-242`) already does this.
- Report per arm how often the particle's other clusters are accepted.
- Add the truth-assigned fragment angle to section 11 as an emulator limitation.

**8. Split precision from hit choice with forced refits, not by outcome.**

Evidence: the split "same accepted clusters as implemented now vs the rest" (PLAN.md:173-174) is selected on each arm's
outcome. The subset changes from arm to arm and favours isolated, easy tracks, so the precision curve is not on a fixed
population.

Requested change:
- Per arm, also refit implemented-now's accepted clusters with the arm's measurements and errors (`arms.refit_forced`,
  `arms.py:980-1015`), then apply the inner material for the covariance; the parameters do not depend on it.
- That gives the precision effect on all tracks; the hit-choice effect is free − forced.
- Keep the plan's split as a secondary view. Read the σ_eff and Gaussian-noise checks on the forced refits.

**9. Skip price: report what it does per arm, plus one bound.**

Evidence:
- P is today's 99 % point of the correct-hit χ², which is far from χ²-shaped (`group-followups-2026-10-28.md:205`).
- With bounded quantization errors the correct-hit χ² loses its tail. At coarse steps P then becomes loose against correct
  hits and admits wrong hits more easily than a re-derived P would; this is pessimistic for the coarse arms.
- Gaussian-noise arms keep their tails. Pull widths do not show any of this.

Requested change:
- Per arm, report:
  - the correct-hit skip loss: crossing clusters whose χ² exceeds P;
  - P's percentile in that arm's correct-hit χ².
- One control at the 16-bit point, with P re-derived on files 1-2 by the existing cut fit. It is a bound on what not
  recalibrating costs, not a tuning.
- Keeping the seed model and the material scale is right. `RefitV3Calibration.md:13-14` asks for a refit "when the
  positions change", but both describe the OT state and the material, not the IT measurement precision.

**10. Bending-angle-only arms: code-frame naming and "not sent".**

Evidence:
- SmartPixels β is CMS local cot α, which is the code's angle "alpha" (`arms.py:42`; the scan's "alpha" arm,
  `scanb.py:230`).
- `v3(cfg, use=use_set(("rank","update"), ("alpha",)))` gives `dims_key("rank") == "xya"` (`arms.py:135-137`), so the skip
  price comes from `gate|xya` (`arms.py:930`; `cuts.py:155`). It runs by configuration.

Pitfalls:
- (i) The code's "beta" arm is the SmartPixels α-only arm.
- (ii) "Not sent" must go through `use`, not through zeroed has-flags under an xyab arm. Otherwise a 2- or 3-dimensional
  χ² meets the xyab price, by the mechanism of finding 6. This applies to α in 6/6/0/4, the "not sent" scan points,
  F/F/0/0 and 8/8/0/0.
- (iii) The heads' angle features are CMS-α only. They test has-α, not applied-α (`group-followups-2026-10-28.md:189-193`),
  so an arm without SmartPixels β would feed −999 pulls in as 999.

Requested change:
- Name every arm in both frames in the registry.
- Planted defect: the bending-only arm built with the code's "beta" must lose the r-φ hit-choice gain. Its innermost-barrel
  wrong-hit share should move to the no-angle arm's.

**11. A global-range twin for every bit plan (standing constraint).**

Evidence:
- `RefitStudyProgram.md:350-352` says every allocation is evaluated against one global range.
- PLAN.md:46-47 says "each fixed point", but section 5 (:153-154) limits it to two points.
- The seven 16-bit allocations with angles have no global twin.

Requested change:
- Add the global-range twin of each 16-bit allocation with angles (7 arms × 3 scenarios × 5 files, about 45 min) and of the
  bending-only β scan.
- Make sections 2 and 5 say the same.

**12. Heads: compute the three inputs, train several times, and budget the extended collection.**

Evidence:
- All three inputs come from replay output:
  - `aOT` and `COT` are taken after the weak d0 prior (`L1SmartPixelsTrackProducer.cc:1764-1799`);
  - `chi2ITAtRefit` = Σ over accepted hits of ((x − x̂)/σx)² + ((y − ŷ)/σy)², at the final helix on the same module;
  - `shiftChi2` = daᵀ(C_OT − C_refit)⁻¹da;
  - `logDetRatio` = ln det C_OT − ln det C_refit.

  The last three formulas are at `:2586-2645`.
- For 4-parameter tracks `logDetRatio` is dominated by ln(0.25 cm² / σ²(d0)). It is the most direct carrier of position
  precision into the heads, so leaving it out removes the channel the study wants to measure.

Requested change:
- (a) Compute the three inputs in the converter and validate them on "implemented now" against canon_v5's stored values.
  Then score the deployed heads directly, and keep the reduced-input retraining only as the fallback.
- (b) Retrain per arm under the tagger training policy: several trials, discard failed ones, use the best or a best-3
  ensemble. Quote the trial spread beside each arm difference.
- (c) The extended collection costs more than planned.
  - The replay hard-codes the prompt tables (`common.py:37-38`; `ot_projection.py:518`, `:612`).
  - The extended family needs L1TExtTrack, L1TSmartPixelsExtTrack and L1TSmartPixelsExtRefitHit (`trackmva.py:132-140`).
  - It also needs the extended producer's configuration: 5 parameters, so no d0 floor (`engine.py:245-252`).
  - The smooth seed model was fitted on prompt particles only.
  - So 1½ days looks short. The prompt fallback is acceptable.

**13. One cluster per sub-area? State the assumption and measure what it would cost.**

Evidence:
- The study transmits every cluster, while the constraint gives each sub-area "its own ROI + network"
  (`../spix-output-bits/README.md:9-10`).
- I counted clusters per 2.4-mm cell in the local PU200 nano `cmssw/work/spix_v7_pu200.root` (25 events, barrel only,
  cells anchored at the module edge). The share of clusters that share their cell with another cluster in the same
  crossing is:

  | layer | all clusters | pT ≥ 2 GeV particles |
  |---|---|---|
  | IL1 | 52 % | 53 % |
  | IL2 | 26 % | 27 % |
  | IL3 | 16 % | 16 % |
  | IL4 | 11 % | 11 % |

- If a sub-area sends one cluster per crossing, that is a first-order loss the scan cannot see.

Requested change:
- State the all-clusters-sent assumption in section 11.
- Report per scenario the shared-cell fraction of the correct innermost clusters.
- Ask the physicist (question 2 below). Modelling the loss is out of scope unless the answer is "one".

**14. Missing control: the new angle-table recipe on today's angles.**

Evidence: "network, float" against "implemented now" changes two things at once:
- the residual model: the network, against the emulator's bias + 1.5 × residual;
- the error model: the new per-link table, against v3's tables at the predicted incidence.

Requested change: add one arm, "implemented now, new table", with the new recipe fitted on today's emulated angles (files
1-2) and run on the scan files. Then the angle-precision gain is not confounded with the table method.

### LOW

- Partial cells occur on IL2-IL4 and on the discs too: 43.45 mm along local y; 33.85 mm along local x on IL3, IL4 and the
  outer disc rings. Anchoring per chip (21.6 / 16.8 mm, exactly 9 × 7 cells) is closer to a real sensor.
- Choice 10.1's alternative ("about 3 more bits") holds on IL1 only; IL2-IL4 and the discs need about 4 more bits along z
  or r (18 cells).
- On the discs the radial x step enters z0 multiplied by |cot θ| (3.6 at |η| 2, 5.5 at 2.4); expect x bits to matter more
  there.
- Position steps below today's base (y 4.7 / 2.3 / 1.2 µm, x 9.4 / 4.7 / 2.3 µm) move σ_eff by less than 5 %; keep one
  each for the plateau.
- Add y-heavy 16-bit allocations (y needs about 3 more bits than x for +10 %), e.g. 4/6/3/3, 4/7/2/3, 5/7/2/2.
- Draw residuals with `quant_bits.draw` (a member of the true-angle cell chosen by the cluster hash), not the literal
  nearest network cluster; report the exact-cell fraction per link.
- Key the hash on (run, lumi, event, detId, local position bits) rather than the cluster index, so draws do not depend on a
  scenario's cluster order.
- In the parquet, `residual*` = pred − true (checked on 200k entries); compute pred − true from the columns, as
  `quant_bits.py:92-95` does.
- The parquet is on the SD card (/Volumes/NJM256GBSD), not WDMac; both must be mounted for the range and table fit.
- Reuse `fom.track_truth` (`fom.py:36-52`). Add a d0 sign pre-check: on heavy-flavour daughters with |d0_TP| > 200 µm, the
  refit and truth d0 must correlate above 0.9.
- Split the pT > 10 GeV bin at 50 GeV, where the direct network-float point lives.
- Prompt OT tracks have d0 ≡ 0 (`engine.py:245-252`), so their "d0 resolution" is |d0_TP|. Draw the OT-only line for z0
  only, or take d0 from the extended collection.
- Next to the |d0| AUC, add the prompt fraction with |d0 − d0_TP| > 100 µm (`scanb.py:376`) and an |d0|/σ(d0) AUC.
- Pin the v3 payload set that canon_v5 was produced with, and load exactly that set (`common.CUTS` points at
  `wpc_cuts_v6`, scanb at the C1b cut file).
- Say that only Δ²/12 is added. v3's prediction-only window already loses 2-4.5 % of correct clusters, a loss common to all
  arms.
- Report exact ranking ties (one cell and the same angle codes), which are broken by candidate order (`arms.py:739-750`).
- Pre-declare each planted defect's expected size. Add a flipped facing bit (flagged fraction per link must stay near
  0.5 %) and a negated network residual (the per-link mean must flip).
- Clusters that straddle a 2.4-mm cell edge (up to about 0.5 mm long along x at high |η|) are not modelled; add one line to
  section 11.
- The heads' test split includes files 1-2, which fix the ranges and table: in-sample and minor, so state it.
- Section 6: give d0 and z0 in µm, and the angle-table σ in cot per link.

## Questions for the physicist

1. **Under/overflow angle code.**
   - (a) Angle unusable, with the skip price keyed on the cluster's usable angles.
   - (b) Decoded at the range edge with σ = one step.
2. **Clusters sent per sub-area per crossing.**
   - (a) Every cluster.
   - (b) One cluster.
3. **Sub-areas of one sensor.**
   - (a) 4 × 4 (9.6 mm per axis).
   - (b) 2 × 8.
   - (c) 1 × 16.

## Could not verify

- Nothing on canon_v5, because WDMac is not mounted. That covers:
  - the class-C shares (29 %, 0.9 %, none correct);
  - the 25 s per arm and the 2 % SimHit share;
  - whether canon_v5 carries the extended v3 refit and the stub tables for its seed groups;
  - whether a double dump exists;
  - which v3 payload canon_v5 used.
- The sub-area arrangement of the SmartPixels chip.
- The occupancy figures come from 25 older barrel-only PU200 events, not from canon_v5.
- The scattering numbers are Highland estimates with the replay's own x/X0. I did not run the replay.
