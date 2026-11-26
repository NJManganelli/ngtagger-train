# Tables_OTBRGBL: stretchcs (the chain's tracks; test TTbar 9, 10; H→ττ 1-5; validation TTbar 8)

| network [layout] | stage | chosen seed | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_stretch_s1500_dist0.5_cs[prompt] | qat8 | 3 | 3 | 0 | 0 | 1,772 (1,184) |
| net_stretch_s3000_dist0.5_cs[prompt] | qat8 | 3 | 3 | 0 | 0 | 3,774 (2,500) |
| net_stretch_s6000_dist0.5_cs[prompt] | qat8 | 2 | 3 | 0 | 0 | 7,264 (4,912) |
| net_stretch_s1500_dist0.5_cs[displaced] | qat8 | 1 | 3 | 0 | 0 | 1,724 (1,148) |
| net_stretch_s3000_dist0.5_cs[displaced] | qat8 | 2 | 3 | 0 | 0 | 3,670 (2,422) |
| net_stretch_s6000_dist0.5_cs[displaced] | qat8 | 2 | 3 | 0 | 0 | 7,072 (4,768) |
| net_stretch_s1500_dist0.5_cs[shared] | qat8 | 1 | 3 | 0 | 0 | 1,820 (1,184) |
| net_stretch_s3000_dist0.5_cs[shared] | qat8 | 3 | 3 | 0 | 0 | 3,878 (2,500) |
| net_stretch_s6000_dist0.5_cs[shared] | qat8 | 2 | 3 | 0 | 0 | 7,456 (4,912) |

# Chain: prompt


## prompt, val: 100 events, 20,332 tracks; clean fraction 0.954

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_stretch_s1500_dist0.5_cs[prompt] | qat8 | z0 width, start radius | d0 width, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[prompt] | qat8 | none | z0 corr. prompt, tanL corr. prompt, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[prompt] | qat8 | none | d0 width, z0 corr. prompt, tanL corr. prompt, 1/R corr. displaced |
| net_stretch_s1500_dist0.5_cs[shared] | qat8 | z0 width, start radius | d0 width, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[shared] | qat8 | start radius, tanL corr. displaced | d0 width, 1/R width, φ0 width, tanL corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, tanL width, start radius, tanL corr. prompt, 1/R corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4103 ± 0.1063 | 0.081 | 1.540 |
| trees, around their d0 estimate[prompt] | d0 | 2.4136 ± 0.1268 | 0.082 | 1.545 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4455 ± 0.1138 | 0.186 | 1.538 |
| trees[shared] | d0 | 2.3565 ± 0.1214 | 0.069 | 1.461 |
| trees, around their d0 estimate[shared] | d0 | 2.3433 ± 0.1271 | 0.069 | 1.461 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3712 ± 0.1290 | 0.173 | 1.414 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | d0 | 2.5187 ± 0.1128 | 0.209 | 1.373 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | d0 | 2.5016 ± 0.1369 | 0.177 | 1.387 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | d0 | 2.5597 ± 0.0800 | 0.192 | 1.325 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | d0 | 2.5278 ± 0.0622 | 0.151 | 1.296 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | d0 | 2.5038 ± 0.0977 | 0.158 | 1.285 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | d0 | 2.5226 ± 0.0840 | 0.180 | 1.319 |
| trees[prompt] | z0 | 1.2870 ± 0.0188 | 0.889 | 1.888 |
| trees[shared] | z0 | 1.2896 ± 0.0177 | 0.864 | 1.863 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | z0 | 1.2605 ± 0.0205 | 0.828 | 1.853 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | z0 | 1.2768 ± 0.0176 | 0.842 | 1.841 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | z0 | 1.2839 ± 0.0162 | 0.830 | 1.812 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | z0 | 1.2638 ± 0.0179 | 0.808 | 1.803 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | z0 | 1.2767 ± 0.0154 | 0.809 | 1.783 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | z0 | 1.2916 ± 0.0140 | 0.797 | 1.755 |
| trees[prompt] | tanL | 0.8806 ± 0.0274 | 0.769 | 1.831 |
| trees[shared] | tanL | 0.8767 ± 0.0254 | 0.748 | 1.808 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | tanL | 0.8812 ± 0.0235 | 0.732 | 1.786 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | tanL | 0.8909 ± 0.0232 | 0.720 | 1.755 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | tanL | 0.8910 ± 0.0227 | 0.714 | 1.715 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | tanL | 0.8701 ± 0.0231 | 0.701 | 1.728 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | tanL | 0.8853 ± 0.0216 | 0.707 | 1.688 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | tanL | 0.8949 ± 0.0209 | 0.701 | 1.680 |
| trees[prompt] | 1/R | 1.1799 ± 0.1523 | 0.850 | 1.916 |
| trees[shared] | 1/R | 1.1755 ± 0.1402 | 0.821 | 1.859 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 1/R | 1.1813 ± 0.1526 | 0.809 | 1.849 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 1/R | 1.1727 ± 0.1696 | 0.825 | 1.857 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 1/R | 1.1251 ± 0.2227 | 0.786 | 1.771 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 1/R | 1.2246 ± 0.0965 | 0.779 | 1.831 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 1/R | 1.2011 ± 0.1377 | 0.787 | 1.775 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 1/R | 1.2130 ± 0.1183 | 0.780 | 1.777 |
| trees[prompt] | φ0 | 1.4387 ± 0.0389 | 0.732 | 1.811 |
| trees[shared] | φ0 | 1.4293 ± 0.0366 | 0.694 | 1.738 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | φ0 | 1.4728 ± 0.0296 | 0.692 | 1.691 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | φ0 | 1.4653 ± 0.0363 | 0.693 | 1.678 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | φ0 | 1.4726 ± 0.0276 | 0.660 | 1.598 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | φ0 | 1.4608 ± 0.0183 | 0.609 | 1.554 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | φ0 | 1.4797 ± 0.0271 | 0.662 | 1.614 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | φ0 | 1.4627 ± 0.0244 | 0.625 | 1.534 |

| comparison | head | difference |
|---|---|---|
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | d0 | +0.0090 ± 0.0522 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | d0 | +0.0023 ± 0.0402 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | d0 | -0.0371 ± 0.0158 * |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0732 ± 0.0182 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0560 ± 0.0297 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.1142 ± 0.0411 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1566 ± 0.0696 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1326 ± 0.0340 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1515 ± 0.0484 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | z0 | +0.0033 ± 0.0100 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | z0 | -0.0001 ± 0.0085 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | z0 | +0.0076 ± 0.0065 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0264 ± 0.0106 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0102 ± 0.0094 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0030 ± 0.0097 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0257 ± 0.0074 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0129 ± 0.0072 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | +0.0020 ± 0.0066 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | tanL | -0.0111 ± 0.0102 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | tanL | -0.0055 ± 0.0082 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | tanL | +0.0038 ± 0.0066 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | +0.0006 ± 0.0095 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | +0.0103 ± 0.0079 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | +0.0104 ± 0.0077 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0066 ± 0.0099 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0086 ± 0.0073 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0182 ± 0.0085 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 1/R | +0.0433 ± 0.0567 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 1/R | +0.0284 ± 0.0324 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 1/R | +0.0879 ± 0.1053 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | +0.0014 ± 0.0071 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | -0.0072 ± 0.0194 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | -0.0548 ± 0.0723 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0492 ± 0.0444 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0256 ± 0.0103 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0375 ± 0.0230 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | φ0 | -0.0120 ± 0.0160 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | φ0 | +0.0144 ± 0.0112 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | φ0 | -0.0099 ± 0.0101 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0342 ± 0.0204 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0267 ± 0.0199 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0339 ± 0.0201 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0315 ± 0.0232 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0504 ± 0.0157 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0333 ± 0.0173 |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.19546 ± 0.00326 |
| trees[shared] | 0.19654 ± 0.00327 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 0.19946 ± 0.00347 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 0.19627 ± 0.00340 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 0.19514 ± 0.00337 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 0.20260 ± 0.00338 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 0.19860 ± 0.00321 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 0.19481 ± 0.00341 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0040 ± 0.0009 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0008 ± 0.0008 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | +0.0003 ± 0.0007 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0061 ± 0.0007 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.0031 ± 0.0006 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0021 ± 0.0006 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -0.0023 ± 0.0006 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0017 ± 0.0007 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.0003 ± 0.0007 |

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
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +19.3 ± 0.3 * | +69.8 ± 2.4 * | +618.7 ± 27.3 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +12.9 ± 0.2 * | +46.4 ± 1.6 * | +601.5 ± 31.2 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +15.9 ± 0.2 * | +96.3 ± 3.8 * | +604.5 ± 32.2 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +12.4 ± 0.2 * | +84.6 ± 4.2 * | +523.9 ± 23.7 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -6.9 ± 0.3 * | +14.8 ± 4.2 * | -94.8 ± 11.9 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +14.2 ± 0.2 * | +62.1 ± 2.1 * | +625.7 ± 33.2 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +1.3 ± 0.3 * | +15.7 ± 1.7 * | +24.2 ± 12.6 |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +15.7 ± 0.2 * | +76.3 ± 1.9 * | +603.1 ± 31.9 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.3 ± 0.3 | -20.0 ± 3.1 * | -1.4 ± 10.1 |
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
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.9 ± 6.9 | +25.1 ± 60.6 | +195.2 ± 80.0 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -4.2 ± 5.4 | +84.1 ± 66.6 | +204.4 ± 89.0 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -2.5 ± 7.1 | -12.3 ± 56.3 | +181.5 ± 74.4 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +1.5 ± 7.8 | +43.1 ± 58.5 | +118.4 ± 48.3 * |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.6 ± 7.6 | +17.9 ± 47.2 | -76.8 ± 52.2 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +0.4 ± 6.4 | +20.7 ± 52.6 | +192.4 ± 74.3 * |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +4.6 ± 6.4 | -63.4 ± 59.5 | -12.0 ± 54.2 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -5.3 ± 6.9 | +2.1 ± 56.2 | +165.3 ± 67.0 * |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -2.8 ± 7.3 | +14.4 ± 44.9 | -16.2 ± 23.5 |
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
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -1615.3 ± 130.6 * | -4582.9 ± 373.3 * | -1957.2 ± 76.0 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -1636.5 ± 128.5 * | -4639.0 ± 366.3 * | -1954.8 ± 75.8 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -1661.6 ± 127.0 * | -4450.2 ± 362.6 * | -2018.8 ± 81.0 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1407.0 ± 125.5 * | -3970.8 ± 330.0 * | -1714.8 ± 61.5 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +208.3 ± 57.2 * | +612.1 ± 276.6 * | +242.4 ± 38.8 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1728.6 ± 130.7 * | -5112.9 ± 382.8 * | -2015.1 ± 77.2 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -92.1 ± 56.4 | -473.8 ± 221.1 * | -60.4 ± 22.9 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1714.8 ± 134.4 * | -4489.9 ± 396.1 * | -1966.1 ± 80.5 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -53.1 ± 50.8 | -39.7 ± 214.4 | +52.8 ± 30.1 |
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
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +24.6 ± 0.4 * | -227.0 ± 130.2 | -567.7 ± 28.1 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +16.0 ± 0.2 * | -332.4 ± 121.9 * | -573.0 ± 27.4 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +20.6 ± 0.4 * | -365.9 ± 135.1 * | -592.8 ± 29.6 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +16.5 ± 0.4 * | -75.3 ± 136.8 | -519.2 ± 22.3 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -8.1 ± 0.3 * | +151.7 ± 47.8 * | +48.5 ± 14.0 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +18.4 ± 0.4 * | -302.5 ± 136.4 * | -583.9 ± 29.0 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +2.4 ± 0.4 * | +30.0 ± 52.7 | -10.9 ± 8.6 |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +20.5 ± 0.4 * | -357.4 ± 134.5 * | -576.2 ± 29.2 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.1 ± 0.4 | +8.5 ± 49.9 | +16.6 ± 10.4 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | trees[prompt] | -110.1 ± 20.3 * | -531.4 ± 105.3 * | -256.0 ± 22.9 * |
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | trees[shared] | -110.6 ± 20.7 * | -515.9 ± 106.8 * | -310.2 ± 40.6 * |
| prompt | | trees[shared] minus trees[prompt] | -0.5 ± 7.9 | +15.5 ± 55.3 | -54.2 ± 31.2 |
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -4.2 ± 15.5 | -158.6 ± 100.1 | -88.4 ± 10.8 * |
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -42.3 ± 19.6 * | -167.4 ± 91.2 | -101.5 ± 11.8 * |
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -42.7 ± 20.3 * | -150.6 ± 123.7 | -336.2 ± 26.7 * |
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +3.7 ± 11.2 | -60.4 ± 69.1 | -23.3 ± 4.9 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +7.9 ± 14.0 | +98.2 ± 91.6 | +65.1 ± 10.8 * |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | trees[prompt] | -37.3 ± 46.3 | -271.6 ± 453.6 | -299.4 ± 99.2 * |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | trees[shared] | -43.6 ± 46.1 | -708.7 ± 389.9 | -511.0 ± 315.1 |
| b/c daughters | | trees[shared] minus trees[prompt] | -6.4 ± 31.3 | -437.1 ± 316.0 | -211.5 ± 228.1 |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +11.4 ± 46.0 | -237.8 ± 323.1 | -69.8 ± 51.2 |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +6.7 ± 55.5 | -356.3 ± 329.8 | -88.1 ± 30.6 * |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +37.1 ± 51.2 | -21.6 ± 437.3 | -304.3 ± 112.9 * |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -13.1 ± 32.4 | +1.6 ± 153.7 | -6.6 ± 15.5 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -24.6 ± 47.2 | +239.4 ± 334.3 | +63.2 ± 47.8 |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | trees[prompt] | -339.9 ± 89.4 * | -746.5 ± 695.3 | -503.3 ± 57.6 * |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | trees[shared] | -381.0 ± 90.9 * | -659.2 ± 622.8 | -586.1 ± 118.2 * |
| displaced | | trees[shared] minus trees[prompt] | -41.0 ± 70.9 | +87.2 ± 384.6 | -82.8 ± 92.6 |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -98.0 ± 83.7 | +503.7 ± 560.3 | -136.5 ± 29.5 * |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -37.7 ± 80.5 | +161.2 ± 377.1 | -153.0 ± 28.6 * |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -35.7 ± 112.9 | +361.4 ± 927.6 | -617.6 ± 94.1 * |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +31.5 ± 67.7 | +280.2 ± 317.1 | -35.3 ± 15.5 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +129.5 ± 91.5 | -223.5 ± 439.7 | +101.1 ± 27.2 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | trees[prompt] | -141.5 ± 17.4 * | -803.9 ± 128.0 * | -297.2 ± 23.0 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | trees[shared] | -128.6 ± 17.4 * | -562.9 ± 138.1 * | -355.6 ± 39.6 * |
| all matched | | trees[shared] minus trees[prompt] | +12.9 ± 10.1 | +241.0 ± 92.7 * | -58.3 ± 28.5 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -22.3 ± 13.4 | -173.4 ± 104.4 | -95.5 ± 10.2 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -38.2 ± 17.9 * | -184.7 ± 107.9 | -108.9 ± 11.3 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -52.9 ± 19.2 * | -191.2 ± 126.2 | -382.0 ± 28.1 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +12.6 ± 10.2 | -60.3 ± 70.2 | -25.1 ± 4.8 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +34.9 ± 15.6 * | +113.1 ± 100.0 | +70.4 ± 9.9 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | trees[prompt] | -55.0 ± 6.7 * | -136.8 ± 45.3 * | -83.2 ± 7.1 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | trees[shared] | -55.2 ± 6.5 * | -136.7 ± 42.6 * | -82.1 ± 8.1 * |
| prompt | | trees[shared] minus trees[prompt] | -0.2 ± 3.5 | +0.1 ± 23.3 | +1.1 ± 6.8 |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -12.8 ± 6.6 | +2.9 ± 46.2 | -35.2 ± 4.9 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -26.8 ± 6.9 * | -10.1 ± 43.0 | -32.2 ± 4.2 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -29.7 ± 7.1 * | -49.1 ± 59.0 | -103.2 ± 9.7 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -5.2 ± 4.1 | +3.1 ± 27.0 | -8.2 ± 1.7 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +7.6 ± 6.8 | +0.2 ± 44.5 | +27.0 ± 4.9 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -25.1 ± 6.8 * | -26.1 ± 58.3 | -183.4 ± 20.5 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +1.7 ± 6.1 | -15.9 ± 50.5 | -151.2 ± 19.7 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -33.0 ± 7.7 * | -5.8 ± 58.9 | -174.6 ± 22.8 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -3.2 ± 6.0 | +43.4 ± 49.5 | -71.5 ± 17.9 * |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | trees[prompt] | -4.2 ± 17.4 | +11.7 ± 157.2 | -93.1 ± 40.3 * |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | trees[shared] | -7.5 ± 16.5 | +24.9 ± 109.7 | -144.5 ± 85.3 |
| b/c daughters | | trees[shared] minus trees[prompt] | -3.3 ± 9.6 | +13.2 ± 122.2 | -51.4 ± 48.1 |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +12.6 ± 18.2 | +36.2 ± 130.2 | -20.0 ± 14.7 |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +6.8 ± 19.6 | +95.1 ± 105.6 | -18.5 ± 10.2 |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +3.8 ± 22.4 | +47.8 ± 151.2 | -71.6 ± 28.6 * |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +16.0 ± 11.4 | +56.8 ± 66.2 | -0.9 ± 4.5 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +3.4 ± 21.1 | +20.7 ± 127.4 | +19.1 ± 13.9 |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +28.1 ± 23.9 | +323.1 ± 213.9 | -184.5 ± 124.6 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +21.3 ± 19.8 | +228.0 ± 205.8 | -166.1 ± 120.8 |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +12.6 ± 21.9 | +58.9 ± 169.3 | -205.5 ± 92.5 * |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +8.9 ± 18.6 | +11.1 ± 139.8 | -133.8 ± 67.8 |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | trees[prompt] | -128.5 ± 34.8 * | -618.2 ± 226.4 * | -177.4 ± 20.0 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | trees[shared] | -102.5 ± 30.6 * | -475.4 ± 229.3 * | -170.7 ± 26.1 * |
| displaced | | trees[shared] minus trees[prompt] | +26.1 ± 20.0 | +142.8 ± 205.8 | +6.7 ± 18.0 |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -3.1 ± 30.7 | -349.1 ± 194.7 | -57.4 ± 13.3 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -14.8 ± 30.7 | -96.1 ± 157.8 | -54.9 ± 10.3 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -9.8 ± 41.9 | -584.8 ± 293.2 | -164.5 ± 33.4 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -10.8 ± 20.1 | -7.2 ± 99.3 | -8.1 ± 4.5 |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -7.7 ± 33.7 | +341.9 ± 192.6 | +49.2 ± 12.9 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +87.1 ± 43.3 * | -430.7 ± 331.4 | -244.1 ± 58.9 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +102.0 ± 38.5 * | -334.7 ± 279.1 | -189.3 ± 56.9 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +31.2 ± 39.6 | -877.1 ± 385.7 * | -352.9 ± 72.9 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +41.0 ± 32.0 | -292.3 ± 257.7 | -188.4 ± 52.5 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | trees[prompt] | -62.0 ± 6.9 * | -188.0 ± 51.9 * | -95.7 ± 6.9 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | trees[shared] | -60.4 ± 6.5 * | -178.5 ± 50.8 * | -93.8 ± 7.6 * |
| all matched | | trees[shared] minus trees[prompt] | +1.6 ± 3.7 | +9.5 ± 28.9 | +1.8 ± 6.1 |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -10.0 ± 5.9 | -23.8 ± 38.8 | -38.2 ± 4.2 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -23.0 ± 6.9 * | -26.6 ± 36.4 | -35.2 ± 3.9 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -18.9 ± 8.1 * | -44.3 ± 55.3 | -111.3 ± 8.9 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +0.2 ± 5.0 | +21.2 ± 29.7 | -8.2 ± 1.6 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +10.2 ± 6.7 | +44.9 ± 38.2 | +30.0 ± 4.2 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -14.1 ± 7.9 | +15.9 ± 54.0 | -191.4 ± 17.4 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +8.9 ± 6.9 | +42.5 ± 53.2 | -156.2 ± 16.8 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -31.6 ± 8.9 * | -0.2 ± 58.3 | -198.0 ± 21.4 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -12.6 ± 6.4 | +44.1 ± 50.1 | -86.7 ± 16.8 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 54.5 / 206.5 / 172.0 | trees[prompt] | -1.5 ± 0.2 * | -6.6 ± 2.2 * | -9.1 ± 2.3 * |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | trees[shared] | -1.3 ± 0.2 * | -4.9 ± 1.9 * | -7.4 ± 1.5 * |
| prompt | | trees[shared] minus trees[prompt] | +0.2 ± 0.2 | +1.8 ± 1.4 | +1.6 ± 1.3 |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.1 ± 0.2 | -4.7 ± 1.9 * | -17.5 ± 5.3 * |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -0.6 ± 0.3 * | -5.9 ± 2.1 * | -15.2 ± 5.1 * |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.6 ± 0.3 | -2.4 ± 2.9 | -18.6 ± 5.2 * |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +0.4 ± 0.3 | -1.4 ± 2.8 | -11.5 ± 7.0 |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.6 ± 0.3 * | +3.3 ± 2.2 | +6.0 ± 3.2 |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -0.0 ± 0.3 | -3.5 ± 2.6 | -15.6 ± 6.9 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.6 ± 0.3 * | +2.5 ± 2.1 | -0.4 ± 3.4 |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -0.5 ± 0.3 | -3.7 ± 2.1 | -23.5 ± 6.2 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.0 ± 0.3 | -1.4 ± 2.3 | -4.8 ± 2.3 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | trees[prompt] | +1.3 ± 1.1 | -2.9 ± 6.0 | +28.9 ± 10.7 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | trees[shared] | +0.6 ± 0.8 | -6.8 ± 4.6 | +17.5 ± 8.7 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -0.6 ± 0.8 | -4.0 ± 4.9 | -11.4 ± 4.5 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.9 ± 0.8 | +4.4 ± 8.7 | +23.2 ± 11.3 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -0.2 ± 0.9 | -2.6 ± 6.1 | +24.9 ± 9.5 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.8 ± 1.2 | +2.9 ± 10.2 | +20.8 ± 9.0 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +1.6 ± 0.9 | +2.7 ± 9.8 | +24.3 ± 10.0 * |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.7 ± 0.8 | -1.7 ± 6.9 | +1.1 ± 2.9 |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +1.8 ± 1.0 | -6.7 ± 7.4 | +24.2 ± 11.3 * |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +1.9 ± 1.1 | -4.1 ± 8.6 | -0.7 ± 6.0 |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +0.7 ± 1.1 | -1.8 ± 8.6 | +18.5 ± 9.3 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.1 ± 1.1 | -4.7 ± 9.6 | -2.2 ± 1.2 |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | trees[prompt] | -72.3 ± 8.5 * | -143.9 ± 58.1 * | -68.8 ± 6.0 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | trees[shared] | -51.8 ± 7.7 * | -143.3 ± 54.6 * | -46.6 ± 4.7 * |
| displaced | | trees[shared] minus trees[prompt] | +20.5 ± 4.8 * | +0.7 ± 37.3 | +22.2 ± 3.5 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -65.9 ± 10.2 * | -339.6 ± 88.3 * | -148.7 ± 18.2 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -70.4 ± 11.0 * | -361.4 ± 81.8 * | -154.8 ± 17.4 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -88.7 ± 11.8 * | -364.3 ± 82.4 * | -156.7 ± 19.4 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -77.3 ± 11.5 * | -283.9 ± 83.8 * | -132.9 ± 19.1 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -11.4 ± 6.0 | +55.7 ± 40.8 | +15.8 ± 5.9 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -75.0 ± 11.6 * | -408.7 ± 102.6 * | -162.4 ± 20.2 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -4.6 ± 8.2 | -47.3 ± 45.4 | -7.6 ± 6.4 |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -85.6 ± 11.6 * | -363.1 ± 87.3 * | -161.5 ± 19.0 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +3.1 ± 5.5 | +1.2 ± 40.6 | -4.8 ± 7.5 |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | trees[prompt] | -2.3 ± 0.3 * | -51.5 ± 7.3 * | -24.7 ± 2.2 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | trees[shared] | -1.9 ± 0.3 * | -42.2 ± 6.1 * | -17.4 ± 1.6 * |
| all matched | | trees[shared] minus trees[prompt] | +0.4 ± 0.2 | +9.2 ± 4.5 * | +7.2 ± 1.3 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -1.0 ± 0.3 * | -54.8 ± 8.5 * | -51.9 ± 5.9 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -1.5 ± 0.3 * | -58.9 ± 8.8 * | -52.3 ± 5.9 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -1.8 ± 0.3 * | -61.9 ± 8.7 * | -54.8 ± 6.2 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -0.6 ± 0.3 | -50.2 ± 9.1 * | -44.1 ± 6.6 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.5 ± 0.3 | +4.6 ± 4.0 | +7.8 ± 2.5 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -0.8 ± 0.3 * | -55.8 ± 9.8 * | -54.6 ± 6.8 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.7 ± 0.4 | +3.1 ± 5.1 | -2.3 ± 2.3 |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1.4 ± 0.3 * | -62.7 ± 8.5 * | -58.9 ± 6.0 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.4 ± 0.3 | -0.8 ± 4.4 | -4.1 ± 2.5 |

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
| net_stretch_s1500_dist0.5_cs[prompt] | qat8 | z0 width, tanL width, start radius | d0 width, φ0 width, tanL corr. prompt, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[prompt] | qat8 | none | d0 width, φ0 width, z0 corr. prompt, tanL corr. prompt, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[prompt] | qat8 | none | φ0 width, tanL corr. prompt, 1/R corr. displaced |
| net_stretch_s1500_dist0.5_cs[shared] | qat8 | z0 width, tanL width, start radius | d0 width, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[shared] | qat8 | z0 width, tanL width, start radius | d0 width, 1/R width, φ0 width, tanL corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, 1/R width, φ0 width, start radius, tanL corr. prompt, 1/R corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.2799 ± 0.0987 | 0.081 | 1.591 |
| trees, around their d0 estimate[prompt] | d0 | 2.3297 ± 0.0946 | 0.082 | 1.560 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.3058 ± 0.1089 | 0.187 | 1.592 |
| trees[shared] | d0 | 2.3312 ± 0.0662 | 0.069 | 1.488 |
| trees, around their d0 estimate[shared] | d0 | 2.3103 ± 0.0715 | 0.069 | 1.517 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3205 ± 0.0727 | 0.174 | 1.460 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | d0 | 2.5215 ± 0.0389 | 0.215 | 1.388 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | d0 | 2.4627 ± 0.0989 | 0.183 | 1.409 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | d0 | 2.2449 ± 0.3346 | 0.195 | 1.360 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | d0 | 2.4380 ± 0.0657 | 0.153 | 1.329 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | d0 | 2.5063 ± 0.0389 | 0.162 | 1.322 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | d0 | 2.5035 ± 0.0550 | 0.184 | 1.343 |
| trees[prompt] | z0 | 1.3108 ± 0.0109 | 0.883 | 1.898 |
| trees[shared] | z0 | 1.3153 ± 0.0101 | 0.859 | 1.879 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | z0 | 1.2881 ± 0.0096 | 0.828 | 1.855 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | z0 | 1.3016 ± 0.0098 | 0.834 | 1.852 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | z0 | 1.3060 ± 0.0094 | 0.824 | 1.827 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | z0 | 1.2824 ± 0.0101 | 0.809 | 1.816 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | z0 | 1.2976 ± 0.0089 | 0.804 | 1.812 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | z0 | 1.3067 ± 0.0092 | 0.793 | 1.748 |
| trees[prompt] | tanL | 0.8969 ± 0.0178 | 0.774 | 1.838 |
| trees[shared] | tanL | 0.8952 ± 0.0167 | 0.753 | 1.809 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | tanL | 0.8745 ± 0.0167 | 0.737 | 1.786 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | tanL | 0.8855 ± 0.0174 | 0.722 | 1.748 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | tanL | 0.8963 ± 0.0147 | 0.714 | 1.718 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | tanL | 0.8614 ± 0.0188 | 0.709 | 1.743 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | tanL | 0.8789 ± 0.0180 | 0.706 | 1.722 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | tanL | 0.8861 ± 0.0193 | 0.703 | 1.678 |
| trees[prompt] | 1/R | 1.2772 ± 0.0278 | 0.848 | 1.916 |
| trees[shared] | 1/R | 1.2764 ± 0.0272 | 0.816 | 1.876 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 1/R | 1.3014 ± 0.0247 | 0.808 | 1.848 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 1/R | 1.2943 ± 0.0286 | 0.825 | 1.875 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 1/R | 1.2929 ± 0.0316 | 0.785 | 1.778 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 1/R | 1.2841 ± 0.0249 | 0.782 | 1.820 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 1/R | 1.3022 ± 0.0253 | 0.785 | 1.781 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 1/R | 1.3061 ± 0.0240 | 0.778 | 1.754 |
| trees[prompt] | φ0 | 1.4079 ± 0.0359 | 0.735 | 1.866 |
| trees[shared] | φ0 | 1.4221 ± 0.0302 | 0.696 | 1.789 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | φ0 | 1.4557 ± 0.0256 | 0.692 | 1.746 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | φ0 | 1.4563 ± 0.0262 | 0.695 | 1.745 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | φ0 | 1.4479 ± 0.0292 | 0.662 | 1.641 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | φ0 | 1.4109 ± 0.0266 | 0.609 | 1.596 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | φ0 | 1.4465 ± 0.0288 | 0.663 | 1.672 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | φ0 | 1.4460 ± 0.0246 | 0.625 | 1.581 |

| comparison | head | difference |
|---|---|---|
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | d0 | -0.0835 ± 0.0435 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | d0 | +0.0436 ± 0.0661 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | d0 | +0.2587 ± 0.2840 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.2157 ± 0.0928 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.1570 ± 0.0478 * |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | -0.0609 ± 0.2458 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1174 ± 0.0256 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1858 ± 0.0394 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1830 ± 0.0311 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | z0 | -0.0057 ± 0.0052 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | z0 | -0.0040 ± 0.0043 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | z0 | +0.0007 ± 0.0038 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0226 ± 0.0054 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0092 ± 0.0051 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0048 ± 0.0051 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0329 ± 0.0043 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0177 ± 0.0050 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0085 ± 0.0049 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | tanL | -0.0131 ± 0.0063 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | tanL | -0.0066 ± 0.0061 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | tanL | -0.0102 ± 0.0103 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | -0.0223 ± 0.0078 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | -0.0113 ± 0.0098 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | -0.0005 ± 0.0073 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0338 ± 0.0075 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0163 ± 0.0069 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0091 ± 0.0096 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 1/R | -0.0173 ± 0.0043 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 1/R | +0.0079 ± 0.0067 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 1/R | +0.0132 ± 0.0105 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | +0.0242 ± 0.0126 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | +0.0171 ± 0.0109 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | +0.0157 ± 0.0162 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0076 ± 0.0061 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0258 ± 0.0055 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0297 ± 0.0059 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | φ0 | -0.0448 ± 0.0082 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | φ0 | -0.0097 ± 0.0070 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | φ0 | -0.0019 ± 0.0097 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0478 ± 0.0160 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0484 ± 0.0159 * |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0400 ± 0.0149 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | -0.0111 ± 0.0108 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0245 ± 0.0068 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0240 ± 0.0088 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.20241 ± 0.00245 |
| trees[shared] | 0.20293 ± 0.00247 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 0.20570 ± 0.00264 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 0.20277 ± 0.00261 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 0.20249 ± 0.00262 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 0.20868 ± 0.00273 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 0.20431 ± 0.00254 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 0.20098 ± 0.00261 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0033 ± 0.0005 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0004 ± 0.0005 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0001 ± 0.0005 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0058 ± 0.0006 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.0030 ± 0.0005 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0014 ± 0.0005 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -0.0015 ± 0.0004 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0019 ± 0.0005 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.0015 ± 0.0004 * |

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
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +19.1 ± 0.2 * | +68.9 ± 1.9 * | +678.2 ± 22.7 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +12.7 ± 0.1 * | +46.4 ± 1.3 * | +645.3 ± 24.6 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +15.7 ± 0.2 * | +93.3 ± 3.1 * | +651.7 ± 24.5 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +12.2 ± 0.2 * | +87.7 ± 3.6 * | +573.9 ± 18.2 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -7.0 ± 0.2 * | +18.8 ± 2.7 * | -104.3 ± 8.6 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +14.0 ± 0.2 * | +61.3 ± 1.1 * | +662.1 ± 23.7 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +1.3 ± 0.2 * | +14.9 ± 1.0 * | +16.8 ± 7.1 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +15.7 ± 0.2 * | +78.5 ± 1.9 * | +648.8 ± 23.7 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.0 ± 0.2 | -14.8 ± 2.3 * | -3.0 ± 6.6 |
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
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +3.0 ± 6.3 | -3.1 ± 48.3 | +65.5 ± 41.2 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +16.1 ± 6.7 * | +24.4 ± 58.0 | +58.4 ± 37.1 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +5.1 ± 7.0 | -20.7 ± 47.0 | +62.5 ± 40.7 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +3.5 ± 7.4 | +35.1 ± 46.8 | +53.3 ± 30.1 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.5 ± 6.5 | +38.1 ± 30.2 | -12.2 ± 16.8 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +12.3 ± 7.1 | +0.4 ± 44.4 | +102.8 ± 50.0 * |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -3.9 ± 5.8 | -24.1 ± 57.7 | +44.3 ± 30.2 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +4.4 ± 7.1 | +61.0 ± 52.2 | +74.7 ± 33.2 * |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.7 ± 5.9 | +81.7 ± 43.0 | +12.2 ± 21.5 |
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
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -1445.5 ± 132.5 * | -4830.3 ± 276.9 * | -1876.7 ± 72.7 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -1460.5 ± 135.6 * | -4867.2 ± 251.6 * | -1877.8 ± 73.2 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -1484.7 ± 134.6 * | -4852.4 ± 256.0 * | -1909.1 ± 78.1 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1146.3 ± 125.4 * | -4213.8 ± 222.2 * | -1618.0 ± 62.2 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +299.1 ± 35.0 * | +616.5 ± 168.6 * | +258.7 ± 22.1 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1487.3 ± 135.0 * | -4839.1 ± 244.8 * | -1888.5 ± 72.7 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -26.8 ± 28.5 | +28.1 ± 129.7 | -10.7 ± 17.5 |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1443.4 ± 137.3 * | -4719.8 ± 274.0 * | -1860.6 ± 73.6 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +41.3 ± 30.0 | +132.6 ± 151.9 | +48.5 ± 18.6 * |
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
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +24.4 ± 0.3 * | +97.3 ± 103.9 | -523.0 ± 26.8 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +16.0 ± 0.2 * | +15.9 ± 108.8 | -535.4 ± 27.7 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +20.3 ± 0.3 * | -49.8 ± 107.8 | -543.2 ± 29.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +16.4 ± 0.3 * | +288.1 ± 103.8 * | -474.1 ± 23.3 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -8.0 ± 0.2 * | +190.8 ± 34.9 * | +48.9 ± 7.8 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +18.7 ± 0.3 * | -1.5 ± 101.8 | -532.8 ± 26.9 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +2.7 ± 0.2 * | -17.4 ± 34.7 | +2.6 ± 6.3 |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +20.7 ± 0.3 * | +8.9 ± 105.7 | -528.6 ± 27.8 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.5 ± 0.3 | +58.8 ± 29.2 * | +14.6 ± 6.3 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | trees[prompt] | -84.5 ± 11.4 * | -528.1 ± 78.5 * | -227.5 ± 14.5 * |
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | trees[shared] | -81.0 ± 11.5 * | -506.9 ± 75.4 * | -206.3 ± 21.3 * |
| prompt | | trees[shared] minus trees[prompt] | +3.5 ± 6.4 | +21.1 ± 44.9 | +21.2 ± 12.1 |
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -17.5 ± 10.5 | -168.5 ± 73.5 * | -83.0 ± 7.3 * |
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -26.8 ± 12.5 * | -115.3 ± 76.0 | -96.7 ± 8.8 * |
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -21.1 ± 12.8 | -147.3 ± 73.8 | -329.7 ± 21.6 * |
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +2.6 ± 7.0 | -51.6 ± 55.5 | -20.4 ± 3.4 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +20.1 ± 10.4 | +116.9 ± 62.2 | +62.7 ± 7.2 * |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | trees[prompt] | -33.9 ± 45.0 | -381.7 ± 432.7 | -113.8 ± 51.3 * |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | trees[shared] | -38.4 ± 48.7 | -636.7 ± 419.7 | -111.1 ± 50.1 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -4.5 ± 20.9 | -255.0 ± 309.7 | +2.7 ± 16.1 |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +57.3 ± 45.5 | -146.7 ± 309.9 | -47.9 ± 33.3 |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +35.8 ± 45.9 | -159.6 ± 375.6 | -75.1 ± 36.6 * |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -2.9 ± 57.9 | -340.6 ± 514.7 | -243.8 ± 71.1 * |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +7.3 ± 26.2 | +78.9 ± 210.7 | -12.6 ± 22.1 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -50.0 ± 47.7 | +225.7 ± 317.4 | +35.3 ± 26.9 |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | trees[prompt] | -276.1 ± 79.6 * | -829.2 ± 527.3 | -388.5 ± 37.2 * |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | trees[shared] | -198.2 ± 72.6 * | -536.2 ± 481.7 | -412.7 ± 86.4 * |
| displaced | | trees[shared] minus trees[prompt] | +77.9 ± 58.2 | +293.0 ± 348.3 | -24.2 ± 71.8 |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -19.8 ± 67.4 | -47.2 ± 430.3 | -83.8 ± 19.7 * |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +52.8 ± 75.5 | -115.5 ± 384.2 | -125.9 ± 21.0 * |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -46.3 ± 91.5 | -370.2 ± 576.9 | -540.7 ± 46.5 * |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -26.1 ± 40.5 | +75.1 ± 215.7 | -20.0 ± 9.7 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -6.3 ± 65.9 | +122.3 ± 437.9 | +63.7 ± 17.7 * |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | trees[prompt] | -96.5 ± 11.0 * | -561.6 ± 64.0 * | -252.7 ± 14.1 * |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | trees[shared] | -90.4 ± 9.7 * | -515.5 ± 72.6 * | -241.2 ± 25.6 * |
| all matched | | trees[shared] minus trees[prompt] | +6.1 ± 6.5 | +46.0 ± 51.8 | +11.5 ± 17.9 |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -4.2 ± 10.2 | -124.5 ± 61.5 * | -80.6 ± 7.0 * |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -25.0 ± 11.6 * | -114.7 ± 69.5 | -99.5 ± 7.8 * |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -18.3 ± 12.7 | -229.9 ± 79.3 * | -361.7 ± 19.0 * |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +7.5 ± 7.0 | -25.3 ± 53.9 | -19.7 ± 3.4 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +11.7 ± 9.3 | +99.2 ± 70.1 | +60.9 ± 6.8 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | trees[prompt] | -52.3 ± 4.9 * | -84.4 ± 29.0 * | -70.6 ± 5.2 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | trees[shared] | -50.1 ± 4.9 * | -103.8 ± 27.6 * | -64.6 ± 6.2 * |
| prompt | | trees[shared] minus trees[prompt] | +2.2 ± 2.5 | -19.4 ± 19.2 | +6.0 ± 3.1 |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -13.7 ± 3.9 * | -19.5 ± 23.1 | -32.8 ± 3.3 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -26.7 ± 4.8 * | -39.3 ± 26.2 | -32.8 ± 3.6 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -28.2 ± 5.1 * | -60.4 ± 34.0 | -105.9 ± 8.9 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1.6 ± 2.9 | -3.6 ± 20.9 | -4.9 ± 1.3 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +12.1 ± 4.0 * | +16.0 ± 23.4 | +27.9 ± 3.2 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -16.5 ± 5.0 * | -44.6 ± 34.1 | -177.9 ± 18.9 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +10.1 ± 4.8 * | -5.3 ± 32.7 | -145.1 ± 17.6 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -28.7 ± 5.5 * | -57.1 ± 33.5 | -195.0 ± 17.4 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.6 ± 4.3 | +3.3 ± 26.9 | -89.1 ± 12.4 * |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | trees[prompt] | -17.5 ± 17.2 | -111.2 ± 109.7 | -22.1 ± 22.3 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | trees[shared] | -14.9 ± 16.0 | -116.2 ± 96.5 | -11.6 ± 19.2 |
| b/c daughters | | trees[shared] minus trees[prompt] | +2.6 ± 7.1 | -5.0 ± 45.6 | +10.5 ± 6.4 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -5.0 ± 16.0 | -40.0 ± 103.8 | +3.3 ± 11.8 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +11.6 ± 17.0 | -37.0 ± 109.3 | -11.0 ± 11.2 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +16.3 ± 20.4 | -71.7 ± 159.2 | -41.1 ± 19.0 * |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +1.4 ± 10.0 | +40.4 ± 57.9 | -0.2 ± 4.8 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +6.4 ± 14.5 | +80.4 ± 103.5 | -3.4 ± 10.9 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +6.3 ± 19.8 | -37.4 ± 150.3 | -80.6 ± 46.6 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -5.3 ± 15.3 | -0.4 ± 133.1 | -69.5 ± 44.9 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +11.3 ± 17.8 | +52.2 ± 187.2 | -192.9 ± 65.3 * |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -5.0 ± 16.3 | +123.9 ± 175.8 | -151.8 ± 57.4 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | trees[prompt] | -107.7 ± 26.2 * | -394.3 ± 133.8 * | -154.0 ± 16.1 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | trees[shared] | -95.1 ± 23.6 * | -250.6 ± 124.1 * | -132.4 ± 23.6 * |
| displaced | | trees[shared] minus trees[prompt] | +12.7 ± 13.1 | +143.7 ± 128.5 | +21.7 ± 18.8 |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +11.1 ± 24.4 | -22.0 ± 118.9 | -18.3 ± 8.8 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -18.0 ± 23.2 | -188.2 ± 107.7 | -34.4 ± 8.0 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -17.5 ± 30.1 | -185.3 ± 145.1 | -133.5 ± 21.1 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -9.0 ± 14.9 | +46.1 ± 69.8 | -8.7 ± 3.9 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -20.1 ± 20.9 | +68.2 ± 121.6 | +9.6 ± 7.6 |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +18.6 ± 32.6 | -246.9 ± 191.9 | -179.0 ± 52.9 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +36.6 ± 26.5 | -58.7 ± 176.8 | -144.6 ± 50.1 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -10.6 ± 29.6 | -289.4 ± 197.7 | -278.1 ± 45.1 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +6.8 ± 28.5 | -104.1 ± 177.5 | -144.6 ± 33.2 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | trees[prompt] | -55.3 ± 4.7 * | -155.3 ± 25.7 * | -81.7 ± 5.0 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | trees[shared] | -53.6 ± 4.3 * | -116.5 ± 24.0 * | -73.6 ± 6.4 * |
| all matched | | trees[shared] minus trees[prompt] | +1.7 ± 2.4 | +38.8 ± 18.0 * | +8.1 ± 3.5 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -11.3 ± 4.4 * | -5.2 ± 25.3 | -30.8 ± 3.2 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -24.2 ± 4.2 * | -39.8 ± 24.6 | -33.0 ± 3.3 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -24.1 ± 5.3 * | -80.8 ± 28.2 * | -109.6 ± 8.1 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -3.4 ± 2.5 | +6.3 ± 17.6 | -5.4 ± 1.3 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +7.9 ± 4.4 | +11.5 ± 26.8 | +25.4 ± 3.0 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -7.8 ± 4.8 | -41.5 ± 31.3 | -177.9 ± 18.2 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +16.4 ± 4.8 * | -1.8 ± 31.9 | -144.9 ± 16.9 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -22.9 ± 4.7 * | -57.4 ± 35.4 | -206.0 ± 17.0 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +1.2 ± 4.3 | +23.5 ± 30.3 | -96.4 ± 12.3 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 53.2 / 198.2 / 169.8 | trees[prompt] | -1.2 ± 0.2 * | -5.2 ± 1.8 * | -12.7 ± 1.6 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | trees[shared] | -0.8 ± 0.2 * | -5.9 ± 1.5 * | -10.6 ± 1.2 * |
| prompt | | trees[shared] minus trees[prompt] | +0.4 ± 0.1 * | -0.8 ± 1.0 | +2.1 ± 0.7 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.6 ± 0.2 * | -1.5 ± 1.6 | -13.5 ± 4.8 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -0.4 ± 0.2 * | -2.8 ± 1.7 | -13.6 ± 5.0 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.3 ± 0.2 | -1.6 ± 2.0 | -18.5 ± 4.9 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -0.0 ± 0.2 | +2.5 ± 1.6 | -6.6 ± 5.3 |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.6 ± 0.2 * | +4.0 ± 1.4 * | +6.9 ± 1.9 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +0.1 ± 0.2 | +0.6 ± 2.0 | -16.6 ± 4.7 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.6 ± 0.2 * | +3.4 ± 1.3 * | -3.0 ± 2.4 |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -0.3 ± 0.2 | -1.9 ± 1.7 | -20.0 ± 4.5 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.1 ± 0.2 | -0.3 ± 1.6 | -1.6 ± 1.7 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | trees[prompt] | -0.4 ± 0.6 | -7.3 ± 7.0 | -0.5 ± 0.7 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | trees[shared] | -0.4 ± 0.6 | -7.5 ± 6.9 | -0.2 ± 1.0 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.0 ± 0.5 | -0.3 ± 4.1 | +0.3 ± 1.0 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +1.0 ± 0.7 | -2.3 ± 8.4 | -0.3 ± 1.7 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.9 ± 0.6 | -5.0 ± 8.9 | +0.1 ± 1.9 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +1.3 ± 0.9 | -6.8 ± 9.3 | -0.4 ± 1.9 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +0.6 ± 0.8 | -3.4 ± 12.5 | +3.6 ± 2.4 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.4 ± 0.6 | -1.1 ± 9.3 | +3.9 ± 2.0 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +1.2 ± 0.9 | +6.8 ± 10.0 | +1.6 ± 1.9 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.2 ± 0.8 | +11.8 ± 8.5 | +1.5 ± 1.9 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +1.1 ± 0.8 | -6.5 ± 10.3 | +0.1 ± 1.9 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.1 ± 0.8 | +0.4 ± 9.4 | +0.5 ± 1.2 |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | trees[prompt] | -62.0 ± 6.2 * | -184.0 ± 32.5 * | -68.0 ± 4.8 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | trees[shared] | -53.7 ± 5.6 * | -161.4 ± 28.8 * | -48.1 ± 4.1 * |
| displaced | | trees[shared] minus trees[prompt] | +8.3 ± 3.4 * | +22.6 ± 19.4 | +19.9 ± 2.3 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -73.8 ± 7.7 * | -447.5 ± 44.1 * | -141.8 ± 12.0 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -77.5 ± 7.7 * | -446.1 ± 44.7 * | -143.6 ± 11.8 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -88.7 ± 7.8 * | -491.7 ± 46.7 * | -152.4 ± 11.8 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -72.5 ± 7.3 * | -399.4 ± 47.0 * | -127.0 ± 12.2 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +1.3 ± 3.8 | +48.1 ± 25.1 | +14.8 ± 4.2 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -77.0 ± 7.5 * | -466.9 ± 50.3 * | -149.7 ± 13.2 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.6 ± 3.3 | -20.9 ± 24.9 | -6.1 ± 4.0 |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -82.3 ± 7.5 * | -433.6 ± 49.2 * | -144.4 ± 12.3 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +6.4 ± 3.5 | +58.2 ± 30.9 | +8.0 ± 4.9 |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | trees[prompt] | -2.0 ± 0.2 * | -49.3 ± 4.9 * | -26.5 ± 1.6 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | trees[shared] | -1.9 ± 0.2 * | -35.7 ± 4.2 * | -19.6 ± 1.4 * |
| all matched | | trees[shared] minus trees[prompt] | +0.2 ± 0.1 | +13.6 ± 2.9 * | +6.9 ± 0.8 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -1.4 ± 0.2 * | -52.4 ± 6.2 * | -48.1 ± 4.0 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -1.5 ± 0.2 * | -57.5 ± 6.4 * | -48.7 ± 4.2 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -1.7 ± 0.3 * | -65.5 ± 6.7 * | -53.9 ± 4.1 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -0.9 ± 0.2 * | -53.0 ± 6.4 * | -40.1 ± 4.2 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.6 ± 0.2 * | -0.6 ± 3.0 | +8.0 ± 1.4 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -0.6 ± 0.2 * | -57.9 ± 6.4 * | -52.0 ± 4.1 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.9 ± 0.2 * | -0.4 ± 2.5 | -3.4 ± 1.9 |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1.8 ± 0.3 * | -61.4 ± 6.7 * | -52.5 ± 4.1 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.1 ± 0.2 | +4.1 ± 2.9 | +1.4 ± 1.7 |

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
| net_stretch_s1500_dist0.5_cs[prompt] | qat8 | z0 width, tanL width, start radius | d0 width, tanL corr. prompt, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[prompt] | qat8 | z0 width | z0 corr. prompt, tanL corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[prompt] | qat8 | z0 width | 1/R width, start radius, z0 corr. prompt, tanL corr. prompt, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s1500_dist0.5_cs[shared] | qat8 | z0 width, tanL width, start radius | d0 width, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[shared] | qat8 | z0 width | d0 width, φ0 width, tanL corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, 1/R width, start radius, tanL corr. prompt, 1/R corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4705 ± 0.0499 | 0.076 | 1.353 |
| trees, around their d0 estimate[prompt] | d0 | 2.4689 ± 0.0545 | 0.077 | 1.315 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4847 ± 0.0586 | 0.181 | 1.318 |
| trees[shared] | d0 | 2.4194 ± 0.0492 | 0.065 | 1.317 |
| trees, around their d0 estimate[shared] | d0 | 2.4026 ± 0.0549 | 0.065 | 1.319 |
| trees s500, around their d0 estimate[shared] | d0 | 2.4334 ± 0.0512 | 0.168 | 1.230 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | d0 | 2.6103 ± 0.0385 | 0.202 | 1.130 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | d0 | 2.5395 ± 0.0900 | 0.172 | 1.154 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | d0 | 2.5050 ± 0.1253 | 0.184 | 1.088 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | d0 | 2.5807 ± 0.0291 | 0.146 | 1.085 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | d0 | 2.6189 ± 0.0225 | 0.155 | 1.079 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | d0 | 2.5737 ± 0.0619 | 0.175 | 1.091 |
| trees[prompt] | z0 | 1.2892 ± 0.0123 | 0.887 | 1.902 |
| trees[shared] | z0 | 1.2907 ± 0.0117 | 0.863 | 1.873 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | z0 | 1.2595 ± 0.0117 | 0.826 | 1.856 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | z0 | 1.2763 ± 0.0109 | 0.839 | 1.852 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | z0 | 1.2783 ± 0.0110 | 0.822 | 1.813 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | z0 | 1.2522 ± 0.0129 | 0.811 | 1.822 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | z0 | 1.2779 ± 0.0096 | 0.807 | 1.812 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | z0 | 1.2833 ± 0.0114 | 0.795 | 1.751 |
| trees[prompt] | tanL | 0.8596 ± 0.0149 | 0.778 | 1.859 |
| trees[shared] | tanL | 0.8550 ± 0.0147 | 0.759 | 1.823 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | tanL | 0.8407 ± 0.0140 | 0.738 | 1.804 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | tanL | 0.8549 ± 0.0135 | 0.728 | 1.755 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | tanL | 0.8580 ± 0.0135 | 0.719 | 1.729 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | tanL | 0.8312 ± 0.0138 | 0.714 | 1.749 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | tanL | 0.8592 ± 0.0122 | 0.711 | 1.721 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | tanL | 0.8654 ± 0.0126 | 0.705 | 1.687 |
| trees[prompt] | 1/R | 1.3268 ± 0.0177 | 0.859 | 1.914 |
| trees[shared] | 1/R | 1.3265 ± 0.0118 | 0.831 | 1.865 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 1/R | 1.3340 ± 0.0126 | 0.822 | 1.848 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 1/R | 1.3367 ± 0.0170 | 0.838 | 1.875 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 1/R | 1.3478 ± 0.0121 | 0.799 | 1.778 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 1/R | 1.3224 ± 0.0114 | 0.797 | 1.823 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 1/R | 1.3381 ± 0.0142 | 0.798 | 1.786 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 1/R | 1.3423 ± 0.0121 | 0.793 | 1.771 |
| trees[prompt] | φ0 | 1.4073 ± 0.0266 | 0.735 | 1.824 |
| trees[shared] | φ0 | 1.4038 ± 0.0238 | 0.703 | 1.751 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | φ0 | 1.4177 ± 0.0248 | 0.696 | 1.712 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | φ0 | 1.4213 ± 0.0234 | 0.700 | 1.711 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | φ0 | 1.4331 ± 0.0203 | 0.665 | 1.605 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | φ0 | 1.4037 ± 0.0193 | 0.612 | 1.586 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | φ0 | 1.4342 ± 0.0182 | 0.666 | 1.648 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | φ0 | 1.4254 ± 0.0184 | 0.627 | 1.554 |

| comparison | head | difference |
|---|---|---|
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | d0 | -0.0296 ± 0.0182 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | d0 | +0.0794 ± 0.0785 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | d0 | +0.0687 ± 0.0663 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.1256 ± 0.0393 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0548 ± 0.0458 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0203 ± 0.0772 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1473 ± 0.0259 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1855 ± 0.0368 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1403 ± 0.0211 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | z0 | -0.0073 ± 0.0044 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | z0 | +0.0016 ± 0.0052 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | z0 | +0.0050 ± 0.0047 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0298 ± 0.0063 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0130 ± 0.0057 * |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | z0 | -0.0109 ± 0.0050 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0385 ± 0.0081 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0128 ± 0.0055 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0074 ± 0.0054 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | tanL | -0.0095 ± 0.0058 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | tanL | +0.0043 ± 0.0041 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | tanL | +0.0074 ± 0.0054 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | -0.0189 ± 0.0077 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | -0.0047 ± 0.0073 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | tanL | -0.0016 ± 0.0066 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0238 ± 0.0063 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0043 ± 0.0059 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0104 ± 0.0069 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 1/R | -0.0116 ± 0.0037 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 1/R | +0.0014 ± 0.0046 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 1/R | -0.0055 ± 0.0028 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | +0.0072 ± 0.0085 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | +0.0098 ± 0.0070 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | 1/R | +0.0210 ± 0.0085 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | -0.0041 ± 0.0032 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0115 ± 0.0068 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0158 ± 0.0047 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | φ0 | -0.0140 ± 0.0096 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | φ0 | +0.0129 ± 0.0082 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | φ0 | -0.0077 ± 0.0101 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0103 ± 0.0113 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0140 ± 0.0121 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 minus trees[prompt] | φ0 | +0.0258 ± 0.0139 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | -0.0001 ± 0.0105 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0305 ± 0.0112 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0217 ± 0.0119 |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.17974 ± 0.00219 |
| trees[shared] | 0.18104 ± 0.00213 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 | 0.18200 ± 0.00214 |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 | 0.17961 ± 0.00218 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 | 0.17864 ± 0.00223 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 0.18440 ± 0.00223 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 0.18137 ± 0.00218 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 0.17806 ± 0.00220 |
| net_stretch_s1500_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0023 ± 0.0005 * |
| net_stretch_s3000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | +0.0001 ± 0.0005 |
| net_stretch_s6000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | +0.0011 ± 0.0004 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0034 ± 0.0005 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.0024 ± 0.0004 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0003 ± 0.0004 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -0.0018 ± 0.0003 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0030 ± 0.0004 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.0006 ± 0.0004 |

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
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +19.3 ± 0.2 * | +67.8 ± 1.5 * | +641.5 ± 16.0 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +12.9 ± 0.1 * | +45.0 ± 1.0 * | +616.8 ± 16.7 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +15.6 ± 0.2 * | +90.0 ± 2.5 * | +613.4 ± 17.0 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +12.5 ± 0.2 * | +79.8 ± 2.6 * | +543.8 ± 12.7 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -6.9 ± 0.2 * | +12.0 ± 2.2 * | -97.7 ± 8.0 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +14.0 ± 0.1 * | +60.9 ± 1.3 * | +633.4 ± 16.0 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +1.0 ± 0.2 * | +15.8 ± 1.0 * | +16.6 ± 6.6 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +15.8 ± 0.2 * | +75.5 ± 1.5 * | +612.1 ± 16.4 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.3 ± 0.2 | -14.5 ± 2.0 * | -1.4 ± 5.8 |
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
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +8.1 ± 8.9 | +98.6 ± 126.0 | +188.3 ± 141.9 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +5.8 ± 6.4 | +98.7 ± 117.5 | +107.3 ± 89.8 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +13.1 ± 10.1 | +88.4 ± 114.6 | +170.7 ± 133.7 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +19.9 ± 10.4 | +108.4 ± 120.6 | +144.2 ± 113.0 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +11.8 ± 11.7 | +9.8 ± 20.0 | -44.1 ± 29.4 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +13.8 ± 8.8 | +98.4 ± 133.0 | +251.9 ± 183.5 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +8.0 ± 8.7 | -0.3 ± 30.3 | +144.7 ± 94.6 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +7.2 ± 7.9 | +101.1 ± 96.1 | +119.0 ± 111.2 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -5.9 ± 10.3 | +12.7 ± 43.6 | -51.7 ± 25.2 * |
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
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -2157.9 ± 133.0 * | -4876.4 ± 239.1 * | -2170.5 ± 74.6 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -2158.7 ± 135.0 * | -4799.8 ± 233.1 * | -2158.3 ± 77.0 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -2197.5 ± 136.1 * | -4873.9 ± 230.6 * | -2196.7 ± 78.9 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1810.2 ± 118.1 * | -4160.7 ± 212.1 * | -1838.3 ± 61.6 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +347.8 ± 44.7 * | +715.7 ± 161.1 * | +332.1 ± 26.3 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -2186.1 ± 138.4 * | -4901.3 ± 245.7 * | -2166.3 ± 78.7 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -27.4 ± 31.7 | -101.4 ± 149.6 | -8.0 ± 18.8 |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -2193.3 ± 134.2 * | -4868.1 ± 264.1 * | -2163.7 ± 76.5 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +4.2 ± 29.2 | +5.8 ± 184.5 | +33.0 ± 18.0 |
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
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +23.4 ± 0.2 * | -32.1 ± 78.0 | -571.9 ± 23.6 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +15.4 ± 0.2 * | -92.2 ± 75.5 | -577.0 ± 25.0 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +19.1 ± 0.2 * | -199.1 ± 76.3 * | -589.5 ± 25.0 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +15.5 ± 0.2 * | +95.5 ± 76.0 | -504.0 ± 19.9 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -7.9 ± 0.2 * | +127.6 ± 33.5 * | +67.9 ± 8.2 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +17.6 ± 0.2 * | -96.7 ± 77.7 | -573.5 ± 24.8 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +2.3 ± 0.2 * | -4.6 ± 27.6 | +3.5 ± 5.7 |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +19.4 ± 0.2 * | -165.8 ± 78.0 * | -580.2 ± 24.0 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.3 ± 0.2 | +33.3 ± 28.0 | +9.4 ± 5.7 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | trees[prompt] | -105.1 ± 12.0 * | -446.9 ± 64.0 * | -238.6 ± 12.3 * |
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | trees[shared] | -90.7 ± 11.2 * | -422.6 ± 73.8 * | -231.5 ± 19.5 * |
| prompt | | trees[shared] minus trees[prompt] | +14.4 ± 6.1 * | +24.3 ± 38.0 | +7.1 ± 13.8 |
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -12.8 ± 9.9 | -51.9 ± 58.8 | -88.8 ± 6.7 * |
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -30.1 ± 11.3 * | -107.9 ± 67.9 | -105.0 ± 6.0 * |
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -25.8 ± 11.5 * | -60.4 ± 77.1 | -343.4 ± 18.0 * |
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -2.2 ± 7.4 | +28.4 ± 36.4 | -20.2 ± 3.5 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +10.6 ± 9.5 | +80.3 ± 60.5 | +68.6 ± 5.9 * |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | trees[prompt] | -99.0 ± 170.5 | -582.2 ± 406.4 | -141.8 ± 70.8 * |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | trees[shared] | -93.8 ± 145.3 | -570.9 ± 372.7 | -152.6 ± 71.1 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +5.2 ± 147.4 | +11.3 ± 166.5 | -10.9 ± 17.9 |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +73.7 ± 121.1 | -102.4 ± 496.0 | -294.4 ± 190.5 |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +52.1 ± 152.2 | -880.7 ± 706.8 | -270.1 ± 163.0 |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -68.2 ± 184.1 | -1325.1 ± 846.3 | -319.5 ± 138.0 * |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -10.4 ± 74.0 | -236.4 ± 158.9 | -54.6 ± 40.3 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -84.1 ± 129.8 | -134.0 ± 446.0 | +239.8 ± 153.0 |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | trees[prompt] | -389.5 ± 79.5 * | -2488.0 ± 696.1 * | -527.7 ± 43.1 * |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | trees[shared] | -292.6 ± 73.7 * | -1976.2 ± 670.9 * | -548.3 ± 80.9 * |
| displaced | | trees[shared] minus trees[prompt] | +96.9 ± 49.2 | +511.8 ± 402.8 | -20.6 ± 67.8 |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -36.4 ± 70.1 | -945.1 ± 466.3 * | -136.4 ± 23.5 * |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -56.5 ± 73.8 | -1089.1 ± 478.2 * | -160.2 ± 22.5 * |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -149.0 ± 96.6 | -2628.6 ± 871.4 * | -711.6 ± 52.8 * |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -17.9 ± 54.6 | -213.6 ± 272.7 | -35.6 ± 12.7 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +18.4 ± 68.0 | +731.5 ± 481.0 | +100.9 ± 19.5 * |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | trees[prompt] | -122.0 ± 11.4 * | -476.9 ± 72.8 * | -281.4 ± 11.7 * |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | trees[shared] | -111.1 ± 10.1 * | -456.0 ± 63.3 * | -279.3 ± 20.7 * |
| all matched | | trees[shared] minus trees[prompt] | +10.9 ± 6.7 | +20.8 ± 53.7 | +2.1 ± 15.3 |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -18.1 ± 10.1 | -80.8 ± 55.7 | -94.3 ± 6.4 * |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -40.5 ± 11.0 * | -134.6 ± 66.0 * | -111.4 ± 5.9 * |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -33.3 ± 12.8 * | -198.9 ± 86.6 * | -396.7 ± 16.7 * |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -5.0 ± 6.8 | +19.3 ± 44.7 | -22.2 ± 3.2 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +13.2 ± 9.9 | +100.0 ± 66.0 | +72.1 ± 5.3 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | trees[prompt] | -55.5 ± 4.6 * | -115.9 ± 25.4 * | -70.2 ± 4.1 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | trees[shared] | -54.7 ± 5.0 * | -89.7 ± 26.4 * | -66.7 ± 5.6 * |
| prompt | | trees[shared] minus trees[prompt] | +0.8 ± 2.4 | +26.2 ± 16.6 | +3.6 ± 3.7 |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -16.4 ± 3.9 * | -33.1 ± 26.1 | -30.6 ± 3.3 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -29.9 ± 4.5 * | -18.4 ± 26.9 | -32.2 ± 2.9 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -23.4 ± 4.9 * | -65.2 ± 28.4 * | -99.2 ± 7.2 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -0.1 ± 2.7 | -13.0 ± 17.7 | -5.8 ± 1.2 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +16.3 ± 4.1 * | +20.1 ± 25.8 | +24.9 ± 3.1 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -21.7 ± 4.7 * | -51.7 ± 34.4 | -156.2 ± 13.6 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +8.2 ± 3.4 * | -33.2 ± 28.5 | -123.9 ± 12.1 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -36.7 ± 4.9 * | -73.6 ± 27.6 * | -181.2 ± 13.4 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -13.3 ± 3.9 * | -8.4 ± 27.0 | -82.0 ± 9.2 * |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | trees[prompt] | -5.8 ± 55.4 | -194.4 ± 117.7 | -60.0 ± 15.3 * |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | trees[shared] | -4.9 ± 50.6 | -292.5 ± 148.0 | -58.1 ± 16.7 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.9 ± 29.4 | -98.1 ± 50.5 | +1.9 ± 5.1 |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +28.6 ± 61.3 | -99.6 ± 130.9 | -79.4 ± 54.9 |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -1.2 ± 66.0 | -199.7 ± 182.5 | -87.5 ± 59.8 |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +14.0 ± 68.8 | -423.6 ± 187.5 * | -116.4 ± 39.5 * |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -11.6 ± 20.9 | -24.8 ± 49.1 | -5.9 ± 12.5 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -40.2 ± 62.9 | +74.8 ± 113.0 | +73.5 ± 44.1 |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +18.8 ± 55.7 | -317.0 ± 533.6 | -327.2 ± 197.4 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +20.0 ± 57.2 | -117.3 ± 422.3 | -239.7 ± 141.5 |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +38.0 ± 55.5 | -341.8 ± 1568.2 | -680.1 ± 503.5 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +24.0 ± 52.1 | +81.8 ± 1576.6 | -563.7 ± 487.6 |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | trees[prompt] | -85.9 ± 23.0 * | -688.1 ± 156.2 * | -208.8 ± 19.0 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | trees[shared] | -106.7 ± 22.4 * | -453.7 ± 153.9 * | -187.4 ± 20.3 * |
| displaced | | trees[shared] minus trees[prompt] | -20.9 ± 15.5 | +234.4 ± 103.8 * | +21.4 ± 13.1 |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +2.9 ± 23.1 | -45.8 ± 135.2 | -51.4 ± 10.6 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -26.7 ± 22.9 | -249.9 ± 127.3 | -58.4 ± 9.0 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -16.4 ± 28.0 | -809.4 ± 206.3 * | -211.8 ± 22.1 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +12.5 ± 14.5 | +8.5 ± 78.0 | -16.1 ± 3.6 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +9.7 ± 23.5 | +54.2 ± 134.2 | +35.4 ± 10.0 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +41.6 ± 28.7 | -664.0 ± 234.2 * | -323.6 ± 45.4 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +68.3 ± 31.8 * | -414.0 ± 213.5 | -265.2 ± 42.3 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +29.2 ± 29.1 | -915.4 ± 251.2 * | -353.1 ± 50.9 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +45.6 ± 25.7 | -106.0 ± 190.8 | -141.3 ± 38.6 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | trees[prompt] | -60.4 ± 4.7 * | -119.0 ± 25.0 * | -87.1 ± 4.4 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | trees[shared] | -62.1 ± 4.2 * | -96.6 ± 23.8 * | -81.4 ± 5.6 * |
| all matched | | trees[shared] minus trees[prompt] | -1.7 ± 2.5 | +22.4 ± 15.6 | +5.7 ± 3.4 |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -12.8 ± 4.0 * | -7.8 ± 25.8 | -33.1 ± 3.1 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -26.7 ± 4.1 * | -24.9 ± 26.2 | -35.4 ± 2.7 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -26.0 ± 4.8 * | -41.8 ± 27.4 | -112.8 ± 6.8 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -5.5 ± 3.0 | -10.6 ± 21.3 | -7.0 ± 1.1 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +7.2 ± 4.2 | -2.8 ± 24.5 | +26.1 ± 2.8 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -20.3 ± 4.6 * | -34.0 ± 34.9 | -176.4 ± 13.8 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +6.4 ± 3.6 | -9.1 ± 33.3 | -141.0 ± 12.5 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -32.3 ± 5.0 * | -50.0 ± 31.0 | -201.9 ± 13.6 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -6.3 ± 3.8 | -8.2 ± 28.8 | -89.0 ± 9.4 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 54.9 / 197.0 / 151.6 | trees[prompt] | -1.0 ± 0.2 * | -5.5 ± 1.2 * | -11.1 ± 1.3 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | trees[shared] | -0.8 ± 0.2 * | -5.3 ± 0.9 * | -9.0 ± 1.0 * |
| prompt | | trees[shared] minus trees[prompt] | +0.2 ± 0.1 | +0.2 ± 1.0 | +2.1 ± 0.6 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.1 ± 0.2 | -1.0 ± 1.1 | -11.1 ± 3.2 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -0.2 ± 0.2 | -1.9 ± 1.3 | -13.3 ± 2.7 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.6 ± 0.2 * | -1.4 ± 1.5 | -13.6 ± 3.3 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +0.2 ± 0.2 | +1.4 ± 1.3 | -5.4 ± 3.5 |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.3 ± 0.2 | +2.4 ± 1.3 | +5.7 ± 1.3 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +0.1 ± 0.2 | +1.3 ± 1.4 | -11.8 ± 3.5 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.2 ± 0.2 | +3.2 ± 1.3 * | +1.5 ± 1.4 |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -0.3 ± 0.2 | -1.2 ± 1.3 | -15.8 ± 3.5 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.3 ± 0.2 | +0.2 ± 1.4 | -2.2 ± 1.4 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | trees[prompt] | +2.5 ± 2.9 | -1.2 ± 6.6 | -2.8 ± 2.2 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | trees[shared] | +2.6 ± 3.1 | +0.7 ± 5.7 | -9.8 ± 7.6 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.2 ± 1.6 | +1.9 ± 4.1 | -7.0 ± 5.5 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +1.5 ± 1.8 | +1.3 ± 9.5 | -8.9 ± 11.1 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +1.6 ± 2.1 | +2.4 ± 9.2 | -6.6 ± 8.0 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +2.0 ± 3.0 | +6.7 ± 12.8 | -9.2 ± 11.6 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +1.5 ± 2.3 | +6.1 ± 18.1 | -20.4 ± 11.1 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -0.0 ± 1.9 | +4.8 ± 25.7 | -11.5 ± 7.0 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +2.6 ± 2.2 | -4.9 ± 46.0 | +4.2 ± 25.4 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +1.0 ± 2.1 | -7.3 ± 38.7 | +10.8 ± 18.5 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +3.3 ± 3.7 | -2.9 ± 15.0 | -26.8 ± 14.9 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +1.3 ± 3.5 | -9.6 ± 22.1 | -17.6 ± 7.9 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | trees[prompt] | -89.3 ± 6.8 * | -274.6 ± 34.4 * | -84.5 ± 5.5 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | trees[shared] | -70.5 ± 6.3 * | -173.2 ± 35.3 * | -59.2 ± 3.2 * |
| displaced | | trees[shared] minus trees[prompt] | +18.8 ± 4.5 * | +101.5 ± 27.4 * | +25.3 ± 3.2 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -109.2 ± 8.5 * | -608.7 ± 46.5 * | -174.5 ± 15.5 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -113.2 ± 8.2 * | -601.8 ± 47.0 * | -179.7 ± 15.0 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -128.1 ± 8.8 * | -635.2 ± 52.1 * | -185.0 ± 15.6 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -117.6 ± 8.5 * | -583.8 ± 50.1 * | -154.7 ± 17.0 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -8.4 ± 5.0 | +24.9 ± 33.4 | +19.8 ± 6.0 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -118.5 ± 8.4 * | -649.0 ± 54.4 * | -181.9 ± 16.7 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -5.3 ± 4.4 | -47.1 ± 30.6 | -2.2 ± 6.9 |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -128.4 ± 8.5 * | -682.9 ± 51.7 * | -184.0 ± 16.7 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -0.3 ± 4.4 | -47.8 ± 42.7 | +0.9 ± 6.2 |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | trees[prompt] | -2.0 ± 0.2 * | -48.3 ± 3.8 * | -28.7 ± 1.6 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | trees[shared] | -1.6 ± 0.2 * | -36.1 ± 3.0 * | -20.7 ± 1.0 * |
| all matched | | trees[shared] minus trees[prompt] | +0.4 ± 0.1 * | +12.2 ± 2.4 * | +8.0 ± 0.9 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | net_stretch_s1500_dist0.5_cs[prompt]|qat8 | -1.2 ± 0.2 * | -55.0 ± 4.5 * | -53.4 ± 4.2 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | net_stretch_s3000_dist0.5_cs[prompt]|qat8 | -1.5 ± 0.2 * | -60.2 ± 4.7 * | -55.9 ± 4.1 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | net_stretch_s6000_dist0.5_cs[prompt]|qat8 | -1.8 ± 0.3 * | -65.3 ± 4.8 * | -57.5 ± 4.3 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1.0 ± 0.2 * | -51.0 ± 4.8 * | -45.2 ± 4.6 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[prompt]|qat8 | +0.2 ± 0.2 | +3.9 ± 3.2 | +8.2 ± 1.8 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -0.9 ± 0.2 * | -61.5 ± 4.9 * | -55.7 ± 4.5 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[prompt]|qat8 | +0.6 ± 0.2 * | -1.3 ± 3.0 | +0.2 ± 1.9 |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1.6 ± 0.2 * | -65.8 ± 5.3 * | -58.3 ± 4.7 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[prompt]|qat8 | +0.1 ± 0.2 | -0.6 ± 2.8 | -0.9 ± 1.8 |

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
| net_stretch_s1500_dist0.5_cs[displaced] | qat8 | z0 width, start radius | d0 corr. prompt, tanL corr. prompt, tanL corr. displaced, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[displaced] | qat8 | none | φ0 width, d0 corr. prompt, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[displaced] | qat8 | none | φ0 width, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced |
| net_stretch_s1500_dist0.5_cs[shared] | qat8 | z0 width, tanL width, start radius | d0 width, d0 corr. prompt, 1/R corr. prompt |
| net_stretch_s3000_dist0.5_cs[shared] | qat8 | start radius | d0 width, φ0 width, d0 corr. prompt, 1/R corr. prompt, 1/R corr. b/c daughters |
| net_stretch_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, tanL width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6094 ± 0.0857 | 0.906 | 2.036 |
| trees, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees[shared] | d0 | 1.4154 ± 0.0788 | 0.837 | 2.287 |
| trees, around their d0 estimate[shared] | d0 | 1.4216 ± 0.0839 | 0.820 | 2.264 |
| trees s500, around their d0 estimate[shared] | d0 | 1.4676 ± 0.0789 | 0.771 | 2.457 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | d0 | 1.7690 ± 0.0877 | 0.777 | 2.044 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | d0 | 1.7828 ± 0.0859 | 0.774 | 2.023 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | d0 | 1.8169 ± 0.0878 | 0.787 | 2.140 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | d0 | 1.5789 ± 0.0856 | 0.774 | 2.108 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | d0 | 1.6611 ± 0.0841 | 0.734 | 2.009 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | d0 | 1.6680 ± 0.0853 | 0.771 | 2.269 |
| trees[displaced] | z0 | 1.8221 ± 0.0838 | 0.868 | 1.924 |
| trees[shared] | z0 | 1.6968 ± 0.0847 | 0.816 | 1.970 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | z0 | 1.7703 ± 0.0822 | 0.784 | 1.783 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | z0 | 1.7729 ± 0.0907 | 0.800 | 1.869 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | z0 | 1.7922 ± 0.0855 | 0.811 | 1.823 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | z0 | 1.6065 ± 0.0806 | 0.745 | 1.845 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | z0 | 1.7005 ± 0.0807 | 0.742 | 1.820 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | z0 | 1.7306 ± 0.0831 | 0.795 | 1.858 |
| trees[displaced] | tanL | 1.1688 ± 0.0754 | 0.895 | 1.951 |
| trees[shared] | tanL | 1.1205 ± 0.0537 | 0.885 | 1.982 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | tanL | 1.1593 ± 0.0715 | 0.832 | 1.867 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | tanL | 1.1677 ± 0.0713 | 0.841 | 1.898 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | tanL | 1.1806 ± 0.0699 | 0.851 | 1.897 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | tanL | 1.0583 ± 0.0589 | 0.811 | 1.913 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | tanL | 1.1306 ± 0.0574 | 0.833 | 1.882 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | tanL | 1.1549 ± 0.0552 | 0.792 | 1.826 |
| trees[displaced] | 1/R | 0.9120 ± 0.1024 | 0.882 | 2.052 |
| trees[shared] | 1/R | 0.8408 ± 0.0913 | 0.790 | 2.125 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 1/R | 0.9862 ± 0.0611 | 0.841 | 1.834 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 1/R | 1.0171 ± 0.0595 | 0.814 | 1.841 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 1/R | 0.9760 ± 0.0872 | 0.828 | 1.832 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 1/R | 0.9007 ± 0.0552 | 0.774 | 2.038 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 1/R | 0.9514 ± 0.0539 | 0.789 | 1.909 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 1/R | 0.9431 ± 0.0665 | 0.802 | 1.905 |
| trees[displaced] | φ0 | 1.1494 ± 0.0733 | 0.894 | 2.113 |
| trees[shared] | φ0 | 1.0469 ± 0.0683 | 0.847 | 2.428 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | φ0 | 1.1767 ± 0.0697 | 0.857 | 1.973 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | φ0 | 1.1919 ± 0.0693 | 0.831 | 1.936 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | φ0 | 1.2042 ± 0.0718 | 0.860 | 1.991 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | φ0 | 1.1168 ± 0.0653 | 0.828 | 2.201 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | φ0 | 1.1332 ± 0.0673 | 0.846 | 2.204 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | φ0 | 1.1540 ± 0.0673 | 0.834 | 2.167 |

| comparison | head | difference |
|---|---|---|
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | d0 | -0.1902 ± 0.0198 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | d0 | -0.1217 ± 0.0157 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | d0 | -0.1489 ± 0.0203 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0239 ± 0.0138 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0102 ± 0.0129 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0239 ± 0.0162 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1113 ± 0.0301 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1935 ± 0.0330 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.2004 ± 0.0332 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | z0 | -0.1637 ± 0.0141 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | z0 | -0.0723 ± 0.0318 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | z0 | -0.0616 ± 0.0188 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | -0.0518 ± 0.0149 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | -0.0492 ± 0.0282 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | -0.0299 ± 0.0179 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0902 ± 0.0166 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | +0.0038 ± 0.0215 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | +0.0339 ± 0.0191 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | tanL | -0.1010 ± 0.0225 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | tanL | -0.0370 ± 0.0256 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | tanL | -0.0256 ± 0.0279 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | -0.0095 ± 0.0154 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | -0.0011 ± 0.0113 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | +0.0118 ± 0.0130 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0622 ± 0.0265 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0101 ± 0.0197 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0344 ± 0.0148 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 1/R | -0.0855 ± 0.0220 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 1/R | -0.0657 ± 0.0140 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 1/R | -0.0328 ± 0.0311 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0743 ± 0.0616 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.1052 ± 0.0674 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0640 ± 0.0681 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0599 ± 0.0594 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.1106 ± 0.0650 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.1023 ± 0.0418 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | φ0 | -0.0599 ± 0.0142 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | φ0 | -0.0586 ± 0.0121 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | φ0 | -0.0501 ± 0.0137 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | +0.0273 ± 0.0211 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | +0.0425 ± 0.0184 * |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | +0.0548 ± 0.0187 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0700 ± 0.0355 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0864 ± 0.0327 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.1072 ± 0.0347 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37586 ± 0.00985 |
| trees[shared] | 0.38023 ± 0.00919 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 0.39087 ± 0.01054 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 0.38344 ± 0.01017 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 0.37703 ± 0.01079 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 0.40517 ± 0.01122 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 0.39477 ± 0.01087 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 0.38388 ± 0.01125 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0150 ± 0.0046 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0076 ± 0.0041 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0012 ± 0.0045 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0249 ± 0.0045 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -0.0143 ± 0.0031 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0145 ± 0.0044 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -0.0113 ± 0.0034 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0036 ± 0.0042 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -0.0068 ± 0.0035 |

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
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1835.9 ± 154.2 * | -1987.8 ± 606.5 * | -1051.7 ± 89.8 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -2118.3 ± 159.5 * | -2096.1 ± 638.9 * | -1289.7 ± 100.2 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -2218.2 ± 165.7 * | -2315.3 ± 725.1 * | -1314.8 ± 114.9 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1027.7 ± 191.4 * | -728.1 ± 620.5 | -455.8 ± 100.4 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +808.2 ± 152.6 * | +1259.8 ± 659.9 | +595.8 ± 96.1 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1681.4 ± 152.5 * | -1535.9 ± 717.2 * | -1015.3 ± 101.3 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +436.9 ± 160.8 * | +560.2 ± 552.9 | +274.5 ± 79.7 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -2014.7 ± 157.6 * | -1867.8 ± 691.1 * | -995.8 ± 112.4 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +203.5 ± 149.1 | +447.6 ± 687.1 | +319.0 ± 103.8 * |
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
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -47.2 ± 641.4 | +2118.5 ± 1647.7 | +516.6 ± 392.6 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -1561.4 ± 838.6 | +3736.8 ± 2008.5 | +493.4 ± 389.4 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -1021.9 ± 824.2 | +2462.8 ± 2388.0 | +15.5 ± 440.5 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +281.4 ± 817.1 | +1013.8 ± 2140.0 | +470.0 ± 563.6 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +328.5 ± 840.6 | -1104.7 ± 2101.3 | -46.6 ± 452.4 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | +225.7 ± 612.9 | +952.7 ± 1056.5 | -97.1 ± 264.1 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +1787.1 ± 809.4 * | -2784.0 ± 1977.5 | -590.5 ± 371.1 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | +820.1 ± 884.6 | +2325.1 ± 1549.3 | +91.2 ± 276.2 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +1842.1 ± 822.6 * | -137.7 ± 1705.7 | +75.7 ± 349.2 |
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
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -459.9 ± 248.4 | +1.6 ± 957.1 | -458.1 ± 140.8 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -473.9 ± 283.9 | -855.6 ± 988.6 | -642.6 ± 188.3 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -586.6 ± 270.7 * | -204.4 ± 1111.1 | -475.8 ± 227.5 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -226.1 ± 213.2 | -150.7 ± 980.2 | +115.6 ± 156.9 |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +233.8 ± 243.6 | -152.3 ± 944.2 | +573.8 ± 173.3 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -369.6 ± 211.4 | -1188.4 ± 849.0 | -606.5 ± 159.4 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +104.3 ± 203.3 | -332.8 ± 834.1 | +36.2 ± 172.0 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -550.3 ± 213.5 * | -568.8 ± 1044.2 | -491.8 ± 192.7 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +36.4 ± 186.8 | -364.5 ± 812.6 | -16.0 ± 232.0 |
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
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1650.3 ± 118.7 * | -1281.3 ± 500.5 * | -871.7 ± 74.6 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -1876.5 ± 126.7 * | -1737.5 ± 546.9 * | -1093.1 ± 93.1 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -1974.3 ± 137.9 * | -1516.6 ± 637.8 * | -1058.0 ± 111.3 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -987.3 ± 146.4 * | -759.1 ± 463.0 | -282.7 ± 79.2 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +663.0 ± 124.4 * | +522.3 ± 503.8 | +589.0 ± 84.7 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1519.7 ± 125.5 * | -1319.4 ± 516.1 * | -892.1 ± 87.2 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +356.7 ± 124.9 * | +418.2 ± 479.7 | +201.0 ± 85.2 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1741.1 ± 110.7 * | -1415.8 ± 584.0 * | -843.5 ± 108.2 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +233.2 ± 122.4 | +100.8 ± 562.9 | +214.6 ± 112.4 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 27921.4 / 94919.6 / 42992.1 | trees[displaced] | -11252.5 ± 754.8 * | -29886.8 ± 3136.5 * | -14290.3 ± 749.7 * |
| prompt (2,334) | 27921.4 / 94919.6 / 42992.1 | trees[shared] | -9073.9 ± 691.9 * | -16848.6 ± 2205.7 * | -8194.4 ± 352.6 * |
| prompt | | trees[shared] minus trees[displaced] | +2178.7 ± 474.6 * | +13038.3 ± 2685.4 * | +6095.9 ± 504.7 * |
| prompt (2,334) | 27921.4 / 94919.6 / 42992.1 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -273.3 ± 355.7 | -564.6 ± 1125.1 | -67.5 ± 96.5 |
| b/c daughters (123) | 34747.5 / 102374.1 / 50245.1 | trees[displaced] | -8384.4 ± 5461.3 | -22453.8 ± 14344.6 | -15264.7 ± 4786.7 * |
| b/c daughters (123) | 34747.5 / 102374.1 / 50245.1 | trees[shared] | -5646.7 ± 4955.5 | -9346.3 ± 6402.3 | -8025.4 ± 2103.4 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +2737.7 ± 2446.0 | +13107.4 ± 12834.8 | +7239.3 ± 3160.5 * |
| b/c daughters (123) | 34747.5 / 102374.1 / 50245.1 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -347.1 ± 1413.9 | -842.9 ± 1537.1 | +193.0 ± 633.3 |
| displaced (1,019) | 16548.5 / 86768.5 / 35378.0 | trees[displaced] | -3710.1 ± 959.0 * | -29101.9 ± 5609.7 * | -9176.1 ± 1682.0 * |
| displaced (1,019) | 16548.5 / 86768.5 / 35378.0 | trees[shared] | -2562.5 ± 807.6 * | -19883.1 ± 4174.3 * | -6001.1 ± 822.1 * |
| displaced | | trees[shared] minus trees[displaced] | +1147.6 ± 671.8 | +9218.8 ± 4146.6 * | +3175.0 ± 1035.7 * |
| displaced (1,019) | 16548.5 / 86768.5 / 35378.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -140.2 ± 535.4 | -719.6 ± 1309.4 | -188.6 ± 173.3 |
| all matched (3,353) | 25030.0 / 92037.1 / 40828.6 | trees[displaced] | -9679.2 ± 699.8 * | -28349.1 ± 2409.7 * | -12862.9 ± 737.7 * |
| all matched (3,353) | 25030.0 / 92037.1 / 40828.6 | trees[shared] | -8034.6 ± 554.6 * | -18322.5 ± 2169.4 * | -7584.7 ± 350.9 * |
| all matched | | trees[shared] minus trees[displaced] | +1644.7 ± 395.2 * | +10026.6 ± 2482.8 * | +5278.2 ± 458.7 * |
| all matched (3,353) | 25030.0 / 92037.1 / 40828.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -617.3 ± 395.9 | -1239.6 ± 829.0 | -99.1 ± 88.1 |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | trees[displaced] | -3038.6 ± 164.0 * | -6384.1 ± 558.0 * | -3099.5 ± 136.9 * |
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | trees[shared] | -2378.0 ± 166.0 * | -4155.6 ± 434.9 * | -2128.3 ± 86.7 * |
| prompt | | trees[shared] minus trees[displaced] | +660.6 ± 114.7 * | +2228.5 ± 336.9 * | +971.2 ± 75.9 * |
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -2872.0 ± 187.1 * | -4077.8 ± 532.0 * | -2314.8 ± 165.6 * |
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -68.3 ± 109.1 | -60.1 ± 252.9 | -24.2 ± 32.3 |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +2803.7 ± 178.9 * | +4017.6 ± 602.0 * | +2290.6 ± 162.4 * |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | trees[displaced] | -2117.7 ± 1415.1 | -6636.2 ± 3492.0 | -3070.2 ± 1159.5 * |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | trees[shared] | -1399.4 ± 1113.5 | -5834.6 ± 2049.9 * | -2148.9 ± 579.4 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +718.3 ± 642.3 | +801.6 ± 2454.6 | +921.4 ± 674.4 |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1577.7 ± 1311.6 | -6440.0 ± 3905.2 | -2452.9 ± 1289.0 |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -599.4 ± 425.8 | -484.8 ± 493.4 | +52.8 ± 183.6 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +978.3 ± 1203.7 | +5955.1 ± 3894.9 | +2505.7 ± 1345.3 |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | trees[displaced] | -638.2 ± 278.3 * | -4217.7 ± 993.5 * | -1771.5 ± 362.2 * |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | trees[shared] | -429.2 ± 244.9 | -3236.5 ± 842.3 * | -1442.7 ± 204.8 * |
| displaced | | trees[shared] minus trees[displaced] | +209.0 ± 137.4 | +981.2 ± 493.2 | +328.8 ± 185.7 |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -746.4 ± 286.7 * | -2905.0 ± 1091.2 * | -1383.4 ± 346.5 * |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +97.3 ± 128.6 | +316.3 ± 453.6 | -59.9 ± 52.6 |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +843.7 ± 286.3 * | +3221.3 ± 1045.8 * | +1323.4 ± 351.2 * |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | trees[displaced] | -2589.6 ± 149.6 * | -6235.4 ± 496.5 * | -2738.8 ± 139.3 * |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | trees[shared] | -2074.4 ± 141.6 * | -4108.3 ± 432.7 * | -1942.3 ± 85.0 * |
| all matched | | trees[shared] minus trees[displaced] | +515.2 ± 93.5 * | +2127.1 ± 270.4 * | +796.5 ± 75.0 * |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -2475.4 ± 152.9 * | -4204.3 ± 516.8 * | -2063.6 ± 144.5 * |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -205.9 ± 96.3 * | -440.3 ± 223.4 | -33.0 ± 28.2 |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +2269.6 ± 136.7 * | +3764.0 ± 508.7 * | +2030.7 ± 144.5 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | trees[displaced] | -194.0 ± 13.2 * | -208.0 ± 43.1 * | -113.3 ± 8.1 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | trees[shared] | -153.3 ± 14.1 * | -149.2 ± 39.3 * | -90.5 ± 6.7 * |
| prompt | | trees[shared] minus trees[displaced] | +40.7 ± 8.3 * | +58.9 ± 31.1 | +22.8 ± 3.9 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -154.2 ± 14.0 * | -175.2 ± 44.9 * | -122.5 ± 11.5 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -195.2 ± 15.2 * | -191.2 ± 43.6 * | -149.5 ± 12.7 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -213.6 ± 14.8 * | -226.8 ± 51.3 * | -172.6 ± 12.3 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -94.1 ± 12.3 * | -80.8 ± 38.5 * | -61.3 ± 6.2 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +60.1 ± 11.1 * | +94.4 ± 53.1 | +61.2 ± 9.6 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -144.6 ± 15.3 * | -137.5 ± 43.4 * | -117.6 ± 8.5 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +50.5 ± 12.8 * | +53.7 ± 38.2 | +31.9 ± 8.4 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -163.7 ± 16.1 * | -177.1 ± 57.5 * | -134.7 ± 12.2 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +49.9 ± 11.0 * | +49.7 ± 54.0 | +37.9 ± 8.6 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | trees[displaced] | -117.0 ± 34.5 * | -49.9 ± 64.1 | -78.7 ± 26.0 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | trees[shared] | -83.3 ± 28.4 * | +21.1 ± 53.2 | -34.5 ± 9.9 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +33.8 ± 25.9 | +71.0 ± 36.5 | +44.2 ± 23.0 |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -41.3 ± 52.0 | +2.9 ± 230.9 | +110.1 ± 62.7 |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -191.8 ± 49.6 * | +355.3 ± 196.8 | +83.8 ± 39.4 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -158.2 ± 59.6 * | -16.1 ± 154.0 | +17.5 ± 35.8 |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -33.5 ± 57.2 | -86.6 ± 129.6 | +49.3 ± 45.3 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +7.9 ± 53.5 | -89.5 ± 229.4 | -60.9 ± 34.4 |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -91.7 ± 42.4 * | +3.9 ± 93.7 | -15.4 ± 27.1 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +100.1 ± 35.9 * | -351.4 ± 147.7 * | -99.2 ± 21.9 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -89.0 ± 63.5 | +19.0 ± 125.3 | +0.8 ± 35.0 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +69.3 ± 59.8 | +35.1 ± 114.6 | -16.7 ± 21.8 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | trees[displaced] | -63.8 ± 13.7 * | -134.6 ± 74.8 | -37.3 ± 15.2 * |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | trees[shared] | -31.3 ± 12.1 * | -75.3 ± 64.2 | -21.4 ± 8.6 * |
| displaced | | trees[shared] minus trees[displaced] | +32.5 ± 12.0 * | +59.3 ± 48.6 | +15.9 ± 8.3 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -47.8 ± 20.4 * | -115.4 ± 112.5 | -14.9 ± 18.9 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -56.9 ± 17.0 * | -115.8 ± 121.7 | -20.6 ± 20.3 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -42.6 ± 20.8 * | -103.2 ± 108.6 | -18.0 ± 26.4 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -26.5 ± 14.3 | -75.9 ± 89.4 | +3.8 ± 9.3 |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +21.2 ± 18.3 | +39.5 ± 111.4 | +18.6 ± 14.6 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -23.0 ± 17.3 | -24.4 ± 110.7 | -30.9 ± 13.2 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +33.9 ± 17.7 | +91.4 ± 113.2 | -10.3 ± 13.2 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -40.3 ± 17.8 * | -93.8 ± 100.7 | -31.6 ± 16.4 |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +2.3 ± 16.0 | +9.4 ± 121.2 | -13.6 ± 22.2 |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | trees[displaced] | -156.7 ± 11.2 * | -183.2 ± 36.0 * | -88.7 ± 6.9 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | trees[shared] | -121.3 ± 11.4 * | -135.2 ± 33.3 * | -68.2 ± 5.4 * |
| all matched | | trees[shared] minus trees[displaced] | +35.3 ± 7.3 * | +47.9 ± 28.3 | +20.5 ± 3.6 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -124.9 ± 12.4 * | -133.3 ± 42.8 * | -87.1 ± 10.7 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -153.5 ± 13.1 * | -187.7 ± 39.0 * | -106.6 ± 12.5 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -168.3 ± 13.7 * | -198.4 ± 45.3 * | -120.4 ± 14.3 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -75.8 ± 10.6 * | -65.1 ± 36.2 | -40.4 ± 5.4 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +49.1 ± 10.1 * | +68.2 ± 48.9 | +46.7 ± 8.5 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -113.6 ± 12.5 * | -133.0 ± 42.0 * | -89.3 ± 7.9 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +39.9 ± 9.4 * | +54.6 ± 41.6 | +17.3 ± 7.9 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -132.3 ± 14.0 * | -170.2 ± 47.0 * | -100.8 ± 11.1 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +36.0 ± 9.6 * | +28.2 ± 44.7 | +19.6 ± 10.7 |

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
| net_stretch_s1500_dist0.5_cs[displaced] | qat8 | d0 width, tanL width, start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[displaced] | qat8 | start radius | 1/R width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters |
| net_stretch_s6000_dist0.5_cs[displaced] | qat8 | none | 1/R width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced |
| net_stretch_s1500_dist0.5_cs[shared] | qat8 | z0 width, tanL width, start radius | d0 width, φ0 width, d0 corr. prompt, d0 corr. displaced, z0 corr. prompt, z0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[shared] | qat8 | none | d0 width, z0 width, tanL width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, z0 width, tanL width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. b/c daughters, 1/R corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.8475 ± 0.0708 | 0.902 | 1.983 |
| trees, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees s500, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees[shared] | d0 | 1.6802 ± 0.0688 | 0.813 | 2.259 |
| trees, around their d0 estimate[shared] | d0 | 1.6896 ± 0.0694 | 0.809 | 2.163 |
| trees s500, around their d0 estimate[shared] | d0 | 1.7532 ± 0.0693 | 0.787 | 2.339 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | d0 | 2.0097 ± 0.0700 | 0.774 | 2.028 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | d0 | 2.0292 ± 0.0713 | 0.761 | 1.965 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | d0 | 2.0498 ± 0.0709 | 0.775 | 2.017 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | d0 | 1.8244 ± 0.0696 | 0.759 | 2.045 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | d0 | 1.9086 ± 0.0683 | 0.714 | 1.994 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | d0 | 1.9334 ± 0.0678 | 0.763 | 2.160 |
| trees[displaced] | z0 | 1.9884 ± 0.0741 | 0.895 | 1.919 |
| trees[shared] | z0 | 1.8996 ± 0.0703 | 0.834 | 2.014 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | z0 | 1.9459 ± 0.0711 | 0.819 | 1.855 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | z0 | 1.9938 ± 0.0693 | 0.836 | 1.850 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | z0 | 1.9957 ± 0.0709 | 0.841 | 1.810 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | z0 | 1.8378 ± 0.0691 | 0.754 | 1.855 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | z0 | 1.9288 ± 0.0700 | 0.783 | 1.819 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | z0 | 1.9271 ± 0.0690 | 0.823 | 1.889 |
| trees[displaced] | tanL | 1.4188 ± 0.0542 | 0.911 | 1.883 |
| trees[shared] | tanL | 1.3157 ± 0.0540 | 0.883 | 1.962 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | tanL | 1.3806 ± 0.0541 | 0.854 | 1.828 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | tanL | 1.4142 ± 0.0526 | 0.862 | 1.835 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | tanL | 1.4217 ± 0.0538 | 0.875 | 1.775 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | tanL | 1.2820 ± 0.0536 | 0.837 | 1.876 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | tanL | 1.3494 ± 0.0545 | 0.868 | 1.843 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | tanL | 1.3423 ± 0.0549 | 0.814 | 1.746 |
| trees[displaced] | 1/R | 1.0723 ± 0.0568 | 0.882 | 1.990 |
| trees[shared] | 1/R | 0.9751 ± 0.0591 | 0.792 | 2.121 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 1/R | 1.1050 ± 0.0481 | 0.838 | 1.906 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 1/R | 1.1293 ± 0.0490 | 0.813 | 1.795 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 1/R | 1.1437 ± 0.0482 | 0.828 | 1.821 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 1/R | 1.0280 ± 0.0468 | 0.778 | 2.041 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 1/R | 1.0750 ± 0.0466 | 0.796 | 1.960 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 1/R | 1.0834 ± 0.0479 | 0.805 | 1.933 |
| trees[displaced] | φ0 | 1.3599 ± 0.0552 | 0.899 | 2.045 |
| trees[shared] | φ0 | 1.2563 ± 0.0512 | 0.847 | 2.301 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | φ0 | 1.3637 ± 0.0539 | 0.862 | 1.903 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | φ0 | 1.3744 ± 0.0558 | 0.833 | 1.798 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | φ0 | 1.3804 ± 0.0553 | 0.869 | 1.895 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | φ0 | 1.3118 ± 0.0515 | 0.837 | 2.136 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | φ0 | 1.3304 ± 0.0519 | 0.850 | 2.073 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | φ0 | 1.3387 ± 0.0521 | 0.849 | 2.030 |

| comparison | head | difference |
|---|---|---|
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | d0 | -0.1852 ± 0.0117 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | d0 | -0.1207 ± 0.0096 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | d0 | -0.1165 ± 0.0135 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0253 ± 0.0104 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0058 ± 0.0115 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0149 ± 0.0128 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0713 ± 0.0137 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1554 ± 0.0132 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1802 ± 0.0127 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | z0 | -0.1081 ± 0.0154 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | z0 | -0.0650 ± 0.0117 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | z0 | -0.0686 ± 0.0142 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | -0.0425 ± 0.0224 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | +0.0054 ± 0.0197 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | +0.0073 ± 0.0196 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0618 ± 0.0133 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | +0.0292 ± 0.0116 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | +0.0275 ± 0.0108 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | tanL | -0.0985 ± 0.0162 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | tanL | -0.0649 ± 0.0100 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | tanL | -0.0794 ± 0.0119 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | -0.0383 ± 0.0148 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | -0.0046 ± 0.0132 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | +0.0029 ± 0.0146 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0337 ± 0.0095 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0337 ± 0.0085 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0266 ± 0.0079 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 1/R | -0.0770 ± 0.0125 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 1/R | -0.0543 ± 0.0114 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 1/R | -0.0602 ± 0.0114 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0327 ± 0.0237 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0570 ± 0.0252 * |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0713 ± 0.0224 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0529 ± 0.0312 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0999 ± 0.0282 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.1083 ± 0.0228 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | φ0 | -0.0519 ± 0.0077 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | φ0 | -0.0440 ± 0.0073 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | φ0 | -0.0417 ± 0.0084 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | +0.0038 ± 0.0102 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | +0.0145 ± 0.0091 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | +0.0206 ± 0.0109 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0555 ± 0.0111 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0741 ± 0.0101 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0824 ± 0.0100 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37192 ± 0.00719 |
| trees[shared] | 0.38006 ± 0.00704 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 0.38392 ± 0.00745 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 0.37861 ± 0.00746 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 0.37274 ± 0.00729 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 0.39573 ± 0.00721 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 0.38443 ± 0.00752 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 0.37896 ± 0.00759 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0120 ± 0.0031 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0067 ± 0.0028 * |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0008 ± 0.0027 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0157 ± 0.0025 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -0.0118 ± 0.0019 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0044 ± 0.0025 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -0.0058 ± 0.0020 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0011 ± 0.0025 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -0.0062 ± 0.0026 * |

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
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1792.1 ± 104.1 * | -2988.5 ± 438.3 * | -1107.5 ± 68.1 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -1955.3 ± 133.6 * | -4412.7 ± 439.7 * | -1458.9 ± 83.6 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -2163.7 ± 130.8 * | -4922.9 ± 491.3 * | -1560.8 ± 98.7 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -919.8 ± 126.7 * | -1628.7 ± 456.3 * | -384.3 ± 74.8 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +872.3 ± 112.9 * | +1359.8 ± 454.0 * | +723.2 ± 76.8 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1555.5 ± 105.2 * | -3096.1 ± 490.7 * | -1089.7 ± 87.8 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +399.8 ± 115.3 * | +1316.6 ± 373.6 * | +369.2 ± 61.8 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1900.7 ± 106.1 * | -3321.8 ± 444.3 * | -1270.6 ± 83.0 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +263.1 ± 116.4 * | +1601.2 ± 374.5 * | +290.2 ± 67.1 * |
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
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1340.3 ± 577.8 * | +595.7 ± 1425.5 | -185.2 ± 262.8 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -1682.6 ± 773.7 * | +171.8 ± 1709.0 | -68.1 ± 311.6 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -1680.1 ± 643.4 * | -1291.6 ± 2231.4 | -125.2 ± 370.2 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -953.2 ± 575.2 | +1318.2 ± 1910.6 | +179.2 ± 296.3 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +387.1 ± 571.2 | +722.5 ± 1669.0 | +364.4 ± 249.3 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -844.9 ± 717.3 | +2371.7 ± 1348.9 | +243.4 ± 264.4 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +837.7 ± 616.3 | +2199.9 ± 1513.6 | +311.5 ± 254.9 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -849.3 ± 617.4 | +2204.9 ± 1278.3 | +43.3 ± 207.9 |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +830.9 ± 497.3 | +3496.5 ± 1612.7 * | +168.5 ± 287.1 |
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
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -992.7 ± 170.8 * | -2081.0 ± 672.0 * | -668.2 ± 89.7 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -888.6 ± 171.2 * | -1791.5 ± 776.0 * | -704.0 ± 89.8 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -848.3 ± 188.1 * | -2086.5 ± 871.6 * | -753.5 ± 126.4 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -624.9 ± 160.7 * | -969.1 ± 852.7 | -181.2 ± 102.2 |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +367.9 ± 137.4 * | +1111.9 ± 862.0 | +487.0 ± 119.9 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -773.8 ± 162.3 * | -1269.2 ± 691.2 | -543.5 ± 122.6 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +114.8 ± 141.1 | +522.3 ± 804.9 | +160.5 ± 123.3 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -845.0 ± 156.3 * | -2005.2 ± 709.0 * | -492.9 ± 111.4 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +3.3 ± 114.5 | +81.3 ± 721.5 | +260.6 ± 102.4 * |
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
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1669.5 ± 90.4 * | -2921.5 ± 393.1 * | -961.1 ± 58.9 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -1732.2 ± 97.3 * | -4108.5 ± 432.2 * | -1205.0 ± 70.2 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -1939.6 ± 106.0 * | -4484.3 ± 469.5 * | -1288.5 ± 87.8 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -858.4 ± 100.4 * | -1613.6 ± 399.7 * | -317.7 ± 61.5 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +811.1 ± 88.7 * | +1307.9 ± 376.7 * | +643.4 ± 63.5 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1423.6 ± 92.2 * | -2694.0 ± 408.5 * | -907.7 ± 63.7 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +308.6 ± 86.7 * | +1414.5 ± 327.2 * | +297.3 ± 59.4 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1680.5 ± 78.9 * | -3207.0 ± 378.0 * | -1009.8 ± 67.1 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +259.0 ± 82.8 * | +1277.4 ± 333.7 * | +278.7 ± 60.8 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 31020.2 / 103280.9 / 45675.9 | trees[displaced] | -13014.3 ± 712.6 * | -35370.7 ± 3383.2 * | -16040.8 ± 776.5 * |
| prompt (4,934) | 31020.2 / 103280.9 / 45675.9 | trees[shared] | -11027.4 ± 580.8 * | -19144.6 ± 2186.7 * | -8752.9 ± 286.0 * |
| prompt | | trees[shared] minus trees[displaced] | +1986.9 ± 491.1 * | +16226.1 ± 1941.9 * | +7287.9 ± 557.3 * |
| prompt (4,934) | 31020.2 / 103280.9 / 45675.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1078.9 ± 342.3 * | -899.7 ± 999.9 | -357.7 ± 58.4 * |
| b/c daughters (246) | 37960.7 / 99171.4 / 52058.7 | trees[displaced] | -12018.8 ± 4267.1 * | -25345.9 ± 9205.3 * | -16339.4 ± 3419.3 * |
| b/c daughters (246) | 37960.7 / 99171.4 / 52058.7 | trees[shared] | -7362.0 ± 3232.8 * | -19365.0 ± 5693.1 * | -8834.8 ± 1422.5 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +4656.8 ± 2799.6 | +5980.9 ± 6945.7 | +7504.7 ± 2231.1 * |
| b/c daughters (246) | 37960.7 / 99171.4 / 52058.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +5.0 ± 1375.2 | +347.4 ± 2120.5 | +171.4 ± 389.0 |
| displaced (2,077) | 15414.0 / 78369.5 / 38753.5 | trees[displaced] | -1143.3 ± 804.0 | -13703.6 ± 4065.1 * | -7274.0 ± 1123.8 * |
| displaced (2,077) | 15414.0 / 78369.5 / 38753.5 | trees[shared] | -2372.5 ± 677.9 * | -8389.0 ± 3147.0 * | -4870.4 ± 509.5 * |
| displaced | | trees[shared] minus trees[displaced] | -1229.2 ± 613.5 * | +5314.6 ± 1850.1 * | +2403.6 ± 708.6 * |
| displaced (2,077) | 15414.0 / 78369.5 / 38753.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -1147.5 ± 405.5 * | +504.9 ± 1432.5 | -184.9 ± 99.6 |
| all matched (7,011) | 26489.8 / 96647.2 / 43739.5 | trees[displaced] | -9715.9 ± 652.8 * | -29695.1 ± 2316.3 * | -13546.3 ± 687.5 * |
| all matched (7,011) | 26489.8 / 96647.2 / 43739.5 | trees[shared] | -8737.0 ± 559.5 * | -17121.3 ± 1330.7 * | -7690.4 ± 273.6 * |
| all matched | | trees[shared] minus trees[displaced] | +978.9 ± 350.8 * | +12573.8 ± 1614.0 * | +5855.9 ± 475.0 * |
| all matched (7,011) | 26489.8 / 96647.2 / 43739.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -616.8 ± 293.9 * | -197.5 ± 701.8 | -311.4 ± 51.6 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 7828.0 / 20845.4 / 9620.5 | trees[displaced] | -3457.3 ± 166.0 * | -7112.3 ± 453.3 * | -3394.6 ± 133.7 * |
| prompt (4,934) | 7828.0 / 20845.4 / 9620.5 | trees[shared] | -2677.6 ± 138.7 * | -4892.4 ± 346.2 * | -2273.3 ± 69.6 * |
| prompt | | trees[shared] minus trees[displaced] | +779.7 ± 85.0 * | +2219.9 ± 284.6 * | +1121.3 ± 80.9 * |
| prompt (4,934) | 7828.0 / 20845.4 / 9620.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -129.5 ± 75.4 | -179.8 ± 202.9 | -112.0 ± 18.5 * |
| b/c daughters (246) | 8096.3 / 19836.8 / 11111.9 | trees[displaced] | -3189.8 ± 886.8 * | -6142.2 ± 1780.0 * | -3150.9 ± 533.7 * |
| b/c daughters (246) | 8096.3 / 19836.8 / 11111.9 | trees[shared] | -1587.4 ± 673.8 * | -6289.7 ± 1475.6 * | -2305.2 ± 379.7 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +1602.4 ± 423.4 * | -147.6 ± 1431.8 | +845.7 ± 247.2 * |
| b/c daughters (246) | 8096.3 / 19836.8 / 11111.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | +71.9 ± 355.8 | -142.5 ± 931.2 | +98.8 ± 145.6 |
| displaced (2,077) | 3343.9 / 15833.8 / 7668.7 | trees[displaced] | -235.6 ± 172.4 | -3665.0 ± 704.6 * | -1395.5 ± 228.6 * |
| displaced (2,077) | 3343.9 / 15833.8 / 7668.7 | trees[shared] | -409.5 ± 150.5 * | -2988.1 ± 541.6 * | -1160.0 ± 143.9 * |
| displaced | | trees[shared] minus trees[displaced] | -173.8 ± 117.2 | +677.0 ± 416.0 | +235.5 ± 110.6 * |
| displaced (2,077) | 3343.9 / 15833.8 / 7668.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -108.5 ± 90.1 | -197.2 ± 262.0 | -37.5 ± 37.6 |
| all matched (7,011) | 6781.1 / 19943.5 / 9086.1 | trees[displaced] | -2790.7 ± 159.3 * | -6480.3 ± 477.7 * | -2846.1 ± 128.9 * |
| all matched (7,011) | 6781.1 / 19943.5 / 9086.1 | trees[shared] | -2300.5 ± 129.0 * | -4688.3 ± 358.3 * | -1976.9 ± 72.1 * |
| all matched | | trees[shared] minus trees[displaced] | +490.3 ± 75.8 * | +1792.0 ± 243.6 * | +869.2 ± 72.1 * |
| all matched (7,011) | 6781.1 / 19943.5 / 9086.1 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -173.8 ± 59.9 * | -371.6 ± 164.7 * | -92.8 ± 17.4 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | trees[displaced] | -213.5 ± 8.4 * | -125.4 ± 23.3 * | -110.4 ± 6.7 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | trees[shared] | -151.6 ± 9.6 * | -98.3 ± 25.0 * | -82.5 ± 6.2 * |
| prompt | | trees[shared] minus trees[displaced] | +61.9 ± 6.1 * | +27.1 ± 16.6 | +28.0 ± 3.4 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -181.7 ± 9.9 * | -108.7 ± 38.2 * | -100.7 ± 12.5 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -218.2 ± 10.7 * | -196.7 ± 39.4 * | -134.4 ± 14.3 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -245.2 ± 10.8 * | -235.6 ± 38.8 * | -144.6 ± 16.1 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -103.7 ± 8.2 * | -64.9 ± 25.1 * | -53.8 ± 6.1 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +78.0 ± 8.9 * | +43.7 ± 38.4 | +47.0 ± 8.9 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -151.4 ± 10.2 * | -182.8 ± 26.1 * | -100.2 ± 9.4 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +66.8 ± 9.3 * | +13.9 ± 34.8 | +34.2 ± 7.5 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -189.6 ± 9.6 * | -212.3 ± 32.3 * | -122.3 ± 10.7 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +55.6 ± 6.7 * | +23.3 ± 32.2 | +22.3 ± 8.8 * |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | trees[displaced] | -229.7 ± 45.9 * | -165.3 ± 129.7 | -89.4 ± 18.9 * |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | trees[shared] | -158.7 ± 42.0 * | -58.5 ± 90.3 | -50.4 ± 14.7 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +71.0 ± 33.6 * | +106.9 ± 86.0 | +39.0 ± 10.9 * |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -182.2 ± 52.5 * | -200.9 ± 208.3 | -58.4 ± 38.9 |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -211.6 ± 47.7 * | -123.2 ± 206.9 | -44.6 ± 37.9 |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -230.2 ± 51.4 * | -100.7 ± 210.3 | -58.1 ± 42.8 |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -139.0 ± 37.9 * | -19.1 ± 143.4 | -20.7 ± 19.5 |
| b/c daughters | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +43.1 ± 48.9 | +181.8 ± 197.8 | +37.6 ± 29.1 |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -126.4 ± 42.8 * | -155.2 ± 159.4 | -31.1 ± 22.7 |
| b/c daughters | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +85.3 ± 48.2 | -31.9 ± 173.7 | +13.6 ± 23.2 |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -180.7 ± 48.0 * | -277.7 ± 170.8 | -59.9 ± 28.4 * |
| b/c daughters | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +49.5 ± 38.0 | -177.0 ± 182.9 | -1.8 ± 30.7 |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | trees[displaced] | -71.6 ± 12.9 * | -123.5 ± 52.5 * | -32.5 ± 7.0 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | trees[shared] | -48.6 ± 12.1 * | -59.7 ± 47.4 | -22.8 ± 4.2 * |
| displaced | | trees[shared] minus trees[displaced] | +23.0 ± 10.2 * | +63.7 ± 46.7 | +9.6 ± 5.1 |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -35.6 ± 15.6 * | -102.6 ± 67.2 | -53.7 ± 11.3 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -34.0 ± 19.1 | -42.7 ± 65.9 | -44.3 ± 8.3 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -46.5 ± 17.7 * | -107.8 ± 73.0 | -54.2 ± 10.8 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -35.1 ± 11.8 * | -5.2 ± 41.4 | -15.5 ± 4.9 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +0.6 ± 12.6 | +97.4 ± 67.8 | +38.2 ± 11.1 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -46.1 ± 16.0 * | -143.1 ± 67.2 * | -37.9 ± 8.5 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -12.1 ± 12.1 | -100.3 ± 59.2 | +6.4 ± 8.4 |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -57.1 ± 19.4 * | -135.6 ± 64.8 * | -48.3 ± 9.1 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -10.6 ± 14.0 | -27.8 ± 58.9 | +5.8 ± 8.1 |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | trees[displaced] | -184.1 ± 7.8 * | -132.7 ± 24.6 * | -85.7 ± 6.1 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | trees[shared] | -133.7 ± 8.0 * | -94.5 ± 22.7 * | -63.8 ± 5.1 * |
| all matched | | trees[shared] minus trees[displaced] | +50.4 ± 5.6 * | +38.2 ± 18.4 * | +22.0 ± 3.0 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -150.9 ± 8.6 * | -117.9 ± 32.2 * | -86.0 ± 8.6 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -185.7 ± 9.1 * | -192.7 ± 30.9 * | -105.6 ± 10.0 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -205.0 ± 10.0 * | -193.5 ± 30.4 * | -115.7 ± 11.1 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -92.1 ± 6.8 * | -54.8 ± 24.0 * | -41.9 ± 4.9 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +58.8 ± 7.2 * | +63.1 ± 33.1 | +44.1 ± 6.4 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -129.0 ± 8.1 * | -172.7 ± 27.4 * | -80.6 ± 6.0 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +56.7 ± 6.6 * | +19.9 ± 29.1 | +25.1 ± 6.0 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -164.6 ± 8.9 * | -203.4 ± 30.6 * | -98.9 ± 7.3 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +40.4 ± 6.6 * | -9.8 ± 25.1 | +16.9 ± 6.7 * |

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
| net_stretch_s1500_dist0.5_cs[displaced] | qat8 | z0 width, tanL width, start radius | d0 corr. prompt, d0 corr. displaced, tanL corr. prompt, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[displaced] | qat8 | start radius | d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[displaced] | qat8 | none | d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s1500_dist0.5_cs[shared] | qat8 | z0 width, tanL width, start radius | d0 width, φ0 width, d0 corr. prompt, d0 corr. displaced, z0 corr. prompt, tanL corr. prompt, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s3000_dist0.5_cs[shared] | qat8 | none | d0 width, tanL width, 1/R width, φ0 width, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. displaced |
| net_stretch_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, tanL width, φ0 width, d0 corr. prompt, d0 corr. displaced, 1/R corr. prompt, 1/R corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6146 ± 0.0597 | 0.903 | 1.928 |
| trees, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees[shared] | d0 | 1.4704 ± 0.0619 | 0.807 | 2.093 |
| trees, around their d0 estimate[shared] | d0 | 1.4717 ± 0.0620 | 0.804 | 2.094 |
| trees s500, around their d0 estimate[shared] | d0 | 1.5423 ± 0.0623 | 0.765 | 2.241 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | d0 | 1.7831 ± 0.0613 | 0.765 | 1.970 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | d0 | 1.8092 ± 0.0611 | 0.736 | 1.924 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | d0 | 1.8274 ± 0.0616 | 0.755 | 1.983 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | d0 | 1.5986 ± 0.0596 | 0.734 | 1.943 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | d0 | 1.6795 ± 0.0603 | 0.684 | 1.941 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | d0 | 1.6950 ± 0.0615 | 0.735 | 2.169 |
| trees[displaced] | z0 | 1.7467 ± 0.0591 | 0.896 | 1.895 |
| trees[shared] | z0 | 1.6965 ± 0.0487 | 0.838 | 1.953 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | z0 | 1.6888 ± 0.0677 | 0.825 | 1.795 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | z0 | 1.7395 ± 0.0588 | 0.851 | 1.838 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | z0 | 1.7670 ± 0.0529 | 0.848 | 1.773 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | z0 | 1.5830 ± 0.0515 | 0.740 | 1.834 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | z0 | 1.6856 ± 0.0482 | 0.782 | 1.755 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | z0 | 1.7136 ± 0.0471 | 0.831 | 1.822 |
| trees[displaced] | tanL | 1.2183 ± 0.0414 | 0.914 | 1.905 |
| trees[shared] | tanL | 1.1431 ± 0.0362 | 0.884 | 1.950 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | tanL | 1.1741 ± 0.0438 | 0.856 | 1.806 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | tanL | 1.2075 ± 0.0419 | 0.869 | 1.796 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | tanL | 1.2294 ± 0.0396 | 0.880 | 1.785 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | tanL | 1.1045 ± 0.0370 | 0.824 | 1.844 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | tanL | 1.1672 ± 0.0361 | 0.875 | 1.803 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | tanL | 1.1823 ± 0.0351 | 0.813 | 1.735 |
| trees[displaced] | 1/R | 0.8946 ± 0.0811 | 0.867 | 1.941 |
| trees[shared] | 1/R | 0.8873 ± 0.0607 | 0.776 | 1.992 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 1/R | 0.9728 ± 0.0506 | 0.815 | 1.848 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 1/R | 0.9474 ± 0.0698 | 0.805 | 1.770 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 1/R | 0.9634 ± 0.0601 | 0.818 | 1.752 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 1/R | 0.9345 ± 0.0412 | 0.765 | 1.918 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 1/R | 0.9526 ± 0.0437 | 0.777 | 1.904 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 1/R | 0.9102 ± 0.0691 | 0.784 | 1.855 |
| trees[displaced] | φ0 | 1.2274 ± 0.0495 | 0.886 | 1.939 |
| trees[shared] | φ0 | 1.1292 ± 0.0471 | 0.831 | 2.181 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | φ0 | 1.2097 ± 0.0486 | 0.850 | 1.844 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | φ0 | 1.2189 ± 0.0490 | 0.815 | 1.752 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | φ0 | 1.2292 ± 0.0488 | 0.860 | 1.831 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | φ0 | 1.1602 ± 0.0464 | 0.822 | 2.045 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | φ0 | 1.1760 ± 0.0461 | 0.835 | 2.014 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | φ0 | 1.1853 ± 0.0480 | 0.823 | 1.949 |

| comparison | head | difference |
|---|---|---|
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | d0 | -0.1845 ± 0.0102 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | d0 | -0.1298 ± 0.0108 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | d0 | -0.1323 ± 0.0174 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0286 ± 0.0146 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0025 ± 0.0148 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0156 ± 0.0146 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0563 ± 0.0161 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1372 ± 0.0155 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1527 ± 0.0216 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | z0 | -0.1058 ± 0.0310 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | z0 | -0.0540 ± 0.0263 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | z0 | -0.0534 ± 0.0168 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | -0.0579 ± 0.0225 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | -0.0071 ± 0.0143 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | z0 | +0.0203 ± 0.0152 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.1135 ± 0.0222 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | -0.0109 ± 0.0120 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | z0 | +0.0171 ± 0.0112 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | tanL | -0.0695 ± 0.0226 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | tanL | -0.0403 ± 0.0150 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | tanL | -0.0471 ± 0.0138 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | -0.0442 ± 0.0148 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | -0.0108 ± 0.0140 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | tanL | +0.0111 ± 0.0110 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | -0.0386 ± 0.0118 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0241 ± 0.0081 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | tanL | +0.0392 ± 0.0077 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 1/R | -0.0383 ± 0.0238 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 1/R | +0.0052 ± 0.0403 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 1/R | -0.0532 ± 0.0394 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0783 ± 0.0469 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0528 ± 0.0474 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | 1/R | +0.0688 ± 0.0359 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0472 ± 0.0379 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0653 ± 0.0304 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | 1/R | +0.0229 ± 0.0213 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | φ0 | -0.0495 ± 0.0081 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | φ0 | -0.0429 ± 0.0089 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | φ0 | -0.0438 ± 0.0090 * |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | -0.0178 ± 0.0124 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | -0.0085 ± 0.0102 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 minus trees[displaced] | φ0 | +0.0017 ± 0.0097 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0310 ± 0.0098 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0469 ± 0.0097 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 minus trees[shared] | φ0 | +0.0562 ± 0.0136 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.34478 ± 0.00575 |
| trees[shared] | 0.35122 ± 0.00553 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 | 0.35230 ± 0.00578 |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 | 0.34970 ± 0.00595 |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 | 0.34470 ± 0.00607 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 | 0.36398 ± 0.00529 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 | 0.35443 ± 0.00572 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 | 0.34944 ± 0.00595 |
| net_stretch_s1500_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0075 ± 0.0023 * |
| net_stretch_s3000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0049 ± 0.0022 * |
| net_stretch_s6000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | +0.0001 ± 0.0023 |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0128 ± 0.0022 * |
| net_stretch_s1500_dist0.5_cs[shared]|qat8 gain over net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -0.0117 ± 0.0018 * |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0032 ± 0.0022 |
| net_stretch_s3000_dist0.5_cs[shared]|qat8 gain over net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -0.0047 ± 0.0019 * |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0018 ± 0.0021 |
| net_stretch_s6000_dist0.5_cs[shared]|qat8 gain over net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -0.0047 ± 0.0020 * |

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
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1736.1 ± 109.3 * | -1322.4 ± 379.6 * | -978.1 ± 58.5 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -1954.1 ± 127.2 * | -2086.2 ± 397.4 * | -1187.1 ± 82.8 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -2154.2 ± 112.8 * | -2670.6 ± 412.6 * | -1294.5 ± 93.8 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -852.1 ± 103.3 * | -103.4 ± 347.6 | -255.6 ± 60.8 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +883.9 ± 87.7 * | +1219.0 ± 369.9 * | +722.4 ± 60.7 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1728.4 ± 94.4 * | -1892.8 ± 413.8 * | -914.9 ± 71.3 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +225.7 ± 109.2 * | +193.4 ± 336.2 | +272.2 ± 64.3 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1766.3 ± 86.2 * | -1904.3 ± 385.6 * | -994.1 ± 77.4 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +388.0 ± 87.3 * | +766.3 ± 322.0 * | +300.4 ± 71.7 * |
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
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -607.5 ± 171.6 * | -2349.0 ± 822.7 * | -929.5 ± 102.9 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -560.5 ± 177.8 * | -3461.4 ± 870.4 * | -1072.2 ± 153.8 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -562.4 ± 186.4 * | -3339.5 ± 1005.7 * | -1104.9 ± 181.2 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -473.0 ± 163.5 * | -1477.2 ± 911.1 | -356.1 ± 133.2 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +134.5 ± 130.2 | +871.8 ± 676.0 | +573.4 ± 144.4 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -533.0 ± 167.1 * | -1503.3 ± 785.5 | -592.2 ± 105.1 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +27.5 ± 147.2 | +1958.1 ± 672.9 * | +480.0 ± 154.3 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -564.3 ± 167.3 * | -994.4 ± 770.1 | -696.5 ± 181.8 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -1.9 ± 137.5 | +2345.1 ± 849.0 * | +408.4 ± 177.5 * |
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
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -1526.2 ± 92.8 * | -1653.0 ± 304.4 * | -963.8 ± 53.8 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -1745.7 ± 101.2 * | -2453.0 ± 330.8 * | -1154.2 ± 75.3 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -1853.9 ± 91.9 * | -2695.2 ± 387.8 * | -1240.5 ± 91.6 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -792.1 ± 96.2 * | -288.5 ± 314.1 | -282.9 ± 55.5 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +734.2 ± 76.7 * | +1364.6 ± 290.4 * | +680.9 ± 55.8 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -1462.1 ± 80.5 * | -1576.4 ± 344.0 * | -824.1 ± 59.6 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +283.6 ± 77.3 * | +876.6 ± 314.9 * | +330.0 ± 64.1 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -1520.8 ± 87.9 * | -1735.2 ± 325.6 * | -910.3 ± 75.6 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +333.2 ± 77.8 * | +959.9 ± 328.4 * | +330.2 ± 77.3 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 28424.9 / 92538.4 / 41620.0 | trees[displaced] | -12007.4 ± 497.8 * | -28667.2 ± 1834.9 * | -13673.2 ± 506.2 * |
| prompt (5,740) | 28424.9 / 92538.4 / 41620.0 | trees[shared] | -9660.3 ± 437.7 * | -16857.9 ± 1320.2 * | -7941.1 ± 248.6 * |
| prompt | | trees[shared] minus trees[displaced] | +2347.1 ± 347.2 * | +11809.3 ± 1305.3 * | +5732.1 ± 334.1 * |
| prompt (5,740) | 28424.9 / 92538.4 / 41620.0 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -637.6 ± 276.3 * | +809.5 ± 920.1 | -301.3 ± 51.9 * |
| displaced (1,983) | 15585.5 / 80878.6 / 36208.5 | trees[displaced] | -1989.3 ± 722.2 * | -19535.3 ± 3813.6 * | -8712.2 ± 1009.8 * |
| displaced (1,983) | 15585.5 / 80878.6 / 36208.5 | trees[shared] | -3112.0 ± 585.9 * | -11115.5 ± 2753.3 * | -5687.9 ± 524.4 * |
| displaced | | trees[shared] minus trees[displaced] | -1122.7 ± 572.1 | +8419.7 ± 2151.4 * | +3024.4 ± 592.5 * |
| displaced (1,983) | 15585.5 / 80878.6 / 36208.5 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -401.8 ± 327.8 | -1419.2 ± 1084.7 | -208.2 ± 75.2 * |
| all matched (7,723) | 25557.6 / 90751.4 / 40299.9 | trees[displaced] | -9923.1 ± 429.2 * | -27574.5 ± 1745.5 * | -12468.1 ± 493.0 * |
| all matched (7,723) | 25557.6 / 90751.4 / 40299.9 | trees[shared] | -8409.3 ± 379.8 * | -16559.4 ± 1314.4 * | -7403.0 ± 244.1 * |
| all matched | | trees[shared] minus trees[displaced] | +1513.8 ± 309.3 * | +11015.1 ± 1157.9 * | +5065.1 ± 301.4 * |
| all matched (7,723) | 25557.6 / 90751.4 / 40299.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -862.4 ± 228.1 * | +409.7 ± 758.0 | -279.3 ± 46.3 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | trees[displaced] | -3379.0 ± 129.8 * | -5532.4 ± 370.4 * | -2927.4 ± 101.2 * |
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | trees[shared] | -2689.9 ± 106.0 * | -3845.2 ± 331.0 * | -2116.3 ± 67.6 * |
| prompt | | trees[shared] minus trees[displaced] | +689.1 ± 74.3 * | +1687.2 ± 221.5 * | +811.1 ± 52.6 * |
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -3093.2 ± 121.4 * | -4410.8 ± 409.0 * | -2318.2 ± 112.7 * |
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -272.2 ± 64.4 * | -268.4 ± 160.1 | -104.3 ± 17.1 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +2821.1 ± 112.2 * | +4142.4 ± 369.3 * | +2213.8 ± 113.3 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | trees[displaced] | -358.5 ± 171.8 * | -4602.2 ± 781.0 * | -1845.8 ± 211.6 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | trees[shared] | -438.7 ± 133.7 * | -3524.3 ± 571.3 * | -1498.4 ± 148.6 * |
| displaced | | trees[shared] minus trees[displaced] | -80.1 ± 117.8 | +1078.0 ± 493.9 * | +347.4 ± 109.2 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -278.3 ± 154.0 | -2331.2 ± 816.3 * | -868.1 ± 261.5 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -26.9 ± 74.3 | -339.8 ± 266.9 | -75.8 ± 26.7 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +251.4 ± 163.4 | +1991.4 ± 844.6 * | +792.2 ± 263.0 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | trees[displaced] | -2829.4 ± 103.4 * | -5338.9 ± 303.8 * | -2678.9 ± 96.1 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | trees[shared] | -2405.8 ± 89.5 * | -3874.1 ± 273.1 * | -1974.0 ± 65.8 * |
| all matched | | trees[shared] minus trees[displaced] | +423.6 ± 66.7 * | +1464.8 ± 182.2 * | +704.8 ± 47.2 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -2635.9 ± 95.9 * | -3989.2 ± 376.4 * | -1982.6 ± 113.1 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -272.1 ± 55.4 * | -191.9 ± 152.9 | -97.8 ± 15.8 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +2363.8 ± 110.4 * | +3797.3 ± 352.5 * | +1884.8 ± 113.3 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | trees[displaced] | -200.9 ± 8.7 * | -217.4 ± 27.0 * | -117.1 ± 6.6 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | trees[shared] | -139.8 ± 8.4 * | -166.5 ± 25.6 * | -91.1 ± 4.5 * |
| prompt | | trees[shared] minus trees[displaced] | +61.1 ± 5.8 * | +50.9 ± 19.7 * | +26.0 ± 3.1 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -160.7 ± 9.7 * | -129.8 ± 47.9 * | -85.3 ± 10.2 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -204.7 ± 9.7 * | -201.6 ± 42.6 * | -116.1 ± 10.2 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -214.7 ± 9.8 * | -248.2 ± 39.1 * | -126.6 ± 11.4 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -101.2 ± 6.9 * | -108.6 ± 26.0 * | -57.1 ± 4.0 * |
| prompt | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +59.5 ± 7.8 * | +21.3 ± 47.3 | +28.2 ± 8.8 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -145.9 ± 9.8 * | -213.3 ± 28.2 * | -101.6 ± 7.2 * |
| prompt | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +58.8 ± 8.3 * | -11.7 ± 35.4 | +14.4 ± 6.6 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -170.1 ± 9.3 * | -213.0 ± 34.5 * | -113.3 ± 8.7 * |
| prompt | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +44.6 ± 6.2 * | +35.2 ± 31.3 | +13.2 ± 6.7 |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | trees[displaced] | -56.4 ± 10.3 * | -104.8 ± 70.2 | -43.1 ± 8.0 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | trees[shared] | -38.8 ± 9.8 * | -74.2 ± 60.7 | -32.8 ± 5.7 * |
| displaced | | trees[shared] minus trees[displaced] | +17.6 ± 8.6 * | +30.6 ± 38.2 | +10.3 ± 4.3 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -30.4 ± 14.6 * | -103.7 ± 70.4 | -59.6 ± 15.3 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -42.2 ± 14.3 * | -181.5 ± 88.9 * | -56.2 ± 17.0 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -44.9 ± 15.0 * | -183.0 ± 74.1 * | -69.2 ± 18.9 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -33.0 ± 11.1 * | -48.4 ± 51.0 | -24.9 ± 6.5 * |
| displaced | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -2.6 ± 12.0 | +55.3 ± 62.0 | +34.7 ± 14.3 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -39.2 ± 13.5 * | -131.0 ± 52.2 * | -46.2 ± 10.6 * |
| displaced | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +3.0 ± 11.7 | +50.5 ± 78.7 | +10.0 ± 17.3 |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -53.8 ± 14.2 * | -140.9 ± 64.0 * | -47.7 ± 12.8 * |
| displaced | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -8.9 ± 12.1 | +42.1 ± 63.5 | +21.5 ± 16.3 |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | trees[displaced] | -175.7 ± 7.5 * | -196.6 ± 26.2 * | -97.4 ± 5.3 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | trees[shared] | -126.5 ± 6.8 * | -164.7 ± 24.4 * | -75.7 ± 3.7 * |
| all matched | | trees[shared] minus trees[displaced] | +49.2 ± 4.6 * | +31.9 ± 17.9 | +21.7 ± 2.5 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | net_stretch_s1500_dist0.5_cs[displaced]|qat8 | -141.2 ± 8.3 * | -141.3 ± 41.9 * | -78.6 ± 9.1 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | net_stretch_s3000_dist0.5_cs[displaced]|qat8 | -180.0 ± 8.5 * | -191.8 ± 35.9 * | -100.2 ± 9.1 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | net_stretch_s6000_dist0.5_cs[displaced]|qat8 | -189.6 ± 8.3 * | -232.4 ± 34.6 * | -111.4 ± 10.5 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | net_stretch_s1500_dist0.5_cs[shared]|qat8 | -95.4 ± 6.4 * | -102.5 ± 24.7 * | -48.7 ± 3.4 * |
| all matched | | net_stretch_s1500_dist0.5_cs[shared]|qat8 minus net_stretch_s1500_dist0.5_cs[displaced]|qat8 | +45.7 ± 6.6 * | +38.8 ± 41.2 | +29.9 ± 7.8 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | net_stretch_s3000_dist0.5_cs[shared]|qat8 | -132.2 ± 8.2 * | -208.2 ± 27.5 * | -87.0 ± 6.3 * |
| all matched | | net_stretch_s3000_dist0.5_cs[shared]|qat8 minus net_stretch_s3000_dist0.5_cs[displaced]|qat8 | +47.8 ± 5.8 * | -16.4 ± 28.6 | +13.2 ± 6.6 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | net_stretch_s6000_dist0.5_cs[shared]|qat8 | -150.6 ± 8.4 * | -207.2 ± 32.5 * | -95.9 ± 7.5 * |
| all matched | | net_stretch_s6000_dist0.5_cs[shared]|qat8 minus net_stretch_s6000_dist0.5_cs[displaced]|qat8 | +39.1 ± 5.6 * | +25.2 ± 27.5 | +15.5 ± 6.8 * |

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
