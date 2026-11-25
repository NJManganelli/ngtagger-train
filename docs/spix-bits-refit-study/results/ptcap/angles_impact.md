# SmartPixels angles in the track refit: both, beta only, alpha only, none

2026-11-17. Asked by the SmartPixels team through the physicist. Everything here was already in the stored scan of the
bits study (pT-ranked cap, `README_ptcap.md`); nothing new was run. Numbers: `angles_impact.json` beside this file.

**Read this first.** The angles in these files are **placeholders** and the cluster network is a **stand-in**: the sizes
below are not statements about the sensor or about the value of real SmartPixels angles. They say how much the present
refit, fed these placeholder angles, uses them.

Names: **SmartPixels alpha** = the angle along the long (50 µm, x) pixel direction, the code's "beta"; **SmartPixels beta**
= the bending angle along the short (12.5 µm, y) direction, the code's "alpha". Bits are written x / y / alpha / beta in the
SmartPixels frame; F = unquantized, 0 = not sent.

Quantization scenarios (all with unquantized positions and the cap of three clusters per sub-area): both angles F/F/F/F
(`network_float`, the reference); beta only F/F/0/F (`bending_float`; `down_alpha_notsent` is the same definition and gives
the same numbers); alpha only F/F/F/0 (`down_beta_notsent`); no angles F/F/0/0 (`positions_only_float`).
Sample and method as the fixed-point tables: prompt collection, canon_v5 scan files 5, 7, 8, 9, 10 (500 events), prompt
tracks with a tracking particle, pT ≥ 2 GeV, |η| < 2.4 (73,135); widths = 68 % of |delivered − true|; ± = event bootstrap;
ratios paired on the same tracks with 68 % intervals. **Ratio above 1 = worse without the angle.**

| quantization scenario | detector scenario | d0 68 % width [µm] | d0 ÷ both angles | z0 68 % width [µm] | z0 ÷ both angles | prompt share with \|d0 − truth\| > 100 µm | correct cluster at the innermost active surface | d0 / z0 pull RMS |
|---|---|---|---|---|---|---|---|---|
| both angles (F/F/F/F) | AAAA | 35.5 ± 0.2 | 1.000 [1.000, 1.000] | 83.6 ± 0.7 | 1.000 [1.000, 1.000] | 0.0974 ± 0.0011 | 0.9113 ± 0.0012 | 1.22 / 1.23 |
| both angles (F/F/F/F) | AAAI | 35.6 ± 0.2 | 1.000 [1.000, 1.000] | 84.1 ± 0.7 | 1.000 [1.000, 1.000] | 0.0993 ± 0.0012 | 0.9124 ± 0.0012 | 1.22 / 1.22 |
| both angles (F/F/F/F) | IAAA | 81.7 ± 0.4 | 1.000 [1.000, 1.000] | 183.2 ± 1.6 | 1.000 [1.000, 1.000] | 0.2551 ± 0.0017 | 0.9436 ± 0.0010 | 1.14 / 1.19 |
| SmartPixels beta only (F/F/0/F) | AAAA | 35.5 ± 0.2 | 1.000 [0.999, 1.002] | 84.1 ± 0.8 | 1.005 [1.003, 1.007] | 0.0980 ± 0.0011 | 0.9102 ± 0.0012 | 1.22 / 1.23 |
| SmartPixels beta only (F/F/0/F) | AAAI | 35.7 ± 0.2 | 1.003 [1.002, 1.005] | 84.8 ± 0.7 | 1.008 [1.006, 1.011] | 0.1014 ± 0.0012 | 0.9095 ± 0.0012 | 1.22 / 1.23 |
| SmartPixels beta only (F/F/0/F) | IAAA | 81.8 ± 0.4 | 1.001 [1.000, 1.002] | 184.1 ± 1.5 | 1.005 [1.003, 1.007] | 0.2559 ± 0.0017 | 0.9415 ± 0.0010 | 1.14 / 1.19 |
| SmartPixels alpha only (F/F/F/0) | AAAA | 35.5 ± 0.2 | 1.001 [1.000, 1.002] | 84.1 ± 0.7 | 1.006 [1.003, 1.008] | 0.0986 ± 0.0012 | 0.9105 ± 0.0012 | 1.22 / 1.23 |
| SmartPixels alpha only (F/F/F/0) | AAAI | 35.6 ± 0.2 | 1.001 [1.000, 1.003] | 84.4 ± 0.7 | 1.003 [1.001, 1.005] | 0.1008 ± 0.0012 | 0.9113 ± 0.0012 | 1.22 / 1.22 |
| SmartPixels alpha only (F/F/F/0) | IAAA | 81.7 ± 0.5 | 1.001 [0.999, 1.002] | 184.6 ± 1.5 | 1.008 [1.006, 1.010] | 0.2558 ± 0.0018 | 0.9429 ± 0.0010 | 1.14 / 1.19 |
| no angles (F/F/0/0) | AAAA | 35.7 ± 0.2 | 1.007 [1.005, 1.009] | 84.7 ± 0.7 | 1.013 [1.009, 1.015] | 0.1011 ± 0.0012 | 0.9073 ± 0.0013 | 1.23 / 1.23 |
| no angles (F/F/0/0) | AAAI | 36.0 ± 0.2 | 1.012 [1.010, 1.014] | 85.6 ± 0.7 | 1.018 [1.016, 1.022] | 0.1055 ± 0.0012 | 0.9059 ± 0.0013 | 1.22 / 1.23 |
| no angles (F/F/0/0) | IAAA | 82.3 ± 0.5 | 1.008 [1.005, 1.010] | 186.3 ± 1.6 | 1.017 [1.015, 1.022] | 0.2579 ± 0.0018 | 0.9383 ± 0.0010 | 1.15 / 1.20 |

Reading: taking away either angle alone costs at most 0.3 % in d0 and 0.3–0.8 % in z0; taking away both costs 0.7–1.2 % in
d0 and 1.3–1.8 % in z0 and 0.4–0.7 points of correct clusters at the innermost active surface. The pull RMS does not move.
Which single angle matters more depends on the detector scenario at this size (AAAI: beta; IAAA: alpha in z0); the two
together matter more than the sum of each alone, i.e. each can stand in for the other in the hit choice.

## Split by track population (ratio to both angles: d0; z0, ± bootstrap sd)

The stored cells are b/c-hadron daughters and prompt tracks by |η| and pT. A barrel-only / disc-going split is not
stored for these quantization scenarios; |η| < 1.1 is barrel-only, 1.8–2.4 is disc-going, 1.1–1.8 mixed.

| quantization scenario | detector scenario | b/c-hadron daughters | prompt, \|η\| 0-1.1, pT 2-5 GeV | prompt, \|η\| 0-1.1, pT >= 5 GeV | prompt, \|η\| 1.1-1.8, pT 2-5 GeV | prompt, \|η\| 1.1-1.8, pT >= 5 GeV | prompt, \|η\| 1.8-2.4, pT 2-5 GeV | prompt, \|η\| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|
| SmartPixels beta only (F/F/0/F) | AAAA | 0.999 ± 0.006; 1.000 ± 0.007 | 1.000 ± 0.001; 1.002 ± 0.001 | 1.010 ± 0.005; 1.001 ± 0.003 | 1.003 ± 0.003; 1.003 ± 0.003 | 0.996 ± 0.011; 0.988 ± 0.013 | 1.005 ± 0.004; 1.000 ± 0.004 | 1.000 ± 0.020; 0.996 ± 0.017 |
| SmartPixels beta only (F/F/0/F) | AAAI | 0.999 ± 0.006; 1.005 ± 0.008 | 1.004 ± 0.001; 1.005 ± 0.002 | 0.994 ± 0.004; 0.998 ± 0.004 | 1.004 ± 0.002; 1.004 ± 0.003 | 0.988 ± 0.011; 0.999 ± 0.014 | 1.005 ± 0.003; 1.003 ± 0.005 | 1.000 ± 0.022; 1.000 ± 0.022 |
| SmartPixels beta only (F/F/0/F) | IAAA | 0.994 ± 0.008; 1.003 ± 0.007 | 1.000 ± 0.001; 0.999 ± 0.001 | 0.996 ± 0.004; 1.003 ± 0.004 | 1.008 ± 0.004; 1.016 ± 0.004 | 1.006 ± 0.011; 1.025 ± 0.015 | 0.999 ± 0.004; 1.002 ± 0.004 | 0.989 ± 0.017; 1.008 ± 0.019 |
| SmartPixels alpha only (F/F/F/0) | AAAA | 0.992 ± 0.008; 1.003 ± 0.007 | 1.000 ± 0.001; 1.001 ± 0.001 | 0.998 ± 0.004; 1.008 ± 0.004 | 1.007 ± 0.003; 1.007 ± 0.003 | 1.000 ± 0.009; 0.991 ± 0.012 | 1.006 ± 0.004; 1.004 ± 0.004 | 0.997 ± 0.022; 0.992 ± 0.021 |
| SmartPixels alpha only (F/F/F/0) | AAAI | 0.997 ± 0.008; 1.003 ± 0.008 | 1.000 ± 0.001; 1.001 ± 0.001 | 0.988 ± 0.005; 1.000 ± 0.004 | 1.002 ± 0.002; 1.004 ± 0.003 | 1.000 ± 0.008; 0.994 ± 0.013 | 1.006 ± 0.004; 1.002 ± 0.005 | 1.005 ± 0.018; 1.014 ± 0.021 |
| SmartPixels alpha only (F/F/F/0) | IAAA | 0.989 ± 0.009; 1.010 ± 0.008 | 1.001 ± 0.001; 0.999 ± 0.001 | 0.995 ± 0.005; 1.003 ± 0.004 | 1.004 ± 0.003; 1.010 ± 0.003 | 1.004 ± 0.009; 1.006 ± 0.014 | 0.999 ± 0.004; 1.008 ± 0.004 | 1.006 ± 0.022; 1.040 ± 0.025 |
| no angles (F/F/0/0) | AAAA | 0.988 ± 0.009; 1.000 ± 0.010 | 1.001 ± 0.002; 1.004 ± 0.002 | 0.999 ± 0.006; 1.004 ± 0.005 | 1.014 ± 0.004; 1.011 ± 0.004 | 0.995 ± 0.014; 0.977 ± 0.017 | 1.017 ± 0.006; 1.018 ± 0.006 | 1.014 ± 0.030; 0.987 ± 0.024 |
| no angles (F/F/0/0) | AAAI | 0.995 ± 0.009; 1.006 ± 0.010 | 1.007 ± 0.002; 1.007 ± 0.002 | 0.989 ± 0.005; 1.000 ± 0.006 | 1.012 ± 0.004; 1.013 ± 0.004 | 0.988 ± 0.014; 0.996 ± 0.017 | 1.023 ± 0.006; 1.027 ± 0.007 | 1.020 ± 0.031; 0.989 ± 0.026 |
| no angles (F/F/0/0) | IAAA | 0.985 ± 0.012; 1.015 ± 0.010 | 1.002 ± 0.001; 1.000 ± 0.001 | 0.992 ± 0.006; 1.009 ± 0.006 | 1.016 ± 0.005; 1.030 ± 0.005 | 1.004 ± 0.013; 1.000 ± 0.019 | 1.003 ± 0.006; 1.023 ± 0.007 | 0.986 ± 0.026; 1.053 ± 0.026 |

(Tracks per cell: b/c daughters 3,533; prompt cells 31,437 / 3,211 / 19,682 / 1,585 / 16,225 / 995.) Reading: the cost of
dropping both angles is largest for prompt tracks at 2–5 GeV beyond |η| = 1.1 (1–2 %); for b/c daughters and for the
cells above 5 GeV no change is resolved (errors 0.6–3 %).

## Where the effect acts: the choice of the hit, not the update

- In this scan the refit was also run with each scenario's measurements on the *same clusters* as "unquantized, no cluster limit"
  accepted. On the same clusters, dropping one or both angles changes the widths by less than 0.1 % (ratio to both
  angles 0.999–1.000 for d0 and z0 in all three detector scenarios): the angles in the Kalman update contribute nothing
  measurable. The whole change is in which clusters are attached: free-running against same-clusters, relative to both
  angles, d0 × 1.007 / 1.011 / 1.008 and z0 × 1.013 / 1.019 / 1.017 without angles (AAAA / AAAI / IAAA); × 1.000–1.003
  and × 1.003–1.009 with one angle.
- The earlier replay study on **canon_v4** found the same with switches inside the refit (seedless-refit replay report,
  section 2, as quoted in `seedless-refit-slides/OUTLINE.md`): "angles in the Kalman update only = no angles; angles in
  the selection only = full configuration", and without angles the correct-cluster share at the innermost active surface
  fell by 0.1–0.5 points for barrel-only tracks and 0.8–1.4 points for disc-going tracks. I have not re-derived those
  canon_v4 numbers here.

## Computational impact: how much work the refit does with both angles, one, none (added 2026-11-17)

Asked by the physicist: "if the tree2 algo doesn't have any early out this may not be relevant there, but perhaps in other
areas it's still capable of impacting things, so please cross-check".

### 1. The two-layer hit choice, read from the code

"tree2" = the two-layer hit choice of refit version 3: in the Python replay `eval_refitq/replay/arms.py`, `_tree2_step`
(l. 993), with `_cands` (l. 746, the window and the ranking), `_ranked` (l. 843), `_tree2_commit` / `tree2_scores`
(l. 968 / 928), `_apply` (l. 704, the update) and `innovation_chi2` (l. 576); in CMSSW
`L1Trigger/Phase3SmartPixels/src/SmartPixelsRefitV3.cc`, `Engine::run` (l. 924, the loop over surfaces from l. 989, the
commit from l. 961), `Engine::candidates` (l. 751), `Engine::gateStat` (l. 739), `Engine::apply` (l. 853) and
`Engine::innovationChi2` (l. 556). CMSSW was read in the checkout `cmssw/work/arm/CMSSW_17_0_0_pre4` (read-only; I did
not verify which commit that checkout is at). The two codes have the same structure.

What happens at each crossing of a surface by a track:
1. Every copy of the track that is alive visits the surface: one copy normally, up to three while a two-layer window is
   open (the copy that took the best cluster at the previous surface, the one that took the runner-up, the one that
   skipped).
2. Per copy, the **window is a position test only**: a cluster is a candidate when its position lies inside the
   n-sigma ellipse (n = 4) of the copy's projected position and covariance (`candidates`, l. 803–808: a 2 × 2 distance).
   **No angle enters the window.**
3. **Every** candidate gets a ranking value: the innovation χ² over the position and the angles in use (`candidates`,
   l. 813–845). The list is not truncated after ranking and there is no angle gate: all candidates are evaluated, the
   best and the runner-up are kept.
4. Best and runner-up get the two-layer χ² (`gateStat`, at most two per copy).
5. If a window was opened at the previous surface it is committed now: three scores (best, runner-up, skip) from at most
   six second-layer values; one copy survives. The skip is one of the three scores, priced from a table whose key names
   the angles in use: a lookup, not a pruning.
6. A new window opens on the surviving copy: the best cluster is applied to it, the runner-up to a copy, a third copy
   skips. Applying a cluster = sequential scalar Kalman updates: 2 positions + each angle that is in use and usable.

**Early outs, gates and pruning that depend on the cluster's angles: none.** Specifically:
- angle pull gate: there is none (the only consumers of the angles are the ranking and the update);
- candidate list truncated after ranking: no;
- `measAngleMaxAbs`: marks a cluster's angle unusable; it changes how many dimensions the χ² and the update have for that
  cluster, not whether the cluster is evaluated;
- the guard on the *predicted* angle (`kPredAngleGuard`, l. 855) depends on the track, not on the cluster's angle;
- `chi2UpdateGate` (2 × 10⁶ per scalar update, l. 896) could skip an angle update of an absurd residual; in practice never;
- `maxKFUpdates` (8) stops a copy after eight applied clusters, whatever the angles;
- the skip-price comparison: always evaluated.
So the amount of work is fixed by the number of clusters in the position windows. The angles change (a) the size of each
χ² (2, 3 or 4 dimensions) and its error lookups, (b) the number of scalar updates per applied cluster (2, 3 or 4), and
(c) indirectly and weakly, the windows of later surfaces, because the track state after a different choice or without
the angle updates is slightly different.

Operation count per crossing, with c copies visiting (1–3), n_q clusters in copy q's window and a angles in use (0, 1, 2):
- window: one 2 × 2 position distance per cluster of the candidate modules, for each copy — independent of a;
- ranking: Σ_q n_q innovation χ² of dimension 2 + a (CMSSW solves a 4 × 4 system with the unused dimensions decoupled;
  hardware would solve (2 + a) × (2 + a)), plus one angle-error lookup per angle in use;
- two-layer χ²: min(n_q, 2) per copy, same dimension;
- commit: 3 scores from at most 6 values per window — independent of a;
- update: (2 + a′) scalar updates per applied cluster, a′ ≤ a the usable angles; at most 2 clusters applied per crossing
  (best and runner-up). One scalar update = a 5 × 5 matrix times a 5-vector, one division, a rank-one 5 × 5 update.

### 2. Measured (Python replay with counters; the replay itself not edited)

Prompt collection, canon_v5 scan files 5 and 7 (200 events, 37,722 outer-tracker tracks; AAAA: 209,173 crossings, AAAI: 162,244 crossings, IAAA: 151,673 crossings), the same
tracks in the four cases, unquantized positions, cap of three per sub-area on. `eval_refitq/spixbits/angle_ops.py`; numbers
in `angles_operation_counts.json` (with the 99.9th percentile). Lane job 21:30–21:40 CST, normal Docker check. Entries:
mean / 99th percentile / maximum.

Per crossing:

| detector scenario | quantization scenario | copies of the track visiting | clusters in the window (kept copy) | ranking χ² evaluations (all copies) | two-layer χ² evaluations | clusters applied | scalar updates |
|---|---|---|---|---|---|---|---|
| AAAA | both angles | 1.69 / 3 / 3 | 0.95 / 4 / 87 | 1.58 / 8 / 92 | 1.41 / 6 / 6 | 0.86 / 2 / 2 | 3.42 / 8 / 8 |
| AAAA | SmartPixels beta only | 1.69 / 3 / 3 | 0.96 / 4 / 87 | 1.59 / 8 / 87 | 1.41 / 6 / 6 | 0.86 / 2 / 2 | 2.57 / 6 / 6 |
| AAAA | SmartPixels alpha only | 1.69 / 3 / 3 | 0.95 / 4 / 87 | 1.58 / 8 / 92 | 1.41 / 6 / 6 | 0.85 / 2 / 2 | 2.56 / 6 / 6 |
| AAAA | no angles | 1.69 / 3 / 3 | 0.96 / 4 / 92 | 1.59 / 8 / 92 | 1.41 / 6 / 6 | 0.86 / 2 / 2 | 1.71 / 4 / 4 |
| AAAI | both angles | 1.75 / 3 / 3 | 1.16 / 7 / 87 | 2.06 / 11 / 92 | 1.64 / 6 / 6 | 0.97 / 2 / 2 | 3.86 / 8 / 8 |
| AAAI | SmartPixels beta only | 1.75 / 3 / 3 | 1.17 / 7 / 87 | 2.07 / 11 / 87 | 1.64 / 6 / 6 | 0.97 / 2 / 2 | 2.91 / 6 / 6 |
| AAAI | SmartPixels alpha only | 1.75 / 3 / 3 | 1.16 / 7 / 87 | 2.06 / 11 / 92 | 1.64 / 6 / 6 | 0.96 / 2 / 2 | 2.89 / 6 / 6 |
| AAAI | no angles | 1.75 / 3 / 3 | 1.17 / 7 / 92 | 2.07 / 12 / 92 | 1.64 / 6 / 6 | 0.97 / 2 / 2 | 1.93 / 4 / 4 |
| IAAA | both angles | 1.59 / 3 / 3 | 0.89 / 4 / 28 | 1.39 / 8 / 42 | 1.20 / 6 / 6 | 0.79 / 2 / 2 | 3.17 / 8 / 8 |
| IAAA | SmartPixels beta only | 1.59 / 3 / 3 | 0.89 / 4 / 22 | 1.39 / 8 / 41 | 1.21 / 6 / 6 | 0.79 / 2 / 2 | 2.38 / 6 / 6 |
| IAAA | SmartPixels alpha only | 1.58 / 3 / 3 | 0.89 / 4 / 35 | 1.39 / 8 / 42 | 1.20 / 6 / 6 | 0.79 / 2 / 2 | 2.38 / 6 / 6 |
| IAAA | no angles | 1.58 / 3 / 3 | 0.89 / 4 / 35 | 1.39 / 8 / 41 | 1.20 / 6 / 6 | 0.79 / 2 / 2 | 1.59 / 4 / 4 |

Per track:

| detector scenario | quantization scenario | crossings | ranking χ² evaluations | two-layer χ² evaluations | second-layer values compared at commits | scalar updates | accepted hits |
|---|---|---|---|---|---|---|---|
| AAAA | both angles | 5.55 / 8 / 8 | 8.79 / 23 / 127 | 7.84 / 16 / 23 | 13.58 / 24 / 30 | 18.97 / 36 / 44 | 3.79 / 6 / 6 |
| AAAA | SmartPixels beta only | 5.55 / 8 / 8 | 8.82 / 24 / 109 | 7.84 / 16 / 23 | 13.61 / 24 / 30 | 14.27 / 27 / 33 | 3.80 / 6 / 6 |
| AAAA | SmartPixels alpha only | 5.55 / 8 / 8 | 8.77 / 23 / 127 | 7.83 / 16 / 23 | 13.56 / 24 / 30 | 14.20 / 27 / 33 | 3.79 / 6 / 6 |
| AAAA | no angles | 5.55 / 8 / 8 | 8.80 / 24 / 127 | 7.83 / 16 / 23 | 13.58 / 24 / 30 | 9.50 / 18 / 22 | 3.80 / 6 / 6 |
| AAAI | both angles | 4.30 / 6 / 6 | 8.86 / 28 / 127 | 7.05 / 14 / 22 | 11.19 / 20 / 24 | 16.62 / 32 / 40 | 3.18 / 5 / 5 |
| AAAI | SmartPixels beta only | 4.30 / 6 / 6 | 8.89 / 29 / 109 | 7.05 / 14 / 22 | 11.20 / 20 / 24 | 12.50 / 24 / 30 | 3.19 / 5 / 5 |
| AAAI | SmartPixels alpha only | 4.30 / 6 / 6 | 8.85 / 28 / 127 | 7.04 / 14 / 22 | 11.16 / 20 / 24 | 12.43 / 24 / 30 | 3.18 / 5 / 5 |
| AAAI | no angles | 4.30 / 6 / 6 | 8.89 / 29 / 127 | 7.04 / 15 / 22 | 11.17 / 20 / 24 | 8.31 / 16 / 20 | 3.18 / 5 / 5 |
| IAAA | both angles | 4.02 / 6 / 6 | 5.59 / 17 / 56 | 4.84 / 10 / 14 | 8.32 / 18 / 18 | 12.76 / 24 / 32 | 2.51 / 4 / 4 |
| IAAA | SmartPixels beta only | 4.02 / 6 / 6 | 5.59 / 17 / 55 | 4.85 / 10 / 14 | 8.32 / 18 / 18 | 9.59 / 18 / 24 | 2.52 / 4 / 4 |
| IAAA | SmartPixels alpha only | 4.02 / 6 / 6 | 5.58 / 17 / 56 | 4.84 / 10 / 14 | 8.31 / 18 / 18 | 9.56 / 18 / 24 | 2.52 / 4 / 4 |
| IAAA | no angles | 4.02 / 6 / 6 | 5.59 / 17 / 55 | 4.84 / 10 / 14 | 8.31 / 18 / 18 | 6.38 / 12 / 16 | 2.52 / 4 / 4 |

Reading:
- **Every count except the scalar updates is the same in the four cases**, in the mean to 0.01 and in the 99th
  percentile to one unit: copies, clusters in the window, χ² evaluations, compared values, applied clusters, accepted
  hits. The small differences are the indirect effect (c) above. The maxima differ by a few clusters between cases (87
  to 92 in the worst window of AAAA): single events, not a trend.
- **Scalar updates scale with the angles as the formula says:** per crossing 3.4 / 2.6 / 2.6 / 1.7 (AAAA; both / beta
  only / alpha only / none), per track 19.0 / 14.3 / 14.2 / 9.5 in the mean and 36 / 27 / 27 / 18 at the 99th percentile.
  Dropping both angles halves the update arithmetic; dropping one saves a quarter.
- **The χ² evaluations keep their number and lose dimensions:** 8.8 per track in the mean, 23–24 at the 99th
  percentile, 109–127 at most (AAAA), each of dimension 4 / 3 / 3 / 2.
- **The tail that sets a firmware budget is the window, and the angles do not touch it:** 0.95 clusters per window in
  the mean, 4 at the 99th percentile, 11–12 at the 99.9th, 87–92 at most (AAAA; AAAI 1.2 / 7 / 16–18 / 87–92; IAAA
  0.9 / 4 / 9–10 / 22–35). The maximum comes from one dense module in one event.
- These counts do **not** depend on the quality of the placeholder angles, except through the indirect effect (c),
  which is measured here to be below 1 % in every mean. They are properties of the algorithm. With real angles the
  same would hold: the window is position-only.

### 3. Other places where the angles could prune work

| stage | looks at SmartPixels angles? | does removing an angle change the amount of work? | status |
|---|---|---|---|
| cap of three clusters per 2.4 mm sub-area | yes: ranks clusters by pT from the bending angle (SmartPixels beta), on the chip, before sending | without beta the rule as defined cannot be applied; the number sent (at most three) is unchanged, which three is not defined. In every scenario of this study the cap ranks on the network's unquantized beta whether or not beta is sent | read off code (`emulate.py`, cap = "pt"); the effect of another rule is the first scan (random three), `compare_ptcap_vs_first_scan.md`, measured |
| pre-filter before the refit | no: none exists; the refit's only consumers of the angles are the ranking and the update | no | read off code |
| refit window | no (position only) | no | read off code, measured above |
| refit ranking and update | yes | dimension of each χ² and number of scalar updates only | measured above |
| seeding / census (track finding from SmartPixels clusters alone) | yes: single-cluster and pair tests, attachment windows, a final angle check | **yes, strongly.** Census scan: fake tracks per event at a common efficiency of 82.2 % (pT ≥ 2 GeV, all \|η\|): 17,008 with the angles off against 7,980 nominal, −9,027 [−9,365, −8,726]; barrel clusters' angles alone account for 8,940 | measured, `census_scan/READINGS.md` (2026-10-21): canon_v4 TTbar AAAA files 7–8, 200 events, descriptive only; includes a cluster-thinning effect, so it is an upper bound on what the angle information is worth; that work is paused, nothing was rerun |
| track-quality heads | yes, SmartPixels beta only (the code's "alpha"): 5 of the 38 inputs (angle χ² total, angle χ² per cluster, largest and second-largest angle pull, number of clusters with an angle); SmartPixels alpha is not read | fixed-size tree models: 5 fewer inputs without beta, no other change in work | read off code (`trackmva.features`) |
| displacement and start-radius heads | yes: the pull of both angles per crossed surface (12 of their inputs) | fixed-size models: fewer inputs | read off code |
| pair finder | design only: it would compare each cluster's angles with the helix's at every crossing | unknown: not built (paused) | unknown |
| jet tagger | no direct angle input | no | read off code |

### 4. Bits on the link per cluster

The cluster's payload is the sum of its output bits (the sub-area's identity comes for free). Each angle not sent saves
its own bits: with 4 bits per angle, 4/7/4/4 is 19 bits, 15 with one angle, 11 with none; 4/4/4/4 is 16, 12, 8. Each angle
code spends 2 of its 2^N values on underflow and overflow. Fixed by construction, no dependence on angle quality.

## Limits

- Placeholder angles and a stand-in cluster network (top of this note). For clusters with angle truth the scan's angles
  are the true incidence angle plus a network residual; for the others the present stand-in value.
- Positions are unquantized in all four lines; with coarse positions the angles' share may differ (the scan has
  6/6/0/4 and 8/8/0/0 against their float references in `README_ptcap.md`).
- In-sample, 500 events; differences below about 0.2 % are not resolved.
- Not available in the jet tagger yet: see the cost estimate reported with this note.
