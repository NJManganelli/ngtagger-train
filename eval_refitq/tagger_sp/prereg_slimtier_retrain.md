# Slim tier: retrain without the duplicate input, and add "baseline + heads"

Tagger agent, 2026-10-30. Pre-registration of the lane job on the slim-tier study
(/Volumes/WDMac/smartpixels_scratch/tagger_slimtier).

**Why.**
1. **The physicist's decision (2026-10-30):** remove vtxpv_dxy from the inputs. It was an exact copy of trk_d0 (L1
   has no transverse primary-vertex position; the beamspot is taken as (0, 0)) and sat in "+ track" and
   "+ track + heads".
2. **The group's request:** a "baseline + heads" input set. The track's own parameters may not be carried through
   PF candidate creation, PUPPI and Correlator Layer 2 clustering to the jet inference, but the per-track head
   outputs may be.

**Trainings: 12, one per IT mask (IIII, AAAA, AAAI, IAAA) and input set.** Inputs per constituent:
- **+ track (32):**
  - the 20 baseline inputs;
  - trk_rInv, trk_tanL, trk_z0, trk_d0, trk_chi2XYRed, trk_chi2ZRed, trk_chi2BendRed;
  - trk_trkMVA1;
  - vtxpv_dz;
  - trk_sig_d0, trk_sig_z0, trk_nITHits.
- **+ track + heads (38):** the 32, plus trkhead_clean, trkhead_d0, trkhead_z0, trkhead_tanl, trkhead_rinv and
  trkhead_phi.
- **baseline + heads (26):** the 20 baseline inputs plus the same six heads.
- **Not retrained:** the four baseline trainings, whose inputs do not change.

**Unchanged.**
- **Data.** The frozen inventory (cache/slim_inventory.json, frozen 2026-10-26 13:55:35 CET): 8,500 events common
  to every mask, 1,693 of them test events. No re-freeze: the job runs the "train" phase only.
- **Jet caches.** No rebuild. They hold every input; each training takes its columns by name, so the unused
  vtxpv_dxy column simply stays in the caches.
- **Split.** The (run, lumi, event) hash split.
- **Recipe.** DeepSetHGQ2 with the output ReLU, batch 128, learning rate 1e-3.
- **Trial policy.**
  - 6 trials per training (seeds 0-5), and 6 more (seeds 10-15) for a training with fewer than 3 kept.
  - The screen, outlier rule and choice of trial_select.py, on validation jets only.
  - Deployed = the mean softmax of the best 3 kept trials, with the single best trial reported beside it.

**Old results stay available; nothing is deleted.**
- **Before the job,** the launch line copies preds/, models/, logs/, results_ttbar/, selection.json, summary.json
  and tagger_sp.pdf to with_duplicate_input/.
- **Overwritten in place:** the old "+ track" and "+ track + heads" prediction files and models of seeds 0-5.
- **Left in preds/:** the old files of their earlier top-up seeds (10-15), unless a new top-up rewrites them.
- **No mixing.** Trial selection and the analysis use only prediction files whose recorded inputs equal the
  current input set (common.stale_reason). Old-input files are therefore ignored and cannot enter the new
  selection or top-up decision.

**Reported.** All 16 trainings, with the analysis as before:
- the headline per input set (mask minus IIII);
- the ladder steps;
- the "baseline + heads" steps: L1h-L1h', L1h-L1, L3-L1h, L1h'-L0.

**Expected.**
- **"+ track" and "+ track + heads":** consistent with the earlier results within the trial spread. An exact
  duplicate adds no information; it can only change the optimisation.
- **"baseline + heads":** L1 <= L1h <= L3 on the SmartPixels masks, and its headline lies between the baseline and
  "+ track + heads" headlines. No ordering is pre-declared for L1h'-L0.

**Bias and caveats.**
- Descriptive only: the SmartPixels angles are placeholders, and the cluster CNN is a stand-in for the sensor.
- A reduced trial count (6 + 6), as before.
- The heads are stored values and are not refitted.
- The test set is read only by the analysis.
