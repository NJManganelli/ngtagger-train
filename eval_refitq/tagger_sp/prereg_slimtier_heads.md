# Slim tier: the "heads" input set (baseline + stored track heads, no track inputs)

Tagger agent, 2026-10-28. Pre-registration of the lane job that adds four cells to the existing slim-tier study
(/Volumes/WDMac/smartpixels_scratch/tagger_slimtier).

**Why (physicist's group).** The track's own parameters may not be carried from the tracks through PF candidate
creation, PUPPI filtering and Correlator Layer 2 clustering to the jet inference, but the per-track head outputs may
be. This input set measures what the tagger gets from the heads alone.

**Cells.** "heads" on IIII, AAAA, AAAI and IAAA. 26 inputs per constituent, in this order:
- the 20 baseline inputs, as in every cell: pt, pt_rel, pt_log, deta, dphi, mass, isPhoton, isElectronPlus,
  isElectronMinus, isMuonPlus, isMuonMinus, isNeutralHadron, isChargedHadronPlus, isChargedHadronMinus, z0, dxy,
  isfilled, puppiweight, emid, quality;
- the 6 stored CMSSW heads, the same values the "trackmva" cells read: trkhead_clean, trkhead_d0, trkhead_z0,
  trkhead_tanl, trkhead_rinv, trkhead_phi.
  - SmartPixels masks: L1TSmartPixelsExtTrack_head_*.
  - IIII: L1TExtTrack_head_* at the track's l1TrackIdx.
  - A constituent without a track gets -1.

**Unchanged.**
- **Data.** The frozen inventory (cache/slim_inventory.json, frozen 2026-10-26 13:55:35 CET): 8,500 events common
  to every mask, 1,693 of them test events. No re-freeze: the job runs the "train" phase only.
- **Jet caches.** No rebuild: the caches already hold the trkhead_* columns, which the "trackmva" cells use.
- **Split.** The (run, lumi, event) hash split.
- **Recipe.** DeepSetHGQ2 with the output ReLU, batch 128, learning rate 1e-3.
- **Trial policy,** the same as the existing slim cells:
  - 6 trials per cell (seeds 0-5);
  - 6 more (seeds 10-15) for a cell with fewer than 3 kept;
  - the screen, outlier rule and choice of trial_select.py, on validation jets only;
  - deployed = the mean softmax of the best 3 kept trials, with the single best trial reported beside it.

**The existing 12 cells** (baseline, track and trackmva, each on IIII, AAAA, AAAI and IAAA):
- They are not retrained; their prediction files are not touched.
- Trial selection is recomputed over all 16 cells. It is deterministic, so the existing cells' choices stay the
  same.
- Only cells with fewer than 3 kept trials and no trial from seed 10 up can get a top-up, so the existing cells
  cannot get one.
- The analysis reruns over all 16 cells.
- Before launch, the previous results_ttbar is copied to results_ttbar_before_heads.

**Reported.**
- The headline: L1h-L1h' (heads on the mask minus heads on IIII).
- The branch steps:
  - L1h-L1 (+ heads, no track inputs);
  - L3-L1h (+ track inputs, given the heads);
  - L1h'-L0 (+ OT heads, no track inputs).
- All results are paired event bootstrap ⊕ trial spread, at the same matched working points as the other cells.

**Expected.**
- L1 <= L1h <= L3 on the SmartPixels masks. The heads add per-track quality and resolution that the baseline lacks
  (the baseline has the candidate's z0 and dxy but no uncertainty); the track inputs add the parameters themselves.
- The headline L1h-L1h' lies between the baseline headline L1-L1' and the trackmva headline L3-L3'.
- No ordering is pre-declared for L1h'-L0.

**Bias and caveats.**
- Descriptive only: the SmartPixels angles are placeholders, and the cluster CNN is a stand-in for the sensor.
- A reduced trial count (6 + 6), as for the other slim cells.
- The heads are stored values and are not refitted here.
- The test set is read only by the analysis.
