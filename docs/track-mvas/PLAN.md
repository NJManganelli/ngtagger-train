# Track cloud MVAs: plan and input inventory

2026-11-21, 18:52 CST; updated 18:58 CST with the physicist's two rulings (the name; per-cluster inputs limited to x, y,
α, β). **INPUTS NOT DECIDED.** The physicist asked to hold and discuss the inputs ("I don't think that list looks
sufficient"). Nothing has been built or trained. This file holds:
1. how "attached" is established, with its check;
2. an inventory of what is available, without choosing among it;
3. a rough cost per input class.

The rest of the plan waits for the inputs. Python only: no CMSSW code, no export, nothing pushed.

**2026-11-21, 19:36 CST: `INPUT_COSTS.md` supersedes this file's section 3 (cost per input class).**
- `INPUT_COSTS.md` gives, per input, the resources, the latency (a first-class column) and the validity, for:
  - the standard track MVAs' 38 inputs;
  - the per-surface alternative;
  - the track cloud MVAs' per-cluster inputs and their slot filling;
  - the angle variants and the angle flags.
- **The 17 additions listed to the physicist earlier (inputs 39-55: counts within pull cuts, best runner-up pulls,
  margins, side consistency) are not the proposal.** The physicist's direction is per-cluster quantities, differences
  against the track, and possibly pairwise differences between clusters. `INPUT_COSTS.md` section D costs the 17 for
  comparison only.

Placeholder angles and a stand-in cluster network: nothing here is a statement about the detector.

**Words** (the physicist's, 2026-11-21 evening):
- the **standard track MVAs** see the track and the clusters attached to it;
- the **track cloud MVAs** see the track, the clusters attached to it, and the clusters near it that are not attached.

In code the label lives in one constant (`EXPANDED_LABEL = "cloud"`). No other name, prefix or abbreviation.

**The physicist's constraint on inputs** (2026-11-21 evening):
- Per cluster, only its x, y, α, β (the SmartPixels outputs), and quantities calculated against the track.
- Parametrized estimates of the sigmas are permitted; they do not come from the cluster itself.
- No cluster shape: no size, no charge, no CPE errors from the cluster.

Section 2.6 lists exactly what can be formed under it.

## Answer first

1. **"Attached" is read from the refit's own record, and two independent stored links agree exactly.** The checks,
   on 14 samples (7 detector-scenario files × 2 track collections, 650 events each, 691,784 attached clusters):
   - the accepted-hit link table equals the per-crossing records with `hitAccepted = 1` (via their exact
     selected-cluster index), with no difference;
   - every track's attached count equals its `spixNAcceptedHits`;
   - every track's attached surfaces equal its `spixLayerHitMask`;
   - every track's crossing records equal its `spixNCrossings`.
2. **The refit's own window is tight.**
   - Inside the 4σ ellipse the refit searches, a track has 1.45 unattached candidate clusters on average (AAAA, prompt
     collection, TTbar file 5). 54 % of tracks have at least one, 20 % at least three.
   - Barrel crossings hold two or more candidates in 4-7 % of cases, disc crossings in 40-47 %.
   - The background study's windows (the outer-tracker-only extrapolation, ±4 × the 68 % own-cluster width) hold 13
     clusters at IL1 and 1-5 elsewhere.
   - So the first choice is **how far beyond the refit's window "nearby" reaches**. The per-cluster content is
     secondary to it.
3. **Under the constraint, per unattached cluster: four residuals against the track's projection on that surface,**
   in x, y, α and β (section 2.6).
   - **Three projections exist in principle:** the outer-tracker-only extrapolation, the refit's running state at that
     surface, and the final refitted track.
   - **The study tier stores a projection only at crossings where a cluster is attached, and only in that cluster's
     module.**
     - Running state: stored there in every file.
     - Outer-tracker-only: absent from canon_v5, the files today's heads are trained on. Stored at the current CMSSW
       tip (86 % of attached crossings).
     - Final refitted track: its helix and covariance are stored per track. Projecting it onto a module needs the
       module geometry the replay carries; positions can also be compared in global coordinates without it.
   - For unattached clusters in other modules, or on surfaces with no attachment, the projection must be recomputed:
     replay or geometry.
4. **Parametrized sigmas, per quantity:**
   - **α and β:** exist and are size-free. The per-hit `sigAlpha`/`sigBeta` come from `spix_emu_sigma_v2`, keyed on
     surface and the reported |cot|. The refit's angle tables scale them at the predicted incidence.
   - **x and y:** the refit's position errors (`R_u`, `R_v` in `rtables.json`) are keyed on the cluster's
     **`sizeX`/`sizeY`** and the predicted angle. **No size-free position sigma exists in the payloads.**

   The track side has its own sigmas: the projection cones, stored for x and y; the angle components need the replay.
5. **The refit's ranking score of candidates it did not accept is not stored.** The nano keeps only the chosen
   candidate's score (`rankChi2`) and runner-up minus best (`selChi2Margin`). The score must be recomputed in the
   replay, and as the refit computes it, it uses the size-keyed position errors.
6. **The standard track MVAs' 38 inputs use α but no β quantity** (inputs 25-27 and 32-38). The history points to the
   reason:
   - The inputs were designed on samples in which the refit "silently ran with α only" (bug MB13): β was not in the
     fit, so β had no χ² increments or pulls.
   - They were ported unchanged, with bit-exact closure against that design, on 2026-09-27. That was the same day
     CMSSW put β into the fit.
   - They were not revisited; no recorded measurement of what β inputs add exists (section 2.5).
7. **Today's track MVAs already read a little of the vicinity:**
   - the window multiplicity (the six heads);
   - the runner-up margin per crossed surface (the start-radius head).

   They read nothing about the positions or angles of clusters they did not attach.
5. **Cost** (estimated, not synthesised):
   - Inputs from inside the refit's own window are nearly free: the comparisons are already made, so the cost is a
     few counters and comparators per crossing.
   - Anything from a wider vicinity means widening the cluster search. That is the dominant cost: about 5
     multiplications, 3 additions and 1-3 comparisons per extra cluster examined. At 4× the window width that is
     about 16× the clusters, which approaches the refit's own arithmetic.
   - The BDTs themselves do not grow with the number of inputs: about 4,200 comparators per window is fixed by depth
     and rounds.

## Standard track MVAs: retraining with the confirmed inputs — criteria fixed before training (2026-11-21, 20:52 CST; revised 21:09 CST, before the training runs)

Revision at 21:09: trials 5 -> 20 (fits take seconds); inputs from the nano where it has them; criteria 3 and 4 restated
after the input dry runs (tolerance = the nano's storage precision; links instead of the replay). A code test of the
trainer (AAAA, three files, two trials) ran at 21:08; its numbers were not used for anything.

The physicist confirmed the input list for the standard track MVAs (the six track-quality heads: clean and the widths
of d0, z0, tanL, 1/R, φ). 76 inputs for AAAA; 58 without angles. Track cloud inputs stay undecided; nothing is built for
them. Python only. The start-radius head keeps its own input set and is not retrained here.

**Sources** (revised at 21:09: the replay's χ² differ from CMSSW's by about 1e-3 relative, so every input the nano
holds is read from the nano):
- #1-27 kept and the β total: the nano track tables, through the existing track caches (the inputs the deployed heads
  were trained on).
- Per surface (crossed, attached, signed χ²): the nano refit-hit table (`chi2Inc*` × sign of `pull*`).
- The running sum of ln(Sv/σ²): the Python replay of the refit v3 only (the nano does not hold Sv). Per scalar update
  from the replay's own covariance arithmetic; closure: the sum over dimensions equals ln det C before minus after
  each step.
- Joined to the caches by file and track order (same study-tier file), checked by run, lumi, event, track index and
  d0. No join across tiers.

**Sentinel:** −1e9 for every missing value of the new list. The most negative valid value of any input is a signed χ²
of −2e6 (the update gate, `ot_refit_projection.py:96`); 0 and −999 are valid values. "Missing" means undefined (no
cluster attached on the surface; an angle the variant does not deliver, in the pooled form). Revised at 21:12, before the
training runs: a dimension the refit did not apply at an attached cluster takes 0, the refit's own increment, not the
sentinel, because the sentinel would make the refit's per-hit angle flag an input (ruled out). An empty sum (χ² totals, running sum of a track without updates) is 0, as the refit stores it. The
38-input baseline keeps its −999.

**Angle variants:** inputs only; one refit per detector scenario. The running sum takes x, y and the variant's
delivered angles.

**Recipe** (the baseline and every new model alike) = `retrain_heads.py`'s:
- six heads jointly, XGBoost hist, depth 3, 100 rounds, prompt and displaced windows by the refit's |d0| (0.02 cm);
- events: canon_v5 TTbar 1, 2, 3, 5, 7-10 and H->tautau 1-3 (the files all six detector scenarios have), the tagger
  study's split by event identity, so the test events are the same in every scenario; TTbar 4 and 6 never read;
- 20 trials: the deterministic fit and 19 seeded (subsample 0.8, colsample_bynode 0.8); the best by validation
  information of the five width heads; the 20 give the seed spread.

**Models:**
- 38-input baseline and the new list in four variants, per detector scenario (AAAA, AAAI, IAAA, AAII, IAAI, IIAA);
- one model on all six scenarios (both angles) with eight surface-exists flags;
- one model on all six scenarios × four variants with the eight flags and the two angle-delivered flags;
- at 3x tree budget (depth 4, 141 rounds = 3.02x the split nodes) only under the capacity rule below.
- Every model is evaluated per scenario on that scenario's test tracks, with that scenario's own constant and
  winsorisation.

**Metrics per head:** information (nats per track) on the test tracks; width W = exp(L − 1/2); 1σ coverage; clean-head
AUC and efficiency of clean tracks at 10 % and 1 % of non-clean tracks kept. Errors: a paired bootstrap of the test
events (200, the same resamples for every comparison).

**Material** (stop and report before going on):
1. The new list with both angles is worse than the 38-input baseline by more than 2 paired errors on the test
   information of any head, in any detector scenario and window.
2. A truth-screen failure.
3. The per-surface signed χ² do not sum to the stored totals within the nano's storage precision (2^-13 relative) for
   more than 0.1 % of tracks.
4. Crossed / attached disagree with the link table for any track; the input rows misaligned with the caches.
5. TTbar file 4 or 6 read.

**Minor** (reported, no stop): any other difference within 2 paired errors; seed-spread effects; how the angle
variants order; the replay's running sum on the tracks whose replayed d0 differs from CMSSW's (about 0.05 %).

**Pooled against dedicated, per head:**
- **"matches":** the pooled model is within 2 paired errors of the dedicated one;
- **"beats" / "loses":** beyond 2 paired errors.
- Capacity rule: if the pooled model loses on more than one head in a detector scenario, it is retrained once at the
  3x budget, and the dedicated models of that form at 3x as well, to separate capacity from parametrization.

## 1. How "attached" is established

**Definition.** A cluster is attached to a track when the refit accepted it into its Kalman fit, for that track, in
that detector scenario's file, and in that track collection:
- prompt collection: `L1TSmartPixelsTrack`, `L1TSmartPixelsRefitHit`, `L1TSmartPixelsTrackCluster`;
- extended collection: `L1TSmartPixelsExtTrack`, `L1TSmartPixelsExtRefitHit`, `L1TSmartPixelsExtTrackCluster`.

Two stored links, both written by the CMSSW refit:
- **A**, the link table `<Track>Cluster`: (`trackIdx`, `clusterIdx`), "the hits accepted into the refit".
- **B**, the per-crossing record `<Track>RefitHit`: one row per crossed surface. Rows with `hitAccepted = 1` give the
  attached cluster through `selClusterIdx`, documented as an exact row link into `L1TSmartPixelsCluster`.

The cluster table is the same in every detector scenario's file of one input file (checked by the background study
on all 44 columns). Attachment is per detector scenario and per collection; nothing is re-guessed.

**Check** (`~/smartpixels/scratch_local/track_mvas_unattached_clusters/check_attached.py`; output `check_attached.json`
beside it; 2026-11-21 18:50 CST; peak 0.43 GB). No truth column read.

| file | collection | tracks | attached (A / B) | A not B | B not A | count, mask, crossings vs track summary: tracks differing | selected but not accepted | selected cluster outside the record's module | clusters attached to 2+ tracks |
|---|---|---|---|---|---|---|---|---|---|
| AAAA TTbar 5 (canon_v5) | prompt | 18,884 | 72,162 / 72,162 | 0 | 0 | 0, 0, 0 | 0 | 0 | 3,557 |
| AAAA TTbar 5 | extended | 26,737 | 81,119 / 81,119 | 0 | 0 | 0, 0, 0 | 0 | 0 | 5,755 |
| AAAA H->tautau 1 | prompt | 8,793 | 34,047 / 34,047 | 0 | 0 | 0, 0, 0 | 0 | 0 | 1,530 |
| AAAA H->tautau 1 | extended | 12,000 | 37,959 / 37,959 | 0 | 0 | 0, 0, 0 | 0 | 0 | 2,688 |
| AAAI TTbar 5 | prompt / extended | 18,884 / 26,737 | 60,677 / 68,714 (A = B) | 0 | 0 | 0, 0, 0 | 0 | 0 | 3,034 / 5,055 |
| IAAA TTbar 5 | prompt / extended | 18,884 / 26,737 | 47,589 / 54,465 (A = B) | 0 | 0 | 0, 0, 0 | 0 | 0 | 2,296 / 3,718 |
| IIAA TTbar 5 (two-layer production) | prompt / extended | 18,884 / 26,737 | 27,318 / 31,357 (A = B) | 0 | 0 | 0, 0, 0 | 0 | 0 | 1,267 / 1,944 |
| AAII TTbar 5 (second two-layer production) | prompt / extended | 18,884 / 26,737 | 45,739 / 52,215 (A = B) | 0 | 0 | 0, 0, 0 | 0 | 0 | 2,353 / 3,980 |
| IAAI TTbar 5 (second two-layer production) | prompt / extended | 18,884 / 26,737 | 36,238 / 42,185 (A = B) | 0 | 0 | 0, 0, 0 | 0 | 0 | 1,795 / 3,049 |

What this means for the inputs:
- In refit v3 a selected cluster is always accepted, so "selected but rejected" does not occur. Every unattached
  cluster is one the refit never chose.
- The record's module (`detId`) is the module of the chosen cluster. For a crossing without an attached cluster it is
  the module the record names. The refit's window can reach neighbouring modules too (section 2.1).
- About 3,500 clusters per 100 events (AAAA, prompt) are attached to two or more tracks. So "unattached to this
  track" includes clusters another track has taken.
- Independent of these links, the Python replay reproduces the refit's d0 within 1e-4 cm for 99.95-100 % of tracks
  (`doc-archive/two-layer-track-heads/README.md`). An exact replay-against-record comparison of the attached clusters
  can be added if wanted; the record above is CMSSW's own.

## 2. Inventory (INPUTS NOT DECIDED)

### 2.1 What "nearby" can mean (none chosen)

| vicinity | how it is found | modules | truth used | what the hardware refit already does |
|---|---|---|---|---|
| **The refit's own window** | the 4σ position ellipse of the refit's running prediction: m² < 16 in the prediction covariance, `nsig = 4` | every module of the surface the ellipse reaches | none | exactly this: it forms these candidates and ranks them |
| **The refit's window widened** (2×, 4× the width: m² < 64, < 256) | the replay's window code with a larger `nsig` | as above | none | the same machinery over a larger area |
| **The recorded module's projection cone** | residuals of the clusters in the record's module to the stored projection, divided by the stored cone σ (diagonal only, no correlation) | one module only | none | an approximation of the first row |
| **The outer-tracker-only extrapolation window** (the background study's) | helix extrapolation of the OT track to each surface, box of ±k × a width per surface and pT bin (`doc-archive/fisher-condensate/spec/window_width_payload.json`: 8 surfaces × 5 pT bins, from truth-matched pairs on TTbar files 1-2) | any (global coordinates) | once, to size the table | not done today; a separate search |

**Measured: candidates in the refit's own window** (AAAA, prompt collection, TTbar file 5, from `windowMult`, which
in refit v3 is the candidate count):

| surface | crossings | candidates per crossing: mean / 90 % | crossings with ≥ 2 | a cluster attached | candidates but none attached | two-layer choice: best / runner-up / skip |
|---|---|---|---|---|---|---|
| IL1 | 18,855 | 1.05 / 1 | 6.8 % | 87.9 % | 0.1 % | 87.9 / 0.0 / 0.1 % |
| IL2 | 18,855 | 0.78 / 1 | 4.2 % | 68.7 % | 1.6 % | 68.2 / 0.5 / 1.6 % |
| IL3 | 18,855 | 0.58 / 1 | 3.6 % | 51.7 % | 1.1 % | 51.3 / 0.4 / 1.1 % |
| IL4 | 18,855 | 0.49 / 1 | 5.7 % | 41.8 % | 0.4 % | 41.1 / 0.6 / 0.4 % |
| ID1 | 9,953 | 1.51 / 3 | 46.9 % | 86.4 % | 0.4 % | 80.2 / 6.1 / 0.4 % |
| ID2 | 8,281 | 1.48 / 3 | 44.8 % | 85.3 % | 0.6 % | 80.4 / 4.9 / 0.6 % |
| ID3 | 6,393 | 1.46 / 3 | 40.4 % | 85.4 % | 0.9 % | 80.8 / 4.6 / 0.9 % |
| ID4 | 4,555 | 1.82 / 4 | 47.2 % | 85.3 % | 1.1 % | 82.7 / 2.6 / 1.1 % |

No window was truncated. Per track: 1.45 unattached candidates on average; 54 % of tracks have at least one, 20 %
at least three. The background study's outer-tracker-only windows are much larger: 13.2 clusters at IL1, 3.0 at IL2,
1.1-1.4 at IL3-IL4, 2.1-5.0 on the discs (its census).

### 2.2 Per unattached cluster: what the cluster table carries

31 reconstruction columns (appendix A.1 lists them with their nano titles). **Under the physicist's constraint only
the position (x, y) and the angles (α, β) remain, with their transforms and parametrized sigmas (section 2.6). Shape,
charge and the CPE errors are out.** The full list, for the record:
- **Module and placement:** `detId`, `idxInDet`, `subdet`, `layer`, `disk`, `side`, `ring`, `surface`.
- **Position:** `localX`, `localY`, with CPE errors `sigX`, `sigY`; `globalR`, `globalPhi`, `globalZ`.
- **Shape and charge:** `size` (fired pixels), `sizeX`, `sizeY` (bounding box), `charge`.
- **Sensor angles, local:** `localCotAlpha`, `localCotBeta`, with errors `sigAlpha`, `sigBeta`; flags `hasAlpha`,
  `hasBeta`, `satAlpha`, `satBeta`.
- **Sensor angles, global:** `globalClusterPhi`, `globalClusterCotTheta`, with errors `sigGlobalClusterPhi`,
  `sigGlobalClusterCotTheta`. The background study found the disc values of these two not usable as stored.

13 further columns are truth-only (`tp*`) and are labels only.

### 2.3 Per unattached cluster, relative to the track (computable; none chosen)

- **Position residuals** in the module frame (x = r-φ; y = z on a layer, radius on a disc), to either:
  - the refit's running prediction (stored for the record's module: `projLocalX/Y`), or
  - the outer-tracker-only prediction (`projOTLocalX/Y`).

  Divided by the stored cones (`projSigX/Y`, `projOTSigX/Y`), by a cluster-side sigma, or by both combined (the CPE
  errors are excluded by the constraint; see 2.6 for the parametrized ones). Signed
  or absolute, per direction or combined. The Mahalanobis distance with the correlation term needs the replay (the
  nano stores the diagonal).
- **Angle residuals:** `localCotAlpha/Beta` minus the predicted `projCotAlpha/Beta` (or `projOTCotAlpha/Beta`), over
  `sigAlpha/Beta`. Also the global-direction residuals the background study used: polar angle, and sin θ-weighted
  azimuth.
- **The refit's ranking value for that candidate:** the innovation χ² including the angle terms where the refit uses
  them. **Replay only.** The nano stores the chosen candidate's value (`rankChi2`) and runner-up minus best
  (`selChi2Margin`). Also from the replay: the position-only m², the readout order (truncation), and the two-layer
  choice's path values.
- **Distance rank** among the unattached clusters of the crossing (nearest, second nearest, ...). Counts of
  unattached clusters inside 1, 2, 4 widths, or per direction.
- **Attached to another track:** from the link table of the same collection. In hardware this needs a second pass
  after all tracks are refitted.
- **Excluded** (the brief's item 5): any vertex-derived quantity, e.g. pointing to the vertex in z.

### 2.4 Per crossing (window): the refit's record, stored

52 columns, in appendix A.2.
- **Defined for every crossing, with or without an attached cluster:**
  - `layer`, `detId`;
  - `windowMult` (candidate count), `windowTruncated`;
  - `kchoice` (two-layer choice: best, runner-up, skip), `skipPrice`.
- **Only where a cluster is attached** (0 or −999 otherwise; measured on 20 events of AAAA TTbar 5):
  - the running projection and its cone: `projLocalX/Y`, `projCotAlpha/Beta`, `projSigX/Y`. Filled at 100 % of
    attached crossings, 0 % of the others, in canon_v5 and at the current tip alike;
  - the outer-tracker-only projection and its cone: `projOTLocalX/Y`, `projOTCotAlpha/Beta`, `projOTSigX/Y`. **Not
    filled at all in canon_v5**; at the current tip (100 events of TTbar file 4), 86 % of attached crossings, 0 % of
    the others;
  - the attached cluster's position, errors, angles and charge;
  - residuals, pulls, χ² increments;
  - `rankChi2`, and `selChi2Margin` (−999 with fewer than two candidates: filled at 23-25 % of attached crossings).
- **Truth-only (labels only):** `clusterMerged`, `selHitClass`, `tpChargeFrac`, `tpLocalCotAlpha`, `tpLocalCotBeta`.

Per-track summaries of these are in `L1TSmartPixelsTrack` (appendix A.4): crossings, accepted hits, layer mask,
maximum window multiplicity, χ² sums, shift χ².

### 2.5 What today's track MVAs already read (so "new" is the difference)

- **The six track-quality heads** (38 inputs, `heads_cmssw/models/MANIFEST.json`). Window-related among them:
  `spixMaxWindowMult`, `h_mean_wmult`, `spixAnyWindowTruncated`, `spixNCrossings`, `spixNAcceptedHits`,
  `spixLayerHitMask`. Nothing per unattached cluster.
  - **α but no β.** Inputs 25-27 are the χ² sums `spixChi2IncXTot`, `spixChi2IncYTot`, `spixChi2IncAlphaTot`. The
    nano also carries `spixChi2IncBetaTot`, which is not an input.
  - Inputs 32-38 (`h_nangle`, `h_chi2_angle_per_cl`, `h_chi2_pos_per_hit`, `h_mean_wmult`, `h_max_angle_pull`,
    `h_second_angle_pull`, `h_max_pos_pull`) build their angle terms from `hasAlpha`, `chi2IncAlpha` and `pullAlpha`
    only (`trackmva.hit_aggregates`; `HIT_COLS` reads no β column).
  - **Why, from the code and the history** (no document states it):
    - The set comes from the vertexing pilot's track MVAs (`ngtagger-train/eval_vertex/build_dataset.py`, untracked),
      built on the CNN-angle nanos v1-v3.
    - In those samples the refit "silently ran with α only" (`doc-archive/progress-2026-10/bugs_notes.md`, MB13:
      `useAngles` defaulted to "alpha"). β was not in the fit, so its χ² increments and pulls were 0 or absent.
    - The set was ported into `ngtagger.train.trackmva` on 2026-09-27 (b169137) with bit-exact closure against the
      pilot as the requirement. That was the day CMSSW dd38846 made `useAngles = alphaBeta` the default.
    - It was not revisited afterwards.
    - The earlier refit-quality study (`ngtagger.train.refitquality`) defines an input tier "C + β features and
      `spixChi2IncBetaTot`", but I found no recorded result for it.
    - My reading: β is missing by inheritance, not by a measured decision.
- **The start-radius head**, per crossed surface (`displacement.SLOT_SETS["start"]`): absolute pulls in x, y, α, β
  (it does read β); the hit's χ² increment; **the margin to the runner-up candidate** (`selChi2Margin`); the skip
  price; the projection cone σx, σy. Its other input sets also read `window_mult`. Nothing about an unattached
  cluster's position or angles.
- **For comparison, the background study's network** read up to the nearest 10 window clusters at IL1 and 6
  elsewhere, as tokens. Per token: normalised and absolute position residuals to the outer-tracker-only
  extrapolation, distance and rank, direction residuals with their σ and pulls, pointing to the vertex (excluded
  here), ln size, size x / y, charge, charge per pixel, CPE σx / σy, local cot α / cot β with σ and saturation flags,
  radius, |z|, surface.

### 2.6 Under the physicist's constraint: exactly what can be formed per unattached cluster

**From the cluster: its x, y, α, β only.**
- `localX`, `localY`, `localCotAlpha`, `localCotBeta`, in its module's frame: x = r-φ; y = z on a layer, the radius
  on a disc.
- Transforms of these by the module's placement:
  - global position (`globalR/Phi/Z`, with `detId`/`surface` naming the module);
  - global direction (`globalClusterPhi/CotTheta`, not usable as stored on the discs).
- Whether α or β sits at the emulator's clamp (`satAlpha/Beta`): a function of the value itself.

Excluded by the constraint: `size`, `sizeX`, `sizeY`, `charge`, `sigX`, `sigY`.

**Against the track** (P = a projection of the track onto the cluster's module; none chosen):
- **The four residuals:**
  - r_x = x − x_P, r_y = y − y_P;
  - r_α = cotα − cotα_P, r_β = cotβ − cotβ_P;
  - signed or absolute.
- **Normalised residuals:** r / σ, with σ² = σ_P² (the track side, from the projection's covariance) + σ_c² (a
  parametrized cluster-side sigma, below), per quantity.
- **Combined distances:** with the projection's covariance, over position, over angles, or over all four. The refit's
  own m² is position-only, in the prediction covariance.
- **Derived over the crossing's unattached clusters:** rank, nearest and second nearest (per quantity or combined),
  counts inside thresholds, the gap to the attached cluster.

**Which projection P is available, and where:**

| projection | x, y | α, β | track-side σ | in canon_v5 (today's heads' training files) | at the current CMSSW tip | for any module and any crossing |
|---|---|---|---|---|---|---|
| outer-tracker-only extrapolation | `projOTLocalX/Y` | `projOTCotAlpha/Beta` | `projOTSigX/Y` (x, y; excludes the measurement term) | **not stored** | only at crossings with an attached cluster (86 % of them), in that cluster's module | the replay (the OT helix and covariance through the refit's projector) |
| the refit's running state at that surface (the hits accepted on surfaces visited before it) | `projLocalX/Y` | `projCotAlpha/Beta` | `projSigX/Y` (x, y; after multiple scattering) | only at crossings with an attached cluster, in its module | the same | the replay (state and 4 × 4 covariance at the visit, angles included) |
| the final refitted track (all accepted hits) | — | — | the track's stored covariance (the refit's: σ(d0) 30 µm against 359 µm for the OT track) | helix and covariance per track | the same | onto a module: the module geometry the replay carries. Positions in global coordinates need no geometry; angles need the module's orientation |

So, from the study tier alone:
- Only unattached clusters in the module of a crossing's attached cluster can be compared with a stored projection.
- That excludes unattached clusters in neighbouring modules, and every surface with candidates but no attachment
  (0.1-1.6 % of barrel crossings, 0.4-1.1 % of disc crossings).
- Everything else needs the replay, or the module geometry with the final track.

**Which parametrized sigmas exist, per quantity:**

| quantity | cluster side, parametrized | payload | keyed on | permitted under the constraint? | track side |
|---|---|---|---|---|---|
| x | `R_u` (the refit's position error) | `refit_v3/*/rtables.json` | **cluster `sizeX`** and the predicted \|cot α\| | **no, as it stands** (keyed on size); no size-free x sigma exists | `projSigX`, `projOTSigX` (stored where a cluster is attached); the replay elsewhere |
| y | `R_v` | `refit_v3/*/rtables.json` | **cluster `sizeY`** and the predicted \|cot β\| | **no, as it stands**; no size-free y sigma exists | `projSigY`, `projOTSigY`; the replay |
| α | `sigAlpha` (the per-hit width the cluster table and the refit carry) | `smartpixels_emu/spix_emu_sigma_v2.json` (`spix_emu_alpha_sigma`) | surface and the reported \|cot α\| | yes | the replay (the projection covariance's angle block; not stored) |
| α, as the refit applies it | centre c and width w, in units of `sigAlpha`, at the predicted incidence key | `refit_v3/*/angles.json` (`angle_barrel`, `angle_disc`) | surface, sign, predicted key | yes | — |
| β | `sigBeta` | `spix_emu_sigma_v2.json` (`spix_emu_beta_sigma`) | surface and the reported \|cot β\| | yes | the replay |
| β, as the refit applies it | as for α | `angles.json` | as for α | yes | — |
| x, y, direction, combined track + cluster | 68 % widths of own-cluster residuals to the OT-only extrapolation | the background study's `spec/window_width_payload.json` (not a CMSSW payload) | surface and pT bin (8 × 5), from truth once | yes (truth only in deriving the table) | included |

**The refit's ranking score of candidates it did not accept: not stored in the study tier; recompute it in the
replay.**
- Stored per crossing:
  - the chosen candidate's score `rankChi2`;
  - runner-up minus best, `selChi2Margin` (only with two or more candidates: 23-25 % of attached crossings);
  - the two-layer choice `kchoice`.
- The replay's candidate step (`replay/arms.py`, `_cands`) gives, per candidate:
  - the projection (u, v, cot α, cot β) and its 4 × 4 covariance;
  - the ranking value;
  - the position-only m².
- **As the refit computes it, the score's position part uses `R_u`/`R_v`, i.e. the cluster's size.** Under the
  constraint there are two ways:
  - take the score as the refit's own decision variable;
  - recompute it with a size-free position sigma (choice 6).

## 3. Cost per input class (rough; estimated, not synthesised) — superseded by `INPUT_COSTS.md`

Per crossing; a track crosses 4-6 active surfaces; about 187 outer-tracker tracks per event. What the refit already
does per crossing:
- it projects (state and covariance);
- it evaluates m² for every cluster of the reachable modules (about 5 multiplications, 3 additions, 1 comparison per
  cluster);
- it ranks the candidates inside the ellipse (an innovation χ² of up to 4 dimensions, about 20 multiplications per
  candidate);
- it keeps the best and the runner-up.

The background study estimated the whole refit at 300-800 multiplications per track.

| input class | needs beyond today's refit | extra arithmetic per crossing | extra comparators per crossing | note |
|---|---|---|---|---|
| unattached candidates in the refit's window (count; candidates but none attached) | nothing new: m² < 16 is already tested | one small counter | 0-1 | `windowMult` already exists |
| gap between the attached ranking value and the best unattached one | the ranking values exist | 1 subtraction | 1 per candidate (running minimum) | derivable today from `kchoice`, `rankChi2`, `selChi2Margin` |
| nearest / second-nearest unattached candidate per direction, in widths | residual / σ per candidate (σ⁻¹ precomputed) | 2 multiplications per candidate | about 8 per candidate (min and second min, 4 directions) | inside the refit's window: few candidates (table 2.1) |
| angles (α, β residuals) of the nearest unattached candidate | a register selected by the minimum | none if the ranking already formed them; otherwise 2 subtractions, 2 multiplications | 0 (multiplexers, about 30 LUTs) | shape and charge are excluded by the physicist's constraint |
| counts at 2× / 4× the width | the cluster search widened (m² < 64 / 256) | about 10 operations per extra cluster examined; about 4× / 16× the clusters | 2 per extra cluster | the dominant cost: at IL1 tens to a few hundred clusters per crossing at 4×, i.e. the refit's own order of arithmetic |
| the outer-tracker-only window | a second search with the width table (40 numbers in a lookup) | as the previous row for its cluster count (about 13 at IL1, 1-5 elsewhere) | as above | a search the refit does not do today |
| attached to another track | a used-flag per cluster after all tracks | small | 1 per candidate | architectural: a second pass, i.e. latency |
| per surface or summed over surfaces | — | an adder tree if summed | — | per surface multiplies the number of inputs by up to 8 |

**The BDT.** The six heads cost about 4,200 comparators per window (6 heads × 100 trees × 7 nodes, measured), 8,400
for the two windows. More inputs do not change that count, because the tree budget is fixed by depth and rounds; they
add input routing only. Whether more information wants more nodes is open. The learning-curve study found today's
inputs capacity-limited only for the prompt-window 1/R head (`doc-archive/two-layer-track-heads/results/learning_curve.md`).

## 4. The rest of the plan (after the inputs are decided; not started)

- **Input tables:** one per study-tier file, aligned to the head caches' track order. Same file and same track order,
  checked by comparing track columns; never joined across tiers by (run, lumi, event).
  - Truth screen: every input by nano title, `refuse_truth_inputs`, and a name screen for `tp*`.
  - Truth enters only as labels, and in the width table if that vicinity is chosen.
- **Comparison, like for like:** the existing recipes (the six heads by `retrain_heads.py`; the start-radius head by
  `start_radius.py`), prompt collection, standard track MVAs against track cloud MVAs.
  - Same 1,150 events, same canon split, the deterministic fit plus seeded trials. TTbar files 4 and 6 never read.
  - Per head: information (log-loss gain), width W and coverage; clean-head AUC and efficiency at fixed fake rate;
    start-radius efficiency at 10 %. Paired event bootstrap; the trees' gain per added input.
  - Detector scenarios: AAAA first; then AAAI, IAAA and the two-layer ones.
- **Pre-declared criteria.**
  - MATERIAL: any truth-screen failure; the attachment check failing on any file used; input rows misaligned with the
    caches; TTbar file 4 or 6 read.
  - MINOR, documented: the approximation of the chosen vicinity (e.g. one module instead of all reachable modules);
    the replay's 0.05 % of tracks that differ from CMSSW.
- **Cost:**
  - Input tables from the nano only: minutes per detector scenario (below the 1.5 GB line).
  - Replay-based tables (exact candidate lists): about 10-15 lane minutes per detector scenario, one quantization
    scenario.
  - Six-head trainings: about 1 minute per scenario and collection for 20 trials.
  - Start-radius head: about 5 lane minutes per scenario and collection.
  - The jet-level check of the background study: not costed yet.

## 5. Choices for the physicist

1. **Vicinity** (the main one):
   - (a) the refit's own 4σ window only: cheapest; about 1.5 unattached candidates per track;
   - (b) the refit's window widened to 2× or 4× the width;
   - (c) the background study's outer-tracker-only window: about 13 clusters at IL1.
2. **Source:**
   - (a) the nano only: stored projections and cones, the record's module, the stored best and runner-up scores;
   - (b) the Python replay: CMSSW's exact candidate lists across modules, with a ranking value per candidate; about
     10-15 lane minutes per detector scenario.
3. **Clusters attached to another track:** (a) treat as unattached; (b) flag them (needs a second pass in hardware);
   (c) leave them out.
4. **Granularity:** (a) per surface; (b) summed over surfaces; (c) both.
5. **Projection to compute the four residuals against** (section 2.6):
   - (a) the outer-tracker-only extrapolation;
   - (b) the refit's running state at that surface;
   - (c) the final refitted track;
   - (d) more than one.
6. **Position sigma without cluster size** (needed for normalised x, y residuals and for a ranking score under the
   constraint; none exists in the payloads):
   - (a) the projection cone alone (track side only);
   - (b) a new size-free table keyed on surface and predicted angle;
   - (c) the background study's truth-derived width table (8 surfaces × 5 pT bins, track and cluster combined).
7. **β in the standard track MVAs:** (a) leave as is, comparing cloud against standard like for like; (b) add the β
   counterparts (`spixChi2IncBetaTot`, β pulls) to the standard set first, so that the cloud comparison does not also
   measure β.

## Appendix A: every column (from `canon_v5/spstudy_AAAA_f05_100ev.root`; titles as stored)

### A.1 Cluster table `L1TSmartPixelsCluster` (one entry per cluster, every cluster of the event; identical in every detector scenario's file)

| column | kind | nano title |
|---|---|---|
| `subdet` | reconstruction | 1 = TBPX barrel, 2 = pixel disc |
| `layer` | reconstruction | TBPX layer 1..4; 0 on a disc |
| `disk` | reconstruction | pxfDisk (1-8 TFPX, 9-12 TEPX); 0 on the barrel |
| `side` | reconstruction | pxfSide: 1 = -z, 2 = +z; 0 on the barrel |
| `ring` | reconstruction | ring (pxfBlade in the Phase-2 numbering); 0 on the barrel |
| `surface` | reconstruction | IT surface: 1-4 = IL1-IL4 (TBPX layer), 10 + disk on the discs (ID1-ID4 = 11-14). Rows are all barrel clusters, then all disc clusters |
| `sizeX` | reconstruction | cluster bounding-box extent in pixels, local x |
| `sizeY` | reconstruction | cluster bounding-box extent in pixels, local y |
| `hasAlpha` | reconstruction | sensor reports an alpha at all, whatever its value: angleSource emu ALWAYS 1 (a flag that depended on the value would tell class C from class T); payload 0 outside the PixelAV validity gate and on discs. Algorithms apply their own /cot/ cap (the refit: measAngleMaxAbs = 12) |
| `hasBeta` | reconstruction | sensor reports a beta; as hasAlpha |
| `satAlpha` | reconstruction | the emulated alpha (angleSource emu) hit its clamp at +-(90 - 0.01) deg: the reported value is the bound (/cot/ ~ 5730; hasAlpha stays 1); always 0 for the payload source |
| `satBeta` | reconstruction | as satAlpha, for beta |
| `tpEmuClass` | **truth: labels only** | TRUTH-ONLY, VALIDATION ONLY (a truth tell by construction; never a feature): SmartPixels-output emulator class, 1 = T (angle emulated from the dominant TP's truth), 0 = C (CNN + drawn residual), -1 = not the emu angle source |
| `idxInDet` | reconstruction | position of the cluster within its module; (detId, idxInDet) is a stable key |
| `size` | reconstruction | FIRED-PIXEL COUNT (not the bounding box): charge/size is the real charge density |
| `tpIdx` | **truth: labels only** | TRUTH-ONLY, dominant charge contributor: row in L1TTP of the matched TrackingParticle (>= 0); -1 not truth-matched; -2 TrackingParticle product or L1TTP unavailable; <= -3 matched TP not selected into L1TTP (its selection is stated in the L1TTP table doc), -3 - tpIdx is its index in the TrackingParticle collection (mix:MergedTrackTruth), which is NOT written -- unlike L1TTP_genPartIdx, where -3 - x is a row of the written GenPart table. Two objects share a TP iff their tpIdx are equal |
| `detId` | reconstruction | module rawId; join key to the refit hit table detId |
| `localX` | reconstruction | cluster position, module-local x [cm] |
| `localY` | reconstruction | cluster position, module-local y [cm]; along z on TBPX, along the radius (pointing inward) on a disc |
| `globalR` | reconstruction | POSITION. Cylindrical radius of WHERE THE CLUSTER IS [cm], full float |
| `globalPhi` | reconstruction | POSITION. Azimuth of WHERE THE CLUSTER IS, in CMS global coordinates [rad]. This is a location on the detector surface and has NOTHING to do with any direction or angle estimate: it is atan2(y,x) of the cluster centroid. Pairs with globalR and globalZ to give the full position. Do NOT confuse with globalClusterPhi, which is a DIRECTION. Full float |
| `globalZ` | reconstruction | POSITION. CMS global z of WHERE THE CLUSTER IS [cm] |
| `globalClusterPhi` | reconstruction | DIRECTION. Azimuth of the SMART-PIXEL ML ANGLE ESTIMATE for this cluster, rotated into CMS global coordinates [rad]. This is the estimated direction of the PARTICLE that made the cluster -- the ML regressor output, carrying the PixelAV response -- NOT a position. It is the global counterpart of localCotAlpha/localCotBeta, which are module-frame by definition (PixelAV) and have no meaningful global variant. Do NOT confuse with globalPhi, which is WHERE the cluster is. Uses the per-module surface rotation (TBPX tilt reaches 16.5 deg, so it is not a per-layer constant). Uncertainty: sigGlobalClusterPhi |
| `globalClusterCotTheta` | reconstruction | DIRECTION. cot(theta) = pz/pt of the SMART-PIXEL ML ANGLE ESTIMATE, CMS global frame. Chosen over eta because the r-z Hough wants z = z0 + r*cotTheta directly; measured median RMS of z - r*cotTheta along one track is 0.20 cm, against 3.47 cm for using z alone. SENSE is supplied by physics, not by the module frame: cotAlpha/cotBeta are ratios and so are blind to direction reversal, and the sign is fixed by requiring the direction to point AWAY from the beam axis on TBPX and AWAY from z = 0 on the discs. TBPX tracks that curl back inward violate that and keep an irrecoverable sign ambiguity -- 15% of tracks below 0.5 GeV, falling to 2% above 5 GeV. Uncertainty: sigGlobalClusterCotTheta |
| `sigGlobalClusterPhi` | reconstruction | Uncertainty on globalClusterPhi [rad], propagated from the module-frame sigAlpha/sigBeta through the SAME per-module rotation by a numerical Jacobian, added in quadrature. Alpha and beta are treated as independent, matching how the refit applies them as two independent scalar Kalman updates |
| `sigGlobalClusterCotTheta` | reconstruction | Uncertainty on globalClusterCotTheta, same propagation |
| `sigX` | reconstruction | CPE position uncertainty, local x [cm] |
| `sigY` | reconstruction | CPE position uncertainty, local y [cm] (sigma_r on a disc) |
| `charge` | reconstruction | cluster charge [electrons] (SiPixelCluster::charge) |
| `localCotAlpha` | reconstruction | SENSOR angle estimate, module-local cotAlpha (-999 if none) |
| `localCotBeta` | reconstruction | SENSOR angle estimate, cotBeta (signed; on a disc the sign flips with the module facing, use globalClusterCotTheta to compare directions) |
| `sigAlpha` | reconstruction | angle-estimator resolution of localCotAlpha (a sigma of cotAlpha, dimensionless) |
| `sigBeta` | reconstruction | angle-estimator resolution of localCotBeta (a sigma of cotBeta, dimensionless) |
| `tpPt` | **truth: labels only** | TRUTH-ONLY: pT [GeV] of the dominant TP |
| `tpVx` | **truth: labels only** | TRUTH-ONLY: dominant TP production vertex x [cm] |
| `tpVy` | **truth: labels only** | TRUTH-ONLY: dominant TP production vertex y [cm] |
| `tpVz` | **truth: labels only** | TRUTH-ONLY: dominant TP production vertex z [cm] |
| `tpEta` | **truth: labels only** | TRUTH-ONLY: dominant TP eta AT PRODUCTION, 12 bits; for projections use L1TTP[tpIdx] |
| `tpPhi` | **truth: labels only** | TRUTH-ONLY: dominant TP phi AT PRODUCTION, 12 bits; for projections use L1TTP[tpIdx] |
| `tpLocalCotAlpha` | **truth: labels only** | TRUTH-ONLY: TRUE incidence cotAlpha at this module (helix-propagated), i.e. what the sensor is trying to measure |
| `tpLocalCotBeta` | **truth: labels only** | TRUTH-ONLY: true incidence cotBeta |
| `tpGlobalClusterPhi` | **truth: labels only** | TRUTH-ONLY: true direction, global phi [rad] |
| `tpGlobalClusterCotTheta` | **truth: labels only** | TRUTH-ONLY: true direction, global cot(theta) |
| `tpChargeFrac` | **truth: labels only** | TRUTH-ONLY: dominant contributor share of the cluster charge |

### A.2 The refit's per-crossing record `L1TSmartPixelsRefitHit` (prompt collection; `L1TSmartPixelsExtRefitHit` has the same 52 columns for the extended collection)

| column | kind | nano title |
|---|---|---|
| `layer` | reconstruction | IT surface of the crossing: 1-4 = TBPX IL1-IL4, 11-14 = ID1-ID4 (L1TSmartPixelsCluster_surface) |
| `hitAccepted` | reconstruction | selected hit accepted into the KF |
| `windowTruncated` | reconstruction | window hit the maxHitsPerWindow truncation |
| `hasAlpha` | reconstruction | synthesized cotAlpha available |
| `hasBeta` | reconstruction | synthesized cotBeta available |
| `recoSizeX` | reconstruction | selected cluster extent in pixels along local x |
| `recoSizeY` | reconstruction | selected cluster extent in pixels along local y |
| `clusterMerged` | **truth: labels only** | TRUTH-ONLY: a second TP contributes more than clusterMergeFrac of the cluster charge |
| `windowMult` | reconstruction | digis collected in window (post truncation) |
| `trackIdx` | reconstruction | index of the owning track in the L1TSmartPixelsTrack table |
| `flags` | reconstruction | packed flags (bit0 hitAccepted, bit1 windowTruncated, bit2 hasAlpha, bit3 hasBeta) |
| `selClusterIdx` | reconstruction | row of the SELECTED cluster in L1TSmartPixelsCluster (-1 if none). EXACT link: both tables walk the same SiPixelRecHitCollection with the same filter and order. Consumers MUST assert cluster[selClusterIdx].detId == detId. Link by this index, not by position: recoLocalX/Y here are full floats while the cluster table stores localX/Y at 16 bits, so the two positions differ at the storage step |
| `selHitClass` | **truth: labels only** | TRUTH-ONLY simlink class of the selected hit by its dominant charge contributor: 0 the OT track's loosely-genuine TP (L1TTrack_tpIdx, not the SmartPixels track's tpIdx), 1 another TP, 2 noise, -1 no hit accepted |
| `kchoice` | reconstruction | refit v3: the two-layer choice committed at the window this crossing opened (0 best, 1 runner-up, 2 skip; -1 none or v2) |
| `detId` | reconstruction | module rawId of the crossing |
| `projLocalX` | reconstruction | RUNNING projection: track state as of this layer's visit, local x [cm] |
| `projLocalY` | reconstruction | RUNNING projection, local y [cm] |
| `projCotAlpha` | reconstruction | RUNNING projection, expected cotAlpha |
| `projCotBeta` | reconstruction | RUNNING projection, expected cotBeta |
| `projOTLocalX` | reconstruction | OT-ONLY projection (the OT track, no Kalman updates), local x [cm] |
| `projOTLocalY` | reconstruction | OT-ONLY projection, local y [cm] |
| `projSigX` | reconstruction | sqrt((H C H^T)_xx) [cm]: REFIT-ORDER projection cone from the RUNNING covariance, recorded after multiple-scattering Q and before this layer's update, EXCLUDING the measurement term. Compare against projOTSigX to isolate what the refit buys. Present on every crossing, including the ~10% whose window is empty |
| `projSigY` | reconstruction | sqrt((H C H^T)_yy) [cm] |
| `projOTSigX` | reconstruction | sqrt((H C_OT H^T)_xx) [cm]: single-shot projection cone from the OT covariance, EXCLUDING the measurement term |
| `projOTSigY` | reconstruction | sqrt((H C_OT H^T)_yy) [cm] |
| `projOTCotAlpha` | reconstruction | OT-ONLY expected cotAlpha |
| `projOTCotBeta` | reconstruction | OT-ONLY expected cotBeta |
| `recoLocalX` | reconstruction | reco cluster local x [cm] (-999 if none) |
| `recoLocalY` | reconstruction | reco cluster local y [cm] (-999 if none) |
| `sigX` | reconstruction | reco local-x uncertainty from the pixel CPE [cm] (-999 if none) |
| `sigY` | reconstruction | reco local-y uncertainty from the pixel CPE [cm] (-999 if none) |
| `recoCharge` | reconstruction | selected cluster charge [electrons] (-999 if none) |
| `tpChargeFrac` | **truth: labels only** | TRUTH-ONLY dominant contributor share of the cluster charge (-999 if none) |
| `projResX` | reconstruction | reco minus projected-crossing local x [cm] (-999 if none) |
| `projResY` | reconstruction | reco minus projected-crossing local y [cm] (-999 if none) |
| `recoCotAlpha` | reconstruction | reco cotAlpha of the selected hit (-999 if none) |
| `recoCotBeta` | reconstruction | reco cotBeta of the selected hit (-999 if none) |
| `sigAlpha` | reconstruction | per-hit cotAlpha sigma from the PixelAV payload (-999 if none) |
| `sigBeta` | reconstruction | per-hit cotBeta sigma from the PixelAV payload (-999 if none) |
| `pullX` | reconstruction | KF pull x = r/sqrt(S) (-999 if none) |
| `pullY` | reconstruction | KF pull y = r/sqrt(S) (-999 if none) |
| `pullAlpha` | reconstruction | KF pull cotAlpha = r/sqrt(S) (-999 if none) |
| `pullBeta` | reconstruction | KF pull cotBeta = r/sqrt(S) (-999 if none) |
| `chi2IncX` | reconstruction | crossing chi2 increment, local-x position term (-999 if none; 0 if not applied) |
| `chi2IncY` | reconstruction | crossing chi2 increment, local-y position term (-999 if none; 0 if not applied) |
| `chi2IncAlpha` | reconstruction | crossing chi2 increment, cotAlpha angle term (-999 if none; 0 if not applied) |
| `chi2IncBeta` | reconstruction | crossing chi2 increment, cotBeta angle term (-999 if none; 0 if not applied) |
| `selChi2Margin` | reconstruction | runner-up minus best selection chi2 (>=0; -999 if <2 candidates or no accepted hit) |
| `tpLocalCotAlpha` | **truth: labels only** | TRUTH-ONLY unsmeared parent local cotAlpha of the selected hit (-999 if none) |
| `tpLocalCotBeta` | **truth: labels only** | TRUTH-ONLY unsmeared parent local cotBeta of the selected hit (-999 if none) |
| `rankChi2` | reconstruction | refit v3: the chosen candidate's ranking innovation chi2 (-999 if none or v2) |
| `skipPrice` | reconstruction | refit v3: the skip price of the window opened at this crossing (-999 if none or v2) |

### A.3 The accepted-hit link `L1TSmartPixelsTrackCluster` (and `L1TSmartPixelsExtTrackCluster`)

| column | kind | nano title |
|---|---|---|
| `trackIdx` | reconstruction | row of the track in L1TSmartPixelsTrack |
| `clusterIdx` | reconstruction | row of the cluster in L1TSmartPixelsCluster |

### A.4 Per-track summaries of the refit's crossings in `L1TSmartPixelsTrack` (the window- and hit-related ones)

| column | kind | nano title |
|---|---|---|
| `spixStatus` | reconstruction | packed refit status (bit0 refitPerformed, bit1 otCovOK, bit2 RETIRED, bit3 anyWindowTruncated) |
| `spixAnyWindowTruncated` | reconstruction | at least one crossing window hit maxHitsPerWindow |
| `spixNCrossings` | reconstruction | valid layer crossings attempted |
| `spixNAcceptedHits` | reconstruction | hits accepted into the KF |
| `spixLayerHitMask` | reconstruction | accepted-hit bitmask, bits 0-3 = IL1-IL4, bits 4-7 = ID1-ID4; popcount == nAcceptedHits |
| `tpNITClusters` | **truth: labels only** | TRUTH-ONLY, accepted IT clusters (0..spixNAcceptedHits) owned by the tpIdx TP; 0 if unmatched. Weighted purity = (0.5 x tpNOTClusters + tpNITClusters) / (L1TTrack_nStubs[l1TrackIdx] + spixNAcceptedHits) |
| `spixMaxWindowMult` | reconstruction | max window multiplicity over this track's crossings |
| `spixChi2IncXTot` | reconstruction | sum of local-x chi2 increments over crossings |
| `spixChi2IncYTot` | reconstruction | sum of local-y chi2 increments over crossings |
| `spixChi2IncAlphaTot` | reconstruction | sum of cotAlpha chi2 increments over crossings (r-phi total = X + Alpha) |
| `spixChi2IncBetaTot` | reconstruction | sum of cotBeta chi2 increments over crossings (r-z total = Y + Beta) |
| `spixChi2ITAtOT` | reconstruction | chi2 of the ACCEPTED IT hits against the UNMODIFIED OT track helix. Needs no stubs, so it travels with the track. CAVEAT: the refit selected these hits by minimising this, so a large OT-to-refit drop is equally the signature of chasing wrong hits |
| `spixChi2ITAtRefit` | reconstruction | same accepted IT hits against the FINAL refit helix |
| `spixShiftChi2` | reconstruction | da^T (C_OT - C_refit)^-1 da: how far the fit moved, in units of the information that moving it required (-999 if the covariance difference is not invertible) |
