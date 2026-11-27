# Validation plan for the v2p6 code fixes

Written before any code fix is applied. It declares what is run, what is compared, and what counts as a pass, for the
29 MATERIAL findings of `CODE_REVIEW.md`, the move of the payload files out of the repository, and the version string.

**Revised 2026-11-27 for the combined base** (the physicist's ruling: the main line and the stored-scenarios pilot are
merged, the comment work is rebased and reviewed on top). Sections 1, 2, 3 and 5.1 describe the combined base; the
criteria are unchanged.

Nothing below has been run yet. The area has never been built (one 25-second attempt failed before the other
packages were added). Every heavy job (build, unit tests, cmsRun) needs the coordinator's go, each time.

## 1. How to work in `/work/v2p6_cleanup`

| Item | Value |
|---|---|
| Area (container `cmssw-el9-native-1`) | `/work/v2p6_cleanup/CMSSW_20_1_0_pre1/src` |
| Same area on the host | `~/smartpixels/cmssw/work/v2p6_cleanup/CMSSW_20_1_0_pre1/src` |
| Branch | `smartpixels-phase3-v2p6`: main line d4b5a6d5c4e + the pilot (471156bfab3, f05908f7b2b) + 13 comment commits + the comment pass on top (935016661d1, 47afdf0d26c), then the fixes. `smartpixels-phase3-v2p6-cleanup` (old base) is kept for reference |
| Packages | 41: the 40 of the main area and `SmartPixelsStudies/TruthDump`, added with `git cms-addpkg` |
| Before area | `/work/v2p6_cleanup/before/CMSSW_20_1_0_pre1`: `scram project` + `git archive` of 47afdf0d26c (no git there) |
| Payload set | `/Volumes/WDMac/smartpixels_scratch/cmssw_payloads/L1Trigger-Phase3SmartPixels/v2p6/` (34 files + `manifest.json`), installed in both areas' external data folders |
| Main area (read only, another agent works there) | `/work/quant_dev/CMSSW_20_1_0_pre1/src`, branch `smartpixels-phase3-quant` |
| Scratch and tools (host-writable only) | `/Volumes/WDMac/smartpixels_scratch/cmssw_v2p6_cleanup/` (`/host_volumes/WDMac/...` in the container, read-only there) |

Rules:

- **Git only inside the container.** The host cannot resolve the repository's objects (they are borrowed from /cvmfs).
  Example: `docker exec cmssw-el9-native-1 bash -c 'cd /work/v2p6_cleanup/CMSSW_20_1_0_pre1/src && git status --short'`.
- **Packages:** `git cms-addpkg <Subsystem/Package>` only. Never edit `.git/info/sparse-checkout`.
- **Commits:** local only, no push, no tag. One commit per finding or tight group of findings. Message: plain subject,
  body naming the finding number(s) of `CODE_REVIEW.md`, last line `Assisted-by: Claude Fable 5.2`.
  No `Co-Authored-By`, no `Signed-off-by`.
- **Editing:** the source files can be edited from the host path above; commit from the container.
- **Heavy jobs:** one at a time through the lane, and only on the coordinator's go:

  ```
  cd ~/smartpixels/ngtagger-train && ops/spheavy run --name <job name> --kind build --on-busy wait -- \
    docker exec cmssw-el9-native-1 bash /host_volumes/WDMac/smartpixels_scratch/cmssw_v2p6_cleanup/tools/in_area.sh <log name> <command...>
  ```

  `in_area.sh` sets up the CMSSW environment in the area, runs the command and writes
  `/work/v2p6_cleanup/logs/<log name>.log` ending in `EXIT <code>`. Use `--kind cmssw` for cmsRun jobs.
  If the permission system blocks a launch, stop and report the one-line command.
- **Disk:** the internal disk must stay above 12,288 MiB + 2,048 MiB free (`df -m /`). cmsRun cannot write to WDMac from
  the container: write under `/work/v2p6_cleanup/validation/`, then move each finished file to
  `/Volumes/WDMac/smartpixels_scratch/cmssw_v2p6_cleanup/validation/` from the host (copy, compare sizes, then remove
  the internal copy) before the next job.
- **Never** access EOS, install software, change a compose file or restart a container.

Tools in `/Volumes/WDMac/smartpixels_scratch/cmssw_v2p6_cleanup/tools/`:

| Tool | Use |
|---|---|
| `clean.py`, `second_pass.py` | the comment passes (finished; not needed for the fixes) |
| `prove.py` | token comparison of `orig/` against `new/` (comment passes only) |
| `in_area.sh` | run a command in the area's CMSSW environment, with a log |
| `make_area_and_commit.sh`, `commit_v2.sh` | how the area and the 13 commits were made (for reference) |

Reference documents in `~/smartpixels/doc-archive/cmssw-v2p6-cleanup/`: `CODE_REVIEW.md` (findings, numbered 1-29 for
MATERIAL), `KEPT_COMMENTS.md`, `LOG.md` (append every step with the local time from `date`).

A fix that deletes or rewrites code must also delete comments that the change makes pointless, and must not add
history or process notes as comments.

## 2. The three states

| State | Commit | What it is |
|---|---|---|
| Before | `47afdf0d26c` | the combined base with comments cleaned; compiled code proven unchanged by the token comparison and the dictionary rule (`tools/dict_check.py`) |
| Neutral | to be made | Before + every fix declared output-neutral in section 5.1 + the payload move |
| After | to be made | Neutral + the fixes that change outputs + `SMARTPIXELS_VERSION = "v2p6"` as the last commit |

The Neutral state exists so that the output-neutral fixes are tested by an exact comparison, which a tolerance
comparison could not do. If lane time is short, the coordinator may drop the Neutral job; the claim "these fixes change
nothing" then rests on reading the code only, and the report must say so.

## 3. Recipe, identical in each state

### 3.1 Build and unit tests

1. `scram b -j 3` in the area (lane, `--kind build`).
2. `scram b runtests` (lane). The unit tests of the SmartPixels packages are declared in
   `L1Trigger/Phase3SmartPixels/test/BuildFile.xml`.

Expected in the Before state, read from the code and not yet observed:

- `testConfigHygiene` fails on the hard-coded `/work/quant_dev/heads` in `testQuantScenariosConfig.py` (finding 21);
- `refitV3NanoClosure` fails with exit code 2 because it is run without arguments (finding 19).

Any other failure in the Before state is MATERIAL: report it, do not fix it. In the After state no unit test may fail.

### 3.2 The nano job

Input: file 1 of the local D121 TTbar pileup-200 RelVal,
`/host_volumes/NJM256GBSD/smartpixels-cmssw-testfiles/RelValTTbar_14TeV_PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU-v1_file1.root`.
100 events from the start of the file, 1 thread (coordinator's ruling of 2026-11-26: a 4-thread job pushed the Docker VM
to 15 GB; every state uses the same count), active layers AAAA, the quantization scenarios stored
simultaneously (slim track sets), study tier and tagger tier.

These are the options of the existing production configurations for this file
(`/work/quant_dev/cfg/prod_f01_dev/study_AAAA_cfg.py` and `tagger_AAAA_cfg.py`, read only). Generate the
configurations afresh in each state, because a fix may remove or rename a parameter:

```
COMMON="--conditions auto:phase2_realistic_T35 --geometry ExtendedRun4D121 --era Phase2C22I13M9 \
  --procModifiers nano_l1_hlt --datatier NANOAODSIM --eventcontent NANOAODSIM --mc --nThreads 1 -n 100 --no_exec"
IN=file:/host_volumes/NJM256GBSD/smartpixels-cmssw-testfiles/RelValTTbar_14TeV_PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU-v1_file1.root
HEADS=/host_volumes/WDMac/smartpixels_scratch/quant_pilot/heads_cmsswdef
CUST="import DPGAnalysis.Phase3SmartPixelsNanoAOD.l1tPh3SmartPixelsNano_cff as p3nano; \
from DPGAnalysis.Phase3SmartPixelsNanoAOD.l1tPh3SmartPixelsNanoFlavours_cff import smartPixelsNanoParams; \
smartPixelsNanoParams(process, trackInputMode='rebuildTracksFromStubs', extendedTracks=True, promptHnpar=5, angleSource='emu'); \
process = p3nano.produceMiniAODGenInputs(process); \
smartPixelsNanoParams(process, quantCollections=['prompt'], quantHeadsDir='$HEADS', quantStartRadius=True)"
OUT=/work/v2p6_cleanup/validation/<state>

cmsDriver.py study_AAAA  -s NANO:@L1TSPStudyNanoV3+@SPQuantTrackSetsSlim+@SPActiveLayersAAAA  $COMMON \
  --filein $IN --fileout file:$OUT/study_AAAA.root  --python_filename $OUT/study_AAAA_cfg.py  --customise_commands "$CUST"
cmsDriver.py tagger_AAAA -s NANO:@L1TSPTaggerNanoV3+@SPQuantTrackSetsSlim+@SPActiveLayersAAAA $COMMON \
  --filein $IN --fileout file:$OUT/tagger_AAAA.root --python_filename $OUT/tagger_AAAA_cfg.py --customise_commands "$CUST"
```

Each configuration is frozen with `edmConfigDump` right after it is made, and `cmsRun` runs the dump, so later edits of
Python files in `src` cannot reach a running state's jobs. Then `cmsRun` each frozen configuration as its own lane job
(two jobs per state). Outputs move to `/Volumes/WDMac/smartpixels_scratch/cmssw_v2p6_validation/<state>/` after each
job (the coordinator's location; WDMac total for this validation under 3 GB). The production also has a merged
study-plus-tagger configuration made by `test/makeStreamlinedNano.py`; two separate jobs are used here because they
need no extra tool. From earlier productions a 100-event TTbar job takes about 20 minutes at 4 threads and writes roughly 0.9 GB; at 1 thread
expect longer.

Checks on each job before any comparison: exit code 0; 100 events written; the file-level `nanoMetadata` strings
present; no exception in the log.

Two things to settle when the Before job is generated, and to record in `LOG.md`:

- `HEADS` is the model directory the last production used. Finding 12 and the retraining may replace it in the After
  state; the Before and Neutral states must use it unchanged.
- The payload move changes where files are found, not their content. Record the checksum of every payload file read by
  the Before job (the manifest idea of the BR-GBL port) and require the same checksums in the Neutral and After jobs.

## 4. Comparison

Events are paired by (run, luminosityBlock, event), never by position.

### 4.1 Exact comparison

`/work/quant_dev/compare_nano.py` (read only; copy it to the scratch tools folder) compares every column of every
table of two nano files, NaN equal to NaN, and the file-level strings. Options: `--ignore <regex>`,
`--allow-extra-prefix`, `--json out.json`. It needs `uproot`, `awkward` and `numpy`: run it on the host with
`~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python`. It is light (not a lane job).

### 4.2 Tolerance comparison (to be written)

Write `tools/compare_validation.py` in the scratch tools folder. For two nano files and a list of column groups
(section 5), it reports per column:

- the number of values and the number that are identical;
- for floating-point columns, the fraction within one unit of the stored precision's last bit. The stored mantissa
  bits of a column are in the table producers (`precision` in the Python tables, `bits(...)` or
  `SmartPixelsNanoPrecision.h` in C++); a full-precision float uses one float32 unit in the last place;
- the largest absolute and relative difference, and the identifiers (run, lumi, event, index) of the five largest;
- for integer and boolean columns, the number of differing values;
- for a distribution check: mean and standard deviation in both files, and a two-sample Kolmogorov-Smirnov p-value;
- for tables whose length per event differs between the files (a hit choice flipped), the events concerned, counted
  separately and not silently skipped.

Output: one JSON file per comparison plus a short table. No plots are required.

### 4.3 Which columns may change at all

A column is **derived** if its table reads, directly or through other modules, a product of a module that a fix
changes. Use the configuration graph, not observation: `/Users/nmangane/smartpixels/cmssw/work/canon_v5/derived_tables.py`
does this for the refit producers and can be pointed at other modules. Every column outside the derived set of a
state must be byte-identical to the Before state.

Known exception from earlier productions: `L1puppiMLMET` is not reproducible from run to run. Exclude it by regular
expression and say so. If any other column outside the derived set differs, first rerun the Before job once to see
whether the column is reproducible at all; report the result either way.

## 5. Findings, expected changes, criteria

Finding numbers are those printed in `CODE_REVIEW.md` (1-14: numpy or Python imitation; 15-29: wrong or fragile).
Numbers 1-18 are the same as in the earlier hand-back list to the coordinator. For 19-29 the hand-back list used
another order; hand-back number -> `CODE_REVIEW.md` number: 19 -> 26, 20 -> 27, 21 -> 28, 22 -> 29, 23 -> 20,
24 -> 21, 25 -> 22, 26 -> 23, 27 -> 24, 28 -> 25, 29 -> 19. This document uses the `CODE_REVIEW.md` numbers only.

### 5.1 Output-neutral fixes (Neutral state): everything byte-identical to Before

| Finding | Change | Expected output change |
|---|---|---|
| 15 | validate the track producer's mode in the constructor; drop the unimplemented mode's payload loading | none |
| 16 | remove `knownBad` and `closureDumpFile` from the production refit | none (the string is empty in every configuration) |
| 17 | remove `MyProcess` | none |
| 18 | end-of-job checks per job, not per stream | none |
| 26 | one implementation of the hit aggregates | none, if the two already agree; a difference here is a finding in itself |
| 29 | size check on the covariance columns | none |
| 20 | boolean parsing in `makeSpixConfig.py --scan` | none for the nano job |
| 21, 22 | hard-coded paths in two test configurations | none; `testConfigHygiene` now passes |
| 23, 24 | two broken branches of the compound-corrections script | none for the nano job |
| 25 | two obsolete run configurations | none |
| 19 | `refitV3NanoClosure` no longer run as a unit test | none; the unit test failure disappears |
| 10, 11 | unit tests no longer require last-bit agreement with Python exports; the 637 kB reference file leaves the repository | none (tests only) |
| payload move | payload and model files leave the repository, `data/refit_v3/v2` of the main line included; found through `edm::FileInPath` with a checksum manifest | none; same checksums as Before |
| sidecar member comments | `SmartPixelsRefitSidecar.h` member comments cleaned to the policy, `recoCharge` unit `[electrons]`; ClassVersion of each class whose member comments change bumped, checksums re-pinned | none in the nano (the sidecar is in no nano); the dictionary versions change |
| TruthDump configuration | `runTruthDump_cfg.py` takes its inputs from options instead of local paths | none for the nano job |
| ntuplizer README | the cluster-ntuplizer defaults documented | none |

Criterion: `compare_nano.py` exits 0 for the study tier and for the tagger tier, with only `L1puppiMLMET` ignored. No
unit test fails. Any difference is MATERIAL.

The physicist's rule for the payload move: no data or reference files in the CMSSW repository; follow the way the
BR-GBL port does it (ask the coordinator for the location of that port's manifest if it is not evident from
`/Volumes/WDMac/smartpixels_scratch/br_gbl_port/`). The configurations must keep working without edits by the user.

### 5.2 Fixes that change outputs (After state)

Column names are to be confirmed against the Before file; the tables are named as in the nano.

| Finding | Change | Columns expected to change | Criterion |
|---|---|---|---|
| 27 | `maxWindowMult` collected in 16 bits | `spixMaxWindowMult` on tracks with a window multiplicity above 255, and the head outputs of those tracks | every other value of the column identical; the changed values are > 255 in After and equal (value mod 256) in Before |
| 1 | no contraction switch in the nearest-neighbour search | emulated cluster angles, only where two neighbours are tied to the last bit | ≥ 99.9 % of cluster angle values identical |
| 2, 3, 4 | CNN inputs in double, plain rounding, formulas inlined | cluster angle columns (`localCotAlpha`, `localCotBeta` and their uncertainties) of clusters whose angle comes from the CNN | per value within the stored precision's last bit for ≥ 99.9 %; same distribution |
| 5, 6 | explicit treatment of non-finite values instead of mapping them to 0 | none expected | count the non-finite cases met in the job; if the count is 0, the columns must be untouched by these two fixes |
| 7 | 4 x 4 solve through a symmetric-matrix solver | the refit's ranking chi2 and, through rare changes of the chosen hit, the refit track parameters | chi2 columns within the last stored bit for ≥ 99.9 %; number of tracks with a different chosen hit reported, expected ≤ 0.1 % |
| 8 | bending-angle pT written as two dot products | the cluster cap's ranking in the quantization scenarios, at exact ties only | covered by the criterion of finding 9 |
| 9 | emulator fed with full-precision values; draws seeded from event and cluster identity | every quantization-scenario collection (`L1TSmartPixelsTrackTrunc*` and its hit columns, the scenario cluster outputs in the study tier) | in distribution within errors (Kolmogorov-Smirnov p > 0.01 per column, with the number of columns tested stated); per cluster, sent positions and angles within one quantization step of the Before value for ≥ 99 %; the fraction of clusters whose sent / not-sent state changed reported |
| 12 | `nmissInterior` defined physically for an empty pattern | one model input, on tracks with an empty low hit pattern; their head outputs | the number of such tracks reported; head outputs of all other tracks obey the head criterion below. The models need retraining (section 6) |
| 13 | head inputs computed from EDM products instead of stored nano values | all head output columns, at the last bit | head criterion below |
| 14 | hit aggregates from unrounded increments | the ten `spixHit*` and `spixChi2Inc*TotHitSum` columns of the slim track sets | per value within the stored precision's last bit for ≥ 99.9 % |
| 28 | `SMARTPIXELS_VERSION = "v2p6"` | the `smartPixelsVersion` string in `nanoMetadata` | the string is "v2p6"; no other file-level string changes |

Clarification of the finding-9 row, written 2026-11-27 01:03 CST before any After output exists: the per-cluster
check reads the test-only emulator tables (`L1TSmartPixelsClusterOut<scenario>`), so it runs on an extra 20-event
study job per state (Before and After) with `quantTestOutputs=True`, which also writes the heads' model inputs
(`head_feature<k>`, used for findings 12 and 13). Finding 9 changes every draw, so the angle of a class-T cluster (true
angle plus a drawn network residual) changes by the residual spread, not by one code; "within one quantization step"
is tested on the position codes of every cluster and on the angle codes of the clusters that are not class T, and for
class-T angles only the distribution is compared. Both numbers are reported for each class.

Criteria that apply to the whole After comparison:

- **Untouched columns:** every column outside the derived set is byte-identical to Before.
- **Float and rounding fixes (1-8, 13, 14):** the touched columns agree per value within the stored precision's last
  bit for ≥ 99.9 % of values, and in distribution.
- **Refit outputs downstream of the angle changes** (track parameters, chi2, the vertex, GTT, particle-flow and jet
  tables that read the refit tracks): last-bit changes of an angle can change which hit is chosen for a few tracks.
  Report the fraction of tracks whose set of chosen hits changed (expected ≤ 0.1 %). For tracks with the same chosen
  hits, the track parameters agree within the last stored bit for ≥ 99.9 %.
- **Head outputs:** agree within 1 % of the column's spread (standard deviation over the Before file) for ≥ 99 % of
  tracks, before any retraining.
- **Quantization scenarios under the new seeding:** as in the row of finding 9.

The Python prototypes are approximations: no criterion asks for agreement with a Python replay.

### 5.3 Order of work and attribution

Apply the output-changing fixes in this order, so that a failed criterion can be traced with at most one extra job:
27; then 5 and 6; then 1-4; then 7; then 14 and 13; then 8 and 9; then 12; then 28 last. Build after each commit
only if the coordinator grants the lane time; otherwise build once per state. If the After comparison fails a
criterion, bisect over these commits (each extra job needs the coordinator's go).

## 6. Finding 12: retraining scope (to be established before any training)

Finding 12 changes a model input, so the models that read it must be retrained with the Python definition changed to
the same physical definition. Before any training, hand the coordinator:

- which models read the input (the head models in `HEADS`, listed in its `MANIFEST.json`; the refit-quality model of
  the track producer has its own copy of the helper, `nlaymissInterior` in `L1SmartPixelsTrackProducer.cc`);
- where the training code and data are (likely `~/smartpixels/ngtagger-train`, functions named after
  `trkquality.nlaymiss_interior`);
- whether the models can be retrained from existing nanos (the input is computed from the stored hit pattern, so no
  new CMSSW production should be needed, to be confirmed);
- how many tracks have an empty low hit pattern in the Before file (if none, the retrained models should be
  indistinguishable and the coordinator may decide the retraining differently);
- the lane cost. Any training longer than 1 hour needs the coordinator's go first.

Training policy: several trials, discard failed or outlying ones, deploy the best. Judge by performance.

## 7. Material and minor, declared in advance

MATERIAL (stop and report; do not tune a criterion or exempt a column afterwards):

- a column outside the derived set differs (other than `L1puppiMLMET`);
- a table or column is missing or new that no fix declares;
- the number of events, or of entries in a table that no fix touches, differs;
- a criterion of section 5 is missed;
- a unit test fails in the Neutral or After state, or a test other than the two predicted fails in the Before state;
- a payload checksum differs between states;
- a job needs a configuration edit that a user of v2p6 would also need.

MINOR (ship, documented in the report):

- a criterion is met but with a margin smaller than a factor 2 (say which);
- a non-finite case of findings 5 and 6 occurs in the job (report the count and the columns);
- a column in the derived set turns out identical although a change was expected;
- line-number or wording changes in log and exception messages.

## 8. What to report

For each state: the commit, the build result, the unit-test results by name, the two job results (exit code, events,
wall time, file sizes), and the disk use of the area and of the internal disk. For each comparison: the JSON file, the
number of columns compared, identical, within tolerance and failing, by table, and every MATERIAL item in two lines.
