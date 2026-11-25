# Resume notes: shared network for the seven track MVAs (written 2026-11-22 17:22 CST)

> Plain names since 2026-11-25; see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`.

Write-up (interim): `~/smartpixels/doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md`. Outputs:
`/Volumes/WDMac/smartpixels_scratch/track_mva_shared_network/` (OUT). Code: this folder. Python:
`/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python`. Machine rules: one job at a time, at most
3 threads, peak below 1.4 GB (guard.py kills above), `df -m /` >= 12 GB before each job, nothing deleted, no lane.

## Done (AAAA)
- Step 1: the tree baselines reproduced exactly (`OUT/repro_AAAA.json`, 0 difference). The teacher outputs
  (`OUT/cache/AAAA_teacher.npz`) and the clean-only refit (trial 0 = the tree study's to 2e-9) are checked too.
- Cache: `OUT/cache/AAAA.npz` (build_cache.py, with the title truth screen).
- Recipe r2, fixed on validation 09:28: loss weights clean 16, d0 6, 1/R 4, phi 4, tanL 2; a direct linear path from
  the nine variances; 80 passes, lr 3e-3; QAT 25 passes; two output sets. Recipe trials: `models/tune*`.
- Trainings in `OUT/models/<config>_seed<k>/` (record.json, preds.npz, states, export_qat*.json):
  - ladder without d0: `AAAA_alpha_beta_sets_s{1500,3000,6000,12000}_d0none_hall_r2`, 5 seeds;
  - d0 pair late (the RULED BASELINE): `..._d0late_hall_r2`, 5 seeds;
  - six-only: `..._d0none_hsix_r2`, 5 seeds; window as input: `..._winput_s3000...`;
  - separate networks: `AAAA_sep_{eq3000,full3000}_<mva>_r2`, 3 seeds;
  - angle variants: `AAAA_{none,alpha,beta}_sets_s{6000,12000}_d0none_hall_r2`, 5 seeds.
- Evaluations: `OUT/eval_AAAA.json` (interim, 17:14), `OUT/posthoc_AAAA.json` (17:2x), `OUT/cost.json`, the
  clean-tree scan `OUT/cleantrees_AAAA/record.json` (+ test_<shape>_<window>.npy). The interim tables are
  `OUT/tables_AAAA_interim.md`.
- Superseded (not deleted): `models_superseded/` (the first recipe; the uncapped distillation, which was unstable
  because the trees' z0 log sigma reaches 14, i.e. 1 m; now capped at the window's residual cap).

## Running now (detached)
- `nohup bash run_cmds_frozen.sh OUT/logs/jobs_phaseE.txt > OUT/logs/phaseE.log` (runner pid 94367 at 17:18). Each
  line runs under guard.py; the guard log is `OUT/logs/guarded_runs.log`. When everything is finished the runner
  writes `OUT/logs/DONE_phaseE`.
- The queue, in order (about 95 jobs, about 35 s each; expected finish about 18:25 CST):
  1. cleantrees eta-scaled (50 / 25 trees with the learning rate × 100 / trees) -> `OUT/cleantrees_AAAA_eta/`;
  2. the six-output network (five resolution MVAs + start-radius, d0 pair late) with knowledge distillation,
     teacher share 0.5, 1, 0, at 4 sizes, 3 seeds: `..._d0late_hd0+z0+tanl+rinv+phi+start_kd{0.5,1,0}c_r2`;
  3. the five-output networks (no clean, no start): `..._d0none_hd0+z0+tanl+rinv+phi_kd0c_r2` (4 sizes) and
     `_kd0.5c_r2` (3000, 6000);
  4. the start-radius network alone with the d0 pair: `AAAA_startnet_{4x4x4,8x8x6,12x12x8,26x16x12}_r2`, 3 seeds;
  5. a private hidden layer for clean: `..._d0late_hall_ch8_r2` (3000, 6000);
  6. |d0| + d0 variance instead of the pair: `..._d0latevar_hall_r2` (3000, 6000);
  7. the start-radius gradient stopped at the shared layers: `..._d0late_hall_det_r2` (3000, 6000);
  8. evaluate.py, posthoc.py, combined.py (-> `OUT/combined_AAAA.json`), designs.py (-> `OUT/designs_AAAA.json`,
     `OUT/designs_AAAA.md`: the start-radius placements, five vs six outputs, the table of complete designs),
     write_tables.py (-> `OUT/tables_AAAA.md`, `OUT/tables2_AAAA.md`), marker.py (-> `OUT/logs/DONE_phaseE`).
- If the runner died: see which `models/<name>/record.json` exist (train.py skips done runs). Then rerun the rest
  with `nohup bash run_cmds_frozen.sh <jobfile> > <log> 2>&1 < /dev/null &` from this folder, with the remaining
  lines.
- Do not edit run_cmds.sh / run_cmds_frozen.sh while a runner executes it: bash breaks.

## Interim findings already in the write-up (17:25)
- The clean output is the blocker (prompt AUC -0.011..-0.028, efficiency -0.05..-0.12); with the d0 pair late, 6,072 at
  8 and 6 bits pass the criterion (float fails); the shared layers leak a little (about -0.03 in the clean efficiency for
  0.1-1 mm particles, start output in the joint training against six-only; a tenth of the trees' trap).

## Still to do after the queue
- The start-radius placement (c), trees on the common list + the d0 pair, exists from the other agent:
  `standard_retrain/start_models/start_finald0_alpha_beta_AAAA` (|d0| + |d0|/sigma), and `start_finald0abs_alpha_beta_AAAA`
  (|d0| beside the variance). Their test curves are stored (test_AAAA_alpha_beta_cumulative_S/S1.npy). Use them as the
  start-radius tree in the design table; evaluate with `evalcore.Eval.start_metrics` (re-predict the booster to check).
- The design table (all trees / all in one network / five-output network + clean tree + start tree / five-output
  network + clean tree + start network / six-output network + clean tree). Per design: the 13 comparisons against
  the seven present trees, the clean displaced-track check (unchanged if the clean trees are the present ones), and
  DSPs / LUTs / clocks (cost.py's cost(size, bits, n_in, n_bin, n_log, n_q=10 or 0, d0=...); trees at 12 LUTs per
  comparator, clocks depth + ceil(log2 trees) + 2).
- Questions to answer: five outputs alone vs five + start (the effect of the joint training); which design is best on
  performance and which on cost, without choosing.
- IAAA, AAII: not started (build_cache, repro, ladder, evaluate; about 25 min each).

## Pre-declared criteria (SHARED_NETWORK.md, "Pre-declared criterion")
- 13 comparisons (six MVAs × two windows in test information, plus the start-radius cumulative test loss).
- "Not worse" = none worse by more than 2 paired errors; "better" = not worse and at least one better.
- Per size and format, the best of the kept trials by the validation objective (the trial's own training loss on the
  validation events). Failed = non-finite; outlying = more than 0.05 above the median.
- Window form chosen on the six outputs' validation objective (amended 09:27).
- Under the ruled baseline the start-radius comparison is against its trees with the former inputs
  (start_present, 0.1176). From now on also against start_finald0 (the common list + the pair).

## File roles
- snet.py: env, paths, load_slim (per file; extras=True adds the 38 and the slots), load_cache.
- build_cache.py, repro.py, teacher.py, cleantrees.py.
- encoders.py (Mitchell log2 encoders; sentinel -> 0 with the attached bit), qmodel.py (SharedNet, fixed point),
  train.py (one config/seed; --d0 none|late|latevar, --start-detach, --distill, --clean-hidden, --heads, --trunk, --tag).
- evaluate.py (selection, metrics, comparisons, composites), posthoc.py (hybrid, displaced-specific check),
  combined.py (the combined design), report.py, report2.py, write_tables.py, cost.py, valcmp.py (validation only).
- guard.py, run_seq.sh, run_cmds.sh, run_cmds_frozen.sh (the running copy), marker.py.

## 2026-11-24 session (00:00-01:50 CST)
- Fixed combined.py (five-output configs have no start head; d0 cost only when used); combined/designs/tables rerun
  (phaseE2). designs_AAAA.md is complete.
- Augmentation and distillation: pre-declared in SHARED_NETWORK.md, results section "Augmentation and distillation
  from a larger network: results". New code: symcheck.py, symcheck2.py, symcheck3.py, choose_aug.py, nnteacher.py
  (loads THIS folder's train.py by path: the tree study's src/train.py shadows `import train`), augeval.py,
  augreport.py; train.py gained --aug-reflect (gated on symcheck), --aug-noise, --teacher, --distill-clean (names
  get _aug..., _T<teacher>[C]). run_after.sh chains a job file behind a DONE marker.
- Teachers: cache/AAAA_nnT256.npz (3 × trunk 256,64), cache/AAAA_nnE612.npz (the ten 6000/12000 ladder nets).
- Headline: six-output network + present clean trees, distilled from AAAA_nnE612 at 0.5, is not worse at every size
  and format (down to 1,554 mults at 6 bits). Reflection is not a symmetry (trkMVA1 asymmetric); noise: no gain.
- Still to do: IAAA, AAII; the FPGA build (doc-archive/fpga-build-scoping/SCOPING.md, its 8 open questions).

## 2026-11-24 afternoon session (16:28-16:45 CST)
- Found phaseE complete (DONE_phaseE, 18:34 on 11-22; combined/designs had failed and were rerun by the 00:00 session).
- Wrote the final write-up (SHARED_NETWORK.md: answer first; the table of complete designs with DSPs per time slice =
  1.93 x DSP multiplications, time slices per board at 12,288 DSPs, the start-radius forest at 12 parallel thresholds;
  the three start-radius placements; five vs six outputs; leak and remedies; clean output why; clean trees scan).
- New: designs_compact.py (reads designs_AAAA.json only) -> OUT/designs_compact_AAAA.md. Copy of the write-up before
  this edit: OUT/SHARED_NETWORK.before-final-2026-11-24.md.
- Remaining: IAAA, AAII (none started); remedies at 1,500 / 12,000; pruning; firmware.
- 2026-11-24 16:55: forests counted twice per time slice (two pipelines) in designs_compact.py and the write-up; network LUTs were already x1.93.

## 2026-11-24 17:40: the clean MVA's spare clocks (phaseG, detached)
- Rulings: clean stays trees; start-radius = the distilled output of the shared network; |d0| beside the d0 variance.
- Pre-declared in SHARED_NETWORK.md ("Using the clean MVA's spare clocks: pre-declared", 17:40).
- Queue `OUT/logs/jobs_phaseG.txt`, runner `run_cmds_frozenG.sh` -> `OUT/logs/phaseG.log`, marker `OUT/logs/DONE_phaseG`:
  1. cleantrees big (200x3, 400x3, 100x4, 200x4, 100x5) -> `OUT/cleantrees_AAAA_big/`;
  2. the ruled network `AAAA_alpha_beta_sets_s1500_d0latevar_hd0+z0+tanl+rinv+phi+start_kd0.5c_r2`, 5 seeds;
  3. netfeatures.py (chosen trial, qat8) -> `cache/AAAA_netout_qat8.npz`, `cache/AAAA_nethid_qat8.npz`;
  4. stacked cleantrees -> `OUT/cleantrees_AAAA_stackout/`, `_stackhid/`;
  5. cleaneval.py -> `OUT/cleaneval_AAAA.{json,md}` (the one table).
- If it died: rerun the remaining lines with `nohup bash run_cmds_frozenG.sh <jobfile> > <log> 2>&1 < /dev/null &`.
- 17:48 phaseG done (DONE_phaseG, no failure). Results written into SHARED_NETWORK.md ("Using the clean MVA's spare clocks: results"); table OUT/cleaneval_AAAA.md. Nothing queued.

## 2026-11-24 18:20: the ruled design in other scenarios (phaseH, detached)
- Pre-declared in SHARED_NETWORK.md ("The ruled design in the other detector scenarios: pre-declared", 18:15).
- Queue OUT/logs/jobs_phaseH.txt (runner run_cmds_frozenH.sh, log phaseH.log): scenario_eval AAAA (check), then IAAA and AAII: build_cache (alpha_beta only: OUT is at 2.7 of 3 GB), repro, teacher, 5 seeds of the ruled network, cleantrees 100x4 (tag big4), scenario_eval -> OUT/scenario_<scen>.{md,json}; markers OUT/logs/DONE_scen_<scen>.
- AAAI, IAAI, IIAA not queued: about 95 MB per scenario would pass the 3 GB output limit.
- 19:00 phaseH done (DONE_scen_AAAA, _IAAA, _AAII; no failure; repro and teacher exact for IAAA, AAII). Results: OUT/scenario_{AAAA,IAAA,AAII}.md; Final block at the top of SHARED_NETWORK.md (ruled design: AAAA passes float/8 bits, fails 6 bits on displaced z0; IAAA fails prompt d0 in all formats; AAII passes all, better on d0 and 1/R).
- Costs now in per-copy units (designs_percopy.py -> OUT/designs_percopy_AAAA.md); per-time-slice figures marked superseded; DSPs/units per board: br-gbl/TRAINING_STUDY.md 'Final resource tables'.
- OUT is at 2.9 GB of 3: AAAI, IAAI, IIAA not run (about 0.1 GB each). Nothing queued.

## 2026-11-24 19:10: phaseI (output cap raised to 4 GB by the coordinator)
- Queue OUT/logs/jobs_phaseI.txt (runner run_cmds_frozenI.sh, log phaseI.log): AAAI, IAAI, IIAA with the ruled design at 8 bits (+ float), clean 100x3 / 100x4, scenario_eval -> OUT/scenario_<scen>.md, markers DONE_scen_<scen>; then IAAA at size 3000 (8 bits) -> OUT/scenario_IAAA_s3000.md, marker DONE_iaaa_s3000.
- AAAA 6-bit failure recorded as found; the ensemble teacher is not rerun unless the physicist asks.
- phaseI done (all markers; repro and teacher exact for AAAI, IAAI, IIAA; peak 1.05 GB; OUT 3.1 GB of 4). AAAI passes at 8 bits; IAAI fails prompt d0; IIAA fails prompt d0 and 1/R; IAAA at 3,156 mults: d0 prompt -0.0019 at 8 bits (still fails), -0.0014 float (passes). Written into the Final block and the scenario results section. Nothing queued.

## 2026-11-24 21:00-: regressing the five track parameters (physicist's question of 2026-11-24)
- Plan (pre-declared 21:30, amended 21:37 before any test result): `REG_PLAN.md` in this folder; write-up section
  "Regressing the five track parameters" in SHARED_NETWORK.md. Outputs: OUTR = `/Volumes/WDMac/smartpixels_scratch/
  track_mva_param_regression/` (kept out of OUT, which is near its cap).
- Code (all new, `reg_*.py`): reg_brgbl_features.py (the BR-GBL chain, top choice, on all 13 files; checks equal the
  stored test choices and estimates exactly) -> OUTR/brgbl/; reg_join.py (cache tracks <-> BR-GBL rows by run, lumi,
  event, track) -> OUTR/join_AAAA.npz; reg_guard.py (titles, refuse_truth_inputs with family "canonical", name screen);
  reg_trunk.py (the ruled network's trunk, 8-bit trial seed 3 and its float state) -> OUTR/trunk_*.npz; reg_data.py
  (blocks, targets, sigma, roles; patches encoders.kind_of / validity_of in-process); reg_train.py (modes sep, frozen,
  ksep); reg_joint.py (joint 11-output form, Kalman base); reg_recipe.py (validation check); reg_eval.py (trial choice,
  per-category metrics, paired bootstrap) -> OUTR/reg_eval.json; reg_report.py -> OUTR/reg_tables.md; reg_six.py (13
  comparisons of the joint form) -> OUTR/six_check.{json,md}; reg_cost.py -> OUTR/cost.{json,md}; reg_word.py (192-bit
  word) -> OUTR/word_check.{json,md}; run_reg.sh (runner; a copy runs from OUTR/logs).
- Queue: OUTR/logs/jobs_reg1.txt (55 trainings), log OUTR/logs/reg1.log, marker jobs_reg1.txt.DONE. Train.py skips
  done runs (record.json), so a dead runner restarts with the same job file.
- After the queue: reg_eval.py, reg_report.py, reg_six.py, reg_cost.py, reg_word.py (one at a time, under guard.py).
- 21:55 queue done (55 trainings, none killed; one earlier dry run killed at 1.44 GB before the loader was slimmed).
  22:00 reg_eval, reg_report, reg_six, reg_cost, reg_word run. 22:10 write-up section in SHARED_NETWORK.md complete
  (answer first, tables, six-output check, cost, output word, choices). Nothing queued.

## 2026-11-24 22:30-23:59: track MVAs_BRGBL (physicist's "red flag" ruling; postfixes _BRGBL / _seedlessRefit / _OT / _OTextended)
- Plan BRGBL_MVA_PLAN.md (22:36; follow-ups 23:14, 23:26, reference 23:47). Write-up: SHARED_NETWORK.md section
  "Track MVAs_BRGBL" (after the Final block); existing headings/table labels relabelled _seedlessRefit (labels only).
- Code: brgbl_chain.py (recommended selection d3_n50c, inner top, second or skip, price 100; checks equal the price study's stored
  choices/combinations), brgbl_inputs.py (common list_BRGBL), brgbl_trees.py, brgbl_net.py (11 outputs; --corr-hidden,
  --corr-block, --corr-detach, --six-only), brgbl_eval.py, brgbl_report.py, brgbl_mva.py (one command per scenario),
  coop_guard.sh (waits for the heavy lane, <= 6 s for the other agents' light jobs), run_brgbl.sh.
- Outputs: /Volumes/WDMac/smartpixels_scratch/track_mva_brgbl/ (chain/, cache/, trees/, models/, models_sep/, eval_*.json,
  tables_*.md, logs/ with jobs_brgbl{1..4}.txt + .DONE).
- Result: no single joint form passes both parts on test at 8 bits; six-only at 1,554 fails (prompt 1/R, start);
  declared joint (1,500) six + separate 16x16 corrections pass both on test (3,442 mults). Nothing queued.
