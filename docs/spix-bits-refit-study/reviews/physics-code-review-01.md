# Physics code review, round 1: the spixbits implementation

Reviewer: physics (CMSSW / L1T), 2026-11-11. Review only: nothing in the worktree or the outputs was modified.

What was read:
- `git diff main...spixbits` (base 47d265a; branch head 42c0525 plus uncommitted changes in the worktree);
- the frozen scan copy `sp_jobs/20261111T130719Z-spixbits-scan-12961/copy` (780e4c6). Its scan code is identical to the
  branch except the planted-defect and invalidate code;
- PLAN.md revision 1, RESUME.md, SCHEMA.md, `checks/*.json`, `cache/link_tables.json`, `cache/network_residuals.npz`,
  and the v3 payload R tables.

What was run, all light:
- one 10-event read of the cluster detIds (file 4, AAAA);
- table and npz inspections;
- network-residual asymmetry statistics.

## Verdict: APPROVE-WITH-CHANGES

The emulation is faithful to the plan on almost every point I checked:
- the frame mapping;
- the per-cluster grid phase;
- pred − true residuals with the RATIO factors;
- class C untouched;
- the link key;
- step²/12 added after the lookup and in the window only;
- one angle-error mode for barrel and discs at the predicted cot;
- the one-sided cost reaching ranking, two-layer choice and skip comparison but not the update;
- "not sent" through the engine's angle use;
- the cap;
- the forced refit;
- the crossing-cluster truth.

**One HIGH defect invalidates every SmartPixels arm**: the size-blind position error. I sent it to the coordinator
immediately. A correct fix is already in the worktree, uncommitted, but the running scan uses the frozen copy with the
bug.

**Rerun these arms:**
- all units holding any arm except `implemented_now` and `implemented_now_newtable`, which is effectively every unit;
- make the MEDIUM fixes below before the restart, because they cost nothing extra then.

I agree with the diagnoses of both checks that are material by the letter. My proposed forms are under question 8.

## HIGH

**1. The size-blind R was a variance average dominated by 1-2 % of clusters. The r-phi position error was about 4×
too large in every SmartPixels arm.**

Evidence (frozen copy 780e4c6 and branch HEAD, `eval_refitq/replay/arms.py`, `sizeblind_R`):
- The function takes sqrt(Σ n·W² / Σ n) over the size cells.
- In v3's u table the size ≥ 5 cells are 82-100 µm wide, with n = 44 / 22 / 50 / 53 / 11.
- The resulting u (localX, SmartPixels y) widths are 14.4 / 11.4 / 11.7 / 11.9 / 17.3 µm per |cot| bin.
- The dominant size cells are 2.0-7.6 µm. In the 0.1-0.2 bin: size 1 = 2.9 µm, size 2 = 2.0 µm, and the average without
  size ≥ 5 is 3.0 µm.
- v is not affected: it is dominated by single-pixel clusters on the 100 µm pitch.

Consequences:
- The IL1-IL4 and disc r-phi measurements are de-weighted about 15-20× in the ranking, the two-layer choice and the update,
  in the free runs and in the forced refits.
- The window is unaffected (it uses only prediction + step²/12).
- At 4-bit sub-area positions the error adds about 12 µm in quadrature to 43 µm (+4 %); at 6 bits σ grows by about 1.45×;
  float arms are dominated by it.
- The planted-defect results and the d0-sign numbers were made with it too.

Fix:
- The worktree's uncommitted fix is correct: `fit_sizeblind.py` / `sizeblind_R_v3.json` / `tools.sizeblind`.
  - It uses 1.4826 × MAD of the size-pooled truth residual, the cells' own definition, on the R tables' fit population.
  - It asserts that the sample reproduces every v3 cell exactly.
  - Result: u = 6.9 / 3.3 / 2.3 / 3.3 / 4.2 µm and v = 27.4 / 14.8 / 12.2 / 11.6 / 13.2 / 15.3 µm, consistent with the
    dominant cells.
- Steps:
  - commit the fix;
  - re-run the blanking and identity checks and the unit tests;
  - stop the scan, invalidate every unit with a sizeblind arm, and restart from the new commit.

My round-1 request said "count-weighted" without saying robust; the ambiguity was mine.

Invalidates: every arm with `pos_err: sizeblind`, i.e. all arms except `implemented_now` and `implemented_now_newtable`
(including `implemented_now_sizeblind`). It also invalidates `checks/planted_defects.json` and `checks/d0_sign_AAAA_f04.json`
for the arms other than those two.

## MEDIUM

**2. The one-sided flag cost uses a σ that includes the value codes' quantization variance.**

Evidence:
- `flag_cost` takes σ from `LinkLookup.lookup`, i.e. sqrt(width² + qvar) (`emulate.py`, `LinkLookup.lookup`).
- An underflow / overflow code locates the true angle relative to an exact edge; the value-code step does not blur that
  edge. The right σ is the table width (network residual), without qvar.
- Measured on `link_tables.json`, σ_with/σ_without over the pools (median, 10th-90th percentile):

  | bits | α (SmartPixels) | β (SmartPixels) |
  |---|---|---|
  | 2 | 1.45 (1.25-5.3) | 2.19 (1.9-2.9) |
  | 3 | 1.05 (1.03-1.84) | 1.16 (1.12-1.32) |
  | 4 | 1.01 (1.01-1.2) | 1.03 (1.02-1.07) |

- So at 2 bits the cost is cut by about 2-5× (and up to about 28× for α in some pools). Flagged clusters are 5-26 % of
  all clusters on IL1-IL4, and are mostly wrong ones. Two- and three-bit arms therefore under-reject flagged wrong
  clusters.

Fix: use the table width alone in `flag_cost`. Either pass `qvar_on=False` to a second lookup, or have `lookup` return the
width as well.

Invalidates:
- every arm with a sent angle at 2 or 3 bits:
  - down_alpha_2b, down_alpha_3b, down_beta_2b, down_beta_3b;
  - up_alpha_2b, up_alpha_3b, up_beta_2b, up_beta_3b;
  - bending_beta_2b, bending_beta_3b and their _globalrange twins;
  - alloc_5533, alloc_6622, alloc_5623, alloc_4633, alloc_4723, alloc_5722, alloc_6703, alloc_7702 and their _globalrange
    twins.
- 4-bit arms only to a minor degree (document it). All of these rerun anyway after finding 1.

**3. The covariance-forecast scale uses the scattering-inclusive base.**

Evidence:
- `registry.py`, the forecast arms: `pos_err_scale_y = 2.0/3.8`, `pos_err_scale_x = 7.6/15.6`.
- 3.8 / 15.6 µm include beam-pipe scattering (PLAN 4a itself quotes the sensor-only 3.1 / 12.3 µm).
- The scaled table is the size-blind R built at pT ≥ 5 GeV, which carries little scattering. The forecast's network error
  in r-phi therefore comes out about 15-20 % below the network's 2.0 µm.

Fix: scale = σ_net / (the population width of the table being scaled) for the same IL1 mix. That is about 2.0/3.1 and
7.6/12.3 with the corrected size-blind table; better, compute it from `sizeblind_R_v3.json` and the IL1 angle mix.

Invalidates: `forecast_network_float`, `forecast_bending_float` (the "model" band of 4a).

**4. Two planted defects do not pass as declared.**

The bending-angle defect:
- `checks/planted_defects.json`, bending_with_code_beta: the IL1 wrong-hit shares are 0.0590 for the correct bending-only
  arm, 0.0587 for the no-angle arm and 0.0526 for the defect.
- "Detected" rests on 0.0061 < 0.0064, a tie: the correct arm cannot be told from the no-angle arm on this statistic, so
  the test has no power.
- Fix: test the configuration directly, from stored outputs. In the correct bending-only arm, `chi2_sum[:, 3]` (code beta)
  must be 0 on every track and `chi2_sum[:, 2]` > 0 on most refit tracks; in the defect, the reverse.

The errors-not-following defect:
- It was not detected by its rule. The localX pull ratio was 1.32, against the declared 1.5. It was run with the inflated
  R of finding 1.
- Fix: rerun after finding 1.

Invalidates: no arm (the configurations are right by code reading, `run_scan.build_arm`). The planted-defect record must
be redone before results are read.

**5. Quantities PLAN section 6 needs are not in the units.**

Since every unit reruns, add them now. Missing:
- the class-C share of in-window candidates per slot ("class-C share of candidates", PLAN 6). Only the count of candidates
  is stored;
- per slot, whether the crossing cluster was inside the window, and its two-layer χ² (`rec["rankchi2"]` exists but is not
  stored), with the committed scores (`kscores`). The SCHEMA proxy "crossing cluster exists, skip chosen" counts window
  losses and ranking losses as skip-price losses, so the skip-price bound of 4c cannot be read from it;
- the full forced covariance (15 elements), which 7b's additivity test needs. Only the diagonal is stored.

Invalidates: no arm; it is a schema gap.

## LOW

- Pooling: for β only the even part of the bias can be lost (the odd part is kept), and β has a large even bias.
  - Measured on the network: β residual median about −0.025 cot at both signs (a third of its 0.05-0.09 width); width
    asymmetric up to 1.9×.
  - Two links pooled with s_B = −1 (IL2_ring8_z+_facing0, IL3_ring3_z−_facing0) therefore get a β mean wrong by about
    0.05 cot (about 0.7 σ).
  - Pool the tables in the local frame (no sign flips: the drawn residual depends only on the signed local true cot) and
    keep the signs for the ranges only.
- Correction to my round 1: the barrel facing flips local cot β (SmartPixels α), not cot α (IL2 ring 1 z−: A median −2.84
  at facing 0, +2.63 at facing 1, β unchanged). The data-driven signs follow this, except the two links above.
- The facing_flipped defect is caught (median flagged share 15.2 % against 0.87 %), but the declared correct range
  0.3-0.8 % is per angle while the statistic counts either angle, about 1 %. Re-declare it as 0.5-1.3 %.
- The one-sided cost is a lower bound on the angle χ². It is about 1 unit more lenient than the neutral +1 for a correct
  flagged cluster and still large for wrong clusters with the prediction inside the range. Physically sensible; keep.
- The 0.25-mm last strip of the 43.45 / 33.85 mm modules is its own sub-area with its own cap of three. Negligible.
- The per-cluster grid phase removes exact position ties between clusters closer than one step (a fixed chip grid would
  give equal codes). The information is about equal; accepted.
- The forced refit using unsent clusters is acceptable for the precision / hit-choice split.
  - In capped arms, "hit-choice effect" = hit choice + cap availability; label it so.
  - The cap is identical in every capped arm, and the all-sent controls size it at the fixed points.
- The first check's window-edge disagreement (margin 231) is a near-tie of the window, not of the score. Classify it by
  |m² − 16| against the change the 16-bit rounding causes.
- d0 sign: also require Spearman ≥ 0.8 and a scale check, median d0_refit/d0_true in [0.9, 1.1] at |d0_true| > 200 µm.
  The sign test misses unit errors.
- All units rerun anyway, so the uncommitted `units_of` reordering is harmless: unit names and compositions are unchanged,
  and `invalidate` works on names.

## Answers to the eight questions

1. **Frame mapping, grid phase, network draw, class C, link key and pooling.**
   - Frames: localX ← SmartPixels y step, localY ← x step; code beta = SmartPixels α = tpLocalCotBeta; code alpha =
     SmartPixels β = tpLocalCotAlpha (`emulate.py`, `base` and `emulate`; `run_scan.build_arm`). The added variance
     follows the same swap: `pos_var_add` = (sy²/12, sx²/12) in cm², on (u, v).
   - Grid phase: right. q − x is uniform on ±step/2 for every cluster, and it is needed because rec hits sit on the pixel
     comb.
   - Draw: pred − true divided by RATIO, in cot (`cache_inputs.py`); `quant_bits` cells; class T = `tpEmuClass == 1`
     (`spdefs.angles.class_T`); class C keeps today's angle and flags.
   - Link key: includes the facing (harmless: it flips α).
   - Pooling: right except the two β sign flips (LOW).
2. **Position error.**
   - step²/12 is added after the lookup in `measurements()`, and in the window's m² and module search only
     (`ot_projection.py`, `add_var`).
   - Float arms pass no `add_var`, so they keep v3's window bit for bit (identity checks pass).
   - The size-blind table was wrong; fixed in the worktree (HIGH 1).
3. **Angle-error mode.** "linktable" replaces both the barrel table path and `_disc_measurements` (the `elif`). It is
   fitted against the true cot and looked up at the predicted cot, and the mean correction is applied. Verified.
4. **One-sided cost.**
   - Edges: link-frame edges of the pool's range, and the global range for global arms.
   - Sign: f < 0 → pred − lo, f > 0 → hi − pred.
   - Frame: the prediction is shifted by the table mean into the reported frame.
   - Consumers: it is added in rank (replacing +1), in the two-layer χ² (`gate_stat("rank")`) and therefore in the
     skip-price comparison.
   - It is excluded from the update: has is masked, and `_apply` / `kf_update` use has.
   - It is sensible; its σ should exclude qvar (MEDIUM 2).
5. **Not sent.** Send → `use` with the code names (SmartPixels β → "alpha"). The dims keys are xya / xyb / xy, and all four
   gate keys exist in the payload cut file. Verified.
6. **The cap.**
   - The sub-area is the 2.4-mm tile from the module edge on every module type.
   - The three are chosen by a hash of (run, lumi, event, detId, position bits): independent of arm and scenario (the
     cluster table is scenario-independent).
   - It is applied by removing unsent clusters from the window index (`kkey` = −1).
   - No cluster lies off the geometry (10 events: 0 of 733k), so the `mi < 0` guard never fires.
   - The forced-refit deviation is acceptable, labelled (LOW).
7. **Forced refit, population, truth and units.**
   - Forced: implemented-now's accepted clusters, the arm's measurements and errors, inner material. Fixed population,
     paired by (run, lumi, event, track).
   - Correct = the nearest cluster per (particle, module) in pitch units at the production helix, with the convention of
     `diagnostics.py` and `disc_r.py`.
   - Units: section-6 headline quantities are all present. The gaps are listed in MEDIUM 5. 7b runs on the extended
     collection anyway, so extend the schema there (full OT covariance, χ² at OT and at the refit for the heads'
     inputs).
8. **The two material-by-the-letter checks.**
   - First check: I agree with the diagnosis.
     - The cluster table's 16 mantissa bits (≤ 0.08 / 0.15 µm) move an IL1-dominated d0 by up to about 0.03 σ.
     - With the hit table's float positions there are 0 non-near-ties and the state agrees to 7e-4 σ beyond float32.
     - The effect is common to every arm.
     - The proposed form is right: selection on cluster-table inputs (count + 0.1 % cap, with window-edge flips judged by
       m²) and arithmetic on float positions.
   - d0 sign: I agree.
     - Pearson reads the 4 % of tracks more than 1 mm off. The stored CMSSW result gives the same 0.630.
     - A flipped convention would give a same-sign share of about 0.04 against 0.96.
     - Proposed form: same-sign share ≥ 0.9, plus Spearman ≥ 0.8 and the scale check (LOW). Re-run it after HIGH 1.

## Addendum: the fixes already committed (read after writing the above)

Commits 1c87880 and 1f2287b address HIGH 1, MEDIUM 2, MEDIUM 3, MEDIUM 5 and the table-frame LOW. I checked them for
consistency, not by running them:
- `LinkLookup.lookup` no longer applies the pool signs, matching the tables now fitted in the link's own frame.
- `flag_cost` calls the lookup with `with_qvar=False`.
- The forecast scales are 2.0/3.1 and 7.6/12.3.
- The new watch diagnostics are filled only when the context carries them, and nothing reads them.

The scan was restarted at 07:34 (job 20261111T133411Z), and the restart is clean:
- Its frozen copy contains the fixes (`with_qvar`, `tools.sizeblind`, 7.6 / 12.3).
- Every pre-fix unit was set aside at 07:26:05, and none survives. All current units are dated after 07:36.
- The link tables were refitted at 07:29 in the link frame. Pool 1's α table spans both signs, as an unsigned fit must.
- The pre-fix truth files are reused. Their content does not depend on the changed code (`truth_rows` is unchanged
  between 780e4c6 and 1f2287b).

Still open: MEDIUM 4 (rerun the planted defects with the re-declared readings) and the remaining LOWs.

## Not verified

- I did not run any arm, so the post-fix impact was not measured.
- Whether the scan was stopped.
- Whether the in-worktree fix has been committed to the commit the restart will use.
