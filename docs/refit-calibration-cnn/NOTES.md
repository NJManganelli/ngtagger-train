Verbatim copy of `~/smartpixels/.serena/memories/smartpixels-ot-projection-study.md`, lines 327-343 (the file is dated 2026-10-01 20:20 CST), copied 2026-11-24; not rewritten.

## 2026-09-27: v4 CALIBRATION + STUDY 20 ON CNN NANOS (cnn_nano_v2; INTERIM -- built on the REJECTED factorised CNN)
Files: results/refit_calibration_cnn/ (refit_calibration_v4_cnn.json [angle part = plain LUT], angle_fold_v4_cnn.json, the wrapper
omnibus_signfold.py, diag_*, summary_masks.log); runner results/run_study20_cnn.sh (fold default; FOLD=0 = plain LUT); dirs
results/refit_study20_cnn_{cal,prod}_<mask> (15 each) + calopt-{lut,nobeta,noang,fold}_AAAA. Big: WDMac refit_cal_cnn/.
- Seed, material (tkLayout x1) and R positions == v3 (identical). Scattering excess unchanged (ML 1.696, lin 1.369; IL3 u over-coverage).
- A Gaussian static LUT is WRONG for CNN angles: IL1 no sign (alpha 0.57, beta 0.55), IL2-4 beta mirrored 16-22% (pulls 4-19 sigma).
  The chosen SIGN-FOLDING m' = sign(track pred) * |m| with per-layer folded sigma (alpha 0.024-0.069, beta 0.17-0.28) restores AAAA
  purity to v3 (.993/.996/.982/.959 vs v3 .997/.997/.983/.957); the plain LUT gives IL1 0.885. The v3 JSON format CANNOT express the
  fold -> the in-memory wrapper (no .py edited). The fold table was fit on all 10 files (the split test shows no bias).
- All masks: containment ~= v3; the FIRST-visited-layer purity drops where the windows are large (AIII IL1 0.815 vs 0.887; AIIA IL1
  0.884 vs 0.911; IAII IL2 0.934 vs 0.964). Producer model (plain LUT): IL1 purity collapses (AIII 0.612 vs 0.863).
- The CNN angles discriminate far less than the payload (other-TP alpha pull MAD ~2 vs 8-11). The angles barely move the state
  (track angle error 0.001-0.004 << LUT 0.05): their effect is only via cluster selection. B3 no-TP picks now real (angles exist).
- STALE: TUNED_WEIGHTS (grossly overweights angles with the CNN LUT), SIG_PULL_INFLATE, ALPHA/BETA_PULL_SCALE, the replay floor 0.85,
  the CMSSW producer (no fold, a position-dominated metric), omnibus study 3 (-> clLocalCot). Production refit useAngles="alpha";
  study 20 hard-codes "alphaBeta".

