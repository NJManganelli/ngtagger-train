# BR-GBL v1 in CMSSW: port plan

> **Revised 2026-11-26 (evening): inputs are the 5-parameter Kalman filter; the 4-parameter re-derivation of the
> first version was a coordinator error.** The physicist: "5-parameter KF tracks … that's nonsense as a suggestion".
> - **Removed:** the re-make of the role files, the re-derivation of the chain's pieces, the risks that came with
>   them, and the open questions on the OT collection, the re-derivation scope and the role files' disk.
> - **The second half is now:** the track MVAs retrained on the final configuration's own tracks, the physicist's
>   MVA rule checked, the 192-bit word re-checked, the trunc-scenario payload sets of the final configuration, the
>   final closure and the documents.

Plan only, written 2026-11-26 from reading the documents and code listed at the end. Nothing has been implemented,
built, run or committed. Detector scenario AAAA; input tracks `_OT` (the prompt hybrid tracks); output tracks
`_BRGBL`. The angles are placeholders from a stand-in network, so nothing here is a statement about the sensor.

Labels: **[M]** measured by me today (file sizes, code read, `df`, `du`); **[E]** estimated, with its basis;
**[F file]** taken from a document, file named. "Material" and "minor" follow the usual rule: only a material failure
goes back to the physicist; a minor deviation ships, documented.

**What "BR-GBL v1" means in this plan.** It is the proposal the physicist has not yet frozen (decision E):
- **the algorithm:** the "final" configuration of 2026-11-25 (`ALGORITHM.md` stages 1-8; `fixchain.py`
  `LINES["final"]`; the fixes in `FIX_PACKAGE.md`);
- **the track MVAs_BRGBL:** the six outputs of the declared joint network (1,554 multiplications), the separate
  16 × 16 correction network (+1,888) and the clean-track trees_BRGBL (100 trees × depth 3 per window)
  [F `SHARED_NETWORK.md`, "Track MVAs_BRGBL"].
  - These were trained on the chain of 2026-11-24, before the fixes. They are retrained on the final configuration's
    tracks in this plan (package 8).
  - The physicist's rule: "If the 6 + 5 DNN heads were still decently performant and improved d0 resolution …, then
    that one; otherwise the 6-DNN head; plus the clean-tree of course" [F report.md, 2026-11-26 15:20];
- **the output word:** 192 bits [F `OUTPUT_FORMAT.md` section 1; report.md 2026-11-26 15:20, item 10];
- **the input tracks:** canon_v5's `L1TTrack`, the prompt hybrid with a 5-parameter Kalman filter.
  - It is made by the stub-rebuild posture with `trackInputMode='rebuildTracksFromStubs'`, `promptHnpar=5` and
    `extendedTracks=True` [F the physicist's correction, 2026-11-26 evening; memory `canon-v5-hybrid-is-5-parameter`].
  - The final configuration was derived on exactly these tracks. So its windows, rankers, tables, prior and errors
    are the v1 pieces as they stand, subject only to the freeze.

---

## Answer first

1. **The C++ can be written and closed now against v1's own Python reference.** That reference is the final chain on
   canon_v5's 5-parameter tracks, and it exists on all 13 role files [M: `br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_final/`,
   103 MB].
   - Packages 1-7 take about 15.5 agent-days and 5.2 h of lane.
   - Every count, threshold and table the freeze could still move is a configuration value or a payload entry, not a
     constant in the C++. A change at the freeze is then a re-export, not a rebuild.
2. **Modules.** A new framework-free core plus two producers in `L1Trigger/Phase3SmartPixels`:
   - `L1SmartPixelsBRGBLTrackProducer` makes the BR-GBL tracks (TTTracks, 1:1 with the OT tracks) and a per-track
     sidecar;
   - `L1SmartPixelsBRGBLTrackMVAProducer` makes the track MVAs, the corrected tracks and the 192-bit word.
   - New nano tables come in through a flavour tag.
   - The seedless refit's producer, engine, payloads and tables are not touched. They stay as the benchmark on the
     same 5-parameter tracks, and a byte-identity check proves nothing changed.
3. **Payloads stay outside the source tree.** They live in the external data area found through the CMSSW search
   path, behind a manifest with md5, sha256 and provenance. This is the pilot's mechanism for its 10.4 MB library
   [F `PILOT_LOG.md`, package 1 and "Choices to see"]. Only kB-sized test references go in the code.
   - The coefficient table is the one large item. The Python never writes it today: it builds the table in memory on
     each run and makes the model-computed sets on first use [M: `fixchain.build`, `fu3.FullTable.__call__`].
   - Choosing how CMSSW gets a complete table is open question 1.
4. **Inference.** Forests run through conifer, which is in the release at 1.7 and already used by this package and
   by the hybrid's track quality [M].
   - The networks run through a small fixed-point evaluator in the package. Its arithmetic is the Python's own
     declared power-of-two definition ("evaluation in float64 is exact") [M: `qmodel.py` docstring].
   - No ONNX and no hls4ml shared-library emulator.
   - The fit is ported in float (double) first. Fixed point follows with the HLS emulation, because no format is
     defined yet [F `ALGORITHM.md` appendix D].
5. **Closure.** One in-job harness with per-stage TEST-ONLY dumps, paired by (run, lumi, event) and track index. The
   tolerances below are declared now.
   - Under open question 2 option 1, CMSSW reads exactly the values the Python reads from the nano. Integer outcomes
     must then be 100 % identical, except near-ties, which are listed.
   - Python-side definition fixes come first: stable sorts, plain left-to-right sums, no float16 storage of quantized
     values. No C++ imitates a numpy detail.
6. **The second half** (packages 8-11):
   - retrain the track MVAs_BRGBL (both networks and the clean trees) on the final configuration's own tracks of the
     existing canon_v5 role files;
   - check the physicist's rule (6 + 5 if the six stay decent and the corrections truly improve d0, else six);
   - re-check the 192-bit word with the retrained MVAs;
   - make the final configuration's trunc-scenario payload sets;
   - run the final closure and write the documents.
7. **Integration.** One BR-GBL producer per (detector scenario, quantization scenario). Each reads that scenario's
   rec-hit collection from the pilot's emulator, so one job holds all four quantization scenarios.
   - The nano tiers gain tables and lose none. No new tier is proposed.
8. **Estimates [E].**
   - Effort: about 23.5 agent-days in the convention of the stored-scenarios plan. That is 22 if the sweep agent's
     AAAA rerun delivers the trunc-scenario sets, and 26 with the C++ fit model of question 1.
   - Lane: about 13-15.5 h.
   - Disk: about 3.5-5 GB of new local disk.
9. **What still waits.**
   - **The freeze (E)** decides whether the retrained MVAs, the word check and the final closure count as v1 (the MVA
     input list, the angle scenarios, the word's open fields).
   - **WDMac space (D)** is needed only by package 10, the trunc-scenario sets, at 2.3-3.2 GB. Today's headroom is
     about 0.7 GiB internal and 0.8 GiB on WDMac, and the SD card is full [M: `df`]. Everything else fits that
     headroom if each test output is removed after its check.
   - **Open questions:** ten, in section 9. The most consequential is 1 (how the coefficient table is made complete):
     it sets the payload size, the job memory and the grid sandbox.

---

## 0. Scope

**In scope:**
- the SmartPixels-board BR-GBL chain on the prompt OT collection, AAAA;
- the four quantization scenarios and the four angle-availability scenarios as configuration;
- the track MVAs_BRGBL, the corrected tracks and the 192-bit word;
- nano tables;
- closure against the Python;
- integration with the stored-scenarios rollout.

**Out of scope:**
- **The extended (displaced) collection as BR-GBL input.** BR-GBL v1 reads `_OT` prompt tracks only
  [F `ALGORITHM.md` header]. The extended chain still runs in the posture (`extendedTracks=True`) for the canon
  tables and the refit. Say if BR-GBL on it is wanted.
- **The `_OTBRGBL` chain** (ranking plus broken-line fit on the track-finding processors). It is a different study
  and does not touch this port.
- **Injecting BR-GBL tracks into PF, PUPPI or the GTT.** The variant-suffix model below lets the existing injector
  take them later without code changes. Not v1.
- **Detector scenarios other than AAAA.** The chain's tables exist for AAAA only [F report.md 15:32]. The producer
  refuses a mask that has no payload set.
- **Firmware and HLS code.**

---

## 1. Modules

### 1a. Where the code lives

- **Branch.** A new local branch `smartpixels-phase3-brgbl`, made from `smartpixels-phase3-quant`, in the existing
  development area `~/smartpixels/cmssw/work/quant_dev/CMSSW_20_1_0_pre1/src`. All git runs inside the container.
  - The parent branch already holds the pilot's quantization emulator, which BR-GBL reads (section 5).
  - The area is entered through `/work/quant_dev_env.sh`, which refuses any other `CMSSW_BASE` [M: script read].
  - The area exists, so it costs no new disk. A separate area would cost about 1 GiB [F `PILOT_LOG.md`, package 2:
    src 144 MB, tmp 823 MB, lib 55 MB], which is not available today.
  - Before branching, confirm that the pilot's code is committed on `smartpixels-phase3-quant`. `PILOT_LOG.md` calls
    it "uncommitted until the gate review", and the gate passed on 2026-11-22.
- **Merge.** Into `smartpixels-phase3-tier2refit` with the rollout's package 9, so one old-against-new identity check
  covers both features (section 5). `smartpixels-phase3` is never touched. Pushing is the physicist's call.
- **Python.** In the `ngtagger-train-brgbl` worktree (branch `BR-GBLv1`), in new files wherever possible:
  - the exporter;
  - the per-stage dump;
  - the definition fixes of section 4b.

**Packages touched:**

| package | what changes |
|---|---|
| `L1Trigger/Phase3SmartPixels` | new framework-free core (`interface/SmartPixelsBRGBL*.h`, `src/SmartPixelsBRGBL*.cc`); two new plugins; sidecar and MVA product dictionaries in `src/classes_def.xml` (new classes with version and checksum; the refit sidecar's entries unchanged); `python/customizeSmartPixels_cff.py` (mode vocabulary and entry point); a cfi; catch2 tests and a configuration test in `test/`; `doc/BRGBL/` (README seeded from `ALGORITHM.md`, sidecar spec, payload README) |
| `DPGAnalysis/Phase3SmartPixelsNanoAOD` | one new table producer (track extension, per-surface table, MVA and word table); the BR-GBL flavour tags in `python/l1tPh3SmartPixelsNanoFlavours_cff.py`; the global-direction function moved out of `L1SmartPixelsClusterTableProducer.cc` into a shared header, with the cluster table byte-identical (material) |
| `DPGAnalysis/Phase2L1TNanoAOD` | none: the BR-GBL TTTrack table uses the existing `L1TTTrackFlatTableProducer` |
| `L1Trigger/TrackFindingTracklet` | none: the input posture is configuration (`attachStubRebuildChain(..., promptHnpar=5)`, the repository default) [M: `customizeSmartPixels_cff.py` 770-887] |
| `DataFormats/Phase3SmartPixels` | none: the rec hits already carry the flags BR-GBL needs |

### 1b. Module graph

```
OT prompt TTTracks (canon_v5 posture: 5-parameter KF) -+---------------------------------------------+
                                                       |                                             |
rec hits:  spixSmartPixelsRecHits (notruncfloat)       |                                             |
           spixSmartPixelsOutputs:{truncfloat,         v                                             v
             trunc4744, trunc4444}  ---------> L1SmartPixelsBRGBLTrackProducer (one per        L1SmartPixelsTrackProducer
                                                (detector scenario, quantization scenario))     (seedless refit: unchanged,
                                                 -> TTTrackCollection _BRGBL (1:1 with OT)       the benchmark, same inputs)
                                                 -> vector<TTTrackRef> (the OT track)
                                                 -> BRGBLSidecar (per track, per surface)
                                                       |
                                                       v
                                               L1SmartPixelsBRGBLTrackMVAProducer
                                                 -> BRGBLTrackMVA (clean, 5 widths, start radius, 5 corrections)
                                                 -> TTTrackCollection _BRGBL corrected (fit + corrections)
                                                 -> 192-bit words (vector<array<uint64_t,3>>)
                                                       |
                                                       v
                                               nano: BR-GBL track, per-surface, MVA/word tables, track->cluster links
```

### 1c. Inputs

- **OT tracks.** The prompt tracklet TTTracks, `l1tTTTracksFromTrackletEmulation:Level1TTTracks`, from the canon_v5
  posture: `trackInputMode='rebuildTracksFromStubs'`, `promptHnpar=5`, `extendedTracks=True`
  [M: `customizeSmartPixels_cff.py` 770-887; F the physicist's correction].
  - These tracks carry a fitted d0 and a 5 × 5 covariance.
  - **Loud guard:** the producer throws on the first track whose `nFitPars()` is not the configured
    `expectedOTFitParameters` (default 5). A prompt chain configured with another parameter count fails the job
    instead of passing tracks the pieces were not trained on.
  - The fields read are the 22 OT inputs of `drb.OT_FEAT` [F `ALGORITHM.md` 1a]: the five parameters, the five
    covariance diagonals (from `helixCovMat`), three χ², the number of stubs, trkMVA1 and seven hit-pattern bits.
  - pT and η are formed as the Python forms them: pT = 0.0114257 / |1/R| and η = asinh(tan λ)
    [F `BRGBL_MVA_PLAN.md` section 2].
- **SmartPixels clusters.** `SmartPixelsRecHitCollection`: `spixSmartPixelsRecHits` for notruncfloat, and the
  emulator's instance for each trunc scenario [F stored-scenarios `PLAN.md` 2.1-2.2].
  - The global position (r, φ, z) is formed with the GeomDet. The global direction (azimuth, cot θ) is formed by the
    same function the cluster table uses (moved to a shared header, section 1a).
  - A cluster flagged "not sent" by the cap is skipped, but the cluster-table index still advances, as the refit does
    [F `PLAN.md` 2.5].
  - Surfaces are IL1-IL4 and ID1-ID4 (`SmartPixelsSurface.h` codes 1-4 and 11-14). A disc cluster is used only on
    the side of sign(tan λ).
- **No truth product is consumed.** A configuration test asserts that the producers have no truth `InputTag`.

### 1d. The framework-free core

The core mirrors `SmartPixelsRefitV3`: a framework-free engine with a `Config` and a `Payloads::load` that checks md5
[M: `src/SmartPixelsRefitV3.cc` 458-471].

| unit | content (stages of `ALGORITHM.md`) |
|---|---|
| `BRGBLConfig` | every constant of `ALGORITHM.md` section 7 as a value with the v1 default: score threshold 0.1 (≥), pair threshold 0.3 (≥), price 50, outer-check threshold 100 (strictly >), keep-nearest 5 / 3 / 4 / 4, inner slots 8 / 4 / 8 / 4, read widths 32 / 16 / 48 / 32 and the hardware-limit switch, missing-input codes −1e9 / −1 / −1, dct clip ±50, φ pre-selection W_u / max(r_ref − 1, 1) + 0.02, angle scenario. Geometry constants (radii, module ends 19.94 / 20.07 cm, disc z and 3.0-16.5 cm, ladder split and median radii, z0 class edges) come from the payload manifest, so a change at the freeze never needs a rebuild |
| `BRGBLPayloads` | the manifest loader: md5 and sha256 of every file, refusal on a mismatch or a missing file, the provenance block kept for the job report |
| `BRGBLClusterStore` | per event and per rec-hit collection: per surface (and disc side), clusters sorted by global φ with the cluster-table index as the second key, so the tie rule "the earlier cluster in the φ-sorted list" is deterministic; the φ pre-selection by binary search, with the ±2π wrap the Python uses [M: `build_cand.py` 57] |
| `BRGBLGeometry` | helix z at r and r at z; the crossing rule at both ladder median radii; u, v (v as Δr on discs for windows and rankings, Δz in the fits); dct, dph; the ladder bit; the z0 class |
| `BRGBLWindows` | the OT-only window (99 % outer, 98 % inner: a, b per surface × 26 \|η\| intervals; f per pT class); keep-nearest by the 68 %-width distance; the uncapped window count and the overflow flags; the narrowed window (n = 1, 2 × 13 \|η\| × 3 pT) with the window-normalized distance |
| `BRGBLRanking` | the 32-input single scorers (IL3, IL4); the disc pair ranker's candidate rows (24 pairs, chord slopes with the stored 1 / (r₂ − r₁)); the 39-input inner rankers; the "next surface" inputs in index order IL1 … ID4; top and second, with ties to the nearer slot |
| `BRGBLFit` | the coefficient-set address (\|η\| bin, pT bin, pattern, ladder code, z0 class on disc patterns); the mirror for η < 0; the step-1 fit; the outer check by subtraction, including the −1 rule; the 4 base fits; the 27 combinations in the Python's order (outer 00, 02, 20 × inner p00 … p22 [M: `adopted_chain.Combinations`]); cost = χ² + 50 × skips, the first minimum winning; the winner's parameters by subtraction. Arithmetic is in double, behind one scalar type, so a fixed-point instantiation can be added later (section 3c) |
| `BRGBLOutputs` | the per-track and per-surface records of `ALGORITHM.md` 1c, which are the sidecar content |
| `BRGBLTrackMVA` | the 81-input builder [F `BRGBL_MVA_PLAN.md` section 2]; the correction network's own input block (`reg_brgbl_features.py`); the encoders (lin / log / log1p / slog1p / log1m with Mitchell's log2 by frexp; centre, 2^k scale, saturation) [M: `encoders.py`]; the fixed-point MLP (section 3); the conifer clean trees; the window pick at \|fit d0\| ≤ 0.02 cm; the start-radius curve read at 0.01 cm, 0.1 cm and the first crossing, linear in ln R between the 13 knots [M: `qmodel.py`] |
| `BRGBLWord` | the 192-bit pack and decode, with the field widths, ranges and LSBs of `OUTPUT_FORMAT.md` section 1 taken from the payload |

### 1e. Producers and data formats

- **`L1SmartPixelsBRGBLTrackProducer`** (`edm::global::EDProducer`; one payload copy per module, shared by all
  streams; deterministic, with no random numbers).
  - **Produces:**
    - `TTTrackCollection` (instance `Level1TTTracks`);
    - `std::vector<TTTrackRef>` (the OT track of each row);
    - `smartpixels::BRGBLSidecar`.
  - **1:1 invariant.** Row i of every product comes from OT track i. A track with no cluster used keeps the OT
    parameters, and its "fit performed" bit is 0.
  - **The TTTrack** holds:
    - the fitted five parameters (nFitPars 5);
    - the OT track's stub references, so the stub-based truth association equals the OT track's, as for the refit
      [F `PLAN.md` 2.1];
    - the OT χ² fields unchanged;
    - as helix covariance, the coefficient set's bin-averaged model covariance (mirrored). The sidecar documents it as
      bin-averaged, not per-track.
  - **`BRGBLSidecar`**: `trackInfo` (one per track) and `surfaceInfo` (8 per track, in the fixed order IL1 … ID4).
    - **Track fields:**
      - status bits (fit performed, outer check fired, any window over its slots, any read width exceeded);
      - outer clusters kept by step 1 and in the projection;
      - step-1 χ² and the projection's χ²;
      - final χ² and the number of coordinates;
      - the attached and crossed patterns;
      - the ladder code and the z0 class;
      - the set address;
      - the kept combination (0-26) and the skips by choice;
      - the step-1 correction (5);
      - the set's covariance diagonal (5).
    - **Surface fields:**
      - crossed;
      - the window count (uncapped);
      - slots exceeded and read width exceeded;
      - the kept cluster's cluster-table index, or −1;
      - the choice (none, top, second);
      - left empty by the price rule;
      - the top and second scores;
      - u, v, r, z against the OT helix;
      - dct, dph and the post-fit residuals u and v against the fitted track.
    - Sentinels and defaults: −999 for floats and 0 for integers, as in `SmartPixelsRefitSidecar`. Spec in
      `doc/BRGBL/SidecarSpec.md`.
    - Version and checksum pinned in `classes_def.xml`.
- **`L1SmartPixelsBRGBLTrackMVAProducer`** (global).
  - **Reads:** the BR-GBL tracks, the sidecar and the OT tracks.
  - **Produces:**
    - `smartpixels::BRGBLTrackMVA` per track: window bit, clean logit, five log σ̂, three start-radius logits, five
      corrections, validity bits;
    - a second `TTTrackCollection` (instance `Level1TTTracksCorrected`): fit plus corrections, or the fit itself when
      the physicist's rule rules out the correction network;
    - the 192-bit words.
  - **Models.** A missing model is refused in the constructor unless the configuration lists the track set as
    MVA-absent, following the pilot's `headsAbsent` rule [F `PLAN.md` 2.7].
  - **Naming.** Every model file, product instance and table name carries `BRGBL` [F memory `track-mva-input-postfix`].

### 1f. Nano tables

- **Flavour tags.**
  - `@SPBRGBL` adds the notruncfloat BR-GBL set to a tier.
  - The quantization tags (`@SPQuantTrackSetsSlim`, `@SPQuantTrackSetsFull`) add each trunc scenario's BR-GBL set
    when BR-GBL is configured.
- **Tables per set** (`<Q>` is empty, `Truncfloat`, `Trunc4744` or `Trunc4444`; every label ends in `Table`):
  - `L1TSmartPixelsBRGBLTrack<Q>`: the TTTrack columns, plus the sidecar's track fields, plus `l1TrackIdx`;
  - `L1TSmartPixelsBRGBLSurface<Q>`: 8 entries per track along axis 1, with the sidecar's surface fields;
  - `L1TSmartPixelsBRGBLTrackMVA<Q>`: an extension of the track table with the MVA outputs, the corrected parameters
    and the word's field codes as integer columns, like L1TTrack's `hw*`;
  - `L1TSmartPixelsBRGBLTrack<Q>Cluster`: track → kept-cluster links, reusing the existing link producer.
- **Shared schema.** Columns that mean the same as in the refit's slim track sets keep the same names, so the tagger
  can switch track sets by name.
- **Truth.** No truth column in any BR-GBL table. The TRUTH-ONLY joins (the clean label, own clusters) are made
  offline through the cluster-table indices, as for the slim sets [F memory `truth-leak-guard`].

### 1g. Configuration entry point

- **Mode vocabulary.** `brgbl` is a new entry in the mode vocabulary of `customizeSmartPixels_cff.py`, not truth
  required. The existing suffix model then gives labels such as `l1tSmartPixelsTrackProducerWbrgblAAAA` and
  `...AAAATrunc4744`, and the table labels derived from them [M: `smartPixelsVariantSuffix`, 316-338]. The physicist
  may rename.
- **`smartPixelsNanoParams(..., brgbl={...})`** with named keys:
  - `detectorScenarios` (default `["AAAA"]`);
  - `quantScenarios`;
  - `angleScenario` (default both angles);
  - `payloadManifest`;
  - `hardwareLimits`;
  - `mvas` (`"six+five"` or `"six"`);
  - `mvaAbsent`;
  - `expectedOTFitParameters` (default 5).
- **Refusals in Python**, each material if missing:
  - a detector scenario without a payload set;
  - an unknown quantization or angle scenario;
  - BR-GBL with a prompt chain whose Hnpar differs from `expectedOTFitParameters`;
  - a label not ending in `Table`;
  - a tier losing a table.
- **Refusals in C++:** a payload md5 or sha256 mismatch, and the OT fit-parameter count.

### 1h. Coexistence with the seedless refit (the benchmark)

The physicist's instruction: "Do not destroy the KF-variant, keep it as a benchmark."
- No line of `L1SmartPixelsTrackProducer.cc`, `SmartPixelsRefitV3`, the refit_v3 payloads or the refit tables
  changes.
- The BR-GBL producers read the same 5-parameter OT tracks and the same rec hits as the refit, and write under their
  own labels. The benchmark's inputs and calibration stay exactly as they are.
- **Check (material):** with and without `@SPBRGBL`, every pre-existing column of every table is identical, paired by
  (run, lumi, event). This is the pilot's `compare_nano.py` check [F `PILOT_LOG.md`, package 2].
- The one shared edit, moving the global-direction function into a header, is covered by the same check on the
  cluster table.

---

## 2. Trained and derived pieces

### 2a. Inventory

| piece | Python source today | size [M unless marked] | CMSSW form | notruncfloat, v1 | trunc scenarios |
|---|---|---|---|---|---|
| OT-only window, outer 99 % | `br_gbl_fixes/cache/windows_new.json` | 212,525 B | JSON (a, b, f tables) | as is | the same file [F `ALGORITHM.md` 9] |
| OT-only window, inner 98 % | WDMac `window_occupancy/windows.json` | 211,773 B | JSON | as is | the same file |
| narrowed-window table | WDMac `eval/partb_windows_rkmx_out_d3_n50c_g.json` | 35,524 B | JSON | as is | per scenario (package 10) |
| IL3, IL4 single scorers (50 × 3) | `cache/wide99new_{IL3,IL4}.ubj` | 58,752 / 57,459 B | conifer JSON | as is | per scenario |
| disc pair ranker 4 × 4 (50 × 3) and its threshold 0.3 | `cache/pairdisc_4x4_new.{ubj,json}` | 58,685 B | conifer JSON; threshold in the manifest | as is | per scenario (threshold by the same rule) |
| inner rankers IL1, IL2, ID1, ID2 (50 × 3) | WDMac `models/step2_rkmx_out_d3_n50c_g_slots8-4-8-4_*.ubj` | about 58 KB each | conifer JSON | as is | per scenario |
| measurement errors σ_noise, ladder median radii | `chain/..._final/model_constants.npz` | 2,368 B | JSON | as is | per scenario |
| z0 class edges and model-set z0; disc mean \|z\| | `fixchain.build` info [F `ALGORITHM.md` 6b] | bytes | manifest | as is | the same |
| prior, material, scattering scale 1.072, 1/R re-levelling | `fu2.fit_prior`, `material.json`, `calib.pkl` | kB | needed only under option 2 of question 1 | as is | prior the same; errors per scenario |
| step-1 coefficient table | built in memory on each run | 855 addressed / 894 estimated sets [F `FIX_PACKAGE.md`, memory table] | binary (2b) | exported (package 1) | per scenario |
| final coefficient table with the set covariance | built in memory; model sets on first use | 7,543 addressed (6,342 model-computed); 10,194 estimated; 18,767 upper bound [F `ALGORITHM.md` 6b] | binary (2b) | exported (package 1) | per scenario |
| clean-track trees_BRGBL (100 × 3 per window) | WDMac `trees/six_*_BRGBL/booster_{prompt,displaced}.json` (all six heads; 5.2 MB folder) | the clean output's trees only: about 0.2-0.3 MB each [E] | conifer JSON | retrained on the final configuration's tracks (package 8) | per scenario (package 10) |
| six-output network_BRGBL | WDMac `models/net*_BRGBL_seed*` | about 1,554 weights; JSON about 50 KB [E] | integer weights, exponents, encoders (JSON) | retrained (package 8) | per scenario |
| correction network 16 × 16 | WDMac `models_sep/brgbl_sep_*_BRGBL_seed*` | about 1,888 weights [E] | the same | retrained, kept only under the rule (package 8) | per scenario |
| output-word ranges (MVA fields: 0.1-99.9 % of training tracks; binned χ² edges) | `OUTPUT_FORMAT.md` 1d; χ² bins "to be set" [F] | bytes | manifest | re-set with the retrained MVAs (package 9) | per scenario |

- **"As is"** means the final configuration's piece, unchanged. If a Python definition fix of 4b changes the final
  line's outputs, the change is reported, and only the pieces built from changed values are regenerated.
- **Trunc-scenario sets.** The sweep's per-scenario pieces were made on the chain before the fixes, at price 100
  with 9 combinations [F `ANGLE_QUANT_SCENARIOS.md` header], and partly with the random cap. So the final
  configuration's trunc-scenario sets do not exist yet; package 10 makes them. `ALGORITHM.md` section 9 fixes the
  rule: per scenario, the measurement errors, coefficient tables, narrowed windows and forests are re-derived by the
  same code, and the OT-only window stays.
- **The counts behind the table.**
  - "Every set" (18,767) is the addressed count times 2^bits on disc patterns [M: `fixmem.py` docstring]. It is not
    an enumeration of every key a track can address.
  - 10,194 is an incidence estimate and a lower bound [F `ALGORITHM.md` appendix C.4].
  - A new sample (other pileup, displaced signals, H→ττ files never read) can address keys the role files never
    did.
- **Per-set content in CMSSW:**
  - K (5 × m), P (m × m, symmetric, m = 2 × surfaces) and the set's 5 × 5 covariance: at most 231 numbers at 8
    surfaces, about 150 at 6 [E: 5m + m(m+1)/2 + 15].
  - The 11 removal blocks (P_RR)⁻¹ and K_R (P_RR)⁻¹ are computed at load from K and P. That is cheap: at most
    11 × 18,767 inversions of matrices up to 6 × 6 [E: well under a second].
  - The board stores them instead, at 442 numbers per 6-surface set [F `ALGORITHM.md` 11]. That is a memory choice of
    the hardware, not a definition.

### 2b. The coefficient table: two ways to make it complete in CMSSW

- **(a) An exported enumerated table** (my default). A new Python exporter enumerates every key the crossing rule can
  reach:
  - per |η| bin and z0 class, the surfaces crossable within the class's z0 range;
  - every non-empty subset of them with at most two outer surfaces;
  - every ladder code of the subset's barrel surfaces;
  - the four pT bins.

  It writes the training-track sets and makes every other set with the Python model at the key centre, exactly as
  `ZFull.make` does on first use. In CMSSW a missing key is then a bug and throws.
  - For: one implementation of the fit model (the Python one), so nothing can drift. It is what the hardware must
    hold anyway, so its set count also answers `ALGORITHM.md` appendix C.4.
  - Against: the size is not known until the exporter counts. My rough enumeration gives 20,000-80,000 sets per
    quantization scenario [E: central bins about 80 patterns × ladder codes; transition bins up to about 300 × 8
    classes]. That is about 10-70 MB in float32 and twice that in double.
  - With four quantization scenarios in one job, that is up to about 0.3-0.6 GB of resident memory. The 24-pair job
    is estimated at 11.8 GB of a 12 GB grid request [F report.md 15:32].
- **(b) A C++ port of the model** for the missing sets. CMSSW loads the training-track sets (1,201 final and 522
  step-1 [F `ALGORITHM.md` 6b], about 2 MB [E]) and the model constants. It makes any other set on first use, as the
  Python does, in a thread-safe cache of pure functions of the key.
  - For: a small payload and small memory; any sample works.
  - Against: a second implementation of `fu2.Model._estimate` (the prior with the 1/R re-levelling, Highland with the
    cumulative log term, the conditional mean, the set-covariance pass). That is about +2.5 agent-days, with its own
    closure (sets equal to 1e-9 relative, material). It is also code the board never runs.
- **Rule proposed:** (a) if the exporter's count is at most about 25,000 sets per scenario, otherwise (b). This is
  open question 1, in case the physicist prefers to fix it now.

### 2c. Where the pieces live and how they are loaded

- **Development and local tests.** The files go under the work area's external data area,
  `$CMSSW_BASE/external/$SCRAM_ARCH/data/L1Trigger/Phase3SmartPixels/data/brgbl/v1/`, and are found by
  `edm::FileInPath` under the same relative name. This is the pilot's mechanism for its payload [F `PILOT_LOG.md`,
  "Choices to see"].
  - A copy script fills the area from a staging folder and checks every md5.
  - The layout is `common/` (OT-only windows, geometry constants) and `<detector>/<quantization>/<angle>/` (rankers,
    narrowed windows, errors, tables, MVA models, word ranges), with one `manifest.json`.
- **The manifest records:**
  - the Python repository and commit;
  - the `LINES` configuration;
  - the training, validation and test files by role;
  - the input-track type (`_OT`, the 5-parameter prompt hybrid);
  - the detector, quantization and angle scenario;
  - the date;
  - md5 (checked by the C++, as the refit's loader does) and sha256.
- **Grid jobs.** The files are shipped flat with the job, as the heads are (the `makeCrabTaggerTier.py` pattern
  [F `PLAN.md` 2.7]).
  - The CRAB input sandbox has a size limit, about 100-120 MB as I recall it [E: not checked]. Option (a) of 2b with
    four scenarios could reach it: one more reason for the 25,000-set rule.
- **Long-term home:** open question 4.
- **Never in the source tree:** no MB-sized file and no reference file. The existing package's `data/` already holds
  5.1 MB of files from before the 2026-11-21 ruling [M]; they are not moved by this port.

### 2d. Test references

- Unit tests use in-code references of a few kB: 2-3 tracks per stage, written by the Python exporter as a C++
  initializer in the test file.
- The closure references (the per-stage Python dump of 100 events, about 50-100 MB [E]) stay outside the repository,
  at a path given by an environment variable. The tests skip cleanly without them [F `PLAN.md`, "Rulings of
  2026-11-21", item 3].

---

## 3. Inference

### 3a. What the release offers

[M: `config/toolbox/*/tools/selected/` of the development area, CMSSW_20_1_0_pre1]

| tool | version | where L1T already uses it |
|---|---|---|
| conifer | 1.7 | `L1Trigger/TrackFindingTracklet/src/TrackQuality.cc` (the hybrid's trkMVA1, with ap_fixed types); `Phase2L1ParticleFlow` e/γ (`conifer::BDT<ap_fixed…>` via FileInPath); this package's heads producer (`conifer::BDT<float,float>`) and refit BDT |
| hls (Xilinx ap_fixed headers) | 2025.05 | many `Phase2L1ParticleFlow` emulators; already in this package's plugin BuildFile |
| hls4mlEmulatorExtras | 1.1.4 | `L1TSC4NGJetProducer`, `L1NNCaloTauEmulator`: `hls4mlEmulator::ModelLoader` loads a separately compiled emulator library, shipped as its own external |
| onnxruntime | 1.26.0 | this package (the `smartpixels_emu` cluster networks) |
| tensorflow, xgboost (C library) | xgboost 1.7.5 | not in any L1T path I read |

### 3b. What I recommend

- **Ranking forests and the clean trees: conifer,** converted along the pilot's exporter path. Its conifer JSON, read
  back, equalled the source models' margins on 18,884 tracks (Δ = 0) [F `PILOT_LOG.md`, package 6].
  - Float types (`conifer::BDT<float,float>`) for the float reference; ap_fixed types when the formats exist. This is
    the same code path the hybrid's track quality uses.
  - **One check at export.** XGBoost sends x < t left. The comparison of conifer 1.7 must be confirmed on the
    integer-valued inputs at exactly a split value: slot index, window counts, flags, surface index, the −1 codes.
    If the two conventions differ, the exporter moves each threshold to the next float32 below. That is a converter
    definition written once, not an imitation of a Python detail.
  - The logistic outputs are compared as scores, as the Python does: score ≥ 0.1, pair score ≥ 0.3.
- **Networks: a small header-only fixed-point evaluator in the package.** The Python network is plain torch with its
  own declared quantization [M: `qmodel.py`]:
  - signed b-bit inputs with per-input integer bits;
  - weights with one power-of-two exponent per input column;
  - ReLU activations, unsigned at b bits, with one scale per layer;
  - exact biases and unrounded output accumulators;
  - "Evaluation in float64 is exact."

  The evaluator implements exactly that, in int64 or double, from a JSON export of the integer weights, exponents and
  encoders.
  - ONNX would run the float graph without the quantizers.
  - An hls4ml emulator library needs an hls4ml project and a compiled external for every network and every
    retraining, which is heavy for models retrained per scenario.
  - The OT study measured "ap_fixed = fixed-point model 0 LSB (56,735 tracks × 11 outputs)" for the same kind of
    network [F report.md 15:19]. So an ap_fixed version of the evaluator can follow without changing any result.
- **The fit: plain double in C++,** with no external library. The matrices are at most 16 × 16 and the removal blocks
  at most 6 × 6.

### 3c. Float first or straight to fixed point

- **Float first.** The Python reference is float (notruncfloat arithmetic). The fixed-point formats of every internal
  quantity are not defined yet [F `ALGORITHM.md` appendix D: "They come with the HLS emulation"], so there is nothing
  to close a fixed-point port against.
- **Already fixed point now:** the inputs of the quantization scenarios, the network (by its own definition) and the
  output word. These are ported as fixed point.
- **Prepared for later.** The fit and the windows are written over one scalar type. When the HLS emulation defines
  the formats, an ap_fixed instantiation is added, and the Python adopts the same formats, so closure stays
  definition against definition.
- **Why not straight to fixed point:** the formats would have to be invented in this port, which is the board
  design's job, and the closure would then be impossible.

---

## 4. Closure against the Python reference

### 4a. Ground rules

- **Pairing.** Every comparison first asserts the same set of (run, lumi, event) on both sides and the same OT track
  count per event, then pairs by event ID and OT track index [F memory `pair-events-by-id`].
- **Precondition (material).** The OT track columns and the cluster inputs that CMSSW used equal the nano's for 100 %
  of tracks and clusters. Under open question 2 option 1 they are bit-identical.
- **One harness.** The in-job TEST job writes TEST-ONLY per-stage tables (only in a study tier, as with the pilot's
  cluster tables). The Python per-stage dump runs on the same nano.
  - There is no standalone strict harness: the physicist dropped the refit's one in the pilot [F `PLAN.md`, "Rulings
    of 2026-11-22", item 4]. With bit-identical inputs, the in-job comparison is already strict.
- **The closure job.** It re-runs the canon_v5 chain from the RegeneratedGS input on the SD card (read only), on AAAA
  TTbar file 5. That is the pilot's closure file; the pilot's canonical set was bit-identical to canon_v5's
  [F `PILOT_LOG.md`, items 2 and 3].
- **Two closure points:**
  - **chain closure** (package 4): notruncfloat, against the final Python chain after the fixes of 4b. MVAs against
    today's _BRGBL models, as a machinery check;
  - **final closure** (package 11): the retrained MVAs and all four quantization scenarios.
- **No C++ imitation of numpy or Python arithmetic** [F memory `no-quirk-mimicry-in-cmssw`].
  - Where the two differ in an arithmetic detail, the Python takes the plain definition (4b) and the affected pieces
    are regenerated.
  - Ports of declared definitions are not imitations: the tie rules, the mirror, Mitchell's log2, the network's
    quantizers, the word's codes.
- **Reviews.** Each package's diff gets an independent review, with a pause for the physicist after every two rounds
  [F memory `pause-every-two-review-rounds`].

### 4b. Python definition fixes, before the reference is frozen for package 4

Found by reading. More may appear in closure; each gets the same treatment.

1. **Unstable φ sort.** `np.argsort(cl["globalPhi"][cm])` uses the default, unstable sort [M: `build_cand.py` 54,
   `partb.py` 311, `combi.py` 286]. Fix: `kind="stable"` over clusters in cluster-table order, which makes the
   declared tie rule deterministic.
2. **numpy's pairwise sums over the 8 surfaces** in the MVA inputs [M: `brgbl_inputs.py` 98-99, `.sum(1)` and
   `.sum((1, 2))`]. The same summation order was ruled out in the pilot [F `PLAN.md`, "Rulings of 2026-11-21",
   item 1]. Fix: explicit left-to-right sums. This affects only the MVA inputs, which are retrained in package 8
   anyway.
3. **float16 storage of quantized deltas.** `semul.py` stores the quantized-minus-float positions and the 4-bit
   decoded angles as float16 [M: `scenarios/semul.py` COLS: `dlx_*`, `dly_q`, `a_q4`, `b_q4`]. Fix: exact values,
   or recompute them from the codes. This affects the trunc scenarios only (package 10).
4. **The cap in the angle scenarios.** The cap used to be random wherever the bending angle was not sent
   [F `ALGORITHM.md` 9]. The ruling of 2026-11-26 keeps the cap on the on-sensor bending angle in every scenario
   [F report.md 15:20, item 3]. The CMSSW emulator implements the pT-ranked cap [F `PLAN.md` 2.2]; package 10 uses
   it too.
5. **Hardware read widths.** If the hardware limits are on (open question 3), the Python fetch applies the same read
   widths, in the same re-run of the final line, so training and production see the same clusters.
6. **Angle wrap of dph.** The convention is written out explicitly on both sides. A `%` against `fmod` sign
   difference is a definition question, not a closure fudge.

**Cost.** Re-running the final line on all 13 role files with fixes 1, 2 (and 5 if ruled) takes about 1 h of lane
and about 0.3 GB [F `FIX_PACKAGE.md` final run: about 330 MB in about 50 min].
- Its changes against today's final line are reported. They are minor unless a decision column moves beyond 1 paired
  error.
- That re-run is both the closure reference of package 4 and the training input of package 8.

### 4c. Per-stage tolerances, declared now

A **near-tie** is a margin below 1e-9 relative in double, or below one float32 ulp at a forest split or a score
threshold. Every near-tie is listed with its stage.

| stage | compared | criterion |
|---|---|---|
| 1 | crossing flags, window counts, overflow flags, slot lists (cluster-table indices, in order), slot-0 clusters, z0 class | 100 % identical except near-ties at a window edge or a distance tie (M) |
| 1 | u, v, dct, dph | \|Δ\| ≤ 1e-9 relative in double; the float32 forest inputs identical (M) |
| 2 | single-scorer and pair-ranker margins | \|Δ\| ≤ 1e-5 × max(1, \|margin\|), the pilot's criterion (M) |
| 2 | kept outer clusters | 100 % identical except near-ties (M) |
| 3 | step-1 correction and χ² (forced: the Python's clusters imposed) | \|Δ\| ≤ 1e-9 relative, or ≤ 1e-6 of the set's model σ (M) |
| 4 | fired flag, removed surface, projection, its χ² | flag 100 % except near-ties at \|Δχ² − 100\|; projection as for stage 3 (M) |
| 5 | inner crossing, narrowed windows, slots, counts | as stage 1 (M) |
| 6 | inner margins; top and second | as stage 2 (M) |
| 7 | 4 base fits, 27 costs (forced) | \|Δ\| ≤ 1e-9 × max(1, value) (M) |
| 7 | winner (free-running) | identical on ≥ 99.99 % of tracks, the rest near-ties only (M) |
| 7 | final parameters | ≤ 1e-6 σ for tracks with the same winner (M) |
| 8 | sidecar fields, kept-cluster indices | identical for tracks with the same winner (M) |

**End to end, in-job, per quantization scenario:**
- ≥ 99.9 % of tracks with identical kept-cluster sets (M). The pilot's refit reached 100 % in the trunc scenarios
  [F `PILOT_LOG.md`, 100 events]; here the forests' thresholds add near-ties.
  - In the trunc scenarios the Python recomputes global positions with float32 module frames. The physicist accepted
    that approximation in the pilot [F `PLAN.md`, "Rulings of 2026-11-21", item 4]. The remaining differences are
    reported per stage (minor).
- For those tracks, |Δ parameter| ≤ 0.01 σ for ≥ 99.9 % (M).
- The decision columns, paired, on the validation files (TTbar 8, H→ττ 4): b/c d0, prompt z0 core and 95 % width,
  prompt d0, displaced d0, and prompt 1/R at pT ≥ 10 GeV. Within 1 bootstrap error is minor; beyond 2 is material.

### 4d. Track MVAs and the word

- **Inputs.** Those not derived from the fit (the OT block, counts, flags): bit-identical (M). Fit-derived ones:
  |Δ| ≤ 1e-9 relative (M).
- **Encoded integer inputs:** identical for ≥ 99.9 % of tracks with identical kept clusters; the rest differ by one
  code at a boundary (M).
- **Network outputs, given identical codes:** identical, 0 LSB (M).
- **Clean trees:** |Δ| ≤ 1e-5 × max(1, |margin|) (M).
- **Start-radius reads:** |Δ ln r| ≤ 1e-6 (M). The pilot's own head reached 2.4e-7 [F `PILOT_LOG.md`].
- **Word codes:** identical for ≥ 99.9 % of tracks, the rest within 1 LSB at a code boundary (M). Pack and decode
  round-trip exactly (M, unit test).

### 4e. Unit tests (catch2, in-code references; a failure after one fix pass is material)

- **Stage 1:**
  - the crossing at the module ends (19.94 / 20.07 cm) and at the disc radii (3.0 / 16.5 cm);
  - the ladder bit at the split radii;
  - the z0 class at its edges;
  - window sizes from the table;
  - the φ pre-selection across ±π;
  - keep-nearest ties (the earlier in φ order).
- **Stage 2:**
  - the "next surface" in index order, including IL4's next being ID1;
  - the pair ranker's 24 rows for a track that does not cross one disc;
  - top and second ties.
- **Fit:**
  - the mirror for η < 0 (v and the z0 and tan λ rows);
  - a 2-surface set by hand;
  - removal by subtraction against an explicit fit on a consistent toy model (exact);
  - the outer check's 1-cluster branch, giving the −1 χ² rule.
- **Combinations:**
  - the order of the 27 and their duplicates, with ties to the earlier;
  - the price counted against step 1's outer choices.
- **MVAs:**
  - Mitchell's log2 and each encoder;
  - the fixed-point layer at saturation;
  - a 3-tree conifer model with an integer input at a split value.
- **Word:** pack and decode of every field at its range ends.
- **Manifest:** refusal on a wrong md5 and on a missing file.

### 4f. Configuration and constructor refusals

The list of 1g, plus a missing MVA model without `mvaAbsent`. Each is material if missing.

### 4g. Planted defects that must fail the closure

One passing is material:
- mirror off;
- ladder split radius shifted by 1 mm;
- z0 class off by one;
- outer check at ≥ instead of >;
- tie rule reversed;
- price 0;
- disc v as Δr in the fit;
- the −1 rule off;
- "next surface" outward instead of in index order;
- the checked cluster not removed from the projection;
- the cap off (trunc scenarios).

---

## 5. Integration

### 5a. With the stored-scenarios rollout (one job, several quantization scenarios)

- **One BR-GBL producer pair per (detector scenario, quantization scenario).**
  - notruncfloat reads `spixSmartPixelsRecHits`.
  - Each trunc scenario reads its instance of `spixSmartPixelsOutputs`. That instance holds every cluster in the
    original order, with "not sent" and the range flags [F `PLAN.md` 2.2].
  - The pilot's finding stands: the Python BR-GBL chain derives every quantization scenario itself from the stored
    cluster table, matching the CMSSW emulator [F report.md 15:32]. BR-GBL needs no emulator code of its own.
- **Per-scenario payload sets** (errors, tables, narrowed windows, forests, MVAs), made in package 10. The OT-only
  windows are shared [F `ALGORITHM.md` 9].
  - Until those sets exist, package 7 runs the notruncfloat set in every instance (TEST-ONLY). That proves the
    wiring: each instance reads its own rec hits and writes its own tables.
- **Order.** The physicist's order is the BR-GBL port, then the rollout, then the tagger scans on BR-GBL v1 tracks
  [F report.md 15:36].
  - The rollout's package 9 (merge, old-against-new identity) merges this branch too.
  - Its package 13 (the 24-pair job, timing and memory) measures BR-GBL inside it.
  - Its package 14 (the CMSSW_17 port) carries the BR-GBL files, file-identical.
  - The rollout's plan is not rewritten here; its packages gain the BR-GBL deltas costed in section 7.
- **Range flags.** The Python BR-GBL chain's handling of a flagged angle (its decoded edge value) is read from
  `semul.py` and its consumers at package 2. CMSSW implements that definition.

### 5b. With the nano

- **Tables are added, never dropped.** They go into existing tiers through the tags; no tier loses anything. No new
  tier is proposed: a new tier would need the physicist's sign-off [F memory `nano-no-drop-rule`].
- **Study tier:** the full BR-GBL content (track, surface, MVA and word, links).
- **Tagger tier:** the content of open question 5; my default is track, MVA and word.
  - The tagger tier has no clusters and no L1TTP [F report.md 15:32]. BR-GBL tracks made in CMSSW need neither
    there.
- **Size [E].**
  - A slim refit track set was 38.5 kB per event [F `PILOT_LOG.md`, package 8]. A BR-GBL set of track, MVA and word
    with about 60 columns is similar: about 30-40 kB per event.
  - The per-surface table (8 × about 20 columns) adds about 60-100 kB per event.
  - For comparison: a study tier is about 8.7 MB per event per detector scenario [F report.md 15:32], and the tagger
    tier 487.5 kB per event [F `PILOT_LOG.md`].
  - An event has about 150-190 prompt tracks [M: 193,276 tracks on 13 files of 100 events; 18,884 on 100 events of
    TTbar file 5, `PILOT_LOG.md`].

### 5c. Time and memory [E]

- **Time.** A refit variant takes 0.10-0.11 s per event at 4 threads [F `PILOT_LOG.md`]. BR-GBL per track costs at
  most 56 forest instances × 50 trees, four fits of at most 16 coordinates, and 27 subtractions. That gives about
  0.05-0.15 s per event per instance [E]. The MVA producer takes about 0.03 (a heads table measured 0.03 [F]).
- **Memory.** About 0.05-0.6 GB per instance, dominated by the coefficient table (option (a) or (b) of 2b).
- Package 13 measures both. If the 24-pair job with four BR-GBL instances goes above 12 GB, the rollout's own remedy
  applies: 3 threads, or a second job [F `PLAN.md`, pilot-gate table].

---

## 6. Dependencies

"E" is the physicist's v1 freeze. "D" is the WDMac deletion list, which frees space.

| item | needs E | needs D | can start now |
|---|---|---|---|
| Python definition fixes (4b items 1, 2, 6), re-run of the final line, exporter, per-stage dump | no | no (0.3 GB) | yes |
| framework-free core and unit tests | no: every frozen value is configuration or payload | no | yes |
| producers, sidecar, configuration, coexistence check | no | no | yes |
| chain closure on notruncfloat (TTbar file 5, 10 then 100 events) | no; it is repeated only if E changes the chain | no (0.5 GB slim TEST output, removed after) | yes |
| MVA evaluators and word packer, with a machinery closure against today's _BRGBL models | the MVA design (6 + 5 or 6), the input list (the open "signed pull" and per-angle local inputs [F report.md 11:58]), the word's allocation and set-number width | no | yes |
| nano tables and tags | the tagger-tier content (question 5) | no | yes |
| quantization-scenario wiring (TEST payloads) | no | no (0.3 GB) | after the tables |
| **package 8:** MVA retraining on the final configuration's tracks (notruncfloat, both angles), and the rule check | the input list; a change at E means a re-run (1.5-2.5 h) | no: 0.4-0.6 GB fits either disk's headroom on its own, but not beside package 10 | yes, after the re-run of the final line |
| **package 9:** word re-check with the retrained MVAs | the set-number width (question 7) and the χ² bins | no | after package 8 |
| **package 10:** trunc-scenario payload sets of the final configuration, and their MVAs | the angle scenarios to produce (question 6) | **yes: 2.3-3.2 GB** [E] | after D |
| **package 11:** final closure | yes | no (≤ 0.4 GB peak) | after packages 9 and 10 |
| rollout merge and its BR-GBL deltas | yes | no (0.5 GB) | after the final closure and the rollout gate |

**What the freeze must still fix,** beyond `ALGORITHM.md` section 7:
- the MVA design and its inputs;
- the angle-availability scenarios to produce (question 6);
- the word's set-number width (question 7) and the χ² bins;
- the hardware-limit switch (question 3).

---

## 7. Packages and estimates

- **Effort unit.** Effort is in agent-days including review rounds, in the convention of the stored-scenarios plan.
  - Calibration: that plan's pilot was costed at 17.75 agent-days (packages 1-8), and its log runs from 2026-11-21
    09:45 to the gate on 2026-11-22 [M: `PILOT_LOG.md` timestamps].
  - Elapsed time has been much shorter than the agent-day figures. Lane hours are the better guide to elapsed time.
- **Lane basis** [F `PILOT_LOG.md` unless marked]:
  - a first build in the development area: about 30 min in 7 jobs (package 2);
  - a 10-event AAAA job: 96-196 s per tier;
  - a 100-event file: 310-412 s for both tiers at 4 threads;
  - the final line on 13 files: about 50 min [F `FIX_PACKAGE.md`];
  - the 2026-11-24 MVA study (declared ladder plus follow-ups): about 1.5 h [F `SHARED_NETWORK.md`, section heading
    times].

| # | package | agent-days | lane | own disk, peak | starts |
|---|---|---|---|---|---|
| 0 | independent review of this plan | 0.5 | – | – | now |
| 1 | Python: fixes 4b (1, 2, 6), re-run of the final line on the 13 role files, per-stage dump, exporter and manifest (notruncfloat) | 1.5 | 1.0 h | 0.3 GB | now (Python only) |
| 2 | framework-free core, stages 1-8; unit tests with in-code references | 4 | 0.3 h | < 0.1 GB | now |
| 3 | track producer, sidecar format and spec, configuration entry, refusals, coexistence identity check | 2.5 | 1.0 h | 0.2 GB | after 2 |
| 4 | chain closure, notruncfloat, TTbar file 5, 10 then 100 events, per stage (4c) | 1.5 | 1.0 h | 0.5 GB | after 1, 3 |
| 5 | MVA producer: both input builders, encoders, fixed-point evaluator, conifer clean trees, corrected tracks, word; machinery closure against today's _BRGBL models | 3 | 0.7 h | 0.1 GB | evaluators now; producer after 3 |
| 6 | nano tables, tags, tier composition, configuration tests | 1.5 | 0.5 h | 0.2 GB | after 3, 5 |
| 7 | quantization-scenario instances (TEST payloads), a one-job test of AAAA × 4 | 1 | 0.7 h | 0.3 GB | after 6 |
| | **first half (needs neither E nor D)** | **15.5** | **5.2 h** | **≤ 0.6 GB at a time** | |
| 8 | MVA retraining on the final configuration's own tracks (canon_v5 role files, notruncfloat, both angles): the six of the declared joint network at the 1,500 step, the 16 × 16 correction network, trees_BRGBL and the start forest; 3-5 seeds and 10-20 tree trials; then the rule check (declared below) and the write-up in `SHARED_NETWORK.md`; export | 1.5 | 1.5-2.5 h | 0.4-0.6 GB [E: today's study used cache 207 MB and chain 196 MB, M] | after 1 |
| 9 | 192-bit word re-check with the retrained MVAs: information lost per MVA field at its width, the corrected parameters' cores and 95 % widths under rounding, out-of-range shares, the χ² bins, the set-number width (question 7) | 0.75 | 0.3 h | < 0.05 GB | after 8 |
| 10 | trunc-scenario payload sets of the final configuration (fixes 4b 3-4; the rule of `ALGORITHM.md` 9; both angles) and their MVAs; export. If the sweep agent's AAAA rerun on the final configuration delivers the sets, this package is the export only (0.5 day) | 2 (0.5) | 3-4 h | 2.3-3.2 GB [E: a new cluster cache about 1.0 GB, today's measured; 3 lines at about 0.43 GB each, the sweep's measured per-scenario folders; 3 MVA sets 0.3-0.9 GB] | after D |
| 11 | final closure: the retrained MVAs and all four quantization scenarios, 100 events; the decision columns on the validation files | 1.5 | 1.5-2 h | ≤ 0.4 GB peak (removed after each check) | after 9, 10 |
| 12 | documents: README from `ALGORITHM.md`, sidecar spec, payload README | 0.75 | – | – | with 11 |
| | **second half** | **6.5 (5 if the sweep delivers package 10)** | **6.3-8.8 h** | **about 3-4 GB, 2.3-3.2 GB of it waiting for D** | |
| 13 | BR-GBL deltas in the rollout: merge (its package 9), the 24-pair job with BR-GBL (its 13), the CMSSW_17 files (its 14) | 1.5 | 1.5 h | 0.5 GB | after 11 and the rollout gate |
| | **total** | **about 23.5** (22 if the sweep delivers package 10; +2.5 with option (b) of 2b) | **about 13-15.5 h** | **about 3.5-5 GB new** (plus about 0.1-0.3 GB of payload staging [E]) | |

**The physicist's MVA rule, as package 8 will apply it (declared now; question 8 if another reading is wanted):**
- **"The six stay decent":** the six outputs are not worse than trees_BRGBL beyond 2 paired errors in any of the 11
  quantities (ten widths and the start-radius loss) on the validation files. This is the declared criterion of
  `BRGBL_MVA_PLAN.md` section 6, and validation is the gate the physicist kept in the pilot [F `PLAN.md`, "Rulings
  of 2026-11-22", item 3].
- **"The corrections truly improve d0":** the corrected d0 core is better than the fit's own d0 core beyond 2 paired
  errors in the prompt or displaced class on validation. It must be no worse in any class beyond 2 errors. No other
  parameter's core may be worse beyond 2 errors in any class.
  - This is judged on the parameter itself, not on the six's widths: the physicist's "(not resolution regression from
    the main 6 heads)".
- **Outcome:** 6 + 5 if both hold; else the six alone, with the corrected track collection equal to the fit. Test
  numbers are quoted once and choose nothing.

**Local disk** [M: `df` and `du` today; the floors from the brief; the guards' units from `fixchain.guard_disk` and
`brgbl_chain.disk_free_mb`]:

| disk | free | floor | headroom | what this plan needs there |
|---|---|---|---|---|
| internal | 12.7 GiB (brief; `df` shows 13 GiB) | 12 GiB (the `df -m` guard, 12,288 MiB) | about 0.7 GiB | packages 1-7: ≤ 0.6 GB at a time, each test output removed after its check (own outputs only) |
| WDMac | 5.45 GiB | 5 GB (the guard's 5e9 bytes = 4.66 GiB) | about 0.8 GiB | package 8 (0.4-0.6 GB) fits on its own; package 10 (2.3-3.2 GB) waits for D |
| SD card NJM256GBSD | 2.3 MiB [M] | – | none | read only: the RegeneratedGS inputs of the closure jobs [F report.md 15:36] |

---

## 8. Risks

1. **The coefficient table's completeness and size** (2b). It is unknown until the exporter counts, and it decides
   the payload size, the job memory and the grid sandbox.
2. **The MVA rule may fall to "six only".** In the 2026-11-24 study the two-network design passed on test, but failed
   on validation: the six were worse on displaced z0, and the corrections on prompt z0 (+0.9 %)
   [F `SHARED_NETWORK.md`, "Track MVAs_BRGBL", item 4]. On the final configuration's tracks the outcome is open. The
   port handles either outcome without code changes.
3. **The conifer and XGBoost split convention on integer inputs** (3b). It is checked at export, before any closure.
4. **Near-ties in the trunc scenarios** from the Python's float32 frames. They are accepted as in the pilot and
   reported per stage.
5. **Memory of the 24-pair job** with four BR-GBL instances (5c).
6. **Disk** (7): package 10 is blocked until D. Package 8 fits the headroom only while nothing else lands on the same
   disk.

---

## 9. Open questions for the physicist

1. **How does CMSSW get a complete coefficient table?**
   - (1) An exported table of every reachable key if it stays at or below about 25,000 sets per scenario, otherwise
     (2). This is my default.
   - (2) A C++ copy of the fit model that makes the missing sets on first use: +2.5 agent-days and a small payload.
   - (3) Always (1), whatever its size.
2. **At what precision does BR-GBL read the cluster inputs?**
   - (1) globalZ and the two direction values at the nano's stored 16 bits. This matches the pilot's ruling for the
     emulator and closes exactly. It moves z by at most about 1.5 µm at |z| = 20 cm and 4 µm on the outermost disc
     [E: 2^-17 relative], which the Python reference and its training already see. My default.
   - (2) Full precision, with closure through a TEST-ONLY full-precision nano.
3. **Hardware limits** (read widths 32 / 16 / 48 / 32, which drop clusters on 0.04-0.34 % of crossings
   [F `ALGORITHM.md` stage 1]):
   - (1) On in production and in the Python reference, through the same re-run of the final line in package 1. My
     default.
   - (2) Off everywhere until the board is designed.
4. **Where do the payload files live long term?**
   - (1) The external data area of each work area, filled by a copy script, with the files shipped with grid jobs:
     the pilot's way, and my default.
   - (2) A separate data repository in cms-data layout on the fork's account.
   - (3) The EOS group area, uploaded by you (I cannot reach EOS).
5. **What BR-GBL content goes into the tagger tier?**
   - (1) Track, MVA and word columns, about 30-40 kB per event [E]. My default; the study tier gets everything.
   - (2) (1) plus the per-surface table, about +60-100 kB per event [E].
   - (3) The full study-tier content.
6. **Which angle-availability scenarios are produced?** Each has its own forests.
   - (1) Both angles in all four quantization scenarios: 4 BR-GBL sets for AAAA. My default.
   - (2) All four angle scenarios × four quantization scenarios: 16 sets (package 10 about 4 times larger).
   - (3) Both angles at notruncfloat only, first.
7. **The 192-bit word's covariance set number is 13 bits,** sized for 7,139 sets [F `OUTPUT_FORMAT.md` 1g]. The final
   table addresses 7,543 sets, with a complete table estimated at 10,194-18,767 [F `ALGORITHM.md` 6b]. That needs 13-15
   bits, and more if the enumeration of 2b is larger.
   - (1) 15 bits, taking 2 of the 5 reserved bits.
   - (2) 14 bits, if the complete table stays at or below 16,384 sets.
   - (3) Drop the set number: the five predicted widths carry the per-track uncertainty.
8. **How is the MVA rule read?** My reading is declared in section 7.
   - (1) As declared: both conditions on the validation files, at 2 paired errors. My default.
   - (2) The same conditions on the test files, because the trees' trials were picked on validation, which favours the
     trees [F `SHARED_NETWORK.md`, "Choices", item 2].
   - (3) As (1), but allowing one of the 11 six-output quantities worse by less than 3 errors.
9. **The scenario cluster cache** (1.0 GB [M], float16 deltas) is regenerated with exact values in package 10:
   - (1) It replaces the current cache in place after a check. This frees the old copy; it needs your word, since it
     deletes.
   - (2) It goes beside the current cache, after D.
10. **Where is the code developed?**
    - (1) A new branch `smartpixels-phase3-brgbl` from `smartpixels-phase3-quant` in the existing quant_dev area,
      merged with the rollout's package 9. No new disk; my default.
    - (2) A separate new development area: about +1 GiB internal, not available today.

**Removed in this revision:**
- The former question on which OT collection the production carries: the answer is the 5-parameter tracks
  everywhere, and the seedless-refit benchmark is unchanged.
- The former question on the scope of the re-derivation: nothing needs it any more. The only per-scenario
  re-derivation left (package 10) follows `ALGORITHM.md` section 9's declared rule: the same code, with every tuned
  constant fixed.
- The former question on where the re-made role files go: there are none.

---

## Sources read

- **The physicist's correction** of 2026-11-26 (evening), relayed by the coordinator.
- **`doc-archive/br-gbl/`:**
  - `ALGORITHM.md` (all);
  - `FIX_PACKAGE.md` ("Final run", memory, latency, resources);
  - `OUTPUT_FORMAT.md` (sections 1 and 1d-1g);
  - `ANGLE_QUANT_SCENARIOS.md` (header and answer).
- **`doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md`:** "Final_seedlessRefit" and "Track MVAs_BRGBL".
- **`scratch_local/`:**
  - `br_gbl_fixes/fixchain.py` (`LINES`, tables, `build`, `final_fit_all`, `run_file`, `line`) and `fixmem.py`
    (docstring);
  - `br_gbl_skips/adopted_chain.py` (`Combinations`, `mask_of`, `base_of`);
  - `direct_regression_bdt/fu3.py` (`FullTable`), `drb.py`, and the sort lines of `build_cand.py`, `partb.py`,
    `combi.py`;
  - `direct_regression_bdt/scenarios/semul.py` (header);
  - `track_mva_shared_network/BRGBL_MVA_PLAN.md`, `brgbl_net.py` (header), `qmodel.py` (header), `encoders.py`
    (header), `brgbl_inputs.py` (sums), `reg_brgbl_features.py` (header), `brgbl_chain.py` (`CovTable`,
    `disk_free_mb`).
- **File sizes:** `br_gbl_fixes/cache/` and `chain/..._final/`; on WDMac, `direct_regression_bdt/` (including
  `scenarios/`) and `track_mva_brgbl/`.
- **The quant_dev area, branch `smartpixels-phase3-quant`:**
  - `L1Trigger/Phase3SmartPixels/doc/StoringQuantizationScenarios/PLAN.md` (sections 1-4, packages 9-14, the
    amendments and rulings) and `PILOT_LOG.md`;
  - the `BuildFile.xml` files and `interface/SmartPixelsRefitSidecar.h`;
  - the products and modes of `L1SmartPixelsTrackProducer.cc`;
  - `python/customizeSmartPixels_cff.py` (modes, suffix model, `attachStubRebuildChain`);
  - `data/README.md`;
  - `DataFormats/Phase3SmartPixels` (`SmartPixelsRecHit.h`, `SmartPixelsNanoPrecision.h`);
  - the cluster-table and heads producers (columns, model loading);
  - `DPGAnalysis/Phase2L1TNanoAOD/python/l1tPh2TrkNanotables_cff.py`;
  - the release tool definitions under `config/toolbox`, and the conifer and hls4ml users in `L1Trigger`.
- **`.agent-work/sp-review-2026-10/report.md`,** 2026-11-25 to 2026-11-26 15:36.
- **Memories:**
  - Serena: `smartpixels-phase3-rebuild-state`, `smartpixels-tier2-refit-plan`, `smartpixels-infra-corrections`;
  - auto-memory: `no-reference-files-in-cmssw`, `no-quirk-mimicry-in-cmssw`, `track-mva-input-postfix`,
    `canon-v5-hybrid-is-5-parameter`, `br-gbl-algorithm-description`, `l1-latency-and-device-framing`,
    `cmssw-addpkg-not-sparse`.
