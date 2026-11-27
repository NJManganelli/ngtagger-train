# BR-GBL v1 port to CMSSW: log

The plan is `CMSSW_PORT_PLAN.md` in this folder. Times are CST, read with `date`. Entries are kept per package,
newest last.

## 2026-11-26

- **21:16 rulings** (the physicist, through the coordinator): "Start" on packages 1-7; questions 7 (a), 8 (figures),
  9 (a); the other defaults stand. Recorded in the plan's header and in `OUTPUT_FORMAT.md` (the set number is 15 bits,
  3 reserved).
- **21:18 baseline** [M]:
  - internal 13,109 MiB free (floor 12,288 MiB, headroom 821 MiB);
  - WDMac 5,581 MiB free (floor 5e9 bytes = 4,768 MiB, headroom 813 MiB);
  - swap used 3,074 MB of 4,096 MB;
  - the lane is free (`guarded.lock` empty, no `lane_run.sh` running).
- **Package 8's figures,** clarified by the physicist: truth-against-regressed curves for the regression outputs,
  calibration curves for the widths, and ROC curves only for the clean trees and d0 significance. Recorded in the plan.

### Package 1 (Python fixes, re-run of the final line, per-stage dump, exporter, manifest)

- **21:20-21:25 Python changes.** Copies of the modules as they were: `scratch_local/br_gbl_fixes/logs/fixchain_before_port.py`
  and `adopted_chain_before_port.py`.
  - `br_gbl_fixes/fixchain.py`:
    - a new line `port`: the final line plus the stable φ sort and the read widths, fetch tag `new99qs53str`;
    - the switches `fetch --stable --read` and `line --save-tables`;
    - `READ_FINAL` (IL3 32, IL4 16, ID3 48, ID4 32);
    - stage 1 carries each candidate's cluster-table index (`cidx`) and the chosen outer clusters' (`oC`, `o2C`);
    - `keep_c` also returns the single scorers' scores.
  - `br_gbl_skips/adopted_chain.py`:
    - `PHI_SORT`, set by the line;
    - stage 5 and stage 6 carry the cluster-table index;
    - `Combinations` carries it where both sides have it;
    - the outputs write `cidx` (n, 8), −1 for none.
  - `track_mva_shared_network/brgbl_inputs.py`: the per-track sums over surfaces are plain left-to-right (`lsum`),
    the plan's fix 2. They are used only by the track MVAs (package 8).
  - **No change to any earlier line's numbers.** The new switches default to today's behaviour; only the line `port`
    turns them on.
- **Definition of the read width** (minor, declared here; `ALGORITHM.md` gives only the widths): on IL3, IL4, ID3 and
  ID4 the board reads the first N clusters of the window in φ order, from the window's lower φ edge. Keep-nearest then
  runs on those. The window count stays uncapped, as `ALGORITHM.md` states.
- **Fix 6, the dph wrap:** no change. The Python's `wrap(x) = (x + π) % 2π − π` (`fisher_condensate/common.py`) is the
  definition: a value in [−π, π). The C++ writes it as `fmod` plus 2π when negative, which is the same operation.
- **Noted for package 8:** `brgbl_inputs.SLOTS_PER_SURF` is still 8 / 4 / 8 / 4 on the outer surfaces. The final
  configuration keeps 5 / 3 / 4 / 4 there, so the "any window truncated" input must follow it when the MVAs are
  retrained.
- **21:26** lane driver `scratch_local/br_gbl_port/run_port_a.sh` started:
  - fetch of the 13 role files;
  - the line on validation and test, with the tables saved;
  - the line on the training files in three batches of at most 3 files, for the 1.35 GB watchdog;
  - the comparison against the final line (`evalbatch.py`, validation and test).
- **Coordinator, 21:2x:** with the physicist's word the phase-1 sweep folders on WDMac were deleted. WDMac has about
  14 GiB free (14,547 MiB at 21:26 [M]). Package 10 fits, and still waits for the go on the second half.
- **21:35 conifer conversion check** (light, outside the lane). The exporter's XGBoost → conifer JSON conversion was
  run on the IL3 scorer (32 inputs), the disc pair ranker (46) and the IL1 inner ranker (39). It was evaluated as
  conifer's C++ does at `BDT<float, float>`, on 20,000 rows built from each forest's own split values: every input
  exactly at a threshold, or within 0.1 % of one.
  - With `splitting_convention "<"`, the margins equal XGBoost's exactly (largest relative difference 0.0), with the
    init margin taken from the booster's base score.
  - With "<=" (conifer's default when the field is absent), 19,997-19,999 of the 20,000 rows differ.
  - CMSSW's conifer 1.7 reads the field (`conifer.h` 126-127 in the release, read inside the container).
  - So the export writes "<", and no threshold needs moving.
- **21:33 key enumeration dry run** (light; 2 of the 14 pT samples, a stand-in z0 class with the final edges):
  - 19,381 reachable final-table keys on 2 of the 4 pT bins, and 744 step-1 keys;
  - at most 6 surfaces per pattern;
  - the cell scan takes 3.5 s.
  - The full count comes with the exporter in the lane.
- **21:26-21:38 part A done** (lane, 6 jobs).
  - Lane peaks: fetch 0.885 GB / 33 s; the four line jobs 1.281, 1.217, 1.257 and 0.998 GB, 124-200 s each; eval
    0.419 GB.
  - New disk: the line's folder `chain/AAAA_none_rkmx_out_d3_n50c_port/` is 113 MB on internal, including the
    `tables.pkl` of 7.9 MB. The port fetch caches are 54 MB on WDMac.
  - Internal free went 13,026 → 12,914 MiB.
  - Sets the base fits addressed, validation and test: 7,548, against the final line's 7,543. Step 1: 856.
  - Training-track sets: final 1,201 (unchanged), step-1 520 (the final line had 522).
- **The re-run against the final line, decision columns** (paired, `fixeval`; `br_gbl_fixes/eval/cmp_{val,test}_port.json`):

  | set | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 | prompt 1/R at pT ≥ 10 GeV |
  |---|---|---|---|---|---|---|
  | validation, port − final | +0.00 ± 0.02 | +0.01 ± 0.04 | **+0.09 ± 0.02** | +0.01 ± 0.01 | −0.16 ± 0.33 | +0.03 ± 0.03 |
  | test, port − final | +0.01 ± 0.10 | +0.00 ± 0.03 | +0.71 ± 0.79 | +0.01 ± 0.01 | −0.06 ± 2.92 | +0.00 ± 0.01 |

  - The IL3 barrel-end skip is unchanged: 17.4 % on validation, 14.5 % on test.
  - **A classification question for the coordinator.** By the letter of the plan's rule (section 4b: "minor unless a
    decision column moves beyond 1 paired error"), the validation prompt z0 95 % width moved beyond its error:
    +0.09 µm on 621 µm, which is +0.015 %.
    - The paired error is tiny because 99.9 % of the tracks are identical, so any non-zero change exceeds it.
    - I read this as minor, an effect of the rule's wording. The alternative is to treat it as material and put it to
      the physicist.
- **Track by track** (`br_gbl_port/eval/port_vs_final.json`, 193,276 tracks on the 13 files):
  - identical kept combination 99.94 %, and identical kept clusters 99.91 % (193,107);
  - of the 169 tracks with different kept clusters, 107 have an outer window above its read width (698 tracks have
    such a window). The other 62 come from the φ-sort ties and from the slightly changed tables;
  - bit-identical fitted parameters on 53 % only. The read widths also change the training files' stored slots, so
    the true clusters the tables are built from change a little: the prior, errors and sets move in the last digits.
    For tracks with identical kept clusters, 96.5 % are within 0.01 model σ in all five parameters and 83.7 % within
    0.001 σ. The 99.9 % points are 0.02-0.13 σ, and the largest 0.11-0.51 σ (1/R; most likely a set whose training
    count crossed the 20-track rule).
  - This is a consequence of the declared rule that the tables use the nearest own cluster in the stored slots.
    Building the tables from all own clusters regardless of the read width is the alternative; it is not done.
- **21:38** part B started (`run_port_b.sh`): the comparison above, then the exporter (count and payload), then the
  per-stage dump with the forest check.
- **21:38-21:52 part B done.** It ran on the line before the review fixes, so it counts as a dry run (below).
  - **Exporter** (727 s, 0.49 GB peak):
    - 38,761 reachable final-table keys and 1,488 step-1 keys;
    - the base fits addressed 10,370 keys on the 13 role files; 5 of them are outside the enumeration, all with an
      inner surface the projection crossed far from the OT track's crossing (for example ID1 alone at |η| < 0.1,
      z0 class 7);
    - `coef_final.root` 21.3 MB in double; 37,560 model sets were made at about 19 ms each.
  - **Dump** (86 s, 0.81 GB peak):
    - stage 1 rebuilt from the nano equals the line's fetch cache, and stages 3-8 equal the line's outputs;
    - 22.7 MB for TTbar 5 (18,884 tracks).
  - **Forest check:** the exported conifer JSON against the XGBoost margins on TTbar 5's 340,000 forest rows. The
    largest difference is 1.9e-6 (4.8e-7 in the 1e-5 × max(1, |m|) form), with no decision flip at a threshold.
- **21:4x review of the plan** (`CMSSW_PORT_PLAN_REVIEW.md`: 6 material, 17 minor, 8 nit) with the coordinator's
  rulings. Recorded in the plan.
  - The lines run so far count as a dry run, because material finding 1 was not yet in them.
  - The physicist's lock-in rule, through the coordinator: ulp-level changes to forest inputs are reported, not
    retrained.
- **21:52 the review fixes in the reference** (switches; earlier lines unchanged; the line `port` now has fetch tag
  `new99qs53strdc`):
  - `direct_regression_bdt/rank.py` and `partb.py`: `CAND_DT` for the slot-0 stores of the next-surface inputs;
  - `br_gbl_skips/adopted_chain.py`: `CAND_DT` for stage 5's candidate store;
  - `br_gbl_fixes/fixchain.py`:
    - `set_switches` (φ sort, float64 store, margins);
    - stage 1's store, its per-surface arrays and the true clusters in `CAND_DT`;
    - the 27 combinations' χ² and corrections in `CAND_DT`;
    - unscored candidates at −∞ when the scores are margins;
    - `outer_models`, `inner_models` and `pair_model` with the declared forest arithmetic and thresholds as
      margins;
    - `fetch --f64 --conifer`;
    - every set made on first use is listed per run (`inventory_made_*`), for the coverage check;
  - new `br_gbl_port/forest.py`: the conifer conversion and the declared arithmetic. Float32 inputs; left when
    x < threshold; the float32 init plus the leaves in tree order; decisions on margins;
  - the exporter writes one flat folder on WDMac with unique basenames, and thresholds as margins;
  - the dump and the comparison follow the new tags.
- **21:52 disk:**
  - the dry run's outputs moved to WDMac: `br_gbl_port/chain/AAAA_none_rkmx_out_d3_n50c_portdry`, kept until the
    re-run's comparison with it, and `br_gbl_port/dryrun/`;
  - the port line's folder is now on WDMac, behind a link in `br_gbl_fixes/chain/`;
  - internal 17,307 MiB, WDMac 14,267 MiB, swap 1.83 of 3 GiB (after the coordinator's Docker restart at 21:46).
- **21:53** the re-run (`run_port_c.sh`, 9 lane jobs) started.
- **21:54 the re-run was stopped by me after its fetch, and restarted.** While listing the imported modules for the
  snapshot (material finding 6), I found that `brgbl_chain.py` puts the BR-GBLv1 worktree first on the path
  (`STUDY = ngtagger-train-brgbl/eval_refitq/br_gbl`). So `drb`, `fitc`, `fu2`, `fu2b`, `fu2c`, `fu3`, `partb`, `rank`,
  `build_table` and `check_slots` load from the worktree, not from `scratch_local/direct_regression_bdt`.
  - My `CAND_DT` edit to `rank.py` and `partb.py` had gone to the scratch copies, which this chain does not import.
    It now sits in the worktree copies the chain loads. The scratch copies are back to their original content
    (identical to the worktree's before the edit).
  - The partial run's fetch caches are overwritten by the new run; its line folder was empty.
  - The review's statement that the reference is unversioned holds only in part: these ten modules are versioned in
    the worktree, while `fixchain`, `adopted_chain`, `fixpair`, `brgbl_chain`, `common`, `window_occupancy`,
    `r10_errors` and `ocb` run from `scratch_local`.
- **About 22:00 the physicist's new ground rule** (through the coordinator): "Bit exactness is only going to be a
  valid target for C++ to hls/VHDL/hardware design, not against the python prototypes which are taken as strong
  approximators". No C++ function is to match numpy's float behaviour.
  - Closure against the Python becomes approximate, at physics scale.
  - The float32 items of the review's material finding 1, the declared shared forest arithmetic, ranking on margins
    and the ulp-level retrain question are withdrawn.
  - There is no plan re-review round; the CMSSW code gets one review with another model after packages 2-7.
- **22:00 the second re-run (float64 store, conifer arithmetic, margins) stopped by me** during its first training
  batch. Its partial outputs were removed: the line folder (60 MB) and the 13 `fetch_new99qs53strdc_*` caches.
- **Reverted** (exactness only, so no longer wanted):
  - the float64 store and 27-χ² switches (`fixchain.py`, `adopted_chain.py`);
  - the worktree's `rank.py` and `partb.py`, back to their content before my edits (identical to the scratch copies);
  - the margins and the declared forest arithmetic in the chain (`outer_models`, `inner_models`, `pair_model` give
    XGBoost boosters again);
  - the `lsum` change in `brgbl_inputs.py`, back to the worktree's copy byte for byte;
  - `forest.py` keeps only the conifer JSON writer the exporter needs.
- **Kept, and why:**
  - **the read widths:** a design change (question 3, default on);
  - **the stable φ sort:** it is in the reference run, and removing it would need a re-run for exactness alone,
    which the ruling excludes. It affects only clusters of exactly equal φ;
  - **instrumentation that changes no number:**
    - the cluster-table indices through every stage (needed for the per-surface cluster-choice agreement);
    - `run_file(keep=...)`, `line --save-tables` and the `inventory_made_*` listing of sets made on first use;
    - the helpers `inner_models` and `pair_model`.
- **The reference is the first port run** (21:26-21:38: the final line plus the read widths and the stable sort). It
  is the one compared with the final line above.
  - Its folder moved from `..._portdry` to `br_gbl_port/chain/AAAA_none_rkmx_out_d3_n50c_port` on WDMac.
  - Its dump is `br_gbl_port/closure_ref/ttbar_f05_port.npz`, and its comparisons are back under their names.
  - No re-run follows.
- **22:0x** the exporter re-run on the reference (`run_port_d.sh`): the flat payload on WDMac, and the coverage
  including every kept pattern's own set (taken from the line's outputs).
- **ALGORITHM.md:** the update note now says what the port line is (read widths, the stable sort kept) and quotes the
  ruling. The arithmetic subsection and the margin thresholds are removed again.
- **22:0x plan updated** for the ruling of about 22:00 and the code and commit rules:
  - header, answer first, 1c, 1d, 1e, 1g, 3b, 3c and all of section 4 (approximate tolerances, material and minor
    classes; the planted defects kept);
  - package table and estimates: about −2 agent-days and −1.25 h of lane against the bit-level version, with the
    first half at 17.5 days and 6.7 h;
  - questions 2 (settled: full precision) and 9 (no regeneration needed now);
  - code rules: comments only where the code is clever and unclear, no process notes, edits to existing files in
    small separate commits.
- **Module list for the snapshot** (ruling 6): 22 modules, the sha256 list in the package-1 hand-back.
  - The code changes since the reference run are instrumentation only: the keep hook, the made-set listing, the
    `inner_models` and `pair_model` helpers, and the stage-6 scores kept in the candidate dict.
  - A dump re-run on TTbar 5 with the snapshot's code checks that it reproduces the reference's outputs.
- **22:02-22:16 exporter and dump check on the reference** (lane: 735 s / 0.48 GB, then 84 s / 0.88 GB).
  - **Payload:** `br_gbl_port/export/brgbl_v1/` on WDMac, flat: 14 files and the manifest, 21 MB in all;
    `coef_final.root` is 21.3 MB in double.
  - **Count:** 38,761 reachable final-table keys (1,201 from training tracks) and 1,488 step-1 keys (520 from training
    tracks), at most 6 surfaces per pattern.
  - **Coverage:** 11,963 final keys were addressed on the 13 role files, the kept patterns' own sets included. 5 of
    them fall outside the enumeration, all with an inner surface the projection crossed far from the OT crossing.
    Step 1: 939 addressed, all inside.
  - **Dump check:** the code as listed for the snapshot reproduces the reference. Stage 1 equals the line's fetch
    cache and stages 3-8 equal its outputs on TTbar 5.
  - **conifer JSON against XGBoost:** a largest margin difference of 1.9e-6, no decision flip (reported).
- **22:16 removed my own superseded outputs:** the old-layout dry-run export (21.8 MB) and the drivers of the stopped
  and one-off runs (`run_port_c/d/e.sh`). `run_port_a.sh` (the reference line) and `run_port_b.sh` (comparison,
  export, dump) reproduce package 1.
  - Disk: internal 17,214 MiB, WDMac 13,003 MiB (another agent wrote about 1.2 GB there meanwhile); swap 1.83 of
    3 GiB.
  - My outputs on WDMac: `br_gbl_port/` 156 MB (chain 113, dump 22, export 21) and the fetch caches, 54 MB.
- **Package 1 done;** interim handed back.

## Packages 2-7 (2026-11-26, 22:36-23:13 CST)

- **22:36 Payload.** `model.json` `set_pt` is now the four pT bins only (2.4, 3.8, 6.8, 15.0; the −1 key's 3.0 is gone);
  the manifest carries `file_prefix`. `install_payload.py` copies the payload files and the model reference into the
  work area's external data folder, md5 checked.
- **22:45 Core built, unit tests pass.** The C++ coefficient model reproduces the Python's model-made sets to below
  1e-6 relative in K, P and the covariance diagonal (500 final, 200 step-1 sets of `coef_model_reference.json`).
- **Thread-safety design chosen:** every reachable set (38,766 final, 1,488 step 1) is built once in the module
  constructor into an immutable map of `shared_ptr<const CoefSet>`; a key outside it is made locally per call, never
  stored, and counted by an atomic counter that the producer reports at the end of the job. No mutable shared state.
- **22:52 Core closure on TTbar 5 (100 events, 18,884 tracks, nano inputs):** every stage agrees on 100 % of the
  tracks (stage-1 slot lists and window counts, outer choices, pair type, check firing, stage-5 slots, top and second
  choices, the winner); kept clusters 100 % on every surface; parameters at most 2.2e-4 of the class core width at the
  99 % quantile (tolerance 1 %); post residuals within 0.0004 µm; no set made on the fly. Pass.
- **23:00 MVA export (helper agent):** today's _BRGBL models (six-output network and correction network, seed 4 by
  validation loss; the clean trees' head 0) as JSON; numpy-from-JSON equals the torch and XGBoost evaluations exactly.
  Labelled TEST: trained on the pre-fix chain.
- **23:12 MVA closure at core level:** at least 99.99 % of tracks within 1 % of each output's spread (tolerance 99 %);
  one or two tracks differ (near ties). Pass.
- **Configuration test** (`test/testBRGBLConfig.py`): passes. It found the SmartPixels injector rewiring the BR-GBL
  producer onto the refit's tracks; fixed by protecting the type.
- **Not done:** the cmsRun closure (package 4's cmsRun leg, including the cluster table's byte identity with the
  shared position function): swap 4.1 of 5.1 GiB and internal 14,887 MiB before it, so a job of up to 8.5 GB could
  take internal below the floor. Held for the coordinator.
- **Commits** (local, `smartpixels-phase3-brgbl`): 8d2559ae466 (new files), 094961b5fda (build files, dictionaries),
  0fb6feed4f7 (shared position function), 75fe90d8416 (injector), 1ccdeeaf261 (nano wiring).

## cmsRun closure, first attempt (2026-11-26, 23:16-23:24 CST): stopped by the disk guard

- **23:16** Before the job: internal 14,905 MiB, swap 4.16 of 5.1 GiB. Configuration
  `/work/quant_dev/cfg/brgblclosure_dev/study_AAAA_cfg.py` (the pilot's `make_cfgs.py`: study tier +
  `@SPBRGBL` + `@SPActiveLayersAAAA`, RegeneratedGS TTbar file 5, 100 events, 4 threads), run through the lane
  (`ops/spheavy`, job `20261127T051729Z-brgbl-closure-91289`).
- **23:23** The guard stopped cmsRun at internal 12,753 MiB (below 12,288 + 1,024) after 14 events in 6 min 17 s:
  cmsRun peak RSS 8.39 GB, 35 % CPU. macOS grew swap from 5.1 to 7.0 GiB (6.35 used), which took the 2.2 GB. The
  output was 95 MB, now removed.
- **23:24** Internal 12,738 MiB. Nothing else runs from me. Waiting for the coordinator.
- Committed meanwhile: be27781152b (`doc/BRGBL`). Written, not built, not committed: the unit tests of the pair
  ranker's rows and of a track without clusters; the set-number guard (refuses a width that cannot hold the reachable
  sets plus the all-ones code; default 16).

## cmsRun closure at 1 thread (2026-11-26, 23:28-23:49 CST)

- **Job:** `/work/quant_dev/cfg/brgblclosure1t_dev/study_AAAA_cfg.py` (the pilot's recipe, study tier + `@SPBRGBL`,
  RegeneratedGS TTbar file 5, 100 events, 1 thread), lane job `20261127T052846Z-brgbl-closure-1t-5450`: rc 0,
  1,074 s, peak RSS 5.1 GB; internal never below 13,312 MiB. Output on WDMac
  `br_gbl_port/closure_cmssw/ttbar_f05_brgbl_1t.root` (870 MB); built code: commit 1ccdeeaf261 plus nothing.
- **Cluster table byte identity (shared position function): PASS.** `compare_nano.py` against canon_v5 TTbar 5 (same
  input file, events and recipe, made with the code before the change), paired by event: the 44 `L1TSmartPixelsCluster`
  columns and its count identical, `L1TTrack` (69 columns) and `L1TExtTrack` identical. 82 other columns differ and 34
  are new, all in the seedless refit's tables (`L1TSmartPixels{,Ext}Track`, `...RefitHit`): the refit code changed
  since canon_v5 (2026-10-21); the configuration test shows every pre-existing module configured identically with and
  without `@SPBRGBL`.
- **BR-GBL tables against the reference** (`cmsswcmp.py`; 18,884 tracks, the same tracks):
  - stages: 99.78-100 % (the winner 99.74 %, inner window counts 99.78 %); kept clusters 99.70-99.97 % per surface;
    the TTTrack's covariance diagonal equals the kept set's variances on every fitted track;
  - parameters, |CMSSW - Python| / class core width, 68 / 99 %: d0, 1/R, phi0 within target in every class; z0
    prompt 0.50 / 4.2 %, b/c 0.64 / 8.5 %, displaced 0.03 / 0.24 %; tanL prompt 0.38 / 2.2 %, b/c 0.47 / 4.0 %;
  - MVA outputs within 1 % of the spread: 92-97 % of tracks (target 99 %).
- **Cause, traced:** the reference read the nano's cluster `globalZ`, `globalClusterPhi` and `globalClusterCotTheta`
  at 16 mantissa bits (`SmartPixelsNanoPrecision.h`), the producer reads them at full precision (ruled). The core
  harness on the same nano agrees with the reference to 1e-5 of the core widths; the producer against the core harness
  on the same events differs by a median 0.23 um in z0 (99 %: 4.6 um), the order of a 16-bit z step, and by much less
  in d0, 1/R and phi0. Not a C++ defect; by the letter of 4c-4d the b/c z0 99 % point and the MVA agreement are
  beyond their tolerances, whose premise (the same inputs) this leg does not meet. For the coordinator.

## Invalid coefficient sets (2026-11-26, 23:50-23:58 CST)

- **The check:** `export_cmssw.py validity` and `setcheck.py` require P positive definite and every set variance
  positive. They find 4 invalid final sets, all model-computed, and no invalid step-1 set. The 4 share the key
  (|eta| bin 10, pT bin 0, z0 class 7) and have the patterns ID3 (z0 variance negative), ID1+ID3, ID2+ID3 and
  ID1+ID2+ID3 (P not positive definite). The manifest lists them under `sets.invalid_final`.
- **Tracks of the 13 role files that address them:** 0 of 193,276. That covers the kept pattern, every base fit
  and step 1. The count is exact here, because the 4 sets are disc-only and so carry no ladder bits.
- **Proposed rule** (the same in Python and C++, no throw): an invalid set is never used.
  - Step 1 with an invalid set: no fit (n = 0, chi2 -1).
  - A combination whose base set, or whose own pattern's set, is invalid: unavailable.
  - No combination available: the OT parameters, with a status bit.
  - It changes no result on the role files. The C++ implements it in the fix batch; the Python reference waits for
    the rule to be accepted.

## Rulings of 2026-11-27 (about 00:55 CST)

- **The cmsRun closure's z0, tanL and MVA shortfall: accepted, MINOR.** The tolerances are judged on the core-level
  closure (both sides read the nano's inputs); the cmsRun numbers are reported beside them, labelled "inputs differ:
  16-bit nano vs full precision". No like-for-like rerun, no precision change. Written into the plan's 4c.
- **The invalid-set rule: accepted as proposed;** implemented in the Python reference as the port line's switch
  `avoid_invalid` (`fixchain.py`: `set_valid`, `valid_tracks`, `final_fit_all`, `run_file`); the copy before the change
  is `br_gbl_port/fixchain_before_invalid_rule.py` on WDMac.
- **00:57 Check:** the port line re-run with the rule on TTbar 5 (`invalid_rule_check.py`) gives every output array
  identical to the stored line output, no track avoided (18,884 tracks); with `setcheck.py`'s exact count of 0 on the
  13 role files, the rule changes nothing there.

## Round 2: the review fix batch (2026-11-27, 00:00-02:40 CST)

- **Commits:** 21 local commits 75fd1a14229 .. 61de2a0e88a on `smartpixels-phase3-brgbl` (a helper agent; list in the
  hand-back). The 7 MATERIAL findings, the comment rule, Minor 1-3, 7-10, 12, 14-22 and NITs 2-5, 9, 12-14, the
  invalid-set rule; the payload's MVA files and word layout re-exported (`raw_f32` gone, `start_0p01`/`start_0p1`,
  `rounding`, set number 16 bits with the reserved 2).
- **Unit tests:** 18 cases, 899 assertions, pass. **Configuration test:** passes (also in runtests now).
- **Core closure (TTbar 5, the nano's inputs on both sides):** every stage 100 %, kept clusters 100 % on every surface,
  parameters at most 7.7e-5 (68 %) and 2.2e-4 (99 %) of the class core width; MVA outputs at least 99.989 % of tracks
  within 1 % of their spread. Identical to before the batch; the invalid-set rule changes nothing.
- **cmsRun closure on the fixed code** (lane job `brgbl-closure-fixed`, 1 thread, 100 events, 768 s, 5.1 GB; output
  `br_gbl_port/closure_cmssw/ttbar_f05_brgbl_fixed.root`), "inputs differ: 16-bit nano vs full precision": the same
  numbers as the pre-batch cmsRun (stages 99.74-100 %, kept clusters 99.70-99.97 %, z0 prompt 0.50 / 4.2 %, b/c
  0.64 / 8.5 %, MVA outputs 92-97 % within 1 %). Cluster table and OT tracks still byte-identical to canon_v5. Set
  number: the "no set" code on the 291 unfitted tracks only, the number itself on every fitted track, none out of range
  at 16 bits.
