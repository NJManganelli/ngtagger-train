# Tables_OTBRGBL: idealcs (the chain's tracks; test TTbar 9, 10; H→ττ 1-5; validation TTbar 8)

| network [layout] | stage | chosen seed | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_ideal_s1500_dist0.5[prompt] | qat8 | 1 | 3 | 0 | 1 | 1,712 (1,124) |
| net_ideal_s3000_dist0.5[prompt] | qat8 | 2 | 3 | 0 | 1 | 3,694 (2,420) |
| net_ideal_s6000_dist0.5[prompt] | qat8 | 1 | 3 | 0 | 0 | 7,144 (4,792) |
| net_ideal_s1500_dist0.5[displaced] | qat8 | 1 | 3 | 0 | 0 | 1,664 (1,088) |
| net_ideal_s3000_dist0.5[displaced] | qat8 | 2 | 3 | 0 | 0 | 3,590 (2,342) |
| net_ideal_s6000_dist0.5[displaced] | qat8 | 2 | 3 | 0 | 0 | 6,952 (4,648) |
| net_ideal_s1500_dist0.5[shared] | qat8 | 1 | 3 | 0 | 0 | 1,760 (1,124) |
| net_ideal_s3000_dist0.5[shared] | qat8 | 2 | 3 | 0 | 0 | 3,798 (2,420) |
| net_ideal_s6000_dist0.5[shared] | qat8 | 2 | 3 | 0 | 0 | 7,336 (4,792) |

# Chain: prompt


## prompt, val: 100 events, 20,332 tracks; clean fraction 0.954

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5[prompt] | qat8 | z0 width, tanL width, 1/R width, start radius | none |
| net_ideal_s3000_dist0.5[prompt] | qat8 | z0 width, tanL width, start radius | none |
| net_ideal_s6000_dist0.5[prompt] | qat8 | d0 width, z0 width, tanL width, φ0 width, start radius | none |
| net_ideal_s1500_dist0.5[shared] | qat8 | z0 width, start radius | d0 width, φ0 width |
| net_ideal_s3000_dist0.5[shared] | qat8 | z0 width | d0 width, φ0 width |
| net_ideal_s6000_dist0.5[shared] | qat8 | none | d0 width, φ0 width |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4103 ± 0.1063 | 0.081 | 1.540 |
| trees, around their d0 estimate[prompt] | d0 | 2.4136 ± 0.1268 | 0.082 | 1.545 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4455 ± 0.1138 | 0.186 | 1.538 |
| trees[shared] | d0 | 2.3565 ± 0.1214 | 0.069 | 1.461 |
| trees, around their d0 estimate[shared] | d0 | 2.3433 ± 0.1271 | 0.069 | 1.461 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3712 ± 0.1290 | 0.173 | 1.414 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | d0 | 2.4199 ± 0.1083 | 0.067 | 1.430 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | d0 | 2.4260 ± 0.0767 | 0.061 | 1.252 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | d0 | 2.2454 ± 0.0905 | 0.047 | 1.350 |
| net_ideal_s1500_dist0.5[shared]|qat8 | d0 | 2.4710 ± 0.1035 | 0.072 | 1.383 |
| net_ideal_s3000_dist0.5[shared]|qat8 | d0 | 2.5105 ± 0.0671 | 0.073 | 1.370 |
| net_ideal_s6000_dist0.5[shared]|qat8 | d0 | 2.5136 ± 0.0705 | 0.073 | 1.379 |
| trees[prompt] | z0 | 1.2870 ± 0.0188 | 0.889 | 1.888 |
| trees[shared] | z0 | 1.2896 ± 0.0177 | 0.864 | 1.863 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | z0 | 1.2346 ± 0.0187 | 0.808 | 1.831 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | z0 | 1.2101 ± 0.0190 | 0.795 | 1.865 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | z0 | 1.1348 ± 0.0255 | 0.809 | 1.968 |
| net_ideal_s1500_dist0.5[shared]|qat8 | z0 | 1.2601 ± 0.0180 | 0.815 | 1.840 |
| net_ideal_s3000_dist0.5[shared]|qat8 | z0 | 1.2710 ± 0.0170 | 0.813 | 1.803 |
| net_ideal_s6000_dist0.5[shared]|qat8 | z0 | 1.2848 ± 0.0163 | 0.808 | 1.761 |
| trees[prompt] | tanL | 0.8806 ± 0.0274 | 0.769 | 1.831 |
| trees[shared] | tanL | 0.8767 ± 0.0254 | 0.748 | 1.808 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | tanL | 0.8582 ± 0.0233 | 0.702 | 1.749 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | tanL | 0.8438 ± 0.0240 | 0.705 | 1.786 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | tanL | 0.8028 ± 0.0280 | 0.699 | 1.845 |
| net_ideal_s1500_dist0.5[shared]|qat8 | tanL | 0.8786 ± 0.0230 | 0.715 | 1.752 |
| net_ideal_s3000_dist0.5[shared]|qat8 | tanL | 0.8847 ± 0.0205 | 0.674 | 1.640 |
| net_ideal_s6000_dist0.5[shared]|qat8 | tanL | 0.8911 ± 0.0224 | 0.726 | 1.743 |
| trees[prompt] | 1/R | 1.1799 ± 0.1523 | 0.850 | 1.916 |
| trees[shared] | 1/R | 1.1755 ± 0.1402 | 0.821 | 1.859 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | 1/R | 1.1554 ± 0.1574 | 0.803 | 1.880 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | 1/R | 1.2056 ± 0.0808 | 0.789 | 1.880 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | 1/R | 1.1689 ± 0.0782 | 0.785 | 1.954 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 1/R | 1.2346 ± 0.1007 | 0.796 | 1.810 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 1/R | 1.2180 ± 0.1176 | 0.787 | 1.785 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 1/R | 1.2171 ± 0.1073 | 0.780 | 1.763 |
| trees[prompt] | φ0 | 1.4387 ± 0.0389 | 0.732 | 1.811 |
| trees[shared] | φ0 | 1.4293 ± 0.0366 | 0.694 | 1.738 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | φ0 | 1.4441 ± 0.0252 | 0.647 | 1.654 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | φ0 | 1.4397 ± 0.0244 | 0.637 | 1.633 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | φ0 | 1.3741 ± 0.0264 | 0.587 | 1.610 |
| net_ideal_s1500_dist0.5[shared]|qat8 | φ0 | 1.4736 ± 0.0232 | 0.654 | 1.631 |
| net_ideal_s3000_dist0.5[shared]|qat8 | φ0 | 1.4738 ± 0.0240 | 0.670 | 1.668 |
| net_ideal_s6000_dist0.5[shared]|qat8 | φ0 | 1.4751 ± 0.0245 | 0.652 | 1.594 |

| comparison | head | difference |
|---|---|---|
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | d0 | +0.0511 ± 0.0123 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | d0 | +0.0845 ± 0.0191 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | d0 | +0.2682 ± 0.0292 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | +0.0097 ± 0.0209 |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | +0.0157 ± 0.0354 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | -0.1649 ± 0.0275 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1145 ± 0.0222 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1540 ± 0.0591 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1571 ± 0.0541 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | z0 | +0.0255 ± 0.0088 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | z0 | +0.0609 ± 0.0087 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | z0 | +0.1500 ± 0.0173 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.0524 ± 0.0123 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.0769 ± 0.0112 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.1522 ± 0.0175 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0294 ± 0.0083 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0185 ± 0.0065 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0047 ± 0.0059 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | tanL | +0.0205 ± 0.0071 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | tanL | +0.0409 ± 0.0080 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | tanL | +0.0884 ± 0.0137 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0224 ± 0.0108 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0368 ± 0.0093 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0778 ± 0.0119 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0019 ± 0.0089 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0079 ± 0.0079 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0144 ± 0.0088 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | 1/R | +0.0792 ± 0.0574 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | 1/R | +0.0124 ± 0.0388 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | 1/R | +0.0482 ± 0.0307 |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0245 ± 0.0114 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | +0.0257 ± 0.0730 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0111 ± 0.0764 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0592 ± 0.0402 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0426 ± 0.0233 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0417 ± 0.0336 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | φ0 | +0.0296 ± 0.0068 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | φ0 | +0.0341 ± 0.0084 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | φ0 | +0.1010 ± 0.0106 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | +0.0054 ± 0.0213 |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | +0.0010 ± 0.0228 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | -0.0645 ± 0.0219 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0443 ± 0.0186 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0445 ± 0.0190 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0458 ± 0.0171 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.19546 ± 0.00326 |
| trees[shared] | 0.19654 ± 0.00327 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | 0.20722 ± 0.00334 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | 0.20923 ± 0.00331 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | 0.21221 ± 0.00337 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 0.20107 ± 0.00322 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 0.19744 ± 0.00328 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 0.19596 ± 0.00332 |
| net_ideal_s1500_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0118 ± 0.0009 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0138 ± 0.0009 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0167 ± 0.0011 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over trees[shared] | -0.0045 ± 0.0007 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over net_ideal_s1500_dist0.5[prompt]|qat8 | +0.0062 ± 0.0007 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over trees[shared] | -0.0009 ± 0.0006 |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over net_ideal_s3000_dist0.5[prompt]|qat8 | +0.0118 ± 0.0008 * |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over trees[shared] | +0.0006 ± 0.0007 |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over net_ideal_s6000_dist0.5[prompt]|qat8 | +0.0162 ± 0.0011 * |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit (the fit has d0 = 0)):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees[prompt] | +0.4 ± 0.0 * | +1.7 ± 0.2 * | +5.5 ± 0.6 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat[prompt] | +130.6 ± 0.7 * | +189.5 ± 0.6 * | +110.1 ± 0.7 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees s500[prompt] | +11.4 ± 0.1 * | +89.0 ± 4.0 * | +353.4 ± 23.0 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat s500[prompt] | +345.4 ± 2.3 * | +677.1 ± 6.3 * | +480.8 ± 13.9 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees[shared] | +0.4 ± 0.1 * | +1.7 ± 0.2 * | +4.5 ± 0.5 * |
| prompt | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | +0.0 ± 0.1 | -1.0 ± 0.3 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat[shared] | +121.1 ± 0.8 * | +188.1 ± 0.7 * | +105.3 ± 0.7 * |
| prompt | | trees flat[shared] minus trees flat[prompt] | -9.5 ± 0.5 * | -1.4 ± 0.6 * | -4.8 ± 0.2 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees s500[shared] | +12.7 ± 0.2 * | +93.2 ± 3.7 * | +312.3 ± 19.7 * |
| prompt | | trees s500[shared] minus trees s500[prompt] | +1.3 ± 0.1 * | +4.1 ± 2.2 | -41.1 ± 8.3 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat s500[shared] | +330.7 ± 1.7 * | +630.9 ± 4.0 * | +410.5 ± 11.2 * |
| prompt | | trees flat s500[shared] minus trees flat s500[prompt] | -14.7 ± 1.4 * | -46.2 ± 5.5 * | -70.4 ± 7.2 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees[prompt] | -0.4 ± 0.4 | -3.2 ± 1.3 * | +3.0 ± 3.1 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat[prompt] | -40.6 ± 14.2 * | -139.2 ± 36.1 * | -43.6 ± 9.0 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees s500[prompt] | +2.4 ± 6.7 | +19.0 ± 44.8 | +111.6 ± 67.9 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat s500[prompt] | +20.1 ± 21.3 | -129.0 ± 81.9 | +34.0 ± 45.7 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees[shared] | -0.3 ± 0.4 | -2.6 ± 1.6 | +1.5 ± 1.7 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.0 ± 0.2 | +0.6 ± 0.8 | -1.5 ± 1.4 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat[shared] | -42.0 ± 14.2 * | -132.1 ± 37.4 * | -42.9 ± 9.2 * |
| b/c daughters | | trees flat[shared] minus trees flat[prompt] | -1.4 ± 4.5 | +7.2 ± 12.4 | +0.7 ± 0.9 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees s500[shared] | +4.8 ± 6.9 | +24.6 ± 49.1 | +67.6 ± 50.0 |
| b/c daughters | | trees s500[shared] minus trees s500[prompt] | +2.4 ± 3.6 | +5.5 ± 28.0 | -44.0 ± 20.9 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat s500[shared] | +21.1 ± 21.1 | -199.5 ± 67.0 * | -19.8 ± 29.1 |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[prompt] | +1.0 ± 6.9 | -70.5 ± 54.5 | -53.8 ± 25.8 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees[prompt] | -54.5 ± 24.5 * | -48.0 ± 43.1 | -34.7 ± 1.6 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat[prompt] | -160.3 ± 27.4 * | -163.5 ± 41.9 * | -85.6 ± 2.2 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees s500[prompt] | -1025.8 ± 102.9 * | -2298.8 ± 287.8 * | -1052.5 ± 45.8 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat s500[prompt] | -1189.6 ± 88.6 * | -2324.5 ± 237.7 * | -1032.3 ± 38.2 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees[shared] | -36.9 ± 23.5 | -31.0 ± 38.7 | -33.5 ± 1.6 * |
| displaced | | trees[shared] minus trees[prompt] | +17.6 ± 9.5 | +17.0 ± 22.5 | +1.2 ± 0.7 |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat[shared] | -147.9 ± 27.7 * | -155.6 ± 37.7 * | -80.7 ± 1.9 * |
| displaced | | trees flat[shared] minus trees flat[prompt] | +12.4 ± 13.6 | +7.9 ± 20.0 | +5.0 ± 0.7 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees s500[shared] | -985.7 ± 99.2 * | -2270.7 ± 286.3 * | -975.1 ± 39.6 * |
| displaced | | trees s500[shared] minus trees s500[prompt] | +40.1 ± 43.9 | +28.1 ± 182.8 | +77.4 ± 18.6 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat s500[shared] | -913.2 ± 80.5 * | -1626.6 ± 270.2 * | -710.5 ± 35.2 * |
| displaced | | trees flat s500[shared] minus trees flat s500[prompt] | +276.4 ± 68.3 * | +697.8 ± 203.2 * | +321.8 ± 22.5 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees[prompt] | +0.5 ± 0.1 * | -9.3 ± 15.6 | -12.1 ± 0.6 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat[prompt] | +142.7 ± 0.8 * | -174.8 ± 24.8 * | -26.8 ± 0.8 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees s500[prompt] | +14.2 ± 0.2 * | -233.2 ± 111.9 * | -335.3 ± 16.6 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat s500[prompt] | +371.7 ± 2.0 * | -300.8 ± 117.4 * | -301.5 ± 14.7 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees[shared] | +0.5 ± 0.1 * | -9.7 ± 13.6 | -11.7 ± 0.6 * |
| all matched | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | -0.4 ± 10.2 | +0.4 ± 0.2 |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat[shared] | +134.6 ± 1.0 * | -168.9 ± 28.1 * | -25.3 ± 0.7 * |
| all matched | | trees flat[shared] minus trees flat[prompt] | -8.2 ± 0.6 * | +5.9 ± 12.6 | +1.5 ± 0.2 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees s500[shared] | +15.4 ± 0.2 * | -223.0 ± 97.7 * | -315.6 ± 14.6 * |
| all matched | | trees s500[shared] minus trees s500[prompt] | +1.2 ± 0.1 * | +10.3 ± 40.8 | +19.7 ± 6.5 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat s500[shared] | +359.2 ± 2.4 * | -379.0 ± 94.7 * | -207.1 ± 12.7 * |
| all matched | | trees flat s500[shared] minus trees flat s500[prompt] | -12.4 ± 1.5 * | -78.2 ± 60.5 | +94.4 ± 8.5 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | trees[prompt] | -110.1 ± 20.3 * | -531.4 ± 105.3 * | -256.0 ± 22.9 * |
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | trees[shared] | -110.6 ± 20.7 * | -515.9 ± 106.8 * | -310.2 ± 40.6 * |
| prompt | | trees[shared] minus trees[prompt] | -0.5 ± 7.9 | +15.5 ± 55.3 | -54.2 ± 31.2 |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | trees[prompt] | -37.3 ± 46.3 | -271.6 ± 453.6 | -299.4 ± 99.2 * |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | trees[shared] | -43.6 ± 46.1 | -708.7 ± 389.9 | -511.0 ± 315.1 |
| b/c daughters | | trees[shared] minus trees[prompt] | -6.4 ± 31.3 | -437.1 ± 316.0 | -211.5 ± 228.1 |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | trees[prompt] | -339.9 ± 89.4 * | -746.5 ± 695.3 | -503.3 ± 57.6 * |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | trees[shared] | -381.0 ± 90.9 * | -659.2 ± 622.8 | -586.1 ± 118.2 * |
| displaced | | trees[shared] minus trees[prompt] | -41.0 ± 70.9 | +87.2 ± 384.6 | -82.8 ± 92.6 |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | trees[prompt] | -141.5 ± 17.4 * | -803.9 ± 128.0 * | -297.2 ± 23.0 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | trees[shared] | -128.6 ± 17.4 * | -562.9 ± 138.1 * | -355.6 ± 39.6 * |
| all matched | | trees[shared] minus trees[prompt] | +12.9 ± 10.1 | +241.0 ± 92.7 * | -58.3 ± 28.5 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | trees[prompt] | -55.0 ± 6.7 * | -136.8 ± 45.3 * | -83.2 ± 7.1 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | trees[shared] | -55.2 ± 6.5 * | -136.7 ± 42.6 * | -82.1 ± 8.1 * |
| prompt | | trees[shared] minus trees[prompt] | -0.2 ± 3.5 | +0.1 ± 23.3 | +1.1 ± 6.8 |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | trees[prompt] | -4.2 ± 17.4 | +11.7 ± 157.2 | -93.1 ± 40.3 * |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | trees[shared] | -7.5 ± 16.5 | +24.9 ± 109.7 | -144.5 ± 85.3 |
| b/c daughters | | trees[shared] minus trees[prompt] | -3.3 ± 9.6 | +13.2 ± 122.2 | -51.4 ± 48.1 |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | trees[prompt] | -128.5 ± 34.8 * | -618.2 ± 226.4 * | -177.4 ± 20.0 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | trees[shared] | -102.5 ± 30.6 * | -475.4 ± 229.3 * | -170.7 ± 26.1 * |
| displaced | | trees[shared] minus trees[prompt] | +26.1 ± 20.0 | +142.8 ± 205.8 | +6.7 ± 18.0 |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | trees[prompt] | -62.0 ± 6.9 * | -188.0 ± 51.9 * | -95.7 ± 6.9 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | trees[shared] | -60.4 ± 6.5 * | -178.5 ± 50.8 * | -93.8 ± 7.6 * |
| all matched | | trees[shared] minus trees[prompt] | +1.6 ± 3.7 | +9.5 ± 28.9 | +1.8 ± 6.1 |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 54.5 / 206.5 / 172.0 | trees[prompt] | -1.5 ± 0.2 * | -6.6 ± 2.2 * | -9.1 ± 2.3 * |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | trees[shared] | -1.3 ± 0.2 * | -4.9 ± 1.9 * | -7.4 ± 1.5 * |
| prompt | | trees[shared] minus trees[prompt] | +0.2 ± 0.2 | +1.8 ± 1.4 | +1.6 ± 1.3 |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | trees[prompt] | +1.3 ± 1.1 | -2.9 ± 6.0 | +28.9 ± 10.7 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | trees[shared] | +0.6 ± 0.8 | -6.8 ± 4.6 | +17.5 ± 8.7 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -0.6 ± 0.8 | -4.0 ± 4.9 | -11.4 ± 4.5 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | trees[prompt] | -72.3 ± 8.5 * | -143.9 ± 58.1 * | -68.8 ± 6.0 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | trees[shared] | -51.8 ± 7.7 * | -143.3 ± 54.6 * | -46.6 ± 4.7 * |
| displaced | | trees[shared] minus trees[prompt] | +20.5 ± 4.8 * | +0.7 ± 37.3 | +22.2 ± 3.5 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | trees[prompt] | -2.3 ± 0.3 * | -51.5 ± 7.3 * | -24.7 ± 2.2 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | trees[shared] | -1.9 ± 0.3 * | -42.2 ± 6.1 * | -17.4 ± 1.6 * |
| all matched | | trees[shared] minus trees[prompt] | +0.4 ± 0.2 | +9.2 ± 4.5 * | +7.2 ± 1.3 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 1472.6 / 4468.3 / 3786.4 | trees[prompt] | +4.7 ± 4.4 | +188.3 ± 51.1 * | +486.4 ± 87.9 * |
| prompt (17,634) | 1472.6 / 4468.3 / 3786.4 | trees[shared] | +9.4 ± 4.4 * | +134.6 ± 43.5 * | +274.2 ± 55.9 * |
| prompt | | trees[shared] minus trees[prompt] | +4.7 ± 4.3 | -53.7 ± 33.8 | -212.2 ± 42.6 * |
| b/c daughters (711) | 1502.1 / 5149.6 / 2686.8 | trees[prompt] | +8.0 ± 27.6 | +30.2 ± 145.4 | +1126.9 ± 445.8 * |
| b/c daughters (711) | 1502.1 / 5149.6 / 2686.8 | trees[shared] | +3.6 ± 30.1 | +107.9 ± 161.0 | +583.1 ± 269.5 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -4.4 ± 27.7 | +77.8 ± 67.7 | -543.8 ± 222.0 * |
| displaced (2,468) | 15688.0 / 64282.4 / 28563.2 | trees[prompt] | -3457.5 ± 570.4 * | -10544.9 ± 1488.3 * | -4394.4 ± 233.6 * |
| displaced (2,468) | 15688.0 / 64282.4 / 28563.2 | trees[shared] | -2791.1 ± 464.0 * | -5986.5 ± 1230.2 * | -2753.7 ± 134.9 * |
| displaced | | trees[shared] minus trees[prompt] | +666.4 ± 252.8 * | +4558.3 ± 1517.0 * | +1640.7 ± 151.0 * |
| all matched (20,102) | 1710.6 / 14425.7 / 10618.0 | trees[prompt] | +5.3 ± 6.6 | -1660.0 ± 369.6 * | -1251.5 ± 84.4 * |
| all matched (20,102) | 1710.6 / 14425.7 / 10618.0 | trees[shared] | +8.9 ± 5.5 | -1434.5 ± 300.4 * | -807.4 ± 49.6 * |
| all matched | | trees[shared] minus trees[prompt] | +3.6 ± 5.2 | +225.5 ± 205.8 | +444.1 ± 50.1 * |

**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):

| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100[prompt] | 0.9180 | 0.3085 | 0.7646 | 0.9276 | 0.0705 ± 0.0033 |
| clean_d4_n100[prompt] | 0.9222 | 0.3575 | 0.7742 | 0.9326 | 0.0738 ± 0.0034 |
| clean_d3_n100_hw7[prompt] | 0.9016 | 0.1759 | 0.7306 | 0.9074 | 0.0625 ± 0.0032 |
| clean_d3_n100[shared] | 0.9067 | 0.3235 | 0.7408 | 0.9085 | 0.0614 ± 0.0034 |
| clean_d4_n100[shared] | 0.9154 | 0.3732 | 0.7655 | 0.9233 | 0.0681 ± 0.0035 |
| clean_d3_n100_hw7[shared] | 0.8858 | 0.1966 | 0.7321 | 0.8960 | 0.0360 ± 0.0040 |

## prompt, test: 200 events, 41,357 tracks; clean fraction 0.952

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5[prompt] | qat8 | z0 width, tanL width, start radius | none |
| net_ideal_s3000_dist0.5[prompt] | qat8 | z0 width, tanL width, start radius | none |
| net_ideal_s6000_dist0.5[prompt] | qat8 | z0 width, tanL width, 1/R width, φ0 width, start radius | none |
| net_ideal_s1500_dist0.5[shared] | qat8 | z0 width, tanL width, start radius | d0 width, 1/R width |
| net_ideal_s3000_dist0.5[shared] | qat8 | z0 width, tanL width | 1/R width |
| net_ideal_s6000_dist0.5[shared] | qat8 | none | d0 width, 1/R width, φ0 width |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.2799 ± 0.0987 | 0.081 | 1.591 |
| trees, around their d0 estimate[prompt] | d0 | 2.3297 ± 0.0946 | 0.082 | 1.560 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.3058 ± 0.1089 | 0.187 | 1.592 |
| trees[shared] | d0 | 2.3312 ± 0.0662 | 0.069 | 1.488 |
| trees, around their d0 estimate[shared] | d0 | 2.3103 ± 0.0715 | 0.069 | 1.517 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3205 ± 0.0727 | 0.174 | 1.460 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | d0 | 2.3498 ± 0.1040 | 0.068 | 1.433 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | d0 | 2.4141 ± 0.0360 | 0.061 | 1.272 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | d0 | 2.3035 ± 0.0201 | 0.047 | 1.341 |
| net_ideal_s1500_dist0.5[shared]|qat8 | d0 | 2.4583 ± 0.0546 | 0.072 | 1.395 |
| net_ideal_s3000_dist0.5[shared]|qat8 | d0 | 2.3430 ± 0.1834 | 0.074 | 1.371 |
| net_ideal_s6000_dist0.5[shared]|qat8 | d0 | 2.4488 ± 0.0663 | 0.073 | 1.400 |
| trees[prompt] | z0 | 1.3108 ± 0.0109 | 0.883 | 1.898 |
| trees[shared] | z0 | 1.3153 ± 0.0101 | 0.859 | 1.879 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | z0 | 1.2494 ± 0.0112 | 0.804 | 1.851 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | z0 | 1.2191 ± 0.0112 | 0.799 | 1.877 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | z0 | 1.1591 ± 0.0126 | 0.812 | 1.974 |
| net_ideal_s1500_dist0.5[shared]|qat8 | z0 | 1.2776 ± 0.0103 | 0.815 | 1.838 |
| net_ideal_s3000_dist0.5[shared]|qat8 | z0 | 1.2987 ± 0.0095 | 0.809 | 1.802 |
| net_ideal_s6000_dist0.5[shared]|qat8 | z0 | 1.3101 ± 0.0093 | 0.807 | 1.767 |
| trees[prompt] | tanL | 0.8969 ± 0.0178 | 0.774 | 1.838 |
| trees[shared] | tanL | 0.8952 ± 0.0167 | 0.753 | 1.809 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | tanL | 0.8543 ± 0.0164 | 0.708 | 1.769 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | tanL | 0.8337 ± 0.0192 | 0.709 | 1.793 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | tanL | 0.8146 ± 0.0186 | 0.706 | 1.830 |
| net_ideal_s1500_dist0.5[shared]|qat8 | tanL | 0.8640 ± 0.0189 | 0.719 | 1.766 |
| net_ideal_s3000_dist0.5[shared]|qat8 | tanL | 0.8812 ± 0.0160 | 0.678 | 1.648 |
| net_ideal_s6000_dist0.5[shared]|qat8 | tanL | 0.8941 ± 0.0165 | 0.728 | 1.749 |
| trees[prompt] | 1/R | 1.2772 ± 0.0278 | 0.848 | 1.916 |
| trees[shared] | 1/R | 1.2764 ± 0.0272 | 0.816 | 1.876 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | 1/R | 1.2709 ± 0.0269 | 0.806 | 1.880 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | 1/R | 1.2575 ± 0.0239 | 0.789 | 1.891 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | 1/R | 1.1999 ± 0.0387 | 0.788 | 1.954 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 1/R | 1.2902 ± 0.0266 | 0.794 | 1.811 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 1/R | 1.3044 ± 0.0249 | 0.785 | 1.781 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 1/R | 1.3046 ± 0.0246 | 0.774 | 1.770 |
| trees[prompt] | φ0 | 1.4079 ± 0.0359 | 0.735 | 1.866 |
| trees[shared] | φ0 | 1.4221 ± 0.0302 | 0.696 | 1.789 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | φ0 | 1.3920 ± 0.0324 | 0.648 | 1.714 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | φ0 | 1.3982 ± 0.0273 | 0.637 | 1.690 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | φ0 | 1.3473 ± 0.0322 | 0.588 | 1.647 |
| net_ideal_s1500_dist0.5[shared]|qat8 | φ0 | 1.4365 ± 0.0253 | 0.655 | 1.701 |
| net_ideal_s3000_dist0.5[shared]|qat8 | φ0 | 1.4391 ± 0.0283 | 0.667 | 1.712 |
| net_ideal_s6000_dist0.5[shared]|qat8 | φ0 | 1.4490 ± 0.0239 | 0.653 | 1.659 |

| comparison | head | difference |
|---|---|---|
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | d0 | +0.1085 ± 0.0584 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | d0 | -0.0711 ± 0.1710 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | d0 | +0.1453 ± 0.0571 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | +0.0699 ± 0.0568 |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | +0.1342 ± 0.0720 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | +0.0236 ± 0.0855 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1271 ± 0.0232 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.0118 ± 0.1285 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1176 ± 0.0190 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | z0 | +0.0282 ± 0.0052 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | z0 | +0.0796 ± 0.0077 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | z0 | +0.1510 ± 0.0100 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.0614 ± 0.0071 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.0917 ± 0.0076 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.1516 ± 0.0091 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0377 ± 0.0051 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0166 ± 0.0044 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0052 ± 0.0041 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | tanL | +0.0098 ± 0.0080 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | tanL | +0.0475 ± 0.0100 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | tanL | +0.0795 ± 0.0082 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0426 ± 0.0074 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0632 ± 0.0106 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0823 ± 0.0095 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0312 ± 0.0074 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0140 ± 0.0060 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0011 ± 0.0054 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | 1/R | +0.0193 ± 0.0067 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | 1/R | +0.0469 ± 0.0109 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | 1/R | +0.1048 ± 0.0169 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0063 ± 0.0126 |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0197 ± 0.0123 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0774 ± 0.0230 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0138 ± 0.0062 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0280 ± 0.0067 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0282 ± 0.0055 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | φ0 | +0.0444 ± 0.0136 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | φ0 | +0.0409 ± 0.0141 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | φ0 | +0.1017 ± 0.0177 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | -0.0159 ± 0.0149 |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | -0.0097 ± 0.0167 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | -0.0606 ± 0.0191 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0144 ± 0.0098 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0170 ± 0.0102 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0269 ± 0.0099 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.20241 ± 0.00245 |
| trees[shared] | 0.20293 ± 0.00247 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | 0.21215 ± 0.00265 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | 0.21413 ± 0.00271 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | 0.21637 ± 0.00272 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 0.20760 ± 0.00260 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 0.20308 ± 0.00253 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 0.20261 ± 0.00258 |
| net_ideal_s1500_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0097 ± 0.0007 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0117 ± 0.0007 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0140 ± 0.0008 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over trees[shared] | -0.0047 ± 0.0005 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over net_ideal_s1500_dist0.5[prompt]|qat8 | +0.0046 ± 0.0005 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over trees[shared] | -0.0002 ± 0.0005 |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over net_ideal_s3000_dist0.5[prompt]|qat8 | +0.0110 ± 0.0007 * |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over trees[shared] | +0.0003 ± 0.0005 |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over net_ideal_s6000_dist0.5[prompt]|qat8 | +0.0138 ± 0.0007 * |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit (the fit has d0 = 0)):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees[prompt] | +0.3 ± 0.0 * | +2.4 ± 0.2 * | +5.1 ± 0.4 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat[prompt] | +130.8 ± 0.5 * | +188.3 ± 0.3 * | +107.6 ± 0.9 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees s500[prompt] | +10.9 ± 0.1 * | +90.0 ± 3.2 * | +380.3 ± 17.2 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat s500[prompt] | +342.2 ± 1.5 * | +678.6 ± 5.9 * | +503.1 ± 12.5 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees[shared] | +0.3 ± 0.0 * | +2.4 ± 0.2 * | +4.5 ± 0.4 * |
| prompt | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | +0.0 ± 0.1 | -0.6 ± 0.2 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat[shared] | +120.5 ± 0.5 * | +187.6 ± 0.5 * | +103.0 ± 0.9 * |
| prompt | | trees flat[shared] minus trees flat[prompt] | -10.3 ± 0.4 * | -0.7 ± 0.4 | -4.6 ± 0.2 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees s500[shared] | +12.3 ± 0.1 * | +94.8 ± 3.3 * | +343.9 ± 15.0 * |
| prompt | | trees s500[shared] minus trees s500[prompt] | +1.4 ± 0.1 * | +4.8 ± 1.7 * | -36.5 ± 6.3 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat s500[shared] | +331.0 ± 1.4 * | +629.8 ± 3.2 * | +418.9 ± 8.3 * |
| prompt | | trees flat s500[shared] minus trees flat s500[prompt] | -11.2 ± 1.0 * | -48.8 ± 4.4 * | -84.2 ± 7.3 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees[prompt] | -0.4 ± 0.9 | -0.8 ± 3.2 | -1.7 ± 0.6 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat[prompt] | -26.6 ± 12.7 * | -156.1 ± 26.7 * | -48.1 ± 2.8 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees s500[prompt] | +0.9 ± 6.3 | -46.2 ± 41.1 | -9.8 ± 12.8 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat s500[prompt] | +32.5 ± 21.1 | -225.5 ± 56.3 * | -56.0 ± 14.3 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees[shared] | -0.4 ± 0.9 | -1.1 ± 2.7 | -1.3 ± 0.3 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.0 ± 0.3 | -0.3 ± 1.8 | +0.4 ± 0.3 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat[shared] | -27.5 ± 13.0 * | -172.0 ± 27.3 * | -48.0 ± 2.8 * |
| b/c daughters | | trees flat[shared] minus trees flat[prompt] | -0.9 ± 3.9 | -15.9 ± 14.6 | +0.0 ± 0.9 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees s500[shared] | +3.1 ± 7.2 | -20.3 ± 36.9 | -1.1 ± 15.7 |
| b/c daughters | | trees s500[shared] minus trees s500[prompt] | +2.2 ± 4.1 | +26.0 ± 23.4 | +8.7 ± 7.2 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat s500[shared] | +41.3 ± 21.9 | -267.7 ± 55.0 * | -63.8 ± 12.8 * |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[prompt] | +8.8 ± 6.8 | -42.2 ± 35.0 | -7.8 ± 11.0 |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees[prompt] | -40.7 ± 18.0 * | -118.5 ± 33.5 * | -29.8 ± 1.4 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat[prompt] | -184.4 ± 23.6 * | -164.9 ± 41.8 * | -78.5 ± 2.0 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees s500[prompt] | -887.3 ± 103.7 * | -2441.2 ± 204.6 * | -954.3 ± 45.7 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat s500[prompt] | -1064.3 ± 98.9 * | -2369.0 ± 209.6 * | -970.0 ± 40.9 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees[shared] | -41.6 ± 15.1 * | -110.5 ± 35.8 * | -28.8 ± 1.4 * |
| displaced | | trees[shared] minus trees[prompt] | -0.9 ± 10.5 | +8.1 ± 13.5 | +1.0 ± 0.4 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat[shared] | -183.3 ± 25.3 * | -166.5 ± 38.9 * | -73.2 ± 1.9 * |
| displaced | | trees flat[shared] minus trees flat[prompt] | +1.1 ± 11.0 | -1.6 ± 16.7 | +5.3 ± 0.5 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees s500[shared] | -875.0 ± 100.6 * | -2368.1 ± 185.8 * | -882.3 ± 40.1 * |
| displaced | | trees s500[shared] minus trees s500[prompt] | +12.3 ± 26.7 | +73.1 ± 120.1 | +72.0 ± 12.0 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat s500[shared] | -846.2 ± 67.4 * | -1683.9 ± 176.1 * | -686.5 ± 30.4 * |
| displaced | | trees flat s500[shared] minus trees flat s500[prompt] | +218.1 ± 53.4 * | +685.1 ± 160.8 * | +283.6 ± 19.8 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees[prompt] | +0.4 ± 0.1 * | -7.9 ± 8.3 | -10.4 ± 0.5 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat[prompt] | +143.0 ± 0.7 * | -162.8 ± 17.7 * | -24.4 ± 0.8 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees s500[prompt] | +13.8 ± 0.2 * | -23.7 ± 81.0 | -297.3 ± 17.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat s500[prompt] | +370.4 ± 1.7 * | -57.2 ± 87.3 | -276.3 ± 15.0 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees[shared] | +0.4 ± 0.1 * | -7.1 ± 8.2 | -10.1 ± 0.5 * |
| all matched | | trees[shared] minus trees[prompt] | +0.0 ± 0.0 | +0.8 ± 5.5 | +0.3 ± 0.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat[shared] | +134.8 ± 0.7 * | -155.2 ± 18.7 * | -22.8 ± 0.7 * |
| all matched | | trees flat[shared] minus trees flat[prompt] | -8.1 ± 0.4 * | +7.6 ± 8.5 | +1.6 ± 0.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees s500[shared] | +15.0 ± 0.2 * | +31.6 ± 76.0 | -279.0 ± 15.1 * |
| all matched | | trees s500[shared] minus trees s500[prompt] | +1.2 ± 0.1 * | +55.3 ± 29.4 | +18.3 ± 4.4 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat s500[shared] | +359.6 ± 1.9 * | -155.2 ± 64.4 * | -198.0 ± 11.1 * |
| all matched | | trees flat s500[shared] minus trees flat s500[prompt] | -10.8 ± 1.3 * | -98.0 ± 45.4 * | +78.3 ± 7.1 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | trees[prompt] | -84.5 ± 11.4 * | -528.1 ± 78.5 * | -227.5 ± 14.5 * |
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | trees[shared] | -81.0 ± 11.5 * | -506.9 ± 75.4 * | -206.3 ± 21.3 * |
| prompt | | trees[shared] minus trees[prompt] | +3.5 ± 6.4 | +21.1 ± 44.9 | +21.2 ± 12.1 |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | trees[prompt] | -33.9 ± 45.0 | -381.7 ± 432.7 | -113.8 ± 51.3 * |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | trees[shared] | -38.4 ± 48.7 | -636.7 ± 419.7 | -111.1 ± 50.1 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -4.5 ± 20.9 | -255.0 ± 309.7 | +2.7 ± 16.1 |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | trees[prompt] | -276.1 ± 79.6 * | -829.2 ± 527.3 | -388.5 ± 37.2 * |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | trees[shared] | -198.2 ± 72.6 * | -536.2 ± 481.7 | -412.7 ± 86.4 * |
| displaced | | trees[shared] minus trees[prompt] | +77.9 ± 58.2 | +293.0 ± 348.3 | -24.2 ± 71.8 |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | trees[prompt] | -96.5 ± 11.0 * | -561.6 ± 64.0 * | -252.7 ± 14.1 * |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | trees[shared] | -90.4 ± 9.7 * | -515.5 ± 72.6 * | -241.2 ± 25.6 * |
| all matched | | trees[shared] minus trees[prompt] | +6.1 ± 6.5 | +46.0 ± 51.8 | +11.5 ± 17.9 |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | trees[prompt] | -52.3 ± 4.9 * | -84.4 ± 29.0 * | -70.6 ± 5.2 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | trees[shared] | -50.1 ± 4.9 * | -103.8 ± 27.6 * | -64.6 ± 6.2 * |
| prompt | | trees[shared] minus trees[prompt] | +2.2 ± 2.5 | -19.4 ± 19.2 | +6.0 ± 3.1 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | trees[prompt] | -17.5 ± 17.2 | -111.2 ± 109.7 | -22.1 ± 22.3 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | trees[shared] | -14.9 ± 16.0 | -116.2 ± 96.5 | -11.6 ± 19.2 |
| b/c daughters | | trees[shared] minus trees[prompt] | +2.6 ± 7.1 | -5.0 ± 45.6 | +10.5 ± 6.4 |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | trees[prompt] | -107.7 ± 26.2 * | -394.3 ± 133.8 * | -154.0 ± 16.1 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | trees[shared] | -95.1 ± 23.6 * | -250.6 ± 124.1 * | -132.4 ± 23.6 * |
| displaced | | trees[shared] minus trees[prompt] | +12.7 ± 13.1 | +143.7 ± 128.5 | +21.7 ± 18.8 |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | trees[prompt] | -55.3 ± 4.7 * | -155.3 ± 25.7 * | -81.7 ± 5.0 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | trees[shared] | -53.6 ± 4.3 * | -116.5 ± 24.0 * | -73.6 ± 6.4 * |
| all matched | | trees[shared] minus trees[prompt] | +1.7 ± 2.4 | +38.8 ± 18.0 * | +8.1 ± 3.5 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 53.2 / 198.2 / 169.8 | trees[prompt] | -1.2 ± 0.2 * | -5.2 ± 1.8 * | -12.7 ± 1.6 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | trees[shared] | -0.8 ± 0.2 * | -5.9 ± 1.5 * | -10.6 ± 1.2 * |
| prompt | | trees[shared] minus trees[prompt] | +0.4 ± 0.1 * | -0.8 ± 1.0 | +2.1 ± 0.7 * |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | trees[prompt] | -0.4 ± 0.6 | -7.3 ± 7.0 | -0.5 ± 0.7 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | trees[shared] | -0.4 ± 0.6 | -7.5 ± 6.9 | -0.2 ± 1.0 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.0 ± 0.5 | -0.3 ± 4.1 | +0.3 ± 1.0 |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | trees[prompt] | -62.0 ± 6.2 * | -184.0 ± 32.5 * | -68.0 ± 4.8 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | trees[shared] | -53.7 ± 5.6 * | -161.4 ± 28.8 * | -48.1 ± 4.1 * |
| displaced | | trees[shared] minus trees[prompt] | +8.3 ± 3.4 * | +22.6 ± 19.4 | +19.9 ± 2.3 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | trees[prompt] | -2.0 ± 0.2 * | -49.3 ± 4.9 * | -26.5 ± 1.6 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | trees[shared] | -1.9 ± 0.2 * | -35.7 ± 4.2 * | -19.6 ± 1.4 * |
| all matched | | trees[shared] minus trees[prompt] | +0.2 ± 0.1 | +13.6 ± 2.9 * | +6.9 ± 0.8 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 1452.7 / 4515.4 / 4444.8 | trees[prompt] | -1.7 ± 3.4 | +212.2 ± 38.1 * | +438.2 ± 55.6 * |
| prompt (35,833) | 1452.7 / 4515.4 / 4444.8 | trees[shared] | -5.8 ± 3.6 | +147.0 ± 32.5 * | +257.5 ± 39.8 * |
| prompt | | trees[shared] minus trees[prompt] | -4.1 ± 3.0 | -65.2 ± 30.1 * | -180.7 ± 21.7 * |
| b/c daughters (1,474) | 1700.0 / 6133.4 / 2981.0 | trees[prompt] | +14.8 ± 23.2 | -88.6 ± 136.8 | -50.7 ± 36.5 |
| b/c daughters (1,474) | 1700.0 / 6133.4 / 2981.0 | trees[shared] | -4.0 ± 18.0 | +50.2 ± 138.1 | -40.4 ± 32.6 |
| b/c daughters | | trees[shared] minus trees[prompt] | -18.9 ± 18.8 | +138.7 ± 122.6 | +10.3 ± 17.9 |
| displaced (5,028) | 15635.6 / 64228.9 / 29054.8 | trees[prompt] | -3653.2 ± 366.6 * | -9538.7 ± 834.9 * | -4034.5 ± 238.4 * |
| displaced (5,028) | 15635.6 / 64228.9 / 29054.8 | trees[shared] | -3080.4 ± 335.6 * | -5265.0 ± 654.6 * | -2487.5 ± 138.8 * |
| displaced | | trees[shared] minus trees[prompt] | +572.7 ± 155.5 * | +4273.7 ± 713.8 * | +1547.0 ± 122.0 * |
| all matched (40,861) | 1701.6 / 14508.2 / 11009.2 | trees[prompt] | -0.4 ± 4.3 | -1452.4 ± 218.6 * | -1112.7 ± 84.8 * |
| all matched (40,861) | 1701.6 / 14508.2 / 11009.2 | trees[shared] | -3.7 ± 5.5 | -1332.4 ± 203.4 * | -701.8 ± 49.5 * |
| all matched | | trees[shared] minus trees[prompt] | -3.3 ± 3.8 | +120.0 ± 134.7 | +410.9 ± 42.7 * |

**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):

| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100[prompt] | 0.9117 | 0.2044 | 0.7469 | 0.9255 | 0.0726 ± 0.0024 |
| clean_d4_n100[prompt] | 0.9150 | 0.2428 | 0.7519 | 0.9331 | 0.0753 ± 0.0024 |
| clean_d3_n100_hw7[prompt] | 0.8959 | 0.2023 | 0.6956 | 0.9048 | 0.0637 ± 0.0022 |
| clean_d3_n100[shared] | 0.9000 | 0.2338 | 0.7183 | 0.9073 | 0.0649 ± 0.0025 |
| clean_d4_n100[shared] | 0.9085 | 0.2266 | 0.7308 | 0.9236 | 0.0711 ± 0.0025 |
| clean_d3_n100_hw7[shared] | 0.8795 | 0.2202 | 0.6843 | 0.8854 | 0.0385 ± 0.0027 |

## prompt, test_htt: 250 events, 47,077 tracks; clean fraction 0.956

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5[prompt] | qat8 | z0 width, tanL width, 1/R width, φ0 width, start radius | none |
| net_ideal_s3000_dist0.5[prompt] | qat8 | z0 width, tanL width, 1/R width, start radius | none |
| net_ideal_s6000_dist0.5[prompt] | qat8 | d0 width, z0 width, tanL width, 1/R width, φ0 width, start radius | none |
| net_ideal_s1500_dist0.5[shared] | qat8 | z0 width, start radius | d0 width |
| net_ideal_s3000_dist0.5[shared] | qat8 | z0 width | d0 width, 1/R width, φ0 width |
| net_ideal_s6000_dist0.5[shared] | qat8 | none | d0 width, φ0 width, start radius |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4705 ± 0.0499 | 0.076 | 1.353 |
| trees, around their d0 estimate[prompt] | d0 | 2.4689 ± 0.0545 | 0.077 | 1.315 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4847 ± 0.0586 | 0.181 | 1.318 |
| trees[shared] | d0 | 2.4194 ± 0.0492 | 0.065 | 1.317 |
| trees, around their d0 estimate[shared] | d0 | 2.4026 ± 0.0549 | 0.065 | 1.319 |
| trees s500, around their d0 estimate[shared] | d0 | 2.4334 ± 0.0512 | 0.168 | 1.230 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | d0 | 2.4181 ± 0.0739 | 0.063 | 1.253 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | d0 | 2.4678 ± 0.0317 | 0.057 | 1.084 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | d0 | 2.3117 ± 0.0268 | 0.044 | 1.238 |
| net_ideal_s1500_dist0.5[shared]|qat8 | d0 | 2.5790 ± 0.0283 | 0.068 | 1.211 |
| net_ideal_s3000_dist0.5[shared]|qat8 | d0 | 2.5433 ± 0.0527 | 0.069 | 1.187 |
| net_ideal_s6000_dist0.5[shared]|qat8 | d0 | 2.5614 ± 0.0451 | 0.068 | 1.233 |
| trees[prompt] | z0 | 1.2892 ± 0.0123 | 0.887 | 1.902 |
| trees[shared] | z0 | 1.2907 ± 0.0117 | 0.863 | 1.873 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | z0 | 1.2397 ± 0.0113 | 0.802 | 1.842 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | z0 | 1.2101 ± 0.0107 | 0.801 | 1.891 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | z0 | 1.1452 ± 0.0143 | 0.815 | 1.973 |
| net_ideal_s1500_dist0.5[shared]|qat8 | z0 | 1.2568 ± 0.0127 | 0.816 | 1.832 |
| net_ideal_s3000_dist0.5[shared]|qat8 | z0 | 1.2684 ± 0.0119 | 0.812 | 1.808 |
| net_ideal_s6000_dist0.5[shared]|qat8 | z0 | 1.2842 ± 0.0107 | 0.807 | 1.775 |
| trees[prompt] | tanL | 0.8596 ± 0.0149 | 0.778 | 1.859 |
| trees[shared] | tanL | 0.8550 ± 0.0147 | 0.759 | 1.823 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | tanL | 0.8327 ± 0.0131 | 0.715 | 1.775 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | tanL | 0.8119 ± 0.0138 | 0.720 | 1.798 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | tanL | 0.7889 ± 0.0154 | 0.718 | 1.854 |
| net_ideal_s1500_dist0.5[shared]|qat8 | tanL | 0.8451 ± 0.0137 | 0.722 | 1.763 |
| net_ideal_s3000_dist0.5[shared]|qat8 | tanL | 0.8504 ± 0.0128 | 0.681 | 1.651 |
| net_ideal_s6000_dist0.5[shared]|qat8 | tanL | 0.8617 ± 0.0136 | 0.733 | 1.759 |
| trees[prompt] | 1/R | 1.3268 ± 0.0177 | 0.859 | 1.914 |
| trees[shared] | 1/R | 1.3265 ± 0.0118 | 0.831 | 1.865 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | 1/R | 1.3090 ± 0.0135 | 0.824 | 1.892 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | 1/R | 1.2968 ± 0.0122 | 0.807 | 1.899 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | 1/R | 1.2590 ± 0.0152 | 0.808 | 1.957 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 1/R | 1.3255 ± 0.0169 | 0.806 | 1.811 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 1/R | 1.3363 ± 0.0135 | 0.795 | 1.787 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 1/R | 1.3370 ± 0.0149 | 0.792 | 1.764 |
| trees[prompt] | φ0 | 1.4073 ± 0.0266 | 0.735 | 1.824 |
| trees[shared] | φ0 | 1.4038 ± 0.0238 | 0.703 | 1.751 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | φ0 | 1.3728 ± 0.0252 | 0.658 | 1.694 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | φ0 | 1.3882 ± 0.0202 | 0.643 | 1.673 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | φ0 | 1.3372 ± 0.0207 | 0.597 | 1.657 |
| net_ideal_s1500_dist0.5[shared]|qat8 | φ0 | 1.4121 ± 0.0219 | 0.659 | 1.676 |
| net_ideal_s3000_dist0.5[shared]|qat8 | φ0 | 1.4259 ± 0.0196 | 0.670 | 1.680 |
| net_ideal_s6000_dist0.5[shared]|qat8 | φ0 | 1.4382 ± 0.0172 | 0.656 | 1.628 |

| comparison | head | difference |
|---|---|---|
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | d0 | +0.1609 ± 0.0528 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | d0 | +0.0755 ± 0.0340 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | d0 | +0.2497 ± 0.0458 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | -0.0525 ± 0.0440 |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | -0.0028 ± 0.0358 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | d0 | -0.1588 ± 0.0493 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1597 ± 0.0277 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1239 ± 0.0194 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1421 ± 0.0167 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | z0 | +0.0171 ± 0.0055 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | z0 | +0.0583 ± 0.0066 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | z0 | +0.1390 ± 0.0104 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.0495 ± 0.0061 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.0791 ± 0.0069 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | z0 | -0.1440 ± 0.0105 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0339 ± 0.0069 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0223 ± 0.0053 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0064 ± 0.0044 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | tanL | +0.0124 ± 0.0048 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | tanL | +0.0385 ± 0.0060 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | tanL | +0.0728 ± 0.0078 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0268 ± 0.0074 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0476 ± 0.0063 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | tanL | -0.0707 ± 0.0082 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0098 ± 0.0070 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0045 ± 0.0063 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0067 ± 0.0067 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | 1/R | +0.0165 ± 0.0078 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | 1/R | +0.0395 ± 0.0054 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | 1/R | +0.0780 ± 0.0043 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0178 ± 0.0077 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0300 ± 0.0084 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | 1/R | -0.0679 ± 0.0079 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | 1/R | -0.0011 ± 0.0085 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0098 ± 0.0046 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0105 ± 0.0073 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[prompt]|qat8 | φ0 | +0.0393 ± 0.0082 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[prompt]|qat8 | φ0 | +0.0378 ± 0.0094 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[prompt]|qat8 | φ0 | +0.1009 ± 0.0117 * |
| net_ideal_s1500_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | -0.0345 ± 0.0120 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | -0.0192 ± 0.0140 |
| net_ideal_s6000_dist0.5[prompt]|qat8 minus trees[prompt] | φ0 | -0.0701 ± 0.0168 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0083 ± 0.0099 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0221 ± 0.0102 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0344 ± 0.0112 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.17974 ± 0.00219 |
| trees[shared] | 0.18104 ± 0.00213 |
| net_ideal_s1500_dist0.5[prompt]|qat8 | 0.18933 ± 0.00218 |
| net_ideal_s3000_dist0.5[prompt]|qat8 | 0.18988 ± 0.00217 |
| net_ideal_s6000_dist0.5[prompt]|qat8 | 0.19263 ± 0.00227 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 0.18353 ± 0.00218 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 0.18036 ± 0.00213 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 0.17981 ± 0.00217 |
| net_ideal_s1500_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0096 ± 0.0006 * |
| net_ideal_s3000_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0101 ± 0.0006 * |
| net_ideal_s6000_dist0.5[prompt]|qat8 gain over trees[prompt] | -0.0129 ± 0.0007 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over trees[shared] | -0.0025 ± 0.0005 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over net_ideal_s1500_dist0.5[prompt]|qat8 | +0.0058 ± 0.0005 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over trees[shared] | +0.0007 ± 0.0004 |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over net_ideal_s3000_dist0.5[prompt]|qat8 | +0.0095 ± 0.0006 * |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over trees[shared] | +0.0012 ± 0.0004 * |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over net_ideal_s6000_dist0.5[prompt]|qat8 | +0.0128 ± 0.0007 * |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit (the fit has d0 = 0)):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees[prompt] | +0.4 ± 0.0 * | +1.9 ± 0.2 * | +5.3 ± 0.3 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat[prompt] | +131.0 ± 0.5 * | +188.7 ± 0.4 * | +111.1 ± 0.4 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees s500[prompt] | +11.2 ± 0.1 * | +88.4 ± 2.8 * | +355.4 ± 12.3 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat s500[prompt] | +344.5 ± 1.3 * | +680.1 ± 4.2 * | +485.3 ± 8.9 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees[shared] | +0.4 ± 0.0 * | +2.0 ± 0.2 * | +5.0 ± 0.3 * |
| prompt | | trees[shared] minus trees[prompt] | +0.0 ± 0.0 | +0.0 ± 0.1 | -0.3 ± 0.2 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat[shared] | +121.1 ± 0.5 * | +187.5 ± 0.5 * | +106.2 ± 0.4 * |
| prompt | | trees flat[shared] minus trees flat[prompt] | -10.0 ± 0.4 * | -1.2 ± 0.4 * | -4.8 ± 0.1 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees s500[shared] | +12.5 ± 0.1 * | +89.5 ± 2.6 * | +320.6 ± 10.9 * |
| prompt | | trees s500[shared] minus trees s500[prompt] | +1.4 ± 0.1 * | +1.1 ± 1.5 | -34.8 ± 4.8 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat s500[shared] | +330.5 ± 1.2 * | +630.8 ± 3.4 * | +415.5 ± 6.5 * |
| prompt | | trees flat s500[shared] minus trees flat s500[prompt] | -14.0 ± 0.9 * | -49.3 ± 3.9 * | -69.8 ± 6.5 * |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees[prompt] | -0.1 ± 1.2 | -0.7 ± 1.0 | -0.3 ± 0.2 * |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat[prompt] | +38.4 ± 19.0 * | -54.9 ± 62.4 | -10.1 ± 9.2 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees s500[prompt] | +2.7 ± 7.0 | +82.9 ± 53.4 | +1.8 ± 6.1 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat s500[prompt] | +144.0 ± 37.8 * | +221.4 ± 184.3 | +67.9 ± 38.4 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees[shared] | -0.2 ± 0.9 | -0.7 ± 1.5 | -0.3 ± 0.1 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -0.0 ± 0.4 | -0.0 ± 0.7 | +0.0 ± 0.1 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat[shared] | +31.8 ± 17.8 | -65.2 ± 64.3 | -11.2 ± 8.6 |
| b/c daughters | | trees flat[shared] minus trees flat[prompt] | -6.6 ± 7.2 | -10.3 ± 9.7 | -1.2 ± 1.4 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees s500[shared] | +4.7 ± 7.9 | +105.0 ± 115.7 | +82.0 ± 70.8 |
| b/c daughters | | trees s500[shared] minus trees s500[prompt] | +2.0 ± 6.6 | +22.2 ± 94.3 | +80.1 ± 65.7 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat s500[shared] | +163.1 ± 42.9 * | +300.4 ± 183.8 | +86.3 ± 40.2 * |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[prompt] | +19.1 ± 21.5 | +79.0 ± 71.9 | +18.4 ± 13.3 |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees[prompt] | -44.9 ± 21.8 * | -63.6 ± 30.0 * | -37.0 ± 1.4 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat[prompt] | -154.8 ± 22.5 * | -131.2 ± 40.9 * | -88.3 ± 1.8 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees s500[prompt] | -1295.5 ± 93.1 * | -2281.2 ± 224.2 * | -1159.5 ± 39.7 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat s500[prompt] | -1491.0 ± 82.4 * | -2256.5 ± 177.6 * | -1145.1 ± 37.0 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees[shared] | -37.6 ± 18.9 | -55.5 ± 35.1 | -35.6 ± 1.3 * |
| displaced | | trees[shared] minus trees[prompt] | +7.2 ± 13.1 | +8.1 ± 13.6 | +1.4 ± 0.5 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat[shared] | -146.7 ± 23.3 * | -103.5 ± 37.7 * | -81.4 ± 1.7 * |
| displaced | | trees flat[shared] minus trees flat[prompt] | +8.1 ± 10.5 | +27.7 ± 18.0 | +6.9 ± 0.5 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees s500[shared] | -1189.2 ± 89.5 * | -1977.5 ± 212.6 * | -1044.9 ± 32.4 * |
| displaced | | trees s500[shared] minus trees s500[prompt] | +106.3 ± 31.1 * | +303.7 ± 136.4 * | +114.6 ± 14.0 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat s500[shared] | -1202.5 ± 73.7 * | -1471.5 ± 175.0 * | -805.6 ± 26.9 * |
| displaced | | trees flat s500[shared] minus trees flat s500[prompt] | +288.5 ± 62.1 * | +785.0 ± 147.5 * | +339.5 ± 18.7 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees[prompt] | +0.5 ± 0.0 * | -24.4 ± 10.5 * | -11.8 ± 0.4 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat[prompt] | +141.9 ± 0.5 * | -180.7 ± 16.3 * | -25.1 ± 0.6 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees s500[prompt] | +13.4 ± 0.2 * | -142.4 ± 55.4 * | -337.8 ± 13.2 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat s500[prompt] | +373.7 ± 1.5 * | -188.7 ± 61.7 * | -306.6 ± 12.4 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees[shared] | +0.5 ± 0.0 * | -18.3 ± 9.5 | -11.3 ± 0.4 * |
| all matched | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | +6.1 ± 7.2 | +0.4 ± 0.1 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat[shared] | +132.7 ± 0.6 * | -178.9 ± 15.8 * | -23.1 ± 0.6 * |
| all matched | | trees flat[shared] minus trees flat[prompt] | -9.2 ± 0.4 * | +1.8 ± 7.6 | +2.0 ± 0.2 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees s500[shared] | +14.6 ± 0.1 * | -96.1 ± 49.6 | -307.5 ± 10.7 * |
| all matched | | trees s500[shared] minus trees s500[prompt] | +1.2 ± 0.1 * | +46.3 ± 24.0 | +30.3 ± 4.6 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat s500[shared] | +360.6 ± 1.7 * | -296.6 ± 54.2 * | -215.8 ± 9.0 * |
| all matched | | trees flat s500[shared] minus trees flat s500[prompt] | -13.2 ± 1.0 * | -107.9 ± 30.9 * | +90.8 ± 6.3 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | trees[prompt] | -105.1 ± 12.0 * | -446.9 ± 64.0 * | -238.6 ± 12.3 * |
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | trees[shared] | -90.7 ± 11.2 * | -422.6 ± 73.8 * | -231.5 ± 19.5 * |
| prompt | | trees[shared] minus trees[prompt] | +14.4 ± 6.1 * | +24.3 ± 38.0 | +7.1 ± 13.8 |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | trees[prompt] | -99.0 ± 170.5 | -582.2 ± 406.4 | -141.8 ± 70.8 * |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | trees[shared] | -93.8 ± 145.3 | -570.9 ± 372.7 | -152.6 ± 71.1 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +5.2 ± 147.4 | +11.3 ± 166.5 | -10.9 ± 17.9 |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | trees[prompt] | -389.5 ± 79.5 * | -2488.0 ± 696.1 * | -527.7 ± 43.1 * |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | trees[shared] | -292.6 ± 73.7 * | -1976.2 ± 670.9 * | -548.3 ± 80.9 * |
| displaced | | trees[shared] minus trees[prompt] | +96.9 ± 49.2 | +511.8 ± 402.8 | -20.6 ± 67.8 |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | trees[prompt] | -122.0 ± 11.4 * | -476.9 ± 72.8 * | -281.4 ± 11.7 * |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | trees[shared] | -111.1 ± 10.1 * | -456.0 ± 63.3 * | -279.3 ± 20.7 * |
| all matched | | trees[shared] minus trees[prompt] | +10.9 ± 6.7 | +20.8 ± 53.7 | +2.1 ± 15.3 |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | trees[prompt] | -55.5 ± 4.6 * | -115.9 ± 25.4 * | -70.2 ± 4.1 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | trees[shared] | -54.7 ± 5.0 * | -89.7 ± 26.4 * | -66.7 ± 5.6 * |
| prompt | | trees[shared] minus trees[prompt] | +0.8 ± 2.4 | +26.2 ± 16.6 | +3.6 ± 3.7 |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | trees[prompt] | -5.8 ± 55.4 | -194.4 ± 117.7 | -60.0 ± 15.3 * |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | trees[shared] | -4.9 ± 50.6 | -292.5 ± 148.0 | -58.1 ± 16.7 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.9 ± 29.4 | -98.1 ± 50.5 | +1.9 ± 5.1 |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | trees[prompt] | -85.9 ± 23.0 * | -688.1 ± 156.2 * | -208.8 ± 19.0 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | trees[shared] | -106.7 ± 22.4 * | -453.7 ± 153.9 * | -187.4 ± 20.3 * |
| displaced | | trees[shared] minus trees[prompt] | -20.9 ± 15.5 | +234.4 ± 103.8 * | +21.4 ± 13.1 |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | trees[prompt] | -60.4 ± 4.7 * | -119.0 ± 25.0 * | -87.1 ± 4.4 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | trees[shared] | -62.1 ± 4.2 * | -96.6 ± 23.8 * | -81.4 ± 5.6 * |
| all matched | | trees[shared] minus trees[prompt] | -1.7 ± 2.5 | +22.4 ± 15.6 | +5.7 ± 3.4 |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 54.9 / 197.0 / 151.6 | trees[prompt] | -1.0 ± 0.2 * | -5.5 ± 1.2 * | -11.1 ± 1.3 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | trees[shared] | -0.8 ± 0.2 * | -5.3 ± 0.9 * | -9.0 ± 1.0 * |
| prompt | | trees[shared] minus trees[prompt] | +0.2 ± 0.1 | +0.2 ± 1.0 | +2.1 ± 0.6 * |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | trees[prompt] | +2.5 ± 2.9 | -1.2 ± 6.6 | -2.8 ± 2.2 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | trees[shared] | +2.6 ± 3.1 | +0.7 ± 5.7 | -9.8 ± 7.6 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.2 ± 1.6 | +1.9 ± 4.1 | -7.0 ± 5.5 |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | trees[prompt] | -89.3 ± 6.8 * | -274.6 ± 34.4 * | -84.5 ± 5.5 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | trees[shared] | -70.5 ± 6.3 * | -173.2 ± 35.3 * | -59.2 ± 3.2 * |
| displaced | | trees[shared] minus trees[prompt] | +18.8 ± 4.5 * | +101.5 ± 27.4 * | +25.3 ± 3.2 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | trees[prompt] | -2.0 ± 0.2 * | -48.3 ± 3.8 * | -28.7 ± 1.6 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | trees[shared] | -1.6 ± 0.2 * | -36.1 ± 3.0 * | -20.7 ± 1.0 * |
| all matched | | trees[shared] minus trees[prompt] | +0.4 ± 0.1 * | +12.2 ± 2.4 * | +8.0 ± 0.9 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 1505.1 / 4488.5 / 3853.7 | trees[prompt] | +4.2 ± 3.4 | +198.0 ± 30.4 * | +424.1 ± 43.3 * |
| prompt (41,827) | 1505.1 / 4488.5 / 3853.7 | trees[shared] | +1.5 ± 3.1 | +162.4 ± 30.1 * | +266.9 ± 25.8 * |
| prompt | | trees[shared] minus trees[prompt] | -2.7 ± 2.8 | -35.7 ± 21.8 | -157.2 ± 24.2 * |
| b/c daughters (131) | 1124.9 / 4541.2 / 3085.7 | trees[prompt] | +17.6 ± 32.7 | +1182.9 ± 489.9 * | +76.6 ± 67.3 |
| b/c daughters (131) | 1124.9 / 4541.2 / 3085.7 | trees[shared] | +37.9 ± 43.5 | +569.2 ± 256.3 * | +46.8 ± 33.9 |
| b/c daughters | | trees[shared] minus trees[prompt] | +20.3 ± 43.9 | -613.7 ± 240.8 * | -29.8 ± 33.9 |
| displaced (4,757) | 20539.2 / 74854.7 / 33203.2 | trees[prompt] | -4672.4 ± 466.3 * | -10665.0 ± 1170.3 * | -5162.8 ± 187.9 * |
| displaced (4,757) | 20539.2 / 74854.7 / 33203.2 | trees[shared] | -3627.7 ± 408.1 * | -5953.2 ± 791.7 * | -3107.2 ± 95.1 * |
| displaced | | trees[shared] minus trees[prompt] | +1044.7 ± 203.5 * | +4711.8 ± 950.8 * | +2055.7 ± 127.8 * |
| all matched (46,584) | 1732.2 / 15046.9 / 11221.1 | trees[prompt] | +5.9 ± 3.6 | -1595.7 ± 230.6 * | -1386.4 ± 62.6 * |
| all matched (46,584) | 1732.2 / 15046.9 / 11221.1 | trees[shared] | +5.5 ± 3.8 | -1349.4 ± 191.7 * | -841.3 ± 31.7 * |
| all matched | | trees[shared] minus trees[prompt] | -0.3 ± 3.1 | +246.3 ± 129.6 | +545.1 ± 40.3 * |

**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):

| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100[prompt] | 0.9098 | 0.2074 | 0.7527 | 0.9238 | 0.0660 ± 0.0020 |
| clean_d4_n100[prompt] | 0.9147 | 0.2003 | 0.7751 | 0.9290 | 0.0693 ± 0.0020 |
| clean_d3_n100_hw7[prompt] | 0.8950 | 0.1394 | 0.7214 | 0.9073 | 0.0591 ± 0.0018 |
| clean_d3_n100[shared] | 0.8981 | 0.1880 | 0.7194 | 0.9051 | 0.0578 ± 0.0022 |
| clean_d4_n100[shared] | 0.9068 | 0.1958 | 0.7492 | 0.9204 | 0.0638 ± 0.0022 |
| clean_d3_n100_hw7[shared] | 0.8771 | 0.1398 | 0.6934 | 0.8859 | 0.0336 ± 0.0023 |

# Chain: displaced


## displaced, val: 100 events, 7,360 tracks; clean fraction 0.221

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5[displaced] | qat8 | z0 width, start radius | none |
| net_ideal_s3000_dist0.5[displaced] | qat8 | start radius | none |
| net_ideal_s6000_dist0.5[displaced] | qat8 | none | φ0 width |
| net_ideal_s1500_dist0.5[shared] | qat8 | z0 width, tanL width, start radius | d0 width, φ0 width |
| net_ideal_s3000_dist0.5[shared] | qat8 | start radius | d0 width, 1/R width, φ0 width |
| net_ideal_s6000_dist0.5[shared] | qat8 | start radius | d0 width, 1/R width, φ0 width |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6094 ± 0.0857 | 0.906 | 2.036 |
| trees, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees[shared] | d0 | 1.4154 ± 0.0788 | 0.837 | 2.287 |
| trees, around their d0 estimate[shared] | d0 | 1.4216 ± 0.0839 | 0.820 | 2.264 |
| trees s500, around their d0 estimate[shared] | d0 | 1.4676 ± 0.0789 | 0.771 | 2.457 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | d0 | 1.6102 ± 0.0871 | 0.886 | 1.968 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | d0 | 1.6146 ± 0.0868 | 0.862 | 1.940 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | d0 | 1.6222 ± 0.0871 | 0.885 | 1.966 |
| net_ideal_s1500_dist0.5[shared]|qat8 | d0 | 1.5419 ± 0.0853 | 0.799 | 2.009 |
| net_ideal_s3000_dist0.5[shared]|qat8 | d0 | 1.5487 ± 0.0872 | 0.791 | 2.003 |
| net_ideal_s6000_dist0.5[shared]|qat8 | d0 | 1.5679 ± 0.0857 | 0.837 | 2.050 |
| trees[displaced] | z0 | 1.8221 ± 0.0838 | 0.868 | 1.924 |
| trees[shared] | z0 | 1.6968 ± 0.0847 | 0.816 | 1.970 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | z0 | 1.7559 ± 0.0846 | 0.812 | 1.842 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | z0 | 1.7956 ± 0.0880 | 0.796 | 1.805 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | z0 | 1.8032 ± 0.0862 | 0.778 | 1.784 |
| net_ideal_s1500_dist0.5[shared]|qat8 | z0 | 1.6426 ± 0.0802 | 0.799 | 2.056 |
| net_ideal_s3000_dist0.5[shared]|qat8 | z0 | 1.6745 ± 0.0841 | 0.777 | 1.892 |
| net_ideal_s6000_dist0.5[shared]|qat8 | z0 | 1.7066 ± 0.0846 | 0.769 | 1.830 |
| trees[displaced] | tanL | 1.1688 ± 0.0754 | 0.895 | 1.951 |
| trees[shared] | tanL | 1.1205 ± 0.0537 | 0.885 | 1.982 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | tanL | 1.1486 ± 0.0670 | 0.845 | 1.913 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | tanL | 1.1790 ± 0.0677 | 0.825 | 1.808 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | tanL | 1.1828 ± 0.0673 | 0.806 | 1.808 |
| net_ideal_s1500_dist0.5[shared]|qat8 | tanL | 1.0866 ± 0.0521 | 0.818 | 1.894 |
| net_ideal_s3000_dist0.5[shared]|qat8 | tanL | 1.1249 ± 0.0568 | 0.855 | 1.910 |
| net_ideal_s6000_dist0.5[shared]|qat8 | tanL | 1.1282 ± 0.0629 | 0.830 | 1.847 |
| trees[displaced] | 1/R | 0.9120 ± 0.1024 | 0.882 | 2.052 |
| trees[shared] | 1/R | 0.8408 ± 0.0913 | 0.790 | 2.125 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | 1/R | 1.0004 ± 0.0565 | 0.829 | 1.909 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | 1/R | 1.0116 ± 0.0591 | 0.812 | 1.841 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | 1/R | 1.0074 ± 0.0654 | 0.844 | 1.884 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 1/R | 0.9286 ± 0.0645 | 0.716 | 1.792 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 1/R | 0.9347 ± 0.0689 | 0.774 | 1.862 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 1/R | 0.9515 ± 0.0651 | 0.788 | 1.885 |
| trees[displaced] | φ0 | 1.1494 ± 0.0733 | 0.894 | 2.113 |
| trees[shared] | φ0 | 1.0469 ± 0.0683 | 0.847 | 2.428 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | φ0 | 1.1801 ± 0.0701 | 0.858 | 1.963 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | φ0 | 1.1844 ± 0.0692 | 0.856 | 1.988 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | φ0 | 1.1803 ± 0.0713 | 0.876 | 2.062 |
| net_ideal_s1500_dist0.5[shared]|qat8 | φ0 | 1.1394 ± 0.0670 | 0.765 | 2.072 |
| net_ideal_s3000_dist0.5[shared]|qat8 | φ0 | 1.1350 ± 0.0694 | 0.840 | 2.185 |
| net_ideal_s6000_dist0.5[shared]|qat8 | φ0 | 1.1490 ± 0.0713 | 0.858 | 2.182 |

| comparison | head | difference |
|---|---|---|
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | d0 | -0.0683 ± 0.0145 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | d0 | -0.0658 ± 0.0150 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | d0 | -0.0543 ± 0.0142 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | +0.0008 ± 0.0091 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | +0.0052 ± 0.0068 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | +0.0128 ± 0.0082 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1265 ± 0.0283 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1333 ± 0.0309 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1525 ± 0.0290 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | z0 | -0.1133 ± 0.0182 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | z0 | -0.1210 ± 0.0190 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | z0 | -0.0967 ± 0.0120 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | -0.0662 ± 0.0158 * |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | -0.0265 ± 0.0194 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | -0.0189 ± 0.0157 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0542 ± 0.0226 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0222 ± 0.0196 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | z0 | +0.0098 ± 0.0142 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | tanL | -0.0621 ± 0.0288 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | tanL | -0.0541 ± 0.0228 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | tanL | -0.0546 ± 0.0166 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | -0.0202 ± 0.0175 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | +0.0102 ± 0.0140 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | +0.0140 ± 0.0177 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0340 ± 0.0157 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0044 ± 0.0176 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0077 ± 0.0255 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | 1/R | -0.0718 ± 0.0406 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | 1/R | -0.0769 ± 0.0357 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | 1/R | -0.0559 ± 0.0194 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0884 ± 0.0762 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0996 ± 0.0699 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0955 ± 0.0576 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0878 ± 0.0439 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0939 ± 0.0374 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.1107 ± 0.0464 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | φ0 | -0.0407 ± 0.0132 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | φ0 | -0.0494 ± 0.0184 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | φ0 | -0.0314 ± 0.0133 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | +0.0308 ± 0.0155 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | +0.0351 ± 0.0182 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | +0.0310 ± 0.0129 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0926 ± 0.0360 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0882 ± 0.0379 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.1021 ± 0.0344 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37586 ± 0.00985 |
| trees[shared] | 0.38023 ± 0.00919 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | 0.38946 ± 0.01058 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | 0.38963 ± 0.01053 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | 0.38332 ± 0.01045 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 0.40973 ± 0.01195 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 0.39290 ± 0.01108 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 0.38812 ± 0.01034 |
| net_ideal_s1500_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0136 ± 0.0042 * |
| net_ideal_s3000_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0138 ± 0.0043 * |
| net_ideal_s6000_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0075 ± 0.0042 |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over trees[shared] | -0.0295 ± 0.0050 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over net_ideal_s1500_dist0.5[displaced]|qat8 | -0.0203 ± 0.0042 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over trees[shared] | -0.0127 ± 0.0042 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over net_ideal_s3000_dist0.5[displaced]|qat8 | -0.0033 ± 0.0030 |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over trees[shared] | -0.0079 ± 0.0031 * |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over net_ideal_s6000_dist0.5[displaced]|qat8 | -0.0048 ± 0.0029 |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees[displaced] | -2165.1 ± 159.3 * | -1407.3 ± 421.8 * | -885.3 ± 61.5 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat[displaced] | -1394.8 ± 163.9 * | -448.7 ± 464.4 | -506.4 ± 88.9 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees s500[displaced] | -2165.1 ± 159.3 * | -1407.3 ± 421.8 * | -885.3 ± 61.5 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat s500[displaced] | -1394.8 ± 163.9 * | -448.7 ± 464.4 | -506.4 ± 88.9 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees[shared] | -25.7 ± 17.3 | -37.3 ± 25.4 | -8.4 ± 0.9 * |
| prompt | | trees[shared] minus trees[displaced] | +2139.4 ± 159.0 * | +1370.0 ± 418.2 * | +877.0 ± 61.3 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat[shared] | +53.6 ± 31.1 | -43.3 ± 34.5 | +3.9 ± 1.2 * |
| prompt | | trees flat[shared] minus trees flat[displaced] | +1448.4 ± 160.4 * | +405.4 ± 468.4 | +510.4 ± 89.1 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees s500[shared] | -1438.1 ± 159.2 * | -902.9 ± 399.9 * | -519.9 ± 40.9 * |
| prompt | | trees s500[shared] minus trees s500[displaced] | +727.0 ± 134.5 * | +504.4 ± 361.8 | +365.4 ± 44.4 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat s500[shared] | -1514.0 ± 150.5 * | -875.2 ± 381.3 * | -479.0 ± 36.7 * |
| prompt | | trees flat s500[shared] minus trees flat s500[displaced] | -119.2 ± 139.7 | -426.5 ± 534.4 | +27.4 ± 79.7 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees[displaced] | -538.4 ± 654.8 | +1088.2 ± 783.2 | -231.5 ± 147.9 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat[displaced] | -778.1 ± 718.0 | -1900.1 ± 971.6 | -187.0 ± 177.3 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees s500[displaced] | -538.4 ± 654.8 | +1088.2 ± 783.2 | -231.5 ± 147.9 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat s500[displaced] | -778.1 ± 718.0 | -1900.1 ± 971.6 | -187.0 ± 177.3 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees[shared] | +21.8 ± 17.6 | +45.5 ± 19.6 * | +8.1 ± 4.5 |
| b/c daughters | | trees[shared] minus trees[displaced] | +560.2 ± 654.9 | -1042.7 ± 776.9 | +239.5 ± 145.7 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat[shared] | +48.4 ± 39.3 | -17.5 ± 25.9 | -3.0 ± 4.6 |
| b/c daughters | | trees flat[shared] minus trees flat[displaced] | +826.5 ± 723.1 | +1882.6 ± 968.2 | +184.0 ± 178.8 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees s500[shared] | +214.7 ± 310.7 | +1569.9 ± 728.8 * | +136.7 ± 143.8 |
| b/c daughters | | trees s500[shared] minus trees s500[displaced] | +753.2 ± 643.8 | +481.7 ± 669.7 | +368.2 ± 143.9 * |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat s500[shared] | +124.2 ± 489.3 | +671.9 ± 461.5 | +42.1 ± 145.4 |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[displaced] | +902.2 ± 775.4 | +2572.0 ± 1121.3 * | +229.1 ± 218.5 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees[displaced] | -772.1 ± 202.4 * | -575.2 ± 761.4 | -397.4 ± 110.9 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat[displaced] | -322.2 ± 222.1 | -133.9 ± 838.0 | -116.9 ± 114.8 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees s500[displaced] | -772.1 ± 202.4 * | -575.2 ± 761.4 | -397.4 ± 110.9 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat s500[displaced] | -322.2 ± 222.1 | -133.9 ± 838.0 | -116.9 ± 114.8 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees[shared] | -17.1 ± 19.1 | -40.0 ± 29.6 | -4.5 ± 1.5 * |
| displaced | | trees[shared] minus trees[displaced] | +755.0 ± 204.1 * | +535.2 ± 760.1 | +392.9 ± 111.0 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat[shared] | +26.0 ± 33.4 | +9.7 ± 41.0 | -1.6 ± 1.8 |
| displaced | | trees flat[shared] minus trees flat[displaced] | +348.2 ± 221.7 | +143.6 ± 842.3 | +115.3 ± 115.2 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees s500[shared] | -170.0 ± 180.0 | -719.1 ± 621.7 | -240.2 ± 65.4 * |
| displaced | | trees s500[shared] minus trees s500[displaced] | +602.1 ± 163.5 * | -143.9 ± 649.9 | +157.3 ± 75.2 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat s500[shared] | -309.6 ± 173.7 | -370.2 ± 534.9 | -136.0 ± 52.9 * |
| displaced | | trees flat s500[shared] minus trees flat s500[displaced] | +12.6 ± 189.1 | -236.3 ± 903.2 | -19.1 ± 100.4 |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees[displaced] | -2019.2 ± 125.2 * | -951.2 ± 338.6 * | -737.9 ± 52.6 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat[displaced] | -1328.2 ± 129.2 * | -324.1 ± 379.2 | -389.1 ± 69.8 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees s500[displaced] | -2019.2 ± 125.2 * | -951.2 ± 338.6 * | -737.9 ± 52.6 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat s500[displaced] | -1328.2 ± 129.2 * | -324.1 ± 379.2 | -389.1 ± 69.8 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees[shared] | -20.7 ± 16.9 | -22.0 ± 28.1 | -7.2 ± 0.9 * |
| all matched | | trees[shared] minus trees[displaced] | +1998.5 ± 122.3 * | +929.2 ± 333.9 * | +730.7 ± 52.4 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat[shared] | +19.2 ± 22.6 | -43.0 ± 34.5 | +2.3 ± 1.0 * |
| all matched | | trees flat[shared] minus trees flat[displaced] | +1347.4 ± 127.3 * | +281.1 ± 377.1 | +391.4 ± 69.9 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees s500[shared] | -1267.0 ± 115.9 * | -740.2 ± 305.1 * | -436.0 ± 34.6 * |
| all matched | | trees s500[shared] minus trees s500[displaced] | +752.1 ± 98.5 * | +211.0 ± 341.2 | +301.9 ± 38.0 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat s500[shared] | -1323.0 ± 115.3 * | -605.1 ± 292.1 * | -375.9 ± 30.7 * |
| all matched | | trees flat s500[shared] minus trees flat s500[displaced] | +5.2 ± 114.0 | -281.0 ± 448.1 | +13.2 ± 61.8 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 27921.4 / 94919.6 / 42992.1 | trees[displaced] | -11252.5 ± 754.8 * | -29886.8 ± 3136.5 * | -14290.3 ± 749.7 * |
| prompt (2,334) | 27921.4 / 94919.6 / 42992.1 | trees[shared] | -9073.9 ± 691.9 * | -16848.6 ± 2205.7 * | -8194.4 ± 352.6 * |
| prompt | | trees[shared] minus trees[displaced] | +2178.7 ± 474.6 * | +13038.3 ± 2685.4 * | +6095.9 ± 504.7 * |
| b/c daughters (123) | 34747.5 / 102374.1 / 50245.1 | trees[displaced] | -8384.4 ± 5461.3 | -22453.8 ± 14344.6 | -15264.7 ± 4786.7 * |
| b/c daughters (123) | 34747.5 / 102374.1 / 50245.1 | trees[shared] | -5646.7 ± 4955.5 | -9346.3 ± 6402.3 | -8025.4 ± 2103.4 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +2737.7 ± 2446.0 | +13107.4 ± 12834.8 | +7239.3 ± 3160.5 * |
| displaced (1,019) | 16548.5 / 86768.5 / 35378.0 | trees[displaced] | -3710.1 ± 959.0 * | -29101.9 ± 5609.7 * | -9176.1 ± 1682.0 * |
| displaced (1,019) | 16548.5 / 86768.5 / 35378.0 | trees[shared] | -2562.5 ± 807.6 * | -19883.1 ± 4174.3 * | -6001.1 ± 822.1 * |
| displaced | | trees[shared] minus trees[displaced] | +1147.6 ± 671.8 | +9218.8 ± 4146.6 * | +3175.0 ± 1035.7 * |
| all matched (3,353) | 25030.0 / 92037.1 / 40828.6 | trees[displaced] | -9679.2 ± 699.8 * | -28349.1 ± 2409.7 * | -12862.9 ± 737.7 * |
| all matched (3,353) | 25030.0 / 92037.1 / 40828.6 | trees[shared] | -8034.6 ± 554.6 * | -18322.5 ± 2169.4 * | -7584.7 ± 350.9 * |
| all matched | | trees[shared] minus trees[displaced] | +1644.7 ± 395.2 * | +10026.6 ± 2482.8 * | +5278.2 ± 458.7 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | trees[displaced] | -3038.6 ± 164.0 * | -6384.1 ± 558.0 * | -3099.5 ± 136.9 * |
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | trees[shared] | -2378.0 ± 166.0 * | -4155.6 ± 434.9 * | -2128.3 ± 86.7 * |
| prompt | | trees[shared] minus trees[displaced] | +660.6 ± 114.7 * | +2228.5 ± 336.9 * | +971.2 ± 75.9 * |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | trees[displaced] | -2117.7 ± 1415.1 | -6636.2 ± 3492.0 | -3070.2 ± 1159.5 * |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | trees[shared] | -1399.4 ± 1113.5 | -5834.6 ± 2049.9 * | -2148.9 ± 579.4 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +718.3 ± 642.3 | +801.6 ± 2454.6 | +921.4 ± 674.4 |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | trees[displaced] | -638.2 ± 278.3 * | -4217.7 ± 993.5 * | -1771.5 ± 362.2 * |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | trees[shared] | -429.2 ± 244.9 | -3236.5 ± 842.3 * | -1442.7 ± 204.8 * |
| displaced | | trees[shared] minus trees[displaced] | +209.0 ± 137.4 | +981.2 ± 493.2 | +328.8 ± 185.7 |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | trees[displaced] | -2589.6 ± 149.6 * | -6235.4 ± 496.5 * | -2738.8 ± 139.3 * |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | trees[shared] | -2074.4 ± 141.6 * | -4108.3 ± 432.7 * | -1942.3 ± 85.0 * |
| all matched | | trees[shared] minus trees[displaced] | +515.2 ± 93.5 * | +2127.1 ± 270.4 * | +796.5 ± 75.0 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | trees[displaced] | -194.0 ± 13.2 * | -208.0 ± 43.1 * | -113.3 ± 8.1 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | trees[shared] | -153.3 ± 14.1 * | -149.2 ± 39.3 * | -90.5 ± 6.7 * |
| prompt | | trees[shared] minus trees[displaced] | +40.7 ± 8.3 * | +58.9 ± 31.1 | +22.8 ± 3.9 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | trees[displaced] | -117.0 ± 34.5 * | -49.9 ± 64.1 | -78.7 ± 26.0 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | trees[shared] | -83.3 ± 28.4 * | +21.1 ± 53.2 | -34.5 ± 9.9 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +33.8 ± 25.9 | +71.0 ± 36.5 | +44.2 ± 23.0 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | trees[displaced] | -63.8 ± 13.7 * | -134.6 ± 74.8 | -37.3 ± 15.2 * |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | trees[shared] | -31.3 ± 12.1 * | -75.3 ± 64.2 | -21.4 ± 8.6 * |
| displaced | | trees[shared] minus trees[displaced] | +32.5 ± 12.0 * | +59.3 ± 48.6 | +15.9 ± 8.3 |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | trees[displaced] | -156.7 ± 11.2 * | -183.2 ± 36.0 * | -88.7 ± 6.9 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | trees[shared] | -121.3 ± 11.4 * | -135.2 ± 33.3 * | -68.2 ± 5.4 * |
| all matched | | trees[shared] minus trees[displaced] | +35.3 ± 7.3 * | +47.9 ± 28.3 | +20.5 ± 3.6 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 27958.0 / 80167.6 / 40246.4 | trees[displaced] | -9755.2 ± 568.0 * | -6802.4 ± 1560.9 * | -4766.7 ± 319.2 * |
| prompt (2,334) | 27958.0 / 80167.6 / 40246.4 | trees[shared] | -6518.3 ± 556.2 * | -2434.4 ± 1304.8 | -2792.1 ± 214.1 * |
| prompt | | trees[shared] minus trees[displaced] | +3236.9 ± 392.9 * | +4368.0 ± 1283.2 * | +1974.6 ± 202.0 * |
| b/c daughters (123) | 24839.9 / 79459.2 / 36548.9 | trees[displaced] | -4615.7 ± 1984.0 * | +671.5 ± 2870.1 | -1795.2 ± 662.2 * |
| b/c daughters (123) | 24839.9 / 79459.2 / 36548.9 | trees[shared] | -1301.9 ± 1601.3 | -364.8 ± 1347.6 | -321.4 ± 379.2 |
| b/c daughters | | trees[shared] minus trees[displaced] | +3313.8 ± 1703.9 | -1036.3 ± 2540.8 | +1473.7 ± 744.5 |
| displaced (1,019) | 17176.2 / 80833.8 / 38340.9 | trees[displaced] | -3558.5 ± 791.9 * | -4253.6 ± 3409.2 | -2006.4 ± 521.2 * |
| displaced (1,019) | 17176.2 / 80833.8 / 38340.9 | trees[shared] | -1801.6 ± 600.9 * | -1841.6 ± 3062.4 | -903.3 ± 306.3 * |
| displaced | | trees[shared] minus trees[displaced] | +1757.0 ± 627.4 * | +2412.0 ± 2240.8 | +1103.1 ± 319.1 * |
| all matched (3,353) | 25269.3 / 80119.1 / 39677.0 | trees[displaced] | -8374.1 ± 473.6 * | -6132.5 ± 1503.8 * | -3935.4 ± 248.5 * |
| all matched (3,353) | 25269.3 / 80119.1 / 39677.0 | trees[shared] | -5724.6 ± 488.7 * | -2194.4 ± 1127.8 | -2227.8 ± 178.1 * |
| all matched | | trees[shared] minus trees[displaced] | +2649.5 ± 390.4 * | +3938.1 ± 1240.4 * | +1707.6 ± 153.2 * |

**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):

| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100[displaced] | 0.9199 | 0.4321 | 0.7953 | 0.9133 | 0.2506 ± 0.0069 |
| clean_d4_n100[displaced] | 0.9231 | 0.4499 | 0.8119 | 0.9146 | 0.2597 ± 0.0072 |
| clean_d3_n100_hw7[displaced] | 0.8695 | 0.3829 | 0.6792 | 0.8390 | 0.1931 ± 0.0068 |
| clean_d3_n100[shared] | 0.9090 | 0.4075 | 0.7744 | 0.8986 | 0.2294 ± 0.0065 |
| clean_d4_n100[shared] | 0.9182 | 0.4118 | 0.7916 | 0.9152 | 0.2446 ± 0.0066 |
| clean_d3_n100_hw7[shared] | 0.8348 | 0.3583 | 0.6183 | 0.7689 | 0.1328 ± 0.0083 |

## displaced, test: 200 events, 15,378 tracks; clean fraction 0.224

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5[displaced] | qat8 | tanL width, start radius | none |
| net_ideal_s3000_dist0.5[displaced] | qat8 | start radius | 1/R width |
| net_ideal_s6000_dist0.5[displaced] | qat8 | none | 1/R width, φ0 width |
| net_ideal_s1500_dist0.5[shared] | qat8 | z0 width, tanL width, start radius | d0 width, 1/R width, φ0 width |
| net_ideal_s3000_dist0.5[shared] | qat8 | start radius | d0 width, 1/R width, φ0 width |
| net_ideal_s6000_dist0.5[shared] | qat8 | none | d0 width, tanL width, 1/R width, φ0 width |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.8475 ± 0.0708 | 0.902 | 1.983 |
| trees, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees s500, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees[shared] | d0 | 1.6802 ± 0.0688 | 0.813 | 2.259 |
| trees, around their d0 estimate[shared] | d0 | 1.6896 ± 0.0694 | 0.809 | 2.163 |
| trees s500, around their d0 estimate[shared] | d0 | 1.7532 ± 0.0693 | 0.787 | 2.339 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | d0 | 1.8368 ± 0.0713 | 0.864 | 1.910 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | d0 | 1.8455 ± 0.0721 | 0.851 | 1.876 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | d0 | 1.8472 ± 0.0717 | 0.875 | 1.894 |
| net_ideal_s1500_dist0.5[shared]|qat8 | d0 | 1.7699 ± 0.0705 | 0.791 | 1.968 |
| net_ideal_s3000_dist0.5[shared]|qat8 | d0 | 1.7853 ± 0.0701 | 0.782 | 1.900 |
| net_ideal_s6000_dist0.5[shared]|qat8 | d0 | 1.7772 ± 0.0706 | 0.829 | 2.012 |
| trees[displaced] | z0 | 1.9884 ± 0.0741 | 0.895 | 1.919 |
| trees[shared] | z0 | 1.8996 ± 0.0703 | 0.834 | 2.014 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | z0 | 1.9572 ± 0.0708 | 0.832 | 1.806 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | z0 | 2.0053 ± 0.0702 | 0.831 | 1.796 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | z0 | 2.0036 ± 0.0707 | 0.806 | 1.785 |
| net_ideal_s1500_dist0.5[shared]|qat8 | z0 | 1.8581 ± 0.0672 | 0.832 | 2.057 |
| net_ideal_s3000_dist0.5[shared]|qat8 | z0 | 1.8840 ± 0.0691 | 0.790 | 1.906 |
| net_ideal_s6000_dist0.5[shared]|qat8 | z0 | 1.9157 ± 0.0690 | 0.769 | 1.802 |
| trees[displaced] | tanL | 1.4188 ± 0.0542 | 0.911 | 1.883 |
| trees[shared] | tanL | 1.3157 ± 0.0540 | 0.883 | 1.962 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | tanL | 1.3872 ± 0.0535 | 0.868 | 1.803 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | tanL | 1.4206 ± 0.0532 | 0.838 | 1.746 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | tanL | 1.4263 ± 0.0533 | 0.828 | 1.729 |
| net_ideal_s1500_dist0.5[shared]|qat8 | tanL | 1.2806 ± 0.0535 | 0.824 | 1.904 |
| net_ideal_s3000_dist0.5[shared]|qat8 | tanL | 1.3307 ± 0.0535 | 0.862 | 1.879 |
| net_ideal_s6000_dist0.5[shared]|qat8 | tanL | 1.3469 ± 0.0537 | 0.835 | 1.775 |
| trees[displaced] | 1/R | 1.0723 ± 0.0568 | 0.882 | 1.990 |
| trees[shared] | 1/R | 0.9751 ± 0.0591 | 0.792 | 2.121 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | 1/R | 1.1076 ± 0.0495 | 0.825 | 1.840 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | 1/R | 1.1275 ± 0.0476 | 0.815 | 1.777 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | 1/R | 1.1388 ± 0.0482 | 0.847 | 1.839 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 1/R | 1.0403 ± 0.0498 | 0.710 | 1.798 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 1/R | 1.0657 ± 0.0502 | 0.773 | 1.896 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 1/R | 1.0807 ± 0.0481 | 0.791 | 1.892 |
| trees[displaced] | φ0 | 1.3599 ± 0.0552 | 0.899 | 2.045 |
| trees[shared] | φ0 | 1.2563 ± 0.0512 | 0.847 | 2.301 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | φ0 | 1.3664 ± 0.0557 | 0.862 | 1.888 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | φ0 | 1.3756 ± 0.0546 | 0.865 | 1.859 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | φ0 | 1.3745 ± 0.0558 | 0.885 | 1.903 |
| net_ideal_s1500_dist0.5[shared]|qat8 | φ0 | 1.3161 ± 0.0529 | 0.770 | 1.998 |
| net_ideal_s3000_dist0.5[shared]|qat8 | φ0 | 1.3230 ± 0.0527 | 0.836 | 2.097 |
| net_ideal_s6000_dist0.5[shared]|qat8 | φ0 | 1.3209 ± 0.0519 | 0.851 | 2.060 |

| comparison | head | difference |
|---|---|---|
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | d0 | -0.0669 ± 0.0081 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | d0 | -0.0602 ± 0.0093 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | d0 | -0.0700 ± 0.0114 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | -0.0107 ± 0.0065 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | -0.0019 ± 0.0061 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | -0.0003 ± 0.0064 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.0898 ± 0.0146 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.1052 ± 0.0122 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.0970 ± 0.0112 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | z0 | -0.0992 ± 0.0141 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | z0 | -0.1213 ± 0.0140 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | z0 | -0.0879 ± 0.0150 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | -0.0312 ± 0.0205 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | +0.0169 ± 0.0179 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | +0.0152 ± 0.0186 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0415 ± 0.0119 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0156 ± 0.0150 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | z0 | +0.0161 ± 0.0121 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | tanL | -0.1066 ± 0.0116 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | tanL | -0.0898 ± 0.0071 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | tanL | -0.0794 ± 0.0083 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | -0.0316 ± 0.0136 * |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | +0.0017 ± 0.0117 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | +0.0075 ± 0.0128 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0351 ± 0.0097 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0150 ± 0.0102 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0312 ± 0.0080 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | 1/R | -0.0672 ± 0.0138 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | 1/R | -0.0618 ± 0.0143 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | 1/R | -0.0581 ± 0.0143 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0353 ± 0.0222 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0552 ± 0.0257 * |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0665 ± 0.0242 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0652 ± 0.0249 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0906 ± 0.0246 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.1056 ± 0.0241 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | φ0 | -0.0503 ± 0.0101 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | φ0 | -0.0527 ± 0.0083 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | φ0 | -0.0536 ± 0.0108 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | +0.0065 ± 0.0086 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | +0.0158 ± 0.0090 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | +0.0146 ± 0.0066 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0598 ± 0.0121 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0667 ± 0.0100 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0646 ± 0.0097 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37192 ± 0.00719 |
| trees[shared] | 0.38006 ± 0.00704 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | 0.38274 ± 0.00745 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | 0.38309 ± 0.00753 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | 0.37676 ± 0.00745 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 0.39464 ± 0.00780 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 0.38628 ± 0.00747 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 0.37920 ± 0.00738 |
| net_ideal_s1500_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0108 ± 0.0031 * |
| net_ideal_s3000_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0112 ± 0.0029 * |
| net_ideal_s6000_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0048 ± 0.0024 |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over trees[shared] | -0.0146 ± 0.0026 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over net_ideal_s1500_dist0.5[displaced]|qat8 | -0.0119 ± 0.0024 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over trees[shared] | -0.0062 ± 0.0022 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over net_ideal_s3000_dist0.5[displaced]|qat8 | -0.0032 ± 0.0022 |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over trees[shared] | +0.0009 ± 0.0022 |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over net_ideal_s6000_dist0.5[displaced]|qat8 | -0.0024 ± 0.0021 |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees[displaced] | -2091.9 ± 104.9 * | -1969.3 ± 312.4 * | -993.2 ± 42.9 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat[displaced] | -1452.4 ± 134.9 * | -1197.7 ± 360.8 * | -482.3 ± 53.4 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees s500[displaced] | -2091.9 ± 104.9 * | -1969.3 ± 312.4 * | -993.2 ± 42.9 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat s500[displaced] | -1452.4 ± 134.9 * | -1197.7 ± 360.8 * | -482.3 ± 53.4 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees[shared] | -15.5 ± 15.5 | -51.4 ± 26.9 | -8.6 ± 0.8 * |
| prompt | | trees[shared] minus trees[displaced] | +2076.4 ± 106.6 * | +1917.9 ± 308.5 * | +984.6 ± 42.5 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat[shared] | -5.5 ± 19.9 | -11.9 ± 27.2 | +1.6 ± 0.9 |
| prompt | | trees flat[shared] minus trees flat[displaced] | +1446.9 ± 137.2 * | +1185.8 ± 360.8 * | +483.8 ± 53.6 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees s500[shared] | -1199.8 ± 106.3 * | -1057.7 ± 340.1 * | -563.4 ± 32.9 * |
| prompt | | trees s500[shared] minus trees s500[displaced] | +892.1 ± 99.5 * | +911.6 ± 313.1 * | +429.9 ± 28.2 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat s500[shared] | -1276.2 ± 113.4 * | -547.0 ± 238.4 * | -434.0 ± 28.5 * |
| prompt | | trees flat s500[shared] minus trees flat s500[displaced] | +176.2 ± 113.3 | +650.7 ± 326.3 | +48.3 ± 50.7 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees[displaced] | -1270.9 ± 648.1 | +1068.4 ± 1030.4 | -127.6 ± 177.5 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat[displaced] | -1762.2 ± 594.6 * | -373.6 ± 1915.7 | -371.6 ± 237.6 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees s500[displaced] | -1270.9 ± 648.1 | +1068.4 ± 1030.4 | -127.6 ± 177.5 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat s500[displaced] | -1762.2 ± 594.6 * | -373.6 ± 1915.7 | -371.6 ± 237.6 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees[shared] | +25.6 ± 24.5 | -45.9 ± 25.4 | +5.2 ± 2.5 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +1296.5 ± 650.3 | -1114.3 ± 1023.4 | +132.8 ± 176.3 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat[shared] | +49.2 ± 44.1 | -24.1 ± 32.3 | +15.5 ± 4.7 * |
| b/c daughters | | trees flat[shared] minus trees flat[displaced] | +1811.5 ± 593.6 * | +349.5 ± 1913.8 | +387.1 ± 238.3 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees s500[shared] | -936.3 ± 391.5 * | -60.4 ± 626.8 | -82.9 ± 96.2 |
| b/c daughters | | trees s500[shared] minus trees s500[displaced] | +334.6 ± 454.7 | -1128.7 ± 678.2 | +44.7 ± 137.0 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat s500[shared] | -888.1 ± 399.0 * | -347.0 ± 607.8 | -241.9 ± 64.1 * |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[displaced] | +874.1 ± 493.7 | +26.7 ± 1670.6 | +129.7 ± 208.2 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees[displaced] | -1115.3 ± 180.4 * | -1451.8 ± 674.6 * | -452.2 ± 78.3 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat[displaced] | -491.8 ± 176.3 * | -661.5 ± 720.1 | -222.4 ± 96.5 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees s500[displaced] | -1115.3 ± 180.4 * | -1451.8 ± 674.6 * | -452.2 ± 78.3 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat s500[displaced] | -491.8 ± 176.3 * | -661.5 ± 720.1 | -222.4 ± 96.5 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees[shared] | -27.3 ± 20.1 | -20.0 ± 29.3 | -7.2 ± 1.4 * |
| displaced | | trees[shared] minus trees[displaced] | +1088.0 ± 181.6 * | +1431.8 ± 673.6 * | +445.0 ± 77.9 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat[shared] | +24.3 ± 29.1 | -7.2 ± 34.4 | -0.3 ± 1.0 |
| displaced | | trees flat[shared] minus trees flat[displaced] | +516.1 ± 177.9 * | +654.3 ± 724.1 | +222.1 ± 96.5 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees s500[shared] | -562.9 ± 130.0 * | -1338.8 ± 460.4 * | -331.1 ± 41.1 * |
| displaced | | trees s500[shared] minus trees s500[displaced] | +552.4 ± 161.6 * | +113.0 ± 511.9 | +121.2 ± 64.6 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat s500[shared] | -866.9 ± 136.1 * | -588.7 ± 439.4 | -235.9 ± 34.6 * |
| displaced | | trees flat s500[shared] minus trees flat s500[displaced] | -375.1 ± 154.6 * | +72.8 ± 631.1 | -13.5 ± 89.6 |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees[displaced] | -1956.1 ± 98.4 * | -1941.0 ± 303.3 * | -813.3 ± 45.8 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat[displaced] | -1308.2 ± 99.7 * | -1207.3 ± 326.6 * | -396.9 ± 52.0 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees s500[displaced] | -1956.1 ± 98.4 * | -1941.0 ± 303.3 * | -813.3 ± 45.8 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat s500[displaced] | -1308.2 ± 99.7 * | -1207.3 ± 326.6 * | -396.9 ± 52.0 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees[shared] | -30.4 ± 12.2 * | -27.8 ± 25.7 | -8.1 ± 0.7 * |
| all matched | | trees[shared] minus trees[displaced] | +1925.7 ± 98.2 * | +1913.2 ± 303.2 * | +805.2 ± 45.5 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat[shared] | +5.5 ± 17.1 | -43.9 ± 29.4 | +0.9 ± 0.7 |
| all matched | | trees flat[shared] minus trees flat[displaced] | +1313.7 ± 101.6 * | +1163.4 ± 326.2 * | +397.8 ± 52.1 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees s500[shared] | -1134.9 ± 93.8 * | -1169.7 ± 293.7 * | -486.8 ± 29.7 * |
| all matched | | trees s500[shared] minus trees s500[displaced] | +821.2 ± 83.3 * | +771.4 ± 276.3 * | +326.5 ± 31.4 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat s500[shared] | -1218.4 ± 83.4 * | -756.0 ± 216.0 * | -368.9 ± 24.5 * |
| all matched | | trees flat s500[shared] minus trees flat s500[displaced] | +89.8 ± 82.9 | +451.3 ± 284.2 | +28.0 ± 47.0 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 31020.2 / 103280.9 / 45675.9 | trees[displaced] | -13014.3 ± 712.6 * | -35370.7 ± 3383.2 * | -16040.8 ± 776.5 * |
| prompt (4,934) | 31020.2 / 103280.9 / 45675.9 | trees[shared] | -11027.4 ± 580.8 * | -19144.6 ± 2186.7 * | -8752.9 ± 286.0 * |
| prompt | | trees[shared] minus trees[displaced] | +1986.9 ± 491.1 * | +16226.1 ± 1941.9 * | +7287.9 ± 557.3 * |
| b/c daughters (246) | 37960.7 / 99171.4 / 52058.7 | trees[displaced] | -12018.8 ± 4267.1 * | -25345.9 ± 9205.3 * | -16339.4 ± 3419.3 * |
| b/c daughters (246) | 37960.7 / 99171.4 / 52058.7 | trees[shared] | -7362.0 ± 3232.8 * | -19365.0 ± 5693.1 * | -8834.8 ± 1422.5 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +4656.8 ± 2799.6 | +5980.9 ± 6945.7 | +7504.7 ± 2231.1 * |
| displaced (2,077) | 15414.0 / 78369.5 / 38753.5 | trees[displaced] | -1143.3 ± 804.0 | -13703.6 ± 4065.1 * | -7274.0 ± 1123.8 * |
| displaced (2,077) | 15414.0 / 78369.5 / 38753.5 | trees[shared] | -2372.5 ± 677.9 * | -8389.0 ± 3147.0 * | -4870.4 ± 509.5 * |
| displaced | | trees[shared] minus trees[displaced] | -1229.2 ± 613.5 * | +5314.6 ± 1850.1 * | +2403.6 ± 708.6 * |
| all matched (7,011) | 26489.8 / 96647.2 / 43739.5 | trees[displaced] | -9715.9 ± 652.8 * | -29695.1 ± 2316.3 * | -13546.3 ± 687.5 * |
| all matched (7,011) | 26489.8 / 96647.2 / 43739.5 | trees[shared] | -8737.0 ± 559.5 * | -17121.3 ± 1330.7 * | -7690.4 ± 273.6 * |
| all matched | | trees[shared] minus trees[displaced] | +978.9 ± 350.8 * | +12573.8 ± 1614.0 * | +5855.9 ± 475.0 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 7828.0 / 20845.4 / 9620.5 | trees[displaced] | -3457.3 ± 166.0 * | -7112.3 ± 453.3 * | -3394.6 ± 133.7 * |
| prompt (4,934) | 7828.0 / 20845.4 / 9620.5 | trees[shared] | -2677.6 ± 138.7 * | -4892.4 ± 346.2 * | -2273.3 ± 69.6 * |
| prompt | | trees[shared] minus trees[displaced] | +779.7 ± 85.0 * | +2219.9 ± 284.6 * | +1121.3 ± 80.9 * |
| b/c daughters (246) | 8096.3 / 19836.8 / 11111.9 | trees[displaced] | -3189.8 ± 886.8 * | -6142.2 ± 1780.0 * | -3150.9 ± 533.7 * |
| b/c daughters (246) | 8096.3 / 19836.8 / 11111.9 | trees[shared] | -1587.4 ± 673.8 * | -6289.7 ± 1475.6 * | -2305.2 ± 379.7 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +1602.4 ± 423.4 * | -147.6 ± 1431.8 | +845.7 ± 247.2 * |
| displaced (2,077) | 3343.9 / 15833.8 / 7668.7 | trees[displaced] | -235.6 ± 172.4 | -3665.0 ± 704.6 * | -1395.5 ± 228.6 * |
| displaced (2,077) | 3343.9 / 15833.8 / 7668.7 | trees[shared] | -409.5 ± 150.5 * | -2988.1 ± 541.6 * | -1160.0 ± 143.9 * |
| displaced | | trees[shared] minus trees[displaced] | -173.8 ± 117.2 | +677.0 ± 416.0 | +235.5 ± 110.6 * |
| all matched (7,011) | 6781.1 / 19943.5 / 9086.1 | trees[displaced] | -2790.7 ± 159.3 * | -6480.3 ± 477.7 * | -2846.1 ± 128.9 * |
| all matched (7,011) | 6781.1 / 19943.5 / 9086.1 | trees[shared] | -2300.5 ± 129.0 * | -4688.3 ± 358.3 * | -1976.9 ± 72.1 * |
| all matched | | trees[shared] minus trees[displaced] | +490.3 ± 75.8 * | +1792.0 ± 243.6 * | +869.2 ± 72.1 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | trees[displaced] | -213.5 ± 8.4 * | -125.4 ± 23.3 * | -110.4 ± 6.7 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | trees[shared] | -151.6 ± 9.6 * | -98.3 ± 25.0 * | -82.5 ± 6.2 * |
| prompt | | trees[shared] minus trees[displaced] | +61.9 ± 6.1 * | +27.1 ± 16.6 | +28.0 ± 3.4 * |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | trees[displaced] | -229.7 ± 45.9 * | -165.3 ± 129.7 | -89.4 ± 18.9 * |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | trees[shared] | -158.7 ± 42.0 * | -58.5 ± 90.3 | -50.4 ± 14.7 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +71.0 ± 33.6 * | +106.9 ± 86.0 | +39.0 ± 10.9 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | trees[displaced] | -71.6 ± 12.9 * | -123.5 ± 52.5 * | -32.5 ± 7.0 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | trees[shared] | -48.6 ± 12.1 * | -59.7 ± 47.4 | -22.8 ± 4.2 * |
| displaced | | trees[shared] minus trees[displaced] | +23.0 ± 10.2 * | +63.7 ± 46.7 | +9.6 ± 5.1 |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | trees[displaced] | -184.1 ± 7.8 * | -132.7 ± 24.6 * | -85.7 ± 6.1 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | trees[shared] | -133.7 ± 8.0 * | -94.5 ± 22.7 * | -63.8 ± 5.1 * |
| all matched | | trees[shared] minus trees[displaced] | +50.4 ± 5.6 * | +38.2 ± 18.4 * | +22.0 ± 3.0 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 28528.5 / 86530.2 / 42554.3 | trees[displaced] | -10289.7 ± 410.7 * | -7713.0 ± 1111.7 * | -4926.9 ± 258.2 * |
| prompt (4,934) | 28528.5 / 86530.2 / 42554.3 | trees[shared] | -6031.7 ± 416.8 * | -1732.0 ± 804.3 * | -2500.8 ± 183.5 * |
| prompt | | trees[shared] minus trees[displaced] | +4258.0 ± 313.0 * | +5981.1 ± 1126.6 * | +2426.0 ± 122.2 * |
| b/c daughters (246) | 26913.4 / 76332.0 / 35736.9 | trees[displaced] | -8312.9 ± 2177.8 * | +1287.6 ± 4437.1 | -1758.4 ± 968.8 |
| b/c daughters (246) | 26913.4 / 76332.0 / 35736.9 | trees[shared] | -6881.8 ± 1690.7 * | -1646.0 ± 1737.6 | -1149.1 ± 467.3 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +1431.1 ± 1717.0 | -2933.6 ± 4432.2 | +609.3 ± 728.7 |
| displaced (2,077) | 16100.1 / 78186.3 / 43213.1 | trees[displaced] | -3675.6 ± 592.6 * | -2661.8 ± 2490.5 | -2075.3 ± 273.3 * |
| displaced (2,077) | 16100.1 / 78186.3 / 43213.1 | trees[shared] | -2553.5 ± 539.2 * | -457.8 ± 1574.3 | -1050.8 ± 132.7 * |
| displaced | | trees[shared] minus trees[displaced] | +1122.1 ± 449.6 * | +2204.0 ± 2765.0 | +1024.5 ± 236.6 * |
| all matched (7,011) | 25780.0 / 84921.6 / 42750.5 | trees[displaced] | -9105.3 ± 345.7 * | -6764.5 ± 907.3 * | -4049.9 ± 220.0 * |
| all matched (7,011) | 25780.0 / 84921.6 / 42750.5 | trees[shared] | -5485.6 ± 309.4 * | -1960.8 ± 773.0 * | -2060.9 ± 149.1 * |
| all matched | | trees[shared] minus trees[displaced] | +3619.7 ± 249.2 * | +4803.7 ± 1030.6 * | +1989.0 ± 121.7 * |

**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):

| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100[displaced] | 0.9137 | 0.4171 | 0.7620 | 0.9132 | 0.2415 ± 0.0046 |
| clean_d4_n100[displaced] | 0.9183 | 0.4343 | 0.7797 | 0.9213 | 0.2517 ± 0.0047 |
| clean_d3_n100_hw7[displaced] | 0.8509 | 0.3576 | 0.6392 | 0.8183 | 0.1774 ± 0.0044 |
| clean_d3_n100[shared] | 0.9042 | 0.3974 | 0.7379 | 0.8972 | 0.2216 ± 0.0046 |
| clean_d4_n100[shared] | 0.9135 | 0.4238 | 0.7652 | 0.9120 | 0.2372 ± 0.0047 |
| clean_d3_n100_hw7[shared] | 0.8172 | 0.3419 | 0.5832 | 0.7475 | 0.1222 ± 0.0059 |

## displaced, test_htt: 250 events, 15,507 tracks; clean fraction 0.253

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_ideal_s1500_dist0.5[displaced] | qat8 | z0 width, tanL width, start radius | none |
| net_ideal_s3000_dist0.5[displaced] | qat8 | start radius | 1/R width |
| net_ideal_s6000_dist0.5[displaced] | qat8 | none | none |
| net_ideal_s1500_dist0.5[shared] | qat8 | z0 width, tanL width, start radius | d0 width, φ0 width |
| net_ideal_s3000_dist0.5[shared] | qat8 | z0 width, start radius | d0 width, 1/R width, φ0 width |
| net_ideal_s6000_dist0.5[shared] | qat8 | none | d0 width, tanL width, φ0 width |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6146 ± 0.0597 | 0.903 | 1.928 |
| trees, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees[shared] | d0 | 1.4704 ± 0.0619 | 0.807 | 2.093 |
| trees, around their d0 estimate[shared] | d0 | 1.4717 ± 0.0620 | 0.804 | 2.094 |
| trees s500, around their d0 estimate[shared] | d0 | 1.5423 ± 0.0623 | 0.765 | 2.241 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | d0 | 1.6042 ± 0.0597 | 0.863 | 1.845 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | d0 | 1.6120 ± 0.0601 | 0.844 | 1.826 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | d0 | 1.6167 ± 0.0596 | 0.861 | 1.851 |
| net_ideal_s1500_dist0.5[shared]|qat8 | d0 | 1.5463 ± 0.0599 | 0.777 | 1.888 |
| net_ideal_s3000_dist0.5[shared]|qat8 | d0 | 1.5298 ± 0.0624 | 0.778 | 1.841 |
| net_ideal_s6000_dist0.5[shared]|qat8 | d0 | 1.5561 ± 0.0617 | 0.822 | 1.925 |
| trees[displaced] | z0 | 1.7467 ± 0.0591 | 0.896 | 1.895 |
| trees[shared] | z0 | 1.6965 ± 0.0487 | 0.838 | 1.953 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | z0 | 1.6627 ± 0.0766 | 0.839 | 1.827 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | z0 | 1.7365 ± 0.0624 | 0.830 | 1.818 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | z0 | 1.7779 ± 0.0511 | 0.811 | 1.757 |
| net_ideal_s1500_dist0.5[shared]|qat8 | z0 | 1.6014 ± 0.0516 | 0.817 | 2.019 |
| net_ideal_s3000_dist0.5[shared]|qat8 | z0 | 1.6146 ± 0.0574 | 0.785 | 1.882 |
| net_ideal_s6000_dist0.5[shared]|qat8 | z0 | 1.6877 ± 0.0486 | 0.787 | 1.805 |
| trees[displaced] | tanL | 1.2183 ± 0.0414 | 0.914 | 1.905 |
| trees[shared] | tanL | 1.1431 ± 0.0362 | 0.884 | 1.950 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | tanL | 1.1697 ± 0.0443 | 0.873 | 1.833 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | tanL | 1.2212 ± 0.0400 | 0.849 | 1.792 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | tanL | 1.2358 ± 0.0392 | 0.836 | 1.751 |
| net_ideal_s1500_dist0.5[shared]|qat8 | tanL | 1.1032 ± 0.0368 | 0.832 | 1.862 |
| net_ideal_s3000_dist0.5[shared]|qat8 | tanL | 1.1429 ± 0.0376 | 0.861 | 1.856 |
| net_ideal_s6000_dist0.5[shared]|qat8 | tanL | 1.1691 ± 0.0375 | 0.844 | 1.792 |
| trees[displaced] | 1/R | 0.8946 ± 0.0811 | 0.867 | 1.941 |
| trees[shared] | 1/R | 0.8873 ± 0.0607 | 0.776 | 1.992 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | 1/R | 0.9541 ± 0.0650 | 0.810 | 1.798 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | 1/R | 0.9686 ± 0.0584 | 0.800 | 1.727 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | 1/R | 0.9675 ± 0.0665 | 0.839 | 1.815 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 1/R | 0.8998 ± 0.0517 | 0.702 | 1.714 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 1/R | 0.9295 ± 0.0528 | 0.760 | 1.827 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 1/R | 0.9245 ± 0.0604 | 0.764 | 1.881 |
| trees[displaced] | φ0 | 1.2274 ± 0.0495 | 0.886 | 1.939 |
| trees[shared] | φ0 | 1.1292 ± 0.0471 | 0.831 | 2.181 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | φ0 | 1.2093 ± 0.0480 | 0.850 | 1.841 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | φ0 | 1.2271 ± 0.0486 | 0.845 | 1.797 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | φ0 | 1.2278 ± 0.0484 | 0.863 | 1.857 |
| net_ideal_s1500_dist0.5[shared]|qat8 | φ0 | 1.1603 ± 0.0474 | 0.755 | 1.887 |
| net_ideal_s3000_dist0.5[shared]|qat8 | φ0 | 1.1640 ± 0.0480 | 0.822 | 2.022 |
| net_ideal_s6000_dist0.5[shared]|qat8 | φ0 | 1.1775 ± 0.0478 | 0.825 | 2.002 |

| comparison | head | difference |
|---|---|---|
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | d0 | -0.0580 ± 0.0095 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | d0 | -0.0822 ± 0.0167 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | d0 | -0.0607 ± 0.0139 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | -0.0104 ± 0.0075 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | -0.0026 ± 0.0068 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | d0 | +0.0021 ± 0.0072 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.0759 ± 0.0149 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.0595 ± 0.0158 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | d0 | +0.0857 ± 0.0158 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | z0 | -0.0613 ± 0.0450 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | z0 | -0.1219 ± 0.0140 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | z0 | -0.0902 ± 0.0114 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | -0.0840 ± 0.0325 * |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | -0.0102 ± 0.0166 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | z0 | +0.0313 ± 0.0188 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0951 ± 0.0183 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0819 ± 0.0310 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | z0 | -0.0088 ± 0.0116 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | tanL | -0.0665 ± 0.0198 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | tanL | -0.0783 ± 0.0124 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | tanL | -0.0667 ± 0.0147 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | -0.0485 ± 0.0144 * |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | +0.0029 ± 0.0129 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | tanL | +0.0175 ± 0.0126 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0399 ± 0.0088 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | tanL | -0.0003 ± 0.0104 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | tanL | +0.0259 ± 0.0083 * |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | 1/R | -0.0543 ± 0.0292 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | 1/R | -0.0391 ± 0.0251 |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | 1/R | -0.0430 ± 0.0257 |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0596 ± 0.0568 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0740 ± 0.0362 * |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | 1/R | +0.0730 ± 0.0482 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0125 ± 0.0235 |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0422 ± 0.0196 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | 1/R | +0.0372 ± 0.0208 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus net_ideal_s1500_dist0.5[displaced]|qat8 | φ0 | -0.0490 ± 0.0106 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus net_ideal_s3000_dist0.5[displaced]|qat8 | φ0 | -0.0630 ± 0.0124 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus net_ideal_s6000_dist0.5[displaced]|qat8 | φ0 | -0.0502 ± 0.0085 * |
| net_ideal_s1500_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | -0.0181 ± 0.0109 |
| net_ideal_s3000_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | -0.0003 ± 0.0109 |
| net_ideal_s6000_dist0.5[displaced]|qat8 minus trees[displaced] | φ0 | +0.0003 ± 0.0087 |
| net_ideal_s1500_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0312 ± 0.0108 * |
| net_ideal_s3000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0349 ± 0.0140 * |
| net_ideal_s6000_dist0.5[shared]|qat8 minus trees[shared] | φ0 | +0.0483 ± 0.0115 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.34478 ± 0.00575 |
| trees[shared] | 0.35122 ± 0.00553 |
| net_ideal_s1500_dist0.5[displaced]|qat8 | 0.35158 ± 0.00589 |
| net_ideal_s3000_dist0.5[displaced]|qat8 | 0.35185 ± 0.00566 |
| net_ideal_s6000_dist0.5[displaced]|qat8 | 0.34700 ± 0.00589 |
| net_ideal_s1500_dist0.5[shared]|qat8 | 0.36383 ± 0.00582 |
| net_ideal_s3000_dist0.5[shared]|qat8 | 0.35894 ± 0.00560 |
| net_ideal_s6000_dist0.5[shared]|qat8 | 0.35098 ± 0.00542 |
| net_ideal_s1500_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0068 ± 0.0025 * |
| net_ideal_s3000_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0071 ± 0.0020 * |
| net_ideal_s6000_dist0.5[displaced]|qat8 gain over trees[displaced] | -0.0022 ± 0.0020 |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over trees[shared] | -0.0126 ± 0.0023 * |
| net_ideal_s1500_dist0.5[shared]|qat8 gain over net_ideal_s1500_dist0.5[displaced]|qat8 | -0.0122 ± 0.0021 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over trees[shared] | -0.0077 ± 0.0021 * |
| net_ideal_s3000_dist0.5[shared]|qat8 gain over net_ideal_s3000_dist0.5[displaced]|qat8 | -0.0071 ± 0.0019 * |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over trees[shared] | +0.0002 ± 0.0021 |
| net_ideal_s6000_dist0.5[shared]|qat8 gain over net_ideal_s6000_dist0.5[displaced]|qat8 | -0.0040 ± 0.0022 |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees[displaced] | -2161.1 ± 102.2 * | -1397.2 ± 282.0 * | -955.4 ± 43.5 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat[displaced] | -1417.6 ± 104.8 * | -512.2 ± 345.0 | -438.1 ± 56.5 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees s500[displaced] | -2161.1 ± 102.2 * | -1397.2 ± 282.0 * | -955.4 ± 43.5 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat s500[displaced] | -1417.6 ± 104.8 * | -512.2 ± 345.0 | -438.1 ± 56.5 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees[shared] | -14.3 ± 15.3 | +3.3 ± 32.6 | -7.6 ± 0.6 * |
| prompt | | trees[shared] minus trees[displaced] | +2146.8 ± 101.2 * | +1400.5 ± 279.1 * | +947.8 ± 43.3 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat[shared] | +25.5 ± 19.5 | -10.8 ± 33.0 | +5.0 ± 0.9 * |
| prompt | | trees flat[shared] minus trees flat[displaced] | +1443.1 ± 107.7 * | +501.4 ± 347.5 | +443.2 ± 56.6 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees s500[shared] | -1194.3 ± 93.7 * | -637.1 ± 224.9 * | -503.5 ± 31.6 * |
| prompt | | trees s500[shared] minus trees s500[displaced] | +966.8 ± 78.8 * | +760.1 ± 236.6 * | +451.9 ± 25.7 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat s500[shared] | -1302.3 ± 86.8 * | -494.8 ± 219.3 * | -458.1 ± 26.9 * |
| prompt | | trees flat s500[shared] minus trees flat s500[displaced] | +115.3 ± 78.6 | +17.5 ± 338.4 | -19.9 ± 45.8 |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees[displaced] | -921.6 ± 169.7 * | -1464.7 ± 689.4 * | -687.7 ± 74.3 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat[displaced] | -218.3 ± 174.3 | -822.7 ± 641.9 | -310.6 ± 119.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees s500[displaced] | -921.6 ± 169.7 * | -1464.7 ± 689.4 * | -687.7 ± 74.3 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat s500[displaced] | -218.3 ± 174.3 | -822.7 ± 641.9 | -310.6 ± 119.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees[shared] | -59.4 ± 20.1 * | -23.4 ± 30.3 | -10.8 ± 1.0 * |
| displaced | | trees[shared] minus trees[displaced] | +862.1 ± 165.1 * | +1441.3 ± 688.1 * | +676.9 ± 73.9 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat[shared] | -2.8 ± 23.7 | -39.2 ± 36.5 | -1.2 ± 1.4 |
| displaced | | trees flat[shared] minus trees flat[displaced] | +215.4 ± 174.0 | +783.5 ± 643.8 | +309.4 ± 119.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees s500[shared] | -741.5 ± 149.4 * | -934.0 ± 610.2 | -514.4 ± 42.5 * |
| displaced | | trees s500[shared] minus trees s500[displaced] | +180.1 ± 112.5 | +530.8 ± 461.9 | +173.3 ± 53.0 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat s500[shared] | -607.6 ± 140.6 * | -598.5 ± 499.4 | -303.8 ± 34.3 * |
| displaced | | trees flat s500[shared] minus trees flat s500[displaced] | -389.3 ± 123.3 * | +224.2 ± 556.2 | +6.8 ± 123.0 |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees[displaced] | -1949.8 ± 92.5 * | -1336.5 ± 242.5 * | -880.0 ± 38.9 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat[displaced] | -1140.4 ± 87.6 * | -501.8 ± 278.0 | -402.6 ± 55.9 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees s500[displaced] | -1949.8 ± 92.5 * | -1336.5 ± 242.5 * | -880.0 ± 38.9 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat s500[displaced] | -1140.4 ± 87.6 * | -501.8 ± 278.0 | -402.6 ± 55.9 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees[shared] | -9.1 ± 14.9 | -54.8 ± 26.5 * | -8.5 ± 0.6 * |
| all matched | | trees[shared] minus trees[displaced] | +1940.7 ± 93.8 * | +1281.7 ± 241.5 * | +871.5 ± 38.6 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat[shared] | +12.3 ± 16.1 | +4.1 ± 32.9 | +3.3 ± 0.7 * |
| all matched | | trees flat[shared] minus trees flat[displaced] | +1152.7 ± 86.5 * | +505.9 ± 279.1 | +405.9 ± 55.9 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees s500[shared] | -1108.2 ± 82.8 * | -700.3 ± 193.1 * | -506.1 ± 27.3 * |
| all matched | | trees s500[shared] minus trees s500[displaced] | +841.6 ± 65.5 * | +636.2 ± 210.0 * | +374.0 ± 23.4 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat s500[shared] | -1110.2 ± 75.2 * | -448.2 ± 193.4 * | -415.1 ± 22.7 * |
| all matched | | trees flat s500[shared] minus trees flat s500[displaced] | +30.2 ± 68.0 | +53.6 ± 269.5 | -12.5 ± 49.9 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 28424.9 / 92538.4 / 41620.0 | trees[displaced] | -12007.4 ± 497.8 * | -28667.2 ± 1834.9 * | -13673.2 ± 506.2 * |
| prompt (5,740) | 28424.9 / 92538.4 / 41620.0 | trees[shared] | -9660.3 ± 437.7 * | -16857.9 ± 1320.2 * | -7941.1 ± 248.6 * |
| prompt | | trees[shared] minus trees[displaced] | +2347.1 ± 347.2 * | +11809.3 ± 1305.3 * | +5732.1 ± 334.1 * |
| displaced (1,983) | 15585.5 / 80878.6 / 36208.5 | trees[displaced] | -1989.3 ± 722.2 * | -19535.3 ± 3813.6 * | -8712.2 ± 1009.8 * |
| displaced (1,983) | 15585.5 / 80878.6 / 36208.5 | trees[shared] | -3112.0 ± 585.9 * | -11115.5 ± 2753.3 * | -5687.9 ± 524.4 * |
| displaced | | trees[shared] minus trees[displaced] | -1122.7 ± 572.1 | +8419.7 ± 2151.4 * | +3024.4 ± 592.5 * |
| all matched (7,723) | 25557.6 / 90751.4 / 40299.9 | trees[displaced] | -9923.1 ± 429.2 * | -27574.5 ± 1745.5 * | -12468.1 ± 493.0 * |
| all matched (7,723) | 25557.6 / 90751.4 / 40299.9 | trees[shared] | -8409.3 ± 379.8 * | -16559.4 ± 1314.4 * | -7403.0 ± 244.1 * |
| all matched | | trees[shared] minus trees[displaced] | +1513.8 ± 309.3 * | +11015.1 ± 1157.9 * | +5065.1 ± 301.4 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | trees[displaced] | -3379.0 ± 129.8 * | -5532.4 ± 370.4 * | -2927.4 ± 101.2 * |
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | trees[shared] | -2689.9 ± 106.0 * | -3845.2 ± 331.0 * | -2116.3 ± 67.6 * |
| prompt | | trees[shared] minus trees[displaced] | +689.1 ± 74.3 * | +1687.2 ± 221.5 * | +811.1 ± 52.6 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | trees[displaced] | -358.5 ± 171.8 * | -4602.2 ± 781.0 * | -1845.8 ± 211.6 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | trees[shared] | -438.7 ± 133.7 * | -3524.3 ± 571.3 * | -1498.4 ± 148.6 * |
| displaced | | trees[shared] minus trees[displaced] | -80.1 ± 117.8 | +1078.0 ± 493.9 * | +347.4 ± 109.2 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | trees[displaced] | -2829.4 ± 103.4 * | -5338.9 ± 303.8 * | -2678.9 ± 96.1 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | trees[shared] | -2405.8 ± 89.5 * | -3874.1 ± 273.1 * | -1974.0 ± 65.8 * |
| all matched | | trees[shared] minus trees[displaced] | +423.6 ± 66.7 * | +1464.8 ± 182.2 * | +704.8 ± 47.2 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | trees[displaced] | -200.9 ± 8.7 * | -217.4 ± 27.0 * | -117.1 ± 6.6 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | trees[shared] | -139.8 ± 8.4 * | -166.5 ± 25.6 * | -91.1 ± 4.5 * |
| prompt | | trees[shared] minus trees[displaced] | +61.1 ± 5.8 * | +50.9 ± 19.7 * | +26.0 ± 3.1 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | trees[displaced] | -56.4 ± 10.3 * | -104.8 ± 70.2 | -43.1 ± 8.0 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | trees[shared] | -38.8 ± 9.8 * | -74.2 ± 60.7 | -32.8 ± 5.7 * |
| displaced | | trees[shared] minus trees[displaced] | +17.6 ± 8.6 * | +30.6 ± 38.2 | +10.3 ± 4.3 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | trees[displaced] | -175.7 ± 7.5 * | -196.6 ± 26.2 * | -97.4 ± 5.3 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | trees[shared] | -126.5 ± 6.8 * | -164.7 ± 24.4 * | -75.7 ± 3.7 * |
| all matched | | trees[shared] minus trees[displaced] | +49.2 ± 4.6 * | +31.9 ± 17.9 | +21.7 ± 2.5 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 27223.1 / 80006.1 / 38339.4 | trees[displaced] | -9689.0 ± 409.1 * | -8631.5 ± 1177.9 * | -5026.2 ± 223.7 * |
| prompt (5,740) | 27223.1 / 80006.1 / 38339.4 | trees[shared] | -6291.2 ± 376.6 * | -3243.2 ± 975.3 * | -2761.5 ± 148.4 * |
| prompt | | trees[shared] minus trees[displaced] | +3397.8 ± 326.9 * | +5388.3 ± 975.6 * | +2264.7 ± 120.9 * |
| displaced (1,983) | 15188.7 / 85595.6 / 38053.0 | trees[displaced] | -2775.1 ± 579.2 * | -9702.5 ± 2739.7 * | -2882.3 ± 298.8 * |
| displaced (1,983) | 15188.7 / 85595.6 / 38053.0 | trees[shared] | -2068.0 ± 467.7 * | -3249.5 ± 1947.1 | -1554.5 ± 174.1 * |
| displaced | | trees[shared] minus trees[displaced] | +707.2 ± 430.5 | +6453.0 ± 2127.5 * | +1327.8 ± 217.8 * |
| all matched (7,723) | 24948.3 / 81591.3 / 38266.1 | trees[displaced] | -8622.7 ± 363.5 * | -8535.2 ± 1116.7 * | -4466.2 ± 186.0 * |
| all matched (7,723) | 24948.3 / 81591.3 / 38266.1 | trees[shared] | -5559.4 ± 317.2 * | -3772.3 ± 862.5 * | -2449.5 ± 122.4 * |
| all matched | | trees[shared] minus trees[displaced] | +3063.3 ± 260.4 * | +4762.9 ± 966.3 * | +2016.7 ± 108.8 * |

**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):

| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100[displaced] | 0.9058 | 0.3837 | 0.7495 | 0.8992 | 0.2453 ± 0.0045 |
| clean_d4_n100[displaced] | 0.9127 | 0.4010 | 0.7665 | 0.9055 | 0.2586 ± 0.0046 |
| clean_d3_n100_hw7[displaced] | 0.8564 | 0.3149 | 0.6441 | 0.8185 | 0.1872 ± 0.0041 |
| clean_d3_n100[shared] | 0.8950 | 0.3414 | 0.7192 | 0.8875 | 0.2249 ± 0.0043 |
| clean_d4_n100[shared] | 0.9045 | 0.3646 | 0.7462 | 0.8966 | 0.2402 ± 0.0044 |
| clean_d3_n100_hw7[shared] | 0.8124 | 0.3114 | 0.5731 | 0.7342 | 0.1351 ± 0.0054 |
