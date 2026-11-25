# Track MVA inputs on an FPGA: resources, latency, validity

2026-11-21, 19:35 CST. Desk study: no input tables built, nothing trained, nothing changed in CMSSW. It covers the
standard track MVAs' 38 inputs, the systematic per-surface alternative, the track cloud MVAs' per-cluster inputs and
their slot filling, the 17 additions listed earlier (for comparison only), the angle variants and the angle flags.
Angles are placeholders and the cluster network is a stand-in: costs and flags are about the machinery, not the
detector.

**Rulings of the physicist, 2026-11-21 about 20:30 CST (recorded 20:38 CST; they override this document where they
differ):**
- **Latency budget:** not a number yet.
  - The seedlessRefit is partly a plausible, not necessarily feasible, estimate of what can be done.
  - It must wait for the track-finding processors and deliver at least to Correlator Layer 2, as companions or
    swap-ins for the L1 PF candidate information.
  - Ideally it provides tracks to the GTT and the Correlator for PF candidate formation, which means fitting into less
    than 1 µs of float in the 12.5 µs L1 path.
  - The refit estimate below (600-900 clocks) is "dangerously high". The focus is a reasonable data flow: no
    unrealistic inputs, reasonable efficiency.
- **Devices:** no conclusion may be drawn from today's published device lists that newer generations are smaller. This
  document draws none: it names devices only when quoting the track finder's latency table.
- **#29 and #30 are dropped; #31 is replaced** by the running sum of ln(Sv/σ²).
- **Attached-cluster inputs:** per-surface slots plus the free running sums, agreed in principle; the confirmed list
  is to follow.
- **The refit's per-hit angle flag** is dropped from every MVA input.
- **Angle variants** are made in the MVA inputs only, with no switching in the refit.
- **To examine once the inputs are confirmed:** one BDT parametrized across detector scenarios and angle availability.
- **Track cloud slots and pairwise terms:** undecided, after the window-occupancy plots (`window_occupancy/README.md`).

**Labels on every number:**
- **[L]** looked up, with its source;
- **[C]** read from our code (file:line);
- **[M]** measured today on AAAA, TTbar file 5, prompt collection (canon_v5);
- **[E]** my estimate, from the stated assumptions.

**Latency** is in clocks at **240 MHz (4.17 ns)** unless stated. It is counted on top of the moment the refit's
final state is available (T_refit). An input is either:
- **on the critical path**: ready only after T_refit, so the BDT waits for it; or
- **in parallel**: ready at or before T_refit.

## Answer first

1. **Most of what a Kalman refit needs per attached cluster is free.** The residual in x, y, α and β, the projection
   variance, the χ² increment and running sums over surfaces are intermediates of the update ([C]
   `SmartPixelsRefitV3.cc:853-922`). They are ready when the crossing is processed and add no latency.
   - **Pulls need a square root, but a BDT does not.** sign(r)·r²/S (free) orders tracks exactly as the pull does.
     So the systematic per-surface inputs of section B cost nothing extra in resources or latency.
2. **What is slow:**
   - anything computed from the final refitted track: χ² against the final track, the shift χ², the log ratio of
     covariance determinants;
   - anything that needs a second pass over all tracks: "attached to another track";
   - anything that needs a wider cluster search, when it is time-multiplexed: its latency then grows with the number
     of clusters, which depends on the event.

   These are deal-breakers under the latency constraint, or need a cheaper accumulative substitute (given below for
   two of them).
3. **Decisions across clusters are cheap when the refit has already made them, and cost a sorting network when it
   has not.**
   - The refit already finds the best and runner-up candidate per surface ([C] `selChi2Margin`, `kchoice`, two-layer
     choice).
   - So "best unattached" and "margin" are free within the refit's window.
   - "Nearest K" for K ≥ 3, or any order other than the refit's ranking, needs a partial sort: about 6 clocks for 8
     candidates [E]. It can run in parallel with the update.
4. **Pairwise differences between clusters are cheap in latency, 1-2 clocks after the last crossing, but expensive in
   resources and inputs.** At K = 2 unattached slots per surface in AAAA: 276 cluster pairs, i.e. 1,104 differences
   and 1,104 extra inputs per track [E]. Fixed slots need a fill rule; every rule is either a decision or an
   arbitrary order (section C).
5. **Validity:**
   - "Number of attached clusters with an angle" (input 32) is a truth marker historically (99.5 % against 0.0 %,
     [C] `SmartPixelsRecHitProducer.cc:44-46`). It is still a weak one today: accepted hits without an α are 0.00 %
     for the track's own particle and 0.34 % for noise clusters [M].
   - Inputs 33, 36 and 37 are gated by the same flag.
   - Under the physicist's constraint, inputs 28 and 29 use the clusters' CPE errors.
   - Everything else is valid.
6. **The BDT itself is not the latency problem.**
   - Reference: about 12 clocks (50 ns) for one head set (6 heads × 100 trees, depth 3) [E from L]. Latency grows by
     one clock per depth level and logarithmically with the number of trees, and does not depend on the number of
     inputs [L: conifer, arXiv:2002.02534 §3.3].
   - The refit is the latency driver: sequential over 4-6 crossings, my rough estimate is 600-900 clocks (2.5-3.8 µs)
     [E].
   - For scale, the outer-tracker track finder has **4 µs for track finding and fitting, including a 30 % margin**,
     inside a 12.5 µs L1 budget. Its Kalman state updater takes 40-46 clocks (91-144 ns) per stub [L:
     arXiv:1910.12668, §2 and Table 1].
   - **The SmartPixels latency budget is unknown. Question for the physicist: what is it, and does the refit sit
     inside the track finder's 4 µs or after it?**

**Summary by class.** Counts are of standard inputs (#), section B, the track cloud inputs (C), the 17 additions (#39-55)
and the flags; section E notes the angle variants.

| resource class | latency verdict | inputs |
|---|---|---|
| free in the refit | no added latency | #1, 2, 6-9 (track word); #10-13 (the refit's seed covariance; not in today's track word); #14, 15, 19-23, 25-27; all of B; per-cluster residuals of candidates inside the refit's window (C); #44; the scenario flag; a valid flag (AND gate) |
| a few adders or comparators | no added latency or 1-2 clocks | #3, 4, 5 (parallel); #16-18, 24 (+1); #39, 40, 43 (+1); pairwise differences (C, +1-2); histogram counts (C, +2-4) |
| needs a multiply or lookup | a few clocks | #33, 34, 35 (+4, a count ≤ 8 as divisor); #41, 42 (in parallel); a sentinel substitution (mux, 0-1) |
| needs division, square root or log | **many clocks** | #29 (+40-50: second projection pass, critical); #30 (+60-80: 5×5 inverse, critical); #31 (+45: 5×5 determinant and log, critical); #50-52 (+5-15) |
| needs a decision across clusters | a few clocks | #36, 37, 38 (running max over crossings, +1-2); #45-49, 53-55 (the refit's own best and runner-up, or a min tree, +1-6); nearest-K slot filling (C, partial sort, in parallel) |
| needs a wider cluster search | parallel: a few clocks; time-multiplexed: **data-dependent** | any count, distance or slot beyond the refit's 4σ window (C, D) |
| needs a second pass over all tracks | **data-dependent: many clocks** | "attached to another track" (C, D) |

**Cheap in resources but slow (listed first, as asked):**
- **#36-38, second max included.** These are cheap only because the crossings arrive one after another. Computed
  over all surfaces at the end instead, top-2 of 8 costs about 4 clocks [E]. Kept as running values: +1-2 clocks.
- **Cross-surface pairwise terms.** Few adders, but they must wait for the last surface. That costs nothing extra
  only if the refit's last crossing is also its last step; otherwise +the remaining crossings.
- **#33-35 per-cluster averages.** One multiply by a small-integer reciprocal: +4 clocks on the critical path.
- **"Innermost crossed surface" inputs (#40, 45-48, 54).** If the refit visits surfaces outside-in, the innermost
  surface comes last and these are ready at T_refit. If it visits inside-out, they are early, but #54 compares every
  other surface with it and so waits for all.
- **"Attached to another track".** One flag per cluster, but it needs every track of the processing unit refitted
  first: data-dependent and on the critical path.

## 1. Hardware model, and what a refit already computes

### 1.1 Assumptions [E]

| item | assumption |
|---|---|
| clock | 240 MHz (4.17 ns); our hardware target is not fixed (the track finder's demonstrators ran at 250-440 MHz [L: arXiv:1910.12668 §4]) |
| number format | 18-bit fixed point; one DSP48 per multiply, 3 clocks pipelined; an 18-bit add or compare: about 18 LUTs, 1 clock |
| reciprocal, square root | lookup in a BRAM18 plus one Newton step: about 8 clocks, 1 BRAM18 and 2 DSPs |
| log | leading-zero count plus a lookup: about 4 clocks, 1 BRAM18 |
| min or max of N | a comparator tree: ⌈log2 N⌉ clocks, N − 1 comparators |
| top-2 of N | about ⌈log2 N⌉ + 1 clocks, about 2N comparators |
| sort of N | a bitonic network: log2N·(log2N + 1)/2 stages (6 for N = 8, 10 for N = 16), N·log2N·(log2N + 1)/4 compare-swaps |
| 5×5 inverse or determinant | Cholesky or Gauss, 5 sequential pivots each with a reciprocal: about 40-80 clocks, 50-100 DSPs |
| projection of a helix onto a surface and module | intersection (an arcsine or square-root approximation) plus the module frame: about 20-40 clocks, 20-30 DSPs |
| tracks | about 187 outer-tracker tracks per event (TTbar, 200 pileup) [L: `doc-archive/fisher-condensate/README.md` §1]. Costs below are per track instance; how many instances run in parallel depends on the time-multiplexing, which is not set |

### 1.2 What a firmware Kalman state updater computes

- **Looked up:** "Each state-stub combination is passed through the state updater, which produces new state and
  covariance matrices from the weighted average of the seed, previous stub inputs, and new stub inputs. Finally, the
  most appropriate state for each input track candidate is selected, primarily based on the χ² of the fit."
  [L: arXiv:1910.12668 §4.1]
  - A worker processes one stub per clock.
  - State-updater latency: 46 clocks (144 ns) on a KU115 at 320 MHz; 55 clocks (125 ns) on a KU115 at 440 MHz;
    40 clocks (91 ns) on a VU9P at 440 MHz [L: Table 1].
  - Resources: 52 DSPs (4-parameter) and 67 DSPs (5-parameter) per state updater; 1.5-2.0 BRAM36 [L: Table 2].
- **Generic Kalman algebra (what such an updater necessarily forms)** [E]:
  - the predicted measurement h(x) and its Jacobian H;
  - the innovation (residual) r = m − h;
  - its covariance S = H C Hᵀ + V, and S⁻¹ (with a reciprocal);
  - the gain K = C Hᵀ S⁻¹;
  - the updated state x + K r and covariance (1 − K H) C;
  - the χ² increment rᵀ S⁻¹ r.

  Any input that is one of these, or a sum of them over stubs, is "free".

### 1.3 What our refit v3 computes per crossing (CMSSW `L1Trigger/Phase3SmartPixels`)

| step | what | where |
|---|---|---|
| seed | the OT helix and the reported OT covariance plus a seed-model increment dC(\|η\|, p) | [C] `SmartPixelsRefitV3.cc:944-950` |
| projection | the helix onto the surface, the nearest module, then every module the 4σ ellipse reaches; the Jacobian J and S = J C Jᵀ | [C] `SmartPixelsRefitV3.cc:751-800` |
| window | per cluster of those modules, the position m² in the prediction covariance; candidate if m² < 16 (`nsig` 4) | [C] `SmartPixelsRefitV3.cc:803-808`; `L1SmartPixelsTrackProducer.cc:2872` |
| ranking | per candidate, the innovation χ² over the dimensions in use (a 4 × 4 solve) | [C] `SmartPixelsRefitV3.cc:556-575, 812-835` |
| two-layer choice | best, runner-up or skip at this surface, scored with the next surface's candidates (a look-ahead) | [C] `SmartPixelsRefitV3.cc:577-594` |
| update | four sequential scalar updates (x, y, cot α, cot β), each forming: innovation r, variance Sv, χ² increment r²/Sv, pull r/√Sv, gain v/Sv, state and covariance | [C] `SmartPixelsRefitV3.cc:853-922` (Sv: 889; χ²: 895; pull: 899; gain: 904) |
| after the fit | the χ² of the accepted hits against the final helix (a second projection per accepted hit); shift χ² (a 5×5 inverse); log ratio of the OT and final covariance determinants | [C] `L1SmartPixelsTrackProducer.cc:2587-2644` |

- **Angle use** is configurable per consumer (rank, update), angle (α, β) and region (barrel, disc) through `angleUse`
  [C] `L1SmartPixelsTrackProducer.cc:2880-2885`.
- **The OT track word in hardware** has 96 bits [C] `DataFormats/L1TrackTrigger/interface/TTTrack_TrackWord.h:35-51`:
  - valid 1, 1/R 15, φ 12, tan λ 16, z0 12, d0 13;
  - χ² r-φ 4, χ² r-z 4, bend χ² 3;
  - hit pattern 7, MVA quality 3, other MVA 6.
  - **No covariance and no stub count.** The refit's seed and inputs #10-13 therefore need the OT covariance sent
    along, or parametrized. This is an availability issue, not a cost.

### 1.4 The latency scale

| item | latency | label |
|---|---|---|
| L1 trigger, total | 12.5 µs | [L] arXiv:1910.12668 §2 |
| outer-tracker track finding and fitting | 4 µs, including a 30 % margin | [L] same |
| one Kalman state update (one stub) | 40-46 clocks, 91-144 ns | [L] Table 1 |
| a BDT of 100 trees, depth 4 (conifer, VHDL) | 12 clocks at 200 MHz (60 ns); 52-62 ns at 250-450 MHz; +1 clock per depth level; logarithmic in the number of trees; independent of the number of features | [L] arXiv:2002.02534 §3.3, §3.5 |
| **our head set: 6 heads × 100 trees, depth 3, two windows in parallel, then a select by \|d0\|** | **about 12-13 clocks (≈ 50 ns)** | [E] scaled from [L] |
| our refit, one crossing: projection, window, ranking, look-ahead, 4 scalar updates | about 100-150 clocks | [E] |
| our refit, a track (4-6 crossings, sequential) | about 600-900 clocks (2.5-3.8 µs) | [E]; check against firmware |
| **SmartPixels refit and track MVA budget** | **unknown: please give** | — |

## 2. A. The standard track MVAs' 38 inputs

Definitions: [C] `ngtagger-train/src/ngtagger/train/trackmva.py`:
- `features` 405-431; `REFIT_SENTINEL_COLS` 165-169; `HIT_FEATURES` 170-171; `hit_aggregates` 259-282;
- the hits read: `HIT_COLS` 149-150 (`hitAccepted, trackIdx, hasAlpha, windowMult, pullX, pullY, pullAlpha, chi2IncX,
  chi2IncY, chi2IncAlpha`);
- "accepted" means the refit's accepted hits.

Validity: **valid**; **tainted today** (with the evidence); **tainted historically**.

**The BDT note.** A BDT is invariant under any monotonic transform of a single input, so square roots of variances,
logs and 1/x for x > 0 are pointless. Ratios of two quantities and per-cluster averages are not: the trees cannot form
them.

| # | input | definition | validity | in the refit? | extra operations; resources | added latency; path | resource class | latency verdict | BDT note |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `inv_pt` | 1/pT of the OT track | valid | free (track word 1/R) | none | 0; parallel | free | none | 1/pT is a monotonic transform of 1/R: pointless |
| 2 | `tanL` | OT tan λ | valid | free (word) | none | 0; parallel | free | none | — |
| 3 | `abs_eta` | \|η\| of the OT track | valid | from tan λ | drop the sign; asinh pointless; about 10 LUTs | 0-1; parallel | few comparators | none | \|tan λ\| is as good; the fold (abs) is real information |
| 4 | `nStubs` | number of stubs | valid | not in the word; popcount of the 7-bit hit pattern | about 10 LUTs | 1; parallel | few adders | none | — |
| 5 | `nmiss_interior` | missing interior layers from the hit pattern | valid | from the word | about 20 LUTs | 1-2; parallel | few adders | none | — |
| 6-8 | `chi2XYRed`, `chi2ZRed`, `chi2BendRed` | OT reduced χ²s | valid | free (word, as 4/4/3-bit bins) | none | 0; parallel | free | none | the nano carries floats; hardware sends bins (a precision mismatch, not a cost) |
| 9 | `trkMVA1` | OT track-quality MVA | valid (an upstream algorithm's output) | free (word, 3 bits) | none | 0; parallel | free | none | — |
| 10-13 | `sig_kf_rinv`, `_phi`, `_tanl`, `_z0` | √ of the OT covariance diagonals | valid | the refit's seed uses this covariance; **not in the track word** | none if the covariance is sent; the √ is pointless | 0; parallel | free in the refit | none | use the variance, not √ |
| 14-15 | `r_inv_pt`, `r_tanL` | refitted 1/pT, tan λ | valid | free (final state) | none | 0; at T_refit | free | none | 1/pT pointless as for #1 |
| 16-17 | `dz0_refit`, `dtanl_refit` | \|refit − OT\| for z0, tan λ | valid | from the state | subtract, abs: about 36 LUTs | +1; critical | few adders | a few clocks | the abs is information (a fold) |
| 18 | `dinvpt_refit` | refit − OT, 1/pT | valid | from the state | subtract (1/R scaled; no division needed) | +1; critical | few adders | a few clocks | — |
| 19 | `spixRefitPerformed` | flag | valid | free | none | 0 | free | none | — |
| 20 | `spixAnyWindowTruncated` | OR over crossings | valid | free | 1 LUT | 0 | free | none | — |
| 21 | `spixNCrossings` | count | valid | free (counter) | about 4 LUTs | 0 | free | none | — |
| 22 | `spixNAcceptedHits` | count | valid | free | about 4 LUTs | 0 | free | none | — |
| 23 | `spixLayerHitMask` | 8 bits | valid | free | none | 0 | free | none | a bit field as one number: splits on it mix surfaces; 8 separate bits would serve a BDT better |
| 24 | `spixMaxWindowMult` | max candidates per window over crossings | valid | running max | 1 comparator per crossing | +1; critical | few comparators | a few clocks | — |
| 25-27 | `spixChi2IncXTot`, `…YTot`, `…AlphaTot` | sums of the χ² increments | valid | **free** (the increments [C] `SmartPixelsRefitV3.cc:895`, plus an adder) | 1 adder each | +1 | free | none | β counterpart `spixChi2IncBetaTot` exists in the nano and is not an input |
| 28 | `spixChi2ITAtOT` | χ² of the accepted hits against the OT-only projection | **held at −999 in training (inert)**; uses the CPE errors (against the constraint) | not free: an OT-only projection per accepted surface ([C] `L1SmartPixelsTrackProducer.cc:2600-2603`) | an extra projection per crossing, which can run alongside the refit's own; 2 multiplies by 1/σ² (a parametrized σ instead of the CPE one) | 0-2; parallel | needs a multiply (plus an extra projection) | a few clocks | — |
| 29 | `spixChi2ITAtRefit` | χ² of the accepted hits against the final helix | valid as an idea; uses the **CPE errors** today | **not free**: re-projects the final helix to every accepted surface ([C] `L1SmartPixelsTrackProducer.cc:2607-2611`) | ≤ 8 projections in parallel (about 200 DSPs), 2 multiplies each, a sum tree | **+40-50; critical** | division / square root (projection) | **many clocks** | — |
| 30 | `spixShiftChi2` | daᵀ (C_OT − C_final)⁻¹ da | valid | not free ([C] `L1SmartPixelsTrackProducer.cc:2620-2633`) | a 5×5 inverse (50-100 DSPs) and a quadratic form | **+60-80; critical** | division | **many clocks** | — |
| 31 | `spixLogDetRatio` | ln det C_OT − ln det C_final | valid | not free ([C] `L1SmartPixelsTrackProducer.cc:2635-2644`) | det C_OT before the refit (parallel); det C_final after it (about 40 clocks), 2 logs | **+45; critical** | log | **many clocks** | the log of a ratio is a monotonic transform of the ratio, but the ratio itself needs a division. **Cheaper substitute:** Σ over scalar updates of ln(Sv/σ²), accumulated during the refit (two log lookups per update, in parallel), +1 clock; not identical when material is charged |
| 32 | `h_nangle` | number of accepted hits whose per-hit α flag is set | **tainted historically** (99.5 % for linked against 0.0 % for unlinked clusters before noise clusters got angles [C] `SmartPixelsRecHitProducer.cc:44-46`); **tainted today, weakly** (no α: 0.00 % for the track's own particle, 0.34 % for noise [M]); otherwise equals #22 for 99.9 % of hits [M] | free (counter) | about 4 LUTs | 0 | free | none | **drop**; replace with the scenario flag (section E) |
| 33 | `h_chi2_angle_per_cl` | Σ χ²_α over flagged hits / `h_nangle` | tainted today through the flag gating (weak) | sum free; division by a count ≤ 8 | an 8-entry reciprocal table plus a multiply | +4; critical | multiply or lookup | a few clocks | a per-cluster average is not a monotonic transform of the sum: it is real information |
| 34 | `h_chi2_pos_per_hit` | Σ (χ²_x + χ²_y) / accepted | valid | as #33 | as #33 | +4; critical | multiply or lookup | a few clocks | as #33 |
| 35 | `h_mean_wmult` | Σ candidates / accepted | valid | as #33 | as #33 | +4; critical | multiply or lookup | a few clocks | as #33 |
| 36 | `h_max_angle_pull` | max over hits of \|pull α\| (flagged hits only) | tainted today through the gating (weak) | the max of χ²_α is equivalent: free values plus a running max | 1 comparator per crossing; no √ needed | +1 | decision across crossings (running max) | a few clocks | \|pull\| = √χ²: monotonic, so use χ² |
| 37 | `h_second_angle_pull` | the second largest | as #36 | running top-2 | 2 comparators and a mux per crossing | +1-2 | decision (second max) | a few clocks | as #36 |
| 38 | `h_max_pos_pull` | max over hits of max(\|pull x\|, \|pull y\|) | valid | running max of χ²_x, χ²_y | 2 comparators per crossing | +1 | decision (running max) | a few clocks | as #36 |

Historically tainted and already removed: `h_nmerged` (accepted hits on merged clusters, a truth-only column; removed
2026-10-22) [C] `trackmva.py:158-161`.

## 3. B. The systematic alternative: per-surface slots for the attached cluster

**Per surface slot** (IL1-IL4, ID1-ID4; a surface not crossed or without an attached cluster gives −999; see section E
for a safe sentinel), all free in the refit:

| per surface | count | in the refit | note |
|---|---|---|---|
| residuals r_x, r_y, r_α, r_β of the attached cluster against the projection | 4 | free (the update's innovations [C] `SmartPixelsRefitV3.cc:893`) | the update is sequential, so r_y, r_α, r_β follow the earlier scalar updates; the refit's ranking residuals (`meas − h0`, :822) are the alternative |
| signed χ² increments sign(r)·r²/Sv in x, y, α, β | 4 | free (:895) | equivalent to the pulls for a BDT; no √ |
| projection variances S_x, S_y, S_α, S_β (Sv − σ²) | 4 | free (:886-889) | √ pointless |
| parametrized cluster sigmas σ_x, σ_y, σ_α, σ_β | 4 | free (the refit looks them up) | σ_x, σ_y today need the cluster size (`R_u`, `R_v`); a size-free table is needed under the constraint |
| crossed; attached | 2 | free | — |
| valid α, valid β of the attached cluster (a sensor flag, section E) | 2 | free (AND gate) | only once a sensor validity flag exists |

**Inputs per detector scenario** (active surfaces × per-surface count):

| detector scenario | active surfaces | full set (20 per surface) | minimal set (4 signed χ² + crossed + attached) | positions only (full / minimal) |
|---|---|---|---|---|
| AAAA | 8 | 160 | 48 | 80 / 32 |
| AAAI, IAAA | 6 | 120 | 36 | 60 / 24 |
| AAII, IAAI, IIAA | 4 | 80 | 24 | 40 / 16 |

- **Cost:** no resources and no latency beyond holding the values; each slot is ready when its crossing is processed.
  - Storage: up to 160 × 18 bits ≈ 2.9 kbit per track in flight; about 3 k flip-flops per track instance [E].
  - The BDT's resources and latency do not change with the number of inputs [L: arXiv:2002.02534 §3.3].
- **What a BDT gains in principle** (not trained):
  - it sees which surface is bad, and how bad in each direction;
  - it can learn surface-specific thresholds (a 2σ pull on IL1 is not one on ID4);
  - it sees an explicit missing surface;
  - no information is lost to a max or a mean.
- **What it loses:**
  - The symmetry the aggregates had: "the largest pull over surfaces" is one split on the aggregate, but over 8 slots
    it needs an OR of 8 splits. Depth-3 trees approximate that additively across trees, at the cost of tree budget.
  - The per-cluster average used the count to normalise; a BDT cannot divide two slots.
  - Statistics are spread over 8 slots, most at −999 for any one track (it crosses 4-6 surfaces).
  - The learning curve found today's heads mostly flat in data and capacity-limited only for the prompt-window 1/R
    head (`doc-archive/two-layer-track-heads/results/learning_curve.md`). The per-slot form would therefore probably
    want the larger shapes measured there (3× the comparators), which cost latency only through depth: depth 4-5
    instead of 3 adds 1-2 clocks [L: +1 clock per depth level].
  - A middle way at no hardware cost: keep the per-slot inputs **and** the running sums and maxes (#25-27, 36-38),
    which cost +1 clock.

## 4. C. Track cloud inputs in the physicist's form

**Per unattached cluster** on a surface, against the track's projection on that surface: r_x, r_y, r_α, r_β, and their
normalised forms.
- **Inside the refit's window: free.** The refit forms meas − h0 for every candidate when ranking ([C]
  `SmartPixelsRefitV3.cc:812-822`).
- **Normalising:**
  - with σ_x, σ_y keyed only on the predicted angle (a size-free table), one reciprocal per crossing serves every
    candidate: +3 clocks, in parallel;
  - with σ_α, σ_β keyed on each cluster's own reported \|cot\| ([C] `spix_emu_sigma_v2.json`), one reciprocal per
    candidate: about 8 clocks, 2 DSPs each, in parallel with the update [E].
- **Outside the refit's window: a wider search.** It means more modules and more clusters per crossing.
  - Evaluated in parallel: about 4× (2 widths) to 16× (4 widths) the m² units; reductions +1-2 clocks [E].
  - Time-multiplexed: latency grows with the number of clusters, which depends on the event [E] — a deal-breaker.

**Pairwise differences** (per pair and per dimension, 1 subtractor of about 18 LUTs and 1 clock):
- attached − unattached, same surface: r_u − r_a. Since a BDT cannot form a difference of two inputs, it is new
  information;
- unattached − unattached, same surface;
- across surfaces, differences of residuals: e.g. a second particle offset consistently in x.

Across surfaces they wait for the last surface's clusters: +1-2 clocks after the last crossing, no data-dependent wait
with fixed slots.

**Counts.** n active surfaces, K unattached slots per surface plus the attached slot, m = n(K + 1) cluster slots.
Each pair gives 4 differences, i.e. 4 inputs and 4 subtractors:

| n | K | attached − unattached, same surface: nK | unattached − unattached, same surface: n·K(K−1)/2 | across surfaces: C(m,2) − n·C(K+1,2) | all pairs | inputs (× 4 dims) |
|---|---|---|---|---|---|---|
| 8 (AAAA) | 1 | 8 | 0 | 112 | 120 | 480 |
| 8 | 2 | 16 | 8 | 252 | 276 | 1,104 |
| 8 | 3 | 24 | 24 | 448 | 496 | 1,984 |
| 8 | 4 | 32 | 48 | 700 | 780 | 3,120 |
| 6 (AAAI, IAAA) | 1 | 6 | 0 | 60 | 66 | 264 |
| 6 | 2 | 12 | 6 | 135 | 153 | 612 |
| 6 | 3 | 18 | 18 | 240 | 276 | 1,104 |
| 4 (two-layer) | 1 | 4 | 0 | 24 | 28 | 112 |
| 4 | 2 | 8 | 4 | 54 | 66 | 264 |
| 4 | 3 | 12 | 12 | 96 | 120 | 480 |

Per-cluster inputs themselves: m × 4 residuals (+ m × 2 valid flags).
- AAAA, K = 2: 96 residuals and 48 flags.
- 1,104 subtractors ≈ 20 k LUTs per track instance [E]. That is of the order of the BDT itself (one window's head
  set is about 50-100 k LUTs [E from L: 96 k LUTs for 500 trees of depth 4]).

**Filling K fixed slots from a variable number of clusters** (none chosen):

| fill rule | hardware | latency | what it means for the BDT |
|---|---|---|---|
| readout (arrival) order | none: take the first K in readout order. Refit v3 does not truncate today (no window was truncated; up to 90 candidates [M]); the 8-per-layer readout-order truncation belongs to the older refit path [C] `L1SmartPixelsTrackProducer.cc:2802` | 0 | the slots are exchangeable in physics but not to the trees: each slot's pattern must be learnt separately, and which clusters are dropped beyond K is arbitrary |
| the refit's ranking order (best, runner-up, ...) | K ≤ 2: free (the refit has best and runner-up); K ≥ 3: a partial sort of the ranking values, bounded by a readout-order truncation at e.g. 8 (6 stages, 24 compare-swaps [E]); v3 has no such bound today | 0 (overlaps the update) | ordered by the refit's own metric, which uses all four dimensions; slot 1 is "closest by the refit's χ²" |
| distance order in one quantity (e.g. \|r_x\|/σ_x) | per candidate a multiply, then a partial sort as above | 0-3 (in parallel) | ordered by that quantity only |
| per-surface histogram counts (bins of a residual or χ²) | per candidate 1 comparator per bin edge, a counter per bin: about 40 LUTs per bin per surface | +2-4 (an adder tree over ≤ 8) | permutation-invariant, fixed size, no decision |
| symmetric reductions (count, sum, min, max per quantity) | adder or comparator trees over ≤ 8 | +3 | permutation-invariant; min and max are decisions |
| readout order plus random permutations in training | none | 0 | approximately symmetric, at the cost of tree budget; training-side only |

**Choosing K: measured unattached candidates per crossing, inside the refit's own window** [M]:

| surface | P(0) | P(1) | P(2) | P(3) | P(≥ 4) | mean | max | covered by K = 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|
| IL1 | 0.931 | 0.051 | 0.006 | 0.003 | 0.010 | 0.18 | 90 | 0.982 / 0.988 / 0.990 |
| IL2 | 0.947 | 0.041 | 0.005 | 0.003 | 0.005 | 0.09 | 20 | 0.988 / 0.993 / 0.996 |
| IL3 | 0.955 | 0.036 | 0.006 | 0.002 | 0.001 | 0.06 | 10 | 0.991 / 0.997 / 0.999 |
| IL4 | 0.940 | 0.051 | 0.007 | 0.001 | 0.001 | 0.07 | 6 | 0.991 / 0.998 / 0.999 |
| ID1 | 0.529 | 0.323 | 0.136 | 0.006 | 0.006 | 0.65 | 20 | 0.852 / 0.988 / 0.994 |
| ID2 | 0.549 | 0.312 | 0.121 | 0.010 | 0.007 | 0.63 | 17 | 0.861 / 0.982 / 0.992 |
| ID3 | 0.593 | 0.274 | 0.102 | 0.016 | 0.015 | 0.61 | 14 | 0.867 / 0.969 / 0.985 |
| ID4 | 0.523 | 0.258 | 0.104 | 0.055 | 0.060 | 0.97 | 24 | 0.781 / 0.885 / 0.940 |

Per track: 1.45 on average; 54 % of tracks have at least one [M]. Refit v3 keeps every candidate (no truncation), so a
fixed-size sort needs a bound on N: rare crossings hold up to 90 candidates (IL1).

**A wider vicinity** (the outer-tracker-only ±4σ windows of the background study, own cluster included) [L:
`doc-archive/fisher-condensate/README.md` §1]: mean 13.2 at IL1 (90 % ≤ 22), 3.0 at IL2 (≤ 5), 1.1-1.4 at IL3-IL4
(≤ 2), 2.1-5.0 on the discs (≤ 4-11). There, K slots would need a selection at IL1, or a summary.

## 5. D. The 17 additions listed earlier (comparison only; not the proposal)

Costs are for the refit's own window. Beyond it, every row also needs the wider search.

| # | input | resource class | latency verdict | why |
|---|---|---|---|---|
| 39 | unattached in the vicinity, summed over surfaces | few adders | none or +1 | candidates − accepted per crossing, running sum |
| 40 | the same on the innermost crossed surface | few adders | +1 (or waits for the innermost) | a select |
| 41 | number with both position pulls < 3 | multiply | a few clocks, in parallel | r²·(1/(S+σ²)) per candidate, a compare, a counter |
| 42 | number with all four pulls < 3 | multiply or lookup | a few clocks, in parallel | per-candidate reciprocal for σ_α, σ_β |
| 43 | surfaces with at least one such alternative | few comparators | +1 | OR per surface, count |
| 44 | surfaces with candidates but none attached | free | none | per-crossing flags |
| 45-48 | pulls of the best unattached cluster on the innermost surface | decision (the refit's own runner-up) + multiply | a few clocks | the refit already selects; the pulls need 1/√ or signed χ² |
| 49 | smallest margin over surfaces | decision (min over surfaces) | +1 | margins are free (`selChi2Margin`); running min |
| 50 | mean margin | multiply or lookup | +4 | sum / count ≤ 8 |
| 51-52 | mean α, β pull of position-compatible unattached clusters | division (a variable count) + decision | **+10-15** | per-candidate test, sums over candidates and surfaces, reciprocal of the count |
| 53 | signed x pull of the nearest unattached, averaged over surfaces | decision (nearest per surface) + division | +8-10 | min tree per surface, reciprocal, average |
| 54 | surfaces where the nearest unattached is on the innermost surface's side | decision + comparators | waits for all surfaces; +1-2 after | sign compare against the innermost |
| 55 | smallest four-dimension distance of any unattached | decision | +1-3 | the ranking values are free; a min over candidates and surfaces |

Five need a decision of their own; #45-48 and #49 reuse the refit's. #51-53 are the slowest.

## 6. E. Angle variants and the angle flags

### 6.1 Three meanings of an angle flag, kept apart

1. **"Has an angle" in the simulation:** a truth marker, never an input.
2. **A per-cluster VALID flag reported by the sensor side** from what it measures. Its criterion is the sensor's to
   define (e.g. consistent with a non-perpendicular track; the on-sensor network failed). It is a legitimate input,
   with the angle set to a sentinel that cannot be mistaken for a valid angle.
3. **A scenario-level flag:** this detector or quantization configuration does or does not deliver α, β at all.

**Today's flags:**

| flag | what it is today | depends on | sentinel when missing or invalid | confusable? |
|---|---|---|---|---|
| rec-hit `hasAlpha` / `hasBeta`, payload source | the PixelAV validity gate [C] `SmartPixelsRecHitProducer.cc:86-87`; meaning 1 or 2, depending on what the gate is keyed on (not checked here) | the payload's gate | cot −999 in the nano [C] (cluster table titles, appendix of PLAN.md) | yes: valid saturated cot values reach ±5730 [M] |
| rec-hit `hasAlpha` / `hasBeta`, emulator (all canon samples) | **always 1** [C] `SmartPixelsRecHitProducer.cc:82-84`; [M] 1.0000 | nothing | none needed | — |
| historical rec-hit flag (before noise clusters got angles) | **meaning 1, a truth marker**: 99.5 % against 0.0 % [C] `SmartPixelsRecHitProducer.cc:44-46` | simulation | — | — |
| the refit's per-hit flag (`hasAlpha` in the refit record, the `has` of the update) | rec-hit flag AND \|cot\| ≤ 12 [C] `L1SmartPixelsTrackProducer.cc:1007-1008, 2295-2296` | the reported value only (sensor-reported), but **correlated with truth today**: no α on 0.00 % of own-particle hits, 0.34 % of noise hits; no β 0.01 % / 0.13 % / 1.69 % (own / other particle / noise) [M] | none: the dimension is dropped from ranking and update; in the MVA inputs the pull becomes **0** [C] `trackmva.py:274` | **yes**: 0 is a perfectly good pull |
| quantization "not sent" (0 bits) | **meaning 3** [C] `spixbits/registry.py:5, 38` | the configuration | the angle is absent from the refit; in the MVA inputs the gate is off [C] `spixbits/heads.py:213` | — |
| quantization range codes (underflow / overflow: 2 of the 2ⁿ codes) | a sensor-side "beyond the coded range" (like meaning 2) [C] `spixbits/emulate.py:118-125` | the reported value | **decoded to the range edge**, a valid-looking value [C] :125; in the replay's refit `flag_mode` off / onesided / unusable [C] `replay/arms.py:136-140`; in the MVA inputs treated as absent [C] `heads.py:214-215` | **yes** if the decoded value is used as a value |
| `satAlpha` / `satBeta` (emulator clamp at ±(90 − 0.01)°) | a property of the reported value (\|cot\| ≈ 5730); `hasAlpha` stays 1 [C] nano title | the reported value | the value ±5730 itself; 0.01 % (α) and 0.07 % (β) of clusters [M] | with a −999 sentinel elsewhere, a split between −5730 and −999 separates them, but one above −999 groups them |

### 6.2 What would make a valid flag (meaning 2) a clean input

- **The sensor side** defines validity from its own measurement and sends one bit per angle per cluster, or reserves a
  code. That is 2 bits per cluster on the link [E].
- **The emulator** sets it from sensor-side quantities only, never from truth or the cluster's origin.
  - The |cot| ≤ 12 cap stays the refit's own usage cut, applied to the value. It is not the flag.
- **The refit** gates the dimensions by the bit, as it gates by `has` today: an AND per dimension, free.
- **The MVA inputs:**
  - per slot, the valid bit as its own input (free);
  - the value replaced by a sentinel outside every valid value's range. Either clip valid cot to the range the link
    can code (e.g. \|cot\| ≤ the link's range edge) and put the sentinel beyond it, or set the value to a neutral
    constant and let the bit carry the information.
  - Not 0 for a pull, and not −999 for a cot (saturated cot reach −5730).
  - Cost: a multiplexer per value, about 18 LUTs, 0-1 clock.
- **Counts of valid angles** per track become legitimate once validity is sensor-defined. It is still worth checking on
  the training sample that they carry no truth through the emulation of noise clusters' angles: today's flag does,
  weakly [M].

### 6.3 No angles / α / β / α + β at each stage

The angle names here follow the nano (α: module x, r-φ; β: module y). The replay's quantization code names them the
other way round (`spixbits/emulate.py:320, 403`); its "SmartPixels beta only" case is the nano's α only.

| stage | no angles | α | β | α + β | supported today |
|---|---|---|---|---|---|
| the refit's ranking and update | `angleUse` with no entries | α entries | β entries | all (the default) | **CMSSW:** `angleUse` per consumer, angle and region [C] `L1SmartPixelsTrackProducer.cc:2880-2885`; skip prices per measured set (xy, xya, xyb, xyab) in the refit tables. **Replay:** the quantization-scenario arms `positions_only_float`, `bending_float` (nano α only), `down_beta_notsent` (nano β only), `network_float` [C] `spixbits/angle_ops.py:34`, `registry.py:74, 131` |
| standard track MVA inputs | #1-26, 28-31, 34, 35, 38 | + #27, 33, 36, 37 (without #32) | + β counterparts: `spixChi2IncBetaTot`, β-gated χ² per cluster, max and second-max β χ² | both sets | α as today. β needs a code change: `HIT_COLS` reads no β column [C] `trackmva.py:149-150`, then a cache rebuild. With per-surface slots (B): drop or keep the α, β columns per slot |
| track cloud inputs | r_x, r_y per cluster | + r_α | + r_β | all four | depends on the inputs decided |
| scenario flag (replaces #32) | 2 bits: (α delivered, β delivered) | | | | a constant per configuration. Useful as an input only if one model is trained across configurations; otherwise the model choice implies it. Cost 0 |

### 6.4 Producing the four variants of the standard track MVAs, per detector scenario (estimates from measured job times)

| route | what changes | lane time | trainings | label |
|---|---|---|---|---|
| (a) angles switched in the MVA inputs only (the refit keeps both) | the input columns | none (each training below 1.5 GB; the 20-trial job peaked at 1.0 GB [M, earlier today]) plus about 10 min for the β code change and cache rebuild | 4 variants × 2 collections, 20 trials each: about 8 × 1 min | [E] from [M] |
| (b) refit and MVA together, through the replay (prompt collection, enlarged sample: the per-quantization-scenario recipe) | the replay's arm per variant | about 12-20 lane minutes per detector scenario for the scans (the four-arm IIAA job took 11 min of scans [M]; AAII's units take about 1.7 times IAAI's) | 4 × 20 trials: about 3 min | [E] from [M] |
| (c) refit and MVA together, through CMSSW productions (heads exportable as today's CMSSW heads) | `angleUse` per production | 4 variants × 13-23 files × about 6 min ≈ **5-9 lane hours** per detector scenario | as (a) | [E] from [M] (6-7 min per file and job) |

## 7. Choices for the physicist (concrete)

1. **Latency budget:** what is the SmartPixels budget for the refit plus the track MVAs, and does the refit run inside
   the track finder's 4 µs or after it? Without it, "many clocks" cannot be turned into accept or reject.
2. **Angle variants, stage** (section 6.4):
   - (a) angles switched in the MVA inputs only: minutes;
   - (b) in the refit and the MVA together, through the replay: about 15 lane minutes per detector scenario, prompt
     collection only;
   - (c) the same through CMSSW productions: 5-9 lane hours per detector scenario;
   - (d) (a) first, then (b) where (a) shows angles matter.
3. **Attached-cluster inputs** (section B):
   - (a) per-surface slots only;
   - (b) per-surface slots plus the free running sums and maxes (#25-27, 36-38);
   - (c) today's aggregates, cleaned (#32 dropped, β added).
4. **Slow inputs** (#29-31):
   - (a) drop them;
   - (b) keep them, as off the critical path only if the budget allows +40-80 clocks;
   - (c) replace #31 with the accumulated Σ ln(Sv/σ²) (+1 clock) and drop #29-30.
5. **Track cloud slot filling** (section C):
   - (a) the refit's ranking order with K = 2 (free; covers ≥ 97 % of crossings except ID4 at 88.5 %);
   - (b) readout order;
   - (c) per-surface histograms;
   - (d) symmetric reductions.

   Pairwise terms: (i) none; (ii) attached − unattached on the same surface only (8-16 pairs in AAAA); (iii) all
   (120-276 pairs in AAAA for K = 1-2).
6. **The valid flag:** the sensor-side criterion is the sensor's to define. Until then, should the per-hit flag be
   (a) dropped from every input, or (b) kept only as the refit's own usage cut, never as an input?

## Sources

- [L] T. James for the CMS Collaboration, "Level-1 Track Finding with an all-FPGA System at CMS for the HL-LHC",
  CTD/WIT 2019, arXiv:1910.12668. Latency budget (§2); Kalman worker and state updater (§4.1); Tables 1-2.
- [L] S. Summers et al., "Fast inference of Boosted Decision Trees in FPGAs for particle physics", JINST 15 P05026
  (2020), arXiv:2002.02534. 100 trees of depth 4: 12 clocks (60 ns) at 200 MHz, 96,148 LUTs, 0 DSPs (Table 1);
  latency +1 clock per depth level and logarithmic in the trees (§3.3); 52 ns at 250 MHz, 62.2 ns at 450 MHz (§3.5);
  the number of features does not affect the FPGA metrics (§3.3).
- [L] `doc-archive/fisher-condensate/README.md` §1 (OT tracks per event; outer-tracker-only window multiplicities).
- [C] CMSSW_20 arm area: `L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc`,
  `plugins/L1SmartPixelsTrackProducer.cc`, `plugins/SmartPixelsRecHitProducer.cc`,
  `data/smartpixels_emu/spix_emu_sigma_v2.json`, `data/refit_v3/v1/{rtables,angles,skip_price}.json`. CMSSW_17 area:
  `DataFormats/L1TrackTrigger/interface/TTTrack_TrackWord.h`.
- [C] ngtagger-train (`twolayer-heads` worktree): `src/ngtagger/train/trackmva.py`; `eval_refitq/spixbits/{emulate,
  heads,registry,angle_ops}.py`; `eval_refitq/replay/arms.py`.
- [M] canon_v5 `spstudy_AAAA_f05_100ev.root` (100 events), read with small scripts below 0.5 GB, 2026-11-21.
