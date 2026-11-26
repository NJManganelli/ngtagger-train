# Tables: t_stretch (tracks_OT; test = TTbar 9, 10; second test = H→ττ 1-5; validation = TTbar 8)

Network trials (validation objective per seed; failed = non-finite; outlying = above the median by more than 2 % of the median trial's gain over the constant prediction):

| network | stage | chosen | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_stretch_s1500_dist0.5_OT | float | 1 | 5 | 0 | 0 | 1,448 (1,076) |
| net_stretch_s1500_dist0.5_OT | qat8 | 1 | 5 | 0 | 0 | 1,448 (1,076) |
| net_stretch_s1500_dist0.5_OT | qat6 | 1 | 5 | 0 | 0 | 1,448 (1,076) |
| net_stretch_s3000_dist0.5_OT | float | 4 | 5 | 0 | 0 | 3,072 (2,266) |
| net_stretch_s3000_dist0.5_OT | qat8 | 4 | 5 | 0 | 0 | 3,072 (2,266) |
| net_stretch_s3000_dist0.5_OT | qat6 | 4 | 5 | 0 | 0 | 3,072 (2,266) |
| net_stretch_s6000_dist0.5_OT | float | 5 | 5 | 0 | 0 | 5,968 (4,480) |
| net_stretch_s6000_dist0.5_OT | qat8 | 5 | 5 | 0 | 0 | 5,968 (4,480) |
| net_stretch_s6000_dist0.5_OT | qat6 | 5 | 5 | 0 | 0 | 5,968 (4,480) |

## test: 200 events, 38,177 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_stretch_s1500_dist0.5_OT | float | z0 width, tanL width, start radius | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s1500_dist0.5_OT | qat8 | z0 width, tanL width, start radius | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s1500_dist0.5_OT | qat6 | z0 width, tanL width, start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s3000_dist0.5_OT | float | z0 width | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s3000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s3000_dist0.5_OT | qat6 | z0 width, start radius | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s6000_dist0.5_OT | float | z0 width | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, z0 corr. b/c daughters, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s6000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, z0 corr. b/c daughters, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s6000_dist0.5_OT | qat6 | z0 width | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, z0 corr. b/c daughters, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. displaced |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7206 ± 0.0155 | +0.7738 ± 0.0145 | +0.6831 ± 0.0201 | +0.7080 ± 0.0180 | +0.5887 ± 0.0130 |
| net_stretch_s1500_dist0.5_OT|float − trees | +0.0191 ± 0.0017 * | -0.0414 ± 0.0070 * | -0.0131 ± 0.0065 * | +0.0149 ± 0.0047 * | +0.0107 ± 0.0033 * |
| net_stretch_s1500_dist0.5_OT|qat8 − trees | +0.0174 ± 0.0021 * | -0.0427 ± 0.0070 * | -0.0146 ± 0.0067 * | +0.0141 ± 0.0047 * | +0.0110 ± 0.0033 * |
| net_stretch_s1500_dist0.5_OT|qat6 − trees | +0.0053 ± 0.0046 | -0.0441 ± 0.0062 * | -0.0162 ± 0.0065 * | +0.0090 ± 0.0064 | +0.0014 ± 0.0034 |
| net_stretch_s3000_dist0.5_OT|float − trees | +0.0302 ± 0.0016 * | -0.0233 ± 0.0051 * | -0.0006 ± 0.0056 | +0.0187 ± 0.0048 * | +0.0270 ± 0.0038 * |
| net_stretch_s3000_dist0.5_OT|qat8 − trees | +0.0290 ± 0.0017 * | -0.0228 ± 0.0049 * | -0.0004 ± 0.0060 | +0.0181 ± 0.0050 * | +0.0261 ± 0.0036 * |
| net_stretch_s3000_dist0.5_OT|qat6 − trees | +0.0100 ± 0.0035 * | -0.0263 ± 0.0051 * | -0.0051 ± 0.0060 | +0.0143 ± 0.0065 * | +0.0090 ± 0.0034 * |
| net_stretch_s6000_dist0.5_OT|float − trees | +0.0402 ± 0.0016 * | -0.0104 ± 0.0042 * | +0.0120 ± 0.0060 | +0.0177 ± 0.0055 * | +0.0352 ± 0.0032 * |
| net_stretch_s6000_dist0.5_OT|qat8 − trees | +0.0393 ± 0.0020 * | -0.0119 ± 0.0044 * | +0.0106 ± 0.0058 | +0.0178 ± 0.0055 * | +0.0353 ± 0.0034 * |
| net_stretch_s6000_dist0.5_OT|qat6 − trees | +0.0248 ± 0.0035 * | -0.0139 ± 0.0045 * | +0.0064 ± 0.0059 | +0.0145 ± 0.0060 * | +0.0234 ± 0.0036 * |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18590 ± 0.00258 | - |
| net_stretch_s1500_dist0.5_OT|float | 0.18830 ± 0.00259 | -0.0024 ± 0.0005 * |
| net_stretch_s1500_dist0.5_OT|qat8 | 0.18809 ± 0.00257 | -0.0022 ± 0.0005 * |
| net_stretch_s1500_dist0.5_OT|qat6 | 0.18893 ± 0.00256 | -0.0030 ± 0.0005 * |
| net_stretch_s3000_dist0.5_OT|float | 0.18588 ± 0.00258 | +0.0000 ± 0.0004 |
| net_stretch_s3000_dist0.5_OT|qat8 | 0.18597 ± 0.00258 | -0.0001 ± 0.0004 |
| net_stretch_s3000_dist0.5_OT|qat6 | 0.18751 ± 0.00256 | -0.0016 ± 0.0005 * |
| net_stretch_s6000_dist0.5_OT|float | 0.18513 ± 0.00254 | +0.0008 ± 0.0004 |
| net_stretch_s6000_dist0.5_OT|qat8 | 0.18510 ± 0.00257 | +0.0008 ± 0.0004 |
| net_stretch_s6000_dist0.5_OT|qat6 | 0.18523 ± 0.00261 | +0.0007 ± 0.0005 |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees | -198.20 ± 3.88 * | -316.42 ± 11.72 * | -136.20 ± 4.04 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees (flat |d0| weights) | -113.56 ± 3.06 * | -196.83 ± 11.19 * | -83.73 ± 5.81 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s1500_dist0.5_OT|float | -80.31 ± 2.63 * | -141.98 ± 7.97 * | -55.25 ± 1.15 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s1500_dist0.5_OT|qat8 | -95.78 ± 2.95 * | -165.26 ± 8.68 * | -64.45 ± 1.36 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s1500_dist0.5_OT|qat6 | -94.68 ± 2.98 * | -162.59 ± 8.67 * | -63.59 ± 1.31 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s3000_dist0.5_OT|float | -139.33 ± 3.90 * | -222.65 ± 11.14 * | -89.95 ± 2.41 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s3000_dist0.5_OT|qat8 | -155.47 ± 4.05 * | -231.55 ± 11.55 * | -97.74 ± 2.55 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s3000_dist0.5_OT|qat6 | -154.36 ± 3.91 * | -237.04 ± 11.35 * | -97.26 ± 2.47 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s6000_dist0.5_OT|float | -170.30 ± 4.22 * | -239.42 ± 13.79 * | -107.21 ± 2.94 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s6000_dist0.5_OT|qat8 | -175.21 ± 4.34 * | -246.18 ± 13.71 * | -110.72 ± 2.96 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | net_stretch_s6000_dist0.5_OT|qat6 | -177.05 ± 4.21 * | -247.92 ± 13.45 * | -111.71 ± 2.93 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees | -43.01 ± 9.75 * | -75.32 ± 59.67 | -58.81 ± 12.86 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees (flat |d0| weights) | -24.99 ± 9.57 * | -71.91 ± 59.38 | -70.05 ± 20.76 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s1500_dist0.5_OT|float | -28.49 ± 7.59 * | -22.01 ± 30.03 | -14.00 ± 3.80 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s1500_dist0.5_OT|qat8 | -27.87 ± 8.19 * | -42.74 ± 34.16 | -16.61 ± 4.50 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s1500_dist0.5_OT|qat6 | -29.84 ± 7.89 * | -41.39 ± 33.61 | -16.39 ± 4.52 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s3000_dist0.5_OT|float | -37.09 ± 10.05 * | -25.46 ± 53.64 | -24.18 ± 6.12 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s3000_dist0.5_OT|qat8 | -39.38 ± 10.84 * | -8.85 ± 57.64 | -26.82 ± 6.71 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s3000_dist0.5_OT|qat6 | -39.52 ± 10.97 * | -23.10 ± 56.05 | -27.17 ± 6.57 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s6000_dist0.5_OT|float | -35.69 ± 11.85 * | -2.77 ± 67.12 | -31.67 ± 8.16 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s6000_dist0.5_OT|qat8 | -32.42 ± 12.19 * | +11.66 ± 70.26 | -33.16 ± 8.37 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | net_stretch_s6000_dist0.5_OT|qat6 | -34.98 ± 11.99 * | -12.41 ± 69.67 | -34.46 ± 8.45 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees | -85.58 ± 20.99 * | -445.46 ± 151.37 * | -142.99 ± 11.39 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees (flat |d0| weights) | -82.50 ± 18.73 * | -617.54 ± 182.47 * | -259.83 ± 24.27 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s1500_dist0.5_OT|float | -75.50 ± 13.54 * | -87.66 ± 58.77 | -27.89 ± 2.22 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s1500_dist0.5_OT|qat8 | -88.06 ± 14.92 * | -106.96 ± 63.47 | -32.73 ± 2.56 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s1500_dist0.5_OT|qat6 | -86.74 ± 14.66 * | -94.97 ± 62.94 | -31.81 ± 2.44 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s3000_dist0.5_OT|float | -111.99 ± 17.51 * | -207.91 ± 88.85 * | -59.41 ± 4.87 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s3000_dist0.5_OT|qat8 | -108.75 ± 18.94 * | -226.45 ± 93.47 * | -62.74 ± 5.06 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s3000_dist0.5_OT|qat6 | -106.93 ± 18.39 * | -221.56 ± 90.11 * | -59.53 ± 4.76 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s6000_dist0.5_OT|float | -98.29 ± 20.82 * | -284.08 ± 108.35 * | -74.32 ± 5.79 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s6000_dist0.5_OT|qat8 | -90.67 ± 20.73 * | -288.89 ± 110.59 * | -74.56 ± 5.88 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | net_stretch_s6000_dist0.5_OT|qat6 | -88.88 ± 20.83 * | -286.34 ± 109.55 * | -73.25 ± 5.85 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees | -187.96 ± 3.96 * | -320.72 ± 15.62 * | -100.59 ± 5.29 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees (flat |d0| weights) | -111.45 ± 2.89 * | -225.41 ± 16.39 * | -112.67 ± 7.58 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s1500_dist0.5_OT|float | -78.24 ± 2.76 * | -122.33 ± 11.99 * | -32.63 ± 1.94 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s1500_dist0.5_OT|qat8 | -94.40 ± 2.88 * | -146.32 ± 12.52 * | -38.02 ± 2.23 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s1500_dist0.5_OT|qat6 | -92.65 ± 2.89 * | -144.49 ± 12.24 * | -37.38 ± 2.19 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s3000_dist0.5_OT|float | -136.72 ± 3.74 * | -221.95 ± 16.20 * | -56.71 ± 3.37 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s3000_dist0.5_OT|qat8 | -149.56 ± 4.07 * | -229.57 ± 16.22 * | -60.97 ± 3.55 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s3000_dist0.5_OT|qat6 | -149.30 ± 3.90 * | -231.05 ± 16.35 * | -59.82 ± 3.47 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s6000_dist0.5_OT|float | -164.04 ± 4.36 * | -245.01 ± 16.79 * | -68.34 ± 3.88 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s6000_dist0.5_OT|qat8 | -168.30 ± 4.17 * | -250.10 ± 16.55 * | -69.87 ± 3.95 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | net_stretch_s6000_dist0.5_OT|qat6 | -168.58 ± 4.19 * | -250.79 ± 16.48 * | -69.89 ± 3.98 * |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | trees | -10.90 ± 6.72 | -67.85 ± 39.31 | -209.57 ± 21.13 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s1500_dist0.5_OT|float | -0.30 ± 1.54 | +0.27 ± 4.69 | -0.12 ± 0.05 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s1500_dist0.5_OT|qat8 | +0.12 ± 1.58 | -0.07 ± 4.92 | -0.14 ± 0.05 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s1500_dist0.5_OT|qat6 | -0.31 ± 1.64 | +0.70 ± 5.23 | -0.13 ± 0.06 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s3000_dist0.5_OT|float | +0.96 ± 2.09 | +6.66 ± 7.15 | -0.23 ± 0.08 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s3000_dist0.5_OT|qat8 | +0.87 ± 2.07 | +5.15 ± 6.88 | -0.25 ± 0.08 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s3000_dist0.5_OT|qat6 | +0.21 ± 1.98 | +3.73 ± 6.59 | -0.22 ± 0.07 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s6000_dist0.5_OT|float | -0.56 ± 2.09 | +0.30 ± 5.08 | -0.23 ± 0.11 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s6000_dist0.5_OT|qat8 | -0.57 ± 2.17 | +1.59 ± 5.53 | -0.26 ± 0.13 * |
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | net_stretch_s6000_dist0.5_OT|qat6 | -0.78 ± 2.29 | +2.74 ± 5.94 | -0.28 ± 0.13 * |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | trees | -3.25 ± 40.99 | -118.63 ± 170.02 | -441.87 ± 160.71 * |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s1500_dist0.5_OT|float | -3.01 ± 1.87 | -5.72 ± 4.45 | +0.01 ± 0.23 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s1500_dist0.5_OT|qat8 | -3.28 ± 2.01 | -5.86 ± 4.75 | -0.03 ± 0.22 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s1500_dist0.5_OT|qat6 | -3.43 ± 2.18 | -6.21 ± 5.03 | +0.06 ± 0.29 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s3000_dist0.5_OT|float | -5.19 ± 3.15 | -10.55 ± 8.01 | -0.15 ± 0.19 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s3000_dist0.5_OT|qat8 | -5.59 ± 3.18 | -10.10 ± 7.78 | -0.19 ± 0.20 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s3000_dist0.5_OT|qat6 | -5.53 ± 2.89 | -8.80 ± 7.12 | -0.06 ± 0.22 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s6000_dist0.5_OT|float | -8.24 ± 3.43 * | -6.94 ± 6.79 | -0.24 ± 0.28 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s6000_dist0.5_OT|qat8 | -8.83 ± 3.75 * | -7.61 ± 7.60 | -0.27 ± 0.33 |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | net_stretch_s6000_dist0.5_OT|qat6 | -9.14 ± 3.99 * | -8.47 ± 7.92 | -0.28 ± 0.32 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | trees | -19.43 ± 29.94 | -807.97 ± 249.45 * | -539.64 ± 95.15 * |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s1500_dist0.5_OT|float | -2.14 ± 3.26 | +7.06 ± 6.08 | -0.05 ± 0.14 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s1500_dist0.5_OT|qat8 | -2.20 ± 3.46 | +7.20 ± 6.50 | -0.07 ± 0.14 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s1500_dist0.5_OT|qat6 | -2.74 ± 3.70 | +7.51 ± 6.83 | -0.04 ± 0.18 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s3000_dist0.5_OT|float | -6.07 ± 5.50 | +5.47 ± 10.11 | -0.07 ± 0.19 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s3000_dist0.5_OT|qat8 | -5.33 ± 5.44 | +4.94 ± 9.92 | -0.11 ± 0.21 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s3000_dist0.5_OT|qat6 | -4.84 ± 5.17 | +5.67 ± 9.40 | -0.04 ± 0.19 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s6000_dist0.5_OT|float | +1.21 ± 5.34 | +6.13 ± 8.14 | -0.24 ± 0.31 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s6000_dist0.5_OT|qat8 | +1.87 ± 5.82 | +6.68 ± 9.08 | -0.26 ± 0.36 |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | net_stretch_s6000_dist0.5_OT|qat6 | +2.03 ± 6.02 | +7.00 ± 9.83 | -0.24 ± 0.36 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | trees | -7.30 ± 6.81 | -66.36 ± 38.60 | -260.23 ± 24.44 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s1500_dist0.5_OT|float | +1.15 ± 1.40 | -1.00 ± 4.44 | -0.11 ± 0.05 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s1500_dist0.5_OT|qat8 | +0.73 ± 1.45 | -1.43 ± 4.69 | -0.12 ± 0.05 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s1500_dist0.5_OT|qat6 | +1.84 ± 1.44 | -1.21 ± 4.89 | -0.11 ± 0.06 |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s3000_dist0.5_OT|float | +1.95 ± 1.76 | -0.75 ± 7.15 | -0.20 ± 0.07 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s3000_dist0.5_OT|qat8 | +1.87 ± 1.76 | -1.50 ± 6.96 | -0.22 ± 0.07 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s3000_dist0.5_OT|qat6 | +1.76 ± 1.60 | -0.70 ± 6.56 | -0.19 ± 0.07 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s6000_dist0.5_OT|float | +1.64 ± 1.58 | -0.62 ± 5.27 | -0.23 ± 0.10 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s6000_dist0.5_OT|qat8 | +1.72 ± 1.76 | -1.45 ± 5.73 | -0.25 ± 0.12 * |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | net_stretch_s6000_dist0.5_OT|qat6 | +1.59 ± 1.78 | -2.43 ± 6.19 | -0.26 ± 0.12 * |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | trees | +0.37 ± 2.38 | -1.04 ± 14.10 | -36.80 ± 3.46 * |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s1500_dist0.5_OT|float | +0.12 ± 0.35 | +0.96 ± 0.74 | -0.03 ± 0.02 * |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s1500_dist0.5_OT|qat8 | +0.30 ± 0.38 | +1.32 ± 0.76 | -0.04 ± 0.02 * |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s1500_dist0.5_OT|qat6 | +0.01 ± 0.35 | +1.09 ± 0.82 | -0.04 ± 0.02 * |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s3000_dist0.5_OT|float | +0.47 ± 0.52 | +1.66 ± 1.08 | -0.07 ± 0.03 * |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s3000_dist0.5_OT|qat8 | +0.63 ± 0.57 | +1.78 ± 1.32 | -0.08 ± 0.04 * |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s3000_dist0.5_OT|qat6 | +0.63 ± 0.52 | +0.83 ± 1.14 | -0.06 ± 0.03 * |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s6000_dist0.5_OT|float | +0.60 ± 0.77 | +2.20 ± 2.39 | -0.05 ± 0.06 |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s6000_dist0.5_OT|qat8 | +0.53 ± 0.78 | +2.32 ± 2.34 | -0.06 ± 0.06 |
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | net_stretch_s6000_dist0.5_OT|qat6 | +0.54 ± 0.80 | +2.41 ± 2.39 | -0.06 ± 0.06 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | trees | -2.16 ± 8.35 | +12.34 ± 45.40 | -74.79 ± 34.31 * |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s1500_dist0.5_OT|float | -0.09 ± 0.49 | -0.09 ± 1.03 | +0.08 ± 0.12 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s1500_dist0.5_OT|qat8 | -0.00 ± 0.55 | +0.08 ± 1.13 | +0.08 ± 0.12 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s1500_dist0.5_OT|qat6 | -0.04 ± 0.54 | -0.35 ± 1.32 | +0.08 ± 0.11 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s3000_dist0.5_OT|float | -0.51 ± 1.04 | -0.28 ± 1.71 | +0.16 ± 0.13 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s3000_dist0.5_OT|qat8 | -0.53 ± 1.21 | -0.43 ± 2.15 | +0.17 ± 0.16 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s3000_dist0.5_OT|qat6 | -0.78 ± 1.13 | -0.25 ± 1.95 | +0.23 ± 0.15 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s6000_dist0.5_OT|float | -1.02 ± 1.50 | -2.23 ± 3.43 | +0.22 ± 0.15 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s6000_dist0.5_OT|qat8 | -0.72 ± 1.57 | -2.12 ± 3.52 | +0.20 ± 0.16 |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | net_stretch_s6000_dist0.5_OT|qat6 | -1.20 ± 1.74 | -2.55 ± 3.74 | +0.20 ± 0.15 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | trees | -0.94 ± 9.92 | -24.20 ± 69.33 | -115.27 ± 20.35 * |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s1500_dist0.5_OT|float | -0.59 ± 1.08 | +2.02 ± 1.52 | -0.05 ± 0.07 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s1500_dist0.5_OT|qat8 | -0.30 ± 1.24 | +2.11 ± 1.70 | -0.06 ± 0.08 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s1500_dist0.5_OT|qat6 | -0.69 ± 1.14 | +2.28 ± 1.68 | -0.06 ± 0.08 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s3000_dist0.5_OT|float | -0.49 ± 1.89 | -0.00 ± 1.91 | -0.06 ± 0.10 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s3000_dist0.5_OT|qat8 | -0.40 ± 2.21 | -0.14 ± 2.30 | -0.09 ± 0.12 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s3000_dist0.5_OT|qat6 | -0.12 ± 1.85 | +0.39 ± 1.83 | -0.05 ± 0.12 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s6000_dist0.5_OT|float | -1.29 ± 2.54 | +2.65 ± 2.65 | -0.14 ± 0.13 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s6000_dist0.5_OT|qat8 | -1.57 ± 2.65 | +2.67 ± 2.72 | -0.15 ± 0.14 |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | net_stretch_s6000_dist0.5_OT|qat6 | -1.88 ± 2.72 | +2.85 ± 2.86 | -0.18 ± 0.14 |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | trees | -1.82 ± 2.39 | -19.46 ± 14.65 | -45.39 ± 4.05 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s1500_dist0.5_OT|float | +0.26 ± 0.36 | +1.57 ± 0.85 | -0.04 ± 0.02 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s1500_dist0.5_OT|qat8 | +0.16 ± 0.40 | +1.67 ± 0.91 | -0.05 ± 0.02 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s1500_dist0.5_OT|qat6 | +0.43 ± 0.36 | +1.58 ± 0.97 | -0.04 ± 0.02 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s3000_dist0.5_OT|float | +0.16 ± 0.51 | +1.98 ± 1.37 | -0.07 ± 0.03 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s3000_dist0.5_OT|qat8 | +0.43 ± 0.58 | +2.41 ± 1.67 | -0.09 ± 0.04 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s3000_dist0.5_OT|qat6 | +0.27 ± 0.50 | +2.06 ± 1.36 | -0.06 ± 0.03 * |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s6000_dist0.5_OT|float | +0.15 ± 0.76 | +1.92 ± 2.50 | -0.06 ± 0.05 |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s6000_dist0.5_OT|qat8 | -0.04 ± 0.76 | +2.36 ± 2.51 | -0.07 ± 0.06 |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | net_stretch_s6000_dist0.5_OT|qat6 | -0.26 ± 0.75 | +1.99 ± 2.51 | -0.08 ± 0.05 |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 81.6 / 242.7 / 153.8 | trees | -28.18 ± 0.52 * | -57.97 ± 1.91 * | -20.28 ± 0.61 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s1500_dist0.5_OT|float | -26.75 ± 0.53 * | -50.73 ± 2.00 * | -16.18 ± 0.52 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s1500_dist0.5_OT|qat8 | -26.71 ± 0.54 * | -51.31 ± 2.03 * | -16.19 ± 0.51 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s1500_dist0.5_OT|qat6 | -26.64 ± 0.50 * | -50.21 ± 1.92 * | -15.90 ± 0.49 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s3000_dist0.5_OT|float | -27.01 ± 0.52 * | -51.40 ± 1.85 * | -16.13 ± 0.53 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s3000_dist0.5_OT|qat8 | -27.19 ± 0.51 * | -50.94 ± 1.90 * | -16.12 ± 0.53 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s3000_dist0.5_OT|qat6 | -27.14 ± 0.52 * | -51.54 ± 1.90 * | -16.15 ± 0.53 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s6000_dist0.5_OT|float | -28.30 ± 0.54 * | -57.10 ± 2.01 * | -17.97 ± 0.59 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s6000_dist0.5_OT|qat8 | -28.42 ± 0.55 * | -57.94 ± 2.04 * | -18.26 ± 0.61 * |
| prompt (33,506) | 81.6 / 242.7 / 153.8 | net_stretch_s6000_dist0.5_OT|qat6 | -28.40 ± 0.56 * | -57.63 ± 2.11 * | -18.28 ± 0.61 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | trees | -12.34 ± 1.65 * | -16.22 ± 10.41 | -4.98 ± 1.51 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s1500_dist0.5_OT|float | -11.06 ± 1.63 * | -10.76 ± 8.91 | -2.66 ± 1.29 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s1500_dist0.5_OT|qat8 | -10.70 ± 1.58 * | -11.88 ± 8.91 | -2.66 ± 1.26 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s1500_dist0.5_OT|qat6 | -10.56 ± 1.67 * | -11.75 ± 8.48 | -2.59 ± 1.20 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s3000_dist0.5_OT|float | -11.60 ± 1.71 * | -12.43 ± 9.43 | -2.87 ± 1.11 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s3000_dist0.5_OT|qat8 | -11.91 ± 1.63 * | -14.97 ± 9.36 | -2.82 ± 1.10 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s3000_dist0.5_OT|qat6 | -11.91 ± 1.64 * | -15.08 ± 9.29 | -2.74 ± 1.12 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s6000_dist0.5_OT|float | -11.69 ± 1.68 * | -11.22 ± 10.19 | -3.69 ± 1.35 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s6000_dist0.5_OT|qat8 | -11.57 ± 1.72 * | -10.87 ± 10.60 | -3.80 ± 1.37 * |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | net_stretch_s6000_dist0.5_OT|qat6 | -11.37 ± 1.76 * | -9.06 ± 10.62 | -3.93 ± 1.38 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | trees | -24.67 ± 2.84 * | -50.57 ± 23.79 * | -16.16 ± 1.69 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s1500_dist0.5_OT|float | -23.20 ± 2.65 * | -32.20 ± 16.18 | -5.82 ± 0.86 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s1500_dist0.5_OT|qat8 | -22.35 ± 2.67 * | -32.21 ± 16.08 * | -5.93 ± 0.85 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s1500_dist0.5_OT|qat6 | -21.47 ± 2.63 * | -28.37 ± 15.76 | -5.63 ± 0.83 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s3000_dist0.5_OT|float | -23.31 ± 2.67 * | -28.19 ± 15.03 | -5.71 ± 0.79 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s3000_dist0.5_OT|qat8 | -23.33 ± 2.71 * | -26.82 ± 14.98 | -5.81 ± 0.79 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s3000_dist0.5_OT|qat6 | -22.75 ± 2.71 * | -25.60 ± 15.19 | -5.82 ± 0.80 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s6000_dist0.5_OT|float | -25.26 ± 2.92 * | -36.43 ± 17.23 * | -7.84 ± 1.01 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s6000_dist0.5_OT|qat8 | -25.44 ± 3.00 * | -36.28 ± 18.04 * | -8.36 ± 1.07 * |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | net_stretch_s6000_dist0.5_OT|qat6 | -25.57 ± 3.03 * | -35.33 ± 18.36 | -8.34 ± 1.08 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | trees | -28.08 ± 0.50 * | -62.04 ± 2.20 * | -15.28 ± 0.60 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s1500_dist0.5_OT|float | -26.66 ± 0.53 * | -52.14 ± 2.79 * | -10.31 ± 0.44 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s1500_dist0.5_OT|qat8 | -26.41 ± 0.51 * | -51.46 ± 2.69 * | -10.34 ± 0.44 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s1500_dist0.5_OT|qat6 | -26.35 ± 0.52 * | -49.72 ± 2.64 * | -10.11 ± 0.42 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s3000_dist0.5_OT|float | -26.83 ± 0.51 * | -50.79 ± 2.40 * | -10.25 ± 0.42 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s3000_dist0.5_OT|qat8 | -27.02 ± 0.51 * | -50.12 ± 2.36 * | -10.28 ± 0.43 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s3000_dist0.5_OT|qat6 | -27.02 ± 0.51 * | -51.14 ± 2.35 * | -10.29 ± 0.43 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s6000_dist0.5_OT|float | -27.99 ± 0.54 * | -56.61 ± 2.33 * | -11.79 ± 0.49 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s6000_dist0.5_OT|qat8 | -28.06 ± 0.55 * | -56.85 ± 2.25 * | -12.09 ± 0.51 * |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | net_stretch_s6000_dist0.5_OT|qat6 | -28.05 ± 0.56 * | -57.73 ± 2.27 * | -12.09 ± 0.52 * |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | trees | -1057.91 ± 24.55 * | -1866.95 ± 85.56 * | -707.56 ± 23.61 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s1500_dist0.5_OT|float | -111.34 ± 6.93 * | -211.69 ± 25.60 * | -67.22 ± 1.58 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s1500_dist0.5_OT|qat8 | -131.98 ± 7.19 * | -250.91 ± 27.99 * | -80.57 ± 1.86 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s1500_dist0.5_OT|qat6 | -130.27 ± 6.95 * | -245.36 ± 27.37 * | -78.14 ± 1.80 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s3000_dist0.5_OT|float | -277.15 ± 10.61 * | -452.01 ± 34.68 * | -167.41 ± 4.13 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s3000_dist0.5_OT|qat8 | -325.60 ± 10.87 * | -489.79 ± 36.85 * | -191.14 ± 4.65 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s3000_dist0.5_OT|qat6 | -318.36 ± 10.53 * | -483.82 ± 36.11 * | -185.81 ± 4.49 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s6000_dist0.5_OT|float | -412.02 ± 11.96 * | -641.39 ± 38.10 * | -247.38 ± 5.95 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s6000_dist0.5_OT|qat8 | -465.77 ± 12.42 * | -725.65 ± 40.30 * | -281.06 ± 6.78 * |
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | net_stretch_s6000_dist0.5_OT|qat6 | -459.91 ± 12.11 * | -706.73 ± 40.70 * | -277.78 ± 6.66 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | trees | -213.32 ± 68.99 * | -597.58 ± 383.96 | -305.22 ± 57.79 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s1500_dist0.5_OT|float | -44.40 ± 20.76 * | -17.86 ± 64.33 | -22.86 ± 3.88 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s1500_dist0.5_OT|qat8 | -54.92 ± 22.62 * | -21.61 ± 72.00 | -28.04 ± 4.64 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s1500_dist0.5_OT|qat6 | -54.84 ± 21.87 * | -28.49 ± 69.77 | -27.32 ± 4.51 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s3000_dist0.5_OT|float | -98.83 ± 34.72 * | -16.22 ± 129.33 | -60.72 ± 9.47 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s3000_dist0.5_OT|qat8 | -95.73 ± 34.49 * | -65.72 ± 143.00 | -71.99 ± 11.11 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s3000_dist0.5_OT|qat6 | -99.34 ± 34.13 * | -55.89 ± 138.61 | -70.58 ± 10.76 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s6000_dist0.5_OT|float | -112.31 ± 38.83 * | -212.85 ± 173.71 | -96.94 ± 13.59 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s6000_dist0.5_OT|qat8 | -99.64 ± 43.89 * | -234.40 ± 190.29 | -112.59 ± 15.73 * |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | net_stretch_s6000_dist0.5_OT|qat6 | -87.60 ± 44.37 | -204.99 ± 188.02 | -112.68 ± 15.72 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | trees | -644.57 ± 131.94 * | -2308.05 ± 913.01 * | -630.78 ± 43.66 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s1500_dist0.5_OT|float | -139.20 ± 38.74 * | -91.20 ± 89.86 | -31.16 ± 2.11 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s1500_dist0.5_OT|qat8 | -167.28 ± 42.89 * | -115.27 ± 104.08 | -37.02 ± 2.45 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s1500_dist0.5_OT|qat6 | -161.91 ± 42.41 * | -115.24 ± 99.92 | -35.39 ± 2.32 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s3000_dist0.5_OT|float | -332.20 ± 63.04 * | -292.63 ± 180.78 | -86.54 ± 6.63 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s3000_dist0.5_OT|qat8 | -349.03 ± 71.30 * | -339.93 ± 197.22 | -97.51 ± 7.71 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s3000_dist0.5_OT|qat6 | -343.98 ± 69.60 * | -329.35 ± 190.18 | -92.59 ± 7.24 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s6000_dist0.5_OT|float | -388.77 ± 71.87 * | -546.65 ± 266.52 * | -124.02 ± 8.04 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s6000_dist0.5_OT|qat8 | -418.75 ± 74.69 * | -632.43 ± 288.73 * | -140.82 ± 9.36 * |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | net_stretch_s6000_dist0.5_OT|qat6 | -411.88 ± 74.23 * | -629.68 ± 285.65 * | -137.13 ± 9.24 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | trees | -1022.86 ± 25.06 * | -1714.14 ± 100.20 * | -577.00 ± 19.33 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s1500_dist0.5_OT|float | -112.78 ± 6.85 * | -169.24 ± 31.37 * | -48.24 ± 1.58 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s1500_dist0.5_OT|qat8 | -136.53 ± 7.15 * | -188.73 ± 33.85 * | -57.72 ± 1.87 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s1500_dist0.5_OT|qat6 | -133.73 ± 7.06 * | -196.66 ± 32.81 * | -55.85 ± 1.81 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s3000_dist0.5_OT|float | -276.24 ± 9.98 * | -364.79 ± 45.02 * | -122.07 ± 4.05 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s3000_dist0.5_OT|qat8 | -324.37 ± 10.75 * | -413.43 ± 43.89 * | -138.93 ± 4.59 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s3000_dist0.5_OT|qat6 | -312.43 ± 10.34 * | -384.64 ± 44.00 * | -134.52 ± 4.42 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s6000_dist0.5_OT|float | -411.31 ± 11.66 * | -566.13 ± 48.19 * | -178.95 ± 5.76 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s6000_dist0.5_OT|qat8 | -465.18 ± 12.38 * | -645.32 ± 55.30 * | -203.08 ± 6.56 * |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | net_stretch_s6000_dist0.5_OT|qat6 | -460.80 ± 12.18 * | -633.76 ± 55.00 * | -200.21 ± 6.49 * |

## test_htt: 250 events, 43,363 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_stretch_s1500_dist0.5_OT | float | none | none |
| net_stretch_s1500_dist0.5_OT | qat8 | z0 width | d0 width, φ0 width, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. displaced |
| net_stretch_s1500_dist0.5_OT | qat6 | none | none |
| net_stretch_s3000_dist0.5_OT | float | none | none |
| net_stretch_s3000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, start radius, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. displaced |
| net_stretch_s3000_dist0.5_OT | qat6 | none | none |
| net_stretch_s6000_dist0.5_OT | float | none | none |
| net_stretch_s6000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, start radius, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. displaced |
| net_stretch_s6000_dist0.5_OT | qat6 | none | none |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7248 ± 0.0131 | +0.7521 ± 0.0136 | +0.6630 ± 0.0152 | +0.7484 ± 0.0151 | +0.5527 ± 0.0152 |
| net_stretch_s1500_dist0.5_OT|qat8 − trees | +0.0177 ± 0.0013 * | -0.0419 ± 0.0065 * | -0.0111 ± 0.0063 | +0.0001 ± 0.0038 | +0.0155 ± 0.0035 * |
| net_stretch_s3000_dist0.5_OT|qat8 − trees | +0.0286 ± 0.0012 * | -0.0235 ± 0.0045 * | +0.0022 ± 0.0070 | +0.0098 ± 0.0022 * | +0.0260 ± 0.0034 * |
| net_stretch_s6000_dist0.5_OT|qat8 − trees | +0.0404 ± 0.0013 * | -0.0162 ± 0.0039 * | +0.0063 ± 0.0055 | +0.0154 ± 0.0029 * | +0.0341 ± 0.0035 * |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.16442 ± 0.00230 | - |
| net_stretch_s1500_dist0.5_OT|qat8 | 0.16492 ± 0.00234 | -0.0005 ± 0.0004 |
| net_stretch_s3000_dist0.5_OT|qat8 | 0.16356 ± 0.00240 | +0.0009 ± 0.0004 * |
| net_stretch_s6000_dist0.5_OT|qat8 | 0.16230 ± 0.00236 | +0.0021 ± 0.0004 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees | -204.55 ± 3.30 * | -339.55 ± 9.12 * | -132.35 ± 3.56 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees (flat |d0| weights) | -114.24 ± 3.05 * | -216.87 ± 9.81 * | -83.09 ± 4.03 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_stretch_s1500_dist0.5_OT|qat8 | -100.01 ± 2.23 * | -173.64 ± 8.93 * | -64.56 ± 1.33 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_stretch_s3000_dist0.5_OT|qat8 | -163.82 ± 3.58 * | -256.16 ± 9.62 * | -95.90 ± 2.45 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | net_stretch_s6000_dist0.5_OT|qat8 | -186.23 ± 3.94 * | -283.43 ± 10.18 * | -108.31 ± 2.87 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees | -45.54 ± 40.92 | -279.60 ± 71.02 * | -64.94 ± 18.84 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees (flat |d0| weights) | -30.81 ± 37.01 | -206.66 ± 84.86 * | -147.59 ± 65.46 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_stretch_s1500_dist0.5_OT|qat8 | -43.70 ± 33.66 | -202.71 ± 42.87 * | -35.47 ± 14.46 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_stretch_s3000_dist0.5_OT|qat8 | -15.27 ± 47.58 | -382.12 ± 91.43 * | -59.21 ± 23.03 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | net_stretch_s6000_dist0.5_OT|qat8 | -17.72 ± 48.69 | -372.85 ± 101.22 * | -70.48 ± 22.77 * |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees | -86.24 ± 29.16 * | -665.10 ± 184.01 * | +14.92 ± 92.66 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees (flat |d0| weights) | -135.36 ± 23.74 * | -1019.09 ± 216.86 * | -8.77 ± 167.05 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_stretch_s1500_dist0.5_OT|qat8 | -104.98 ± 21.51 * | -107.21 ± 71.43 | -1.13 ± 17.15 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_stretch_s3000_dist0.5_OT|qat8 | -110.02 ± 26.29 * | -217.34 ± 113.54 | +2.79 ± 34.62 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | net_stretch_s6000_dist0.5_OT|qat8 | -107.85 ± 28.29 * | -296.42 ± 133.97 * | +7.57 ± 44.07 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees | -197.77 ± 3.38 * | -293.20 ± 18.20 * | +2.28 ± 51.79 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees (flat |d0| weights) | -116.35 ± 2.82 * | -197.22 ± 14.90 * | -3.89 ± 60.02 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_stretch_s1500_dist0.5_OT|qat8 | -98.48 ± 2.47 * | -147.22 ± 10.51 * | -1.38 ± 18.25 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_stretch_s3000_dist0.5_OT|qat8 | -159.70 ± 3.36 * | -234.37 ± 14.60 * | -0.72 ± 29.29 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | net_stretch_s6000_dist0.5_OT|qat8 | -180.95 ± 3.88 * | -245.96 ± 15.79 * | +0.49 ± 34.35 |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | trees | -23.52 ± 7.97 * | -126.89 ± 37.85 * | -268.75 ± 29.15 * |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_stretch_s1500_dist0.5_OT|qat8 | +0.12 ± 1.44 | -4.13 ± 5.14 | -0.09 ± 0.04 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_stretch_s3000_dist0.5_OT|qat8 | -0.14 ± 1.74 | -8.77 ± 7.40 | -0.12 ± 0.08 |
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | net_stretch_s6000_dist0.5_OT|qat8 | -1.14 ± 1.82 | -2.75 ± 6.35 | -0.17 ± 0.12 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | trees | -29.10 ± 70.87 | +83.10 ± 2215.48 | -870.26 ± 682.10 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_stretch_s1500_dist0.5_OT|qat8 | +1.68 ± 2.84 | -6.29 ± 3.94 | -0.18 ± 0.67 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_stretch_s3000_dist0.5_OT|qat8 | +2.47 ± 4.23 | -12.19 ± 6.66 | -0.58 ± 0.76 |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | net_stretch_s6000_dist0.5_OT|qat8 | +6.23 ± 4.66 | -13.77 ± 7.38 | -1.19 ± 0.88 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | trees | +42.96 ± 43.32 | -422.94 ± 328.40 | -6.84 ± 300.25 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_stretch_s1500_dist0.5_OT|qat8 | +2.84 ± 3.86 | -7.27 ± 5.25 | +0.02 ± 0.14 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_stretch_s3000_dist0.5_OT|qat8 | +1.61 ± 5.70 | -5.11 ± 8.35 | -0.11 ± 0.15 |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | net_stretch_s6000_dist0.5_OT|qat8 | +4.69 ± 5.78 | -4.99 ± 8.23 | -0.24 ± 0.27 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | trees | -25.65 ± 7.75 * | -129.56 ± 34.41 * | -39.45 ± 134.58 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_stretch_s1500_dist0.5_OT|qat8 | -0.27 ± 1.45 | -2.44 ± 5.45 | -0.01 ± 0.05 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_stretch_s3000_dist0.5_OT|qat8 | -1.42 ± 1.91 | -2.23 ± 7.71 | -0.05 ± 0.04 |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | net_stretch_s6000_dist0.5_OT|qat8 | -1.56 ± 1.50 | -0.22 ± 6.49 | -0.09 ± 0.07 |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 834.1 / 3791.0 / 2719.7 | trees | -6.36 ± 2.64 * | -36.58 ± 14.60 * | -47.01 ± 4.75 * |
| prompt (39,119) | 834.1 / 3791.0 / 2719.7 | net_stretch_s1500_dist0.5_OT|qat8 | +0.12 ± 0.35 | -0.27 ± 0.90 | -0.05 ± 0.02 * |
| prompt (39,119) | 834.1 / 3791.0 / 2719.7 | net_stretch_s3000_dist0.5_OT|qat8 | +0.12 ± 0.69 | -0.48 ± 1.49 | -0.05 ± 0.03 |
| prompt (39,119) | 834.1 / 3791.0 / 2719.7 | net_stretch_s6000_dist0.5_OT|qat8 | -0.04 ± 0.90 | -3.05 ± 2.34 | -0.08 ± 0.05 |
| b/c daughters (131) | 501.6 / 2128.6 / 2057.3 | trees | +16.56 ± 20.30 | +30.62 ± 596.38 | -219.56 ± 167.81 |
| b/c daughters (131) | 501.6 / 2128.6 / 2057.3 | net_stretch_s1500_dist0.5_OT|qat8 | +0.46 ± 0.69 | +0.16 ± 1.10 | -0.03 ± 0.47 |
| b/c daughters (131) | 501.6 / 2128.6 / 2057.3 | net_stretch_s3000_dist0.5_OT|qat8 | +0.93 ± 1.67 | +0.60 ± 1.85 | -0.27 ± 0.59 |
| b/c daughters (131) | 501.6 / 2128.6 / 2057.3 | net_stretch_s6000_dist0.5_OT|qat8 | +3.87 ± 2.90 | +0.77 ± 2.27 | +0.00 ± 0.36 |
| displaced (3,626) | 1058.9 / 4903.5 / 3247.5 | trees | -3.86 ± 10.86 | -76.16 ± 117.38 | -116.89 ± 23.87 * |
| displaced (3,626) | 1058.9 / 4903.5 / 3247.5 | net_stretch_s1500_dist0.5_OT|qat8 | +0.23 ± 0.92 | -1.00 ± 1.61 | -0.15 ± 0.08 |
| displaced (3,626) | 1058.9 / 4903.5 / 3247.5 | net_stretch_s3000_dist0.5_OT|qat8 | -0.82 ± 1.66 | +1.42 ± 2.87 | -0.14 ± 0.13 |
| displaced (3,626) | 1058.9 / 4903.5 / 3247.5 | net_stretch_s6000_dist0.5_OT|qat8 | -1.02 ± 1.96 | +1.35 ± 3.26 | -0.17 ± 0.17 |
| all matched (42,745) | 852.7 / 3892.7 / 2768.4 | trees | -4.92 ± 2.78 | -39.82 ± 15.49 * | -53.84 ± 4.96 * |
| all matched (42,745) | 852.7 / 3892.7 / 2768.4 | net_stretch_s1500_dist0.5_OT|qat8 | +0.10 ± 0.32 | -0.87 ± 1.19 | -0.06 ± 0.02 * |
| all matched (42,745) | 852.7 / 3892.7 / 2768.4 | net_stretch_s3000_dist0.5_OT|qat8 | -0.49 ± 0.56 | -1.04 ± 1.66 | -0.06 ± 0.03 |
| all matched (42,745) | 852.7 / 3892.7 / 2768.4 | net_stretch_s6000_dist0.5_OT|qat8 | -0.82 ± 0.82 | -2.45 ± 2.36 | -0.09 ± 0.05 |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 83.4 / 245.4 / 163.0 | trees | -28.99 ± 0.50 * | -59.88 ± 2.05 * | -19.08 ± 1.29 * |
| prompt (39,119) | 83.4 / 245.4 / 163.0 | net_stretch_s1500_dist0.5_OT|qat8 | -28.08 ± 0.45 * | -53.87 ± 1.80 * | -15.98 ± 1.14 * |
| prompt (39,119) | 83.4 / 245.4 / 163.0 | net_stretch_s3000_dist0.5_OT|qat8 | -28.21 ± 0.44 * | -53.47 ± 1.98 * | -15.95 ± 1.15 * |
| prompt (39,119) | 83.4 / 245.4 / 163.0 | net_stretch_s6000_dist0.5_OT|qat8 | -29.58 ± 0.48 * | -60.84 ± 2.06 * | -18.02 ± 1.26 * |
| b/c daughters (131) | 37.7 / 168.2 / 92.1 | trees | -12.73 ± 6.41 | -37.93 ± 14.39 * | -9.98 ± 4.44 * |
| b/c daughters (131) | 37.7 / 168.2 / 92.1 | net_stretch_s1500_dist0.5_OT|qat8 | -13.24 ± 7.22 | -40.55 ± 12.43 * | -9.57 ± 3.95 * |
| b/c daughters (131) | 37.7 / 168.2 / 92.1 | net_stretch_s3000_dist0.5_OT|qat8 | -10.72 ± 6.37 | -35.97 ± 10.93 * | -9.83 ± 3.68 * |
| b/c daughters (131) | 37.7 / 168.2 / 92.1 | net_stretch_s6000_dist0.5_OT|qat8 | -13.36 ± 6.14 * | -36.94 ± 14.28 * | -12.47 ± 4.32 * |
| displaced (3,626) | 171.4 / 1559.9 / 766.7 | trees | -34.77 ± 4.59 * | -38.47 ± 25.82 | -21.94 ± 1.51 * |
| displaced (3,626) | 171.4 / 1559.9 / 766.7 | net_stretch_s1500_dist0.5_OT|qat8 | -31.50 ± 4.13 * | -3.03 ± 15.07 | -7.12 ± 0.70 * |
| displaced (3,626) | 171.4 / 1559.9 / 766.7 | net_stretch_s3000_dist0.5_OT|qat8 | -33.60 ± 4.10 * | -10.83 ± 14.20 | -7.90 ± 0.68 * |
| displaced (3,626) | 171.4 / 1559.9 / 766.7 | net_stretch_s6000_dist0.5_OT|qat8 | -36.84 ± 4.63 * | -17.98 ± 17.77 | -10.96 ± 0.90 * |
| all matched (42,745) | 86.8 / 293.7 / 272.4 | trees | -29.67 ± 0.51 * | -58.95 ± 2.51 * | -15.44 ± 0.61 * |
| all matched (42,745) | 86.8 / 293.7 / 272.4 | net_stretch_s1500_dist0.5_OT|qat8 | -28.52 ± 0.50 * | -48.56 ± 2.29 * | -10.21 ± 0.42 * |
| all matched (42,745) | 86.8 / 293.7 / 272.4 | net_stretch_s3000_dist0.5_OT|qat8 | -28.78 ± 0.49 * | -50.46 ± 2.25 * | -10.39 ± 0.42 * |
| all matched (42,745) | 86.8 / 293.7 / 272.4 | net_stretch_s6000_dist0.5_OT|qat8 | -30.11 ± 0.52 * | -56.75 ± 2.53 * | -12.20 ± 0.49 * |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 3820.6 / 10562.7 / 6093.8 | trees | -1082.72 ± 19.30 * | -1963.06 ± 72.33 * | -680.36 ± 23.71 * |
| prompt (39,119) | 3820.6 / 10562.7 / 6093.8 | net_stretch_s1500_dist0.5_OT|qat8 | -125.90 ± 6.55 * | -215.52 ± 23.59 * | -80.59 ± 2.00 * |
| prompt (39,119) | 3820.6 / 10562.7 / 6093.8 | net_stretch_s3000_dist0.5_OT|qat8 | -318.96 ± 10.20 * | -538.49 ± 33.03 * | -191.95 ± 5.16 * |
| prompt (39,119) | 3820.6 / 10562.7 / 6093.8 | net_stretch_s6000_dist0.5_OT|qat8 | -458.20 ± 11.39 * | -791.43 ± 35.17 * | -280.70 ± 7.25 * |
| b/c daughters (131) | 1991.4 / 7198.4 / 3720.0 | trees | -426.81 ± 220.56 | -1702.64 ± 1001.27 | -246.61 ± 180.22 |
| b/c daughters (131) | 1991.4 / 7198.4 / 3720.0 | net_stretch_s1500_dist0.5_OT|qat8 | -52.14 ± 59.35 | -218.84 ± 92.23 * | -46.81 ± 13.86 * |
| b/c daughters (131) | 1991.4 / 7198.4 / 3720.0 | net_stretch_s3000_dist0.5_OT|qat8 | -181.34 ± 131.96 | -553.58 ± 226.23 * | -119.49 ± 32.95 * |
| b/c daughters (131) | 1991.4 / 7198.4 / 3720.0 | net_stretch_s6000_dist0.5_OT|qat8 | -277.09 ± 175.01 | -757.83 ± 336.09 * | -180.00 ± 44.86 * |
| displaced (3,626) | 6888.5 / 53423.0 / 30672.8 | trees | -675.50 ± 150.27 * | -3015.95 ± 851.00 * | -624.56 ± 146.18 * |
| displaced (3,626) | 6888.5 / 53423.0 / 30672.8 | net_stretch_s1500_dist0.5_OT|qat8 | -180.97 ± 48.48 * | +26.15 ± 104.15 | -34.43 ± 5.30 * |
| displaced (3,626) | 6888.5 / 53423.0 / 30672.8 | net_stretch_s3000_dist0.5_OT|qat8 | -434.58 ± 77.62 * | +74.96 ± 210.98 | -81.51 ± 16.96 * |
| displaced (3,626) | 6888.5 / 53423.0 / 30672.8 | net_stretch_s6000_dist0.5_OT|qat8 | -563.08 ± 85.59 * | -36.33 ± 292.24 | -125.93 ± 26.60 * |
| all matched (42,745) | 3958.0 / 12381.3 / 10667.4 | trees | -1070.76 ± 21.33 * | -1861.11 ± 91.35 * | -498.26 ± 65.07 * |
| all matched (42,745) | 3958.0 / 12381.3 / 10667.4 | net_stretch_s1500_dist0.5_OT|qat8 | -132.71 ± 7.13 * | -187.77 ± 28.01 * | -50.37 ± 5.04 * |
| all matched (42,745) | 3958.0 / 12381.3 / 10667.4 | net_stretch_s3000_dist0.5_OT|qat8 | -319.95 ± 9.93 * | -471.57 ± 44.90 * | -119.30 ± 12.98 * |
| all matched (42,745) | 3958.0 / 12381.3 / 10667.4 | net_stretch_s6000_dist0.5_OT|qat8 | -463.58 ± 12.95 * | -699.68 ± 44.05 * | -175.46 ± 19.57 * |

## val: 100 events, 18,809 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_stretch_s1500_dist0.5_OT | float | none | none |
| net_stretch_s1500_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters |
| net_stretch_s1500_dist0.5_OT | qat6 | none | none |
| net_stretch_s3000_dist0.5_OT | float | none | none |
| net_stretch_s3000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s3000_dist0.5_OT | qat6 | none | none |
| net_stretch_s6000_dist0.5_OT | float | none | none |
| net_stretch_s6000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced, φ0 corr. prompt, φ0 corr. b/c daughters, φ0 corr. displaced |
| net_stretch_s6000_dist0.5_OT | qat6 | none | none |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7219 ± 0.0174 | +0.7734 ± 0.0232 | +0.6478 ± 0.0344 | +0.7344 ± 0.0247 | +0.5803 ± 0.0194 |
| net_stretch_s1500_dist0.5_OT|qat8 − trees | +0.0219 ± 0.0027 * | -0.0427 ± 0.0065 * | +0.0003 ± 0.0100 | +0.0111 ± 0.0054 * | +0.0176 ± 0.0064 * |
| net_stretch_s3000_dist0.5_OT|qat8 − trees | +0.0301 ± 0.0021 * | -0.0234 ± 0.0062 * | +0.0115 ± 0.0091 | +0.0154 ± 0.0056 * | +0.0324 ± 0.0067 * |
| net_stretch_s6000_dist0.5_OT|qat8 − trees | +0.0426 ± 0.0028 * | -0.0126 ± 0.0060 * | +0.0055 ± 0.0094 | +0.0214 ± 0.0057 * | +0.0384 ± 0.0067 * |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18267 ± 0.00346 | - |
| net_stretch_s1500_dist0.5_OT|qat8 | 0.18382 ± 0.00351 | -0.0012 ± 0.0009 |
| net_stretch_s3000_dist0.5_OT|qat8 | 0.18200 ± 0.00355 | +0.0007 ± 0.0007 |
| net_stretch_s6000_dist0.5_OT|qat8 | 0.18058 ± 0.00348 | +0.0021 ± 0.0007 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees | -204.83 ± 6.19 * | -306.96 ± 17.06 * | -134.34 ± 4.71 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees (flat |d0| weights) | -109.98 ± 5.33 * | -192.37 ± 14.93 * | -79.98 ± 5.55 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_stretch_s1500_dist0.5_OT|qat8 | -98.92 ± 4.22 * | -155.18 ± 12.29 * | -63.77 ± 1.98 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_stretch_s3000_dist0.5_OT|qat8 | -159.39 ± 6.15 * | -221.66 ± 17.28 * | -95.66 ± 3.42 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | net_stretch_s6000_dist0.5_OT|qat8 | -180.64 ± 6.85 * | -239.48 ± 19.11 * | -108.08 ± 3.89 * |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees | -40.67 ± 14.35 * | -257.50 ± 76.04 * | -22.63 ± 36.80 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees (flat |d0| weights) | -30.94 ± 11.56 * | -213.48 ± 73.73 * | -10.29 ± 47.52 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_stretch_s1500_dist0.5_OT|qat8 | -27.42 ± 10.05 * | -107.08 ± 51.15 * | -1.61 ± 8.68 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_stretch_s3000_dist0.5_OT|qat8 | -36.87 ± 13.88 * | -211.14 ± 74.40 * | +4.50 ± 17.94 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | net_stretch_s6000_dist0.5_OT|qat8 | -31.77 ± 14.31 * | -216.23 ± 84.56 * | +4.35 ± 20.37 |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees | -110.33 ± 33.06 * | -367.70 ± 242.72 | -129.28 ± 17.17 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees (flat |d0| weights) | -128.03 ± 29.19 * | -469.94 ± 262.35 | -214.82 ± 33.70 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_stretch_s1500_dist0.5_OT|qat8 | -95.23 ± 22.94 * | +7.93 ± 84.30 | -28.36 ± 5.49 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_stretch_s3000_dist0.5_OT|qat8 | -124.76 ± 33.37 * | -76.84 ± 142.60 | -50.02 ± 10.41 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | net_stretch_s6000_dist0.5_OT|qat8 | -116.74 ± 35.26 * | -66.36 ± 175.68 | -60.70 ± 11.62 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees | -197.63 ± 6.07 * | -279.30 ± 25.85 * | -85.28 ± 10.54 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees (flat |d0| weights) | -110.49 ± 5.25 * | -216.56 ± 26.19 * | -93.75 ± 10.85 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_stretch_s1500_dist0.5_OT|qat8 | -100.01 ± 4.20 * | -117.24 ± 21.13 * | -30.96 ± 5.41 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_stretch_s3000_dist0.5_OT|qat8 | -156.26 ± 5.92 * | -174.36 ± 25.19 * | -48.26 ± 8.48 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | net_stretch_s6000_dist0.5_OT|qat8 | -173.64 ± 7.11 * | -172.73 ± 27.18 * | -55.61 ± 9.43 * |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | trees | -15.59 ± 9.20 | -91.44 ± 61.13 | -286.50 ± 37.13 * |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_stretch_s1500_dist0.5_OT|qat8 | +0.14 ± 2.14 | -3.43 ± 5.37 | -0.04 ± 0.08 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_stretch_s3000_dist0.5_OT|qat8 | -1.10 ± 2.94 | +1.10 ± 8.04 | -0.04 ± 0.13 |
| prompt (16,516) | 2325.7 / 8456.9 / 7689.4 | net_stretch_s6000_dist0.5_OT|qat8 | +0.88 ± 2.71 | -1.47 ± 7.04 | -0.13 ± 0.18 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | trees | -37.64 ± 43.01 | -66.90 ± 233.01 | -374.99 ± 140.96 * |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_stretch_s1500_dist0.5_OT|qat8 | -1.34 ± 2.68 | +5.60 ± 3.15 | +0.03 ± 0.25 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_stretch_s3000_dist0.5_OT|qat8 | -3.70 ± 4.04 | +9.71 ± 5.69 | -0.28 ± 0.25 |
| b/c daughters (704) | 1684.9 / 4977.2 / 4772.5 | net_stretch_s6000_dist0.5_OT|qat8 | -4.51 ± 4.40 | +14.11 ± 6.66 * | -0.21 ± 0.42 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | trees | +9.39 ± 46.94 | -257.75 ± 396.81 | -608.22 ± 164.21 * |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_stretch_s1500_dist0.5_OT|qat8 | +0.81 ± 3.91 | -0.79 ± 4.99 | +0.08 ± 0.23 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_stretch_s3000_dist0.5_OT|qat8 | +0.36 ± 6.29 | +1.41 ± 7.42 | +0.45 ± 0.38 |
| displaced (2,009) | 3015.8 / 14732.5 / 12978.9 | net_stretch_s6000_dist0.5_OT|qat8 | +0.08 ± 7.30 | +4.04 ± 8.03 | +0.92 ± 0.56 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | trees | -23.58 ± 10.06 * | -92.86 ± 60.45 | -334.66 ± 35.41 * |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_stretch_s1500_dist0.5_OT|qat8 | -0.32 ± 1.97 | -2.96 ± 5.79 | -0.02 ± 0.08 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_stretch_s3000_dist0.5_OT|qat8 | +0.06 ± 2.62 | -8.45 ± 9.56 | +0.05 ± 0.12 |
| all matched (18,525) | 2389.9 / 9006.4 / 8425.2 | net_stretch_s6000_dist0.5_OT|qat8 | +0.20 ± 2.72 | -7.85 ± 8.75 | +0.05 ± 0.16 |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 825.0 / 3700.0 / 2672.3 | trees | -10.52 ± 3.91 * | -72.14 ± 31.90 * | -55.00 ± 6.95 * |
| prompt (16,516) | 825.0 / 3700.0 / 2672.3 | net_stretch_s1500_dist0.5_OT|qat8 | -0.44 ± 0.46 | -0.50 ± 0.91 | -0.09 ± 0.03 * |
| prompt (16,516) | 825.0 / 3700.0 / 2672.3 | net_stretch_s3000_dist0.5_OT|qat8 | -1.11 ± 0.83 | -1.66 ± 1.69 | -0.07 ± 0.06 |
| prompt (16,516) | 825.0 / 3700.0 / 2672.3 | net_stretch_s6000_dist0.5_OT|qat8 | -2.04 ± 1.14 | -4.60 ± 2.89 | -0.13 ± 0.08 |
| b/c daughters (704) | 467.9 / 1503.2 / 1076.6 | trees | -8.71 ± 11.05 | +30.35 ± 55.56 | -86.87 ± 34.64 * |
| b/c daughters (704) | 467.9 / 1503.2 / 1076.6 | net_stretch_s1500_dist0.5_OT|qat8 | +0.45 ± 0.87 | -0.88 ± 0.70 | +0.01 ± 0.15 |
| b/c daughters (704) | 467.9 / 1503.2 / 1076.6 | net_stretch_s3000_dist0.5_OT|qat8 | +1.38 ± 1.50 | -2.00 ± 1.92 | -0.21 ± 0.23 |
| b/c daughters (704) | 467.9 / 1503.2 / 1076.6 | net_stretch_s6000_dist0.5_OT|qat8 | +0.92 ± 2.15 | -4.31 ± 2.76 | +0.03 ± 0.19 |
| displaced (2,009) | 832.5 / 4237.1 / 2739.5 | trees | -6.50 ± 11.62 | +56.25 ± 138.06 | -116.55 ± 38.45 * |
| displaced (2,009) | 832.5 / 4237.1 / 2739.5 | net_stretch_s1500_dist0.5_OT|qat8 | +0.70 ± 1.07 | +2.44 ± 2.06 | -0.14 ± 0.12 |
| displaced (2,009) | 832.5 / 4237.1 / 2739.5 | net_stretch_s3000_dist0.5_OT|qat8 | +0.02 ± 2.09 | +2.27 ± 2.76 | -0.09 ± 0.19 |
| displaced (2,009) | 832.5 / 4237.1 / 2739.5 | net_stretch_s6000_dist0.5_OT|qat8 | +1.47 ± 2.62 | +5.71 ± 3.39 | -0.00 ± 0.23 |
| all matched (18,525) | 820.9 / 3751.3 / 2679.7 | trees | -7.38 ± 3.61 * | -41.39 ± 24.24 | -61.76 ± 7.26 * |
| all matched (18,525) | 820.9 / 3751.3 / 2679.7 | net_stretch_s1500_dist0.5_OT|qat8 | +0.52 ± 0.44 | +0.22 ± 0.86 | -0.09 ± 0.03 * |
| all matched (18,525) | 820.9 / 3751.3 / 2679.7 | net_stretch_s3000_dist0.5_OT|qat8 | +0.24 ± 0.72 | +1.22 ± 1.90 | -0.07 ± 0.06 |
| all matched (18,525) | 820.9 / 3751.3 / 2679.7 | net_stretch_s6000_dist0.5_OT|qat8 | +0.79 ± 0.95 | +4.34 ± 3.08 | -0.12 ± 0.08 |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 81.7 / 245.0 / 146.6 | trees | -28.31 ± 0.74 * | -60.57 ± 3.26 * | -20.35 ± 1.09 * |
| prompt (16,516) | 81.7 / 245.0 / 146.6 | net_stretch_s1500_dist0.5_OT|qat8 | -26.83 ± 0.71 * | -53.75 ± 2.88 * | -17.28 ± 0.82 * |
| prompt (16,516) | 81.7 / 245.0 / 146.6 | net_stretch_s3000_dist0.5_OT|qat8 | -27.61 ± 0.68 * | -52.68 ± 3.05 * | -17.28 ± 0.79 * |
| prompt (16,516) | 81.7 / 245.0 / 146.6 | net_stretch_s6000_dist0.5_OT|qat8 | -28.40 ± 0.69 * | -58.57 ± 3.01 * | -19.26 ± 0.95 * |
| b/c daughters (704) | 31.8 / 147.2 / 149.0 | trees | -7.82 ± 1.72 * | -24.60 ± 15.52 | +0.53 ± 4.57 |
| b/c daughters (704) | 31.8 / 147.2 / 149.0 | net_stretch_s1500_dist0.5_OT|qat8 | -6.35 ± 1.81 * | -15.31 ± 12.92 | +2.31 ± 2.77 |
| b/c daughters (704) | 31.8 / 147.2 / 149.0 | net_stretch_s3000_dist0.5_OT|qat8 | -6.45 ± 1.63 * | -23.87 ± 13.26 | +1.76 ± 2.92 |
| b/c daughters (704) | 31.8 / 147.2 / 149.0 | net_stretch_s6000_dist0.5_OT|qat8 | -7.07 ± 1.77 * | -17.99 ± 14.44 | +1.64 ± 3.46 |
| displaced (2,009) | 126.5 / 1215.6 / 648.5 | trees | -32.20 ± 4.49 * | -31.36 ± 30.37 | -16.91 ± 2.42 * |
| displaced (2,009) | 126.5 / 1215.6 / 648.5 | net_stretch_s1500_dist0.5_OT|qat8 | -27.49 ± 4.17 * | -4.30 ± 20.33 | -4.71 ± 1.27 * |
| displaced (2,009) | 126.5 / 1215.6 / 648.5 | net_stretch_s3000_dist0.5_OT|qat8 | -26.41 ± 4.21 * | -3.09 ± 22.32 | -5.40 ± 1.16 * |
| displaced (2,009) | 126.5 / 1215.6 / 648.5 | net_stretch_s6000_dist0.5_OT|qat8 | -28.49 ± 4.84 * | -13.58 ± 23.97 | -7.08 ± 1.62 * |
| all matched (18,525) | 83.9 / 301.4 / 254.5 | trees | -28.34 ± 0.76 * | -60.84 ± 3.75 * | -14.77 ± 0.99 * |
| all matched (18,525) | 83.9 / 301.4 / 254.5 | net_stretch_s1500_dist0.5_OT|qat8 | -26.93 ± 0.74 * | -45.76 ± 3.78 * | -9.84 ± 0.69 * |
| all matched (18,525) | 83.9 / 301.4 / 254.5 | net_stretch_s3000_dist0.5_OT|qat8 | -27.43 ± 0.69 * | -47.36 ± 3.82 * | -10.04 ± 0.69 * |
| all matched (18,525) | 83.9 / 301.4 / 254.5 | net_stretch_s6000_dist0.5_OT|qat8 | -28.35 ± 0.75 * | -55.75 ± 3.87 * | -11.45 ± 0.83 * |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 3792.6 / 10453.6 / 5952.2 | trees | -1110.74 ± 36.56 * | -1881.65 ± 107.67 * | -684.29 ± 25.00 * |
| prompt (16,516) | 3792.6 / 10453.6 / 5952.2 | net_stretch_s1500_dist0.5_OT|qat8 | -133.18 ± 9.85 * | -189.42 ± 37.23 * | -80.13 ± 2.25 * |
| prompt (16,516) | 3792.6 / 10453.6 / 5952.2 | net_stretch_s3000_dist0.5_OT|qat8 | -335.59 ± 15.65 * | -475.25 ± 55.81 * | -192.64 ± 5.54 * |
| prompt (16,516) | 3792.6 / 10453.6 / 5952.2 | net_stretch_s6000_dist0.5_OT|qat8 | -490.52 ± 19.02 * | -692.46 ± 73.74 * | -278.61 ± 7.59 * |
| b/c daughters (704) | 1666.1 / 6629.9 / 4640.9 | trees | -264.22 ± 83.92 * | -974.76 ± 697.45 | -67.97 ± 178.98 |
| b/c daughters (704) | 1666.1 / 6629.9 / 4640.9 | net_stretch_s1500_dist0.5_OT|qat8 | -54.91 ± 25.91 * | -17.09 ± 90.92 | -6.70 ± 9.79 |
| b/c daughters (704) | 1666.1 / 6629.9 / 4640.9 | net_stretch_s3000_dist0.5_OT|qat8 | -108.87 ± 48.67 * | -121.03 ± 198.37 | -18.39 ± 27.69 |
| b/c daughters (704) | 1666.1 / 6629.9 / 4640.9 | net_stretch_s6000_dist0.5_OT|qat8 | -114.66 ± 54.97 * | -212.41 ± 271.90 | -33.21 ± 36.82 |
| displaced (2,009) | 5513.2 / 42022.7 / 25066.0 | trees | -641.77 ± 217.78 * | -1119.98 ± 1037.98 | -623.77 ± 75.82 * |
| displaced (2,009) | 5513.2 / 42022.7 / 25066.0 | net_stretch_s1500_dist0.5_OT|qat8 | -92.55 ± 65.19 | +51.53 ± 125.52 | -33.86 ± 4.85 * |
| displaced (2,009) | 5513.2 / 42022.7 / 25066.0 | net_stretch_s3000_dist0.5_OT|qat8 | -229.77 ± 91.01 * | +80.19 ± 237.76 | -76.34 ± 14.42 * |
| displaced (2,009) | 5513.2 / 42022.7 / 25066.0 | net_stretch_s6000_dist0.5_OT|qat8 | -242.19 ± 115.34 * | -28.15 ± 343.14 | -121.71 ± 18.61 * |
| all matched (18,525) | 3880.3 / 12434.4 / 9986.3 | trees | -1060.77 ± 37.79 * | -1575.06 ± 158.94 * | -524.17 ± 38.86 * |
| all matched (18,525) | 3880.3 / 12434.4 / 9986.3 | net_stretch_s1500_dist0.5_OT|qat8 | -133.04 ± 10.46 * | -181.41 ± 55.78 * | -51.64 ± 4.36 * |
| all matched (18,525) | 3880.3 / 12434.4 / 9986.3 | net_stretch_s3000_dist0.5_OT|qat8 | -315.74 ± 15.84 * | -429.89 ± 67.90 * | -122.21 ± 10.66 * |
| all matched (18,525) | 3880.3 / 12434.4 / 9986.3 | net_stretch_s6000_dist0.5_OT|qat8 | -459.66 ± 19.24 * | -555.56 ± 80.46 * | -179.24 ± 15.42 * |
