# `_OTBRGBL` track records: the ranking + broken-line chain's own tracks, for track MVAs

Written 2026-11-26 (phase 4 of the OT track-finding study; plan and results in
`~/smartpixels/doc-archive/ot-track-finding-br-gbl/PLAN.md` and `RESULTS.md`). Produced by `rec_prompt.py`,
`dchain.py run` (extended records) and `rec_disp.py` in `~/smartpixels/scratch_local/ot_tf_brgbl/`, driven by
`run_p4.py`; closure by `p4closure.py` (`closure.json` here).

## Files and roles

One pair of files per chain and nano file, `<chain>_<sample>_fNN.npz` (inputs) and `<chain>_truth_<sample>_fNN.npz`
(truth), `<chain>` = `prompt` or `displaced`, `<sample>` = `ttbar` or `htt`. Both files of a pair have the same
length and the same track order (`track_index`).

| role | files |
|---|---|
| training | TTbar 1, 2, 3, 5, 7 |
| validation | TTbar 8 |
| test | TTbar 9, 10 |
| second test | H→ττ 1, 2, 3, 4, 5 |

TTbar 4, 6 and H→ττ 7, 8 were never opened. **In-sample note:** the chain's ranking forests, seed filter, coefficient
tables and field correction were trained on TTbar 1, 2, 3, 5, 7, so the tracks of those files are in-sample for the
chain (slightly cleaner than on unseen files).

**Truth columns are only in the `*_truth_*` files.** Never use them, or anything derived from them, as an MVA input.

## The chains

- **prompt**: the rule's end state of phase 3. 4-parameter seeded broken-line fit, d0 = 0. Ranking forests 50 × 3.
  Coefficient table `fittab_p2c_qxf2.pkl`: the charge bit in the key, with its fallback, the D1D2 / D3D4 sets
  charge-averaged. The field correction after the fit. τ 0.6, price 50, χ²/ndf < 30, 62 slots.
  One track per kept seed after duplicate removal.
- **displaced**: the rule's displaced end state at the loose working point (a). Triplet seeds (ported front end, seed
  filter), 5-parameter broken-line fit, τ 0.3, price 50, no χ² cut. The field correction after the fit (the
  physicist's ruling: yes for this chain, never for the hybrid). Kept displaced-seed tracks after the nonant rule and
  the duplicate removal, against each other and against the prompt side.
  - That prompt side is the 62-slot chain with the phase-2 table (as in the phase-3 point (a)), not the prompt
    file's end state. Its tracks are not in these files.

## Conventions

- **Surfaces**, always in this order, index 0-10: **L1, L2, L3, L4, L5, L6, D1, D2, D3, D4, D5.** The discs are those
  on the track's own side of the detector.
  - The seed's own stubs are not in the per-surface arrays: the chain does not project onto the seeding layers.
  - Prompt seeds have 2 stubs, displaced seeds 3; they are in the `seed_stub_*` columns.
- **Units:**
  - 1/R in 1/cm, signed as the chain's helix (the sign of the bending; the sign relative to the particle charge is
    fixed per collection, the median of 1/R × charge);
  - φ0 in rad; tan λ dimensionless; z0, d0 and positions in cm;
  - residuals in cm; ranking scores in [0, 1], −1 where there is none.
- **Stub indices** are the positions in the event's `L1TOTStub` collection of the nano (`nL1TOTStub` order); −1 where
  absent.
- **Residual definitions** (`geom.residuals` / `geom.residuals_d0`, the fit's own):
  - **u** = r (φ_stub − φ_helix(r_stub)), in r-φ.
    - For 2S disc stubs, u is taken at the helix radius r_T(z) with the strip angle term: u = r (φ − φ_helix(r_T)) +
      α (r_T − r).
  - **v** = z_stub − z_helix(r_stub) for barrel PS stubs, and the same at the measured radius for PS disc stubs.
    v is NaN for 2S stubs.
  - Residuals are in the track's own frame (not mirrored for η < 0).
- The fit is one linear step from the seed: fitted parameters = seed + K x, with x the residuals against the seed
  helix (`u_seed`, `v_seed`) and K the coefficient set of the track's key.

## Input columns (`prompt_*.npz`, `displaced_*.npz`)

Per track, n tracks; [n, 11] means per surface in the order above.

| column | shape, type | definition |
|---|---|---|
| `run`, `lumi`, `event` | [n] int32, int32, int64 | the event's identity, from the nano's `run`, `luminosityBlock`, `event` |
| `ev_index` | [n] int32 | event position in the nano file (0-based) |
| `nonant` | [n] int8 | processing nonant 0-8 of the track's seed |
| `track_index` | [n] int32 | position of the track in this file, 0..n−1 (the same in the truth file) |
| `seed_type` | [n] int8 | prompt: 0 L1L2, 1 L2L3, 2 L3L4, 3 L5L6, 4 D1D2, 5 D3D4, 6 L1D1, 7 L2D1; displaced: 8 L2L3L4, 9 L4L5L6, 10 L2L3D1, 11 D1D2L2 |
| `rinv`, `phi0`, `tanl`, `z0` | [n] float | fitted parameters, field-corrected (the chain's output, the default) |
| `d0` | [n] float | displaced only: fitted d0 (the field correction leaves it unchanged) |
| `rinv_nofield`, `phi0_nofield` | [n] float | the same before the field correction (the fit's own helix) |
| `d0_nofield`, `tanl_nofield`, `z0_nofield` | [n] float | displaced only: the full uncorrected set (equal to the corrected d0, tan λ, z0) |
| `seed_rinv`, `seed_phi0`, `seed_tanl`, `seed_z0` (`seed_d0` displaced) | [n] float | the seed's parameters |
| `seed_stub_inner`, `seed_stub_outer` (prompt); `seed_stub_inner`, `seed_stub_middle`, `seed_stub_outer` (displaced) | [n] int32 | the seed's stub indices |
| `seed_bend` | [n, 2] / [n, 3] float32 | the seed stubs' bend (the nano's `L1TOTStub_bend`, strips) |
| `seed_bendres` | [n, 2] float32 | prompt only: the seed stubs' bend − predicted bend (the chain's bend table at the seed's 1/R) |
| `present` | [n, 11] bool | a stub of this surface is in the fit |
| `stub_index` | [n, 11] int32 | its L1TOTStub index, −1 if absent |
| `ps` | [n, 11] bool | the stub is a PS stub (False where absent) |
| `score` | [n, 11] float32 | ranking score of the chosen stub, −1 if absent |
| `best_score` | [n, 11] float32 | best ranking score of any candidate on the surface (the top choice), −1 if no candidate. It differs from `score` where the second choice was used, and is set where the top choice was below τ or skipped |
| `second_choice` | [n, 11] bool | the stub is the surface's second choice (the B fit, on the least certain surface) |
| `skipped` | [n, 11] bool | the surface's kept top choice was removed by the chosen skip option |
| `u_seed`, `v_seed` | [n, 11] float32 | the fit's input residuals against the seed helix, as the fit uses them; NaN if absent (v also for 2S) |
| `u_fit`, `v_fit` | [n, 11] float32 | residuals against the fitted helix before the field correction (`fitmodel.x_of` / `fitmodel5.x_of5` at the fitted parameters). The fitted parameters are the track's at the vertex; the broken line's kinks absorb the multiple scattering, so these residuals include the scattering displacement (median \|u_fit\| about 0.5 mm on clean prompt tracks, larger than \|u_seed\|) |
| `bend` | [n, 11] float32 | the stub's bend (strips), NaN if absent |
| `bendres` | [n, 11] float32 | the chain's bend residual: bend − the bend predicted from the seed's 1/R by the chain's bend table, NaN if absent |
| `chi2`, `ndf`, `chi2ndf` | [n] float32, int16, float32 | the fit's χ² of the chosen option (the seeded broken-line fit with scattering), its number of measured coordinates, and their ratio (the quantity the χ² cut uses) |
| `chi2_rphi`, `chi2_rz` | [n] float32 | the fit's `chi2` split exactly into its r-φ and r-z parts: per coordinate x_i (P x)_i, with x the fit's input residuals (`u_seed`, `v_seed`) and P the coefficient set's precision matrix of the chosen option (a skip removed by the Schur complement, as the chain does), summed over the u and over the v coordinates; `chi2_rphi` + `chi2_rz` = `chi2` (checked per track). The scattering correlations sit in P, so a part can in principle be negative. No bend term: the chain's χ² has none (the bend enters through `bendres` and the ranking) |
| `option` | [n] int8 | the chosen option: 0 the top choices; 1-11 the top choices with surface number `option` skipped (1 = L1 ... 11 = D5, index `option` − 1); 12 the second choice on the least certain surface; 13-23 that with surface number `option` − 12 skipped |
| `nstub` | [n] int8 | stubs in the track, the seed's included |
| `hit_mask` | [n] int16 | bit k set if surface k (order above) is present |

## Truth columns (`*_truth_*.npz`; never as inputs)

| column | type | definition |
|---|---|---|
| `track_index` | int32 | as in the input file |
| `tp_index` | int32 | the matched particle: its index in the event's `L1TTP` collection, −1 for a fake. The rule emulates TTTrackAssociator's looselyGenuine: the unique particle credited (inner or outer cluster) on at least n − 1 of the n stubs, with at most one stub uncredited |
| `label_loose` | bool | `tp_index ≥ 0` |
| `label_clean` | bool | matched, and every stub of the track (seed stubs included) has the particle on its inner or outer cluster |
| `stub_of_particle` | [n, 11] bool | per surface, the stub has the matched particle on a cluster (False for fakes and absent surfaces) |
| `seed_stub_of_particle` | [n, 2] / [n, 3] bool | the same for the seed stubs |
| `tp_pt`, `tp_eta`, `tp_phi0`, `tp_d0`, `tp_z0` | float32 | the matched particle's L1TTP values (GeV, rad, cm); NaN for fakes |
| `tp_vx`, `tp_vy`, `tp_vz`, `tp_rprod` | float32 | its production vertex and transverse production radius (cm) |
| `tp_charge`, `tp_bx`, `tp_evt`, `tp_pdgId` | int | charge, bunch crossing, event (0 = signal), PDG id |
| `tp_prompt` | bool | prompt only: the particle is in the study's prompt efficiency definition (bx 0, pT > 2 GeV, \|η\| < 2.4, \|z0\| < 15 cm, \|d0\| < 1 cm, charged, ≥ 4 stubs on ≥ 4 layers) |
| `tp_displaced` | bool | displaced only: the particle is in the study's displaced efficiency definition (bx 0, pT > 2 GeV, \|η\| < 2.4, \|z0\| < 30 cm, 0.1 ≤ \|d0\| < 10 cm, charged, production radius < 20 cm, ≥ 4 stubs on ≥ 4 layers; `dchain.displaced_particle`) |

Duplicates are tracks with the same (`ev_index`, `tp_index`), `tp_index` ≥ 0. The chain's evaluation keeps, per
particle, the one with the most stubs, then the lowest χ²/ndf.

## Closure

`closure.json`; summary in RESULTS.md, phase 4.
- **Prompt**, on validation TTbar 8, test TTbar 9, 10 and H→ττ 1-5: the recorded tracks equal the end state's final
  records array for array, and they reproduce its evaluation exactly.
- **Displaced**: the recorded tracks equal point (a)'s field-corrected records, and they reproduce its efficiency,
  fakes, duplicates and pooled resolutions exactly.
