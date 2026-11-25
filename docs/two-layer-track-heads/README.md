# Track heads for the two-layer detector scenarios AAII, IAAI, IIAA (CMSSW_20, D121)

2026-11-21 CST. The SmartPixels angles are placeholders and the cluster CNN is a stand-in: every number here is
reported as a number; no detector-design conclusion is drawn. Events are paired by (run, lumi, event); the study tier
is never joined to the slim tier.

Words used here:
- **Detector scenario**: AAAA, AAAI, IAAA, AAII, IAAI, IIAA (character k switches barrel layer k and disc k on (A) or
  off (I)); IIII is the outer-tracker-only control.
- **Quantization scenario**: notruncfloat ("unquantized, no cluster limit"), truncfloat (network float), trunc4744
  (4/7/4/4) and trunc4444 (4/4/4/4); the three "trunc" ones carry the cap of three clusters per 2.4 mm sub-area.
- **Refit tables**: the calibration tables the CMSSW refit reads (position and angle errors, material, the seed model,
  and the skip price of the two-layer hit choice), in `L1Trigger/Phase3SmartPixels/data/refit_v3/`.
  - The *current refit tables* (directory `v1`) are the ones every production so far used; the CMSSW default.
  - The *refit tables with the two AAII / IAAI skip-price entries* (directory `v2`) are the same tables plus two
    entries of the skip price that only AAII and IAAI visit: barrel layer 2 visited first (AAII), barrel layer 3
    visited first by a track going to the discs (IAAI). The current tables fill those two by falling back to the
    layer's later-visit value. Nothing else differs.
- **Track heads**: the six track-quality heads (clean, and the log-widths of d0, z0, tanL, 1/R, φ) and the start-radius
  head.

## Conclusions

1. **AAII, IAAI and IIAA now have every track head that AAAA, AAAI and IAAA have, made with the same recipes.**
   The heads are:
   - the CMSSW reference heads (the tagger tier's `head_*` columns);
   - the 20-trial retrained heads of both track collections;
   - the start-radius head in its study-tier form;
   - the six track-quality heads at notruncfloat, truncfloat, trunc4744 and trunc4444.

   The one exception is the reduced-form start-radius head per (detector scenario, quantization scenario). Its recipe
   (the four-variant embedding plan, package 7) has no training entry point yet. Not done.
2. **Head quality follows the tracks** (prompt window, CMSSW heads, common test events):
   - AAII is close to AAAA in d0 (W 35.2 against 34.6 µm) but wider in z0 (125.5 against 98.9 µm).
   - IAAI is close to IAAA in d0 (66.4 against 66.1 µm), with z0 at 198.8 against 177.4 µm.
   - IIAA is the widest (87.6 µm in d0).
   - The clean head reaches AUC 0.89-0.93 (prompt) and 0.983-0.991 (displaced).

   Across the quantization scenarios the two new scenarios behave like their neighbours: truncfloat costs up to
   1.5 µm in prompt d0 width, trunc4744 up to 4 µm, and trunc4444 doubles AAII's (70.0 µm) as it does AAAA's.
3. **The refit tables with the two AAII / IAAI skip-price entries** were derived with the current tables' recipe and
   passed every criterion fixed in advance:
   - C1b's coverage check on files 4 and 6;
   - an export in which only those two entries differ;
   - the CMSSW unit test;
   - the re-production criterion on all 13 files.

   They are committed beside the current tables (CMSSW 2641ffeb006). **The default is unchanged.** AAII and IAAI were
   re-produced on them, and their heads are trained on that production. On TTbar file 5 they take 19 % (AAII) and 3.8 %
   (IAAI) of the skip windows off the fallback, with the d0 and z0 widths unchanged within errors.
4. **Input to the default decision.** On 100 events of TTbar file 4, AAAA, AAAI, IAAA and IIAA are bit-identical under
   both table sets; only the `smartPixelsRefit` string differs. Switching the default would change only AAII and IAAI
   on these events. That decision is the physicist's.
5. **The generator writes the heads of all seven scenarios into every tier.** A 10-event job with AAAA, AAAI, IAAA,
   AAII, IAAI, IIAA and IIII, study and tagger tiers, on the new tables, passes:
   - the comparisons with the earlier outputs;
   - the merged-against-single-scenario comparison;
   - exact head parity against the boosters in every scenario and tier.

   The staged models (78) are in `heads_cmssw_notruncfloat_v2/`. The study tier now carries the head columns
   (+0.13 % size), as ruled.
6. **The side questions:**
   - Choosing among seeds is not distinguishable from the deterministic fit (`results/seed_spread.md`).
   - Today's heads are flat in training-sample size in 111 of 126 cases. Three times the tree complexity helps
     mainly the prompt-window 1/R head, by about 1 % in width (`results/learning_curve.md`).
7. **Still open:**
   - the reduced-form start-radius head;
   - the CMSSW_17 port (48500ca9f6a needs three of the CMSSW commits);
   - the start-radius learning curve (about 35-40 lane minutes, waiting for a go);
   - the proposed smaller form of the refit-tables commit;
   - the default switch.

## Head quality beside AAAA / AAAI / IAAA

Full tables: `results/tables_reference.md` (CMSSW heads, retrained heads of both collections, start-radius head; on
the common test events and on every test event of each recipe) and `results/quantization_heads_two_layer.md`.
Underlying JSON: `results/heads_*_quality.json`, `results/start_radius_two_layer_*.json`.

**CMSSW heads** (the tagger tier's `head_*` columns), extended collection, 230 common test events (± event bootstrap).
Start radius: the start-radius head (cumulative form), efficiency for "beyond the first crossed surface" at 10 % of the
"0.1 cm to the first surface" background, prompt / extended collection. The first crossed surface differs per
scenario, so these populations differ.

| detector scenario | prompt: test tracks | clean AUC | d0 W [µm] | d0 1-sigma coverage | z0 W [µm] | displaced: clean AUC | d0 W [µm] | z0 W [µm] | start radius, prompt / extended |
|---|---|---|---|---|---|---|---|---|---|
| AAAA | 37,966 | 0.891 ± 0.005 | 34.6 ± 0.3 | 0.721 | 98.9 ± 1.9 | 0.9908 | 2059 ± 52 | 6032 ± 190 | 0.79 / 0.82 (± 0.02) |
| AAAI | 37,854 | 0.892 ± 0.005 | 34.6 ± 0.3 | 0.722 | 101.8 ± 2.2 | 0.9903 | 2136 ± 53 | 6708 ± 245 | 0.82 / 0.82 |
| IAAA | 36,035 | 0.922 ± 0.006 | 66.1 ± 0.4 | 0.673 | 177.4 ± 2.2 | 0.9883 | 1629 ± 39 | 5027 ± 172 | 0.81 / 0.82 |
| **AAII** | 37,245 | 0.899 ± 0.006 | 35.2 ± 0.3 | 0.727 | 125.5 ± 7.2 | 0.9830 | 2186 ± 45 | 7499 ± 267 | 0.75 / 0.80 |
| **IAAI** | 35,908 | 0.913 ± 0.006 | 66.4 ± 0.4 | 0.675 | 198.8 ± 3.1 | 0.9868 | 1756 ± 49 | 5315 ± 171 | 0.80 / 0.82 |
| **IIAA** | 28,708 | 0.926 ± 0.007 | 87.6 ± 0.4 | 0.642 | 322.5 ± 9.2 | 0.9880 | 1169 ± 26 | 3697 ± 117 | 0.84 / 0.84 |

**Heads retrained per quantization scenario** (the recipe of AAAA / AAAI / IAAA: replay inputs on the enlarged prompt
sample, 20 trials). d0 head width W [µm], prompt window, 175 common test events, each scenario's own heads.
notruncfloat: today's heads on today's tracks.

| detector scenario | notruncfloat | truncfloat | trunc4744 | trunc4444 |
|---|---|---|---|---|
| AAAA | 34.7 | 35.9 | 37.9 | 68.6 |
| AAAI | 34.9 | 36.0 | 38.0 | 69.2 |
| IAAA | 66.3 | 66.2 | 68.1 | 90.8 |
| **AAII** | 35.3 | 36.8 | 39.0 | 70.0 |
| **IAAI** | 66.5 | 66.9 | 68.8 | 91.3 |
| **IIAA** | 87.7 | 87.8 | 89.6 | 104.7 |

The z0 heads, the displaced window and the gain of retraining (G, with its recalibration and retraining parts) are in
`results/quantization_heads_two_layer.md`.

## The refit tables with the two AAII / IAAI skip-price entries

Plan with review: `PLAN_payload_v2.md`. Every criterion below was fixed before running.

- **The two entries.** AAII and IAAI reach two first-visit bins that no earlier scenario filled:
  - code 2, first visit: barrel layer 2 visited first (AAII);
  - code 103, first visit: barrel layer 3 visited first by a track going to the discs (IAAI).

  The current tables fall back to the layer's later-visit value for both. The bins were chosen by a rule fixed in
  advance: every first-visit bin below 200 values in the current tables that AAII / IAAI fill with at least 200. Code
  102, first visit, stays below 200 and keeps its fallback.
- **Derivation:** the recipe of the current tables (C1b: the 99 % gate cut) on the first AAII / IAAI production, fit
  files TTbar 1, 2, 3, 5 and 7-10. Results:

  | entry | values | price, xyab: fallback → fitted | price, xy: fallback → fitted |
  |---|---|---|---|
  | code 2, first visit | 68,843 | 179.15 → 124.14 | 123.5 → 67.0 |
  | code 103, first visit | 10,758 | 129.45 → 83.32 | 118.4 → 71.3 |

  The tool files match the provenance of the current tables, and D5 = 0 on every fit file.
- **Coverage check** (C1b's own judgement on the known-good file 4 and the gate file 6): coverage 0.986-0.991
  against 0.99, |z| ≤ 1.4, pooled shortfall bound ≤ 0.003 (limit 0.005). PASS; nothing MATERIAL or MINOR.
- **Export:** re-exporting the current set reproduces `refit_v3/v1` byte for byte. The new set differs only in
  `skip_price.json`, and only at the two entries.
- **CMSSW:**
  - `testSmartPixelsRefitV3` passes against both sets (26,996 assertions each).
  - Committed as `data/refit_v3/v2` (2641ffeb006). **The default stays the current tables** until the physicist says
    otherwise; a job selects the new set with `smartPixelsNanoParams(process, v3={"payloadManifest": ...})` or
    `makeStreamlinedNano.py --refit-v3-payload`.
- **Re-production of AAII and IAAI on the new tables** (13 input files):
  - Every output holds canon_v5's events, refit v3, accepted hits only on its active surfaces, and the new tables in
    its `smartPixelsRefit` marker.
  - Criterion (MATERIAL) PASS on all 13 files: no table that is identical between the AAII and IAAI files of an input
    changed (43-44 such tables per file). Only the SmartPixels tables and the objects built from them per scenario
    changed: 8-40 tables in AAII, 4-17 in IAAI.
- **Effect** (TTbar file 5, reported):

  | scenario | skip windows on the fallback: current → new | d0 68 % width [µm] | z0 68 % width [µm] |
  |---|---|---|---|
  | AAII | 8,687 of 46,848 (19 %) → none | 37.5 ± 0.5 under both | 96.0 → 96.1 ± 1.3 |
  | IAAI | 1,398 of 36,710 (3.8 %) → none | 84.0 ± 0.9 under both | 203.9 ± 3.6 under both |

  AAII's innermost-hit choice moves by a few tracks: of the 15,142 tracks whose particle left a layer-1 hit, correct
  14,035 → 14,032 and wrong 397 → 399.
- **Bridge for the default decision** (TTbar file 4, 100 events, AAAA / AAAI / IAAA / IIAA, the same code with either
  table set; reported): **bit-identical on every Events branch in all four scenarios; only the `smartPixelsRefit`
  string differs.** AAAI on this file has no window at code 103 / first visit, so the allowed exception is empty.
  Switching the default would therefore change nothing for AAAA / AAAI / IAAA / IIAA on these events. Check:
  `/Users/nmangane/smartpixels/cmssw/work/two_layer_heads/analysis/bridge_check.txt`.

## The generator: heads in every tier, all seven scenarios

`makeStreamlinedNano.py` (CMSSW 277170fba39, d98c824dfbb) writes the heads of every scenario into every tier:

    makeStreamlinedNano.py --scenarios AAAA AAAI IAAA AAII IAAI IIAA IIII --tiers study tagger \
      --heads /Volumes/WDMac/smartpixels_scratch/two_layer_heads/heads_cmssw_notruncfloat_v2/models \
      [--refit-v3-payload L1Trigger/Phase3SmartPixels/data/refit_v3/v2/manifest.json] ...

The model files are copied flat beside the merged configuration, so the job does not read the staging folder at run
time.

**Which refit tables a job with heads should use (a choice).** AAII's and IAAI's heads were trained on tracks refitted
with the new tables. With the default (current) tables, 19 % (AAII) and 3.8 % (IAAI) of their skip windows use the
fallback. Their tracks then differ slightly from the training tracks, although the d0 / z0 widths are the same within
errors.
- The ten-event job below uses the new tables, which match AAII's and IAAI's training.
- For the other five scenarios the bridge shows the two table sets give identical outputs.
- The default stays the current tables, as ruled.

**Tests** (10 events, TTbar file 5; one lane job each):

| test | scenarios x tiers | result |
|---|---|---|
| heads10 (tagger tier only) | AAAA, IIAA, IIII x study, tagger | study files identical to files without heads; tagger files differ only by the head columns (12; IIII 6); merged AAAA = its one-scenario job; head columns = the boosters (margins exactly, P(clean) to 1e-7) |
| heads10b (every tier) | AAAA, IIAA, IIII x study, tagger | study files = the previous plus exactly the head columns; tagger files unchanged (IIAA's heads aside, refitted on 13 files in between); parity exact. Size: +11.4 kB per event per SmartPixels scenario's study file (+0.13 %), +5.7 kB for IIII |
| heads7_v2 (every tier, all seven, the new tables) | AAAA, AAAI, IAAA, AAII, IAAI, IIAA, IIII x study, tagger | rc 0; 3.3 min, 5.8 GB. AAAA / IIAA / IIII equal the earlier test (current tables) on every Events branch, in both tiers. The AAII / IAAI study files equal their re-production on the 10 common events plus exactly the 12 head columns. The merged AAAA tagger file equals its one-scenario job. Head parity is exact in all six SmartPixels scenarios and both tiers: margins to 0, P(clean) to 9e-8, no track beyond 1e-4, 2,715 tracks each. Check: `analysis/heads7_v2_check.txt`. |

## The seven choices and their rulings

| # | choice | ruling | where it stands |
|---|---|---|---|
| 1 | Train on the 1,150 canon events the disks hold rather than wait for H->tautau files 4, 5, 7, 8 | accepted | every event keeps its canon role (`TAGGER_SP_SPLIT_REFERENCE`); tables compare on the common test events |
| 2 | `spixChi2ITAtOT` held at −999 in training, as on canon_v5 | accepted | trees never split on it, as for the reference set |
| 3 | CMSSW heads are the deployed single deterministic fit, not best-of-20 | explained to the physicist | `results/seed_spread.md`: best-of-20 gains nothing measurable; a best-3 ensemble a little; 20 trials everywhere cost < 1 h training + about 2.2-2.6 lane hours of replay inputs |
| 4 | Staged in a new folder; `heads_cmssw/models` untouched | accepted | `heads_cmssw_notruncfloat_v2/` |
| 5 | The refit tables with the two entries = the current tables plus only those two | explained; prepare, do not switch the default without the physicist's word | committed as `refit_v3/v2` (CMSSW 2641ffeb006), default unchanged; the 100-event bridge above is the input to that decision |
| 6 | Heads only in the tagger tier | rejected: the study tier must not lack columns the tagger tier has | heads in every tier (CMSSW d98c824dfbb); +11.4 kB per event per SmartPixels scenario's study file (+0.13 %), +5.7 kB for IIII |
| 7 | 4 threads in production | accepted (as long as the machine runs smoothly) | used for both productions |

Each is reversible: 1 by retraining when the files appear; 2 by dropping the hold; 3 by the 20-trial recipe already run
(retrained heads); 4 by staging elsewhere; 5 by not selecting the second table set; 6 by the generator option; 7 by `--nThreads`.

## What was verified, and what not

**Verified**
- **Productions:** all 65 study-tier files (39 + 26) hold exactly canon_v5 AAAA's (run, lumi, event) set, refit v3 on
  every track, accepted hits only on their scenario's active surfaces, and the expected `smartPixelsRefit` marker.
- **Agreement with earlier outputs:**
  - The first production's TTbar file 5 equals the streamlined-production agent's files on every table.
  - The current CMSSW tip equals canon_v5 bit for bit, except the 16 refit columns filled since then (d213d18), 34
    new truth-copy columns and the version string.
- **Recipes reproduced before use:**
  - CMSSW heads: AAAA boosters byte-identical to the deployed ones.
  - Head quality: the published AAAA / AAAI / IAAA numbers to 4e-8.
  - Start-radius report: exactly.
  - Retrained heads: validation information equal to the original training logs.
- **Refit tables with the two entries:** the rows (D5 = 0), the fit, C1b's coverage check, the export (only the two
  entries differ) and the CMSSW unit test against both sets.
- **The two productions:** the re-production criterion on all 13 files, and the 100-event bridge.
- **IIAA kept unchanged in the AAII / IAAI chain:** its re-exported models are identical apart from conifer metadata,
  and its start-radius report is identical.
- **Replay against CMSSW** (the inputs of the quantization-scenario heads): the replay's "unquantized, no cluster
  limit" refit against the stored CMSSW refit. d0 agrees within 1e-4 cm for 99.96-100 % of the tracks, on all 11 scan
  files, in AAII and IAAI (the replay given the new cut file) and in IIAA. `analysis/scan_closure.txt`.
- **Generator:** the 10-event tests in the generator section, the last with all seven scenarios in both tiers.
- **Head files against their boosters:** conifer and booster agree to 0 (CMSSW heads) and to 1.5e-5
  (quantization-scenario heads). The quantization-scenario heads train on the same 131,187 tracks at every point in
  each two-layer scenario; no trial failed.

**Not verified, or not done**
- **Reduced-form start-radius head per (detector scenario, quantization scenario):** not trained. Its recipe in the
  four-variant embedding plan (package 7) has no training entry point yet. The existing reduced form needs a slim tier,
  which does not exist for the two-layer scenarios.
- **No grid production;** nothing was tried on the slim tier.
- **Not ported to CMSSW_17** (48500ca9f6a). The CMSSW area was not rebuilt for the Python-only changes; the C++ refit
  library is unchanged, and the unit test ran against the existing build.
- **The seed model** was not re-judged on the two-layer scenarios (not asked).
- **The default refit tables were not switched** (the physicist's word is needed; the bridge above is the input).
- **The two-layer scenarios lack H->tautau files 4, 5, 7, 8** (on no local disk). Their heads see 1,150 of the 1,350
  canon events.

## Events and files

- **Inputs**, canon_v5's events from the SD card:
  - TTbar PU200 RelVal (D121) files 1-10, the first 100 events of each;
  - H->tautau files 1-3, every event (50 each).
- **Missing:** H->tautau files 4, 5, 7 and 8 are on no local disk (their lumi sections went to main: 145, 60, 35, 2).
  1,150 of the 1,350 canon events are used. Every event keeps its canon train / validation / test role
  (`split_reference_canon_v5.json`, `TAGGER_SP_SPLIT_REFERENCE`). The tables compare all scenarios on the common test
  events (TTbar 1-10, H->tautau 1-3).
- **Productions** (`makeStreamlinedNano.py`, study tier, 4 threads, one lane job per input file), under
  `/Volumes/WDMac/smartpixels_scratch/two_layer_heads/`:

  | folder | scenarios | refit tables | CMSSW | when (CST) | files | size |
  |---|---|---|---|---|---|---|
  | `study_tier/` | IIAA, AAII, IAAI | current | 0249d274233 | 11-20 20:22-22:37 | 39 | 27 GB |
  | `study_tier_v2/` | AAII, IAAI | with the two entries | 2641ffeb006 | 11-21 10:48-12:55 | 26 | 18 GB |
  | `bridge_v1/`, `bridge_v2/` | AAAA, AAAI, IAAA, IIAA (TTbar file 4, 100 events) | current / with the two entries | 2641ffeb006 | 11-21 | 4 + 4 | |

  IIAA's heads come from `study_tier/` and AAII's and IAAI's from `study_tier_v2/`. The first production's AAII / IAAI
  files are kept for the comparison of the two table sets.
- **Generator tests** (10 events, TTbar file 5): `/Users/nmangane/smartpixels/cmssw/work/two_layer_heads/cfg/heads10`,
  `heads10b` and `heads7_v2`. Checks in `analysis/`.
- **Staged models:** `heads_cmssw_notruncfloat_v2/`, holding:
  - `models/`, 78 conifer files and MANIFEST.json: the reference set v1 byte for byte (42), plus AAII, IAAI, IIAA (36);
  - `SPEC.md`;
  - `heads_models_notruncfloat_v2.tgz` (1,824,345 bytes, sha256 f203e94b49c41fc17e2bf8f4bed3850919605f43cbff7b3a1b6a6da2a28fff6c).
- **Training outputs:**
  - `tracks_extended/`, `tracks_prompt/` (caches and the CMSSW-head fits);
  - `spixbits/` (retrained heads, start radius, per-quantization-scenario heads);
  - `scans/` (replay scans);
  - `payload_v2/` (the skip-price derivation);
  - `results/` (quality JSON);
  - `learning_curve/`.
- **Documents** (this folder):
  - `results/tables_reference.md`, `results/quantization_heads_two_layer.md`;
  - `results/seed_spread.md`, `results/learning_curve.md`;
  - `PLAN_payload_v2.md` (the refit-table plan with its review).

## Commits (local, not pushed)

- **CMSSW**, the CMSSW_20 arm area `/Users/nmangane/smartpixels/cmssw/work/arm/CMSSW_20_1_0_pre1/src`, branch
  `smartpixels-phase3-tier2refit`, on top of 0249d274233:

  | commit | what |
  |---|---|
  | 277170fba39 | `makeStreamlinedNano.py --heads`: the track heads in the tagger tier, model files copied beside the configuration |
  | 4be4dce9059 | `smartPixelsNanoParams(process, v3={...})`; the `smartPixelsRefit` marker follows the tables actually used; `makeStreamlinedNano.py --refit-v3-payload` |
  | d98c824dfbb | `--heads`: the heads in every tier, the study tier included (choice 6) |
  | 2641ffeb006 | `data/refit_v3/v2`: the refit tables with the two AAII / IAAI skip-price entries (not the default) |

  - The CMSSW_17 port of the generator (48500ca9f6a) needs 277170fba39, 4be4dce9059 and d98c824dfbb (and 2641ffeb006
    if the second table set is wanted there). Not ported.
  - 2641ffeb006 copies the four unchanged tables into `v2/` (307 kB, 88 % of the commit, the same git blobs as v1).
    A smaller form is proposed but not done: a manifest `path` pointing at `v1/`'s files, and a three-line change in
    `Payloads::load`. It would be a follow-up commit if the physicist wants it.
- **ngtagger-train**: worktree `/Users/nmangane/smartpixels/ngtagger-train-twolayer`, branch `twolayer-heads` (from
  7c2ccda). dd89180 ... f69e275 and later; `git log 7c2ccda..twolayer-heads` lists them. The main ones:
  - dd89180, d43c548, 9b8d189, dd9b4de: the masks, the event split by identity, the evaluation, the tables;
  - 8c168b8, 3051ed6: the per-quantization-scenario job;
  - 06b469d, b6994a4: the skip-price derivation (`replay/twolayer_skip.py`), after review;
  - 1b2ca41: the replay takes a streamlined file's own producer;
  - c84d999: the file-count guard;
  - e83c806, 1615b61, 947b2ad: the second study tier, and its cut file in the replay;
  - 7f60114, 3f959ba: the seed spread;
  - f69e275: the learning curve.

## Rule deviations and other things to know

- **Reproduction criterion:** "sha256-identical model files" failed on conifer's metadata only (output_dir, host,
  time). Judged on content instead: the boosters are byte-identical, and the conifer files are identical apart from that
  metadata. Minor.
- **First IIAA CMSSW-head fit on 12 files:** `common.MIN_AGE_S` left out H->tautau file 3, then under 3 minutes old.
  Refitted on 13; the old fit is kept as `fits_IIAA_12files`; guard added (c84d999).
- **Commit trailers:** the commits before 4be4dce9059 (CMSSW) and b6994a4 (ngtagger-train) carry "Assisted-by: Claude
  Fable 5.2" as the brief said. Later ones carry the model actually used, "Claude Opus 5.5". History not rewritten.
- **Serena:** the Serena tools were not available in this session. No C++ was edited; the Python edits used the
  built-in tools (Serena covers only C++ here).
- **A failed launch:** `skipfit` failed in 0.5 s on a bash 3.2 empty-array bug; fixed (d559811) and relaunched.
- **Skip-price rows:** computed by the replay on the first AAII / IAAI production, made with the current tables. The
  replay refits from the stored clusters, so only its inputs come from those files (D5 = 0 on every fit file).
- **Second study tier:** one bug was found before the head chain ran: IIAA would have been looked for in
  `study_tier_v2/`. Fixed (947b2ad); I stopped my own armed waiter and re-armed it. IIAA joined only the steps whose
  output is one file over all scenarios. Its models were re-exported, identical apart from conifer metadata; its
  start-radius report was re-run from the same models.
- **Lane:** when another agent's back-to-back builds held the lane, my hold-back was capped at 10 minutes, and main
  was told. The learning curve and the re-production check ran outside the lane (peaks 0.55-1.1 GB, below 1.5 GB).
- **Disk:** the internal disk ends at 15 GB free, the warning line. My 25 finished jobs' frozen copies in
  `~/smartpixels/sp_jobs/*tlh-*/copy` (1.3 GB) are read-only, and `spheavy` has no cleanup command, so I did not
  force their removal. Their manifest.json, tree.patch and untracked.tar.gz are the record.
- **Figures:** the dataviz palette validator could not run (no Node.js on this machine). The figures use the reference
  palette's first three slots, documented as validated, plus neutral ink, each with its own marker.

## Side studies asked for on the way

- `results/seed_spread.md`: the seed spread of the 20-trial trainings (choice 3).
- `results/learning_curve.md`: the learning curve of the six heads, and the same at about 3x the tree complexity.
