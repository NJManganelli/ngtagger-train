# Physics code review, round 3: the cap of three per sub-area ranked by pT from the bending angle

Reviewer: physics (CMSSW / L1T), 2026-11-11. Review only.

What was read:
- `git diff 5c9cf28..806443d`: emulate.py (`pt_from_bending_angle`, `base`, `emulate`), registry.py, run_scan.py
  (`truth_rows`), ext_scan.py;
- PLAN.md 4c;
- `checks/cap_pt_ranked_quick.json`.

What was run: one read-only cross-check, `emulate.pt_from_bending_angle` called directly on canon_v5 AAAA file 4, first
10 events. That is 13,194 target clusters (class T, charged, pT ≥ 2 GeV, charge fraction ≥ 0.5). It peaked well under
1.5 GB and touched neither the lane nor the outputs.

## Verdict: APPROVE

The geometry, algebra, units and frames of the pT estimate are right. The ranking and both controls behave as specified.

The reported finding is arithmetically sound: with the network's bending-angle resolution, the estimate on the inner
layers is mostly noise. Nothing (a sign, a frame, a unit or the residual width) makes it worse than it should be. The one
exception is an uncorrected network bias, worth about 6 % in σ(1/pT) on barrel layer 1 (LOW 1).

**Nothing here invalidates the running extended scan, version 2.** There is no HIGH or MEDIUM finding.

## Answers

**1. `emulate.pt_from_bending_angle` (emulate.py, new function, the block after `normal`).**
- Geometry:
  - For a circle through the beam line, the transverse direction at radius r is turned from the radial direction by ψ,
    with |sin ψ| = r / (2R).
  - The measured cot α = (d·e_x) / (d·e_z) is exactly the condition d·w = 0, with w = e_x − cot α · e_z in global axes.
  - So solving a cos ψ + b sin ψ = c with a = r̂·w, b = φ̂·w and c = −(z/r) w_z is exact. r̂ and φ̂ are taken at the
    cluster's own azimuth, so the module's tilt, its facing and the cluster's offset from the module centre all enter
    through the global e_x and e_z.
- The longitudinal slope:
  - On the barrel w_z = 0, because e_x and e_z have no z component in D121. The slope, and with it z0 = 0, drops out.
  - It matters only on the discs, where sin ψ = cot α · z / r.
- The root: the smaller-|sin ψ| root equals the other one on an ideal barrel or disc and differs only for tilted cases.
  Choosing the stiffer one is harmless.
- Units: KPT = 0.299792458 × 3.8112 / 100 = 0.011426 GeV/cm, the producer's field, and pT = KPT · r / (2 |sin ψ|).
- Frames: the input is SmartPixels β = CMS local cot α (the code's "alpha", `B["net_B"]`). Correct.
- Checked numerically. Fed with the TRUE local cot α, pT_est / pT_true has these medians and 16-84 % ranges on prompt
  clusters:

  | layer | median | 16-84 % |
  |---|---|---|
  | IL1 | 0.997 | 0.94-1.06 |
  | IL2 | 0.999 | 0.96-1.04 |
  | IL4 | 1.001 | 0.97-1.03 |

  Facings, tilts and units are therefore right.
- No Lorentz-drift correction: right. The network reports the incidence angle, since it is trained on the true cot β
  (SmartPixels). Its residual does, however, carry a median offset that should be calibrated out (LOW 1).

**2. The ranking.**
- It uses the unquantized network bending angle, computed once per chunk in `base`, the same for every quantization
  scenario. That is the chip's order of operations.
- It is per sub-area and per crossing: the tile key holds the event, module and 2.4-mm cell.
- Ties are broken by the cluster's hash. A cluster with no bending angle gets pT 0 and ranks last.
- The random-cap control is unchanged: `lexsort((capkey, 0, tile))` gives the same order as the first scan's
  `lexsort((capkey, tile))`. `cap: True` from the first registry maps to the random cap, and "all clusters sent" is
  untouched.
- Class C (CNN stand-in angles) does not crowd the pT-ranked selection. On IL1 its pT_est median is 0.17 GeV, against
  0.26 GeV for class T.

**3. "Mostly noise": confirmed.**
- Expected noise: σ(1/pT) = 2σ_ψ / (r · KPT). With the drawn β residual width of 0.073 at r = 2.85 cm that is 4.5 /GeV,
  against a signal of 0.5 /GeV for a 2 GeV track. Equivalently, a 2 GeV track bends 0.0086 in cot at IL1 against a
  resolution of 0.075.
- My independent numbers with the network draw:

  | layer | median pT_est / pT_true | share with pT_est ≥ 2 GeV | σ68(1/pT_est − 1/pT) |
  |---|---|---|---|
  | IL1 | 0.127 (yours 0.130) | 0.102 (yours 0.103) | 4.06 /GeV |
  | IL2 | — | — | 1.76 /GeV |
  | IL4 | — | — | 0.75 /GeV |
  | ID1 | — | — | 9.2 /GeV |
  | ID4 | — | — | 19.4 /GeV |

- The estimate carries information only from IL3-IL4 outward, where the cap barely acts.
- How much of the cap's cost is recovered, in two readings:
  - The "about a sixth" is the b/c daughters' d0 width: random 1.128 → pT-ranked 1.116, against 1.058 with all clusters
    sent. That is 0.012 of 0.070, with overlapping 68 % bands.
  - At the cluster level the recovery is larger: IL1 2.47 → 1.82 % lost (about a quarter), IL2 0.35 → 0.18 % (about
    half), discs under 10 %. It comes from rejecting curling, sub-GeV clusters, whose large bend survives the noise.
  - Quote both readings.

## LOW

1. **The pT estimate uses the network angle uncalibrated** (`base`, `B["pt_bend"]`).
   - The network's β residual has a median of about −0.025 cot at both signs of the true angle. That is three times a
     2 GeV track's bend at IL1, and it is charge-asymmetric in |ψ|.
   - Subtracting the per-cell median, as a chip calibration would, reduces σ(1/pT) from 4.06 to 3.80 /GeV on IL1 (−6 %),
     9.2 to 6.7 /GeV on ID1, and 19.4 to 14.8 /GeV on ID4.
   - It would still be noise-dominated on the inner layers, and the angles are placeholders. So document it, or apply the
     link table's mean before the estimate; do not tune.
2. **On the discs the z0 = 0 hypothesis is a large error even with the true angle** (ID1 16-84 %: 0.49-2.18 × true pT;
   ID4: 0.68-1.73). It is negligible next to the network noise (0.26 against 9.2 /GeV on ID1).
3. **The truth field changed meaning.** `crossing_cluster_sent_under_cap` (run_scan.py, `truth_rows`) now means the
   pT-ranked cap; in the first scan's truth files it meant the random cap. The prompt rerun goes to a new directory, so
   nothing mixes today. Never read old truth files with new units; recording the cap rule in the truth file would make
   that impossible.
4. **On ID3 and ID4 the pT-ranked loss equals the random one within statistics** (ID4 1.30 % against 1.27 %). That is
   expected for a ranking with no information there.
5. **Extended version 2 still ships neither `bending_float`, `alloc_6604_wholesensor` nor the bending-angle-only family**
   (round-2 MEDIUM 2). If intended, state it in PREREG_ext_v2.txt.

## Not verified

The cross-check used 10 events of one detector scenario (AAAA, file 4) and a fresh random draw. I did not re-run
`cap_quick.py`.
