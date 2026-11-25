# RESUME: standard track MVAs (seven) — state at 2026-11-22, 18:01 CST: ALL DONE

Results and rulings: `../standard_retrain.md` (the INTERIM section at the top is the newest).
Plan and pre-declared criteria: `../PLAN.md`, section "Standard track MVAs: retraining with the confirmed inputs".

## Pre-declared criteria (unchanged)
- **Material:** an MVA worse than its present inputs by more than 2 paired event-bootstrap errors (test information
  for the six; test loss for the start-radius MVA).
- If it fires, diagnose which removed input carries the loss and continue. Nothing is added to the common list without
  the physicist's ruling.

## Final input lists (physicist, 2026-11-22)
- **The six track-quality MVAs:** the common final list. That is the confirmed new list plus the five final variances
  of the refitted track. It has 81 inputs with both angles (72 one angle, 63 none). Code:
  `standard_retrain.py:new_features(..., final=True)`.
- **The start-radius MVA:** the common final list plus |d0| and |d0| / σ(d0) (`standard_retrain_start.py`,
  `Inputs(kind="final_d0")`), plus ln R in its cumulative form.
- **Pooled forms closed:** one set of models per detector scenario.

## Done (outputs under /Volumes/WDMac/smartpixels_scratch/standard_retrain/)
- Inputs:
  - `inputs/` (66 files);
  - `inputs_geocross/` (AAAA, IIAA);
  - `inputs_finalcov/` (66 files, the nano's final covariance diagonal).
- **Six MVAs**, all models in `models/`:
  - the 38-input baseline;
  - the new list;
  - the final list in four variants;
  - the final list without the d0 variance;
  - the final list at 3x;
  - the pooled forms.
  - Report: `report_final/` (`results.json`, `tables_final.md`), copied to `standard_retrain/tables_final.md`.
- **Start-radius MVA:** `start_models/`.
  - Present inputs, common list in four variants, 3x, and pooled forms.
  - Report: `start_report_final/` (`start_results.json`, `start_tables.md`).
  - Diagnosis: `start_diagnosis.json`.
- Diagnostics:
  - `d0pair_diagnosis.json` (d0 pair in the six: the trap);
  - `diagnosis_phi/` (the φ single-track instability);
  - `diagnosis_ldr_terms/`, `diagnosis_finalcov/`.

## Finished at 17:47 CST (rc 0, peak 2.4 GB; free disk 23,558 MB, swap 1,614 MB)
- **Lane job `std-retrain-start-own-list`** (lane launcher pid 87663, python pid 87864).
- It trains the start-radius MVA's own list: `start_finald0_{alpha_beta,none,alpha,beta}_<scen>` and
  `start_finald0abs_alpha_beta_<scen>` for AAAA, AAAI, IAAA, AAII, IAAI, IIAA (30 models; 13 done at 17:17).
- **Log:** `logs/start_own.log`. It ends with the line "lane job ended rc N; free MB ..." (the done marker), written
  by the launching shell.
- **Output:** `start_models/start_finald0*_*/` (`record.json` = a finished model).
- Peak about 1.4-2.8 GB, hence the lane.

## Remains
1. (done: 30 models) Wait for the done marker (or check `ls start_models/start_finald0*/record.json | wc -l` == 30).
   - If the job died, relaunch. Finished models are skipped. From `/Users/nmangane/smartpixels/ngtagger-train`, with
     the 30 model names as in the job:
     `ops/spheavy run --name std-retrain-start-own-list --kind tagger --repo /Users/nmangane/smartpixels/ngtagger-train-twolayer --frozen --tree src/ngtagger --tree eval_refitq --prereg @<prereg> -- env NTHREAD=6 bash eval_refitq/tagger_sp/standard_retrain.sh start <models>`
   - Model names: `start_finald0_<v>_<s>` for v in alpha_beta, none, alpha, beta; and `start_finald0abs_alpha_beta_<s>`.
2. (done 18:00, rc 0, peak 1.3 GB: start_report_own/) the start-radius report, in the lane, detached (nohup), log `logs/start_report_own.log`, done marker "REPORT DONE rc". Peak about 1.5 GB, so the lane. It writes `own_vs_present`,
   `own_vs_common`, `d0abs_and_variance_vs_pair` and `own_variant_vs_none` with paired errors:
   `bash eval_refitq/tagger_sp/standard_retrain.sh start_report /Volumes/WDMac/smartpixels_scratch/standard_retrain/start_report_own`
   (from `/Users/nmangane/smartpixels/ngtagger-train-twolayer`).
3. (done) Replace the INTERIM table in `../standard_retrain.md` with the paired results:
   - the gap closed per scenario and form;
   - the |d0| + variance test;
   - update the "downstream changes" list: the d0 pair as two extra inputs for the start-radius MVA only.
4. (done 18:01) Hand back briefly to the coordinator. Nothing remains.

## Code and commits
- Worktree: `/Users/nmangane/smartpixels/ngtagger-train-twolayer`, branch `twolayer-heads`. Local commits only,
  nothing pushed.
- Commits: 716148a, 7cb7b66, 4cd91dd, 4945552, f019f8b, ef07e79, 0972e6c, f68b41d, af42154, 22838f2, 4e21bf2.
- Trailer: `Assisted-by: Claude Opus 5.5`.
- Files: `eval_refitq/tagger_sp/standard_retrain{,_report,_start,_start_diag,_d0pair_diag}.py`,
  `standard_retrain.sh`, `eval_refitq/spixbits/standard_inputs.{py,sh}`.

## Rules in force
- Jobs above 1.5 GB go through the lane; read `df -m /` before each job and stop below 12 GB.
- No lane job above 3 GB while another training of mine runs.
- Nothing deleted; dry runs named `_dry`.
- Never TTbar files 4 or 6. Documents local only. No CMSSW changes.
