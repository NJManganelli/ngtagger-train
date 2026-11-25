Verbatim copy of `~/smartpixels/.serena/memories/smartpixels-vertexing-pilot.md`, lines 1-39 (the file is dated 2026-10-01 01:58 CST), copied 2026-11-24; not rewritten.

# E2E NN vertexing pilot + track resolution MVAs + PV (x,y) head (2026-09-25, subagent; UNCOMMITTED)
Code: ngtagger-train/eval_vertex/ (build_dataset, track_mvas, e2e_xy, vertex_study, analyze; results/*_cnn10.json).
Big: WDMac smartpixels_scratch/vtx_study/. Data: itot_cnn_f01..f10 (1000 PU200 ttbar); f01/f02 TRAIN-ONLY
(CNN in-sample), all numbers on f03-f10 (800 ev), 5-fold event CV, nested cross-fitted MVA scores, 3 seeds.
Truth: PV = GenVtx; assoc = L1TTrack_tpFromHardInteraction (includes HF daughters). Beamspot sigma x/y 11.2/5.3 um.
## Track MVAs (retrained on nano; the census models were never saved and need census-only features)
Heads: clean, d0acc, z0acc, sigma_hat(d0/z0) (quantile HGB). d0-derived features withheld (the trap).
Refit prompt: sigma(d0) 32 -> 12.6 um keeping the best 10%; sigma_hat coverage 0.675, pulls 0.98-1.10. The "displaced" refit
window (|d0| > 200 um) is MOSTLY NOT displaced: 30% not refit, 88% of refit tracks with a wrong IT hit, 23% truly displaced.
## PV z / association (800 test ev)
Refit: E2E stock AUC 0.9724 -> +MVA 0.9807 (+0.0083 +- 0.0020, the one clear MVA win); z sigma_MAD 306 -> 284 (+MVA)
-> 183 um (+RAW refit features: better than the MVA scores). FastHisto weighted pt*P(clean): 313 -> 220 um (cheap).
L1TTrack (OT-only): the MVAs change nothing (E2E ~695 um; stock L1Vertex 693, FastHisto 622).
## PV (x,y) (refit): best = E2E xy head (per-track weights + LSQ + learned beamspot ridge) r_RMS 9.3-9.5 um vs
beamspot 12.3; + d0 MVA -0.25 +- 0.14 um (~3%, 2 sigma). Without a beamspot prior no track-only solve beats the beamspot.
LSQ weighted by 1/sigma_hat^2 + prior 17.1 um; d0 word LSB 39 um already degrades it. d0-wrt-PV 50.9 -> 48.7 um (~4%).
## Caveats / choices: warm bias init of the weight_out (stock zero-bias collapsed 2/3 seeds); max tracks 300; sigma_hat floor
10 um; the MVAs need refit-stage features not in the track word (the 6-bit hwMVAOther is free: e.g. 3-bit sigma_hat + 3-bit
P(clean)); no refit covariance columns in the nano; no refit-track L1Vertex. Next: freeze MVAs on a larger sample, quantise;
P(clean)-FastHisto + raw features; fix the displaced-window definition (exclude non-refit).

## QUANTISED RETEST (2026-09-26; PRELIMINARY, user: no hard conclusions). eval_vertex/quant_*.py, results/quant_summary_cnn10.json
Word (TTTrack_TrackWord): d0 13b LSB 39 um, z0 12b 100 um, phi 12b (sector), tanL 16b, rInv 15b, MVAQuality 3b. All retrained.
- z / association: the word has no effect above seed noise (z seed spread 60-120 um); a small AUC loss (-0.002) comes from 3-bit
  trkMVA1 (97.5% of tracks in the top bin), not z0.
- xy (refit): linear d0 word +0.4 um r_RMS (5-10 seed sigma, solid) and d0-wrt-PV 48.7 -> 54.8 um; this CANCELS the d0-MVA gain.
  Non-linear 13-bit d0 (range bit at 0.5/1/2/4 mm, mu-law 255, sqrt, quantile LUT) all recover float within <= 0.1 um; small
  boundaries (0.5/1 mm) cost +0.3-0.7 um on d0-wrt-PV (HF daughters beyond the boundary hit a 78 um LSB). Displaced/tagger impact
  UNTESTED. The quantile LUT reach is 2.9 cm (fit on 200 ev).
- 3-bit P(clean) + 3-bit sigma_hat(d0) (the 6-bit hwMVAOther): no measurable cost; 3-bit sigma_hat even improves the LSQ r_RMS
  (clips extreme weights).
- Assumed refit tracks use the same word format (not established).

## 2026-09-30: the pilot inputs (cnn_nano v1/v2, key convention) are no longer readable by ngtagger (guard refuses L1TTP_key nanos).
eval_vertex/build_dataset.py updated to the tpIdx row convention (untracked dir, uncommitted); its npz column r_spixMatchedTpKey -> r_tpIdx,
and refit truth now = SP track cluster-majority tpIdx. Track MVAs are frozen in the framework (ngtagger train-trackmva; bundles WDMac
trackmva_v1/). Next vertexing work should use canon_v1 (canonical, coopt: PV/GTT re-emulated from the SP tracks). Sub-2 GeV PV study
(V0 vs V3, float FastHisto) running 2026-09-30.

