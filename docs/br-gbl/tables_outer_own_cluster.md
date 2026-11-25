# Where the track's own cluster ends up on the outer surfaces under today's step 1: tables

Companion of `TRAINING_STUDY.md`, section "Where the track's own cluster ends up on the outer surfaces under today's
step 1" (2026-11-25, 13:55-14:10 CST). See that section for the declaration, the definitions and the reading; naming
key at the top of `TRAINING_STUDY.md`; the authoritative algorithm description is `ALGORITHM.md`.

- **Measured [M], descriptive only.** No training, no new fits, no selection; truth for evaluation only.
- **Today's step 1:** the outer ranker of 50 trees × depth 3 over the nearest 8 / 4 / 8 / 4 candidates of the 98 %
  OT-only window on IL3 / IL4 / ID3 / ID4; the top choice is kept at score ≥ 0.1.
- **Combined test files** (TTbar 9, 10 and H→ττ 5); matched tracks; binomial standard errors.
- **"The own cluster"** is the best-ranked own cluster among the slots. Where the own cluster is not among the slots,
  the nearest own one decides between "outside the window" and "beyond the slots". (Changed from "the nearest own
  cluster" after the first numbers; see the section.)
- |η| and pT are those of the OT track.
- Agreement with validation (TTbar 8 + H→ττ 4), over 872 shares with at least 200 crossings in both: |test − validation| / combined error: median 0.77, 6.9 % beyond 2, largest 4.3 (ID4, pT above 5 GeV, kept top is another particle's).
- Scores recomputed with today's step-1 forests: top choice equal to the stored selection on 100 % of the outer (track, surface) entries in every file, test and validation (largest score difference 0).

## 1. Where the own cluster ends up, per surface (combined test, all matched crossings; % ± binomial error)

| surface | crossings | (a) no own cluster on the surface | (b) own outside the OT-only window | (c) own in the window, beyond the slots | (d) own ranked 1st, score ≥ 0.1 (kept) | (e) own ranked 1st, score below 0.1 (surface left empty) | (f) own ranked 2nd | (g) own ranked 3rd or 4th | (h) own ranked 5th or lower |
|---|---|---|---|---|---|---|---|---|---|
| IL3 | 26,523 | 6.7 ± 0.2 | 1.6 ± 0.1 | 0.0 ± 0.0 | 90.9 ± 0.2 | 0.2 ± 0.0 | 0.5 ± 0.0 | 0.1 ± 0.0 | 0.0 ± 0.0 |
| IL4 | 21,038 | 6.0 ± 0.2 | 1.5 ± 0.1 | 0.0 ± 0.0 | 92.0 ± 0.2 | 0.0 ± 0.0 | 0.4 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| ID3 | 14,319 | 5.7 ± 0.2 | 1.8 ± 0.1 | 0.1 ± 0.0 | 89.2 ± 0.3 | 0.6 ± 0.1 | 1.7 ± 0.1 | 0.6 ± 0.1 | 0.2 ± 0.0 |
| ID4 | 9,762 | 6.0 ± 0.2 | 1.8 ± 0.1 | 0.3 ± 0.1 | 87.2 ± 0.3 | 0.5 ± 0.1 | 3.0 ± 0.2 | 1.1 ± 0.1 | 0.0 ± 0.0 |

**The kept top cluster belongs to another particle** (share of all crossings, split by where the own cluster sits)

| surface | all | (a) no own cluster on the surface | (b) own outside the OT-only window | (c) own in the window, beyond the slots | (f) own ranked 2nd | (g) own ranked 3rd or 4th | (h) own ranked 5th or lower |
|---|---|---|---|---|---|---|---|
| IL3 | 2.6 ± 0.1 | 1.5 ± 0.1 | 0.5 ± 0.0 | 0.0 ± 0.0 | 0.5 ± 0.0 | 0.1 ± 0.0 | 0.0 ± 0.0 |
| IL4 | 1.3 ± 0.1 | 0.6 ± 0.1 | 0.2 ± 0.0 | 0.0 ± 0.0 | 0.4 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| ID3 | 5.8 ± 0.2 | 2.7 ± 0.1 | 0.9 ± 0.1 | 0.1 ± 0.0 | 1.5 ± 0.1 | 0.5 ± 0.1 | 0.1 ± 0.0 |
| ID4 | 8.5 ± 0.3 | 3.4 ± 0.2 | 0.9 ± 0.1 | 0.3 ± 0.1 | 2.8 ± 0.2 | 1.0 ± 0.1 | 0.0 ± 0.0 |

**Several own clusters** (crossings with an own cluster in the slots; % ± error)

| surface | crossings with an own cluster in the slots | two or more own clusters in the slots | the nearest own cluster is not the best-ranked own one |
|---|---|---|---|
| IL3 | 24,329 | 3.6 ± 0.1 | 1.1 ± 0.1 |
| IL4 | 19,443 | 3.3 ± 0.1 | 1.1 ± 0.1 |
| ID3 | 13,220 | 43.9 ± 0.4 | 18.1 ± 0.3 |
| ID4 | 8,963 | 35.0 ± 0.5 | 14.3 ± 0.4 |

**IL3, by |η|** (where the own cluster ends up; % ± error)

| \|η\| | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| \|η\| 0.0-0.4 | 7,539 | 4.1 ± 0.2 | 1.6 ± 0.1 | 0.0 ± 0.0 | 93.9 ± 0.3 | 0.1 ± 0.0 | 0.3 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.8 ± 0.2 |
| \|η\| 0.4-0.8 | 7,301 | 4.2 ± 0.2 | 1.3 ± 0.1 | 0.0 ± 0.0 | 94.0 ± 0.3 | 0.1 ± 0.0 | 0.3 ± 0.1 | 0.1 ± 0.0 | 0.0 ± 0.0 | 1.8 ± 0.2 |
| \|η\| 0.8-1.2 | 7,026 | 5.8 ± 0.3 | 1.9 ± 0.2 | 0.0 ± 0.0 | 91.3 ± 0.3 | 0.2 ± 0.1 | 0.7 ± 0.1 | 0.1 ± 0.0 | 0.0 ± 0.0 | 2.7 ± 0.2 |
| \|η\| 1.2-1.6 | 4,360 | 14.6 ± 0.5 | 1.4 ± 0.2 | 0.0 ± 0.0 | 82.2 ± 0.6 | 0.3 ± 0.1 | 1.2 ± 0.2 | 0.2 ± 0.1 | 0.0 ± 0.0 | 4.6 ± 0.3 |
| \|η\| 1.6-2.0 | 297 | 39.1 ± 2.8 | 0.3 ± 0.3 | 0.3 ± 0.3 | 59.3 ± 2.9 | 0.7 ± 0.5 | 0.0 ± 0.0 | 0.3 ± 0.3 | 0.0 ± 0.0 | 5.4 ± 1.3 |

**IL4, by |η|** (where the own cluster ends up; % ± error)

| \|η\| | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| \|η\| 0.0-0.4 | 7,539 | 4.3 ± 0.2 | 1.6 ± 0.1 | 0.0 ± 0.0 | 93.6 ± 0.3 | 0.0 ± 0.0 | 0.4 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.1 ± 0.1 |
| \|η\| 0.4-0.8 | 7,248 | 4.2 ± 0.2 | 1.3 ± 0.1 | 0.0 ± 0.0 | 94.1 ± 0.3 | 0.0 ± 0.0 | 0.3 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.0 ± 0.1 |
| \|η\| 0.8-1.2 | 5,487 | 7.9 ± 0.4 | 1.8 ± 0.2 | 0.0 ± 0.0 | 89.7 ± 0.4 | 0.0 ± 0.0 | 0.6 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.5 ± 0.2 |
| \|η\| 1.2-1.6 | 764 | 27.0 ± 1.6 | 0.7 ± 0.3 | 0.0 ± 0.0 | 71.9 ± 1.6 | 0.4 ± 0.2 | 0.1 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 2.6 ± 0.6 |

**ID3, by |η|** (where the own cluster ends up; % ± error)

| \|η\| | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| \|η\| 1.2-1.6 | 223 | 5.8 ± 1.6 | 1.8 ± 0.9 | 0.0 ± 0.0 | 91.9 ± 1.8 | 0.0 ± 0.0 | 0.4 ± 0.4 | 0.0 ± 0.0 | 0.0 ± 0.0 | 3.6 ± 1.2 |
| \|η\| 1.6-2.0 | 5,993 | 3.9 ± 0.2 | 1.6 ± 0.2 | 0.0 ± 0.0 | 91.6 ± 0.4 | 0.2 ± 0.1 | 2.1 ± 0.2 | 0.5 ± 0.1 | 0.0 ± 0.0 | 5.3 ± 0.3 |
| \|η\| 2.0-2.4 | 7,715 | 7.1 ± 0.3 | 1.9 ± 0.2 | 0.2 ± 0.1 | 87.4 ± 0.4 | 0.9 ± 0.1 | 1.5 ± 0.1 | 0.8 ± 0.1 | 0.3 ± 0.1 | 6.2 ± 0.3 |
| \|η\| above 2.4 | 387 | 8.0 ± 1.4 | 1.8 ± 0.7 | 0.8 ± 0.4 | 85.8 ± 1.8 | 1.0 ± 0.5 | 1.6 ± 0.6 | 0.5 ± 0.4 | 0.5 ± 0.4 | 8.0 ± 1.4 |

**ID4, by |η|** (where the own cluster ends up; % ± error)

| \|η\| | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| \|η\| 1.6-2.0 | 1,739 | 4.4 ± 0.5 | 2.1 ± 0.3 | 0.1 ± 0.1 | 90.9 ± 0.7 | 0.1 ± 0.1 | 1.8 ± 0.3 | 0.6 ± 0.2 | 0.0 ± 0.0 | 5.4 ± 0.5 |
| \|η\| 2.0-2.4 | 7,636 | 6.3 ± 0.3 | 1.8 ± 0.2 | 0.4 ± 0.1 | 86.6 ± 0.4 | 0.6 ± 0.1 | 3.1 ± 0.2 | 1.2 ± 0.1 | 0.0 ± 0.0 | 9.0 ± 0.3 |
| \|η\| above 2.4 | 387 | 7.0 ± 1.3 | 1.8 ± 0.7 | 0.3 ± 0.3 | 83.7 ± 1.9 | 0.5 ± 0.4 | 4.7 ± 1.1 | 2.1 ± 0.7 | 0.0 ± 0.0 | 12.9 ± 1.7 |

**IL3, by pT** (where the own cluster ends up; % ± error)

| pT | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| pT below 3 GeV | 17,895 | 6.5 ± 0.2 | 1.5 ± 0.1 | 0.0 ± 0.0 | 91.2 ± 0.2 | 0.2 ± 0.0 | 0.5 ± 0.1 | 0.1 ± 0.0 | 0.0 ± 0.0 | 2.3 ± 0.1 |
| pT 3-5 GeV | 5,839 | 6.1 ± 0.3 | 1.7 ± 0.2 | 0.0 ± 0.0 | 91.5 ± 0.4 | 0.1 ± 0.0 | 0.6 ± 0.1 | 0.1 ± 0.0 | 0.0 ± 0.0 | 2.7 ± 0.2 |
| pT above 5 GeV | 2,789 | 9.2 ± 0.5 | 1.7 ± 0.2 | 0.0 ± 0.0 | 88.0 ± 0.6 | 0.2 ± 0.1 | 0.7 ± 0.2 | 0.3 ± 0.1 | 0.0 ± 0.0 | 3.9 ± 0.4 |

**IL4, by pT** (where the own cluster ends up; % ± error)

| pT | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| pT below 3 GeV | 14,040 | 5.7 ± 0.2 | 1.5 ± 0.1 | 0.0 ± 0.0 | 92.3 ± 0.2 | 0.0 ± 0.0 | 0.4 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.1 ± 0.1 |
| pT 3-5 GeV | 4,678 | 6.0 ± 0.3 | 1.5 ± 0.2 | 0.0 ± 0.0 | 92.2 ± 0.4 | 0.0 ± 0.0 | 0.4 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.8 ± 0.1 |
| pT above 5 GeV | 2,320 | 8.1 ± 0.6 | 1.8 ± 0.3 | 0.0 ± 0.0 | 89.6 ± 0.6 | 0.0 ± 0.0 | 0.5 ± 0.1 | 0.1 ± 0.1 | 0.0 ± 0.0 | 3.0 ± 0.4 |

**ID3, by pT** (where the own cluster ends up; % ± error)

| pT | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| pT below 3 GeV | 10,248 | 4.8 ± 0.2 | 1.7 ± 0.1 | 0.2 ± 0.0 | 89.9 ± 0.3 | 0.7 ± 0.1 | 1.9 ± 0.1 | 0.7 ± 0.1 | 0.2 ± 0.0 | 5.7 ± 0.2 |
| pT 3-5 GeV | 3,049 | 7.5 ± 0.5 | 2.1 ± 0.3 | 0.1 ± 0.1 | 88.2 ± 0.6 | 0.3 ± 0.1 | 1.2 ± 0.2 | 0.5 ± 0.1 | 0.0 ± 0.0 | 5.9 ± 0.4 |
| pT above 5 GeV | 1,022 | 10.4 ± 1.0 | 1.9 ± 0.4 | 0.1 ± 0.1 | 85.2 ± 1.1 | 0.2 ± 0.1 | 1.3 ± 0.4 | 1.0 ± 0.3 | 0.0 ± 0.0 | 7.3 ± 0.8 |

**ID4, by pT** (where the own cluster ends up; % ± error)

| pT | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| pT below 3 GeV | 7,005 | 4.9 ± 0.3 | 1.9 ± 0.2 | 0.3 ± 0.1 | 87.9 ± 0.4 | 0.6 ± 0.1 | 3.1 ± 0.2 | 1.2 ± 0.1 | 0.0 ± 0.0 | 8.4 ± 0.3 |
| pT 3-5 GeV | 2,079 | 8.0 ± 0.6 | 1.5 ± 0.3 | 0.3 ± 0.1 | 86.7 ± 0.7 | 0.4 ± 0.1 | 2.3 ± 0.3 | 0.7 ± 0.2 | 0.0 ± 0.0 | 8.2 ± 0.6 |
| pT above 5 GeV | 678 | 10.9 ± 1.2 | 2.4 ± 0.6 | 0.4 ± 0.3 | 82.3 ± 1.5 | 0.0 ± 0.0 | 3.1 ± 0.7 | 0.9 ± 0.4 | 0.0 ± 0.0 | 11.2 ± 1.2 |

**IL3, by class** (where the own cluster ends up; % ± error)

| class | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| all matched tracks | 26,523 | 6.7 ± 0.2 | 1.6 ± 0.1 | 0.0 ± 0.0 | 90.9 ± 0.2 | 0.2 ± 0.0 | 0.5 ± 0.0 | 0.1 ± 0.0 | 0.0 ± 0.0 | 2.6 ± 0.1 |
| prompt | 24,102 | 4.9 ± 0.1 | 1.4 ± 0.1 | 0.0 ± 0.0 | 93.0 ± 0.2 | 0.1 ± 0.0 | 0.5 ± 0.0 | 0.1 ± 0.0 | 0.0 ± 0.0 | 1.7 ± 0.1 |
| b/c daughters | 1,076 | 5.1 ± 0.7 | 2.7 ± 0.5 | 0.1 ± 0.1 | 89.7 ± 0.9 | 0.3 ± 0.2 | 1.9 ± 0.4 | 0.3 ± 0.2 | 0.0 ± 0.0 | 3.9 ± 0.6 |
| displaced (not b/c), produced beyond 5 cm | 821 | 61.0 ± 1.7 | 3.0 ± 0.6 | 0.0 ± 0.0 | 34.0 ± 1.7 | 0.9 ± 0.3 | 0.9 ± 0.3 | 0.2 ± 0.2 | 0.0 ± 0.0 | 26.6 ± 1.5 |

**IL4, by class** (where the own cluster ends up; % ± error)

| class | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| all matched tracks | 21,038 | 6.0 ± 0.2 | 1.5 ± 0.1 | 0.0 ± 0.0 | 92.0 ± 0.2 | 0.0 ± 0.0 | 0.4 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.3 ± 0.1 |
| prompt | 19,157 | 5.0 ± 0.2 | 1.3 ± 0.1 | 0.0 ± 0.0 | 93.3 ± 0.2 | 0.0 ± 0.0 | 0.3 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.8 ± 0.1 |
| b/c daughters | 899 | 5.8 ± 0.8 | 2.4 ± 0.5 | 0.0 ± 0.0 | 90.4 ± 1.0 | 0.0 ± 0.0 | 1.3 ± 0.4 | 0.0 ± 0.0 | 0.0 ± 0.0 | 2.9 ± 0.6 |
| displaced (not b/c), produced beyond 5 cm | 585 | 40.7 ± 2.0 | 5.6 ± 1.0 | 0.0 ± 0.0 | 51.8 ± 2.1 | 0.9 ± 0.4 | 1.0 ± 0.4 | 0.0 ± 0.0 | 0.0 ± 0.0 | 12.1 ± 1.4 |

**ID3, by class** (where the own cluster ends up; % ± error)

| class | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| all matched tracks | 14,319 | 5.7 ± 0.2 | 1.8 ± 0.1 | 0.1 ± 0.0 | 89.2 ± 0.3 | 0.6 ± 0.1 | 1.7 ± 0.1 | 0.6 ± 0.1 | 0.2 ± 0.0 | 5.8 ± 0.2 |
| prompt | 12,492 | 0.2 ± 0.0 | 1.6 ± 0.1 | 0.1 ± 0.0 | 95.2 ± 0.2 | 0.6 ± 0.1 | 1.7 ± 0.1 | 0.6 ± 0.1 | 0.1 ± 0.0 | 2.9 ± 0.2 |
| b/c daughters | 256 | 0.8 ± 0.6 | 0.4 ± 0.4 | 0.0 ± 0.0 | 95.7 ± 1.3 | 0.0 ± 0.0 | 2.7 ± 1.0 | 0.4 ± 0.4 | 0.0 ± 0.0 | 3.9 ± 1.2 |
| displaced (not b/c), produced beyond 5 cm | 1,125 | 71.0 ± 1.4 | 3.1 ± 0.5 | 0.2 ± 0.1 | 21.4 ± 1.2 | 0.6 ± 0.2 | 1.6 ± 0.4 | 1.4 ± 0.4 | 0.6 ± 0.2 | 38.4 ± 1.5 |

**ID4, by class** (where the own cluster ends up; % ± error)

| class | crossings | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | kept top another particle's |
|---|---|---|---|---|---|---|---|---|---|---|
| all matched tracks | 9,762 | 6.0 ± 0.2 | 1.8 ± 0.1 | 0.3 ± 0.1 | 87.2 ± 0.3 | 0.5 ± 0.1 | 3.0 ± 0.2 | 1.1 ± 0.1 | 0.0 ± 0.0 | 8.5 ± 0.3 |
| prompt | 8,431 | 0.1 ± 0.0 | 1.5 ± 0.1 | 0.4 ± 0.1 | 94.1 ± 0.3 | 0.3 ± 0.1 | 2.7 ± 0.2 | 0.9 ± 0.1 | 0.0 ± 0.0 | 4.7 ± 0.2 |
| b/c daughters | 132 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 94.7 ± 2.0 | 0.0 ± 0.0 | 4.5 ± 1.8 | 0.8 ± 0.8 | 0.0 ± 0.0 | 5.3 ± 2.0 |
| displaced (not b/c), produced beyond 5 cm | 855 | 67.6 ± 1.6 | 4.2 ± 0.7 | 0.5 ± 0.2 | 20.2 ± 1.4 | 1.4 ± 0.4 | 4.1 ± 0.7 | 2.0 ± 0.5 | 0.0 ± 0.0 | 46.3 ± 1.7 |

## 2. Coverage of a pre-selection, per surface (combined test; crossings with an own cluster on the surface; % ± error)

| surface | crossings with an own cluster | top 2 by score | top 4 by score | nearest 4 slots | all slots | slots |
|---|---|---|---|---|---|---|
| IL3 | 24,747 | 98.2 ± 0.1 | 98.3 ± 0.1 | 98.3 ± 0.1 | 98.3 ± 0.1 | 8 |
| IL4 | 19,767 | 98.3 ± 0.1 | 98.4 ± 0.1 | 98.4 ± 0.1 | 98.4 ± 0.1 | 4 |
| ID3 | 13,497 | 97.1 ± 0.1 | 97.8 ± 0.1 | 97.2 ± 0.1 | 97.9 ± 0.1 | 8 |
| ID4 | 9,177 | 96.5 ± 0.2 | 97.7 ± 0.2 | 97.7 ± 0.2 | 97.7 ± 0.2 | 4 |

**Coverage by |η|** (per surface: top 2 / top 4 by score / nearest 4 / all slots, %; crossings with an own cluster in brackets)

| \|η\| | IL3 | IL4 | ID3 | ID4 |
|---|---|---|---|---|
| \|η\| 0.0-0.4 | 98.3 / 98.4 / 98.4 / 98.4 (7,227) | 98.3 / 98.3 / 98.3 / 98.3 (7,217) | — | — |
| \|η\| 0.4-0.8 | 98.5 / 98.6 / 98.6 / 98.6 (6,996) | 98.6 / 98.6 / 98.6 / 98.6 (6,940) | — | — |
| \|η\| 0.8-1.2 | 97.8 / 97.9 / 97.9 / 97.9 (6,621) | 98.0 / 98.1 / 98.1 / 98.1 (5,052) | — | — |
| \|η\| 1.2-1.6 | 98.1 / 98.3 / 98.1 / 98.3 (3,722) | 99.1 / 99.1 / 99.1 / 99.1 (558) | 98.1 / 98.1 / 98.1 / 98.1 (210) | — |
| \|η\| 1.6-2.0 | 98.3 / 98.9 / 98.9 / 98.9 (181) | — | 97.8 / 98.3 / 98.2 / 98.3 (5,760) | 97.1 / 97.8 / 97.8 / 97.8 (1,662) |
| \|η\| 2.0-2.4 | — | — | 96.6 / 97.4 / 96.4 / 97.7 (7,171) | 96.4 / 97.6 / 97.6 / 97.6 (7,155) |
| \|η\| above 2.4 | — | — | 96.1 / 96.6 / 96.9 / 97.2 (356) | 95.6 / 97.8 / 97.8 / 97.8 (360) |

**Coverage by pT** (per surface: top 2 / top 4 by score / nearest 4 / all slots, %; crossings with an own cluster in brackets)

| pT | IL3 | IL4 | ID3 | ID4 |
|---|---|---|---|---|
| pT below 3 GeV | 98.3 / 98.4 / 98.3 / 98.4 (16,734) | 98.4 / 98.4 / 98.4 / 98.4 (13,236) | 97.1 / 97.8 / 97.2 / 98.1 (9,761) | 96.4 / 97.7 / 97.7 / 97.7 (6,661) |
| pT 3-5 GeV | 98.1 / 98.2 / 98.2 / 98.2 (5,481) | 98.5 / 98.5 / 98.5 / 98.5 (4,398) | 97.0 / 97.6 / 97.2 / 97.6 (2,820) | 97.2 / 98.0 / 98.0 / 98.0 (1,912) |
| pT above 5 GeV | 97.8 / 98.1 / 98.0 / 98.1 (2,532) | 98.0 / 98.1 / 98.1 / 98.1 (2,133) | 96.7 / 97.8 / 97.7 / 97.8 (916) | 95.9 / 96.9 / 96.9 / 96.9 (604) |

**Coverage by class** (per surface: top 2 / top 4 by score / nearest 4 / all slots, %; crossings with an own cluster in brackets)

| class | IL3 | IL4 | ID3 | ID4 |
|---|---|---|---|---|
| all matched tracks | 98.2 / 98.3 / 98.3 / 98.3 (24,747) | 98.3 / 98.4 / 98.4 / 98.4 (19,767) | 97.1 / 97.8 / 97.2 / 97.9 (13,497) | 96.5 / 97.7 / 97.7 / 97.7 (9,177) |
| prompt | 98.4 / 98.5 / 98.5 / 98.5 (22,912) | 98.6 / 98.6 / 98.6 / 98.6 (18,196) | 97.6 / 98.2 / 97.6 / 98.3 (12,472) | 97.3 / 98.2 / 98.2 / 98.2 (8,424) |
| b/c daughters | 96.8 / 97.1 / 96.9 / 97.1 (1,021) | 97.4 / 97.4 / 97.4 / 97.4 (847) | 99.2 / 99.6 / 99.6 / 99.6 (254) | 99.2 / 100.0 / 100.0 / 100.0 (132) |
| displaced (not b/c), produced beyond 5 cm | 91.6 / 92.2 / 92.2 / 92.2 (320) | 90.5 / 90.5 / 90.5 / 90.5 (347) | 81.6 / 86.5 / 85.3 / 88.7 (326) | 79.4 / 85.6 / 85.6 / 85.6 (277) |

## 3. The pair (the two innermost outer surfaces crossed; tracks with an own cluster on both; combined test; % ± error)

| pair | tracks crossing both | with an own cluster on both | kept top × kept top (today) | top 2 × top 2 by score | top 4 × top 4 by score | nearest 4 × nearest 4 | all slots × all slots |
|---|---|---|---|---|---|---|---|
| all pairs | 30,800 | 28,238 | 95.7 ± 0.1 | 97.4 ± 0.1 | 97.8 ± 0.1 | 97.6 ± 0.1 | 97.9 ± 0.1 |
| ID3 + ID4 | 9,762 | 9,100 | 91.8 ± 0.3 | 95.6 ± 0.2 | 97.0 ± 0.2 | 96.4 ± 0.2 | 97.2 ± 0.2 |
| IL3 + IL4 | 21,038 | 19,138 | 97.5 ± 0.1 | 98.2 ± 0.1 | 98.2 ± 0.1 | 98.2 ± 0.1 | 98.2 ± 0.1 |

**Tracks crossing only one outer surface** (matched tracks crossing at least one; no pair is possible)

| \|η\| | tracks crossing an outer surface | exactly one |
|---|---|---|
| \|η\| 0.0-0.4 | 7,539 | 0.0 ± 0.0 |
| \|η\| 0.4-0.8 | 7,301 | 0.7 ± 0.1 |
| \|η\| 0.8-1.2 | 7,027 | 21.9 ± 0.5 |
| \|η\| 1.2-1.6 | 4,583 | 83.3 ± 0.6 |
| \|η\| 1.6-2.0 | 6,290 | 72.4 ± 0.6 |
| \|η\| 2.0-2.4 | 7,715 | 1.0 ± 0.1 |
| \|η\| above 2.4 | 387 | 0.0 ± 0.0 |

**The pair by |η|** (all pair types together)

| \|η\| | tracks with an own cluster on both | kept top × kept top (today) | top 2 × top 2 by score | top 4 × top 4 by score | nearest 4 × nearest 4 | all slots × all slots |
|---|---|---|---|---|---|---|
| \|η\| 0.0-0.4 | 6,995 | 97.7 ± 0.2 | 98.3 ± 0.2 | 98.3 ± 0.2 | 98.3 ± 0.2 | 98.3 ± 0.2 |
| \|η\| 0.4-0.8 | 6,710 | 97.9 ± 0.2 | 98.5 ± 0.2 | 98.5 ± 0.1 | 98.5 ± 0.1 | 98.5 ± 0.1 |
| \|η\| 0.8-1.2 | 4,894 | 96.8 ± 0.3 | 97.7 ± 0.2 | 97.7 ± 0.2 | 97.7 ± 0.2 | 97.7 ± 0.2 |
| \|η\| 1.2-1.6 | 539 | 97.6 ± 0.7 | 98.3 ± 0.6 | 98.3 ± 0.6 | 98.1 ± 0.6 | 98.3 ± 0.6 |
| \|η\| 1.6-2.0 | 1,650 | 94.8 ± 0.5 | 97.0 ± 0.4 | 97.8 ± 0.4 | 97.6 ± 0.4 | 97.8 ± 0.4 |
| \|η\| 2.0-2.4 | 7,094 | 91.2 ± 0.3 | 95.3 ± 0.3 | 96.9 ± 0.2 | 96.1 ± 0.2 | 97.1 ± 0.2 |
| \|η\| above 2.4 | 356 | 89.3 ± 1.6 | 95.2 ± 1.1 | 96.3 ± 1.0 | 96.6 ± 1.0 | 96.9 ± 0.9 |

**The pair by pT** (all pair types together)

| pT | tracks with an own cluster on both | kept top × kept top (today) | top 2 × top 2 by score | top 4 × top 4 by score | nearest 4 × nearest 4 | all slots × all slots |
|---|---|---|---|---|---|---|
| pT below 3 GeV | 19,414 | 95.5 ± 0.1 | 97.3 ± 0.1 | 97.8 ± 0.1 | 97.6 ± 0.1 | 97.9 ± 0.1 |
| pT 3-5 GeV | 6,167 | 96.4 ± 0.2 | 97.7 ± 0.2 | 98.0 ± 0.2 | 97.9 ± 0.2 | 98.0 ± 0.2 |
| pT above 5 GeV | 2,657 | 95.6 ± 0.4 | 97.0 ± 0.3 | 97.6 ± 0.3 | 97.6 ± 0.3 | 97.6 ± 0.3 |

**The pair by class** (all pair types together)

| class | tracks with an own cluster on both | kept top × kept top (today) | top 2 × top 2 by score | top 4 × top 4 by score | nearest 4 × nearest 4 | all slots × all slots |
|---|---|---|---|---|---|---|
| all matched tracks | 28,238 | 95.7 ± 0.1 | 97.4 ± 0.1 | 97.8 ± 0.1 | 97.6 ± 0.1 | 97.9 ± 0.1 |
| prompt | 26,137 | 96.2 ± 0.1 | 97.7 ± 0.1 | 98.1 ± 0.1 | 97.9 ± 0.1 | 98.2 ± 0.1 |
| b/c daughters | 958 | 94.7 ± 0.7 | 97.1 ± 0.5 | 97.4 ± 0.5 | 97.4 ± 0.5 | 97.4 ± 0.5 |
| displaced (not b/c), produced beyond 5 cm | 436 | 76.1 ± 2.0 | 83.5 ± 1.8 | 87.2 ± 1.6 | 86.7 ± 1.6 | 88.3 ± 1.5 |

## 4. Slot counts and overflow (combined test, all matched crossings: the share with more clusters in the window than slots)

| surface | window | slots | crossings | overflow |
|---|---|---|---|---|
| IL1 | OT-only window, candidate tables | 64 | 45,336 | 19.27 ± 0.19 |
| IL1 | narrowed window, today's step 2 | 8 | 45,325 | 48.96 ± 0.23 |
| IL2 | OT-only window, candidate tables | 32 | 36,223 | 2.39 ± 0.08 |
| IL2 | narrowed window, today's step 2 | 4 | 36,229 | 25.07 ± 0.23 |
| IL3 | OT-only window, candidate tables | 16 | 26,523 | 0.11 ± 0.02 |
| IL3 | OT-only window, today's step 1 | 8 | 26,523 | 0.78 ± 0.05 |
| IL4 | OT-only window, candidate tables | 4 | 21,038 | 0.39 ± 0.04 |
| IL4 | OT-only window, today's step 1 | 4 | 21,038 | 0.39 ± 0.04 |
| ID1 | OT-only window, candidate tables | 64 | 22,624 | 0.07 ± 0.02 |
| ID1 | narrowed window, today's step 2 | 8 | 22,639 | 20.25 ± 0.27 |
| ID2 | OT-only window, candidate tables | 32 | 18,538 | 2.16 ± 0.11 |
| ID2 | narrowed window, today's step 2 | 4 | 18,535 | 27.73 ± 0.33 |
| ID3 | OT-only window, candidate tables | 16 | 14,319 | 3.00 ± 0.14 |
| ID3 | OT-only window, today's step 1 | 8 | 14,319 | 20.01 ± 0.33 |
| ID4 | OT-only window, candidate tables | 8 | 9,762 | 6.60 ± 0.25 |
| ID4 | OT-only window, today's step 1 | 4 | 9,762 | 29.18 ± 0.46 |
