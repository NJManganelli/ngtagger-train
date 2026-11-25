# Slim-tier jet taggers, run 2: TTbar + H→ττ, 4 IT masks × 4 input sets = 16 trainings

Tagger agent, 2026-11-02. Pre-registration of the heavy-lane job "tagger-slimtier-v2".

**Why.** The physicist's decisions:
- "Go ahead and retrain taggers with what we have now".
- The duplicate input vtxpv_dxy, an exact copy of trk_d0, is removed (2026-10-30).
- vtxpv_dz = 0 for constituents without a track (2026-11-02).
- From now on, every IT mask gets 4 input sets: baseline, + tracks, + heads, + tracks & heads.
- "Add the Htautau files to the training, skip retraining without them in fact": one run on TTbar + H→ττ.

WDMac, which held the earlier run, is unavailable, so this run is rebuilt from the SD card into this folder on the
internal disk.

**Code.** Branch tagger-slimtier at the commit recorded by the lane (worktree ~/smartpixels/ngtagger-train-tagger),
run from the lane's frozen copy.

**Inputs** (the SD card is only read; nothing is written to it):
- **TTbar:** RelValTTbar_14TeV slim-tier files under /Volumes/NJM256GBSD/smartpixels/slimtaggertier.
  - Produced from /RelValTTbar_14TeV/CMSSW_20_0_0_pre1-PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU_16Aug26-v3/GEN-SIM-DIGI-RAW.
  - 100 events per job.
  - A status check on 2026-11-02 found the earlier inventory again: usable files IIII 90, AAAA 87 (no jobs 7, 31,
    49), AAAI 88 (no 20, 67), IAAA 90; 8,500 events common to all four masks.
- **H→ττ (htt):** RelValQQToHToTauTau_14TeV, from the matching QQToHToTauTau dataset of the same campaign.
  - 50 events per job.
  - Usable files: IIII, AAAA, AAAI 180 each; IAAA 168 (no jobs 21, 46, 137, 139-142, 144, 145, 174-176).
  - 8,400 events common to all four masks.
- **Freeze:** each sample has its own inventory, freeze and pairing (slimtier.freeze, 180 s stability wait). Masks are
  paired by (run, lumi, event) within a sample.
- **Identity repeats:** 50 identities of each sample also occur in the other. Every key, split and pairing carries
  the sample, so they stay apart.
- **Split:** per sample, a (run, lumi, event) hash with the sample's own seed.
  - TTbar keeps the earlier seeds, so its 1,693 test events are the earlier run's.
  - H→ττ: 20 % test, then 10 % of the rest validation.
- **Training:** both samples together, with the framework's class and pT weights.

**Trainings.** One per IT mask (IIII, AAAA, AAAI, IAAA) and input set. Inputs per constituent:

| Input set | Inputs | Count |
|---|---|---|
| baseline | pt, pt_rel, pt_log, deta, dphi, mass; the 8 type/charge flags; z0, dxy; isfilled; puppiweight, emid, quality | 20 |
| + tracks | baseline + trk_rInv, trk_tanL, trk_z0, trk_d0, trk_chi2XYRed, trk_chi2ZRed, trk_chi2BendRed, trk_trkMVA1, vtxpv_dz, trk_sig_d0, trk_sig_z0, trk_nITHits | 32 |
| + heads | baseline + trkhead_clean, trkhead_d0, trkhead_z0, trkhead_tanl, trkhead_rinv, trkhead_phi | 26 |
| + tracks & heads | baseline + both lists above | 38 |

The heads are the stored CMSSW heads: L1TSmartPixelsExtTrack_head_* on the SmartPixels masks, and on IIII
L1TExtTrack_head_* at the track's l1TrackIdx. A constituent without a track gets -1 for every head and 0 for every
track input.

**Recipe and trial policy** (as in the earlier run):
- The recipe: DeepSetHGQ2 with the output ReLU, batch 128, learning rate 1e-3.
- 6 trials per training (seeds 0-5), and 6 more (seeds 10-15) for a training with fewer than 3 kept.
- The screen and choice of trial_select.py, on validation jets only.
- The deployed tagger is the mean softmax of the best 3 kept trials, with the single best trial reported beside it.

**Reported.**
- Trials launched, failed, outliers and kept per training.
- Training jet counts per class and sample; the τ count is the point of adding H→ττ.
- SmartPixels minus IIII per input set, with the paired event bootstrap combined with the trial spread, both
  combined and per sample.
- The ladder steps, and the "+ heads" steps (L1h-L1h', L1h-L1, L3-L1h, L1h'-L0).
- A comparison with the earlier run's numbers.

**Expected.**
- **The comparable numbers are the TTbar-only AUCs:** the same 1,693 TTbar test events, with the AUC on TTbar test
  jets alone. They are not expected to be identical, because the taggers now also train on H→ττ. The menu working
  point is now set on both samples' IIII test jets, so efficiencies at matched points are not directly comparable.
- **Earlier TTbar-only run, b vs udsg AUC:** SmartPixels − IIII baseline +0.224 ± 0.011 (AAAA), +0.229 ± 0.011 (AAAI),
  +0.174 ± 0.014 (IAAA); absolute IIII 0.671, AAAA 0.895. Expected now: the same within errors, perhaps slightly
  different because of the extra training data.
- **τ:** many more τ training jets than in the TTbar-only run. The τ vs jet AUC should rise and its errors shrink.
- **+ tracks and + tracks & heads:** consistent with the earlier run within errors. That run had the duplicate input
  and vtxpv_dz = −z0(PV) for constituents without a track. Earlier: + tracks +0.255 / +0.254 / +0.209; + tracks &
  heads +0.242 / +0.242 / +0.204.
- **+ heads:** baseline ≤ + heads ≤ + tracks & heads on the SmartPixels masks. Its SmartPixels − IIII lies between
  the baseline and the + tracks & heads values. No ordering is pre-declared on IIII.

**Expected duration:** about 3-3½ hours. That is about 8 min freeze, about 30 min cache build, 4 waves of first
trials and about 3 waves of top-up at about 20-25 min each, and the analysis.

**Bias and caveats.**
- Descriptive only: the SmartPixels angles are placeholders, and the cluster CNN is a stand-in for the sensor.
- A reduced trial count (6 + 6).
- The test set is read only by the analysis.
