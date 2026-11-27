# Code review of the SmartPixels CMSSW code before the v2p6 tag

Reviewed: every code file touched by the physicist's SmartPixels commits, at commit d38123cd957 of
`smartpixels-phase3-quant` (92 files: C++, Python, BuildFile and dictionary XML, in
L1Trigger/Phase3SmartPixels, DPGAnalysis/Phase3SmartPixelsNanoAOD, DPGAnalysis/Phase2L1TNanoAOD,
DataFormats/Phase3SmartPixels, SmartPixelsStudies/ClusterAdcNtuple, and one file each in PhysicsTools/NanoAOD,
L1Trigger/L1TTrackMatch and L1Trigger/DemonstratorTools).

Nothing in this document has been applied. The comment cleanup changed comments only; every finding below is a
proposal for the physicist to accept or reject.

- Line numbers are those of the files at d38123cd957, before the comment cleanup.
- Severity: MATERIAL = wrong or fragile; MINOR = convention or maintainability; NIT = cosmetic.
- "Changes outputs" says whether the proposed change would alter what a job writes.
- The findings were read from the code; none was confirmed by running a job. Where a claim rests on something that
  was not checked, the entry says so.

## Summary

| Severity | Findings |
|---|---|
| MATERIAL | 29 |
| MINOR | 107 |
| NIT | 53 |

Of the MATERIAL findings, 14 are C++ that imitates numpy or Python arithmetic, or tests that require
agreement with Python to the last bit. The rest are code that is wrong or fragile.

What to decide for v2p6, in one view:

- **Changes that alter no output** (safe for the tag): validating the track producer's mode and removing `MyProcess`,
  the planted-defect switch and the per-stream end-of-job exceptions; the test-declaration fixes; the hard-coded
  paths; the two broken branches of the compound-corrections script; the boolean scan in `makeSpixConfig.py`
  (alters only a scan that was wrong).
- **Changes that alter outputs at rounding level** (need a new closure or a retraining decision): every removal of
  numpy or Python imitation.
- **One change that alters a stored column for a real reason:** the 8-bit collection of `maxWindowMult`.
- **One string to set at tagging:** `SMARTPIXELS_VERSION = "v2p6pre1"`.

## MATERIAL: C++ that imitates numpy or Python arithmetic

Such code must not exist: the Python prototypes are approximations, and the C++ is the definition.

**1. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsKnn.h:24-33, 55-56, 66-67`**

- Severity: MATERIAL
- Problem: the macros SPX_NO_FP_CONTRACT / SPX_FP_CONTRACT_OFF_BODY switch off floating-point contraction in dist2 and query so that distances equal the Python reference's bit for bit (header comment, lines 12-17).
- Change: delete the macros and their uses; keep the (distance, index) ordering, which is a plain deterministic rule.
- Changes outputs: neighbour choice can change only on exact near-ties (last-bit differences).

**2. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:252-281`**

- Severity: MATERIAL
- Problem: moduleFrame and promptDir compute the CNN inputs in float with contraction off, "as the training did (numpy float32, no fused multiply-add)".
- Change: compute in double with ordinary expressions and cast once to float for the network input; drop SPX_NO_FP_CONTRACT.
- Changes outputs: CNN inputs change at the 1e-7 level; angles change at rounding level.

**3. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:282-285`**

- Severity: MATERIAL
- Problem: roundOrientation imitates numpy.round (std::nearbyint of v*1e6, round-half-even, in double, back to float).
- Change: if rounding of the orientation inputs is wanted, define it in C++ (std::round(v * 1e6) * 1e-6) or remove it and retrain; do not tie it to numpy's tie rule.
- Changes outputs: differs only on exact half-way values.

**4. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:287-296`**

- Severity: MATERIAL
- Problem: emuRespond and emuDiscAlphaKey exist only to evaluate two one-line formulas "contraction-free as numpy".
- Change: inline the formulas at lines 1028 and 1040-1041 and delete both functions.
- Changes outputs: last-bit differences in the emulated angle.

**5. `L1Trigger/Phase3SmartPixels/src/SmartPixelsOutputEmulator.cc:278`**

- Severity: MATERIAL
- Problem: tableAt replaces a NaN prediction by 0 as numpy.nan_to_num does (the original comment says so).
- Change: require a finite predicted cot (the caller already has the projection's ok flag) or return "no entry"; no silent NaN to 0.
- Changes outputs: only for NaN predictions.

**6. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:802-806`**

- Severity: MATERIAL
- Problem: flagCost maps a NaN cost to 0 and an infinite cost to the largest double, the behaviour of numpy.nan_to_num (the unit test at test/testSmartPixelsOutputEmulator.cpp:389-391 repeats it).
- Change: test sg > 0 and finiteness before dividing and define the cost for those cases explicitly.
- Changes outputs: only for zero or non-finite table widths.

**7. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:44-71`**

- Severity: MATERIAL
- Problem: solve4 is a hand-written partial-pivot LU written to follow numpy.linalg.solve (original comment), applied to a symmetric innovation matrix (line 579).
- Change: use ROOT::Math::SMatrix<double,4,4,MatRepSym> with a Cholesky solve (or Invert) as elsewhere in CMSSW tracking code.
- Changes outputs: chi2 values change at rounding level.

**8. `L1Trigger/Phase3SmartPixels/src/SmartPixelsOutputEmulator.cc:84-88`**

- Severity: MATERIAL
- Problem: ptFromBendingAngle builds 3-vectors with a zero third component and sums "(x + y) + z" in a fixed order, the Python dot product's order.
- Change: write the two 2-D dot products directly (a = cos(phi) w0 + sin(phi) w1, b = -sin(phi) w0 + cos(phi) w1).
- Changes outputs: none expected beyond the last bit.

**9. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc:129-142 with DataFormats/Phase3SmartPixels/interface/SmartPixelsNanoPrecision.h:4-17`**

- Severity: MATERIAL
- Problem: the emulator first degrades every input (positions, angles, globalZ) to the mantissa bits the nano stores, so that a Python job reading the nano reproduces its outputs; SmartPixelsOutputEmulator.cc (src):48-50 then hashes the bit pattern of those truncated floats to seed every draw.
- Change: feed the rec hit values as they are and seed the draws from (run, lumi, event, detId, index in the module), as SmartPixelsRecHitProducer already does at lines 181-187; move the precision constants next to the cluster table producer.
- Changes outputs: yes, every quantization-scenario collection changes (different inputs and different draws).

**10. `L1Trigger/Phase3SmartPixels/test/testSmartPixelsRefitV3.cpp:42-45, 48-133 with test/refit_v3_unit_reference.json`**

- Severity: MATERIAL
- Problem: the unit test requires agreement with numbers exported from the Python prototype to 1 ulp (4e-16), and the reference file is committed in the package.
- Change: test the engine against values that follow from its own definition (hand-computable cases, invariants) with physics-sized tolerances; keep any prototype comparison outside CMSSW.
- Changes outputs: none (test only).

**11. `L1Trigger/Phase3SmartPixels/test/testSmartPixelsOutputEmulator.cpp:122-139, 176-199, 357-360`**

- Severity: MATERIAL
- Problem: test cases named "bit-identical to emulate.py" compare hashes, uniforms and table values with == against Python exports; lines 176-199 test only NanoAOD's rounding and a float left-to-right sum, no code of this package; lines 367-400 re-implement Engine::flagCost inside the test instead of calling it. Every case is skipped unless SMARTPIXELS_Q_UNITREF is set, so the default unit-test run checks nothing.
- Change: keep the self-contained cases (quantizer boundaries, the cap, range groups) with inputs built in the test; drop the Python-parity cases.
- Changes outputs: none (test only).

**12. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackHeadsTableProducer.cc:126-142`**

- Severity: MATERIAL
- Problem: `nmissInterior` returns 7 when none of the lowest 7 bits is set, solely to reproduce what the Python reference's argmax gives on an all-zero pattern (orig comment line 136). C++ imitating a numpy quirk.
- Change: define the quantity physically (no bit set: 0 interior misses, or a missing value), change the Python definition to match, retrain.
- Changes outputs: yes, model input 5 for tracks with an empty low hit pattern, hence the head columns of those tracks.

**13. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackHeadsTableProducer.cc:369-552 (and header comment 1-23)`**

- Severity: MATERIAL
- Problem: the producer rebuilds the model inputs from other nano FlatTables (stored, mantissa-reduced values) so that they equal the Python training inputs "bit for bit in float32": float left-to-right sums (457, 466-468, 493-495), "largest after removing one occurrence of the maximum" (474-479), `x[27] = kMissing` for the hitsum definition (437), hard-coded input positions 24-27, 38-50. The whole module exists to imitate the Python feature code.
- Change: compute the inputs from the EDM products (TTTrack, refit sidecar) in a producer upstream of the nano, store the outputs in an EDM product, and let a plain table write them; the Python then reads these columns instead of being imitated.
- Changes outputs: yes (last-bit differences in the inputs, so head values change; retraining or a tolerance closure needed).

**14. `DPGAnalysis/Phase3SmartPixelsNanoAOD/interface/SmartPixelsHitAggregates.h:28-61`**

- Severity: MATERIAL
- Problem: `hitAggregates` rounds each chi2 increment to 12 mantissa bits (`kStoredChi2Bits`, coupled by hand to the `bits(12)` of L1SmartPixelsRefitTableProducer.cc:343-346) and sums in float in visit order, to reproduce what Python computes from the stored refit-hit table. Imitation of the nano/Python arithmetic in C++; the two constants are not tied together in code.
- Change: aggregate the unrounded increments (double), drop the rounding; if the stored precision must be shared, take it from one constant used by both files.
- Changes outputs: yes, the ten spixHit*/spixChi2Inc*TotHitSum columns at rounding level.

Related, rated MINOR because it copies an integer definition and not a floating-point quirk: `twosComplement` and `nlaymissInterior` in `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc` (lines 174-194, 2604-2616), listed under MINOR below.

## MATERIAL: wrong or fragile

**15. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1459-1781 (and 744, 2850)`**

- Severity: MATERIAL
- Problem: smartPixelsEmulatorMode is never validated. produce() handles passthrough, passthroughFloat, passthroughHW, trackingParticleTruth, correctionlibRegression and seedlessRefit only; "correctionlibTPToySmear" is advertised in the setComment and loads its payloads in the constructor (744-756) but has no branch, and neither has any misspelt mode. For such a mode no track is pushed, line 2730 then calls outputTracks->back() on an empty or stale vector (undefined behaviour / wrong track in the summary), and the job only stops at the track-count check at 2815.
- Change: validate the mode in the constructor (throw cms::Exception("Configuration")); delete the correctionlibTPToySmear payload loading and its mention, or implement the branch.
- Changes outputs: no for the working modes; a misconfigured job fails at construction instead of mid-event.

**16. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:809, 2953 (implemented in L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:618-1024, L1Trigger/Phase3SmartPixels/interface/SmartPixelsRefitV3.h:240)`**

- Severity: MATERIAL
- Problem: the production refit carries a "knownBad" configuration string that deliberately plants defects in the algorithm (ten string comparisons inside the fit: window_3sigma, r_lookup_swapped, disc_scale_1, ...), plus closureDumpFile, both labelled TEST ONLY. A typo-free string in a production config silently changes the physics, and the fit pays string comparisons per track.
- Change: remove knownBad from Config, the producer and customizeSmartPixels_cff.py; if the planted-defect closure is still wanted, build the defects into the test program only.
- Changes outputs: no with knownBad = "" (every preset).

**17. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:943-947`**

- Severity: MATERIAL
- Problem: an invalid MyProcess makes produce() log and return without putting any of the declared products, on every event; the consumers then fail with ProductNotFound far from the cause. MyProcess is otherwise unused.
- Change: remove the MyProcess parameter (and the check); if it must stay, validate it in the constructor.
- Changes outputs: no.

**18. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:908-936`**

- Severity: MATERIAL
- Problem: endStream() throws when one stream saw tracks but no truth-matched track (or only zero-covariance tracks). The counters are per stream, so a multi-stream job in which one stream processed a single low-multiplicity event (particle gun, few-event test) aborts at the end although the job as a whole is fine.
- Change: accumulate the counters in a RunSummaryCache/GlobalCache (std::atomic) and test them once in globalEndJob / globalEndRunSummary, or downgrade to a LogWarning.
- Changes outputs: no.

**19. `L1Trigger/Phase3SmartPixels/test/BuildFile.xml:10-14 with test/refitV3NanoClosure.cpp:84-88`**

- Severity: MATERIAL
- Problem: refitV3NanoClosure is declared as a test `<bin>` without NO_TESTRUN; `scram b runtests` runs it with no arguments and it returns 2 (usage). I did not run it; the parent's test step will show it.
- Change: move it to bin/ (or add `<flags NO_TESTRUN="1"/>`), or remove it from CMSSW since it is a prototype-comparison tool.
- Changes outputs: none.

**20. `L1Trigger/Phase3SmartPixels/test/makeSpixConfig.py:434`**

- Severity: MATERIAL
- Problem: `--scan` converts each value with `REFIT_AXES[key](v)`; for the boolean axis `applyProcessNoise` this is `bool("False")`, which is True, so `--scan applyProcessNoise=True,False` emits two identical configurations. The `--set` path already avoids this with `_tobool` (line 407-414).
- Change: move `_tobool` and the conversion into one helper used by both `parse_kv` and the scan loop.
- Changes outputs: yes, only for a boolean scan (the False configuration becomes really False); nothing else changes.

**21. `L1Trigger/Phase3SmartPixels/test/testQuantScenariosConfig.py:113`**

- Severity: MATERIAL
- Problem: hard-coded development-container path `quantHeadsDir='/work/quant_dev/heads'`. The test cannot run elsewhere, and the line matches the `LOCAL_PATHS` pattern of testConfigHygiene.py (checked by applying the pattern to the exported files: this is the only hit in the four scanned packages), so the declared scram unit test testConfigHygiene is expected to fail at this commit.
- Change: take the heads directory from an environment variable or an argument and skip the heads checks when it is absent.
- Changes outputs: no.

**22. `SmartPixelsStudies/ClusterAdcNtuple/test/runClusterAdcNtuple_cfg.py:15,29,55-56`**

- Severity: MATERIAL
- Problem: input directory `/host_volumes/WDMac/...`, output `/work/clusterntuple/test5.root` and both payloads `/work/spxsmoke/...` are hard-coded laptop paths; the configuration runs on one machine only. The package is also outside the PACKAGES list of testConfigHygiene.py (line 16), so nothing reports it.
- Change: use `inputFiles`/`outputFile` of VarParsing without local defaults, register the two payload paths as options (default: the payload in L1Trigger/Phase3SmartPixels/data), and add the package to the hygiene test.
- Changes outputs: no (same job when the same files are passed).

**23. `L1Trigger/Phase3SmartPixels/python/smartPixelsBuildCompoundCorrections.py:96`**

- Severity: MATERIAL
- Problem: `unfolded_abs_eta` is an undefined name (the argument is `unfold_abs_eta`): any 1D binning with integer content raises NameError. Float content of a 1D binning falls to line 133 and raises NotImplementedError, so the 1D branch (lines 95-101) cannot work for any real input.
- Change: fix the name and test `isinstance(x, (int, float))`, or delete the 1D branch if only nested binnings are supported.
- Changes outputs: no for the inputs that work today.

**24. `L1Trigger/Phase3SmartPixels/python/smartPixelsBuildCompoundCorrections.py:333-345`**

- Severity: MATERIAL
- Problem: in `--validation_plots`, the phi check is unreachable (line 333 repeats `startswith("z0")` instead of `"phi"`), and for every `*_difference` correction the histogram `h` is not filled (line 337 is commented out) while line 345 plots `h`: the page shows the previous correction's histogram under the new title, or raises NameError if a difference correction comes first.
- Change: `elif tname.startswith("phi")`, and `continue` after the difference check (no plot).
- Changes outputs: validation PDF only.

**25. `L1Trigger/Phase3SmartPixels/python/runJetNTuple_withSmartPixelsInjected.py:64`**

- Severity: MATERIAL
- Problem: hard-coded EOS input (`root://cmseos.fnal.gov//eos/uscms/store/group/lpcsmartpixelscms/.../251030_203121/...`), set unconditionally (also line 188), with era Phase2C17I13M9, geometry D110 and global tag 141X_mcRun4_realistic_v3 (lines 56, 75-76, 89): a configuration of an older release line that this branch (D121, Phase2C22I13M9) cannot run on its own inputs. Same era/geometry/tag in runInputs151X_withAllSmartPixelsCollections.py:8-17.
- Change: delete both files from the branch (they stay in the history), or move them to test/ with `inputFiles` from VarParsing and the current era.
- Changes outputs: no (not used by any other file in the exported tree).

**26. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackHeadsTableProducer.cc:448-497 vs DPGAnalysis/Phase3SmartPixelsNanoAOD/interface/SmartPixelsHitAggregates.h:28-61`**

- Severity: MATERIAL
- Problem: the same seven aggregates and three totals are implemented twice with different algorithms (running max1/max2 vs `nth_element`; table columns vs sidecar records). The two must agree exactly for the slim and full forms to give the same heads, and nothing checks it.
- Change: one implementation, called from both places.
- Changes outputs: no if the two already agree.

**27. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsRefitTableProducer.cc:102 and 380`**

- Severity: MATERIAL
- Problem: `maxWindowMult` is collected in a `std::vector<uint8_t>` but the sidecar field is `uint16_t` (SmartPixelsRefitSidecar.h:137) and the column is written as `uint16_t`: values above 255 wrap silently.
- Change: declare the vector `std::vector<uint16_t>`.
- Changes outputs: yes, spixMaxWindowMult for tracks with a window multiplicity above 255 (and model input 19 through it).

**28. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:39`**

- Severity: MATERIAL
- Problem: `SMARTPIXELS_VERSION = "v2p6pre1"` is what every nano made from the tag would carry in nanoMetadata.
- Change: set it to the tagged version in the commit that is tagged.
- Changes outputs: the nanoMetadata smartPixelsVersion string only.

**29. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TTTrackFlatTableProducer.cc:46-59`**

- Severity: MATERIAL
- Problem: the covariance columns re-run the base class's object selection by copying its private rule (`skipNonExistingSrc_`, `singleton_`, `cut_`, `maxLen_`). If SimpleFlatTableProducer changes its selection, the covariance columns shift against the table with no error.
- Change: at least throw when `rows.size() != out->size()`; better, add a hook in the base (or accessors on TTTrack usable from `variables`) so the selection is not duplicated.
- Changes outputs: no.

## MINOR

### DPGAnalysis/Phase2L1TNanoAOD

**30. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TrackingParticleTableProducer.cc:138-151 and L1TrackTruthTableProducer.cc:121-135`**

- Severity: MINOR
- Problem: the same propagation to the point of closest approach is written twice (the comment at 139 says so).
- Change: one inline helper in DPGAnalysis/Phase2L1TNanoAOD/interface.
- Changes outputs: no.

**31. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1JetCandLinkTableProducer.cc:128-151 and L1PFCandTrackTruthTableProducer.cc:60-71`**

- Severity: MINOR
- Problem: the PFTrack-product availability probe and candidate -> track resolution are duplicated.
- Change: one helper in DPGAnalysis/Phase2L1TNanoAOD/interface.
- Changes outputs: no.

**32. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TrackTruthTableProducer.cc:146-147 and 157-158`**

- Severity: MINOR
- Problem: `tpPt`/`tp_pt` and `tpEta`/`tp_eta` are the same vectors written twice under two names; the `tp_pt` doc ("-999 if unmatched via tp_d0 gate") does not match its default of -1.
- Change: correct the doc now; removing a duplicate changes the table schema and is the physicist's call.
- Changes outputs: doc string (branch title) only for the correction.

**33. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TrackingParticleTableProducer.cc:322-329`**

- Severity: MINOR
- Problem: hand-written b/c-hadron test on the PDG id.
- Change: use `CandMCTagUtils::hasBottom`/`hasCharm` (PhysicsTools/JetMCUtils) or `HepPDT::ParticleID`.
- Changes outputs: possibly, for exotic ids; compare genFromB/genFromC on one file first.

**34. `DPGAnalysis/Phase2L1TNanoAOD/interface/L1TPRowLink.h (file name, exception category at 44, `tpIdxOfKey`'s `rowMap`), and the `tpRowMap` parameter of five producers`**

- Severity: MINOR
- Problem: "Row" in names; the physicist's term is "index".
- Change: rename to L1TPIndexLink.h / `tpIndexMap`.
- Changes outputs: no (parameter names change the configuration, not the files). The many doc strings that say "row" are branch titles: changing them changes the files' titles and anything that screens columns by title.

### DPGAnalysis/Phase3SmartPixelsNanoAOD

**35. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsAllStubTableProducer.cc:78, L1SmartPixelsDTCStubTableProducer.cc:45, L1SmartPixelsRefitTableProducer.cc:49, L1SmartPixelsClusterTableProducer.cc:116; DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TrackingParticleTableProducer.cc:79, L1TrackTruthTableProducer.cc:48, L1JetCandLinkTableProducer.cc:29, L1PFCandTrackTruthTableProducer.cc:19, L1PFCandClusterLinkTableProducer.cc:19`**

- Severity: MINOR
- Problem: `edm::stream::EDProducer<>` with no per-stream state (the cluster table has one flag, next finding). The other six producers of the package are already `edm::global::EDProducer<>`.
- Change: make them global, `produce(edm::StreamID, edm::Event&, const edm::EventSetup&) const`.
- Changes outputs: no.

**36. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsClusterTableProducer.cc:144-153, 425`**

- Severity: MINOR
- Problem: the module reads the rec-hit producer's ParameterSet through the provenance and process history in `produce` to compare `discScope`/`maxLayer`, with a mutable `scopeChecked_` member. Fragile: it throws if the upstream parameters are renamed, and it ties the table to how the rec hits were configured rather than to what they contain. The following check (154-158, every rec hit inside the table scope) already covers one direction.
- Change: drop the provenance read and rely on the content check, or carry the scope in the rec-hit product.
- Changes outputs: no.

**37. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsClusterTableProducer.cc:214-222, 383-388`**

- Severity: MINOR
- Problem: a geometry self-test (global direction rotated back to the module frame) runs for every cluster of every event and aborts the job. It is a unit test living in a table producer.
- Change: move it to a test of `smartpixels::toGlobalDirection` in L1Trigger/Phase3SmartPixels/test.
- Changes outputs: no.

**38. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsClusterTableProducer.cc:128, 402-403, 423; L1SmartPixelsRefitTableProducer.cc:61, 451-452, 471; L1SmartPixelsTrackHeadsTableProducer.cc:268, 543-550, 574; L1SmartPixelsDTCStubTableProducer.cc:51, 136-137`**

- Severity: MINOR
- Problem: test-only switches (`closurePrecision`, `writeFeatures`, `withPositions`) in production modules; the flavours config even has to refuse one of them (Flavours_cff.py:816-818).
- Change: remove them, or move the test outputs to a separate test module.
- Changes outputs: no with the defaults.

**39. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsRefitTableProducer.cc:102-460`**

- Severity: MINOR
- Problem: about 80 columns are handled by three hand-written lists each (vector declaration, push_back, addColumn). The uint8/uint16 error above comes from this.
- Change: one table of {name, accessor, doc, bits} per table, filled by a loop.
- Changes outputs: no.

**40. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsOTTrackLinkTableProducer.cc:45-54`**

- Severity: MINOR
- Problem: `kTruthColumns` repeats the column names, types and unmatched defaults of DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TrackTruthTableProducer.cc:76-88 and 141-180 by hand.
- Change: declare the list once in a P2 interface header used by both.
- Changes outputs: no.

**41. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackHeadsTableProducer.cc:73`**

- Severity: MINOR
- Problem: the truth guard looks for the substring "TRUTH" in a column's doc string. It protects only columns whose doc happens to contain that word in capitals.
- Change: keep an explicit list of allowed input columns (the code already names every column it reads) and drop the substring test, or mark truth columns structurally (a name prefix).
- Changes outputs: no.

**42. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackHeadsTableProducer.cc:144-148, 278, 314, 353, 557`**

- Severity: MINOR
- Problem: model and manifest files are plain strings resolved by `std::filesystem::exists` with a FileInPath fallback; each model file is opened three times (md5, shape, conifer) and the md5 check is written twice (315-332, 354-362).
- Change: `edm::FileInPath` parameters, one loader function.
- Changes outputs: no.

**43. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsClusterTableProducer.cc:287-317, 341-349, 379-381; L1SmartPixelsRefitTableProducer.cc:299-303, 313-316, 352-354, 372, 407-409, 418, 426; L1SmartPixelsAllStubTableProducer.cc:246-250; L1SmartPixelsOTTrackLinkTableProducer.cc:124`**

- Severity: MINOR
- Problem: column doc strings carry narrative, measured numbers, capitals for emphasis, and internal terms ("class C / class T", "refit v3", "v2", "the replay's calibrated arm", "otlink", "RETIRED", "trackmva.hit_aggregates"). Not touched in the comment pass because they are branch titles.
- Change: rewrite as one plain sentence each.
- Changes outputs: yes, branch titles; check the truth-screening tools that read titles.

**44. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/BuildFile.xml`**

- Severity: MINOR
- Problem: unused: hepmc, DataFormats/SiPixelDetId, DataFormats/SiPixelDigi, DataFormats/TrackerRecHit2D, SimDataFormats/EncodedEventId, SimDataFormats/Track, SimDataFormats/TrackerDigiSimLink. Missing although included directly: DataFormats/Phase3SmartPixels, DataFormats/Math (libminifloat), json (nlohmann).
- Change: fix the list.
- Changes outputs: no.

**45. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsClusterTableProducer.cc:87, 90, 99, 102-103, 108`**

- Severity: MINOR
- Problem: unused includes (DetSetVector.h, PixelDigi.h, SmartPixelsParentMap.h, SimTrackContainer.h, PixelDigiSimLink.h, `<map>`).
- Change: remove.
- Changes outputs: no.

**46. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:159, 991, 1126`**

- Severity: MINOR
- Problem: private framework attributes (`Task._collection`, `Schedule._tasks`).
- Change: `Task.contains()` (already used at l1tPh3SmartPixelsNano_cff.py:330) and the public schedule interface.
- Changes outputs: no.

**47. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:163, 320, 546, 600-601, 714-715`**

- Severity: MINOR
- Problem: imports of underscore-private functions of L1Trigger.Phase3SmartPixels.customizeSmartPixels_cff.
- Change: make those functions public, or move the shared logic to one module.
- Changes outputs: no.

**48. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:1129-1133`**

- Severity: MINOR
- Problem: the configuration parses `sys.argv` for the cmsDriver NANO specification to build an error message.
- Change: build the message from the recorded add-ons only.
- Changes outputs: no.

**49. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:56-64, 108-109, 576, 1121`**

- Severity: MINOR
- Problem: the composition record is a `cms.PSet` subclass that overrides `insertInto` to validate, and also carries plain Python attributes (`_physNeedsMiniAOD`, `_inputHasMiniAOD`) that are not parameters.
- Change: keep the record as a plain Python object on the process and validate in one explicit final customisation.
- Changes outputs: the smartPixelsNano PSet would leave the process description (provenance only).

**50. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:799-926`**

- Severity: MINOR
- Problem: `_configureQuantTrackSets` is one 130-line function with two nested helpers.
- Change: split per track set.
- Changes outputs: no.

**51. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNano_cff.py:33-81, 124-158, 190-224, 499-540`**

- Severity: MINOR
- Problem: the older `addPh3L1SmartPixels*` helpers build the same tables as the flavours' `_configure*` functions by a second route.
- Change: keep one route.
- Changes outputs: no.

**52. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNano_cff.py docstrings at 281-306, 355-375, 395-415 (trimmed to one sentence each in the comment pass)`**

- Severity: MINOR
- Problem: they held the only description of which stock modules are rebuilt and under which condition the rebuilt pruned collection equals the stored one.
- Change: move that text to the package README.
- Changes outputs: no.

### DataFormats/Phase3SmartPixels

**53. `DataFormats/Phase3SmartPixels/interface/SmartPixelsFrames.h (whole file) and interface/SmartPixelsNanoPrecision.h`**

- Severity: MINOR
- Problem: algorithm helpers (frame conversion with numerical Jacobian, closure check, precision constants) sit in a DataFormats package, which should hold persistent classes only.
- Change: move both to L1Trigger/Phase3SmartPixels/interface.
- Changes outputs: none.

**54. `DataFormats/Phase3SmartPixels/interface/SmartPixelsFrames.h:41-48`**

- Severity: MINOR
- Problem: dPhiWrap re-implements reco::deltaPhi (DataFormats/Math/interface/deltaPhi.h).
- Change: use reco::deltaPhi.
- Changes outputs: none (the value at exactly +-pi may differ in sign).

### L1Trigger/DemonstratorTools

**55. `L1Trigger/DemonstratorTools/plugins/GTTFileReader.cc:136-139`**

- Severity: MINOR
- Problem: a local build fix in an upstream package (default-constructed track after the word-based TTTrack constructor was removed upstream) is carried on the SmartPixels branch.
- Change: drop it when the branch is rebased onto a release that fixes the reader, or propose it upstream; do not let it travel inside a SmartPixels tag unnoticed.
- Changes outputs: no.

### L1Trigger/Phase3SmartPixels

**56. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:174-194, 2604-2616`**

- Severity: MINOR
- Problem: twosComplement and nlaymissInterior re-implement, in the plugin, the track-word decoding "exactly as ngtagger-train/train/trkquality.py does". This is integer bit decoding, not an imitation of numpy float arithmetic, but it is a C++ copy of a Python helper that has to be kept in step by hand.
- Change: use the signed TTTrack_TrackWord accessors and hph::HitPatternHelper (already constructed at 1236) if they give the same values (not checked here), or move the two helpers next to the BDT feature definition with a unit test.
- Changes outputs: no if the values are identical (to be checked for the interior-missing count).

**57. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1101-1202`**

- Severity: MINOR
- Problem: the whole "loop over L1 stubs" block computes only local variables that are printed in DebugMode; with DebugMode off it still loops over every geometry det and stub on every event (find, dynamic_cast, truth lookups).
- Change: delete the block (and the L1StubInputTag / MCTruthStubInputTag consumes if nothing else needs them).
- Changes outputs: no.

**58. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:220-333, 495-531, 2726-2800`**

- Severity: MINOR
- Problem: the track-resolution summary: a RunSummaryCache of std::map<std::string, std::map<int, double>> spelled out three times (224-273, 495-531 and the string keys again at 2732-2795; the member copy lacks the hw_eta/hw_phi keys, which operator[] then creates), about 50 string-keyed map lookups and two TTTrack copies (2729-2730) per matched track, printed with std::cout (286-328). initializeGlobalCache (220-222) is dead: the class declares no GlobalCache.
- Change: remove the summary from the producer (the nano tables carry the same information), or reduce it to a small struct of counters reported through edm::LogInfo.
- Changes outputs: no (stdout only).

**59. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1217-1452`**

- Severity: MINOR
- Problem: about forty tmp_trk_* / tmp_matchtp_* locals (hit-pattern expansion with pow(10, i), chi2 per dof, dhits/lhits, seed, sectors, the `if (true)` stub loop at 1304-1334, myFake, matched/unmatched counters) are computed for every track and used only in debug printouts.
- Change: delete everything not consumed by a mode branch (kept: my_tp, tmp_trk_d0, tmp_matchtp_pt/eta/phi/z0/d0, tp_track_match).
- Changes outputs: no.

**60. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1466-1479, 1507-1520, 1550-1563, 1620-1633`**

- Severity: MINOR
- Problem: the same 13-argument "copy the input track through the float constructor" block appears four times, followed four times by the same three setters.
- Change: one local helper `L1Track floatCopy(const L1Track&, double bField)`.
- Changes outputs: no.

**61. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:347, 352, 474, 483, 494, 411-413, 376`**

- Severity: MINOR
- Problem: dead members and parameters: `config` (copy of the ParameterSet, never read), L1Tk_minNStub (read, never used), ttClusterToken_ and TrackingVertexToken_ (never initialised or used), tp_track_match_set_ (only inserted into), seedlessRefitPixelavAngleSet_ / seedlessRefitSmarthitFakeSet_ / seedlessRefitSmarthitTrueSet_ (paths resolved, payloads never loaded; the first one's description said "REQUIRED"), seedlessRefitGainMode ("lut" only throws).
- Change: remove them from the class, fillDescriptions and the customisation.
- Changes outputs: no (the ParameterSet hash of the module changes).

**62. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:434, 443-451, 494-495`**

- Severity: MINOR
- Problem: `mutable` on members of a stream module whose produce() is non-const; only endRunSummary (const) needs it for track_summary_.
- Change: drop `mutable` (all of it once the summary goes).
- Changes outputs: no.

**63. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:153-154`**

- Severity: MINOR
- Problem: `using namespace std; using namespace edm;` at file scope, and the file then mixes qualified and unqualified names.
- Change: remove both and qualify.
- Changes outputs: no.

**64. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1436`**

- Severity: MINOR
- Problem: `static double pi = M_PI;` a non-const function-local static in a stream module (flagged by the CMS static analyzer).
- Change: use M_PI or `constexpr`.
- Changes outputs: no.

**65. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:543-571`**

- Severity: MINOR
- Problem: members assigned in the constructor body, InputTags stored as members only to build tokens, tokens and ES tokens non-const; upstream style is initializer-list construction of const tokens, `edm::ESGetToken` + `iSetup.getData()` instead of ESHandle (977-988), and `iEvent.get(token)` or `edm::Handle` without the unused handles.
- Change: as stated.
- Changes outputs: no.

**66. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:954-967, 2852`**

- Severity: MINOR
- Problem: every mode, passthrough included, consumes the MC-truth association maps and resolves the correctionlib FileInPath (no default, so each config must supply an existing file even when the mode does not read it).
- Change: consume truth and resolve the correctionlib file only in the modes that use them (add a default or make the parameter optional).
- Changes outputs: no.

**67. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1781-2724`**

- Severity: MINOR
- Problem: the seedlessRefit branch is about 950 lines inside the per-track loop of produce(), with six lambdas capturing everything by reference and two complete refit paths (v2 inline, v3 through SmartPixelsRefitV3).
- Change: move the v2 refit into a class in src/ beside SmartPixelsRefitV3 with the same call shape, and let produce() only convert inputs and fill the sidecar; or retire v2 if v3 supersedes it.
- Changes outputs: no.

**68. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1898-1913 and 2223-2241`**

- Severity: MINOR
- Problem: the one-sided numerical Jacobian (same step sizes, same retry rule) is written twice, once for the OT projection and once for the update.
- Change: one function returning H[4][5] for a state.
- Changes outputs: no.

**69. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:844-906, 2954`**

- Severity: MINOR
- Problem: writeV3Dump: a 60-line hand-formatted JSON writer and a per-stream std::ofstream inside the producer, for a closure test only.
- Change: move to the test area (the engine already returns TrackResult), or write with nlohmann::json, which the file already includes.
- Changes outputs: no.

**70. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:2850`**

- Severity: MINOR
- Problem: the setComment of smartPixelsEmulatorMode does not list seedlessRefit and lists correctionlibTPToySmear, which is not implemented. Left untouched in the comment pass because it needs the decision above.
- Change: list the implemented modes.
- Changes outputs: no.

**71. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1664 (comment removed in the cleanup) and 1342-1359`**

- Severity: MINOR
- Problem: tp_track_match uses bits 0, 2, 3, 4 for unknown / loosely genuine / genuine / combinatoric, while the correctionlib input was documented as bits 0-3 and bit 1 is "reserved".
- Change: an enum with the four flags, used here and in the summary keys.
- Changes outputs: no.

**72. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:1530`**

- Severity: MINOR
- Problem: `track.trackWord_ = ...` writes a data member of TTTrack_TrackWord directly from a plugin.
- Change: go through the public TTTrack_TrackWord interface (setTrackWord) so the producer does not depend on member visibility (the accessibility of trackWord_ in this fork was not checked here).
- Changes outputs: no.

**73. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsRefitSidecar.h (whole file) with L1Trigger/Phase3SmartPixels/src/classes_def.xml`**

- Severity: MINOR
- Problem: a persistent EDM product (dictionary, ClassVersion) is defined in an L1Trigger package although DataFormats/Phase3SmartPixels exists; classes_def.xml also carries a 20-line history comment.
- Change: move the three structs and their dictionary to DataFormats/Phase3SmartPixels; keep only the ClassVersion lines.
- Changes outputs: no (same class names and checksums).

**74. `L1Trigger/Phase3SmartPixels/src/SmartPixelsHelixProjector.cc:111-129, 189-217; 140-146, 221-228, 263-269, 303-314`**

- Severity: MINOR
- Problem: the helix-to-cylinder intersection is written twice (pathToSurface, crossLayer) and the helix point at arc length s four times.
- Change: private helpers `double arcToRadius(const HelixParams&, double r)` and `helixAt(s)` used by all four.
- Changes outputs: no.

**75. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsParentMap.h:30, 50; L1Trigger/Phase3SmartPixels/interface/SmartPixelsOTClusterTruth.h; L1Trigger/Phase3SmartPixels/interface/SmartPixelsTpHelix.h with L1Trigger/Phase3SmartPixels/BuildFile.xml`**

- Severity: MINOR
- Problem: interface headers include SimDataFormats/TrackingAnalysis, SimDataFormats/Track, SimDataFormats/Associations, DataFormats/L1TrackTrigger and DataFormats/Math, none of which is in the package BuildFile (only the plugins BuildFile lists them); SmartPixelsParentMap.h uses std::vector without <vector>.
- Change: add the `<use>` lines to L1Trigger/Phase3SmartPixels/BuildFile.xml and the include.
- Changes outputs: no.

**76. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsClusterCensusAnalyzer.cc:177-217, L1Trigger/Phase3SmartPixels/plugins/SmartPixelsPayloadAnalyzer.cc:360-370 (also SmartPixelsRecHitProducer.cc:588 and SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:452)`**

- Severity: MINOR
- Problem: the "highest-fraction simlink per channel" map and the dominant-charge-contributor search are copied into four plugins; the census header says the copy is deliberate.
- Change: one helper in L1Trigger/Phase3SmartPixels/interface (next to SmartPixelsParentMap.h), or let the census read SmartPixelsRecHitTruth, which already stores the dominant TP and its charge share.
- Changes outputs: no.

**77. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsPayloadAnalyzer.cc:287, 450-451`**

- Severity: MINOR
- Problem: std::cout with std::endl on every event.
- Change: LogDebug / edm::LogVerbatim under the debug flag.
- Changes outputs: no (stdout only).

**78. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsPayloadAnalyzer.cc:131, 192-193, 462 and 281, 323`**

- Severity: MINOR
- Problem: simVertexToken_ is consumed and never read (the job needlessly requires the SimVertex collection); bz0 is computed per event and discarded with `(void)bz0`.
- Change: remove both and the simVertexInputTag parameter.
- Changes outputs: no.

**79. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsPayloadAnalyzer.cc:379-380`**

- Severity: MINOR
- Problem: digis beyond kMaxWinDigis = 256 are dropped silently (break), so nWinDigi saturates without a flag in the tree.
- Change: std::vector branches, or a truncation flag branch.
- Changes outputs: yes with vectors (branch type); a flag adds one branch.

**80. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsClusterCensusAnalyzer.cc:254, 269`**

- Severity: MINOR
- Problem: `dummy` array declared and voided, never used.
- Change: delete.
- Changes outputs: no.

**81. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsClusterCensusAnalyzer.cc:339, L1Trigger/Phase3SmartPixels/plugins/SmartPixelsPayloadAnalyzer.cc:472 with L1Trigger/Phase3SmartPixels/python/smartPixelsClusterCensusAnalyzer_cfi.py, L1Trigger/Phase3SmartPixels/python/smartPixelsPayloadAnalyzer_cfi.py, L1Trigger/Phase3SmartPixels/python/l1tSmartPixelsTrackProducer_cfi.py`**

- Severity: MINOR
- Problem: fillDescriptions already generates smartPixelsClusterCensusAnalyzer_cfi and smartPixelsPayloadAnalyzer_cfi; the hand-written files of the same name in python/ shadow them and repeat the defaults. The hand-written l1tSmartPixelsTrackProducer_cfi.py repeats the track producer's defaults with a different outputCollectionName ("Level1TTTracks" vs "Level1TTTracksEmulation" in fillDescriptions).
- Change: delete the hand-written cfi files and import the generated ones (clone where a value differs).
- Changes outputs: no if the clones keep today's values.

**82. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:309-314`**

- Severity: MINOR
- Problem: visitPlan orders surfaces with sentinel keys (+-1e9 + surface) and a stable sort followed by a reversal, which reproduces a Python argsort-then-reverse order for surfaces the helix does not reach.
- Change: sort explicitly on (reached, path length, surface) in the wanted direction.
- Changes outputs: none if the same order is written out.

**83. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc:325 and test/testSmartPixelsOutputEmulator.cpp:33`**

- Severity: MINOR
- Problem: the default payloadManifest is data/smartpixels_outputs/v1/manifest.json, a folder that is not among the files of the SmartPixels commits (the test says it lives in an external data area). The module's default configuration therefore fails at construction unless that area is on the search path. Not verified against the main area.
- Change: say so in the parameter comment, or give no default.
- Changes outputs: none.

**84. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:1031`**

- Severity: MINOR
- Problem: the drawn neighbour index is taken modulo emuDumpK, not the number of neighbours returned; a library with fewer than emuDumpK entries reads past the end of nbr.
- Change: use nbr.size() and throw at setup if the library is smaller than emuDumpK.
- Changes outputs: none for the present library.

**85. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsRefitV3.h:327-330 and interface/SmartPixelsOutputEmulator.h:180`**

- Severity: MINOR
- Problem: Engine and Emulator store references to Config / Payloads / Geometry / Payload passed to the constructor; a temporary argument leaves them dangling.
- Change: hold Config by value and document (or enforce with pointers) the lifetime of the others.
- Changes outputs: none.

**86. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc:103-109`**

- Severity: MINOR
- Problem: the module reads the upstream producer's ParameterSet through provenance and throws unless its angleSource is "emu". This ties the module to another module's parameter name and breaks on merged or re-processed input.
- Change: carry what is needed in the data (a flag on the rec hits or their truth) or drop the check.
- Changes outputs: none.

**87. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc:71, 102`**

- Severity: MINOR
- Problem: the geometry check runs once per job through std::call_once inside produce; a geometry record that changes between runs is not re-checked.
- Change: edm::global::EDProducer<edm::RunCache<...>> or an edm::ESWatcher-style check in globalBeginRun.
- Changes outputs: none.

**88. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc:93, 157-162, 274`**

- Severity: MINOR
- Problem: the range groups travel as a bare std::vector<uint16_t> that must stay aligned by hand with the DetSetVector of rec hits.
- Change: store the range group in SmartPixelsRecHit (it has spare flag space) or use an edm::ValueMap.
- Changes outputs: product layout only.

**89. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:618, 649, 704, 726, 755, 759, 817-818, 1014, 1024, 1035, 1141, 1145 and interface/SmartPixelsRefitV3.h:240, 115`**

- Severity: MINOR
- Problem: "knownBad" planted defects (string compares, several per candidate cluster) and the oneSided Jacobian option live in the production engine and are reachable from the module configuration (customizeSmartPixels_cff.py:194, 376).
- Change: remove knownBad and oneSided from the engine and the configuration; a test that needs a wrong variant builds it in the test.
- Changes outputs: none for production settings.

**90. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:473-474, 393, 402, 496 and plugins/SmartPixelsOutputEmulator.cc:82, 325`**

- Severity: MINOR
- Problem: file parameters are std::string converted with edm::FileInPath by hand.
- Change: declare them as edm::FileInPath in fillDescriptions (an optional parameter where "empty" is allowed).
- Changes outputs: none (configuration type changes).

**91. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:158-190 and src/SmartPixelsOutputEmulator.cc:39-57`**

- Severity: MINOR
- Problem: per-cluster random numbers come from three private splitmix64 hash functions instead of the RandomNumberGenerator service. If hash-based draws are kept on purpose (independence of job splitting), there should be one implementation in one header.
- Change: one shared helper in interface/, used by both producers.
- Changes outputs: none if the constants are kept.

**92. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:308, 313-315, 391, 425-427, 450-455, 562, 683-687, 785, 862-865, 878, 948, 956, 999, 1027-1030, 1080-1085`**

- Severity: MINOR
- Problem: the producer times itself with std::chrono around every step, including two clock reads per cluster, and prints a table at end of job.
- Change: remove; use the Timing or FastTimerService when timing is needed.
- Changes outputs: none.

**93. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:356-359, 524-536, 797-798, 1136-1139`**

- Severity: MINOR
- Problem: kAlpha, kBeta and kMode are parameters that accept only the value 1 (anything else throws "not ported yet"), and the constants are written into every event as the product "angleKnob".
- Change: remove the three parameters and the product until the feature exists; a configuration value does not belong in the event.
- Changes outputs: one product less (the refit producer reads it and would need the matching change).

**94. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc:66, 90-91, 164-179, 218-271, 328-331`**

- Severity: MINOR
- Problem: a L1Trigger producer builds nanoaod::FlatTable test tables ("testOutputs").
- Change: move the table to a table producer in DPGAnalysis/Phase3SmartPixelsNanoAOD reading a small debug product, or drop it.
- Changes outputs: none by default (testOutputs is false).

**95. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc:314-319`**

- Severity: MINOR
- Problem: endJob throws when no cluster had angle truth, after the whole job has run and its output is written.
- Change: edm::LogWarning in endJob, or fail early on the first events.
- Changes outputs: none.

**96. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:73-108, 954-987 and interface/SmartPixelsRefitV3.h:40-44`**

- Severity: MINOR
- Problem: matrices are nested std::array with hand-written products and Kalman update.
- Change: ROOT::Math::SMatrix / SVector (AlgebraicSymMatrix55 style) and ROOT::Math::Similarity.
- Changes outputs: rounding level.

**97. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:458-473 and src/SmartPixelsOutputEmulator.cc:101-116, 240`**

- Severity: MINOR
- Problem: both payload loaders verify an md5 for each data file against a manifest at every job start (each file is read twice), and arms.json is checksummed but never used by the code.
- Change: drop the runtime md5 check (the data package version is the provenance) or keep one shared loader; do not list files the code does not read.
- Changes outputs: none.

**98. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:654-677`**

- Severity: MINOR
- Problem: the truth angle is computed with an inline helix (centre, radius, 0.29979246) a few lines before SmartPixelsTpHelix is constructed for the same particle (line 684).
- Change: take the direction at the hit from SmartPixelsTpHelix.
- Changes outputs: rounding level.

**99. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:29 and interface/SmartPixelsRefitV3.h:237`**

- Severity: MINOR
- Problem: the update guard uses the file constant kPredAngleGuard = 12; Config::predAngleMaxAbs (also 12) is never read by the engine.
- Change: use the Config value and delete the constant, or delete the Config member.
- Changes outputs: none at the default.

**100. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsRefitV3.h:224`**

- Severity: MINOR
- Problem: Config::highland is set by the track producer (L1SmartPixelsTrackProducer.cc:779) and never read by the engine.
- Change: remove the member and the configuration choice that feeds it.
- Changes outputs: none.

**101. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:35-42 and src/SmartPixelsOutputEmulator.cc:27-34`**

- Severity: MINOR
- Problem: readFile is defined twice.
- Change: one helper.
- Changes outputs: none.

**102. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:803-807`**

- Severity: MINOR
- Problem: kEmuDebugStride (15) must equal a constant in SmartPixelsStudies/ClusterAdcNtuple by hand.
- Change: a small struct or a shared constant in an interface header.
- Changes outputs: none.

**103. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:500-527`**

- Severity: MINOR
- Problem: every angle-table and skip-price lookup builds std::string keys ("mode_alpha", "c_alpha", "w_alpha", the dims key) and makes three correctionlib evaluations per angle per candidate.
- Change: resolve the table per (angle, quantity) once at load and index it with integers.
- Changes outputs: none.

**104. `L1Trigger/Phase3SmartPixels/python/runUnifiedNano_cfg.py, runJetNTuple_withSmartPixelsInjected.py, runInputs151X_withAllSmartPixelsCollections.py, fitSmartHitPayloads.py, validatePixelAVAngleSet.py, smartPixelsBuildCompoundCorrections.py:1`**

- Severity: MINOR
- Problem: full cmsRun configurations and stand-alone command-line scripts live in python/, which CMSSW reserves for importable _cfi/_cff fragments (everything there is byte-compiled and installed as a module).
- Change: move the three run configurations to test/ (with the `_cfg.py` suffix for the two that lack it) and the three scripts to scripts/ (or test/); update the default `--pset` in makeCrabUnifiedNano.py:149.
- Changes outputs: no.

**105. `L1Trigger/Phase3SmartPixels/test/BuildFile.xml`**

- Severity: MINOR
- Problem: testRefitModesConfig.py and testQuantScenariosConfig.py are written as tests (exit code, RESULT line) but are not declared, so `scram b runtests` never runs them; only testConfigHygiene and testCrabDatasetCampaign are.
- Change: add `<test name=... command="python3 ..."/>` for testRefitModesConfig.py (pure Python); testQuantScenariosConfig.py too once its local path is gone (it calls cmsDriver, so it is slow).
- Changes outputs: no.

**106. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:740-767`**

- Severity: MINOR
- Problem: `_TRACKINPUTMODE_RETIRED` and its branch in `_resolveTrackInputMode` exist only to raise a message for four retired spellings; the following check (line 763) already rejects them.
- Change: delete the dictionary and the branch (and the `truthSource` sentences in the docstrings).
- Changes outputs: no (only the error text for a retired spelling).

**107. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:48,305-313`**

- Severity: MINOR
- Problem: the mode `refit` is in the accepted vocabulary only so that `_checkReservedMode` can raise NotImplementedError; testRefitModesConfig.py:227-237 tests that it raises.
- Change: remove `RESERVED_MODES` and `_checkReservedMode`; an unknown mode already raises ValueError.
- Changes outputs: no.

**108. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:157`**

- Severity: MINOR
- Problem: `smarthitTrueSet` is a validated configuration key that is never applied to any module (`_applySeedlessRefitConfig`, lines 359-405, does not use it); the comment at lines 403-404 that describes it sits above the unrelated `bdtModel` line. The producer still declares the parameter (L1SmartPixelsTrackProducer.cc:630, 2926).
- Change: remove the key here and the parameter in the producer.
- Changes outputs: no.

**109. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:73,120`**

- Severity: MINOR
- Problem: `gainMode` accepts `"lut"`, which the producer refuses (L1SmartPixelsTrackProducer.cc:643): an option with one usable value, carried through validation, the module and the test.
- Change: remove `gainMode` from the configuration and the producer.
- Changes outputs: no.

**110. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:1319-1335`**

- Severity: MINOR
- Problem: the six no-argument wrappers (`injectSmartPixelsTrackProducer_*`, `referenceSmartPixelsTrackProducer`) are used by no file in the exported tree; together with `addAssociation`, `printProcessInfo` and `print_helper` (lines 1045, 1050, 1069-1081, 1100-1108) they serve only the old runJetNTuple configuration.
- Change: remove them with that configuration.
- Changes outputs: no.

**111. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:706-709`**

- Severity: MINOR
- Problem: `except Exception: pass` around `container.remove(module)` hides every failure of the removal.
- Change: call `remove` without the try (it returns False when the module is absent), or catch only the expected exception.
- Changes outputs: no.

**112. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:491 and python/spixSmartPixelsOutputs_cfi.py:8`**

- Severity: MINOR
- Problem: the default payload manifest `L1Trigger/Phase3SmartPixels/data/smartpixels_outputs/v1/manifest.json` is not among the files of the branch (the data directory holds refit_v3/ and smartpixels_emu/ only), so a job with the quantization scenarios depends on a file supplied outside the repository.
- Change: say so in the cfi comment and README, or make the parameter required without a default.
- Changes outputs: no.

**113. `L1Trigger/Phase3SmartPixels/test/makeSpixConfig.py:180`**

- Severity: MINOR
- Problem: `clusterMergeFrac` is offered as a `--set` axis, but it is not a key of `SEEDLESSREFIT_DEFAULTS`, so with coexist `_resolveSeedlessRefitConfig` rejects it as an unknown key (customizeSmartPixels_cff.py:242-246); the parameter belongs to the rec hit producer and no customisation sets it.
- Change: remove the axis, or add a `clusterMergeFrac` argument to `ensureSmartPixelsRecHits`.
- Changes outputs: no.

**114. `L1Trigger/Phase3SmartPixels/test/makeSpixConfig.py:64,349`**

- Severity: MINOR
- Problem: a comment and the `--release-compat` help text point at `mem:smartpixels-testfile-release-compat`, an assistant memory note that a reader of the repository cannot open. The comment is removed in the cleanup; the help text is a string literal and was left.
- Change: delete the reference from the help text.
- Changes outputs: `--help` text only.

**115. `L1Trigger/Phase3SmartPixels/test/makeCrabTaggerTier.py:126-127 and makeCrabUnifiedNano.py:88-90,141-145`**

- Severity: MINOR
- Problem: process notes inside generated text and help strings ("after a DAS query with the physicist's go", the `v2pX` placeholder version in the default output directory).
- Change: neutral wording; make `--outLFNDirBase` required.
- Changes outputs: generated CRAB files' comments and default directory.

**116. `L1Trigger/Phase3SmartPixels/test/makeCrabTaggerTier.py:173-174, makeCrabUnifiedNano.py:141,156`**

- Severity: MINOR
- Problem: group storage area `/store/user/lpcsmartpixelscms/...` and site `T3_US_FNALLPC` are hard-coded defaults.
- Change: no default (required arguments), or read them from the environment.
- Changes outputs: no when passed explicitly.

**117. `L1Trigger/Phase3SmartPixels/test/makeSpixConfig.py:260-275,327-337, makeStreamlinedNano.py:66-71, makeCrabTaggerTier.py:106-111, testQuantScenariosConfig.py:41-45`**

- Severity: MINOR
- Problem: the cmsDriver command line (conditions, geometry, era, modifiers, data tier, event content) is assembled five times.
- Change: one function in makeSpixConfig.py that the other scripts import (they already import `CAMPAIGNS` from it).
- Changes outputs: no.

**118. `L1Trigger/Phase3SmartPixels/test/makeCrabTaggerTier.py:123-156 and makeCrabUnifiedNano.py:93-127`**

- Severity: MINOR
- Problem: two copies of the CRAB configuration template.
- Change: one template function in makeCrabUnifiedNano.py with the differing lines as arguments.
- Changes outputs: no.

**119. `L1Trigger/Phase3SmartPixels/test/makeStreamlinedNano.py:40-42,149,196, makeCrabTaggerTier.py:35-37, testCrabDatasetCampaign.py:11, testQuantScenariosConfig.py:21-26,75`**

- Severity: MINOR
- Problem: test scripts import each other through `sys.path.insert`, and import the private functions `_mapInputTags` and `_validateComposition` of the cff modules.
- Change: put the shared constants (`CAMPAIGNS`, `POSTURE`, `GEN`, `HEADS`) in an importable python/ module and give the two functions public names.
- Changes outputs: no.

**120. `L1Trigger/Phase3SmartPixels/test/makeStreamlinedNano.py:96-105`**

- Severity: MINOR
- Problem: `path_modules` recovers a path's modules by a regular expression on `dumpPython()` text.
- Change: use `path.moduleNames()` (already used at line 116) plus an explicit check that the path has no negated or ignored module (a visitor), not text matching.
- Changes outputs: no.

**121. `L1Trigger/Phase3SmartPixels/python/runUnifiedNano_cfg.py:58-60`**

- Severity: MINOR
- Problem: the option `tier` is registered and passed by makeCrabUnifiedNano.py, but only written into the annotation (line 146); the flavour is fixed by lines 257-267.
- Change: remove the option from both files.
- Changes outputs: no.

**122. `L1Trigger/Phase3SmartPixels/python/runUnifiedNano_cfg.py:115,173-250`**

- Severity: MINOR
- Problem: the GT menu is loaded and its 40 paths are listed by hand twice (definition and schedule); `attachL1EmulationOnDemand` (customizeSmartPixels_cff.py:1134-1143), which the same job calls through smartPixelsCoexist, builds the same list from the menu module.
- Change: drop the hand-written paths and let the customisation attach the menu.
- Changes outputs: no if the menu is the same; to be checked with a configuration dump.

**123. `L1Trigger/Phase3SmartPixels/python/runUnifiedNano_cfg.py:125-127,291-293`**

- Severity: MINOR
- Problem: the same re-pointing of the cluster associator is written twice, each as a loop over a one-element list.
- Change: one helper called after the customisation.
- Changes outputs: no.

**124. `L1Trigger/Phase3SmartPixels/python/smartPixelsBuildCompoundCorrections.py:5`**

- Severity: MINOR
- Problem: `import rich` is used only in commented-out code; the script fails where rich is not installed. Line 93, 118: `unfolded_abs_eta_numerator_data` is filled and never used. Lines 180-186, 200-212, 226-238: the same input-variable lists are written three times (and the `tp_track_match` descriptions at 206 and 232 disagree).
- Change: remove the import and the unused variable; build the variable lists once.
- Changes outputs: no (description text of one input if unified).

**125. `L1Trigger/Phase3SmartPixels/python/fitSmartHitPayloads.py:245-273`**

- Severity: MINOR
- Problem: `stackA_corr` and `stackB_corr` are the same function over two dictionaries; the script also still writes the `smarthit_true` payload that no module reads (see `smarthitTrueSet` above).
- Change: one function with the dictionary as argument; drop the unused payload with the key.
- Changes outputs: no for the payload that is used.

**126. `L1Trigger/Phase3SmartPixels/python/runJetNTuple_withSmartPixelsInjected.py:163 and runInputs151X_withAllSmartPixelsCollections.py:93`**

- Severity: MINOR
- Problem: `os.system('tar -xzf L1TSC4NGJetModels.tar.gz')` runs when the configuration is loaded.
- Change: unpack outside the configuration (goes away if the files are deleted).
- Changes outputs: no.

**127. `L1Trigger/Phase3SmartPixels/python/runInputs151X_withAllSmartPixelsCollections.py:58-60`**

- Severity: MINOR
- Problem: `from ... import *` followed by a change of the imported `TTClusterAssociatorFromPixelDigis` object rather than `process.TTClusterAssociatorFromPixelDigis`; lines 22-25 and 52-56 load the same fragments twice.
- Change: set the parameter on the process attribute; drop the repeated loads.
- Changes outputs: no.

**128. `L1Trigger/Phase3SmartPixels/test/runSmartPixelsPayloadNtuple_cfg.py:59-60`**

- Severity: MINOR
- Problem: the window defaults repeat the values of smartPixelsPayloadAnalyzer_cfi.py:26-27.
- Change: when the option is empty, leave the cfi value untouched.
- Changes outputs: no.

**129. `L1Trigger/Phase3SmartPixels/test/testConfigHygiene.py:16-18`**

- Severity: MINOR
- Problem: the pattern names the physicist's drives (`NJM256GBSD`, `WDMac`) and does not look for EOS or xrootd paths, and the package list omits SmartPixelsStudies/ClusterAdcNtuple.
- Change: generic patterns (`/eos/`, `root://`, absolute paths outside the release) and the full package list.
- Changes outputs: no.

**130. `L1Trigger/Phase3SmartPixels/data/ (5.1 MB: four .onnx, one 1.5 MB .root, JSON up to 1.3 MB) and L1Trigger/TrackFindingTracklet/data/{HYBRID_NEW_KF_TQ_XGBOOST_v0.json, seedWiring.json}`**

- Severity: MINOR
- Problem: payload and model files are committed in the CMSSW repository. CMSSW keeps such files in the cms-data repositories (one per package, fetched as an external), and no reference to refitq_model17.json, refitq_model18_bad.json, refitq_conifer_v0.json or spix_angle_response_Conv1D_Full-2bit_v5.json was found in the code or configuration of the in-scope packages.
- Change: delete the unreferenced files; move the rest to a data repository (or an external path) and keep only the FileInPath names in CMSSW.
- Changes outputs: no.

**131. `L1Trigger/Phase3SmartPixels/doc/ (StoringQuantizationScenarios/PILOT_LOG.md, PLAN.md, reviews/*.md, floor/PREREG_floor.txt, RefitStudyProgram.md, ConfigProvenance.md) and data/refit_v3/v1/HISTORY.md`**

- Severity: MINOR
- Problem: study plans, review rounds, pilot logs and a pre-registration text are tracked in the package. They are process notes, the same kind of content that this pass removed from the comments.
- Change: keep README.md and the specifications that describe the code as it is (sidecar data model, payload format, refit design); move the rest out of the CMSSW repository.
- Changes outputs: no.

### SmartPixelsStudies/ClusterAdcNtuple

**132. `SmartPixelsStudies/ClusterAdcNtuple`**

- Severity: MINOR
- Problem: `SmartPixelsStudies` is not a CMSSW subsystem, so the package cannot go upstream as it is and is not covered by the category rules.
- Change: move the analyzer to L1Trigger/Phase3SmartPixels/test (a test plugin library) or to a DPGAnalysis package.
- Changes outputs: no.

**133. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:80-84`**

- Severity: MINOR
- Problem: `kEmuDebugStride` and the column names are a second copy of the producer's layout, kept in step by a comment.
- Change: declare the stride and the names once in a header of L1Trigger/Phase3SmartPixels (or DataFormats/Phase3SmartPixels) and include it in both.
- Changes outputs: no.

**134. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:446-453,500-539`**

- Severity: MINOR
- Problem: the per-pixel truth aggregation of SmartPixelsRecHitProducer is written again here to cross-check the producer's dominant tracking particle (mismatch counter, line 573).
- Change: if the cross-check has served its purpose, read the fractions from SmartPixelsRecHitTruth; otherwise share one helper with the producer.
- Changes outputs: the branches nTp, nSimTrk, qFrac*, domSim*, tpSecondFrac would need a source in the truth product.

**135. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:350-352,362-363`**

- Severity: MINOR
- Problem: optional inputs are read with `getByToken` into a Handle and tested with `isValid()` after an unconditional `consumes`.
- Change: `iEvent.getHandle(token)`, and declare the optional products with `mayConsume` (or a boolean parameter for the emuDebug product).
- Changes outputs: no.

### Whole branch

**136. `git history (195 commits)`**

- Severity: MINOR
- Problem: the SmartPixels commits carry six author identities of the same person (four institutional or personal addresses, one GitHub no-reply address), so `git log --author=<one address>` finds only 138 of them.
- Change: add a .mailmap entry (local, not for upstream) or set one identity for future commits.
- Changes outputs: no.

## NIT

### DPGAnalysis/Phase2L1TNanoAOD

**137. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TrackingParticleTableProducer.cc:273-282`**

- Severity: NIT
- Problem: the selection string is compared for every TrackingParticle; the selection value `charged1GeV` names a threshold that `minP` makes configurable; the table-name parameter is `name` where the sibling producers use `tableName`.
- Change: parse to an enum in the constructor; rename if the configuration may change.
- Changes outputs: no.

**138. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TrackingParticleTableProducer.cc:284-287`**

- Severity: NIT
- Problem: `std::snprintf` to format a number.
- Change: `fmt::format` or a stream.
- Changes outputs: no.

**139. `DPGAnalysis/Phase2L1TNanoAOD/plugins/L1TTTrackFlatTableProducer.cc:90`**

- Severity: NIT
- Problem: MakerMacros.h included at the bottom of the file.
- Change: move to the top.
- Changes outputs: no.

**140. `DPGAnalysis/Phase2L1TNanoAOD/plugins/BuildFile.xml:32`**

- Severity: NIT
- Problem: no newline at the end of the file.
- Change: add it.
- Changes outputs: no.

### DPGAnalysis/Phase3SmartPixelsNanoAOD

**141. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsRefitTableProducer.cc:259-366, 385-405`**

- Severity: NIT
- Problem: bodies of `if (!slim_) { ... }` not indented; several lines over 120 columns (also ClusterTableProducer.cc:224-226, 263, 338-339, 384).
- Change: `scram b code-format`.
- Changes outputs: no.

**142. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsRefitTableProducer.cc:62-66`**

- Severity: NIT
- Problem: `form` is read twice and `slim_` is set before the value is validated.
- Change: validate once in a helper.
- Changes outputs: no.

**143. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsRefitTableProducer.cc:198-254`**

- Severity: NIT
- Problem: the per-hit vectors are filled in the slim form too, where no hit table is written.
- Change: skip the loop when `slim_`.
- Changes outputs: no.

**144. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsAllStubTableProducer.cc:99-112, L1SmartPixelsDTCStubTableProducer.cc:59-60, L1SmartPixelsClusterTableProducer.cc:140-142`**

- Severity: NIT
- Problem: `edm::Handle` + `getByToken` where the rest of the package uses `getHandle`.
- Change: `getHandle`.
- Changes outputs: no.

**145. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsAllStubTableProducer.cc:132-134`**

- Severity: NIT
- Problem: the module's GeomDet is looked up twice.
- Change: one lookup.
- Changes outputs: no.

**146. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackClusterLinkTableProducer.cc:36-38, 85; L1SmartPixelsOTTrackLinkTableProducer.cc:73-75, 167; similar optional tokens elsewhere`**

- Severity: NIT
- Problem: non-const token members assigned in the constructor body.
- Change: initialise in the member list with a conditional.
- Changes outputs: no.

**147. `DPGAnalysis/Phase3SmartPixelsNanoAOD/plugins/L1SmartPixelsTrackHeadsTableProducer.cc:398, 438, 535`**

- Severity: NIT
- Problem: the window of each track is a `std::string` looked up in a `std::map` per track and head.
- Change: an index.
- Changes outputs: no.

**148. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:471-480`**

- Severity: NIT
- Problem: reserved tags that only raise NotImplementedError.
- Change: remove until implemented.
- Changes outputs: no.

**149. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:100-102, 817-818`**

- Severity: NIT
- Problem: error messages with process notes ("the physicist's word per production", "would break the Python's reproduction silently"). String literals, so not touched in the comment pass.
- Change: plain wording.
- Changes outputs: no.

**150. `DPGAnalysis/Phase3SmartPixelsNanoAOD/python/l1tPh3SmartPixelsNanoFlavours_cff.py:176, 460, 820`**

- Severity: NIT
- Problem: the mask conversion between "AI" and "10" is written three times.
- Change: one helper.
- Changes outputs: no.

### L1Trigger/Phase3SmartPixels

**151. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:24-149`**

- Severity: NIT
- Problem: includes: ap_fixed.h twice (121, 147), <iostream> only for the summary, Run.h/ESHandle.h/Service.h/PSimHit*.h/TrackingVertex.h/StackedTrackerGeometryRecord.h/StubPtConsistency.h (the last is used) to be pruned; TrackerGeometry.h and TrackerDigiGeometryRecord.h are used but only arrive transitively.
- Change: prune and include what is used.
- Changes outputs: no.

**152. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:204, 343-357, 467-483`**

- Severity: NIT
- Problem: naming: members without trailing underscore and in mixed styles (MyProcess, DebugMode, L1TrackInputTag, cMap_pt, track_summary_, getTokenTrackerGeom_); `typedef` instead of `using`; the cache type spelled out eight times.
- Change: lowerCamelCase_ members, one `using Summary = ...`.
- Changes outputs: no.

**153. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:760-763, 2797-2799`**

- Severity: NIT
- Problem: empty destructor, empty beginStream, and an `else { }` left with only a commented-out line.
- Change: delete.
- Changes outputs: no.

**154. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:945, 1132, 1137 ...`**

- Severity: NIT
- Problem: edm::LogVerbatim used for errors and debug text, with std::endl inside the messages; `if (DebugMode)` around most of them.
- Change: LogDebug for debug text, LogWarning/LogError for problems, no std::endl.
- Changes outputs: no.

**155. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:225-323, 1168-1170, 1285-1295, 1645-1778, 2729-2805`**

- Severity: NIT
- Problem: tab-indented, unformatted blocks.
- Change: scram b code-format (out of scope of the comment pass).
- Changes outputs: no.

**156. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:2902-2906`**

- Severity: NIT
- Problem: the old description of seedlessRefitMultScattTerm said "term / pT"; the code (2161-2162) divides by the full momentum p. The trimmed setComment now says "/ p".
- Change: none beyond the text.
- Changes outputs: no.

**157. `L1Trigger/Phase3SmartPixels/plugins/L1SmartPixelsTrackProducer.cc:2971`**

- Severity: NIT
- Problem: addWithDefaultLabel generates l1SmartPixelsTrackProducer_cfi, while the configs use the hand-written l1tSmartPixelsTrackProducer_cfi.
- Change: `descriptions.add("l1tSmartPixelsTrackProducer", desc)` and drop the hand-written file (see above).
- Changes outputs: no.

**158. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsHelixProjector.h:83`**

- Severity: NIT
- Problem: HelixProjector::ready() is never called.
- Change: delete.
- Changes outputs: no.

**159. `L1Trigger/Phase3SmartPixels/src/SmartPixelsHelixProjector.cc:215`**

- Severity: NIT
- Problem: cosArg is clamped to [-1, 1] right after the function returned for values outside that range.
- Change: drop the clamp.
- Changes outputs: no.

**160. `L1Trigger/Phase3SmartPixels/src/SmartPixelsHelixProjector.cc:240, 274, 319`**

- Severity: NIT
- Problem: GeomDetUnit and GeomDet used interchangeably (alias); the header declares GeomDet.
- Change: one name.
- Changes outputs: no.

**161. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsRefitSidecar.h:29, 128, 176`**

- Severity: NIT
- Problem: struct names repeat the namespace (smartpixels::SmartPixelsRefitHitInfo); `kchoice` is the only all-lowercase field.
- Change: rename at the next ClassVersion bump only.
- Changes outputs: branch/class names, so only with a schema change.

**162. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsTpHelix.h:41`**

- Severity: NIT
- Problem: 0.29979246 typed in; the track producer uses CLHEP::c_light.
- Change: one shared constant.
- Changes outputs: last-digit differences in the truth helix radius (float-level).

**163. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsClusterCensusAnalyzer.cc:114-155 and L1Trigger/Phase3SmartPixels/plugins/SmartPixelsModuleGeometryDumper.cc:54-58`**

- Severity: NIT
- Problem: "do once" flags inside analyze() for geometry work.
- Change: beginRun with an edm::ESWatcher (or edm::one::WatchRuns).
- Changes outputs: no.

**164. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsClusterCensusAnalyzer.cc:328`**

- Severity: NIT
- Problem: the end-of-job table goes through edm::LogSystem.
- Change: edm::LogPrint or LogInfo.
- Changes outputs: no.

**165. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsClusterCensusAnalyzer.cc:41 with L1Trigger/Phase3SmartPixels/plugins/BuildFile.xml`**

- Severity: NIT
- Problem: DataFormats/SiPixelCluster is included but not in the plugins BuildFile (arrives through TrackerRecHit2D).
- Change: add the `<use>`.
- Changes outputs: no.

**166. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsModuleGeometryDumper.cc:65-123`**

- Severity: NIT
- Problem: JSON written by hand through std::ofstream.
- Change: nlohmann::json (already a dependency of the package).
- Changes outputs: formatting of the dump file only.

**167. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsPayloadAnalyzer.cc:210-246`**

- Severity: NIT
- Problem: TTree booked in the constructor with fixed C arrays.
- Change: book in beginJob; std::vector branches (see the truncation finding).
- Changes outputs: see above.

**168. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:426, 455`**

- Severity: NIT
- Problem: job summaries use edm::LogPrint.
- Change: edm::LogInfo (or LogVerbatim under a category).
- Changes outputs: none.

**169. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsOutputEmulator.cc (file and class name)`**

- Severity: NIT
- Problem: the plugin, the library source src/SmartPixelsOutputEmulator.cc and the header share one name, and the plugin is a producer without "Producer" in its name.
- Change: rename the plugin SmartPixelsOutputProducer.
- Changes outputs: module type name in configurations.

**170. `L1Trigger/Phase3SmartPixels/plugins/BuildFile.xml`**

- Severity: NIT
- Problem: SmartPixelsRecHitProducer.cc includes DataFormats/SiPixelCluster headers (line 104) but the package is not listed (it comes in through DataFormats/Phase3SmartPixels).
- Change: add `<use name="DataFormats/SiPixelCluster"/>`.
- Changes outputs: none.

**171. `L1Trigger/Phase3SmartPixels/src/classes_def.xml:39-45`**

- Severity: NIT
- Problem: SmartPixelsRefitSidecar lists ClassVersions 4 to 8 with one and the same checksum, and HitInfo / TrackInfo keep five and two old versions of a class that no production has persisted.
- Change: one current version per class.
- Changes outputs: none.

**172. `L1Trigger/Phase3SmartPixels/test/testSmartPixelsRefitV3.cpp:18-22`**

- Severity: NIT
- Problem: the test finds its data through $CMSSW_BASE/src, which fails when the package is taken from the release.
- Change: edm::FileInPath.
- Changes outputs: none.

**173. `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc:623, 644`**

- Severity: NIT
- Problem: addMaterialBarrel and chargePath take the helix as a non-const reference and do not modify it.
- Change: const Vec5&.
- Changes outputs: none.

**174. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsRefitV3.h:122, 300 and src/SmartPixelsRefitV3Geometry.cc:21-22`**

- Severity: NIT
- Problem: surface codes (1-4, 11-14, 5 for the outer tracker, array size 23, "10 + disk") are bare numbers repeated in several files, next to smartpixels::surfaceCode in SmartPixelsSurface.h.
- Change: use the SmartPixelsSurface.h constants everywhere.
- Changes outputs: none.

**175. `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc:580`**

- Severity: NIT
- Problem: the field at the origin is evaluated once per module inside the module loop.
- Change: hoist above the loop.
- Changes outputs: none.

**176. `L1Trigger/Phase3SmartPixels/interface/SmartPixelsOutputEmulator.h:84-111`**

- Severity: NIT
- Problem: Payload exposes its loaded constants and tables as public mutable members.
- Change: private members with const accessors.
- Changes outputs: none.

**177. `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py:1-1335`**

- Severity: NIT
- Problem: two-space indentation, unlike the four spaces of the other files of the package and of CMSSW Python; lines 593-596 are four consecutive blank lines; `import copy` and `import importlib` inside functions (lines 529, 1135).
- Change: reindent in a formatting-only commit; imports at the top.
- Changes outputs: no.

**178. `L1Trigger/Phase3SmartPixels/python/runJetNTuple_withSmartPixelsInjected.py:4,6,85-86,136,144,187,198`**

- Severity: NIT
- Problem: unused imports (`Var`, `ExtVar`, `glob`, `ak4PFJets`, `pfMet`), `TFileService` defined twice, `if True:` and `if False:` blocks.
- Change: remove (goes away if the file is deleted).
- Changes outputs: no.

**179. `L1Trigger/Phase3SmartPixels/python/smartPixelsBuildCompoundCorrections.py:290,342,346`**

- Severity: NIT
- Problem: `"$\eta..."` in non-raw strings (SyntaxWarning in Python 3.12); `if True:` wrapper.
- Change: raw strings; remove the wrapper.
- Changes outputs: no.

**180. `L1Trigger/Phase3SmartPixels/python/validatePixelAVAngleSet.py:45-49`**

- Severity: NIT
- Problem: the error message names a script of a private repository (`ngtagger-train/eval_spixel_angles/...`).
- Change: name the payload specification in doc/ only.
- Changes outputs: error text.

**181. `L1Trigger/Phase3SmartPixels/test/testQuantScenariosConfig.py:21-24,101-102`**

- Severity: NIT
- Problem: the conditional `sys.path.insert` at line 21-22 repeats line 24; `_load` only calls `_summary`.
- Change: remove both.
- Changes outputs: no.

**182. `L1Trigger/Phase3SmartPixels/test/runSeedlessRefitFromFile_cfg.py:54-55`**

- Severity: NIT
- Problem: replaces the MessageLogger service by a bare `cms.Service`.
- Change: `process.MessageLogger.cerr.FwkReport.reportEvery = 10`.
- Changes outputs: no.

**183. `L1Trigger/Phase3SmartPixels/python/l1tSmartPixelsTrackProducer_cfi.py:1-32`**

- Severity: NIT
- Problem: a hand-written cfi with a subset of the parameters, next to a `fillDescriptions` in the producer that generates the complete one; parameter names mix styles (`MyProcess`, `L1Tk_minNStub`, `smartPixelsEmulatorMode`).
- Change: use the generated cfi (`addWithDefaultLabel`) and keep only the Extended clone in a cff.
- Changes outputs: no if the defaults agree (to be compared).

### SmartPixelsStudies/ClusterAdcNtuple

**184. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:143,175-176`**

- Severity: NIT
- Problem: `emuDebugToken_` is declared among the branch variables, is not const and is assigned in the constructor body.
- Change: declare it const with the other tokens and initialise it in the initialiser list.
- Changes outputs: no.

**185. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:179-183,411-413,422,475,492-495,501,589-591`**

- Severity: NIT
- Problem: brace on its own line and several statements per line: the file has not been through `scram b code-format`.
- Change: run code-format (separate commit).
- Changes outputs: no.

**186. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:184`**

- Severity: NIT
- Problem: `usesResource("TFileService")`.
- Change: `usesResource(TFileService::kSharedResource)`.
- Changes outputs: no.

**187. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:625-636`**

- Severity: NIT
- Problem: the highest-momentum hit is found by minimising `-pabs` against `bd = 1e9`.
- Change: `std::max_element` on `pabs()`.
- Changes outputs: no.

**188. `SmartPixelsStudies/ClusterAdcNtuple/plugins/SmartPixelsClusterAdcNtuplizer.cc:602`**

- Severity: NIT
- Problem: `lz` is clamped to `+1e-9` whatever the sign of `ld.z()`.
- Change: keep the sign (`std::copysign`).
- Changes outputs: only for |ld.z| < 1e-9.

### Whole branch

**189. `P3 package`**

- Severity: NIT
- Problem: an `interface/` header with no package-level BuildFile.xml, and no `test/` directory.
- Change: add a BuildFile.xml declaring the header's dependencies; add a config-build unit test for the flavours.
- Changes outputs: no.

## Not verified

- Whether `conifer::BDT::decision_function` can be called concurrently from the `const` `produce` of the global
  `L1SmartPixelsTrackHeadsTableProducer` (the models are shared between streams).
- Two proposed replacements in the track producer assume that the signed `TTTrack_TrackWord` accessors and
  `HitPatternHelper` give the same values as the local helpers; this was not checked.
- Whether `smartPixelsNanoParams` accepts `clusterMergeFrac` on every path used by `makeSpixConfig.py`.
- The default payload manifest `L1Trigger/Phase3SmartPixels/data/smartpixels_outputs/v1/manifest.json` is neither
  tracked at d38123cd957 nor present in the main development area.
- No finding was confirmed by a build, a unit test or a cmsRun job.
