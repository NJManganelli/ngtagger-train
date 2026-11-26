# Tables: t_ideal (tracks_OT; test = TTbar 9, 10; second test = H→ττ 1-5; validation = TTbar 8)

Network trials (validation objective per seed; failed = non-finite; outlying = above the median by more than 2 % of the median trial's gain over the constant prediction):

| network | stage | chosen | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_ideal_s1500_dist0.5_OT | float | 1 | 5 | 0 | 0 | 1,388 (1,016) |
| net_ideal_s1500_dist0.5_OT | qat8 | 1 | 5 | 0 | 0 | 1,388 (1,016) |
| net_ideal_s1500_dist0.5_OT | qat6 | 5 | 5 | 0 | 0 | 1,388 (1,016) |
| net_ideal_s3000_dist0.5_OT | float | 1 | 5 | 0 | 0 | 2,992 (2,186) |
| net_ideal_s3000_dist0.5_OT | qat8 | 1 | 5 | 0 | 0 | 2,992 (2,186) |
| net_ideal_s3000_dist0.5_OT | qat6 | 1 | 5 | 0 | 0 | 2,992 (2,186) |
| net_ideal_s6000_dist0.5_OT | float | 3 | 5 | 0 | 0 | 5,848 (4,360) |
| net_ideal_s6000_dist0.5_OT | qat8 | 3 | 5 | 0 | 0 | 5,848 (4,360) |
| net_ideal_s6000_dist0.5_OT | qat6 | 3 | 5 | 0 | 0 | 5,848 (4,360) |

## test: 200 events, 38,177 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5_OT | float | z0 width, start radius | d0 width, 1/R width, φ0 width |
| net_ideal_s1500_dist0.5_OT | qat8 | z0 width, start radius | d0 width, 1/R width, φ0 width |
| net_ideal_s1500_dist0.5_OT | qat6 | z0 width, start radius | φ0 width |
| net_ideal_s3000_dist0.5_OT | float | none | d0 width, 1/R width, φ0 width |
| net_ideal_s3000_dist0.5_OT | qat8 | none | d0 width, 1/R width, φ0 width |
| net_ideal_s3000_dist0.5_OT | qat6 | none | d0 width, 1/R width, φ0 width |
| net_ideal_s6000_dist0.5_OT | float | none | d0 width, 1/R width, φ0 width, start radius |
| net_ideal_s6000_dist0.5_OT | qat8 | none | d0 width, 1/R width, φ0 width, start radius |
| net_ideal_s6000_dist0.5_OT | qat6 | z0 width | d0 width, 1/R width, φ0 width, start radius |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7206 ± 0.0155 | +0.7738 ± 0.0145 | +0.6831 ± 0.0201 | +0.7080 ± 0.0180 | +0.5887 ± 0.0130 |
| net_ideal_s1500_dist0.5_OT|float − trees | +0.0222 ± 0.0022 * | -0.0334 ± 0.0050 * | -0.0101 ± 0.0063 | +0.0080 ± 0.0035 * | +0.0159 ± 0.0033 * |
| net_ideal_s1500_dist0.5_OT|qat8 − trees | +0.0228 ± 0.0023 * | -0.0325 ± 0.0051 * | -0.0084 ± 0.0063 | +0.0081 ± 0.0035 * | +0.0172 ± 0.0033 * |
| net_ideal_s1500_dist0.5_OT|qat6 − trees | +0.0032 ± 0.0050 | -0.0333 ± 0.0055 * | -0.0054 ± 0.0055 | +0.0077 ± 0.0061 | +0.0098 ± 0.0034 * |
| net_ideal_s3000_dist0.5_OT|float − trees | +0.0374 ± 0.0015 * | -0.0077 ± 0.0049 | +0.0094 ± 0.0059 | +0.0170 ± 0.0055 * | +0.0339 ± 0.0033 * |
| net_ideal_s3000_dist0.5_OT|qat8 − trees | +0.0365 ± 0.0016 * | -0.0065 ± 0.0047 | +0.0110 ± 0.0062 | +0.0169 ± 0.0057 * | +0.0340 ± 0.0035 * |
| net_ideal_s3000_dist0.5_OT|qat6 − trees | +0.0257 ± 0.0025 * | -0.0076 ± 0.0046 | +0.0047 ± 0.0053 | +0.0163 ± 0.0064 * | +0.0232 ± 0.0036 * |
| net_ideal_s6000_dist0.5_OT|float − trees | +0.0437 ± 0.0015 * | -0.0074 ± 0.0046 | +0.0083 ± 0.0066 | +0.0148 ± 0.0045 * | +0.0390 ± 0.0038 * |
| net_ideal_s6000_dist0.5_OT|qat8 − trees | +0.0431 ± 0.0014 * | -0.0079 ± 0.0047 | +0.0067 ± 0.0067 | +0.0143 ± 0.0045 * | +0.0395 ± 0.0040 * |
| net_ideal_s6000_dist0.5_OT|qat6 − trees | +0.0297 ± 0.0026 * | -0.0108 ± 0.0047 * | +0.0077 ± 0.0062 | +0.0137 ± 0.0058 * | +0.0299 ± 0.0039 * |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18590 ± 0.00258 | - |
| net_ideal_s1500_dist0.5_OT|float | 0.18746 ± 0.00260 | -0.0016 ± 0.0005 * |
| net_ideal_s1500_dist0.5_OT|qat8 | 0.18738 ± 0.00259 | -0.0015 ± 0.0005 * |
| net_ideal_s1500_dist0.5_OT|qat6 | 0.18871 ± 0.00247 | -0.0028 ± 0.0004 * |
| net_ideal_s3000_dist0.5_OT|float | 0.18539 ± 0.00255 | +0.0005 ± 0.0004 |
| net_ideal_s3000_dist0.5_OT|qat8 | 0.18543 ± 0.00256 | +0.0005 ± 0.0004 |
| net_ideal_s3000_dist0.5_OT|qat6 | 0.18554 ± 0.00257 | +0.0004 ± 0.0004 |
| net_ideal_s6000_dist0.5_OT|float | 0.18416 ± 0.00263 | +0.0017 ± 0.0004 * |
| net_ideal_s6000_dist0.5_OT|qat8 | 0.18418 ± 0.00262 | +0.0017 ± 0.0004 * |
| net_ideal_s6000_dist0.5_OT|qat6 | 0.18436 ± 0.00267 | +0.0015 ± 0.0004 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees | -198.20 ± 3.88 * | -316.42 ± 11.72 * | -136.20 ± 4.04 * |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees (flat |d0| weights) | -113.56 ± 3.06 * | -196.83 ± 11.19 * | -83.73 ± 5.81 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees | -43.01 ± 9.75 * | -75.32 ± 59.67 | -58.81 ± 12.86 * |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees (flat |d0| weights) | -24.99 ± 9.57 * | -71.91 ± 59.38 | -70.05 ± 20.76 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees | -85.58 ± 20.99 * | -445.46 ± 151.37 * | -142.99 ± 11.39 * |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees (flat |d0| weights) | -82.50 ± 18.73 * | -617.54 ± 182.47 * | -259.83 ± 24.27 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees | -187.96 ± 3.96 * | -320.72 ± 15.62 * | -100.59 ± 5.29 * |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees (flat |d0| weights) | -111.45 ± 2.89 * | -225.41 ± 16.39 * | -112.67 ± 7.58 * |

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

## test_htt: 250 events, 43,363 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5_OT | float | z0 width | d0 width, φ0 width |
| net_ideal_s1500_dist0.5_OT | qat8 | z0 width | d0 width, φ0 width |
| net_ideal_s1500_dist0.5_OT | qat6 | z0 width, start radius | d0 width, φ0 width |
| net_ideal_s3000_dist0.5_OT | float | z0 width | d0 width, 1/R width, φ0 width, start radius |
| net_ideal_s3000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, start radius |
| net_ideal_s3000_dist0.5_OT | qat6 | z0 width | d0 width, 1/R width, φ0 width |
| net_ideal_s6000_dist0.5_OT | float | none | none |
| net_ideal_s6000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, start radius |
| net_ideal_s6000_dist0.5_OT | qat6 | none | none |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7248 ± 0.0131 | +0.7521 ± 0.0136 | +0.6630 ± 0.0152 | +0.7484 ± 0.0151 | +0.5527 ± 0.0152 |
| net_ideal_s1500_dist0.5_OT|float − trees | +0.0241 ± 0.0013 * | -0.0413 ± 0.0062 * | -0.0125 ± 0.0066 | -0.0004 ± 0.0032 | +0.0215 ± 0.0041 * |
| net_ideal_s1500_dist0.5_OT|qat8 − trees | +0.0243 ± 0.0013 * | -0.0395 ± 0.0060 * | -0.0098 ± 0.0067 | -0.0004 ± 0.0033 | +0.0221 ± 0.0039 * |
| net_ideal_s1500_dist0.5_OT|qat6 − trees | +0.0050 ± 0.0015 * | -0.0313 ± 0.0049 * | -0.0037 ± 0.0067 | +0.0044 ± 0.0026 | +0.0146 ± 0.0039 * |
| net_ideal_s3000_dist0.5_OT|float − trees | +0.0356 ± 0.0011 * | -0.0132 ± 0.0040 * | +0.0070 ± 0.0058 | +0.0117 ± 0.0031 * | +0.0341 ± 0.0035 * |
| net_ideal_s3000_dist0.5_OT|qat8 − trees | +0.0348 ± 0.0011 * | -0.0122 ± 0.0040 * | +0.0075 ± 0.0061 | +0.0119 ± 0.0032 * | +0.0346 ± 0.0035 * |
| net_ideal_s3000_dist0.5_OT|qat6 − trees | +0.0244 ± 0.0015 * | -0.0142 ± 0.0040 * | -0.0005 ± 0.0054 | +0.0094 ± 0.0040 * | +0.0257 ± 0.0037 * |
| net_ideal_s6000_dist0.5_OT|qat8 − trees | +0.0418 ± 0.0013 * | -0.0107 ± 0.0036 * | +0.0104 ± 0.0059 | +0.0135 ± 0.0029 * | +0.0447 ± 0.0040 * |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.16442 ± 0.00230 | - |
| net_ideal_s1500_dist0.5_OT|float | 0.16515 ± 0.00233 | -0.0007 ± 0.0004 |
| net_ideal_s1500_dist0.5_OT|qat8 | 0.16498 ± 0.00233 | -0.0006 ± 0.0004 |
| net_ideal_s1500_dist0.5_OT|qat6 | 0.16633 ± 0.00229 | -0.0019 ± 0.0004 * |
| net_ideal_s3000_dist0.5_OT|float | 0.16327 ± 0.00236 | +0.0012 ± 0.0004 * |
| net_ideal_s3000_dist0.5_OT|qat8 | 0.16305 ± 0.00237 | +0.0014 ± 0.0004 * |
| net_ideal_s3000_dist0.5_OT|qat6 | 0.16379 ± 0.00235 | +0.0006 ± 0.0004 |
| net_ideal_s6000_dist0.5_OT|qat8 | 0.16227 ± 0.00236 | +0.0022 ± 0.0004 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees | -204.55 ± 3.30 * | -339.55 ± 9.12 * | -132.35 ± 3.56 * |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees (flat |d0| weights) | -114.24 ± 3.05 * | -216.87 ± 9.81 * | -83.09 ± 4.03 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees | -45.54 ± 40.92 | -279.60 ± 71.02 * | -64.94 ± 18.84 * |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees (flat |d0| weights) | -30.81 ± 37.01 | -206.66 ± 84.86 * | -147.59 ± 65.46 * |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees | -86.24 ± 29.16 * | -665.10 ± 184.01 * | +14.92 ± 92.66 |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees (flat |d0| weights) | -135.36 ± 23.74 * | -1019.09 ± 216.86 * | -8.77 ± 167.05 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees | -197.77 ± 3.38 * | -293.20 ± 18.20 * | +2.28 ± 51.79 |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees (flat |d0| weights) | -116.35 ± 2.82 * | -197.22 ± 14.90 * | -3.89 ± 60.02 |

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

## val: 100 events, 18,809 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5_OT | float | z0 width | d0 width, φ0 width |
| net_ideal_s1500_dist0.5_OT | qat8 | z0 width | d0 width, φ0 width |
| net_ideal_s1500_dist0.5_OT | qat6 | z0 width, start radius | d0 width, φ0 width |
| net_ideal_s3000_dist0.5_OT | float | z0 width | d0 width, 1/R width, φ0 width, start radius |
| net_ideal_s3000_dist0.5_OT | qat8 | z0 width | d0 width, 1/R width, φ0 width, start radius |
| net_ideal_s3000_dist0.5_OT | qat6 | z0 width | d0 width, 1/R width, φ0 width |
| net_ideal_s6000_dist0.5_OT | float | none | none |
| net_ideal_s6000_dist0.5_OT | qat8 | none | d0 width, tanL width, 1/R width, φ0 width, start radius |
| net_ideal_s6000_dist0.5_OT | qat6 | none | none |

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7219 ± 0.0174 | +0.7734 ± 0.0232 | +0.6478 ± 0.0344 | +0.7344 ± 0.0247 | +0.5803 ± 0.0194 |
| net_ideal_s1500_dist0.5_OT|float − trees | +0.0295 ± 0.0024 * | -0.0353 ± 0.0065 * | -0.0033 ± 0.0097 | +0.0031 ± 0.0035 | +0.0232 ± 0.0068 * |
| net_ideal_s1500_dist0.5_OT|qat8 − trees | +0.0299 ± 0.0026 * | -0.0338 ± 0.0064 * | -0.0028 ± 0.0097 | +0.0020 ± 0.0034 | +0.0249 ± 0.0068 * |
| net_ideal_s1500_dist0.5_OT|qat6 − trees | +0.0087 ± 0.0027 * | -0.0340 ± 0.0061 * | +0.0045 ± 0.0093 | +0.0076 ± 0.0046 | +0.0187 ± 0.0073 * |
| net_ideal_s3000_dist0.5_OT|float − trees | +0.0391 ± 0.0025 * | -0.0146 ± 0.0053 * | +0.0067 ± 0.0079 | +0.0205 ± 0.0063 * | +0.0356 ± 0.0073 * |
| net_ideal_s3000_dist0.5_OT|qat8 − trees | +0.0383 ± 0.0026 * | -0.0129 ± 0.0054 * | +0.0105 ± 0.0083 | +0.0204 ± 0.0060 * | +0.0355 ± 0.0071 * |
| net_ideal_s3000_dist0.5_OT|qat6 − trees | +0.0291 ± 0.0029 * | -0.0176 ± 0.0058 * | +0.0020 ± 0.0082 | +0.0175 ± 0.0055 * | +0.0318 ± 0.0074 * |
| net_ideal_s6000_dist0.5_OT|qat8 − trees | +0.0444 ± 0.0032 * | -0.0091 ± 0.0056 | +0.0195 ± 0.0093 * | +0.0169 ± 0.0074 * | +0.0464 ± 0.0071 * |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18267 ± 0.00346 | - |
| net_ideal_s1500_dist0.5_OT|float | 0.18344 ± 0.00351 | -0.0008 ± 0.0009 |
| net_ideal_s1500_dist0.5_OT|qat8 | 0.18327 ± 0.00351 | -0.0006 ± 0.0008 |
| net_ideal_s1500_dist0.5_OT|qat6 | 0.18431 ± 0.00333 | -0.0016 ± 0.0008 * |
| net_ideal_s3000_dist0.5_OT|float | 0.18128 ± 0.00345 | +0.0014 ± 0.0007 * |
| net_ideal_s3000_dist0.5_OT|qat8 | 0.18110 ± 0.00346 | +0.0016 ± 0.0007 * |
| net_ideal_s3000_dist0.5_OT|qat6 | 0.18189 ± 0.00347 | +0.0008 ± 0.0007 |
| net_ideal_s6000_dist0.5_OT|qat8 | 0.18001 ± 0.00346 | +0.0027 ± 0.0006 * |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees | -204.83 ± 6.19 * | -306.96 ± 17.06 * | -134.34 ± 4.71 * |
| prompt (16,516) | 617.7 / 1607.2 / 877.1 | trees (flat |d0| weights) | -109.98 ± 5.33 * | -192.37 ± 14.93 * | -79.98 ± 5.55 * |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees | -40.67 ± 14.35 * | -257.50 ± 76.04 * | -22.63 ± 36.80 |
| b/c daughters (704) | 308.0 / 1146.7 / 778.6 | trees (flat |d0| weights) | -30.94 ± 11.56 * | -213.48 ± 73.73 * | -10.29 ± 47.52 |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees | -110.33 ± 33.06 * | -367.70 ± 242.72 | -129.28 ± 17.17 * |
| displaced (2,009) | 1007.1 / 8106.3 / 6097.3 | trees (flat |d0| weights) | -128.03 ± 29.19 * | -469.94 ± 262.35 | -214.82 ± 33.70 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees | -197.63 ± 6.07 * | -279.30 ± 25.85 * | -85.28 ± 10.54 * |
| all matched (18,525) | 639.1 / 1949.8 / 2172.0 | trees (flat |d0| weights) | -110.49 ± 5.25 * | -216.56 ± 26.19 * | -93.75 ± 10.85 * |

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
