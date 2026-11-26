# Tables: clean_matched (tracks_OT; test = TTbar 9, 10; second test = H→ττ 1-5; validation = TTbar 8)

Network trials (validation objective per seed; failed = non-finite; outlying = above the median by more than 2 % of the median trial's gain over the constant prediction):

| network | stage | chosen | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|

## test: 200 events, 38,177 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7206 ± 0.0155 | +0.7738 ± 0.0145 | +0.6831 ± 0.0201 | +0.7080 ± 0.0180 | +0.5887 ± 0.0130 |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.18590 ± 0.00258 | - |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees | -198.20 ± nan | -316.42 ± nan | -136.20 ± nan |
| prompt (33,506) | 607.1 / 1638.3 / 893.6 | trees (flat |d0| weights) | -113.56 ± nan | -196.83 ± nan | -83.73 ± nan |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees | -43.01 ± nan | -75.32 ± nan | -58.81 ± nan |
| b/c daughters (1,429) | 347.2 / 1173.5 / 875.4 | trees (flat |d0| weights) | -24.99 ± nan | -71.91 ± nan | -70.05 ± nan |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees | -85.58 ± nan | -445.46 ± nan | -142.99 ± nan |
| displaced (4,060) | 953.0 / 7895.0 / 4682.6 | trees (flat |d0| weights) | -82.50 ± nan | -617.54 ± nan | -259.83 ± nan |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees | -187.96 ± nan | -320.72 ± nan | -100.59 ± nan |
| all matched (37,566) | 626.6 / 1963.0 / 1755.6 | trees (flat |d0| weights) | -111.45 ± nan | -225.41 ± nan | -112.67 ± nan |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 2301.5 / 8351.9 / 7649.4 | trees | -10.90 ± nan | -67.85 ± nan | -209.57 ± nan |
| b/c daughters (1,429) | 1737.5 / 5948.7 / 7725.6 | trees | -3.25 ± nan | -118.63 ± nan | -441.87 ± nan |
| displaced (4,060) | 3128.3 / 15417.1 / 12850.6 | trees | -19.43 ± nan | -807.97 ± nan | -539.64 ± nan |
| all matched (37,566) | 2376.6 / 8890.3 / 8368.8 | trees | -7.30 ± nan | -66.36 ± nan | -260.23 ± nan |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 813.4 / 3568.0 / 2692.2 | trees | +0.37 ± nan | -1.04 ± nan | -36.80 ± nan |
| b/c daughters (1,429) | 483.8 / 1833.7 / 1893.7 | trees | -2.16 ± nan | +12.34 ± nan | -74.79 ± nan |
| displaced (4,060) | 910.6 / 4419.5 / 2770.8 | trees | -0.94 ± nan | -24.20 ± nan | -115.27 ± nan |
| all matched (37,566) | 823.9 / 3651.4 / 2700.8 | trees | -1.82 ± nan | -19.46 ± nan | -45.39 ± nan |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 81.6 / 242.7 / 153.8 | trees | -28.18 ± nan | -57.97 ± nan | -20.28 ± nan |
| b/c daughters (1,429) | 40.1 / 176.5 / 131.0 | trees | -12.34 ± nan | -16.22 ± nan | -4.98 ± nan |
| displaced (4,060) | 129.2 / 1102.0 / 603.0 | trees | -24.67 ± nan | -50.57 ± nan | -16.16 ± nan |
| all matched (37,566) | 84.1 / 293.9 / 245.7 | trees | -28.08 ± nan | -62.04 ± nan | -15.28 ± nan |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (33,506) | 3747.9 / 10655.1 / 6145.1 | trees | -1057.91 ± nan | -1866.95 ± nan | -707.56 ± nan |
| b/c daughters (1,429) | 1931.5 / 7630.8 / 4362.6 | trees | -213.32 ± nan | -597.58 ± nan | -305.22 ± nan |
| displaced (4,060) | 5511.0 / 39555.7 / 21354.7 | trees | -644.57 ± nan | -2308.05 ± nan | -630.78 ± nan |
| all matched (37,566) | 3850.9 / 12302.5 / 9108.6 | trees | -1022.86 ± nan | -1714.14 ± nan | -577.00 ± nan |

**Clean output** (clean fraction 0.984): AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean tracks kept; information (trkMVA1 after an isotonic map fitted on training tracks).

| model | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | 0.9808 | 0.5961 | 0.9652 | 0.9896 | 0.0326 |
| clean_d4_n100_OT | 0.9808 | 0.6313 | 0.9649 | 0.9896 | 0.0328 |
| clean_d3_n100_hw7_OT | 0.9808 | 0.5772 | 0.9634 | 0.9898 | 0.0335 |
| hybrid_trkMVA1 | 0.9588 | 0.1798 | 0.9247 | 0.9878 | 0.0451 |
| hybrid_hwMVAQuality | 0.8603 | 0.0000 | 0.0000 | 0.9861 | - |

| model minus trkMVA1 | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | +0.0220 ± 0.0039 * | +0.4163 ± 0.1302 * | +0.0405 ± 0.0096 * | +0.0018 ± 0.0009 | -0.0124 ± 0.0015 * |
| clean_d4_n100_OT | +0.0221 ± 0.0039 * | +0.4515 ± 0.1188 * | +0.0402 ± 0.0101 * | +0.0018 ± 0.0010 | -0.0123 ± 0.0016 * |
| clean_d3_n100_hw7_OT | +0.0220 ± 0.0038 * | +0.3974 ± 0.1100 * | +0.0387 ± 0.0102 * | +0.0021 ± 0.0010 * | -0.0115 ± 0.0015 * |
| hybrid_hwMVAQuality | -0.0985 ± 0.0081 * | -0.1798 ± 0.0904 | -0.9247 ± 0.0124 * | -0.0017 ± 0.1376 | - |

## test_htt: 250 events, 43,363 tracks

**Verdicts** (worse / better beyond 2 paired errors; widths and start radius against trees_OT, corrections against the fit alone, core of estimate − truth):

| network | stage | worse | better |
|---|---|---|---|

**Widths:** information, nats per track (matched tracks); network minus trees (paired).

| model | d0 | z0 | tanL | 1/R | φ0 |
|---|---|---|---|---|---|
| trees_OT | +0.7248 ± 0.0131 | +0.7521 ± 0.0136 | +0.6630 ± 0.0152 | +0.7484 ± 0.0151 | +0.5527 ± 0.0152 |

**Start radius:** log-loss per (track, threshold) pair; gain over trees_OT (positive = network better).

| model | loss | gain over trees |
|---|---|---|
| trees | 0.16442 ± 0.00230 | - |

**d0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees | -204.55 ± nan | -339.55 ± nan | -132.35 ± nan |
| prompt (39,119) | 619.4 / 1652.0 / 890.3 | trees (flat |d0| weights) | -114.24 ± nan | -216.87 ± nan | -83.09 ± nan |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees | -45.54 ± nan | -279.60 ± nan | -64.94 ± nan |
| b/c daughters (131) | 287.0 / 1121.4 / 765.5 | trees (flat |d0| weights) | -30.81 ± nan | -206.66 ± nan | -147.59 ± nan |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees | -86.24 ± nan | -665.10 ± nan | +14.92 ± nan |
| displaced (3,626) | 1196.9 / 10349.5 / 165939.8 | trees (flat |d0| weights) | -135.36 ± nan | -1019.09 ± nan | -8.77 ± nan |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees | -197.77 ± nan | -293.20 ± nan | +2.28 ± nan |
| all matched (42,745) | 643.8 / 1948.0 / 48338.1 | trees (flat |d0| weights) | -116.35 ± nan | -197.22 ± nan | -3.89 ± nan |

**z0 correction** (µm): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 2372.1 / 8543.6 / 7597.7 | trees | -23.52 ± nan | -126.89 ± nan | -268.75 ± nan |
| b/c daughters (131) | 1772.5 / 6348.9 / 11233.0 | trees | -29.10 ± nan | +83.10 ± nan | -870.26 ± nan |
| displaced (3,626) | 3480.8 / 15994.5 / 166363.0 | trees | +42.96 ± nan | -422.94 ± nan | -6.84 ± nan |
| all matched (42,745) | 2456.3 / 9226.2 / 48995.9 | trees | -25.65 ± nan | -129.56 ± nan | -39.45 ± nan |

**tanL correction** (10⁻⁵): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 834.1 / 3791.0 / 2719.7 | trees | -6.36 ± nan | -36.58 ± nan | -47.01 ± nan |
| b/c daughters (131) | 501.6 / 2128.6 / 2057.3 | trees | +16.56 ± nan | +30.62 ± nan | -219.56 ± nan |
| displaced (3,626) | 1058.9 / 4903.5 / 3247.5 | trees | -3.86 ± nan | -76.16 ± nan | -116.89 ± nan |
| all matched (42,745) | 852.7 / 3892.7 / 2768.4 | trees | -4.92 ± nan | -39.82 ± nan | -53.84 ± nan |

**1/R correction** (10⁻⁶ cm⁻¹): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 83.4 / 245.4 / 163.0 | trees | -28.99 ± nan | -59.88 ± nan | -19.08 ± nan |
| b/c daughters (131) | 37.7 / 168.2 / 92.1 | trees | -12.73 ± nan | -37.93 ± nan | -9.98 ± nan |
| displaced (3,626) | 171.4 / 1559.9 / 766.7 | trees | -34.77 ± nan | -38.47 ± nan | -21.94 ± nan |
| all matched (42,745) | 86.8 / 293.7 / 272.4 | trees | -29.67 ± nan | -58.95 ± nan | -15.44 ± nan |

**φ0 correction** (µrad): core (half 16-84 %) / 95 % half-width / RMS of estimate − truth; change against the fit alone with its paired error.

| class (tracks) | fit core / 95 % / RMS | estimate | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (39,119) | 3820.6 / 10562.7 / 6093.8 | trees | -1082.72 ± nan | -1963.06 ± nan | -680.36 ± nan |
| b/c daughters (131) | 1991.4 / 7198.4 / 3720.0 | trees | -426.81 ± nan | -1702.64 ± nan | -246.61 ± nan |
| displaced (3,626) | 6888.5 / 53423.0 / 30672.8 | trees | -675.50 ± nan | -3015.95 ± nan | -624.56 ± nan |
| all matched (42,745) | 3958.0 / 12381.3 / 10667.4 | trees | -1070.76 ± nan | -1861.11 ± nan | -498.26 ± nan |

**Clean output** (clean fraction 0.986): AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean tracks kept; information (trkMVA1 after an isotonic map fitted on training tracks).

| model | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | 0.9801 | 0.7251 | 0.9505 | 0.9889 | 0.0273 |
| clean_d4_n100_OT | 0.9802 | 0.7456 | 0.9519 | 0.9891 | 0.0267 |
| clean_d3_n100_hw7_OT | 0.9800 | 0.7110 | 0.9571 | 0.9894 | 0.0272 |
| hybrid_trkMVA1 | 0.9520 | 0.2198 | 0.8992 | 0.9850 | 0.0388 |
| hybrid_hwMVAQuality | 0.8393 | 0.0000 | 0.0000 | 0.0000 | - |

| model minus trkMVA1 | AUC | eff. at 1 % | eff. at 10 % | eff. at 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100_OT | +0.0281 ± 0.0054 * | +0.5053 ± 0.1244 * | +0.0513 ± 0.0105 * | +0.0039 ± 0.0020 | -0.0116 ± 0.0014 * |
| clean_d4_n100_OT | +0.0282 ± 0.0055 * | +0.5258 ± 0.1016 * | +0.0527 ± 0.0105 * | +0.0041 ± 0.0019 * | -0.0121 ± 0.0014 * |
| clean_d3_n100_hw7_OT | +0.0280 ± 0.0053 * | +0.4912 ± 0.0918 * | +0.0579 ± 0.0106 * | +0.0044 ± 0.0021 * | -0.0117 ± 0.0013 * |
| hybrid_hwMVAQuality | -0.1127 ± 0.0091 * | -0.2198 ± 0.0644 * | -0.8992 ± 0.0152 * | -0.9850 ± 0.4360 * | - |
