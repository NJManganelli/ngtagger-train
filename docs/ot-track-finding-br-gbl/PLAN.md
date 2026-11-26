# Ranking plus broken-line fit for initial track finding on the track-finding processors: plan

Written Wed Nov 25 18:04 CST 2026 (`date`), before any number of this study was computed.

**The question (the physicist, 2026-11-25).** Can the SmartPixels chain's approach — per-surface ranking forests
on the candidates around a projection, then the broken-line fit with precomputed coefficient tables, with left-out
surfaces taken from one fit by subtraction — do the initial track finding on the outer-tracker track-finding
processors, from OT stubs alone, starting from the hybrid's prompt seeds? Compared with the hybrid (tracklet
seeding, stub matching, Kalman filter): efficiency, fakes, duplicates, resolution, latency, FPGA resources. Track
quality MVAs are out of scope.

**Terms (each in one sentence).**
- **Seed:** a pair of stubs on one of the hybrid's eight prompt seeding layer pairs that passes its seeding cuts; its
  helix (1/R, φ0, tan λ, z0, with d0 = 0) is the two-stub helix through the stubs and the beamline.
- **Genuine seed:** both seed stubs are credited to one simulated particle (either cluster of each stub); otherwise
  the seed is **fake**.
- **Surface:** one of the 11 OT detection surfaces, barrel layers L1-L6 and discs D1-D5 (the disc on the side of the
  seed's tan λ); a **projection surface** is every surface the seed's helix crosses other than its two seed surfaces.
- **Own stub:** a stub on a projection surface credited to the particle of a genuine seed.
- **Window, slot, score, top choice, second, skip by choice, price, coefficient set, removal χ²:** as in
  `doc-archive/br-gbl/ALGORITHM.md` section 0, with stubs in place of SmartPixels clusters and the seed in place of
  the OT track.
- **Nonant-event:** the stubs and seeds of one nonant (one track-finding processor) in one event.

Truth (the simulated particle, its credits on stubs) is used only for labels, the window and table building, and
evaluation; the algorithm never reads it. Every model input list is screened by name (`otcommon.refuse_truth_inputs`).

---

## 1. Data and file roles

- canon_v5 nano, detector scenario AAAA only (OT stubs and the hybrid's tracks do not depend on the IT scenario).
- **Never opened:** TTbar files 4 and 6, H→ττ files 7 and 8, in any scenario (`otcommon.nano_path` refuses them).
- **Roles (declared):** training TTbar 1, 2, 3, 5, 7; validation TTbar 8 (primary for every choice); test TTbar 9,
  10; second test sample H→ττ 1-5 (not used for any choice).
- Inputs: `L1TOTStub_*` (positions, bend, module flags), `L1TOTStubDTC_*` (stub copies per nonant and DTC link,
  integer frame words), `L1TTrack_*` and `L1TTrackStub_*` (the hybrid's prompt tracks and their stubs, the reference),
  `L1TTP_*` and the stub truth columns (labels and evaluation only).
- Events of different files are never paired; all comparisons with the hybrid are on the same events of the same file.

## 2. Seeding (stage 1)

**Primary: the hybrid's own prompt seeding, emulated, without truncation.**
- Code: a copy of `ngtagger-train/eval_refitq/combinatorics/ot_chain.py` (+ `ot_dtc.py`, `cmssw_kf.py`, the CMSSW
  LUT dump `luts/`), CHAIN_VERSION 6, discs on, read-only copy in `scratch_local/ot_tf_brgbl/hybrid/`. It was checked
  against CMSSW production in WP-D / WP-Disc (96-98 % identical stub sets with the full chain).
- Per nonant, on every stub copy the DTCs deliver to it (`L1TOTStubDTC`, region = nonant), for the eight prompt seeds
  L1L2, L2L3, L3L4, L5L6, D1D2, D3D4, L1D1, L2D1:
  - the VMRouter cuts on the inner stub (L2 |z| ≥ 50 cm, and ≥ 52 cm for L2L3; L1 of the overlap seeds |z| ≥ 70 cm;
    L1, L3, L5 of the barrel seeds |z| ≤ 95 cm; D1 / D3 PS stubs with r ≤ 55 cm);
  - the tracklet engines' r-z windows and stub-pT (bend) tables from the LUT dump, per TrackletProcessor wiring;
  - the tracklet calculator in integers: |1/R| below the 1.91 GeV cut, |z0| < 15 cm (L1L2, disc and overlap seeds) or
    22.5 cm (L2L3, L3L4, L5L6), the in-sector window at r = 55 cm (±0.005 rad); the disc and overlap protections
    r2 ≥ r1 + 2.0 / 1.5 cm.
- **No truncation:** none of the hybrid's input-memory caps, step caps (108 / 156) or memory sizes (128 per router,
  15 per bin) are applied. (The hybrid's caps-on seed count is reported beside it for reference.)
- Seed parameters: the float exact two-stub helix of `exacttracklet` (the hybrid's KF prior), φ0 made global.
- A seed formed in two neighbouring nonants is counted in each: each processor computes it.

**Validation of the builder against the hybrid's surviving seeds.** For each `L1TTrack` of the eight seed types,
its final stubs on the two layers of its `seedType`. Reproduced if the builder formed a seed of that type with
exactly those two stubs in the track's φ sector. Expected below 100 %: merged duplicate removal can replace a
seed-layer stub (WP-D: 22 % of merged tracks). **Material failure:** fewer than 90 % reproduced. Minor otherwise.

**Reported:**
- seeds per nonant-event: mean, 99 %, 99.9 % points, per seed type and in all; sizing on training + validation TTbar
  (5,400 nonant-events), test reported as the check of the sizing (share of test nonant-events beyond it);
- genuine and fake seeds per nonant-event;
- the share of prompt particles with at least one genuine seed (definition in section 7);
- reference: the same with the hybrid's input caps on.

**Desk cost right after stage 1** (section 8), then an interim message to the physicist. **Stop rule:** if even the
smallest forests give more than 3 × the Apollo's LUTs, stop and report why.

## 3. Projection, windows and slots (stage 2)

- **Crossings at the real module edges, from the stub positions (no truth):**
  - barrel layer crossed when the helix |z| at the layer's module radius is within the layer's stub |z| range
    (L1-L3 to 119.9 cm, L4-L6 to 115.2 cm). The module radius is a table of the median stub radius in |z| bins of
    2 cm per layer (tilted rings in L1-L3), with the helix z evaluated twice (radius, then z, then radius);
  - disc crossed when the helix radius at the disc's mean |z| is inside the disc's stub radius range (D1, D2
    23.7-104.9 cm; D3-D5 33.2-104.9 cm).
- **Projection surfaces:** every crossed surface except the seed's two (not only the hybrid's wired targets;
  alternative: the wired targets only, which would lose crossings the hybrid does not search).
- **Stubs searched:** the stub copies the DTCs deliver to the seed's nonant.
- **Measured coordinates (residuals against the seed helix, all at the stub's own position):**
  - barrel PS: u = r_s · (φ_s − φ_helix(r_s)), v = z_s − z_helix(r_s);
  - barrel 2S: u as above; the z difference is a ranking input only (5 cm strips);
  - disc PS: u as above, and v = z_s − z_helix(r_s), the z difference at the stub's radius, which is linear in z0
    and tan λ (the review's lesson; not the radial difference at the disc's z);
  - disc 2S: u at the helix radius at the stub's z, corrected along the strip by the strip angle α
    (u = r_s (φ_s − φ_helix(r_T)) + α (r_T − r_s), with α from innerStrip and isFlipped as the hybrid's KF computes
    it; the sign of the α term fixed by the narrower own-stub residual on training files); the radial difference is a
    ranking input only.
- **Windows, sized the SmartPixels way:** a rectangle |u| < W_u, |v| < W_v per (seed type, surface, |η| bin of 0.2 to
  2.4, pT class from the seed's 1/R: < 3, 3-5, 5-10, ≥ 10 GeV). W_d = 1.1 × the 99.5 % point of |d| of the own stubs of
  genuine seeds (training files); a bin with fewer than 200 own stubs is merged with its neighbours, pT first, then
  |η|. Barrel 2S: W_v = the 99.5 % point too (it bounds the strip). Joint own-stub containment checked on validation
  (target ≥ 99 %).
- **Slots:** the candidates in the window sorted by d = √((u / W_u)² + (v / W_v)²) (ties: the stub's order in the
  nonant's stream). Slots per surface = the smallest integer k for which the own stubs lost to overflow (own stub in
  the window, not among the k nearest) are at most 0.1 % of own-stub crossings on training files. Any integer.
- **Window count:** the number of candidates inside the window (not capped), a ranking input.

## 4. Rankers (stage 3)

- **One forest per surface** (11), applied to every slot of that surface (one firmware instance per slot).
- **Inputs (names screened for truth):**
  - the candidate's u, v, u / W_u, v / W_v, normalized distance d, slot rank, the surface's window count;
  - bend residual Δb = bend − b_pred, with b_pred = (bend per unit 1/R of the stub's module class) × the seed's 1/R;
    module classes: surface, PS / 2S, tilted, and |z| / r bins of 0.1 (barrel) or r bins of 5 cm (discs); the table
    is the median of bend / (1/R) of genuine stubs of particles with pT > 3 GeV on training files (truth only builds
    this table, as CMSSW derives its bend tables from the geometry);
  - candidate module PS flag, tilted flag, candidate r and |z|;
  - seed 1/R, tan λ, z0, φ0 relative to the nonant centre, seed type, and the two seed stubs' bend residuals.
- **Sizes:** 50 trees × depth 3 (the SmartPixels size) and 20 trees × depth 3. Settings as SmartPixels: learning rate
  0.3, min child weight 20, subsample 0.8, 256 histogram bins, logistic, seed 1.
- **Training sample:** candidates of all seeds of the training files (genuine seeds: label 1 for own stubs, 0 else;
  fake seeds: all 0), at most 800,000 per surface, sampled uniformly.
- **Choice per surface:** top choice (highest score, ties to the nearer slot) kept if its score ≥ τ; the second is
  kept for the fit options. τ = 0.1 as SmartPixels, scanned on validation (section 9).
- **Two-step decision (declared):** one step (windows from the seed, like the hybrid's projections). A two-step
  (re-project after a first fit) is adopted only if the slot rule asks for more than 8 slots on any surface.

## 5. Fit (stage 4)

- **Model:** the broken-line linear Gaussian model (General Broken Lines conditional mean), 4 parameters (1/R, φ0,
  tan λ, z0; d0 = 0, beamline constrained as the seed). Measured: u (and v where measured, section 3) of the kept
  projected stubs against the seed helix. Estimate = seed + K x; χ² = xᵀ P x with P = Cov(x, x)⁻¹.
- **The seed's error is not an independent prior here.** The seed is a function of its two stubs, so its error and
  the projected stubs' residuals share noise and scattering sources. The model writes both as linear functions of
  the same sources (each stub's measurement noise; each scatterer's two kink angles) and takes K = Cov(target, x)
  Cov(x, x)⁻¹ exactly. Alternative (SmartPixels' form): an empirical prior covariance of the seed per |η| and pT,
  independent of the residuals; rejected because the correlation is not small for a two-stub seed.
- **Material:** inside the OT, the refit payload's material description (`material.json`, read-only: beam pipe, IT
  layers and discs, IT support tube, OT inner cylinder); OT modules per crossing: barrel PS 0.0449 / 0.0430 / 0.0422
  X0 (L1-L3), 2S 0.0189 X0 (trackerRecoMaterial values recorded earlier), disc PS 0.045 and 2S 0.019 X0 (assumed);
  path factor per crossing; Highland with the log term on the material crossed so far (the review's lesson).
- **Measurement errors from the sensors, no floors:** PS strips 100 µm / √12, macro-pixels 1.467 mm / √12; 2S strips
  90 µm / √12, length 5.025 cm / √12; tilted barrel z error scaled by the hybrid KF's (0.886 |z| / r + 0.504); disc PS
  v error = σ_r |tan λ|. Checked by pull cores of own stubs on training files; one scale per part (inner material, OT
  barrel, OT discs, measurement errors) is fitted only if a pull core is off by more than 15 %.
- **Coefficient sets (the hardware form):** key = (seed type, 11-bit projection-surface pattern, |η| bin of 0.1 to
  2.4, pT class < 3, 3-5, 5-10, ≥ 10 GeV, **z0 class** (2 bits: z0 · sign(η) in [−15, −5), [−5, 0), [0, 5), [5, 22.5])
  cm, the PS / 2S bit of each crossed disc); mirrored for η < 0. A set from training tracks needs ≥ 20 genuine seeds
  with their true own stubs in that key (average of their model K and P); every other key gets a set computed from
  the model at the key's centre (both charges averaged). Per-track coefficients are reported as the reference.
- **Options and choice:** top choice on every surface that has one; additionally the second on the one surface with
  the smallest margin (top score − second score); at most one skip by choice among the kept surfaces. So
  2 × (1 + n) combinations for n kept surfaces (n ≤ 9). Each skip from the full fit by subtraction (d − K_R
  (P_RR)⁻¹ z_R; χ² − z_Rᵀ (P_RR)⁻¹ z_R), as `skips.py`. Choice: lowest χ² + price × skips; price scanned on
  validation (25, 50, 100, 200). Alternative: SmartPixels' pairs (top or skip on one pair, top / second / skip on
  another), which does not map onto 4-9 OT surfaces.
- **Track accepted:** at least 2 projected stubs kept (4 stubs with the seed, as the hybrid's FitTrack rule), and
  χ² / ndf below a cut C chosen on validation (section 9).
- **5 parameters:** optional, only if time allows; not part of the comparison.

## 6. Duplicate removal (stage 5)

- Read from `PurgeDuplicate.cc` (merge mode): candidates sorted by the static seed rank {L1L2 1, L3L4 2, D3D4 3, D1D2
  4, L2L3 5, L2D1 6, L5L6 7, L1D1 8}; duplicates when they share the best stub on at least 3 layers.
- **Rule here:** per nonant-event, two accepted tracks are duplicates when they share at least 3 stubs (seed stubs
  included; each track has one stub per surface, so "shared stub" = "shared best stub on that layer"). Kept: the
  better seed rank (as above), then more stubs, then lower χ² / ndf. No merging of stub lists, no refit
  (alternative: the hybrid's merge and refit, which adds a second fit pass).
- A track is output by the nonant that contains its φ at r = 55 cm (the hybrid's consistentSector rule), so a seed
  formed in two nonants gives one output track.

## 7. Metrics, against the hybrid's `L1TTrack` on the same events

- **Prompt particle (efficiency denominator):** in time (bx 0), charged, pT > 2 GeV, |η| < 2.4, |z0| < 15 cm,
  |d0| < 1 cm at the point of closest approach, and credited on ≥ 4 OT stubs on ≥ 4 distinct surfaces
  (L1TrackNtupleMaker's OT-only rule). Also reported without the stub rule.
- **Track to particle:** the nano-only TTTrackAssociator emulation (`otcommon.track_tp`: the unique particle credited
  on ≥ n − 1 of the n stubs; ≥ 2 stubs with no credit veto), the same function for both chains.
- **Efficiency** against pT and |η|; **fakes** = accepted tracks with no particle, per event; **duplicates** = tracks
  beyond the first matched to the same particle, per event.
- **Resolutions** for matched prompt particles: 1/R, φ0, tan λ, z0; core (half 16-84 %) and 95 % (half 2.5-97.5 %)
  widths of (track − truth); also on the particles both chains find (paired).
- **Errors:** event bootstrap, 200 draws, paired (both chains on the same resampled events).

## 8. Latency and resources (marked [E] estimate, [M] measured, [L] looked up)

- **Cost basis:** `doc-archive/br-gbl/TRAINING_STUDY.md`, "Stages per unit at 360 MHz" (forest LUTs per instance from
  its 50 × depth 3 and 20 × depth 3 rows, fit DSPs, the projection and fetch rows); `ALGORITHM.md` section 11 (latency
  basis: multiply stage 3 clocks; adder level, compare or mux 1; choice-tree level 2; memory read about 2);
  `HARDWARE_ESTIMATE.md` (published track-finder latencies and BDT costs).
- **Device:** dual-VU13P Apollo, per VU13P 1,728k LUTs, 12,288 DSPs, 2,688 block RAM, 1,280 UltraRAM; LUT guide 70 %.
- **Rate:** one event per processor every 450 ns (18 time slices): 108 clocks at 240 MHz, 162 at 360 MHz. Pipelines
  = ⌈seeds per nonant-event at the 99.9 % point / clocks per event⌉ (fixed latency, no queue; the seeds of an event
  are read from the seeding step's memories over one period, as the hybrid's steps are). Truncation needed beyond
  that is stated.
- **Forest instances** = pipelines × Σ over the 11 surfaces of slots; LUTs = instances × LUTs per instance; fit DSPs
  = pipelines × DSPs per fit (multiplications of K x, the χ² and the removal terms of the chosen combinations).
- **Reference (hybrid):** the tracklet chain's published latency model (arXiv:1910.09970, Table 2: 3.92 µs for the
  9-sector, 18-slice design; arXiv:1706.09225 Table 1 for the demonstrator) and resources (arXiv:1910.09970 Table 4;
  arXiv:1706.09225 Table 2), the Kalman filter's (Schuh 2023, slide 19; arXiv:1910.12668), the 4 µs budget.

## 9. Choices on validation, and the decision rules

- **Tuned on validation (TTbar 8) only:** score threshold τ ∈ {0.05, 0.1, 0.2, 0.3, 0.5}, price ∈ {25, 50, 100, 200},
  acceptance cut C on χ² / ndf (scan). **Rule:** the highest prompt efficiency (pT > 2 GeV) with fake tracks per event
  no more than the hybrid's on the same file; ties to fewer duplicates. Then frozen for test.
- **Forest size:** both sizes reported; the smaller one is the recommended one if its efficiency is within 2 paired
  errors of the larger one on validation.
- **Verdict:**
  - **feasible:** resources within one Apollo at the 70 % LUT guide (and DSPs, block RAM, UltraRAM within the device),
    latency within the hybrid's ~4 µs budget, efficiency within 1 % (absolute) of the hybrid at fakes no higher;
  - **marginal:** one of these missed by less than a factor 1.5 (resources, latency) or 3 % (efficiency);
  - **not feasible:** otherwise, with the bottleneck named (seed rate, forest instances, fit DSPs, latency).

**Material and minor (declared).** Material: the seed builder below 90 % against the hybrid; a truth input in a
model; a test file used for a choice. Everything else (window containment slightly below 99 %, a pull scale needed,
a fit option dropped for time) is minor: documented here under deviations, and work continues.

## 10. Deviations from this plan

Recorded as they happen, each before the numbers it affects were seen (times CST).

1. **Window sizing and ranker labels use the stub's inner cluster (18:20).** The stub's position is its inner
   cluster's, and a stub credited to a particle only through its outer cluster carries another particle's position
   (WP-D0a: 1.3 cm median z offset in PS layers). Windows, slots and fit tables use own stubs whose inner cluster is
   the particle's, from seeds whose two stubs' inner clusters are the particle's. Ranker labels: inner cluster is the
   seed particle's. Efficiency and fake counting keep CMSSW's either-cluster rule (section 7). Alternative: either
   cluster everywhere, which puts off-position stubs into the windows' tails.
2. **Windows: 99 % containment of the own stubs of prompt particles (18:40), not 1.1 × 99.5 % of all genuine
   seeds.** With the planned rule the windows grew with pT (in L1L2 → L6, 6 cm at pT < 3 GeV, 20-24 cm in r-φ at pT ≥ 10
   GeV), because the tail at high pT is displaced particles (b and c daughters, V0s), which a beamline-constrained
   seed cannot point at. On validation that window held 97.8-98.8 % of own stubs (below its 99 % target) with 2-8
   candidates per crossing and the own stub beyond the 8th-nearest on up to 0.6 % of crossings. New rule: the same
   binning, own stubs of particles that pass the efficiency denominator's particle cuts (in time, pT > 2 GeV, |η| <
   2.4, |z0| < 15 cm, |d0| < 1 cm), W_d = the 99 % point of |d| (no extra margin). The first tables
   (`out/windows.npz`, `own_*.npz`, `cands_*.npz`) are kept and not read. Alternative: keep the planned windows and
   pay 4-12 slots per surface (95 per pipeline).
3. **Containment below target (minor).** With the new windows, validation own-stub containment for prompt particles
   is 94.4-97.5 % per surface (96.2 % overall; L1L2 seeds 94.3 %), not ≥ 99 %: the windows are per-direction 99 %
   points on position-genuine seeds, while the check counts every genuine seed. Kept; a track needs only 2 of its
   typically 3-5 projected stubs.
4. **Material and noise scales (declared step, 18:48).** Nominal pull cores were 1.1-1.7, so the grid of
   `calib.py` was run on 3,002 training tracks: chosen OT material × 2.0, measurement noise × 1.25, inner material
   × 1.0 (pT 2-4 GeV pull cores: φ0 1.18, tan λ 1.37, z0 1.04, χ² / ndf against expectation 0.84; pT ≥ 10 GeV: 1.13,
   0.90, 0.88, 1.00). The 1/R pulls (1.4-1.7) are not used: the particle's 1/R from its pT carries the field-map scale.
5. **Lane guard and child processes (incident, 18:49-18:59).** The first sequence wrapper started each step as a
   subprocess; when the guard stopped the wrapper over 1.4 GB (twice, at the start of ranker training), the training
   step itself ran on to completion outside the guard. Its outputs (the 50- and 20-tree forests) are deterministic
   (seed 1, histogram method) and are kept. The wrappers now run every step in their own process, so the guard
   stops all of it.
6. **Two more guard stops, reruns (19:55, 20:02).** The single remaining job was stopped at 1.407 GB when the
   validation scan started in the process that had just built the coefficient tables, and at 1.415 GB on the
   in-memory path of TTbar 10 (candidates, scores and fit together). Fixes: every step in its own child that exits
   when its parent is stopped (`childwrap.py`), and the test files' candidates and scores stored first (20 MB per
   file). The child of the second stop had begun writing `final_n50_ttbar_f10.npz`; that partial file is kept as
   `final_n50_ttbar_f10.npz.partial-2002` and the file was rebuilt. The coefficient tables and the scans were not
   affected (they had finished and were reused).
7. **Added at the coordinator's request (20:03): the chain with the hybrid's input caps**, and the hybrid's own
   emulation with its step caps on and off on the test TTbar events (`hybrid_emul.py`), to state how much of each
   chain's efficiency is truncation. Not part of the declared plan; no choice depends on them.
8. **Forest-size rule outcome.** On validation 50 × 3 minus 20 × 3 is +0.15 ± 0.05 points of efficiency
   (2.8 paired errors) and −0.59 ± 0.12 fake tracks per event, so by the declared rule 50 × 3 is the recommended size;
   20 × 3 is reported as the cheaper alternative.
