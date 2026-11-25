# BR-GBL fit model: independent physics review

Detector scenario AAAA; input tracks `_OT` (outer-tracker L1 tracks); output tracks `_BRGBL`. Written 2026-11-25 by
an independent reviewer (tracking), who did not build the chain. Every statement below was checked against the code
or measured on the test files (TTbar 9, 10 and H→ττ 5) unless marked otherwise. Diagnostic code:
`~/smartpixels/scratch_local/fit_review/` (scripts `r01`-`r12`); outputs: `/Volumes/WDMac/smartpixels_scratch/fit_review/`.
Nothing in the chain was retrained or rebuilt; truth (the simulated particle and its helix) is used only to evaluate
and diagnose.

**Labels used below.** **[established]** means measured here with the stated errors, or read off the code.
**[suspected]** means a reasoned expectation that I did not measure.

---

## Summary (answer first)

**The IL3 barrel-end symptom is caused by the coefficient sets, not by the measurement error.** [established]
- At |η| 1.6-2.0, 83 % of the tracks with IL3 in the final fit use a *model-computed* coefficient set (a set computed
  from the fit model at the centre of its bin, used where fewer than 20 training tracks fill the bin).
- `fu3.FullTable.make` computes these sets for a track with **z0 = 0**. A track with z0 = 0 at that |η| does not
  reach IL3 inside the barrel: it reaches r = 10.2-10.8 cm at |z| = 25-37 cm. The real tracks that cross IL3 there
  have z0 × sign(η) between −11 and −6 cm (10 % and 90 % points). In the z0 = 0 geometry:
  - the ID1 cluster sits at r = 7.5-10.3 cm, inside or between the IL3 ladders. For a track that does cross IL3 it
    must sit beyond 12 cm.
  - the IL2 material is skipped above |η| ≈ 1.9.
- The test: the same clusters, the same prior, errors and material, and the same 27-combination choice. IL3 is left
  out on **53.6 ± 3.6 %** of the 192 tracks with the fixed table (93 % of them own clusters, as reported) and on
  **5.7 ± 1.7 %** with coefficients computed per track. The median removal χ² of IL3 is 157 with the table, 2.6 per
  track, and 4.8 for a model-computed set made at the track's own z0.
- The 5 µm floor on the IL3 z error plays no part: the per-track coefficients use the same floor. Scattering
  dominates the IL3 z residual there; it is 260-280 µm.

**The 39 % of IL3 crossings without an own cluster are tracks that miss the sensors.** [established] This is not an
inefficiency.
- The crossing rule takes |z| < 20.5 cm at the nominal radius 10.33 cm. The modules end at |z| = 20.07 cm: the
  material payload says so, and so does the largest |z| of any own cluster. Half the clusters also sit on outer
  ladders at r = 10.70-11.32 cm.
- At tan λ ≈ 2.9, the 0.4 cm step from the nominal radius to the outer ladder is 1.2 cm in z. So for half of the azimuth the
  edge of the layer is at |z| ≈ 18.9 cm at the nominal radius.
- Of the 297 crossings counted by the rule:
  - 23 ± 2 % pass beyond |z| = 20.07 cm on the true helix, and 87 % of these have no own cluster;
  - 30 % lie at 19.0-20.07 cm, and 53 % of these have none;
  - the 47 % below 19 cm have the normal 8 ± 2 %.

**Beyond IL3, the fixed table costs resolution in the forward region, because z0 is not in its key.** [established]
- For the same clusters and choice rule, per-track coefficients against the table give:
  - prompt z0 core: 90.5 → 85.5 µm in all (**−5.0 ± 0.5 µm**), −8.3 ± 0.9 µm at |η| 1.2-2.0, and **−38 ± 4 µm at
    |η| ≥ 2.0** (326 → 289 µm);
  - prompt d0 core at |η| ≥ 2.0: 70 → 58 µm (−12.1 ± 0.8 µm);
  - the central barrel: unchanged (−0.3 ± 0.2 µm in z0).
- The cause: a disc's crossing radius is (z_disc − z0) / tan λ, so for one |η| bin it moves by about 1 cm per 4 cm of
  z0. The table averages its coefficients over that spread.
- On the fits with only own clusters and a disc at |η| 1.2-2.4, the share with χ² probability below 0.001 is:
  - 16.2 % with the table;
  - 9.6 % with sets made at the track's own z0;
  - 6.4 % with per-track coefficients.
- **Fix:** add a z0 class (2 bits) to the key, and make the model-computed sets at the class centre. This costs table
  memory and no clocks.

**The χ² is heavy-tailed even with correct clusters and per-track coefficients, so the price of 100 and the threshold
of 25 are tail cuts, not Gaussian quantiles.** [established]
- Per-track model, true own clusters:
  - 8.6 % of tracks have χ² probability below 0.001;
  - 2.6-9.4 % of own clusters have removal χ² above 25, and 1.2-7.8 % above 100 (per surface and |η|).
- In typically half of the removals above 100 (29-69 % per surface and |η|), the large value comes from **another**
  cluster of the same fit, which lies more than 4σ from the true helix. The cluster itself is that far off in
  21-51 %. The OT track is more than 4σ off its prior in at most 8 %, except two small bins with 18-21 %.
- 9.6 % of matched tracks carry at least one own cluster more than 4σ from the true helix. "Own cluster" therefore
  does not mean "good measurement", and the share of own clusters among the left-out ones is a misleading figure of
  merit.

**The measurement errors and the scattering are mis-scaled; fixing them makes the χ² honest but does not move the
resolution.** [established]
- The extraction "core width² minus the mean modelled scattering variance" (`fu2.py` 284) is negative in most bins:
  - the r-φ error sits at the 5 µm floor in 41 of 56 (surface, |η| bin) values, and the z error in 17 of 56;
  - the z error sits at the floor on IL3 and IL4 at |η| 0.4-1.2, among other places.
- Above 10 GeV the floor is too small for barrel z on IL3 and IL4 (pull cores 1.3-1.5) and too large for IL1 r-φ
  (pull cores 0.6-0.8).
- A regression of core width² on the modelled scattering variance across pT bins gives physical values where the bins
  reach high pT:
  - barrel: r-φ 2-5 µm; z 11-14 µm at |η| 0.4-1.6 and 21-24 µm at |η| < 0.4;
  - discs: 2-7 µm and 7-21 µm.
- These agree with IL1, where nothing but the beam pipe scatters, and with the CPE errors in the nano (r-φ 3.0 µm;
  z 12.5-21 µm).
- Scattering is low by about 7 % in σ: the fitted variance scale is 1.15. Half of that comes from taking Highland's
  log term per thin plane; with the log term on the material crossed so far, the scale is 1.07.
- With both fixed (per-track coefficients, the cumulative log term, the regressed errors):
  - the pull cores come to 0.95-1.1 where they were 0.6-1.4;
  - prompt z0 moves by −0.2 ± 0.2 µm, prompt d0 by −0.16 ± 0.07 µm, and IL3 at the barrel end is left out on
    4.2-5.2 % instead of 5.7 %.
  - What these fixes change is the χ² scale, and through it the price and the outer check.

**Several own clusters on one surface: on discs they are module overlaps.** [established]
- They are two genuine measurements, 0.55-1.8 cm apart in z on different sub-planes. When both are on the track they
  agree in r-φ to 7-8 µm.
- In the barrel only 15-20 % of the pairs have both clusters within 1 mm (r-φ) and 3 mm (z) of the true helix. Those
  that do sit on overlapping inner and outer ladders and agree to 6-7 µm. The rest are second clusters off the track:
  - same module, 0.2-0.6 mm from the first: delta rays or split clusters;
  - or both far off: tracks the true helix does not describe.

**Smaller items:**
- **Disc crossing rule** [established]: it drops tracks at r 16-16.5 cm, which have an own cluster on 67-93 % of
  crossings.
- **Model-computed disc sets** [established]: they place every disc cluster on the third of the four sub-planes. The
  sub-plane mean is 0.4 cm closer to the interaction point.
- **Linearization about the OT helix** [established]: it is exact for barrel z and accurate in r-φ.
  - On discs the radial difference Δr at the cluster's z is not linear in tan λ: 3-4 % of disc coordinates carry more
    than 30 µm of second-order error (2-3 % above 10 GeV).
  - Taking the disc difference in z at the cluster's radius makes it linear in z0 and tan λ, and it needs no division.
- **The OT prior** [established]:
  - the form A + B / pT² per |η| bin is right for the Gaussian core;
  - it is about 14 % too wide because the robust covariance divides by 0.6535 where 0.8487 is the consistency factor
    of a 5-dimensional Gaussian trimmed at 90 % (`fu2.py` 166);
  - 1.5-3 % of tracks lie beyond 5σ;
  - the per-track covariance carries information mostly in its upper quartile;
  - the gains are being measured in `OT_COVARIANCE_BITS.md`, not here.

**What to do first** (none of these adds clocks):
1. the z0 class in the coefficient key, with model-computed sets at the class centre;
2. the crossing rule against the real module ends and ladder radii;
3. the disc difference taken in z at the cluster's radius (linear, one division fewer);
4. the measurement errors by regression, the cumulative Highland log term, and the prior's factor 0.8487;
5. then retune the price and the outer-check threshold on validation, because all of these change the χ² scale.

---

## Terms (each in one sentence)

- **True helix:** the helix of the simulated particle's parameters at the point of closest approach. It ignores
  scattering, so an own cluster's difference against it is its measurement error plus the scattering displacement.
- **Pull:** a difference divided by the model's σ for it (measurement error and modelled scattering in quadrature).
  The **pull core** is half of its 16-84 % interval, 1.0 when the model is right in the core.
- **Removal χ²:** the drop in a fit's χ² when one surface's 2 coordinates are removed. With correct Gaussian errors it
  follows a χ² with 2 degrees of freedom, so P(> 25) = 4 × 10⁻⁶ and P(> 100) ≈ 0.
- **Per-track coefficients:** K and P computed by the same model (`fu2.Model._estimate`) for the track's own pT,
  |η|, z0, cluster radii and z, instead of being looked up. It is the reference that isolates the table.
- **Model-computed set:** a coefficient set that `fu3.FullTable.make` computes from the model at the centre of its bin
  when fewer than 20 training tracks fill the bin.
- **Sub-plane:** one of the four |z| positions of the modules of one disc.

**Samples and errors.** Test files, matched tracks. Errors:
- shares: binomial;
- widths: 200 bootstrap draws over tracks (not over events; at about 300 tracks per event the difference is small for
  paired differences);
- medians and cores: the Gaussian rules 1.25 c / √n and 0.75 c / √n.

---

## Findings, ranked by expected impact

### 1. The coefficient sets ignore z0: the IL3 barrel-end skips and a forward resolution loss

**What.** [established]
- The set key is (|η| bin of 0.1, pT bin, surface pattern, ladder bits) (`fu2b.Table.keys`, `fu2b.py` 34-37;
  `fu2c.with_code` 49-57).
- **(a) Sets from training tracks** average K and P over tracks whose disc crossing radii differ with z0. In one |η|
  bin a disc's crossing radius r = (z_disc − z0) / tan λ moves by Δz0 / tan λ, about 1 cm for 4 cm of z0.
- **(b) Model-computed sets** are made for z0 = 0 (`fu3.py` 50: the helix `[0, 0, q·0.0114/pT, 0, tan λ]`; barrel z
  from z0 = 0 at 56; disc radii from z0 = 0 at 59-61).

**Evidence: IL3 at |η| 1.6-2.0.** The 192 test tracks with IL3 in the outer pair (`r03`, `r05`, `r06`). The chain's
own clusters, prior, errors, material and 27-combination choice at price 100; only the coefficients differ.

| coefficients | IL3 left out | own share of those left out | median removal χ² of IL3 | removal χ² > 100 |
|---|---|---|---|---|
| fixed table, as built | 53.6 ± 3.6 % | 93 % | 157 | 58 % |
| a model set made at z0 = 0, for every track | — | — | 228 | 72 % |
| a model set made at the track's own z0 | — | — | 4.8 | 9.4 % |
| the same, also at the track's own \|η\| | — | — | 3.7 | 9.4 % |
| per track | 5.7 ± 1.7 % | 55 % | 2.6 | 8.9 % |

- The reproduction is exact: my fixed-table fit equals the stored one to 6 × 10⁻⁸ in χ². On the 83 % of tracks that
  sit on model-computed sets, the z0 = 0 set gives the table's value bit for bit (median 211.7 in both).
- The OT z0 × sign(η) of these tracks is −10.7 / −7.5 / −5.9 cm at its 10 / 50 / 90 % points, so they cross IL3 only
  because they start far from z = 0.
- The 16 % on training-track sets already do better (median removal χ² 8.7, 6 % above 100), which is still worse than
  per track.
- When IL3 is left out with the table, it brings z0 closer to the truth in 40 % of cases. With per-track coefficients
  the few left-out ones bring it closer in 73 %.
- At |η| 1.2-1.6 the effect is smaller but present: the z0 = 0 set doubles the share of removal χ² above 25 (22 %
  against 10.6 % at the track's z0; 947 tracks).

**Evidence: the forward region in general** (`r05`, same clusters and choice, table against per track).

| region | prompt z0 core, table → per track | difference | prompt d0 core, table → per track | difference |
|---|---|---|---|---|
| all \|η\| | 90.5 → 85.5 µm | −5.0 ± 0.5 µm | 37.7 → 35.5 µm | −2.2 ± 0.2 µm |
| \|η\| < 1.2 | 44.5 → 44.3 µm | −0.3 ± 0.2 µm | 26.2 → 26.1 µm | −0.15 ± 0.07 µm |
| \|η\| 1.2-2.0 | 122.5 → 114.2 µm | −8.3 ± 0.9 µm | 45.4 → 42.5 µm | −2.9 ± 0.3 µm |
| \|η\| ≥ 2.0 | 326 → 289 µm | −38 ± 4 µm | 70.1 → 58.0 µm | −12.1 ± 0.8 µm |

- The 95 % width of prompt z0 drops from 813 to 704 µm (−109 ± 13 µm).
- Displaced and b/c-daughter d0 move within their errors (b/c d0 −0.9 ± 0.5 µm).
- On the base fits with only own clusters and at least one disc (|η| 1.2-2.4, 2,500 tracks, `r06`), the share with χ²
  probability below 0.001 is:
  - 16.2 % with the table (14.3 % on training-track sets alone);
  - 19.2 % with z0 = 0 model sets everywhere;
  - 9.6 % with model sets at the track's own z0;
  - 6.4 % per track.
- **About two thirds of the table's excess over per-track coefficients is z0.** The rest is pT inside the bin, the
  disc sub-plane z and the ladder radius spread (findings 9 and 10).
- The removal-χ² outlier rate of true own clusters shows the same pattern (`r02`). Above 25:

  | surface, \|η\| | table | per track |
  |---|---|---|
  | IL2, 1.6-2.0 | 16.0 % | 7.9 % |
  | ID1, 1.6-2.0 | 13.4 % | 6.1 % |
  | IL1, 2.0-2.4 | 11.8 % | 6.9 % |
  | central barrel (for example IL3, 0.4-0.8) | 3.6 % | 3.7 % |

**Physical consequence.**
- The linear model fits a track with the wrong lever arms:
  - In the z0 = 0 geometry the IL3 point sits at |z| = 25-37 cm, beyond the barrel. The ID1 point sits at
    r = 7.5-10.3 cm, inside or between the two IL3 ladders, where a track that does cross IL3 inside the barrel must
    reach ID1 beyond 12 cm. So the IL3 position predicted from IL1, IL2 and ID1 is wrong by far more than its error.
  - Above |η| ≈ 1.9 the IL2 module material lies at |z| > 20.07 cm for z0 = 0, so `Material.kinks` (`fu2.py` 115)
    drops it, while the real track crosses it.
- The own IL3 cluster then looks like a 10σ outlier, and dropping it loses a real measurement. Hence "closer to the
  truth in only 38-40 %".

**Fix.**
1. Make the model-computed sets at the key's z0 (`fu3.FullTable.make`). This is offline only.
2. Add a z0 class to the key: 2 bits, for example z0 × sign(η) in (< −6, −6 to −2, −2 to 2, > 2 cm); the boundaries
   are to be set on validation. Restricting it to patterns with a disc or a barrel cluster at |z| > 15 cm limits the
   table growth.
   - **Hardware:** two comparators on the OT z0, in parallel with the existing key computation. It adds **no
     clocks**. Table memory grows up to 4× for the affected patterns.
   - An equivalent alternative is to key forward patterns on the crossing radius at ID1 instead of |η|.
3. Test: rebuild the table with the z0 class and compare with the per-track line above. The per-track line is the
   ceiling: −5 µm in prompt z0 in all, −38 µm at |η| ≥ 2.

### 2. The barrel crossing rule counts tracks that miss the sensors; the disc rule drops tracks that hit them

**What.** [established]
- Barrel: |z| < 20.5 cm at the nominal radii 2.85, 5.95, 10.33, 14.50 cm (`window_occupancy.py` 41-42, 85).
- Disc: radius 3-16 cm at the nominal |z| 25.65, 32.65, 41.57, 52.97 cm (43-44, 86-89).

**Evidence** (`r04`, `r07`, nano of the test files; the true helix is used for diagnosis).
- **The barrel modules end at |z| = 20.07 cm** (19.94 cm on IL1): that is the largest own-cluster |z| on every layer,
  and the material payload's `half_z`.
- **The cluster radii form two groups.** The inner ladders are tight (r.m.s. 0.02-0.04 cm). The outer ladders are
  broad (r.m.s. 0.10-0.13 cm) and reach 3.82, 6.93, 11.32 and 15.48 cm on IL1-IL4 (99.9 % points).
  - The broad group is the module tilt: the radius changes across the module.
  - At tan λ ≈ 2.9 the outer-ladder radius (≈ 10.75 cm against 10.33) moves the crossing 1.2 cm outward in z.
- **Own-cluster presence against the true helix's |z| at the nominal radius:**

  | IL3 | 18-19 cm | 19-19.5 | 19.5-20.0 | 20.0-20.25 | 20.25-20.5 | > 20.5 |
  |---|---|---|---|---|---|---|
  | \|η\| < 1.2 | 97 ± 1 % | 87 ± 3 % | 55 ± 5 % | 36 ± 7 % | 3 ± 3 % | 0 % |
  | \|η\| 1.6-2.0 | 86 ± 5 % | 49 ± 8 % | 38 ± 8 % | 52 ± 10 % | 7 ± 4 % | 0 % |

- **The 297 IL3 crossings at |η| 1.6-2.0 counted by the rule:**
  - 39.1 ± 2.8 % have no own cluster;
  - 22.6 ± 2.4 % pass beyond |z| = 20.07 cm on the true helix, and 87 % of these have no own cluster;
  - 30 % lie at 19.0-20.07 cm, and 53 % of these have none;
  - the rest have the normal 7.8 ± 2.3 %.
  - The OT helix is not to blame: its z at the layer is within 1.7 mm of the true helix (median).
  - The same holds at IL4 at |η| 1.2-1.6 (27 % without, 4 % below 19 cm) and IL1 at |η| > 2 (efficiency 49 % already
    at 18-19 cm).
- **Discs.** Own-cluster presence by the true radius at the nominal z:
  - 16-16.5 cm: 93 % (ID1), 87 % (ID2), 73 % (ID3), 68 % (ID4);
  - 16.5-20 cm: 6-11 %.
  - The rule excludes all of these.
  - The cluster radii reach 16.07 cm at the actual sub-plane z, and the material payload's disc extent is 3.1-16.09 cm.

**Consequence.**
- Barrel: phantom crossings. They inflate the "crossed, nothing kept" counts, the empty-surface reasons in the output
  word, the crossed flags the track MVAs see, and the window and occupancy statistics. The final fit and the rankers
  just see no cluster, so this does not hurt resolution directly.
- The 39 % is an acceptance artefact, not a SmartPixels inefficiency. [established]
- Discs: the 16-16.5 cm band is never searched. It would add 2-3 % (ID1, ID2) and 4-6 % (ID3, ID4) to the counted
  crossings, with own clusters on 67-93 % of them. Their own clusters are lost to the pairs, exactly where the
  barrel-disc transition has few surfaces. [established for the count; the resolution effect is not measured]

**Fix.** [no clocks]
- Barrel: evaluate the helix z at the outer-ladder radius (one multiply-add, z(r_out) = z(r_nom) + Δr · tan λ for the
  prompt case) and require |z| < the layer's half-length (19.94 / 20.07 / 20.07 / 20.07 cm). Accept if either ladder
  radius is inside. That is one DSP per barrel surface in parallel.
- Discs: use r < 16.5 cm, or the module extent at the actual sub-plane.

### 3. Heavy tails: "own" is not "good", and the removal χ² of one surface is driven by outliers elsewhere

**What.** [established] The χ² is not χ²-distributed even with true own clusters and per-track coefficients (`r02`,
`r08`):
- 8.6 % of tracks have χ² probability below 0.001 (expected 0.1 %). The median χ² per coordinate is 0.75: the core is
  slightly over-covered.
- The removal χ² of true own clusters is above 25 for 2-4 % in the central barrel and up to 6-9 % in the forward
  region, and above 100 for about 1-4 % (7.8 % for IL3 at |η| 1.6-2.0). The binomial errors are 0.1-0.3 % on bins of
  several thousand clusters.
- 9.6 % of matched tracks carry at least one own cluster more than 4σ from the true helix. 3.0 % of OT tracks lie
  more than 4σ from their prior in some parameter.
- **Where a true own cluster has removal χ² above 100,** the cause is:
  - another cluster of the same fit beyond 4σ: 29-69 % (typically half);
  - the cluster itself beyond 4σ: 21-51 %;
  - the OT track beyond 4σ: 0-8 % (18-21 % in two small bins);
  - none of these: 0-29 %.

**Consequence.**
- The price of 100 per left-out surface acts as an outlier cap, like the cap in a robust M-estimator. It is set on
  the tails, not on a Gaussian quantile. With normalized Gaussian errors, 100 would almost never fire and 25 would be a
  5σ cut.
- The outer check's "larger removal χ² of two" is the right form for one outlier (it removes the worse of the pair).
  But a single-surface removal χ² is contaminated by an outlier on another surface ("swamping"). For example, a good
  IL3 cluster looks bad because an outlying IL1 cluster pulls the fit.
- Counting "own clusters left out" as a loss is misleading. About 2 % of own clusters are genuine outliers (my
  estimate from 9.6 % of tracks with 4-5 clusters each), and leaving those out is right.

**Fix or test.**
- Evaluate choices with "own and within 4σ of the true helix" as the label, not "own".
- After findings 1, 4 and 5 the χ² scale changes. Re-tune the price and the 25 on validation; do not keep the old
  values.
- [suspected] A two-component error model (a core plus a wide tail of 2-5 % weight) would give a principled price.
- No hardware change: the price and threshold are constants.

### 4. The measurement-error model: floors by construction

**What.** [established]
- `fu2.Model.fit_noise` (`fu2.py` 261-285) sets σ² = (core width of the own-cluster differences against the true
  helix)² − (mean modelled scattering variance), over pT > 4 GeV, with a 5 µm floor (284).
- Two defects:
  - the core width of a mixture of widths is not the square root of the mean variance;
  - where scattering dominates, the difference of two large numbers is noise.
- The result: 41 of 56 r-φ values and 17 of 56 z values sit at the floor (`r01`).

**Evidence.**
- The scattering-free reference is IL1, where only the beam pipe scatters. Above 10 GeV its differences against the
  true helix have:
  - r-φ core 3.0-3.9 µm (pull cores 0.61-0.79 ± 0.04 against the 5 µm floor);
  - z core 11.7-26.1 µm (pulls 0.94-1.08, right).
- The CPE errors in the nano (median `sigX` 3.0 µm, `sigY` 12.5-21 µm) agree.
- Above 10 GeV the IL3 and IL4 z pull cores are 1.32-1.46 (± 0.06-0.08) at |η| 0.4-1.2, where the z error sits at
  the floor. The real error there is about 11-14 µm, as on IL1.
- A regression of core² = σ² + k × (mean scattering variance) in 8 pT bins, with k held fixed (`r10`, training
  files), gives σ in r-φ 2-5 µm and in z 11-24 µm on the barrel, and 2-7 µm and 7-21 µm on the discs. That holds
  where the bins reach high pT. Where scattering dominates at every pT in the sample (IL3 at |η| 1.6-2.0, the outer
  discs at low |η|) σ cannot be found from residuals at all, and does not matter there.

**Consequence.**
- At high pT, barrel z on IL3 and IL4 is over-weighted by about 2× in the χ², and IL1 r-φ, the d0-defining
  coordinate, is under-weighted by about 2×.
- In principle both bias the χ²-based choices (the price and the outer check) toward dropping outer barrel clusters
  of fast tracks. The test below finds that effect small (IL3 left out below |η| 1.6: 1.28 % → 1.26 %).
- **A test of the fix, per track** (`r10`, `r11`; the regressed errors with the cumulative Highland term of finding 5,
  at scale 1 and at 1.07).
  - Measurement errors are fitted on the training files, as the chain does; the evaluation uses the test files.
  - The pull cores become:
    - IL1 r-φ above 10 GeV: 0.72 → 0.95;
    - IL3 and IL4 z above 10 GeV: 1.19-1.40 → 0.99-1.18;
    - IL3, ID3 and ID4 at pT 2-3 GeV: 1.05-1.17 → 0.99-1.09.
  - The share of truth fits with χ² probability below 0.001 changes only from 8.6 % to 7.9-8.2 %. Those tails are
    outliers (finding 3), not normalization.
  - **Resolution does not move** [established]:
    - prompt z0 −0.2 ± 0.2 µm, prompt d0 −0.16 ± 0.07 µm, b/c d0 −0.2 ± 0.3 µm in all;
    - displaced d0 +6 ± 8 µm;
    - at |η| ≥ 2.0, prompt z0 +0.8 ± 1.5 µm.
  - IL3 at the barrel end is left out on 4.2-5.2 % instead of 5.7 % (8-10 of 192 tracks against 11).
  - The linear estimator is insensitive to moderate mis-weighting. What these errors control is the χ² scale, and so
    the meaning of the price and of the outer check's threshold.

**Long, shallow clusters at the barrel ends, and the discs.** [established]
- IL1 at |η| 1.6-2.4 is the clean test, because almost nothing scatters before it. Its clusters grow from 2 pixels
  in z at |z| < 5 cm to 7-8 pixels at |z| > 15 cm.
  - Above 4 GeV the z core is 15.6-19.4 µm, and the per-|η| error describes it (pull cores 1.01-1.05).
  - The tails grow with cluster length: 4.5-8.5 % of differences lie beyond 5 core widths at |η| > 1.6, against
    0.3 % at |η| < 0.4.
  - So the model is right in the core, and long clusters add outliers (finding 3).
- At the very module end (|z| > 19.5 cm) the samples are small (33-96 clusters per ladder group above 4 GeV). They
  hint at z offsets of 20-30 µm on IL4 (+29 ± 14 µm and −25 ± 18 µm) that are not significant. I do not claim an edge
  effect.
- Disc pull cores are 1.0-1.2 in the core. The disc errors share the floor problem in a few bins only.

**Fix.** [offline only; no hardware change]
- Fit σ and the scattering scale together (or σ at a fixed, physically calibrated scale) from the pT dependence.
- Take the scattering-free IL1 value at the same |η|, or the CPE expectation, where the regression has no high-pT
  lever arm.
- Drop the 5 µm floor in favour of these.
- The binning per |η| is the right proxy for cluster length. The board does not need the cluster size.

### 5. The scattering model is low by about 7 % in σ

**What.** [established] `fu2.Material.kinks` applies Highland per plane: θ = 13.6 MeV / p × √X × (1 + 0.038 ln X)
with each plane's own X (`fu2.py` 118-119). For thin planes (X = 0.003-0.06) the log term is 0.78-0.89 instead of
about 0.92 for the material crossed so far.

**Evidence** (`r02`, `r10`).
- Where scattering dominates (pT 2-3 GeV), the pull cores on IL3 and IL4 are 1.05-1.11 and on ID3 and ID4 are
  1.09-1.18. Each comes from 1,000-5,000 own clusters, with errors of about ± 0.01-0.02.
- The regressed variance scale is 1.146 (quartiles 1.10-1.19 over the dominated bins).
- With the log term on the cumulative thickness along the track (each plane gets the increment θ²(X up to and
  including it) − θ²(X before it)), the scale drops to 1.07 (1.03-1.11).
- The disc material scale 2.67 in the payload is a separate calibration that I did not question.

**Consequence.** χ² inflation of 10-35 % for slow tracks, and slight under-weighting of the inner surfaces relative
to the prior.

**Fix.** [offline; no hardware] The cumulative log term, plus a single fitted scale near 1.07. Prefer a scale fitted
per material region only if the payload is known to be wrong there.

### 6. Linearization about the OT helix: the disc radial difference

**What.** [established] All fit differences are taken against the OT helix and linearized there (`fu2.jac`, finite
differences at the OT parameters). On discs v = r_cluster − r_helix(z_cluster), and r_helix = (z − z0) / tan λ
(times a curvature factor) is not linear in tan λ or z0.

**Evidence** (`r09`; δ = h(true) − h(OT) − (linear term), at the chain's clusters).
- Barrel z: exactly linear (|δ| < 0.6 µm at 99 %).
- r-φ on all surfaces: median below 0.1 µm. 1-2 % lie above 10 µm in the forward region at low pT, on IL1 most
  (1.9 % at |η| > 2). [suspected] It comes from the d0 term, since d0 / r is not small at IL1 for the forward OT
  track's d0 error.
- **Disc v:** median 1.3-1.9 µm, 90 % point 8-14 µm, 99 % point 110-370 µm; 8-15 % of disc coordinates above 10 µm
  and 3-4 % above 30 µm (2-3 % above 30 µm above 10 GeV).

**Consequence.** For OT tracks with tan λ errors in the tail, the disc radial differences carry a second-order
offset comparable to or larger than their error (13-30 µm at high pT). That adds to the χ² tail and the skip rate on
discs. [suspected size: a part of the forward χ² excess that remains per track]

**Fix.** [established to be linear; the gain is not measured]
- On discs use the z difference at the cluster's radius, v′ = z_cluster − z_helix(r_cluster) = z_cluster − z0 −
  tan λ · s(r). It is exactly linear in z0 and tan λ, like the barrel. Its error is |tan λ| × σ_r, per |η| bin.
- It needs no 1/tan λ, so it is one division fewer in the projection.

### 7. Several own clusters on one surface

**Discs: module overlaps, two genuine measurements.** [established] (`r04`, `r07`, `r12`)
- 47-54 % of the (track, disc) crossings with an own cluster have two or more; the slot study's 44 % and 35 % are
  after the slot cut.
- 91-93 % of the pairs are on different modules, on different sub-planes (|Δz| 0.55 / 0.70 / 1.8 cm at 10 / 50 / 90 %),
  and 53-62 % on different rings.
- 60-83 % of the pairs have both clusters on the track.
- When both are on the track they agree in r-φ to 7-8 µm and in radius to 16-20 µm (median differences). That is the
  measurement error alone, since the scattering between two sub-planes is tiny.
- The 7-9 % same-module pairs differ by about 0.2 mm (delta rays or split clusters).

**Barrel: mostly not on the track.** [established for the numbers; the interpretation of the "both off" pairs is
suspected]
- 4.5-7.6 % of crossings with an own cluster have two or more.
- Only 15-20 % of the pairs have both within 1 mm in r-φ and 3 mm in z of the true helix. Those are inner-outer
  ladder overlaps (|Δr| 0.49 cm) that agree to 6-7 µm in r-φ and 17-23 µm in z.
- Same-module pairs (40-57 %) are 0.2-0.6 mm apart: delta rays or split clusters, one of which is off the track by
  that much.
- In about half of all pairs both clusters are far from the true helix. [suspected] These are electrons, or particles
  whose trajectory the PCA helix does not describe.

**Consequence.**
- On discs either cluster is valid, so the ranker's "two right answers" is harmless. But one of two independent
  measurements is thrown away.
- The table (nearest own cluster, `fu2.load` 136-139) and the windows are fine either way.
- In the barrel a second own cluster is usually a bad measurement. The ranker learns it as a positive, which teaches
  it to accept off-track clusters near the track.

**Fix or test.**
- Discs: [suspected gain, modest and mostly at high pT] when the two best candidates on one disc are on different
  sub-planes and agree within a few σ, combine them into one point at their mean z with its error / √2.
  - That is a few adders and a comparator; the pattern and table do not change.
  - Alternatively, keep the disc sub-plane bit (finding 10).
- Barrel: label only the own cluster nearest the true helix as positive for training.

### 8. The OT prior (review level; the gains are measured in `OT_COVARIANCE_BITS.md`)

**What.** [established] `fu2.fit_prior` (175-197) gives C = A + B / pT² per |η| bin of 0.1, from a trimmed robust
covariance (`robust_cov`, 161-167).

**Evidence** (`r02`).
- **The form is right for the core.** A measurement term plus a scattering term in 1/p², and p = pT cosh η is fixed
  by pT inside a bin.
- **The robust covariance's consistency factor is wrong.** [established] `fu2.py` 166 divides by 0.6535. For a
  5-dimensional Gaussian trimmed at its 90 % point the factor is F₇(χ²₅,₀.₉) / 0.9 = 0.8487.
  - On a simulated unit Gaussian the code returns σ = 1.14.
  - It is consistent with the observed prior pull cores of 0.77-0.87 (all five parameters, all |η|). The heavy tails
    also enter the trimmed estimate, so the two effects are not separated.
  - The prior is about 14 % too wide in σ. [suspected: a small resolution effect; it matters most where the fit has
    one or two surfaces]
- **Tails.** 1.5-3.2 % of tracks lie beyond 5σ of the bin prior per parameter, against 6 × 10⁻⁷ for a Gaussian.
- **The per-track covariance carries information mostly in its upper quartile.** Split by the track's own σ relative
  to the bin's, the bin-pull core is 0.70-0.85 in the lower three quartiles and 0.97-1.33 in the upper one.
- The raw OT covariance, uncalibrated, is too small by 1.3-3.5× in σ (raw pull cores).

**Consequence.** A fixed Gaussian table cannot describe both the core and the 2 % tail. The tail ends in the χ² of
correct clusters (finding 3), though it is a minor cause there.

**Fix.**
- Use 0.8487.
- For per-track priors with precomputed coefficients, the information form keeps the table:
  - write x = D′ε + η with ε the OT measurement error (prior C_trk) and η the scattering and noise (covariance N, per
    set);
  - store H = D′ᵀN⁻¹D′ (5 × 5, 15 numbers), D′ᵀN⁻¹ (5 × m) and the scattering smoother per set;
  - solve (C_trk⁻¹ + H) ε̂ = D′ᵀN⁻¹x per track.
- Cost: one 5 × 5 symmetric solve, about 40 multiply-adds and 5 divisions. That is roughly **+20-40 clocks** of
  latency (it is sequential), which the latency budget may not allow. This is the cost structure only; the gain is
  the other study's.

### 9. Averaging K and P inside a bin (pT, ladder radius)

**What.** [established] `fu2b.Table.add` and `__call__` average K and P separately over the tracks of a key. P ∝
1/(scattering variance + σ²) varies with p² inside a pT bin, and the ≥ 10 GeV bin spans more than a factor 10 in p².
The outer ladder group's radius spread (r.m.s. 0.10-0.13 cm) also averages into K.

**Evidence.**
- In the central barrel the table and per-track coefficients agree: the removal-χ² rates of true own clusters are
  equal within 0.5 % absolute (`r02`), and prompt z0 differs by −0.3 ± 0.2 µm.
- The averaged pair (K̄, P̄) is not one model's pair, so the removal by subtraction is approximate. The skips study
  found the choice changes on 0.4 % of tracks (`SKIPS_IN_THE_FIT.md`), which I did not re-measure.

**Consequence.** Small next to finding 1.

**Fix.** None needed beyond finding 1. If the ≥ 10 GeV bin matters, split it at 20 GeV (one more bin, no clocks).

### 10. Disc sub-planes in the model-computed sets

**What.** [established] Model-computed disc sets put every disc cluster at |z| = 25.65, 32.65, 41.57, 52.97 cm
(`fu3.py` 32, 59).

**Evidence.**
- These are the third of the four sub-planes (ID1: 24.40 / 24.95 / 25.65 / 26.20 cm, holding 31 / 27 / 22 / 20 % of
  own clusters).
- The share-weighted mean is 25.24 cm, so the sets sit 0.4 cm (up to 1.25 cm) too far from the interaction point.
  At tan λ 3-4 that is a 0.1-0.4 cm radial lever-arm error.

**Fix.** The disc sub-plane bits exist in the code (`fu2c.DISC_BITS`, `ZSPLIT`, `ZPLANE`, 42-46) and are off; turn
them on, or at least use the mean sub-plane z. These are table address bits, with no clocks.

---

## Checked and found sound

- **Mirror and sign flips** (`fu2b.Table.flips`, 40-43; `fu2.flip`, 155-157). Under z → −z: z0, tan λ and barrel v
  change sign; disc v (a radius), u, d0, 1/R and φ0 do not. The code flips exactly these:
  - K at the z0 and tan λ indices of its parameter axis (axis 0) and at the barrel v indices of its coordinate axis;
  - P at the barrel v indices of both axes.
- **Charge averaging.** The charge-odd couplings it removes (r-φ against z0 and tan λ through ∂r/∂(1/R) on discs, and
  the prior's bending and non-bending cross terms) are second order in 1/R. I estimate them below 2 µm.
- **The covariance structure.** Cov(x_s, x_t) = D_s (C_e − S_inside(outer of s, t)) D_tᵀ + noise and Cov(target, x_s)
  = −(C_e − S_inside(s)) D_sᵀ (`fu2.py` 319-329) follow from e = OT error + Σ(all inner kinks). For the observed C_e
  the subtraction is far from making C_e − S indefinite: by my estimate at |η| 1.8 and pT 2 GeV, the prior σ is
  about 3-13× the summed inner kinks.
- **The kink propagation.** `GT`, `GL` (`fu2.py` 122-125) change φ0 by θ sec λ, tan λ by θ sec² λ and d0 and z0 so
  that the position at the plane does not change. I checked this analytically: the position change vanishes to first
  order.
- **Path lengths.** X = x/X₀ / sin θ on cylinders and x/X₀ / |cos θ| on discs (`fu2.py` 110-118) are correct (the
  module tilt of up to 16.5° adds at most 4 %).
- **Ordering of scatterers by radius,** valid for outgoing tracks, including barrel clusters beyond a disc and the
  reverse.
- **Scatterer placement.** Each layer's material sits at its mean module radius (for example 10.47 cm for IL3)
  while the clusters sit at 10.23 or 10.75 cm. For the next surface out that is a lever-arm error of about 6 %, a
  minor effect.
- **The own surface's material excluded** from its own measurement.
- **Residual definitions.** u = r Δφ at the cluster's radius on both barrel and discs, v = Δz at the cluster's radius
  on the barrel. They are consistent with the Jacobians (`fu2.jac`); see finding 6 for disc v.
- **Removal by subtraction.** It is exact for per-track (K, P) (the skips study's code check). The need for the block
  inverse rather than summed single removals is correct.
- **The per-track model's core normalization.** Pull cores 0.95-1.2, median χ² per coordinate 0.75. It is good in the
  core, apart from findings 4 and 5.
- **The ladder split radii** (3.1, 6.25, 10.6, 14.75 cm) separate the two radius groups cleanly.
- **The OT-helix extrapolation to the barrel.** Median |OT z − true z| at the layer is 0.6-2.3 mm, so the crossing
  decision is not limited by the OT track.

## Could not check

- **The material payload against the real geometry.** I checked it only against the residuals (finding 5); the disc
  scale 2.67 and the cylinder list are taken as given.
- **The outer check (stage 4), as built.** Its step-1 removal statistic was not recomputed here; finding 3's statement
  on the "larger of two" rule is analytical.
- **Fixed-point formats and the HLS emulation,** which do not exist yet.
- **Validation files.** Every number here is on the test files. The fixes proposed here still need their settings
  (z0 class boundaries, price, threshold) chosen on validation.
- **Event-level bootstrap.** I used track-level draws.
- **Whether the barrel pairs with both clusters off the helix are electrons:** the TP particle type was not joined.
- **The angle inputs** of the rankers, and anything in the rankers themselves, beyond the label issue in finding 7.
- **The gain from per-track OT covariance:** that measurement belongs to `OT_COVARIANCE_BITS.md`.

## Files

- Scripts: `~/smartpixels/scratch_local/fit_review/`:
  - `r01_model_dump.py`: the fitted ingredients;
  - `r02_pulls.py`: pulls, prior, χ² on true clusters;
  - `r03_chain_variants.py`: chain clusters, table against per track;
  - `r04_geometry.py`: nano geometry, pairs;
  - `r05_chain_report.py`;
  - `r06_z0_test.py`: model sets at z0 = 0 against the track's z0;
  - `r07_geometry_report.py`;
  - `r08_tail_sources.py`;
  - `r09_linearization.py`;
  - `r10_errors.py`: the error regression, the cumulative Highland term, chain variants;
  - `r11_errors_report.py`;
  - `r12_pairs.py`.
- Outputs: `/Volumes/WDMac/smartpixels_scratch/fit_review/` (`r02_test.json`, `r05_test.json`, `r06_test.json`,
  `r07_geometry.json`, `r08_test.json`, `r09_test.json`, `r10_errors.json`, `r11_test.json`, `r12_pairs.json`, and
  small arrays). Logs are in `logs/`.
