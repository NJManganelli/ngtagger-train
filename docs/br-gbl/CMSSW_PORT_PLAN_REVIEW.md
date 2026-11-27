# BR-GBL v1 in CMSSW: independent review of the port plan (package 0)

Review of `CMSSW_PORT_PLAN.md` (revision of 2026-11-26, evening), written 2026-11-26 from reading the CMSSW development
area, the Python reference chain and the documents. Desk only: no build, no cmsRun, no git command, nothing changed
outside this file and the reviewer's own memory.

Labels on every statement: **[read]** taken from code or a document (file:line given), **[measured]** obtained by me
today (`df`, `ls`, `du`, `sysctl`, a count), **[estimated]** with its basis. Severity follows the brief:
- **MATERIAL:** a wrong fact or gap that would break a package, force a design change or move an estimate by more than
  about 25 %;
- **MINOR:** should be fixed, does not change the design;
- **NIT.**

The physicist's rulings (5-parameter Kalman-filter `L1TTrack` input, 15-bit set number, the MVA choice from ROC curves,
the cache replaced in place, the plan's other defaults) are not re-opened. Where a finding touches one, it only states
what the ruling now requires.

Paths: `CMSSW` = `~/smartpixels/cmssw/work/quant_dev/CMSSW_20_1_0_pre1/src`; `SL` = `~/smartpixels/scratch_local`.

---

## Answer first

- **Counts:** 6 MATERIAL, 17 MINOR, 8 NIT.
- **Verdict:** the module design, the release facts and the package order are sound. Packages 2 and 5 (the
  framework-free core and the MVA evaluators) can start as planned. Before package 1 freezes its reference and before
  packages 3-4, six things must change:
  1. the Python fixes of section 4b are incomplete: about seven float32 and evaluation sites in the reference would
     make the declared closure criteria fail, or force the C++ to imitate them;
  2. the configuration entry point cannot be a new mode of the seedless refit producer's vocabulary;
  3. "a missing coefficient-set key throws" needs a declared coverage and fallback rule, shared with the Python;
  4. the plan's cmsRun jobs (4 threads, 4.6-8.5 GB) do not fit the lane terms of the brief (3 threads or fewer,
     under 1.4 GB) unless those terms apply to Python jobs only;
  5. the first half is not independent of the WDMac deletion list once persistent outputs and swap are counted;
  6. the Python reference is unversioned and is being edited in place, so the manifest's "repository and commit"
     cannot be filled.
- **Observed while reviewing [read, measured]:** package 1 is already running. `SL/br_gbl_fixes/fixchain.py` gained a
  line `"port"` (stable φ sort and read widths) while I was reading it, `SL/br_gbl_port/` holds a new exporter and
  comparison, and `SL/br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_port/` was written 21:26-21:31 CST machine clock
  (04:26-04:31 CET, 27 Nov). The plan schedules packages 0 and 1 in parallel, so this is by design. The section-4b
  additions below must reach that work before its reference is frozen.

---

## MATERIAL findings

### Material finding 1: the Python definition fixes (section 4b) miss the float32 and evaluation sites that decide the closure

**Plan sections:** 4b (fixes), 4c (criteria "float32 forest inputs identical", "1e-9 relative", near-tie definition),
4a ("no C++ imitates a numpy detail").

**Evidence [read].** Section 4b lists the unstable φ sort, the numpy sums of the MVA inputs, the float16 storage of the
scenario cache, the cap, the read widths and the φ wrap. It misses these sites of the reference chain, each of which
either changes a decision or makes a declared criterion unattainable without the C++ imitating it:

| site | what the Python does | consequence for the declared closure |
|---|---|---|
| `SL/br_gbl_fixes/fixchain.py:347-348` (stage 1) and `SL/br_gbl_skips/adopted_chain.py:193-195` (stage 5) | u, v, dct, dph, r, z are stored as float32 (`feat`, `fot`, `rz`) before they become the fit inputs U, V | the fits' x vector is float32-rounded (about 6e-8 relative); stage 1's "u, v … ≤ 1e-9 relative in double" and stage 3/7's "1e-9 relative" fail for every track unless the C++ rounds its fit inputs to float32 |
| `SL/br_gbl_fixes/fixpair.py:94-117` (disc pair ranker inputs) | Δu, Δv, Δr, the clamped Δr, the chord slopes and the member angles against the chord are computed in float32 arithmetic (numpy 2.0.2, float32 arrays with weak Python scalars) | a C++ that computes in double and casts gives different float32 inputs in a sizeable share of candidates [estimated: the last bit of a difference of two float32-rounded numbers]; "float32 forest inputs identical" fails |
| `SL/direct_regression_bdt/rank.py:71` and `partb.py:453-454` (next-surface inputs) | "slot u minus next surface's u" (and v) is a float32 subtraction of two float32 values | same as above |
| `SL/br_gbl_fixes/fixchain.py:879, 888-889` (stage 7) | the 27 combinations' χ² are stored in float32, then `cost = chi_all.astype(float64) + price × skips` and `argmin` | the winner is chosen on float32-rounded χ² (ties created at about 1e-7 relative); the forced "27 costs ≤ 1e-9" criterion fails for every track; the near-tie definition (1e-9 relative) does not cover these |
| the forests in the reference (`fixchain.py` `inplace_predict`, XGBoost 3.3.0 in the pixi environment) against the C++ (conifer 1.7, `BDT<float,float>`, sequential float32 sum from `init_predict`) | the two evaluations differ by up to about 1e-5 on the margin: the pilot measured `conifer_vs_booster_at_training` 0.94-1.22e-5 and `float32_conifer_vs_double` 0.91-1.03e-5 (`quant_dev/heads/check_export.json`; `PILOT_LOG.md:85-91`) | the top choice, the second, the 0.1 and 0.3 thresholds and the pair choice can differ wherever two margins (or a margin and the threshold) lie within about 1e-5. That is not a "near-tie" by the plan's definition (one float32 ulp), so "kept outer clusters 100 % identical except near-ties" fails as written [estimated: a handful of surfaces per 100 events] |
| `rank.py:84-99`, `fixchain.py:428` (top, second and best pair) | the order is by the float32 sigmoid score, ties to the nearer slot (or to the earlier candidate) | two different margins can map to the same float32 score (at a score of 0.9999 one score ulp is a margin step of about 6e-4); a C++ ordering by margin breaks such ties differently |
| `SL/track_mva_shared_network/qmodel.py:55` (start radius) | the interpolation fraction f between knots is cast to float32 before the read | the plan's start-radius criterion (|Δ ln r| ≤ 1e-6) holds only if the C++ also rounds f |

**Why material.** Under the plan's own rule, every one of these must be fixed on the Python side, before package 1's
re-run becomes the closure reference and the training input of package 8. The "port" line now running carries only the
stable sort and the read widths. Found later, each needs another re-run of the line on 13 files (about 1 h of lane
[read: `br_gbl_port/logs/run.log`, 200 s for the validation and test files alone]) and a re-freeze. That at least
doubles package 1's lane.

**Fix.**
1. Add to 4b, and apply in the same re-run:
   - float64 throughout the candidate store (`feat`, `fot`, `rz`, the per-surface arrays);
   - the pair-ranker and next-surface differences computed in float64 and cast once at the forest input;
   - float64 for the 27 χ²;
   - float64 for f.
2. Declare the forest arithmetic as a definition, the same on both sides. Either the reference evaluates each forest
   from the exported conifer JSON with conifer 1.7's arithmetic (float32 inputs, sequential float32 sum from
   `init_predict`), or both evaluate in double. Rank and threshold on margins (threshold logit(0.1), logit(0.3)) rather
   than on float32 sigmoid scores.
3. Rule now whether input changes at the one-ulp level oblige the forests and windows to be regenerated. The plan's
   rule "only the pieces built from changed values are regenerated" would, read literally, retrain the outer, inner and
   pair forests. Recommended: report and do not retrain, unless a decision column moves beyond 1 paired error.

### Material finding 2: `brgbl` cannot be a new entry of the producer's mode vocabulary

**Plan section:** 1g (configuration entry point).

**Evidence [read].**
- The mode vocabulary is the vocabulary of one producer type. `ALL_MODES`, `ACTIVE_LAYER_MODES` and the variant
  builder `addSmartPixelsTrackProducerVariants` clone `process.l1tSmartPixelsTrackProducer` (the seedless refit's
  type) for each mode, set `smartPixelsEmulatorMode`, and always make a prompt plus extended pair
  (`CMSSW/L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:27-50, 333-337, 444-479`).
- `smartPixelsVariantSuffix` adds the mask suffix (`AAAA`) only for `ACTIVE_LAYER_MODES` (`:326-330`). A plain
  `brgbl` mode gives `l1tSmartPixelsTrackProducerWbrgbl` without `AAAA`. Putting it into `ACTIVE_LAYER_MODES` makes
  the builder configure a refit-producer clone with an unknown mode.
- The quantization variants are derived from the canonical refit producer by the keys in `QUANT_VARIANT_KEYS`
  (`:494-496`, `deriveQuantVariantProducer` `:534`).
- The streamlined-nano merge counts dependent modules by the type `L1SmartPixelsTrackProducer` and a label pattern
  (`CMSSW/L1Trigger/Phase3SmartPixels/test/makeStreamlinedNano.py:129-131`).
- The injector protects the refit producer by type (my agent memory, from the 2026-11-20 review).

**Fix.** A dedicated entry point, for example `addSmartPixelsBRGBL(process, detectorScenarios=["AAAA"],
quantScenarios=…, …)`, called from `smartPixelsNanoParams(…, brgbl={…})`:
- its own label scheme, for example `l1tSmartPixelsBRGBLTrackProducer<det><Q>` and
  `l1tSmartPixelsBRGBLTrackMVAProducer<det><Q>`, with `quantScenarioSuffix` reused for `<Q>`;
- its own derivation of the quantization instances (rec-hit tag and payload set only);
- no entry in `ALL_MODES`;
- registered in the configuration tests and in `makeStreamlinedNano` as shared, scenario-independent modules (they
  read the OT tracks and rec hits, not a refit producer).

Package 3's estimate grows by about 0.25-0.5 day [estimated].

### Material finding 3: "a missing coefficient-set key throws" needs a coverage and fallback rule shared with the Python

**Plan sections:** 2b (option (a), the default), 2a "The counts behind the table".

**Evidence [read].**
- The Python's definition creates *any* key on first use from the model at the key centre
  (`SL/direct_regression_bdt/fu3.py:70-97`; `fixchain.ZFull.make`).
- The exporter now being written enumerates the reachable keys by *sampling* a grid of OT tracks (|η| step 0.0025,
  z0 step 0.25 cm in ±20 cm, 14 pT values, inner crossings with z0 ± 0.3 cm and |η| ± 0.02;
  `SL/br_gbl_port/export_cmssw.py:13-17`).
- The projection track moves z0 and tan λ by the step-1 correction, d0 is free, and new samples can address keys the
  role files never did (the plan says so itself).
- The combinatorial bound is 539,968 sets (175 patterns with at most two outer surfaces, ladder codes, 8 classes on
  disc patterns, 104 (|η|, pT) bins) [measured: counted]. So the enumeration must be geometric and can miss keys.

**Why material.** In a production or grid job a single unseen key would kill the job, and any fallback the C++ invents
diverges from the Python's definition. That is a design decision, not an implementation detail.

**Fix.** Declare and implement in both languages:
1. a coverage rule: the exporter's enumeration, with margins covering the step-1 shifts measured on the 13 role files,
   must contain 100 % of the keys addressed on all role files (base fits, step 1 and the kept patterns, see Minor
   finding 6), checked in package 1;
2. a fallback for a key outside the table, identical in the Python, for example "that combination is not available
   (infinite cost); if a base fit's set is missing, the track keeps the OT parameters with a status bit";
3. a per-job counter of misses in the job report, material if above 0 on the role files.

Option (b) (the C++ model) removes the issue but costs +2.5 agent-days.

### Material finding 4: the plan's cmsRun jobs do not fit the brief's lane terms

**Plan sections:** 7 (lane basis), 5c, 6.

**Evidence [read].**
- The plan's lane figures are the pilot's 4-thread runs: "310-412 s for both tiers at 4 threads"
  (`CMSSW_PORT_PLAN.md:721`; `PILOT_LOG.md:386`).
- The pilot measured peak RSS of 4.6-4.9 GB at 1 thread and 7.7-8.6 GB at 4 threads for the 10- and 100-event AAAA
  jobs (`PILOT_LOG.md:203-210, 386`).
- The brief's lane is "one heavy job at a time, ≤ 3 threads, < 1.4 GB". The plan states neither threads nor memory
  for its own cmsRun jobs.

**Why material.** If the 1.4 GB limit applies to cmsRun, no closure, coexistence or scenario job of packages 3, 4, 6,
7, 11 or 13 can run (the regeneration of the canon_v5 chain needs at least 4.6 GB at 1 thread). If it applies to
Python jobs only, the cmsRun steps still have to be re-costed at 3 threads.

**Fix.**
1. Get the coordinator or physicist to state the cmsRun lane terms (the `spheavy --kind cmssw` limits).
2. Re-cost every cmsRun step at 3 threads [estimated: from the pilot's 8.4 s/event at 1 thread and 3.0 at 4 threads,
   about 3.5-4 s/event at 3, so +15-30 % on those steps].
3. Put threads and peak memory in each package's lane line.

The Python steps fit: the "port" line peaked at 1.28 GB [read: `SL/br_gbl_port/logs/run.log`].

### Material finding 5: the first half is not independent of the WDMac deletion list

**Plan sections:** 6 (dependencies), 7 (local disk), Answer first item 9.

**Evidence [measured, 2026-11-26 21:3x CST].**
- Internal disk: 13,100 MiB free, 812 MiB above the 12,288 MiB guard.
- WDMac: 5,581 MiB free, 813 MiB above the 5e9-byte guard (4,768 MiB).
- macOS swap: 3,058 of 4,096 MiB used. Its next step is a new 1 GiB swap file on the internal disk. Swap growth
  ate 6 GB of internal disk during the October backport [read: my agent memory].

**What must coexist [read, estimated].** Package 1's outputs are persistent until package 11, because they are the
closure reference and package 8's training input:
- the line's 13 chain files (103 MB for "final");
- its fetch caches (about 53 MB);
- the per-stage dump (50-100 MB [estimated]);
- the notruncfloat payload (37-150 MB in double at 20,000-80,000 sets [estimated]).

On top of that, package 4's 100-event TEST output (0.5 GB) and the build products (about 30-60 MB [estimated];
today's package objects are 24 + 36 MB [measured]). That totals 0.75-0.95 GB on an 0.79 GiB headroom, before any swap
growth. Package 8 then holds 0.4-0.6 GB of WDMac's 0.79 GiB until package 11.

**Fix.**
- Ask for the WDMac deletion list (or another cleanup) before package 4, not only before package 10.
- Run the iterations of packages 3, 4 and 7 on 10 events (about 50-90 MB each [read: pilot sizes]), and the 100-event
  closure once, with its output removed directly after the comparison.
- Check `vm.swapusage` and `df` before each cmsRun.
- Change the dependency table: package 4 (100 events) and package 8 "need D or an equivalent 1 GB".

### Material finding 6: the Python reference is unversioned and edited in place

**Plan sections:** 1a ("Python. In the `ngtagger-train-brgbl` worktree (branch `BR-GBLv1`), in new files wherever
possible"), 2c (the manifest records "the Python repository and commit").

**Evidence [read].**
- The reference chain is `SL/br_gbl_fixes/fixchain.py` plus about 20 imported modules in `SL/br_gbl_skips`,
  `SL/direct_regression_bdt`, `SL/track_mvas_unattached_clusters`, `SL/fisher_condensate`, `SL/fit_review`,
  `SL/ot_covariance_bits` and `SL/track_mva_shared_network`.
- `~/smartpixels/scratch_local` has no `.git` [measured].
- During this review `fixchain.py` gained the "port" line and a `phi_sort` switch (`fixchain.py:92-95, 127, 182, 310`),
  and `adopted_chain.py` shifted (its `recand` float32 lines moved from 192-194 to 193-195).
- The worktree `ngtagger-train-brgbl` (branch `BR-GBLv1`) does not hold these modules.

**Why material.** The closure reference and package 8's training input are only reproducible if the code that made
them is fixed. The manifest field "Python repository and commit" cannot be filled. A later edit to any shared module
(fu2, combi, partb …) by another study would silently change a re-run.

**Fix.** At the package-1 freeze, snapshot every imported module into the `BR-GBLv1` worktree. The refit v3 spec did
the same: a `code/` snapshot with sha256 per file (my agent memory). Commit it, run the reference, the exporter and the
per-stage dump from the snapshot, and record the commit and the per-file sha256 in the manifest. Do not edit
`scratch_local` modules that other studies import; add new lines through the snapshot.

---

## MINOR findings

### Minor finding 1: the conifer splitting convention is already carried by the JSON; NaN has no branch in conifer

**Plan sections:** 3b ("one check at export … moves each threshold to the next float32 below"), risk 3.

- [read] conifer 1.7's `BDT(std::string)` reads `splitting_convention` from the JSON, defaulting to `"<="`, and builds
  the comparison from it (`/cvmfs/…/conifer/1.7-…/include/conifer.h`, `createSplit` and the `BDT` constructor).
- [read] The pilot's heads and the refit BDT JSON carry `"splitting_convention": "<"`
  (`quant_dev/heads/SmartPixels/…/start_radius.json`, `CMSSW/L1Trigger/Phase3SmartPixels/data/refitq_conifer_v1.json`).
- [read] The new exporter writes it too (`SL/br_gbl_port/export_cmssw.py:251-252`).
- [read] conifer has no missing-value branch: a NaN input compares false and goes right.

**Fix.**
- Drop the threshold-shifting idea; assert `splitting_convention == "<"` at load (unit test).
- Assert finite forest inputs in C++ and in the exporter's check. I found no NaN path in the final chain's forest
  inputs [read: `rank.features`, `partb.feats2`, `fixpair.pair_features` fill sentinels].
- Note in 3a that the pixi environment has conifer 1.9 and XGBoost 3.3.0 while the release has conifer 1.7 and
  XGBoost 1.7.5 [read: site-packages, `config/toolbox/…/selected/*.xml`]. The release XGBoost library cannot be the
  evaluator of 3.3 models, and a custom writer (as now) must be used rather than conifer 1.9's converter.

### Minor finding 2: the global-direction function is already in a shared header; the position needs sharing instead

**Plan sections:** 1a (the move out of `L1SmartPixelsClusterTableProducer.cc`, "material"), 1c, 1h.

- [read] `smartpixels::toGlobalDirection` and `closesBackToModule` live in
  `CMSSW/DataFormats/Phase3SmartPixels/interface/SmartPixelsFrames.h:77, 165`. The table producer only calls them
  (`L1SmartPixelsClusterTableProducer.cc:208`).
- [read] What is not shared is the position expressions: `std::hypot(gp.x(), gp.y())` and
  `std::atan2(gp.y(), gp.x())` on the float `GlobalPoint`, with globalZ at 16 mantissa bits (`:204-207, 286-295`).

**Fix.**
- Remove the "move" from section 1a and the packages table (one shared edit fewer).
- Put the three position expressions and the stored-precision rounding into one inline function (for example in
  `SmartPixelsFrames.h` or `SmartPixelsNanoPrecision.h`). The cluster table and BR-GBL call it, and the coexistence
  check covers the cluster table.

### Minor finding 3: the OT inputs must be read at the nano's precision, and the plan's pT definition is wrong

**Plan section:** 1c ("pT = 0.0114257 / |1/R|"; the precondition of 4a).

- [read] `TTTrack` holds its parameters, χ² and MVA in double (`CMSSW/DataFormats/L1TrackTrigger/interface/TTTrack.h:35-50`).
  The nano stores them as float (`CMSSW/DPGAnalysis/Phase2L1TNanoAOD/python/l1tPh2TrkNanotables_cff.py:19-33`;
  covariance `L1TTTrackFlatTableProducer.cc:70-80`), and the Python reads the nano.
- [read] The Python's pT is the nano column `pt` = `momentum().perp()`, a float computed from the float `GlobalVector`
  with B = the track's field (`TTTrack.h:186, 258-261`). It is used for the windows (`fixchain.py` `fetch_file`,
  `tr["pt"]`), the narrowed windows (`adopted_chain.recand`, `partb.win`), the prior and the set pT bins
  (`ids[:, 3]`, `build_table.py:176`), and the OT MVA input `inv_pt` (`brgbl_inputs.py:73-77`).
- [read] 0.0114257 / |1/R| (`BEND`) is used only for the fitted track's pT in the MVA inputs (`brgbl_inputs.py:84`) and
  for the model-computed sets (`fu3.py:44`).

**Fix.** In 1c:
- every OT input is the `TTTrack` accessor cast to float, exactly the nano's expression;
- pT is `momentum().perp()` everywhere the Python reads `pt` or `ids[:, 3]`;
- `BEND` only where the Python uses it.

Without this, the 4a precondition ("bit-identical") cannot hold.

### Minor finding 4: the 16-bit rounding of open question 2 applies to notruncfloat only

**Plan sections:** 1c, open question 2 default (globalZ and directions at the nano's 16 bits).

- [read] In the trunc scenarios the Python recomputes global positions and directions from the quantized local values
  (float32 frames; `ALGORITHM.md` sections 1b and 9). It does not read the stored 16-bit columns.
- [read] The CMSSW emulator's rec hits are recomputed through the GeomDet.

**Fix.** State that the BR-GBL producer rounds globalZ and the two direction values to the stored widths only for the
notruncfloat instance (configuration key, checked against the scenario). Rounding them in a trunc scenario would add a
systematic ±1.5 µm difference [estimated] that no Python counterpart has.

### Minor finding 5: the MVA inputs need per-track pieces the plan does not list

**Plan sections:** 1d (`BRGBLOutputs`, `BRGBLTrackMVA`), 1e (sidecar "post-fit residuals u and v against the fitted
track"), 2b option (a) ("one implementation of the fit model").

- [read] The post-fit residuals that feed 18 of the 81 inputs (`schi2X`, `schi2Y`, `spixChi2IncX/YTot`) and the
  correction network are linearized: U, V + D·d, where D is fu2's finite-difference Jacobian. It uses
  `STEP = [1e-4, 1e-4, 1e-7, 1e-5, 1e-5]` and `pred_dz` (the Δz form on discs), evaluated for the OT helix at the
  cluster's own r, z (`SL/br_gbl_skips/adopted_chain.py:446-450`; `SL/direct_regression_bdt/fu2.py:46, 53-76`;
  `fixchain.py` `pred_dz`). It is not the exact residual against the fitted helix.
- [read] `lnSvSigma2Sum` and the five `final_var_*` come from the kept pattern's own set, not the base fit's set.
  `lnSvSigma2Sum` uses the diagonal of that set's P⁻¹, `final_var_*` its covariance diagonal
  (`adopted_chain.py:426-444`; `brgbl_inputs.py:99, 120-124`).
- [read] The correction network's block is `reg_data.brgbl_block`, not `reg_brgbl_features.py`
  (`SL/track_mva_shared_network/reg_data.py:99-136`; `brgbl_net.py:109-123`). It reads, per surface:
  - the used bit, the post residuals;
  - the cluster's offset from its ladder median radius (barrel) or from the nominal disc |z| (disc);
  - the top and second scores; these include the outer second scores, which `ALGORITHM.md` stage 2 calls "not used",
    and s1 = 1.0 on pair-chosen disc members (`fixchain.py:377`);
  - the four ladder bits.
- [read] `spixAnyWindowTruncated` compares the window counts with 8/4/8/4 on every surface, including the outer ones
  (`brgbl_inputs.py:27, 100`). It does not use the final 5/3/4/4 caps.

**Fix.**
- Port `pred_dz`, `jac` and the steps as declared definitions in the core.
- Look up the kept pattern's own set separately from the base fit's set; compute diag(P⁻¹) at load.
- Define the sidecar's "post-fit residual" as the linearized one.
- Add the outer seconds and the disc 1.0 convention to the sidecar spec.
- Cite `reg_data.brgbl_block`.
- Decide before package 8's retraining whether these definitions stay as they are or are cleaned (a clean definition
  costs nothing then).

Package 5 grows by about 0.5 day if this is planned now [estimated].

### Minor finding 6: the set counts omit the kept patterns' sets, and "which set" is undefined

**Plan sections:** 2a ("7,543 addressed"), 1e (TTTrack helix covariance "the coefficient set's bin-averaged model
covariance"), open question 7 (ruled: 15 bits).

- [read] On the validation and test files the final line made 7,560 model sets, while the base fits addressed 6,342
  of them (`SL/br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_final/meta_valtest.json`). The 1,218 others are kept
  patterns' own sets, made by `outputs()` through the table directly, not through the counter `Logged`
  (`fixchain.py` `run_file`, `adopted_chain.py:432-444`). The 7,543 / 10,194 / 18,767 counts and the Chao2 estimate
  exclude them.
- [read] `OUTPUT_FORMAT.md` 1a/1g: "number of the fixed-coefficient set the track was fitted with". After a skip that
  is the base fit's set, but the covariance the outputs carry is the kept pattern's own set.
- [read] Parameter order differs: the Python uses (d0, z0, 1/R, φ0, tan λ); `TTTrack::helixCovMat` and the nano use
  (rInv, phi, tanL, z0, d0) (`l1tPh2TrkNanotables_cff.py:6-8`). The mirror flips the off-diagonal terms through fout
  ⊗ fout (`brgbl_chain.py:115-116`).

**Fix.**
- Define the set number (in the word and the sidecar) and the TTTrack covariance as the kept pattern's own set.
- Count the kept patterns' keys in the inventory and the coverage check of Material finding 3.
- After the exporter's count, confirm that the set number fits 15 bits (32,768). If the enumerated table is larger
  (the plan's own range reaches 80,000), the number must index a list of reachable keys.
- Add a unit test of the reorder and the mirror of the full 5 × 5.

### Minor finding 7: the track-to-cluster link producer cannot be reused unchanged

**Plan section:** 1f (`L1TSmartPixelsBRGBLTrack<Q>Cluster`, "reusing the existing link producer").

- [read] `L1SmartPixelsTrackClusterLinkTableProducer` consumes `smartpixels::SmartPixelsRefitSidecar` to find the
  accepted hits (`CMSSW/DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackClusterLinkTableProducer.cc:1-40`).

**Fix.** Either the new BR-GBL table producer writes the link table itself (no shared edit), or the link producer
gains a second input type. That shared edit is covered by the coexistence check. Name the choice in 1a's packages
table.

### Minor finding 8: the nano tag needs `PhysicsTools/NanoAOD`, and tier differences must be output drops

**Plan sections:** 1a (packages table), 1f, 5b, open question 5 (default: track, MVA and word in the tagger tier).

- [read] Every `@SP…` tag is registered in `CMSSW/PhysicsTools/NanoAOD/python/autoNANO.py:165-188`. The packages table
  does not list `PhysicsTools/NanoAOD`.
- [read] `makeStreamlinedNano.merge` refuses tiers whose shared module sets differ
  (`CMSSW/L1Trigger/Phase3SmartPixels/test/makeStreamlinedNano.py:200-219`).
- [read] The tagger tier is made by output drops listed in `TAGGER_TIER_DROPPED`
  (`l1tPh3SmartPixelsNanoFlavours_cff.py:390-415`), the explicit pseudo-nano mechanism.

**Fix.**
- Add `PhysicsTools/NanoAOD` (one `autoNANO.py` entry) to the packages table.
- Produce every BR-GBL table in both tiers and keep the per-surface table out of the tagger tier by extending
  `TAGGER_TIER_DROPPED`, stating that this is the existing pseudo-nano tier's mechanism (no other tier loses a table).
- Add `makeStreamlinedNano` to the files package 6 or 13 touches.

### Minor finding 9: the core library's BuildFile and the sha256 check

**Plan sections:** 1a, 1d (`BRGBLPayloads` "md5 and sha256 … refusal"), 1g ("Refusals in C++: a payload md5 or sha256
mismatch"), 2c ("md5 (checked by the C++, as the refit's loader does)").

- [read] The package library (`interface/`, `src/`) does not use conifer or hls
  (`CMSSW/L1Trigger/Phase3SmartPixels/BuildFile.xml`); only the plugins do (`plugins/BuildFile.xml`).
- [read] The refit's loader checks md5 with `cms::Digest` (`src/SmartPixelsRefitV3.cc:465-471`); there is no sha256 in
  FWCore.

**Fix.**
- Add `<use name="conifer"/>` (and `hls` with the later fixed-point instantiation) to the package BuildFile.
- Make 1d and 1g agree with 2c: the C++ checks md5, and sha256 is provenance. Otherwise add `<use name="openssl"/>`
  and say so.

### Minor finding 10: grid shipping and the sandbox arithmetic

**Plan sections:** 2c (FileInPath; "shipped flat with the job, as the heads are"; sandbox about 100-120 MB), open
question 4 default.

- [read] The heads producer resolves a model path as a plain file first, then FileInPath
  (`L1SmartPixelsTrackHeadsTableProducer.cc:144-148`), because CRAB ships them flat (`makeCrabTaggerTier.py:10-13, 115-117`).
- [read] The refit loader reads files relative to the manifest's folder (`SmartPixelsRefitV3.cc:464-467`). The plan's
  layout (`common/` plus `<det>/<quant>/<angle>/`) collides when flattened (several `windows*.json`, `rank_*.json` per
  scenario; `export_cmssw.py:9-12`).
- [estimated] At the plan's 25,000-set rule, one scenario's sets in double are about 46 MB (231 doubles per set), so
  four scenarios are about 185 MB before compression, above a 100-120 MB sandbox.

**Fix.**
- Use the heads' `resolve()` for the manifest, and unique, scenario-prefixed basenames (or one flat folder per set).
- Put the sandbox limit on bytes rather than on a set count.
- Plan the grid home of the coefficient files (a later decision under open question 4) before package 13.

### Minor finding 11: definitions the C++ must take from the code, not from the prose

**Plan sections:** 1d (`BRGBLRanking`: "chord slopes with the stored 1 / (r₂ − r₁)"; "next surface inputs in index
order IL1 … ID4"; `BRGBLWindows`), 1e, 4e.

Each item below is a definition of the reference [read]; porting it is not imitation, but it must be written down:
1. Pair-ranker chord: Δr clamped to ±0.05 cm with `sign(dr + 1e-12)`, then divided. Not a stored reciprocal, which is
   the hardware form (`fixpair.py:107-113`).
2. Pair candidates in the order (track, member a, member b), with the member codes −2 (not crossed) < −1 (none) < the
   candidate index. The best is the highest score and ties go to the earlier candidate (`fixpair.py:61`,
   `fixchain.py:428`).
3. Inner-ranker "next surface" over the inner surfaces only, IL1 → IL2 → ID1 → ID2 (`partb.py:444-447`). The outer
   ranker uses all eight in index order (`rank.py:44-55`).
4. Stage 5: the window is looked up with the OT track's pT and |η|, and the crossing with the projection track
   (`adopted_chain.py:149-155`; `partb.win`).
5. The read widths, as now written by package 1: "the first `width` window clusters in φ order from the window's lower
   φ edge", outer surfaces only (`fixchain.py:279-285, 327-331`). Write this into `ALGORITHM.md`, which still says
   "the Python chain reads every cluster".
6. The fitted φ0 is OT φ0 + correction, not wrapped (`adopted_chain.py:445`).
7. The η sign is `η < 0 ? −1 : +1` (`fixchain.ZClass`, `fu2b.keys`), not `copysign`.
8. |η| bins are `floor(|η| / 0.1)` by division (`fu2b.py` `keys`).
9. "Projection − OT" for the inner-ranker inputs is (OT + d) − OT in double (`adopted_chain.py:206`).
10. The disc side is implicit in the Python: `r_at_z` gives NaN for clusters on the other side, so they fail the
    window (`fisher_condensate/common.py:123-129`). Say that the explicit side rule is equivalent and unit-test it.

**Fix.** Put these into the sidecar spec and the README, and add the unit tests missing from 4e (items 1, 2, 3, 6, 10).

### Minor finding 12: closure checks that are missing or under-specified

**Plan sections:** 4c, 4d.

**Missing [read]:**
- the TTTrack itself: the helix covariance (reorder and mirror), the track-word bits (`setTrackWordBits()`, as the
  refit does at `L1SmartPixelsTrackProducer.cc:1486-1527`), the stub references, the B field passed to the
  constructor;
- the corrected collection: the corrections are network outputs in the units `UNIT_J = (1e4, 1e4, 1e5, 1e6, 1e6)` in
  the order (d0, z0, tan λ, 1/R, φ) (`brgbl_inputs.py:29`), so their application is an easy place for an order or
  units error;
- the stage-6 inputs (the five corrections, n, the step-1 χ², the window count) as an input identity, not only
  through the margins;
- the pair candidates' inputs and member codes.

**Under-specified [read, estimated]:**
- "≤ 1e-9 relative" has no absolute floor. u and v near zero, and differences of near-equal numbers, fail it on ulp
  differences of transcendental functions between Apple's libm (the Python runs natively on macOS) and glibc on
  aarch64 (the container).
- The decision-column rule leaves the band between 1 and 2 paired errors undefined.
- No branch coverage is required. 100 events give about 200 outer-check firings [read: `meta_valtest.json`, 197-216
  per TTbar file], but ID3 read-width overflows (0.32 % of matched crossings) give only a handful.

**Fix.**
- Add the four checks.
- Use |Δ| ≤ 1e-9 × max(|value|, a scale per quantity), for example 1e-4 cm for u and v.
- Define the 1-2 error band (recommended: minor up to 2, material above).
- Report counts per branch, with at least 20 instances per branch from the 100-event closure or from unit tests.

### Minor finding 13: planted defects, their mechanism and their lane

**Plan section:** 4g.

- [read] The list has 11 defects but no mechanism.
- [estimated] If each needs a C++ edit, a rebuild and a cmsRun, that is about 11 × 10 min ≈ 1.8 h of lane, against
  package 4's 1.0 h. Package 4's lane then rises by more than 25 %.

**Fix.**
- Declare the mechanism: a TEST-ONLY `plantedDefect` key in the core configuration, refused unless a TEST flag is set,
  run on the 10-event file in one job per defect without a rebuild; or a core-level replay on dumped inputs in the
  catch2 tests.
- Add defects for:
  - the stage-5 window from the projection's η;
  - the z0 class from the projection's z0;
  - the inner next surface over all eight;
  - n not decremented after a 2 → 1 check;
  - the exact instead of the linearized post-fit residual;
  - the disc s1 written as the pair score;
  - the pair tie order reversed;
  - the 16-bit rounding applied in a trunc scenario.

### Minor finding 14: the network evaluator's rounding and input rules

**Plan section:** 3b (the fixed-point evaluator).

- [read] `qmodel.fq` uses `torch.round`, which rounds half to even, as does `np.round` in the export
  (`qmodel.py:39-41, 201`).
- [read] The encoded inputs are cast to float32 before quantization (`encoders.py:113-126`).
- [read] The bias is exported as a double and quantized at run time at the accumulator's finest step, max(fin + fw)
  (`qmodel.py:123-131, 196-202`).
- [read] The reference evaluates in float64 (`brgbl_net.py:263-276`), so "0 LSB" is attainable.

**Fix.** Specify half-to-even (`std::nearbyint` under the default rounding mode), the float32 cast of the encoded
input, and the bias rule (or export the quantized bias). Add one unit test at an exact half-LSB tie.

### Minor finding 15: package 1 must also update `ALGORITHM.md`

**Plan sections:** 4b, package 12.

- [read] `ALGORITHM.md` is the authoritative description and is updated with every algorithm change (memory
  `br-gbl-algorithm-description`).
- [read] The stable sort, the read widths switched on, float64 storage and the forest arithmetic are changes to the
  algorithm's definition. The plan updates documents only in package 12.

**Fix.** Package 1 updates `ALGORITHM.md` (stage 1 read widths, tie rules, arithmetic) in the same step as the re-run.

### Minor finding 16: package 10's disk falls with the in-place cache ruling

**Plan sections:** 7 (package 10, 2.3-3.2 GB including "a new cluster cache about 1.0 GB").

- [read] The physicist ruled that the regenerated cache replaces the current one in place after verification.
- [estimated] Done per file (regenerate, verify, replace), the net need is about 1.3-2.2 GB, and the transient need is
  one file's cache.

**Fix.** Re-state package 10's disk and its dependency on the deletion list with that rule.

### Minor finding 17: the effort for the core and the closure iterations is thin

**Plan section:** 7 (packages 2 and 4).

- [estimated] Package 2's 4 days cover a large code body:
  - two window table formats and the narrowed table;
  - seven conifer forests and their inputs, the pair candidates;
  - step 1, the outer check by subtraction, the 4 base fits and the 27 combinations;
  - the outputs (linearized residuals, angle shifts, crossing radii);
  - the table loader (ROOT);
  - the definitions of Minor finding 11.
- [estimated] Package 4's 1.0 h of lane allows about four fix-rebuild-run cycles at 3 threads.

**Fix.**
- Plan package 2 at 4.5-5 days and package 4 at 1.5-2 h of lane, before the planted-defect mechanism of Minor
  finding 13.
- Plan package 2 in two reviewable parts: stages 1-2, then stages 3-8.

---

## NITs

1. **Pilot code committed** (plan 1a "confirm before branching") [read from `.git` files, no git command]. Branch
   `smartpixels-phase3-quant` is at `d38123cd957` (pilot documents); the pilot code is the commit before it,
   `be2559729a8` (`CMSSW/.git/refs/heads/smartpixels-phase3-quant`, `.git/logs/HEAD`). Whether the working tree is
   clean is checked inside the container.
2. **The 192-bit word product** (1b `vector<array<uint64_t,3>>`). It needs `std::vector<std::array<unsigned long,3>>`
   and its `edm::Wrapper` in `classes_def.xml`. Three `uint64_t` members of `BRGBLTrackMVA` are simpler.
3. **EventSetup:** list the `ESGetToken`s (tracker geometry, `TrackerTopologyRcd` for `clusterTableOrder`).
4. **Sidecar integers:** the refit convention is 0 for integers (`SmartPixelsRefitSidecar.h:31-36`). The cluster
   index uses −1 for "none", so declare it as `int32_t` with −1 explicitly.
5. **Time per instance:** conifer 1.7 copies each tree's vectors per evaluation (`conifer.h`, the
   `[&i, &x](auto tree_v)` lambda). With up to 56 evaluations × 50 trees per track [read: stage 2 and 6 counts], the
   plan's 0.05-0.15 s per event per instance is plausible against the heads' measured 0.03 s [read: `PILOT_LOG.md:229`]
   but has no margin. Measure it in package 3.
6. **Internal headroom:** 0.79 GiB [measured], not "about 0.7 GiB" (plan Answer first item 9). WDMac's 0.79 GiB is
   right.
7. **Inner pair order wording in `ALGORITHM.md`:** "next surface in index order IL1 … ID4" (plan 1d) is right for the
   outer ranking only (Minor finding 11, item 3).
8. **The data-format home:** the BR-GBL sidecar and MVA classes in `L1Trigger/Phase3SmartPixels/src/classes_def.xml`
   follow the refit sidecar's precedent (`CMSSW/L1Trigger/Phase3SmartPixels/src/classes_def.xml`). A `DataFormats`
   package would be the CMSSW convention; keep the precedent and note it in the sidecar spec.

---

## Facts checked and found right

- **Area and branch** [read]:
  - `L1Trigger/Phase3SmartPixels` has `interface/`, `src/`, `plugins/`, `python/`, `test/`, `data/` and `doc/`;
  - `/work/quant_dev_env.sh` refuses any other `CMSSW_BASE`;
  - the external data area holds `smartpixels_outputs/v1/` under
    `external/el9_aarch64_gcc13/data/L1Trigger/Phase3SmartPixels/data/`, 11 MB [measured].
- **Release tools** [read: `config/toolbox/el9_aarch64_gcc13/tools/selected/`]:
  - conifer 1.7, hls 2025.05, hls4mlEmulatorExtras 1.1.4, onnxruntime 1.26.0, xgboost 1.7.5, with tensorflow and
    eigen present;
  - conifer is used in `TrackFindingTracklet/interface/TrackQuality.h:10,24` (`BDT<Fixed,Fixed>`), in the heads
    producer (`BDT<float,float>`, a global module) and in the refit BDT.
- **Coexistence** [read]:
  - the refit producer is a stream module with mutable counters (`L1SmartPixelsTrackProducer.cc:204, 434-451`);
  - BR-GBL as `edm::global::EDProducer` with const conifer evaluations is thread-safe, since conifer's
    `decision_function` is const and holds no state;
  - `std::vector<TTTrackRef>` has a dictionary already, since the refit produces it (`:720`);
  - the 5-parameter posture is configuration only (`customizeSmartPixels_cff.py:770-887`, `promptHnpar=5` default).
- **Surface codes** 1-4 and 11-14 [read: `SmartPixelsSurface.h:7, 35`].
- **The inventory sizes of 2a** [measured]: windows_new 212,525 B, windows.json 211,773 B, narrowed 35,524 B, IL3/IL4
  58,752 / 57,459 B, pair 58,685 B, inner 58,140-58,889 B, model constants 2,368 B, `data/` 5.1 MB.
- **The final line's set counts** (7,543 / 6,342 / 10,194; step 1 855 / 894) [read: `meta_valtest.json`]; the kept
  patterns' extra sets are in Minor finding 6.
- **The algorithm's stages, branches and constants of `ALGORITHM.md` sections 2-9** each have a home in the plan's
  units. The gaps are only the per-track pieces of Minor finding 5 and the definitions of Minor finding 11.
- **Project rules:**
  - no MB-sized file in the source tree (plan 2c, 2d) [read];
  - git only in the container (1a);
  - no sparse-checkout edit: the area has `info/sparse-checkout` managed by `git-cms-addpkg` [read], and the plan
    adds no package outside the area. `PhysicsTools/NanoAOD` (Minor finding 8) is checked out [measured];
  - no table dropped outside the pseudo-nano tier (Minor finding 8);
  - no truth input to the producers (1c, a configuration test);
  - files never opened: TTbar 4 and 6, H→ττ 7 and 8 [read: `drb.py:45-47`].

---

## Verdict on packages 1-7

- **Proceed now:** package 2 (core, after the definitions of Minor finding 11 are written into its spec) and the
  evaluator half of package 5.
- **Package 1** (running): add Material finding 1's fixes and Minor finding 15 before its reference is frozen.
  Snapshot the reference (Material finding 6) and add the coverage check of Material finding 3. Its count also feeds
  Minor finding 6's 15-bit check.
- **Package 3:** redesign the entry point first (Material finding 2) and decide the link-table path (Minor finding 7).
- **Packages 4 and 7:** wait for the lane terms (Material finding 4) and the disk margin (Material finding 5); take
  the planted-defect mechanism (Minor finding 13) into package 4's plan.
- **Package 6:** carries Minor finding 8.

With these changes the plan's structure, order and module design stand. The first half's estimate moves to about
16.5-17.5 agent-days and 6-7 h of lane [estimated, from the additions above].
