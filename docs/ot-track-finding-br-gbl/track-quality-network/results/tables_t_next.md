# Tables: t_next (tracks_OT; test = TTbar 9, 10; second test = H→ττ 1-5; validation = TTbar 8)

Network trials (validation objective per seed; failed = non-finite; outlying = above the median by more than 2 % of the median trial's gain over the constant prediction):

| network | stage | chosen | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_next_s1500_dist0.5_OT | float | 2 | 5 | 0 | 0 | 1,376 (1,004) |
| net_next_s1500_dist0.5_OT | qat8 | 2 | 5 | 0 | 0 | 1,376 (1,004) |
| net_next_s1500_dist0.5_OT | qat6 | 2 | 5 | 0 | 0 | 1,376 (1,004) |
| net_next_s3000_dist0.5_OT | float | 2 | 5 | 0 | 0 | 2,976 (2,170) |
| net_next_s3000_dist0.5_OT | qat8 | 2 | 5 | 0 | 0 | 2,976 (2,170) |
| net_next_s3000_dist0.5_OT | qat6 | 2 | 5 | 0 | 0 | 2,976 (2,170) |
| net_next_s6000_dist0.5_OT | float | 3 | 5 | 0 | 0 | 5,824 (4,336) |
| net_next_s6000_dist0.5_OT | qat8 | 3 | 5 | 0 | 0 | 5,824 (4,336) |
| net_next_s6000_dist0.5_OT | qat6 | 3 | 5 | 0 | 0 | 5,824 (4,336) |
| net_next_s1500_dist0.5_flat_OT | float | 3 | 5 | 0 | 0 | 1,376 (1,004) |
| net_next_s1500_dist0.5_flat_OT | qat8 | 3 | 5 | 0 | 0 | 1,376 (1,004) |
| net_next_s1500_dist0.5_flat_OT | qat6 | 3 | 5 | 0 | 0 | 1,376 (1,004) |

## test: 200 events, 38,177 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_next_s1500_dist0.5_OT | float | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_OT | qat8 | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_OT | qat6 | z0 width, start radius | d0 corr. prompt, d0 corr. displaced |
| net_next_s3000_dist0.5_OT | float | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, z0 corr. b/c daughters |
| net_next_s3000_dist0.5_OT | qat8 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, z0 corr. b/c daughters |
| net_next_s3000_dist0.5_OT | qat6 | z0 width | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | float | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | qat8 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | qat6 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_next_s1500_dist0.5_flat_OT | float | z0 width | d0 width, d0 corr. prompt, d0 corr. b/c daughters |
| net_next_s1500_dist0.5_flat_OT | qat8 | z0 width | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_next_s1500_dist0.5_flat_OT | qat6 | z0 width | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7206 ± 0.0155 | +0.7738 ± 0.0145 | +0.6831 ± 0.0201 | +0.7080 ± 0.0180 | +0.5887 ± 0.0130 |
| net_next_s1500_dist0.5_OT|float − trees | +0.0143 ± 0.0043 * | -0.0286 ± 0.0049 * | - | - | - |
| net_next_s1500_dist0.5_OT|qat8 − trees | +0.0135 ± 0.0047 * | -0.0309 ± 0.0051 * | - | - | - |
| net_next_s1500_dist0.5_OT|qat6 − trees | +0.0005 ± 0.0079 | -0.0416 ± 0.0050 * | - | - | - |
| net_next_s3000_dist0.5_OT|float − trees | +0.0395 ± 0.0016 * | -0.0209 ± 0.0045 * | - | - | - |
| net_next_s3000_dist0.5_OT|qat8 − trees | +0.0383 ± 0.0020 * | -0.0213 ± 0.0046 * | - | - | - |
| net_next_s3000_dist0.5_OT|qat6 − trees | +0.0184 ± 0.0052 * | -0.0273 ± 0.0050 * | - | - | - |
| net_next_s6000_dist0.5_OT|float − trees | +0.0494 ± 0.0019 * | -0.0159 ± 0.0050 * | - | - | - |
| net_next_s6000_dist0.5_OT|qat8 − trees | +0.0477 ± 0.0020 * | -0.0170 ± 0.0051 * | - | - | - |
| net_next_s6000_dist0.5_OT|qat6 − trees | +0.0325 ± 0.0016 * | -0.0231 ± 0.0047 * | - | - | - |
| net_next_s1500_dist0.5_flat_OT|float − trees | +0.0329 ± 0.0019 * | -0.0263 ± 0.0048 * | - | - | - |
| net_next_s1500_dist0.5_flat_OT|qat8 − trees | +0.0312 ± 0.0017 * | -0.0271 ± 0.0049 * | - | - | - |
| net_next_s1500_dist0.5_flat_OT|qat6 − trees | +0.0160 ± 0.0029 * | -0.0327 ± 0.0052 * | - | - | - |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18590 ± 0.00258 | - |
| net_next_s1500_dist0.5_OT|float | 0.18611 ± 0.00255 | -0.0002 ± 0.0004 |
| net_next_s1500_dist0.5_OT|qat8 | 0.18633 ± 0.00254 | -0.0004 ± 0.0004 |
| net_next_s1500_dist0.5_OT|qat6 | 0.18717 ± 0.00265 | -0.0013 ± 0.0004 * |
| net_next_s3000_dist0.5_OT|float | 0.18467 ± 0.00260 | +0.0012 ± 0.0004 * |
| net_next_s3000_dist0.5_OT|qat8 | 0.18470 ± 0.00259 | +0.0012 ± 0.0004 * |
| net_next_s3000_dist0.5_OT|qat6 | 0.18526 ± 0.00263 | +0.0006 ± 0.0004 |
| net_next_s6000_dist0.5_OT|float | 0.18377 ± 0.00257 | +0.0021 ± 0.0004 * |
| net_next_s6000_dist0.5_OT|qat8 | 0.18382 ± 0.00258 | +0.0021 ± 0.0004 * |
| net_next_s6000_dist0.5_OT|qat6 | 0.18423 ± 0.00258 | +0.0017 ± 0.0004 * |
| net_next_s1500_dist0.5_flat_OT|float | 0.18577 ± 0.00255 | +0.0001 ± 0.0004 |
| net_next_s1500_dist0.5_flat_OT|qat8 | 0.18594 ± 0.00255 | -0.0000 ± 0.0004 |
| net_next_s1500_dist0.5_flat_OT|qat6 | 0.18609 ± 0.00257 | -0.0002 ± 0.0004 |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees | -198.20 ± 3.88 * | -316.42 ± 11.72 * | -136.20 ± 4.04 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees (flat |d0| weights) | -113.56 ± 3.06 * | -196.83 ± 11.19 * | -83.73 ± 5.81 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s1500_dist0.5_OT|float | -185.99 ± 3.99 * | -261.09 ± 12.28 * | -114.83 ± 2.49 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s1500_dist0.5_OT|qat8 | -187.75 ± 3.97 * | -264.97 ± 12.54 * | -116.35 ± 2.53 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s1500_dist0.5_OT|qat6 | -186.50 ± 3.98 * | -260.80 ± 12.09 * | -115.29 ± 2.51 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s3000_dist0.5_OT|float | -194.07 ± 4.03 * | -272.74 ± 11.92 * | -121.18 ± 2.47 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s3000_dist0.5_OT|qat8 | -200.28 ± 4.13 * | -281.06 ± 12.12 * | -124.75 ± 2.60 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s3000_dist0.5_OT|qat6 | -199.62 ± 4.05 * | -280.47 ± 11.90 * | -124.66 ± 2.57 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s6000_dist0.5_OT|float | -204.29 ± 4.15 * | -295.74 ± 12.12 * | -133.10 ± 3.13 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s6000_dist0.5_OT|qat8 | -209.60 ± 4.00 * | -311.58 ± 12.24 * | -136.16 ± 3.31 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s6000_dist0.5_OT|qat6 | -207.59 ± 4.12 * | -307.07 ± 12.15 * | -135.30 ± 3.24 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s1500_dist0.5_flat_OT|float | -15.51 ± 0.99 * | -21.27 ± 3.90 * | -9.68 ± 0.21 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s1500_dist0.5_flat_OT|qat8 | -28.80 ± 1.28 * | -38.34 ± 4.92 * | -17.56 ± 0.38 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_next_s1500_dist0.5_flat_OT|qat6 | -26.23 ± 1.19 * | -34.49 ± 4.80 * | -16.26 ± 0.35 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees | -43.01 ± 9.75 * | -75.32 ± 59.67 | -58.81 ± 12.86 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees (flat |d0| weights) | -24.99 ± 9.57 * | -71.91 ± 59.38 | -70.05 ± 20.76 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s1500_dist0.5_OT|float | -17.29 ± 13.88 | -41.74 ± 59.96 | -30.35 ± 8.23 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s1500_dist0.5_OT|qat8 | -21.53 ± 13.76 | -43.78 ± 61.27 | -30.63 ± 8.45 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s1500_dist0.5_OT|qat6 | -23.50 ± 12.71 | -39.61 ± 57.51 | -30.90 ± 8.33 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s3000_dist0.5_OT|float | -35.08 ± 12.91 * | -37.91 ± 63.26 | -33.84 ± 8.55 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s3000_dist0.5_OT|qat8 | -34.28 ± 12.43 * | -43.58 ± 65.08 | -35.20 ± 8.81 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s3000_dist0.5_OT|qat6 | -36.62 ± 12.60 * | -51.51 ± 65.70 | -35.57 ± 8.82 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s6000_dist0.5_OT|float | -32.68 ± 11.75 * | -50.88 ± 74.24 | -46.87 ± 10.02 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s6000_dist0.5_OT|qat8 | -34.25 ± 12.36 * | -43.22 ± 78.08 | -48.29 ± 10.66 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s6000_dist0.5_OT|qat6 | -34.66 ± 12.76 * | -60.93 ± 74.50 | -48.45 ± 10.33 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s1500_dist0.5_flat_OT|float | -7.72 ± 3.86 * | -18.04 ± 8.82 * | -3.33 ± 0.75 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s1500_dist0.5_flat_OT|qat8 | -11.29 ± 5.01 * | -30.90 ± 14.11 * | -6.28 ± 1.30 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_next_s1500_dist0.5_flat_OT|qat6 | -11.31 ± 4.94 * | -30.93 ± 13.21 * | -5.74 ± 1.25 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees | -85.58 ± 20.99 * | -445.46 ± 151.37 * | -142.99 ± 11.39 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees (flat |d0| weights) | -82.50 ± 18.73 * | -617.54 ± 182.47 * | -259.83 ± 24.27 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s1500_dist0.5_OT|float | -83.02 ± 21.10 * | -220.94 ± 109.97 * | -51.42 ± 4.88 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s1500_dist0.5_OT|qat8 | -81.05 ± 21.31 * | -226.10 ± 111.37 * | -53.66 ± 5.00 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s1500_dist0.5_OT|qat6 | -77.35 ± 20.82 * | -228.14 ± 111.97 * | -53.30 ± 4.94 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s3000_dist0.5_OT|float | -80.12 ± 21.14 * | -214.83 ± 113.41 | -54.61 ± 5.00 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s3000_dist0.5_OT|qat8 | -70.81 ± 21.61 * | -229.45 ± 114.66 * | -60.86 ± 5.31 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s3000_dist0.5_OT|qat6 | -76.84 ± 21.62 * | -225.56 ± 114.03 | -59.53 ± 5.25 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s6000_dist0.5_OT|float | -64.51 ± 21.01 * | -252.99 ± 112.51 * | -90.56 ± 7.01 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s6000_dist0.5_OT|qat8 | -75.57 ± 21.27 * | -266.54 ± 116.56 * | -100.46 ± 8.30 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s6000_dist0.5_OT|qat6 | -79.17 ± 20.86 * | -265.34 ± 113.23 * | -98.34 ± 8.04 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s1500_dist0.5_flat_OT|float | -6.93 ± 5.70 | +1.00 ± 9.37 | -3.59 ± 0.33 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s1500_dist0.5_flat_OT|qat8 | -21.21 ± 8.05 * | +0.75 ± 16.82 | -6.31 ± 0.64 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_next_s1500_dist0.5_flat_OT|qat6 | -18.54 ± 7.93 * | +0.92 ± 15.44 | -5.59 ± 0.64 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees | -187.96 ± 3.96 * | -320.72 ± 15.62 * | -100.59 ± 5.29 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees (flat |d0| weights) | -111.45 ± 2.89 * | -225.41 ± 16.39 * | -112.67 ± 7.58 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s1500_dist0.5_OT|float | -174.30 ± 3.95 * | -253.60 ± 15.57 * | -64.72 ± 3.49 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s1500_dist0.5_OT|qat8 | -176.92 ± 4.02 * | -256.77 ± 15.68 * | -66.01 ± 3.54 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s1500_dist0.5_OT|qat6 | -174.46 ± 4.10 * | -254.65 ± 15.81 * | -65.46 ± 3.49 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s3000_dist0.5_OT|float | -183.36 ± 3.89 * | -267.30 ± 16.84 * | -68.26 ± 3.66 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s3000_dist0.5_OT|qat8 | -187.65 ± 3.97 * | -271.52 ± 17.65 * | -71.57 ± 3.86 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s3000_dist0.5_OT|qat6 | -186.81 ± 4.03 * | -269.95 ± 17.45 * | -71.14 ± 3.80 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s6000_dist0.5_OT|float | -192.82 ± 3.89 * | -300.56 ± 17.81 * | -83.78 ± 4.18 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s6000_dist0.5_OT|qat8 | -196.62 ± 3.97 * | -300.81 ± 18.36 * | -87.96 ± 4.53 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s6000_dist0.5_OT|qat6 | -194.19 ± 3.99 * | -297.92 ± 17.58 * | -86.98 ± 4.51 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s1500_dist0.5_flat_OT|float | -15.02 ± 1.24 * | -17.08 ± 4.36 * | -5.41 ± 0.29 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s1500_dist0.5_flat_OT|qat8 | -28.14 ± 1.36 * | -35.13 ± 6.85 * | -9.74 ± 0.55 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_next_s1500_dist0.5_flat_OT|qat6 | -25.52 ± 1.39 * | -32.59 ± 6.61 * | -8.95 ± 0.51 * |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | trees | -10.90 ± 6.72 | -67.85 ± 39.31 | -209.57 ± 21.13 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s1500_dist0.5_OT|float | -0.44 ± 1.03 | -1.22 ± 2.20 | +0.01 ± 0.02 |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s1500_dist0.5_OT|qat8 | -0.40 ± 0.96 | -1.19 ± 2.04 | +0.01 ± 0.02 |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s1500_dist0.5_OT|qat6 | +0.13 ± 0.71 | -0.89 ± 1.28 | -0.01 ± 0.02 |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s3000_dist0.5_OT|float | +0.10 ± 0.43 | -0.57 ± 0.79 | -0.05 ± 0.01 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s3000_dist0.5_OT|qat8 | +0.07 ± 0.46 | -0.41 ± 0.86 | -0.05 ± 0.01 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s3000_dist0.5_OT|qat6 | +0.31 ± 0.44 | -0.49 ± 0.82 | -0.04 ± 0.01 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s6000_dist0.5_OT|float | -0.45 ± 0.99 | -0.05 ± 1.59 | -0.06 ± 0.03 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s6000_dist0.5_OT|qat8 | -0.61 ± 1.06 | -0.07 ± 1.78 | -0.07 ± 0.03 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s6000_dist0.5_OT|qat6 | -0.71 ± 1.11 | -0.22 ± 2.04 | -0.06 ± 0.03 |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s1500_dist0.5_flat_OT|float | -0.54 ± 0.61 | +0.31 ± 0.92 | -0.02 ± 0.05 |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s1500_dist0.5_flat_OT|qat8 | -0.84 ± 0.63 | +0.40 ± 1.01 | -0.02 ± 0.06 |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_next_s1500_dist0.5_flat_OT|qat6 | -0.72 ± 0.65 | +0.22 ± 0.99 | -0.02 ± 0.06 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | trees | -3.25 ± 40.99 | -118.63 ± 170.02 | -441.87 ± 160.71 * |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s1500_dist0.5_OT|float | +0.74 ± 1.01 | +2.35 ± 1.88 | +0.18 ± 0.08 * |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s1500_dist0.5_OT|qat8 | +0.63 ± 0.90 | +2.16 ± 1.70 | +0.15 ± 0.07 * |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s1500_dist0.5_OT|qat6 | +0.05 ± 0.59 | +1.33 ± 1.07 | +0.05 ± 0.05 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s3000_dist0.5_OT|float | -0.95 ± 0.41 * | +0.26 ± 0.63 | -0.03 ± 0.05 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s3000_dist0.5_OT|qat8 | -1.03 ± 0.45 * | +0.17 ± 0.70 | -0.02 ± 0.04 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s3000_dist0.5_OT|qat6 | -0.84 ± 0.45 | +0.33 ± 0.64 | +0.03 ± 0.05 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s6000_dist0.5_OT|float | -2.04 ± 1.24 | +1.61 ± 1.22 | -0.05 ± 0.09 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s6000_dist0.5_OT|qat8 | -2.34 ± 1.35 | +1.64 ± 1.38 | -0.06 ± 0.11 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s6000_dist0.5_OT|qat6 | -1.92 ± 1.38 | +1.86 ± 1.60 | -0.02 ± 0.11 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s1500_dist0.5_flat_OT|float | -0.85 ± 0.73 | -0.06 ± 0.74 | +0.29 ± 0.22 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s1500_dist0.5_flat_OT|qat8 | -0.82 ± 0.77 | +0.09 ± 0.79 | +0.32 ± 0.23 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_next_s1500_dist0.5_flat_OT|qat6 | -0.65 ± 0.78 | -0.12 ± 0.85 | +0.32 ± 0.24 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | trees | -19.43 ± 29.94 | -807.97 ± 249.45 * | -539.64 ± 95.15 * |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s1500_dist0.5_OT|float | +0.97 ± 1.75 | -2.71 ± 2.58 | +0.06 ± 0.07 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s1500_dist0.5_OT|qat8 | +0.96 ± 1.63 | -2.52 ± 2.35 | +0.05 ± 0.06 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s1500_dist0.5_OT|qat6 | +0.97 ± 1.11 | -1.69 ± 1.42 | +0.02 ± 0.04 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s3000_dist0.5_OT|float | -0.31 ± 1.00 | -0.33 ± 1.16 | -0.02 ± 0.04 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s3000_dist0.5_OT|qat8 | -0.50 ± 1.04 | -0.22 ± 1.26 | -0.02 ± 0.04 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s3000_dist0.5_OT|qat6 | -0.54 ± 0.89 | -0.33 ± 1.13 | +0.01 ± 0.03 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s6000_dist0.5_OT|float | +0.27 ± 2.02 | -1.84 ± 1.95 | -0.08 ± 0.09 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s6000_dist0.5_OT|qat8 | +0.43 ± 2.27 | -2.02 ± 2.21 | -0.07 ± 0.10 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s6000_dist0.5_OT|qat6 | +0.53 ± 2.44 | -3.01 ± 2.46 | -0.05 ± 0.09 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s1500_dist0.5_flat_OT|float | +1.12 ± 0.94 | +2.25 ± 1.39 | +0.01 ± 0.18 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s1500_dist0.5_flat_OT|qat8 | +1.35 ± 1.04 | +2.23 ± 1.63 | +0.03 ± 0.19 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_next_s1500_dist0.5_flat_OT|qat6 | +0.93 ± 1.03 | +2.36 ± 1.59 | +0.03 ± 0.19 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | trees | -7.30 ± 6.81 | -66.36 ± 38.60 | -260.23 ± 24.44 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s1500_dist0.5_OT|float | +0.94 ± 1.05 | +1.64 ± 2.19 | +0.02 ± 0.02 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s1500_dist0.5_OT|qat8 | +1.06 ± 1.00 | +1.47 ± 2.04 | +0.01 ± 0.02 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s1500_dist0.5_OT|qat6 | +0.67 ± 0.70 | +0.49 ± 1.20 | -0.00 ± 0.01 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s3000_dist0.5_OT|float | +0.07 ± 0.51 | -0.28 ± 0.90 | -0.04 ± 0.01 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s3000_dist0.5_OT|qat8 | +0.08 ± 0.56 | -0.40 ± 0.96 | -0.04 ± 0.01 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s3000_dist0.5_OT|qat6 | +0.12 ± 0.51 | -0.15 ± 0.92 | -0.03 ± 0.01 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s6000_dist0.5_OT|float | +0.79 ± 1.02 | +0.77 ± 1.65 | -0.06 ± 0.03 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s6000_dist0.5_OT|qat8 | +0.82 ± 1.09 | +0.83 ± 1.85 | -0.07 ± 0.03 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s6000_dist0.5_OT|qat6 | +0.57 ± 1.13 | +1.24 ± 2.11 | -0.06 ± 0.03 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s1500_dist0.5_flat_OT|float | +0.27 ± 0.61 | +0.55 ± 0.95 | -0.02 ± 0.05 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s1500_dist0.5_flat_OT|qat8 | +0.48 ± 0.61 | +0.99 ± 1.07 | -0.01 ± 0.06 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_next_s1500_dist0.5_flat_OT|qat6 | +0.63 ± 0.59 | +1.12 ± 1.06 | -0.01 ± 0.06 |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | trees | +0.37 ± 2.38 | -1.04 ± 14.10 | -36.80 ± 3.46 * |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | trees | -2.16 ± 8.35 | +12.34 ± 45.40 | -74.79 ± 34.31 * |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | trees | -0.94 ± 9.92 | -24.20 ± 69.33 | -115.27 ± 20.35 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | trees | -1.82 ± 2.39 | -19.46 ± 14.65 | -45.39 ± 4.05 * |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 81.6 / 242.7 / 153.8 | trees | -28.18 ± 0.52 * | -57.97 ± 1.91 * | -20.28 ± 0.61 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | trees | -12.34 ± 1.65 * | -16.22 ± 10.41 | -4.98 ± 1.51 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | trees | -24.67 ± 2.84 * | -50.57 ± 23.79 * | -16.16 ± 1.69 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | trees | -28.08 ± 0.50 * | -62.04 ± 2.20 * | -15.28 ± 0.60 * |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | trees | -1057.91 ± 24.55 * | -1866.95 ± 85.56 * | -707.56 ± 23.61 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | trees | -213.32 ± 68.99 * | -597.58 ± 383.96 | -305.22 ± 57.79 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | trees | -644.57 ± 131.94 * | -2308.05 ± 913.01 * | -630.78 ± 43.66 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | trees | -1022.86 ± 25.06 * | -1714.14 ± 100.20 * | -577.00 ± 19.33 * |

## test_htt: 250 events, 43,363 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_next_s1500_dist0.5_OT | float | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_OT | qat8 | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_OT | qat6 | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s3000_dist0.5_OT | float | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s3000_dist0.5_OT | qat8 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s3000_dist0.5_OT | qat6 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | float | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | qat8 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | qat6 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_flat_OT | float | none | none |
| net_next_s1500_dist0.5_flat_OT | qat8 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_flat_OT | qat6 | none | none |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7248 ± 0.0131 | +0.7521 ± 0.0136 | +0.6630 ± 0.0152 | +0.7484 ± 0.0151 | +0.5527 ± 0.0152 |
| net_next_s1500_dist0.5_OT|float − trees | +0.0174 ± 0.0011 * | -0.0288 ± 0.0042 * | - | - | - |
| net_next_s1500_dist0.5_OT|qat8 − trees | +0.0173 ± 0.0011 * | -0.0287 ± 0.0042 * | - | - | - |
| net_next_s1500_dist0.5_OT|qat6 − trees | +0.0061 ± 0.0015 * | -0.0427 ± 0.0057 * | - | - | - |
| net_next_s3000_dist0.5_OT|float − trees | +0.0394 ± 0.0012 * | -0.0202 ± 0.0035 * | - | - | - |
| net_next_s3000_dist0.5_OT|qat8 − trees | +0.0387 ± 0.0012 * | -0.0193 ± 0.0034 * | - | - | - |
| net_next_s3000_dist0.5_OT|qat6 − trees | +0.0220 ± 0.0016 * | -0.0295 ± 0.0040 * | - | - | - |
| net_next_s6000_dist0.5_OT|float − trees | +0.0471 ± 0.0012 * | -0.0157 ± 0.0040 * | - | - | - |
| net_next_s6000_dist0.5_OT|qat8 − trees | +0.0461 ± 0.0012 * | -0.0162 ± 0.0040 * | - | - | - |
| net_next_s6000_dist0.5_OT|qat6 − trees | +0.0290 ± 0.0016 * | -0.0235 ± 0.0043 * | - | - | - |
| net_next_s1500_dist0.5_flat_OT|qat8 − trees | +0.0279 ± 0.0015 * | -0.0246 ± 0.0056 * | - | - | - |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.16442 ± 0.00230 | - |
| net_next_s1500_dist0.5_OT|float | 0.16356 ± 0.00237 | +0.0009 ± 0.0004 * |
| net_next_s1500_dist0.5_OT|qat8 | 0.16368 ± 0.00237 | +0.0007 ± 0.0004 |
| net_next_s1500_dist0.5_OT|qat6 | 0.16397 ± 0.00244 | +0.0004 ± 0.0004 |
| net_next_s3000_dist0.5_OT|float | 0.16226 ± 0.00236 | +0.0022 ± 0.0004 * |
| net_next_s3000_dist0.5_OT|qat8 | 0.16219 ± 0.00235 | +0.0022 ± 0.0004 * |
| net_next_s3000_dist0.5_OT|qat6 | 0.16277 ± 0.00236 | +0.0016 ± 0.0004 * |
| net_next_s6000_dist0.5_OT|float | 0.16180 ± 0.00234 | +0.0026 ± 0.0004 * |
| net_next_s6000_dist0.5_OT|qat8 | 0.16173 ± 0.00235 | +0.0027 ± 0.0004 * |
| net_next_s6000_dist0.5_OT|qat6 | 0.16227 ± 0.00236 | +0.0022 ± 0.0004 * |
| net_next_s1500_dist0.5_flat_OT|qat8 | 0.16339 ± 0.00237 | +0.0010 ± 0.0004 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees | -204.55 ± 3.30 * | -339.55 ± 9.12 * | -132.35 ± 3.56 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees (flat |d0| weights) | -114.24 ± 3.05 * | -216.87 ± 9.81 * | -83.09 ± 4.03 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s1500_dist0.5_OT|float | -195.17 ± 3.44 * | -287.82 ± 10.95 * | -115.48 ± 2.61 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s1500_dist0.5_OT|qat8 | -196.33 ± 3.64 * | -292.29 ± 11.11 * | -116.80 ± 2.65 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s1500_dist0.5_OT|qat6 | -193.94 ± 3.47 * | -295.01 ± 10.99 * | -115.91 ± 2.61 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s3000_dist0.5_OT|float | -201.88 ± 3.48 * | -301.20 ± 9.53 * | -120.11 ± 2.53 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s3000_dist0.5_OT|qat8 | -207.16 ± 3.54 * | -312.55 ± 8.97 * | -123.25 ± 2.66 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s3000_dist0.5_OT|qat6 | -206.84 ± 3.61 * | -311.36 ± 8.89 * | -123.18 ± 2.63 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s6000_dist0.5_OT|float | -213.80 ± 3.31 * | -328.05 ± 9.29 * | -129.99 ± 3.04 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s6000_dist0.5_OT|qat8 | -218.05 ± 3.32 * | -339.76 ± 10.04 * | -132.00 ± 3.15 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s6000_dist0.5_OT|qat6 | -216.81 ± 3.24 * | -336.90 ± 9.60 * | -131.25 ± 3.08 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_next_s1500_dist0.5_flat_OT|qat8 | -29.98 ± 1.25 * | -40.05 ± 4.18 * | -17.91 ± 0.34 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees | -45.54 ± 40.92 | -279.60 ± 71.02 * | -64.94 ± 18.84 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees (flat |d0| weights) | -30.81 ± 37.01 | -206.66 ± 84.86 * | -147.59 ± 65.46 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s1500_dist0.5_OT|float | -25.23 ± 43.80 | -304.52 ± 79.68 * | -38.79 ± 28.40 |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s1500_dist0.5_OT|qat8 | -27.13 ± 43.82 | -314.83 ± 82.30 * | -41.35 ± 28.44 |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s1500_dist0.5_OT|qat6 | -31.57 ± 43.45 | -308.84 ± 78.03 * | -41.60 ± 27.47 |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s3000_dist0.5_OT|float | -47.13 ± 45.63 | -304.14 ± 83.68 * | -58.75 ± 22.71 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s3000_dist0.5_OT|qat8 | -31.18 ± 44.28 | -305.62 ± 86.41 * | -64.73 ± 21.97 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s3000_dist0.5_OT|qat6 | -27.82 ± 42.08 | -304.04 ± 85.01 * | -64.42 ± 21.51 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s6000_dist0.5_OT|float | -41.37 ± 46.70 | -322.49 ± 95.58 * | -84.13 ± 24.11 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s6000_dist0.5_OT|qat8 | -30.77 ± 47.02 | -310.16 ± 97.99 * | -94.64 ± 29.31 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s6000_dist0.5_OT|qat6 | -21.67 ± 45.94 | -305.08 ± 94.93 * | -92.36 ± 28.69 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_next_s1500_dist0.5_flat_OT|qat8 | -9.35 ± 17.69 | -31.95 ± 20.50 | -8.04 ± 6.10 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees | -86.24 ± 29.16 * | -665.10 ± 184.01 * | +14.92 ± 92.66 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees (flat |d0| weights) | -135.36 ± 23.74 * | -1019.09 ± 216.86 * | -8.77 ± 167.05 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s1500_dist0.5_OT|float | -57.28 ± 26.19 * | -177.95 ± 133.95 | +0.48 ± 23.64 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s1500_dist0.5_OT|qat8 | -55.97 ± 26.21 * | -190.20 ± 135.19 | +0.49 ± 24.62 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s1500_dist0.5_OT|qat6 | -61.68 ± 26.35 * | -176.23 ± 135.64 | +0.56 ± 24.41 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s3000_dist0.5_OT|float | -58.81 ± 27.11 * | -225.01 ± 136.56 | +4.72 ± 28.01 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s3000_dist0.5_OT|qat8 | -58.96 ± 27.00 * | -254.53 ± 139.55 | +5.16 ± 32.34 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s3000_dist0.5_OT|qat6 | -55.15 ± 27.11 * | -241.48 ± 139.65 | +5.01 ± 31.25 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s6000_dist0.5_OT|float | -68.30 ± 30.60 * | -348.28 ± 144.83 * | +8.75 ± 49.62 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s6000_dist0.5_OT|qat8 | -66.26 ± 31.81 * | -419.77 ± 146.73 * | +10.14 ± 55.90 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s6000_dist0.5_OT|qat6 | -79.32 ± 30.90 * | -406.69 ± 145.63 * | +9.72 ± 54.72 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_next_s1500_dist0.5_flat_OT|qat8 | -30.74 ± 9.34 * | -28.88 ± 19.01 | -0.46 ± 3.26 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees | -197.77 ± 3.38 * | -293.20 ± 18.20 * | +2.28 ± 51.79 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees (flat |d0| weights) | -116.35 ± 2.82 * | -197.22 ± 14.90 * | -3.89 ± 60.02 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s1500_dist0.5_OT|float | -187.04 ± 3.47 * | -236.93 ± 15.99 * | -1.68 ± 30.39 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s1500_dist0.5_OT|qat8 | -190.57 ± 3.34 * | -242.86 ± 16.87 * | -1.70 ± 30.91 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s1500_dist0.5_OT|qat6 | -187.20 ± 3.18 * | -239.75 ± 15.86 * | -1.66 ± 30.68 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s3000_dist0.5_OT|float | -194.65 ± 3.42 * | -257.70 ± 16.46 * | -0.51 ± 32.51 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s3000_dist0.5_OT|qat8 | -199.66 ± 3.49 * | -272.08 ± 17.12 * | -0.43 ± 34.27 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s3000_dist0.5_OT|qat6 | -198.72 ± 3.45 * | -271.92 ± 16.72 * | -0.47 ± 33.97 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s6000_dist0.5_OT|float | -204.47 ± 3.41 * | -291.15 ± 15.67 * | +0.52 ± 40.12 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s6000_dist0.5_OT|qat8 | -208.92 ± 3.43 * | -289.32 ± 16.16 * | +0.89 ± 42.16 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s6000_dist0.5_OT|qat6 | -208.75 ± 3.45 * | -295.59 ± 16.63 * | +0.78 ± 41.70 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_next_s1500_dist0.5_flat_OT|qat8 | -30.13 ± 1.29 * | -31.40 ± 4.62 * | -0.43 ± 4.74 |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | trees | -23.52 ± 7.97 * | -126.89 ± 37.85 * | -268.75 ± 29.15 * |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s1500_dist0.5_OT|float | +0.10 ± 0.99 | +0.24 ± 2.31 | -0.00 ± 0.02 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s1500_dist0.5_OT|qat8 | -0.20 ± 0.94 | -0.08 ± 2.13 | -0.00 ± 0.02 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s1500_dist0.5_OT|qat6 | -0.18 ± 0.71 | -0.26 ± 1.29 | -0.00 ± 0.01 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s3000_dist0.5_OT|float | -0.26 ± 0.43 | -0.18 ± 0.51 | -0.01 ± 0.01 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s3000_dist0.5_OT|qat8 | -0.17 ± 0.47 | -0.16 ± 0.56 | -0.01 ± 0.01 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s3000_dist0.5_OT|qat6 | +0.11 ± 0.47 | -0.21 ± 0.57 | -0.00 ± 0.01 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s6000_dist0.5_OT|float | -0.60 ± 0.94 | -0.62 ± 1.20 | -0.01 ± 0.02 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s6000_dist0.5_OT|qat8 | -0.76 ± 1.00 | -0.79 ± 1.34 | -0.00 ± 0.03 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s6000_dist0.5_OT|qat6 | -0.86 ± 1.10 | -0.90 ± 1.74 | -0.00 ± 0.03 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_next_s1500_dist0.5_flat_OT|qat8 | -0.25 ± 0.58 | +0.18 ± 0.73 | -0.05 ± 0.05 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | trees | -29.10 ± 70.87 | +83.10 ± 2215.48 | -870.26 ± 682.10 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s1500_dist0.5_OT|float | +0.51 ± 1.15 | +1.48 ± 1.24 | +0.04 ± 0.18 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s1500_dist0.5_OT|qat8 | +0.44 ± 1.04 | +1.17 ± 1.09 | -0.01 ± 0.19 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s1500_dist0.5_OT|qat6 | +0.36 ± 0.67 | +0.12 ± 0.55 | -0.12 ± 0.17 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s3000_dist0.5_OT|float | -0.98 ± 0.56 | -0.69 ± 0.77 | -0.14 ± 0.26 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s3000_dist0.5_OT|qat8 | -0.98 ± 0.62 | -0.70 ± 0.85 | -0.09 ± 0.27 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s3000_dist0.5_OT|qat6 | -0.88 ± 0.60 | -0.01 ± 0.66 | +0.08 ± 0.25 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s6000_dist0.5_OT|float | -0.15 ± 1.36 | -0.35 ± 1.01 | -0.37 ± 0.42 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s6000_dist0.5_OT|qat8 | -0.18 ± 1.50 | -0.45 ± 1.15 | -0.45 ± 0.49 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s6000_dist0.5_OT|qat6 | -0.12 ± 1.50 | +0.01 ± 1.12 | -0.44 ± 0.50 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_next_s1500_dist0.5_flat_OT|qat8 | +0.10 ± 1.01 | +1.04 ± 0.60 | +0.64 ± 0.56 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | trees | +42.96 ± 43.32 | -422.94 ± 328.40 | -6.84 ± 300.25 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s1500_dist0.5_OT|float | -0.45 ± 1.82 | +2.73 ± 2.33 | +0.04 ± 0.08 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s1500_dist0.5_OT|qat8 | -0.60 ± 1.72 | +2.44 ± 2.22 | +0.02 ± 0.06 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s1500_dist0.5_OT|qat6 | +0.15 ± 1.15 | +0.97 ± 1.42 | -0.00 ± 0.03 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s3000_dist0.5_OT|float | -0.23 ± 1.03 | -1.00 ± 1.28 | -0.02 ± 0.03 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s3000_dist0.5_OT|qat8 | -0.09 ± 1.09 | -1.19 ± 1.35 | -0.01 ± 0.02 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s3000_dist0.5_OT|qat6 | +0.03 ± 0.95 | -0.80 ± 1.16 | +0.03 ± 0.04 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s6000_dist0.5_OT|float | +0.99 ± 1.79 | -1.33 ± 2.22 | +0.00 ± 0.05 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s6000_dist0.5_OT|qat8 | +1.17 ± 2.03 | -1.81 ± 2.55 | -0.01 ± 0.06 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s6000_dist0.5_OT|qat6 | +1.27 ± 2.24 | -0.87 ± 2.80 | +0.01 ± 0.07 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_next_s1500_dist0.5_flat_OT|qat8 | +0.81 ± 0.85 | -1.10 ± 1.53 | +0.22 ± 0.28 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | trees | -25.65 ± 7.75 * | -129.56 ± 34.41 * | -39.45 ± 134.58 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s1500_dist0.5_OT|float | +0.06 ± 0.93 | +0.31 ± 2.47 | +0.01 ± 0.02 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s1500_dist0.5_OT|qat8 | +0.05 ± 0.86 | +0.55 ± 2.30 | +0.01 ± 0.01 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s1500_dist0.5_OT|qat6 | +0.47 ± 0.67 | +0.66 ± 1.46 | -0.00 ± 0.01 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s3000_dist0.5_OT|float | -0.14 ± 0.54 | -0.41 ± 0.91 | -0.01 ± 0.01 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s3000_dist0.5_OT|qat8 | -0.02 ± 0.55 | -0.49 ± 0.97 | -0.00 ± 0.01 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s3000_dist0.5_OT|qat6 | -0.19 ± 0.54 | -0.36 ± 0.91 | +0.01 ± 0.01 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s6000_dist0.5_OT|float | +0.44 ± 0.93 | +0.39 ± 1.80 | -0.00 ± 0.01 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s6000_dist0.5_OT|qat8 | +0.51 ± 0.97 | +0.57 ± 1.99 | -0.00 ± 0.02 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s6000_dist0.5_OT|qat6 | +0.63 ± 1.05 | +0.86 ± 2.25 | +0.00 ± 0.02 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_next_s1500_dist0.5_flat_OT|qat8 | -0.57 ± 0.56 | -0.56 ± 0.86 | +0.06 ± 0.08 |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 834.1 / 3791.0 / 2719.7 | trees | -6.36 ± 2.64 * | -36.58 ± 14.60 * | -47.01 ± 4.75 * |
| b/c daughters (131) | 501.6 / 2128.6 / 2057.3 | trees | +16.56 ± 20.30 | +30.62 ± 596.38 | -219.56 ± 167.81 |
| displaced (3,626) | 1058.9 / 4903.5 / 3247.5 | trees | -3.86 ± 10.86 | -76.16 ± 117.38 | -116.89 ± 23.87 * |
| all matched (42,745) | 852.7 / 3892.7 / 2768.4 | trees | -4.92 ± 2.78 | -39.82 ± 15.49 * | -53.84 ± 4.96 * |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 83.4 / 245.4 / 163.0 | trees | -28.99 ± 0.50 * | -59.88 ± 2.05 * | -19.08 ± 1.29 * |
| b/c daughters (131) | 37.7 / 168.2 / 92.1 | trees | -12.73 ± 6.41 | -37.93 ± 14.39 * | -9.98 ± 4.44 * |
| displaced (3,626) | 171.4 / 1559.9 / 766.7 | trees | -34.77 ± 4.59 * | -38.47 ± 25.82 | -21.94 ± 1.51 * |
| all matched (42,745) | 86.8 / 293.7 / 272.4 | trees | -29.67 ± 0.51 * | -58.95 ± 2.51 * | -15.44 ± 0.61 * |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 3820.6 / 10562.7 / 6093.8 | trees | -1082.72 ± 19.30 * | -1963.06 ± 72.33 * | -680.36 ± 23.71 * |
| b/c daughters (131) | 1991.4 / 7198.4 / 3720.0 | trees | -426.81 ± 220.56 | -1702.64 ± 1001.27 | -246.61 ± 180.22 |
| displaced (3,626) | 6888.5 / 53423.0 / 30672.8 | trees | -675.50 ± 150.27 * | -3015.95 ± 851.00 * | -624.56 ± 146.18 * |
| all matched (42,745) | 3958.0 / 12381.3 / 10667.4 | trees | -1070.76 ± 21.33 * | -1861.11 ± 91.35 * | -498.26 ± 65.07 * |

## val: 100 events, 18,809 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_next_s1500_dist0.5_OT | float | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_OT | qat8 | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_OT | qat6 | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s3000_dist0.5_OT | float | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s3000_dist0.5_OT | qat8 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s3000_dist0.5_OT | qat6 | z0 width | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | float | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | qat8 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s6000_dist0.5_OT | qat6 | z0 width | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_flat_OT | float | none | none |
| net_next_s1500_dist0.5_flat_OT | qat8 | z0 width | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_next_s1500_dist0.5_flat_OT | qat6 | none | none |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7219 ± 0.0174 | +0.7734 ± 0.0232 | +0.6478 ± 0.0344 | +0.7344 ± 0.0247 | +0.5803 ± 0.0194 |
| net_next_s1500_dist0.5_OT|float − trees | +0.0198 ± 0.0019 * | -0.0283 ± 0.0057 * | - | - | - |
| net_next_s1500_dist0.5_OT|qat8 − trees | +0.0199 ± 0.0020 * | -0.0301 ± 0.0058 * | - | - | - |
| net_next_s1500_dist0.5_OT|qat6 − trees | +0.0093 ± 0.0030 * | -0.0424 ± 0.0066 * | - | - | - |
| net_next_s3000_dist0.5_OT|float − trees | +0.0411 ± 0.0023 * | -0.0210 ± 0.0071 * | - | - | - |
| net_next_s3000_dist0.5_OT|qat8 − trees | +0.0416 ± 0.0021 * | -0.0178 ± 0.0069 * | - | - | - |
| net_next_s3000_dist0.5_OT|qat6 − trees | +0.0260 ± 0.0023 * | -0.0325 ± 0.0079 * | - | - | - |
| net_next_s6000_dist0.5_OT|float − trees | +0.0478 ± 0.0028 * | -0.0135 ± 0.0061 * | - | - | - |
| net_next_s6000_dist0.5_OT|qat8 − trees | +0.0464 ± 0.0026 * | -0.0136 ± 0.0064 * | - | - | - |
| net_next_s6000_dist0.5_OT|qat6 − trees | +0.0327 ± 0.0032 * | -0.0211 ± 0.0067 * | - | - | - |
| net_next_s1500_dist0.5_flat_OT|qat8 − trees | +0.0321 ± 0.0029 * | -0.0308 ± 0.0063 * | - | - | - |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18267 ± 0.00346 | - |
| net_next_s1500_dist0.5_OT|float | 0.18211 ± 0.00356 | +0.0006 ± 0.0008 |
| net_next_s1500_dist0.5_OT|qat8 | 0.18210 ± 0.00356 | +0.0006 ± 0.0008 |
| net_next_s1500_dist0.5_OT|qat6 | 0.18365 ± 0.00375 | -0.0010 ± 0.0009 |
| net_next_s3000_dist0.5_OT|float | 0.18091 ± 0.00359 | +0.0018 ± 0.0007 * |
| net_next_s3000_dist0.5_OT|qat8 | 0.18082 ± 0.00359 | +0.0018 ± 0.0007 * |
| net_next_s3000_dist0.5_OT|qat6 | 0.18120 ± 0.00361 | +0.0015 ± 0.0007 |
| net_next_s6000_dist0.5_OT|float | 0.17961 ± 0.00346 | +0.0031 ± 0.0005 * |
| net_next_s6000_dist0.5_OT|qat8 | 0.17937 ± 0.00348 | +0.0033 ± 0.0005 * |
| net_next_s6000_dist0.5_OT|qat6 | 0.18021 ± 0.00350 | +0.0025 ± 0.0006 * |
| net_next_s1500_dist0.5_flat_OT|qat8 | 0.18167 ± 0.00354 | +0.0010 ± 0.0007 |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees | -204.83 ± 6.19 * | -306.96 ± 17.06 * | -134.34 ± 4.71 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees (flat |d0| weights) | -109.98 ± 5.33 * | -192.37 ± 14.93 * | -79.98 ± 5.55 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s1500_dist0.5_OT|float | -192.53 ± 6.06 * | -254.66 ± 17.83 * | -114.94 ± 3.47 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s1500_dist0.5_OT|qat8 | -193.12 ± 6.13 * | -255.79 ± 18.29 * | -116.26 ± 3.52 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s1500_dist0.5_OT|qat6 | -192.12 ± 6.04 * | -251.70 ± 17.23 * | -115.35 ± 3.46 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s3000_dist0.5_OT|float | -199.71 ± 6.11 * | -251.96 ± 20.96 * | -119.06 ± 3.45 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s3000_dist0.5_OT|qat8 | -202.16 ± 6.07 * | -266.60 ± 22.11 * | -122.20 ± 3.60 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s3000_dist0.5_OT|qat6 | -202.86 ± 6.10 * | -262.28 ± 21.42 * | -122.16 ± 3.54 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s6000_dist0.5_OT|float | -210.45 ± 6.68 * | -288.44 ± 17.53 * | -131.17 ± 3.95 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s6000_dist0.5_OT|qat8 | -215.17 ± 6.51 * | -295.60 ± 18.22 * | -133.74 ± 4.13 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s6000_dist0.5_OT|qat6 | -213.34 ± 6.53 * | -290.12 ± 17.54 * | -132.97 ± 4.04 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_next_s1500_dist0.5_flat_OT|qat8 | -28.44 ± 1.99 * | -41.83 ± 6.11 * | -17.37 ± 0.49 * |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees | -40.67 ± 14.35 * | -257.50 ± 76.04 * | -22.63 ± 36.80 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees (flat |d0| weights) | -30.94 ± 11.56 * | -213.48 ± 73.73 * | -10.29 ± 47.52 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s1500_dist0.5_OT|float | -19.39 ± 14.73 | -201.86 ± 78.26 * | +8.46 ± 15.46 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s1500_dist0.5_OT|qat8 | -15.75 ± 14.49 | -199.99 ± 78.13 * | +8.94 ± 16.13 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s1500_dist0.5_OT|qat6 | -22.73 ± 14.42 | -201.47 ± 77.29 * | +8.69 ± 16.32 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s3000_dist0.5_OT|float | -19.09 ± 14.48 | -199.99 ± 79.99 * | +6.04 ± 18.20 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s3000_dist0.5_OT|qat8 | -24.14 ± 14.37 | -210.62 ± 79.79 * | +6.70 ± 18.93 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s3000_dist0.5_OT|qat6 | -30.36 ± 14.90 * | -205.42 ± 80.15 * | +6.69 ± 18.94 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s6000_dist0.5_OT|float | -14.45 ± 14.78 | -195.46 ± 74.41 * | -2.72 ± 23.79 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s6000_dist0.5_OT|qat8 | -18.97 ± 15.45 | -199.14 ± 73.09 * | -3.77 ± 26.72 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s6000_dist0.5_OT|qat6 | -19.53 ± 15.17 | -189.78 ± 71.10 * | -2.77 ± 26.19 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_next_s1500_dist0.5_flat_OT|qat8 | -7.24 ± 6.00 | -44.30 ± 16.41 * | -3.42 ± 1.89 |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees | -110.33 ± 33.06 * | -367.70 ± 242.72 | -129.28 ± 17.17 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees (flat |d0| weights) | -128.03 ± 29.19 * | -469.94 ± 262.35 | -214.82 ± 33.70 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s1500_dist0.5_OT|float | -90.76 ± 34.03 * | +84.33 ± 148.32 | -42.47 ± 8.44 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s1500_dist0.5_OT|qat8 | -91.86 ± 33.48 * | +85.86 ± 152.95 | -44.10 ± 8.53 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s1500_dist0.5_OT|qat6 | -87.06 ± 33.16 * | +83.06 ± 152.72 | -43.51 ± 8.52 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s3000_dist0.5_OT|float | -89.80 ± 34.92 * | +99.05 ± 160.11 | -43.91 ± 8.19 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s3000_dist0.5_OT|qat8 | -84.84 ± 33.76 * | +62.28 ± 168.67 | -48.60 ± 8.80 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s3000_dist0.5_OT|qat6 | -83.65 ± 34.18 * | +68.22 ± 167.70 | -47.52 ± 8.54 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s6000_dist0.5_OT|float | -115.13 ± 34.02 * | -154.75 ± 191.29 | -72.37 ± 11.17 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s6000_dist0.5_OT|qat8 | -117.79 ± 33.97 * | -188.55 ± 204.30 | -77.82 ± 12.49 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s6000_dist0.5_OT|qat6 | -113.53 ± 33.80 * | -195.05 ± 202.72 | -76.33 ± 12.21 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_next_s1500_dist0.5_flat_OT|qat8 | -42.20 ± 11.35 * | -12.66 ± 21.03 | -5.72 ± 1.17 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees | -197.63 ± 6.07 * | -279.30 ± 25.85 * | -85.28 ± 10.54 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees (flat |d0| weights) | -110.49 ± 5.25 * | -216.56 ± 26.19 * | -93.75 ± 10.85 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s1500_dist0.5_OT|float | -182.51 ± 6.16 * | -194.85 ± 24.28 * | -52.18 ± 8.71 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s1500_dist0.5_OT|qat8 | -183.56 ± 6.07 * | -197.51 ± 25.57 * | -53.11 ± 8.78 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s1500_dist0.5_OT|qat6 | -182.35 ± 6.25 * | -195.20 ± 24.71 * | -52.64 ± 8.71 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s3000_dist0.5_OT|float | -189.16 ± 6.25 * | -214.81 ± 24.61 * | -53.95 ± 8.78 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s3000_dist0.5_OT|qat8 | -192.75 ± 6.13 * | -221.31 ± 26.00 * | -56.40 ± 9.24 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s3000_dist0.5_OT|qat6 | -192.84 ± 6.18 * | -223.00 ± 26.46 * | -56.05 ± 9.15 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s6000_dist0.5_OT|float | -201.11 ± 6.58 * | -227.28 ± 29.05 * | -66.62 ± 9.44 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s6000_dist0.5_OT|qat8 | -205.10 ± 6.66 * | -237.01 ± 30.35 * | -69.12 ± 9.62 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s6000_dist0.5_OT|qat6 | -204.92 ± 6.53 * | -239.38 ± 30.35 * | -68.41 ± 9.73 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_next_s1500_dist0.5_flat_OT|qat8 | -30.51 ± 2.30 * | -26.91 ± 8.01 * | -7.94 ± 1.37 * |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | trees | -15.59 ± 9.20 | -91.44 ± 61.13 | -286.50 ± 37.13 * |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s1500_dist0.5_OT|float | -1.70 ± 1.24 | -1.68 ± 2.55 | -0.02 ± 0.04 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s1500_dist0.5_OT|qat8 | -1.51 ± 1.16 | -1.42 ± 2.34 | -0.02 ± 0.04 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s1500_dist0.5_OT|qat6 | -1.00 ± 0.84 | -0.52 ± 1.43 | -0.01 ± 0.03 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s3000_dist0.5_OT|float | -0.66 ± 0.55 | -0.81 ± 0.79 | -0.02 ± 0.02 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s3000_dist0.5_OT|qat8 | -0.56 ± 0.59 | -0.70 ± 0.83 | -0.02 ± 0.02 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s3000_dist0.5_OT|qat6 | -0.53 ± 0.57 | -0.93 ± 0.80 | -0.01 ± 0.02 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s6000_dist0.5_OT|float | -0.64 ± 1.16 | +0.18 ± 1.70 | -0.01 ± 0.04 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s6000_dist0.5_OT|qat8 | -0.59 ± 1.22 | +0.23 ± 1.89 | -0.02 ± 0.04 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s6000_dist0.5_OT|qat6 | -0.66 ± 1.38 | +0.20 ± 2.22 | -0.02 ± 0.05 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_next_s1500_dist0.5_flat_OT|qat8 | +0.77 ± 0.70 | -1.92 ± 0.82 * | -0.04 ± 0.09 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | trees | -37.64 ± 43.01 | -66.90 ± 233.01 | -374.99 ± 140.96 * |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s1500_dist0.5_OT|float | +0.03 ± 1.32 | -1.07 ± 1.12 | -0.01 ± 0.10 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s1500_dist0.5_OT|qat8 | +0.02 ± 1.22 | -0.88 ± 1.05 | -0.04 ± 0.08 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s1500_dist0.5_OT|qat6 | -0.38 ± 0.83 | -0.22 ± 0.63 | -0.08 ± 0.06 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s3000_dist0.5_OT|float | +0.09 ± 0.63 | +0.49 ± 0.78 | -0.09 ± 0.04 * |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s3000_dist0.5_OT|qat8 | +0.16 ± 0.65 | +0.61 ± 0.83 | -0.08 ± 0.04 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s3000_dist0.5_OT|qat6 | +0.19 ± 0.62 | +0.46 ± 0.72 | -0.02 ± 0.07 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s6000_dist0.5_OT|float | -0.45 ± 1.70 | +0.36 ± 1.31 | -0.23 ± 0.11 * |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s6000_dist0.5_OT|qat8 | -0.51 ± 1.92 | +0.52 ± 1.50 | -0.26 ± 0.13 * |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s6000_dist0.5_OT|qat6 | -0.56 ± 1.97 | -0.01 ± 1.64 | -0.23 ± 0.11 * |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_next_s1500_dist0.5_flat_OT|qat8 | +0.31 ± 0.96 | -0.32 ± 0.86 | +0.30 ± 0.30 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | trees | +9.39 ± 46.94 | -257.75 ± 396.81 | -608.22 ± 164.21 * |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s1500_dist0.5_OT|float | -1.54 ± 1.98 | -1.66 ± 2.16 | -0.19 ± 0.11 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s1500_dist0.5_OT|qat8 | -1.52 ± 1.90 | -1.35 ± 2.06 | -0.15 ± 0.09 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s1500_dist0.5_OT|qat6 | -0.98 ± 1.26 | -0.30 ± 1.39 | -0.03 ± 0.06 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s3000_dist0.5_OT|float | +0.20 ± 1.16 | -0.15 ± 1.02 | +0.01 ± 0.08 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s3000_dist0.5_OT|qat8 | +0.14 ± 1.20 | -0.06 ± 1.05 | -0.00 ± 0.08 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s3000_dist0.5_OT|qat6 | -0.17 ± 1.05 | -0.20 ± 0.98 | -0.08 ± 0.05 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s6000_dist0.5_OT|float | -1.22 ± 2.39 | +0.91 ± 2.04 | +0.08 ± 0.15 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s6000_dist0.5_OT|qat8 | -0.72 ± 2.71 | +0.98 ± 2.29 | +0.09 ± 0.17 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s6000_dist0.5_OT|qat6 | -1.13 ± 2.89 | +0.78 ± 2.61 | +0.05 ± 0.16 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_next_s1500_dist0.5_flat_OT|qat8 | -0.89 ± 0.83 | -2.71 ± 1.57 | -0.44 ± 0.26 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | trees | -23.58 ± 10.06 * | -92.86 ± 60.45 | -334.66 ± 35.41 * |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s1500_dist0.5_OT|float | -0.31 ± 1.26 | -1.55 ± 2.57 | -0.05 ± 0.04 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s1500_dist0.5_OT|qat8 | -0.46 ± 1.18 | -1.09 ± 2.37 | -0.04 ± 0.04 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s1500_dist0.5_OT|qat6 | -0.02 ± 0.88 | -0.09 ± 1.41 | -0.01 ± 0.03 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s3000_dist0.5_OT|float | -0.12 ± 0.74 | -0.01 ± 1.11 | -0.01 ± 0.02 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s3000_dist0.5_OT|qat8 | +0.04 ± 0.77 | -0.02 ± 1.19 | -0.01 ± 0.02 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s3000_dist0.5_OT|qat6 | -0.20 ± 0.75 | +0.46 ± 1.01 | -0.02 ± 0.02 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s6000_dist0.5_OT|float | -0.09 ± 1.23 | +0.33 ± 1.89 | +0.00 ± 0.04 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s6000_dist0.5_OT|qat8 | -0.21 ± 1.29 | +0.57 ± 2.17 | +0.00 ± 0.04 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s6000_dist0.5_OT|qat6 | -0.15 ± 1.32 | +1.46 ± 2.38 | -0.01 ± 0.04 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_next_s1500_dist0.5_flat_OT|qat8 | -0.09 ± 0.68 | +0.65 ± 1.02 | -0.11 ± 0.08 |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 825.0 / 3700.0 / 2672.3 | trees | -10.52 ± 3.91 * | -72.14 ± 31.90 * | -55.00 ± 6.95 * |
| b/c daughters (704) | 467.9 / 1503.2 / 1076.6 | trees | -8.71 ± 11.05 | +30.35 ± 55.56 | -86.87 ± 34.64 * |
| displaced (2,009) | 832.5 / 4237.1 / 2739.5 | trees | -6.50 ± 11.62 | +56.25 ± 138.06 | -116.55 ± 38.45 * |
| all matched (18,525) | 820.9 / 3751.3 / 2679.7 | trees | -7.38 ± 3.61 * | -41.39 ± 24.24 | -61.76 ± 7.26 * |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 81.7 / 245.0 / 146.6 | trees | -28.31 ± 0.74 * | -60.57 ± 3.26 * | -20.35 ± 1.09 * |
| b/c daughters (704) | 31.8 / 147.2 / 149.0 | trees | -7.82 ± 1.72 * | -24.60 ± 15.52 | +0.53 ± 4.57 |
| displaced (2,009) | 126.5 / 1215.6 / 648.5 | trees | -32.20 ± 4.49 * | -31.36 ± 30.37 | -16.91 ± 2.42 * |
| all matched (18,525) | 83.9 / 301.4 / 254.5 | trees | -28.34 ± 0.76 * | -60.84 ± 3.75 * | -14.77 ± 0.99 * |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 3792.6 / 10453.6 / 5952.2 | trees | -1110.74 ± 36.56 * | -1881.65 ± 107.67 * | -684.29 ± 25.00 * |
| b/c daughters (704) | 1666.1 / 6629.9 / 4640.9 | trees | -264.22 ± 83.92 * | -974.76 ± 697.45 | -67.97 ± 178.98 |
| displaced (2,009) | 5513.2 / 42022.7 / 25066.0 | trees | -641.77 ± 217.78 * | -1119.98 ± 1037.98 | -623.77 ± 75.82 * |
| all matched (18,525) | 3880.3 / 12434.4 / 9986.3 | trees | -1060.77 ± 37.79 * | -1575.06 ± 158.94 * | -524.17 ± 38.86 * |
