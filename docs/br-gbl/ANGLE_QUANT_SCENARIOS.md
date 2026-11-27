# The BR-GBL chain in 4 angle scenarios × 4 quantization scenarios, AAAA (tracks_BRGBL)

> **Outputs deleted 2026-11-26 21:24 CST with the physicist's word:** the phase-1 folders `scenarios/BRGBL_AAAA_*` and `scenarios/tables_AAAA_*` on WDMac (8.8 GB), made on the chain before the fix package. The numbers below remain the record; the rerun on the final configuration rebuilds the folders. Kept: `scenarios/clusters`, the reports and the compare JSONs. List: `~/smartpixels/.agent-work/sp-review-2026-10/deleted_2026-11-26_direct_regression_bdt.txt`.


2026-11-24 22:30 to 2026-11-25 10:25 CST (clock read with `date`). Detector scenario AAAA; TTbar and H→ττ, 200
pileup. The plan was pre-declared before any validation width and any test number: `ANGLE_QUANT_PLAN.md` in this
folder, written 22:41-22:55; the first validation width was computed at 22:56. Its only later edit is the label change of
the naming ruling (2026-11-25). **The angles are placeholders from a stand-in CNN** (and,
in the truncated scenarios, the stand-in network's residual library). The sweep measures how the chain depends on the
angles and the bits, not the real sensor.

**Naming** (the physicist's ruling of 2026-11-25): a combination set is named by what each surface of a pair may take,
with the count.
- **"outer top, inner top, second or skip (9 combinations), price 100"** is today's selection, formerly called the
  inner 3 × 3.
- **"outer top, inner top (1 combination)"** is the top-only form.
- Rankers: 50 trees × depth 3 (recommended selection) and 50 trees × depth 4 (best resolution).

## Answer first

The headline is the recommended selection (50 trees × depth 3, outer top, inner top, second or skip, price 100), TTbar
test. Each change is against (both angles, notruncfloat) on the same tracks, ± the paired error. The full tables
follow below.

**1. The machinery is transparent.** Seed 1 of the reference (both angles, notruncfloat) reproduces the reported
chain exactly:
- tables, step-1 candidates, one-stage selections and step-1 estimates (difference 0.0);
- step-2 choices on the test files, array for array, for both rankers;
- trees_BRGBL on the reference tracks, equal to the track-MVA agent's, trial for trial.

**2. The position grid dominates.** The angles' 4 bits and the cap matter far less:

| quantization (both angles) | b/c-daughter d0 | prompt z0 core | displaced d0 |
|---|---|---|---|
| truncfloat (network angles, cap, float positions) | +0.8 ± 0.6 | +0.9 ± 0.4 | −11 ± 25 |
| trunc4744 (local y 150 µm, local x 18.75 µm) | **+3.5 ± 0.8** | **+32.3 ± 0.9** (91.6 → 123.9) | +25 ± 26 |
| trunc4444 (both 150 µm) | **+43.0 ± 2.1** (21.9 → 64.8, three times) | **+35.4 ± 1.0** | **+64 ± 32** |

- The 150 µm step of the local y (the z direction on the barrel, r on the discs) costs a third of the prompt z0 core.
- The 150 µm step of the local x (the rφ direction) triples the b/c-daughter d0 core.
- The fitted measurement errors absorb the grid, as declared. The χ² tails then shrink: tail share 17.4 → 12.8 % /
  8.7 %, and fewer wrong IL1 offers are left out (36 → 29 % / 18 %). The 95 % width of prompt z0 narrows
  (−129 / −156 µm).

**3. The non-bending angle carries the angles' value; the bending-plane angle carries little in this input form**
(notruncfloat, TTbar test):

| angle scenario | 50 trees × depth 3: prompt z0 core (95 %) | b/c d0 | 50 trees × depth 4: prompt z0 core (95 %) | top only, 50 trees × depth 3: prompt z0 core (95 %) |
|---|---|---|---|---|
| bending only | **+2.9 ± 0.4** (+170 ± 67) | −0.2 ± 0.4 | **+1.7 ± 0.4** (+77 ± 45) | **+4.7 ± 0.6** (+1393 ± 125) |
| non-bending only | +0.2 ± 0.4 (+53 ± 59) | −0.6 ± 0.4 | +0.4 ± 0.3 (+81 ± 43) | +0.7 ± 0.4 (+165 ± 88) |
| neither | **+4.4 ± 0.5** (+447 ± 89) | −0.4 ± 0.4 | **+2.8 ± 0.4** (+269 ± 78) | **+6.8 ± 0.7** (+1663 ± 162) |

- **At notruncfloat, b/c-daughter d0 does not depend on the angles** (all changes within 1.5 paired errors). Neither
  does displaced d0, within errors.
- **Prompt z0 depends on the non-bending angle:**
  - without it, the core is 2-3 µm wider and the 95 % width 0.1-0.2 mm wider;
  - without both, 3-4 µm and 0.3-0.5 mm;
  - the top-only form depends on it much more (95 % width doubles without it), because the 9 combinations' skip
    option covers part of what a missing angle lets through.
- On H→ττ the same pattern holds: bending only +1.9 ± 0.8 µm, non-bending only −0.5 ± 0.8 µm, neither +3.5 ± 1.1 µm.
  In H→ττ, prompt d0 takes the place of b/c d0; it moves by +0.7 and +1.3 µm.
- **Caveat on the bending-plane input:** see "Reading the angle results" below. On the discs the present input form
  mixes both angles and is poorly conditioned, so this sweep may understate the bending angle's value.

**4. The effects add.** Truncated angles and the cap add about 1 µm in prompt z0 to each angle scenario. Without
angles the quantized scenarios lose up to 6 µm more:
- trunc4744: +32.3 (both) → +37.8 ± 0.9 µm (neither);
- trunc4444: +35.4 → +41.6 ± 1.0 µm.
- The worst scenario (neither, trunc4444) is 133.2 µm prompt z0, 67.2 µm b/c d0 and 640 µm displaced d0, against
  91.6 / 21.9 / 499 µm.

**5. tracks_BRGBL are stored for all 16 scenarios.**
- Recommended selection, kept trial, every role file, in the track-MVA agent's format; made by its own
  `brgbl_chain` code.
- Checks per scenario: choices identical to the scenario's stored ones; the kept estimate equal to the stored
  combinations to 2 × 10⁻¹⁵.

**6. trees_BRGBL are held.**
- They were trained for 15 scenarios during the lifted hold (08:20-09:30), with the unchanged recipes and 20 trials.
- They are not evaluated, because the selection may change.
- The 16th scenario (neither, trunc4444) was not started.

## What was built

**Code** (`scratch_local/direct_regression_bdt/scenarios/`; the study's shared files untouched):
- `semul.py`: the emulation per file part (spixbits `emulate.base` + `emulate`, registry `arms.json`), one pass for all
  quantization scenarios.
- `sclus.py`: the scenario hook. It replaces the nano's six cluster columns per event (positions, direction,
  surface).
- Copies with the hook: `drb.py` (scenario folders), `build_table.py` (slim tables), `build_cand.py`, `partb.py`
  (hook; step-2 seed from the ranker name; cached step-1 model; lean step 2), `rank.py` (seed from the variant).
- `seval.py` (choices, the 9 combinations, validation metric, trial pick, test, comparison, the reference check),
  `stracks.py` (tracks_BRGBL with the track-MVA agent's code), `sreport.py` (tables).
- Runners: `run_semul.sh`, `run_scen.sh`, `run_all.sh`, `run_tracks.sh`; `gr.sh` (the shared guard, waits for the lock,
  leaves a 3 s pause after each job).

**Outputs** (`/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/`):
- `clusters/`: the emulation, 55 parts;
- `tables_AAAA_<quant>_cap-<kind>/`: per-file track tables, 7 sets;
- `BRGBL_AAAA_<angle>_<quant>/`: one folder per scenario;
- `compare_AAAA_<size>_BRGBL.json`, `report_AAAA_BRGBL.md`.

## Checks [M]

- **Emulation:** the spixbits cluster arrays are the nano's cluster table in the same order (55 parts); every
  cluster is on one of the chain's 8 surfaces with a module.
  - trunc4744 and trunc4444 have identical 4-bit angles and identical local-y steps; they differ only in the local x
    step (18.75 against 150 µm);
  - largest position shifts 9.4 µm (local x, trunc4744) and 75 µm (150 µm steps);
  - the cap leaves 98.75-99.0 % of clusters sent.
- **Frames and rebuilds** (probe, 5 training events):
  - barrel local x = φ̂, y = ẑ, normal = r̂; disc local x = φ̂, y = r̂, normal = ẑ;
  - the nano's global direction rebuilt from the local angles to 9 × 10⁻⁵ rad / 0.0045 in cot θ at the 99 % point;
  - positions to 0.2 µm (r) and 2.4 µm (z).
- **The reference reproduces the reported chain exactly** (seed 1 of both ranker sizes against the stored
  `rkmx_out_d4_n50c` / `rkmx_out_d3_n50c` broken-line chains):
  - tables, step-1 candidates, one-stage selections and step-1 estimates (difference 0.0);
  - step-2 choices on TTbar and H→ττ test, array for array.

## Definitions as run (summary of the plan)

- **Angles** (from the D121 module frames):
  - CMS local cot α (SmartPixels β) is the bending-plane angle on barrel and discs; CMS local cot β (SmartPixels α)
    is the non-bending one.
  - The rankers' inputs (both steps, every slot): dph, the cluster direction azimuth minus the track's (the bending
    plane), and dct, cluster cot θ minus track tan λ (non-bending).
  - An absent angle is replaced by the straight line from the origin through the cluster; the input that needs only
    absent angles is removed (missing value in every candidate).
  - The cap ranks by pT from the bending angle when that angle exists, else three at random by the cluster hash.
- **Quantization:** spixbits `emulate.base` + `emulate` with the registry specs:
  - notruncfloat = `implemented_now`, truncfloat = `network_float`, trunc4744 = `up_y_7b`, trunc4444 = `alloc_4444`;
  - positions moved along the module axes; directions rebuilt from the local angles;
  - unsent clusters are in no window and are not own clusters.
- **Per scenario:** tables, candidates, both one-stage and step-2 rankers retrained, windows, coefficient tables,
  prior and measurement errors re-derived from that scenario's training files.
  - 3 trials (seeds 1, 2, 3) per ranker size; the kept trial = the smallest validation prompt z0 core of outer top,
    inner top, second or skip; the test files run once for the kept trial.
- **Roles:** training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3; validation TTbar 8 + H→ττ 4; test TTbar 9, 10 + H→ττ 5.
  TTbar 4, 6 and H→ττ 7, 8 are never read.

## Reading the angle results

- **On the barrel, dph is the bending angle alone and is unchanged without the non-bending angle.** Own candidates,
  training file: median difference 6 × 10⁻⁶ rad.
- **On the discs the present dph mixes both angles and is poorly conditioned.**
  - The azimuth of the direction's transverse part is atan2(cot α, cot β), and the transverse part is small.
  - In the reference, 68 % of own disc candidates have |dph| below 1.55 rad, i.e. the input barely localises the own
    cluster.
  - In "bending only" the disc dph uses the straight-line cot β, so it is a different, better-conditioned quantity.
  - So this sweep measures the bending angle in today's global-frame form. A per-angle input (measured minus the
    track's predicted local cot α, and the same for cot β) would measure each angle's value more cleanly. Not tried.
- **The cap differs between the angle scenarios of a truncated quantization.**
  - Without the bending angle the cap is random: it removes 2.14 % of own IL1 clusters (0.56 % over all surfaces),
    against 1.39 % (0.36 %) when pT-ranked.
  - So "non-bending only" and "neither" in truncfloat, trunc4744 and trunc4444 include that loss.
- **The trials:** the validation prompt z0 spread over the three seeds is 0.04-1.18 µm (median 0.37 µm). No trial
  failed; the kept seed varies between scenarios.

## Choices for the physicist (each with the alternative)

1. **The cap without a bending angle.**
   - Done: three at random (a chip that does not measure the bending angle cannot rank by it).
   - Alternative: the chip ranks by an internal bending angle it does not send. The cap's cluster set would then be
     the same in every angle scenario, isolating the value of sending the angles. It is one extra cap kind per
     truncated quantization (3 scenarios to rerun, about 35 min each).
2. **The angle input form.**
   - Done: today's global-frame dph and dct, with an absent angle replaced by the straight line.
   - Alternative: per-angle local inputs (measured minus predicted local cot α; the same for cot β). These separate
     the angles on the discs, where today's dph is poorly conditioned. It changes the reference chain, so the sweep
     would be rerun (about 9 h of lane at today's pace).
3. **The position steps are the expensive part.**
   - trunc4744's 150 µm local-y step costs 32 µm of prompt z0;
   - trunc4444's 150 µm local-x step triples b/c-daughter d0.
   - The angle bits and the cap cost about 1 µm.
4. **The trees_BRGBL for 15 scenarios exist**, unevaluated. If the selection stays as it is, they are ready: about
   2 minutes of evaluation, plus one scenario of training (about 4 minutes). If the selection changes, they are
   retrained on the new tracks.

## Deviations from the plan

- **Minor:**
  - `partb` pairs and candidates run one file per process in the scenario copy (one process over 13 files passed
    1.4 GB with the hook's extra columns); identical code otherwise. The first run was killed and its truncated output
    removed; outputs are now verified to load before a step is skipped.
  - The reference's interim comparisons (13 scenarios, 50 draws) were made for drafting and then removed; the final
    comparison was rerun with 200 draws.
  - Extra report lines (the cap's own-cluster losses, the trials table).
- **Disk housekeeping, flagged:**
  - After each of 12 finished scenarios had its tracks_BRGBL stored, the runner removed that scenario's rebuildable
    intermediates. These were files made in this study: step-1 and step-2 candidate lists, own pairs, and non-kept
    trials' selections and combinations (about 0.5 GB per scenario).
  - It was stopped when the coordinator's "no deleting" arrived (07:30). The reference and the three "neither" scenarios of
    truncfloat, trunc4744 and trunc4444 keep everything.
  - `run_scen.sh` rebuilds any removed file (every step is idempotent).
- **Material: none.** No test file entered a choice; every definition is as declared.

## Resources and disk

- Every job through the shared guard (1.4 GB, 12 GB internal floor, one job at a time), 3 threads.
  - About 1,680 guarded jobs; one killed (the pairs job above).
  - Peaks up to 1.37 GB (the tracks_BRGBL jobs: 1.22-1.37 GB, the closest to the limit).
- Lane time:
  - 22:52-10:21 for the sweep (16 scenarios, 27-38 min each);
  - interleaved with the matrix agent's jobs from 07:30.
- **Internal disk** 21-23 GB free throughout.
- **WDMac:** 9.7 GB free at the end (99 % full).
  - This study's outputs: 9.9 GB in `scenarios/`:
    - 1.0 GB emulation;
    - 0.4-1.1 GB per scenario folder (the 12 cleaned ones about 0.42 GB, the others 0.8-1.1 GB);
    - 0.1 GB per scenario of tracks_BRGBL;
    - 2.7 GB of the 15 scenarios' trees_BRGBL, almost all of it the input caches (173 MB each).
  - **Estimate for the trees of all 16 scenarios: 2.9 GB** (181 MB each); 2.7 GB of it is already spent (the
    sixteenth adds 0.2 GB).
  - Nothing else is needed for them; the networks would add per scenario what the track-MVA agent's models take.

## Files

- **Plan:** `doc-archive/br-gbl/ANGLE_QUANT_PLAN.md` (no frozen copy was made; its only later edit is the naming labels).
- **Code:** `scratch_local/direct_regression_bdt/scenarios/`:
  - `semul.py`, `sclus.py`, and the copies with the hook: `drb.py`, `build_table.py`, `build_cand.py`, `partb.py`,
    `rank.py`;
  - `seval.py`, `stracks.py`, `smva.py`, `sreport.py`, probes (`probe_*.py`);
  - runners `run_semul.sh`, `run_scen.sh`, `run_all.sh`, `run_tracks.sh`, `run_final.sh`, `run_mva.sh`; `gr.sh`,
    `wait_status.sh`;
  - `BRGBL_SCENARIOS_FOR_MVA.md` (how the track-MVA code reads a scenario).
- **Outputs:** `/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/`:
  - `BRGBL_AAAA_<angle>_<quant>/`: `eval/spick_d3.json`, `spick_d4.json` (the kept trials), `stest_*`, `sval_*`,
    `tracks_BRGBL/<kept ranker>/`, `mva_BRGBL/` (15 scenarios, held);
  - `tables_AAAA_<quant>_cap-<kind>/`, `clusters/`;
  - `compare_AAAA_d3_BRGBL.json`, `compare_AAAA_d4_BRGBL.json`, `report_AAAA_BRGBL.md` (the tables below).

## The tables (generated by `scenarios/sreport.py` from the frozen outputs)

Core width in µm; in brackets the change against (both angles, notruncfloat) of the same ranker and form, on the same tracks, ± the paired error (event bootstrap, 200 draws). * = beyond 2 paired errors; **bold** = also at least 1 µm in prompt z0 or b/c-daughter d0, or 30 µm in displaced d0. H→ττ: prompt d0 in the b/c column (25 b/c daughters). Rates from the kept combination: own cluster kept on IL1 / wrong IL1 offers left out / own IL1 top clusters dropped / χ² tail share (probability below 1 %, matched tracks).

### 50 trees × depth 3 (recommended selection), outer top, inner top, second or skip (9 combinations), price 100, TTbar test (9, 10)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 21.9 (ref.) | 91.6 (ref.) | 1217 | 499 (ref.) | 38.1 | 0.932 / 36.1 % / 1.0 % / 17.4 % | out |
| both-angles | truncfloat | 22.7 (+0.8 ± 0.6) | 92.5 (+0.9 ± 0.4 *) | 1159 (-58 ± 55) | 487 (-11 ± 25) | 38.4 | 0.933 / 40.0 % / 1.1 % / 17.5 % | out |
| both-angles | trunc4744 | 25.3 (**+3.5 ± 0.8**) | 123.9 (**+32.3 ± 0.9**) | 1088 (-129 ± 63) | 524 (+25 ± 26) | 40.5 | 0.937 / 29.4 % / 0.6 % / 12.8 % | out |
| both-angles | trunc4444 | 64.8 (**+43.0 ± 2.1**) | 127.0 (**+35.4 ± 1.0**) | 1061 (-156 ± 60) | 562 (**+64 ± 32**) | 79.6 | 0.935 / 17.6 % / 0.2 % / 8.7 % | out |
| bending-only | notruncfloat | 21.7 (-0.2 ± 0.4) | 94.5 (**+2.9 ± 0.4**) | 1387 (+170 ± 67) | 494 (-5 ± 31) | 38.9 | 0.915 / 31.9 % / 0.8 % / 17.4 % | outs3 |
| bending-only | truncfloat | 23.3 (**+1.4 ± 0.6**) | 95.0 (**+3.4 ± 0.5**) | 1370 (+153 ± 68) | 510 (+11 ± 29) | 39.3 | 0.918 / 35.2 % / 0.7 % / 17.7 % | out |
| bending-only | trunc4744 | 25.7 (**+3.8 ± 0.9**) | 126.5 (**+34.9 ± 0.9**) | 1318 (+101 ± 65) | 532 (+33 ± 32) | 41.4 | 0.921 / 23.4 % / 0.4 % / 13.1 % | outs3 |
| bending-only | trunc4444 | 66.6 (**+44.7 ± 1.9**) | 130.3 (**+38.7 ± 1.0**) | 1367 (+150 ± 76) | 582 (**+83 ± 38**) | 80.8 | 0.917 / 13.0 % / 0.2 % / 9.2 % | outs3 |
| non-bending-only | notruncfloat | 21.3 (-0.6 ± 0.4) | 91.8 (+0.2 ± 0.4) | 1270 (+53 ± 59) | 524 (+26 ± 23) | 38.1 | 0.932 / 37.4 % / 1.1 % / 17.6 % | outs3 |
| non-bending-only | truncfloat | 23.3 (+1.4 ± 0.7) | 93.9 (**+2.3 ± 0.5**) | 1264 (+47 ± 65) | 499 (+1 ± 23) | 38.8 | 0.932 / 43.1 % / 1.2 % / 17.9 % | outs2 |
| non-bending-only | trunc4744 | 25.8 (**+3.9 ± 1.0**) | 125.6 (**+34.0 ± 0.9**) | 1279 (+62 ± 65) | 565 (**+66 ± 29**) | 40.9 | 0.936 / 30.8 % / 0.6 % / 13.3 % | out |
| non-bending-only | trunc4444 | 67.1 (**+45.2 ± 2.4**) | 128.8 (**+37.2 ± 1.0**) | 1177 (-40 ± 60) | 565 (**+66 ± 30**) | 80.3 | 0.934 / 17.3 % / 0.3 % / 9.1 % | outs3 |
| neither | notruncfloat | 21.5 (-0.4 ± 0.4) | 96.0 (**+4.4 ± 0.5**) | 1664 (+447 ± 89) | 522 (+24 ± 32) | 39.4 | 0.910 / 33.3 % / 0.9 % / 17.9 % | outs2 |
| neither | truncfloat | 23.7 (**+1.8 ± 0.8**) | 98.3 (**+6.7 ± 0.7**) | 1732 (+514 ± 88) | 531 (+32 ± 33) | 40.2 | 0.910 / 36.3 % / 0.9 % / 18.4 % | out |
| neither | trunc4744 | 26.3 (**+4.5 ± 1.1**) | 129.4 (**+37.8 ± 0.9**) | 1645 (+428 ± 72) | 557 (+58 ± 34) | 42.3 | 0.914 / 23.3 % / 0.4 % / 13.9 % | out |
| neither | trunc4444 | 67.2 (**+45.4 ± 2.3**) | 133.2 (**+41.6 ± 1.0**) | 1610 (+393 ± 80) | 640 (**+142 ± 34**) | 81.7 | 0.915 / 12.6 % / 0.2 % / 9.9 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.4 (1502) / 365 / 36.3 µm.

### 50 trees × depth 3 (recommended selection), outer top, inner top, second or skip (9 combinations), price 100, H→ττ test (5)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 38.6 (ref.) | 95.1 (ref.) | 1243 | 855 (ref.) | 38.6 | 0.931 / 35.4 % / 1.3 % / 16.7 % | out |
| both-angles | truncfloat | 39.0 (+0.4 ± 0.2) | 95.7 (+0.6 ± 0.8) | 1215 (-29 ± 105) | 856 (+1 ± 89) | 39.0 | 0.933 / 32.3 % / 1.4 % / 16.9 % | out |
| both-angles | trunc4744 | 40.6 (+2.0 ± 0.5 *) | 127.7 (**+32.6 ± 2.2**) | 1100 (-143 ± 120) | 875 (+20 ± 93) | 40.6 | 0.938 / 26.0 % / 0.6 % / 12.4 % | out |
| both-angles | trunc4444 | 79.7 (+41.1 ± 1.0 *) | 130.5 (**+35.5 ± 2.0**) | 1093 (-150 ± 117) | 859 (+4 ± 104) | 79.7 | 0.935 / 14.0 % / 0.3 % / 8.1 % | out |
| bending-only | notruncfloat | 39.3 (+0.7 ± 0.2 *) | 97.0 (**+1.9 ± 0.8**) | 1272 (+29 ± 108) | 849 (-6 ± 126) | 39.3 | 0.915 / 30.6 % / 1.0 % / 16.8 % | outs3 |
| bending-only | truncfloat | 39.9 (+1.3 ± 0.3 *) | 97.9 (**+2.9 ± 1.0**) | 1509 (+265 ± 156) | 911 (+55 ± 111) | 39.9 | 0.917 / 29.4 % / 1.0 % / 17.1 % | out |
| bending-only | trunc4744 | 41.7 (+3.1 ± 0.6 *) | 131.1 (**+36.0 ± 2.3**) | 1547 (+303 ± 136) | 969 (+114 ± 105) | 41.7 | 0.921 / 21.3 % / 0.4 % / 13.0 % | outs3 |
| bending-only | trunc4444 | 80.7 (+42.1 ± 0.9 *) | 132.4 (**+37.4 ± 2.1**) | 1445 (+202 ± 141) | 921 (+66 ± 111) | 80.7 | 0.918 / 7.3 % / 0.2 % / 8.6 % | outs3 |
| non-bending-only | notruncfloat | 38.7 (+0.0 ± 0.2) | 94.6 (-0.5 ± 0.8) | 1281 (+38 ± 108) | 823 (-32 ± 91) | 38.7 | 0.930 / 34.7 % / 1.4 % / 16.9 % | outs3 |
| non-bending-only | truncfloat | 39.4 (+0.8 ± 0.3 *) | 97.5 (**+2.5 ± 0.9**) | 1312 (+69 ± 127) | 800 (-55 ± 107) | 39.4 | 0.931 / 32.2 % / 1.4 % / 17.1 % | outs2 |
| non-bending-only | trunc4744 | 41.0 (+2.4 ± 0.5 *) | 128.7 (**+33.6 ± 2.4**) | 1263 (+19 ± 139) | 971 (+116 ± 125) | 41.0 | 0.937 / 23.6 % / 0.7 % / 12.7 % | out |
| non-bending-only | trunc4444 | 79.7 (+41.1 ± 1.0 *) | 132.0 (**+36.9 ± 2.2**) | 1179 (-64 ± 135) | 842 (-13 ± 126) | 79.7 | 0.934 / 18.2 % / 0.4 % / 8.7 % | outs3 |
| neither | notruncfloat | 39.9 (+1.3 ± 0.2 *) | 98.6 (**+3.5 ± 1.1**) | 1770 (+526 ± 211) | 868 (+13 ± 116) | 39.9 | 0.910 / 28.4 % / 1.0 % / 17.0 % | outs2 |
| neither | truncfloat | 40.4 (+1.8 ± 0.3 *) | 100.2 (**+5.1 ± 1.0**) | 1765 (+522 ± 204) | 951 (+96 ± 103) | 40.4 | 0.911 / 32.6 % / 1.0 % / 17.3 % | out |
| neither | trunc4744 | 42.0 (+3.4 ± 0.5 *) | 132.5 (**+37.5 ± 2.6**) | 1707 (+463 ± 153) | 983 (+128 ± 117) | 42.0 | 0.918 / 21.6 % / 0.4 % / 13.3 % | out |
| neither | trunc4444 | 81.5 (+42.9 ± 1.0 *) | 137.0 (**+41.9 ± 2.4**) | 1890 (+646 ± 168) | 895 (+40 ± 117) | 81.5 | 0.913 / 10.8 % / 0.3 % / 9.6 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 37.3 / 92.0 (1477) / 741 / 37.3 µm.

### 50 trees × depth 3 (recommended selection), outer top, inner top, second or skip (9 combinations), price 100, combined

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 21.9 (ref.) | 92.1 (ref.) | 1194 | 554 (ref.) | 38.2 | 0.932 / 35.9 % / 1.1 % / 17.3 % | out |
| both-angles | truncfloat | 22.6 (+0.7 ± 0.6) | 93.1 (+0.9 ± 0.3 *) | 1147 (-47 ± 44) | 534 (-20 ± 22) | 38.6 | 0.933 / 38.7 % / 1.2 % / 17.4 % | out |
| both-angles | trunc4744 | 25.4 (**+3.5 ± 0.9**) | 124.5 (**+32.4 ± 0.9**) | 1087 (-107 ± 49) | 577 (+23 ± 25) | 40.5 | 0.937 / 28.8 % / 0.6 % / 12.7 % | out |
| both-angles | trunc4444 | 64.7 (**+42.9 ± 1.9**) | 127.6 (**+35.5 ± 0.9**) | 1065 (-129 ± 50) | 610 (**+56 ± 27**) | 79.6 | 0.935 / 17.1 % / 0.2 % / 8.6 % | out |
| bending-only | notruncfloat | 21.5 (-0.3 ± 0.4) | 94.8 (**+2.7 ± 0.4**) | 1350 (+156 ± 50) | 556 (+1 ± 28) | 39.0 | 0.915 / 31.6 % / 0.8 % / 17.3 % | outs3 |
| bending-only | truncfloat | 23.1 (**+1.3 ± 0.6**) | 95.6 (**+3.4 ± 0.5**) | 1385 (+190 ± 61) | 572 (+18 ± 29) | 39.4 | 0.918 / 34.2 % / 0.8 % / 17.6 % | out |
| bending-only | trunc4744 | 25.8 (**+3.9 ± 0.9**) | 127.1 (**+35.0 ± 0.9**) | 1343 (+149 ± 61) | 593 (+39 ± 31) | 41.4 | 0.921 / 23.0 % / 0.4 % / 13.1 % | outs3 |
| bending-only | trunc4444 | 66.4 (**+44.6 ± 1.6**) | 130.7 (**+38.6 ± 0.9**) | 1385 (+191 ± 65) | 657 (**+103 ± 30**) | 80.7 | 0.917 / 12.1 % / 0.2 % / 9.1 % | outs3 |
| non-bending-only | notruncfloat | 21.2 (-0.6 ± 0.4) | 92.3 (+0.2 ± 0.3) | 1262 (+68 ± 51) | 575 (+20 ± 21) | 38.2 | 0.932 / 37.0 % / 1.1 % / 17.5 % | outs3 |
| non-bending-only | truncfloat | 23.1 (+1.3 ± 0.7) | 94.6 (**+2.4 ± 0.4**) | 1295 (+101 ± 50) | 554 (-0 ± 23) | 39.0 | 0.932 / 41.3 % / 1.2 % / 17.8 % | outs2 |
| non-bending-only | trunc4744 | 25.9 (**+4.0 ± 1.0**) | 126.2 (**+34.1 ± 0.8**) | 1268 (+73 ± 49) | 618 (**+63 ± 27**) | 40.9 | 0.936 / 29.6 % / 0.6 % / 13.2 % | out |
| non-bending-only | trunc4444 | 66.8 (**+44.9 ± 2.3**) | 129.4 (**+37.2 ± 0.9**) | 1169 (-25 ± 54) | 607 (+53 ± 28) | 80.1 | 0.934 / 17.5 % / 0.3 % / 9.0 % | outs3 |
| neither | notruncfloat | 21.4 (-0.4 ± 0.4) | 96.4 (**+4.3 ± 0.4**) | 1663 (+469 ± 73) | 589 (+35 ± 26) | 39.6 | 0.910 / 32.5 % / 0.9 % / 17.7 % | outs2 |
| neither | truncfloat | 23.5 (**+1.7 ± 0.7**) | 98.7 (**+6.5 ± 0.5**) | 1701 (+507 ± 71) | 601 (+46 ± 28) | 40.2 | 0.910 / 35.6 % / 0.9 % / 18.2 % | out |
| neither | trunc4744 | 26.5 (**+4.6 ± 1.1**) | 129.9 (**+37.8 ± 0.8**) | 1639 (+445 ± 64) | 605 (+51 ± 31) | 42.1 | 0.915 / 23.0 % / 0.4 % / 13.8 % | out |
| neither | trunc4444 | 66.5 (**+44.6 ± 2.0**) | 133.9 (**+41.7 ± 0.9**) | 1645 (+450 ± 76) | 676 (**+122 ± 31**) | 81.7 | 0.914 / 12.3 % / 0.2 % / 9.8 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.8 (1492) / 418 / 36.4 µm.

### 50 trees × depth 3 (recommended selection), outer top, inner top (1 combination), TTbar test (9, 10)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 23.9 (ref.) | 94.1 (ref.) | 1667 | 800 (ref.) | 39.0 | 0.937 / 0.0 % / 0.0 % / 21.8 % | out |
| both-angles | truncfloat | 24.8 (+1.0 ± 0.8) | 95.1 (+1.0 ± 0.5) | 1551 (-115 ± 86) | 742 (-58 ± 40) | 39.3 | 0.941 / 0.0 % / 0.0 % / 21.9 % | out |
| both-angles | trunc4744 | 27.1 (**+3.3 ± 1.1**) | 126.1 (**+32.0 ± 0.9**) | 1466 (-200 ± 83) | 723 (-76 ± 42) | 41.3 | 0.940 / 0.0 % / 0.0 % / 16.6 % | out |
| both-angles | trunc4444 | 65.6 (**+41.7 ± 2.2**) | 130.8 (**+36.7 ± 1.1**) | 1638 (-28 ± 85) | 628 (**-172 ± 39**) | 80.6 | 0.934 / 0.0 % / 0.0 % / 11.6 % | out |
| bending-only | notruncfloat | 23.1 (-0.8 ± 0.6) | 98.9 (**+4.7 ± 0.6**) | 3059 (+1393 ± 125) | 757 (-43 ± 39) | 40.5 | 0.911 / 0.0 % / 0.0 % / 22.2 % | outs3 |
| bending-only | truncfloat | 25.0 (+1.2 ± 0.8) | 100.8 (**+6.7 ± 0.8**) | 2851 (+1184 ± 128) | 778 (-21 ± 42) | 41.1 | 0.914 / 0.0 % / 0.0 % / 22.7 % | out |
| bending-only | trunc4744 | 27.4 (**+3.6 ± 1.1**) | 131.6 (**+37.4 ± 1.1**) | 2532 (+865 ± 110) | 814 (+14 ± 46) | 43.1 | 0.913 / 0.0 % / 0.0 % / 17.5 % | outs3 |
| bending-only | trunc4444 | 67.4 (**+43.5 ± 1.9**) | 136.6 (**+42.4 ± 1.2**) | 2691 (+1024 ± 107) | 682 (**-117 ± 41**) | 82.8 | 0.905 / 0.0 % / 0.0 % / 12.5 % | outs3 |
| non-bending-only | notruncfloat | 23.4 (-0.5 ± 0.5) | 94.8 (+0.7 ± 0.4) | 1832 (+165 ± 88) | 907 (**+108 ± 36**) | 39.0 | 0.937 / 0.0 % / 0.0 % / 22.1 % | outs3 |
| non-bending-only | truncfloat | 25.2 (+1.4 ± 1.0) | 97.0 (**+2.9 ± 0.5**) | 1842 (+175 ± 103) | 807 (+7 ± 35) | 40.0 | 0.940 / 0.0 % / 0.0 % / 22.7 % | outs2 |
| non-bending-only | trunc4744 | 27.2 (**+3.4 ± 1.3**) | 129.0 (**+34.8 ± 1.0**) | 1737 (+71 ± 92) | 850 (+50 ± 38) | 42.1 | 0.938 / 0.0 % / 0.0 % / 17.4 % | out |
| non-bending-only | trunc4444 | 69.0 (**+45.1 ± 2.8**) | 132.4 (**+38.2 ± 1.1**) | 1678 (+11 ± 88) | 644 (**-155 ± 37**) | 80.8 | 0.935 / 0.0 % / 0.0 % / 11.9 % | outs3 |
| neither | notruncfloat | 22.9 (-0.9 ± 0.6) | 101.0 (**+6.8 ± 0.7**) | 3330 (+1663 ± 162) | 816 (+17 ± 44) | 41.0 | 0.906 / 0.0 % / 0.0 % / 22.9 % | outs2 |
| neither | truncfloat | 25.2 (+1.3 ± 0.9) | 104.5 (**+10.3 ± 0.8**) | 3392 (+1725 ± 161) | 861 (+62 ± 44) | 42.1 | 0.907 / 0.0 % / 0.0 % / 23.8 % | out |
| neither | trunc4744 | 28.7 (**+4.9 ± 1.5**) | 135.8 (**+41.7 ± 1.1**) | 2942 (+1275 ± 107) | 801 (+1 ± 44) | 43.9 | 0.905 / 0.0 % / 0.0 % / 18.4 % | out |
| neither | trunc4444 | 68.6 (**+44.7 ± 2.5**) | 140.2 (**+46.0 ± 1.3**) | 3034 (+1368 ± 115) | 761 (-39 ± 41) | 84.0 | 0.901 / 0.0 % / 0.0 % / 13.4 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.4 (1502) / 365 / 36.3 µm.

### 50 trees × depth 3 (recommended selection), outer top, inner top (1 combination), H→ττ test (5)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 39.4 (ref.) | 97.8 (ref.) | 1747 | 1291 (ref.) | 39.4 | 0.940 / 0.0 % / 0.0 % / 21.4 % | out |
| both-angles | truncfloat | 39.3 (-0.1 ± 0.3) | 97.3 (-0.5 ± 0.9) | 1629 (-119 ± 207) | 1405 (+115 ± 141) | 39.3 | 0.944 / 0.0 % / 0.0 % / 21.3 % | out |
| both-angles | trunc4744 | 41.1 (+1.7 ± 0.5 *) | 130.4 (**+32.6 ± 2.3**) | 1411 (-336 ± 225) | 1343 (+52 ± 134) | 41.1 | 0.940 / 0.0 % / 0.0 % / 15.9 % | out |
| both-angles | trunc4444 | 80.1 (+40.6 ± 0.8 *) | 133.7 (**+35.9 ± 2.2**) | 1453 (-295 ± 201) | 1047 (-244 ± 123) | 80.1 | 0.938 / 0.0 % / 0.0 % / 11.2 % | out |
| bending-only | notruncfloat | 40.4 (+0.9 ± 0.3 *) | 100.7 (**+3.0 ± 1.4**) | 2674 (+927 ± 277) | 1364 (+73 ± 148) | 40.4 | 0.918 / 0.0 % / 0.0 % / 22.0 % | outs3 |
| bending-only | truncfloat | 40.5 (+1.1 ± 0.4 *) | 102.3 (**+4.5 ± 1.4**) | 2788 (+1041 ± 320) | 1403 (+113 ± 133) | 40.5 | 0.920 / 0.0 % / 0.0 % / 22.0 % | out |
| bending-only | trunc4744 | 42.6 (+3.1 ± 0.6 *) | 133.6 (**+35.8 ± 2.2**) | 2223 (+475 ± 223) | 1256 (-35 ± 153) | 42.6 | 0.917 / 0.0 % / 0.0 % / 17.1 % | outs3 |
| bending-only | trunc4444 | 82.0 (+42.6 ± 0.8 *) | 137.6 (**+39.8 ± 2.6**) | 2633 (+886 ± 253) | 1191 (-100 ± 141) | 82.0 | 0.907 / 0.0 % / 0.0 % / 11.7 % | outs3 |
| non-bending-only | notruncfloat | 39.5 (+0.0 ± 0.2) | 96.7 (-1.1 ± 0.8) | 1694 (-53 ± 179) | 1465 (+174 ± 127) | 39.5 | 0.942 / 0.0 % / 0.0 % / 21.6 % | outs3 |
| non-bending-only | truncfloat | 39.9 (+0.5 ± 0.3) | 99.5 (+1.8 ± 1.0) | 2000 (+253 ± 200) | 1480 (+189 ± 130) | 39.9 | 0.942 / 0.0 % / 0.0 % / 21.8 % | outs2 |
| non-bending-only | trunc4744 | 41.7 (+2.2 ± 0.5 *) | 132.0 (**+34.2 ± 2.3**) | 1816 (+68 ± 217) | 1393 (+102 ± 144) | 41.7 | 0.939 / 0.0 % / 0.0 % / 16.9 % | out |
| non-bending-only | trunc4444 | 80.3 (+40.8 ± 0.9 *) | 135.7 (**+37.9 ± 2.3**) | 1566 (-181 ± 213) | 1082 (-209 ± 145) | 80.3 | 0.935 / 0.0 % / 0.0 % / 11.8 % | outs3 |
| neither | notruncfloat | 41.1 (+1.7 ± 0.4 *) | 103.2 (**+5.4 ± 1.5**) | 3223 (+1475 ± 364) | 1344 (+54 ± 162) | 41.1 | 0.910 / 0.0 % / 0.0 % / 22.2 % | outs2 |
| neither | truncfloat | 41.7 (+2.3 ± 0.4 *) | 105.1 (**+7.3 ± 1.5**) | 3191 (+1444 ± 333) | 1558 (+268 ± 137) | 41.7 | 0.912 / 0.0 % / 0.0 % / 22.9 % | out |
| neither | trunc4744 | 43.3 (+3.9 ± 0.7 *) | 137.4 (**+39.6 ± 2.4**) | 2761 (+1014 ± 260) | 1339 (+49 ± 147) | 43.3 | 0.913 / 0.0 % / 0.0 % / 17.5 % | out |
| neither | trunc4444 | 83.0 (+43.6 ± 1.0 *) | 143.6 (**+45.8 ± 2.5**) | 3556 (+1809 ± 295) | 1067 (-224 ± 158) | 83.0 | 0.904 / 0.0 % / 0.0 % / 13.2 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 37.3 / 92.0 (1477) / 741 / 37.3 µm.

### 50 trees × depth 3 (recommended selection), outer top, inner top (1 combination), combined

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 23.6 (ref.) | 94.7 (ref.) | 1675 | 866 (ref.) | 39.0 | 0.938 / 0.0 % / 0.0 % / 21.7 % | out |
| both-angles | truncfloat | 24.7 (+1.1 ± 0.8) | 95.5 (+0.8 ± 0.4) | 1569 (-105 ± 78) | 822 (-44 ± 38) | 39.3 | 0.941 / 0.0 % / 0.0 % / 21.8 % | out |
| both-angles | trunc4744 | 27.2 (**+3.6 ± 1.1**) | 126.8 (**+32.1 ± 0.9**) | 1448 (-227 ± 85) | 805 (-61 ± 37) | 41.3 | 0.940 / 0.0 % / 0.0 % / 16.4 % | out |
| both-angles | trunc4444 | 65.1 (**+41.5 ± 1.9**) | 131.3 (**+36.6 ± 1.0**) | 1615 (-59 ± 83) | 680 (**-186 ± 39**) | 80.4 | 0.934 / 0.0 % / 0.0 % / 11.5 % | out |
| bending-only | notruncfloat | 23.0 (-0.7 ± 0.6) | 99.3 (**+4.6 ± 0.6**) | 3010 (+1335 ± 102) | 811 (-55 ± 37) | 40.4 | 0.913 / 0.0 % / 0.0 % / 22.2 % | outs3 |
| bending-only | truncfloat | 24.9 (+1.3 ± 0.7) | 101.1 (**+6.4 ± 0.7**) | 2842 (+1167 ± 111) | 866 (+0 ± 39) | 41.0 | 0.915 / 0.0 % / 0.0 % / 22.6 % | out |
| bending-only | trunc4744 | 27.6 (**+4.0 ± 1.1**) | 132.1 (**+37.4 ± 1.0**) | 2482 (+808 ± 102) | 889 (+23 ± 42) | 43.0 | 0.914 / 0.0 % / 0.0 % / 17.5 % | outs3 |
| bending-only | trunc4444 | 67.3 (**+43.7 ± 1.6**) | 136.8 (**+42.1 ± 1.0**) | 2693 (+1018 ± 104) | 739 (**-127 ± 43**) | 82.7 | 0.906 / 0.0 % / 0.0 % / 12.4 % | outs3 |
| non-bending-only | notruncfloat | 23.2 (-0.4 ± 0.5) | 95.1 (+0.4 ± 0.4) | 1810 (+135 ± 90) | 960 (**+94 ± 34**) | 39.1 | 0.938 / 0.0 % / 0.0 % / 22.0 % | outs3 |
| non-bending-only | truncfloat | 25.2 (+1.6 ± 0.9) | 97.4 (**+2.7 ± 0.5**) | 1870 (+196 ± 106) | 855 (-11 ± 36) | 40.0 | 0.940 / 0.0 % / 0.0 % / 22.5 % | outs2 |
| non-bending-only | trunc4744 | 27.3 (**+3.7 ± 1.1**) | 129.6 (**+34.9 ± 0.9**) | 1744 (+69 ± 89) | 904 (+38 ± 39) | 42.0 | 0.938 / 0.0 % / 0.0 % / 17.3 % | out |
| non-bending-only | trunc4444 | 68.8 (**+45.2 ± 2.6**) | 133.1 (**+38.4 ± 0.9**) | 1664 (-11 ± 81) | 709 (**-157 ± 40**) | 80.7 | 0.935 / 0.0 % / 0.0 % / 11.9 % | outs3 |
| neither | notruncfloat | 22.7 (-0.9 ± 0.6) | 101.5 (**+6.8 ± 0.7**) | 3326 (+1652 ± 147) | 870 (+4 ± 39) | 41.0 | 0.906 / 0.0 % / 0.0 % / 22.8 % | outs2 |
| neither | truncfloat | 25.0 (+1.4 ± 0.9) | 104.5 (**+9.8 ± 0.8**) | 3366 (+1691 ± 123) | 917 (+51 ± 42) | 42.0 | 0.908 / 0.0 % / 0.0 % / 23.6 % | out |
| neither | trunc4744 | 28.8 (**+5.2 ± 1.3**) | 136.0 (**+41.3 ± 1.0**) | 2928 (+1253 ± 108) | 867 (+1 ± 45) | 43.8 | 0.907 / 0.0 % / 0.0 % / 18.2 % | out |
| neither | trunc4444 | 67.9 (**+44.3 ± 2.3**) | 140.5 (**+45.9 ± 1.1**) | 3103 (+1429 ± 117) | 804 (-62 ± 41) | 83.8 | 0.902 / 0.0 % / 0.0 % / 13.3 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.8 (1492) / 418 / 36.4 µm.

### 50 trees × depth 4 (best resolution), outer top, inner top, second or skip (9 combinations), price 100, TTbar test (9, 10)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 21.5 (ref.) | 91.1 (ref.) | 1061 | 478 (ref.) | 37.8 | 0.935 / 32.6 % / 1.0 % / 17.2 % | outs2 |
| both-angles | truncfloat | 21.6 (+0.0 ± 0.5) | 91.5 (+0.4 ± 0.5) | 942 (-119 ± 45) | 476 (-2 ± 22) | 38.1 | 0.938 / 35.9 % / 1.0 % / 17.1 % | outs3 |
| both-angles | trunc4744 | 25.3 (**+3.7 ± 0.8**) | 123.3 (**+32.2 ± 0.9**) | 890 (-172 ± 48) | 482 (+4 ± 25) | 40.0 | 0.941 / 25.6 % / 0.5 % / 12.3 % | out |
| both-angles | trunc4444 | 64.2 (**+42.6 ± 2.0**) | 125.9 (**+34.8 ± 1.0**) | 953 (-108 ± 46) | 494 (+16 ± 27) | 79.3 | 0.938 / 14.7 % / 0.2 % / 8.1 % | outs3 |
| bending-only | notruncfloat | 21.4 (-0.2 ± 0.4) | 92.9 (**+1.7 ± 0.4**) | 1138 (+77 ± 45) | 490 (+13 ± 25) | 38.3 | 0.924 / 28.8 % / 0.7 % / 17.1 % | out |
| bending-only | truncfloat | 22.5 (+1.0 ± 0.6) | 94.2 (**+3.0 ± 0.5**) | 1140 (+78 ± 51) | 480 (+2 ± 22) | 39.0 | 0.924 / 32.0 % / 0.7 % / 17.5 % | outs3 |
| bending-only | trunc4744 | 25.7 (**+4.2 ± 0.8**) | 125.3 (**+34.2 ± 0.9**) | 1193 (+132 ± 57) | 500 (+23 ± 29) | 40.8 | 0.928 / 21.8 % / 0.3 % / 12.7 % | out |
| bending-only | trunc4444 | 65.1 (**+43.6 ± 2.0**) | 129.1 (**+38.0 ± 1.0**) | 1164 (+103 ± 55) | 563 (**+86 ± 29**) | 80.2 | 0.923 / 10.7 % / 0.1 % / 8.3 % | outs3 |
| non-bending-only | notruncfloat | 21.0 (-0.5 ± 0.4) | 91.5 (+0.4 ± 0.3) | 1142 (+81 ± 43) | 493 (+15 ± 19) | 37.9 | 0.935 / 33.7 % / 0.9 % / 17.3 % | outs2 |
| non-bending-only | truncfloat | 22.9 (**+1.4 ± 0.7**) | 93.5 (**+2.4 ± 0.5**) | 1091 (+30 ± 54) | 479 (+2 ± 22) | 38.5 | 0.935 / 36.5 % / 1.1 % / 17.4 % | outs2 |
| non-bending-only | trunc4744 | 26.0 (**+4.5 ± 0.9**) | 124.6 (**+33.4 ± 0.9**) | 1000 (-61 ± 42) | 508 (+30 ± 23) | 40.6 | 0.939 / 27.9 % / 0.6 % / 12.6 % | out |
| non-bending-only | trunc4444 | 65.9 (**+44.4 ± 2.3**) | 127.9 (**+36.7 ± 1.0**) | 1033 (-29 ± 45) | 568 (**+91 ± 27**) | 79.8 | 0.937 / 15.3 % / 0.2 % / 8.5 % | outs2 |
| neither | notruncfloat | 21.3 (-0.2 ± 0.4) | 93.9 (**+2.8 ± 0.4**) | 1330 (+269 ± 78) | 527 (+49 ± 27) | 38.5 | 0.921 / 27.5 % / 0.7 % / 17.3 % | outs2 |
| neither | truncfloat | 23.5 (**+2.0 ± 0.7**) | 96.6 (**+5.5 ± 0.6**) | 1428 (+366 ± 69) | 490 (+13 ± 29) | 39.5 | 0.920 / 32.1 % / 0.8 % / 17.8 % | out |
| neither | trunc4744 | 26.0 (**+4.4 ± 1.0**) | 127.3 (**+36.1 ± 0.9**) | 1406 (+345 ± 61) | 563 (**+85 ± 37**) | 41.6 | 0.924 / 20.4 % / 0.4 % / 13.2 % | outs3 |
| neither | trunc4444 | 66.9 (**+45.4 ± 2.5**) | 131.3 (**+40.2 ± 1.0**) | 1323 (+262 ± 66) | 576 (**+99 ± 33**) | 81.1 | 0.921 / 8.9 % / 0.2 % / 8.9 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.4 (1502) / 365 / 36.3 µm.

### 50 trees × depth 4 (best resolution), outer top, inner top, second or skip (9 combinations), price 100, H→ττ test (5)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 38.3 (ref.) | 94.0 (ref.) | 1043 | 823 (ref.) | 38.3 | 0.935 / 32.4 % / 1.2 % / 16.3 % | outs2 |
| both-angles | truncfloat | 38.5 (+0.3 ± 0.3) | 94.5 (+0.5 ± 0.8) | 1006 (-37 ± 80) | 762 (-61 ± 103) | 38.5 | 0.935 / 32.3 % / 1.1 % / 16.3 % | outs3 |
| both-angles | trunc4744 | 40.4 (+2.1 ± 0.5 *) | 128.1 (**+34.1 ± 2.1**) | 969 (-74 ± 80) | 860 (+37 ± 88) | 40.4 | 0.941 / 22.9 % / 0.5 % / 12.0 % | out |
| both-angles | trunc4444 | 79.4 (+41.2 ± 1.0 *) | 130.3 (**+36.3 ± 2.0**) | 1026 (-17 ± 78) | 887 (+64 ± 104) | 79.4 | 0.937 / 9.3 % / 0.2 % / 7.5 % | outs3 |
| bending-only | notruncfloat | 38.6 (+0.4 ± 0.2) | 95.7 (**+1.7 ± 0.8**) | 1104 (+61 ± 74) | 842 (+18 ± 107) | 38.6 | 0.925 / 22.5 % / 0.9 % / 16.6 % | out |
| bending-only | truncfloat | 39.3 (+1.0 ± 0.3 *) | 96.3 (**+2.3 ± 0.9**) | 1253 (+210 ± 95) | 892 (+69 ± 91) | 39.3 | 0.924 / 26.2 % / 0.8 % / 16.9 % | outs3 |
| bending-only | trunc4744 | 41.3 (+3.0 ± 0.6 *) | 128.8 (**+34.8 ± 2.1**) | 1276 (+233 ± 120) | 879 (+55 ± 118) | 41.3 | 0.928 / 19.9 % / 0.3 % / 12.4 % | out |
| bending-only | trunc4444 | 80.5 (+42.3 ± 0.9 *) | 132.3 (**+38.3 ± 2.1**) | 1329 (+286 ± 115) | 887 (+64 ± 100) | 80.5 | 0.922 / 8.1 % / 0.1 % / 8.2 % | outs3 |
| non-bending-only | notruncfloat | 38.6 (+0.3 ± 0.2) | 94.4 (+0.4 ± 0.7) | 1204 (+161 ± 100) | 850 (+27 ± 80) | 38.6 | 0.932 / 31.6 % / 1.3 % / 16.5 % | outs2 |
| non-bending-only | truncfloat | 39.2 (+1.0 ± 0.2 *) | 97.2 (**+3.2 ± 0.9**) | 1181 (+138 ± 104) | 823 (+0 ± 106) | 39.2 | 0.934 / 28.5 % / 1.4 % / 16.9 % | outs2 |
| non-bending-only | trunc4744 | 40.5 (+2.3 ± 0.5 *) | 127.7 (**+33.7 ± 2.1**) | 1084 (+41 ± 93) | 815 (-9 ± 117) | 40.5 | 0.940 / 25.0 % / 0.6 % / 12.3 % | out |
| non-bending-only | trunc4444 | 79.5 (+41.2 ± 1.0 *) | 131.8 (**+37.8 ± 2.1**) | 1027 (-16 ± 98) | 924 (+101 ± 114) | 79.5 | 0.938 / 13.7 % / 0.3 % / 8.3 % | outs2 |
| neither | notruncfloat | 39.3 (+1.0 ± 0.3 *) | 96.4 (**+2.4 ± 1.1**) | 1421 (+378 ± 181) | 938 (+114 ± 96) | 39.3 | 0.922 / 23.8 % / 0.9 % / 16.5 % | outs2 |
| neither | truncfloat | 39.8 (+1.5 ± 0.3 *) | 98.4 (**+4.4 ± 1.1**) | 1444 (+401 ± 168) | 885 (+62 ± 104) | 39.8 | 0.921 / 25.7 % / 0.8 % / 17.3 % | out |
| neither | trunc4744 | 41.3 (+3.0 ± 0.6 *) | 130.5 (**+36.5 ± 2.1**) | 1541 (+498 ± 129) | 944 (+121 ± 117) | 41.3 | 0.928 / 19.0 % / 0.3 % / 12.5 % | outs3 |
| neither | trunc4444 | 81.0 (+42.7 ± 0.9 *) | 135.5 (**+41.5 ± 2.0**) | 1451 (+408 ± 141) | 869 (+46 ± 94) | 81.0 | 0.919 / 6.4 % / 0.1 % / 8.5 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 37.3 / 92.0 (1477) / 741 / 37.3 µm.

### 50 trees × depth 4 (best resolution), outer top, inner top, second or skip (9 combinations), price 100, combined

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 21.4 (ref.) | 91.6 (ref.) | 1045 | 536 (ref.) | 37.9 | 0.935 / 32.5 % / 1.0 % / 17.0 % | outs2 |
| both-angles | truncfloat | 21.5 (+0.1 ± 0.5) | 92.1 (+0.5 ± 0.4) | 949 (-96 ± 35) | 519 (-17 ± 23) | 38.1 | 0.937 / 35.3 % / 1.0 % / 17.0 % | outs3 |
| both-angles | trunc4744 | 25.3 (**+3.9 ± 0.8**) | 124.0 (**+32.4 ± 0.9**) | 901 (-145 ± 39) | 534 (-2 ± 25) | 40.1 | 0.941 / 25.1 % / 0.5 % / 12.2 % | out |
| both-angles | trunc4444 | 63.9 (**+42.5 ± 1.7**) | 126.7 (**+35.1 ± 0.9**) | 968 (-77 ± 39) | 553 (+18 ± 26) | 79.3 | 0.938 / 13.8 % / 0.2 % / 8.0 % | outs3 |
| bending-only | notruncfloat | 21.3 (-0.1 ± 0.3) | 93.3 (**+1.7 ± 0.4**) | 1133 (+88 ± 39) | 548 (+12 ± 26) | 38.4 | 0.924 / 27.7 % / 0.7 % / 17.0 % | out |
| bending-only | truncfloat | 22.5 (+1.1 ± 0.5) | 94.6 (**+3.0 ± 0.4**) | 1159 (+114 ± 42) | 520 (-16 ± 26) | 39.0 | 0.924 / 31.0 % / 0.8 % / 17.4 % | outs3 |
| bending-only | trunc4744 | 25.9 (**+4.5 ± 0.9**) | 125.8 (**+34.2 ± 0.9**) | 1206 (+160 ± 55) | 543 (+8 ± 26) | 40.9 | 0.928 / 21.4 % / 0.3 % / 12.7 % | out |
| bending-only | trunc4444 | 64.9 (**+43.5 ± 1.6**) | 129.7 (**+38.0 ± 0.9**) | 1170 (+125 ± 51) | 614 (**+79 ± 30**) | 80.2 | 0.923 / 10.3 % / 0.1 % / 8.3 % | outs3 |
| non-bending-only | notruncfloat | 21.0 (-0.4 ± 0.4) | 92.0 (+0.4 ± 0.3) | 1136 (+91 ± 41) | 540 (+5 ± 21) | 38.0 | 0.934 / 33.4 % / 1.0 % / 17.1 % | outs2 |
| non-bending-only | truncfloat | 22.8 (**+1.4 ± 0.6**) | 94.2 (**+2.6 ± 0.4**) | 1095 (+49 ± 42) | 531 (-4 ± 22) | 38.6 | 0.935 / 35.2 % / 1.1 % / 17.3 % | outs2 |
| non-bending-only | trunc4744 | 26.0 (**+4.6 ± 0.9**) | 125.0 (**+33.4 ± 0.9**) | 1020 (-25 ± 39) | 561 (+25 ± 26) | 40.6 | 0.939 / 27.4 % / 0.6 % / 12.6 % | out |
| non-bending-only | trunc4444 | 65.5 (**+44.1 ± 2.0**) | 128.8 (**+37.1 ± 0.9**) | 1032 (-13 ± 45) | 613 (**+78 ± 27**) | 79.8 | 0.937 / 15.0 % / 0.2 % / 8.4 % | outs2 |
| neither | notruncfloat | 21.2 (-0.2 ± 0.4) | 94.4 (**+2.8 ± 0.4**) | 1346 (+301 ± 71) | 596 (**+60 ± 28**) | 38.6 | 0.921 / 26.9 % / 0.8 % / 17.1 % | outs2 |
| neither | truncfloat | 23.3 (**+1.8 ± 0.7**) | 96.8 (**+5.2 ± 0.5**) | 1452 (+406 ± 66) | 553 (+17 ± 27) | 39.5 | 0.920 / 31.0 % / 0.8 % / 17.7 % | out |
| neither | trunc4744 | 26.0 (**+4.6 ± 1.0**) | 127.7 (**+36.1 ± 0.9**) | 1427 (+382 ± 56) | 622 (**+86 ± 34**) | 41.5 | 0.924 / 20.2 % / 0.4 % / 13.1 % | outs3 |
| neither | trunc4444 | 66.9 (**+45.5 ± 2.2**) | 132.1 (**+40.5 ± 0.9**) | 1344 (+299 ± 64) | 612 (**+76 ± 28**) | 81.1 | 0.921 / 8.4 % / 0.2 % / 8.8 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.8 (1492) / 418 / 36.4 µm.

### 50 trees × depth 4 (best resolution), outer top, inner top (1 combination), TTbar test (9, 10)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 22.8 (ref.) | 92.7 (ref.) | 1356 | 744 (ref.) | 38.5 | 0.941 / 0.0 % / 0.0 % / 21.0 % | outs2 |
| both-angles | truncfloat | 23.8 (+1.0 ± 0.7) | 92.9 (+0.2 ± 0.5) | 1167 (-189 ± 74) | 673 (-71 ± 42) | 38.8 | 0.945 / 0.0 % / 0.0 % / 20.8 % | outs3 |
| both-angles | trunc4744 | 26.3 (**+3.6 ± 1.0**) | 125.2 (**+32.5 ± 0.9**) | 1139 (-217 ± 66) | 633 (**-110 ± 41**) | 40.8 | 0.944 / 0.0 % / 0.0 % / 15.5 % | out |
| both-angles | trunc4444 | 64.8 (**+42.0 ± 2.1**) | 128.6 (**+35.9 ± 1.0**) | 1311 (-45 ± 73) | 533 (**-211 ± 42**) | 79.9 | 0.939 / 0.0 % / 0.0 % / 10.4 % | outs3 |
| bending-only | notruncfloat | 22.6 (-0.1 ± 0.5) | 96.1 (**+3.4 ± 0.6**) | 2241 (+885 ± 116) | 786 (+43 ± 52) | 39.5 | 0.921 / 0.0 % / 0.0 % / 21.2 % | out |
| bending-only | truncfloat | 23.4 (+0.6 ± 0.7) | 98.5 (**+5.8 ± 0.7**) | 2279 (+923 ± 108) | 750 (+6 ± 43) | 40.4 | 0.921 / 0.0 % / 0.0 % / 21.7 % | outs3 |
| bending-only | trunc4744 | 26.7 (**+3.9 ± 1.0**) | 129.3 (**+36.6 ± 1.0**) | 2008 (+652 ± 97) | 707 (-36 ± 50) | 42.3 | 0.921 / 0.0 % / 0.0 % / 16.3 % | out |
| bending-only | trunc4444 | 66.3 (**+43.5 ± 2.2**) | 134.0 (**+41.3 ± 1.1**) | 2097 (+741 ± 99) | 670 (-74 ± 44) | 81.6 | 0.913 / 0.0 % / 0.0 % / 11.2 % | outs3 |
| non-bending-only | notruncfloat | 22.7 (-0.1 ± 0.5) | 93.1 (+0.4 ± 0.4) | 1460 (+104 ± 67) | 751 (+7 ± 38) | 38.5 | 0.941 / 0.0 % / 0.0 % / 21.0 % | outs2 |
| non-bending-only | truncfloat | 24.1 (+1.3 ± 0.9) | 95.4 (**+2.7 ± 0.6**) | 1336 (-20 ± 73) | 714 (-30 ± 42) | 39.3 | 0.943 / 0.0 % / 0.0 % / 21.4 % | outs2 |
| non-bending-only | trunc4744 | 27.1 (**+4.3 ± 1.2**) | 127.0 (**+34.3 ± 0.9**) | 1311 (-46 ± 77) | 711 (-33 ± 41) | 41.6 | 0.941 / 0.0 % / 0.0 % / 16.1 % | out |
| non-bending-only | trunc4444 | 66.6 (**+43.9 ± 2.2**) | 130.1 (**+37.4 ± 1.0**) | 1378 (+22 ± 74) | 641 (**-103 ± 43**) | 80.2 | 0.939 / 0.0 % / 0.0 % / 10.9 % | outs2 |
| neither | notruncfloat | 22.1 (-0.7 ± 0.6) | 97.0 (**+4.3 ± 0.6**) | 2442 (+1086 ± 141) | 825 (+81 ± 47) | 39.6 | 0.918 / 0.0 % / 0.0 % / 21.4 % | outs2 |
| neither | truncfloat | 24.7 (**+1.9 ± 0.9**) | 100.9 (**+8.2 ± 0.8**) | 2576 (+1219 ± 138) | 799 (+55 ± 51) | 40.9 | 0.918 / 0.0 % / 0.0 % / 22.4 % | out |
| neither | trunc4744 | 26.7 (**+4.0 ± 1.3**) | 132.6 (**+39.9 ± 1.1**) | 2388 (+1032 ± 129) | 805 (+62 ± 52) | 43.1 | 0.917 / 0.0 % / 0.0 % / 16.9 % | outs3 |
| neither | trunc4444 | 67.2 (**+44.5 ± 2.3**) | 136.5 (**+43.8 ± 1.1**) | 2511 (+1155 ± 101) | 698 (-46 ± 48) | 82.7 | 0.910 / 0.0 % / 0.0 % / 11.7 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.4 (1502) / 365 / 36.3 µm.

### 50 trees × depth 4 (best resolution), outer top, inner top (1 combination), H→ττ test (5)

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 38.9 (ref.) | 95.4 (ref.) | 1314 | 1407 (ref.) | 38.9 | 0.944 / 0.0 % / 0.0 % / 20.4 % | outs2 |
| both-angles | truncfloat | 38.9 (+0.0 ± 0.3) | 95.7 (+0.3 ± 1.1) | 1264 (-49 ± 206) | 1141 (-267 ± 136) | 38.9 | 0.946 / 0.0 % / 0.0 % / 20.2 % | outs3 |
| both-angles | trunc4744 | 41.0 (+2.1 ± 0.5 *) | 129.4 (**+34.0 ± 2.2**) | 1121 (-193 ± 201) | 1440 (+33 ± 124) | 41.0 | 0.944 / 0.0 % / 0.0 % / 15.0 % | out |
| both-angles | trunc4444 | 80.0 (+41.1 ± 1.0 *) | 131.7 (**+36.3 ± 2.0**) | 1319 (+5 ± 201) | 1147 (-261 ± 138) | 80.0 | 0.939 / 0.0 % / 0.0 % / 10.1 % | outs3 |
| bending-only | notruncfloat | 39.6 (+0.7 ± 0.3 *) | 98.3 (**+2.8 ± 1.3**) | 2017 (+703 ± 230) | 1140 (-268 ± 138) | 39.6 | 0.926 / 0.0 % / 0.0 % / 20.8 % | out |
| bending-only | truncfloat | 40.4 (+1.5 ± 0.3 *) | 99.5 (**+4.1 ± 1.3**) | 2315 (+1002 ± 223) | 1109 (**-298 ± 144**) | 40.4 | 0.925 / 0.0 % / 0.0 % / 21.0 % | outs3 |
| bending-only | trunc4744 | 42.1 (+3.2 ± 0.6 *) | 131.4 (**+36.0 ± 2.2**) | 2061 (+747 ± 229) | 1221 (-187 ± 166) | 42.1 | 0.924 / 0.0 % / 0.0 % / 15.7 % | out |
| bending-only | trunc4444 | 81.1 (+42.2 ± 0.9 *) | 135.5 (**+40.0 ± 2.4**) | 2244 (+930 ± 234) | 1034 (**-374 ± 144**) | 81.1 | 0.915 / 0.0 % / 0.0 % / 10.9 % | outs3 |
| non-bending-only | notruncfloat | 39.3 (+0.3 ± 0.2) | 95.4 (-0.0 ± 0.9) | 1531 (+217 ± 202) | 1387 (-21 ± 138) | 39.3 | 0.943 / 0.0 % / 0.0 % / 20.7 % | outs2 |
| non-bending-only | truncfloat | 39.3 (+0.4 ± 0.3) | 97.9 (**+2.5 ± 1.0**) | 1493 (+179 ± 213) | 1344 (-63 ± 154) | 39.3 | 0.947 / 0.0 % / 0.0 % / 20.7 % | outs2 |
| non-bending-only | trunc4744 | 41.0 (+2.1 ± 0.5 *) | 130.1 (**+34.6 ± 2.2**) | 1409 (+96 ± 208) | 1408 (+0 ± 137) | 41.0 | 0.942 / 0.0 % / 0.0 % / 15.7 % | out |
| non-bending-only | trunc4444 | 79.5 (+40.6 ± 1.0 *) | 133.4 (**+38.0 ± 2.0**) | 1382 (+69 ± 221) | 1056 (**-351 ± 150**) | 79.5 | 0.941 / 0.0 % / 0.0 % / 10.5 % | outs2 |
| neither | notruncfloat | 40.1 (+1.2 ± 0.3 *) | 98.8 (**+3.3 ± 1.4**) | 2516 (+1202 ± 249) | 1187 (-221 ± 152) | 40.1 | 0.922 / 0.0 % / 0.0 % / 21.0 % | outs2 |
| neither | truncfloat | 41.0 (+2.1 ± 0.4 *) | 103.1 (**+7.7 ± 1.4**) | 2875 (+1561 ± 298) | 1164 (-243 ± 173) | 41.0 | 0.920 / 0.0 % / 0.0 % / 21.8 % | out |
| neither | trunc4744 | 42.4 (+3.5 ± 0.6 *) | 133.9 (**+38.4 ± 2.2**) | 2478 (+1165 ± 246) | 1066 (**-341 ± 156**) | 42.4 | 0.921 / 0.0 % / 0.0 % / 16.1 % | outs3 |
| neither | trunc4444 | 81.7 (+42.8 ± 1.0 *) | 140.1 (**+44.7 ± 2.6**) | 2597 (+1283 ± 221) | 930 (**-477 ± 151**) | 81.7 | 0.909 / 0.0 % / 0.0 % / 11.2 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 37.3 / 92.0 (1477) / 741 / 37.3 µm.

### 50 trees × depth 4 (best resolution), outer top, inner top (1 combination), combined

| angle scenario | quantization | b/c d0 (H→ττ: prompt d0) | prompt z0 core | prompt z0 95 % | displaced d0 | prompt d0 | rates | kept trial |
|---|---|---|---|---|---|---|---|---|
| both-angles | notruncfloat | 22.6 (ref.) | 93.2 (ref.) | 1349 | 833 (ref.) | 38.6 | 0.941 / 0.0 % / 0.0 % / 20.9 % | outs2 |
| both-angles | truncfloat | 23.5 (+0.9 ± 0.7) | 93.3 (+0.1 ± 0.5) | 1182 (-168 ± 64) | 751 (-82 ± 43) | 38.8 | 0.945 / 0.0 % / 0.0 % / 20.7 % | outs3 |
| both-angles | trunc4744 | 26.5 (**+3.9 ± 1.0**) | 125.9 (**+32.7 ± 0.9**) | 1139 (-211 ± 63) | 739 (**-94 ± 37**) | 40.8 | 0.944 / 0.0 % / 0.0 % / 15.4 % | out |
| both-angles | trunc4444 | 64.5 (**+41.9 ± 1.8**) | 129.2 (**+36.0 ± 0.9**) | 1316 (-33 ± 65) | 629 (**-205 ± 41**) | 79.9 | 0.939 / 0.0 % / 0.0 % / 10.3 % | outs3 |
| bending-only | notruncfloat | 22.6 (-0.1 ± 0.5) | 96.4 (**+3.2 ± 0.5**) | 2192 (+842 ± 93) | 848 (+15 ± 45) | 39.5 | 0.922 / 0.0 % / 0.0 % / 21.1 % | out |
| bending-only | truncfloat | 23.3 (+0.7 ± 0.7) | 98.7 (**+5.5 ± 0.6**) | 2291 (+941 ± 92) | 829 (-4 ± 41) | 40.3 | 0.922 / 0.0 % / 0.0 % / 21.6 % | outs3 |
| bending-only | trunc4744 | 27.0 (**+4.4 ± 1.0**) | 129.7 (**+36.5 ± 1.0**) | 2028 (+678 ± 89) | 802 (-31 ± 46) | 42.2 | 0.921 / 0.0 % / 0.0 % / 16.2 % | out |
| bending-only | trunc4444 | 65.5 (**+42.9 ± 1.9**) | 134.3 (**+41.0 ± 1.0**) | 2125 (+775 ± 93) | 729 (**-104 ± 45**) | 81.5 | 0.914 / 0.0 % / 0.0 % / 11.2 % | outs3 |
| non-bending-only | notruncfloat | 22.6 (-0.0 ± 0.5) | 93.5 (+0.3 ± 0.4) | 1479 (+129 ± 69) | 808 (-25 ± 38) | 38.6 | 0.941 / 0.0 % / 0.0 % / 21.0 % | outs2 |
| non-bending-only | truncfloat | 24.0 (+1.4 ± 0.8) | 95.9 (**+2.6 ± 0.4**) | 1348 (-2 ± 63) | 788 (-45 ± 39) | 39.3 | 0.944 / 0.0 % / 0.0 % / 21.3 % | outs2 |
| non-bending-only | trunc4744 | 27.2 (**+4.6 ± 1.0**) | 127.5 (**+34.3 ± 0.9**) | 1325 (-24 ± 64) | 809 (-24 ± 44) | 41.5 | 0.941 / 0.0 % / 0.0 % / 16.0 % | out |
| non-bending-only | trunc4444 | 66.1 (**+43.5 ± 1.9**) | 130.7 (**+37.5 ± 1.0**) | 1374 (+24 ± 61) | 707 (**-126 ± 41**) | 80.1 | 0.939 / 0.0 % / 0.0 % / 10.8 % | outs2 |
| neither | notruncfloat | 22.0 (-0.6 ± 0.5) | 97.2 (**+4.0 ± 0.5**) | 2463 (+1113 ± 106) | 867 (+34 ± 44) | 39.7 | 0.919 / 0.0 % / 0.0 % / 21.4 % | outs2 |
| neither | truncfloat | 24.5 (**+1.9 ± 0.8**) | 101.2 (**+7.9 ± 0.7**) | 2625 (+1276 ± 108) | 859 (+25 ± 49) | 40.8 | 0.918 / 0.0 % / 0.0 % / 22.3 % | out |
| neither | trunc4744 | 26.9 (**+4.3 ± 1.2**) | 132.8 (**+39.6 ± 1.0**) | 2408 (+1059 ± 108) | 850 (+17 ± 47) | 43.0 | 0.917 / 0.0 % / 0.0 % / 16.8 % | outs3 |
| neither | trunc4444 | 66.9 (**+44.3 ± 2.1**) | 137.1 (**+43.9 ± 1.0**) | 2529 (+1180 ± 91) | 730 (**-103 ± 45**) | 82.5 | 0.910 / 0.0 % / 0.0 % / 11.6 % | outs3 |

seedlessRefit (as stored, notruncfloat) on the same tracks: 19.8 / 89.8 (1492) / 418 / 36.4 µm.

### Trials (validation, combined TTbar 8 + H→ττ 4: prompt z0 core of outer top, inner top, second or skip, µm; kept in bold)

| angle scenario | quantization | 50 trees × depth 3: seeds 1 / 2 / 3 | 50 trees × depth 4: seeds 1 / 2 / 3 |
|---|---|---|---|
| both-angles | notruncfloat | **93.7** / 93.8 / 94.1 | 93.3 / **92.8** / 93.1 |
| both-angles | truncfloat | **93.9** / 94.6 / 94.0 | 93.4 / 93.6 / **93.4** |
| both-angles | trunc4744 | **126.6** / 127.0 / 127.1 | **125.7** / 125.9 / 125.8 |
| both-angles | trunc4444 | **129.2** / 129.4 / 129.8 | 128.6 / 128.4 / **127.7** |
| bending-only | notruncfloat | 96.9 / 96.4 / **96.3** | **94.7** / 94.8 / 94.7 |
| bending-only | truncfloat | **97.8** / 98.1 / 97.9 | 96.7 / 96.1 / **95.6** |
| bending-only | trunc4744 | 130.2 / 130.0 / **129.9** | **128.0** / 128.1 / 128.4 |
| bending-only | trunc4444 | 132.7 / 132.5 / **132.0** | 130.7 / 130.7 / **130.5** |
| non-bending-only | notruncfloat | 94.6 / 94.5 / **94.5** | 93.6 / **93.3** / 93.9 |
| non-bending-only | truncfloat | 95.2 / **94.9** / 95.4 | 94.5 / **94.5** / 94.5 |
| non-bending-only | trunc4744 | **127.8** / 128.0 / 127.8 | **126.8** / 126.9 / 127.1 |
| non-bending-only | trunc4444 | 130.8 / 130.9 / **130.8** | 129.6 / **129.5** / 129.6 |
| neither | notruncfloat | 98.1 / **98.1** / 98.1 | 95.6 / **95.3** / 95.6 |
| neither | truncfloat | **99.3** / 99.9 / 100.2 | **97.4** / 98.0 / 98.1 |
| neither | trunc4744 | **132.3** / 132.7 / 132.5 | 130.9 / 131.2 / **130.7** |
| neither | trunc4444 | 135.0 / 134.8 / **134.5** | 133.5 / 133.3 / **133.3** |

### Own clusters removed by the cap (test files, matched tracks, crossed surfaces with an own cluster)

| quantization, cap | IL1 | all surfaces |
|---|---|---|
| truncfloat cap-pt | 1.39 % | 0.36 % |
| truncfloat cap-random | 2.14 % | 0.56 % |
| trunc4744 cap-pt | 1.39 % | 0.36 % |
| trunc4744 cap-random | 2.14 % | 0.56 % |
| trunc4444 cap-pt | 1.39 % | 0.36 % |
| trunc4444 cap-random | 2.14 % | 0.56 % |
