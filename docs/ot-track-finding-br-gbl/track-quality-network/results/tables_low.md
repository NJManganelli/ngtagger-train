# Tables: low (tracks_OT; test = TTbar 9, 10; second test = H→ττ 1-5; validation = TTbar 8)

Network trials (validation objective per seed; failed = non-finite; outlying = above the median by more than 2 % of the median trial's gain over the constant prediction):

| network | stage | chosen | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_low_s1500_dist0.5_OT | float | 1 | 5 | 0 | 0 | 1,352 (980) |
| net_low_s1500_dist0.5_OT | qat8 | 1 | 5 | 0 | 0 | 1,352 (980) |
| net_low_s1500_dist0.5_OT | qat6 | 1 | 5 | 0 | 0 | 1,352 (980) |
| net_low_s3000_dist0.5_OT | float | 3 | 5 | 0 | 0 | 2,944 (2,138) |
| net_low_s3000_dist0.5_OT | qat8 | 3 | 5 | 0 | 0 | 2,944 (2,138) |
| net_low_s3000_dist0.5_OT | qat6 | 3 | 5 | 0 | 0 | 2,944 (2,138) |
| net_low_s6000_dist0.5_OT | float | 5 | 5 | 0 | 0 | 5,776 (4,288) |
| net_low_s6000_dist0.5_OT | qat8 | 5 | 5 | 0 | 0 | 5,776 (4,288) |
| net_low_s6000_dist0.5_OT | qat6 | 5 | 5 | 0 | 0 | 5,776 (4,288) |
| net_low_s1500_dist0_OT | float | 3 | 5 | 0 | 0 | 1,352 (980) |
| net_low_s1500_dist0_OT | qat8 | 3 | 5 | 0 | 0 | 1,352 (980) |
| net_low_s1500_dist0_OT | qat6 | 3 | 5 | 0 | 0 | 1,352 (980) |
| net_low_s1500_dist0.5_flat_OT | float | 3 | 5 | 0 | 2 | 1,352 (980) |
| net_low_s1500_dist0.5_flat_OT | qat8 | 3 | 5 | 0 | 2 | 1,352 (980) |
| net_low_s1500_dist0.5_flat_OT | qat6 | 3 | 5 | 0 | 2 | 1,352 (980) |

## test: 200 events, 38,177 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_low_s1500_dist0.5_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_OT | qat6 | start radius | d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_OT | float | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s3000_dist0.5_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s3000_dist0.5_OT | qat6 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s6000_dist0.5_OT | float | none | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters |
| net_low_s6000_dist0.5_OT | qat8 | none | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters |
| net_low_s6000_dist0.5_OT | qat6 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0_OT | float | start radius | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0_OT | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0_OT | qat6 | start radius | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | float | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | qat6 | start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7206 ± 0.0155 | +0.7738 ± 0.0145 | +0.6831 ± 0.0201 | +0.7080 ± 0.0180 | +0.5887 ± 0.0130 |
| net_low_s1500_dist0.5_OT|float − trees | +0.0233 ± 0.0020 * | - | - | - | - |
| net_low_s1500_dist0.5_OT|qat8 − trees | +0.0224 ± 0.0019 * | - | - | - | - |
| net_low_s1500_dist0.5_OT|qat6 − trees | +0.0026 ± 0.0032 | - | - | - | - |
| net_low_s3000_dist0.5_OT|float − trees | +0.0377 ± 0.0015 * | - | - | - | - |
| net_low_s3000_dist0.5_OT|qat8 − trees | +0.0355 ± 0.0014 * | - | - | - | - |
| net_low_s3000_dist0.5_OT|qat6 − trees | +0.0169 ± 0.0027 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|float − trees | +0.0480 ± 0.0018 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|qat8 − trees | +0.0458 ± 0.0019 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|qat6 − trees | +0.0297 ± 0.0021 * | - | - | - | - |
| net_low_s1500_dist0_OT|float − trees | +0.0454 ± 0.0029 * | - | - | - | - |
| net_low_s1500_dist0_OT|qat8 − trees | +0.0440 ± 0.0030 * | - | - | - | - |
| net_low_s1500_dist0_OT|qat6 − trees | +0.0277 ± 0.0035 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|float − trees | +0.0235 ± 0.0014 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|qat8 − trees | +0.0204 ± 0.0016 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|qat6 − trees | +0.0020 ± 0.0025 | - | - | - | - |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18590 ± 0.00258 | - |
| net_low_s1500_dist0.5_OT|float | 0.18637 ± 0.00258 | -0.0005 ± 0.0004 |
| net_low_s1500_dist0.5_OT|qat8 | 0.18652 ± 0.00258 | -0.0006 ± 0.0004 |
| net_low_s1500_dist0.5_OT|qat6 | 0.18788 ± 0.00276 | -0.0020 ± 0.0005 * |
| net_low_s3000_dist0.5_OT|float | 0.18550 ± 0.00257 | +0.0004 ± 0.0004 |
| net_low_s3000_dist0.5_OT|qat8 | 0.18561 ± 0.00256 | +0.0003 ± 0.0004 |
| net_low_s3000_dist0.5_OT|qat6 | 0.18681 ± 0.00266 | -0.0009 ± 0.0005 |
| net_low_s6000_dist0.5_OT|float | 0.18404 ± 0.00261 | +0.0019 ± 0.0004 * |
| net_low_s6000_dist0.5_OT|qat8 | 0.18443 ± 0.00260 | +0.0015 ± 0.0004 * |
| net_low_s6000_dist0.5_OT|qat6 | 0.18507 ± 0.00267 | +0.0008 ± 0.0004 |
| net_low_s1500_dist0_OT|float | 0.18795 ± 0.00263 | -0.0020 ± 0.0005 * |
| net_low_s1500_dist0_OT|qat8 | 0.18814 ± 0.00267 | -0.0022 ± 0.0005 * |
| net_low_s1500_dist0_OT|qat6 | 0.18902 ± 0.00269 | -0.0031 ± 0.0006 * |
| net_low_s1500_dist0.5_flat_OT|float | 0.18622 ± 0.00257 | -0.0003 ± 0.0004 |
| net_low_s1500_dist0.5_flat_OT|qat8 | 0.18648 ± 0.00258 | -0.0006 ± 0.0004 |
| net_low_s1500_dist0.5_flat_OT|qat6 | 0.18769 ± 0.00263 | -0.0018 ± 0.0004 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees | -198.20 ± 3.88 * | -316.42 ± 11.72 * | -136.20 ± 4.04 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees (flat |d0| weights) | -113.56 ± 3.06 * | -196.83 ± 11.19 * | -83.73 ± 5.81 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0.5_OT|float | -194.32 ± 4.03 * | -280.85 ± 12.89 * | -123.49 ± 2.84 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0.5_OT|qat8 | -198.17 ± 3.93 * | -286.33 ± 13.32 * | -126.22 ± 2.99 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0.5_OT|qat6 | -196.60 ± 4.00 * | -287.15 ± 13.03 * | -125.60 ± 2.99 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s3000_dist0.5_OT|float | -212.30 ± 4.07 * | -325.21 ± 13.06 * | -141.45 ± 3.62 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s3000_dist0.5_OT|qat8 | -216.01 ± 4.02 * | -332.89 ± 13.22 * | -142.94 ± 3.73 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s3000_dist0.5_OT|qat6 | -212.94 ± 4.04 * | -333.93 ± 13.61 * | -142.26 ± 3.68 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s6000_dist0.5_OT|float | -232.11 ± 4.03 * | -359.52 ± 13.64 * | -154.20 ± 4.29 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s6000_dist0.5_OT|qat8 | -238.98 ± 4.19 * | -376.04 ± 14.10 * | -159.71 ± 4.64 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s6000_dist0.5_OT|qat6 | -234.74 ± 4.03 * | -374.85 ± 14.87 * | -159.18 ± 4.57 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0_OT|float | -193.27 ± 4.04 * | -269.45 ± 12.62 * | -121.07 ± 2.72 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0_OT|qat8 | -195.33 ± 4.04 * | -273.50 ± 13.19 * | -122.41 ± 2.76 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0_OT|qat6 | -195.04 ± 3.94 * | -273.89 ± 13.04 * | -122.73 ± 2.80 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0.5_flat_OT|float | -102.23 ± 2.90 * | -168.86 ± 9.86 * | -65.55 ± 1.64 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0.5_flat_OT|qat8 | -110.31 ± 3.12 * | -182.57 ± 9.65 * | -70.83 ± 1.76 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_low_s1500_dist0.5_flat_OT|qat6 | -110.08 ± 3.08 * | -185.06 ± 9.82 * | -70.60 ± 1.76 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees | -43.01 ± 9.75 * | -75.32 ± 59.67 | -58.81 ± 12.86 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees (flat |d0| weights) | -24.99 ± 9.57 * | -71.91 ± 59.38 | -70.05 ± 20.76 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0.5_OT|float | -23.83 ± 12.52 | -47.91 ± 64.44 | -33.42 ± 8.96 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0.5_OT|qat8 | -23.81 ± 12.26 | -55.38 ± 63.71 | -36.58 ± 9.62 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0.5_OT|qat6 | -20.61 ± 12.33 | -59.08 ± 64.15 | -35.86 ± 9.27 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s3000_dist0.5_OT|float | -27.33 ± 12.05 * | -56.77 ± 78.33 | -46.83 ± 12.27 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s3000_dist0.5_OT|qat8 | -27.16 ± 11.64 * | -60.27 ± 78.70 | -47.88 ± 12.21 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s3000_dist0.5_OT|qat6 | -24.96 ± 11.36 * | -81.24 ± 76.39 | -47.65 ± 11.82 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s6000_dist0.5_OT|float | -31.60 ± 12.30 * | -88.89 ± 79.96 | -57.50 ± 13.54 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s6000_dist0.5_OT|qat8 | -28.02 ± 13.56 * | -100.96 ± 83.65 | -60.85 ± 15.07 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s6000_dist0.5_OT|qat6 | -30.04 ± 14.06 * | -98.75 ± 81.67 | -61.06 ± 14.92 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0_OT|float | -28.65 ± 12.88 * | -53.37 ± 62.94 | -32.01 ± 9.09 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0_OT|qat8 | -28.39 ± 12.87 * | -57.98 ± 64.71 | -32.01 ± 9.13 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0_OT|qat6 | -29.46 ± 12.02 * | -48.40 ± 65.83 | -32.12 ± 9.11 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0.5_flat_OT|float | -24.01 ± 8.81 * | -66.77 ± 34.84 | -23.39 ± 4.22 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0.5_flat_OT|qat8 | -26.31 ± 8.57 * | -74.35 ± 37.86 | -24.49 ± 4.36 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_low_s1500_dist0.5_flat_OT|qat6 | -25.17 ± 8.61 * | -76.94 ± 37.99 * | -24.66 ± 4.30 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees | -85.58 ± 20.99 * | -445.46 ± 151.37 * | -142.99 ± 11.39 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees (flat |d0| weights) | -82.50 ± 18.73 * | -617.54 ± 182.47 * | -259.83 ± 24.27 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0.5_OT|float | -74.40 ± 20.98 * | -223.21 ± 122.90 | -66.53 ± 5.94 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0.5_OT|qat8 | -73.83 ± 21.56 * | -233.86 ± 123.10 | -71.63 ± 6.46 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0.5_OT|qat6 | -76.71 ± 21.27 * | -239.38 ± 123.20 | -72.18 ± 6.46 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s3000_dist0.5_OT|float | -64.64 ± 22.04 * | -291.81 ± 107.60 * | -108.22 ± 9.91 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s3000_dist0.5_OT|qat8 | -54.04 ± 22.75 * | -318.96 ± 111.42 * | -114.43 ± 10.68 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s3000_dist0.5_OT|qat6 | -62.64 ± 23.44 * | -339.03 ± 110.23 * | -114.79 ± 10.76 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s6000_dist0.5_OT|float | -44.02 ± 25.67 | -338.18 ± 121.41 * | -136.33 ± 11.92 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s6000_dist0.5_OT|qat8 | -46.88 ± 25.16 | -377.77 ± 131.60 * | -154.68 ± 13.71 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s6000_dist0.5_OT|qat6 | -51.86 ± 25.71 * | -381.89 ± 130.66 * | -152.14 ± 13.76 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0_OT|float | -84.32 ± 22.11 * | -199.07 ± 121.35 | -60.06 ± 5.63 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0_OT|qat8 | -82.05 ± 21.84 * | -199.76 ± 122.66 | -63.23 ± 5.80 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0_OT|qat6 | -82.73 ± 22.47 * | -197.30 ± 124.51 | -64.27 ± 5.95 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0.5_flat_OT|float | -88.89 ± 15.24 * | -152.63 ± 61.67 * | -32.47 ± 3.37 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0.5_flat_OT|qat8 | -89.65 ± 16.46 * | -175.10 ± 66.86 * | -36.16 ± 3.49 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_low_s1500_dist0.5_flat_OT|qat6 | -89.23 ± 16.20 * | -180.66 ± 66.61 * | -36.31 ± 3.48 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees | -187.96 ± 3.96 * | -320.72 ± 15.62 * | -100.59 ± 5.29 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees (flat |d0| weights) | -111.45 ± 2.89 * | -225.41 ± 16.39 * | -112.67 ± 7.58 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0.5_OT|float | -184.28 ± 3.98 * | -268.81 ± 16.50 * | -72.74 ± 3.92 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0.5_OT|qat8 | -187.67 ± 3.99 * | -270.86 ± 17.14 * | -75.37 ± 4.19 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0.5_OT|qat6 | -186.71 ± 4.04 * | -276.73 ± 16.71 * | -75.28 ± 4.16 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s3000_dist0.5_OT|float | -199.27 ± 4.22 * | -304.56 ± 20.57 * | -92.40 ± 5.25 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s3000_dist0.5_OT|qat8 | -202.93 ± 4.15 * | -306.14 ± 20.80 * | -94.85 ± 5.49 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s3000_dist0.5_OT|qat6 | -201.22 ± 4.13 * | -310.08 ± 20.71 * | -94.68 ± 5.45 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s6000_dist0.5_OT|float | -218.70 ± 4.29 * | -331.16 ± 20.98 * | -105.89 ± 5.96 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s6000_dist0.5_OT|qat8 | -224.46 ± 4.37 * | -344.82 ± 22.33 * | -113.56 ± 6.43 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s6000_dist0.5_OT|qat6 | -222.19 ± 4.29 * | -342.47 ± 22.01 * | -112.59 ± 6.41 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0_OT|float | -182.85 ± 3.98 * | -269.41 ± 16.33 * | -69.83 ± 3.71 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0_OT|qat8 | -183.94 ± 4.05 * | -271.09 ± 16.32 * | -71.32 ± 3.79 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0_OT|qat6 | -182.69 ± 3.96 * | -269.55 ± 16.17 * | -71.76 ± 3.86 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0.5_flat_OT|float | -99.66 ± 2.88 * | -149.61 ± 12.96 * | -38.41 ± 2.38 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0.5_flat_OT|qat8 | -106.13 ± 2.98 * | -159.53 ± 13.29 * | -41.76 ± 2.56 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_low_s1500_dist0.5_flat_OT|qat6 | -105.46 ± 3.02 * | -160.60 ± 13.14 * | -41.71 ± 2.54 * |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | trees | -10.90 ± 6.72 | -67.85 ± 39.31 | -209.57 ± 21.13 * |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | trees | -3.25 ± 40.99 | -118.63 ± 170.02 | -441.87 ± 160.71 * |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | trees | -19.43 ± 29.94 | -807.97 ± 249.45 * | -539.64 ± 95.15 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | trees | -7.30 ± 6.81 | -66.36 ± 38.60 | -260.23 ± 24.44 * |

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

**Clean output** (clean fraction 0.963): AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean tracks kept; information (trkMVA1 after an isotonic map fitted on training tracks).

| model | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | 0.9698 | 0.5295 | 0.9228 | 0.9871 | 0.0952 |
| clean_d4_n100_OT | 0.9706 | 0.5561 | 0.9239 | 0.9888 | 0.0968 |
| clean_d3_n100_hw7_OT | 0.9673 | 0.5198 | 0.9147 | 0.9849 | 0.0935 |
| hybrid_trkMVA1 | 0.9309 | 0.1147 | 0.8316 | 0.9642 | 0.0774 |
| hybrid_hwMVAQuality | 0.7539 | 0.0000 | 0.0000 | 0.0000 | - |

| model minus trkMVA1 | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | +0.0389 ± 0.0033 * | +0.4148 ± 0.0648 * | +0.0912 ± 0.0230 * | +0.0229 ± 0.0022 * | +0.0178 ± 0.0011 * |
| clean_d4_n100_OT | +0.0397 ± 0.0034 * | +0.4415 ± 0.0814 * | +0.0923 ± 0.0229 * | +0.0246 ± 0.0021 * | +0.0194 ± 0.0011 * |
| clean_d3_n100_hw7_OT | +0.0364 ± 0.0032 * | +0.4051 ± 0.0662 * | +0.0831 ± 0.0225 * | +0.0207 ± 0.0020 * | +0.0161 ± 0.0011 * |
| hybrid_hwMVAQuality | -0.1769 ± 0.0065 * | -0.1147 ± 0.0324 * | -0.8316 ± 0.0261 * | -0.9642 ± 0.0028 * | - |

## test_htt: 250 events, 43,363 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_low_s1500_dist0.5_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_OT | qat6 | none | d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_OT | float | none | d0 width, start radius, d0 corr. prompt |
| net_low_s3000_dist0.5_OT | qat8 | none | d0 width, start radius, d0 corr. prompt |
| net_low_s3000_dist0.5_OT | qat6 | none | d0 width, d0 corr. prompt |
| net_low_s6000_dist0.5_OT | float | none | d0 width, start radius, d0 corr. prompt |
| net_low_s6000_dist0.5_OT | qat8 | none | d0 width, start radius, d0 corr. prompt |
| net_low_s6000_dist0.5_OT | qat6 | none | d0 width, start radius, d0 corr. prompt |
| net_low_s1500_dist0_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0_OT | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0_OT | qat6 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | qat6 | none | d0 corr. prompt, d0 corr. displaced |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7248 ± 0.0131 | +0.7521 ± 0.0136 | +0.6630 ± 0.0152 | +0.7484 ± 0.0151 | +0.5527 ± 0.0152 |
| net_low_s1500_dist0.5_OT|float − trees | +0.0219 ± 0.0016 * | - | - | - | - |
| net_low_s1500_dist0.5_OT|qat8 − trees | +0.0209 ± 0.0017 * | - | - | - | - |
| net_low_s1500_dist0.5_OT|qat6 − trees | +0.0015 ± 0.0023 | - | - | - | - |
| net_low_s3000_dist0.5_OT|float − trees | +0.0353 ± 0.0012 * | - | - | - | - |
| net_low_s3000_dist0.5_OT|qat8 − trees | +0.0341 ± 0.0013 * | - | - | - | - |
| net_low_s3000_dist0.5_OT|qat6 − trees | +0.0179 ± 0.0015 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|float − trees | +0.0464 ± 0.0014 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|qat8 − trees | +0.0451 ± 0.0015 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|qat6 − trees | +0.0291 ± 0.0015 * | - | - | - | - |
| net_low_s1500_dist0_OT|float − trees | +0.0430 ± 0.0025 * | - | - | - | - |
| net_low_s1500_dist0_OT|qat8 − trees | +0.0410 ± 0.0026 * | - | - | - | - |
| net_low_s1500_dist0_OT|qat6 − trees | +0.0249 ± 0.0020 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|float − trees | +0.0218 ± 0.0015 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|qat8 − trees | +0.0202 ± 0.0014 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|qat6 − trees | +0.0014 ± 0.0018 | - | - | - | - |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.16442 ± 0.00230 | - |
| net_low_s1500_dist0.5_OT|float | 0.16397 ± 0.00236 | +0.0004 ± 0.0004 |
| net_low_s1500_dist0.5_OT|qat8 | 0.16406 ± 0.00236 | +0.0004 ± 0.0004 |
| net_low_s1500_dist0.5_OT|qat6 | 0.16462 ± 0.00247 | -0.0002 ± 0.0005 |
| net_low_s3000_dist0.5_OT|float | 0.16327 ± 0.00233 | +0.0011 ± 0.0004 * |
| net_low_s3000_dist0.5_OT|qat8 | 0.16354 ± 0.00232 | +0.0009 ± 0.0004 * |
| net_low_s3000_dist0.5_OT|qat6 | 0.16500 ± 0.00238 | -0.0006 ± 0.0004 |
| net_low_s6000_dist0.5_OT|float | 0.16188 ± 0.00236 | +0.0025 ± 0.0004 * |
| net_low_s6000_dist0.5_OT|qat8 | 0.16210 ± 0.00234 | +0.0023 ± 0.0004 * |
| net_low_s6000_dist0.5_OT|qat6 | 0.16242 ± 0.00237 | +0.0020 ± 0.0004 * |
| net_low_s1500_dist0_OT|float | 0.16532 ± 0.00246 | -0.0009 ± 0.0005 |
| net_low_s1500_dist0_OT|qat8 | 0.16562 ± 0.00250 | -0.0012 ± 0.0005 * |
| net_low_s1500_dist0_OT|qat6 | 0.16667 ± 0.00252 | -0.0022 ± 0.0006 * |
| net_low_s1500_dist0.5_flat_OT|float | 0.16375 ± 0.00235 | +0.0007 ± 0.0004 |
| net_low_s1500_dist0.5_flat_OT|qat8 | 0.16396 ± 0.00235 | +0.0005 ± 0.0004 |
| net_low_s1500_dist0.5_flat_OT|qat6 | 0.16475 ± 0.00230 | -0.0003 ± 0.0004 |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees | -204.55 ± 3.30 * | -339.55 ± 9.12 * | -132.35 ± 3.56 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees (flat |d0| weights) | -114.24 ± 3.05 * | -216.87 ± 9.81 * | -83.09 ± 4.03 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0.5_OT|float | -201.29 ± 3.53 * | -316.60 ± 9.72 * | -122.10 ± 2.91 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0.5_OT|qat8 | -205.13 ± 3.54 * | -324.46 ± 9.87 * | -124.19 ± 3.02 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0.5_OT|qat6 | -204.56 ± 3.50 * | -326.10 ± 9.57 * | -123.56 ± 3.00 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s3000_dist0.5_OT|float | -221.56 ± 3.61 * | -359.08 ± 10.56 * | -137.06 ± 3.47 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s3000_dist0.5_OT|qat8 | -224.71 ± 3.60 * | -369.35 ± 10.54 * | -137.84 ± 3.50 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s3000_dist0.5_OT|qat6 | -223.53 ± 3.64 * | -365.87 ± 11.32 * | -137.17 ± 3.48 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s6000_dist0.5_OT|float | -241.07 ± 3.36 * | -392.13 ± 12.02 * | -147.26 ± 4.15 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s6000_dist0.5_OT|qat8 | -248.08 ± 3.56 * | -409.53 ± 10.93 * | -151.68 ± 4.34 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s6000_dist0.5_OT|qat6 | -245.93 ± 3.67 * | -400.07 ± 10.58 * | -151.00 ± 4.30 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0_OT|float | -200.67 ± 3.45 * | -304.94 ± 9.23 * | -120.08 ± 2.82 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0_OT|qat8 | -203.08 ± 3.41 * | -306.58 ± 8.59 * | -121.03 ± 2.81 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0_OT|qat6 | -202.67 ± 3.34 * | -306.85 ± 9.28 * | -121.31 ± 2.84 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0.5_flat_OT|float | -104.30 ± 2.45 * | -181.11 ± 7.58 * | -66.53 ± 1.54 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0.5_flat_OT|qat8 | -112.38 ± 2.87 * | -195.80 ± 8.82 * | -71.62 ± 1.64 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_low_s1500_dist0.5_flat_OT|qat6 | -111.28 ± 2.76 * | -196.29 ± 8.93 * | -71.39 ± 1.64 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees | -45.54 ± 40.92 | -279.60 ± 71.02 * | -64.94 ± 18.84 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees (flat |d0| weights) | -30.81 ± 37.01 | -206.66 ± 84.86 * | -147.59 ± 65.46 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0.5_OT|float | -17.43 ± 45.74 | -316.48 ± 90.45 * | -59.30 ± 22.21 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0.5_OT|qat8 | -18.47 ± 46.36 | -303.05 ± 91.25 * | -63.07 ± 22.42 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0.5_OT|qat6 | -25.82 ± 47.31 | -306.05 ± 91.15 * | -64.17 ± 21.66 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s3000_dist0.5_OT|float | -41.44 ± 46.64 | -313.75 ± 101.92 * | -97.33 ± 34.18 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s3000_dist0.5_OT|qat8 | -44.20 ± 48.10 | -313.12 ± 106.79 * | -98.80 ± 36.03 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s3000_dist0.5_OT|qat6 | -42.78 ± 46.92 | -300.08 ± 104.83 * | -101.78 ± 38.60 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s6000_dist0.5_OT|float | -9.45 ± 44.77 | -365.54 ± 109.20 * | -111.20 ± 38.08 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s6000_dist0.5_OT|qat8 | -6.71 ± 45.92 | -350.25 ± 109.85 * | -128.72 ± 49.57 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s6000_dist0.5_OT|qat6 | -17.02 ± 43.38 | -349.29 ± 108.46 * | -129.67 ± 50.75 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0_OT|float | -17.98 ± 43.92 | -315.04 ± 84.93 * | -52.72 ± 26.02 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0_OT|qat8 | -23.47 ± 44.09 | -313.75 ± 86.59 * | -57.84 ± 24.43 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0_OT|qat6 | -23.51 ± 43.19 | -323.50 ± 86.24 * | -56.70 ± 24.58 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0.5_flat_OT|float | -38.94 ± 38.31 | -155.22 ± 46.97 * | -33.38 ± 17.07 |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0.5_flat_OT|qat8 | -35.05 ± 39.11 | -178.06 ± 52.25 * | -35.87 ± 17.71 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_low_s1500_dist0.5_flat_OT|qat6 | -35.26 ± 38.85 | -177.53 ± 51.19 * | -36.05 ± 17.41 * |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees | -86.24 ± 29.16 * | -665.10 ± 184.01 * | +14.92 ± 92.66 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees (flat |d0| weights) | -135.36 ± 23.74 * | -1019.09 ± 216.86 * | -8.77 ± 167.05 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0.5_OT|float | -65.35 ± 26.88 * | -248.87 ± 149.05 | +3.92 ± 34.19 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0.5_OT|qat8 | -67.85 ± 27.39 * | -276.14 ± 152.35 | +4.26 ± 37.91 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0.5_OT|qat6 | -64.03 ± 28.56 * | -279.42 ± 153.38 | +4.42 ± 38.13 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s3000_dist0.5_OT|float | -55.58 ± 32.43 | -434.61 ± 143.13 * | +13.72 ± 64.67 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s3000_dist0.5_OT|qat8 | -56.10 ± 33.15 | -449.81 ± 149.88 * | +13.76 ± 68.27 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s3000_dist0.5_OT|qat6 | -58.57 ± 32.12 | -456.88 ± 148.36 * | +13.70 ± 68.44 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s6000_dist0.5_OT|float | -36.31 ± 31.76 | -598.99 ± 164.52 * | +15.04 ± 81.41 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s6000_dist0.5_OT|qat8 | -21.32 ± 32.33 | -604.77 ± 163.67 * | +17.42 ± 93.89 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s6000_dist0.5_OT|qat6 | -15.30 ± 31.84 | -603.13 ± 164.81 * | +15.96 ± 92.18 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0_OT|float | -64.30 ± 26.74 * | -204.84 ± 149.67 | +2.33 ± 28.46 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0_OT|qat8 | -65.95 ± 26.51 * | -213.01 ± 150.37 | +2.72 ± 30.42 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0_OT|qat6 | -65.59 ± 26.50 * | -213.06 ± 150.56 | +3.22 ± 31.43 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0.5_flat_OT|float | -90.66 ± 21.04 * | -134.13 ± 74.84 | -2.02 ± 17.94 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0.5_flat_OT|qat8 | -100.54 ± 22.24 * | -149.11 ± 80.48 | -1.90 ± 19.65 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_low_s1500_dist0.5_flat_OT|qat6 | -99.72 ± 22.34 * | -155.12 ± 80.62 | -2.03 ± 19.70 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees | -197.77 ± 3.38 * | -293.20 ± 18.20 * | +2.28 ± 51.79 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees (flat |d0| weights) | -116.35 ± 2.82 * | -197.22 ± 14.90 * | -3.89 ± 60.02 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0.5_OT|float | -194.30 ± 3.43 * | -271.64 ± 17.02 * | -0.78 ± 34.48 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0.5_OT|qat8 | -196.59 ± 3.37 * | -276.99 ± 17.30 * | -0.71 ± 35.87 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0.5_OT|qat6 | -195.59 ± 3.42 * | -278.63 ± 16.93 * | -0.65 ± 35.80 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s3000_dist0.5_OT|float | -213.57 ± 3.51 * | -306.41 ± 18.20 * | +1.86 ± 45.50 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s3000_dist0.5_OT|qat8 | -217.01 ± 3.52 * | -312.11 ± 18.57 * | +1.86 ± 46.59 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s3000_dist0.5_OT|qat6 | -216.44 ± 3.57 * | -307.10 ± 17.61 * | +1.85 ± 46.49 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s6000_dist0.5_OT|float | -231.16 ± 3.63 * | -330.30 ± 17.99 * | +2.10 ± 51.88 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s6000_dist0.5_OT|qat8 | -238.93 ± 3.57 * | -342.54 ± 18.88 * | +2.73 ± 56.02 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s6000_dist0.5_OT|qat6 | -236.58 ± 3.84 * | -345.77 ± 18.53 * | +2.32 ± 55.41 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0_OT|float | -194.21 ± 3.39 * | -258.34 ± 17.42 * | -1.21 ± 32.58 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0_OT|qat8 | -196.34 ± 3.42 * | -262.33 ± 17.40 * | -1.11 ± 33.28 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0_OT|qat6 | -195.05 ± 3.36 * | -265.62 ± 16.84 * | -0.97 ± 33.60 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0.5_flat_OT|float | -105.27 ± 2.42 * | -151.88 ± 10.69 * | -1.67 ± 18.86 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0.5_flat_OT|qat8 | -111.52 ± 2.50 * | -161.98 ± 11.84 * | -1.71 ± 20.36 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_low_s1500_dist0.5_flat_OT|qat6 | -110.24 ± 2.46 * | -159.99 ± 11.93 * | -1.75 ± 20.32 |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | trees | -23.52 ± 7.97 * | -126.89 ± 37.85 * | -268.75 ± 29.15 * |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | trees | -29.10 ± 70.87 | +83.10 ± 2215.48 | -870.26 ± 682.10 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | trees | +42.96 ± 43.32 | -422.94 ± 328.40 | -6.84 ± 300.25 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | trees | -25.65 ± 7.75 * | -129.56 ± 34.41 * | -39.45 ± 134.58 |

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

**Clean output** (clean fraction 0.966): AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean tracks kept; information (trkMVA1 after an isotonic map fitted on training tracks).

| model | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | 0.9695 | 0.4922 | 0.9290 | 0.9878 | 0.0903 |
| clean_d4_n100_OT | 0.9705 | 0.5048 | 0.9346 | 0.9884 | 0.0914 |
| clean_d3_n100_hw7_OT | 0.9669 | 0.5091 | 0.9246 | 0.9864 | 0.0886 |
| hybrid_trkMVA1 | 0.9271 | 0.1269 | 0.8187 | 0.9626 | 0.0716 |
| hybrid_hwMVAQuality | 0.7494 | 0.0000 | 0.0000 | 0.0000 | - |

| model minus trkMVA1 | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | +0.0424 ± 0.0044 * | +0.3653 ± 0.1092 * | +0.1102 ± 0.0388 * | +0.0252 ± 0.0029 * | +0.0187 ± 0.0011 * |
| clean_d4_n100_OT | +0.0434 ± 0.0045 * | +0.3779 ± 0.1173 * | +0.1159 ± 0.0388 * | +0.0258 ± 0.0027 * | +0.0198 ± 0.0011 * |
| clean_d3_n100_hw7_OT | +0.0398 ± 0.0043 * | +0.3822 ± 0.1266 * | +0.1058 ± 0.0373 * | +0.0238 ± 0.0026 * | +0.0170 ± 0.0011 * |
| hybrid_hwMVAQuality | -0.1776 ± 0.0076 * | -0.1269 ± 0.0293 * | -0.8187 ± 0.0415 * | -0.9626 ± 0.0036 * | - |

## val: 100 events, 18,809 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_low_s1500_dist0.5_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_OT | qat6 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_OT | qat6 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s6000_dist0.5_OT | float | none | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_low_s6000_dist0.5_OT | qat8 | none | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_low_s6000_dist0.5_OT | qat6 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0_OT | qat6 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | qat8 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_OT | qat6 | start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7219 ± 0.0174 | +0.7734 ± 0.0232 | +0.6478 ± 0.0344 | +0.7344 ± 0.0247 | +0.5803 ± 0.0194 |
| net_low_s1500_dist0.5_OT|float − trees | +0.0279 ± 0.0027 * | - | - | - | - |
| net_low_s1500_dist0.5_OT|qat8 − trees | +0.0277 ± 0.0028 * | - | - | - | - |
| net_low_s1500_dist0.5_OT|qat6 − trees | +0.0069 ± 0.0027 * | - | - | - | - |
| net_low_s3000_dist0.5_OT|float − trees | +0.0397 ± 0.0023 * | - | - | - | - |
| net_low_s3000_dist0.5_OT|qat8 − trees | +0.0390 ± 0.0024 * | - | - | - | - |
| net_low_s3000_dist0.5_OT|qat6 − trees | +0.0220 ± 0.0028 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|float − trees | +0.0503 ± 0.0028 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|qat8 − trees | +0.0498 ± 0.0029 * | - | - | - | - |
| net_low_s6000_dist0.5_OT|qat6 − trees | +0.0353 ± 0.0028 * | - | - | - | - |
| net_low_s1500_dist0_OT|float − trees | +0.0457 ± 0.0044 * | - | - | - | - |
| net_low_s1500_dist0_OT|qat8 − trees | +0.0456 ± 0.0042 * | - | - | - | - |
| net_low_s1500_dist0_OT|qat6 − trees | +0.0286 ± 0.0038 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|float − trees | +0.0246 ± 0.0022 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|qat8 − trees | +0.0229 ± 0.0022 * | - | - | - | - |
| net_low_s1500_dist0.5_flat_OT|qat6 − trees | +0.0049 ± 0.0025 | - | - | - | - |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18267 ± 0.00346 | - |
| net_low_s1500_dist0.5_OT|float | 0.18205 ± 0.00359 | +0.0006 ± 0.0007 |
| net_low_s1500_dist0.5_OT|qat8 | 0.18215 ± 0.00359 | +0.0005 ± 0.0007 |
| net_low_s1500_dist0.5_OT|qat6 | 0.18376 ± 0.00373 | -0.0011 ± 0.0009 |
| net_low_s3000_dist0.5_OT|float | 0.18185 ± 0.00359 | +0.0008 ± 0.0007 |
| net_low_s3000_dist0.5_OT|qat8 | 0.18201 ± 0.00362 | +0.0007 ± 0.0007 |
| net_low_s3000_dist0.5_OT|qat6 | 0.18323 ± 0.00362 | -0.0006 ± 0.0008 |
| net_low_s6000_dist0.5_OT|float | 0.18031 ± 0.00350 | +0.0024 ± 0.0006 * |
| net_low_s6000_dist0.5_OT|qat8 | 0.18034 ± 0.00352 | +0.0023 ± 0.0006 * |
| net_low_s6000_dist0.5_OT|qat6 | 0.18117 ± 0.00359 | +0.0015 ± 0.0008 |
| net_low_s1500_dist0_OT|float | 0.18390 ± 0.00362 | -0.0012 ± 0.0007 |
| net_low_s1500_dist0_OT|qat8 | 0.18409 ± 0.00365 | -0.0014 ± 0.0007 |
| net_low_s1500_dist0_OT|qat6 | 0.18476 ± 0.00366 | -0.0021 ± 0.0008 * |
| net_low_s1500_dist0.5_flat_OT|float | 0.18260 ± 0.00353 | +0.0001 ± 0.0007 |
| net_low_s1500_dist0.5_flat_OT|qat8 | 0.18280 ± 0.00353 | -0.0001 ± 0.0006 |
| net_low_s1500_dist0.5_flat_OT|qat6 | 0.18401 ± 0.00354 | -0.0013 ± 0.0007 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees | -204.83 ± 6.19 * | -306.96 ± 17.06 * | -134.34 ± 4.71 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees (flat |d0| weights) | -109.98 ± 5.33 * | -192.37 ± 14.93 * | -79.98 ± 5.55 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0.5_OT|float | -199.50 ± 6.23 * | -272.31 ± 17.81 * | -121.67 ± 3.81 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0.5_OT|qat8 | -202.08 ± 6.33 * | -280.30 ± 18.24 * | -124.17 ± 3.97 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0.5_OT|qat6 | -202.07 ± 6.29 * | -276.87 ± 18.10 * | -123.67 ± 3.90 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s3000_dist0.5_OT|float | -217.45 ± 6.32 * | -308.20 ± 18.21 * | -136.11 ± 4.59 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s3000_dist0.5_OT|qat8 | -219.27 ± 6.32 * | -311.43 ± 18.20 * | -138.04 ± 4.72 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s3000_dist0.5_OT|qat6 | -221.34 ± 6.28 * | -313.98 ± 18.49 * | -137.71 ± 4.67 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s6000_dist0.5_OT|float | -239.20 ± 6.82 * | -334.94 ± 20.63 * | -148.14 ± 5.11 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s6000_dist0.5_OT|qat8 | -244.04 ± 6.52 * | -352.75 ± 22.64 * | -153.23 ± 5.36 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s6000_dist0.5_OT|qat6 | -245.20 ± 6.55 * | -353.58 ± 24.38 * | -152.92 ± 5.34 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0_OT|float | -194.93 ± 6.33 * | -255.83 ± 18.74 * | -119.61 ± 3.68 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0_OT|qat8 | -198.09 ± 6.42 * | -261.17 ± 18.63 * | -120.95 ± 3.71 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0_OT|qat6 | -197.93 ± 6.13 * | -255.64 ± 18.31 * | -121.20 ± 3.72 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0.5_flat_OT|float | -108.60 ± 4.07 * | -157.09 ± 11.95 * | -64.40 ± 2.12 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0.5_flat_OT|qat8 | -113.86 ± 4.34 * | -172.00 ± 11.76 * | -69.56 ± 2.26 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_low_s1500_dist0.5_flat_OT|qat6 | -113.85 ± 4.32 * | -169.38 ± 11.81 * | -69.30 ± 2.26 * |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees | -40.67 ± 14.35 * | -257.50 ± 76.04 * | -22.63 ± 36.80 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees (flat |d0| weights) | -30.94 ± 11.56 * | -213.48 ± 73.73 * | -10.29 ± 47.52 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0.5_OT|float | -16.55 ± 13.99 | -191.48 ± 79.46 * | +11.41 ± 19.79 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0.5_OT|qat8 | -12.66 ± 14.67 | -182.48 ± 78.75 * | +11.43 ± 20.71 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0.5_OT|qat6 | -23.05 ± 14.95 | -192.32 ± 79.14 * | +12.37 ± 20.80 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s3000_dist0.5_OT|float | -13.24 ± 15.13 | -208.94 ± 81.37 * | +1.69 ± 29.61 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s3000_dist0.5_OT|qat8 | -18.65 ± 14.55 | -191.09 ± 80.54 * | +2.54 ± 31.09 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s3000_dist0.5_OT|qat6 | -17.67 ± 14.24 | -169.57 ± 78.49 * | +3.12 ± 30.89 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s6000_dist0.5_OT|float | -18.67 ± 15.74 | -224.88 ± 79.25 * | +5.02 ± 33.89 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s6000_dist0.5_OT|qat8 | -23.65 ± 16.67 | -223.71 ± 81.71 * | +2.93 ± 37.87 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s6000_dist0.5_OT|qat6 | -21.70 ± 15.11 | -213.53 ± 82.25 * | +1.38 ± 37.04 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0_OT|float | -18.76 ± 14.68 | -191.37 ± 77.13 * | +12.69 ± 19.83 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0_OT|qat8 | -18.87 ± 14.74 | -203.61 ± 77.73 * | +12.47 ± 20.73 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0_OT|qat6 | -23.13 ± 14.54 | -211.11 ± 78.48 * | +12.49 ± 20.85 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0.5_flat_OT|float | -23.30 ± 12.32 | -161.39 ± 59.91 * | -7.54 ± 9.31 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0.5_flat_OT|qat8 | -29.02 ± 12.93 * | -157.65 ± 62.17 * | -6.58 ± 10.20 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_low_s1500_dist0.5_flat_OT|qat6 | -27.66 ± 12.93 * | -155.82 ± 61.40 * | -6.45 ± 10.20 |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees | -110.33 ± 33.06 * | -367.70 ± 242.72 | -129.28 ± 17.17 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees (flat |d0| weights) | -128.03 ± 29.19 * | -469.94 ± 262.35 | -214.82 ± 33.70 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0.5_OT|float | -108.68 ± 36.15 * | +56.99 ± 180.22 | -52.52 ± 10.67 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0.5_OT|qat8 | -113.16 ± 36.69 * | +18.70 ± 192.12 | -55.13 ± 11.57 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0.5_OT|qat6 | -110.72 ± 36.15 * | +15.41 ± 190.72 | -55.34 ± 11.50 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s3000_dist0.5_OT|float | -98.71 ± 33.89 * | -223.64 ± 223.28 | -75.81 ± 15.86 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s3000_dist0.5_OT|qat8 | -101.14 ± 34.79 * | -244.42 ± 234.27 | -78.63 ± 17.07 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s3000_dist0.5_OT|qat6 | -95.25 ± 35.40 * | -231.33 ± 233.42 | -78.40 ± 17.03 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s6000_dist0.5_OT|float | -109.87 ± 39.68 * | -409.23 ± 281.76 | -100.22 ± 19.85 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s6000_dist0.5_OT|qat8 | -112.05 ± 39.93 * | -447.77 ± 296.36 | -111.83 ± 22.12 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s6000_dist0.5_OT|qat6 | -104.54 ± 41.18 * | -489.77 ± 292.61 | -108.68 ± 22.14 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0_OT|float | -86.14 ± 35.62 * | +90.98 ± 177.30 | -48.99 ± 9.55 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0_OT|qat8 | -87.88 ± 35.63 * | +83.87 ± 182.35 | -50.78 ± 9.64 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0_OT|qat6 | -100.88 ± 35.99 * | +92.35 ± 183.46 | -51.25 ± 9.76 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0.5_flat_OT|float | -110.24 ± 24.80 * | -18.77 ± 86.46 | -29.65 ± 6.69 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0.5_flat_OT|qat8 | -121.72 ± 26.65 * | -8.95 ± 94.08 | -32.20 ± 7.19 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_low_s1500_dist0.5_flat_OT|qat6 | -119.33 ± 26.34 * | -7.11 ± 94.20 | -32.37 ± 7.30 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees | -197.63 ± 6.07 * | -279.30 ± 25.85 * | -85.28 ± 10.54 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees (flat |d0| weights) | -110.49 ± 5.25 * | -216.56 ± 26.19 * | -93.75 ± 10.85 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0.5_OT|float | -189.87 ± 6.30 * | -209.04 ± 26.45 * | -57.45 ± 9.53 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0.5_OT|qat8 | -193.00 ± 6.34 * | -218.35 ± 25.80 * | -59.05 ± 10.04 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0.5_OT|qat6 | -192.90 ± 6.32 * | -214.36 ± 24.99 * | -58.96 ± 9.96 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s3000_dist0.5_OT|float | -206.37 ± 6.09 * | -245.75 ± 33.01 * | -69.24 ± 10.81 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s3000_dist0.5_OT|qat8 | -209.68 ± 6.19 * | -256.96 ± 34.58 * | -70.72 ± 11.21 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s3000_dist0.5_OT|qat6 | -211.10 ± 6.15 * | -253.43 ± 35.31 * | -70.54 ± 11.21 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s6000_dist0.5_OT|float | -228.44 ± 6.86 * | -257.81 ± 35.88 * | -80.58 ± 13.15 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s6000_dist0.5_OT|qat8 | -233.39 ± 6.94 * | -270.88 ± 35.72 * | -85.77 ± 13.76 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s6000_dist0.5_OT|qat6 | -234.33 ± 6.64 * | -267.73 ± 35.97 * | -84.70 ± 13.83 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0_OT|float | -189.48 ± 6.39 * | -203.16 ± 28.17 * | -55.69 ± 9.11 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0_OT|qat8 | -190.72 ± 6.53 * | -213.68 ± 27.70 * | -56.68 ± 9.17 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0_OT|qat6 | -189.16 ± 6.52 * | -209.04 ± 27.75 * | -56.90 ± 9.19 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0.5_flat_OT|float | -109.33 ± 4.29 * | -124.73 ± 18.84 * | -31.57 ± 5.72 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0.5_flat_OT|qat8 | -113.91 ± 4.31 * | -133.19 ± 20.31 * | -34.10 ± 6.21 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_low_s1500_dist0.5_flat_OT|qat6 | -113.76 ± 4.34 * | -137.44 ± 19.77 * | -34.06 ± 6.23 * |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | trees | -15.59 ± 9.20 | -91.44 ± 61.13 | -286.50 ± 37.13 * |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | trees | -37.64 ± 43.01 | -66.90 ± 233.01 | -374.99 ± 140.96 * |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | trees | +9.39 ± 46.94 | -257.75 ± 396.81 | -608.22 ± 164.21 * |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | trees | -23.58 ± 10.06 * | -92.86 ± 60.45 | -334.66 ± 35.41 * |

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

**Clean output** (clean fraction 0.966): AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean tracks kept; information (trkMVA1 after an isotonic map fitted on training tracks).

| model | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | 0.9684 | 0.5937 | 0.9022 | 0.9866 | 0.0883 |
| clean_d4_n100_OT | 0.9685 | 0.5998 | 0.8973 | 0.9879 | 0.0893 |
| clean_d3_n100_hw7_OT | 0.9657 | 0.5054 | 0.8988 | 0.9856 | 0.0869 |
| hybrid_trkMVA1 | 0.9273 | 0.1645 | 0.7831 | 0.9605 | 0.0718 |
| hybrid_hwMVAQuality | 0.7510 | 0.0000 | 0.0000 | 0.0000 | - |

| model minus trkMVA1 | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | +0.0410 ± 0.0053 * | +0.4292 ± 0.0806 * | +0.1191 ± 0.0477 * | +0.0261 ± 0.0033 * | +0.0165 ± 0.0017 * |
| clean_d4_n100_OT | +0.0412 ± 0.0053 * | +0.4353 ± 0.0781 * | +0.1142 ± 0.0459 * | +0.0274 ± 0.0036 * | +0.0175 ± 0.0018 * |
| clean_d3_n100_hw7_OT | +0.0384 ± 0.0055 * | +0.3409 ± 0.1278 * | +0.1157 ± 0.0485 * | +0.0251 ± 0.0034 * | +0.0151 ± 0.0017 * |
| hybrid_hwMVAQuality | -0.1764 ± 0.0105 * | -0.1645 ± 0.0639 * | -0.7831 ± 0.0557 * | -0.9605 ± 0.0046 * | - |
