# RESUME: output track word study (written 2026-11-24 19:10 CST; allocations revised 19:20 CST)

Write-up: `~/smartpixels/doc-archive/br-gbl/OUTPUT_FORMAT.md` (the folder was `doc-archive/direct-regression-bdt`
before the physicist renamed it on 2026-11-24; a temporary link at the old path still works, but use the new one).
Complete: the three allocations (128 / 160 / 192 bits), one identical word for Correlator Layer 1, the GTT and the
GMT, links per destination and per unit, the measured need per field, definition of "sufficient", both latency
answers, the covariance correction with the width-predictor comparison. The first version of the note (per-destination
subsets, 122 / 137 bits) is kept as `OUT/OUTPUT_FORMAT.before-allocations-2026-11-24.md`.
Outputs: `/Volumes/WDMac/smartpixels_scratch/output_format/` (OUT).
Python: `/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/bin/python` (PY), always `-B`, OMP_NUM_THREADS=3.

## Rulings (physicist, 2026-11-24)
1. No track-parameter field below today's width (1/R 15, phi0 12, tanL 16, z0 12, d0 13); grow where measured.
2. Three complete allocations at 128, 160 (two tracks per 5 words) and 192 bits; leftovers as a reserved field.
3. One identical word for all destinations (per-destination subsets dropped).

## Scripts (each a few seconds, peak 0.04-0.36 GB; `df -m /` read before each)
- `params.py` -> params.json: resolution of OT / seedlessRefit / chain estimates on TTbar 9, 10 + H->tautau 5
  (direct_regression_bdt tables + eval/fu5_est_*.npz), fixed-grid quantization scan, d0 by |d0|, z0 by |z0|, ranges.
- `params2.py` -> params2.json: the scan averaged over 8 grid offsets (the numbers quoted), 1/R range x2, nonuniform
  d0 codes. Imports params.py.
- `params3.py` -> params3.json: the track-parameter fields at the allocated widths (1/R 15 bits at +-0.0072, the
  13-bit nonuniform d0 code, phi0 14, z0 16, d0 17, and today's widths). Imports params.py, params2.py.
- `mva.py` -> mva.json: MVA outputs (clean trees, five log sigma_hat, three start-radius logits) quantized; imports
  the shared-network study's evalcore/snet READ ONLY (sys.dont_write_bytecode). Its test events, not TTbar 9/10.
- `pattern.py` -> pattern.json: surface-pattern entropy from eval/partb_choice_*.
- `cov.py` -> cov.json: network widths vs per-track Kalman variances vs bin-averaged variances (seedlessRefit
  residuals), information and pull quintiles. Imports mva.disk_free.
- `report_params.py`, `report_params2.py`: printouts -> OUT/logs/report_params*.txt.

## Key results (all in the write-up)
- 128: valid 1, 1/R 15 (+-0.0072), phi0 14, tanL 16, z0 16, d0 13 nonuniform; clean 5, widths 6/5/5/6/6, start 4/4/4,
  pattern 8; reserve 0.
- 160: d0 17 uniform; clean 6, widths 7/6/6/7/7, start 5/5/5, pattern 8; OT chi2 4+4+3 + hit pattern 7; reserve 1.
- 192: as 160 with tanL 17, fit chi2 4, covariance set number 13 (the fit's bin-averaged model), empty-surface
  reasons 10; reserve 5.
- Links per destination, 25/56/112 Gb/s, packed [one eta sector per link]: 128 3/2/1 [4/2/2]; 160 and 192 4/2/1
  [4/2/2]. Per unit at the ruled rates: 128 8/7 [10]; 160, 192 10/9 [10]. My preference 192 (160 never saves a link
  over it); the physicist decides.
- 1/R at 15 bits on +-0.0072: LSB 4.39e-7 (today 3.66e-7), <= 0.03 % change; removes today's clamp (0.75 % of tracks).
- trkMVA1: 33 ns (Brown CTD 2022), 13 clocks (Brown Fast ML 2023), 3 clocks (Savard ICHEP 2022) -> ~35-55 ns saved.
- Stubs instead of fitted tracks: ~0.95-1.1 us out of the track finder; board adds ~50 ns; fits 3 links per eta
  sector only with ~36-bit stubs, <= 6 stubs, no fitted parameters.

## Standing rule (physicist, 2026-11-24)
- Never install or download Firefox tooling or any browser (geckodriver, Playwright or Selenium browsers, headless
  Firefox), also not to read PDFs or web pages. Use the fetch tool and small text extraction (as here:
  scratchpad tools/pdftext.py). If a step seems to need a browser, skip it and say so. This study used none.

## Not done / open
- Chain fit chi2 and ejection flags not stored per track; explicit covariance widths estimated; the chain's own bin
  model covariance per track would need the rank-then-fit table builder (~1 GB job): not run.
- The PDFs fetched for the look-ups sit in the session's tool-results folder (internal disk, ~18 MB); text extracted
  with scratchpad tools/pdftext.py (no PDF tool on this machine).
