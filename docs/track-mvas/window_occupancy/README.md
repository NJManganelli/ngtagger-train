# Clusters in a naive outer-tracker search window, per inner surface and |η|

2026-11-21, 20:38 CST. All SmartPixels clusters inside a search window around each outer-tracker track's extrapolation:
- the extrapolation is the OT-only helix, with no update from any inner cluster ("naive");
- the window is sized so that the track's own cluster falls inside for 98 % or 99 % of the tracks that have one on that
  surface.

TTbar, 200 pileup, study tier. Positions only: the angles (placeholders) and the cluster network (a stand-in) play no
part here.

## Answer first

1. **The z direction sets the window, and the last percent of containment is expensive.**
   - The r-φ half-widths are 1-6 mm.
   - The z half-widths at 98 % are 3-8 mm in the central barrel and 2-4 cm on IL1 forward; on the discs the r
     half-widths are 3-12 mm. At 99 % the z half-widths are already 1.5-2.3 cm in the central barrel.
   - Cause: on IL1 and IL2, 0.2-1.2 % of the tracks' own clusters lie more than 3 cm away in z, because the OT track's
     z0 has a centimetre-scale tail [measured, files 1, 2, 3, 5].
   - So 98 % → 99 % multiplies the IL1 occupancy by about 3-5 in the central barrel (|η| < 0.1: mean 6 → 30).
2. **98 % window, the numbers that matter for slots** (clusters per crossing, the own cluster included):

   | where | mean | 90 % of crossings at most | 99 % at most |
   |---|---|---|---|
   | IL1, \|η\| ≤ 0.9 | 6-10 | 10-16 | 14-36 |
   | IL1, \|η\| ≥ 1.3 | 52-73 | 82-114 | 119-257 |
   | IL2, \|η\| ≤ 0.9 | 2.3-3.3 | 4-6 | 6-11 |
   | IL3, IL4, \|η\| ≤ 0.9 | 1.1-1.7 | 2-3 | 3-5 |
   | ID1 / ID2, \|η\| ≥ 2.1 | 22-25 / 16 | 33-41 / 27-29 | 44-58 / 40-45 |
   | ID3 / ID4, \|η\| ≥ 2.1 | 8 / 4 | 14-15 / 8 | 23-25 / 14 |

3. **Fixed slots without a selection** (every cluster in the window gets a slot), share of crossings that fit in
   2 / 4 / 8 slots, all |η|, 98 % window:
   - IL1: 0.02 / 0.07 / 0.24
   - IL2: 0.29 / 0.53 / 0.74
   - IL3: 0.79 / 0.95 / 0.99
   - IL4: 0.96 / 1.00 / 1.00
   - ID1: 0.14 / 0.28 / 0.47
   - ID2: 0.20 / 0.39 / 0.61
   - ID3: 0.31 / 0.55 / 0.80
   - ID4: 0.42 / 0.71 / 0.93

   At 99 % the same shares are much lower (IL1: 0.00 / 0.00 / 0.01). **Only the outer barrel layers (and ID4) fit a
   handful of slots; IL1, IL2 and the inner discs need a selection or a summary.**
4. **Containment is 98-99 % everywhere, not only on average.** On the held-out files 7-10 (the windows were sized on
   files 1, 2, 3, 5), per surface:
   - the 98 % window holds 98.2-98.3 %; per pT class 97.4-99.2 %;
   - the 99 % window holds 99.2-99.3 %; per pT class 98.6-99.7 %;
   - per surface and benchmark |η| (tables): 96.9-98.9 % for the 98 % window and 97.5-100 % for the 99 % window. The
     lowest values are on lines with a few hundred crossings or fewer (IL2 at |η| 2.1-2.3: 324; IL3 at |η| 1.7-1.9: 45).
   - The 5-10 GeV class runs slightly low in the 98 % window (97.4-98.2 %; the error is about 0.3-0.5 %).
5. **Fast forward tracks have long windows.** Above 10 GeV the core shrinks but the centimetre-scale z tail does not,
   so at |η| ≈ 1.8 the high-pT window holds more clusters on IL1 and IL2 than the low-pT one (pT figures). These tracks
   are 3 % of all crossings.

## What was done

- **Events:** the study tier (canon_v5, AAAA files, whose `L1TTrack` and cluster tables equal the other detector
  scenarios'), TTbar 200 pileup, files 1, 2, 3, 5, 7, 8, 9, 10 (800 events). **TTbar files 4 and 6 are not read**
  (the background study's `nano_path` refuses them).
- **Tracks:** every `L1TTrack`, no selection: 149,905 tracks crossing at least one inner surface, 637,308 crossings.
  - Fakes (no matched particle) are included in the counts.
  - The OT-only helix gives the crossing: barrel nominal radius with |z| < 20.5 cm; disc nominal |z| with
    3 < r < 16 cm.
- **Projection:** the OT helix at each cluster's own radius (barrel) or z (discs), in global coordinates; the helix
  convention is the background study's (`fisher_condensate/common.py`).
  - u = r·Δφ;
  - v = Δz on the barrel, Δr on the discs.
- **Window: a rectangle |u| < W_u, |v| < W_v.**
  - Why a rectangle: two comparators per cluster in hardware, no multiplications. u and v are driven by different track
    parameters (curvature and φ0 against z0 and tan λ), so a product of two intervals is the natural shape. An ellipse
    pays off only for correlated Gaussian residuals, and these are not Gaussian.
  - Parametrization, from the OT track's pT and |η| (reconstruction only), per surface and |η| cell of 0.1:
    - **shape:** per direction, s(pT) = √(A² + (B/pT)²) (a resolution-and-scattering form), fitted to the per-direction
      (1 − (1 − T)/2) quantile of the own-cluster residuals in pT bins;
    - **W = k × s(pT).** For pT < 5 GeV, (k_u, k_v) is the smallest-area pair that holds the target. For 5-10 and
      ≥ 10 GeV, a per-direction quantile with the miss budget split.
    - The target is the nominal one plus 0.25 % plus one binomial error (at most 0.25 %), so the held-out files reach
      it.
    - Cells with fewer than 300 own-cluster pairs are pooled with neighbouring cells.
  - Parameters at the benchmark |η|: `tables.md`. All of them: `/Volumes/WDMac/smartpixels_scratch/window_occupancy/windows.json`.
- **TRUTH-ONLY:** the own cluster (cluster `tpIdx` equal to the track's `tpIdx`) is used only to size the windows (files
  1, 2, 3, 5) and to check containment. The counts read no truth.
- **The count:** every SmartPixels cluster of that surface inside the window, **the own cluster included**, per track
  crossing.
- **Benchmark |η| lines:** ±0.1 around 0.4, 0.8, 1.4, 1.8 and 2.2. One-sided at the ends: |η| < 0.1 for 0.0, and
  |η| ≥ 2.3 for 2.4 (OT tracks reach about 2.4-2.5). A line appears in a panel only with at least 200 crossings; the
  numbers of crossings are in `tables.md`.
- **Not reused:** neither the background study's 68 %-width table (`window_width_payload.json`) nor the refit's 4σ
  window. This window is sized anew.
- **Choices made on the way, each visible in the code:**
  1. separate r-φ and z factors, after a common factor had inflated r-φ to cover the z tail;
  2. tail-following shapes and pT classes, after a pooled factor had under-covered fast tracks (95-97 %);
  3. per-direction quantiles for the small pT classes, after a two-dimensional search had overfitted them and produced
     windows up to ±10 cm in z.

## Figures

The 98 % and 99 % windows differ visibly (×3-5 in IL1 occupancy), so both are shown.

Layout of every figure: eight panels (IL1-IL4 top, ID1-ID4 bottom); one line per benchmark |η|, or per pT class.
- x: the number of clusters in the window, linear up to 10 and logarithmic above in panels that reach beyond 15; the
  last bin is the overflow.
- y: the fraction of crossings (log), or the fraction with at most N clusters.
- Colours: the reference categorical palette in fixed order, with alternating solid and dashed lines as a second
  encoding. The palette's colour-blind check could not be run (no Node.js); the line styles and the tables carry the
  identity.

| figure | 98 % window | 99 % window |
|---|---|---|
| distribution, by \|η\| | [PNG](occupancy_w98_distribution.png), [SVG](occupancy_w98_distribution.svg) | [PNG](occupancy_w99_distribution.png), [SVG](occupancy_w99_distribution.svg) |
| cumulative, by \|η\| | [PNG](occupancy_w98_cumulative.png), [SVG](occupancy_w98_cumulative.svg) | [PNG](occupancy_w99_cumulative.png), [SVG](occupancy_w99_cumulative.svg) |
| by pT at \|η\| 0.3-0.5 | [PNG](occupancy_w98_pt_eta0p4.png), [SVG](occupancy_w98_pt_eta0p4.svg) | [PNG](occupancy_w99_pt_eta0p4.png), [SVG](occupancy_w99_pt_eta0p4.svg) |
| by pT at \|η\| 1.7-1.9 | [PNG](occupancy_w98_pt_eta1p8.png), [SVG](occupancy_w98_pt_eta1p8.svg) | [PNG](occupancy_w99_pt_eta1p8.png), [SVG](occupancy_w99_pt_eta1p8.svg) |

![98 % window, cumulative](occupancy_w98_cumulative.png)

![98 % window, distribution](occupancy_w98_distribution.png)

## Tables

`tables.md`:
- per surface and benchmark |η|: crossings, mean, median, 90 %, 99 %, 99.9 % and maximum of the count; the median
  window half-widths; the achieved containment, held out and on the sizing files;
- containment per pT class on the held-out files;
- the window parameters at the benchmark |η| cells.

## Code and data

- `~/smartpixels/scratch_local/track_mvas_unattached_clusters/window_occupancy.py`:
  - `pairs`: own-cluster residuals;
  - `fit`: the windows;
  - `count`: occupancy and containment per crossing.
- `~/smartpixels/scratch_local/track_mvas_unattached_clusters/window_occupancy_report.py`: figures and tables.
- Outputs: `/Volumes/WDMac/smartpixels_scratch/window_occupancy/` (`own_pairs.npz`, `windows.json`, `counts_fNN.npz`).
- Runs:
  - each step dry-run first on 5 events;
  - the full count took 20 s for 800 events, peak 0.61 GB;
  - the report peaked at 0.35 GB;
  - all outside the lane, below 1.5 GB.
