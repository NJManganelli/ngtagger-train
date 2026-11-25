# Resume notes: FPGA build by emulation only (started 2026-11-24 18:21 CST)

Ruling (physicist): no Vitis/Vivado for now; HLS / hls4ml / emulation only. Plan: `~/smartpixels/doc-archive/fpga-build-scoping/SCOPING.md`
sections 1-4 and 7-9 (this work owns them; sections 0, 5, 6 belong to the direct-regression study's agent).
Code: this folder. Outputs: `/Volumes/WDMac/smartpixels_scratch/fpga_emulation/` (OUT). Python:
`/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python`. Rules: one job at a time, <= 3 threads, peak < 1.4 GB
(measure each new script under `/usr/bin/time -l` on a short run), `df -m /` >= 12 GB before each job, nothing deleted,
no heavy-job lane, no installs.

## Stage 1: the clean-track trees, bit-accurate C++ emulation (AAAA)

Model: the present clean MVA = output 0 of `standard_retrain/models/final_alpha_beta_AAAA/booster_{prompt,displaced}.json`
(six-target boosters; the clean trees are those with tree_info == 0: 100 trees of depth 3 per window, 696 split nodes
each, all default_left = 0). Test tracks: the tree report's (27,417 prompt, 4,848 displaced; 175 events).

Files:
- `extract_clean_inputs.py` -> OUT/inputs_AAAA_clean.{npz,json} (done 18:24; peak 426 MB RSS, 1 s).

### Pre-declared format rule (written 18:27 CST, before any scan was run)
- Inputs: one common width W for all 81 inputs; per input a power-of-two binary point (free in hardware: which bits feed
  the comparator). Default range mode "threshold range": the binary point is the finest that keeps every threshold of
  both windows' clean forests strictly above the most negative code and at most the most positive code; values beyond
  saturate (exact for trees, since every threshold is inside). Alternative measured beside it: "training range" (binary
  point from the training tracks' largest |x|). Input codes = floor(x * 2^frac), saturated; NaN (none seen) -> the most
  positive code (all nodes send missing right).
- Thresholds: pre-rounded up to the input grid (t_code = ceil(t * 2^frac)): exact for inputs on the grid.
- Leaves and the base score: rounded to nearest on the score grid (2^-Fs); score integer bits from the bound
  |base| + sum over trees of max |leaf| (no overflow possible anywhere in the adder tree).
- Choice, on validation tracks only: the smallest W in {8, 10, 12, 14, 16} and the smallest Fs in {6, 8, 10, 12, 14}
  such that, in both windows, (a) >= 99.9 % of tracks keep their decision at the float model's 10 % working point and
  (b) the clean information changes by less than 0.0005 nats. Fs is chosen with float inputs, W with float leaves; the
  pair is then checked jointly on validation. Test tracks are used once, for the report.
- Bit-exactness criterion (C++ emulation vs the Python integer model of the same quantised forest): 0 LSB on every test
  track, both windows. Decisions and scores against the float model are reported, not required to be identical.

### First scan (18:29, validation) and an amendment written before the second scan (18:31)
- Fs: 12 is the smallest passing (prompt 2 of 11,232 decisions change; Fs 10 changes 27).
- W, signed codes for every input: **no W in {8, ..., 16} passes** in the prompt window (W 16: 46 of 11,232 decisions
  change, 99.59 %; information change -1.7e-5 nats, far inside 0.0005). The prompt working point sits where the score
  density is high (it keeps 70 % of the 97.7 % clean tracks), so any perturbation of a few 1e-3 in the logit flips tracks.
  Kept as `OUT/clean_scan_val_first_signed_W8-16.json`.
- Amendment (before the second scan): (1) inputs that are never negative (training tracks of both windows and every
  threshold) use all 2^W codes (top bit inverted; free in hardware); (2) the W list is extended to 18, 20, 22, 24 with the
  same rule. This is a deviation from the declared list, made because the declared list has no passing entry.

### Stage 1 result (18:40 CST): done
- Second scan (validation): the rule picks **W = 18** (threshold-range binary points, unsigned inputs use all codes) and
  **Fs = 12**; joint check on validation: prompt 99.911 % same decisions (10 of 11,232), information +1.3e-5 nats;
  displaced 100 %. `OUT/clean_scan_val.json`.
- `clean_trees_fixed.py export --W 18 --Fs 12` -> `OUT/clean_thr_W18_Fs12/` (conifer xilinxhls projects
  `conifer_{prompt,displaced}/`, test codes `test_codes_<w>.i32`, Python integer reference `ref_score_codes_<w>.npy`,
  float margins, leaf nodes). Peak 737 MB, 34 s. Score type ap_fixed<18,6> (bounds 30.8 prompt, 12.4 displaced).
- `clean_tb.cpp` + `build_clean_tb.sh`: stand-alone testbench calling the HLS top function, clang++ with hls4ml's ap
  headers. **Two compiles exceeded the 1.4 GB rule** (one -O2 compile of the whole testbench, 1.82 GB, 57 s; the
  displaced trees' -O1 compile, 1.51 GB, 17 s); nothing was killed. The script now defaults to -O0 (0.77 GB).
  conifer's own pybind bridge (`compile()`, -O3) was NOT run for that reason.
- `compare_clean.py --dir OUT/clean_thr_W18_Fs12` -> `agreement.{json,md}`:
  - **C++ vs Python integer model: 0 LSB, 0 tracks differ, both windows (27,417 + 4,848 test tracks).**
  - C++ vs float model: same decision at the 10 % working point 99.953 % prompt (13 changed), 99.979 % displaced (1);
    largest score difference 0.596 (prompt; a changed leaf), 0.0023 where no leaf changed; information +2.7e-5 / -2.1e-6
    nats; efficiency 0.6963 -> 0.6964 / unchanged. Changed decisions: 7 inputs within one LSB of a threshold (mostly
    final_var_z0 / final_var_d0: linear grids on variances spanning 4 decades), 7 score rounding at the cut.

## SCOPING.md rewrite (18:46 CST): done
- Sections 1-4 and 7-9 replaced for the emulation-only path (spliced by a script that refused to write if the file
  changed meanwhile; sections 0, 5, 6 and the header untouched). Copy of the file before the splice:
  `OUT/SCOPING.before-emulation-rewrite-2026-11-24.md`.
- Conflicts left for the owner of section 0 / the header: the header still says "nothing ... compiled"; section 0
  item 1 names da4ml as the network's primary path (the rewrite chooses hls4ml, section 3.3) and Vitis HLS for C
  simulation; item 4 lists installs as if planned. Codes Q1-Q8 / S0-S4 / L0-L5 were dropped in my sections.

## Stage 2: the broken-line fit (top choice), started 18:47
- `guard.py` (this folder): one job at a time, kills above 1.4 GB (child processes included, so compiles too), log in
  `OUT/logs/guarded_runs.log`. Every job from here on ran under it.
- `fit_dump.py` (imports the direct-regression code read only, DRB_SPLIT=mixed): builds the fixed ladder-bit tables
  from the training files (fu4.build) and dumps the top-choice final fit of the reported chain (broken-line step 1,
  ranker rkmx_out_d4_n50c, inner slots 8/4/8/4) per test track -> `OUT/fit_dump_rkmx_out_d4_n50c_top.npz`. Short run
  0.61 GB, full run 0.98 GB, 73 s. Checks: table sets with sign flips = the recorded per-track matrices exactly;
  refit from the dump vs the study's fit 7e-15; **vs the stored estimate eval/fu5_est_..._1full.npz "top": 0.0**.
  45,773 of 46,454 test tracks have a fit; 4,190 sets used (3,275 computed from the model).
- `fit_fixed.py export|compare [--fx-disc-v 15]` + `hls/bl_fit.{h,cpp}` (kernel) + `hls/bl_fit_tb.cpp` (testbench):
  formats fixed before comparing: residuals 18 bits (U 15, V 13 fractional bits), coefficients 18 bits with a binary
  point per (output, coordinate), products floored onto an accumulator with 6 guard bits, outputs rounded half up
  (d0, z0 LSB 0.038 um). Outputs `OUT/fit_top_rkmx_out_d4_n50c{,_discv15}/agreement.{json,md}`.
  - **C++ vs Python integer model: 0 LSB on all 5 outputs, all 45,773 tracks** (both variants).
  - C++ vs float fit: d0 RMS 0.21 um, 99.9 % 0.97 um, max 3.9 um; z0 RMS 1.19 um, 99.9 % 10.8 um, max 20 um. The
    residual rounding dominates (coefficient rounding alone: z0 RMS 0.16 um); worst z0 tracks are disc-only tracks
    (z0 coefficients -21 and +16 on the disc r residuals). With the disc V residuals at 15 fractional bits: z0 RMS
    0.68 um, 99.9 % 3.2 um, max 9.8 um.
  - Not done in this stage: chi2 (needed for the inner 3 x 3 choice), the key -> set pointer ROM in HLS (the set
    index is computed in Python), a measured physics check with truth (estimate: + 0.01 um on the z0 core in
    quadrature).
- `fit_physics.py` (guarded, 0.45 GB): core widths, C++ minus float, combined test sample: b/c d0 +0.02 +- 0.08 um,
  prompt z0 -0.01 +- 0.11 um, displaced d0 -0.10 +- 0.16 um (`OUT/fit_top_rkmx_out_d4_n50c/physics.json`).
- Written into SCOPING.md: section 4.5, the status lines of 3.0 / 3.2 / 7, question 5 of section 8 (19:00 CST).

## Side effects to know about
- `extract_clean_inputs.py` was run once without `-B` (18:24): Python wrote
  `~/smartpixels/scratch_local/track_mva_shared_network/__pycache__/snet.cpython-312.pyc` into the shared-network
  study's folder. Left in place (nothing deleted). Every later run uses `-B` (the guard also sets
  PYTHONDONTWRITEBYTECODE).
- Two compiles above 1.4 GB before the guard existed (see stage 1). Since then every job runs under `guard.py`.

## Next, in order (section 7 of SCOPING.md)
1. Stage 2 remainder: the key -> set pointer ROM in HLS; chi2 (y = P x, then x . y) with its formats; a residual-width
   scan (18 / 20 bits, per-surface binary points).
2. Stage 3: inner 3 x 3 (nine combinations, chi2 + 100 x empty, argmin with ties to the lowest index).
3. Stage 4: rankers via the clean-trees route (8 forests), one translation unit per forest at -O0.
4. Stage 5: network via hls4ml after the physicist's answer on rounding.

## 19:01 CST: handoff folded in, header and section 0 items 1 and 4 rewritten (coordinator's permission)
- SCOPING.md now stands alone. Added:
  - the six-target booster layout;
  - why the ruled network was chosen [D: SN];
  - the all-trees cost note (127k / 415k LUTs);
  - the pre-declared width rule, stated in 4.4;
  - the earlier plan's eight questions as they stand (section 8 table);
  - the note that hls4ml replaces the da4ml-first route.
- Not carried over, as superseded: the VM1802 retargeting, the track-rate reconciliation, the rescaling table, the
  "still to do" list.
- HANDOFF_2026-11-24.md was not edited.
- Section 0 item 5 still names HANDOFF_2026-11-24.md. It was not mine to change: only items 1 and 4 were allowed.
