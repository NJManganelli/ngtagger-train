# spixbits study: resume file (kept current)

**2026-11-18 04:45 CST. The three 6-bit points from 4/7/4/4 (x, SmartPixels beta, SmartPixels alpha) are DONE and reported
(all equal 4/7/4/4 within errors; three existing input sets; everything stored to add the fourth set without the scan part).
NOTHING OF MINE IS RUNNING OR QUEUED; driver ended normally 04:38. Scan from 4/7/4/4: 6 of 14 points done; 8 intermediate
points unrun until the physicist asks. A plot fault of mine (five markers, six input sets after commit 6f3182b) stopped the
driver at 00:45; fixed in 7ad111f. STILL WAITING for the physicist's answer on the fourth tagger input set (candidates + track
MVA outputs) and the reduced-form start-radius heads per quantization scenario: do not start them. Rule learned: run the full
tagger analysis (with its PDF) once after any change to common.VARIANTS or analyze.STEPS before a driver uses it.**

**2026-11-17 21:50 CST. NOTHING OF MINE IS RUNNING OR QUEUED. Done and reported today: first 1D scan (22 points, final report);
scan from 4/7/4/4: preparation + three top points (x, beta, alpha float: no change against 4/7/4/4), then PAUSED 20:40 on the
physicist's word (driver stopped; 11 intermediate points not run); start-radius head steps 1 and 2 (results/displacement/
start_radius_head.md); outer-tracker-only d0 entries (fixed points); angles note with the computational-impact section
(results/ptcap/angles_impact.md); pre-merge review follow-up; rename "implemented now" -> "unquantized, no cluster limit"
(display text only; internal keys unchanged).
WAITING FOR THE COORDINATOR:
 (1) the truth dump (another agent) to be through in the lane; THEN run one intermediate point each from 4/7/4/4 with the three
     existing input sets: `nohup bash eval_refitq/tagger_sp/scan_1d_from4744.sh y7_up_x_6b y7_up_beta_6b y7_up_alpha_6b`
     (the driver accepts point names; preparation is done; rerun-safe). Do not queue scan points before the truth dump is through.
 (2) the physicist's answer on the fourth tagger input set = candidates + track MVA outputs (six track-quality heads + start-radius
     low/median/high, cumulative form; reduced form without per-surface inputs in quantization scenarios) and on the plan for
     start-radius heads per quantization scenario (about 7 h). The variant "candheads" committed in 6f3182b (candidates +
     track-quality heads only) is NOT to be run as it is; redefine after the answer.
Standing rules added today: runs peaking above 1.5 GB go through the lane whatever their length; after a finished lane job of
mine is checked I may `chmod -R u+w <job>/copy && rm -rf <job>/copy` (that directory only; manifest.json, tree.patch,
untracked.tar.gz stay; never a running or queued job; never Time Machine snapshots); warn main below 15 GB internal disk (15 GB
now); never join study tier to slim tier by (run, lumi, event); pair finder paused; displacement head: no redesign beyond the
start-radius steps asked; new commits only on spixbits (no history rewriting; a slides agent quotes hashes); final hand-back by
SubagentHandback only when everything asked is finished.**

**2026-11-17 12:05 CST. First 1D scan (22 points) DONE and its final report sent. RUNNING: the second scan, from 4/7/4/4
(14 new scenarios y7_up_*): driver `nohup bash eval_refitq/tagger_sp/scan_1d_from4744.sh` started 10:10 from the worktree root
(log logs/tagger_scan_1d_from4744.log; rerun-safe: start the same command again). First a preparation lane job
(from4744_prep.py: scan p4 on the five scan files -> WDMac spixbits/prompt_tracks_v4; parametrization ->
doc-archive/.../parametrization/prompt_v2_from4744; markers checks/from4744_prep/), then per point as the first scan with
TAGGER_SP_PARAM_DIR set. Results file results/ptcap/tagger_1d_scan_from_4744_prompt.md. REPORTS OWED to main: after the three
top points (x, beta, alpha float at y = 7), then at the end; before quoting, read the parametrization's closure report
(checks/param_closure_p4_*.json). Warn main below 15 GB internal disk (18 GB now). Pair finder PAUSED (no work). Displacement
head: no redesign. spixbits merged into origin/main at 5c5e04e by the coordinator; new commits only on spixbits (now 53001ef);
do not touch the local main checkout. Final hand-back by SubagentHandback only when everything is finished.**

**2026-11-15 15:25 CST. Stages A, B, the ln r test and C are DONE and reported to main (C's report sent 15:25). RUNNING: the
upward 1D scan in the tagger, 22 points, driver `nohup bash eval_refitq/tagger_sp/scan_1d.sh` started 15:12 from the worktree
root (log logs/tagger_scan_1d.log; rerun-safe: start the same command again; a finished point is skipped). Results file
doc-archive/spix-bits-refit-study/results/ptcap/tagger_1d_scan_prompt.md is rewritten after every point. REPORTS OWED to main:
after the first three y points (table b efficiency against y bits), after the four end points, at the end; warn main if the
internal disk falls below 15 GB (the driver logs a WARNING line). Do not rewrite history on spixbits (a slides agent quotes
commit hashes). The displacement-head design is under review with the physicist: no redesign. Final hand-back by
SubagentHandback only when everything is finished.
Documents: results/displacement/displacement_heads_v2.md (A + ln r test), displacement_heads_per_quantization.md (B),
l1-flow-bphys-study/results/pair_finder_first_step.md (C).**

**2026-11-14 20:02 CST. STAGE B STOPPED BY THE 12 GB RULE at 19:56-19:59 (internal 11.8 GB free; swap grew to 9.2 GB with three
scan workers). 16 of 45 prompt units done (prompt_tracks_v3), extended not started, heads not started. Reported to main; DO NOT
relaunch until told. Relaunch = the same lane command (logs/displacement_q_lane.log), perhaps with --workers 2; finished units
are skipped.**

**2026-11-14 19:50 CST. STAGE A REPORTED to main (tagger gain of the first version did not survive; B = heads only). STAGE B
lane job running since 19:40. AFTER B AND C (coordinator, added): "stage D" = the direct test: first-version class
probabilities WITHOUT ln r as tagger inputs (implemented now, prompt, AAAA/AAAI/IAAA, same policy, paired errors); the first
version's jet caches are in .../implemented_now_refheads_enlarged/cache_jets_displacement_v1/. No class boundary inside the
first surface (physicist's call, pending). Internal disk: stop and report if a stage would cross 12 GB.**

**2026-11-14 18:40 CST. NEW TASK FROM THE COORDINATOR (physicist's go): displacement-head follow-ups, three stages, report after
each (SendMessage to main; final hand-back by SubagentHandback at the very end only).
STAGE A (second version of the displacement heads) IN PROGRESS:
 - A0 done: the screen's failures are the output-ReLU all-zero jets (uniform output 0.125), same level in every input set
   (96/150 against 53/70, p = 0.09): nothing to fix.
 - A1-A4 done: eval_refitq/spixbits/displacement.py (shared definitions), displacement_heads.py (second version only; control
   without per-surface inputs), models in scratch_local/spixbits/displacement_heads/<collection>/models_v2/, prompt ones +
   displacement.py shipped to parametrization/prompt_v2/heads/displacement_v2/ (quant_shift checks the sha of displacement.py).
   Heads result: v2 = v1 for displaced-against-prompt; per-surface inputs help only to say WHERE (log loss among displaced).
   Write-up: doc-archive/.../results/displacement/displacement_heads_v2.md (section 5 still TAGGER_SECTION).
 - A5 RUNNING: lane job 20261115T002138Z-tagger-prompt-displacement-v2 (started 18:21 CST, normal Docker check), in
   .../tagger_slimtier_prompt/implemented_now_refheads_enlarged/ with TAGGER_VARIANTS="baseline track trackmva trackrange
   trackrangep" (trackrange = + radius range; trackrangep = + range and class probabilities; none for IIII). First version's
   jet caches kept in cache_jets_displacement_v1/, its results in results_ttbar_displacement_v1/. After it: fill section 5,
   finish the bit-identity check of the 39 unchanged inputs on all files (new caches against cache_jets_displacement_v1),
   report A to main. If the job died: relaunch the same command (rerun-safe), line in logs/tagger_displacement_v2_lane.log.
STAGE B QUEUED 18:37 CST behind the tagger run: lane job spixbits-displacement-heads-q (displacement_q_run.py: ext_scan p3
 and x3 -> WDMac spixbits/prompt_tracks_v3, ext_v3; then displacement_heads_q.py train, report -> scratch_local/spixbits/
 displacement_heads_q/<collection>/; log logs/displacement_q_lane.log, logs/displacement_q_*.log). Rerun-safe (same command).
STAGE C CODE READY, NOT RUN: pair_finder.py (heads | pairs | analyze), to launch through the lane as
 `python eval_refitq/spixbits/displacement_run.py --script pair_finder.py --steps heads pairs analyze` after B's job.
 Bit-identity of the 39 unchanged tagger inputs: done on all 355 files against the first version's caches (identical;
 checks/tagger_displacement_v2_unchanged_inputs.json).
(earlier note, superseded) STAGE B (displacement heads per quantization scenario) NOT STARTED. Finding: the stored scans keep no per-surface quantities
 (only a, inputs, n_wrong_hits), and the replay record has |pull| x / y / one angle and window multiplicity per accepted hit but
 no signed residuals and no second angle pull -> B needs a rerun of the first-pass scenarios with per-surface output and a
 replay-reproducible input list (reference = "implemented now" from the replay). The tagger step of B would also need the
 per-surface inputs in the parametrization (they are not): say so in the report of A.
STAGE C (pair algorithm, first step; design doc-archive/l1-flow-bphys-study/DESIGN_displaced_pair_finder.md) NOT STARTED.**

**2026-11-14 12:55 CST. DISPLACEMENT HEADS TASK DONE; NOTHING IS RUNNING. (1) checks passed; (2) heads trained on both
collections (displacement_heads.py; scratch_local/spixbits/displacement_heads/<collection>/; prompt models shipped to
parametrization/prompt_v2/heads/displacement/); (3) tagger with a fourth input set "+ displacement heads" in run 1's folder
(run 1's trainings reused; its original results in results_ttbar_first_pass/): b efficiency at 10 % light fake rate +0.050 ±
0.012 (AAAA), +0.032 ± 0.009 (AAAI), +0.019 ± 0.018 (IAAA) over the set with heads; IIII has only 2 kept trials. Also:
analyze.py --paired-with (paired errors of the first pass added to results/ptcap/tagger_first_pass_prompt.md); label
"+ track-quality heads" on the prompt collection; TAGGER_VARIANTS in run_all.sh. Write-up:
doc-archive/spix-bits-refit-study/results/displacement/displacement_heads.md. Final report sent to the coordinator. Still
waiting for the physicist: candidates left as today (control), second pass, H->tautau.**

**2026-11-14 10:15 local. FIRST PASS OF THE JET-TAGGER RETRAINING DONE (23:14 -> 10:02, seven runs, all exit 0, no restart).
NOTHING IS RUNNING. Results: doc-archive/spix-bits-refit-study/results/ptcap/tagger_first_pass_prompt.md (tables: every
quantization scenario against "implemented now"; reading; measured times), numbers in checks/tagger_first_pass_summary.json,
per-run outputs in /Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt/<run>/results_ttbar/. End-of-pass report sent to
the coordinator. Open with the physicist: candidates' dxy / z0 re-derived or left as today (the left-as-today control is not
run); H->tautau; a second pass (run sheet).**

**2026-11-13 23:20 local. FIRST PASS OF THE JET-TAGGER RETRAINING (prompt collection) RUNNING since 23:14: driver
`eval_refitq/tagger_sp/first_pass.sh` (nohup, not a lane job; code 7229b4c), log logs/tagger_first_pass.log; each run is a
lane job writing to /Volumes/WDMac/smartpixels_scratch/tagger_slimtier_prompt/<folder>/ (logs/run.log, results_ttbar/),
lane output in .../tagger_slimtier_prompt/lane_<folder>.log. Seven runs in order: implemented_now_refheads_enlarged (~01:45),
implemented_now (~02:45), alloc_4444 / alloc_6604 / alloc_6622 / alloc_5533 / network_float _qheads_enlarged_reencoded
(~05:10, 07:35, 10:00, 12:25, 14:50). Restart (finished runs are skipped):
    cd ~/smartpixels/ngtagger-train-spixbits && nohup bash eval_refitq/tagger_sp/first_pass.sh > /dev/null 2>&1 &
The driver waits for WDMac / the SD card and retries a failed run; it STOPS on < 12 GB internal disk, 6 failures, or a tagger
training with no kept trial (exit 3): then report to the coordinator, do not work around.
RUN 1 DONE 00:52 (1 h 38 min, exit 0; analysis ran on the prompt chain; report sent 00:58). Revised ends: run 2 ~01:35, then
~03:20, 05:05, 06:50, 08:35, 10:20. Headline of run 1 (b eff at 10 % light fake rate, SmartPixels - IIII): candidates only
+0.384 / +0.372 / +0.277 (AAAA / AAAI / IAAA), + track quantities +0.479 / +0.486 / +0.381, + heads +0.468 / +0.481 / +0.381.
STILL OWED: the report at the end of the pass (every quantization scenario against run 1). Earlier text: a report after run 1 (measured wall time vs the run sheet, whether analyze.py ran on the prompt chain, the "implemented
now" headline: SmartPixels minus IIII, b vs light at the 10 % working point and AUC, per detector scenario and input set, with
uncertainties); a report at the end of the pass. Physicist's rulings of 21:10: doc-archive/.../RUNSHEET_tagger_prompt.md
("Rulings in force"). Wording: never "cell" (say "a tagger training", "resolution bin"). 5/5/3/3 enlarged heads + closure done
23:12. Working point on the prompt collection: 10 % / 1 % fake rate of each retrained tagger itself (commit 'prompt collection
uses the 10 % ...'); extended default reproduces.**

**2026-11-13 20:55 local. PART 2 (prompt-collection readiness for the jet-tagger step) COMPLETE; NOTHING IS RUNNING; NO
JET TAGGER HAS BEEN TRAINED (the physicist says go). Read doc-archive/spix-bits-refit-study/RUNSHEET_tagger_prompt.md first.
Products: COLLECTIONS.md; prompt per-track scans WDMac/.../spixbits/prompt_tracks_v2 (64 quantization scenarios, 5 files) and
prompt_tracks_v2x (first-pass scenarios, TTbar 1-3 + H->tautau); heads: scratch_local/spixbits/heads_retrained_prompt (per
detector scenario, incl. IIII), heads_retrained_per_quantization_prompt (five files, 195 models),
heads_retrained_per_quantization_prompt_enlarged (15 models); parametrization/prompt_v2/ (README, three files per detector
scenario, heads/{detector,per_quantization,per_quantization_enlarged}, puppi_dxy_lut_prompt.json, checks/);
results/ptcap/heads_per_quantization_scenario_prompt{.md,_tables.md,.json}; tagger_sp switch + quant_shift.py +
run_prompt_quant.sh (branch spixbits). Lane jobs of the day: prompt-tracks-v2 (08:58-11:37), prompt-chain (11:38-20:12; its
export step took 14:33-20:01, cause not established), prompt-enlarged (20:13-20:36, --no-docker-check: Docker not running),
param-qheads-enlarged (20:37-20:47, --no-docker-check). Open points for the physicist: the run sheet's last section.**

**2026-11-13 09:00 local. TASK E DONE (heads retrained per quantization scenario): training 04:57-05:46 (lane job
20261113T105748Z-spixbits-heads-q-84626), evaluation after statistics review 3, closure with those heads 05:53-06:07.
Products: scratch_local/spixbits/heads_retrained_per_quantization/ (trials/, models/ 195 files, reference_fits/, eval/,
results.json, tables.md); doc-archive/spix-bits-refit-study/results/ptcap/heads_per_quantization_scenario{.md,_tables.md,.json};
parametrization/v2/heads/per_quantization/ + README section + refreshed helper (load_heads_npz); checks/param_closure_v2_qheads_*.json.
Code: retrain_heads_q.py, heads_q_eval.py, heads_q_tables.py, param_closure_q.py (branch spixbits, up to 6ecdeaf).
NOW: PART 2 from the physicist (2026-11-13): prepare the jet-tagger retraining on the PROMPT collection (baseline); the
extended collection is a labelled beyond-baseline variant. Items a-e in the coordinator's message; NO tagger training.
Progress of part 2 is kept in the section "PART 2" just below.**

## PART 2 (prompt-collection readiness for the tagger step): progress (last update 09:15 local, 2026-11-13)
- RUNNING since 08:58: prompt per-track scan, lane job 20261113T145805Z-spixbits-prompt-tracks-v2-49017 (supervisor 49075, 3
  workers, code 39c6976), `ext_scan.py supervise --version p2` -> /Volumes/WDMac/smartpixels_scratch/spixbits/prompt_tracks_v2
  (135 units; 9 done at 09:11; expected end about 12:15). Restart = same line (finished units skipped):
    cd ~/smartpixels/ngtagger-train-spixbits && nohup ~/smartpixels/ngtagger-train/ops/spheavy run --name spixbits-prompt-tracks-v2 --kind replay --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg @eval_refitq/spixbits/PREREG_prompt_tracks_v2.txt -- python eval_refitq/spixbits/ext_scan.py supervise --version p2 --workers 3 >> ~/smartpixels/scratch_local/spixbits/logs/prompt_tracks_v2_lane.log 2>&1 &
- NEXT, as soon as that scan is complete (one lane job, about 4 h, checkpointed; steps heads -> eval -> tables -> param ->
  closure_q -> ship; markers in checks/prompt_chain/):
    cd ~/smartpixels/ngtagger-train-spixbits && nohup ~/smartpixels/ngtagger-train/ops/spheavy run --name spixbits-prompt-chain --kind replay --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg @eval_refitq/spixbits/PREREG_prompt_chain.txt -- python eval_refitq/spixbits/prompt_chain.py >> ~/smartpixels/scratch_local/spixbits/logs/prompt_chain_lane.log 2>&1 &
- DONE: (a) doc-archive/spix-bits-refit-study/COLLECTIONS.md (audit; the slim tier HAS the prompt chain; no CMSSW head columns
  and no stock tagger scores on the prompt side).
- DONE: (b-i) heads per detector scenario on today's PROMPT tracks, incl. OT-only heads for IIII: retrain_heads.py with
  TAGGER_SP_COLLECTION=prompt TAGGER_SP_OUT=/Volumes/WDMac/smartpixels_scratch/tagger_v5_prompt/heads_input ... --prepare;
  outputs scratch_local/spixbits/heads_retrained_prompt/ (trials.json, fits/, models/), shipped to
  parametrization/prompt_v2/heads/detector/. Sample canon_v5 TTbar (files 4, 6 left out) + H->tautau, canon_v4 for IIII. No failed
  trial. Two windows kept (displaced = 15-19 % of prompt tracks).
- DONE (code): tagger_sp collection switch (TAGGER_SP_COLLECTION=prompt, TAGGER_SP_QUANT, TAGGER_SP_HEADSET; default
  extended reproduces an existing jet cache bit-equal), nano.load_jets(track_override=...), tagger_sp/quant_shift.py,
  build.py --files (dry run). Dry run "implemented now" on the prompt chain: AAAA and IIII job 1 build (678 / 674 labelled jets).
- 11:37 prompt per-track scan DONE (135 of 135). 11:38 CHAIN RUNNING: lane job 20261113T173814Z-spixbits-prompt-chain
  (launcher pid 12605, code 0a46dc2; log logs/prompt_chain_lane.log; per-step logs heads_q_p2_<scen>.log,
  heads_q_eval_p2_<scen>.log, param_p2_<scen>.log, param_qheads_p2_<scen>.log); expected end about 15:45.
- DONE 11:50: candidate dxy / z0 re-encoding switch (TAGGER_SP_CANDIDATES=reencoded; commit 3e73fb6): on today's tracks it
  reproduces the stored values for all 18,983 constituents with a track (files 40, 41 x 4 detector scenarios; an earlier count of 75,387 included empty padded slots). Lookup:
  parametrization/prompt_v2/puppi_dxy_lut_prompt.json. Wrapper eval_refitq/tagger_sp/run_prompt_quant.sh PHASE QUANT [HEADSET
  [CANDIDATES]]. Shifted dry run on a TRIAL parametrization (4/4/4/4, AAAA, 1 file) works: 12 s per file.
- DONE (draft, complete except the final dry-run numbers): doc-archive/spix-bits-refit-study/RUNSHEET_tagger_prompt.md.
- DONE 11:55 (coordinator's run-sheet review; commit e3ac91d): head set "reference" (five-file "implemented now" heads) wired;
  wrapper defaults = quantization heads + reencoded candidates for a quantization scenario, reference heads for
  implemented_now; analyze.py / trial_select.py work without stock scores on the prompt chain (menu target 0.498 from the
  extended chain; stock control left out); run sheet rewritten (first pass: 6 runs, about 14.5 h).
- TO DO after the chain: dry-run the shifted build (4/4/4/4) on 2 files per detector scenario with the FINAL parametrization; README of
  parametrization/prompt_v2; one line "extended collection, beyond baseline" in v2's README; results file for the prompt
  heads; run sheet (doc-archive/spix-bits-refit-study/RUNSHEET_tagger_prompt.md); final hand-back.
- MEMORY: while the three scan workers run, swap reached 6 GB and the internal disk 16.7 GB free (stop rule 12 GB): run
  nothing heavy beside them.

**ALL WORK A-D DONE. SCAN C COMPLETE 23:55 local (2026-11-12): 285 of 285 units + 15 truth files, no failed unit, 7.1 GB in
/Volumes/WDMac/smartpixels_scratch/spixbits/prompt_v2 (arms.json, SCHEMA.md, units/, logs/). Run in three pieces: 05:16-06:52
(stopped by the coordinator for the WDMac hold; code 4f822ba), 14:59-17:00 (stopped by the 12 GB disk rule; e27bd20), 20:49-23:55
(35f9461); the three codes differ only in comments, text and analysis files. Hand-back (iv) sent 23:58. Nothing is running.
Next (coordinator): analysis agent on prompt_v2, comparison with the first scan. Earlier states:**
**SCAN C RUNNING since 20:49 local (2026-11-12): lane job 20261113T024908Z-spixbits-scan-v2-21868 (launcher 21868, supervisor
21923, 2 workers, NORMAL Docker check: `docker ps` connected; code 35f9461 = e27bd20 + analysis-only changes, nothing the scan
runs). 126 of 285 units remained (159 done); expected end about 01:00 local on 2026-11-13. Then hand-back (iv). Internal disk
21.7 GB free at launch.
FIRST-SCAN RAW UNITS NOW LIVE ONLY ON WDMac (coordinator, 20:48, with the physicist's OK "Remove internal copies of those scans,
yes"): ~/smartpixels/scratch_local/spixbits/units and ext are symlinks to
/Volumes/WDMac/smartpixels_scratch/spixbits/internal_copy_20261112/{units,ext}. run_scan.py writes only under its --out
(units/, logs/, arms.json); its default --out is this folder, so NEVER run it without --out (it would write through the symlink
into the first scan). The scan C line passes --out .../prompt_v2. Earlier states of scan C:**
**SCAN C STOPPED BY THE DISK RULE at 17:00 local (2026-11-12), NOT COMPLETE: 159 of 285 units (priority 15/15, fixed 15/15,
scan_up 60/60, allocations 30/30, scan_down 39/60, controls 0/75, bending 0/30). Both workers logged "STOP: free space 11.3 GB
< 12.0 GB" (internal disk; lane rc 3 = that stop, no failed unit, finished units complete). NOT worked around, NOT restarted:
reported to the coordinator 17:02. Restart = the launch line under C with --workers 2 once the internal disk is above 12 GB.
Previous state of this job:**
**SCAN C RUNNING since 14:59 local (2026-11-12): lane job 20261112T204911Z-spixbits-scan-v2-49484 (launcher pid 49484, supervisor
51185, 2 workers, code e27bd20 = 4f822ba + comments). History: hold lifted by the coordinator 14:49 ("Resume", WDMac back); the
lane first WAITED on its Docker check (socket absent); Docker came up and the queued job started by itself under the NORMAL check.
--no-docker-check was NOT used. 202 of 285 units remained at the start; expected end about 21:00 local. Then hand-back (iv).
RULE (physicist, 2026-11-12, verbatim, via the coordinator): "It should always be a general rule that if there's a heavy lane
check that looks at docker, but docker isn't running, then there's no issue: no docker means no heavy usage inside docker, so
transitively that check should be okay!" Use: first confirm `docker ps` fails to connect; only then --no-docker-check; if Docker
runs, keep the normal check. If free internal disk drops under 12 GB and the workers stop: do not work around it, report.**

**WDMac HOLD (coordinator, 2026-11-12 06:52 local; the physicist said "Prepare for loss of WDMac"): the coordinator stopped scan C
itself (SIGTERM to lane job 20261112T111638Z-spixbits-scan-v2-35834; rc -15 in the lane log is that stop, not a failure).
Do NOT relaunch scan C and do NOT start anything that reads or writes /Volumes/WDMac until the coordinator says WDMac is back;
then relaunch with the launch line under "C" below (finished units are skipped; 83 of 285 units + 15 truth files = 98 files are
done). Internal disk is at the 12 GB stop rule: write nothing large there. No monitor of this agent is running.**

Done during the hold (07:05 local, no WDMac, nothing large): code review round 3 LOW items documented: PLAN.md 4c (bias of
-0.025 cot not removed in the pT estimate; z0 = 0 on the discs; discs 3-4; cap recovery quoted in clusters AND in d0 width;
table of what crossing_cluster_sent_under_cap means per scan) and 11; SCHEMA.md of the first scan; PREREG_ext_v2.txt
(left-out scenarios). Commit after 4f822ba = comments and text only: a relaunch of scan C freezes that commit, behaviour identical.

**RULINGS (physicist, 2026-11-11 ~08:10 local, via the coordinator): the first check is ACCEPTED in the proposed form ("too much of a nit; do whatever gets the study done fast"); the d0 sign check is DROPPED as a gate (redundant with the first check; a same-sign share is reported once as a sanity number, nothing more). Study results MAY be read once the scan's units exist. Supersedes the line below.**

**NO study result is read or reported until the physicist rules on the first check (below). The scan may run meanwhile.**

Spec: ~/smartpixels/doc-archive/spix-bits-refit-study/PLAN.md (revision 1; do not edit its rule text).
Code: git worktree ~/smartpixels/ngtagger-train-spixbits, branch `spixbits` (local commits only, not pushed);
new code in eval_refitq/spixbits/, switches in eval_refitq/replay/arms.py and combinatorics/ot_projection.py (default off).
Python: `PY=~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python`, `PYTHONPATH=~/smartpixels/ngtagger-train-spixbits/src`,
run from eval_refitq/spixbits/. Outputs: ~/smartpixels/scratch_local/spixbits/ (cache/, units/, logs/, checks/, SCHEMA.md).
Last update: 2026-11-12 06:55 local. SCAN C STOPPED at 06:52, NOT COMPLETE: 83 of 285 units (priority 15/15, fixed 15/15, scan_up 53/60; nothing of allocations, scan_down, controls, bending). Cause 1: a new 1 GB swap file at 06:29 took the internal disk to 11.1 GB free, below the 12 GB stop rule, and worker 0 stopped by the rule at 06:49. Cause 2: at 06:52 the lane job (pid 35834) received SIGTERM from another session's shell (not mine); the other two workers ended with it. No failed unit, no partial file; finished units are complete. NOT restarted by me: reported to the coordinator, waiting for word. Restart = the launch line under C (it skips finished units), but the internal disk must be above 12 GB free first (now 12.4 GB). Parametrization v2 DONE 05:16, hand-back (iii) sent 05:20.

## Done
- cache/payload: the v3 payload set v1 canon_v5 was produced with (v3cmssw/spec/payload; sha256 = PROVENANCE.json;
  cache/checksums.json); cache/network_residuals.npz (from the SD card's parquet). The scan needs only the canon_v5
  nanos from WDMac; the SD card is no longer needed.
- First check, file 4, 100 events x 3 scenarios (first_check.py; checks/first_check_f04_{clustertable,hitfloat}.json):
  - cluster-table inputs (what every arm reads): crossings agreeing 105,416/105,431 AAAA, 81,844/81,852 AAAI,
    76,454/76,462 IAAA; first disagreements 14 / 7 / 8 (cap 0.1 % = 105 / 82 / 76); ONE in AAAA is not a near-tie
    (margin 231: a cluster crossing the 4-sigma window edge); state on agreeing tracks up to 0.026 sigma
    (median 4e-4, 99 % 4e-3), covariance up to 0.3 %  -> MATERIAL by the letter of the rule.
  - cause: the nano's cluster table keeps 16 mantissa bits of localX / localY (<= 0.08 / 0.15 um) and 10 of the errors.
    With the refit hit table's float positions for the clusters CMSSW accepted: 0 non-near-tie disagreements,
    near-ties 9 / 6 / 4 (margins <= 0.014), state max 1.3e-3 sigma raw = 7e-4 sigma beyond 2 float32 ulp, covariance
    max 6e-5 -> passes.
  - tie tolerance by the rule (10 x the largest two-layer chi2 difference on agreeing crossings): 4.24 with cluster-table
    inputs AND 4.24 with float positions (the same single crossing, difference 0.424; 99.9 % of crossings differ by
    < 0.09 / < 0.09, median 1e-3 / 4e-4). Too loose to mean much; near-ties under both: cluster-table 13 / 7 / 8
    (margins <= 0.16), float positions 9 / 6 / 4 (margins <= 0.014). The counts do not change for any tolerance
    between 0.16 (0.014 with float positions) and 4.24.
  - PROPOSAL (with the physicist, via the coordinator): the check = selection with cluster-table inputs (judged on the
    count of first disagreements and the 0.1 % cap) + arithmetic with the refit hit table's float positions (tolerance
    from that run); the one window-edge disagreement and the <= 0.026 sigma input-rounding effect recorded as a known
    input-precision limitation common to every arm.
- Emulation step (emulate.py), replay switches, arm registry (arms.json, 114 arms), runner (run_scan.py), unit tests
  (tests/test_spixbits.py, 11 pass).
- Per-link ranges and angle-error tables: cache/link_tables.json, fitted on canon_v5 AAAA files 1-10 (the cluster table
  is scenario-independent): 1,312,827 target clusters, 144 links -> 101 pools, every pool >= 8,000 (smallest 8,020);
  18 mirror merges, 20 other-facing, 5 neighbouring-ring; 24 mirror candidates rejected (edges > 2 sd apart).
  Emulated network angle widths against ../spix-output-bits per location: within 4.5 % (checks/angle_widths.json): pass.
- Launch checks (checks.py -> checks/launch_checks.json): see "Launch checks" below.

## Launch checks (all on file 4; checks/*.json)
- identity (emulation step all-float, angles untouched = replay without it): bitwise identical, AAAA and IAAA, 20 events.
- existing replay with the switches off: arms.v3, inn_disc (K = 1), PM, v3 alpha-only bitwise identical between the
  main tree (47d265a) and the worktree (10 events; the only difference is the new record key rankchi2).
- "reads nothing the chip does not send" (size, published errors, class, truth angles blanked): bitwise identical for
  network_float, alloc_4444, alloc_6604, alloc_4444_flagunusable, alloc_4444_globalrange, noise_y_4b, bending_float
  (free and forced). The two "implemented now" variants keep v3's size-keyed position error by design (not SmartPixels arms).
- quantizer on synthetic uniform input: RMS / step 0.2882-0.2895 (positions, 5 steps), 0.2883-0.2891 (angles): pass.
- emulated network angle widths vs ../spix-output-bits: within 4.5 % at all 5 locations: pass.
- d0 sign (b/c daughters, |d0 true| > 200 um, 220 tracks, AAAA): Pearson correlation 0.63 (implemented now) to 0.71
  -> below the pre-declared 0.9 = MATERIAL BY THE LETTER. Diagnosis: the stored CMSSW v3 result gives the same 0.630;
  same-sign share 96 %, Spearman 0.87; 4 % of these tracks have |refit - true| > 1 mm (tails), which is what Pearson
  reads. The sign is right; the criterion was mis-specified. Ruling with the physicist (proposal: same-sign share >= 0.9).

## Measured cost (file 4, 100 events)
- seconds per arm incl. its forced refit: AAAA 31, AAAI about 25, IAAA 18; a unit (8 arms + the base arm) 2.5-5 min.
- 270 units (15 priority units first); 13.5 h in one stream, about 4.5-5 h with 3 workers. Peak memory 3.8 GB per worker.
- output: 3.1 MB per arm per file x scenario compressed -> about 5.3 GB in total (free now 27 GB; stop rule at 12 GB).

## PHYSICIST'S RULINGS 2026-11-11 (evening) AND THE WORK THEY START  (wording: say "quantization scenario", never "arm";
   AAAA / AAAI / IAAA are "detector scenarios"; code identifiers keep their names)
1. Option 3: emulate the heads' inputs, evaluate the real head models; retrain the regressor heads per detector scenario,
   best of 20. 2. Width bias +1.4-2.3 % acceptable. 3. All angle scans needed; up-scans from the 4/4/4/4 floor one output
   at a time to the unquantized limit. 4. Cap of three per sub-area by pT from the bending angle (d0 = 0).
### A. pT-ranked cap: DONE (commit 806443d). emulate.pt_from_bending_angle + B["sent_pt"]; registry cap "pt" by default,
   "random" controls (network_float_caprandom, alloc_4444_caprandom, alloc_6604_caprandom), all-sent kept. PLAN.md 4c / 10 / 11.
   Quick numbers (checks/cap_pt_ranked_quick.json, prompt, AAAA): clusters of charged pT >= 2 GeV lost on IL1 2.47 % random ->
   1.82 % pT-ranked (IL2 0.35 -> 0.18; discs 1.2-1.3 % both); network float b/c pT >= 5 d0 / implemented now: 1.128 random,
   1.116 pT-ranked, 1.058 all sent. Translation exact with the true angle (median 1.00); with the network angle the estimate is
   noise (median 0.13 x true pT on IL1: a 2 GeV track bends 0.008 in cot against a resolution of about 0.075).
### B. Extended scan version 2: DONE 00:20 local (135 of 135 units, no failed unit, 3.1 h). Was running since 21:13 local
   Lane job 20261112T031225Z-spixbits-extscan-v2 (copy at 806443d), supervisor 86880, 3 workers; 66 quantization scenarios,
   135 units, about 3.1 h awake, about 4.4 GB on WDMac: /Volumes/WDMac/smartpixels_scratch/spixbits/ext_v2 (SCHEMA_ext.md
   there). Logs logs/ext_v2_lane.log, logs/ext_v2_worker{0,1,2}.log. Restart (skips finished units):
    cd ~/smartpixels/ngtagger-train-spixbits && nohup ~/smartpixels/ngtagger-train/ops/spheavy run --name spixbits-extscan-v2 --kind replay --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg @eval_refitq/spixbits/PREREG_ext_v2.txt -- python eval_refitq/spixbits/ext_scan.py supervise --version v2 --workers 3 >> ~/smartpixels/scratch_local/spixbits/logs/ext_v2_lane.log 2>&1 &
   status: `python eval_refitq/spixbits/ext_scan.py status --version v2`. Version 1 (ext/) untouched.
### C. Prompt scan rerun with the pT-ranked cap: PREPARED, NOT STARTED (starts after the parametrization job below)
   registry.GROUP_ORDER = priority, fixed, scan_up, allocations, scan_down, controls, bending (285 units, 123 entries; the
   first scan's order is frozen with its outputs); the worker waits for the output disk and checks both disks' free space;
   PREREG_prompt_v2.txt. Outputs: /Volumes/WDMac/smartpixels_scratch/spixbits/prompt_v2 (about 7.5 GB; 95 GB free). Launch:
    cd ~/smartpixels/ngtagger-train-spixbits && nohup ~/smartpixels/ngtagger-train/ops/spheavy run --name spixbits-scan-v2 --kind replay --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg @eval_refitq/spixbits/PREREG_prompt_v2.txt -- python eval_refitq/spixbits/run_scan.py supervise --workers 3 --out /Volumes/WDMac/smartpixels_scratch/spixbits/prompt_v2 >> ~/smartpixels/scratch_local/spixbits/logs/scan_v2_lane.log 2>&1 &
   status: `python eval_refitq/spixbits/run_scan.py status --out /Volumes/WDMac/smartpixels_scratch/spixbits/prompt_v2`.
### D. Heads: retraining DONE 21:25 (commit 5af203e; retrain_heads.py; logs/retrain_heads.log)
   ~/smartpixels/scratch_local/spixbits/heads_retrained/: trials.json (all 20 trials per detector scenario and window),
   fits/ (boosters), models/SmartPixels/<detector scenario>/<window>/<head>.json (best trial, conifer JSON, read by
   heads.Heads(directory=heads_retrained/models, mask)). Pipeline = tagger_sp/joint_heads.py at lambda 0; training =
   tagger_v5 caches (canon_v5 TTbar 1-10 + H->tautau 1-5, 7, 8, today's tracks), tagger event split, TTbar files 4 and 6
   left out; trials 1-19 = subsample 0.8 + colsample_bynode 0.8, seed = trial; choice = largest validation information
   summed over the 5 regression heads. Best trials: AAAA prompt 1 / displaced 3, AAAI 4 / 11, IAAA 12 / 2; no failed trial;
   gain over the reference recipe +0.02 to +0.10 nats (trial sd 0.008-0.022). Reader vs booster <= 1e-5.
   Parametrization option 3: CODE DONE (commits 9bad014 ... 3ad5bfa; 19 tests), final fit waits for B. Model now: share of
   the hit-choice part and precision-part parameter noise as before (correctionlib); hit-choice donors matched by nearest
   neighbours (4) in today's track quantities; covariance diagonal and the heads' 13 continuous inputs from boosted
   regression trees of the track's own quantities (+ residual-size model, measured standardized residual, copula;
   out-of-fold residuals), in both parts; head outputs = real head models on the emulated inputs. Shipped per detector
   scenario: spixbits_<scen>.json.gz (small) + spixbits_<scen>_maps.npz (trees + donor pool, about 115 MB) +
   heads/{retrained,deployed}; helper spixbits_apply.py reads all (helper vs fit code: 5e-7 sigma).
   200-event trials (AAAA, ext version 1, cross-fit; classifier AUC actual vs emulated on the tagger's track inputs, tolerance):
     alloc_4444 0.588 (0.618); alloc_6604 0.573 (0.604, before matched donors); alloc_4444_wholesensor 0.633 (0.624);
     network_float 0.551 (0.524, not judged). History: option 1 0.88 / 0.81; per-cell linear maps 0.77 / 0.70; small trees
     0.644 / 0.616; big trees for covariance 0.597 / 0.573 / 0.657; matched donors 0.588 / - / 0.633 (2 or 10 donors: same).
   Stopped tuning here. README of the deliverable written with the closure section PENDING:
   doc-archive/spix-bits-refit-study/parametrization/v2/README.md.
   RUNNING since 00:20 local: lane job 20261112T062051Z-spixbits-param-v2-7444 (copy at 3ad5bfa); about 2.7 min per
   quantization scenario and detector scenario -> closure done about 03:20, export about 04:30. Restart = the same line:
   Run after B (one job, three chains closure -> export, checkpointed per quantization scenario, about 4 h):
    cd ~/smartpixels/ngtagger-train-spixbits && nohup ~/smartpixels/ngtagger-train/ops/spheavy run --name spixbits-param-v2 --kind replay --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg @eval_refitq/spixbits/PREREG_param_v2.txt -- python eval_refitq/spixbits/param_run.py --version v2 >> ~/smartpixels/scratch_local/spixbits/logs/param_v2_lane.log 2>&1 &
   Outputs: checks/param_closure_v2_<scen>.json (+ checks/param_closure_v2_parts/), markers checks/param_v2/,
   logs/param_v2_<scen>.log, doc-archive/spix-bits-refit-study/parametrization/v2/ (version 1 stays in the folder above).
   Then: `python param_summary.py --version v2` -> fill "Closure" in v2/README.md, copy checks/param_closure_v2_*.json to
   parametrization/v2/checks/, one line in the top-level parametrization README pointing to v2/, hand-back (iii), launch C.
### Hand-backs owed: (i) A numbers + B launch [sent 21:16], (ii) heads trained [sent 21:27], (iii) B done + new closure, (iv) C done.

## STAGE 7 / 7b (extended collection, heads, parametrization): steps 1-4 DONE 2026-11-11 16:55 local. Nothing is running.
- Extended scan: 60 / 60 units, no failures (lane job 20261111T210123Z-spixbits-extscan-50750, 15:01-16:25), 1.8 GB in ext/.
- Parametrization (lane job 20261111T222843Z-spixbits-param-60625, 16:28-16:53, code at 5c9cf28):
  ~/smartpixels/doc-archive/spix-bits-refit-study/parametrization/ : spixbits_{AAAA,AAAI,IAAA}.json.gz (21 MB each),
  spixbits_apply.py, export_summary.json, checks/, README.md (usage, model, closure table, deviations, limits).
- Closure (500 events, cross-fit; checks/param_closure_<scenario>.json): d0 / z0 width cells passing 302 / 299 / 264 of 348
  (AAAA / AAAI / IAAA); emulated within 5 % of the real allocation in 80 / 80 / 68 % of cells, median +1.4 / +1.9 / +2.3 %;
  prompt tails 114 / 113 / 100 of 116; end-to-end 112 / 114 / 105 of 116; allocations with every check passing 3 / 5 / 0 of 29
  (material by the letter: the 2 % floor is tight at 500 events). Classifier: passes on the four tagger parameters
  (AUC 0.51-0.54), FAILS on all tagger track inputs (0.82-0.94, tolerance about 0.61): sigma(d0), sigma(z0) and the head
  outputs are right in distribution, not jointly. Shipped LABELLED (option 1); a rebuild of the head part (option 3) is the
  physicist's decision and is NOT started.
- Slim tier against canon_v5 (checks/slim_tier_identity.json): 61 quantities per scenario, none beyond 3 sd (max 2.6).
- Review round 2 folded in (5c9cf28): hit-choice state = material free - forced (1 sigma), collection assert in heads,
  blanking on the extended collection passes (checks/blanking_extended.json); PLAN.md 7b lists the 30 shipped arms and
  two more "cannot carry" lines.
- Open, for the physicist: the two check rulings (first check form; d0 sign form); the shipped arm list; option 3; whether
  the width bias (+1.4 to +2.3 %) is acceptable for the tagging studies.
- Restart lines, if ever needed (both skip what is finished): extended scan `python eval_refitq/spixbits/ext_scan.py supervise
  --workers 3`; parametrization `python eval_refitq/spixbits/param_run.py` (delete checks/param/<step>.done to redo a step);
  both through `ops/spheavy run --name ... --kind replay --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python
  ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg @eval_refitq/spixbits/PREREG_{ext,param}.txt -- python ...`.

### Done in this stage
- Step 1, extended collection in the replay: common.set_collection("extended") reads L1TExtTrack / L1TExtTrackStub /
  L1TSmartPixelsExtTrack / L1TSmartPixelsExtRefitHit under the prompt tables' names (default prompt; prompt path bitwise
  equal to the main tree). First check on file 4 (checks/first_check_extended_f04_*.json), accepted form:
  cluster choice with cluster-table inputs: 137,249/137,264 AAAA, 106,269/106,276 AAAI, 99,626/99,635 IAAA crossings agree;
  first disagreements 14 / 6 / 9 (one in AAAA is the known window-edge case, margin 231); arithmetic with CMSSW float
  positions: 0 non-near-ties, state max 1.3e-3 sigma raw (5-7e-4 beyond 2 ulp), covariance max 8e-5: passes.
- Step 2, heads converter (heads.py, validate_heads.py; checks/heads_converter_validation.json). Deployed heads =
  heads_cmssw reference models (local copy cache/heads). Reader against the parity reference: inputs identical, margins
  within 7.6e-6. Converter on "implemented now" against the stored CMSSW columns (26,391 tracks per scenario): inputs agree
  to a median relative difference <= 9e-4 (worst: spixChi2ITAtRefit; input rounding); head outputs differ by more than
  0.05 on 0.2-0.4 % of tracks (clean) and <= 0.17 % (width heads); window differs on <= 0.01 %.
  refuse_truth_inputs applied to the nano's input branches.
## POST-SCAN JOB: DONE (2026-11-11 14:23-14:45 local; lane job 20261111T202350Z-spixbits-postscan-46113, copy at 1d84923)
61 / 61 units, no failures, lane released. Nothing is running. Results in checks/ (intermediates in checks/postscan/):
- planted_defects.json: 5 of 6 detected as declared (x/y exchanged 2.16 vs 0.99; bending arm from chi2_sum 99.93 % / 0 %
  vs 0 % / 99.99 %; one draw per event 0.988 -> 0.0008; facing flipped 15.2 % vs 0.87 %; residual negated +1.06 -> -1.06).
  "Errors not following": every hit pull RMS leaves 1 +- 0.15 (1.24-1.44) and the d0 pull goes 1.14 -> 2.13 (x 1.87), but the
  self-declared factor 1.5 on the localX hit pulls is not reached (1.34 barrel, 1.33 discs): documented minor (coordinator).
- d0_sign_AAAA_f04.json: Pearson 0.63-0.71 in the 8 priority arms (pre-declared >= 0.9 fails, as stored CMSSW v3 does);
  proposed form passes in every arm (same-sign 0.936-0.968, Spearman 0.846-0.890, median refit/true 0.993-1.037). Ruling pending.
- rerun_bitequal_AAAA_f05_priority.json: 238 arrays, 16,790 tracks, bit-equal.
- sanity_all_groups.json: 270 units, 1,710 arm outputs, all pass.
- skip_price_rederived.json: P re-derived for 4/4/4/4 (files 1-2; pooled 0.84 x today's, IL1 0.48 x); prompt d0 / z0 68 %
  widths change by <= 0.06 % (ratios 1.0001-1.0006 +- 0.0003).
- direct_network_point.json: barrel-only tracks, particle pT >= 50 GeV: 128 per scenario on the scan files (not shown: < 200),
  225 on all ten files (shown). AAAA d0 / z0 68 % width: today's positions 10.5 / 24.8 um; helix + network residual with
  network errors 7.9 / 12.4 um. The subset run of network_float is identical to the scan's values (384 tracks).
- Restart line (only needed if units are added): see the git history of this file / postscan.py docstring.
- Not started: extended collection, heads, parametrization.

## Running
- SCAN RUNNING: relaunched by the coordinator 2026-11-11 07:34 local through the heavy lane, job
  20261111T133411Z-spixbits-scan-15323 (frozen copy of branch spixbits at 1f2287b), 3 workers; pids (workers ; supervisor):
  15386 15449 15479 ; supervisor 15381 ; 
  logs: logs/scan_lane.log, logs/scan_worker{0,1,2}.log. If it is gone, re-run the lane line below: finished units are skipped.
- History: the first job (07:07, frozen copy 780e4c6) was stopped at 07:21 after the code review
  found the size-blind position error wrong (r-phi width 11-17 um instead of 2-7 um in every SmartPixels arm).
  Its 12 finished units are set aside as units/**/*.invalid-20261111T072605 (not deleted; do not use).

## Machine sleep (observed 08:23-08:43 local)
- The lid was closed at 08:23 on battery ("Clamshell Sleep" in `pmset -g log`): the whole machine sleeps, the scan
  stands still and only advances during short dark wakes (one unit finished at 08:43). Nothing is lost: supervisor and
  workers survive sleep and continue on wake; WDMac was still mounted at 08:44. The finish time slips by the time
  asleep (4.5-5 h of AWAKE time in total; 49 of 270 units done at 08:44). caffeinate cannot prevent a lid-closed sleep on
  battery; keeping the lid open or on mains power with a display is the physicist's call (no sudo setting was changed).
- swap files grew to 5 GB; free disk 20 GB at 08:44 (still about 14-15 GB expected at the end; watch it).

## Sanity pass, priority units (07:54; checks/sanity_priority.json; no physics read)
- 15 / 15 priority units finished and loadable; 120 arm outputs checked; the same number of tracks in the truth file and
  in every arm of each file x scenario (16,790 / 16,645 / 16,729 / 16,823 / 17,161 for files 5 / 7 / 8 / 9 / 10); pairing key
  unique; no NaN in delivered parameters, covariances or forced parameters; refit flags present. PASS.
- the bit-equal rerun of one unit is NOT done yet (needs about 3-4 GB: only after a worker has finished its list):
  `python sanity.py --group priority --rerun IAAA 5`.
- measured size: 4.07 MB per arm per file x scenario -> about 7.0 GB for the whole scan; free disk 22 GB now, about
  16 GB expected at the end (tell the coordinator before it would fall below 14 GB).

## Still to do when memory allows (a worker finished, or the scan done): in this order
1. `python defects.py --nev 100` (4 GB, 8 min) -> checks/planted_defects.json; record against the re-declared expectations.
2. `python run_scan.py unit --file 4 --scen AAAA --out ~/smartpixels/scratch_local/spixbits/dev100 --arms <the 8 priority arms>`
   then `python d0sign.py ~/smartpixels/scratch_local/spixbits/dev100` (refreshed d0-sign numbers).
3. `python sanity.py --group priority --rerun IAAA 5`, and sanity.py for every other group (--group fixed, scan_down, ...).
4. Report to the coordinator: scan finished (run_scan.py status), failures (units/**/*.failed.txt), the three items above.
Not to start without the coordinator's word: analysis, extended collection, heads, write-up.

## Code review round 1 (reviews/physics-code-review-01.md) folded in at 1f2287b
- HIGH 1 size-blind position error: now 1.4826 x MAD of the size-pooled truth residual on the R tables' own fit
  population (fit_sizeblind.py asserts the sample reproduces every v3 cell): localX 6.95 / 3.31 / 2.29 / 3.31 / 4.16 um,
  localY 27.4 / 14.8 / 12.2 / 11.6 / 13.2 / 15.3 um (checks/sizeblind_widths.json). After the fix (file 4, 10 events):
  identity and blanking bitwise; crossing-cluster localX pull RMS of network_float 0.95 (IL1 1.02); before 0.84 (0.81).
- MEDIUM 2: one-sided flag cost uses the table width without the quantization variance. MEDIUM 3: forecast scales
  2.0/3.1 and 7.6/12.3. MEDIUM 5: units also store hit_rank_chi2, window_scores, hit_candidates_classC,
  crossing_in_window, crossing_chi2, forced_cov (15) (SCHEMA.md updated). LOW: angle tables pooled in the link's own
  frame (link_tables.json refitted). Defect readings re-declared (bending arm: from chi2_sum; facing: 0.5-1.3 %).
- NOT folded: first-check window-edge classification by |m^2 - 16|; d0-sign extras (Spearman, scale); both are check
  re-definitions pending the physicist's ruling.
- Unit list interleaved: each worker now gets 30 units of each scenario; the "--reverse extra worker" below is no longer needed.
- STALE, to redo after the relaunch when memory allows (>= 4 GB free, i.e. when a worker has finished, or with only 2
  workers running): checks/planted_defects*.json, checks/d0_sign_AAAA_f04.json (made with the wrong size-blind error);
  `python defects.py --nev 100`, then a file-4 priority unit + d0sign.py. dev/ and dev100/ outputs are stale too.
- Size now 260 B per track per arm -> about 4.3 MB per arm per file x scenario -> about 7.4 GB in total.

## How to (re)start the scan: the same command, it skips finished units
  direct:
    cd ~/smartpixels/ngtagger-train-spixbits && PYTHONPATH=$PWD/src nohup ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python eval_refitq/spixbits/run_scan.py supervise --workers 3 >> ~/smartpixels/scratch_local/spixbits/logs/scan_supervisor.log 2>&1 &
  through the heavy lane (frozen copy, lane lock, pre-registration, provenance; Docker check on):
    cd ~/smartpixels/ngtagger-train-spixbits && nohup ~/smartpixels/ngtagger-train/ops/spheavy run --name spixbits-scan --kind replay --frozen --repo ~/smartpixels/ngtagger-train-spixbits --python ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python --tree eval_refitq --on-busy wait --prereg @eval_refitq/spixbits/PREREG.txt -- python eval_refitq/spixbits/run_scan.py supervise --workers 3 >> ~/smartpixels/scratch_local/spixbits/logs/scan_lane.log 2>&1 &
  status: `PYTHONPATH=... $PY eval_refitq/spixbits/run_scan.py status`. Workers wait (poll 60 s, a log line every
  10 min) while /Volumes/WDMac or the input file is missing, are restarted by the supervisor if they die, stop cleanly
  below 12 GB free, and need no network. A second supervisor on the same outputs refuses to start.

## Optional, after worker 2 (the IAAA shard) finishes its list (decision: coordinator or physicist; NOT started)
  Worker 0 holds all AAAA units (31 s per arm), worker 2 all IAAA units (18 s per arm): worker 2 is idle after about
  3.3 h while worker 0 needs about 5.7 h. An extra worker can take worker 0's list from its end (atomic outputs make
  an overlap harmless; it runs from the working tree, branch spixbits, outside the frozen job; needs about 4 GB):
    cd ~/smartpixels/ngtagger-train-spixbits && PYTHONPATH=$PWD/src nohup ~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python eval_refitq/spixbits/run_scan.py worker --shard 0/3 --reverse >> ~/smartpixels/scratch_local/spixbits/logs/scan_worker_extra.log 2>&1 &
  (the same with --shard 1/3 for the AAAI list). Only if the branch's emulation / runner code is unchanged with
  respect to the frozen job (780e4c6) or the changed arms are invalidated consistently.

## Rules while three workers run
- no extra process above about 1.5 GB (the machine has 24 GB; a 4 GB extra pushed it into swap);
- if free disk falls below 15 GB because of swap files, tell the coordinator;
- the sanity pass's bit-equal rerun (sanity.py --rerun IAAA 5) only after a worker has finished its list, and not
  while the machine is in swap.

## For the analysis agent
- per-arm honesty flag: use the d0 and z0 pull RMS (within +-5) as well as the crossing-cluster hit pull RMS (the
  stored hit pull is the innovation pull; the "errors not following" defect moved hit pulls to 1.2-1.5 and the d0
  pull from 1.13 to 1.90).
- invalidate units by arm name: `run_scan.py invalidate --arms NAME ... [--dry] [--refresh-registry]` (sets the unit
  files aside as *.invalid-<time>; a relaunch after the running job redoes them).

## Next
- after launch: planted defects on file 4 (separate short runs), then (on the coordinator's word) analysis,
  extended collection / heads, write-up.
- not in this scan: skip price re-derived at the 16-bit point (needs the cut fit); the direct network-position point
  above 50 GeV.

## Known problems / deviations (minor, documented)
- first check: see above (ruling pending).
- pooling: edge agreement uses a 60-replica bootstrap sd; the member sign per angle is chosen by best edge agreement
  among the four sign pairs (data-driven) instead of a fixed geometric rule.
- angle table "mean" = median, "width" = half the central 68.27 % interval of (reported - true).
- "unusable" control: the price shift applies to clusters with a flagged angle only.
- the forced refit uses "implemented now"'s clusters even where the cap would not send them.

## 2026-11-18 19:35 CST — fourth set done; fifth set running
- Fourth set "candidates + track MVA outputs" (candmva) finished on all seven points (reference, up_y_7b, alloc_4444,
  network_float, y7_up_x_6b, y7_up_beta_6b, y7_up_alpha_6b); each reported to the coordinator.
- Running: "candidates + track-quality heads" (candheads = candidates + six track-quality head outputs only; commit
  81b53d5) on the same seven points: driver eval_refitq/tagger_sp/candheads_set.sh (log logs/candheads_set_driver.log,
  per-point logs/candheads_set.log, lane output tagger_slimtier_prompt/lane_candheads_<Q>.log). Report each point briefly.
- Then: paired comparisons (analyze.py --paired-with, outside the lane, env as scan_1d_from4744.sh) of every quantization
  point against implemented_now_refheads_enlarged and up_y_7b_qheads_enlarged_reencoded; then
  eval_refitq/tagger_sp/input_sets_table.py (uncommitted until final) -> results/ptcap/tagger_input_sets_prompt.md; report.
- Remove finished jobs' copy/ dirs (chmod -R u+w first); disk rule 12 GB, warn below 15.

## 2026-11-19 00:20 CST — input sets: all done
- "candidates + track-quality heads" (candheads) trained on all seven points; paired comparisons between points done (lane
  job tagger-input-sets-paired); document results/ptcap/tagger_input_sets_prompt.md (+ .json, + _notes.md appended by
  eval_refitq/tagger_sp/input_sets_table.py). Commits 81b53d5, 98c2f4e and the following one on spixbits (local).
- Nothing running, nothing queued. Open items only on the physicist's word (see the notes' "not done" list).
