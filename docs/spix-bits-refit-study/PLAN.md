# SmartPixels output bits → track refit: study design

> Until 2026-11-17 the reference now written "unquantized, no cluster limit" was called "implemented now". It is the refit as the CMSSW code runs it: nothing quantized, position error using the cluster size, every cluster available, no cap of three per sub-area.

Revision 1, 2026-11-11. Draft 0 was reviewed once (physics and statistics, both approve with changes; reviews in
`reviews/`). Their changes are folded in here; the list is in section 12. Nothing is implemented yet.

## 1. Question

How does the precision of the four SmartPixels outputs per cluster (x, y, α, β) change what the L1 track refit
delivers: the d0 resolution, the z0 resolution, and the track-MVA head outputs? Compared between

- the reference with nothing quantized and no cluster limit (Phase-2 offline rec-hit positions in float, emulated angles),
- the SmartPixels network's own resolution with no bit limit (float),
- a 16-bit cluster (4 bits each for x, y, α, β),
- a bending-angle-only cluster (4 bits β, 6 bits each x and y, no α),
- and everything between 4 bits and full resolution, one output at a time.

Detector scenarios: AAAA, AAAI and IAAA, the same quantization scenarios in each.

## 2. Conventions (fixed for the whole study)

All four outputs are quoted in the **SmartPixels (PixelAV) frame**, as in `../spix-output-bits/`:

| SmartPixels output | meaning | in our CMS samples | name in the replay code | mostly drives |
|---|---|---|---|---|
| x | along the 50 µm pitch | module-local y (z in the barrel, radial on discs) | y | z0, tan λ |
| y | along the 12.5 µm pitch | module-local x (r-φ) | x | d0, φ0 |
| α | angle along x | local cot β (CMS) | "beta" | hit choice in z |
| β | angle along y, **the bending angle** | local cot α (CMS) | "alpha" | hit choice in r-φ |

- Angles swap with no sign change; position residuals swap and change sign (dx_CMS = −dy_SP, dy_CMS = −dx_SP).
- Every quantization scenario is registered with its name in both frames, because the code's "alpha" is the SmartPixels β.
- An allocation is written x/y/α/β in bits, e.g. 4/4/4/4. "F" = float (not quantized), "0" = not sent.
- d0 and z0 are given in µm, angle errors in cot per link.

**Position range.** The value is an offset inside a range; nothing else is sent (no pixel address, no cluster size).
- Best case: the 48 × 192-pixel sub-area, 2.4 mm × 2.4 mm. The sub-area's identity comes for free.
- Whole sensor: 16 sub-areas, **4 × 4, so 9.6 mm per axis** (confirmed, section 10). A whole-sensor code
  with N bits then has exactly the step of a sub-area code with N − 2 bits. On the simulated modules (16.8 × 21.6 mm
  and larger) this means a mosaic of such sensors, each identified for free.
- So one scan in step size covers both. Every position axis is labelled with the step and both bit counts.

| step [µm] | 600 | 300 | 150 | 75 | 37.5 | 18.8 | 9.4 | 4.7 | 2.3 |
|---|---|---|---|---|---|---|---|---|---|
| sub-area bits | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| whole-sensor bits | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| step/√12 [µm] | 173 | 87 | 43 | 22 | 11 | 5.4 | 2.7 | 1.4 | 0.7 |

**Angle range.** Coded in cot, per link, over the central 99.5 % of clusters from charged particles with
pT ≥ 2 GeV (prompt and displaced), with 2 of the 2^N codes for underflow/overflow. Decoded at the link receiver by
link location. A link = layer or disc ring × z side × module facing (the definition in `quant_bits.py`; the facing
flips the sign of the local angle, so it must be in the key). **Every bit plan with angles is also run with one
global range.**

## 3. Vehicle: the Python refit replay

The study runs in the replay (`ngtagger-train/eval_refitq/replay`), not in CMSSW.

- The replay is refit v3: against CMSSW it chooses the same cluster on every crossing.
- About 25 s per quantization scenario per detector scenario per 100-event file, against about 8 h of production per variant in CMSSW.
- CMSSW has no stage that smears or quantizes cluster measurements today (the bit-width knobs are only planned).
  Adding one is 300–500 lines over 6–9 files, plus productions, plus Docker.
- **Traded away:** nothing downstream of the track (PF, jets, taggers) is rebuilt, so this study gives no jet-tagger
  number. A CMSSW measurement stage for the one or two allocations chosen here is a follow-up, not part of this
  plan.

Inputs: canon_v5 study-tier nanos (TTbar files 1–10 × AAAA/AAAI/IAAA, 100 events each, on WDMac), which carry the
cluster table and the stored CMSSW v3 result. The replay's default path still points at canon_v4, most of which was
deleted; it is repointed, and the v3 calibration set canon_v5 was produced with is pinned and loaded exactly.
**Every run needs WDMac** (nanos, calibration files) **and the SD card** (network predictions).

## 4. Emulating the SmartPixels outputs

One new step between `AR.prepare` and `AR.run_arm` rewrites the cluster columns (`localX`, `localY`,
`localCotAlpha`, `localCotBeta`, the has-angle flags). Assumed errors are set in the consumer (4c). All of it is
consumer-side; no sample changes.

### 4a. Positions

- **Base position = today's rec-hit position.** It stays, because it sits on the particle's real, scattered path.
- **Why not "true crossing + network residual":** the only position truth in the nano is the tracking particle's
  helix from its production point, with no multiple scattering. Below ~15 GeV d0 is dominated by scattering (layer-1
  module about 47 µm·GeV/pT, beam pipe about 11 µm·GeV/pT, against a 3–4 µm hit term). Hits placed on the helix
  would come out far too good.
- **Quantizer.** The network output is continuous, while today's rec hits sit on a comb (a quarter to a third of
  layer-1 clusters lie exactly at a pixel centre; the 2.4 mm sub-area grid is counted from the module edge — corrected
  2026-11-17 after the pre-merge review: it is not tiled per sensor, the larger modules, 33.85 × 43.45 mm, are not a whole
  number of sub-areas, so a narrow last sub-area exists at their far edge and a position beyond the edge is clipped into
  the edge sub-area). So each cluster
  gets its own grid phase, tied to the cluster and equal in every quantization scenario:
  q = x0 + (floor((x − x0)/step − φ) + φ + ½)·step, φ = hash(run, lumi, event, module, local position) ∈ [0, 1).
  The quantization error is then uniform on ±step/2 for every cluster. "N bits" for a position therefore means a
  step of 2.4 mm / 2^N with this per-cluster phase, not an exact N-bit code: the grid has 2^N + 1 positions across a
  sub-area (at 4 bits 1.6 % of decoded positions lie outside the cluster's own sub-area). The comb is confirmed first on canon_v5
  (file 4, seconds).
- **Float "network" point: positions cannot be made better than today's by adding noise.** Today's layer-1 base is
  3.1 µm (y) / 12.3 µm (x) for the sensor alone (3.8 / 15.6 µm with beam-pipe scattering in the measure); the
  network is 2.0 / 7.6 µm. Read near full resolution in three ways, quoted together:
  1. **measured, upper bound:** today's positions as stand-in;
  2. **model, at every pT:** on forced refits (same clusters, 6), the measured width scaled by the refit's own
     covariance with the network's position errors over the covariance with today's; and a straight line of
     width² against single-hit variance through the fine-step points. The value is the first; the band runs between
     the two; drawn hatched and labelled "model", never as a measured point;
  3. **direct, where scattering is negligible:** barrel-only tracks with pT ≥ 50 GeV, hits = helix + drawn network
     position residual. Shown only if at least 200 such tracks exist.
- **Single-hit resolution axis.** Curves near full resolution are drawn against the measured single-hit variance per
  quantization scenario: RMS of (emulated position − helix) on barrel layer-1 clusters with p ≥ 40 GeV.
- **When the model value is not given** (only the interval from the covariance-scaled value to the stand-in):
  fewer than 3 fine-step points (step ≤ 18.8 µm in y, ≤ 75 µm in x, and ≥ 98 % of tracks with unchanged clusters);
  significant curvature; Gaussian-noise points off the quantized curve by more than 3 sd; or the two model values
  further apart than the measured change over those points. Where the width does not depend on the step at all (low
  pT), it is stated as "no measurable sensitivity".

### 4b. Angles

- **Network-resolution angles:** for clusters with angle truth (class T), angle = true local cot + a residual from
  the full-MLP quantized network (`predictions_full_mlp_4-quantized.parquet`), drawn by the cluster's hash from the
  network clusters in the same true (cot α, cot β) cell (`quant_bits.draw`). α and β residuals are drawn together.
  Scattering changes the direction by ~1 mrad, negligible against 75 mrad, so the helix direction is a fair truth
  here.
- Clusters without angle truth (class C, the CNN stand-in) keep their present angle and are quantized like the rest.
- **Underflow/overflow code: the angle stays usable** (physicist, 2026-11-11), with its own cost, because the code
  only says "below the range" or "above the range" and that interval is far wider than a normal step:
  - cost = 0 if the track's predicted angle is itself beyond that range edge; otherwise ((edge − predicted)/σ)²,
    the distance from the prediction to the nearest angle the code allows, with σ from the angle table;
  - it enters the ranking, the two-layer choice and the skip-price comparison like any angle χ²;
  - it does not enter the Kalman update (a one-sided statement has no central value);
  - control at the fixed points: flagged angle unusable, priced for the angles the cluster has.
- **Assumed angle error:** a table per link (pool) of the residual's mean and width, fitted against the true cot and
  looked up at the track's **predicted** cot, as v3 does; the measured quantization variance is added. It replaces
  v3's angle tables in barrel and discs through one new error mode (the disc code path otherwise overwrites it).
- **Ranges and table are fitted in-sample on all ten files** (200 events left some edges resting on a few tracks):
  - at least 8,000 target clusters per link (20 beyond each edge), at least 400 per table interval;
  - short links are pooled: first with their ±z mirror (sign of the z-odd angle flipped; accepted if the edges agree
    within 2 sd), then the other facing, then the neighbouring ring.

### 4c. Which clusters are sent: three per sub-area, by pT from the bending angle

Revised 2026-11-11 (physicist): "translate the bending angle to pT under the d0=0 hypothesis and rank them that
way, this would be the natural target for filtering high vs low pT tracks which more likely results in good >2GeV
track reconstruction". The first scan kept three at random; that rule stays as a control.

- **Rule.** Per 2.4 mm sub-area and bunch crossing the three clusters of highest pT are sent. On the chip this
  choice precedes the output quantization, so it uses the network's unquantized bending angle (SmartPixels β =
  true local cot + the drawn network residual) of every cluster, in every quantization scenario, including those
  where β is not sent or coarsely sent.
- **Translation** (`emulate.pt_from_bending_angle`). A track from the beam line (d0 = 0) with radius of curvature
  R = pT / (0.2998 · 3.8112 T · 0.01) cm crosses radius r with its transverse direction turned by ψ from the radial
  direction, |sin ψ| = r / (2R). The measured β is p_x / p_z in the module frame. With the module's axes e_x, e_z as
  global vectors, the cluster's azimuth (r̂, φ̂) and the straight-line slope z / r from the origin (z0 = 0, needed
  on the discs only), w = e_x − β e_z gives (r̂·w) cos ψ + (φ̂·w) sin ψ = −(z/r) w_z; the solution with the
  smaller |sin ψ| is taken and pT = 0.011426 · r[cm] / (2 |sin ψ|) GeV.
- **Facing and tilt** are in e_x, e_z (taken per module from the geometry), so no sign convention is assumed.
- **Lorentz drift** needs no correction: the network reports the track's incidence angle (it is trained on the true
  cot β), not the apparent direction of the charge cloud.
- **Clusters without angle truth** (the CNN stand-in) are ranked with the bending angle they have: the chip ranks
  what it measures and does not know the truth class. A cluster with no bending angle at all ranks last.
- **Controls:** three at random (the first scan's rule) and all clusters sent, at the fixed points.
- **Known properties of the estimate** (code review round 3, 10 events of AAAA; documented, nothing tuned, the
  angles being placeholders):
  - *The network's bending-angle bias is not removed.* The network's β residual has a median of about −0.025 in
    cot at both signs of the true angle, three times the bend of a 2 GeV track on barrel layer 1 (0.008), and the
    estimate uses the angle as it comes. Subtracting the per-cell median, as a chip calibration would, narrows the
    68 % width of 1/pT_est − 1/pT from 4.06 to 3.80 /GeV on barrel layer 1 (−6 %), 9.2 to 6.7 /GeV on disc 1 and
    19.4 to 14.8 /GeV on disc 4. With or without it the estimate is noise on the inner layers (median pT_est =
    0.13 × true pT on barrel layer 1) and carries information only from barrel layers 3-4 outward, where the cap
    barely acts.
  - *On the discs the z0 = 0 hypothesis alone is a large error* (disc 1: 16-84 % of pT_est / pT_true 0.49-2.18
    with the true angle), negligible next to the angle noise (0.26 against 9.2 /GeV).
  - *On discs 3 and 4 the pT-ranked cap loses as many clusters as the random one* (disc 4: 1.30 % against
    1.27 %), as expected for a ranking with no information there.
- **How the cap's cost and its recovery are quoted: always both readings together** (AAAA, prompt collection,
  quick numbers before the rerun):
  - *clusters:* crossing clusters of charged particles with pT ≥ 2 GeV lost to the cap: barrel layer 1 2.47 % at
    random → 1.82 % pT-ranked (about a quarter recovered), barrel layer 2 0.35 % → 0.18 % (about half), discs under
    10 % recovered. The gain comes from rejecting curling, sub-GeV clusters, whose large bend survives the noise.
  - *d0 width:* b/c daughters with pT ≥ 5 GeV, network float, 68 % width over "unquantized, no cluster limit": 1.128 at random →
    1.116 pT-ranked, against 1.058 with all clusters sent: 0.012 of 0.070, about a sixth, with overlapping 68 %
    bands.
- **Meaning of `crossing_cluster_sent_under_cap` in the truth files, per scan** (the same name, two meanings; never
  read one scan's truth files with the other's units):

  | scan | directory | `crossing_cluster_sent_under_cap` | other cap fields |
  |---|---|---|---|
  | prompt, version 1 | `~/smartpixels/scratch_local/spixbits/units` | sent under the cap of three **at random** | none |
  | prompt, version 2 | `/Volumes/WDMac/smartpixels_scratch/spixbits/prompt_v2/units` | sent under the cap of three **of highest pT from the bending angle** | `crossing_cluster_sent_under_random_cap`, `crossing_cluster_pt_from_bending_GeV` |

  The extended scans' truth files carry no such field. The truth file does not record the rule itself; the
  directory (and its `SCHEMA.md` and frozen `arms.json`, whose default cap is "pt" in version 2) does.

### 4d. What changes in the refit, and what does not

- **Position error.** v3's position-error table is indexed by cluster size, which the chip does not send, and it
  ignores the cluster's own error columns. So in every quantization scenario except "unquantized, no cluster limit":
  - the table is used with the size averaged out (per predicted-angle interval);
  - step²/12 is added after the lookup, in `arms.measurements`, which feeds ranking, two-layer choice and update.
- **Search window.** v3's 4 σ window uses the prediction's covariance only. **Primary quantization scenarios add step²/12 (only that)
  to the window**, so float quantization scenarios keep v3's window exactly. A control runs v3's window unchanged.
- **Not sent = switched off in the engine's angle use**, not a zeroed flag (otherwise a 2- or 3-quantity χ² meets
  the 4-quantity skip price). Applies to α in 6/6/0/4, the "not sent" scan points, F/F/0/0 and 8/8/0/0.
- **Not recalibrated per quantization scenario:** skip prices, seed model, material scale. The seed model and material describe the
  outer-tracker state and the material, not the cluster precision. For the skip price, each quantization scenario reports the share of
  correct clusters priced out, and one control at the 16-bit point re-derives it (a bound on the cost, not a tuning).
- **Bending-angle-only quantization scenarios:** the engine's "alpha"-only configuration (β in the SmartPixels frame); it runs by
  configuration and its skip price exists. Caveat carried into the write-up: whether any seedless or seeded refit
  with one angle is implementable in a real system is doubtful (physicist, 2026-11-11); these quantization scenarios are for
  comparison only.

## 5. Quantization scenarios

Fixed points (each over the sub-area and, where positions are quantized, the whole sensor):

| name | x / y / α / β | positions | angles |
|---|---|---|---|
| unquantized, no cluster limit | F / F / F / F | today's | today's emulated, v3 tables |
| unquantized, no cluster limit, size-blind | F / F / F / F | today's, size-blind error | today's |
| unquantized, no cluster limit, new angle table | F / F / F / F | today's | today's, new table recipe |
| network, float | F / F / F / F | today's (stand-in) | network draw |
| 16-bit cluster | 4 / 4 / 4 / 4 | quantized | network draw, quantized |
| bending-angle only | 6 / 6 / 0 / 4 | quantized | β only |
| bending-angle only, float | F / F / 0 / F | today's | β only |

The two "unquantized, no cluster limit" variants separate what the size-blind error and the new table recipe do from what the
network's angles do.

One-at-a-time scans, each from two anchors: down from "network, float" (others float: what this output alone costs)
and up from the 16-bit cluster (others at 4: what one more bit here buys).

| scanned | values |
|---|---|
| y | step 600 → 2.3 µm (sub-area bits 2–10) |
| x | step 600 → 9.4 µm (sub-area bits 2–8) |
| α | 2, 3, 4, 5, 6, 7 bits, and not sent |
| β | 2, 3, 4, 5, 6, 7 bits, and not sent |

Bending-angle-only family, from 6/6/0/4: β 2–7 bits; x = y from 4 to 8 bits.

Allocations with 16 bits in total (sub-area), a fixed list: 4/4/4/4, 5/5/3/3, 6/6/2/2, 5/6/2/3, 4/6/3/3, 4/7/2/3,
5/7/2/2, 6/7/0/3, 6/6/0/4, 7/7/0/2, 8/8/0/0 (position only).

Controls:
- **one global angle range:** for every 16-bit allocation with angles and for the bending-only β scan;
- v3's unchanged window, at the 16-bit and bending-only points;
- flagged angles unusable, at the 16-bit and bending-only points;
- all clusters sent (no cap of three per sub-area), at the fixed points;
- skip price re-derived, at the 16-bit point;
- Gaussian noise in place of quantization, at y and x steps 150 and 37.5 µm;
- no angles at all, float positions (F/F/0/0);
- the two covariance-forecast refits of 4a.

About 115 quantization scenarios × 3 detector scenarios, each also refit on forced clusters (section 6). The forced
refit takes today's clusters by identity, **including clusters the cap of three per sub-area did not send**: the cap
acts only in the free refit, so its whole effect sits in the "hit choice" part of the decomposition, never in the
"precision" part (stated 2026-11-17 after the pre-merge review).

## 6. What is measured

**Population, the same for every quantization scenario of a detector scenario.** Outer-tracker tracks of the refitted collection with a
matched tracking particle, particle pT ≥ 2 GeV and |η| < 2.4, paired across quantization scenarios by (run, lumi, event, track). If a
quantization scenario's refit does not run on a track, the track keeps its outer-tracker values and stays in. (Dropping it would
remove the worst tracks of the coarse quantization scenarios.) The refit fraction is reported beside every number.

**Cells.** |η| 0–1.1, 1.1–1.8, 1.8–2.4 × pT 2–3, 3–5, 5–10, > 10 GeV, and by origin (prompt; b/c daughters;
displaced). Counts are frozen before any quantization scenario is read. A curve needs 200 tracks, a "bits needed" reading 1,000;
short cells are pooled in a fixed order (> 10 GeV into 5–10; then 3–5 into 2–3; then the two forward |η| cells).
b/c daughters and displaced tracks are read |η|-inclusive in pT 2–5 and ≥ 5 GeV (about 2,200 and 2,500 tracks in
all per scenario).

**Headline, per quantization scenario:**
- d0 and z0 residual (delivered − truth): 68 % half-width about zero; the 95 % half-width is plotted, not read;
- the same as a ratio to "unquantized, no cluster limit" and to "network, float", on the same tracks.

**Why it moved:**
- **precision effect:** each quantization scenario also refits the clusters "unquantized, no cluster limit" accepted, with the quantization scenario's measurements
  and errors; **hit-choice effect** = free-running minus that;
- correct-cluster attachment at the innermost surface, wrong-cluster share, accepted hits per track. "Correct" =
  the particle's crossing cluster (one per particle and module), not any cluster it owns; how often its other
  clusters are accepted is reported;
- by cluster class: class-C share of candidates and accepted hits, and the wrong-hit change split by class (a gain
  carried by class C is a stand-in effect);
- share of correct clusters dropped by the cap of three per sub-area, per layer.

**Honesty of the errors:** RMS of the correct-hit pulls and of the d0 and z0 pulls (within ±5). The 68 % width is
reported beside its expected value: a uniform error has a 68 % width 1.18 × its RMS, so quantization scenarios with quantized outputs show wider
68 % widths and shorter tails than Gaussian ones at the same RMS.

**Scale:** the outer-tracker-only d0 and z0 resolution on the same particles. (Corrected 2026-11-17 on the physicist's word:
this line said "prompt outer-tracker tracks have no d0". That was wrong: the prompt tracks fed into the refit are
five-parameter fits with a measured d0 and its covariance, and the refit starts from it. The outer-tracker-only d0
entries are now in the fixed-point tables.)

**Secondary:** separation of b/c-daughter tracks from prompt tracks by |d0| and by |d0|/σ(d0) (area under the
curve), and the prompt share with |d0 − truth| > 100 µm.

**Uncertainties:** paired bootstrap by event (1,000 replicas, the same event weights for every quantization scenario), 68 % bands. No
multiplicity correction on descriptive curves.

**"Bits needed to stay within +10 %"**, per output:
- reference: the float quantization scenario of the down-scan; quantity: d0 for y and β, z0 for x and α; 68 % half-width only;
- in each replica the ratio curve is replaced by its running maximum from the finest value (a coarser value never
  passes where a finer one fails), and the smallest passing bit count is taken;
- quoted: the 90 % quantile over replicas, with the median;
- **the design number** = the same, taken as the largest over six prompt cells (3 |η| × pT 2–5 and ≥ 5 GeV)
  inside each replica, so it holds for all six at once;
- nothing passes → "more than N bits", never extrapolated; a real non-monotonic step (> 2 sd) is reported, not
  smoothed;
- given at today's position base (measured) and at the network's base (model, 4a).

## 7. Track-MVA heads

1. **Extended track collection in the replay.** The heads exist for the extended collection only; the replay is
   wired to the prompt one (table names, 5-parameter seed, a seed model fitted on prompt particles). Accepted if it
   reproduces canon_v5's stored extended-track result under the first check of section 8. If it does not close
   within the budget (section 9), the heads part runs on the prompt collection with heads trained there, labelled as
   not the deployed configuration.
2. **Converter from replay output to the heads' 38 inputs,** including the three the replay does not write
   (`spixChi2ITAtRefit`, `spixShiftChi2`, `spixLogDetRatio`, computed from the final state and covariances; the last
   is the most direct carrier of position precision). Validated on "unquantized, no cluster limit" against canon_v5's stored
   columns. In quantization scenarios without β the angle-pull inputs are set to "missing", not 999.
3. **Two readings per quantization scenario:**
   - **deployed heads, scored as they are:** what today's heads do when the clusters are coarser;
   - **heads retrained on the quantization scenario** (same recipe, 3 trials with different seeds, best kept, spread quoted): what
     retrained heads recover.
4. Quantization scenarios: the seven fixed points, whole-sensor 4/4/4/4, and two of the 16-bit allocations.
5. Reported per quantization scenario, prompt and displaced windows, same population rule as section 6, paired bootstrap on the test
   events:
   - clean head: area under the curve, with the clean fraction beside it;
   - d0 and z0 width heads: likelihood gain over a constant width, and the actual 68 % residual among the 50 % and
     20 % of tracks predicted best; coverage only as a sanity flag;
   - share of tracks that change window (the window is chosen by the refit's own d0).

## 7b. Parametrization: applying a bit allocation to an existing production

Added 2026-11-11 (physicist); revised after a statistics review of this section
(`reviews/stats-review-02-parametrization.md`, approve with changes; exact rules and minimum counts are there).

**Aim.** A small correctionlib file per scenario (AAAA, AAAI, IAAA separately) that turns the tracks of a
production as produced today into the tracks a given bit allocation would have delivered, so that jet-tagging
studies of bit allocations need only the existing AAAA / AAAI / IAAA productions.

**Source.** The scan stores every quantization scenario's result for the same tracks as "unquantized, no cluster limit" (today's production), so
the change of every quantity is known track by track, and the forced refits (section 6) separate it into a
precision part (same clusters) and a hit-choice part (clusters changed).

**Track collection.** The taggers read the extended (displaced-capable) collection, so every table is fitted on
the extended collection, on all its tracks including those without a matched particle. This makes the
extended-collection replay of section 7 a requirement of this deliverable, not only of the heads, and the shipped
allocations are run on it. Tables are conditioned only on what today's production itself stores: reconstructed
pT, |η|, prompt or displaced window, candidates in the window, and the clean score's tercile. The slim tier's
tracks are first checked against canon_v5's.

**Quantities mapped:**
1. the fitted track parameters (d0, z0, tan λ, 1/R, φ0) and their covariance (kept positive-definite);
2. the other per-track inputs the taggers read: accepted hits, layer hit mask, χ² sums, summary pulls, and the
   hardware words recomputed from the changed values;
3. the track-MVA heads' outputs, from the deployed heads' measured response on each quantization scenario (not a scaling assumed
   from the parameter smear).

**Model.** No fitted mixture: the scan already says which tracks changed clusters.
- **Tracks keeping their clusters (precision part):** the change is drawn from the measured distribution of
  changes in units of today's error (an inverse-cumulative table per cell), scaled so the quantization scenario's 68 % width is
  reproduced. This carries the bounded, uniform-like shape of quantization errors and the correlation with today's
  residual.
- **Tracks changing clusters (hit-choice part):** with the measured probability per cell, the track takes the
  changes of a donor track drawn from the same cell (all its quantities together, including the hit mask). This
  also covers tracks the quantization scenario fixes.
- **One random number set per track**, hashed from (run, lumi, event, track) and not from the allocation, drives
  all of that track's quantities together (parameters, predicted widths, χ², clean score) and is shared by all
  allocations, so allocations stay comparable track by track.

**Dependence on the bits.**
- **Precision part:** information (inverse variance) adds across the four outputs, not variance. Tested on the
  forced refits' covariances, which have no sampling noise. Position steps between scanned ones follow from
  step²/12.
- **Hit-choice part: not additive.** Only allocations that were run directly are shipped: the fixed points, the
  eleven 16-bit allocations, the bending-angle-only family and the one-at-a-time scan points.
- **Shipped set as run on the extended collection (2026-11-11): 30 quantization scenarios.** The coordinator's choice, pending the
  physicist, who has been told and may ask for more:
  - unquantized, no cluster limit (the reference) and network, float;
  - the eleven 16-bit allocations with per-link angle ranges: 4/4/4/4, 5/5/3/3, 6/6/2/2, 5/6/2/3, 4/6/3/3, 4/7/2/3,
    5/7/2/2, 6/7/0/3, 6/6/0/4 (the bending-angle-only cluster), 7/7/0/2, 8/8/0/0;
  - 4/4/4/4 over the whole sensor;
  - the one-at-a-time position scans at the network-float angles: y at 2-10 sub-area bits (9 quantization scenarios), x at 2-8 bits
    (7 quantization scenarios).
  Not run on the extended collection, so not shipped: bending-angle only with float positions, 6/6/0/4 over the
  whole sensor, the rest of the bending-angle-only family (β 2-7 bits, x = y 4-8 bits), the α and β scans, every
  up-scan, and the global-range twins. Each would be further units of the same extended scan (additive; about 50
  quantization scenarios would take roughly 1.5 × the 30-scenario run).

**Closure, before any use.** Tables are cross-fitted by event, so all 500 scan events are tested.
- Per cell and allocation, emulated against the actual quantization scenario: 68 % widths of the d0 and z0 residuals, predicted
  widths, clean-score distributions for clean and not-clean tracks, and the share of prompt tracks that end up
  looking displaced.
- Material if a quantity is off by more than the largest of: 25 % of the quantization scenario's own change from today, 2 %, 3 sd.
  (A flat 10 % would equal the effect being studied.) The prompt-looking-displaced tail is material too.
- A classifier trained to tell emulated from actual track-input vectors: its separation is compared with that of
  the quantization scenario against today.
- One end-to-end figure per scenario: separation of b/c-daughter tracks from prompt tracks by |d0|/σ(d0) at fixed
  working points, emulated against actual.

**How it is applied.** In the tagger's Python input building (reading the slim tier), through correctionlib, with
the allocation as an argument. The CMSSW track producer's existing correctionlib smearing hook
(`correctionlibTPToySmear`) could take the same file later; not part of this plan.

**What it cannot carry** (stated with every result that uses it):
- Everything built from the tracks before the tagger reads them stays as produced: particle-flow candidates, PUPPI
  weights, jets, the vertex association. A changed z0 does not move a track in or out of the vertex here.
- Tracks are drawn one by one: changes shared by the tracks of one jet (shared wrong clusters) are lost, so
  jet-level spreads come out too small by an unmeasured factor.
- Tables come from TTbar; use on H→ττ is a transfer to be checked.
- A retrained tagger could learn table-cell edges; cells are kept coarse and the classifier test watches for it.
- Only allocations in the scan exist; all of it inherits the placeholder angles. Position-bit effects are the
  robust part.
- The refit's seed model was fitted on prompt tracks; its known limitation for particles born beyond IL1 is common
  to today's production and to every allocation, and is carried unchanged.
- Correlations between the fitted parameters stay today's: per allocation only the covariance diagonal is stored
  and mapped. (No tagger or head input reads a refit correlation.)

**Effort:** about 3 working days after the extended-collection scan and the heads outputs exist, plus the lane
time to run the shipped allocations on the extended collection (about as long as the prompt scan).

## 8. Checks before any result is read

Material failures stop the study and go to the physicist; minor ones ship documented.

| check | material if | minor if |
|---|---|---|
| "unquantized, no cluster limit" against canon_v5's stored CMSSW v3 result (`closure_v3.py`'s rule for nano inputs: first disagreement per track; tie tolerance frozen on file 4) | a first disagreement that is not a near-tie; near-ties > 0.1 % of crossings; state or covariance beyond 1e-3 σ + float rounding on agreeing tracks | — |
| new step with everything float and angles untouched | output not identical to the replay without it | — |
| nothing the chip does not send is read: cluster size, published errors and class blanked after the step | output not identical | — |
| quantizer on synthetic uniform input: RMS of (quantized − input) = 0.289 × step | off by more than 2 % | — (RMS on real input reported) |
| emulated network angles against `../spix-output-bits/` per location | 68 % width off by more than 10 % | off by 5–10 % |
| d0 sign: refit against true d0 on b/c daughters with \|d0\| > 200 µm | correlation below 0.9 | — |
| Gaussian-noise against quantized scenarios at equal single-hit variance, RMS of d0 and z0 on forced refits | — | differs by more than max(3 %, 3 sd); 68 % and 95 % differences reported as the expected shape effect |
| pull RMS per quantization scenario | — | outside 1 ± 0.15 (quantization scenario flagged) |

Planted defects, each with its expected size written down before it is run:
- x and y bits swapped (d0 must respond to the x scan);
- errors not following the quantization, barrel and discs separately (pull RMS must leave 1);
- one residual draw reused for all clusters of an event (seen by the correlation of residuals within an event, not
  by widths);
- bending-only quantization scenario built with the code's "beta" (the r-φ hit-choice gain must vanish);
- facing bit flipped in the link key (flagged fraction per link must leave 0.5 %);
- network residual negated (per-link mean must flip).

## 9. Data, cost, outputs

- **Files:** development and the frozen tolerances on file 4; scan on files 5, 7, 8, 9, 10 (500 events, about
  60,000 prompt tracks per scenario); ranges and angle table on all ten. In-sample throughout, as for the replay
  decision scan; the angles are placeholders. No new production.
- **Heads:** all ten files, the tagger's train/test split (the test events also entered the ranges: stated, minor).
- **Cost:** about 115 quantization scenarios × 3 detector scenarios × 5 files, each with a forced refit: 13–16 h in one stream, about 5 h
  three-fold parallel; heads about 2 h. Heavy lane, one job per file, pre-registered.
- **Needs:** WDMac and the SD card mounted; the physicist's go for the lane. No Docker, no CMSSW.
- **Code:** `ngtagger-train/eval_refitq/spixbits/` on its own branch; `quant_bits.py`'s quantizer and draw moved
  into an importable module. The replay gains switches that default to today's behaviour: the added position
  variance (errors and window), the size-blind position error, the new angle-error mode, the skip price for a
  cluster's own angles, the extended collection.
- **Write-up:** `doc-archive/spix-bits-refit-study/README.md` with the curves (d0 and z0 width against step for y
  and x; against bits for α and β; fixed-point and allocation tables per scenario), numbers in JSON, registry
  entries, and the state report updated.
- **Effort:** about 7 working days: repoint, pin, first check ½; emulation step, replay switches, tests 1½; ranges
  and tables ½; runs ½; analysis and plots 1½; extended collection and heads 2½ (capped: beyond that, the prompt
  fallback).

## 10. For the physicist

**Answered (physicist, 2026-11-11):**
1. **Whole sensor = 4 × 4 sub-areas, 9.6 mm × 9.6 mm** (192 × 768 pixels; confirmed by the layout drawing). The
   on-chip region of interest is 16 × 16 pixels, 800 µm × 200 µm, inside a 2.4 mm sub-area.
2. **Three clusters are sent per sub-area per bunch crossing.** *Which three: revised 2026-11-11, see 4c (the
   three of highest pT from the bending angle; "at random" below is the first scan's rule, now a control).*
   Every SmartPixels quantization scenario applies this cap; "all
   clusters sent" is a control at the fixed points. Which three is not specified: the default keeps three at random
   (by the cluster's hash). Quick look below: the cap matters only on layer 1.
3. **Underflow/overflow angle code: usable, with a one-sided cost** (4b). First proposed as "unusable"; changed
   after the quick look below showed that correct clusters on a flag code are not already rejected by the refit.
   "Unusable" stays as a control at the fixed points.
4. **Go for implementation and the run** (2026-11-11), with checkpoints so that an outage of WDMac or the network
   loses at most about 1 h of processing.

**Quick look** (`quicklook/flagged_and_tiles.py`; canon_v5 AAAA files 5 and 7, 200 events; network-draw angles,
per-link 99.5 % ranges; every link is below the 8,000-cluster rule here, so edges are rough):

| layer | on a flag code: all clusters | from charged pT ≥ 2 GeV | track's own accepted clusters | wrong accepted clusters |
|---|---|---|---|---|
| IL1 | 5.4 % | 1.1 % | 1.0 % | 3.8 % |
| IL2 | 6.7 % | 1.1 % | 1.1 % | 4.8 % |
| IL3 | 17.3 % | 1.1 % | 1.2 % | 9.1 % |
| IL4 | 25.7 % | 1.2 % | 1.2 % | 19.0 % |
| ID1–ID4 | 5.5–6.3 % | 1.0 % | 1.0–1.2 % | 3.8–7.8 % |

- Flagged clusters are 59–77 % clusters without angle truth (the CNN stand-in's angles) and 21–39 % from particles
  below 1 GeV; under 0.5 % come from particles above 2 GeV. On IL3/IL4 nearly all of it is the bending angle β.
- For 8–29 % of flagged clusters the true angle itself is beyond the range (glancing or strongly curved); the rest
  are pushed over by the residual or are stand-in angles.
- **Correct clusters on a flag code are not already rejected by the refit:** clusters of pT ≥ 2 GeV particles are
  accepted as the track's own equally often flagged or not (layer 1: 79 % against 85 %; elsewhere equal within
  errors). The refit tests the angle against the track's prediction, not against an absolute range.
- So dropping flagged angles would cost the angle on about 1 % of correct clusters per layer; they are kept, with
  the one-sided cost.

| layer | clusters in sub-areas holding more than 3 | lost if 3 kept at random | track's own accepted clusters in such sub-areas |
|---|---|---|---|
| IL1 | 6.7 % | 2.1 % | 7.8 % |
| IL2 | 1.1 % | 0.3 % | 0.9 % |
| IL3, IL4 | 0.6 % | 0.2 % | 0.1 % |
| ID1–ID4 | 3.8–4.1 % | 1.2 % | 0.1–1.5 % |

**Choices made here, to confirm or change:**
5. Positions built on today's rec-hit positions; the float network point given as a measured upper bound, a model
   band, and a direct point above 50 GeV.
6. Search window widened by the quantization variance in the primary quantization scenarios; v3's window as a control.
7. Position error without cluster size in every SmartPixels quantization scenario.
8. Heads: deployed heads scored, and heads retrained per quantization scenario.
9. Replay only; no CMSSW measurement stage and no jet-tagger numbers in this study.

## 11. Known limitations (carried into the write-up)

- The angles are placeholders: the barrel-trained PixelAV network stands in on the discs as well; class C keeps the
  CNN stand-in, judged with the network's narrower errors.
- A particle's secondary clusters (delta rays, fragments) carry the parent's true angle plus a residual, so no angle
  can reject them here; a real network would not report the parent's direction for them.
- The simulated sensors are 25 × 100 µm, 150 µm thick; the SmartPixels sensor is 12.5 × 50 µm, 100 µm thick.
  Occupancy and merging are those of the simulated sensor.
- At most three clusters per sub-area are sent, the three of highest pT from the bending angle under d0 = 0 (4c;
  the first scan chose at random); displaced particles are disfavoured by that hypothesis; the network's median
  bending-angle bias (−0.025 in cot) is not removed before the estimate, which is noise on the inner layers either
  way (4c); clusters straddling a sub-area edge are not modelled.
- Position and angle residuals of one cluster are uncorrelated here (they are correlated in the network).
- Skip prices, seed model and material scale are today's in every quantization scenario (one bound on the skip price).
- v3's window already loses 2–4.5 % of correct clusters in every quantization scenario.
- Results are in-sample with respect to the v3 calibrations, the ranges and the angle table.

## 12. Changes from draft 0 (review round 1)

Physics and statistics both: approve with changes. All HIGH findings are folded in.

- First check redefined for nano inputs (the 1e-6 σ rule could not pass on a correct replay).
- Position error: added after the table lookup and without cluster size (as written before, the added error would
  have had no effect, and the lookup read something the chip does not send); blanking check added.
- One fixed track population; tracks whose refit does not run keep their outer-tracker values.
- "Bits needed" rule spelled out (68 % width only, running maximum, six-cell design number, no extrapolation).
- Near-full-resolution reading: measured bound + model band + direct point above 50 GeV, with the conditions under
  which only an interval is given.
- Honesty and Gaussian-noise checks moved to RMS (a uniform error's 68 % width is 1.18 × its RMS).
- Per-cluster grid phase (today's rec hits sit on a comb that aliases with the grid).
- Ranges and angle table fitted on all ten files with count and pooling rules; table looked up at the predicted
  angle; one error mode for barrel and discs.
- Precision against hit choice by forced refits; "correct" = the crossing cluster; reporting by class.
- Underflow/overflow run both ways; "not sent" through the engine's angle use.
- Added quantization scenarios: global-range twin of every 16-bit allocation with angles, y-heavy allocations, size-blind and
  new-table variants of "unquantized, no cluster limit", skip-price bound. Dropped: position steps far below today's resolution.
- Heads: the three missing inputs computed; deployed heads scored and heads retrained with 3 trials; new headline
  quantities; extended-collection budget raised with a prompt fallback.
- Minimum counts and pooling order for thin cells.

Not adopted: anchoring the position grid per physical chip (superseded by the per-cluster phase).
