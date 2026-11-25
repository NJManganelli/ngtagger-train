# Wider outer windows, a pair ranker and the region question: tables

Companion of `TRAINING_STUDY.md`, section "Wider outer windows, a pair ranker beside today's outer scorers, and the region question";
plan `OUTER_WINDOWS_AND_PAIR_RANKER_PLAN.md`. Matched tracks; % ± binomial error unless said otherwise. Test = TTbar 9, 10 + H→ττ 5;
validation = TTbar 8 + H→ττ 4. A member is right when an own cluster is chosen, or nothing is chosen on a surface where the track
has no own cluster at all, or the surface is not crossed.

## A1. Window targets, validation

| target | surface | crossings | own outside the window | window count mean / 95 % / 99 % | overflow beyond 8 / 4 / 8 / 4 | overflow beyond 16 / 8 / 16 / 8 | own beyond 8 / 4 / 8 / 4 | own beyond 16 / 8 / 16 / 8 |
|---|---|---|---|---|---|---|---|---|
| 98 % | IL3 | 15,313 | 1.58 ± 0.10 | 1.8 / 4 / 7 | 0.6 ± 0.1 | 0.1 ± 0.0 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| 98 % | IL4 | 12,231 | 1.47 ± 0.11 | 1.2 / 2 / 3 | 0.2 ± 0.0 | 0.0 ± 0.0 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| 98 % | ID3 | 8,763 | 1.61 ± 0.13 | 5.4 / 15 / 21 | 19.9 ± 0.4 | 3.0 ± 0.2 | 0.18 ± 0.05 | 0.00 ± 0.00 |
| 98 % | ID4 | 6,013 | 1.66 ± 0.16 | 3.8 / 9 / 14 | 29.2 ± 0.6 | 6.6 ± 0.3 | 0.42 ± 0.08 | 0.05 ± 0.03 |
| 99 % | IL3 | 15,313 | 0.56 ± 0.06 | 5.0 / 12 / 22 | 11.4 ± 0.3 | 2.2 ± 0.1 | 0.03 ± 0.01 | 0.01 ± 0.01 |
| 99 % | IL4 | 12,231 | 0.51 ± 0.06 | 2.5 / 6 / 9 | 10.9 ± 0.3 | 1.1 ± 0.1 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| 99 % | ID3 | 8,763 | 0.62 ± 0.08 | 10.5 / 25 / 34 | 50.9 ± 0.5 | 18.1 ± 0.4 | 0.47 ± 0.07 | 0.09 ± 0.03 |
| 99 % | ID4 | 6,013 | 0.62 ± 0.10 | 6.5 / 15 / 22 | 61.1 ± 0.6 | 26.2 ± 0.6 | 0.70 ± 0.11 | 0.15 ± 0.05 |
| 99.5 % | IL3 | 15,313 | 0.16 ± 0.03 | 22.7 / 37 / 80 | 87.7 ± 0.3 | 54.8 ± 0.4 | 0.20 ± 0.04 | 0.07 ± 0.02 |
| 99.5 % | IL4 | 12,231 | 0.09 ± 0.03 | 11.5 / 24 / 51 | 88.2 ± 0.3 | 59.5 ± 0.4 | 0.21 ± 0.04 | 0.09 ± 0.03 |
| 99.5 % | ID3 | 8,763 | 0.25 ± 0.05 | 21.4 / 49 / 71 | 79.7 ± 0.4 | 55.6 ± 0.5 | 0.67 ± 0.09 | 0.14 ± 0.04 |
| 99.5 % | ID4 | 6,013 | 0.17 ± 0.05 | 13.5 / 28 / 37 | 90.3 ± 0.4 | 70.8 ± 0.6 | 0.98 ± 0.13 | 0.32 ± 0.07 |
| 99.8 % | IL3 | 15,313 | 0.12 ± 0.03 | 28.4 / 48 / 82 | 91.1 ± 0.2 | 70.5 ± 0.4 | 0.22 ± 0.04 | 0.08 ± 0.02 |
| 99.8 % | IL4 | 12,231 | 0.07 ± 0.02 | 14.0 / 32 / 54 | 91.4 ± 0.3 | 70.5 ± 0.4 | 0.25 ± 0.04 | 0.11 ± 0.03 |
| 99.8 % | ID3 | 8,763 | 0.16 ± 0.04 | 27.5 / 61 / 87 | 87.6 ± 0.4 | 68.2 ± 0.5 | 0.75 ± 0.09 | 0.19 ± 0.05 |
| 99.8 % | ID4 | 6,013 | 0.13 ± 0.05 | 17.5 / 37 / 49 | 92.2 ± 0.3 | 79.3 ± 0.5 | 1.00 ± 0.13 | 0.32 ± 0.07 |

## A1. Window targets, test

| target | surface | crossings | own outside the window | window count mean / 95 % / 99 % | overflow beyond 8 / 4 / 8 / 4 | overflow beyond 16 / 8 / 16 / 8 | own beyond 8 / 4 / 8 / 4 | own beyond 16 / 8 / 16 / 8 |
|---|---|---|---|---|---|---|---|---|
| 98 % | IL3 | 26,523 | 1.57 ± 0.08 | 1.9 / 5 / 8 | 0.8 ± 0.1 | 0.1 ± 0.0 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| 98 % | IL4 | 21,038 | 1.54 ± 0.08 | 1.2 / 2 / 4 | 0.4 ± 0.0 | 0.0 ± 0.0 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| 98 % | ID3 | 14,319 | 1.79 ± 0.11 | 5.5 / 14 / 21 | 20.0 ± 0.3 | 3.0 ± 0.1 | 0.14 ± 0.03 | 0.03 ± 0.01 |
| 98 % | ID4 | 9,762 | 1.84 ± 0.14 | 3.7 / 9 / 13 | 29.2 ± 0.5 | 6.6 ± 0.3 | 0.35 ± 0.06 | 0.02 ± 0.01 |
| 99 % | IL3 | 26,523 | 0.61 ± 0.05 | 5.1 / 12 / 23 | 12.5 ± 0.2 | 2.2 ± 0.1 | 0.03 ± 0.01 | 0.00 ± 0.00 |
| 99 % | IL4 | 21,038 | 0.62 ± 0.05 | 2.5 / 6 / 9 | 10.9 ± 0.2 | 1.1 ± 0.1 | 0.01 ± 0.01 | 0.00 ± 0.00 |
| 99 % | ID3 | 14,319 | 0.76 ± 0.07 | 10.6 / 25 / 34 | 52.3 ± 0.4 | 18.1 ± 0.3 | 0.44 ± 0.06 | 0.13 ± 0.03 |
| 99 % | ID4 | 9,762 | 0.65 ± 0.08 | 6.5 / 15 / 21 | 60.3 ± 0.5 | 26.3 ± 0.4 | 0.74 ± 0.09 | 0.10 ± 0.03 |
| 99.5 % | IL3 | 26,523 | 0.21 ± 0.03 | 23.5 / 38 / 166 | 87.7 ± 0.2 | 55.5 ± 0.3 | 0.22 ± 0.03 | 0.06 ± 0.01 |
| 99.5 % | IL4 | 21,038 | 0.24 ± 0.03 | 11.6 / 24 / 53 | 88.2 ± 0.2 | 60.2 ± 0.3 | 0.17 ± 0.03 | 0.04 ± 0.01 |
| 99.5 % | ID3 | 14,319 | 0.28 ± 0.04 | 21.7 / 51 / 74 | 80.1 ± 0.3 | 56.0 ± 0.4 | 0.72 ± 0.07 | 0.29 ± 0.05 |
| 99.5 % | ID4 | 9,762 | 0.18 ± 0.04 | 13.6 / 28 / 37 | 90.9 ± 0.3 | 71.0 ± 0.5 | 1.11 ± 0.11 | 0.32 ± 0.06 |
| 99.8 % | IL3 | 26,523 | 0.17 ± 0.03 | 29.2 / 50 / 178 | 91.0 ± 0.2 | 70.4 ± 0.3 | 0.25 ± 0.03 | 0.08 ± 0.02 |
| 99.8 % | IL4 | 21,038 | 0.20 ± 0.03 | 14.2 / 32 / 55 | 91.2 ± 0.2 | 70.6 ± 0.3 | 0.18 ± 0.03 | 0.07 ± 0.02 |
| 99.8 % | ID3 | 14,319 | 0.21 ± 0.04 | 27.8 / 62 / 89 | 88.3 ± 0.3 | 68.8 ± 0.4 | 0.78 ± 0.07 | 0.34 ± 0.05 |
| 99.8 % | ID4 | 9,762 | 0.14 ± 0.04 | 17.8 / 38 / 50 | 93.0 ± 0.3 | 79.2 ± 0.4 | 1.14 ± 0.11 | 0.35 ± 0.06 |

**The choice (validation):** slots grow where the own cluster beyond today's slots exceeds 0.2 % of crossings; then the most own clusters in the slots (ties within one error to the narrower window).

| target | slots IL3 / IL4 / ID3 / ID4 | own in the slots, four surfaces (validation) |
|---|---|---|
| 98 % | 8 / 4 / 8 / 8 | 92.55 ± 0.13 % |
| 99 % | 8 / 4 / 16 / 8 | 93.54 ± 0.12 % |
| 99.5 % | 16 / 8 / 16 / 8 | 93.88 ± 0.12 % |
| 99.8 % | 16 / 8 / 16 / 8 | 93.90 ± 0.12 % |

Chosen: **99.5 %**.

## A2. Outer scorers, test: per surface (all matched crossings)

| scorer | surface | own kept | own outside the window | own beyond the slots | kept top another particle's | member right |
|---|---|---|---|---|---|---|
| today (98 %, slots 8 / 4 / 8 / 4) | IL3 | 90.9 ± 0.2 | 1.57 ± 0.08 | 0.00 ± 0.00 | 2.6 ± 0.1 | 97.2 ± 0.1 |
| today (98 %, slots 8 / 4 / 8 / 4) | IL4 | 92.0 ± 0.2 | 1.54 ± 0.08 | 0.00 ± 0.00 | 1.3 ± 0.1 | 98.7 ± 0.1 |
| today (98 %, slots 8 / 4 / 8 / 4) | ID3 | 89.2 ± 0.3 | 1.79 ± 0.11 | 0.14 ± 0.03 | 5.8 ± 0.2 | 93.2 ± 0.2 |
| today (98 %, slots 8 / 4 / 8 / 4) | ID4 | 87.2 ± 0.3 | 1.84 ± 0.14 | 0.35 ± 0.06 | 8.5 ± 0.3 | 90.8 ± 0.3 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | IL3 | 91.6 ± 0.2 | 0.61 ± 0.05 | 0.03 ± 0.01 | 2.4 ± 0.1 | 97.3 ± 0.1 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | IL4 | 92.6 ± 0.2 | 0.62 ± 0.05 | 0.01 ± 0.01 | 1.6 ± 0.1 | 98.3 ± 0.1 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | ID3 | 89.2 ± 0.3 | 0.76 ± 0.07 | 0.13 ± 0.03 | 6.1 ± 0.2 | 92.5 ± 0.2 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | ID4 | 87.0 ± 0.3 | 0.65 ± 0.08 | 0.10 ± 0.03 | 8.9 ± 0.3 | 89.9 ± 0.3 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | IL3 | 91.5 ± 0.2 | 0.21 ± 0.03 | 0.06 ± 0.01 | 2.5 ± 0.1 | 96.9 ± 0.1 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | IL4 | 92.6 ± 0.2 | 0.24 ± 0.03 | 0.04 ± 0.01 | 1.6 ± 0.1 | 98.0 ± 0.1 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | ID3 | 89.1 ± 0.3 | 0.28 ± 0.04 | 0.29 ± 0.05 | 6.2 ± 0.2 | 92.2 ± 0.2 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | ID4 | 87.1 ± 0.3 | 0.18 ± 0.04 | 0.32 ± 0.06 | 9.0 ± 0.3 | 89.8 ± 0.3 |
| retrained, 99.5 %, with a region input | IL3 | 91.5 ± 0.2 | 0.21 ± 0.03 | 0.06 ± 0.01 | 2.5 ± 0.1 | 96.9 ± 0.1 |
| retrained, 99.5 %, with a region input | IL4 | 92.6 ± 0.2 | 0.24 ± 0.03 | 0.04 ± 0.01 | 1.6 ± 0.1 | 98.0 ± 0.1 |
| retrained, 99.5 %, with a region input | ID3 | 89.1 ± 0.3 | 0.28 ± 0.04 | 0.29 ± 0.05 | 6.2 ± 0.2 | 92.2 ± 0.2 |
| retrained, 99.5 %, with a region input | ID4 | 87.1 ± 0.3 | 0.18 ± 0.04 | 0.32 ± 0.06 | 9.0 ± 0.3 | 89.8 ± 0.3 |

## A2. Outer scorers, validation: per surface (all matched crossings)

| scorer | surface | own kept | own outside the window | own beyond the slots | kept top another particle's | member right |
|---|---|---|---|---|---|---|
| today (98 %, slots 8 / 4 / 8 / 4) | IL3 | 91.4 ± 0.2 | 1.58 ± 0.10 | 0.00 ± 0.00 | 2.3 ± 0.1 | 97.6 ± 0.1 |
| today (98 %, slots 8 / 4 / 8 / 4) | IL4 | 92.6 ± 0.2 | 1.47 ± 0.11 | 0.00 ± 0.00 | 1.4 ± 0.1 | 98.5 ± 0.1 |
| today (98 %, slots 8 / 4 / 8 / 4) | ID3 | 89.2 ± 0.3 | 1.61 ± 0.13 | 0.18 ± 0.05 | 6.1 ± 0.3 | 92.6 ± 0.3 |
| today (98 %, slots 8 / 4 / 8 / 4) | ID4 | 87.6 ± 0.4 | 1.66 ± 0.16 | 0.42 ± 0.08 | 8.2 ± 0.4 | 91.1 ± 0.4 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | IL3 | 92.1 ± 0.2 | 0.56 ± 0.06 | 0.03 ± 0.01 | 2.2 ± 0.1 | 97.6 ± 0.1 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | IL4 | 93.2 ± 0.2 | 0.51 ± 0.06 | 0.00 ± 0.00 | 1.7 ± 0.1 | 98.1 ± 0.1 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | ID3 | 89.3 ± 0.3 | 0.62 ± 0.08 | 0.09 ± 0.03 | 6.0 ± 0.3 | 92.3 ± 0.3 |
| retrained, 99 % (slots 8 / 4 / 16 / 8) | ID4 | 87.2 ± 0.4 | 0.62 ± 0.10 | 0.15 ± 0.05 | 9.0 ± 0.4 | 89.8 ± 0.4 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | IL3 | 92.0 ± 0.2 | 0.16 ± 0.03 | 0.07 ± 0.02 | 2.2 ± 0.1 | 97.4 ± 0.1 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | IL4 | 93.2 ± 0.2 | 0.09 ± 0.03 | 0.09 ± 0.03 | 1.6 ± 0.1 | 98.0 ± 0.1 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | ID3 | 89.4 ± 0.3 | 0.25 ± 0.05 | 0.14 ± 0.04 | 6.1 ± 0.3 | 92.1 ± 0.3 |
| retrained, 99.5 % (slots 16 / 8 / 16 / 8) | ID4 | 87.9 ± 0.4 | 0.17 ± 0.05 | 0.32 ± 0.07 | 8.2 ± 0.4 | 90.6 ± 0.4 |
| retrained, 99.5 %, with a region input | IL3 | 92.0 ± 0.2 | 0.16 ± 0.03 | 0.07 ± 0.02 | 2.2 ± 0.1 | 97.4 ± 0.1 |
| retrained, 99.5 %, with a region input | IL4 | 93.2 ± 0.2 | 0.09 ± 0.03 | 0.09 ± 0.03 | 1.6 ± 0.1 | 98.0 ± 0.1 |
| retrained, 99.5 %, with a region input | ID3 | 89.4 ± 0.3 | 0.25 ± 0.05 | 0.14 ± 0.04 | 6.1 ± 0.3 | 92.1 ± 0.3 |
| retrained, 99.5 %, with a region input | ID4 | 87.9 ± 0.4 | 0.17 ± 0.05 | 0.32 ± 0.07 | 8.2 ± 0.4 | 90.6 ± 0.4 |

**Outer scorers by |η|, test** (own kept / member right, %)

| \|η\| | surface | today (98 %, slots 8 / 4 / 8 / 4) | retrained, 99 % (slots 8 / 4 / 16 / 8) | retrained, 99.5 % (slots 16 / 8 / 16 / 8) | retrained, 99.5 %, with a region input |
|---|---|---|---|---|---|
| 0.0-0.4 | IL3 | 93.9 / 98.1 | 94.6 / 98.1 | 94.5 / 97.7 | 94.5 / 97.7 |
| 0.0-0.4 | IL4 | 93.6 / 98.8 | 94.4 / 98.4 | 94.3 / 98.1 | 94.3 / 98.1 |
| 0.4-0.8 | IL3 | 94.0 / 98.0 | 94.5 / 98.0 | 94.5 / 97.9 | 94.5 / 97.9 |
| 0.4-0.8 | IL4 | 94.1 / 99.0 | 94.6 / 98.4 | 94.6 / 98.3 | 94.6 / 98.3 |
| 0.8-1.2 | IL3 | 91.3 / 97.0 | 92.2 / 97.1 | 92.2 / 96.8 | 92.2 / 96.8 |
| 0.8-1.2 | IL4 | 89.7 / 98.4 | 90.5 / 98.0 | 90.5 / 97.7 | 90.5 / 97.7 |
| 1.2-1.6 | IL3 | 82.2 / 95.0 | 82.7 / 95.2 | 82.3 / 94.7 | 82.3 / 94.7 |
| 1.2-1.6 | IL4 | 71.9 / 97.0 | 72.3 / 96.7 | 71.7 / 97.0 | 71.7 / 97.0 |
| 1.2-1.6 | ID3 | 91.9 / 96.4 | 91.9 / 96.0 | 91.9 / 95.5 | 91.9 / 95.5 |
| 1.6-2.0 | IL3 | 59.3 / 93.9 | 58.9 / 93.3 | 57.6 / 90.2 | 57.6 / 90.2 |
| 1.6-2.0 | ID3 | 91.6 / 94.4 | 91.7 / 94.1 | 91.5 / 93.8 | 91.5 / 93.8 |
| 1.6-2.0 | ID4 | 90.9 / 94.4 | 91.0 / 93.4 | 90.9 / 93.0 | 90.9 / 93.0 |
| 2.0-2.4 | ID3 | 87.4 / 92.3 | 87.4 / 91.3 | 87.3 / 91.0 | 87.3 / 91.0 |
| 2.0-2.4 | ID4 | 86.6 / 90.2 | 86.3 / 89.3 | 86.3 / 89.2 | 86.3 / 89.2 |
| above 2.4 | ID3 | 85.8 / 90.7 | 86.8 / 91.2 | 86.3 / 89.9 | 86.3 / 89.9 |
| above 2.4 | ID4 | 83.7 / 86.0 | 83.7 / 86.3 | 84.8 / 86.6 | 84.8 / 86.6 |

**Outer scorers by pT, test** (own kept / member right, %)

| pT | surface | today (98 %, slots 8 / 4 / 8 / 4) | retrained, 99 % (slots 8 / 4 / 16 / 8) | retrained, 99.5 % (slots 16 / 8 / 16 / 8) | retrained, 99.5 %, with a region input |
|---|---|---|---|---|---|
| pT below 3 GeV | IL3 | 91.2 / 97.5 | 91.9 / 97.5 | 91.7 / 97.1 | 91.7 / 97.1 |
| pT below 3 GeV | IL4 | 92.3 / 98.8 | 93.0 / 98.4 | 92.9 / 98.2 | 92.9 / 98.2 |
| pT below 3 GeV | ID3 | 89.9 / 93.2 | 89.8 / 92.6 | 89.6 / 92.3 | 89.6 / 92.3 |
| pT below 3 GeV | ID4 | 87.9 / 90.8 | 87.6 / 90.1 | 87.5 / 89.8 | 87.5 / 89.8 |
| pT 3-5 GeV | IL3 | 91.5 / 97.2 | 92.2 / 97.2 | 92.2 / 97.0 | 92.2 / 97.0 |
| pT 3-5 GeV | IL4 | 92.2 / 99.2 | 92.7 / 98.7 | 92.7 / 98.3 | 92.7 / 98.3 |
| pT 3-5 GeV | ID3 | 88.2 / 93.5 | 88.5 / 92.6 | 88.8 / 92.5 | 88.8 / 92.5 |
| pT 3-5 GeV | ID4 | 86.7 / 91.2 | 86.4 / 89.9 | 86.8 / 90.5 | 86.8 / 90.5 |
| pT above 5 GeV | IL3 | 88.0 / 95.8 | 88.6 / 95.8 | 88.8 / 95.7 | 88.8 / 95.7 |
| pT above 5 GeV | IL4 | 89.6 / 96.9 | 90.2 / 96.3 | 90.3 / 96.6 | 90.3 / 96.6 |
| pT above 5 GeV | ID3 | 85.2 / 92.4 | 85.9 / 91.6 | 85.6 / 90.7 | 85.6 / 90.7 |
| pT above 5 GeV | ID4 | 82.3 / 88.8 | 82.9 / 87.9 | 83.2 / 87.3 | 83.2 / 87.3 |

**Outer scorers by class, test** (own kept / member right, %)

| class | surface | today (98 %, slots 8 / 4 / 8 / 4) | retrained, 99 % (slots 8 / 4 / 16 / 8) | retrained, 99.5 % (slots 16 / 8 / 16 / 8) | retrained, 99.5 %, with a region input |
|---|---|---|---|---|---|
| all matched tracks | IL3 | 90.9 / 97.2 | 91.6 / 97.3 | 91.5 / 96.9 | 91.5 / 96.9 |
| all matched tracks | IL4 | 92.0 / 98.7 | 92.6 / 98.3 | 92.6 / 98.0 | 92.6 / 98.0 |
| all matched tracks | ID3 | 89.2 / 93.2 | 89.2 / 92.5 | 89.1 / 92.2 | 89.1 / 92.2 |
| all matched tracks | ID4 | 87.2 / 90.8 | 87.0 / 89.9 | 87.1 / 89.8 | 87.1 / 89.8 |
| prompt | IL3 | 93.0 / 98.2 | 93.6 / 98.3 | 93.4 / 98.0 | 93.4 / 98.0 |
| prompt | IL4 | 93.3 / 99.1 | 93.9 / 98.8 | 93.9 / 98.7 | 93.9 / 98.7 |
| prompt | ID3 | 95.2 / 96.2 | 95.3 / 95.7 | 95.2 / 95.5 | 95.2 / 95.5 |
| prompt | ID4 | 94.1 / 94.9 | 93.9 / 94.2 | 93.9 / 94.1 | 93.9 / 94.1 |
| b/c daughters | IL3 | 89.7 / 95.5 | 91.0 / 95.6 | 91.3 / 95.8 | 91.3 / 95.8 |
| b/c daughters | IL4 | 90.4 / 97.1 | 91.7 / 97.3 | 91.2 / 96.9 | 91.2 / 96.9 |
| b/c daughters | ID3 | 95.7 / 96.1 | 96.1 / 96.1 | 96.5 / 96.5 | 96.5 / 96.5 |
| b/c daughters | ID4 | 94.7 / 94.7 | 93.9 / 93.9 | 97.0 / 97.0 | 97.0 / 97.0 |
| displaced (not b/c), produced beyond 5 cm | IL3 | 34.0 / 72.6 | 34.3 / 70.3 | 34.7 / 68.9 | 34.7 / 68.9 |
| displaced (not b/c), produced beyond 5 cm | IL4 | 51.8 / 87.0 | 52.8 / 80.7 | 53.0 / 79.8 | 53.0 / 79.8 |
| displaced (not b/c), produced beyond 5 cm | ID3 | 21.4 / 60.4 | 21.7 / 58.8 | 21.0 / 57.0 | 21.0 / 57.0 |
| displaced (not b/c), produced beyond 5 cm | ID4 | 20.2 / 51.2 | 20.1 / 49.9 | 19.9 / 49.2 | 19.9 / 49.2 |

**Outer scorers by region, test** (own kept / member right, %)

| region | surface | today (98 %, slots 8 / 4 / 8 / 4) | retrained, 99 % (slots 8 / 4 / 16 / 8) | retrained, 99.5 % (slots 16 / 8 / 16 / 8) | retrained, 99.5 %, with a region input |
|---|---|---|---|---|---|
| barrel only | IL3 | 93.3 / 97.5 | 94.0 / 97.6 | 93.9 / 97.3 | 93.9 / 97.3 |
| barrel only | IL4 | 92.0 / 98.7 | 92.6 / 98.3 | 92.6 / 98.0 | 92.6 / 98.0 |
| disc only | ID3 | 71.0 / 80.6 | 71.3 / 79.8 | 71.8 / 79.3 | 71.8 / 79.3 |
| disc only | ID4 | 71.8 / 80.7 | 71.0 / 77.7 | 71.3 / 77.2 | 71.3 / 77.2 |
| transition | IL3 | 75.4 / 95.2 | 75.7 / 95.2 | 75.4 / 94.8 | 75.4 / 94.8 |
| transition | ID3 | 89.7 / 93.5 | 89.7 / 92.9 | 89.6 / 92.6 | 89.6 / 92.6 |
| transition | ID4 | 87.9 / 91.2 | 87.7 / 90.4 | 87.7 / 90.3 | 87.7 / 90.3 |

## A3. The chain, test, combined: value, and change against today's 27-fit form ± paired error, µm

Today's 27-fit form: outer top or skip, never both, in the final fit only × inner top, second or skip, price 100; the same form with the new step 1 (retrained outer forests on the wider window).

| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| seedlessRefit | 19.8 (-1.3 ± 0.8) | 89.8 (-0.8 ± 0.7) | 1492 (+679 ± 93) | 36.4 (-1.3 ± 0.2) | 418 (-89 ± 33) |
| today: outer top × inner top, second or skip | 21.9 (+0.7 ± 0.4) | 92.1 (+1.6 ± 0.2) | 1194 (+381 ± 57) | 38.2 (+0.5 ± 0.1) | 554 (+47 ± 19) |
| today's 27-fit form (outer top or skip, never both, final fit only) | 21.1 | 90.6 | 813 | 37.7 | 507 |
| retrained, 99.5 % window: 27-fit form | 20.7 (-0.4 ± 0.3) | 89.4 (-1.1 ± 0.2) | 749 (-64 ± 16) | 37.5 (-0.3 ± 0.1) | 511 (+3 ± 20) |
| retrained, 99.5 % window: outer top × inner top, second or skip | 21.3 (+0.1 ± 0.4) | 90.8 (+0.2 ± 0.2) | 968 (+156 ± 34) | 37.8 (+0.1 ± 0.1) | 551 (+43 ± 28) |
| retrained, 99 % window: 27-fit form | 20.6 (-0.5 ± 0.3) | 89.4 (-1.2 ± 0.3) | 764 (-48 ± 15) | 37.5 (-0.2 ± 0.1) | 500 (-8 ± 19) |
| retrained, 99 % window: outer top × inner top, second or skip | 21.2 (+0.1 ± 0.4) | 90.7 (+0.2 ± 0.3) | 1032 (+219 ± 43) | 37.8 (+0.1 ± 0.1) | 563 (+56 ± 25) |

## A3. The chain, test, TTbar: value, and change against today's 27-fit form ± paired error, µm

Today's 27-fit form: outer top or skip, never both, in the final fit only × inner top, second or skip, price 100; the same form with the new step 1 (retrained outer forests on the wider window).

| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| seedlessRefit | 19.8 (-1.3 ± 0.8) | 89.4 (-0.7 ± 0.9) | 1502 (+694 ± 104) | 36.3 (-1.4 ± 0.2) | 365 (-81 ± 33) |
| today: outer top × inner top, second or skip | 21.9 (+0.7 ± 0.4) | 91.6 (+1.5 ± 0.2) | 1217 (+409 ± 66) | 38.1 (+0.4 ± 0.1) | 499 (+52 ± 20) |
| today's 27-fit form (outer top or skip, never both, final fit only) | 21.2 | 90.1 | 808 | 37.7 | 446 |
| retrained, 99.5 % window: 27-fit form | 20.8 (-0.3 ± 0.3) | 89.0 (-1.1 ± 0.3) | 741 (-67 ± 21) | 37.4 (-0.2 ± 0.1) | 452 (+5 ± 18) |
| retrained, 99.5 % window: outer top × inner top, second or skip | 21.3 (+0.2 ± 0.4) | 90.3 (+0.2 ± 0.3) | 956 (+148 ± 36) | 37.8 (+0.1 ± 0.1) | 502 (+55 ± 23) |
| retrained, 99 % window: 27-fit form | 20.6 (-0.5 ± 0.3) | 88.9 (-1.1 ± 0.2) | 754 (-55 ± 19) | 37.5 (-0.2 ± 0.1) | 429 (-17 ± 18) |
| retrained, 99 % window: outer top × inner top, second or skip | 21.4 (+0.3 ± 0.4) | 90.1 (+0.1 ± 0.3) | 1003 (+195 ± 41) | 37.8 (+0.1 ± 0.1) | 507 (+61 ± 26) |

## A3. The chain, test, H→ττ: value, and change against today's 27-fit form ± paired error, µm

Today's 27-fit form: outer top or skip, never both, in the final fit only × inner top, second or skip, price 100; the same form with the new step 1 (retrained outer forests on the wider window).

| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| seedlessRefit | — | 92.0 (-1.3 ± 1.7) | 1477 (+615 ± 189) | 37.3 (-0.8 ± 0.4) | 741 (-25 ± 111) |
| today: outer top × inner top, second or skip | — | 95.1 (+1.7 ± 0.5) | 1243 (+381 ± 131) | 38.6 (+0.5 ± 0.2) | 855 (+89 ± 96) |
| today's 27-fit form (outer top or skip, never both, final fit only) | — | 93.3 | 862 | 38.1 | 766 |
| retrained, 99.5 % window: 27-fit form | — | 92.5 (-0.9 ± 0.6) | 803 (-59 ± 46) | 37.9 (-0.2 ± 0.1) | 797 (+31 ± 85) |
| retrained, 99.5 % window: outer top × inner top, second or skip | — | 93.6 (+0.3 ± 0.7) | 1142 (+280 ± 112) | 38.3 (+0.2 ± 0.2) | 854 (+89 ± 137) |
| retrained, 99 % window: 27-fit form | — | 92.5 (-0.8 ± 0.6) | 807 (-55 ± 51) | 38.0 (-0.1 ± 0.1) | 767 (+1 ± 73) |
| retrained, 99 % window: outer top × inner top, second or skip | — | 93.8 (+0.5 ± 0.7) | 1182 (+320 ± 132) | 38.3 (+0.2 ± 0.2) | 877 (+111 ± 145) |

## A3. The chain, validation, combined: value, and change against today's 27-fit form ± paired error, µm

Today's 27-fit form: outer top or skip, never both, in the final fit only × inner top, second or skip, price 100; the same form with the new step 1 (retrained outer forests on the wider window).

| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| seedlessRefit | 20.9 (-1.5 ± 1.5) | 92.3 (-0.1 ± 1.0) | 1344 (+501 ± 110) | 37.0 (-1.5 ± 0.3) | 356 (-113 ± 39) |
| today: outer top × inner top, second or skip | 24.0 (+1.6 ± 0.6) | 93.7 (+1.3 ± 0.3) | 1196 (+353 ± 83) | 38.9 (+0.4 ± 0.1) | 515 (+46 ± 27) |
| today's 27-fit form (outer top or skip, never both, final fit only) | 22.4 | 92.4 | 843 | 38.5 | 469 |
| retrained, 99.5 % window: 27-fit form | 22.7 (+0.4 ± 0.5) | 91.2 (-1.2 ± 0.4) | 728 (-115 ± 29) | 38.1 (-0.4 ± 0.1) | 442 (-27 ± 26) |
| retrained, 99.5 % window: outer top × inner top, second or skip | 23.3 (+1.0 ± 0.6) | 92.6 (+0.2 ± 0.4) | 959 (+116 ± 39) | 38.5 (+0.0 ± 0.1) | 502 (+33 ± 31) |
| retrained, 99 % window: 27-fit form | 22.4 (+0.1 ± 0.4) | 91.4 (-1.1 ± 0.3) | 745 (-98 ± 26) | 38.2 (-0.3 ± 0.1) | 517 (+49 ± 27) |
| retrained, 99 % window: outer top × inner top, second or skip | 23.8 (+1.5 ± 0.6) | 92.7 (+0.2 ± 0.3) | 1031 (+188 ± 49) | 38.6 (+0.1 ± 0.1) | 592 (+123 ± 44) |

## A3. The chain, validation, TTbar: value, and change against today's 27-fit form ± paired error, µm

Today's 27-fit form: outer top or skip, never both, in the final fit only × inner top, second or skip, price 100; the same form with the new step 1 (retrained outer forests on the wider window).

| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| seedlessRefit | 20.6 (-1.2 ± 1.6) | 92.0 (+0.5 ± 1.4) | 1505 (+606 ± 135) | 36.8 (-1.2 ± 0.4) | 276 (-126 ± 40) |
| today: outer top × inner top, second or skip | 23.2 (+1.3 ± 0.6) | 92.8 (+1.2 ± 0.4) | 1231 (+333 ± 96) | 38.4 (+0.4 ± 0.1) | 436 (+34 ± 25) |
| today's 27-fit form (outer top or skip, never both, final fit only) | 21.9 | 91.6 | 898 | 38.0 | 402 |
| retrained, 99.5 % window: 27-fit form | 22.1 (+0.2 ± 0.5) | 90.0 (-1.5 ± 0.5) | 732 (-167 ± 43) | 37.7 (-0.4 ± 0.1) | 382 (-19 ± 23) |
| retrained, 99.5 % window: outer top × inner top, second or skip | 22.9 (+1.0 ± 0.7) | 91.5 (-0.1 ± 0.5) | 997 (+99 ± 51) | 38.1 (+0.1 ± 0.1) | 465 (+63 ± 40) |
| retrained, 99 % window: 27-fit form | 21.5 (-0.3 ± 0.5) | 90.1 (-1.4 ± 0.4) | 773 (-126 ± 38) | 37.7 (-0.3 ± 0.1) | 421 (+19 ± 34) |
| retrained, 99 % window: outer top × inner top, second or skip | 23.5 (+1.7 ± 0.6) | 91.7 (+0.2 ± 0.4) | 1052 (+154 ± 56) | 38.2 (+0.1 ± 0.1) | 536 (+135 ± 56) |

## A3. The chain, validation, H→ττ: value, and change against today's 27-fit form ± paired error, µm

Today's 27-fit form: outer top or skip, never both, in the final fit only × inner top, second or skip, price 100; the same form with the new step 1 (retrained outer forests on the wider window).

| line | b/c d0 | prompt z0 core | prompt z0 95 % | prompt d0 | displaced d0 |
|---|---|---|---|---|---|
| seedlessRefit | — | 92.3 (-2.3 ± 1.7) | 1009 (+257 ± 159) | 37.8 (-1.9 ± 0.5) | 634 (-226 ± 132) |
| today: outer top × inner top, second or skip | — | 95.9 (+1.3 ± 0.6) | 1070 (+318 ± 142) | 39.8 (+0.2 ± 0.1) | 902 (+42 ± 78) |
| today's 27-fit form (outer top or skip, never both, final fit only) | — | 94.6 | 753 | 39.6 | 860 |
| retrained, 99.5 % window: 27-fit form | — | 94.3 (-0.3 ± 0.6) | 712 (-41 ± 28) | 39.1 (-0.5 ± 0.1) | 735 (-125 ± 87) |
| retrained, 99.5 % window: outer top × inner top, second or skip | — | 94.9 (+0.3 ± 0.8) | 875 (+122 ± 73) | 39.4 (-0.2 ± 0.2) | 812 (-48 ± 102) |
| retrained, 99 % window: 27-fit form | — | 94.0 (-0.6 ± 0.6) | 714 (-39 ± 27) | 39.3 (-0.3 ± 0.1) | 883 (+23 ± 89) |
| retrained, 99 % window: outer top × inner top, second or skip | — | 95.1 (+0.5 ± 0.7) | 961 (+209 ± 113) | 39.6 (-0.0 ± 0.2) | 914 (+54 ± 115) |

## C. The region question

**Training rows (candidates of matched tracks) per surface and region, today's outer scorers**

| surface | barrel only | disc only | transition |
|---|---|---|---|
| IL3 | 101,736 (80 %) | 0 (0 %) | 25,785 (20 %) |
| IL4 | 64,671 (100 %) | 0 (0 %) | 0 (0 %) |
| ID3 | 0 (0 %) | 10,038 (5 %) | 187,232 (95 %) |
| ID4 | 0 (0 %) | 5,014 (6 %) | 85,289 (94 %) |

## B. Pair ranker, declared: shared forest, 50 trees × depth 3, 99.5 % window

Threshold (validation, declared grid): 0.3; scan: 0.02: 91.40 %, 0.05: 91.35 %, 0.1: 91.33 %, 0.2: 91.44 %, 0.3: 91.53 %.
Diagnostic (declared after the first numbers, validation): per pair type {'barrel pair': 0.4, 'disc pair': 0.3}; test right pairs there: barrel pair 89.9 ± 0.2; disc pair 92.7 ± 0.2.

**class, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| class | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| all matched tracks | barrel pair | 89.8 ± 0.2 / 98.0 ± 0.1 | 95.4 ± 0.1 / 97.5 ± 0.1 | 96.0 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| all matched tracks | disc pair | 92.7 ± 0.2 / 94.5 ± 0.2 | 89.1 ± 0.3 / 91.8 ± 0.3 | 88.8 ± 0.3 / 91.3 ± 0.3 | 96.9 ± 0.2 | 99.2 ± 0.1 |
| prompt | barrel pair | 90.7 ± 0.2 / 98.2 ± 0.1 | 96.5 ± 0.1 / 97.9 ± 0.1 | 97.2 ± 0.1 / 98.3 ± 0.1 | 99.5 ± 0.1 | 99.7 ± 0.0 |
| prompt | disc pair | 94.8 ± 0.2 / 95.1 ± 0.2 | 93.6 ± 0.2 / 92.9 ± 0.3 | 93.4 ± 0.2 / 92.4 ± 0.3 | 97.4 ± 0.2 | 99.4 ± 0.1 |
| b/c daughters | barrel pair | 88.6 ± 1.0 / 97.1 ± 0.6 | 92.3 ± 0.8 / 95.0 ± 0.8 | 94.0 ± 0.7 / 96.1 ± 0.7 | 98.9 ± 0.4 | 99.5 ± 0.2 |
| b/c daughters | disc pair | 95.7 ± 1.3 / 97.0 ± 1.5 | 93.4 ± 1.6 / 92.4 ± 2.3 | 94.9 ± 1.4 / 93.9 ± 2.1 | 99.2 ± 0.8 | 100.0 ± 0.0 |
| displaced (not b/c), produced beyond 5 cm | barrel pair | 66.6 ± 1.6 / 89.7 ± 2.0 | 66.1 ± 1.7 / 85.4 ± 2.3 | 63.2 ± 1.7 / 89.3 ± 2.0 | 94.4 ± 1.5 | 95.3 ± 1.4 |
| displaced (not b/c), produced beyond 5 cm | disc pair | 70.2 ± 1.4 / 72.9 ± 3.1 | 40.0 ± 1.5 / 65.5 ± 3.3 | 39.6 ± 1.5 / 65.0 ± 3.3 | 84.2 ± 2.6 | 93.6 ± 1.7 |

**|η|, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| \|η\| | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| 0.0-0.4 | barrel pair | 92.3 ± 0.3 / 98.4 ± 0.1 | 96.1 ± 0.2 / 97.7 ± 0.2 | 96.8 ± 0.2 / 98.2 ± 0.2 | 99.4 ± 0.1 | 99.7 ± 0.1 |
| 0.4-0.8 | barrel pair | 91.8 ± 0.3 / 98.2 ± 0.2 | 96.3 ± 0.2 / 97.9 ± 0.2 | 96.8 ± 0.2 / 98.4 ± 0.2 | 99.5 ± 0.1 | 99.7 ± 0.1 |
| 0.8-1.2 | barrel pair | 88.8 ± 0.4 / 97.6 ± 0.2 | 94.8 ± 0.3 / 96.8 ± 0.3 | 95.6 ± 0.2 / 97.5 ± 0.2 | 99.3 ± 0.1 | 99.7 ± 0.1 |
| 1.2-1.6 | barrel pair | 84.3 ± 0.6 / 95.7 ± 0.9 | 93.6 ± 0.4 / 97.6 ± 0.7 | 94.3 ± 0.4 / 97.4 ± 0.7 | 98.9 ± 0.5 | 99.6 ± 0.3 |
| 1.2-1.6 | disc pair | 93.7 ± 1.6 / — | 96.0 ± 1.3 / — | 95.1 ± 1.5 / — | — | — |
| 1.6-2.0 | barrel pair | 83.5 ± 2.2 / — | 93.3 ± 1.5 / — | 90.2 ± 1.7 / — | — | — |
| 1.6-2.0 | disc pair | 92.9 ± 0.3 / 96.0 ± 0.5 | 92.8 ± 0.3 / 94.8 ± 0.5 | 92.7 ± 0.3 / 94.2 ± 0.6 | 98.5 ± 0.3 | 99.3 ± 0.2 |
| 2.0-2.4 | disc pair | 92.5 ± 0.3 / 94.1 ± 0.3 | 86.3 ± 0.4 / 91.2 ± 0.3 | 85.9 ± 0.4 / 90.8 ± 0.3 | 96.6 ± 0.2 | 99.1 ± 0.1 |
| above 2.4 | disc pair | 93.5 ± 1.2 / 94.7 ± 1.2 | 82.7 ± 1.9 / 89.3 ± 1.6 | 84.0 ± 1.9 / 89.9 ± 1.6 | 97.5 ± 0.8 | 99.7 ± 0.3 |

**pT, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| pT | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| pT below 3 GeV | barrel pair | 89.7 ± 0.2 / 98.0 ± 0.1 | 95.6 ± 0.2 / 97.5 ± 0.1 | 96.2 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| pT below 3 GeV | disc pair | 92.5 ± 0.3 / 94.0 ± 0.3 | 89.3 ± 0.3 / 91.4 ± 0.3 | 88.9 ± 0.3 / 90.9 ± 0.4 | 96.7 ± 0.2 | 99.0 ± 0.1 |
| pT 3-5 GeV | barrel pair | 90.1 ± 0.4 / 98.4 ± 0.2 | 95.6 ± 0.3 / 97.9 ± 0.2 | 96.1 ± 0.3 / 98.4 ± 0.2 | 99.5 ± 0.1 | 99.7 ± 0.1 |
| pT 3-5 GeV | disc pair | 93.5 ± 0.4 / 95.5 ± 0.5 | 89.0 ± 0.6 / 93.2 ± 0.6 | 89.3 ± 0.6 / 92.8 ± 0.6 | 97.7 ± 0.3 | 99.6 ± 0.1 |
| pT above 5 GeV | barrel pair | 90.3 ± 0.6 / 97.7 ± 0.3 | 93.3 ± 0.5 / 96.9 ± 0.4 | 94.2 ± 0.4 / 97.7 ± 0.3 | 99.0 ± 0.2 | 99.1 ± 0.2 |
| pT above 5 GeV | disc pair | 92.5 ± 0.8 / 96.0 ± 0.8 | 87.4 ± 1.0 / 90.8 ± 1.2 | 86.3 ± 1.1 / 91.7 ± 1.1 | 97.8 ± 0.6 | 99.5 ± 0.3 |

**region, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| region | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| barrel only | barrel pair | 90.3 ± 0.2 / 98.0 ± 0.1 | 95.5 ± 0.1 / 97.5 ± 0.1 | 96.2 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| disc only | disc pair | 83.2 ± 1.9 / 85.4 ± 2.0 | 71.0 ± 2.3 / 81.6 ± 2.2 | 70.5 ± 2.4 / 81.3 ± 2.2 | 88.6 ± 1.8 | 94.3 ± 1.3 |
| transition | barrel pair | 86.9 ± 0.6 / — | 94.3 ± 0.4 / — | 94.8 ± 0.4 / — | — | — |
| transition | disc pair | 93.0 ± 0.2 / 94.8 ± 0.2 | 89.6 ± 0.3 / 92.1 ± 0.3 | 89.3 ± 0.3 / 91.7 ± 0.3 | 97.2 ± 0.2 | 99.4 ± 0.1 |

## B. Pair ranker, declared secondary: one forest per pair type

Threshold (validation, declared grid): 0.02; scan: 0.02: 91.79 %, 0.05: 91.54 %, 0.1: 91.74 %, 0.2: 91.37 %, 0.3: 91.32 %.
Diagnostic (declared after the first numbers, validation): per pair type {'barrel pair': 0.3, 'disc pair': 0.3}; test right pairs there: barrel pair 89.3 ± 0.2; disc pair 93.1 ± 0.2.

**class, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| class | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| all matched tracks | barrel pair | 91.6 ± 0.2 / 97.8 ± 0.1 | 95.4 ± 0.1 / 97.5 ± 0.1 | 96.0 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| all matched tracks | disc pair | 90.4 ± 0.2 / 95.8 ± 0.2 | 89.1 ± 0.3 / 91.8 ± 0.3 | 88.8 ± 0.3 / 91.3 ± 0.3 | 96.9 ± 0.2 | 99.2 ± 0.1 |
| prompt | barrel pair | 93.1 ± 0.2 / 98.0 ± 0.1 | 96.5 ± 0.1 / 97.9 ± 0.1 | 97.2 ± 0.1 / 98.3 ± 0.1 | 99.5 ± 0.1 | 99.7 ± 0.0 |
| prompt | disc pair | 95.6 ± 0.2 / 96.4 ± 0.2 | 93.6 ± 0.2 / 92.9 ± 0.3 | 93.4 ± 0.2 / 92.4 ± 0.3 | 97.4 ± 0.2 | 99.4 ± 0.1 |
| b/c daughters | barrel pair | 90.0 ± 0.9 / 96.4 ± 0.7 | 92.3 ± 0.8 / 95.0 ± 0.8 | 94.0 ± 0.7 / 96.1 ± 0.7 | 98.9 ± 0.4 | 99.5 ± 0.2 |
| b/c daughters | disc pair | 96.1 ± 1.2 / 97.0 ± 1.5 | 93.4 ± 1.6 / 92.4 ± 2.3 | 94.9 ± 1.4 / 93.9 ± 2.1 | 99.2 ± 0.8 | 100.0 ± 0.0 |
| displaced (not b/c), produced beyond 5 cm | barrel pair | 50.2 ± 1.7 / 91.0 ± 1.9 | 66.1 ± 1.7 / 85.4 ± 2.3 | 63.2 ± 1.7 / 89.3 ± 2.0 | 94.4 ± 1.5 | 95.3 ± 1.4 |
| displaced (not b/c), produced beyond 5 cm | disc pair | 31.2 ± 1.4 / 77.8 ± 2.9 | 40.0 ± 1.5 / 65.5 ± 3.3 | 39.6 ± 1.5 / 65.0 ± 3.3 | 84.2 ± 2.6 | 93.6 ± 1.7 |

**|η|, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| \|η\| | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| 0.0-0.4 | barrel pair | 94.7 ± 0.3 / 98.1 ± 0.2 | 96.1 ± 0.2 / 97.7 ± 0.2 | 96.8 ± 0.2 / 98.2 ± 0.2 | 99.4 ± 0.1 | 99.7 ± 0.1 |
| 0.4-0.8 | barrel pair | 94.4 ± 0.3 / 97.9 ± 0.2 | 96.3 ± 0.2 / 97.9 ± 0.2 | 96.8 ± 0.2 / 98.4 ± 0.2 | 99.5 ± 0.1 | 99.7 ± 0.1 |
| 0.8-1.2 | barrel pair | 91.8 ± 0.3 / 97.3 ± 0.2 | 94.8 ± 0.3 / 96.8 ± 0.3 | 95.6 ± 0.2 / 97.5 ± 0.2 | 99.3 ± 0.1 | 99.7 ± 0.1 |
| 1.2-1.6 | barrel pair | 82.5 ± 0.6 / 97.4 ± 0.7 | 93.6 ± 0.4 / 97.6 ± 0.7 | 94.3 ± 0.4 / 97.4 ± 0.7 | 98.9 ± 0.5 | 99.6 ± 0.3 |
| 1.2-1.6 | disc pair | 91.5 ± 1.9 / — | 96.0 ± 1.3 / — | 95.1 ± 1.5 / — | — | — |
| 1.6-2.0 | barrel pair | 69.4 ± 2.7 / — | 93.3 ± 1.5 / — | 90.2 ± 1.7 / — | — | — |
| 1.6-2.0 | disc pair | 91.8 ± 0.4 / 97.5 ± 0.4 | 92.8 ± 0.3 / 94.8 ± 0.5 | 92.7 ± 0.3 / 94.2 ± 0.6 | 98.5 ± 0.3 | 99.3 ± 0.2 |
| 2.0-2.4 | disc pair | 89.4 ± 0.4 / 95.4 ± 0.2 | 86.3 ± 0.4 / 91.2 ± 0.3 | 85.9 ± 0.4 / 90.8 ± 0.3 | 96.6 ± 0.2 | 99.1 ± 0.1 |
| above 2.4 | disc pair | 89.9 ± 1.5 / 96.1 ± 1.0 | 82.7 ± 1.9 / 89.3 ± 1.6 | 84.0 ± 1.9 / 89.9 ± 1.6 | 97.5 ± 0.8 | 99.7 ± 0.3 |

**pT, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| pT | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| pT below 3 GeV | barrel pair | 91.7 ± 0.2 / 97.8 ± 0.1 | 95.6 ± 0.2 / 97.5 ± 0.1 | 96.2 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| pT below 3 GeV | disc pair | 90.9 ± 0.3 / 95.5 ± 0.3 | 89.3 ± 0.3 / 91.4 ± 0.3 | 88.9 ± 0.3 / 90.9 ± 0.4 | 96.7 ± 0.2 | 99.0 ± 0.1 |
| pT 3-5 GeV | barrel pair | 92.0 ± 0.4 / 98.2 ± 0.2 | 95.6 ± 0.3 / 97.9 ± 0.2 | 96.1 ± 0.3 / 98.4 ± 0.2 | 99.5 ± 0.1 | 99.7 ± 0.1 |
| pT 3-5 GeV | disc pair | 89.6 ± 0.6 / 96.5 ± 0.4 | 89.0 ± 0.6 / 93.2 ± 0.6 | 89.3 ± 0.6 / 92.8 ± 0.6 | 97.7 ± 0.3 | 99.6 ± 0.1 |
| pT above 5 GeV | barrel pair | 89.8 ± 0.6 / 97.4 ± 0.4 | 93.3 ± 0.5 / 96.9 ± 0.4 | 94.2 ± 0.4 / 97.7 ± 0.3 | 99.0 ± 0.2 | 99.1 ± 0.2 |
| pT above 5 GeV | disc pair | 88.2 ± 1.0 / 97.0 ± 0.7 | 87.4 ± 1.0 / 90.8 ± 1.2 | 86.3 ± 1.1 / 91.7 ± 1.1 | 97.8 ± 0.6 | 99.5 ± 0.3 |

**region, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| region | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| barrel only | barrel pair | 93.7 ± 0.2 / 97.8 ± 0.1 | 95.5 ± 0.1 / 97.5 ± 0.1 | 96.2 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| disc only | disc pair | 73.1 ± 2.3 / 85.4 ± 2.0 | 71.0 ± 2.3 / 81.6 ± 2.2 | 70.5 ± 2.4 / 81.3 ± 2.2 | 88.6 ± 1.8 | 94.3 ± 1.3 |
| transition | barrel pair | 77.1 ± 0.7 / — | 94.3 ± 0.4 / — | 94.8 ± 0.4 / — | — | — |
| transition | disc pair | 90.9 ± 0.2 / 96.2 ± 0.2 | 89.6 ± 0.3 / 92.1 ± 0.3 | 89.3 ± 0.3 / 91.7 ± 0.3 | 97.2 ± 0.2 | 99.4 ± 0.1 |

## B. Pair ranker, declared larger size: shared forest, 100 trees × depth 3, 99.5 % window

Threshold (validation, declared grid): 0.3; scan: 0.02: 90.80 %, 0.05: 90.09 %, 0.1: 90.14 %, 0.2: 90.61 %, 0.3: 90.83 %.
Diagnostic (declared after the first numbers, validation): per pair type {'barrel pair': 0.5, 'disc pair': 0.3}; test right pairs there: barrel pair 89.4 ± 0.2; disc pair 92.3 ± 0.2.

**class, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| class | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| all matched tracks | barrel pair | 88.9 ± 0.2 / 97.9 ± 0.1 | 95.4 ± 0.1 / 97.5 ± 0.1 | 96.0 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| all matched tracks | disc pair | 92.3 ± 0.2 / 94.0 ± 0.2 | 89.1 ± 0.3 / 91.8 ± 0.3 | 88.8 ± 0.3 / 91.3 ± 0.3 | 96.9 ± 0.2 | 99.2 ± 0.1 |
| prompt | barrel pair | 89.9 ± 0.2 / 98.0 ± 0.1 | 96.5 ± 0.1 / 97.9 ± 0.1 | 97.2 ± 0.1 / 98.3 ± 0.1 | 99.5 ± 0.1 | 99.7 ± 0.0 |
| prompt | disc pair | 94.4 ± 0.2 / 94.6 ± 0.2 | 93.6 ± 0.2 / 92.9 ± 0.3 | 93.4 ± 0.2 / 92.4 ± 0.3 | 97.4 ± 0.2 | 99.4 ± 0.1 |
| b/c daughters | barrel pair | 87.5 ± 1.0 / 96.7 ± 0.6 | 92.3 ± 0.8 / 95.0 ± 0.8 | 94.0 ± 0.7 / 96.1 ± 0.7 | 98.9 ± 0.4 | 99.5 ± 0.2 |
| b/c daughters | disc pair | 96.1 ± 1.2 / 97.0 ± 1.5 | 93.4 ± 1.6 / 92.4 ± 2.3 | 94.9 ± 1.4 / 93.9 ± 2.1 | 99.2 ± 0.8 | 100.0 ± 0.0 |
| displaced (not b/c), produced beyond 5 cm | barrel pair | 61.0 ± 1.7 / 90.6 ± 1.9 | 66.1 ± 1.7 / 85.4 ± 2.3 | 63.2 ± 1.7 / 89.3 ± 2.0 | 94.4 ± 1.5 | 95.3 ± 1.4 |
| displaced (not b/c), produced beyond 5 cm | disc pair | 68.6 ± 1.4 / 75.4 ± 3.0 | 40.0 ± 1.5 / 65.5 ± 3.3 | 39.6 ± 1.5 / 65.0 ± 3.3 | 84.2 ± 2.6 | 93.6 ± 1.7 |

**|η|, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| \|η\| | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| 0.0-0.4 | barrel pair | 92.2 ± 0.3 / 98.3 ± 0.2 | 96.1 ± 0.2 / 97.7 ± 0.2 | 96.8 ± 0.2 / 98.2 ± 0.2 | 99.4 ± 0.1 | 99.7 ± 0.1 |
| 0.4-0.8 | barrel pair | 91.6 ± 0.3 / 98.1 ± 0.2 | 96.3 ± 0.2 / 97.9 ± 0.2 | 96.8 ± 0.2 / 98.4 ± 0.2 | 99.5 ± 0.1 | 99.7 ± 0.1 |
| 0.8-1.2 | barrel pair | 88.1 ± 0.4 / 97.2 ± 0.2 | 94.8 ± 0.3 / 96.8 ± 0.3 | 95.6 ± 0.2 / 97.5 ± 0.2 | 99.3 ± 0.1 | 99.7 ± 0.1 |
| 1.2-1.6 | barrel pair | 81.0 ± 0.6 / 95.5 ± 0.9 | 93.6 ± 0.4 / 97.6 ± 0.7 | 94.3 ± 0.4 / 97.4 ± 0.7 | 98.9 ± 0.5 | 99.6 ± 0.3 |
| 1.2-1.6 | disc pair | 91.9 ± 1.8 / — | 96.0 ± 1.3 / — | 95.1 ± 1.5 / — | — | — |
| 1.6-2.0 | barrel pair | 73.1 ± 2.6 / — | 93.3 ± 1.5 / — | 90.2 ± 1.7 / — | — | — |
| 1.6-2.0 | disc pair | 92.5 ± 0.3 / 95.9 ± 0.5 | 92.8 ± 0.3 / 94.8 ± 0.5 | 92.7 ± 0.3 / 94.2 ± 0.6 | 98.5 ± 0.3 | 99.3 ± 0.2 |
| 2.0-2.4 | disc pair | 92.2 ± 0.3 / 93.6 ± 0.3 | 86.3 ± 0.4 / 91.2 ± 0.3 | 85.9 ± 0.4 / 90.8 ± 0.3 | 96.6 ± 0.2 | 99.1 ± 0.1 |
| above 2.4 | disc pair | 92.2 ± 1.4 / 93.5 ± 1.3 | 82.7 ± 1.9 / 89.3 ± 1.6 | 84.0 ± 1.9 / 89.9 ± 1.6 | 97.5 ± 0.8 | 99.7 ± 0.3 |

**pT, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| pT | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| pT below 3 GeV | barrel pair | 88.7 ± 0.2 / 97.7 ± 0.1 | 95.6 ± 0.2 / 97.5 ± 0.1 | 96.2 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| pT below 3 GeV | disc pair | 92.1 ± 0.3 / 93.5 ± 0.3 | 89.3 ± 0.3 / 91.4 ± 0.3 | 88.9 ± 0.3 / 90.9 ± 0.4 | 96.7 ± 0.2 | 99.0 ± 0.1 |
| pT 3-5 GeV | barrel pair | 89.3 ± 0.4 / 98.3 ± 0.2 | 95.6 ± 0.3 / 97.9 ± 0.2 | 96.1 ± 0.3 / 98.4 ± 0.2 | 99.5 ± 0.1 | 99.7 ± 0.1 |
| pT 3-5 GeV | disc pair | 93.1 ± 0.5 / 95.2 ± 0.5 | 89.0 ± 0.6 / 93.2 ± 0.6 | 89.3 ± 0.6 / 92.8 ± 0.6 | 97.7 ± 0.3 | 99.6 ± 0.1 |
| pT above 5 GeV | barrel pair | 89.2 ± 0.6 / 97.6 ± 0.3 | 93.3 ± 0.5 / 96.9 ± 0.4 | 94.2 ± 0.4 / 97.7 ± 0.3 | 99.0 ± 0.2 | 99.1 ± 0.2 |
| pT above 5 GeV | disc pair | 92.0 ± 0.8 / 95.5 ± 0.8 | 87.4 ± 1.0 / 90.8 ± 1.2 | 86.3 ± 1.1 / 91.7 ± 1.1 | 97.8 ± 0.6 | 99.5 ± 0.3 |

**region, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| region | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| barrel only | barrel pair | 90.0 ± 0.2 / 97.9 ± 0.1 | 95.5 ± 0.1 / 97.5 ± 0.1 | 96.2 ± 0.1 / 98.1 ± 0.1 | 99.4 ± 0.1 | 99.7 ± 0.0 |
| disc only | disc pair | 82.7 ± 2.0 / 84.5 ± 2.0 | 71.0 ± 2.3 / 81.6 ± 2.2 | 70.5 ± 2.4 / 81.3 ± 2.2 | 88.6 ± 1.8 | 94.3 ± 1.3 |
| transition | barrel pair | 81.6 ± 0.7 / — | 94.3 ± 0.4 / — | 94.8 ± 0.4 / — | — | — |
| transition | disc pair | 92.6 ± 0.2 / 94.4 ± 0.2 | 89.6 ± 0.3 / 92.1 ± 0.3 | 89.3 ± 0.3 / 91.7 ± 0.3 | 97.2 ± 0.2 | 99.4 ± 0.1 |

## B. Pair ranker, reported, not chosen: shared forest, 50 trees × depth 3, on today's 98 % window

Threshold (validation, declared grid): 0.3; scan: 0.02: 92.50 %, 0.05: 92.84 %, 0.1: 93.18 %, 0.2: 93.44 %, 0.3: 93.52 %.
Diagnostic (declared after the first numbers, validation): per pair type {'barrel pair': 0.5, 'disc pair': 0.3}; test right pairs there: barrel pair 93.8 ± 0.1; disc pair 92.6 ± 0.2.

**class, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| class | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| all matched tracks | barrel pair | 93.6 ± 0.2 / 97.8 ± 0.1 | 95.4 ± 0.1 / 97.5 ± 0.1 | — | 98.2 ± 0.1 | 98.2 ± 0.1 |
| all matched tracks | disc pair | 92.6 ± 0.2 / 94.5 ± 0.2 | 89.1 ± 0.3 / 91.8 ± 0.3 | — | 96.4 ± 0.2 | 97.2 ± 0.2 |
| prompt | barrel pair | 94.7 ± 0.1 / 98.0 ± 0.1 | 96.5 ± 0.1 / 97.9 ± 0.1 | — | 98.4 ± 0.1 | 98.4 ± 0.1 |
| prompt | disc pair | 94.8 ± 0.2 / 95.2 ± 0.2 | 93.6 ± 0.2 / 92.9 ± 0.3 | — | 96.9 ± 0.2 | 97.7 ± 0.2 |
| b/c daughters | barrel pair | 91.4 ± 0.9 / 96.1 ± 0.7 | 92.3 ± 0.8 / 95.0 ± 0.8 | — | 97.1 ± 0.6 | 97.1 ± 0.6 |
| b/c daughters | disc pair | 96.5 ± 1.2 / 97.7 ± 1.3 | 93.4 ± 1.6 / 92.4 ± 2.3 | — | 99.2 ± 0.8 | 99.2 ± 0.8 |
| displaced (not b/c), produced beyond 5 cm | barrel pair | 66.6 ± 1.6 / 88.4 ± 2.1 | 66.1 ± 1.7 / 85.4 ± 2.3 | — | 90.6 ± 1.9 | 90.6 ± 1.9 |
| displaced (not b/c), produced beyond 5 cm | disc pair | 68.4 ± 1.4 / 73.4 ± 3.1 | 40.0 ± 1.5 / 65.5 ± 3.3 | — | 82.3 ± 2.7 | 85.7 ± 2.5 |

**|η|, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| \|η\| | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| 0.0-0.4 | barrel pair | 95.9 ± 0.2 / 98.0 ± 0.2 | 96.1 ± 0.2 / 97.7 ± 0.2 | — | 98.3 ± 0.2 | 98.3 ± 0.2 |
| 0.4-0.8 | barrel pair | 95.4 ± 0.2 / 98.1 ± 0.2 | 96.3 ± 0.2 / 97.9 ± 0.2 | — | 98.5 ± 0.1 | 98.5 ± 0.1 |
| 0.8-1.2 | barrel pair | 93.6 ± 0.3 / 97.1 ± 0.2 | 94.8 ± 0.3 / 96.8 ± 0.3 | — | 97.7 ± 0.2 | 97.7 ± 0.2 |
| 1.2-1.6 | barrel pair | 87.2 ± 0.5 / 96.8 ± 0.8 | 93.6 ± 0.4 / 97.6 ± 0.7 | — | 98.1 ± 0.6 | 98.3 ± 0.6 |
| 1.2-1.6 | disc pair | 95.1 ± 1.5 / — | 96.0 ± 1.3 / — | — | — | — |
| 1.6-2.0 | barrel pair | 83.5 ± 2.2 / — | 93.3 ± 1.5 / — | — | — | — |
| 1.6-2.0 | disc pair | 92.7 ± 0.3 / 95.9 ± 0.5 | 92.8 ± 0.3 / 94.8 ± 0.5 | — | 97.6 ± 0.4 | 97.8 ± 0.4 |
| 2.0-2.4 | disc pair | 92.4 ± 0.3 / 94.1 ± 0.3 | 86.3 ± 0.4 / 91.2 ± 0.3 | — | 96.1 ± 0.2 | 97.1 ± 0.2 |
| above 2.4 | disc pair | 93.0 ± 1.3 / 94.7 ± 1.2 | 82.7 ± 1.9 / 89.3 ± 1.6 | — | 96.6 ± 1.0 | 96.9 ± 0.9 |

**pT, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| pT | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| pT below 3 GeV | barrel pair | 93.6 ± 0.2 / 97.7 ± 0.1 | 95.6 ± 0.2 / 97.5 ± 0.1 | — | 98.2 ± 0.1 | 98.2 ± 0.1 |
| pT below 3 GeV | disc pair | 92.4 ± 0.3 / 94.1 ± 0.3 | 89.3 ± 0.3 / 91.4 ± 0.3 | — | 96.3 ± 0.2 | 97.3 ± 0.2 |
| pT 3-5 GeV | barrel pair | 94.3 ± 0.3 / 98.0 ± 0.2 | 95.6 ± 0.3 / 97.9 ± 0.2 | — | 98.4 ± 0.2 | 98.4 ± 0.2 |
| pT 3-5 GeV | disc pair | 93.3 ± 0.5 / 95.4 ± 0.5 | 89.0 ± 0.6 / 93.2 ± 0.6 | — | 96.9 ± 0.4 | 97.2 ± 0.4 |
| pT above 5 GeV | barrel pair | 92.1 ± 0.5 / 97.3 ± 0.4 | 93.3 ± 0.5 / 96.9 ± 0.4 | — | 97.9 ± 0.3 | 97.9 ± 0.3 |
| pT above 5 GeV | disc pair | 92.5 ± 0.8 / 95.3 ± 0.9 | 87.4 ± 1.0 / 90.8 ± 1.2 | — | 96.3 ± 0.8 | 96.5 ± 0.8 |

**region, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| region | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| barrel only | barrel pair | 94.4 ± 0.2 / 97.8 ± 0.1 | 95.5 ± 0.1 / 97.5 ± 0.1 | — | 98.2 ± 0.1 | 98.2 ± 0.1 |
| disc only | disc pair | 83.8 ± 1.9 / 85.8 ± 2.0 | 71.0 ± 2.3 / 81.6 ± 2.2 | — | 88.0 ± 1.8 | 91.1 ± 1.6 |
| transition | barrel pair | 87.7 ± 0.6 / — | 94.3 ± 0.4 / — | — | — | — |
| transition | disc pair | 92.8 ± 0.2 / 94.8 ± 0.2 | 89.6 ± 0.3 / 92.1 ± 0.3 | — | 96.7 ± 0.2 | 97.5 ± 0.2 |

## B. Pair ranker, reported, not chosen: shared forest, 100 trees × depth 3, on today's 98 % window

Threshold (validation, declared grid): 0.3; scan: 0.02: 92.15 %, 0.05: 92.59 %, 0.1: 92.70 %, 0.2: 92.79 %, 0.3: 92.91 %.
Diagnostic (declared after the first numbers, validation): per pair type {'barrel pair': 0.5, 'disc pair': 0.3}; test right pairs there: barrel pair 93.1 ± 0.2; disc pair 92.2 ± 0.2.

**class, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| class | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| all matched tracks | barrel pair | 92.7 ± 0.2 / 97.5 ± 0.1 | 95.4 ± 0.1 / 97.5 ± 0.1 | — | 98.2 ± 0.1 | 98.2 ± 0.1 |
| all matched tracks | disc pair | 92.2 ± 0.2 / 94.0 ± 0.2 | 89.1 ± 0.3 / 91.8 ± 0.3 | — | 96.4 ± 0.2 | 97.2 ± 0.2 |
| prompt | barrel pair | 93.9 ± 0.2 / 97.7 ± 0.1 | 96.5 ± 0.1 / 97.9 ± 0.1 | — | 98.4 ± 0.1 | 98.4 ± 0.1 |
| prompt | disc pair | 94.4 ± 0.2 / 94.6 ± 0.2 | 93.6 ± 0.2 / 92.9 ± 0.3 | — | 96.9 ± 0.2 | 97.7 ± 0.2 |
| b/c daughters | barrel pair | 90.7 ± 0.9 / 96.0 ± 0.7 | 92.3 ± 0.8 / 95.0 ± 0.8 | — | 97.1 ± 0.6 | 97.1 ± 0.6 |
| b/c daughters | disc pair | 96.1 ± 1.2 / 97.0 ± 1.5 | 93.4 ± 1.6 / 92.4 ± 2.3 | — | 99.2 ± 0.8 | 99.2 ± 0.8 |
| displaced (not b/c), produced beyond 5 cm | barrel pair | 61.6 ± 1.7 / 88.8 ± 2.1 | 66.1 ± 1.7 / 85.4 ± 2.3 | — | 90.6 ± 1.9 | 90.6 ± 1.9 |
| displaced (not b/c), produced beyond 5 cm | disc pair | 66.7 ± 1.4 / 74.9 ± 3.0 | 40.0 ± 1.5 / 65.5 ± 3.3 | — | 82.3 ± 2.7 | 85.7 ± 2.5 |

**|η|, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| \|η\| | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| 0.0-0.4 | barrel pair | 95.7 ± 0.2 / 97.8 ± 0.2 | 96.1 ± 0.2 / 97.7 ± 0.2 | — | 98.3 ± 0.2 | 98.3 ± 0.2 |
| 0.4-0.8 | barrel pair | 95.1 ± 0.3 / 97.8 ± 0.2 | 96.3 ± 0.2 / 97.9 ± 0.2 | — | 98.5 ± 0.1 | 98.5 ± 0.1 |
| 0.8-1.2 | barrel pair | 93.0 ± 0.3 / 96.8 ± 0.3 | 94.8 ± 0.3 / 96.8 ± 0.3 | — | 97.7 ± 0.2 | 97.7 ± 0.2 |
| 1.2-1.6 | barrel pair | 84.5 ± 0.5 / 95.7 ± 0.9 | 93.6 ± 0.4 / 97.6 ± 0.7 | — | 98.1 ± 0.6 | 98.3 ± 0.6 |
| 1.2-1.6 | disc pair | 94.2 ± 1.6 / — | 96.0 ± 1.3 / — | — | — | — |
| 1.6-2.0 | barrel pair | 73.7 ± 2.6 / — | 93.3 ± 1.5 / — | — | — | — |
| 1.6-2.0 | disc pair | 92.5 ± 0.3 / 95.8 ± 0.5 | 92.8 ± 0.3 / 94.8 ± 0.5 | — | 97.6 ± 0.4 | 97.8 ± 0.4 |
| 2.0-2.4 | disc pair | 91.8 ± 0.3 / 93.7 ± 0.3 | 86.3 ± 0.4 / 91.2 ± 0.3 | — | 96.1 ± 0.2 | 97.1 ± 0.2 |
| above 2.4 | disc pair | 92.0 ± 1.4 / 93.3 ± 1.3 | 82.7 ± 1.9 / 89.3 ± 1.6 | — | 96.6 ± 1.0 | 96.9 ± 0.9 |

**pT, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| pT | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| pT below 3 GeV | barrel pair | 92.6 ± 0.2 / 97.4 ± 0.1 | 95.6 ± 0.2 / 97.5 ± 0.1 | — | 98.2 ± 0.1 | 98.2 ± 0.1 |
| pT below 3 GeV | disc pair | 92.0 ± 0.3 / 93.7 ± 0.3 | 89.3 ± 0.3 / 91.4 ± 0.3 | — | 96.3 ± 0.2 | 97.3 ± 0.2 |
| pT 3-5 GeV | barrel pair | 93.6 ± 0.3 / 97.9 ± 0.2 | 95.6 ± 0.3 / 97.9 ± 0.2 | — | 98.4 ± 0.2 | 98.4 ± 0.2 |
| pT 3-5 GeV | disc pair | 92.7 ± 0.5 / 94.8 ± 0.5 | 89.0 ± 0.6 / 93.2 ± 0.6 | — | 96.9 ± 0.4 | 97.2 ± 0.4 |
| pT above 5 GeV | barrel pair | 91.4 ± 0.5 / 97.1 ± 0.4 | 93.3 ± 0.5 / 96.9 ± 0.4 | — | 97.9 ± 0.3 | 97.9 ± 0.3 |
| pT above 5 GeV | disc pair | 92.2 ± 0.8 / 95.2 ± 0.9 | 87.4 ± 1.0 / 90.8 ± 1.2 | — | 96.3 ± 0.8 | 96.5 ± 0.8 |

**region, test: right pair (all tracks of the pair type) / both own chosen (tracks with an own cluster on both)**

| region | pair type | pair ranker | today's single scorers (98 %) | single scorers retrained on this window | ceiling nearest 4 × nearest 4 | ceiling all slots × all slots |
|---|---|---|---|---|---|---|
| barrel only | barrel pair | 94.0 ± 0.2 / 97.5 ± 0.1 | 95.5 ± 0.1 / 97.5 ± 0.1 | — | 98.2 ± 0.1 | 98.2 ± 0.1 |
| disc only | disc pair | 82.4 ± 2.0 / 84.8 ± 2.0 | 71.0 ± 2.3 / 81.6 ± 2.2 | — | 88.0 ± 1.8 | 91.1 ± 1.6 |
| transition | barrel pair | 83.9 ± 0.6 / — | 94.3 ± 0.4 / — | — | — | — |
| transition | disc pair | 92.4 ± 0.2 / 94.4 ± 0.2 | 89.6 ± 0.3 / 92.1 ± 0.3 | — | 96.7 ± 0.2 | 97.5 ± 0.2 |

## The fit review's crossing findings, measured on these tables (test)

| surface | crossings | no own cluster | of which the true helix is beyond \|z\| 20.07 cm (nominal radius / + 1 cm) |
|---|---|---|---|
| IL3 | 26,523 | 1,776 | 352 / 753 |
| IL4 | 21,038 | 1,271 | 273 / 497 |

| surface | crossings | OT helix at 16-16.5 cm, not searched (share of crossings) |
|---|---|---|
| ID3 | 14,319 | 586 (4.1 %) |
| ID4 | 9,762 | 615 (6.3 %) |

**By |η| (barrel: crossings / no own cluster / true helix beyond the module end; discs: crossings / OT helix in the band)**

| \|η\| | IL3 | IL4 | ID3 | ID4 |
|---|---|---|---|---|
| 0.0-0.4 | 7,539 / 312 / 0 | 7,539 / 322 / 0 | 0 / 0 | 0 / 0 |
| 0.4-0.8 | 7,301 / 305 / 5 | 7,248 / 308 / 12 | 0 / 0 | 0 / 0 |
| 0.8-1.2 | 7,026 / 405 / 53 | 5,487 / 435 / 170 | 1 / 0 | 0 / 0 |
| 1.2-1.6 | 4,360 / 638 / 236 | 764 / 206 / 91 | 223 / 144 | 0 / 0 |
| 1.6-2.0 | 297 / 116 / 58 | 0 / 0 / 0 | 5,993 / 442 | 1,739 / 573 |
| 2.0-2.4 | 0 / 0 / 0 | 0 / 0 / 0 | 7,715 / 0 | 7,636 / 42 |
| above 2.4 | 0 / 0 / 0 | 0 / 0 / 0 | 387 / 0 | 387 / 0 |

