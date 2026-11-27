# BR-GBL v1 in CMSSW: port plan

> **Revised 2026-11-26 (evening): inputs are the 5-parameter Kalman filter; the 4-parameter re-derivation of the
> first version was a coordinator error.** The physicist: "5-parameter KF tracks … that's nonsense as a suggestion".
> - **Removed:** the re-make of the role files, the re-derivation of the chain's pieces, the risks that came with
>   them, and the open questions on the OT collection, the re-derivation scope and the role files' disk.
> - **The second half is now:** the track MVAs retrained on the final configuration's own tracks, the physicist's
>   MVA rule checked, the 192-bit word re-checked, the trunc-scenario payload sets of the final configuration, the
>   final closure and the documents.

> **Rulings 2026-11-26, 21:16 CST (the physicist, through the coordinator). "Start" on the first half (packages
> 1-7).**
> - **Question 7:** option (a). The covariance set number is 15 bits, taking 2 of the 5 reserved bits.
>   `OUTPUT_FORMAT.md` carries a dated note. The exporter's count (section 2b) reopens this; see question 7.
> - **Question 8:** "I want to see the results in the form of actual ROC curves, tables are too condensed", then
>   clarified: "ROCs or other performance curves that actually communicate the whole performance, which may be
>   instead the truth vs regressed curve". Package 8 hands back the figures of section 7. The declared reading is
>   shown beside them, and the physicist picks 6 + 5 or six.
> - **Question 9:** option (a). The regenerated cluster cache replaces the current one in place. The deletion is
>   authorized only after the new cache is verified (counts, checksums, a closure spot check), and only for that
>   cache. It belongs to package 10.
> - **Questions 1-6 and 10:** the defaults stand.

> **Rulings on the plan review, 2026-11-26, about 21:50 CST** (`CMSSW_PORT_PLAN_REVIEW.md`: 6 material, 17 minor,
> 8 nit; the coordinator's rulings, with the physicist's lock-in rule).
> - **Material 1** (float32 and evaluation sites): ruled at first into 4b with a shared forest arithmetic; **withdrawn
>   by the ruling of about 22:00 below.**
> - **Material 2:** BR-GBL gets its own entry point and label scheme, not a mode of `customizeSmartPixels_cff.py`
>   (section 1g). Package 3 is re-costed.
> - **Material 3:** a coverage and fallback rule for the coefficient-set keys, identical in Python and C++, is proposed
>   with the exporter's count (section 2b). No production job may throw on an unseen key. A fallback that changes the
>   physics of any track goes to the physicist.
> - **Material 4:** cmsRun jobs run as in the pilot: one at a time, 4 threads allowed, peaks up to the pilot's 8.5 GB,
>   inside Docker. The ≤ 3 threads, < 1.4 GB limit applies to Python jobs. Before each cmsRun, check the internal disk
>   and `sysctl vm.swapusage`; if a swap step could cross the floor, stop and tell the coordinator. Docker is not
>   restarted by this work.
> - **Material 5:** WDMac has about 14 GiB free since the deletion list (D, done 2026-11-26). Every test output and
>   package output goes to WDMac; only code and build products stay on internal.
> - **Material 6:** at the package-1 hand-back, every module the final and port lines import is listed with its sha256.
>   The coordinator snapshots them into the BR-GBLv1 worktree and commits; the manifest names that commit. The same
>   is repeated at the freeze.
> - **Minor and nit:** applied in one batch to this plan and the code, with no new review round.
> - **Sequencing:**
>   - package 2 may start, with minor finding 11's definitions in its spec first (section 1d);
>   - the evaluator half of package 5 may start;
>   - package 3 waits for the entry-point redesign;
>   - packages 4 and 7 run under the cmsRun terms above;
>   - (superseded at 22:00: no plan re-review; one code review after packages 2-7.)
> - **Log:** `PORT_LOG.md` in this folder.

> **Ruling 2026-11-26, about 22:00 CST (the physicist, through the coordinator), overriding parts of the block above.**
> "Bit exactness is only going to be a valid target for C++ to hls/VHDL/hardware design, not against the python
> prototypes which are taken as strong approximators". No C++ function matches numpy's float behaviour.
> - **Closure against the Python is approximate,** at physics scale, with material and minor tolerances declared
>   before any comparison (sections 4c and 4d). The planted defects stay.
> - **Withdrawn:**
>   - the float32 items of material finding 1;
>   - the shared forest arithmetic;
>   - ranking on margins;
>   - the ulp-level retrain question;
>   - the 16-bit rounding of the cluster inputs (question 2).
>
>   The Python changes only where its definition is wrong or the design changed; exactness-only changes already
>   made are reverted (`PORT_LOG.md`).
> - **The reference** is the port line's first run (the final line with the read widths), with no re-run.
> - **The C++ is written the natural CMSSW way:** double where natural, standard containers, conifer for the forests
>   (near-tie differences against XGBoost are expected and reported). The fixed-point network evaluator stays,
>   modelling the hardware; its bit exactness is a target only against the future HLS / firmware.
> - **Still in force:** material findings 2-6 and the minor batch.
> - **Reviews:** no plan re-review round. When packages 2-7 are written and build, the coordinator launches one
>   review of all the CMSSW code with another model (CMSSW conventions, simplicity, maintainability, the remaining
>   review items).

Plan, written 2026-11-26 from reading the documents and code listed at the end; revised the same evening for the rulings
above. Package 1 is running (see `PORT_LOG.md`); nothing in CMSSW has been written, built or committed. Detector scenario
AAAA; input tracks `_OT` (the prompt hybrid tracks); output tracks `_BRGBL`. The angles are placeholders from a
stand-in network, so nothing here is a statement about the sensor.

Labels: **[M]** measured (file sizes, code read, `df`, `du`, runs logged in `PORT_LOG.md`); **[E]** estimated, with its
basis; **[F file]** taken from a document, file named. "Material" and "minor" follow the usual rule: only a material
failure goes back to the physicist; a minor deviation ships, documented.

**What "BR-GBL v1" means in this plan.** It is the proposal the physicist has not yet frozen (decision E):
- **the algorithm:** the "final" configuration of 2026-11-25 (`ALGORITHM.md` stages 1-8; `fixchain.py`
  `LINES["final"]`; the fixes in `FIX_PACKAGE.md`). The port's reference is the line `"port"`: the final line with the
  definition changes of section 4b (`ALGORITHM.md`, update of 2026-11-26);
- **the track MVAs_BRGBL:** the six outputs of the declared joint network (1,554 multiplications), the separate
  16 × 16 correction network (+1,888) and the clean-track trees_BRGBL (100 trees × depth 3 per window)
  [F `SHARED_NETWORK.md`, "Track MVAs_BRGBL"].
  - These were trained on the chain of 2026-11-24, before the fixes. They are retrained on the port line's tracks in
    package 8.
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

1. **The C++ is written and closed against v1's own Python reference,** the port line on canon_v5's 5-parameter
   tracks on all 13 role files.
   - Every count, threshold and table the freeze could still move is a configuration value or a payload entry, not a
     constant in the C++.
   - The first half (packages 0-7) is about 17.5 agent-days and 6.7 h of lane [E]; 20 with the C++ fit model of
     question 1.
2. **Modules.** A new framework-free core plus two producers in `L1Trigger/Phase3SmartPixels`:
   - `L1SmartPixelsBRGBLTrackProducer` makes the BR-GBL tracks (TTTracks, 1:1 with the OT tracks) and a per-track
     sidecar;
   - `L1SmartPixelsBRGBLTrackMVAProducer` makes the track MVAs, the corrected tracks and the 192-bit word;
   - one table producer adds the nano tables through a flavour tag;
   - BR-GBL has its own entry point and labels.
   - The seedless refit's producer, engine, payloads and tables are not touched. They stay as the benchmark on the
     same 5-parameter tracks, and a byte-identity check proves nothing changed.
3. **Payloads stay outside the source tree,** in the external data area found through the CMSSW search path. One flat
   folder with unique basenames holds them, behind a manifest with md5 (checked by the C++), sha256 and provenance.
   Only kB-sized test references go in the code.
4. **The coefficient table is the decision that remains** (question 1).
   - The exporter's count: 38,761 reachable final-table keys, against the rule's 25,000. So the rule selects
     the C++ model (option b), which makes any key on first use as the Python does: no fallback, no physics change,
     no job can throw.
   - The exported table stays as that model's closure reference.
   - The count also exceeds the 15 bits of the word's set number (32,768): question 7.
5. **Inference, the natural CMSSW way.**
   - Forests run through conifer 1.7 (`BDT<float, float>`); small differences against the Python's XGBoost are
     expected and reported.
   - Networks run through a small fixed-point evaluator that models the hardware.
   - The fit is in double. Bit exactness is a target only against the future HLS / firmware (the ruling of about
     22:00).
6. **Closure is approximate, at physics scale** (section 4). The tolerances are declared now, with material and
   minor classes:
   - cluster-choice agreement per surface ≥ 99.5 %;
   - parameter differences ≤ 0.1 % (68 %) and ≤ 1 % (99 %) of the core width;
   - resolutions and rates within paired errors;
   - MVA outputs within 1 % of their spread for 99 % of tracks.

   The reference is the port line, the final line plus the hardware read widths. It is already run, so there is no
   re-run for exactness.
7. **The second half** (packages 8-12): retrain the track MVAs on the port line's tracks, then hand back the figures
   the physicist asked for, re-check the 192-bit word, make the trunc-scenario payload sets, run the final closure
   and write the documents.
8. **Estimates [E].** About 25 agent-days (24 if the sweep agent delivers package 10; +2.5 with the C++ model), about
   14-16.5 h of lane, and about 2.5-4 GB of new disk, all on WDMac. The approximate closure saves about 2
   agent-days and 1.25 h of lane against the bit-level plan (section 7).
9. **What still waits.** The freeze (E) decides whether packages 8-11 count as v1. The physicist's go is needed on the
   second half. Open questions: ten, in section 9; 1 and 7 are the consequential ones.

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
- **Injecting BR-GBL tracks into PF, PUPPI or the GTT.** Not v1. The own label scheme of section 1g keeps that
  possible later.
- **Detector scenarios other than AAAA.** The chain's tables exist for AAAA only [F report.md 15:32]. The producer
  refuses a mask that has no payload set.
- **Firmware and HLS code.**

---

## 1. Modules

### 1a. Where the code lives

- **Branch.** A new local branch `smartpixels-phase3-brgbl`, made from `smartpixels-phase3-quant`, in the existing
  development area `~/smartpixels/cmssw/work/quant_dev/CMSSW_20_1_0_pre1/src`. All git runs inside the container.
  - The parent branch is at `d38123cd957` (the pilot's documents); the pilot's code is its parent `be2559729a8`
    [F review, nit 1, read from `.git`]. Whether the working tree is clean is checked inside the container before
    branching.
  - The parent holds the pilot's quantization emulator, which BR-GBL reads (section 5).
  - The area is entered through `/work/quant_dev_env.sh`, which refuses any other `CMSSW_BASE` [M: script read].
  - The area exists, so it costs no new disk.
- **Merge.** Into `smartpixels-phase3-tier2refit` with the rollout's package 9, so one old-against-new identity check
  covers both features (section 5). `smartpixels-phase3` is never touched. Pushing is the physicist's call.
- **Python reference.**
  - It runs from `scratch_local` (`br_gbl_fixes`, `br_gbl_skips`, `br_gbl_port`, `track_mva_shared_network`,
    `track_mvas_unattached_clusters`, `fisher_condensate`, `fit_review`, `ot_covariance_bits`), and from the
    BR-GBLv1 worktree for the ten modules `brgbl_chain.py` loads first from `ngtagger-train-brgbl/eval_refitq/br_gbl`
    [M: `sys.modules`, 2026-11-26; `PORT_LOG.md`].
  - At each hand-back the modules are listed with sha256; the coordinator snapshots and commits them (ruling 6). New
    code goes into new files or into new lines and switches of `fixchain.py`, whose defaults keep every earlier line
    unchanged.

**Packages touched:**

| package | what changes |
|---|---|
| `L1Trigger/Phase3SmartPixels` | new framework-free core (`interface/SmartPixelsBRGBL*.h`, `src/SmartPixelsBRGBL*.cc`) with `<use name="conifer"/>` (and later `hls`) in the package BuildFile; two new plugins; sidecar and MVA product dictionaries in `src/classes_def.xml` (new classes with version and checksum, the refit sidecar's precedent; the refit's entries unchanged); `python/customizeSmartPixels_brgbl_cff.py` (the entry point of 1g); cfis; catch2 tests and a configuration test in `test/`; `doc/BRGBL/` (README seeded from `ALGORITHM.md`, sidecar spec, payload README); `test/makeStreamlinedNano.py` (BR-GBL modules registered as shared, scenario-independent modules) |
| `DataFormats/Phase3SmartPixels` | `SmartPixelsFrames.h`: one inline function for the cluster's global r, φ, z (`hypot` and `atan2` on the `GlobalPoint`), called by the cluster table (which then applies its stored widths) and by BR-GBL at full precision; the global direction is there already (`toGlobalDirection`) [F review, minor 2] |
| `DPGAnalysis/Phase3SmartPixelsNanoAOD` | one new table producer (track extension, per-surface table, MVA and word table, and its own track → cluster link table, so the existing link producer is not edited [F review, minor 7]); the cluster table calls the shared position function (byte-identical, material); the BR-GBL flavour tags and `TAGGER_TIER_DROPPED` in `python/l1tPh3SmartPixelsNanoFlavours_cff.py` |
| `PhysicsTools/NanoAOD` | one `autoNANO.py` entry for the tag [F review, minor 8] |
| `DPGAnalysis/Phase2L1TNanoAOD` | none: the BR-GBL TTTrack table uses the existing `L1TTTrackFlatTableProducer` |
| `L1Trigger/TrackFindingTracklet` | none: the input posture is configuration (`attachStubRebuildChain(..., promptHnpar=5)`, the repository default) [M: `customizeSmartPixels_cff.py` 770-887] |

### 1b. Module graph

```
OT prompt TTTracks (canon_v5 posture: 5-parameter KF) -+---------------------------------------------+
                                                       |                                             |
rec hits:  spixSmartPixelsRecHits (notruncfloat)       |                                             |
           spixSmartPixelsOutputs:{truncfloat,         v                                             v
             trunc4744, trunc4444}  ---------> L1SmartPixelsBRGBLTrackProducer<det><Q>       L1SmartPixelsTrackProducer
                                                 -> TTTrackCollection _BRGBL (1:1 with OT)       (seedless refit: unchanged,
                                                 -> vector<TTTrackRef> (the OT track)             the benchmark, same inputs)
                                                 -> BRGBLSidecar (per track, per surface)
                                                       |
                                                       v
                                               L1SmartPixelsBRGBLTrackMVAProducer<det><Q>
                                                 -> BRGBLTrackMVA (clean, 5 widths, start radius, 5 corrections,
                                                    the 192-bit word as three uint64)
                                                 -> TTTrackCollection _BRGBL corrected (fit + corrections)
                                                       |
                                                       v
                                               L1SmartPixelsBRGBLTableProducer<det><Q>: track, per-surface,
                                               MVA/word tables, track -> cluster links
```

### 1c. Inputs

- **OT tracks.** The prompt tracklet TTTracks, `l1tTTTracksFromTrackletEmulation:Level1TTTracks`, from the canon_v5
  posture: `trackInputMode='rebuildTracksFromStubs'`, `promptHnpar=5`, `extendedTracks=True`
  [M: `customizeSmartPixels_cff.py` 770-887; F the physicist's correction].
  - **Loud guard:** the producer throws on the first track whose `nFitPars()` is not the configured
    `expectedOTFitParameters` (default 5).
  - **The OT inputs are the TTTrack accessors** (natural precision; the Python reads them as float from the nano,
    which the approximate closure absorbs). The fields are the 22 inputs of `drb.OT_FEAT` [F `ALGORITHM.md` 1a]:
    - the five parameters;
    - the five covariance diagonals from `helixCovMat`, reordered from (rInv, phi, tanL, z0, d0) to the Python's
      (d0, z0, 1/R, φ0, tan λ) where needed;
    - three χ², the number of stubs, trkMVA1, and seven hit-pattern bits.
  - **pT is `momentum().perp()` (float)** wherever the Python reads the nano's `pt` or `ids[:, 3]`: windows, narrowed
    windows, prior, set pT bins, the OT MVA input `inv_pt`.
    - 0.0114257 / |1/R| is used only where the Python uses it: the fitted track's pT in the MVA inputs and the
      model-computed sets.
  - η = asinh(tan λ); the sign of η is `η < 0 ? −1 : +1`.
- **SmartPixels clusters.** `SmartPixelsRecHitCollection`: `spixSmartPixelsRecHits` for notruncfloat, and the
  emulator's instance for each trunc scenario [F stored-scenarios `PLAN.md` 2.1-2.2].
  - The global position comes from the shared function of 1a; the direction from `toGlobalDirection`.
  - **Full precision** (question 2, settled by the ruling of about 22:00): no rounding to the nano's stored widths.
  - A cluster flagged "not sent" by the cap is skipped, but the cluster-table index still advances, as the refit does
    [F `PLAN.md` 2.5].
  - Surfaces are IL1-IL4 and ID1-ID4 (`SmartPixelsSurface.h` codes 1-4 and 11-14). An explicit disc-side rule (the
    side of sign(tan λ)) replaces the Python's implicit one: there, `r_at_z` is NaN for the other side, so those
    clusters fail the window. The two are equivalent, which a unit test checks.
- **EventSetup:** `ESGetToken`s for the tracker geometry and `TrackerTopologyRcd` (for `clusterTableOrder`).
- **No truth product is consumed.** A configuration test asserts that the producers have no truth `InputTag`.

### 1d. The framework-free core

The core mirrors `SmartPixelsRefitV3`: a framework-free engine with a `Config` and a manifest loader that checks md5
with `cms::Digest`; sha256 is provenance only [M: `src/SmartPixelsRefitV3.cc` 458-471; F review, minor 9]. Package 2 is
built and reviewed in two parts: stages 1-2, then stages 3-8.

| unit | content (stages of `ALGORITHM.md`) |
|---|---|
| `BRGBLConfig` | every constant of `ALGORITHM.md` section 7 as a value with the v1 default: score and pair thresholds 0.1 and 0.3 (≥, on the forests' probabilities), price 50, outer-check threshold 100 (strictly >), keep-nearest 5 / 3 / 4 / 4, inner slots 8 / 4 / 8 / 4, read widths 32 / 16 / 48 / 32 (on, question 3), missing-input codes −1e9 / −1 / −1, dct clip ±50, φ pre-selection W_u / max(r_ref − 1, 1) + 0.02, angle scenario. Geometry constants come from the payload, so a change at the freeze never needs a rebuild. A TEST-ONLY `plantedDefect` key, refused unless a TEST flag is set (section 4g) |
| `BRGBLPayloads` | the manifest loader: md5 of every file (`cms::Digest`), refusal on a mismatch or a missing file, the provenance block kept for the job report; the file resolution of the heads producer (a plain path first, then FileInPath) [F review, minor 10] |
| `BRGBLClusterStore` | per event and per rec-hit collection: per surface (and disc side), clusters sorted by global φ (`std::stable_sort`, as the reference); the φ pre-selection by binary search with the ±2π wrap [M: `fixchain.fetch_file`] |
| `BRGBLGeometry` | helix z at r and r at z (`fisher_condensate/common.py`); the crossing rule at both ladder median radii; u, v (v as Δr on discs for windows and rankings, Δz in the fits); dct, dph; the wrap into [−π, π); the ladder bit; the z0 class |
| `BRGBLWindows` | the OT-only window (99 % outer, 98 % inner); **the read width: the first N window clusters in φ order from the window's lower φ edge, outer surfaces only;** keep-nearest by the 68 %-width distance, ties to the earlier in φ order; uncapped window count; overflow flags. The narrowed window (n = 1, 2 × 13 \|η\| × 3 pT), **looked up with the OT track's pT and \|η\|, while the crossing uses the projection track**, with the window-normalized distance |
| `BRGBLRanking` | the 32-input single scorers (IL3, IL4), whose "next surface" runs over all eight surfaces in index order IL1 … ID4; the disc pair ranker's candidates in the order (track, member a, member b), member codes −2 (not crossed) < −1 (none) < the candidate index; **the chord with Δr clamped to ±0.05 cm by `sign(dr + 1e-12)`, then divided** (not a stored reciprocal, which is the hardware form); the 39-input inner rankers, whose "next surface" runs over the inner surfaces only, IL1 → IL2 → ID1 → ID2; the forests (section 3b); top and second by score, ties to the nearer slot; the best pair by score, ties to the earlier candidate [F review, minor 11] |
| `BRGBLFit` | the set address (\|η\| bin = floor(\|η\| / 0.1) by division, capped at 25; pT bin; pattern; ladder code; z0 class on disc patterns); the mirror for η < 0; the step-1 fit; the outer check by subtraction, including the −1 rule; the 4 base fits; the 27 combinations in the Python's order (outer 00, 02, 20 × inner p00 … p22 [M: `adopted_chain.Combinations`]); cost = χ² + 50 × skips, the first minimum winning; the winner's parameters by subtraction; φ0 = OT φ0 + correction, not wrapped. Arithmetic is in double, behind one scalar type, so a fixed-point instantiation can be added later. The table source is question 1 |
| `BRGBLOutputs` | the per-track and per-surface records of `ALGORITHM.md` 1c, which are the sidecar content. **The post-fit residuals are the linearized ones**, U, V + D·d, with fu2's finite-difference Jacobian (`STEP = [1e-4, 1e-4, 1e-7, 1e-5, 1e-5]`, `pred_dz` on discs, the OT helix at the cluster's own r and z); the kept pattern's own set is looked up separately from the base fit's set, with diag(P⁻¹) computed at load [F review, minor 5] |
| `BRGBLTrackMVA` | the 81-input builder [F `BRGBL_MVA_PLAN.md` section 2]; the correction network's block `reg_data.brgbl_block` (per surface: the used bit, the post residuals, the offset from the ladder median radius or the nominal disc \|z\|, the top and second scores including the outer seconds, the ladder bits); the encoders (lin / log / log1p / slog1p / log1m with Mitchell's log2 by frexp; centre, 2^k scale, saturation); the fixed-point MLP, which models the hardware, with half-to-even rounding and the bias at the accumulator's finest step [F review, minor 14]; the conifer clean trees; the window pick at \|fit d0\| ≤ 0.02 cm; the start-radius curve read at 0.01 cm, 0.1 cm and the first crossing |
| `BRGBLWord` | the 192-bit pack and decode, with the field widths, ranges and LSBs of `OUTPUT_FORMAT.md` section 1 taken from the payload (the set number at the width question 7 settles) |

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
    - the OT track's stub references, so the stub-based truth association equals the OT track's;
    - the OT χ² fields unchanged;
    - the B field the OT track carries;
    - the track-word bits by `setTrackWordBits()`, as the refit does;
    - as helix covariance, **the kept pattern's own set's** bin-averaged model covariance, mirrored and reordered to
      (rInv, phi, tanL, z0, d0) [F review, minor 6].
  - **`BRGBLSidecar`**: `trackInfo` (one per track) and `surfaceInfo` (8 per track, IL1 … ID4).
    - **Track fields:**
      - status bits (fit performed, outer check fired, any window over its slots, any read width exceeded, a
        coefficient-set fallback used);
      - outer clusters kept by step 1 and in the projection;
      - step-1 χ² and the projection's χ²;
      - final χ² and the number of coordinates;
      - the attached and crossed patterns;
      - the ladder code and the z0 class;
      - the kept pattern's own set (its address and its number in the reachable list);
      - the kept combination (0-26) and the skips by choice;
      - the step-1 correction (5);
      - the set's covariance diagonal (5).
    - **Surface fields:**
      - crossed;
      - the window count (uncapped);
      - slots exceeded and read width exceeded;
      - the kept cluster's cluster-table index (`int32_t`, −1 for none);
      - the choice (none, top, second);
      - left empty by the price rule;
      - the top and second scores (the outer seconds included; a pair-chosen disc member carries 1.0);
      - u, v, r, z against the OT helix;
      - dct, dph and the linearized post-fit residuals u and v.
    - Sentinels −999 for floats, 0 for integers except the cluster index. The classes sit in
      `L1Trigger/Phase3SmartPixels/src/classes_def.xml`, following the refit sidecar's precedent rather than a
      `DataFormats` package; the spec (`doc/BRGBL/SidecarSpec.md`) says so.
- **`L1SmartPixelsBRGBLTrackMVAProducer`** (global).
  - **Reads:** the BR-GBL tracks, the sidecar and the OT tracks.
  - **Produces:**
    - `smartpixels::BRGBLTrackMVA` per track: the window bit, the clean logit, five log σ̂, three start-radius
      logits, five corrections, validity bits, and the 192-bit word as three `uint64_t` members;
    - a second `TTTrackCollection` (instance `Level1TTTracksCorrected`): the fit plus the corrections, or the fit
      itself when the physicist rules out the correction network. The corrections are network outputs in the units
      `UNIT_J = (1e4, 1e4, 1e5, 1e6, 1e6)` and the order (d0, z0, tan λ, 1/R, φ) [M: `brgbl_inputs.py:29`].
  - **Models.** A missing model is refused in the constructor unless the configuration lists the track set as
    MVA-absent, following the pilot's `headsAbsent` rule [F `PLAN.md` 2.7].
  - **Naming.** Every model file, product instance and table name carries `BRGBL` [F memory `track-mva-input-postfix`].
- **`L1SmartPixelsBRGBLTableProducer`** writes the tables of 1f, including its own link table.

### 1f. Nano tables

- **Flavour tags.**
  - `@SPBRGBL` (registered in `autoNANO.py`) adds the notruncfloat BR-GBL set.
  - The quantization tags (`@SPQuantTrackSetsSlim`, `@SPQuantTrackSetsFull`) add each trunc scenario's BR-GBL set
    when BR-GBL is configured.
- **Tables per set** (`<Q>` is empty, `Truncfloat`, `Trunc4744` or `Trunc4444`; every label ends in `Table`):
  - `L1TSmartPixelsBRGBLTrack<Q>`: the TTTrack columns, plus the sidecar's track fields, plus `l1TrackIdx`;
  - `L1TSmartPixelsBRGBLSurface<Q>`: 8 entries per track along axis 1, with the sidecar's surface fields;
  - `L1TSmartPixelsBRGBLTrackMVA<Q>`: an extension of the track table with the MVA outputs, the corrected parameters
    and the word's field codes as integer columns, like L1TTrack's `hw*`;
  - `L1TSmartPixelsBRGBLTrack<Q>Cluster`: track → kept-cluster links.
- **Tiers.** Every BR-GBL table is produced in both tiers. The tagger tier keeps question 5's content by extending
  `TAGGER_TIER_DROPPED`, which is the existing pseudo-nano tier's own mechanism; no other tier loses a table
  [F review, minor 8].
- **Shared schema.** Columns that mean the same as in the refit's slim track sets keep the same names, so the tagger
  can switch track sets by name.
- **Truth.** No truth column in any BR-GBL table. The TRUTH-ONLY joins (the clean label, own clusters) are made
  offline through the cluster-table indices, as for the slim sets [F memory `truth-leak-guard`].

### 1g. Configuration entry point (ruling on material finding 2)

- **A dedicated entry point,** `addSmartPixelsBRGBL(process, detectorScenarios=["AAAA"], quantScenarios=…,
  angleScenario=…, payloadManifest=…, hardwareLimits=True, mvas="six+five", mvaAbsent=(),
  expectedOTFitParameters=5)`, in `python/customizeSmartPixels_brgbl_cff.py`. `smartPixelsNanoParams(…, brgbl={…})`
  calls it.
- **Its own labels:** `l1tSmartPixelsBRGBLTrackProducer<det><Q>`, `l1tSmartPixelsBRGBLTrackMVAProducer<det><Q>`,
  `l1tSmartPixelsBRGBLTable<det><Q>…Table`, with the existing `quantScenarioSuffix` for `<Q>`.
- **Its own derivation of the quantization instances:** the rec-hit tag and the payload set only.
- **No entry in `ALL_MODES`.** The refit producer's mode vocabulary, its variant builder and its derivation keys stay
  as they are [F review, material 2].
- **Registered** in the configuration tests and in `makeStreamlinedNano` as shared, scenario-independent modules
  (they read the OT tracks and the rec hits, not a refit producer).
- **Refusals in Python**, each material if missing:
  - a detector scenario without a payload set;
  - an unknown quantization or angle scenario;
  - a prompt chain whose Hnpar differs from `expectedOTFitParameters`;
  - a label not ending in `Table`;
  - a tier losing a table outside `TAGGER_TIER_DROPPED`.
- **Refusals in C++:** a payload md5 mismatch or a missing file, the OT fit-parameter count, a conifer JSON whose
  `splitting_convention` is not "<", a non-finite forest input.

### 1h. Coexistence with the seedless refit (the benchmark)

The physicist's instruction: "Do not destroy the KF-variant, keep it as a benchmark."
- No line of `L1SmartPixelsTrackProducer.cc`, `SmartPixelsRefitV3`, the refit_v3 payloads or the refit tables
  changes. The refit's mode vocabulary is not extended.
- The BR-GBL producers read the same 5-parameter OT tracks and the same rec hits as the refit, and write under their
  own labels.
- **Check (material):** with and without `@SPBRGBL`, every pre-existing column of every table is identical, paired by
  (run, lumi, event). This is the pilot's `compare_nano.py` check [F `PILOT_LOG.md`, package 2]. It also covers the
  cluster table's call of the shared position function.

---

## 2. Trained and derived pieces

### 2a. Inventory

| piece | Python source today | size [M unless marked] | CMSSW form | notruncfloat, v1 | trunc scenarios |
|---|---|---|---|---|---|
| OT-only window, outer 99 % | `br_gbl_fixes/cache/windows_new.json` | 212,525 B | JSON (a, b, f tables) | as is | the same file [F `ALGORITHM.md` 9] |
| OT-only window, inner 98 % | WDMac `window_occupancy/windows.json` | 211,773 B | JSON | as is | the same file |
| narrowed-window table | WDMac `eval/partb_windows_rkmx_out_d3_n50c_g.json` | 35,524 B | JSON | as is | per scenario (package 10) |
| IL3, IL4 single scorers (50 × 3) | `cache/wide99new_{IL3,IL4}.ubj` | 58,752 / 57,459 B; conifer JSON 27-29 KB | conifer JSON | as is | per scenario |
| disc pair ranker 4 × 4 (50 × 3, 46 inputs) and its threshold 0.3 | `cache/pairdisc_4x4_new.{ubj,json}` | 58,685 B; JSON 28 KB | conifer JSON; threshold in the constants | as is | per scenario (threshold by the same rule) |
| inner rankers IL1, IL2, ID1, ID2 (50 × 3, 39 inputs) | WDMac `models/step2_rkmx_out_d3_n50c_g_slots8-4-8-4_*.ubj` | about 58 KB each; JSON 27-29 KB | conifer JSON | as is | per scenario |
| measurement errors σ_noise, ladder median radii | the port line's `model_constants.npz` | 2,368 B | JSON | regenerated by the port line | per scenario |
| z0 class edges and model-set z0; disc mean \|z\| | `fixchain.build` info [F `ALGORITHM.md` 6b] | bytes | constants JSON | regenerated by the port line | the same |
| prior, material, scattering scale 1.072, 1/R re-levelling | `fu2.fit_prior`, `material.json`, `calib.pkl` | kB | needed only under option (b) of 2b | as built by the port line | prior the same; errors per scenario |
| step-1 coefficient table | built in memory each run; the port line saves it (`tables.pkl`) | 1,488 reachable keys, 520 from training tracks [M] | binary (2b) | exported (package 1) | per scenario |
| final coefficient table with the set covariance | the same | 38,761 reachable keys, 1,201 from training tracks [M]; 21.3 MB in double as ROOT | binary (2b) | exported (package 1) | per scenario |
| clean-track trees_BRGBL (100 × 3 per window) | WDMac `trees/six_*_BRGBL/booster_{prompt,displaced}.json` (all six heads; 5.2 MB folder) | the clean output's trees only: about 0.2-0.3 MB each [E] | conifer JSON | retrained on the port line's tracks (package 8) | per scenario (package 10) |
| six-output network_BRGBL | WDMac `models/net*_BRGBL_seed*` | about 1,554 weights; JSON about 50 KB [E] | integer weights, exponents, encoders (JSON) | retrained (package 8) | per scenario |
| correction network 16 × 16 | WDMac `models_sep/brgbl_sep_*_BRGBL_seed*` | about 1,888 weights [E] | the same | retrained, kept only by the physicist's pick (package 8) | per scenario |
| output-word ranges (MVA fields: 0.1-99.9 % of training tracks; binned χ² edges) | `OUTPUT_FORMAT.md` 1d; χ² bins "to be set" [F] | bytes | manifest | re-set with the retrained MVAs (package 9) | per scenario |

- **"As is"** means the final configuration's piece. The port line rebuilds the tables, errors and prior from the
  training files' stored slots. These move in the last digits because the read widths and the float64 store change
  those slots slightly. The forests are not retrained (ruling on material finding 1).
- **Trunc-scenario sets.** The phase-1 sweep's sets were made on the chain before the fixes and were deleted on
  2026-11-26 with the physicist's word. Package 10 builds them fresh by `ALGORITHM.md` section 9's rule: the same
  code, the constants fixed, the OT-only window shared.
- **Per-set content:**
  - K (5 × m), P (m × m, upper triangle, m = 2 × surfaces) and the set's 5 × 5 covariance, in the η > 0 frame; at most
    6 surfaces were found reachable [M].
  - The removal blocks are computed at load from K and P. The board stores them; that is a memory choice of the
    hardware, not a definition.

### 2b. The coefficient table: count, coverage and fallback (ruling on material finding 3)

**The count [M, package 1 on the reference line, `PORT_LOG.md`]:**
- **Reachable final-table keys: 38,761.**
  - By pattern size: 2,261 / 8,924 / 14,032 / 10,120 / 3,056 / 368 sets of 1-6 surfaces.
  - 32,529 of them carry a z0 class.
  - 1,201 come from training tracks.
- **Step-1 keys: 1,488** (520 from training tracks).
- **The enumeration:** the reachable keys are those of the grid of OT tracks (|η| step 0.0025, z0 step 0.25 cm in
  ±20 cm, 14 pT values, both charges), crossing by the line's rule with a defined window. The inner crossing also
  uses the helix moved by z0 ± 0.3 cm and |η| ± 0.02, for the projection track.
- **Addressed on the 13 role files:** 11,963 final-table keys (10,370 by the base fits; the rest are the kept
  patterns' own sets [F review, minor 6]), and 939 step-1 keys, all inside.
- **5 addressed keys lie outside the enumeration** [M]. Each has an inner surface the projection crossed far
  from the OT track's crossing, for example ID1 alone at |η| < 0.1 with z0 class 7. Projections that far from the OT
  track come from step-1 corrections that no fixed margin bounds.
- The combinatorial bound is 539,968 sets [F review, material 3].

**Proposal (question 1):**
- **(1) The C++ model** (option b; the rule's choice, since 38,761 > 25,000). My recommendation.
  - The C++ loads the training-track sets and the model constants, about 2 MB [E]. It makes any other key on first
    use, at the key centre, exactly as `fixchain.ZFull.make` and `brgbl_chain.CovTable.make` do.
  - Coverage is complete by construction: nothing is missing, no fallback exists, no physics changes and no job can
    throw.
  - The 38,761-set export stays outside CMSSW as the closure reference. Every made set must agree to 1e-6 relative
    in K and P, which is far below any physics effect; a larger difference is material, because both sides compute the
    same closed-form model in double.
  - Cost: +2.5 agent-days (package 2).
- **(2) An exported table with a declared fallback,** identical in Python (a new line switch) and C++:
  - coverage rule: the enumeration contains every key addressed or made on the 13 role files. With today's margins
    5 keys miss, so the margins must grow, and the table with them;
  - fallback:
    - a missing step-1 set: step 1 is "no fit" (n = 0, χ² −1, the OT track as the projection);
    - a missing base-fit set: the combinations built on that base are unavailable (infinite cost);
    - no base fit available: the BR-GBL track is the OT track;
    - a missing kept-pattern set: its covariance and MVA inputs come from the base fit's set;
    - each case sets a status bit, and a per-job counter of misses goes into the job report, material if above 0
      on the role files.
  - **This fallback changes the physics** of every track that meets it, against the Python reference's make-on-first-
    use. On new samples (other pileup, displaced signals) it would apply to tracks the reference fits normally. So
    under the coordinator's ruling it goes to the physicist.
- **Both options:** no production job throws on an unseen key.
- **The hardware** must hold every reachable key too, about twice the 18,767-set bound the memory estimates used
  (`ALGORITHM.md` 11). That is for the board's appendix C.4, not for this port.
- **Correction (2026-11-27):** 18,767 is not a bound and not "every set". It is 3,023 barrel-only sets plus
  8 × 1,968 disc sets, counted on a sample. The reachable count is 38,761 and the combinatorial ceiling 539,968
  (`doc-archive/br-gbl/COEFFICIENT_TABLES.md`). The physicist is considering a complete, dense board table to replace
  today's table; that plan waits for their go.

### 2c. Where the pieces live and how they are loaded

- **Development and local tests.** The files go into the work area's external data area,
  `$CMSSW_BASE/external/$SCRAM_ARCH/data/L1Trigger/Phase3SmartPixels/data/brgbl_v1/`, found by `edm::FileInPath` and
  by the heads' plain-path-first resolution. This is the pilot's mechanism for its payload [F `PILOT_LOG.md`,
  "Choices to see"].
  - A copy script fills the area from the exporter's folder (WDMac) and checks every md5.
  - **The layout is one flat folder with unique basenames:** `common_*.json` and `AAAA_notruncfloat_both-angles_*`.
    So the grid's flat shipping causes no collision [F review, minor 10].
- **The manifest records:**
  - the Python modules with sha256 and the coordinator's snapshot commit (ruling 6);
  - the `LINES` configuration;
  - the training, validation and test files by role;
  - the input-track type (`_OT`, the 5-parameter prompt hybrid);
  - the detector, quantization and angle scenario;
  - the date;
  - md5 (checked by the C++) and sha256 (provenance).
- **Grid jobs.** The files are shipped flat with the job, as the heads are (the `makeCrabTaggerTier.py` pattern). The
  sandbox limit is checked on bytes. Option (b) keeps a scenario at about 2 MB; option (a) at 21 MB or more per
  scenario. The grid home is decided under question 4 before package 13.
- **Never in the source tree:** no MB-sized file and no reference file.

### 2d. Test references

- Unit tests use in-code references of a few kB: 2-3 tracks per stage, written by the Python exporter as a C++
  initializer in the test file.
- The closure references stay outside the repository, at a path given by an environment variable; the tests skip
  cleanly without them [F `PLAN.md`, "Rulings of 2026-11-21", item 3]. They are the per-stage dump of TTbar 5
  (22.7 MB [M]) and the full coefficient export (21 MB [M]), both on WDMac.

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

- The pixi environment has conifer 1.9 and XGBoost 3.3.0, while the release has conifer 1.7 and XGBoost 1.7.5. The
  release's XGBoost cannot evaluate the 3.3 models, so the conversion is the project's own writer (`forest.py`), not
  conifer 1.9's converter [F review, minor 1].
- conifer 1.7 reads `splitting_convention` from the JSON, defaulting to "<=" (`conifer.h` 126-127, read inside the
  container [M]). The JSON carries "<", so no threshold is moved. conifer has no missing-value branch: a NaN goes
  right, so the inputs must be finite.

### 3b. What I recommend

- **Forests: conifer, the natural CMSSW way.**
  - `conifer::BDT<float, float>` on the conifer JSON, loaded once per module.
  - Decisions by probability as in the Python: top and second by score, ties to the nearer slot; kept at ≥ 0.1, and
    for the best pair at ≥ 0.3.
  - Small differences against the Python's XGBoost evaluation are expected and reported, not chased. Measured on TTbar
    5's 340,000 forest rows: the largest margin difference 1.9e-6, no decision flip at a threshold [M,
    `PORT_LOG.md`].
  - The JSON comes from the project's own writer (`br_gbl_port/forest.py`) with `splitting_convention "<"`. On rows at
    every split value "<" matches XGBoost, while "<=" differs on nearly every row [M].
- **Networks: a small header-only fixed-point evaluator in the package.** It models the hardware.
  - It follows the Python's declared quantization [M: `qmodel.py`]: signed b-bit inputs with per-input integer bits;
    weights with one power-of-two exponent per input column; ReLU activations, unsigned at b bits, with one scale per
    layer; rounding half to even; the bias at the accumulator's finest step; unrounded output accumulators.
  - **Its bit exactness is a target only against the future HLS / firmware, not against the Python.** Against the
    Python's fixed-point network the approximate tolerances of 4d apply.
  - ONNX would run the float graph without the quantizers, and an hls4ml emulator library needs a compiled external per
    network and per retraining.
- **The fit: plain double in C++,** with standard containers and no external library. The matrices are at most
  12 × 12 at the reachable patterns [M], and the removal blocks at most 6 × 6.

### 3c. Float first or straight to fixed point

- **Float first.** The fixed-point formats of every internal quantity are not defined yet [F `ALGORITHM.md`
  appendix D: "They come with the HLS emulation"].
- **Already fixed point:** the inputs of the quantization scenarios, the network (by its own definition) and the
  output word.
- **Prepared for later.** The fit and the windows are written over one scalar type. When the HLS emulation defines
  the formats, an ap_fixed instantiation is added, and that is where bit exactness becomes the target (the C++ against
  the HLS / firmware).

---

## 4. Closure against the Python reference

**The rule** (the physicist, 2026-11-26 evening): "Bit exactness is only going to be a valid target for C++ to
hls/VHDL/hardware design, not against the python prototypes which are taken as strong approximators".
- The C++ is written the natural CMSSW way: double where natural, standard containers, conifer for the forests,
  nothing shaped after the Python.
- It reproduces no numpy or Python float behaviour anywhere.
- The closure is approximate, at physics scale, with every tolerance declared here before any comparison.

### 4a. Ground rules

- **Pairing.** Every comparison first asserts the same set of (run, lumi, event) on both sides and the same OT track
  count per event, then pairs by event ID and OT track index [F memory `pair-events-by-id`].
- **The reference.** The port line (`fixchain.py` `LINES["port"]`): the final line with the hardware read widths, run
  on the 13 role files [M, `PORT_LOG.md`]. Its per-stage dump of TTbar 5 is the stage-by-stage reference.
- **The closure job** re-runs the canon_v5 chain from the RegeneratedGS input on the SD card (read only), AAAA TTbar
  file 5: 10 events for the iterations, 100 events once, its output on WDMac and removed after the comparison.
- **cmsRun terms:** one job at a time, 4 threads, peaks up to 8.5 GB, inside Docker. `df` and `sysctl vm.swapusage`
  are checked before each job.
- **Two closure points:**
  - **chain closure** (package 4): notruncfloat against the port line, the MVAs against today's _BRGBL models as a
    machinery check;
  - **final closure** (package 11): the retrained MVAs and all four quantization scenarios.
- **Where the two disagree:** a disagreement beyond a tolerance is first traced through the per-stage dump to its
  stage. If the Python's definition is wrong, the Python is fixed and the affected pieces regenerated; otherwise the
  C++ is fixed. Neither side is bent to match the other's arithmetic.
- **Reviews.** The CMSSW code gets one review with another model after packages 2-7 (the coordinator's plan), and a
  pause for the physicist after every two review rounds.

### 4b. Changes to the Python reference

The Python changes only where its definition is wrong or the design changed.

| # | change | why | status |
|---|---|---|---|
| 1 | the hardware read widths: the first N window clusters in φ order from the window's lower φ edge, on IL3, IL4, ID3 and ID4 | a design change (question 3, on) | in the port line |
| 2 | the φ sort of the cluster store is stable | it only affects clusters of exactly equal φ; kept because the reference run has it (removing it would need a re-run for exactness alone) | in the port line |
| 3 | the cap in every angle scenario is the on-sensor bending-angle cap | the physicist's ruling of 2026-11-26 (the cache already stores the pT-ranked cap, `sent_pt`) | package 10 |
| — | the cluster-table index carried through every stage; the per-stage keep hook; the saved tables; the list of sets made on first use | instrumentation for the closure and the coverage; no number changes | in the port line |

**Withdrawn** by the rule:
- the float64 store;
- the float64 27 χ², pair-ranker and next-surface differences, and start-radius fraction;
- the shared forest arithmetic;
- ranking on margins;
- the left-to-right MVA sums;
- the exact float16 replacement in `semul.py`;
- the 16-bit rounding of the cluster inputs (question 2).

The code of the first three items in that list was written and reverted (`PORT_LOG.md`).

### 4c. Tolerances, declared now

Two classes:
- **Material** (M): goes to the physicist.
- **Minor** (m): ships, documented.

The comparisons run on the TTbar 5 closure events (100 events, about 19,000 tracks), and for the resolution columns
on the validation files.

| quantity | target | minor | material |
|---|---|---|---|
| **cluster choice per surface** (the kept cluster, compared by cluster-table index, over (track, surface) pairs with a kept cluster on either side) | ≥ 99.5 % agree on every surface | 99.0-99.5 % | below 99.0 % on any surface |
| **stage-level agreement** (stage 1 slot lists and window counts, stage 2 outer choices, stage 4 check firing, stage 5 slots, stage 6 top choices, stage 7 winner) | ≥ 99.5 % of tracks each | 99.0-99.5 % | below 99.0 % at any stage |
| **parameters, tracks with the same kept clusters:** \|C++ − Python\| as a fraction of the class's core width (prompt, b/c daughters, displaced), per parameter | 68 % quantile ≤ 0.1 %, 99 % quantile ≤ 1 % | up to 1 % and 5 % | beyond 1 % (68 % quantile) or 5 % (99 % quantile) |
| **the decision columns** (b/c d0, prompt z0 core and 95 % width, prompt d0, displaced d0, prompt 1/R at pT ≥ 10 GeV) and the rates (own cluster kept per surface, fit performed, check fired, skips by choice, IL3 left out at the barrel end), CMSSW against Python on the same events, paired | within 1 paired error | 1-2 paired errors | beyond 2 paired errors |
| **tracks:** efficiency, fakes and duplicates | identical by construction (1:1 with the OT tracks); asserted | – | any difference |
| **the TTTrack:** helix covariance (reorder, mirror) against the sidecar's set, track-word bits from `setTrackWordBits()`, stub references, B field | consistent on every track | – | any inconsistency |

- **Where the tolerances are judged** (the coordinator's ruling of 2026-11-27, MINOR): on the core-level closure, where
  both sides read the same inputs (the core on the nano's OT tracks and clusters). The cmsRun closure's numbers are
  reported beside them, labelled "inputs differ: 16-bit nano vs full precision": the Python reference reads the nano's
  cluster `globalZ`, `globalClusterPhi` and `globalClusterCotTheta` at 16 mantissa bits, the producer at full
  precision. No like-for-like rerun and no precision change.
- **Invalid coefficient sets** (ruled 2026-11-27): a set whose P is not positive definite or whose variances are not
  all positive is never used. Step 1 is then empty (n = 0, χ² −1); a combination whose base set or own pattern's set
  is invalid is unavailable; with no combination available the track keeps the OT parameters, with a status bit. The
  same rule in the Python reference (the port line's `avoid_invalid`) and in C++; it changes nothing on the 13 role
  files.
- **Branch coverage:** counts are reported per branch, with at least 20 instances each from the 100-event closure or
  the unit tests. The branches are the outer check (1 and 2 clusters), the −1 rule, the read widths, the pair
  ranker's types, the skips and the disc side.
- **Disagreements are listed per stage**, with their cause where the dump shows it (a forest margin near a
  threshold, a window edge, a near-equal cost).

### 4d. Track MVAs and the word

The same classes, on tracks with the same kept clusters:

| quantity | target | minor | material |
|---|---|---|---|
| each MVA output (clean logit, five log σ̂, three start-radius logits, five corrections), per track: \|C++ − Python\| as a fraction of the output's spread (half the central 68 % interval) | ≥ 99 % of tracks within 1 % | 98-99 % | below 98 % |
| each MVA output's distribution: the 1 %, 50 % and 99 % points | within 1 % of the spread | 1-3 % | beyond 3 % |
| the clean trees' working point (clean efficiency at the declared non-clean share) | within 1 paired error | 1-2 errors | beyond 2 errors |
| the corrected parameters: units and order against `UNIT_J`; each equals the fit plus its correction | on every track | – | any inconsistency |
| the 192-bit word's field codes | ≥ 99 % of tracks identical, the rest within 1 LSB | 98-99 % | below 98 %, or a field off by more than 1 LSB |

Pack and decode round-trip exactly; this is a unit test of the C++ alone, not a comparison with the Python.

### 4e. Unit tests (catch2, in-code references; a failure after one fix pass is material)

These test the C++ against hand-made or hand-checked references, not against Python floats.
- **Stage 1:**
  - the crossing at the module ends (19.94 / 20.07 cm) and at the disc radii (3.0 / 16.5 cm);
  - the ladder bit at the split radii;
  - the z0 class at its edges;
  - window sizes from the table;
  - the φ pre-selection across ±π;
  - the read width, and keep-nearest ties;
  - the disc-side rule.
- **Stage 2:**
  - the outer "next surface" in index order, including IL4's next being ID1;
  - the inner "next surface" over the inner surfaces only;
  - the pair ranker's 24 rows for a track that crosses one disc only, with the member codes and their order;
  - the chord's Δr clamp at ±0.05 cm;
  - top and second ties.
- **Fit:**
  - the mirror for η < 0;
  - the reorder and mirror of the full 5 × 5 covariance;
  - a 2-surface set by hand;
  - removal by subtraction against an explicit fit on a consistent toy model;
  - the outer check's 1-cluster branch, giving the −1 χ² rule;
  - φ0 left unwrapped.
- **Combinations:**
  - the order of the 27 and their duplicates, with ties to the earlier;
  - the price counted against step 1's outer choices.
- **MVAs:**
  - Mitchell's log2 and each encoder;
  - the fixed-point layer at saturation and at a half-LSB tie;
  - a 3-tree conifer model with an input at a split value;
  - the splitting-convention assertion.
- **Word:** pack and decode of every field at its range ends.
- **Manifest:** refusal on a wrong md5 and on a missing file.
- **Coefficient table:** the declared coverage and fallback behaviour (question 1), including a key outside the
  table, which never throws.

### 4f. Configuration and constructor refusals

The list of 1g, plus a missing MVA model without `mvaAbsent`. Each is material if missing.

### 4g. Planted defects that must fail the closure

**Mechanism** [F review, minor 13]: the TEST-ONLY `plantedDefect` key of the core configuration, refused unless a TEST
flag is set. Each defect runs on the 10-event file in one job, with no rebuild; core-level ones also run in the
catch2 tests. Each must break at least one tolerance of 4c or 4d; one that passes is material, because it means a
tolerance is too loose.

**The defects:**
- mirror off;
- ladder split radius shifted by 1 mm;
- z0 class off by one;
- outer check at ≥ instead of >;
- tie rule reversed;
- price 0;
- disc v as Δr in the fit;
- the −1 rule off;
- outer "next surface" outward instead of in index order;
- inner "next surface" over all eight;
- the checked cluster not removed from the projection;
- n not decremented after a 2 → 1 check;
- the stage-5 window looked up with the projection's η;
- the z0 class from the projection's z0;
- the exact instead of the linearized post-fit residual;
- the disc member's score written as the pair score;
- the pair tie order reversed;
- the cap off (trunc scenarios).

---

## 5. Integration

### 5a. With the stored-scenarios rollout (one job, several quantization scenarios)

- **One BR-GBL producer triple per (detector scenario, quantization scenario).**
  - notruncfloat reads `spixSmartPixelsRecHits`.
  - Each trunc scenario reads its instance of `spixSmartPixelsOutputs`, which holds every cluster in the original
    order, with "not sent" and the range flags [F `PLAN.md` 2.2].
  - The Python BR-GBL chain derives every quantization scenario itself from the stored cluster table, matching the
    CMSSW emulator [F report.md 15:32].
- **Per-scenario payload sets** (errors, tables or table sources, narrowed windows, forests, MVAs) come from package
  10. The OT-only windows are shared. Until then, package 7 runs the notruncfloat set in every instance (TEST-ONLY).
- **Order.** The physicist's order is the BR-GBL port, then the rollout, then the tagger scans on BR-GBL v1 tracks
  [F report.md 15:36].
  - The rollout's package 9 (merge, old-against-new identity) merges this branch too.
  - Its package 13 (the 24-pair job, timing and memory) measures BR-GBL inside it.
  - Its package 14 (the CMSSW_17 port) carries the BR-GBL files, file-identical.
- **Range flags.** The Python BR-GBL chain's handling of a flagged angle is read from `semul.py` and its consumers at
  package 2. CMSSW implements that definition.

### 5b. With the nano

- **Tables are added, never dropped.** They go into existing tiers through the tags. The tagger tier's differences
  are output drops in `TAGGER_TIER_DROPPED`, the pseudo-nano mechanism that tier already uses. No new tier is
  proposed.
- **Study tier:** the full BR-GBL content. **Tagger tier:** question 5's content.
- **Size [E].** A slim refit track set was 38.5 kB per event [F `PILOT_LOG.md`, package 8].
  - A BR-GBL set of track, MVA and word with about 60 columns is similar: about 30-40 kB per event.
  - The per-surface table adds about 60-100 kB per event.
  - An event has about 150-190 prompt tracks [M].

### 5c. Time and memory [E]

- **Time.** A refit variant takes 0.10-0.11 s per event at 4 threads [F `PILOT_LOG.md`]. BR-GBL per track costs at
  most 56 forest instances × 50 trees, four fits and 27 subtractions, so about 0.05-0.15 s per event per instance.
  - conifer 1.7 copies each tree's vectors on every evaluation [F review, nit 5], which leaves that estimate no
    margin. Package 3 measures it.
  - The MVA producer takes about 0.03 s.
- **Memory.** Under option (b), the made sets grow to the addressed count, about 10,000 sets [M] or about 10 MB in
  double per instance [E]. Under option (a), up to about 21 MB per instance in double [M].
- Package 13 measures both inside the 24-pair job (estimated at 11.8 GB of 12 GB [F report.md 15:32]). If it goes
  above, the rollout's own remedy applies: 3 threads, or a second job.

---

## 6. Dependencies

"E" is the physicist's v1 freeze. "D", the WDMac deletion list, was done on 2026-11-26.

| item | needs E | needs the go on the second half | can start now |
|---|---|---|---|
| package 1: the Python fixes, the port line's re-run, exporter, dump | no | no | running |
| package 2: the core and its unit tests (definitions of 1d first) | no: every frozen value is configuration or payload | no | yes |
| package 3: producers, sidecar, entry point, coexistence check | no | no | after package 2's first part and the entry-point design |
| package 4: chain closure | no (repeated only if E changes the chain) | no | after packages 1 and 3 |
| package 5: MVA evaluators and the word packer, with a machinery closure against today's _BRGBL models | the MVA design and input list (the open signed-pull and per-angle local inputs [F report.md 11:58]), the word's allocation and set-number width | no | evaluators yes; producer after package 3 |
| package 6: nano tables and tags | the tagger-tier content (question 5) | no | after packages 3 and 5 |
| package 7: quantization-scenario wiring | no | no | after package 6 |
| package 8: MVA retraining and the figures | the input list | yes | after package 1 and the go |
| package 9: word re-check | the set-number width (question 7) and the χ² bins | yes | after package 8 |
| package 10: trunc-scenario payload sets and their MVAs | the angle scenarios to produce (question 6) | yes | after the go |
| package 11: final closure | yes | yes | after packages 9 and 10 |
| rollout merge and its BR-GBL deltas | yes | yes | after the final closure and the rollout gate |

**What the freeze must still fix,** beyond `ALGORITHM.md` section 7:
- the MVA design and its inputs, including whether the linearized post-fit residuals and the outer-second scores
  stay as defined;
- the angle-availability scenarios to produce (question 6);
- the word's set-number width (question 7) and the χ² bins;
- the coefficient-table source (question 1).

---

## 7. Packages and estimates

- **Effort unit.** Effort is in agent-days including review rounds, in the convention of the stored-scenarios plan.
  - Calibration: that plan's pilot was costed at 17.75 agent-days (packages 1-8), and its log runs from 2026-11-21
    09:45 to the gate on 2026-11-22 [M: `PILOT_LOG.md` timestamps].
  - Elapsed time has been much shorter than the agent-day figures. Lane hours are the better guide to elapsed time.
- **Lane basis:**
  - Python jobs (≤ 3 threads, < 1.4 GB): the port line on 13 files in four jobs, 124-200 s each, 1.0-1.28 GB; its
    fetch 33 s; the exporter 727 s, 0.49 GB; the dump 86 s, 0.81 GB [M, `PORT_LOG.md`].
  - cmsRun jobs (one at a time, 4 threads, ≤ 8.5 GB, in Docker) [F `PILOT_LOG.md`]: a first build in the development
    area about 30 min in 7 jobs; a 10-event AAAA job 96-196 s per tier; a 100-event file 310-412 s for both tiers.

| # | package | agent-days | lane | own disk (WDMac), peak | starts |
|---|---|---|---|---|---|
| 0 | independent review of this plan (no round 2: the ruling of about 22:00) | 0.5 | – | – | done |
| 1 | Python: the changes of 4b, the port line on the 13 role files, per-stage dump, exporter and manifest, `ALGORITHM.md` update (the stopped exactness re-runs included) | 2.25 | 2.0 h | 0.3 GB | ending |
| 2 | framework-free core in two reviewed parts (stages 1-2, stages 3-8), with the definitions of 1d; unit tests with in-code references. With option (b): the C++ model of the sets and its closure, +2.5 | 4.75 (7.25) | 0.5 h | < 0.1 GB | now |
| 3 | track producer, sidecar format and spec, the dedicated entry point, refusals, coexistence identity check; time per instance measured | 3 | 1.0 h | 0.2 GB | after 2's first part |
| 4 | chain closure at physics scale, notruncfloat, TTbar file 5, 10 events per iteration and 100 events once, per stage (4c); planted defects | 1 | 1.25 h | 0.5 GB (removed after) | after 1, 3 |
| 5 | MVA producer: both input builders, encoders, fixed-point evaluator, conifer clean trees, corrected tracks, word; machinery closure against today's _BRGBL models | 3.25 | 0.7 h | 0.1 GB | evaluators now; producer after 3 |
| 6 | nano tables, tags, `autoNANO.py`, `TAGGER_TIER_DROPPED`, `makeStreamlinedNano`, configuration tests | 1.75 | 0.5 h | 0.2 GB | after 3, 5 |
| 7 | quantization-scenario instances (TEST payloads), a one-job test of AAAA × 4 | 1 | 0.7 h | 0.3 GB | after 6 |
| | **first half** | **17.5 (20)** | **6.7 h** | **≤ 0.6 GB at a time** | |
| 8 | MVA retraining on the port line's tracks (notruncfloat, both angles): the six of the declared joint network at the 1,500 step, the 16 × 16 correction network, trees_BRGBL and the start forest; 3-5 seeds, 10-20 tree trials; the figures of the rule (below); export | 2 | 1.5-2.5 h | 0.4-0.6 GB | after 1 and the go |
| 9 | 192-bit word re-check with the retrained MVAs | 0.75 | 0.3 h | < 0.05 GB | after 8 |
| 10 | trunc-scenario payload sets of the final configuration (change 4b 3; `ALGORITHM.md` 9; both angles) and their MVAs; export. The cache needs no regeneration now: it already stores the pT-ranked cap, and the float16 fix is withdrawn (ruling 9 stays available). Export only (0.5 day) if the sweep agent delivers the sets | 1.75 (0.5) | 3-4 h | 1.3-2.2 GB [E: 3 lines at about 0.43 GB each, measured on the sweep's folders before their deletion; 3 MVA sets 0.3-0.9 GB] | after the go |
| 11 | final closure at physics scale: the retrained MVAs and all four quantization scenarios, 100 events; the decision columns on the validation files | 1 | 1.0-1.5 h | ≤ 0.4 GB peak | after 9, 10 |
| 12 | documents: README from `ALGORITHM.md`, sidecar spec, payload README | 0.75 | – | – | with 11 |
| | **second half** | **6.25 (5 if the sweep delivers package 10)** | **5.8-8.3 h** | **about 2-3 GB** | |
| 13 | BR-GBL deltas in the rollout: merge (its package 9), the 24-pair job with BR-GBL (its 13), the CMSSW_17 files (its 14) | 1.5 | 1.5 h | 0.5 GB | after 11 and the rollout gate |
| | **total** | **about 25** (24 if the sweep delivers package 10; +2.5 with option (b)) | **about 14-16.5 h** | **about 2.5-4 GB new, on WDMac** | |

**What the approximate closure saves** (the ruling of about 22:00), against the bit-level version of this plan:
- package 0: the round-2 re-check, −0.25 day;
- package 2: no shared-arithmetic definitions, −0.25 day;
- package 4: −0.5 day and −0.75 h of lane;
- package 5: −0.25 day;
- package 10: no cache regeneration, −0.25 day and about −1 GB;
- package 11: −0.5 day and −0.5 h of lane.

In all about −2 agent-days and −1.25 h of lane. The withdrawn second exactness re-run of the port line would have
cost about another 0.25 day and 1 h of lane.

**Code and commit rules** (the coordinator, 2026-11-26):
- comments only where the code is particularly clever and so unclear, in CMSSW style;
- no comment that restates the code, no history or process notes, no commented-out code, no banners;
- short `setComment` texts;
- commits only on the port branch, never on `smartpixels-phase3-quant`;
- edits to existing files small and in commits separate from the new files, so the branch rebases easily onto the
  comment-cleaned base (`smartpixels-phase3-v2p6-cleanup`) when that lands.

**The physicist's MVA rule: what package 8 hands back** (rulings of 2026-11-26: at 21:16, "actual ROC curves, tables are
too condensed"; then, clarified, "ROCs or other performance curves that actually communicate the whole performance, which
may be instead the truth vs regressed curve").
- Figures go to `doc-archive/br-gbl/figures/` as SVG and PNG. The dataviz skill is loaded before any figure is made.
- **Regression outputs** (the five corrected parameters, d0 first, and the start radius):
  - the main figure is the truth-against-regressed curve: the regressed value against the true value across the
    whole range;
  - it has core and tail bands: the 68 % and 95 % quantiles of regressed − true, in bins of the true value;
  - one figure per class (prompt, b/c daughters, displaced), overlaying six alone (the fit value), 6 + 5 (the
    corrected value) and the hybrid.
- **Width outputs:** a calibration curve per class, the predicted width against the observed residual spread in bins
  of the predicted width.
- **Discriminants: ROC curves only where an output is used as one,** with paired-bootstrap bands:
  - the clean trees: clean against not clean;
  - d0 significance: displaced and b/c daughters against prompt.
- **The declared reading, shown beside the figures and not applied** (question 8):
  - "the six stay decent": not worse than trees_BRGBL beyond 2 paired errors in any of the 11 quantities on the
    validation files;
  - "the corrections truly improve d0": the corrected d0 core better than the fit's own beyond 2 paired errors in the
    prompt or displaced class on validation, no class worse, and no other parameter's core worse.
- **The physicist picks 6 + 5 or six.** With six, the corrected collection equals the fit. Test numbers are quoted
  once and choose nothing. Tables are secondary, under the figures.

**Local disk** [M: `df` 2026-11-26 21:52, after the coordinator's Docker restart]:

| disk | free | floor | rule |
|---|---|---|---|
| internal | 17,307 MiB | 12,288 MiB (the `df -m` guard) | code and build products only (ruling 5) |
| WDMac | 14,267 MiB | 5e9 bytes = 4,768 MiB | every test and package output |
| SD card NJM256GBSD | 2.3 MiB | – | read only: the RegeneratedGS inputs of the closure jobs |

- Swap was 1.83 of 3 GiB at 21:52 [M]. A swap step lands on the internal disk, so `df` and `vm.swapusage` are checked
  before every cmsRun.

---

## 8. Risks

1. **The coefficient table** (2b): its source decides the payload size, the job memory, the grid sandbox and whether
   any physics changes. Under option (b) only the C++ model's closure remains.
2. **The set number's width** (question 7): the 15 bits ruled cannot number 38,761 reachable sets.
3. **The MVA rule may fall to "six only".** In the 2026-11-24 study the two-network design passed on test, but failed
   on validation [F `SHARED_NETWORK.md`, "Track MVAs_BRGBL", item 4]. The port handles either outcome without code
   changes.
4. **Disagreements at near-ties** (forest margins at a threshold, window edges, near-equal costs) under the
   approximate closure: reported per stage. The tolerances of 4c set how many are acceptable.
5. **Memory of the 24-pair job** with four BR-GBL instances (5c).
6. **Swap growth on the internal disk** during cmsRun jobs: checked before each job, reported to the coordinator.
7. **Shared modules.** `rank.py` and `partb.py` load from the BR-GBLv1 worktree and are shared with other studies.
   The port's switches default to the old behaviour, and the snapshot (ruling 6) fixes the reference's versions.

---

## 9. Open questions for the physicist

1. **How does CMSSW get a complete coefficient table?** The exporter counted 38,761 reachable keys [M],
   against the rule's 25,000.
   - (1) A C++ copy of the fit model that makes any set on first use, as the Python does: +2.5 agent-days, about
     2 MB of payload per scenario, no fallback, no physics change. The rule's choice and my recommendation.
   - (2) The exported table (21 MB or more per scenario) with the fallback of 2b. It changes the physics of every
     track whose key is outside the table.
   - (3) The exported table with margins grown until no key on the role files misses, plus the fallback of (2) for
     other samples.
2. **At what precision does BR-GBL read the cluster inputs?** Settled by the ruling of about 22:00: full precision.
   The 16-bit rounding served only an exact closure.
3. **Hardware limits** (read widths 32 / 16 / 48 / 32):
   - (1) On in production and in the Python reference; the port line has them. My default.
   - (2) Off everywhere until the board is designed.
4. **Where do the payload files live long term?**
   - (1) The external data area of each work area, filled by a copy script, shipped flat with grid jobs: the pilot's
     way, and my default.
   - (2) A separate data repository in cms-data layout on the fork's account.
   - (3) The EOS group area, uploaded by you (I cannot reach EOS).
5. **What BR-GBL content goes into the tagger tier?**
   - (1) Track, MVA and word columns, about 30-40 kB per event [E]. My default; the study tier gets everything.
   - (2) (1) plus the per-surface table, about +60-100 kB per event [E].
   - (3) The full study-tier content.
6. **Which angle-availability scenarios are produced?** Each has its own forests.
   - (1) Both angles in all four quantization scenarios: 4 BR-GBL sets for AAAA. My default.
   - (2) All four angle scenarios × four quantization scenarios: 16 sets.
   - (3) Both angles at notruncfloat only, first.
7. **The set number's width, again.** Ruled 2026-11-26 21:16: 15 bits, which number 32,768 sets. The reachable final
   table has 38,761 [M]; 11,963 were addressed on the 13 role files [M].
   - (1) 16 bits, taking a third reserved bit (2 left).
   - (2) 15 bits, numbering only the sets addressed on a reference sample, with an overflow code for the rest.
   - (3) Drop the set number: the five predicted widths carry the per-track uncertainty.
8. **How is the MVA rule read?** Ruled: the physicist picks from the figures of section 7, with the reading below
   shown beside them.
   - (1) As declared: both conditions on the validation files, at 2 paired errors.
   - (2) The same conditions on the test files, because the trees' trials were picked on validation.
   - (3) As (1), but allowing one of the 11 six-output quantities worse by less than 3 errors.
9. **The scenario cluster cache.** Ruled: (1), replaced in place after verification. Since the float16 fix is
   withdrawn and the cache already stores the pT-ranked cap, package 10 needs no regeneration. The ruling stays
   available if another reason appears.
10. **Where is the code developed?**
    - (1) A new branch `smartpixels-phase3-brgbl` from `smartpixels-phase3-quant` in the existing quant_dev area,
      merged with the rollout's package 9. No new disk; my default.
    - (2) A separate new development area: about +1 GiB internal.

**Removed in the 5-parameter revision:**
- the former question on which OT collection the production carries: 5-parameter everywhere, and the seedless-refit
  benchmark unchanged;
- the former question on the scope of the re-derivation: the only per-scenario re-derivation left (package 10) follows
  `ALGORITHM.md` section 9's rule;
- the former question on where the re-made role files go: there are none.

---

## Sources read

- **Rulings and reviews:** the physicist's correction and rulings of 2026-11-26, through the coordinator;
  `CMSSW_PORT_PLAN_REVIEW.md` (package 0).
- **`doc-archive/br-gbl/`:**
  - `ALGORITHM.md` (all; updated 2026-11-26 for the port line);
  - `FIX_PACKAGE.md` ("Final run", memory, latency, resources);
  - `OUTPUT_FORMAT.md` (sections 1, 1d-1g; the 15-bit note);
  - `ANGLE_QUANT_SCENARIOS.md` (header and answer);
  - `PORT_LOG.md`.
- **`doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md`:** "Final_seedlessRefit" and "Track MVAs_BRGBL".
- **The Python reference.** The module list with sha256 is in the package-1 hand-back and `PORT_LOG.md`:
  - `scratch_local/br_gbl_fixes`, `br_gbl_skips`, `br_gbl_port`, `track_mva_shared_network`,
    `track_mvas_unattached_clusters`, `fisher_condensate`, `fit_review`, `ot_covariance_bits`;
  - `ngtagger-train-brgbl/eval_refitq/br_gbl` (the modules `brgbl_chain.py` loads from there).
- **The quant_dev area, branch `smartpixels-phase3-quant`:**
  - `L1Trigger/Phase3SmartPixels/doc/StoringQuantizationScenarios/PLAN.md` and `PILOT_LOG.md`;
  - the BuildFiles, `SmartPixelsRefitSidecar.h`, `L1SmartPixelsTrackProducer.cc` (products, modes);
  - `customizeSmartPixels_cff.py`, `data/README.md`;
  - `DataFormats/Phase3SmartPixels`;
  - the cluster-table and heads producers;
  - `DPGAnalysis/Phase2L1TNanoAOD/python/l1tPh2TrkNanotables_cff.py`;
  - the release tool definitions, and the conifer and hls4ml users in `L1Trigger`;
  - conifer 1.7's `conifer.h`, read inside the container.
- **`.agent-work/sp-review-2026-10/report.md`,** 2026-11-25 to 2026-11-26 15:36.
- **Memories:**
  - Serena: `smartpixels-phase3-rebuild-state`, `smartpixels-tier2-refit-plan`, `smartpixels-infra-corrections`;
  - auto-memory: `no-reference-files-in-cmssw`, `no-quirk-mimicry-in-cmssw`, `track-mva-input-postfix`,
    `canon-v5-hybrid-is-5-parameter`, `br-gbl-algorithm-description`, `l1-latency-and-device-framing`,
    `cmssw-addpkg-not-sparse`.
