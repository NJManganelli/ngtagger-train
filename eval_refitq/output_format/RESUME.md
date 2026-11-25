# RESUME: output track word study (written 2026-11-24 19:10 CST)

Write-up: `~/smartpixels/doc-archive/br-gbl/OUTPUT_FORMAT.md` (complete: table, totals, links,
per-destination proposal, definition of "sufficient", both latency answers, the covariance correction of the
coordinator with the width-predictor comparison). Outputs: `/Volumes/WDMac/smartpixels_scratch/output_format/`.
Python: `/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python` (PY), always `-B`, OMP_NUM_THREADS=3.

## Scripts (each a few seconds, peak 0.04-0.36 GB; `df -m /` read before each)
- `params.py` -> params.json: resolution of OT / seedlessRefit / chain estimates on TTbar 9, 10 + H->tautau 5
  (direct_regression_bdt tables + eval/fu5_est_*.npz), fixed-grid quantization scan, d0 by |d0|, z0 by |z0|, ranges.
- `params2.py` -> params2.json: the scan averaged over 8 grid offsets (the numbers quoted), 1/R range x2, nonuniform
  d0 codes. Imports params.py.
- `mva.py` -> mva.json: MVA outputs (clean trees, five log sigma_hat, three start-radius logits) quantized; imports
  the shared-network study's evalcore/snet READ ONLY (sys.dont_write_bytecode). Its test events, not TTbar 9/10.
- `pattern.py` -> pattern.json: surface-pattern entropy from eval/partb_choice_*.
- `cov.py` -> cov.json: network widths vs per-track Kalman variances vs bin-averaged variances (seedlessRefit
  residuals), information and pull quintiles. Imports mva.disk_free.
- `report_params.py`, `report_params2.py`: printouts -> OUT/logs/report_params*.txt.

## Key results (all in the write-up)
- Sufficient 122 bits (118 nonuniform d0), recommended 137 (133); +13 covariance set number 150; written-out
  covariance about 227. Links per destination at 25/56/112 Gb/s for 137 bits: 3/2/1 (split by eta sector 4/2/2).
- Subsets (proposal): Correlator Layer 1 111, GTT 137 (150), GMT 103 -> 3 + 3 + 1 = 7 links per unit.
- trkMVA1: 33 ns (Brown CTD 2022), 13 clocks (Brown Fast ML 2023), 3 clocks (Savard ICHEP 2022) -> ~35-55 ns saved.
- Stubs instead of fitted tracks: Kalman filter ~0.9-1.0 us + track quality + formatting ~0.95-1.1 us out of the
  track finder; board adds ~50 ns; fits 3 links per eta sector only with ~36-bit stubs, <= 6 stubs, no fitted params.

## Not done / open
- Chain fit chi2 and ejection flags not stored per track; explicit covariance widths estimated; the chain's own bin
  model covariance per track would need the rank-then-fit table builder (~1 GB job): not run.
- The PDFs fetched for the look-ups sit in the session's tool-results folder (internal disk, ~18 MB); text extracted
  with scratchpad tools/pdftext.py (no PDF tool on this machine).
