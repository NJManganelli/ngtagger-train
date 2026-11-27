# BR-GBL in CMSSW: independent code review of the first pass

Reviewer: Fable 5.2 (a different model family from the author's). Reviewed state: commit `1ccdeeaf261` of
`smartpixels-phase3-brgbl`, the diff `d38123cd957..1ccdeeaf261` (24 files, 3,698 added lines). Nothing was edited,
built or run. Line numbers are those of the files at `1ccdeeaf261`.

- **Labels.** Every claim is **read** (from the code, the payload or the Python reference) unless it says
  **measured** (I counted it from a file) or **estimated**.
- **Severity.** MATERIAL: wrong, fragile, against the physicist's rules, or imitation of Python arithmetic. MINOR:
  convention or maintainability. NIT: cosmetic.
- **"Changes outputs"** says whether the proposed change alters what a job writes.
- **Short file names used below:**
  - `BRGBL.h`, `BRGBL.cc`: `L1Trigger/Phase3SmartPixels/interface/SmartPixelsBRGBL.h`, `src/SmartPixelsBRGBL.cc`;
  - `Model.h`, `Model.cc`: `SmartPixelsBRGBLModel.h/.cc`;
  - `Helix.h`, `Sidecar.h`: `SmartPixelsBRGBLHelix.h`, `SmartPixelsBRGBLSidecar.h`;
  - `TrackMVA.h`, `TrackMVA.cc`: `SmartPixelsBRGBLTrackMVA.h/.cc`;
  - `TrackProducer.cc`, `MVAProducer.cc`: `plugins/L1SmartPixelsBRGBLTrackProducer.cc`, `...TrackMVAProducer.cc`;
  - `TableProducer.cc`: `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsBRGBLTableProducer.cc`;
  - `brgbl_cff.py`: `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_brgbl_cff.py`;
  - `Flavours_cff.py`: `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py`;
  - `unit test`: `test/testSmartPixelsBRGBL.cpp`; `closure tool`: `test/brgblNanoClosure.cpp`.

## Answer first

| Severity | Findings |
|---|---|
| MATERIAL | 7 |
| MINOR | 24 |
| NIT | 14 |

- **The structure is right.** Three `edm::global::EDProducer<>` modules with no mutable state, an immutable
  coefficient table built in the constructor, a dedicated entry point with its own labels, payloads outside the
  source tree, MessageLogger throughout, complete `fillDescriptions`, dictionaries with versions and checksums.
- **Seven things must change before the cmsRun closure writes files anyone keeps.** Two are Python imitation (float32
  forced in the network evaluator; copies of `nan_to_num`). One is a thread-safety defect in a status bit. One is a
  configuration route that cannot work. One is a pair of nano column names with a dot in them. One is the set number
  silently sharing the "no set" code. One is a closure tool that `scram b runtests` would run and fail.
- **None of the seven is deep.** Together they are about half a day of work (estimated). Five change no number; the
  float32 removal moves network codes at ties by one step; the column rename changes two names.
- **Comment rule:** 58 of the 67 C++ comments break it (list in its own section). No history note, no commented-out
  code, no banner.
- **Verdict:** proceed to the cmsRun closure after the seven MATERIAL changes. The MINOR items can follow inside
  the remaining packages; three of them (string-keyed lookups, the 420-line `run`, the duplicated input builders)
  are best done before the track MVAs are retrained, because that package edits the same code.

## MATERIAL findings

### Material 1: float32 is forced in the network evaluator to reproduce the Python

- **Where:** `TrackMVA.h:24-25` (`rawF32`, `float encode`), `TrackMVA.cc:36-37`, `:58`, `:81`, `:414`.
- **What:** three float32 steps exist only because the Python does them. The exporter says so in its own words
  (`export_mva.py:54-57`: "held as float32"; "'raw_f32': the Python rounds this raw value to float32 before
  encoding"; `:158`: "f = float32(clip(...))").
  - `Encoder::rawF32` casts the raw input to `float` before encoding.
  - `Encoder::encode` returns `float`, so the encoded value is rounded to float32 before it is quantized.
  - The start-radius interpolation fraction is cast to `float` (`:414`).
- **Why it matters:** the fixed-point evaluator may be exact as a hardware model. A float32 intermediate is neither
  the hardware (which encodes in fixed point) nor natural C++. This is the pattern the physicist named.
- **Change:** `encode` returns `double`; delete `rawF32` and the `raw_f32` payload key; delete the cast at `:414`.
- **Changes outputs:** at rounding level only. An input code can move by one step where the float32 rounding
  crossed a tie.

### Material 2: copies of numpy's `nan_to_num`

- **Where and origin:**
  - `Model.cc:100-101`, `std::isfinite(du) ? du : 0.`: from `fu2.py:76` (`return np.nan_to_num(D)`).
  - `Model.cc:123-124`, `r = 5.` for a plane the helix does not cross: from `fu2.py:109` (`np.where(ok, r, 5.0)`).
  - `BRGBL.cc:226`, `rRef = ok ? r : 5.`: from `fixchain.py:144`.
  - `TrackMVA.cc:368`, every non-finite network input becomes the −1e9 code.
- **What:** the first three are dead in C++. `phiAtR`, `sAtR` and `zAtR` clamp their arguments, so the Jacobian is
  finite for finite inputs; a plane that is not crossed contributes nothing (`th2 = 0`), and every caller of
  `crossing` ignores the radius when it returns false. They exist because numpy evaluates every array element.
  The fourth hides errors: a quantity that should never be non-finite becomes "missing" without a trace.
- **Change:** delete the two `isfinite` guards; skip a plane that is not crossed instead of evaluating it at a
  placeholder radius; make `crossing` return `std::optional<double>`; in `pick`, build "missing" explicitly where the
  design has a missing input, and throw on a non-finite value.
- **Changes outputs:** no for the first three (dead paths; read, not run). None expected for the fourth.
- **Related, MINOR:** `Model.cc:205` (`std::isfinite(r) ? r : 8.`, from `fu3.py:61`) is a real definition: the
  radius used for a disc cluster when the set's central helix does not reach the disc. It should be a named payload
  value, see Minor 4.

### Material 3: the "set made on the fly" bit is not thread safe

- **Where:** `BRGBL.cc:298-300`.
- **What:** the bit is set when the table's shared miss counter changed across the call. With several streams,
  another stream's miss changes the counter, and this track gets the bit although its own set was in the table.
- **Change:** `madeOnTheFly |= f.set->number < 0;` (`CoefSet::number` is already −1 for a set made on the fly,
  `Model.h:40`). The counter stays for the end-of-job report only.
- **Changes outputs:** only the status bit, and only in jobs where a miss happens.
- **The rest of the thread-safety design is sound.** The map is filled in the constructor and never written again;
  `CoefTable::get` and `Model::make` are `const` with no mutable state except the atomic counter;
  `conifer::BDT::decision_function` is `const`, takes its input by value and has no static or mutable member
  (`conifer.h:139-158` of the release's conifer 1.7).

### Material 4: `payloadManifests` cannot be given through the nano parameters

- **Where:** `Flavours_cff.py:588` with `brgbl_cff.py:41-42` and `:65`; the error text at `Flavours_cff.py:28-31`.
- **What:** `payloadManifests` is keyed by `(detector, quantization)` tuples. `smartPixelsNanoParams` stores the
  `brgbl` settings with `json.dumps`, which raises `TypeError` on tuple keys (measured in plain Python). So the only
  route that works for a trunc scenario in a nano job is `testPayloads=True`, while the refusal message tells the
  user to "give payloadManifests".
- **Change:** key `payloadManifests` by `"<det>:<quant>"` strings, as `sets` and `mvaAbsent` already are; add the
  case to `testBRGBLConfig.py`.
- **Changes outputs:** no.

### Material 5: two nano columns have a dot in their names

- **Where:** `TableProducer.cc:177` (`"hw_" + field name`), with the word layout's field names `start_0.01` and
  `start_0.1` (payload `common_word192.json`; `MVAProducer.cc:159-160`).
- **What:** the columns are `L1TSmartPixelsBRGBLTrack_hw_start_0.01` and `..._hw_start_0.1`. ROOT reads a dot in a
  branch name as a branch-leaf separator in expressions, so `TTree::Draw` and RDataFrame expressions on these columns
  fail or need aliases (estimated; not run). The same table already writes `mvaStart_0p01` for the float value.
- **Change:** name the fields `start_0p01` and `start_0p1` in the layout and in the producer.
- **Changes outputs:** two column names. Do it before any nano with these tables is kept.

### Material 6: a set number above the field's range shares the "no set" code

- **Where:** `MVAProducer.cc:145` and `:168`, with `TrackMVA.cc:485-486`.
- **What:** "no set" is encoded by passing `1e18` and letting the clamp produce the all-ones code. A real set whose
  number is at or above the all-ones value clamps to the same code. At 15 bits that is 5,999 of the 38,766 reachable
  sets, 15.5 % (measured from the keys file). A set made on the fly (number −1) gets the same code too. The word
  then says "no set" for a fitted track, and nothing counts how often.
- **Change, independent of the width decision:** an explicit "no set" code and an explicit "out of range" code in
  the layout, encoded by name and not by a large double; a per-job count of out-of-range tracks in the end-of-job
  message. Then decide the width (my view is under "The author's choices").
- **Changes outputs:** the set-number field of the affected tracks.

### Material 7: the closure tool is declared as a unit test

- **Where:** `test/BuildFile.xml:32-37` with `brgblNanoClosure.cpp:22-25`.
- **What:** every `<bin>` in a test BuildFile is run by `scram b runtests`. Without arguments the tool returns 2.
  The earlier review flagged the same pattern for `refitV3NanoClosure` as MATERIAL (its finding 19); the new code
  repeats it.
- **Change:** `<flags NO_TESTRUN="1"/>` inside the `<bin>`, or move the tool to `bin/`.
- **Changes outputs:** no.

## MINOR findings

1. **String-keyed lookups on the per-track path.** `TrackMVA.cc:260-360` builds a `std::map<std::string, double>`
   of about 150 entries per track, with string concatenation, and builds it twice (`:374-380`, called at `:385` and
   `:425`). `pick` (`:362-371`) discovers an unknown input name on the first track, not in the constructor.
   `Network::layer` is looked up by name nine times per track (`:387-426`). `Word::pack` takes a string-keyed map
   (`:494-510`, `MVAProducer.cc:146-170`), and the table producer unpacks into one and reads it back by name
   (`TableProducer.cc:158-160`). **Change:** an enum of quantities filled into a flat array once per track; input
   names, layer names and word fields resolved to indices in the constructors, where an unknown name throws.
   **Changes outputs:** no.
2. **`Chain::run` is 420 lines** (`BRGBL.cc:338-757`). **Change:** one function per stage, each returning its
   stage's result. The about fifteen `if (trace)` blocks then disappear, because the closure tool reads the stage
   results. `quantities` and `evaluate` in `TrackMVA.cc` deserve the same. **Changes outputs:** no.
3. **Duplicated logic.**
   - The 22 OT inputs are built three times (`TrackProducer.cc:127-148`, `MVAProducer.cc:80-103`, closure tool
     `:134-144`) and read by bare index in `TrackMVA.cc` (`in[2]`, `in[5]`…`in[14]`, `otInputs[9]`, `15 + b`).
     One function and an enum.
   - The TTTrack is rebuilt with the same 18 arguments twice (`TrackProducer.cc:161-180`, `MVAProducer.cc:122-141`),
     and the existing `L1SmartPixelsTrackProducer.cc:1466-1507` does the same. One helper.
   - The noise table and the ladder radii are loaded twice (`Model.cc:37-41`, `:62-64`; `TrackMVA.cc:224-232`), and
     the 0.4 |η| binning three times (`Model.cc:88-90`, `TrackMVA.cc:249-251`, `:300`). `TrackMVAs` should take a
     `const Model&`.
   - The surface-code mapping is written three times (`TrackProducer.cc:32-38`, closure tool `:127`, and the
     existing `surfaceHitBit` in `SmartPixelsSurface.h:76-82`). One `surfaceIndex()` in `SmartPixelsSurface.h`.
   - `d0Inputs` (`TrackMVA.cc:253-256`) repeats `final_var_d0` (`:354-358`); `kName` exists twice.
   **Changes outputs:** no.
4. **Magic numbers that belong in the payload.**
   - `TrackMVA.cc:13` `kBend` (the payload has `k_bend`); `:15` `kDiscZ` (the payload has the disc z); `:14`
     `kSlotsPerSurface` 8/4/8/4, which `PORT_LOG.md` says must follow the final 5/3/4/4 at the retraining;
     `:52` 2⁻¹⁴; `:265-266` 1e-3 and 1e-12.
   - `BRGBL.cc:21` and `:38-42` the pT class and pT bin edges (the payload has `set_pt` beside them); `:44` and
     `:106-107` the |η| bin widths and caps; `:238` the φ pre-selection `W_u / max(r − 1, 1) + 0.02`; `:436` the
     0.05 cm chord clamp; `BRGBL.h:26` the −1e9 missing code; `Model.cc:205` the 8 cm fallback radius.
   The plan (1d) promised these as configuration or payload values so that the freeze needs no rebuild.
   **Changes outputs:** no with the same values.
5. **Sentinels go through arithmetic.** A cluster without a valid direction gets −999 (`TrackProducer.cc:108`),
   which `BRGBL.cc:257-258` subtracts, clips and wraps into an ordinary-looking angle difference. `TrackMVA.cc:314`
   divides −999 residuals by a width before masking, and `:337-338` tests scores with `> -998`. **Change:**
   `std::optional` or a valid flag, and a declared "missing" input, agreed with the Python definition.
   **Changes outputs:** only for clusters without a valid direction.
6. **The persistent records sit in `L1Trigger`,** although `DataFormats/Phase3SmartPixels` exists (the earlier
   review's finding 73, repeated). `BRGBLTrackMVA` lives in a header named "Sidecar". One record holds two parameter
   orders (`Sidecar.h:51` d0, z0, tanL, 1/R, φ0; `:53` d0, z0, 1/R, φ0, tanL), which the table producer follows with
   two name arrays (`TableProducer.cc:21`, `:165`). **Change:** move to `DataFormats`, one order (the `Par` enum).
7. **The unit tests need the external payload and pin its content** (`unit test:17-22`, `:80-84`, `:190`). In an
   area without the payload `scram b runtests` fails; the counts 38,766 and 1,488 break at the next payload.
   **Change:** a tiny in-code payload for the mechanics; skip the model-agreement case when the payload is absent;
   drop the pinned counts. **Also:** 11 test cases exist against about 30 the plan lists (4e). Missing: the read
   width, keep-nearest ties, both "next surface" rules, the pair ranker's member order, the chord clamp, the
   mirror, the order of the 27 combinations, a conifer split value, the splitting-convention refusal.
8. **The miss counter counts calls, not sets or tracks** (`Model.cc:256-262`; message at `TrackProducer.cc:191-199`
   says "coefficient sets were made"). One track with an unseen key calls `get` up to six times, and each call
   rebuilds the set. **Change:** count tracks (the status bit) and keep the set for the track.
9. **The table producer loads the L1 payload to unpack the word** (`TableProducer.cc:52-56`), with three
   parameters that must equal the MVA producer's (`Flavours_cff.py:703-712`); a mismatch gives wrong codes
   silently. Unpacking needs only the field names and widths. **Change:** a layout-only constructor of `Word`, or the
   MVA producer stores the field codes. The table producer is also created with an inline `cms.EDProducer(...)`
   instead of a clone of its generated cfi.
10. **"row" in column documentation** (`TableProducer.cc:215`, `:222`, `:238`, `:240`); the physicist's term is
    "index". `Row` and `rows_` in `BRGBL.h:37-42` name table entries. **Changes outputs:** the column titles.
11. **Payload keys carry prose:** `"barrel_crossing_radii (ladder medians, both tested)"` (`BRGBL.cc:176`),
    `"outer_check_threshold (strictly above)"` (`:192`), `"sigma_noise_cm (surface index, |eta| bin of 0.4, ...)"`
    (`Model.cc:37`, `TrackMVA.cc:225`). Any rewording of the note breaks the loader. **Change:** plain keys, notes
    in a separate entry.
12. **Matrix copies and an inverse per track.** `BRGBL.cc:310-311` copies K and P to apply the η mirror for each of
    up to six fits per track; `:731` inverts P per track, where the plan (1d) computes the diagonal at load.
    **Change:** apply the signs to x and to the correction; store the diagonal in `CoefSet`. **Changes outputs:** no.
13. **The angle scenario and the detector scenario are labels only.** `brgbl_cff.py:17` allows "both-angles" alone,
    and the C++ has no angle switch and no surface mask. The plan's scope names four angle-availability scenarios as
    configuration. Not a defect of this pass; it should be on the open list. The table name carries no detector
    scenario (`Flavours_cff.py:692`).
14. **Every module instance builds every reachable set** (`Model.cc:241-251`): a few seconds and up to about 70 MB
    per instance (estimated, not measured), four times with four quantization scenarios. Acceptable now. Report the
    measured construction time with the closure; if it grows, an ESProducer shares one copy.
15. **A forest file is read three times** (md5, a parse for the convention check, conifer): `BRGBL.cc:112-118`,
    `:162-165`, `:199`. The earlier review made the same finding for the heads.
16. **A numpy idiom in the chord clamp:** `BRGBL.cc:436`, `dr + 1e-12 > 0`, from `fixpair.py:109`
    (`np.sign(dr + 1e-12)`). **Change:** `dr >= 0 ? 0.05 : -0.05`. **Changes outputs:** no, except for
    −1e-12 < dr < 0.
17. **The hardware model's rounding mode is implicit.** `TrackMVA.cc:18` uses `std::nearbyint`, which follows the
    floating-point environment. Half-to-even is a valid hardware mode (`AP_RND_CONV`) and is what the networks were
    trained with, so keeping it is right. **Change:** name the mode in the network file and implement it
    explicitly, so that the firmware has a stated target.
18. **Exception categories.** 27 throws use two new categories, also for configuration errors (schema, md5, unknown
    name), where the package uses `"Configuration"` 60 times. The same size check has two categories
    (`MVAProducer.cc:69`, `TableProducer.cc:69`).
19. **Default labels.** The default `InputTag` `l1tSmartPixelsBRGBLTrackProducer` (`MVAProducer.cc:183`,
    `TableProducer.cc:250`) names no module: `addWithDefaultLabel` generates `l1SmartPixelsBRGBL...`. **Change:**
    `descriptions.add("l1tSmartPixelsBRGBLTrackProducer", desc)` in all three.
20. **Heavy headers in `interface/`.** `Model.h` includes `nlohmann/json.hpp`, `Eigen/Dense` and `<atomic>`; the nano
    plugin pulls all of it, and the whole chain, through `TrackMVA.h` for `Word` alone (`TableProducer.cc:11`).
    **Change:** `json_fwd.hpp`, and `Word` in its own header.
21. **`Network` keeps a copy of its JSON** (`TrackMVA.h:51`, `:56`) only to hand out `output_ranges`; the layer
    names are fixed in `evaluate`.
22. **Closure-only members in production types:** `Trace` (`BRGBL.h:140-151`), `Outputs::knots` and
    `rawCorrections` (`TrackMVA.h:80`, `:82`), public `sixInputs` and `correctionInputs` (`:92-93`). Minor 2
    removes the need.
23. **The closure tool** repeats the producer's cluster loading and reads the nano at its stored precision, so it
    tests the core, not the producers. That is its purpose; it belongs in `bin/` or outside CMSSW.
24. **Plan items not in this pass** (so nobody assumes them): `TAGGER_TIER_DROPPED` is not extended;
    `makeStreamlinedNano.py` is untouched; `doc/BRGBL/` is not committed; `testBRGBLConfig.py` is not registered in
    `test/BuildFile.xml`; no planted-defect check exists yet.

## NITs

1. `Payload` holds its parts as public `unique_ptr`s where values would do; `Chain` keeps a reference to it.
2. `Encoder::I`, `Layer L`: upper-case names; `default:` stands for `kSlog1p` (`TrackMVA.cc:54`).
3. `kPar` is an array of non-const pointers (`TableProducer.cc:21`); `int16_t` columns for `int8_t` quantities (`:75`).
4. The manifest test uses a fixed temporary folder name (`unit test:191`).
5. The helix test compares with Python-derived literals at 1e-12 (`unit test:38-45`). As pins they are fine; 1e-9
   is enough and says less about the last digits.
6. The sidecar tag is derived from the tracks tag's label (`MVAProducer.cc:45`, `TableProducer.cc:43`).
7. `payloadManifest` is a `std::string`, not an `edm::FileInPath` (ruled in the plan for flat grid shipping).
8. `maxLayer` and `discScope` have one legal value for given rec hits (`TrackProducer.cc:92-94` throws otherwise).
9. The 0.02 cm of the window is written into a column title (`TableProducer.cc:163`) while it is a payload value.
10. The link table repeats the surface table's cluster index.
11. C arrays in the persistent records; `std::array` reads better.
12. `isOuter` repeats `kOuter` (`BRGBL.h:22`, `:27`); `{2, 3}`, `6`, `7` appear as bare surface indices in `run`.
13. `mvas_` and `word_` are non-const members of a global module (`MVAProducer.cc:36-37`).
14. `fetch` uses `tanL >= 0` for the disc side and `crossing` uses a three-valued sign (`BRGBL.cc:224`, `:236`).

## The comment rule

The rule: comments only where the code is particularly clever and thus unclear. **Count:** 67 comments in the new
C++ (namespace-closing comments excluded: the code formatter writes them). **58 break the rule; 9 can stay.**
No history or process note beyond those listed, no commented-out code, no banner.

**36 restate the code or a name, label a section, or describe the closure. Remove:**
- `BRGBL.h`: 29, 76, 118, 140.
- `Model.h`: 90-91.
- `Sidecar.h`: 9, 14, 16, 17, 18, 19, 32, 39, 44, 50, 52. They repeat the nano column documentation; the sidecar
  specification planned for `doc/BRGBL/` is their place.
- `TrackMVA.h`: 18, 24, 35, 66, 70, 73, 115.
- `BRGBL.cc`: 48, and the nine stage labels at 350, 368, 399, 469, 481, 523, 545, 587-588, 671 (they become
  function names with Minor 2).
- `TrackMVA.cc`: 259. `MVAProducer.cc`: 145. Closure tool: 1-3 (it repeats the usage string of line 23).

**22 give an order or an encoding that a type should carry. Replace by code, then remove:**
- `BRGBL.h`: 39, 51, 100, 110, 137, 142, 145, 169. `Helix.h`: 11. `Model.h`: 18, 26, 40.
- `Sidecar.h`: 12, 37, 49, 51, 53. `TrackMVA.h`: 29, 79, 81, 83, 122.
- The replacements: a surface enum; a struct with named members for (a_u, b_u, a_v, b_v); the `Par` enum as the
  index of every per-parameter array; an enum for the choice and for the pair-member codes; two fields in place of
  the packed `code`.

**9 can stay** (an approximation, a contract or a derivation the code cannot show): `BRGBL.h:153-154`,
`BRGBL.cc:230-231`, `Helix.h:28`, `Helix.h:37`, `Model.h:34`, `Model.h:50`, `Model.cc:139`, `TrackMVA.h:41-42`,
`TrackProducer.cc:89-90`.

**Where a comment is missing:** the loop over −2π, 0, +2π in `fetch` (`BRGBL.cc:241`) is the clever part, since its
order is what makes "from the window's lower edge" true across ±π, and it has no comment.

**Python:** the docstring of `testBRGBLConfig.py:9-10` is a note about the container; the example comment at
`brgbl_cff.py:4` is cosmetic.

## The plan review's open items

| item | state |
|---|---|
| own entry point and labels, not a mode of the seedless refit | Met. `addSmartPixelsBRGBL`; the only edit of `customizeSmartPixels_cff.py` is the injector's protected list. |
| an unseen coefficient-set key never throws | Met. `CoefTable::get` makes the set locally and counts it; a unit test covers it. See Material 3 and Minor 8. |
| outputs not affected by the injector | Met by reading. The track producer's type is protected (`customizeSmartPixels_cff.py:967-968`); the MVA and table producers read BR-GBL labels, which the injector's map does not contain. The configuration test checks it. |
| no MB-sized reference or data file in CMSSW | Met. The diff adds no data file; the payload (27 files, about 27 MB with its closure references) is outside the tree. |
| planted defects only in test code | Met so far: no such key exists. `testPayloads` is a TEST key, not a defect. The planted-defect checks themselves are not written yet. |

## The author's choices

- **MVA columns in the track table's extension:** agreed. The MVA record is 1:1 with the tracks, and an extension
  table is the nano convention for that; a separate table would add an index column and nothing else. Two
  conditions: the dot in two names (Material 5), and a note in the table documentation that the `mva*` and `hw_*`
  columns are absent for a set listed as MVA-absent.
- **The magnetic field from the event setup:** agreed. `TTTrack` has no accessor for its field, and the existing
  refit producer (`L1SmartPixelsTrackProducer.cc:981-982`) and the tracklet producer do the same. Add one check that
  the event-setup field agrees with the payload's `k_bend`, and use the payload's value in `TrackMVA.cc` in place of
  the literal at `:13`.
- **The set number at 15 bits clamping onto "no set":** not agreed as written (Material 6). The clamp hides 15.5 %
  of the reachable sets (measured) behind the "no set" code. Until the width is decided, use an explicit "out of
  range" code and count its use. For the decision, the countable options are: 16 bits (2 reserved bits left, every
  reachable set numbered), or 15 bits with the sets ordered by how often tracks address them and an "out of range"
  code for the rest. I would take 16 bits: it needs no ordering rule that a new sample could invalidate.
- **Trunc scenarios only with `testPayloads`:** the refusal by default is right. Two conditions: the output must
  say so (append "TEST: notruncfloat payload" to the table documentation of such a set), and the proper route must
  work (Material 4).
- **The `makeStreamlinedNano` assumption:** I found no statement of it in the code, the plan or the log, so this is
  what I read. The script is untouched. BR-GBL modules do not read a seedless-refit producer, so the script would
  class them as shared, and they pass its identity check as long as every scenario's configuration carries the same
  BR-GBL modules, which holds because they read the OT tracks and the rec hits. Two gaps:
  - the script has no way to add `@SPBRGBL` (its flavours are fixed in `TIER_FLAVOURS`), so the assumption has
    never been exercised;
  - every scenario's file would then hold the AAAA BR-GBL tables under a name that does not say AAAA.
  It needs one merge run with the tag, and a decision on the name, before it counts as done.

## Is it ready?

- **For the cmsRun closure:** yes, after the seven MATERIAL changes. Do Material 1 and 2 before the MVA part of the
  closure, so that it is run once on the arithmetic that stays. Do Material 5 before any nano file is kept.
- **For the remaining packages:** yes. Minor 1, 2 and 3 first, because the MVA retraining package edits the same
  functions; Minor 4 with the freeze; Minor 6 and 7 before the branch is merged.
- **What I did not check:** nothing was built or run by me, so the statements about `scram b runtests`, ROOT's
  handling of the dotted names and the construction time are read or estimated, not measured. I did not compare the
  C++ with `ALGORITHM.md` stage by stage; the core closure in `PORT_LOG.md` (every stage on 18,884 tracks) covers
  that better than a reading would.
