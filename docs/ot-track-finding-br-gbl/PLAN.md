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

---

## Phase 2 addendum (written Wed Nov 25 22:10 CST 2026 by `date`, before any phase-2 number)

The physicist, on reading the phase-1 results: "push it further": windows fixed to reach 99 % and the effect on the
efficiency; how the approach handles displaced seeds (the hybrid's extended tracking, the part hardest to put in
firmware); a preliminary resource comparison with the hybrid stage by stage, each stage at the clock it runs at today,
common parts on the same clock. Order: A, then C, then B. File roles, the lane rules and the truth rule are unchanged.
Every line below is marked **material** (goes back to the coordinator before continuing) or **minor** (documented,
work continues).

### A. Windows at 99 % containment

**A1. Diagnosis first** (validation TTbar 8, the phase-1 windows, no change to anything). Own-stub containment of
prompt particles split by:
- seed class: position-genuine seeds (both seed stubs' inner clusters from the particle, the population the windows
  were sized on) against the other genuine seeds (credited through an outer cluster only);
- which direction fails: r-φ only, the second coordinate only (z for PS, the coarse z or r for 2S), both;
- surface × |η| group of 0.4 × pT class; seed type;
- the candidate search itself: whether any own stub inside the window rectangle was not offered (the φ
  pre-selection, the disc side, the crossing rule);
- the per-direction 99 % construction (two independent 1 % losses give about 98 % jointly).

**A2. The rule (declared now).** Per (seed type, surface, |η| bin of 0.2, pT class < 3, 3-5, 5-10, ≥ 10 GeV of the
seed):
- σ_u, σ_v = the bin's 68 % half-widths of the own-stub residuals (second coordinate: z for PS, the coarse z or r for
  2S, as in phase 1);
- W_d = s × σ_d with s = the bin's 99.5 % point of max(|u| / σ_u, |v| / σ_v), i.e. a joint containment of 99.5 %
  by construction on training;
- sizing population = the population the containment is checked on: own stubs (inner cluster from the particle) of
  ALL genuine seeds (either-cluster, CMSSW's rule) of prompt particles (the denominator's particle cuts), training
  files; bins merged with neighbours (pT first, then |η|) until they hold ≥ 400 own stubs;
- if A1 finds a cause in the candidate search (a stub inside the rectangle not offered), the search is fixed too.

**A3. The containment line.** On validation, own-stub containment ≥ 99 % on every surface; and in every (surface,
|η| group of 0.4) and (surface, pT class) group with ≥ 300 own stubs, a group passes if its value + 2 binomial errors
≥ 99 %. If the line fails: the training target is raised to 99.7 %, then 99.9 % (at most two iterations, always sized
on training, checked on validation). **Material:** the line still failing after the second iteration (the chain is
then run with the last iteration, labelled). **Minor:** groups with < 300 own stubs below 99 % (reported).

**A4. The rerun.** New candidate files (the phase-1 ones are kept); slots by the same rule (at most 0.1 % of own stubs
lost to overflow, training); both forest sizes retrained if any surface's slot count changes; coefficient tables
rebuilt (the own-stub sets change); the operating point by the same rule (highest validation efficiency at fake
tracks per event ≤ the hybrid's on that file; ties to fewer duplicates) on a **widened validation grid**: score
threshold {0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9}, price {5, 10, 15, 25, 50, 100}, χ² / ndf cut {6, 10, 15, 20, 30, 50,
none}. If the pick is on an edge again it is reported, not widened again (**minor**). Then test TTbar 9, 10 and
H→ττ 1-5 with the same metrics, against phase 1 and the hybrid; the new slot total and its LUT cost.

### C. Preliminary resource comparison, stage by stage at the real clock

- The hybrid's firmware stages in order (input router, VM router, TrackletProcessor = tracklet engine + calculator,
  projection calculator, MatchProcessor, track builder, track multiplexer, duplicate removal, Kalman filter in / KF /
  out, track quality, output), each with its clock today and its source (CMSSW `TrackFindingTracklet` / `TrackerDTC`
  configs and code, firmware papers, public talks).
- Per stage: LUTs, block RAM, UltraRAM, DSPs (absolute and % of the dual-VU13P Apollo; flip-flops if published),
  clocks and ns, each marked [L] with citation, [E], or "not published".
- This chain in the same table: every common part (seeding and anything upstream, and the output) at the hybrid's
  clock with the hybrid's numbers; the replacement stages at the clock of the stages they replace, both clocks shown
  where the replaced stages run at different clocks.
- Totals: prompt only; prompt plus displaced for the hybrid's extended chain where numbers exist.
- Web searches use physics terms only.
- **Minor:** a stage with no published number (marked as such).

**Side check before the table:** the hybrid's φ0 core (3.46 mrad against this chain's 1.48): the nano's L1TTrack_phi
convention (sector-local or global, reference radius, track-word quantization) and the truth φ used, from the nano
producer's code and a residual breakdown against pT, charge and φ sector. **Material:** a convention error found (the
φ0 line of the phase-1 table is then withdrawn and replaced).

### B. Displaced seeds (the hybrid's extended tracking)

- **B1.** From the local CMSSW source (read only): the extended chain's seed types, cuts, fit and d0 range; whether
  the AAAA nano has the extended tracks and their stub links (checked: `L1TExtTrack_*`, `L1TExtTrackStub_*`, seed
  types 0-11, d0 present).
- **B2. Samples.** No displaced sample is on the local disks (checked: TTbar and H→ττ nanos; the CMSSW test inputs are
  TTbar, HH→4b, MinBias, T1tttt). First look = the displaced particles of the TTbar files. EOS / DAS pointers and a
  small extraction script for a proper displaced sample are handed to the physicist; EOS is never reached from here.
- **Displaced particle (declared):** in time, charged, pT > 2 GeV, |η| < 2.4, |z0| < 30 cm, 0.1 cm ≤ |d0| < 10 cm,
  production radius √(vx² + vy²) < 20 cm, credited on ≥ 4 OT stubs on ≥ 4 surfaces. Efficiency reported against |d0|
  in [0, 0.1, 0.5, 1, 2, 5, 10] cm (the first bin = prompt-like, for continuity).
- **B3. Displaced seeds:** the four triplet seed types, emulated from the source in float (no LUT dump exists for
  the triplet tables; the phase-1 emulation covers the 8 prompt seeds only): the pair and third-stub windows and the
  calculator's cuts as read from `TrackletProcessorDisplaced`, `TripletEngineUnit` and
  `TrackletCalculatorDisplaced`. Validated against `L1TExtTrack` tracks of seed types 8-11 (their seed-layer stubs).
  **Material:** fewer than 80 % of those reproduced (then reported, and the chain is run on the emulated seeds
  labelled approximate). Seeds per nonant-event: mean, 99 %, 99.9 %, largest.
- **B4. The chain on displaced seeds:** windows by the A2 rule on displaced particles' own stubs; **new forests**
  (same inputs plus the seed's d0, both sizes) trained on the displaced seeds of the training files (reusing the
  prompt forests is reported as the alternative only if time allows); the 5-parameter broken-line fit with d0 free
  (the seed's error modelled from its three stubs, as in phase 1), skips by subtraction, the same options;
  acceptance ≥ 1 projected stub (4 stubs with the triplet, as the hybrid's extended rule) and a χ² / ndf cut; operating
  point by the A4 rule on validation, against the fake rate of `L1TExtTrack` on validation.
- **B5. Metrics** against `L1TExtTrack` (which carries the 8 prompt and the 4 displaced seed types, 5-parameter fit) on
  the same events: this chain's output = phase-2 prompt tracks ∪ displaced-seed tracks, duplicate removal across both
  (prompt seed types ranked first). Efficiency for displaced particles, and against |d0|; fakes and duplicates per
  event; d0, z0, 1/R resolutions of the displaced particles' tracks.
- **B6.** Extra cost and latency of the displaced seeds [E].

**Deviation log:** phase-2 deviations are appended to section 10, numbered on from 9.
9. **Phase 2, A1 finding and the A2 rule changed (22:22, before any chain number).** The 96.2 % had two causes:
   (a) the per-direction 99 % construction (position-genuine seeds, 96.3 % of crossings, were contained at 98.0 %:
   0.95 % lost in r-φ only, 0.87 % in the second coordinate only, 0.20 % in both); (b) genuine seeds credited through
   an outer cluster only (3.7 % of crossings: a seed stub carries another particle's position) were contained at
   43.6 %, failing mostly in the second coordinate (48 %). The candidate search lost nothing (0.006 %). The declared
   max-norm rule (one scale s for both directions) met the containment line (99.5 % overall; every surface 99.4-99.8
   %) but inflated the r-φ windows with the z tail of (b): L1L2 → D2 r-φ half-width 2.3 → 21.7 cm, L1L2 → L3
   4.6 → 10.0 mm with z 0.74 → 8.3 cm. Replaced by the smallest-area rectangle at the same joint target (99.5 % on
   training, the same population and binning; SmartPixels' form), checked by the same line. The max-norm tables
   (`windows3*.npz`, `containment_3.json`) are kept.
10. **Phase 2, A4: the two-step trigger was reached and the two-step was not built (minor by the phase-1 list, "a
    fit option dropped for time"; 22:52, written after the A numbers).** The slot rule now asks for 15 slots on D2
    and 11 on D4 (74 in all, against 46), above the declared 8-slot trigger of section 4. The chain was run with one
    step and the 74 slots, now applied as hard caps in the choice (phase 1 searched every rank below 12 and did not
    apply its 46-slot caps in the chain, so its efficiency was slightly optimistic for its sizing). The two-step, and
    the cheaper alternative of sizing the windows on position-genuine seeds only, are reported as the levers on the
    LUT cost and go back to the coordinator.
11. **Phase 2, A4: the operating point (minor; 22:52).** By the declared rule on the widened grid: 50 × 3 τ 0.6,
    price 15, χ² / ndf < 50; 20 × 3 τ 0.6, price 5 (a grid edge, reported, not widened), χ² / ndf < 30. The rule
    does not weigh duplicates beyond ties: cheap skips raise them (50 × 3 on validation: price 5 / 15 / 50 / 100 give
    22.5 / 14.4 / 11.5 / 10.3 duplicates per event at 96.07 / 96.04 / 95.97 / 95.95 % efficiency). The declared pick
    is used for every number; the price-50 point (duplicates below the hybrid's) is reported as the alternative.
    Coordinator (22:55): keep price 15 as the reported line, price 50 beside it on test. Price 50 (50 × 3, τ 0.6,
    χ² / ndf < 50), run 22:54-22:57: test TTbar 96.28 ± 0.11 % (hybrid +3.47 ± 0.11), 3.17 fakes, 11.12 duplicates
    per event (hybrid −0.79 ± 0.38); H→ττ 96.43 %, 2.55 fakes, 9.84 duplicates (hybrid 9.85); resolution cores
    within 0.1 of price 15.
12. **Side check outcome (material; 22:59).** The nano's L1TTrack is not the production-default prompt fit: canon_v5
    was produced with `smartPixelsNanoParams(..., promptHnpar=5)` (the stub-rebuild posture of
    `L1Trigger/Phase3SmartPixels/python/customizeSmartPixels_cff.py`, `attachStubRebuildChain`), so the prompt
    hybrid's Kalman filter fits 5 parameters with d0 free (the shipped default is Hnpar = 4, d0 fixed to 0). This
    chain fits 4. The φ0 convention itself is right (global, at r = 0, truth from L1TTP_phi0), but the φ0 and 1/R
    lines compare a 5-parameter hybrid with a 4-parameter chain; the hybrid's efficiency and fakes are also those of
    its 5-parameter configuration. Reported to the coordinator; the resolution lines are labelled from here on.
    Coordinator (23:00): option (a), a 4-parameter mode in the ported Kalman filter (d0 dropped from the state as
    KFParamsComb does for nHelixPar = 4: no d0 in the state, seed covariance and H; no d0 term in the residual; the
    4-parameter z0 cut of 15 cm; no d0 cut; d0 = 0 at the output), after a closure check of the 5-parameter path
    against the nano. Every comparison table shows both references; the headline is the 4-parameter one.
13. **Part B, the displaced chain as built (minor; written 23:11 by `date`, before any B4 number).** (i) Seeds: the float
    emulation of B3, no truncation. (ii) Windows: the A2 rectangle rule (99.5 % joint on training) on the own stubs of
    genuine triplet seeds of all in-time particles with |d0| < 10 cm (prompt-like ones included: the extended chain
    seeds them too), binned as A2 plus a |d0| class of the seed (< 1, 1-3, ≥ 3 cm). (iii) Forests: new, per surface,
    both sizes, the prompt inputs plus the seed's d0 and its three stubs' bend residuals; trained on all genuine
    seeds and 20 % of the fake seeds of the training files, at most 1.2M candidates per file (features stored as
    float16). (iv) Slots: the phase-2 rule (≤ 0.1 % of own stubs lost), capped at 20. (v) Fit: the 5-parameter
    broken line, coefficient sets computed by the model at the key centre (seed type, pattern, |η| 0.1, pT class,
    z0 class, signed |d0| class), no training-track sets. (vi) Grid reduced for time: τ {0.6, 0.8, 0.9}, price 25,
    χ² / ndf {6, 10, 20}, picked on validation at fakes ≤ L1TExtTrack's. (vii) Acceptance ≥ 1 projected stub.
14. **The operating point against the headline reference (minor; written Thu Nov 26 00:00 CST by `date`, after the
    4-parameter hybrid's validation numbers, before any test number of these points).** The declared rule (highest
    validation efficiency at fake tracks per event ≤ the hybrid's on that file; ties within 0.0005 to fewer
    duplicates) was applied against the nano's 5-parameter hybrid (2.86 fakes on TTbar 8). The emulated 4-parameter
    hybrid has 2.57 on the same file. The same rule against 2.57, from the existing validation scan: 50 × 3 τ 0.6,
    price 5, χ² / ndf < 30 (95.63 %, 2.22 fakes, 21.6 duplicates); with price 50 (the coordinator's alternative):
    τ 0.6, price 50, χ² / ndf < 30 (95.55 %, 2.31 fakes, 10.7 duplicates). Both are run on test and H→ττ beside the
    declared price-15 and the price-50 lines, labelled "picked at the 4-parameter hybrid's fake rate".

### Phase 2, the physicist's answers (written Thu Nov 26 00:02 CST by `date`, before any number they govern)

The answers, relayed by the coordinator: "1. (c) 2. 50 3. try it".

**(c) Prompt windows.** The A2 smallest-area rectangle at 99.5 % joint containment on training, sized on the own stubs
of **position-genuine** seeds only (both seed stubs' inner clusters from the particle), prompt particles, the same
binning and merging (tag 5). Reported: validation containment for position-genuine seeds and for all genuine seeds,
the slots per surface by the A4 rule, and whether any surface still needs more than 8 (reported; no two-step without
the coordinator's word). Then the rerun as A4 (new candidates, slots, both forest sizes retrained if a slot count
changes, coefficient tables, the widened validation scan), with test TTbar 9, 10 and H→ττ 1-5 against both hybrid
references.

**Working point (material choice made by the physicist).** Price 50 in every headline. τ and the χ² / ndf cut by the
declared rule restricted to price 50: the highest validation efficiency at fake tracks per event ≤ the headline
reference's on TTbar 8 (the emulated 4-parameter hybrid, 2.57), ties within 0.0005 to fewer duplicates. The
unrestricted declared rule's pick is reported once, for the record.

**Displaced seed filter (before projection).**
- One forest per forest size (50 trees × depth 3; 20 × 3 as the cheaper alternative), all four triplet types, the
  seed type as an input. Inputs, all carried by the seed alone: the three stubs' r, z, φ relative to the nonant
  centre, bend, PS and tilt flags; the triplet's 1/R, φ0 relative to the nonant centre, d0, tan λ, z0; each stub's bend
  residual against the bend the triplet's helix predicts at that stub (1/R and d0); the internal r-z consistency: the
  residual (z in the barrel, r on a disc) of the stub not used for the triplet's r-z line. No truth input (names
  screened by `refuse_truth_inputs`).
- Label: a genuine triplet (one particle credited on all three stubs, either cluster), as B3.
- Training: the triplet seeds of TTbar 1, 2, 3, 5, 7 (all genuine seeds, 5 % of the fake seeds sampled uniformly,
  the fakes weighted by 20). Operating point picked on validation TTbar 8 only.
- **Rule (declared):** the score threshold with the smallest mean seed rate per nonant-event that keeps at least 98 %
  of the genuine seeds of the declared displaced particles (B2 definition). Reported beside it: the rate against that
  retention from 95 to 99.5 %, and the share of displaced particles keeping at least one genuine seed.
- Reported: seeds per nonant-event after the filter (mean, 99 %, 99.9 %, largest) on validation and test, the pipeline
  count at 240 and 360 MHz, and the filter's own cost: it sees every raw seed, so instances = ⌈raw 99.9 % point /
  clocks per event⌉ at 360 MHz, × LUTs per forest (12 per trained split node, low-cost case beside it), and its
  clocks [E].

**Part B chain on the surviving seeds** (as deviation 13, with two changes): the displaced windows sized on
position-genuine triplet seeds only (all three seed stubs' inner clusters from the particle), the same rectangle rule
at 99.5 % joint; the forests retrained on the surviving seeds. Metrics against L1TExtTrack on the same events:
efficiency for displaced particles against |d0| and against production radius, fakes and duplicates per event,
d0 / z0 / 1/R resolutions; validation TTbar 8 for the choices, test TTbar 9, 10, H→ττ 1-5 as the second test (its
triplet seeds built as in B3). Statistics stated with the particle counts per bin.
15. **(c) windows: the containment line (minor; written Thu Nov 26 00:08 CST by `date`, before any chain number of
    the rerun).** Validation containment of the tag-5 windows: position-genuine seeds 99.36 % (every surface
    99.07-99.49 %), all genuine seeds 98.06 %. Two (surface, pT) groups of position-genuine seeds miss the A3 group
    line: L5 at pT 5-10 GeV (98.27 ± 0.32 %, 1,619 own stubs) and D4 at pT 5-10 GeV (98.17 ± 0.35 %, 1,479). The A3
    iteration (raise the training target to 99.7 %) is not run: the physicist fixed the rule at 99.5 % joint
    containment. The rerun uses tag 5 as it is.
16. **Part B, the hybrid's displaced seeding front end ported to Python (the physicist: "Try (ii) because it would
    be needed anyway"; written Thu Nov 26 00:11 CST by `date`, before any number of the port).** Ported from the
    CMSSW_20_1_0_pre1 source, read only: `TrackletLUT::initVMRTable` for the inner and innerthird tables (the older
    LUTs that TrackletProcessorDisplaced uses), the extended `TrackletConfigBuilder` wiring (which VM memories each
    TrackletProcessorDisplaced reads), the VM-bin assignment of the stubs those memories hold, and the processor's
    VM-bin logic (`TrackletProcessorDisplaced` and `TripletEngineUnit`), followed by the calculator cuts as in B3.
    No truncation (the extended chain runs untruncated). **Closure rule (material):** per seed type, the ported
    front end keeps at least 99 % of the emulated (B3) triplets behind L1TExtTrack's tracks of types 8-11 (the
    triplets whose three stubs are seed-layer stubs of such a track), and the seed-stub reproduction of those tracks
    stays at or above B3's 98.1 % overall. Reported per seed type. If the rule fails, the rate is reported labelled
    approximate and the coordinator is told before the filter trains on it. Then the seed rate per nonant-event
    (mean, 99 %, 99.9 %, largest), the genuine fraction, the share of displaced particles with a genuine seed, and the
    B6 desk cost on that rate. The seed filter trains on the ported seeds.
17. **Disk overrun (minor; written Thu Nov 26 00:28 CST by `date`).** The ported front end's seed files (0.21 GB)
    took phase-2 output to 2.39 GB against the 2.3 GB approved; the size was not checked before that job. Reported at
    00:28; the coordinator approved 2.75 GB in total (the last raise without the physicist) and set the rule: before
    every job, free space on the internal disk (df /) at least 12.5 GB, otherwise stop and ask; ask before any job
    that takes phase 2 past 2.75 GB.
18. **Part B chain grid (minor; written Thu Nov 26 00:32 CST by `date`, before any B4 number).** The displaced chain's
    price is the physicist's working price 50 (deviation 13 had 25); τ {0.6, 0.8, 0.9} and χ² / ndf {6, 10, 20} as
    declared. Seeds: the ported front end's, after the seed filter (50 × 3, the validation threshold at 98 % retention
    of the displaced particles' genuine seeds); the prompt side: the (c) working point, 78 slots.

---

## Phase 3 addendum (written Thu Nov 26 01:04 CST by `date`, before any phase-3 number)

The physicist's answers to phase 2: D2 and D4 capped at 8 ("1. Yes": the prompt baseline is 62 slots); improve the
displaced fit; improve the prompt fit; no displaced RelVals (TTbar's displaced particles stay, H→ττ 1-5 the second
test, statistics stated). File roles unchanged and written out: training TTbar 1, 2, 3, 5, 7; validation TTbar 8; test
TTbar 9, 10; second test H→ττ 1, 2, 3, 4, 5; TTbar 4, 6 and H→ττ 7, 8 never read. Disk: at most 0.8 GB new; 12.5 GB
free checked before every job. Lane: one heavy job at a time, alternating with the two other agents.

**Baselines.** Prompt: the (c) windows, 62 slots (D2, D4 at 8), 50 × 3 forests, price 50, τ 0.6, χ² / ndf < 30 (the
phase-2 working point; the operating point is not re-picked until the end of part 1). Displaced: the phase-2 part B
chain (ported front end, seed filter, 5-parameter fit, τ 0.6, price 50, χ² / ndf < 20).

### Part 1: the prompt fit

**P1. The ceiling (a reference, not a line).** For the baseline's kept tracks, the same broken-line model, the same
chosen stubs and the same seed, with K and P computed per track (the model at the track's own seed parameters and
stub positions) instead of read from the binned table. Same tracks, so efficiency, fakes and duplicates do not
change; the core and 95 % widths of 1/R, φ0, tan λ, z0 against truth on the prompt particles the baseline finds,
paired against the baseline (event bootstrap, 200 draws), validation and test, split by seed type, |η| and pT where
the gap sits. **Reading (declared):** the table loss = baseline − ceiling; the model loss = ceiling − the 4-parameter
hybrid. A gap the ceiling does not close is a model matter (errors, material, seed prior), not binning.

**P2. Candidate fixes, cumulative lines**, each paired against the line before on validation (primary) and test:
1. **z0 class at 3 bits:** 8 classes, the octiles of z0 × sign(η) of the training tracks, model sets made at each
   class's median z0 (today: 4 classes, model sets at ±2.5, ±10 cm).
2. **Positions of the model sets at the real sensors:** synthetic stubs at the training stubs' median radius per
   (barrel layer, |z| bin) and at each disc's mean |z| per PS / 2S ring (today: the module-radius table, the nominal
   disc z). The crossing rule is already stub based; it is reported, not changed.
3. **Disc Δz:** already the fit's coordinate (v = z − z_helix at the stub radius, σ = σ_r × |tan λ|); reported, no line.
4. **Errors and scattering:** measurement errors from the training residual widths of position-genuine own stubs per
   (surface, PS / 2S, tilt) without floors, and the OT and inner scattering scales refitted on training (the declared
   phase-1 scale fit, rerun with those errors).
5. **Binning where the ceiling puts the loss:** finer |η| (0.05) and / or pT (6 classes) and / or sets kept apart per
   seed type, declared after P1 and before the line's number.
6. **The seed's error model:** an independent empirical prior (the covariance of seed − truth on training, per seed
   type, |η| bin and pT class), replacing the modelled prior that shares noise with the residuals.
Lines that change the χ² also change the choice and acceptance: efficiency, fakes and duplicates are reported paired
for every line.

**Decision rule (declared).** A line is kept if a core or 95 % width of 1/R, φ0, tan λ or z0 improves beyond 2 paired
errors on validation, and no other width, the efficiency, the fakes or the duplicates is worse beyond 2 paired errors
there. Test is reported for every line. **Material:** a ceiling worse than the baseline (a defect, reported before
continuing); a kept line worse on test beyond 3 paired errors in the column that kept it. **Minor:** everything else.
After the last line, the working point is re-picked on validation at the 4-parameter hybrid's validation fake rate
(2.57), price 50, by the phase-2 rule, and test is computed once.

**Costs per line [E]:** coefficient sets counted (training and model sets addressed), words per set, block RAM /
UltraRAM per copy, copies (one per pipeline) and per Apollo, the placement; DSPs per pipeline; clocks.

### Part 2: the displaced fit

**D1. Diagnosis per seed type** (L2L3L4, L4L5L6, L2L3D1, D1D2L2): per type, the core and 95 % widths of 1/R, φ0, d0,
tan λ, z0 of the displaced-seed tracks against truth, beside L1TExtTrack on the same particles; the per-track
coefficient ceiling (as P1, with the 5-parameter model); the share of tracks with a stub not of the particle, and
the z0 95 % width with and without them. Statistics: particle counts per type stated.

**D2. Candidate fixes, cumulative** (paired against the line before, validation then test), chosen by D1 and declared
before their numbers: sets per seed type (already in the address; checked); finer d0 and z0 classes with sets made at
each class's median d0 and z0 of the training tracks; a d0-dependent seed prior (the empirical covariance of
seed − truth per (type, d0 class)); the error and scattering fix of P2.4; if the z0 tails come from wrong stubs or a
few types, the fix for that (declared then).

**D3. Working point:** re-picked on validation by two points: (a) the highest efficiency at L1TExtTrack's validation
fake rate; (b) the lowest fake rate at L1TExtTrack's validation efficiency. Test and H→ττ: efficiency against |d0| and
production radius, fakes, duplicates, resolutions against L1TExtTrack. **Costs** as part 1.

**Decision rule** as part 1, on the displaced particles' d0, z0, 1/R widths (paired event bootstrap); material: a
ceiling worse than the baseline.
19. **Phase 3, P2: a same-track screening step and one model fix added (minor; written Thu Nov 26 01:14 CST by
    `date`, after the P1 ceiling numbers, before any number of these variants).** The ceiling (P1) put the table loss
    in tan λ and z0 (L1L2 at |η| 1.2-2.0, L3L4, the disc seeds) and most of the 1/R gap in the model (forward |η|,
    low pT). Before the full chain lines, each candidate is screened on the baseline's kept tracks (the same chosen
    stubs and seeds; `fitscreen.py`): its table's fit and its model's per-track ceiling, paired against the baseline
    (`ceil_eval.py`). Cumulative screening variants: z0 at 3 bits (`_z3`); + |η| bins of 0.05 (`_z3e05`); + **M1, the
    disc seed stub's strip angle** (`_z3e05sa`): a disc seed stub's coarse coordinate moves along its strip, which is
    not radial, so a shift Δr comes with r Δφ = ±α Δr (the 2S disc residual's own form; the hybrid's Kalman filter
    carries α for 2S disc stubs, this seed model did not); the model sets use the rms angle. The full chain lines
    (P2, with the decision rule) follow for what the screening keeps; P2.2 (positions) and P2.4 (errors and
    scattering) and P2.6 (empirical prior) follow in that order if time allows.
20. **Phase 3, P2: the radius-bit key and the screening order (minor; written Thu Nov 26 01:23 CST by `date`, after the
    z0 3-bit screening number, before any number of these variants).** The z0 class at 3 bits screens at nothing
    (every width within 2 paired errors on validation and test). Per-track and table coefficients compared on single
    tracks (`probes/kcompare.py`) differ by 10-25 % in the r-z coefficients, following the stubs' radii (the barrel ladders sit
    at two radii and the tilted rings at others: the lever arm Δs of the seed and the projected PS stubs changes from
    track to track inside one key). Added variant **`_rb`: the key gains 8 radius bits** (seed inner, seed outer,
    projected L1-L6; a stub's bit = radius above the layer's median radius at its |z|; one comparator per stub in
    hardware). Screening order: `_z3e05` (running), `_z3e05sa` (running), then `_rb`, `_rbsa` (+ M1), `_rbsaem`
    (+ P2.6, the independent empirical prior, `seedprior.py`), each cumulative on the baseline binning.
21. **Phase 3, P2: M2, the PS disc stub's r error in u (minor; written Thu Nov 26 01:33 CST by `date`, after the
    `_z3e05` and `_z3e05sa` screening numbers, before any number of M2).** Neither |η| 0.05 nor M1 moves any width
    beyond 2 paired errors; the forward pull cores are unchanged by M1 (1/R 2.3, φ0 2.3 at pT ≥ 10 GeV, tan λ 1.9 at
    2-4 GeV). M2: a projected PS disc stub's u residual is taken at its measured radius, so its r error
    (σ_r = 1.467 mm / √12) enters u through the helix's φ(r) slope (≈ r / 2R: about 50 µm at 2 GeV against
    σ_u = 29 µm), correlated with v; the model treated u's noise as independent. M2 adds du/dr / dv/dr × the v noise
    to the u coordinate of each projected PS disc stub (both models; the 5-parameter one with the d0 = 0 slope).
    Screened as `_m2` (baseline binning), then cumulative with whatever `_rb*` keeps.
22. **Phase 3, P2: the charge bit (minor; written Thu Nov 26 01:38 CST by `date`, after the `_rb` screening number,
    before any number of this variant).** The radius bits screen at nothing (and dilute the training sets). The
    per-track coefficients carry small charge-odd terms (for example tan λ from r-φ residuals through the 1/R
    dependence of the seed's arc length) that the tables cancel: both the training sets and the model sets average
    over both charges. Variant **`_q`**: the key gains the sign of the seed's 1/R; sets made per charge (1 bit, free
    in hardware). Screened as `_q` (baseline binning).
23. **Phase 3, P2: M3, the field correction (minor; written Thu Nov 26 01:50 CST by `date`, after the `_m2` screening
    number and a validation diagnosis, before any number of M3).** Diagnosis on validation TTbar 8 (the ceiling's
    tracks): the fitted 1/R carries a scale against truth that depends on |η| and hardly on pT or z0: +0.5 % at
    |η| < 0.8, 0 at 0.8-1.2, −0.9 % at 1.2-1.6, −2.2 % at 1.6-2.4 (the per-track ceiling the same, so it is the model,
    not the tables); φ0 carries a charge-odd shift of ±0.15 mrad in the barrel and ±0.75-0.90 mrad at |η| > 1.6. A
    uniform-field helix fitted to a track that sees a lower field at large |z| (and the nominal-field conversion of
    truth pT) gives exactly this. It is most of the forward 1/R gap and of the forward pull cores (2.2-2.3): at
    |η| 1.6-2.0 the two charges' medians sit at −9.3 and +8.1 × 1e-5 / cm against a core of 12.9. (The 4-parameter
    hybrid as emulated has the same effect, smaller at 1.2-2.0: −0.4 and −1.1 %, −1.8 % at 2.0-2.4.) **M3:** after
    the fit, 1/R ← 1/R / (1 + b) and φ0 ← φ0 − a × 1/R, with b and a per (seed type, |η| bin of 0.1), fitted on the
    training tracks of the table build (TTbar 1, 2, 3, 5, 7; clipped least squares of the fit − truth against truth
    1/R; bins under 100 tracks pooled over seed types, then |η| neighbours). Hardware: a 384-entry table of 2 words, 2
    DSPs. It changes no χ², so the choice and acceptance only move through the duplicate-removal sector (φ at 55 cm).
    Screened as `_m2f` (M2 + M3) and `_qm2f` (+ the charge bit).
24. **Phase 3: the phase-2 calibration file restored (minor; written Thu Nov 26 01:57 CST by `date`, on the
    coordinator's instruction).** Each phase-3 table build rewrote `out/fit_calib_p2c.npz`, the phase-2 chain's
    calibration (training pulls and residuals; not cited in RESULTS.md but the phase-2 chain's own). From now on a
    phase-3 build writes `out/fit_calib_p3<tag>.npz`. The phase-2 file is rebuilt with the phase-2 settings
    (`run_p2rebuild.py`: table tag `_p2rebuild`, no phase-3 switch), the rebuilt table is checked to be the phase-2
    table (same keys, counts and K, P sums: `p2check.py table`), the chain with it is checked to reproduce phase 2's
    validation records of TTbar 8 at the 62-slot point (`p2check.py records`), and only then is the calibration
    renamed to `out/fit_calib_p2c.npz`. Phase-3 builds before this point (`_z3`, `_z3e05`, `_z3e05sa`, `_rb`,
    `_m2`, `_m2em`, `_q`, `_qm2`) kept no calibration file of their own; their pull lines are in the logs.
25. **Phase 3, P2: the charge bit's fallback (minor; written Thu Nov 26 01:57 CST by `date`, after the `_q`
    screening number, before any number of the fallback).** The charge bit screens as kept (validation z0 core
    −0.070 ± 0.022 mm; test tan λ core −0.18 ± 0.06, z0 core −0.069 ± 0.013), but splitting the training tracks by
    charge sends more keys to model sets: D3D4 tan λ core +1.9 ± 0.5 (validation) and the forward tan λ 95 % width
    +3.1 ± 1.2 get worse. Variant **`_qf`**: a key whose own charge has under 20 training tracks takes the two
    charges' training tracks together (the baseline's charge-averaged set) before a model set; no hardware change
    (the same per-charge addresses, filled at build time). Screened as `_qf`, `_qfm2`, `_qfm2f` (from the `_q`,
    `_qm2`, `_qm2f` tables, the fallback switched on).
26. **Phase 3, D2: the first displaced screening set (minor; written Thu Nov 26 01:59 CST by `date`, before
    any D1 or D2 number).** A defect found by reading the code, not by a number: the phase-2 displaced chain's model
    sets (`dchain.py`, Table5) were computed with the module's default scales (noise, outer-tracker material and
    inner material all 1), not the calibrated ones the prompt tables use (`calib.json`: noise 1.25, outer-tracker
    material × 2). Screened on the phase-3 displaced baseline's kept tracks (`dscreen.py`; validation TTbar 8 and
    test TTbar 9, 10), cumulative: **`_dsc`** the calibrated scales; **`_dscf`** + 7 fit classes of |d0| (edges 0,
    0.3, 0.6, 1, 1.6, 2.5, 4 cm, ∞; sets at 0.15, 0.45, 0.8, 1.3, 2.0, 3.2, 6.0 cm, the classes' centres, not the
    training medians of the plan: the model sets need no training tracks); **`_dscfm`** + M1 and M2 (deviations 19,
    21). Each: the variant table's fit and the variant model's per-track ceiling, summarised per seed type
    (`ddiag.py summary`). The field correction (deviation 23) for the displaced fit follows once D1 shows its size.
27. **Phase 3, D2: the field correction for the displaced fit (minor; written Thu Nov 26 02:03 CST by `date`,
    before any number of it).** The displaced 5-parameter fit uses the same uniform-field helix, so it should carry
    the bias of deviation 23. It has no training-track build of its own, so it takes the prompt build's correction
    (training TTbar 1, 2, 3, 5, 7) pooled over the prompt seed types per |η| bin of 0.1 (`fieldpool.py`; the effect
    belongs to the path through the field, not to the seed), applied after the fit to 1/R and φ0 only (d0 moves by
    under 0.1 mm at 2 GeV). Screened post hoc on the screening variants (`ddiag.py summary` with `OTF_D_FIELD`),
    then in the full displaced line if kept.
28. **Phase 3, P2: M3 with median estimators (minor; written Thu Nov 26 02:22 CST by `date`, after the
    `_m2f` screening numbers on validation and test, before any number of this variant).** M3 as built (clipped
    least squares on the training tracks' per-track fits) removes most of the 1/R bias (validation 1/R core
    −1.80 ± 0.08, test −1.91 ± 0.06) but over-corrects: the forward 1/R medians per charge flip to +1.8 / −2.0 and
    +2.9 / −3.1, and the φ0 medians flip from −0.76 / +0.70 to +0.78 / −0.86 mrad, so the φ0 core gets worse (+0.057
    ± 0.015 validation, +0.062 ± 0.011 test): by the rule, `_m2f` is **not kept**. The least-squares slope follows
    the tails of the training residuals (for the L1L2 seeds at |η| 1.8-1.9 the φ0 slope is −0.50 cm against a median
    of the ratio of −0.21). Variant **`_m2f2`**: the same training tracks (TTbar 1, 2, 3, 5, 7; `fit_calib_p3_m2f.npz`)
    with b = median(fit / truth 1/R) − 1 and a = median((fit − truth φ0) / truth 1/R) per (seed type, |η| bin) (the
    statistic of the P1b diagnosis); and **`_qfm2f2`** with the charge bit and its fallback. No rebuild: the field
    fit does not depend on the key.
29. **Phase 3, P2: the disc-disc seeds without the charge bit (minor; written Thu Nov 26 02:29 CST by `date`,
    after the `_qf`, `_qfm2` screening numbers, before any number of this variant).** The fallback (deviation 25)
    hardly helps the D3D4 seeds (tan λ core +1.37 ± 0.48 validation, +1.18 ± 0.29 test with `_qfm2`): their loss
    under the charge bit is not the training-track dilution. The per-track ceiling of the same seeds is worse than the
    charge-averaged table too (P2 readings), so the per-track coefficients' charge-odd part is wrong there and the
    charge average helps by cancelling it. Variant **`_qxfm2f2`**: `_qfm2f2` with the D1D2 and D3D4 seeds' sets
    always charge-averaged (their training tracks of both charges together, or the model at both charges); the other
    six seed types keep the charge bit. Same hardware (the averaged set stored at both charge addresses).
    Screened with `_m2f2` and `_qfm2f2`.
24b. **Outcome of deviation 24 (written 02:29 CST):** the rebuilt table is the phase-2 table (9,299 keys,
    the same counts, K and P sums identical to 0.0, the same scales); the chain with it reproduces phase 2's validation
    records of TTbar 8 at the 62-slot point exactly (30 arrays, none differing), so the phase-2 headline on validation
    is reproduced; `out/fit_calib_p2c.npz` is back (from the rebuild, 02:28 CST).
30. **Phase 3: the hybrid reference with the kept estimators (minor; written Thu Nov 26 02:36 CST by `date`,
    after the hybrid reference's first numbers on validation and test).** The coordinator asked for the hybrid with
    "the same 1/R and φ0 correction". The first reference (`hybfield.py`, `out/hyb4f_*`) used deviation 23's
    least-squares estimators; this chain's kept correction uses deviation 28's medians. The reported reference is
    therefore **`hyb4m`** (`hybfield.py median`: the same medians, fitted on the hybrid's tracks of validation TTbar 8
    per |η| bin of 0.1, applied to every file); `hyb4f` stays on disk and in the lines' first evaluations
    (`eval_*_hyb4_hyb4f_*.json`), not reported as the reference. The baseline and the three lines are evaluated
    again against `hyb4,hyb4m`.
31. **Phase 3, P2: the full lines under the declared rule (minor; written Thu Nov 26 02:45 CST by `date`,
    after the three full lines' numbers, before any number of the lines below).** Full lines, validation TTbar 8,
    each paired against the line before: **line 1, M2 (`_m2`): not kept** (no width beyond 2 paired errors on
    validation: z0 core −0.013 ± 0.009 mm, φ0 95 % −0.043 ± 0.026 mrad; fakes −0.08 ± 0.03 per event, efficiency and
    duplicates unchanged; on test z0 core −0.014 ± 0.006). Line 2 (`_qxfm2`, built on line 1) improves tan λ, z0 and
    1/R beyond 2 errors but its fakes rise +0.08 ± 0.03 against line 1, so it fails the rule as paired; line 3 (the
    field correction) is kept against line 2. Since line 1 is not kept, the rule's cumulative path continues from the
    baseline without M2: **line 2' `_qx`** (the charge bit, its fallback, D1D2 / D3D4 charge-averaged; the `_q`
    training sums) against the baseline; **line 3' `_qxf2`** (+ M3, medians, fitted on a build without M2: `_f`,
    `OTF_FIT_FIELD=1` only) against line 2' if line 2' is kept, else **`_f2`** (M3 alone) against the baseline. The
    working point is re-picked on the rule's end state. The M2 path (`_m2`, `_qxfm2`, `_qxfm2f2`, and its own re-picked
    point) is reported beside it as the alternative, so the choice between them stays the physicist's.
32. **Phase 3, D1 → D2: the displaced lines (minor; written Thu Nov 26 03:29 CST by `date`, after the D1
    diagnosis and the D2 screening numbers, before any number of the lines below).** D1 (validation TTbar 8: 146
    displaced particles both chains find with a displaced-seed track; test 282; H→ττ 254; L4L5L6 and D1D2L2 under
    40 each, so per-type statements hold for L2L3L4 and L2L3D1 only): the z0 tails come from **wrong stubs** (16-18 %
    of the tracks hold a stub not of the particle; their z0 95 % width 94-113 mm, the others' 17-21 mm against
    L1TExtTrack's 7-11) and from the **L2L3D1 seeds** (cores 3-6 times L1TExtTrack's, 24-29 % with a wrong stub;
    the per-track ceiling recovers tan λ −20 ± 6 and z0 −5 ± 2 mm on validation, so the bin-centre sets fit them
    poorly). The D2 screening on the same stubs moves nothing beyond errors: calibrated scales, 7 |d0| classes, M1 + M2
    (all within ±0.5 of the baseline's cores); the field correction narrows the 1/R core (test −4.3) but the
    statistics are thin. The first post-hoc field screen used the least-squares estimators (`_m2f`'s inputs); the
    lines use deviation 28's medians from the build without M2 (`fieldpool.py _f`). **Full displaced lines**, each
    paired against the line before (`dpair.py`; validation, then test, H→ττ): **`_p3dsc`** the calibrated scales
    (they change the χ², so the choice and the acceptance move, which is where wrong stubs can go); **`_p3dscF`** +
    the field correction; and **`_p3F`** the field correction on the baseline's scales (for the rule's path if
    `_p3dsc` is not kept). The wrong stubs are then left to the working point (D3, χ² / ndf 3-∞ in the grid) and
    reported per point; L2L3D1 is reported, not fixed (finer keys did not help on the same stubs, and a per-track
    fit is not a table).
33. **Phase 3, D2 → D3: the displaced end state under the rule (minor; written Thu Nov 26 03:34 CST by
    `date`, after the D2 lines' numbers, before any D3 number).** `_p3dsc` (calibrated scales) is **not kept**: its
    validation fakes rise +1.01 ± 0.11 per event (duplicates +0.61 ± 0.16) at the same point, and no width improves
    beyond errors. `_p3F` (the field correction on the baseline's scales) is **not kept on validation**: 1/R core
    −1.5 ± 2.0 with 153 particles, nothing beyond 2 errors; it is −3.6 ± 1.1 on test (310 particles) and −2.7 ± 0.9
    on H→ττ (270), the same physics the prompt lines establish at 25 errors. The rule's displaced end state is
    therefore the phase-3 baseline; **D3 re-picks its working points** (`run_p3dline.py _p3w`), and since the field
    correction changes no χ², each point's field-corrected alternative is the same records corrected post hoc,
    reported beside it.

## Phase 4 addendum: the chain's own tracks for the track MVAs (written Thu Nov 26 11:33 CST by `date`, before any record)

**Why** (coordinator, relaying the physicist): the track-quality network was trained on the hybrid's Kalman-filter
tracks (L1TTrack, `_OT`); the goal is to take this chain's latency gains and improve over the KF with track MVAs, so
the network is retrained on this chain's tracks, postfix **`_OTBRGBL`**. Baseline for the network agent: the hybrid's
tracks with today's TrackQuality BDT score (from the nano).

**The physicist's answers (2026-11-26):** prompt and displaced tracks both; postfix `_OTBRGBL`; prompt chain = the
rule's end state (the charge bit with its fallback and the D1D2 / D3D4 sets charge-averaged, the field correction, no
M2; τ 0.6, price 50, χ² / ndf < 30; table `fittab_p2c_qxf2.pkl`). **Coordinator's defaults:** displaced = the rule's
displaced end state at the loose point (a) (τ 0.3, price 50, no χ² cut; the phase-3 baseline settings, its prompt
side the 62-slot phase-2-table chain as in D3), so an MVA can reach both points; the displaced parameters recorded
without and with the field correction (undecided).

**What is recorded**, per kept track (after duplicate removal), per file and chain, in `out/rec_OTBRGBL/`:
inputs (event identity, nonant, track index, parameters, seed type and seed parameters, per-surface arrays in the fixed
order L1, L2, L3, L4, L5, L6, D1, D2, D3, D4, D5 (discs on the track's side): present, stub index, the fit's input
residuals against the seed helix and the residuals against the fitted helix (`geom.residuals` / `residuals_d0`, the
fit's own definitions), the chain's bend residual and the stub's bend, the chosen stub's ranking score and the
surface's best score, second-choice and skip flags; the seed stubs; χ², ndf and measurement-only r-φ / r-z sums; the
hit pattern) and, in a **separate truth file**, the matched particle, the clean and loose labels and the particle's
pT, η, φ, d0, z0, production radius. A README lists every column. New names only.

**Files and roles:** training TTbar 1, 2, 3, 5, 7; validation TTbar 8; test TTbar 9, 10; second test H→ττ 1, 2, 3,
4, 5. TTbar 4, 6 and H→ττ 7, 8 are never opened. **Deviation P4-1 (minor, declared):** the rankers, the seed filter,
the coefficient tables and the field correction were trained on TTbar 1, 2, 3, 5, 7, so the chain's tracks recorded
there are in-sample for the chain (an MVA trained on them sees slightly cleaner tracks than on unseen files); accepted
by the physicist's earlier ruling ("as long as training and testing for each algo itself is separate, that should be
approximately sufficient"). The training files have no stored ranking scores: they are computed in memory from the
same forests, not written.

**Closure (declared):** on test TTbar 9, 10 and H→ττ 1-5 the recorded prompt tracks must equal the end state's final
records array for array and reproduce its evaluation (efficiency, fakes, duplicates, cores) exactly; the recorded
displaced tracks must equal point (a)'s records and reproduce its efficiency, fakes and duplicates exactly.
Disk budget 0.3 GB; the 12.5 GiB check before every job; lane through `fairq.sh`.

**The physicist's ruling on the displaced field correction (Thu Nov 26 11:33 CST, relayed by the coordinator;
overrides the declared rule's outcome of deviation 33 on this item):** "In BR-GBL it's a yes, in the hybrid algo it's a
no". For this chain the displaced parameters are the **field-corrected set by default** (the uncorrected set becomes
the extra columns); the displaced closure uses point (a)'s field-corrected numbers; the hybrid and L1TExtTrack never
get the correction.
**Deviation P4-2 (minor; written Thu Nov 26 11:58 CST by `date`, after the first records, before the
closure).** The first records carried measurement-only r-φ / r-z sums (Σ residual² / σ² against the fitted helix).
Those mislead for a seeded broken-line fit: the fitted parameters are the vertex helix, and the residuals against it
include the scattering the broken line absorbs. They are replaced by the fit's own χ² split exactly, per coordinate
x_i (P x)_i with the option's precision matrix (`rec_common.chi2_terms`; checked to sum to the fit's χ² on every
track). The records were remade with it (`run_p4b.py`), replacing the first, never-delivered version in place.
Point (a) with the field correction is the correction applied inside the displaced chain (before the nonant rule and
the duplicate removal), so its fakes and duplicates differ from phase 3's post-hoc numbers in the third digit; the
closure reference is that run (`drec_p3waF_*`, `deval_p3waF_*`).
