# Per-angle local angle inputs for the BR-GBL rankings, against today's dph and dct

Written 2026-11-26, 15:29-15:40 CST (clock read with `date`), desk work only: no run and no training. The figure is
`figures/per_angle_local_inputs.svg` (PNG copy beside it), made by
`scratch_local/direct_regression_bdt/scenarios/make_per_angle_figure.py`. Labels: [M] measured, [E] estimated.

**Why this document.** The physicist ruled on 2026-11-26 that the rankings may use per-angle local angle inputs, and
that "you HAVE TO EXPLAIN WHAT THEY ARE, with a diagram". In the same ruling the cluster cap stays on in every angle
scenario: the chip always ranks by its own bending angle, sent or not.

## Key: the angle names (one convention from here on)

| this document | CMS name | SmartPixels name | plane |
|---|---|---|---|
| **cot α** | CMS local cot α | SmartPixels β | the bending plane (contains the module's local x, which is φ̂) |
| **cot β** | CMS local cot β | SmartPixels α | the non-bending plane (contains the module's local y: ẑ on the barrel, r̂ on a disc) |

Everywhere below, "cot α" and "cot β" mean the CMS local ones of this table. The angles are placeholders from a
stand-in network; nothing here is a statement about the real sensor.

## 1. The module frames [M, D121 geometry]

A module has three local axes: local x, local y, and the normal n (out of the sensor). Measured against the global
directions at the module's centre (`ANGLE_QUANT_PLAN.md`, the probe of 2026-11-24):

| module | local x | local y | normal n |
|---|---|---|---|
| barrel | φ̂ (along the ladder's width, in the transverse plane) | ẑ (along the beam) | r̂ (outward) |
| disc | φ̂ | r̂ (outward) | ẑ (along the beam) |

A track's direction d at the module has the local angles:
- **cot α = (d·x)/(d·n)**: the tilt in the plane of local x and n, the bending plane;
- **cot β = (d·y)/(d·n)**: the tilt in the plane of local y and n, the non-bending plane.

On the barrel, cot β = dz/dr. On a disc, cot β = dr/dz. A track crossing exactly along the normal has cot α = cot β = 0.

**The figure, panels (a) and (b):** each module is drawn in its own frame, with:
- the track's predicted direction (blue) and the cluster's measured direction (red);
- the angle α (barrel);
- the direction's transverse part (disc);
- r-z insets for cot β.

## 2. Today's inputs: dph and dct (global frame)

Per candidate (a cluster in a window of the OT track, stages 1-2, or of the projection track, stages 5-6), two angle
inputs enter the rankers. Panel (c), left.

**Per cluster (cluster preprocessing):** the measured direction is turned into the global frame,
d = cot α · x + cot β · y + n, then:

| module | azimuth of d | cot θ of d |
|---|---|---|
| barrel | φ_n + atan(cot α) | cot β / √(1 + cot²α) |
| disc | φ_y + atan2(cot α, cot β) | 1 / √(cot²α + cot²β) |

(φ_n, φ_y: the azimuths of the module's normal and local y.)

**Per candidate:**
- **dph** = azimuth of the cluster's d − azimuth of the track's direction at the cluster's radius;
- **dct** = cot θ of the cluster's d − tan λ of the track (clipped to ±50).

**Where they enter:**
- the slot inputs of both ranking rounds;
- the disc pair ranker's "each member's direction against the chord";
- the track MVAs (pulls of the angle differences to the fitted track).
- Never the fits.

**What each one measures:**
- **Barrel:** dph depends on cot α alone and dct mostly on cot β. Each input is one angle.
- **Disc:** dph is the azimuth of the direction's transverse part (cot α, cot β), so it needs **both** angles. dct is
  mostly cot β.

## 3. Per-angle local inputs: Δcot α and Δcot β (module frame)

Panel (c), right. Each input uses one angle, in the sensor's own frame and units.

**Per (track, surface, module in the window):** the track's direction d_t at the surface is expressed in that
module's frame. The predicted local angles are cot α_p = (d_t·x)/(d_t·n) and cot β_p = (d_t·y)/(d_t·n):

| module | cot α_p | cot β_p |
|---|---|---|
| barrel | tan(φ_d − φ_n) | tan λ / cos(φ_d − φ_n) |
| disc | sin(φ_d − φ_y) · cot λ | cos(φ_d − φ_y) · cot λ |

(φ_d is the track's direction azimuth at the surface. Signs follow the module's facing, from the module table.)

**Per candidate:**
- **Δcot α** = cot α (as sent) − cot α_p;
- **Δcot β** = cot β (as sent) − cot β_p.

**Which track predicts:**
- stages 1-2 (outer ranking): the OT helix;
- stages 5-6 (inner ranking): the projection track;
- the disc pair ranker: the chord, or the OT helix (section 6);
- the track MVAs: the fitted track.

**On the barrel the two forms carry the same information.** dph = atan(cot α) − atan(cot α_p) is a smooth monotonic
function of Δcot α at fixed prediction. Likewise dct of Δcot β, apart from the √(1 + cot²α) factor. Trees are
insensitive to such transforms except through binning. **The two forms differ on the discs.**

## 4. Why today's dph is poorly conditioned on a disc

- On a disc the normal is ẑ, so the transverse part of d is (cot α, cot β) in (x, y). Its length is cot λ = 1/sinh|η|:
  0.28 at |η| = 2 and 0.10 at |η| = 3.
- Today's dph is that short vector's azimuth, atan2(cot α, cot β). An error σ in either cot moves the azimuth by about
  **σ / cot λ = σ · sinh|η|**: × 3.6 at |η| = 2, × 10 at |η| = 3. Panel (d).
- On the barrel the factor is at most 1 (cos² of the local angle).
- Both angles' errors enter one input, and the bending signal is small against them. For a 2 GeV track at the disc
  radii, the track's turn across the inner layers is a few hundredths of a radian, i.e. cot α of order 0.01.

**Measured [M]** (own candidates, TTbar training file 1, both angles, notruncfloat; `scenarios/probe_cands.py`):

| | barrel | discs |
|---|---|---|
| 68 % of \|dph\| below | 0.084 rad | 1.55 rad |
| 68 % of \|dct\| below | 0.28 | 3.3 |
| dph when cot β is replaced by the straight line | the same (median difference 6 × 10⁻⁶ rad) | different (median 0.27 rad) |

So today's disc dph barely localises the own cluster. The phase-1 angle sweep (`ANGLE_QUANT_SCENARIOS.md`) measured
the bending angle in this form, and may understate its value on the discs. The per-angle Δcot α keeps the bending
measurement in its own units, with its own error only.

## 5. A missing angle in each form

**Today's form (phase 1, `ANGLE_QUANT_PLAN.md`):**
- a missing angle is replaced by the angle of the straight line from the origin through the cluster;
- the inputs are then formed as usual;
- an input that needs only missing angles is set to the missing value in every candidate (removed): dct when cot β
  is missing; dph when cot α is missing.
- On a disc, with cot β missing, dph is formed from the measured cot α and the straight-line cot β.

**Per-angle form:**
- the missing angle's input is the missing value in every candidate (the trees cannot split on it);
- the other angle's input is unchanged;
- nothing is substituted.

| angle scenario | Δcot α | Δcot β |
|---|---|---|
| both angles | present | present |
| bending only | present | missing |
| non-bending only | missing | present |
| neither | missing | missing |

**The cluster cap (ruling of 2026-11-26):** in every angle scenario the chip keeps the three clusters of highest pT
from its own bending angle, sent or not. The cluster set is therefore the same in all four angle scenarios of a
quantization scenario. The random cap of phase 1 is dropped as a baseline.
- At the cluster level it remains a labelled control at no cost: it loses 2.14 % of own IL1 clusters (0.56 % of all)
  against 1.39 % (0.36 %) for the pT-ranked cap [M, phase 1].

**Quantization scenarios:** cot α and cot β are sent as 4-bit codes per link range. The receiver decodes them by link
location. The per-angle inputs use the decoded local values directly; today's form turns them into a global direction
first.

## 6. What the board computes, and the latency [E]

Latency basis as in `ALGORITHM.md` section 11: one multiply stage = 3 clocks; one adder level, compare or mux =
1 clock; one table read = 1-2 clocks; 360 MHz.

| input | per cluster (preprocessing, off the track path) | per track and module in the window (formed during the fetch) | per candidate (track path) | clocks added on the track path |
|---|---|---|---|---|
| **today: dph** | barrel: 1 table read (atan) + 1 add; disc: atan2 by a 2-D table or 12-16 CORDIC stages | – | 1 subtract + 1 wrap (the track's direction azimuth shares the r × 1/R product with u) | 0 (done before u, which needs a multiply) |
| **today: dct** | barrel: 1 table read (1/√(1 + x²)) + 1 multiply; disc: 2 multiplies + 1 add + 1 table read (1/√) | – | 1 subtract (+ clip) | 0 |
| **per-angle: Δcot α** | none (the value as sent, decoded) | φ_d − φ_m (1 subtract, φ_m from the module table); barrel: 1 table read (tan); disc: 1 table read (sin) + 1 multiply by cot λ | 1 mux (which module) + 1 subtract | **0** if the module values are ready when the clusters arrive (5-7 clocks after the projection); otherwise +1 to +3 |
| **per-angle: Δcot β** | none | barrel: 1 table read (1/cos) + 1 multiply by tan λ; disc: 1 table read (cos) + 1 multiply by cot λ | 1 mux + 1 subtract | 0 (as above) |

**What the per-module form relies on:**
- **Precomputing per module, not per candidate.** The track's direction changes little across one module (barrel:
  about 10⁻³ rad; disc: up to 0.01 rad over 2 cm at 2 GeV, i.e. about 0.003 in cot α_p [E]), so one prediction per
  (track, surface, module) serves every candidate on that module.
  - A window covers 1-3 modules per surface [E].
  - If the in-module change ever matters, a per-candidate linear term costs one more multiply and +3 clocks.
- **cot λ already exists:** it is formed per disc track for the disc v difference (Δr at the cluster's z).
- **The module table:** φ_m and the facing sign per module, 1,728 modules in the D121 geometry × 18 bits: 1 block RAM,
  shared.

**Cost per pipeline:**
- **DSPs:** at most 2 multiplies × 3 modules × 4 surfaces = 24 per ranking round; with stages 1 and 5, at most 48 per
  pipeline, 96 per unit. Against about 2,768 per unit for the final configuration.
- **Tables:** tan, 1/cos, sin and cos read-only tables, 1-2 block RAMs per pipeline.
- **Cluster preprocessing:** it no longer forms the global direction (atan2, 1/√). That saves its per-lane tables or
  DSPs (79-98 lanes).

**The disc pair ranker** (stage 2, "each member's direction against the chord"). Two options:
- **The members' Δcot α and Δcot β against the chord's predicted local angles.** The chord's slopes exist already; it
  needs 2 multiplies per member, up to 96 per pipeline for 24 candidates, and one more multiply stage: **+3 clocks**
  on stage 2.
- **Drop the chord-direction inputs.** Keep the members' Δcot α and Δcot β against the OT helix, already formed in
  stage 1: **0 clocks**.
- Which one ranks better can only be measured by retraining.

**Track MVAs:** the angle pulls against the fitted track take the same per-surface prediction from the fitted track,
at most 2 multiplies per used surface, in parallel with the post-fit residuals: 0 clocks.

**End to end [E]:**
- **0 clocks** in the per-module form with the chord inputs dropped;
- **+3** with the chord inputs in per-angle form;
- **+10 to +12** if the prediction were made per candidate after keep-nearest (one 5-6 clock chain in each ranking
  round). Not recommended, near the latency threshold.

## 7. What changes in the chain, and what does not

- **Changes:**
  - the two angle inputs of every ranking slot (both rounds);
  - the disc pair ranker's direction inputs (one of the two options above);
  - the track MVAs' angle pulls.
  - Every forest that reads them is retrained.
- **Unchanged:** the fits (step 1, outer check, final fit), the coefficient tables, the windows, the positions, the
  cap's cluster set.
- **Checks to run with it:**
  - the per-angle form with both angles on, against today's form on the same chain;
  - the barrel-only and disc-only rankers' own-cluster rates, to show where the forms differ;
  - the angle-scenario sweep on top.

## Files

- `figures/per_angle_local_inputs.svg`, `figures/per_angle_local_inputs.png` (rendered and checked by eye; no browser
  tool used). Corrected by the coordinator at 15:40 CST: in panel (a), with φ̂ drawn to the right and r̂ up, ẑ points
  into the page (the first version said out of the page);
- the script `scratch_local/direct_regression_bdt/scenarios/make_per_angle_figure.py`;
- the measured disc and barrel numbers: `scenarios/probe_cands.py` and its log
  (`/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/logs/probe_cands.log`), from 2026-11-24.

![Per-angle local inputs against today's dph and dct](figures/per_angle_local_inputs.svg)
