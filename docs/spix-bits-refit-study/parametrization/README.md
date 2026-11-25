# SmartPixels bit allocations applied to today's tracks: correctionlib parametrization

**Superseded for new work by version 2 in `v2/` (2026-11-12): 65 quantization scenarios, head outputs from the real head
models on emulated inputs, the joint test on the tagger's inputs at 0.55-0.65 instead of 0.82-0.94. This folder's files
(version 1) are kept unchanged. See `v2/README.md`.**

Built 2026-11-11 for PLAN.md section 7b (branch `spixbits` of ngtagger-train, commit 5c9cf28). Local only.

**Status: shipped with labels, not fully validated.** The fitted track parameters and their resolution and tails
are reproduced to a few percent and pass the joint (classifier) test. The emulated σ(d0), σ(z0) and the six
track-quality head outputs are right in distribution but **fail the joint test**: do not use them as tagger inputs
when comparing allocations without reading "Closure" below. The decision on a rebuild of that part is with the
physicist.

## What it does

One file per scenario (`spixbits_AAAA.json.gz`, `spixbits_AAAI.json.gz`, `spixbits_IAAA.json.gz`, about 21 MB each)
turns the extended-collection tracks of a production as produced today (`L1TSmartPixelsExtTrack`, refit v3) into the
tracks a given bit allocation of the SmartPixels cluster outputs would have delivered. Allocations are written
x / y / α / β in the SmartPixels frame (x along the 50 µm pitch, y along the 12.5 µm pitch, β the bending angle):
bits per output over the 2.4 mm sub-area (positions) or the link's range (angles); 0 = not sent.

Shipped allocations (29; any other name raises an error, nothing is interpolated):

| name | x / y / α / β |
|---|---|
| `network_float` | all four at the network's resolution, not quantized |
| `alloc_4444`, `alloc_5533`, `alloc_6622`, `alloc_5623`, `alloc_4633`, `alloc_4723`, `alloc_5722`, `alloc_6703`, `alloc_6604`, `alloc_7702`, `alloc_8800` | the eleven 16-bit allocations, digits = bits (`alloc_6604` is the bending-angle-only cluster, `alloc_8800` positions only) |
| `alloc_4444_wholesensor` | 4 / 4 / 4 / 4 with positions over the whole 9.6 mm sensor (step 600 µm) |
| `down_y_2b` … `down_y_10b` | y at 2–10 bits (step 600 → 2.3 µm), the other three at the network's resolution |
| `down_x_2b` … `down_x_8b` | x at 2–8 bits (step 600 → 9.4 µm), the other three at the network's resolution |

This list is the coordinator's choice pending the physicist. Not available: the bending-angle-only family, the α and
β scans, the up-scans, the global-range twins (PLAN.md 7b).

## How to use it

```python
import correctionlib, numpy as np
import spixbits_apply as SA          # beside this README

cset = correctionlib.CorrectionSet.from_file("spixbits_AAAA.json.gz")
out = SA.apply(cset, "alloc_4444",
               a=a,                  # (n, 5): rInv [1/cm], phi0 [rad], tanL, z0 [cm], d0 [cm]  (L1TSmartPixelsExtTrack_rInv, _phi, _tanL, _z0, _d0)
               cov_diag=cov_diag,    # (n, 5): cov_rInv_rInv, cov_phi_phi, cov_tanL_tanL, cov_z0_z0, cov_d0_d0
               refit=refit,          # spixRefitPerformed
               margins=margins,      # (n, 6): SA.to_margin(head_clean), head_d0, head_z0, head_tanl, head_rinv, head_phi
               columns=columns,      # dict of the spix* columns listed in spixbits_apply.py
               truth=truth,          # (n, 5): otTp_rInv, otTp_phi0, otTp_tanL, otTp_z0, otTp_d0; NaN where otTpIdx < 0
               kpt=SA.meta(cset)["kpt_GeV_cm"],
               ids=(run, lumi, event, track))   # track = index along axis 1 of the event's track collection
```

- All arrays are flattened over events (axis 0 = tracks). `out` holds the emulated `a`, `cov_diag`, `margins`,
  `changed` and the spix* columns; `SA.to_p_clean(out["margins"][:, 0])` gives `head_clean` back;
  `SA.full_covariance(cov_today, out["cov_diag"])` rebuilds the matrix with today's correlations (positive definite).
- pT = kpt / |rInv| and η = asinh(tanL) follow from the new parameters.
- The random draws depend on (run, lumi, event, track) only, never on the allocation: two allocations applied to the
  same track use the same draws, so allocations can be compared track by track.
- Use the file of the production's own scenario. The tables are changes relative to refit v3 with payload set v1.
- **Not recomputed:** the hardware words (`hw*`) and `spixCompactWord`. Do not read them beside emulated values.
- The `otTp_rInv` sign and scale must be those of `L1TSmartPixelsExtTrack_rInv` (the fit used q·kpt/pT of the
  particle with kpt from the file's description and the sign that makes the residual centred).

## Model (what is inside the file)

Source: the extended-collection scan (canon_v5 TTbar files 5, 7, 8, 9, 10; 500 events and 132,175 tracks per
scenario; every extended track, with or without a particle). For every track it stores today's result, the
allocation's result, and the allocation's refit on today's clusters ("forced").

- **Precision part** (every track that is refit today): each parameter gets a noise drawn from the measured
  distribution of (forced − today), in units of the error the allocation adds on that track, scaled per cell so the
  68 % width of the residual matches the forced refit's; d0, z0, tanL, 1/R and φ0 are tied by a Gaussian copula. The
  covariance diagonal is scaled by a fitted function of today's σ with its measured scatter. The head outputs and
  χ²-like columns follow a linear map in their natural variable (logit, log) with a measured residual. Hit counts and
  the layer mask do not change.
- **Hit-choice part** (with the measured share per cell: 9–35 % of tracks depending on allocation and scenario): the
  tracks whose result moves by more than 1 σ of today's error in d0 or z0 beyond the precision part, or whose refit
  flag or layer mask changes. Such a track takes everything from one donor track of the same cell: for a track with a
  particle the residual to truth is replaced by the donor's (in units of today's σ); covariance ratios, changes of the
  head outputs, hit counts, layer mask and χ²-like columns come from the same donor.
- **Cells** use what today's production stores: refit pT (2–3, 3–5, ≥ 5 GeV), |η| (0–1.1, 1.1–1.8, ≥ 1.8), window
  (prompt |d0| ≤ 0.02 cm, displaced, not refit today), largest window multiplicity (≤ 1, 2, 3–5, ≥ 6), clean-score
  tercile, hit count, whether the track has a particle and, for those, today's pull class against the particle.

## Closure (cross-fit by event: fitted on half the events, tested on the other half, both ways; 500 events)

Pre-declared tolerance per check: the largest of 25 % of the allocation's own change from today, a floor (2 % for
widths), and 3 sd. Numbers in `checks/param_closure_<scenario>.json`.

| check | AAAA | AAAI | IAAA |
|---|---|---|---|
| d0 / z0 68 % width per cell (6 cells × 2 × 29 allocations = 348): passing | 302 (87 %) | 299 (86 %) | 264 (76 %) |
| … emulated within 5 % / 10 % of the real allocation | 80 % / 97 % | 80 % / 93 % | 68 % / 91 % |
| … median (emulated − real) / real | +1.4 % | +1.9 % | +2.3 % |
| prompt share beyond 3 σ (116 checks): passing | 114 | 113 | 100 |
| prompt efficiency at fixed b/c efficiency and share with \|d0\|/σ > 3 (116): passing | 112 | 114 | 105 |
| allocations with every check passing | 3 of 29 | 5 of 29 | 0 of 29 |
| classifier, the four tagger parameters (1/R, tanL, z0, d0): AUC real vs emulated, 4/4/4/4 · 6/6/0/4 · whole sensor | 0.515 · 0.507 · 0.535 (pass) | 0.517 · 0.509 · 0.535 (pass) | 0.520 · 0.510 · 0.539 (pass) |
| classifier, all tagger track inputs (+ σ(d0), σ(z0), IT hits, six heads) | 0.892 · 0.827 · 0.925 (**fail**, tolerance ≈ 0.61) | 0.895 · 0.818 · 0.926 (**fail**) | 0.905 · 0.833 · 0.939 (**fail**) |

Reading:
- **Widths:** the emulation is a few percent too wide (96–98 % of the failing cells are on that side; median miss
  3 % in AAAA / AAAI, 5 % in IAAA; largest 17–21 %). Where an allocation changes the width by little, the 2 % floor
  is the tolerance, and with 500 events that is tight: by the letter almost every allocation has at least one
  failing cell. Treat width differences between two allocations below about 5 % as not resolved by this tool.
- **Share of tracks in the hit-choice part:** reproduced (e.g. 4/4/4/4 in AAAA: 0.181 emulated, 0.184 real).
- **Joint behaviour:** a classifier cannot tell emulated from real tracks on the fitted parameters, but it can once
  σ(d0), σ(z0) and the head outputs are added. In the real allocation these are exact functions of the track (a
  Kalman covariance; tree outputs of 38 inputs); a table with a random residual reproduces their distributions
  (head medians and 16 / 84 % quantiles agree to about 0.1 in the log) but not those functional relations.
  A tagger trained or evaluated with these inputs across allocations sees something a real allocation would not
  give. Parameters-only comparisons are covered.
- **Tracks sharing a jet:** pairs of tracks within ΔR < 0.4 are both in the hit-choice part 1.4–2.1 times more
  often than independent tracks would be (real); the emulation gives 1.2–2.0 through the multiplicity conditioning.
  Jet-level spreads are therefore somewhat too small.
- **Slim tier against canon_v5** (`checks/slim_tier_identity.json`): 61 quantities per scenario (d0 and z0 widths and
  pull widths per cell, head-output quantiles, refit fraction), 600 slim-tier events against 500 canon_v5 events:
  none differs by more than 3 sd (largest 2.6 sd). The head reader used here reproduces the slim tier's stored
  `head_*` columns to 1e-5.

## Deviations from PLAN.md 7b and the statistics review (accepted by the coordinator, listed here as required)

- The share of the hit-choice part is conditioned on today's largest window multiplicity in four classes and, for a
  track with a particle, on today's pull class against the particle (truth), with shrinkage towards coarser cells
  (order pT, |η|, tercile, pull, multiplicity) in place of minimum counts. Without them the emulation was 3–7 % too
  wide; the multiplicity is the strongest predictor of a track changing clusters (about 10 % at 1, 40–45 % at 2,
  60–70 % from 3 on).
- The hit-choice part holds only tracks that move materially beyond the precision part (1 σ), not every track with a
  changed cluster: most cluster changes are swaps between a particle's two clusters on overlapping modules (code
  review round 2). Adding a donor's (free − forced) on top of the precision part, as the review proposed, was tried
  and was worse; the donor replaces the residual.
- Donors are taken from the receiving track's pull class, not from its layer-mask class.
- The precision noise is in units of the error the allocation adds on the track, not of today's error; the
  covariance ratio is a line in ln σ with scatter, not a per-cell median.
- Not tested and not shipped: information additivity of the precision part and interpolation between scanned steps
  (the 30 quantization scenarios cannot test them). Only directly run allocations exist.
- Hardware words are not recomputed. Head retraining per allocation is not emulated (deployed heads only).

## What it cannot carry

- Everything built from the tracks before the tagger reads them stays as produced: particle-flow candidates, PUPPI
  weights, jets, vertex association.
- Tracks are drawn one by one (see "Tracks sharing a jet").
- Tables come from TTbar; use on another process is a transfer to be checked.
- The angles are placeholders (the barrel-trained network on barrel and discs, the CNN stand-in for clusters
  without angle truth); position-bit effects are the robust part.
- The refit's seed model was fitted on prompt tracks; its limitation for particles born beyond IL1 is carried
  unchanged. Correlations between the fitted parameters stay today's.
- In-sample: the shipped tables are fitted on the same 500 events the closure cross-fits.

## Files

| file | content |
|---|---|
| `spixbits_<scenario>.json.gz` | the correctionlib file (description field: allocations, fit sample, commit, payload hash, kpt, tercile edges) |
| `spixbits_apply.py` | reference helper (numpy, scipy, correctionlib) |
| `export_summary.json` | sha256 of each file; helper against the fit code on 20,000 tracks: parameters within 0.005 of today's σ |
| `checks/` | closure per scenario and the slim-tier identity check |
