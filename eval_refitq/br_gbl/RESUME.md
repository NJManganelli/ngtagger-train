# RESUME notes: direct-regression / rank-then-fit study (written 2026-11-22 17:20 CST)

> Plain names since 2026-11-25 (inner top, second or skip (9) was "inner 3 x 3", and so on); see the naming key at the top of `doc-archive/br-gbl/TRAINING_STUDY.md`. File and code names (cand22, dr22_*, x22, ...) keep the old handles.

Write-up: `/Users/nmangane/smartpixels/doc-archive/br-gbl/TRAINING_STUDY.md`
(the current step is its section "Board budget and time slices (INTERIM ...)", just before "Resources").
Code: this folder. Outputs: `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/` (`tables/`, `models/`,
`eval/`, `logs/`). Python: `/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python` (call it PY).

## Frozen settings (do not retune)

- Score threshold 0.1 (both steps). Ejection price 100 (ruling pending; coordinator suggested 50). Slots outer
  IL3 8, IL4 4, ID3 8, ID4 4; inner IL1 8, IL2 4, ID1 8, ID2 4.
- Fit: broken-line fixed tables with the ladder bit (per |eta| 0.1, 4 pT bins, surface pattern, ladder bits), sets
  from training tracks where a bin has >= 20, else computed from the model (`fu3.FullTable`).
- File roles (mixed chain; set by `export DRB_SPLIT=mixed`, defined in `drb.py`):
  training TTbar 1, 2, 3, 5, 7 + H->tautau 1, 2, 3; validation TTbar 8 + H->tautau 4; test TTbar 9, 10 + H->tautau 5.
  **H->tautau 7, 8 and TTbar 4, 6 are never read.** (Without DRB_SPLIT=mixed the old split is active and several
  scripts loop over H->tautau 7 and 8: ALWAYS export DRB_SPLIT=mixed.)
- Ranker names in the mixed chain: `rkmx_out_d4_n50c`, `rkmx_out_d3_n20c` (outward-aware; "c" = outer slots 8/4/8/4).

## Machine rules

- Every job through the guard: `$PY -B run_guarded.py -- $PY -B <script> ...` (kills above 1.4 GB, refuses below
  12,288 MB free internal disk, one guarded job at a time via a lock file `logs/guarded.lock`; every run is appended
  to `logs/guarded_runs.log`). Outputs to WDMac only. Nothing is deleted. Other agents train at the same time.
- Memory lesson: a process that loads more than about two evaluation sets plus the model passes 1.4 GB. Keep one
  configuration per process (that is why `fu5.py` has `--config` and `--collect`).

## Done (with outputs)

- Parts A, C, B, follow-ups 1, 2, hardware-form line, mixed H->tautau training: all in TRAINING_STUDY.md.
- Board-budget step, item 4 (time slices): `slices.py count` -> `eval/slices_counts_{ttbar,htt}.npy`,
  `eval/slices_counts.json`; `slices.py queue --periods 5000` -> `eval/slices_queue.json`, `logs/slices_queue.log`.
  Written into the interim section.
- Board-budget step, item 1:
  - broken-line step 1 (`partb.py ... --s1 gbl`, output names carry `_g`): step1, pairs, window, cands, and step2
    for inner slots 8,4,8,4 / 4,4,4,4 / 4,2,4,2 on `test` and `test_htt`, for BOTH rankers. Outputs:
    `eval/step1_<ranker>_g_*.npz`, `eval/partb_windows_<ranker>_g.json`, `eval/partb_step1_<ranker>_g.json`,
    `tables/cand2_<ranker>_g_*.npz`, `eval/partb_choice_<ranker>_g_slots<S>[_test_htt].npz`,
    `eval/partb_results_<ranker>_g_slots<S>[_test_htt].json`.
  - sequential-update check: `logs/fu5_seqcheck.log` (3.2e-7 um).
  - Window before/after tables and own-cluster-in-slots rates: written into the interim section.

## Running at the time of writing (17:20 CST)

A chain started from the agent's shell (it may die with the session; every step is idempotent):
`for R in rkmx_out_d4_n50c rkmx_out_d3_n20c; do for C in 0 1 2 3; do guarded fu5.py --ranker $R --config $C; done;
guarded fu5.py --ranker $R --collect > logs/fu5_$R.log; done` with stdout in `logs/fu5_chain.log`.
- Each `--config` job takes about 2 minutes (peak about 1.1 GB) and writes `eval/fu5_est_<ranker>_<C>.npz` and
  `eval/fu5_info_<ranker>_<C>.json`. Config 0 = regression-fitted step 1 with inner slots 8/4/8/4 (the reported
  mixed chain); 1, 2, 3 = broken-line step 1 with inner slots 8/4/8/4, 4/4/4/4, 4/2/4/2.
- `--collect` (light) writes `eval/fu5_results_<ranker>.json` and prints the headline table (per sample and
  combined, with paired errors against config 0) into `logs/fu5_<ranker>.log`. Expected finish about 17:40.
- At 17:20: `fu5_est_rkmx_out_d4_n50c_0.npz` exists; config 1 of that ranker was running (pid 98143).

To continue if it died (check which `eval/fu5_est_*` files exist, then run the missing ones, one at a time):

    cd /Users/nmangane/smartpixels/scratch_local/direct_regression_bdt
    export DRB_SPLIT=mixed
    PY=/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python
    L=/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/logs
    nohup $PY -B run_guarded.py -- $PY -B fu5.py --ranker rkmx_out_d4_n50c --config 2 >> $L/fu5_chain.log 2>&1 &
    # ... configs 0-3 for both rankers, then:
    nohup $PY -B run_guarded.py -- $PY -B fu5.py --ranker rkmx_out_d4_n50c --collect > $L/fu5_rkmx_out_d4_n50c.log 2>&1 &

Then put the headline table for the three slot counts into the interim section (item 1, "Fewer inner slots").

## Remaining, in order

1. Item 1: the headline table for inner slots 8/4/8/4, 4/4/4/4, 4/2/4/2 (from `logs/fu5_<ranker>.log`).
2. Item 5 look-ups first (cheap, no jobs): VP1802 resources and the "140 (70)" transceiver meaning from the vendor
   data sheet / X2O report; VU13P numbers are in HARDWARE_ESTIMATE.md. Read `CLUSTER_PREPROCESSING.md` in the doc
   folder for the grid store. Cluster links: 312 clusters of 32 bits per 25 Gb/s-class link per 450 ns, scaled by
   line rate. Track MVAs: about 6,400 comparators as trees; networks at 1,500 / 3,000 / 6,000 multiplications.
   Latency chain: one-pass fit (step-1 fit 20 multiplications, about 8-10 clocks, not the 20 clocks carried
   before).
3. Item 3 (ranker size scan): train with `DRB_SPLIT=mixed $PY -B rank.py train --variant out --depth D --trees N`
   (name `rkmx_out_dD_nN`), `rank.py resel --name ... --caps 64,32,8,4,64,32,8,4 --out ...c`, then
   `partb.py step1/pairs/window/cands/step2 --ranker ...c` (regression-fitted step 1 is the reported chain; it gave
   the narrower disc windows) and a per-ranker evaluation like `fu4.py --ranker`. Sizes to try: depth 3 with 10,
   20, 35, 50 trees; depth 4 with 20, 35, 50. Bit widths (12, 10, 8) need the inputs rounded before training and
   prediction: not implemented. Sparsity: node counts are in `logs/<ranker>.json` (step 1) and in
   `eval/partb_results_*.json` under "ranker" (step 2).
4. Item 2 (what the fit hands to the track MVAs): desk work plus reading
   `/Users/nmangane/smartpixels/doc-archive/track-mvas-unattached-clusters/standard_retrain.md` for the common list;
   produce the mapping table. With fixed tables the covariance is a table entry per bin (no per-track information);
   per track and free: residuals after the fit, their chi2 terms, total chi2, scores and margins, empty-surface
   reasons; fitted kinks need one more fixed table (about 2 x n multiplications per surface).
5. Item 5: the budget table per slice and per board, designs (a) and (b), which resource binds first.
6. Fold everything into the one-page summary at the top; remove the "INTERIM" marks.

## Things a successor would otherwise rediscover

- `partb.py`: `--s1 reg|gbl` chooses the step-1 fit; `gbl` appends `_g` to every output name. `--on test|val|
  test_htt|val_htt` chooses the evaluation set for `step2`.
- The broken-line step 1 does NOT narrow the windows (discs slightly worse): the reported chain keeps the
  regression-fitted step 1 unless the physicist wants one fit everywhere.
- `fitc.evaluate(D, est, nboot, pairs=[(name, reference), ...])` gives core and 95 % widths per class with
  event-bootstrap and paired errors; `est` must contain "seedlessRefit".
- Three jobs were killed by the guard in this step (`fu5.py` holding four configurations in one process) before it
  was split; one earlier (`fu4.py`, two rankers in one process). No job exceeded 1.42 GB.
- The fetch tool saved one PDF (arXiv:1201.4320) under the session's tool-results folder on the internal disk.

## Update 17:19 CST: detached finisher

`finish_fu5.sh` (this folder) was started with nohup at 17:19. It runs every missing `fu5.py --config` job and the
two `--collect` jobs through the guard, one at a time, retrying while another guarded job holds the lock, and writes
`logs/fu5_finish.done` (WDMac) when both `eval/fu5_results_<ranker>.json` exist. Its log: `logs/fu5_finish.log`.
The headline tables then are in `logs/fu5_rkmx_out_d4_n50c.log` and `logs/fu5_rkmx_out_d3_n20c.log`.

## Update 17:24 CST

- Item 4: the two extra sentences (what sets the worst case; what sharing does not share) are in the write-up.
- Item 5 look-up of the VP1802: NOT obtained. Tried the AMD product page (timeout), DS950 overview and the product
  selection guide XMP463 (https://docs.amd.com/v/u/en-US/versal-premium-psg; its PDF
  https://docs.amd.com/api/khub/documents/4V3OO2hrA~S52y3qLcexSw/content downloads but the table is not readable as
  text by the fetch tool; no PDF text tool on this machine). The fetch tool saved that PDF (1 MB) and the earlier
  arXiv PDF under ~/.claude-oss/projects/-Users-nmangane-smartpixels/<session>/tool-results/ (internal disk).
  From memory only, unverified: VP1802 about 7.35M system logic cells, about 3.36M LUTs, 14,352 DSP engines,
  68 GTYP (32.75 Gb/s), GTM "140 (70)" = 140 lanes at 58 Gb/s or 70 at 112 Gb/s (two 58G lanes combine into one
  112G lane). Must be confirmed from the vendor table before use.
- Coordinator's ruling (17:20): keep the regression-fitted step 1 as the reported chain; test ONCE a group bit (or
  two) per disc surface for the cluster's radius or z in the step-1 and final broken-line tables; if the disc
  residual cores then match the regression-fitted step 1 and the headline is not worse, make the broken-line step 1
  the reported chain. In item 5 show slices per board three ways: design (a); design (b) at TTbar occupancy with one
  spare pipeline; design (b) sized for 2x and 3x TTbar occupancy.
- `CLUSTER_PREPROCESSING.md` read: grid store 480-770 of 1,280 UltraRAM blocks, preprocessing 300-1,900 DSPs and
  60-220k LUTs per processor; its latency table already notes that a one-pass fit is 10-12 clocks, not 20.

## Update 17:26 CST

- Item 2 (mapping table, what is per track in the fixed-table form) is written into the interim section
  ("Item 2. What the broken-line fit can hand to the track MVAs"). Done, desk work only.

## Update 17:28 CST

- Item 5 first version (budget per slice, slices per device by resource, the three-way pipeline count) is written
  into the interim section. VP1802 numbers there are from memory and flagged unverified.
- Remaining: item 1 headline table (from logs/fu5_<ranker>.log when logs/fu5_finish.done exists); the disc
  group-bit test; item 3 ranker scan; fold into the top summary and drop the INTERIM marks.

## Update 17:27 CST

- Item 1 headline table for the 4 x 50 ranker is in the write-up (from eval/fu5_results_rkmx_out_d4_n50c.json; the
  log file of that collect job holds only warnings, read the JSON). Result: broken-line step 1 = same headline as
  the regression-fitted step 1; slots 4/4/4/4 cost 1.3 +- 0.3 um in prompt z0, 4/2/4/2 cost 2.0 +- 0.3 um.
- 3 x 20: still computing in finish_fu5.sh; when eval/fu5_results_rkmx_out_d3_n20c.json exists, add its rows.
- Next: disc group-bit test (coordinator), item 3 ranker scan, fold into the summary.

## Update 17:29 CST: disc group-bit test started (detached)

- Code: `DRB_DISC_BITS=1` adds two bits per disc (which of the four z sub-planes the cluster sits on) to the
  coefficient-table key (`fu2c.with_code`, `fu3.FullTable.make`); `partb.py --s1 gbl` then writes outputs with `_gz`.
- `run_discbits.sh` (nohup, started 17:29): ranker rkmx_out_d4_n50c only; step1, pairs, window, cands, step2 (test,
  test_htt; slots 8,4,8,4), `fu5.py --config 0` (writes eval/fu5_est_<ranker>_0z.npz) and `fu5.py --collect`
  (writes eval/fu5_results_<ranker>_withz.json, which holds the four earlier configurations plus
  "step 1 broken-line with disc z bits"). Log `logs/discbits.log`; marker `logs/discbits.done`. About 12 minutes
  after the finisher (`finish_fu5.sh`) releases the lock.
- What to read when done: disc residual cores in eval/partb_windows_rkmx_out_d4_n50c_gz.json ("summary") against
  the regression-fitted step 1 (eval/partb_windows_rkmx_out_d4_n50c.json: ID1 class 2 49 / 77 um, ID2 class 2
  28 / 55 um; plain broken-line step 1: 64 / 86 and 43 / 63), and the headline rows in the _withz results.
  Criterion (coordinator): if the disc cores match the regression-fitted step 1 and the headline is not worse,
  the broken-line step 1 becomes the reported chain; otherwise report and leave it.
- CAUTION: `fu5.py --collect` WITHOUT DRB_DISC_BITS writes eval/fu5_results_<ranker>.json and also picks up the
  "0z" estimates if they exist (harmless: one more row).

## Update 17:31 CST: ranker size scan started (detached)

- `run_rankscan.sh` (nohup): rankers depth 3 x 10, 35, 50 trees and depth 4 x 20, 35 trees on the mixed chain, each
  through train, resel (outer slots 8/4/8/4), step1 (regression-fitted), pairs, window, cands, step2 (test and
  test_htt, inner slots 8,4,8,4) and `fu5.py --config 0`; then `fu6.py` collects all rankers with a config-0
  estimate (including 3 x 20 and 4 x 50) into `eval/fu6_rankscan.json` and prints one line per ranker into
  `logs/fu6_rankscan.log` (LUTs per pipeline high / low cost, share of a full tree, IL1 top-1, and per sample the
  b/c d0, prompt z0 [change against 4 x 50 with paired error], displaced d0, prompt d0, for the top choice and the
  inner top, second or skip at price 100). Log `logs/rankscan.log`, marker `logs/rankscan.done`. About 5 minutes per ranker once the
  two other detached scripts release the lock; all three share the guard lock, so only one job runs at a time.
- Not in the scan: input bit widths (12, 10, 8), not implemented (inputs would have to be rounded before training
  and prediction in `rank.features` and `partb.feats2`).
- If `fu6.py` ran before config 0 of rkmx_out_d3_n20c existed, rerun it:
  `DRB_SPLIT=mixed $PY -B run_guarded.py -- $PY -B fu6.py > $L/fu6_rankscan.log`.

## Update 17:35 CST

- The 3 x 20 slot-count rows (price 100) are in the write-up (item 1), from eval/fu5_results_rkmx_out_d3_n20c.json.
- Still running detached: run_discbits.sh, run_rankscan.sh (finish_fu5.sh should exit by itself).

## Update 17:38 CST

- Desk item added to item 5 in the write-up: why the grid store is about 100 times the raw content, and leaner
  organisations (sorted list + per-cell pointer: about 70 UltraRAM blocks per slice for +4 clocks).
- finish_fu5.sh is done (logs/fu5_finish.done). Still running: run_discbits.sh, then run_rankscan.sh.
- When discbits.done exists: compare eval/partb_windows_rkmx_out_d4_n50c_gz.json with the regression-fitted
  windows (ID1 class 2: 49 / 77 um; ID2 class 2: 28 / 55 um; plain broken-line: 64 / 86 and 43 / 63) and read the
  "z bits" rows of eval/fu5_results_rkmx_out_d4_n50c_withz.json; write the verdict into item 1.
- When rankscan.done exists: logs/fu6_rankscan.log has one line per ranker; write the table into a new "Item 3".

## Update 18:10 CST: board-budget step folded in

- All detached scripts finished (logs/fu5_finish.done, discbits.done, rankscan.done). Nothing is running.
- Written into TRAINING_STUDY.md: the disc group-bit verdict (NOT met: disc cores 56 / 81 and 35 / 58 against 49 / 77
  and 28 / 55; prompt z0 +1.5 +- 0.5 um worse; reported chain keeps the regression-fitted step 1), item 3 (ranker
  scan: knee at 140-190k LUTs per pipeline; depth 3 x 50 is the smallest within 1 um of 4 x 50 for inner top, second or skip choice),
  the sorted-list store as the assumed form in the budget, and a "Board budget and time slices" block in the
  one-page summary. The INTERIM marks are removed.
- Still not done: input bit widths (12, 10, 8) for the ranker; the VP1802 look-up (figures from memory, unverified).

## Update 2026-11-24: rulings of the physicist; small rerun started

- Rulings: (1) no track truncation, 104 per link is the limit, own pipelines per slice (design (a)) is the baseline,
  shared pipelines recorded as not applicable; output 6 links of the 25 Gb/s class for 208 tracks of 256 bits (4 for
  156). (2) The Versal board: VP1802 with 120 links (30 QSFP), each 25 Gb/s NRZ or 56 / 112 Gb/s PAM4. (3) The plain
  broken-line step 1 is the reported chain (no disc bits); regression-fitted step 1 becomes a comparison line.
  (4) Raw 32-bit clusters buffered in UltraRAM and unpacked just before the tracks.
- `run_fu7.sh` (nohup): `DRB_FU5_FULL=1 fu5.py --config 1` for both rankers (adds the inner top or second; writes
  eval/fu5_est_<ranker>_1full.npz), then `fu7.py` -> eval/fu7_reported_chain.json and logs/fu7_reported_chain.log;
  marker logs/fu7.done. About 6 minutes.

## Update 2026-11-24 16:36 CST: rulings applied

- Reported chain now: plain broken-line step 1 + broken-line final fit (ladder-bit tables, no disc bits), slots
  8/4/8/4, threshold 0.1, price 100, mixed training. Headline in eval/fu7_reported_chain.json (TTbar, H->tautau,
  combined; top choice, inner top or second, inner top, second or skip; regression-fitted step 1 as the comparison line) and at the top of
  TRAINING_STUDY.md's summary. Estimates of the broken-line chain: eval/fu5_est_<ranker>_1full.npz (keys top, x22,
  p100); the earlier eval/fu5_est_<ranker>_1.npz has top and p100 only.
- Board budget revised in TRAINING_STUDY.md ("Revision of 2026-11-24"): own pipelines per slice (shared pipelines =
  recorded study, not applicable); output 6 links (96-bit input, 208 tracks) or 4 (128-bit, 156); the VP1802 board
  with 120 links at 25 / 56 / 112 Gb/s; raw 32-bit cluster buffer + just-in-time unpacking (sorted list about
  95-150 UltraRAM blocks per slice; simple grid 480-870, or about 1,400 block RAMs).
- Still not done: input bit widths for the ranker; the VP1802 LUT / DSP / UltraRAM totals (from memory, unverified).
- Nothing is running. Internal disk free 18.1 GB on 2026-11-24 (it was 23.5 GB on 2026-11-22; this study writes only
  to WDMac, so the drop is not from it).

## Update 2026-11-24 16:38 CST: measured track-MVA designs in the budget

- TRAINING_STUDY.md, "Revision of 2026-11-24, continued": the three measured designs from SHARED_NETWORK.md (all
  trees 421k LUTs / 0 DSPs / 14 clocks; recommended 1,554 multiplications, 2,583 DSPs, 82k LUTs, 33-46 clocks; all in
  one network 10,052 DSPs, 229k LUTs, 36-50 clocks), the VP1802 slices table per ranker / cost case / fit / line
  rate, preprocessing as tables (0-300 DSPs) or arithmetic (300-1,900), and the full-chain latencies. Summary updated.
- Open reading to check with the shared-network agent: whether its tree LUTs are one copy (one pipeline) or both.

## Update 2026-11-24 16:41 CST

- Tree LUT figures corrected (confirmed by the shared-network agent: they were one copy): all trees 841,608 LUTs per
  slice, recommended design 98,302, all-in-one network 228,581 unchanged. VP1802 table and summary updated. All-trees
  rows now 1-2 slices (LUTs bind at every line rate); recommended rows' final counts unchanged.

## Update 2026-11-24 17:41 CST: final-tables step started

- Rulings: clean-track MVA as trees; start-radius = distilled output of the shared network; |d0| beside the d0
  variance in the network. Inner top, second or skip (9) is the comparison of interest; inner top or second has no
  "empty" option. VP1802 vendor figures given by the physicist: 3,360,896 LUTs, 6,721,792 FFs, 4,941 BRAM, 2,549 URAM,
  14,352 DSP58, 4 SLRs, 120 links. VU13P: 1,728,000 LUTs, 3,456,000 FFs, 2,688 BRAM, 1,280 URAM, 12,288 DSP48E2.
- Item 1 running detached: `run_fu8.sh` (DRB_FU5_FULL=1 DRB_FU5_BE=1 fu5.py --config 1 for both rankers ->
  eval/fu5_est_<ranker>_1fullbe.npz with keys top, x22, p100, be; then fu8.py -> eval/fu8_best_empty.json,
  logs/fu8_best_empty.log); marker logs/fu8.done.
- Remaining: item 2 (DSP packing look-ups), item 4 (queueing with one full slice / all full), item 3 (final tables
  at the TOP of TRAINING_STUDY.md), then hand back with the summary table and the stage classification.
- 17:45: item 2 look-ups done (DSP48E2 INT8 packing: two INT8 products sharing one operand, 1.75 MACs per DSP in
  practice, Xilinx WP486 via edge-ai-vision reprint; DSP58 INT8 mode: three-element 9x8 dot product into the
  post-adder, AMD AM004 design-entry page). Item 4 emulator mode `slices.py mix` added (one slice full, others
  TTbar; all full; no-drop queue); run it guarded: `$PY -B run_guarded.py -- $PY -B slices.py mix --periods 2000`.
- 17:47: item 1 done (eval/fu8_best_empty.json, logs/fu8_best_empty.log): inner {best,empty}^2 at price 100, TTbar:
  50x4 21.9 / 92.4 / 470 um (inner top, second or skip: 21.5 / 91.0 / 468; top 22.8 / 92.8 / 756); 20x3 23.4 / 96.3 / 529 (inner top, second or skip 22.3 / 94.5 / 542).
  Item 4 emulation done (eval/slices_mix.json, logs/slices_mix.log): no-drop shared queue, one slice full + others
  TTbar: P = 3 for k = 2-4 (99.9 % wait 6-11 clocks), P = 4 for k = 6 (3) and 9 (11); all slices full: P = 2k.
- 17:56: item 3 done: "## Final resource tables (2026-11-24)" is now at the top of TRAINING_STUDY.md (device table,
  stage table with alternatives and class A/B/C, (C) modifiers both ways with the queue tails, DSP packing with bit
  widths, the final-fit alternatives incl. {best,empty}^2, and the summary with three selections and slices per
  board for both pipeline models). Remaining: hand back.
- 17:50: clean-track trees in the final tables replaced by the measured choice (a) 100 x depth 3, 33,360 LUTs, 12
  clocks; (b) 100 x depth 4, 69,480 LUTs, 13 clocks; both parallel to the network (stage latency 33-46). Done.

## Update 2026-11-24 18:00 CST: fill-option step (rulings: fixed latency, no queues; no {best,empty}^2; one board per Apollo)

- etaoverlap.py (guarded): clusters reached by both eta halves -> eval/eta_overlap.json.
- Look-ups: no published SLL count per SLR boundary found for VU13P or VP1802 (UG949/UG909 say to read it from
  Vivado, NUM_TOP_SLLS); not quoted.
- Next: write the fill-option section into "Final resource tables" (interleave conditions; options i, ii, iii;
  drop the shared-queue rows and {best,empty}^2 from the tables), then hand back.
- 18:01: fill-option subsection written into "Final resource tables" (track rate reconciled; interleave conditions;
  per-unit blocks; fills i, ii-a, ii-b, iii with LUT/DSP/URAM/links/SLR/latency/boards; lean variant). Shared-queue
  rows and {best,empty}^2 removed from the tables (kept as one-line records). eta overlap measured: 2.0 % of window
  clusters reached by both eta halves. Done; hand back.

## Update 2026-11-24 18:15 CST: I/O ruling (4 track links per Apollo in, CL1 + GTT out); SCOPING.md now owned

- Ruling: per eta sector 2 input links at 25 Gb/s, 104 tracks of up to 192 bits (3 words; 2 tracks per 3 word
  clocks per eta sector); outputs to Correlator Layer 1 AND the GTT, 208 tracks of 256 bits each per nonant-slice;
  the GMT link assumed to stay on the Apollo (flag). Both eta sectors of a nonant in 1-2 SLRs, one cluster store.
- We now own doc-archive/fpga-build-scoping/SCOPING.md (sections 0 answer-first items 2 and 5, 5 device lines, 6,
  6.1 to align); backups (SCOPING.md.bak-vm1802) and HANDOFF_2026-11-24.md untouched.
- Plan: (1) new subsection in TRAINING_STUDY.md "Final resource tables" for this I/O (interleave at 360 MHz with
  0.67-per-clock streams; outputs; per-unit SLR packing; units per board; latency into CL1/GTT), old fill table kept
  as a recorded study; (2) SCOPING.md edits; (3) hand back.
- Items 1-4 for the I/O ruling written into TRAINING_STUDY.md ("The SmartPixels-augmented I/O" subsection; the old
  fill subsection retitled as a recorded study). Next: SCOPING.md.
- 18:17: SCOPING.md revised (header note; answer-first items 2 and 5; section 5 DSP58 and SLR lines; section 6 device
  table with the vendor figures, "140 (70)" vs the board's 120 links, the link-binding reading; section 6.1 rewritten
  as the per-unit budget). Sections 1-4, 7-9 untouched. SCOPING.md.bak-vm1802 and HANDOFF_2026-11-24.md untouched
  (md5 checked). SCOPING uses depth x trees for rankers (3 x 50 = depth 3, 50 trees); TS's I/O subsection writes
  trees x depth (50 x 3). Done; hand back.
- 18:19: forest sizes written "N trees of depth D" at the first mention of each size, "N trees × depth D" after, everywhere in TRAINING_STUDY.md and SCOPING.md (notation note at
  the top of each, in words); link latency 0.1-0.25 us marked as an unsourced estimate; a leftover of the old 6.1
  table in SCOPING.md removed. Backups untouched.
- 18:35: consolidated final tables written at the top of TRAINING_STUDY.md "Final resource tables" (VP1802 only, 360 MHz
  throughout, outputs to CL1 + GTT + GMT; output-link versions checked: one set in every version before the I/O
  ruling, two sets in it, three now; Apollo 2 x 96-bit links per destination vs our 6 per destination at 256 bits;
  per-word output table 96/128/192/256). Per unit: lean 514-656k LUTs, recommended 745-887k, best 1.09-1.23M;
  links 27-32 (18-28 shorter words); units per board lean 4 (4-6), recommended 3 (54 boards, 4 pipelines
  interleaved), best 2 (81; 3 at lower estimates); board latency 0.50-0.75 us (rec 0.57-0.74), links unsourced.
  Earlier versions demoted to recorded studies; final-fit [M] table moved up. SCOPING sections 0, 5, 6 updated
  (VP1802 only); sections 1-4 and 7-9 untouched (diffed), now owned by the build-plan agent. Calc:
  scratchpad c360/calc.py; pre-edit copies in scratchpad c360/. Hand back.
- 18:44: correction (coordinator misread): VU13P restored beside the VP1802 in the consolidated top of TS "Final
  resource tables" and in SCOPING sections 0, 5, 6. VU13P: all links 25 Gb/s (cluster links 32.75 as upper case),
  360 MHz, DSP48E2 packing /1.75; per unit 61 / 74 links at 256-bit outputs (49-74 over word sizes); units per
  board lean 2 (81 boards; 1 at 16,000 clusters), recommended 1 (162; 2 interleaved only at lower estimates), best
  1 (162, 63-71 % LUTs). VP1802 unchanged (lean 4/41, rec 3/54, best 2/81). Latency the same on both devices.
  Output word size a parameter (OUTPUT_FORMAT.md will set it). Calc: scratchpad c360/calc.py, calc_vu.py. Hand back.
- 19:12: documents moved: /Users/nmangane/smartpixels/doc-archive/br-gbl/ (old doc-archive/direct-regression-bdt is a
  link to it; code and WDMac data paths unchanged). TS retitled (boosted cluster ranking + broken-line fit, board
  budget, final resource tables); Part A labelled the earlier, abandoned attempt. New TS subsection "The fit stage
  like for like" (after the latency table): fixed fit 80 DSPs / 15-18 clk; per-track GBL solve 17 unknowns,
  dense 2,000-2,800 mult, banded 1,450-2,150 (Kleinwort O(n(m+1)^2), m=5, b=1), 17 sequential pivots ->
  294-374 clk (0.82-1.04 us) DSP58, 0.47-0.59 us if directions decouple; KF 8 updates 416-536 DSPs, 0.89-1.22 us;
  measured shortcut cost: prompt z0 core +3.5-4.2 um, chi2 tail 10.8 -> 18.2 %; alignment/material not measured.
  Hand back.

## Update 2026-11-24 22:03 CST: displacement-dependent leave-out price (the physicist's go of 2026-11-24)

- Plan (pre-declared 21:42-21:45, addendum 21:51): doc-archive/br-gbl/PRICE_CONDITION_PLAN.md; frozen copies in
  logs/PRICE_CONDITION_PLAN_*.md on WDMac. Write-up: TRAINING_STUDY.md section "A leave-out price that depends on how
  displaced the track looks" (before "Board budget and time slices").
- Code: pricecond.py (s1var, choice, explore, combos, tune, picks, test, report), pcond_diag.py, run_pcond_a.sh,
  run_pcond_b.sh. Outputs eval/pcond_*, logs/pcond_* on WDMac. Everything idempotent; nothing running.
- New: the broken-line step-1 chain for rkmx_out_d3_n50c (files with _g: step1, pairs, windows, cand2, step-2 forests
  in models/, partb_choice/partb_results for val only). Step-2 choices of every set come from the saved forests
  (pricecond.py choice), equal to partb's own files where both exist.
- Verdict: inner top, second or skip conditional price NOT met (both rankers; b/c-daughter d0 +0.9 / +1.5 um on TTbar test, small
  displaced gain); top-choice conditional inner threshold met for 50 x 3 (cut 1.5, threshold 0.2), not for 50 x 4.
  Recommendation: keep price 100 for the inner top, second or skip.
- TTbar 9, 10 and H->tautau 5 have now also shown the b/c effect of a displacement condition: any new condition form
  needs a fresh test sample (H->tautau 7, 8 are still clean).
- Not done: the lean selection's 20 x 3 ranker with the conditional threshold; a condition that spares b/c daughters;
  the displaced-trained second inner ranker (code path for one more candidate exists: pricecond.choose_general).

## Update 2026-11-24 22:45 CST: second inner ranker trained on displaced tracks (the physicist's go of 2026-11-24)

- Plan (pre-declared 22:16-22:22, before any training): doc-archive/br-gbl/DISPLACED_RANKER_PLAN.md; frozen copy
  logs/DISPLACED_RANKER_PLAN_as_declared_2026-11-24_2222.md on WDMac. Write-up: TRAINING_STUDY.md section "A second
  inner-surface ranker trained on displaced tracks" (before the price section).
- Code: dranker.py (look, train, select, cand, tune, test, report, extra), run_dr_a.sh (12 trials + selection +
  validation candidates), run_dr_b.sh (tuning), run_dr_c.sh (test, once). Outputs eval/dr_*, models/dr_*, logs/dr_*
  on WDMac. Every step idempotent; nothing running.
- Training class: matched, production radius > 1 mm, NOT b/c daughters (9,130 training tracks); same inputs and
  candidates as the prompt step-2 ranker; seeds 1-3, deployed the best by validation log-loss (seed 1 everywhere).
  Pairings: prompt 50 x 3 with displaced 20 x 3 and 50 x 3; prompt 50 x 4 with displaced 20 x 3 and 50 x 4.
- Verdict: inner top, plus the displaced ranker's top (two fits) does NOT replace inner top, second or skip (TTbar prompt z0 +2.4-3.3 um, b/c d0
  +1.2-1.9 um, 95 % width 1.21-1.31 x; displaced d0 equal); inner top, second or skip, plus the displaced ranker's top not met (prompt z0 +0.4-0.5 um at
  2.1-2.6 paired errors; displaced -37/-40 um on the 50 x 3 prompt side); inner top, plus the displaced ranker's top as an upgrade of the top choice
  met for 50 x 3 prompt + 20 x 3 displaced (-323 +- 39 um at +0.2 um prompt z0). Recommendation: keep inner top, second or skip.
- Cost [E]: inner top, plus the displaced ranker's top about 1,408 DSPs per unit (two fits + two chi2 at k = 8), i.e. saves about 810, not 1,700;
  displaced forests 72k (20 x 3) / 161k (50 x 3) / 255k (50 x 4) LUTs per unit; LUTs bind, units per board unchanged.
- Diagnostic after the test quote (validation only, not pre-declared): inner top or second, plus the displaced ranker's top within
  +0.3-1.2 um of inner top, second or skip in prompt z0 and -40 to -77 um in displaced d0, about 1,400 DSPs: candidate for a
  pre-declared test (needs a test sample decision: TTbar 9, 10 + H->tautau 5 now seen by two displacement studies).
- Not done: inner top, plus the displaced ranker's top with the lean selection's 20 x 3 prompt chain (rkmx_out_d3_n20c, broken-line chain exists).

## Update 2026-11-24 23:46 CST: inner top or second, plus the displaced ranker's top / top or second, plus the displaced ranker's top or second (the physicist's follow-up)

- Plan (pre-declared 23:15-23:17, before any validation number): doc-archive/br-gbl/DISPLACED_2X2_PLAN.md; frozen
  copy logs/DISPLACED_2X2_PLAN_as_declared_2026-11-24_2317.md on WDMac. Write-up: TRAINING_STUDY.md section "The inner
  inner top or second with the displaced ranker" (newest, before the displaced-ranker section).
- Code: dranker.py cand22 / tune22 / test22 / report22 (earlier commands unchanged), run_dr22.sh (waits for the shared
  guard lock; the angle x quantization sweep holds it between short jobs). Outputs eval/dr22_AAAA_OT_BRGBL_*,
  logs/dr22_AAAA_OT_BRGBL_* on WDMac. Nothing retrained (deployed displaced forests, seed 1). Nothing running.
- Options: inner top or second, plus the displaced ranker's top (5 fits); inner top or second, plus the displaced ranker's top or second (8 fits; empty per surface by
  the displaced best below t_d, one shared pattern). Grid t_d {0.2, 0.3, 0.5} x P_d {16, 30, 50, 100}; admissible
  within +0.1 um and 1.05 x of inner top, second or skip on validation; every pick landed on P_d 100.
- Verdict: success criterion (protected + displaced gain vs inner top, second or skip) not met on any of 8 lines (no gain, -7 to
  +24 um). Second reading "equivalent at fewer DSPs": inner top or second, plus the displaced ranker's top on all 4 lines, inner top or second, plus the displaced ranker's top or second on the two 50 x 4 lines. Inner top or second, plus the displaced ranker's top = inner top, second or skip
  within errors at about 1,400 DSPs per unit (-820), 5 fits, -3 clocks, +72k LUTs (20 x 3 displaced); units per board
  unchanged (LUT-bound); VU13P best-resolution unit goes over the 70 % LUT guide. Recommendation: keep inner top, second or skip;
  record A for a DSP-bound design.

## Update 2026-11-25 07:38 CST: combinatorics study (outer x inner matrix; what the inner top, second or skip catches) RUNNING

- Plan (pre-declared 07:13-07:16, before any number): doc-archive/br-gbl/COMBINATORICS_PLAN.md; frozen copy
  logs/COMBINATORICS_PLAN_as_declared_2026-11-25_0716.md on WDMac.
- Code: combi.py (diag, tables, recheck, variant, cells, report), lane_run.sh (one guarded job on the shared lane,
  waits for a free lock), run_combi.sh (skips finished steps; order: outer 00, 01, 10, 11, 02, 12, 20, 21, 22, T, each
  val + test; Part 1 diag after 00; then cells val, cells test). Outputs eval/cmb_AAAA_OT_BRGBL_*, logs/... on WDMac.
  After the runner: `bash lane_run.sh $L/cmb_AAAA_OT_BRGBL_report.log combi.py report` -> eval/cmb_AAAA_OT_BRGBL_report.md.
- FOUND 2026-11-25: partb.load2 reads partb.SUF, which only pricecond.choice set to "_g". dranker.py never set it, so
  the displaced ranker of the two 2026-11-24 studies was TRAINED and APPLIED on the REGRESSION-fitted step-1 chain's
  candidates (cand2_<R>_*, step1_<R>_*), not the broken-line chain's (_g). Prompt side unaffected. Fixed in dranker.py
  and combi.py (partb.SUF = SUF at import). The matrix's top-only row gives chains A and B with displaced candidates on
  the broken-line candidates (forests unchanged); the pairing evaluation also carries both displaced-ranker options "as reported earlier" and inner top, plus the displaced ranker's top both ways.
- Candidate rebuild: exact (combi.recand = partb.cands logic in memory, nano re-read, ~5-8 s for all files); 100 %
  identical to the stored _g candidates (eval/cmb_AAAA_OT_BRGBL_recheck_*.json). A first superset-based rebuild (OT-only
  window tables) missed about 2 % of candidates and was replaced (minor deviation, documented).

## Update 2026-11-25 08:14 CST: combinatorics study DONE

- Write-up: TRAINING_STUDY.md section "Outer × inner combinatorics, and what the inner top, second or skip catches" (newest, before
  "Inner top or second with the displaced ranker"); correction notes added at the top of the two 2026-11-24 sections.
- Result: keep outer top x inner top, second or skip at price 100. Pairings passing the declared rule: outer top, second or skip x inner top, second or skip
  (prompt z0 -0.8 +- 0.4, prompt d0 -0.3 +- 0.1 um) and outer top, second or skip x the two displaced-ranker options (prompt d0 -0.3), at the 2-error edge,
  about 9 x the step-2 hardware (21k DSPs, 2.4M LUTs per unit for outer and inner top, second or skip: fits neither device). Loss from the outer top
  choice vs outer true own clusters (inner top, second or skip): prompt z0 +3.3 +- 0.4, displaced d0 +191 +- 34 um; vs outer top, second or skip only
  +0.8 / -20. Outer top or second is worse than outer top. Inner top, second or skip's gain over inner top or second = empty options on far-displaced
  tracks (85 % of its displaced drops have no own cluster); on prompt tracks 46 % of its drops were the own top cluster.
- The partb.SUF slip: effect on chains A, B, 4 inside the errors (A 22.4 / 92.0 (1163) / 557 vs 22.3 / 92.0 (1155) /
  560); verdicts stand. Not redone: retraining the displaced forests on the broken-line candidates (choice for the
  physicist), inner top, second or skip, plus the displaced ranker's top at t_d 0.2, the other pairings.
- Nothing running. Outputs: eval/cmb_AAAA_OT_BRGBL_* (report.md = all tables), logs/cmb_AAAA_OT_BRGBL_*.

## Update 2026-11-25 09:43 CST: "top or skip" option added; plain names throughout

- Plan addendum (written before any number of it): COMBINATORICS_PLAN.md, frozen copy
  logs/COMBINATORICS_PLAN_with_addendum_2026-11-25_0922.md. Re-selection only (outer o00/o02/o20/o22, inner
  p00/p02/p20/p22 of the stored files); combi.py ROWS/COLS now carry the plain names; eval/cmb_AAAA_OT_BRGBL_cells_*,
  _report.md regenerated (first versions kept as *_v1).
- Result: outer top or skip x inner top, second or skip beats today's pairing on all five columns (combined test: prompt
  z0 -2.5 +- 0.3 um, 95 % -370, b/c d0 -1.1, prompt d0 -0.7, displaced d0 -55 +- 20); TTbar, H->tautau and validation
  agree. Cost: 4 x the step-2 hardware (9,360 DSPs, 1.06M LUTs per unit [E]). Next study proposed (not run): outer skip
  in the final fit only, today's inner candidates. Inner top or skip (outer top): keeps 97 % of the displaced d0 gain,
  42 % of the prompt z0 core gain, saves about 240 DSPs.
- Plain-name rename applied to every listed document (naming key at the top of TRAINING_STUDY.md; pointers at the
  other files' tops). Rename tool and pre-rename copies: scratchpad cmbdbg/rename.py, cmbdbg/before_rename/.
  Not renamed: verbatim quotes, the key tables, file/code names (cand22, dr22_*, x22, inner3x3 model dir, cells),
  grid-cell blocks in CLUSTER_PREPROCESSING.md, N = slots in TRANSFORMER_AND_CONDENSATION_LOOKUP.md, tree sizes,
  "TRUTH-ONLY" truth-leak markers of Parts A-C. Frozen WDMac plan copies untouched. Nothing running.

## Update 2026-11-25 10:30 CST: outer skip in the final fit only; which clusters get dropped

- Plan: COMBINATORICS_PLAN.md second addendum (09:55, before any number) and third addendum (10:15; the physicist's
  16-fit request and the dropped-cluster study). Frozen copies logs/COMBINATORICS_PLAN_with_addendum{2_..._0955,3_..._1015}.md.
- combi.py: variant refactored into gather / inner_sources / merged (outer-00 fits reproduce the stored ones exactly);
  new commands finalskip, fscells, fsreport, dropfits, dropped, dropreport; runners run_finalskip.sh, run_dropped.sh.
- Result (combined test): outer top or skip, never both, in the final fit only x inner top, second or skip (27 fits)
  passes the rule on 4 columns: prompt z0 -1.6 +- 0.2, 95 % -381, prompt d0 -0.5, displaced -47 +- 19 um (63 % / 103 %
  / 86 % of the step-1-rerun form's gains). The 36-fit form adds nothing. Outer and inner top or skip (16) final fit
  only: 95 % width only. Cost [E]: +3,490 DSPs, +20k LUTs per unit; VP1802 3 units only at the lower estimate (2 else),
  VU13P 1.
- Dropped clusters: IL1 / IL2 other-particle top choice with own in slots (prompt), IL1 / IL2 no own (displaced); the
  outer skip adds IL3 and ID3 / ID4 at |eta| 1.6-2.4. Flag: IL3 at |eta| 1.6-2.0 skipped 54 %, mostly own clusters.
- Drag reading confirmed (inner candidates spoiled by the moved step 1; the outer second is as often own as the top).
- The parallel agent (closed-form leave-one-out) reads eval/cmb_AAAA_OT_BRGBL_{val,test}_o<ab>.npz and
  _finalskip.npz: names kept stable. Nothing running. WDMac 9.5 GB free.
