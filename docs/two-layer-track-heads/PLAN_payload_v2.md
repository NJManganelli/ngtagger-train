# Refit payload set v2 for the two-layer detector scenarios AAII and IAAI: plan

2026-11-20, 22:50 CST. Part of the two-layer track-heads task (README.md beside this file). Plan before running; code
written, not run. SmartPixels angles are placeholders and the cluster CNN is a stand-in: nothing here is a detector
design conclusion.

## Why

Refit v3's two-layer hit choice prices skipping a surface with the skip price P: the 99 % gate cut of the C1b cut
file (`gate|<dims>|calibrated`) per (cut-surface code, first visit), fitted on AAAA, AAAI and IAAA tracks. Two bins
were never populated by those scenarios, and CMSSW (payload set v1, `skip_price_level` > 0) resolves them by the cut
file's fallback chain:

| bin (code\|first) | meaning | v1 entry | v1 skip price (xy / xyab) | who needs it | windows on it (10 events, streamlined README) |
|---|---|---|---|---|---|
| `2\|1` | barrel layer 2, first visited surface | n = 0 | 123.5 / 179.1 (the IL2 pool, = later visits) | AAII | 904 of 4,810 |
| `103\|1` | barrel layer 3 visited first by a disc-going track | n = 1 | 118.4 / 127.6 (the code-103 pool) | IAAI | 140 of 3,792 |

## What is done (the C1b recipe, nothing new)

1. **Rows** (`eval_refitq/replay/twolayer_skip.py rows`): `run_c1b.cut_pass` — the pass the C1b cut fit used: the
   disc arm `inn_disc` with the fitted disc material scale (2.671, the pinned `scalefit_summary.json`), default tools
   (seed model v1, calibration v3, angle tables v1a1e), own and leave-one-out rows — on AAII and IAAI, the fit files
   TTbar 1, 2, 3, 5, 7, 8, 9, 10 (100 events each, the two-layer study tier made with today's CMSSW tip; the clusters
   and OT tracks are bit-identical to canon_v5's, which are canon_v4's that the v1 fit read).
2. **Fit** (`fit`): `cuts.fit` on those rows (population: own primaries, table criterion, clean history; 99 % with
   the rank k = min(ceil(L(n+1)), n); `MIN_N` 200). **Payload v2's cut file = v1 with only the bins `2|1` and
   `103|1` of the four gate tables (xy, xya, xyb, xyab) replaced**, each only if its new fit holds at least 200 values.
   Every other bin, hence every skip price AAAA, AAAI, IAAA and IIAA read, is v1's. The fit also lists any other v1
   fallback bin the new scenarios populate (reported, not replaced).
3. **Check** (`check`, pre-declared): on the known-good file 4 and the gate file 6 (never fitted), per target bin and
   dims with at least 200 gate-population hits, the share above the v2 cut is 1 % within three binomial errors.
4. **Export**: `v3cmssw/export_cmssw.py --spec <v3cmssw/spec> --cuts <v2 cut file> --set-id v2 --out
   <CMSSW>/L1Trigger/Phase3SmartPixels/data/refit_v3/v2 --unit-ref <a separate v2 reference, not the test's file>`.
   The export's own self-check compares every correctionlib lookup with `Cuts.chi2`.
5. **CMSSW**: the v2 directory is added; **the default stays v1** (the physicist's word is needed for a switch; it
   would change the `smartPixelsRefit` text of every scenario). Today no nano-level setting reaches the v3 payload:
   `smartPixelsNanoParams` accepts only the v2-era keys, and the v3 settings live in `seedlessRefitConfig["v3"]`.
   Two small changes, so that the job's `smartPixelsRefit` text names the payload it really used (a parameter edit in
   the job would leave it saying v1):
   - `smartPixelsNanoParams(process, v3={"payloadManifest": ".../refit_v3/v2/manifest.json"})` passes the dict to
     `seedlessRefitConfig["v3"]` (validated by `_resolveSeedlessRefitV3Config`, as today);
   - `makeStreamlinedNano.py --refit-v3-payload <manifest>` adds that call to every configuration of the job.
   The AAII / IAAI re-production uses it (a job with AAII and IAAI only).
6. **Re-production** of AAII and IAAI on the 13 input files with v2 (the streamlined job, the same posture), to
   `study_tier_v2/`; then the head trainings of these two scenarios.
7. **Bridge for the later default decision**: one 100-event job (file 4) of AAAA, AAAI, IAAA, IIAA with v2 against the
   v1 outputs; expected bit-identical on every branch except the `smartPixelsRefit` string.

## Pass criteria (fixed now)

| item | criterion | class |
|---|---|---|
| fit | both target bins reach n >= 200 in all four dims | MATERIAL if a bin stays below (it stays a fallback; reported) |
| check, files 4 and 6 | share above the cut 1 % within 3 binomial errors, each judged bin | MATERIAL |
| export | every v2 file except `skip_price.json` (and the manifest) byte-identical to v1; `skip_price.json` differs only at code 2 / first 1 and code 103 / first 1 (values and levels) | MATERIAL |
| re-production | the AAII / IAAI v2 files equal the v1 files on every branch that does not depend on the refit; the refit-dependent ones change; skip-price windows on a fallback bin: none at `2\|1` / `103\|1` | MATERIAL for the first, reported for the rest |
| bridge (item 7) | AAAA, AAAI, IAAA, IIAA bit-identical under v2 except `smartPixelsRefit` | reported (input to the physicist's default decision) |
| widths | d0 / z0 68 % widths of AAII / IAAI under v1 and v2 | reported, no criterion |

## Not done

- The seed model is not re-judged on the new scenarios (the streamlined README's proposal; not asked).
- No pooled refit of all bins over six scenarios: it would change every scenario's skip prices and with them every
  production and head made so far.

## Cost (estimated)

About 5 lane hours: rows 0.3 h, check 0.2 h, export and CMSSW build 0.3 h, bridge 0.3 h, re-production 1.2 h, heads
2.2 h (reference 1 h, quantization scenarios 1.2 h). About 1-1.5 days elapsed with the shared lane.

## Review round 1 (independent, 2026-11-21) and what changed

Two MATERIAL findings, both fixed before running:
1. In a streamlined job's file the replay took the first `L1TSmartPixelsTrack` producer of the job's configuration,
   another scenario's; the IAAI pass (and the IIAA scan) aborted on the mask check. Fixed: the file's own producer by
   the canon file name, checked against its accepted refit hits (ngtagger-train 1b2ca41).
2. A job given payload v2 by `smartPixelsNanoParams` would still have written "v1" into `smartPixelsRefit`. Fixed: the
   marker is rebuilt from the wired producers' settings (CMSSW 4be4dce9059, with `v3={...}` and
   `makeStreamlinedNano.py --refit-v3-payload`).

MINOR, adopted:
- The bins fitted are fixed by a rule, not a list: every first-visit bin below 200 values in v1 that AAII / IAAI fill
  with at least 200 in all four dims (expected `2|1`, `103|1`; `102|1` if AAII fills it; a 2-event smoke test fills
  the first two).
- The check is C1b's own (`gates.e1b_consumer` / `e1b_verdict`: exact order-statistic null, variance including the fit
  sample, pooled one-sided 0.5 % shortfall bound; over-coverage MINOR), not the binomial rule above.
- The pass's tool files are checked against payload v1's PROVENANCE; D5 must be 0.
- The bridge criterion of item 7 reads: bit-identical except tracks with a window at code 103 / first visit (only AAAI
  can reach that bin; its v1 entry holds 1 value). They are counted.
- Two arm defaults changed after C1b (`truth_modules`, `window_fallback`); they cannot touch first-visit rows, so only
  first-visit bins are fitted. Later-visit coverage of AAII / IAAI is reported only.
- Export: the v2 manifest names this check, not v1's registry ids; a HISTORY note for v2; the CMSSW unit test is run once
  against the v2 reference.
- Plan text corrected: the v1 xyab price at `103|1` is 129.4 (127.6 is `103|0`); the fallback counts are in
  `doc-archive/streamlined-production/README.md`.
