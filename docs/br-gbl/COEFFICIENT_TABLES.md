# BR-GBL's coefficient tables: what the board looks up, how each set is filled, how many sets there are, and what they cost

Written 2026-11-27 (CST) for the physicist, from the code and the documents listed in "Sources". Detector scenario
AAAA, input tracks `_OT` (the 5-parameter prompt Kalman-filter tracks of canon_v5), the final configuration as the
CMSSW port's Python reference runs it (`fixchain.py`, line "port": the final line with the hardware read widths), and
its payload `brgbl_v1`. Where a document and the code disagree, this follows the code; section 12 lists the
disagreements and the corrections made to `ALGORITHM.md`.

Labels: **[M]** measured (here, or in the source named); **[R]** read in a document or in the code; **[E]** estimated
(arithmetic or a model calculation, said which). In this write-up truth is used only to pick clean example tracks
and to evaluate (residuals, pulls). The tables themselves are built offline from the training tracks' true own
clusters (`ALGORITHM.md` 0); the board never reads truth.

Words used here: a **key** is the address of a table entry; a **coefficient set** (or **set**) is what the table stores
at one key; the **set number** is the key's place in the list of keys. (Earlier messages called a set a "cell"; this
write-up does not use that word.)

Chapter 10 of the RISE deck (`doc-archive/seedless-refit-slides/ch10_coefficient_tables.ipynb`) shows the same
examples and figures, made from the same caches.

---

## Answer first

1. **Nothing is fitted per track on the board, and nothing grows with the number of tracks.** For each track the board
   forms the differences x between its kept clusters and the OT track, reads two fixed matrices K and P from a table,
   and does multiply-adds: the correction d = K·x, the parameters OT + d, and χ² = xᵀ·P·x. No matrix is inverted per
   track (section 1).
2. **The table is a tabulation of one formula.** K and P come from a linear Gaussian model of the residuals (the
   General-Broken-Lines model: the OT track's errors, multiple scattering, measurement errors and where the track
   crosses each surface). Its output depends only on |η|, pT, z0, the cluster radii and which surfaces have a cluster.
   The table evaluates that function on a grid. The key is the grid point; the set holds K and P there (sections 2-3).
3. **Your reading was right: the bits are a lookup bin into precomputed coefficients.** The coefficients are not fitted
   per bin either. A set is the mean of the model over the bin's matched training tracks when it has at least 20
   (1,201 sets), and otherwise the model evaluated at the bin's centre (37,565 sets) [M] (section 5).
4. **The "escalating" numbers are counts of different things.** 7,139, 7,543, 10,194 and 11,963 count sets that some
   files happened to use; 18,767 was one of those counts times 8 and was wrongly called a bound; 38,761 is the first
   count of what a track can reach by geometry. The reachable count is fixed by the binning: it moves only when a field
   is added or refined. The used count grows with statistics but stays below it (sections 7-9).
5. **What it costs:** at 111 words of 72 bits per set, 38,761 sets need about 1,110 UltraRAM per copy, against a budget
   of 555 drawn on the 18,767 [E]. The output word's set number needs ⌈log₂(count)⌉ bits (13 → 15 → 16 so far), and no
   consumer of it is named. The sets computed at the bin centre fit as well as the others in the core, but their
   covariance is too small (pull cores 1.1-1.2 against 1.0) [M] (sections 6, 10).
6. **Two decisions are open,** the board's table and the word's field. Section 11 lists the options with their evidence;
   no option is recommended here.

---

## 1. What the board computes for one track

**The inputs.**
- The **OT track**: the outer tracker's L1 track, with five helix parameters (d0, z0, 1/R, φ0, tan λ).
- Its **kept clusters**: at most one SmartPixels cluster per surface, chosen by the ranking (`ALGORITHM.md` stages 2-7).
  The eight **surfaces** are the barrel layers IL1-IL4 and the discs ID1-ID4.
- For each kept cluster, two **differences** against the OT helix (`ALGORITHM.md` section 2): u = r·(φ_cluster −
  φ_helix) and v = z_cluster − z_helix at the cluster's radius, in cm. The fits use no angles.
- The differences are stacked into the vector **x**, (u, v) per surface in the order IL1 … ID4. Its length is
  **m = 2 × (number of surfaces with a kept cluster)**, at most 12 in the final configuration [M].

**The arithmetic** (`ALGORITHM.md` 6c, 6d):

    correction   d  = K · x              K: 5 × m numbers, read from the table
    parameters   p  = OT + d
    fit quality  χ² = xᵀ · P · x          P: m × m numbers, read from the table; m degrees of freedom

- That is 5 × m multiplications for d and about m² for χ² (fewer with the symmetry of P).
- The 27 cluster combinations of stage 7 come from the same stored numbers by subtraction (section 4b). No new set is
  read for them and no matrix is inverted.
![Data flow: offline once, per track on the board](figures/coef_dataflow.svg)

*Top: what is done offline, once per scenario. Bottom: what the board does for each track. Files:
`figures/coef_dataflow.{svg,png}`.*

- **What a per-track fit would cost instead:** solving the broken-line system for each track costs 1,500-2,900 DSPs per
  pipeline on the VP1802 and 0.5-1.0 µs, against about 80 DSPs and 45 ns for the table form [E, `TRAINING_STUDY.md`,
  "Answer, plainly", l.531-536]. That is why the solve is done offline, once per key.

**Example 1** (section 4a gives all its numbers). TTbar 9, event 56 (run 1, lumi 2, event 157), track 11: pT 2.68 GeV,
η +0.117, four barrel clusters, all the track's own, m = 8. The d0 correction is the sum of eight products [M]:

| coordinate | u IL1 | v IL1 | u IL2 | v IL2 | u IL3 | v IL3 | u IL4 | v IL4 | sum |
|---|---|---|---|---|---|---|---|---|---|
| x [µm] | −110.6 | −521.6 | −33.6 | −399.7 | +1.1 | −251.9 | +45.4 | −225.1 | |
| K, d0 row | −1.8033 | −0.0001 | +0.7693 | −0.0003 | +0.0722 | −0.0002 | −0.0320 | +0.0009 | |
| K·x → d0 [µm] | +199.45 | +0.07 | −25.84 | +0.10 | +0.08 | +0.05 | −1.45 | −0.19 | **+172.27** |
| K, z0 row | +0.0001 | +1.2025 | −0.0001 | +0.1150 | +0.0002 | −0.1240 | −0.0005 | −0.1929 | |
| K·x → z0 [µm] | −0.01 | −627.27 | 0.00 | −45.95 | 0.00 | +31.25 | −0.02 | +43.41 | **−598.59** |

- The OT track's d0 is −158.7 µm; the fit's is −158.7 + 172.3 = +13.6 µm.
- K·x equals the chain's stored correction to 1e-17 cm, and xᵀPx its χ² (8.94 for 8 coordinates) [M].
- The u differences carry d0, the v differences z0. The d0 row combines u on IL1 (−1.80) and IL2 (+0.77) much like
  extrapolating a line through the two innermost clusters back to the beam line; the outer layers add little.
- v is Δz at the cluster's radius on every surface, discs included (`ALGORITHM.md` section 2, fix 3).

---

## 2. Where K and P come from: one linear Gaussian model

**The model** (`ALGORITHM.md` 6a; `fu2.py`, docstring and `Model._estimate`).
- Let e = OT − truth be the OT track's error, five numbers. Truth − OT is the target t = −e: the correction the fit
  should apply.
- Near the OT helix, each difference is linear in e: x_s = D_s·e − D_s·Σ_j G_j·θ_j + noise_s.
  - D_s = ∂x_s/∂p, the change of the difference with the helix parameters, at the cluster's own radius (barrel) or z
    (disc).
  - The θ_j are the multiple-scattering kinks in the material planes inside surface s, and G_j says how each kink
    moves the helix.
  - noise_s is the cluster's measurement error.
- With Gaussian e, θ and noise, the best linear estimate of t from x is the conditional mean:

      K = Cov(t, x) · Cov(x, x)⁻¹,      P = Cov(x, x)⁻¹,      χ² = xᵀ·P·x
      covariance of the estimate: C = Cov(e) − K · Cov(x, x) · Kᵀ

  This is the General-Broken-Lines solution with the kinks as parameters, written in closed form.

**Its ingredients, fitted once on the training files** (TTbar 1, 2, 3, 5, 7 and H→ττ 1, 2, 3; `ALGORITHM.md` 6a):

| ingredient | what it is | binning |
|---|---|---|
| OT prior Cov(e) | robust covariance of OT − truth, A + B / pT²; 1/R re-levelled at pT ≥ 10 GeV | \|η\| intervals of 0.1, mirrored |
| multiple scattering | Highland on the cumulative material of the refit's material file, scaled by 1.072 (fitted) | per plane, from p and the crossing angle |
| measurement error | per surface and coordinate, from a regression of the own-cluster residuals | \|η\| intervals of 0.4 |
| geometry | where the track crosses each surface: D_s and the lever arms | the cluster's radius or z |

**So K and P are a deterministic function** of: |η| (the crossing angles, the prior), pT (scattering ∝ 1/p², the prior),
z0 (where a disc is crossed, at which radius), the cluster radii (each barrel layer has two ladder radii) and the
**surface pattern** (which surfaces have a cluster, which sets m). The OT track's d0 and charge enter too, weakly (the
centre tracks of section 5 use d0 = 0 and average the two charges). No measured difference x enters.

**The table samples that function on a grid.** For example 1, the set's K (the mean over the 193 matched training
tracks of its key) against the model evaluated at this track's own pT, η, z0 and cluster radii [M]:

| | K d0 row: u IL1, u IL2, u IL3, u IL4 | K z0 row: v IL1, v IL2, v IL3, v IL4 | d0 correction | z0 correction |
|---|---|---|---|---|
| the set (table) | −1.803, +0.769, +0.072, −0.032 | +1.203, +0.115, −0.124, −0.193 | +172.3 µm | −598.6 µm |
| this track's own model | −1.783, +0.736, +0.087, −0.033 | +1.138, +0.186, −0.091, −0.231 | +171.2 µm | −592.9 µm |

- The two estimates differ by 1.1 µm in d0 and 5.7 µm in z0; the track's own σ is 18.4 µm and 37.5 µm [M].
- The table's price, over all tracks, was measured when the tables were introduced: about 4 µm in the prompt z0 core
  and wider χ² tails (10.8 → 18.2 % of true-cluster combinations below P = 1 %) [R, `TRAINING_STUDY.md` l.536-537].

---

## 3. The key, the coefficient set and the set number

**The key has five fields, 22 bits** (`ALGORITHM.md` 6b; `fixchain.with_code`, `ZClass`; `fu2b.Table.keys`):

| field | values | bits | formed from | known at |
|---|---|---|---|---|
| \|η\| bin | 0.1 wide, 26 bins, the last open above 2.5; mirrored (η < 0 uses the η > 0 set with signs flipped) | 5 | OT tan λ | stage 1 |
| pT bin | below 3 (2 GeV and below included), 3-5, 5-10, at least 10 GeV | 2 | OT 1/R | stage 1 |
| surface pattern | which of the 8 surfaces have a kept cluster | 8 | the kept clusters | after the choice |
| ladder code | per barrel layer with a cluster: inner (0) or outer (1) ladder radius, split at 3.1 / 6.25 / 10.6 / 14.75 cm | 4 | the clusters' radii | after the choice |
| z0 class | 8 equal-population intervals of z0 × sign(η), edges −5.05, −3.00, −1.45, −0.07, 1.30, 2.89, 4.94 cm; only on patterns with a disc cluster | 3 | OT z0 | stage 1 |

- **A coefficient set** is K (5 × m), P (m × m) and, for the output, the covariance C (5 × 5) of one key. On the board
  it also holds the removal blocks of the 27 combinations (section 10).
- **The set number** is the key's place in the exported list of reachable keys (`coef_final_keys.json`). The C++ table
  numbers the sets in that order (`SmartPixelsBRGBLModel.cc`, `CoefTable::CoefTable`: `set.number = i`) [R].
- The set number is therefore an index into a list, not a quantity. The key itself can be rebuilt from the track: the
  word carries the pattern, and |η|, pT and z0 come from the fitted track (section 11).

![The key of example 1 and example 2](figures/coef_key_and_track.svg)

*Left: example 1 in r-z, the eight ladder radii of the barrel layers (thin = inner ladder, thick = outer; the discs
are beyond the frame, their |z| is noted); its clusters and their ladder bits; the dashed lines are the |η| bin's edges. Right: the key fields of example 1
and of example 2, which differs in one pattern bit. Files: `figures/coef_key_and_track.{svg,png}`.*

---

## 4. Three test tracks, worked through

The three tracks were picked by rules written before their numbers were looked at (`extract_model.py`, docstring):
matched to a simulated particle, prompt (production radius ≤ 1 mm), η > 0 (so no mirror is involved), every kept
cluster the track's own, kept combination 0 (every pair surface on its top choice), no surface left empty by the price.
Within each rule, the most used key on TTbar 9 + 10, and in it the track whose |d0| and |z0| pulls are closest to 0.674
(the median |pull| of a unit Gaussian). The rule for example 3 was changed once; section 4c says how.

### 4a. Example 1: a typical track on a set from training tracks

TTbar 9, event 56 (run 1, lumi 2, event 157), track 11.

| | value |
|---|---|
| OT track | pT 2.68 GeV, η +0.117, z0 +0.190 cm, d0 −158.7 µm |
| crossed surfaces | IL1, IL2, IL3, IL4 |
| kept clusters (radius; the track's own on all four) | IL1 2.750 cm, IL2 6.421 cm, IL3 10.208 cm, IL4 14.438 cm |
| key | \|η\| bin 1 (0.1-0.2); pT bin 0 (below 3 GeV); pattern IL1 + IL2 + IL3 + IL4; ladder bits IL1-IL4 = 0, 1, 0, 0 (IL2 on its outer ladder, since 6.421 > 6.25 cm); no z0 class |
| set | number 1,927; from 193 matched training tracks; m = 8 |
| clean test tracks of TTbar 9 + 10 in this key | 51 |

**The stored numbers** [M, payload]:
- K: 5 × 8. Its d0 and z0 rows are in the table of section 1; the other three rows have the same structure (1/R and φ0
  from u, tan λ from v).
- P: 8 × 8, the inverse of Cov(x, x). Cov(x, x)'s diagonal gives the expected size of each difference: u 401, 321,
  246, 177 µm and v 985, 882, 778, 670 µm on IL1-IL4.
  - These are far larger than the clusters' measurement errors (2-40 µm in u, 2-249 µm in v; `ALGORITHM.md` 6a).
  - The differences are dominated by the OT track's own error, seen at each layer: Cov(x, x) is the prior propagated
    to the surfaces. The u differences are 87-99 % correlated with each other, the v ones 97-100 %.
- The set's covariance: σ(d0) 21.3 µm, σ(z0) 40.4 µm, σ(φ0) 0.77 mrad; correlation d0-φ0 +0.98, z0-tan λ −0.88.

**The result** (truth for evaluation only):

| parameter | OT track | d = K·x | fit = OT + d | truth | OT − truth | fit − truth | σ of the set |
|---|---|---|---|---|---|---|---|
| d0 [µm] | −158.7 | +172.3 | +13.6 | +1.8 | −160.5 | +11.7 | 21.3 |
| z0 [µm] | +1,904.3 | −598.6 | +1,305.7 | +1,276.3 | +628.0 | +29.4 | 40.4 |

- The fit removes 93 % of the OT track's d0 error and 95 % of its z0 error on this track; the pulls are 0.55 (d0) and
  0.73 (z0).
- χ² = 8.94 for 8 coordinates.

### 4b. Example 2: the same geometry with no cluster on one crossed surface

TTbar 9, event 50 (run 1, lumi 2, event 151), track 4: pT 2.06 GeV, η +0.152, z0 −2.56 cm. Same |η| bin and pT bin as
example 1; it crosses IL1-IL4, but its narrowed IL1 window is **empty** (no cluster in it), so IL1 has no kept cluster.

| | example 1 | example 2 |
|---|---|---|
| pattern | IL1 + IL2 + IL3 + IL4 | IL2 + IL3 + IL4 |
| ladder bits (IL1-IL4) | 0, 1, 0, 0 | –, 1, 0, 0 (IL2 outer) |
| m | 8 | 6 |
| set number | 1,927 | 1,926 |
| made from | 193 matched training tracks | the model at the key's centre: only 16 matched training tracks, fewer than the 20 needed |
| K, d0 row on u IL2, u IL3, u IL4 | +0.769, +0.072, −0.032 (with u IL1: −1.803) | −2.748, +1.668, +0.110 |
| σ(d0), σ(z0) of the set | 21.3, 40.4 µm | 59.3, 73.3 µm |
| fit − truth, d0 and z0 (evaluation) | +11.7, +29.4 µm | +34.7, +61.0 µm |

- **The pattern is part of the key**, so a missing cluster selects another set, with other coefficients: without IL1,
  IL2 becomes the innermost lever arm and its u coefficient for d0 changes from +0.77 to −2.75.
- **Among the candidates, IL1 was the most frequent missing surface** in these bins: 5 tracks without IL1, 2 without
  IL2, 0 without IL3 or IL4 (TTbar 9 + 10, the rule above) [M].
- Example 2's set is model-computed: tracks that miss a crossed surface are rare, so their keys rarely have 20 training
  tracks (section 8).

**The same removal by subtraction (what the 27 combinations use).** Stage 7 does not read a new set when a combination
leaves a surface empty. It subtracts that surface's stored block from the full fit (`ALGORITHM.md` 6c): with z = P·x
and R the two coordinates of the surface,

    d without R  = d − K_R · (P_RR)⁻¹ · z_R          χ² without R = χ² − z_Rᵀ · (P_RR)⁻¹ · z_R

On example 1, with IL1 removed [M]:

| | d0 [µm] | z0 [µm] | χ² |
|---|---|---|---|
| example 1, all four clusters (set 1,927) | +172.27 | −598.59 | 8.94 |
| without IL1, subtracting the stored block of set 1,927 | +99.11 | −530.34 | 6.09 |
| without IL1, the sub-pattern's own set (1,926) on the same three clusters | +99.21 | −529.66 | 6.18 |

- The two routes agree to 0.1 µm and 0.7 µm here. They are exact for one model; they differ slightly because each set
  is an average (or a centre evaluation) of its own. Over all tracks the kept combination changes on 0.4 % of tracks
  [M, `SKIPS_IN_THE_FIT.md`].
- So the sub-pattern sets are needed for tracks that have no cluster on a surface in the first place (no candidate, or
  no candidate scored 0.1 or more), and for the output covariance of the kept pattern. A skip by choice in the 27
  combinations is done by subtraction.

### 4c. Example 3: a track on a model-computed set

TTbar 9, event 60 (run 1, lumi 2, event 161), track 7. Picked by the rule above plus one condition: the track has a
kept cluster on every surface it crosses, so it is not a sub-pattern like example 2.
- Rule change, stated: the first run, without that condition, picked a key of the same bins as example 2 (pattern
  IL1 + IL2 + IL4, IL3's window empty, 10 training tracks). It showed nothing example 2 does not, so the condition was
  added and the run repeated (`extract_model.py` docstring; the first run is kept as `model_examples_rule1.json`).

| | value |
|---|---|
| OT track | pT 5.72 GeV, η +0.010, z0 −1.48 cm, d0 −109.9 µm |
| crossed surfaces, kept clusters | IL1, IL2, IL3, IL4, all four the track's own |
| key | \|η\| bin 0 (0.0-0.1); pT bin 2 (5-10 GeV); pattern IL1 + IL2 + IL3 + IL4; ladder bits IL1-IL4 = 0, 1, 0, 0; no z0 class |
| matched training tracks with this key | **19**, one fewer than the 20 needed |
| set | number 1,911, model-computed; 41 tracks use it on the 13 role files |

**How its set was made: the model at the key's centre track** [M; re-made with the port line's model, it equals the
payload: K identical, P to 9e-15 relative]:

| | the key's centre track | example 3 itself |
|---|---|---|
| \|η\| | 0.05 (bin centre) | 0.010 |
| pT | 6.8 GeV (the 5-10 GeV bin's value) | 5.72 GeV |
| z0 | −0.07 cm (median of all training tracks; no class without a disc) | −1.48 cm |
| d0 | 0 | −0.011 cm |
| radii IL1, IL2, IL3, IL4 | 2.778, 6.419, 10.233, 14.423 cm (ladder medians) | 2.751, 6.421, 10.214, 14.469 cm |
| charge | both, K and P averaged | negative |

**The result** (truth for evaluation only):

| | K, d0 row: u IL1, u IL2, u IL3, u IL4 | d0 [µm] | z0 [µm] |
|---|---|---|---|
| OT − truth | | −112.6 | −24.3 |
| the set (centre track) | −1.594, +0.341, +0.287, −0.017 | d = +116.6; fit − truth +4.0 | d = +40.1; fit − truth +15.8 |
| this track's own model | −1.641, +0.441, +0.245, −0.031 | d = +116.7 | d = +41.2 |
| σ: the set / this track's per-track solve | | 9.6 / 10.5 | 28.1 / 29.0 |

- The correction is right: the fit removes 96 % of the OT track's d0 error, and the set and the track's own model
  agree to 0.2 µm in d0 and 1.1 µm in z0.
- **The set's σ is smaller than this track's own** (9.6 against 10.5 µm in d0). The centre track has pT 6.8 GeV
  against the track's 5.72 GeV, so less scattering; that is the likely main reason [E; not separated from |η| and z0].
  A set made for one centre track carries that track's σ to every track of the key: the miscalibration of section 6.
- The differences x are much smaller than example 1's (−93 µm in u on IL1 against −111 µm, and 38 µm in v against
  −522 µm): a 5.7 GeV OT track is better measured. The same K·x arithmetic applies.
- 19 training tracks would have given a mean over real geometries; the 20-track rule replaces them by one centre
  evaluation.

---

## 5. How a set is filled

**The rule** (`fu3.FullTable.__call__`; `fixchain.ZFull.make`, `ZCov.make`; `ALGORITHM.md` 6b):
1. **At least 20 matched training tracks with the key:** the set is the mean of their per-track K and P (each computed
   by the model of section 2 at the track's own geometry, with its true own clusters), K and P averaged separately.
   There are 1,201 such sets [M, payload manifest].
2. **Fewer than 20:** the set is the model evaluated once, for an imaginary track at the key's centre:
   - |η| at the bin centre; pT 2.4, 3.8, 6.8 or 15.0 GeV for the four pT bins; d0 = 0;
   - z0 = the class's median, −6.72, −3.88, −2.21, −0.78, 0.60, 2.04, 3.76, 6.58 cm (without a class, the median over
     all tracks, −0.07 cm);
   - barrel clusters at the ladder group's median radius (IL1 2.778 / 3.303, IL2 5.913 / 6.419, IL3 10.233 / 10.749,
     IL4 14.423 / 14.931 cm); disc clusters at the training clusters' mean |z| (25.44, 32.34, 41.25, 52.63 cm);
   - both charges, K and P averaged.
   There are 37,565 such sets in the payload [M].
- **Nothing is learned per set.** The only fitted quantities are the model's ingredients (section 2), fitted once
  over all training tracks. A set from training tracks is an average of the model over real track geometries; a
  model-computed set is the model at one geometry.
- **Of the 6,858 keys that have any matched training track, 5,657 have fewer than 20** [M, `tables.pkl`]. Their
  training tracks are not used; the centre evaluation replaces them.

**When a set is made.**
- The Python reference made each set the first time a track needed it ("made on first use"). That is lazy evaluation:
  a set is the same whenever it is made, so the order of tracks does not matter.
- The CMSSW port's C++ builds every reachable set once, when the module is constructed, into an immutable map
  (`PORT_LOG.md`, 2026-11-26 22:45; `CoefTable::CoefTable`). A key outside the list is made for the track that needs it,
  not stored, and counted in the job report.
- The construction time is reported as under 0.5 s (the port agent, `.agent-work/sp-review-2026-10/report.md`,
  2026-11-26 23:16). I found no log with that number, and the code review estimated "a few seconds" without measuring
  (`CMSSW_CODE_REVIEW_FABLE.md`, minor 14). The Python takes about 19 ms per model set (37,560 in 727 s, `PORT_LOG.md`).
  Not measured here.

**Invalid sets.** Four model-computed sets are not usable: three have a P that is not positive definite and one a
negative z0 variance. All four have |η| 1.0-1.1, pT below 3 GeV, z0 class 7, and a pattern with ID3 (ID3, ID1 + ID3,
ID2 + ID3, ID1 + ID2 + ID3). Their centre track (z0 = +6.58 cm, tan λ = 1.25) meets ID3's plane at a radius of about
28 cm, where there is no disc. The port line never uses an invalid set (ruled 2026-11-27), and 0 of the 193,276 tracks
of the 13 role files address one [M, `PORT_LOG.md`].

---

## 6. How good the model-computed sets are

Pulls of the chain's fit, (fit − truth) / σ of the kept pattern's set, on the matched tracks of the 5 validation and
test files [M; truth for evaluation only; not paired, the two kinds hold different tracks]:

| set | tracks | n | pull core: d0 / z0 / 1/R / φ0 / tan λ | d0 pull, 95 % half-width (Gaussian: 1.96) | residual core d0 / z0 [µm] |
|---|---|---|---|---|---|
| from training tracks | every kept cluster the track's own | 50,741 | 1.01 / 1.03 / 0.89 / 1.00 / 1.01 | 2.4 | 33.7 / 79.0 |
| model-computed | every kept cluster the track's own | 16,299 | 1.19 / 1.19 / 1.03 / 1.14 / 1.13 | 4.8 | 34.7 / 80.2 |
| from training tracks | all matched | 51,507 | 1.02 / 1.04 / 0.90 / 1.01 / 1.02 | 2.5 | 34.1 / 80.5 |
| model-computed | all matched | 20,273 | 1.74 / 1.71 / 1.28 / 1.53 / 1.45 | 32.3 | 67.1 / 177.6 |

- **In the core the model-computed sets fit as well:** with every kept cluster the track's own, the residual cores
  are the same within about 1 µm in d0 and z0.
- **Their covariance is too small:** pull cores 1.1-1.2 in d0, z0, φ0 and tan λ, against 1.0 on sets from training
  tracks. A centre track is not a mean over real geometries.
- **A rare key often marks a wrong choice:** with all matched tracks the model-computed sets' tails are wide. A kept
  cluster is not the track's own on 19.6 % of the matched tracks on model-computed sets (3,974 of 20,273), against
  1.5 % on sets from training tracks (766 of 51,507) [M; the same in `COEFFICIENT_SET_DESIGN_REVIEW.md` section 2].
- **Many centre tracks cannot exist:** for 42 % of the model-computed sets (15,687 of 37,565) the centre track does not cross every
  surface of its pattern (simplified crossing test: barrel half-length, disc radius 3.0-16.5 cm) [M]. The key is
  reachable only near a corner of its bin.

---

## 7. How many sets: the counts on record

![The counts on record](figures/coef_populations.svg)

*Each count on one log axis, with what it counted. Filled circle = measured on files; open circle = estimate; open
square = arithmetic; diamond = enumerated without a sample. The vertical line: the 555 UltraRAM per copy the memory
budget drew hold 20,480 sets. Files: `figures/coef_populations.{svg,png}`.*

| count | what was counted | on what | kind | source |
|---|---|---|---|---|
| 1,201 | sets from training tracks (at least 20 matched training tracks with the key) | the 8 training files | M | payload manifest; `PORT_LOG.md` |
| 7,139 | sets made in one run: 985 from training tracks + 6,154 computed; key without the z0 class | an earlier chain: TTbar 8, 9, 10, several cluster choices | M | `OUTPUT_FORMAT.md` 1g; `TRAINING_STUDY.md` l.2447 |
| 7,543 | sets the base fits addressed (7,548 in the port line) | the final line on the 5 validation and test files | M | `ALGORITHM.md` 6b; port line `meta_valtest.json` |
| 10,194 | incidence estimate (Chao2) of what such files would address; a lower-bound estimator | the same 5 files | E | `FIX_PACKAGE.md` "Memory" |
| 10,270 | distinct kept-pattern keys, one per track | 13 role files, 190,282 tracks | M | this write-up (section 8) |
| 11,963 | keys addressed: base fits (10,370) + the kept patterns' own sets | 13 role files | M | `PORT_LOG.md` 22:02-22:16 |
| 18,767 | the 4,991 sets one sample addressed before the z0 class, the 1,968 disc ones × 8 (3,023 + 8 × 1,968) | a sample count, partly × 8 | arithmetic | `FIX_PACKAGE.md` "Memory" ("today's 4,991 sets × 2^bits") |
| **38,761** | keys a track can reach by geometry | no sample: a grid of OT tracks | M, enumerated | `export_cmssw.py`; payload manifest |
| 539,968 | every combination of the fields, at most two outer surfaces per pattern | arithmetic | arithmetic | `CMSSW_PORT_PLAN_REVIEW.md` material 3; recounted here |

**Why the earlier numbers were not table sizes.** Every number before the exporter's counted the sets that some files
happened to address. A new sample addresses more of them (section 8). The 18,767 was such a count times 8 and was
labelled an upper bound; the board memory and the word's 15-bit ruling were sized on it. The exporter's 38,761 is the
first count of what a track can address.

**Is 38,761 a ceiling?** For today's key, nearly but not strictly:
- it is a sampled enumeration (`export_cmssw.py`, `cells`): a grid of OT tracks (|η| step 0.0025, z0 step 0.25 cm in
  ±20 cm, 14 pT values, both charges), the line's crossing rule, and fixed margins (z0 ± 0.3 cm, |η| ± 0.02) for the
  projection track that decides the inner crossings;
- 5 keys addressed on the role files lie outside it, all with an inner surface that the projection crossed far from
  the OT track's crossing (for example ID1 alone at |η| < 0.1, z0 class 7) [M, `PORT_LOG.md`];
- the only strict ceiling is the 539,968 combinations of the fields, counted with at most two outer surfaces per
  pattern (175 patterns × ladder codes × 8 classes on disc patterns × 104 (|η|, pT) bins) [recounted here].

---

## 8. Occupancy: few sets carry most tracks

![Cumulative occupancy](figures/coef_occupancy.svg)

*The kept pattern's set of every track with a fit on the 13 role files, ranked by use. Files:
`figures/coef_occupancy.{svg,png}`.*

- 190,282 of the 193,276 tracks of the 13 role files have a fit; they use **10,270** sets [M].
- **479 sets hold 50 % of these tracks**, 1,831 hold 80 %, **3,343 hold 90 %**, 4,997 hold 95 %, **8,368 hold 99 %** and
  10,080 hold 99.9 % [M].
- 2,600 sets hold exactly one track; 8,464 sets hold fewer than 20, together 20 % of the tracks.
- 28.5 % of the tracks sit on model-computed sets.
- **The used count grows with statistics** [M], sets used after reading the files in this order:

  | files read | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | file | TTbar 1 | TTbar 2 | TTbar 3 | TTbar 5 | TTbar 7 | H→ττ 1 | H→ττ 2 | H→ττ 3 | TTbar 8 | H→ττ 4 | TTbar 9 | TTbar 10 | H→ττ 5 |
  | sets used so far | 4,252 | 5,824 | 6,866 | 7,641 | 8,282 | 8,497 | 8,692 | 8,909 | 9,330 | 9,465 | 9,845 | 10,183 | 10,270 |

  Of the sets used on the 5 validation and test files, 17.9 % were never used on the 8 training files; they hold
  2.5 % of those tracks.
- **It is bounded by the reachable count.** About a quarter of the 38,761 reachable keys are used at all on these
  files, and under a tenth carry 90 % of the tracks.

**Sub-patterns are the multiplier.**

![Tracks that miss a crossed surface](figures/coef_missing_clusters.svg)

*Files: `figures/coef_missing_clusters.{svg,png}`.*

- 78.8 % of the tracks have a kept cluster on every surface they cross; they use **3,570** sets [M].
- 12.6 % miss one crossed surface, 3.5 % two, 5.1 % three or more; they use 3,810, 2,131 and 2,182 sets.
- **6,700 of the 10,270 used sets are used only by tracks that miss at least one crossed surface** [M].
- A crossed surface ends up empty when its window holds no cluster (example 2), when no candidate scores 0.1 or more,
  or when the price rule leaves it out (a skip by choice, done by subtraction; section 4b).
- In the reachable list every subset of a key's crossable surfaces is a pattern (`export_cmssw.keys_of`). If each
  (|η|, pT, z0 class) combination stored only its largest pattern, 3,960 keys would remain [M, review].

---

## 9. What changes the count and what does not

| change | the reachable count | the used count | label |
|---|---|---|---|
| more statistics, another sample (pileup, displaced signals) | **unchanged** (no sample enters the enumeration) | rises toward the reachable count | M (growth in section 8) |
| a quantization scenario or an angle scenario | **unchanged**: the fit uses no angles and the key has no such field; each scenario gets its own table of the same keys with other values | about the same | R (`ALGORITHM.md` 9, 6a) |
| a retraining | moves a little: the z0 class edges are quantiles of the training tracks | moves a little | R (`fixchain.ZClass`) |
| another detector scenario | the key's definition stays; the list of reachable patterns follows the geometry | — | E |
| a finer field: \|η\| bins of 0.05, or 8 pT bins | about × 1.8-2 each | up | E (coarsening each by 2 today: 22,043 and 19,386) |
| a new field: disc sub-plane bits (in the code, off) | up to × 4 per disc in the pattern | up | R, E (`fu2c.DISC_BITS`) |
| a pT split at 20 GeV | about × 1.25 | up | E |
| more ladder groups (real alignment) | × 1.5 or more per barrel surface | up | R, E |
| a coarser key (recounted from the payload's list) | no z0 class 16,120; z0 class of 2 bits 26,045; no ladder bits 16,170; ladder bits on IL1 and IL2 only 32,430; \|η\| bins of 0.2 22,043; 2 pT bins 19,386 (all against 38,766) | down | M |

**The mechanism of the growth:** every refinement of the fit on record is an extra bit of the key, and the table
multiplies with each bit. The reachable count moves only when the binning or the geometry changes.

---

## 10. What it costs

**Board memory** [E on the counts; `ALGORITHM.md` 11, `FIX_PACKAGE.md` "Memory"]:
- a set at the largest pattern addressed (6 surfaces) is 442 eighteen-bit numbers: K, P and, for the 11 removal sets of
  the 27 combinations, (P_RR)⁻¹ and K_R·(P_RR)⁻¹; that is 111 words of 72 bits;
- an UltraRAM holds 4,096 sets deep, so a copy takes 111 UltraRAM per depth unit of 4,096 sets;
- the VP1802 placement keeps one copy per SLR, with 637 UltraRAM per SLR and 57-74 used by the cluster buffer and store.

| sets | which count | UltraRAM per copy | set number: ⌈log₂(sets)⌉ bits |
|---|---|---|---|
| 7,139 | an earlier run's sets | 222 | 13 |
| 7,543 | addressed in validation and test | 222 | 13 |
| 10,194 | the estimate | 333 | 14 |
| 11,963 | addressed on the 13 role files | 333 | 14 |
| 18,767 | 4,991 with the disc ones × 8: the basis of the 555 budget and of the 15-bit ruling | 555 | 15 |
| **38,761** | **reachable** | **1,110** | **16** |
| 539,968 | every combination | 14,652 | 20 |
| 8,192 | a fixed depth (option) | 222 | 13 |
| 16,384 | a fixed depth (option) | 444 | 14 |

The C++ reserves two more codes (no fit; out of range); 38,766 + 2 still fit 16 bits.

- At 38,761 sets neither placement fits: about 183-186 % of the worst VP1802 SLR with one copy per SLR, 179-183 % per
  SLR for the VU13P's copy split over two SLRs.
- Storing each set at its own size instead of the largest would need 44 % of the numbers [M, review].

**The output word's set number.**
- Its width is ⌈log₂(sets)⌉: 13 bits for the 7,139 (`OUTPUT_FORMAT.md` 1g), 15 bits by the ruling of 2026-11-26 (on
  the 18,767), 16 bits in the C++ (every reachable set plus two reserved codes). At 15 bits, 5,999 of the 38,766 sets in
  the payload encode as "out of range" [M, `CMSSW_CODE_REVIEW_FABLE.md`, material 6].
- **No consumer is named** (`OUTPUT_FORMAT.md` 1g calls it optional; its useful part would be the 10 correlations, for
  a vertex fit in the GTT). The track MVAs that use the set's variances run on the board and read the table directly.
- A receiver would need the table itself: 38,761 × 15 values, about 10 Mbit, reloaded whenever the table is rebuilt,
  one per scenario [E, review].
- A receiver could instead rebuild the key from the word: the pattern is in it, |η|, pT and z0 come from the fitted
  track, and the 4 ladder bits would have to be added. Then 12.1 % of the prompt test tracks land in another set, and
  for 20 % of those σ(d0) differs by more than 10 % [M, test files TTbar 9, 10, H→ττ 5].
- What it would point to is the set's model covariance, which is too small on the model-computed sets (section 6).

---

## 11. Open decisions: the options and their evidence

Neither decision blocks the CMSSW port: the C++ makes any set from the model (`CMSSW_PORT_PLAN.md` 2b, ruled).

**Decision 1: what the board's table holds.**

| option | sets on the board | evidence | cost | not yet known |
|---|---|---|---|---|
| every reachable key | 38,761, moving with each key change | the reference | about 1,110 UltraRAM per copy; does not fit one copy per SLR on the VP1802 [E] | a strict ceiling: 5 keys already lie outside |
| fixed depth, an address map filled offline | a budget: 8,192 or 16,384 | 8,192: 96.8 % of validation and test tracks on their own set; the 3.2 % mapped lose a median 2.2 % and at the 90 % point 12.5 % in σ; 0.43-0.47 % of all tracks lose more than 10 %, 0.03 % more than 50 %, 0.012 % have no stored set of their pattern. 4,096: 91.0 %, 1.7 % and 0.3 % [M, model calculation] | 222 UltraRAM per copy at 8,192, 444 at 16,384; the map 0.5-9 Mbit and one more read, +1-2 clocks [E, review] | the effect on the χ² choice among the 27 combinations, in the chain; the stored-key choice on another sample |
| a coarser key (drop the IL3 and IL4 ladder bits) | 32,430 | +0.3 % and +0.1 % in σ [M, model] | −16 % memory | — |
| a coarser key (\|η\| 0.2, 2 pT bins, or no z0 class) | 22,043 / 19,386 / 16,120 | each undoes a measured gain; the z0 class is the fix package's main gain | −43 to −58 % memory | — |
| merge sets equal within a tolerance | 34,864 at 1 % in σ, 15,710 at 10 % | the sets really differ [M, greedy merge] | an address map | — |
| parametrize K in pT (linear in 1/pT²) | about half | +0.7 % median, +1.5 % at the 90 % point in σ [M, model] | about twice the fit's multipliers [E] | DSPs bind before memory |
| solve the fit per track | none | −4 µm in the prompt z0 core, χ² tail share 18 → 11 % [R] | 1,500-2,900 DSPs per pipeline, 0.5-1.0 µs [E] | — |

How the fixed-depth table would work [R, `COEFFICIENT_SET_DESIGN_REVIEW.md` section 3]:
- offline, all reachable sets are made from the model as today;
- the most-used keys of a reference sample get their own entry; every other reachable key is mapped to the stored set
  of the same pattern that loses least for it; a key outside the map uses a default entry of its pattern;
- on the board the key addresses the map and the map addresses the table, so the depth never changes; a new key bit
  changes only the map;
- CMSSW can run either the complete model or the same map, so the difference stays measurable.

![Fixed-depth table](figures/coef_fixed_depth.svg)

*Model calculation on the 72,567 kept keys of the 5 validation and test files; stored keys = the most-used kept keys of
the 8 training files. Files: `figures/coef_fixed_depth.{svg,png}`.*

**Decision 2: the word's set number** (192-bit word, now 15 bits).

| option | bits | evidence | not yet known |
|---|---|---|---|
| remove it | 0 (18 reserved) | no consumer named; the five predicted widths are in the word already | — |
| an 8-bit correlation class | 8 | 171 classes reproduce every set's 10 correlation coefficients within 0.1 (584 within 0.05) [M, review]; with the five widths a receiver has a full covariance from 256 × 10 numbers | a consumer |
| the index of a fixed-depth table | 13 (8,192) or 14 (16,384), if the two reserved codes sit inside the depth | the width is fixed by the depth | needs decision 1 |
| an index of every reachable key | 16 | numbers today's list | a new key bit (for example disc sub-planes) would pass 65,536 [E] |

**Measurements that would inform both** (none run): the fixed-depth table in the Python chain at 4,096, 8,192 and
16,384 on the validation files (the five decision columns, the share of changed combinations, the IL3 barrel-end
share); the stored-key choice on a wider reference sample; the network's five widths against the set's variances on
the same tracks.

---

## 12. Disagreements and corrections

- **`ALGORITHM.md`, corrected today** (dated note at its top): 6b and appendix C.4 called 18,767 an upper bound; the
  memory table of section 11 lacked the reachable count. Corrected; 6b and C.4 point here.
- **Not corrected (other documents, not mine to edit):**
  - `OUTPUT_FORMAT.md`, the header note of 2026-11-26: "a complete table is estimated at 10,194-18,767". The 10,194
    estimates what such files would address, and 18,767 is not a bound; the complete table is 38,761 reachable keys.
  - `CMSSW_PORT_PLAN.md` 2b: "about twice the 18,767-set bound the memory estimates used". The number is right, the
    word "bound" is not.
  - `FIX_PACKAGE.md` "Memory": "every set: today's 4,991 sets × 2^bits". It is a sample count multiplied, not every set.
- **The 539,968** counts patterns with at most two outer surfaces (175 patterns). Every 8-bit pattern would give
  1,019,200 [recounted here]. The restriction is geometric (`ALGORITHM.md` section 2: at most two crossed outer
  surfaces), so 539,968 is the right ceiling of today's key.
- **`fu3.DISC_Z`** holds the nominal disc |z| (25.65 … 52.97 cm); the final line's model-computed sets use the
  training clusters' mean |z| (`fixchain.ZFull`, `zdisc`). The code followed is the final line's.
- **Pull cores:** the 1/R pull core is 0.89 on sets from training tracks and 1.03 on model-computed sets with every
  kept cluster own; "1.1-1.2 against 1.0" holds for d0, z0, φ0 and tan λ.
- **The 7,139** was counted on an earlier chain's runs over TTbar 8, 9 and 10 with several cluster choices (a key
  without the z0 class), not on the 5 validation and test files of the final configuration.
- **The fixed-depth loss at 8,192:** 0.43 % of all tracks lose more than 10 % in σ in the review, 0.47 % in this
  recount, with the same method. The two choose differently among equally used keys at the depth's edge (ties in the
  training-file counts); every other number agrees to the digits shown.
- **The C++ construction time** ("under 0.5 s"): reported, not found in a log (section 5).

---

## Sources

- `ALGORITHM.md` 6a-6d, 11 ("Coefficient memory"), appendix C.4; `COEFFICIENT_SET_DESIGN_REVIEW.md` and its scripts
  and results in `/Volumes/WDMac/smartpixels_scratch/coef_design_review/`; `OUTPUT_FORMAT.md` 1g; `FIX_PACKAGE.md`
  "Memory"; `CMSSW_PORT_PLAN.md` 2b; `PORT_LOG.md` (exporter counts, the invalid-set rule); `TRAINING_STUDY.md`
  l.531-537.
- Code: `scratch_local/br_gbl_fixes/fixchain.py` (line "port"; `with_code`, `ZClass`, `ZFull.make`, `ZCov`,
  `set_valid`); `scratch_local/br_gbl_port/export_cmssw.py` (`cells`, `keys_of`, `sets_of`); `fu2.py`, `fu2b.py`,
  `fu2c.py`, `fu3.py`, `fitc.py`, `drb.py` in `ngtagger-train-brgbl/eval_refitq/br_gbl/`; the C++
  `L1Trigger/Phase3SmartPixels/src/SmartPixelsBRGBLModel.cc` at 60495dc (read only).
- Data: the payload `/Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1/`; the port line's outputs
  `/Volumes/WDMac/smartpixels_scratch/br_gbl_port/chain/AAAA_none_rkmx_out_d3_n50c_port/` (13 role files; TTbar 4, 6
  and H→ττ 7, 8 never opened).

## Files and how to remake them

- `/Volumes/WDMac/smartpixels_scratch/coef_tables_explainer/extract_model.py` (the study's environment, through the
  lane): the training-track count of every key and the three examples with the per-track model → `model_examples.json`
  (the first run's example 3 is kept as `model_examples_rule1.json`).
- `doc-archive/seedless-refit-slides/cache/make_cache_coeftables.py` (the deck's environment, through the lane):
  occupancy, sub-patterns, pulls, the fixed-depth calculation, recounts → `cache/coeftables_*`.
- `doc-archive/seedless-refit-slides/coef_doc_figures.py`: the figures of this document (`figures/coef_*.{svg,png}`),
  with the functions chapter 10 uses (`deck/coef_figures.py`).
