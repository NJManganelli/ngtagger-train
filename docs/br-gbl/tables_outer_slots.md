# Outer slot counts for the 99 % window: tables

Companion of `TRAINING_STUDY.md`, section "Outer slot counts for the 99 % window, with and without the disc pair ranker". Today's geometry
(before the fix package). Matched tracks; validation = TTbar 8 + H→ττ 4, test = TTbar 9, 10 + H→ττ 5. [M] unless marked [E].

## 1. Own cluster in the 99 % window but beyond the nearest k slots, % of crossings (validation)

| surface | crossings | outside the window | k = 1 | k = 2 | k = 3 | k = 4 | k = 5 | k = 6 | k = 7 | k = 8 | k = 9 | k = 10 | k = 11 | k = 12 | k = 13 | k = 14 | k = 15 | k = 16 | k = 20 | k = 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IL3 | 15,313 | 0.56 | 4.24 | 0.73 | 0.27 | 0.14 | **0.09** | 0.06 | 0.04 | 0.03 | 0.03 | 0.03 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 | 0.00 |
| IL4 | 12,231 | 0.51 | 1.62 | 0.20 | **0.02** | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ID3 | 8,763 | 0.62 | 10.78 | 4.55 | 2.27 | 1.31 | 0.96 | 0.73 | 0.55 | 0.47 | 0.35 | 0.27 | 0.25 | 0.19 | 0.15 | 0.10 | 0.10 | **0.09** | 0.03 | 0.01 |
| ID4 | 6,013 | 0.62 | 7.38 | 2.56 | 1.18 | 0.70 | 0.42 | 0.28 | 0.18 | 0.15 | **0.08** | 0.05 | 0.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Clusters in the window, 50 / 90 / 99 / 99.9 % points and the largest: IL3 4 / 9 / 22 / 38, 202; IL4 2 / 5 / 9 / 16, 23; ID3 9 / 20 / 34 / 57, 103; ID4 5 / 12 / 22 / 29, 34.

Crossing patterns of the outer surfaces (matched tracks crossing at least one): ID3 2,750; ID3 + ID4 6,013; IL3 3,082; IL3 + IL4 12,231.

## 1. Own cluster in the 99 % window but beyond the nearest k slots, % of crossings (test)

| surface | crossings | outside the window | k = 1 | k = 2 | k = 3 | k = 4 | k = 5 | k = 6 | k = 7 | k = 8 | k = 9 | k = 10 | k = 11 | k = 12 | k = 13 | k = 14 | k = 15 | k = 16 | k = 20 | k = 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IL3 | 26,523 | 0.61 | 4.86 | 0.79 | 0.26 | 0.14 | **0.09** | 0.05 | 0.04 | 0.03 | 0.03 | 0.02 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| IL4 | 21,038 | 0.62 | 1.61 | 0.18 | **0.04** | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ID3 | 14,319 | 0.76 | 10.82 | 4.29 | 2.16 | 1.39 | 0.96 | 0.73 | 0.54 | 0.44 | 0.36 | 0.30 | 0.25 | 0.22 | 0.21 | 0.20 | 0.15 | **0.13** | 0.08 | 0.03 |
| ID4 | 9,762 | 0.65 | 7.49 | 2.65 | 1.32 | 0.74 | 0.48 | 0.25 | 0.17 | 0.10 | **0.05** | 0.03 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Clusters in the window, 50 / 90 / 99 / 99.9 % points and the largest: IL3 4 / 9 / 23 / 55, 207; IL4 2 / 5 / 9 / 14, 23; ID3 9 / 21 / 34 / 52, 73; ID4 5 / 12 / 21 / 26, 31.

Crossing patterns of the outer surfaces (matched tracks crossing at least one): ID3 4,557; ID3 + ID4 9,762; IL3 5,485; IL3 + IL4 21,038.

**The rule's counts (validation, own beyond the slots ≤ 0.1 % of crossings):** IL3 5, IL4 3, ID3 16, ID4 9 (bold above).

## 2. The disc pair ranker grid (validation; right pair on all disc-pair tracks)

| nearest k3 × k4 | candidates | threshold | right pair | split nodes |
|---|---|---|---|---|
| 4 × 4 | 24 | 0.2 | 93.26 ± 0.27 % | 330 |
| 6 × 4 (chosen) | 34 | 0.3 | 93.48 ± 0.26 % | 346 |
| 6 × 6 | 48 | 0.2 | 93.45 ± 0.26 % | 338 |
| 8 × 4 | 44 | 0.3 | 93.53 ± 0.26 % | 339 |
| 8 × 6 | 62 | 0.2 | 93.38 ± 0.27 % | 333 |
| 8 × 8 | 80 | 0.2 | 93.47 ± 0.26 % | 335 |
| 16 × 9 | 169 | 0.3 | 93.22 ± 0.27 % | 320 |

The pair ranker everywhere (4 × 4, both pairs, shared forest): threshold 0.4, right outer choice 92.25 ± 0.17 % (validation, all tracks).

## 3. Ranking quality per layout, right outer choice (test; %, change against today ± event-bootstrap paired error)

| layout | right, barrel pair | right, disc pair | right, all tracks | right, \|η\| 1.6-2.0 | right, \|η\| above 2.4 |
|---|---|---|---|---|---|
| today (98 %, 8 / 4 / 8 / 4) | 95.37 | 89.06 | 93.16 | 92.83 | 82.69 |
| 99 % at 8 / 4 / 16 / 8 | 95.99 (+0.62 ± 0.10) | 89.00 (-0.06 ± 0.14) | 93.54 (+0.38 ± 0.08) | 92.81 (-0.02 ± 0.20) | 83.46 (+0.78 ± 0.85) |
| single scorers at the rule's counts | 95.98 (+0.61 ± 0.10) | 88.87 (-0.20 ± 0.14) | 93.49 (+0.33 ± 0.08) | 92.69 (-0.14 ± 0.20) | 83.72 (+1.03 ± 0.76) |
| single scorers on IL3 / IL4, disc pair ranker on ID3 + ID4 | 95.98 (+0.61 ± 0.10) | 93.58 (+4.52 ± 0.21) | 95.14 (+1.98 ± 0.09) | 93.13 (+0.30 ± 0.30) | 92.51 (+9.82 ± 1.93) |
| pair ranker everywhere (4 x 4) | 91.11 (-4.26 ± 0.17) | 92.33 (+3.27 ± 0.22) | 91.54 (-1.62 ± 0.12) | 92.24 (-0.59 ± 0.31) | 93.02 (+10.34 ± 1.94) |
| pooled forest, 50 trees | 95.58 (+0.21 ± 0.10) | 88.43 (-0.64 ± 0.18) | 93.08 (-0.09 ± 0.08) | 92.53 (-0.30 ± 0.24) | 82.95 (+0.26 ± 0.95) |
| pooled forest, 100 trees | 95.14 (-0.23 ± 0.12) | 88.08 (-0.98 ± 0.17) | 92.67 (-0.49 ± 0.09) | 92.51 (-0.32 ± 0.23) | 82.69 (+0.00 ± 0.91) |

## 3. Ranking quality per layout, own kept and member right per surface (test; %, change against today ± event-bootstrap paired error)

| layout | own kept IL3 | own kept IL4 | own kept ID3 | own kept ID4 | member right IL3 | member right IL4 | member right ID3 | member right ID4 |
|---|---|---|---|---|---|---|---|---|
| today (98 %, 8 / 4 / 8 / 4) | 90.94 | 91.96 | 89.20 | 87.25 | 96.13 | 97.37 | 92.23 | 89.83 |
| 99 % at 8 / 4 / 16 / 8 | 91.59 (+0.65 ± 0.07) | 92.64 (+0.67 ± 0.07) | 89.25 (+0.04 ± 0.12) | 87.02 (-0.23 ± 0.15) | 96.87 (+0.75 ± 0.09) | 97.80 (+0.43 ± 0.09) | 92.12 (-0.10 ± 0.14) | 89.58 (-0.25 ± 0.18) |
| single scorers at the rule's counts | 91.58 (+0.64 ± 0.07) | 92.62 (+0.66 ± 0.07) | 89.25 (+0.04 ± 0.12) | 87.19 (-0.06 ± 0.14) | 96.87 (+0.75 ± 0.09) | 97.79 (+0.42 ± 0.09) | 92.12 (-0.10 ± 0.14) | 89.64 (-0.18 ± 0.17) |
| single scorers on IL3 / IL4, disc pair ranker on ID3 + ID4 | 91.58 (+0.64 ± 0.07) | 92.62 (+0.66 ± 0.07) | 89.69 (+0.48 ± 0.16) | 89.80 (+2.55 ± 0.20) | 96.87 (+0.75 ± 0.09) | 97.79 (+0.42 ± 0.09) | 94.13 (+1.90 ± 0.18) | 95.04 (+5.21 ± 0.26) |
| pair ranker everywhere (4 x 4) | 87.81 (-3.13 ± 0.14) | 89.67 (-2.30 ± 0.13) | 88.59 (-0.61 ± 0.17) | 88.34 (+1.10 ± 0.22) | 93.26 (-2.87 ± 0.15) | 95.44 (-1.93 ± 0.14) | 92.90 (+0.68 ± 0.19) | 93.59 (+3.76 ± 0.29) |
| pooled forest, 50 trees | 91.43 (+0.49 ± 0.08) | 92.40 (+0.44 ± 0.07) | 89.10 (-0.10 ± 0.14) | 86.81 (-0.44 ± 0.19) | 96.71 (+0.58 ± 0.10) | 97.45 (+0.08 ± 0.09) | 91.71 (-0.52 ± 0.17) | 88.89 (-0.94 ± 0.22) |
| pooled forest, 100 trees | 91.08 (+0.14 ± 0.08) | 92.29 (+0.33 ± 0.08) | 89.06 (-0.14 ± 0.13) | 86.45 (-0.80 ± 0.20) | 96.32 (+0.20 ± 0.11) | 97.32 (-0.05 ± 0.09) | 91.52 (-0.71 ± 0.16) | 88.36 (-1.46 ± 0.23) |

## 3. Ranking quality per layout, right outer choice (validation; %, change against today ± event-bootstrap paired error)

| layout | right, barrel pair | right, disc pair | right, all tracks | right, \|η\| 1.6-2.0 | right, \|η\| above 2.4 |
|---|---|---|---|---|---|
| today (98 %, 8 / 4 / 8 / 4) | 95.62 | 88.84 | 93.15 | 92.27 | 85.27 |
| 99 % at 8 / 4 / 16 / 8 | 96.07 (+0.45 ± 0.13) | 88.46 (-0.38 ± 0.17) | 93.30 (+0.15 ± 0.10) | 92.43 (+0.16 ± 0.27) | 86.05 (+0.78 ± 1.24) |
| single scorers at the rule's counts | 96.11 (+0.49 ± 0.13) | 88.77 (-0.07 ± 0.18) | 93.44 (+0.29 ± 0.10) | 92.67 (+0.40 ± 0.28) | 87.21 (+1.94 ± 1.17) |
| single scorers on IL3 / IL4, disc pair ranker on ID3 + ID4 | 96.11 (+0.49 ± 0.13) | 93.48 (+4.64 ± 0.31) | 95.15 (+2.00 ± 0.13) | 93.31 (+1.04 ± 0.38) | 94.57 (+9.30 ± 1.76) |
| pair ranker everywhere (4 x 4) | 92.13 (-3.49 ± 0.21) | 92.47 (+3.63 ± 0.30) | 92.25 (-0.90 ± 0.16) | 92.48 (+0.21 ± 0.38) | 93.41 (+8.14 ± 1.94) |
| pooled forest, 50 trees | 95.85 (+0.23 ± 0.14) | 88.28 (-0.56 ± 0.19) | 93.09 (-0.06 ± 0.11) | 92.24 (-0.03 ± 0.30) | 84.11 (-1.16 ± 1.18) |
| pooled forest, 100 trees | 95.38 (-0.24 ± 0.14) | 87.81 (-1.03 ± 0.21) | 92.63 (-0.52 ± 0.11) | 92.00 (-0.27 ± 0.30) | 85.27 (+0.00 ± 0.92) |

## 3. Ranking quality per layout, own kept and member right per surface (validation; %, change against today ± event-bootstrap paired error)

| layout | own kept IL3 | own kept IL4 | own kept ID3 | own kept ID4 | member right IL3 | member right IL4 | member right ID3 | member right ID4 |
|---|---|---|---|---|---|---|---|---|
| today (98 %, 8 / 4 / 8 / 4) | 91.40 | 92.56 | 89.22 | 87.56 | 96.54 | 97.28 | 91.81 | 90.20 |
| 99 % at 8 / 4 / 16 / 8 | 92.07 (+0.67 ± 0.10) | 93.20 (+0.64 ± 0.11) | 89.27 (+0.06 ± 0.13) | 87.23 (-0.33 ± 0.21) | 97.17 (+0.63 ± 0.12) | 97.76 (+0.48 ± 0.12) | 91.94 (+0.14 ± 0.19) | 89.59 (-0.62 ± 0.22) |
| single scorers at the rule's counts | 92.08 (+0.68 ± 0.10) | 93.21 (+0.65 ± 0.10) | 89.27 (+0.06 ± 0.13) | 87.76 (+0.20 ± 0.21) | 97.20 (+0.66 ± 0.12) | 97.77 (+0.49 ± 0.12) | 91.94 (+0.14 ± 0.19) | 90.17 (-0.03 ± 0.25) |
| single scorers on IL3 / IL4, disc pair ranker on ID3 + ID4 | 92.08 (+0.68 ± 0.10) | 93.21 (+0.65 ± 0.10) | 89.80 (+0.58 ± 0.20) | 89.87 (+2.31 ± 0.32) | 97.20 (+0.66 ± 0.12) | 97.77 (+0.49 ± 0.12) | 94.07 (+2.26 ± 0.29) | 94.98 (+4.77 ± 0.42) |
| pair ranker everywhere (4 x 4) | 88.98 (-2.42 ± 0.16) | 90.64 (-1.92 ± 0.17) | 88.87 (-0.34 ± 0.19) | 88.59 (+1.03 ± 0.36) | 94.24 (-2.30 ± 0.19) | 95.78 (-1.50 ± 0.19) | 93.08 (+1.28 ± 0.28) | 93.81 (+3.61 ± 0.43) |
| pooled forest, 50 trees | 91.87 (+0.47 ± 0.10) | 93.17 (+0.61 ± 0.11) | 89.18 (-0.03 ± 0.14) | 87.33 (-0.23 ± 0.20) | 97.02 (+0.48 ± 0.12) | 97.60 (+0.33 ± 0.13) | 91.61 (-0.19 ± 0.20) | 89.47 (-0.73 ± 0.23) |
| pooled forest, 100 trees | 91.52 (+0.12 ± 0.11) | 93.12 (+0.56 ± 0.11) | 88.98 (-0.24 ± 0.14) | 86.75 (-0.81 ± 0.24) | 96.61 (+0.07 ± 0.13) | 97.51 (+0.24 ± 0.13) | 91.27 (-0.54 ± 0.20) | 88.74 (-1.46 ± 0.28) |

## 4. Cost per layout [E]

4k LUTs per forest instance (12 LUTs per trained node at about 330 nodes); two multiplications per pair candidate; about one clock per comparator level.

| line | slots / candidates | instances per pipeline | LUTs per unit (2 pipelines) | % VP1802 per unit | % VU13P per unit | pair-input DSPs per unit | deepest choice (levels; today 3) | VP1802 board, 3 units on 4 pipelines: LUT points against today |
|---|---|---|---|---|---|---|---|---|
| today (98 %, 8 / 4 / 8 / 4) | per surface: 8 / 4 / 8 / 4 | 24 | 192k | 5.7 % | 11.1 % | 0 | 3 (+0) | +0.0 |
| 99 % at 8 / 4 / 16 / 8 | per surface: 8 / 4 / 16 / 8 | 36 | 288k | 8.6 % | 16.7 % | 0 | 4 (+1) | +5.7 |
| single scorers at the rule's counts | per surface: 5 / 3 / 16 / 9 | 33 | 264k | 7.9 % | 15.3 % | 0 | 4 (+1) | +4.3 |
| single scorers on IL3 / IL4, disc pair ranker 6 x 4 (chosen) | IL3 5, IL4 3, disc pairs 34 | 42 | 336k | 10.0 % | 19.4 % | 136 | 6 (+3) | +8.6 |
| single scorers on IL3 / IL4, disc pair ranker 4 x 4 (alternative) | IL3 5, IL4 3, disc pairs 24 | 32 | 256k | 7.6 % | 14.8 % | 96 | 5 (+2) | +3.8 |
| pair ranker everywhere (4 x 4, reference) | 24 pair candidates, shared by both pair types | 24 | 192k | 5.7 % | 11.1 % | 96 | 5 (+2) | +0.0 |
| pooled single-scorer forest at the rule's counts | a pool of max(5 + 3, 16 + 9) instances | 25 | 200k | 6.0 % | 11.6 % | 0 | 4 (+1) | +0.5 |
