# BR-GBL v1 in CMSSW: port plan

Plan only, written 2026-11-26 from reading the documents and code listed at the end. Nothing has been implemented,
built, run or committed. Detector scenario AAAA; input tracks `_OT` (the prompt hybrid tracks); output tracks
`_BRGBL`. The angles are placeholders from a stand-in network, so nothing here is a statement about the sensor.

Labels: **[M]** measured by me today (file sizes, code read, `df`); **[E]** estimated, with its basis; **[F file]**
taken from a document, file named. "Material" and "minor" follow the usual rule: only a material failure goes back to
the physicist; a minor deviation ships, documented.

**What "BR-GBL v1" means in this plan.** It is the proposal the physicist has not yet frozen (decision E):
- **the algorithm:** the "final" configuration of 2026-11-25 (`ALGORITHM.md` stages 1-8; `fixchain.py`
  `LINES["final"]`; the fixes in `FIX_PACKAGE.md`);
- **the track MVAs_BRGBL:** the six outputs of the declared joint network (1,554 multiplications), the separate
  16 × 16 correction network (+1,888) and the clean-track trees_BRGBL (100 trees × depth 3 per window)
  [F `SHARED_NETWORK.md`, "Track MVAs_BRGBL"]. The physicist's rule: "If the 6 + 5 DNN heads were still decently
  performant and improved d0 resolution …, then that one; otherwise the 6-DNN head; plus the clean-tree of course"
  [F report.md, 2026-11-26 15:20];
- **the output word:** 192 bits [F `OUTPUT_FORMAT.md` section 1; report.md 2026-11-26 15:20, item 10];
- **the input tracks:** the 4-parameter hybrid Kalman filter as in production (Hnpar = 4, d0 not fitted). Every
  trained or derived piece is re-derived on 4-parameter inputs before the final closure.

---

## Answer first

1. **Port first against today's 5-parameter Python reference, then swap payloads.** The final Python chain exists
   on all 13 role files of canon_v5 (5-parameter prompt tracks) [M: `br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_final/`,
   103 MB]. The C++ can be written and closed against it now (packages 1-7, about 15.5 agent-days, 4.7-5.2 h lane).
   The 4-parameter re-derivation (packages 8-10) then changes payloads, not code. Every count, threshold and table
   the freeze could still move is a configuration value or a payload entry, not a constant in the C++.
2. **Modules.** A new framework-free core plus two producers in `L1Trigger/Phase3SmartPixels`:
   - `L1SmartPixelsBRGBLTrackProducer` makes the BR-GBL tracks (TTTracks, 1:1 with the OT tracks) and a per-track
     sidecar;
   - `L1SmartPixelsBRGBLTrackMVAProducer` makes the track MVAs, the corrected tracks and the 192-bit word.
   - New nano tables come in through a flavour tag. The seedless refit's producer, engine, payloads and tables are
     not touched. They stay as the benchmark, and a byte-identity check proves it.
3. **Payloads stay outside the source tree.** They live in the external data area found through the CMSSW search
   path, behind a manifest with md5, sha256 and provenance. This is the pilot's mechanism for its 10.4 MB library
   [F `PILOT_LOG.md`, package 1 and "Choices to see"]. Only kB-sized test references go in the code.
   - The coefficient table is the one large item. The Python never writes it today: it builds the table in memory on
     each run and makes the model-computed sets on first use [M: `fixchain.build`, `fu3.FullTable.__call__`].
   - Choosing how CMSSW gets a complete table is open question 2.
4. **Inference.** Forests through conifer (in the release at 1.7, already used by this package and by the hybrid's
   track quality) [M].
   - The networks through a small fixed-point evaluator in the package. Its arithmetic is the Python's own declared
     power-of-two definition ("evaluation in float64 is exact") [M: `qmodel.py` docstring].
   - No ONNX and no hls4ml shared-library emulator.
   - The fit is ported in float (double) first. Fixed point follows with the HLS emulation, because no format is
     defined yet [F `ALGORITHM.md` appendix D].
5. **Closure.** One in-job harness with per-stage TEST-ONLY dumps, paired by (run, lumi, event) and track index. The
   tolerances below are declared now.
   - Under open question 3 option 1, CMSSW reads exactly the values the Python reads from the nano. Integer outcomes
     must then be 100 % identical, except near-ties, which are listed.
   - Python-side definition fixes come first (stable sorts, plain left-to-right sums, no float16 storage of quantized
     values). No C++ imitates a numpy detail.
6. **Integration.** One BR-GBL producer per (detector scenario, quantization scenario). Each reads that scenario's
   rec-hit collection from the pilot's emulator, so one job holds all four quantization scenarios.
   - The nano tiers gain tables and lose none. No new tier is proposed.
7. **Dependencies.** Packages 1-7 need neither the freeze (E) nor the 4-parameter inputs.
   - Package 8 (the 4-parameter role files, about 11 GB [F report.md 15:36]) needs disk (D).
   - Package 9 (the re-derivation) needs E and package 8.
8. **Estimates.** About 23 agent-days in the convention of the stored-scenarios plan, about 13-16 h of lane, and
   about 15-17 GB of new local disk, 11 GB of it the 4-parameter role files [E].
   - Today's headroom is about 0.7 GiB internal and 0.8 GiB on WDMac. The SD card is full [M: `df`].
   - So packages 8-10 wait for D. Packages 1-7 fit if each test output is removed after its check.
9. **Open questions:** eleven, in section 9. The most consequential is 1: which prompt OT collection the production
   carries, because the seedless-refit benchmark was calibrated on 5-parameter tracks.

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
- **The extended (displaced) collection.** BR-GBL v1 reads `_OT` prompt tracks only [F `ALGORITHM.md` header]. Say
  if it is wanted.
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
  - Before branching, confirm the pilot's code is committed on `smartpixels-phase3-quant`. `PILOT_LOG.md` calls it
    "uncommitted until the gate review", and the gate passed on 2026-11-22.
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
| `L1Trigger/TrackFindingTracklet` | none: Hnpar is a configuration parameter (`attachStubRebuildChain(..., promptHnpar=4)`) [M: `customizeSmartPixels_cff.py` 782-887] |
| `DataFormats/Phase3SmartPixels` | none (the rec hits already carry the flags BR-GBL needs) |

### 1b. Module graph

```
OT prompt TTTracks (Hnpar 4) --------------------------+---------------------------------------------+
                                                       |                                             |
rec hits:  spixSmartPixelsRecHits (notruncfloat)       |                                             |
           spixSmartPixelsOutputs:{truncfloat,         v                                             v
             trunc4744, trunc4444}  ---------> L1SmartPixelsBRGBLTrackProducer (one per        L1SmartPixelsTrackProducer
                                                (detector scenario, quantization scenario))     (seedless refit: unchanged,
                                                 -> TTTrackCollection _BRGBL (1:1 with OT)       the benchmark)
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

- **OT tracks.** The prompt tracklet TTTracks, `l1tTTTracksFromTrackletEmulation:Level1TTTracks`, at Hnpar = 4.
  - The shipped default is Hnpar 4. The repository's rebuild-from-stubs posture defaults to 5 and takes
    `promptHnpar=4` [M: `customizeSmartPixels_cff.py` 770-791].
  - **Loud guard:** the producer throws on the first track whose `nFitPars()` is not the configured
    `expectedOTFitParameters` (default 4). The machinery closure on canon_v5 sets 5 in a TEST-ONLY configuration.
  - The fields read are the 22 OT inputs of `drb.OT_FEAT` [F `ALGORITHM.md` 1a]: the five parameters, the five
    covariance diagonals (from `helixCovMat`), three χ², the number of stubs, trkMVA1 and seven hit-pattern bits.
  - At Hnpar 4, d0 and σ²(d0) are 0 for every track [F memory `smartpixels-tier2-refit-plan`, "4-par prompt tracks
    have sigma(d0)=0"]. The retrained forests simply never split on them, and the inputs stay in the list.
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

The core mirrors `SmartPixelsRefitV3` (framework-free engine, `Config`, `Payloads::load` with md5 checks
[M: `src/SmartPixelsRefitV3.cc` 458-471]).

| unit | content (stages of `ALGORITHM.md`) |
|---|---|
| `BRGBLConfig` | every constant of `ALGORITHM.md` section 7 as a value with the v1 default: score threshold 0.1 (≥), pair threshold 0.3 (≥), price 50, outer-check threshold 100 (strictly >), keep-nearest 5 / 3 / 4 / 4, inner slots 8 / 4 / 8 / 4, read widths 32 / 16 / 48 / 32 and the hardware-limit switch, missing-input codes −1e9 / −1 / −1, dct clip ±50, φ pre-selection W_u / max(r_ref − 1, 1) + 0.02, angle scenario. Geometry constants (radii, module ends 19.94 / 20.07 cm, disc z and 3.0-16.5 cm, ladder split and median radii, z0 class edges) come from the payload manifest, so a re-derivation never needs a rebuild |
| `BRGBLPayloads` | the manifest loader: md5 and sha256 of every file, refusal on mismatch or a missing file, the provenance block kept for the job report |
| `BRGBLClusterStore` | per event and per rec-hit collection: per surface (and disc side), clusters sorted by global φ with the cluster-table index as the second key, so the tie rule "the earlier cluster in the φ-sorted list" is deterministic; the φ pre-selection by binary search with the ±2π wrap the Python uses [M: `build_cand.py` 57] |
| `BRGBLGeometry` | helix z at r and r at z, the crossing rule at both ladder median radii, u, v (v as Δr on discs for windows and rankings, Δz in the fits), dct, dph, the ladder bit, the z0 class |
| `BRGBLWindows` | the OT-only window (99 % outer, 98 % inner: a, b per surface × 26 \|η\| intervals; f per pT class), keep-nearest by the 68 %-width distance, uncapped window count, overflow flags; the narrowed window (n = 1, 2 × 13 \|η\| × 3 pT) with the window-normalized distance |
| `BRGBLRanking` | the 32-input single scorers (IL3, IL4), the disc pair ranker's candidate rows (24 pairs, chord slopes with the stored 1 / (r₂ − r₁)), the 39-input inner rankers, the "next surface" inputs in index order IL1 … ID4, top and second with ties to the nearer slot |
| `BRGBLFit` | the coefficient-set address (\|η\| bin, pT bin, pattern, ladder code, z0 class on disc patterns); the mirror for η < 0; the step-1 fit; the outer check by subtraction, including the −1 rule; the 4 base fits; the 27 combinations in the Python's order (outer 00, 02, 20 × inner p00 … p22 [M: `adopted_chain.Combinations`]); cost = χ² + 50 × skips, the first minimum winning; the winner's parameters by subtraction. Arithmetic is in double, behind one scalar type, so a fixed-point instantiation can be added later (section 3c) |
| `BRGBLOutputs` | the per-track and per-surface records of `ALGORITHM.md` 1c, which are the sidecar content |
| `BRGBLTrackMVA` | the 81-input builder [F `BRGBL_MVA_PLAN.md` section 2]; the correction network's own input block (`reg_brgbl_features.py`); the encoders (lin / log / log1p / slog1p / log1m with Mitchell's log2 by frexp; centre, 2^k scale, saturation) [M: `encoders.py`]; the fixed-point MLP (section 3); the conifer clean trees; the window pick at \|fit d0\| ≤ 0.02 cm; the start-radius curve read at 0.01 cm, 0.1 cm and the first crossing (linear in ln R between the 13 knots) [M: `qmodel.py`] |
| `BRGBLWord` | the 192-bit pack and decode, with the field widths, ranges and LSBs of `OUTPUT_FORMAT.md` section 1 from the payload |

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
  - **`BRGBLSidecar`**: `trackInfo` (one per track) and `surfaceInfo` (8 per track, fixed order IL1 … ID4).
    - **Track fields:**
      - status bits (fit performed, outer check fired, any window over its slots, any read width exceeded);
      - outer clusters kept by step 1 and in the projection;
      - step-1 χ² and the projection's χ²;
      - final χ² and the number of coordinates;
      - the attached and crossed patterns;
      - the ladder code and z0 class;
      - the set address;
      - the kept combination (0-26) and the skips by choice;
      - the step-1 correction (5);
      - the set's covariance diagonal (5).
    - **Surface fields:**
      - crossed;
      - the window count (uncapped);
      - slots exceeded, read width exceeded;
      - the kept cluster's cluster-table index, or −1;
      - the choice (none, top, second);
      - left empty by the price rule;
      - the top and second scores;
      - u, v, r, z against the OT helix;
      - dct, dph and the post-fit residuals u and v against the fitted track.
    - Sentinels −999 and integer defaults 0, as `SmartPixelsRefitSidecar`. Spec in `doc/BRGBL/SidecarSpec.md`.
    - Version and checksum pinned in `classes_def.xml`.
- **`L1SmartPixelsBRGBLTrackMVAProducer`** (global).
  - **Reads:** the BR-GBL tracks, the sidecar and the OT tracks.
  - **Produces:**
    - `smartpixels::BRGBLTrackMVA` per track: window bit, clean logit, five log σ̂, three start-radius logits, five
      corrections, validity bits;
    - a second `TTTrackCollection` (instance `Level1TTTracksCorrected`): fit plus corrections, or the fit itself
      when the correction network is ruled out;
    - the 192-bit words.
  - **Models.** A missing model is refused in the constructor unless the configuration lists the track set as
    MVA-absent, which follows the pilot's `headsAbsent` rule [F `PLAN.md` 2.7].
  - **Naming.** Every model file, product instance and table name carries `BRGBL` [F memory `track-mva-input-postfix`].

### 1f. Nano tables

- **Flavour tags.**
  - `@SPBRGBL` adds the notruncfloat BR-GBL set to a tier.
  - The quantization tags (`@SPQuantTrackSetsSlim`, `@SPQuantTrackSetsFull`) add the BR-GBL set of each trunc
    scenario when BR-GBL is configured.
- **Tables per set** (`<Q>` is empty, `Truncfloat`, `Trunc4744` or `Trunc4444`; every label ends in `Table`):
  - `L1TSmartPixelsBRGBLTrack<Q>`: the TTTrack columns, plus the sidecar's track fields, plus `l1TrackIdx`;
  - `L1TSmartPixelsBRGBLSurface<Q>`: 8 entries per track along axis 1, the sidecar's surface fields;
  - `L1TSmartPixelsBRGBLTrackMVA<Q>`: an extension of the track table with the MVA outputs, the corrected
    parameters and the word's field codes as integer columns, like L1TTrack's `hw*`;
  - `L1TSmartPixelsBRGBLTrack<Q>Cluster`: track → kept-cluster links, reusing the existing link producer.
- **Shared schema.** Columns that mean the same as in the refit's slim track sets keep the same names, so the tagger
  can switch track sets by name.
- **Truth.** No truth column in any BR-GBL table. The TRUTH-ONLY joins (the clean label, own clusters) are made
  offline through the cluster-table indices, as for the slim sets [F memory `truth-leak-guard`].

### 1g. Configuration entry point

- **Mode vocabulary.** `brgbl` is a new entry in the mode vocabulary of `customizeSmartPixels_cff.py`, not truth
  required. The existing suffix model then gives labels such as `l1tSmartPixelsTrackProducerWbrgblAAAA` and
  `...AAAATrunc4744`, and the derived table labels [M: `smartPixelsVariantSuffix`, 316-338]. The physicist may
  rename.
- **`smartPixelsNanoParams(..., brgbl={...})`** with named keys:
  - `detectorScenarios` (default `["AAAA"]`);
  - `quantScenarios`;
  - `angleScenario` (default both angles);
  - `payloadManifest`;
  - `hardwareLimits`;
  - `mvas` (`"six+five"` or `"six"`);
  - `mvaAbsent`;
  - `expectedOTFitParameters`.
- **Refusals in Python**, each material if missing:
  - a detector scenario without a payload set;
  - an unknown quantization or angle scenario;
  - BR-GBL with a prompt chain whose Hnpar differs from `expectedOTFitParameters`;
  - a label not ending in `Table`;
  - a tier losing a table.
- **Refusals in C++:** the payload md5 or sha256, and the OT fit-parameter count.

### 1h. Coexistence with the seedless refit (the benchmark)

The physicist's instruction: "Do not destroy the KF-variant, keep it as a benchmark."
- No line of `L1SmartPixelsTrackProducer.cc`, `SmartPixelsRefitV3`, the refit_v3 payloads or the refit tables
  changes.
- The BR-GBL producers read the same OT tracks and rec hits and write under their own labels.
- **Check (material):** with and without `@SPBRGBL`, every pre-existing column of every table is identical, paired by
  (run, lumi, event). This is the pilot's `compare_nano.py` check [F `PILOT_LOG.md`, package 2].
- The one shared edit, moving the global-direction function into a header, is covered by the same check on the
  cluster table.
- The benchmark's own input changes only if the production switches the prompt collection to Hnpar 4 (open
  question 1).

---

## 2. Trained and derived pieces

### 2a. Inventory

"Re-derived on 4-parameter" means the same procedure is re-run on the 4-parameter role files.

| piece | Python source today | size [M unless marked] | CMSSW form | re-derived on 4-parameter | per quantization scenario |
|---|---|---|---|---|---|
| OT-only window, outer 99 % | `br_gbl_fixes/cache/windows_new.json` | 212,525 B | JSON (a, b, f tables) | yes | no (stays) [F `ALGORITHM.md` 9] |
| OT-only window, inner 98 % | WDMac `window_occupancy/windows.json` | 211,773 B | JSON | yes | no |
| narrowed-window table | WDMac `eval/partb_windows_rkmx_out_d3_n50c_g.json` | 35,524 B | JSON | yes | yes |
| IL3, IL4 single scorers (50 × 3) | `cache/wide99new_{IL3,IL4}.ubj` | 58,752 / 57,459 B | conifer JSON | yes | yes |
| disc pair ranker 4 × 4 (50 × 3) and its threshold 0.3 | `cache/pairdisc_4x4_new.{ubj,json}` | 58,685 B | conifer JSON; threshold in the manifest | yes (threshold by the same rule) | yes |
| inner rankers IL1, IL2, ID1, ID2 (50 × 3) | WDMac `models/step2_rkmx_out_d3_n50c_g_slots8-4-8-4_*.ubj` | about 58 KB each | conifer JSON | yes | yes |
| measurement errors σ_noise, ladder median radii | `chain/..._final/model_constants.npz` | 2,368 B | JSON | yes | yes |
| z0 class edges and model-set z0; disc mean \|z\| | `fixchain.build` info [F `ALGORITHM.md` 6b] | bytes | manifest | yes | no |
| prior, material, scattering scale 1.072, 1/R re-levelling | `fu2.fit_prior`, `material.json`, `calib.pkl` | kB | needed only under option (b) of 2b | yes | prior no; errors yes |
| step-1 coefficient table | built in memory each run | 855 addressed / 894 estimated sets [F `FIX_PACKAGE.md`, memory table] | binary (2b) | yes | yes |
| final coefficient table with the set covariance | built in memory; model sets on first use | 7,543 addressed (6,342 model-computed); 10,194 estimated; 18,767 upper bound [F `ALGORITHM.md` 6b] | binary (2b) | yes | yes |
| clean-track trees_BRGBL (100 × 3 per window) | WDMac `trees/six_*_BRGBL/booster_{prompt,displaced}.json` (all six heads; 5.2 MB folder) | the clean output's trees only: about 0.2-0.3 MB each [E] | conifer JSON | retrained | yes |
| six-output network_BRGBL | WDMac `models/net*_BRGBL_seed*` | about 1,554 weights; JSON about 50 KB [E] | integer weights, exponents, encoders (JSON) | retrained | yes |
| correction network 16 × 16 | WDMac `models_sep/brgbl_sep_*_BRGBL_seed*` | about 1,888 weights [E] | the same | retrained | yes |
| output-word ranges (MVA fields: 0.1-99.9 % of training tracks; binned χ² edges) | `OUTPUT_FORMAT.md` 1d; χ² bins "to be set" [F] | bytes | manifest | yes | yes |

- **The counts behind the table.** "Every set" (18,767) is the addressed count times 2^bits on disc patterns
  [M: `fixmem.py` docstring]. It is not an enumeration of every key a track can address. 10,194 is an incidence
  estimate and a lower bound [F `ALGORITHM.md` appendix C.4].
  - A new sample (other pileup, displaced signals, H→ττ files never read) can address keys the role files never
    did.
- **Per-set content in CMSSW:**
  - K (5 × m), P (m × m, symmetric, m = 2 × surfaces) and the set's 5 × 5 covariance;
  - at most 231 numbers at 8 surfaces, about 150 at 6 [E: 5m + m(m+1)/2 + 15].
  - The 11 removal blocks (P_RR)⁻¹ and K_R (P_RR)⁻¹ are computed at load from K and P. That is cheap: at most
    11 × 18,767 inversions of matrices up to 6 × 6 [E: well under a second].
  - The board stores them instead, at 442 numbers per 6-surface set [F `ALGORITHM.md` 11]. That is a memory choice of
    the hardware, not a definition, so computing them at load changes no result.

### 2b. The coefficient table: two ways to make it complete in CMSSW

- **(a) An exported enumerated table** (my default). A new Python exporter enumerates every key the crossing rule can
  reach. The inputs to the enumeration are:
  - per |η| bin and z0 class, the surfaces crossable within the class's z0 range;
  - every non-empty subset of them with at most two outer surfaces;
  - every ladder code of the subset's barrel surfaces;
  - the four pT bins.

  It writes the training-track sets and makes every other set with the Python model at the key centre, exactly as
  `ZFull.make` does on first use. In CMSSW a missing key is then a bug and throws.
  - For: one implementation of the fit model, the Python one, so no drift. It is what the hardware must hold anyway,
    so its set count also answers `ALGORITHM.md` appendix C.4.
  - Against: the size is not known until the exporter counts. My rough enumeration gives 20,000-80,000 sets per
    quantization scenario [E: central bins about 80 patterns × ladder codes, transition bins up to about 300 × 8
    classes], so about 10-70 MB in float32 and twice that in double. With four quantization scenarios in one job, that
    is up to about 0.3-0.6 GB of resident memory against a 24-pair job estimated at 11.8 GB of a 12 GB grid request
    [F report.md 15:32].
- **(b) A C++ port of the model** for the missing sets. CMSSW loads the training-track sets (1,201 final and 522
  step-1 [F `ALGORITHM.md` 6b], about 2 MB [E]) and the model constants. It then makes any other set on first use,
  as the Python does, in a thread-safe cache of pure functions of the key.
  - For: a small payload and small memory; any sample works.
  - Against: a second implementation of `fu2.Model._estimate` (prior with the 1/R re-levelling, Highland with the
    cumulative log term, the conditional mean, the set covariance pass). That is about +2.5 agent-days, and it needs
    its own closure (sets equal to 1e-9 relative, material). It is code the board never runs.
- **Rule proposed:** take (a) if the exporter's count is at most about 25,000 sets per scenario, otherwise (b). This
  is open question 2, in case the physicist prefers to fix it now.

### 2c. Where the pieces live and how they are loaded

- **Development and local tests.** The pieces go under the work area's external data area,
  `$CMSSW_BASE/external/$SCRAM_ARCH/data/L1Trigger/Phase3SmartPixels/data/brgbl/v1/`, found by `edm::FileInPath`
  under the same relative name. This is the pilot's mechanism for its payload [F `PILOT_LOG.md`, "Choices to see"].
  - A copy script fills it from a staging folder and checks every md5.
  - The layout is `common/` (OT-only windows, geometry constants) and `<detector>/<quantization>/<angle>/` (rankers,
    narrowed windows, errors, tables, MVA models, word ranges). There is one `manifest.json`.
- **Manifest provenance:**
  - the Python repository and commit;
  - the `LINES` configuration;
  - the training, validation and test files by role;
  - the input-track type (`_OT`, Hnpar 4);
  - the detector, quantization and angle scenario;
  - the date;
  - md5 (checked by the C++, as the refit's loader does) and sha256.
- **Grid jobs.** The files are shipped flat with the job, as the heads are (`makeCrabTaggerTier.py` pattern
  [F `PLAN.md` 2.7]).
  - The CRAB input sandbox has a size limit, about 100-120 MB as I recall it [E: not checked]. Option (a) of 2b
    with four scenarios could reach it, which is one more reason for the 25,000-set rule.
- **Long-term home:** open question 5.
- **Never in the source tree.** No MB-sized file and no reference file. The existing package's `data/` already holds
  5.1 MB of files from before the 2026-11-21 ruling [M]. They are not moved by this port.

### 2d. Test references

- **Unit tests use in-code references of a few kB:** 2-3 tracks per stage, written by the Python exporter as a C++
  initializer in the test file.
- **The closure references** (the per-stage Python dump of 100 events, about 50-100 MB [E]) stay outside the
  repository, at a path given by an environment variable. The tests skip cleanly without them [F `PLAN.md`, "Rulings
  of 2026-11-21", item 3].

---

## 3. Inference

### 3a. What the release offers [M: `config/toolbox/*/tools/selected/` of the development area, CMSSW_20_1_0_pre1]

| tool | version | where L1T already uses it |
|---|---|---|
| conifer | 1.7 | `L1Trigger/TrackFindingTracklet/src/TrackQuality.cc` (the hybrid's trkMVA1, with ap_fixed types); `Phase2L1ParticleFlow` e/γ (`conifer::BDT<ap_fixed…>` via FileInPath); this package's heads producer (`conifer::BDT<float,float>`) and refit BDT |
| hls (Xilinx ap_fixed headers) | 2025.05 | many `Phase2L1ParticleFlow` emulators; already in this package's plugin BuildFile |
| hls4mlEmulatorExtras | 1.1.4 | `L1TSC4NGJetProducer`, `L1NNCaloTauEmulator`: `hls4mlEmulator::ModelLoader` loads a separately compiled emulator library shipped as its own external |
| onnxruntime | 1.26.0 | this package (`smartpixels_emu` cluster networks) |
| tensorflow, xgboost (C library) | xgboost 1.7.5 | not in L1T paths I read |

### 3b. What I recommend

- **Ranking forests and the clean trees: conifer.** They are converted along the pilot's exporter path. Its conifer
  JSON, read back, equalled the source models' margins on 18,884 tracks (Δ = 0) [F `PILOT_LOG.md`, package 6].
  - Float types (`conifer::BDT<float,float>`) for the float reference; ap_fixed types when the formats exist. This is
    the same code path the hybrid's track quality uses.
  - **One check to make at export.** XGBoost sends x < t left. The comparison of conifer 1.7 must be confirmed on the
    integer-valued inputs at exactly a split value: slot index, window counts, flags, surface index, the −1 codes.
  - If the two conventions differ, the exporter moves each threshold to the next float32 below it. That is a
    converter definition written once, not an imitation of a Python detail.
  - The logistic outputs are compared as scores, as the Python does: score ≥ 0.1, pair score ≥ 0.3.
- **Networks: a small header-only fixed-point evaluator in the package.** The Python network is plain torch with its
  own declared quantization [M: `qmodel.py`]:
  - signed b-bit inputs with per-input integer bits;
  - weights with one power-of-two exponent per input column;
  - ReLU activations unsigned at b bits, with one scale per layer;
  - exact biases and unrounded output accumulators;
  - "Evaluation in float64 is exact."

  The evaluator implements exactly that, in int64 or double, from a JSON export of integer weights, exponents and
  encoders.
  - ONNX would run the float graph without the quantizers.
  - An hls4ml emulator library needs an hls4ml project and a compiled external for every network and every
    retraining. That is heavy for models that will be retrained per scenario.
  - The OT study measured "ap_fixed = fixed-point model 0 LSB (56,735 tracks × 11 outputs)" for the same kind of
    network [F report.md 15:19]. So an ap_fixed version of this evaluator can follow without changing results.
- **The fit: plain double in C++,** with no external library. The matrices are at most 16 × 16 and the removal
  blocks at most 6 × 6.

### 3c. Float first or straight to fixed point

- **Float first.** The Python reference is float (notruncfloat arithmetic). The fixed-point formats of every internal
  quantity are not defined yet [F `ALGORITHM.md` appendix D: "They come with the HLS emulation"], so there is nothing
  to close a fixed-point port against.
- **What is fixed point already:** the inputs of the quantization scenarios, the network (its own definition) and
  the output word. These are ported as fixed point now.
- **Prepared for later:** the fit and the windows are written over one scalar type. When the HLS emulation defines
  the formats, a second instantiation with ap_fixed is added, and the Python adopts the same formats, so closure stays
  definition against definition.
- **Cost of going straight to fixed point now:** the formats would have to be invented in this port, which is the
  board design's job, and closure would be impossible.

---

## 4. Closure against the Python reference

### 4a. Ground rules

- **Pairing.** Every comparison first asserts the same set of (run, lumi, event) on both sides and the same OT track
  count per event, then pairs by event ID and OT track index [F memory `pair-events-by-id`].
- **Precondition (material).** The OT track columns and the cluster inputs CMSSW used equal the nano's for 100 % of
  tracks and clusters. Under open question 3 option 1 they are bit-identical.
- **One harness.** The in-job job writes TEST-ONLY per-stage tables (only in a study tier of a TEST job, as the
  pilot's cluster tables). The Python per-stage dump runs on the same nano.
  - No standalone strict harness: the physicist dropped the refit's in the pilot [F `PLAN.md`, "Rulings of
    2026-11-22", item 4]. With bit-identical inputs the in-job comparison is already strict.
- **Two closure points:**
  - **machinery** (package 4): canon_v5-equivalent events, 5-parameter tracks, against the existing final Python
    chain;
  - **v1** (package 10): the 4-parameter role files, against the re-derived chain, in all four quantization
    scenarios.
- **No C++ imitation of numpy or Python arithmetic** [F memory `no-quirk-mimicry-in-cmssw`]. Where the two differ in
  an arithmetic detail, the Python takes the plain definition (4b) and the affected pieces are regenerated. Ports of
  declared definitions are not imitations: the tie rules, the mirror, Mitchell's log2, the network's quantizers, the
  word's codes.
- **Reviews.** Each package's diff gets an independent review, with a pause for the physicist after every two rounds
  [F memory `pause-every-two-review-rounds`].

### 4b. Python definition fixes, before the 5-parameter reference is frozen for package 4

Found by reading. More may appear in closure; each gets the same treatment.

1. **Unstable φ sort.** `np.argsort(cl["globalPhi"][cm])` uses the default, unstable sort
   [M: `build_cand.py` 54, `partb.py` 311, `combi.py` 286]. Fix: `kind="stable"` over clusters in cluster-table
   order, which makes the declared tie rule deterministic.
2. **numpy's pairwise sums over the 8 surfaces** in the MVA inputs [M: `brgbl_inputs.py` 98-99, `.sum(1)` and
   `.sum((1, 2))`]. The same summation order was ruled out in the pilot [F `PLAN.md`, "Rulings of 2026-11-21",
   item 1]. Fix: explicit left-to-right sums.
3. **float16 storage of quantized deltas.** `semul.py` stores the quantized-minus-float positions and the 4-bit
   decoded angles as float16 [M: `scenarios/semul.py` COLS: `dlx_*`, `dly_q`, `a_q4`, `b_q4`]. Fix: exact values,
   or recompute them from the codes.
4. **The cap in the angle scenarios.** The angle scenarios used a random cap where the bending angle was not sent
   [F `ALGORITHM.md` 9]. The ruling of 2026-11-26 keeps the cap on the on-sensor bending angle in every scenario
   [F report.md 15:20, item 3]. The CMSSW emulator implements the pT-ranked cap [F `PLAN.md` 2.2]. The Python
   re-derivation must use it too.
5. **Hardware read widths.** If the hardware limits are on (open question 4), the Python fetch applies the same read
   widths, so training and production see the same clusters.
6. **Angle wrap of dph.** The wrap convention is written out explicitly on both sides. A `%` versus `fmod` sign
   difference is a definition question, not a closure fudge.

A re-run of the final line on 5 parameters with fixes 1-3 costs about 1 h of lane and 0.33 GB
[F `FIX_PACKAGE.md` final run: about 330 MB]. Its changes against today's final line are reported (minor unless a
decision column moves beyond 1 paired error).

### 4c. Per-stage tolerances, declared now

"Near-tie" means a margin below 1e-9 relative in double, or below one float32 ulp at a forest split or a score
threshold. Every near-tie is listed with its stage.

| stage | compared | criterion |
|---|---|---|
| 1 | crossing flags, window counts, overflow flags, slot lists (cluster-table indices in order), slot-0 clusters, z0 class | 100 % identical except near-ties at a window edge or distance tie (M) |
| 1 | u, v, dct, dph | \|Δ\| ≤ 1e-9 relative in double; the float32 forest inputs identical (M) |
| 2 | single-scorer and pair-ranker margins | \|Δ\| ≤ 1e-5 × max(1, \|margin\|), the pilot's criterion (M) |
| 2 | kept outer clusters | 100 % identical except near-ties (M) |
| 3 | step-1 correction, χ² (forced: the Python's clusters imposed) | \|Δ\| ≤ 1e-9 relative, or ≤ 1e-6 of the set's model σ (M) |
| 4 | fired flag, removed surface, projection, its χ² | flag 100 % except \|Δχ² − 100\| near-ties; projection as stage 3 (M) |
| 5 | inner crossing, narrowed windows, slots, counts | as stage 1 (M) |
| 6 | inner margins; top and second | as stage 2 (M) |
| 7 | 4 base fits, 27 costs (forced) | \|Δ\| ≤ 1e-9 × max(1, value) (M) |
| 7 | winner (free-running) | identical on ≥ 99.99 % of tracks; the rest near-ties only (M) |
| 7 | final parameters | ≤ 1e-6 σ for tracks with the same winner (M) |
| 8 | sidecar fields, kept-cluster indices | identical for tracks with the same winner (M) |

**End to end, in-job, per quantization scenario:**
- **≥ 99.9 % of tracks with identical kept-cluster sets (M).** The pilot's refit reached 100 % in the trunc
  scenarios [F `PILOT_LOG.md`, 100 events]. Here the forests' thresholds add near-ties.
  - In the trunc scenarios the Python recomputes global positions with float32 module frames. The physicist accepted
    that approximation in the pilot [F `PLAN.md`, "Rulings of 2026-11-21", item 4]. The remaining differences are
    reported per stage (minor).
- For those tracks, |Δ parameter| ≤ 0.01 σ for ≥ 99.9 % (M).
- **The decision columns** (b/c d0, prompt z0 core and 95 % width, prompt d0, displaced d0, prompt 1/R at
  pT ≥ 10 GeV) on the validation files (TTbar 8, H→ττ 4), paired:
  - within 1 bootstrap error (minor);
  - material beyond 2.

### 4d. Track MVAs and the word

- **Inputs.** Not fit-derived (the OT block, counts, flags): bit-identical (M). Fit-derived: |Δ| ≤ 1e-9 relative (M).
- **Encoded integer inputs:** identical for ≥ 99.9 % of tracks with identical kept clusters; the rest differ by one
  code at a boundary (M).
- **Network outputs, given identical codes:** identical, 0 LSB (M).
- **Clean trees:** |Δ| ≤ 1e-5 × max(1, |margin|) (M).
- **Start-radius reads:** |Δ ln r| ≤ 1e-6 (M). The pilot's own head reached 2.4e-7 [F `PILOT_LOG.md`].
- **Word codes:** identical for ≥ 99.9 % of tracks; the rest within 1 LSB at a code boundary (M). Pack and decode
  round trip exact (M, unit test).

### 4e. Unit tests (catch2, in-code references; a failure after one fix pass is material)

- **Stage 1:**
  - the crossing at module ends 19.94 / 20.07 cm and the disc radius 3.0 / 16.5 cm;
  - the ladder bit at the split radii;
  - the z0 class at its edges;
  - window sizes from the table;
  - the φ pre-selection across ±π;
  - keep-nearest ties (the earlier in φ order).
- **Stage 2:**
  - the "next surface" in index order, including IL4's next surface being ID1;
  - the pair ranker's 24 rows for one disc not crossed;
  - top and second ties.
- **Fit:**
  - the mirror for η < 0 (v and the z0 and tan λ rows);
  - a 2-surface set by hand;
  - removal by subtraction against an explicit fit on a consistent toy model (exact);
  - the outer check's 1-cluster branch giving the −1 χ² rule.
- **Combinations:**
  - the 27-combination order and duplicates, with ties to the earlier;
  - the price counted against step 1's outer choices.
- **MVAs:**
  - Mitchell's log2 and each encoder;
  - the fixed-point layer at saturation;
  - a 3-tree conifer model with an integer input at a split value.
- **Word:** pack and decode of every field at its range ends.
- **Manifest:** refusal on a wrong md5 and on a missing file.

### 4f. Configuration and constructor refusals

Each is material if missing: the list of 1g, plus a missing MVA model without `mvaAbsent`.

### 4g. Planted defects that must fail the closure

One passing is material:
- mirror off;
- ladder split radius shifted by 1 mm;
- z0 class off by one;
- outer check at ≥ instead of >;
- the tie rule reversed;
- price 0;
- disc v as Δr in the fit;
- the −1 rule off;
- "next surface" outward instead of index order;
- the checked cluster not removed from the projection;
- the cap off (trunc scenarios).

---

## 5. Integration

### 5a. With the stored-scenarios rollout (one job, several quantization scenarios)

- **One BR-GBL producer pair per (detector scenario, quantization scenario).**
  - notruncfloat reads `spixSmartPixelsRecHits`.
  - Each trunc scenario reads its instance of `spixSmartPixelsOutputs`, which holds every cluster in the original
    order, with "not sent" and the range flags [F `PLAN.md` 2.2].
  - The pilot's finding stands: the Python BR-GBL chain derives every quantization scenario itself from the stored
    cluster table, matching the CMSSW emulator [F report.md 15:32]. So BR-GBL needs no emulator code of its own.
- **Per-scenario payload sets** (errors, tables, narrowed windows, forests, MVAs); the OT-only windows are shared
  [F `ALGORITHM.md` 9].
  - Until the v1 sets exist, package 7 runs the notruncfloat set in every instance (TEST-ONLY). That proves the
    wiring: each instance reads its own rec hits and writes its own tables.
- **Order.** The physicist's order is the BR-GBL port, then the rollout, then the tagger scans on BR-GBL v1 tracks
  [F report.md 15:36].
  - The rollout's package 9 (merge, old-against-new identity) merges this branch too.
  - Package 13 (the 24-pair job, timing and memory) measures BR-GBL inside it.
  - Package 14 (the CMSSW_17 port) carries the BR-GBL files, file-identical.
  - The rollout's plan is not rewritten here. Its packages gain the BR-GBL deltas costed in section 7.
- **Range flags.** The Python BR-GBL chain's treatment of a flagged angle (its decoded edge value) is read from
  `semul.py` and its consumers at package 2. CMSSW implements that definition.

### 5b. With the nano

- Tables are added to existing tiers through the tags. Nothing is dropped from any tier. No new tier is proposed: a
  new tier would need the physicist's sign-off [F memory `nano-no-drop-rule`].
- **Study tier:** the full BR-GBL content (track, surface, MVA and word, links).
- **Tagger tier:** the content of open question 6. My default is track, MVA and word.
  - The tagger tier has no clusters and no L1TTP [F report.md 15:32]. BR-GBL tracks made in CMSSW need neither
    there.
- **Size [E].** A slim refit track set was 38.5 kB per event [F `PILOT_LOG.md`, package 8].
  - A BR-GBL track, MVA and word set with about 60 columns is similar: about 30-40 kB per event.
  - The per-surface table (8 × about 20 columns) adds about 60-100 kB per event.
  - That is against a study tier of about 8.7 MB per event per detector scenario [F report.md 15:32] and a tagger
    tier of 487.5 kB per event [F `PILOT_LOG.md`]. At about 150-190 prompt tracks per event [M: 193,276 tracks on 13
    files of 100 events; 18,884 on 100 events of TTbar file 5, `PILOT_LOG.md`].

### 5c. Time and memory [E]

- **Time.** A refit variant took 0.10-0.11 s per event at 4 threads [F `PILOT_LOG.md`]. BR-GBL per track costs, at
  most:
  - 56 forest instances × 50 trees;
  - four fits of at most 16 coordinates;
  - 27 subtractions.

  So about 0.05-0.15 s per event per instance [E], and the MVA producer about 0.03 (a heads table measured 0.03
  [F]).
- **Memory.** About 0.05-0.6 GB per instance, dominated by the coefficient table (option (a) or (b) of 2b).
- Package 13 measures both. If the 24-pair job with four BR-GBL instances goes above 12 GB, the rollout's own
  remedy applies: 3 threads, or a second job [F `PLAN.md`, pilot-gate table].

---

## 6. Dependencies

| item | needs the v1 freeze (E) | needs the 4-parameter re-derivation | needs disk (D) | can start now |
|---|---|---|---|---|
| Python definition fixes (4b items 1-3, 6), exporter, per-stage dump | no | no | no (0.3 GB) | yes |
| framework-free core, unit tests | no: every frozen value is configuration or payload | no | no | yes |
| producers, sidecar, configuration, coexistence check | no | no | no | yes |
| machinery closure on 5-parameter canon_v5-equivalent events | no | no | 0.5 GB (slim TEST output, removed after) | yes |
| MVA evaluators, word packer | the MVA design (6 + 5 or 6), the input list (the open "signed pull" and per-angle local inputs items [F report.md 11:58]), the word allocation and set-number width | no (closed against today's _BRGBL models, trained on the pre-fix chain: machinery only) | no | yes |
| nano tables and tags | the tagger-tier content (question 6) | no | no | yes |
| quantization-scenario wiring | no | no (TEST payloads) | 0.3 GB | after the tables |
| 4-parameter role files (13 AAAA files, Hnpar 4) | no | — | **yes: about 11 GB** [F report.md 15:36] | after D |
| re-derivation of every piece in 2a, per quantization scenario, and the MVAs | **yes** (counts, thresholds, the MVA design and inputs, angle scenarios) | — | about 2.5-4 GB [E: today's chain outputs 1,717 MB, `FIX_PACKAGE.md`] | after E and the role files |
| v1 closure | yes | yes | about 1 GB | after the re-derivation |
| rollout merge and its BR-GBL deltas | yes | yes | 0.5 GB | after the v1 closure and the rollout gate |

- **What the freeze must fix,** beyond `ALGORITHM.md` section 7:
  - the MVA design and its inputs;
  - the angle-availability scenarios to produce (question 7);
  - the word's set-number width (question 8) and the χ² bins;
  - the hardware-limit switch (question 4);
  - the re-derivation scope (question 9).
- **What the 4-parameter inputs can move, not only re-fit [E]:**
  - A 4-parameter fit is pinned at the origin. In the July digi study its r-φ extrapolation spread peaked at the outer
    layers: q68 0.041 / 0.163 / 0.491 / 0.899 cm at L1-L4 for 2-5 GeV [F memory `smartpixels-tier2-refit-plan`,
    older projector].
  - So the 99 % outer windows, the keep-nearest counts 5 / 3 / 4 / 4 and the read widths could change, while the
    inner projection from the OT track gets better.
  - The port carries all of them as configuration, so this changes no code. It may change the hardware costs in
    `ALGORITHM.md` section 11.
- **The alternative input route.** The OT study's Python port of the Kalman filter in 4-parameter mode exists
  [F report.md 15:36]. It cannot serve the closure, because CMSSW reads CMSSW's own tracks. It could serve the
  re-derivation only after its own closure against CMSSW's 4-parameter tracks. I do not recommend it.

---

## 7. Packages and estimates

- **Effort unit.** Effort is in agent-days including review rounds, in the convention of the stored-scenarios plan.
  - Calibration: that plan's pilot was costed at 17.75 agent-days (packages 1-8). Its log runs from 2026-11-21 09:45
    to the gate on 2026-11-22 [M: `PILOT_LOG.md` timestamps].
  - Elapsed time has been much shorter than the agent-day figures. Lane hours are the better guide to elapsed time.
- **Lane basis:** a first build in the development area took about 30 min in 7 jobs [F `PILOT_LOG.md`, package 2];
  a 10-event AAAA job 96-196 s per tier [F]; a 100-event file 310-412 s for both tiers at 4 threads [F]; a
  4-parameter role file about 326 s per 100 events [F report.md 15:36].

| # | package | agent-days | lane | own disk, peak | starts |
|---|---|---|---|---|---|
| 0 | independent review of this plan | 0.5 | – | – | now |
| 1 | Python: fixes 4b (1-3, 6), per-stage dump, exporter and manifest on the 5-parameter final line; re-run of the final line on the closure file | 1.5 | 0.5-1 h | 0.3 GB | now |
| 2 | framework-free core, stages 1-8; unit tests with in-code references | 4 | 0.3 h | < 0.1 GB | now |
| 3 | track producer, sidecar format and spec, configuration entry, refusals, coexistence identity check | 2.5 | 1.0 h | 0.2 GB | after 2 |
| 4 | machinery closure: canon_v5-equivalent AAAA TTbar file 5, 10 then 100 events, per stage (4c) | 1.5 | 1.0 h | 0.5 GB | after 1, 3 |
| 5 | MVA producer: both input builders, encoders, fixed-point evaluator, conifer clean trees, corrected tracks, word; closure against today's _BRGBL models | 3 | 0.7 h | 0.1 GB | evaluators now; producer after 3 |
| 6 | nano tables, tags, tier composition, configuration tests | 1.5 | 0.5 h | 0.2 GB | after 3, 5 |
| 7 | quantization-scenario instances (TEST payloads), one-job test of AAAA × 4 | 1 | 0.7 h | 0.3 GB | after 6 |
| | **machinery subtotal (no freeze, no 4-parameter inputs)** | **15.5** | **4.7-5.2 h** | **≤ 0.6 GB at a time** | |
| 8 | 4-parameter role files: 13 AAAA files (TTbar 1, 2, 3, 5, 7, 8, 9, 10; H→ττ 1-5), Hnpar 4; TTbar 4, 6 and H→ττ 7, 8 not made | 0.5 | 1.5 h | about 11 GB | after D |
| 9 | v1 re-derivation in Python (every piece of 2a, four quantization scenarios, both angles; MVAs with the trial rules), export (with option (b) of 2b: +2.5 days for the C++ model and its closure) | 3 (5.5) | 4-6 h | 2.5-4 GB | after E and 8 |
| 10 | v1 closure, all four quantization scenarios, 100 events; decision columns on the validation files | 1.5 | 1.5 h | 1 GB | after 9 |
| 11 | documents: README from `ALGORITHM.md`, sidecar spec, payload README | 0.75 | – | – | with 10 |
| | **v1 subtotal** | **5.75 (8.25)** | **7-9 h** | **about 14-16 GB** | |
| 12 | BR-GBL deltas in the rollout: merge (its package 9), the 24-pair job with BR-GBL (13), the CMSSW_17 files (14) | 1.5 | 1.5 h | 0.5 GB | after 10 and the rollout gate |
| | **total** | **about 23 (25.5)** | **about 13-16 h** | **about 15-17 GB new** | |

**Local disk** [M: `df` today; the floors from the brief; the guards' units from `fixchain.guard_disk` and
`brgbl_chain.disk_free_mb`]:

| disk | free | floor | headroom | what this plan needs there |
|---|---|---|---|---|
| internal | 12.7 GiB (brief; `df` shows 13 GiB) | 12 GiB (`df -m` guard 12,288 MiB) | about 0.7 GiB | packages 1-7: ≤ 0.6 GB at a time, each test output removed after its check (own outputs only) |
| WDMac | 5.45 GiB | 5 GB (guard 5e9 bytes = 4.66 GiB) | about 0.8 GiB | packages 8-10: about 14-16 GB |
| SD card NJM256GBSD | 2.3 MiB [M] | – | none | read only (the RegeneratedGS inputs of package 8 are there [F report.md 15:36]) |

Packages 8-10 cannot start before D. Packages 1-7 fit today's headroom only if the closure outputs are slim TEST
files: the needed tables only, about 0.2 GB per 100 events [E] against 0.87 GB for a full study tier [F].

---

## 8. Risks

1. **The 4-parameter inputs may change the algorithm's tuned counts** (6). The plan absorbs this as configuration.
   It may still reopen choices the physicist has ruled on, such as the slot counts and read widths.
2. **The coefficient table's completeness and size** (2b). It is unknown until the exporter counts. It decides the
   payload size, the job memory and the grid sandbox.
3. **The conifer and XGBoost split convention on integer inputs** (3b). It is checked at export, before any
   closure.
4. **Near-ties in the trunc scenarios** from the Python's float32 frames. They are accepted as in the pilot and
   reported per stage.
5. **The benchmark under Hnpar 4.** If the production switches, the seedless refit runs from 4-parameter tracks with
   its weak-d0 fallback. Its v3 payloads were calibrated on 5-parameter tracks [M: `customizeSmartPixels_cff.py`
   782-791; `data/refit_v3/v1`]. A benchmark that is no longer calibrated is not a fair comparison (question 1).
6. **Memory of the 24-pair job** with four BR-GBL instances (5c).
7. **The disk** (7): the v1 half is blocked until D.

---

## 9. Open questions for the physicist

1. **Which prompt OT collection does the production carry?**
   - (1) Hnpar 4 for the whole job, production-like. The seedless-refit benchmark then runs from 4-parameter tracks,
     and its calibration is redone so it stays a fair benchmark: about +1 agent-day [E].
   - (2) Keep the 5-parameter prompt collection for the canon tables and the seedless refit, and add a 4-parameter
     prompt collection for BR-GBL only: one more track-finding pass and one more track table per event.
   - (3) Hnpar 4 everywhere, with the benchmark kept uncalibrated and documented as such.
2. **How does CMSSW get a complete coefficient table?**
   - (1) An exported table of every reachable key, if it stays at or below about 25,000 sets per scenario, otherwise
     (2). This is my default.
   - (2) A C++ copy of the fit model that makes the missing sets on first use: +2.5 agent-days and a small payload.
   - (3) Always (1), whatever its size.
3. **At what precision does BR-GBL read the cluster inputs?**
   - (1) globalZ and the two direction values at the nano's stored 16 bits. This matches the pilot's ruling for the
     emulator and closes exactly. It moves z by at most about 1.5 µm at |z| = 20 cm and 4 µm on the outermost disc
     [E: 2^-17 relative], which the Python reference and its training already see. This is my default.
   - (2) Full precision, with closure through a TEST-ONLY full-precision nano.
4. **Hardware limits** (read widths 32 / 16 / 48 / 32, which drop clusters on 0.04-0.34 % of crossings [F
   `ALGORITHM.md` stage 1]):
   - (1) on in production and in the Python re-derivation, off only in the 5-parameter machinery closure. This is
     my default.
   - (2) off everywhere until the board is designed.
5. **Where do the payload files live long term?**
   - (1) The external data area of each work area, filled by a copy script, with the files shipped with grid jobs.
     This is the pilot's way and my default.
   - (2) A separate data repository in cms-data layout on the fork's account.
   - (3) The EOS group area, uploaded by you (I cannot reach EOS).
6. **What BR-GBL content goes into the tagger tier?**
   - (1) Track, MVA and word columns: about 30-40 kB per event [E]. This is my default; the study tier gets
     everything.
   - (2) (1) plus the per-surface table: about +60-100 kB per event [E].
   - (3) The full study-tier content.
7. **Which angle-availability scenarios are produced** (each has its own forests)?
   - (1) Both angles, in all four quantization scenarios: 4 BR-GBL sets for AAAA. This is my default.
   - (2) All four angle scenarios × four quantization scenarios: 16 sets.
   - (3) Both angles at notruncfloat only, first.
8. **The 192-bit word's covariance set number is 13 bits,** sized for 7,139 sets [F `OUTPUT_FORMAT.md` 1g]. The
   final table addresses 7,543 to 18,767 sets [F `ALGORITHM.md` 6b], which needs 13-15 bits.
   - (1) 15 bits, taking 2 of the 5 reserved bits.
   - (2) 14 bits, if the complete table stays at or below 16,384 sets.
   - (3) Drop the set number: the five predicted widths carry the per-track uncertainty.
9. **Scope of the 4-parameter re-derivation:**
   - (1) Re-run every procedure with all tuned constants fixed.
   - (2) Re-run the procedures and re-apply the declared selection rules: the pair threshold by its rule, the price
     and outer-check grid, the slot curve. This is my default.
   - (3) A full re-study of the tuned choices.
10. **Where do the 4-parameter role files go** (about 11 GB)?
    - (1) WDMac, after the deletion list (D).
    - (2) Internal, after the 4.1 GB of finished `sp_jobs` code copies are removed with your word.
    - (3) Five files first (TTbar 1, 2, 3, 8, 9; about 4.3 GB) to start the re-derivation.
11. **Where is the code developed?**
    - (1) A new branch `smartpixels-phase3-brgbl` from `smartpixels-phase3-quant` in the existing quant_dev area,
      merged with the rollout's package 9. No new disk; my default.
    - (2) A separate new development area: about +1 GiB internal, not available today.

---

## Sources read

- **`doc-archive/br-gbl/`:**
  - `ALGORITHM.md` (all);
  - `FIX_PACKAGE.md` ("Final run", memory, latency, resources);
  - `OUTPUT_FORMAT.md` (sections 1, 1d-1g);
  - `ANGLE_QUANT_SCENARIOS.md` (header and answer).
- **`doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md`:** "Final_seedlessRefit" and "Track MVAs_BRGBL".
- **`scratch_local/`:**
  - `br_gbl_fixes/fixchain.py` (`LINES`, tables, `build`, `final_fit_all`, `run_file`, `line`);
  - `br_gbl_fixes/fixmem.py` (docstring);
  - `br_gbl_skips/adopted_chain.py` (`Combinations`, `mask_of`, `base_of`);
  - `direct_regression_bdt/fu3.py` (`FullTable`), `drb.py`, and the sort lines of `build_cand.py`, `partb.py`,
    `combi.py`;
  - `direct_regression_bdt/scenarios/semul.py` (header);
  - `track_mva_shared_network/BRGBL_MVA_PLAN.md`, `brgbl_net.py` (header), `qmodel.py` (header), `encoders.py`
    (header), `brgbl_inputs.py` (sums), `reg_brgbl_features.py` (header), `brgbl_chain.py` (`CovTable`,
    `disk_free_mb`).
  - File sizes in `br_gbl_fixes/cache/`, `chain/..._final/`, WDMac `direct_regression_bdt/` and
    `track_mva_brgbl/`.
- **quant_dev area, branch `smartpixels-phase3-quant`:**
  - `L1Trigger/Phase3SmartPixels/doc/StoringQuantizationScenarios/PLAN.md` (sections 1-4, packages 9-14,
    amendments, rulings) and `PILOT_LOG.md`;
  - `BuildFile.xml` files;
  - `interface/SmartPixelsRefitSidecar.h`;
  - the `L1SmartPixelsTrackProducer.cc` products and modes;
  - `python/customizeSmartPixels_cff.py` (modes, suffix model, `attachStubRebuildChain`);
  - `data/README.md`;
  - `DataFormats/Phase3SmartPixels` (`SmartPixelsRecHit.h`, `SmartPixelsNanoPrecision.h`);
  - the cluster-table and heads producers (columns, model loading);
  - `DPGAnalysis/Phase2L1TNanoAOD/python/l1tPh2TrkNanotables_cff.py`;
  - the release tool definitions under `config/toolbox`;
  - the conifer and hls4ml users in `L1Trigger`.
- **`.agent-work/sp-review-2026-10/report.md`,** 2026-11-25 to 2026-11-26 15:36.
- **Memories:** `smartpixels-phase3-rebuild-state`, `smartpixels-tier2-refit-plan`, `smartpixels-infra-corrections`
  (Serena); `no-reference-files-in-cmssw`, `no-quirk-mimicry-in-cmssw`, `track-mva-input-postfix`,
  `canon-v5-hybrid-is-5-parameter`, `br-gbl-algorithm-description`, `l1-latency-and-device-framing`,
  `cmssw-addpkg-not-sparse`.
