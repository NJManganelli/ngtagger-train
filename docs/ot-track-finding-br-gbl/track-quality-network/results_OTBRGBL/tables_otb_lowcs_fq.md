# Tables_OTBRGBL: lowcs_fq (the chain's tracks; test TTbar 9, 10; H→ττ 1-5; validation TTbar 8)

| network [layout] | stage | chosen seed | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_low_s1500_dist0.5_cs[prompt] | float | 3 | 3 | 0 | 0 | 1,676 (1,088) |
| net_low_s1500_dist0.5_cs[prompt] | qat6 | 3 | 3 | 0 | 1 | 1,676 (1,088) |
| net_low_s3000_dist0.5_cs[prompt] | float | 1 | 3 | 0 | 0 | 3,646 (2,372) |
| net_low_s3000_dist0.5_cs[prompt] | qat6 | 1 | 3 | 0 | 0 | 3,646 (2,372) |
| net_low_s6000_dist0.5_cs[prompt] | float | 2 | 3 | 0 | 0 | 7,072 (4,720) |
| net_low_s6000_dist0.5_cs[prompt] | qat6 | 3 | 3 | 0 | 0 | 7,072 (4,720) |
| net_low_s1500_dist0.5_cs[displaced] | float | 1 | 3 | 0 | 0 | 1,628 (1,052) |
| net_low_s1500_dist0.5_cs[displaced] | qat6 | 1 | 3 | 0 | 0 | 1,628 (1,052) |
| net_low_s3000_dist0.5_cs[displaced] | float | 3 | 3 | 0 | 0 | 3,542 (2,294) |
| net_low_s3000_dist0.5_cs[displaced] | qat6 | 3 | 3 | 0 | 0 | 3,542 (2,294) |
| net_low_s6000_dist0.5_cs[displaced] | float | 2 | 3 | 0 | 0 | 6,880 (4,576) |
| net_low_s6000_dist0.5_cs[displaced] | qat6 | 1 | 3 | 0 | 0 | 6,880 (4,576) |
| net_low_s1500_dist0.5_cs[shared] | float | 3 | 3 | 0 | 0 | 1,724 (1,088) |
| net_low_s1500_dist0.5_cs[shared] | qat6 | 3 | 3 | 0 | 0 | 1,724 (1,088) |
| net_low_s3000_dist0.5_cs[shared] | float | 1 | 3 | 0 | 0 | 3,750 (2,372) |
| net_low_s3000_dist0.5_cs[shared] | qat6 | 3 | 3 | 0 | 0 | 3,750 (2,372) |
| net_low_s6000_dist0.5_cs[shared] | float | 2 | 3 | 0 | 0 | 7,264 (4,720) |
| net_low_s6000_dist0.5_cs[shared] | qat6 | 2 | 3 | 0 | 0 | 7,264 (4,720) |

# Chain: prompt


## prompt, val: 100 events, 20,332 tracks; clean fraction 0.954

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_low_s1500_dist0.5_cs[prompt] | float | none | none |
| net_low_s1500_dist0.5_cs[prompt] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[prompt] | float | none | none |
| net_low_s3000_dist0.5_cs[prompt] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[prompt] | float | none | none |
| net_low_s6000_dist0.5_cs[prompt] | qat6 | none | none |
| net_low_s1500_dist0.5_cs[shared] | float | none | none |
| net_low_s1500_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[shared] | float | none | none |
| net_low_s3000_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[shared] | float | none | none |
| net_low_s6000_dist0.5_cs[shared] | qat6 | none | none |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4103 ± 0.1063 | 0.081 | 1.540 |
| trees, around their d0 estimate[prompt] | d0 | 2.4136 ± 0.1268 | 0.082 | 1.545 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4455 ± 0.1138 | 0.186 | 1.538 |
| trees[shared] | d0 | 2.3565 ± 0.1214 | 0.069 | 1.461 |
| trees, around their d0 estimate[shared] | d0 | 2.3433 ± 0.1271 | 0.069 | 1.461 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3712 ± 0.1290 | 0.173 | 1.414 |
| trees[prompt] | z0 | 1.2870 ± 0.0188 | 0.889 | 1.888 |
| trees[shared] | z0 | 1.2896 ± 0.0177 | 0.864 | 1.863 |
| trees[prompt] | tanL | 0.8806 ± 0.0274 | 0.769 | 1.831 |
| trees[shared] | tanL | 0.8767 ± 0.0254 | 0.748 | 1.808 |
| trees[prompt] | 1/R | 1.1799 ± 0.1523 | 0.850 | 1.916 |
| trees[shared] | 1/R | 1.1755 ± 0.1402 | 0.821 | 1.859 |
| trees[prompt] | φ0 | 1.4387 ± 0.0389 | 0.732 | 1.811 |
| trees[shared] | φ0 | 1.4293 ± 0.0366 | 0.694 | 1.738 |

| comparison | head | difference |
|---|---|---|

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.19546 ± 0.00326 |
| trees[shared] | 0.19654 ± 0.00327 |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit (the fit has d0 = 0)):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees[prompt] | +0.4 ± 0.0 * | +1.7 ± 0.2 * | +5.5 ± 0.6 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat[prompt] | +130.6 ± 0.7 * | +189.5 ± 0.6 * | +110.1 ± 0.7 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees s500[prompt] | +11.4 ± 0.1 * | +89.0 ± 4.7 * | +353.4 ± 23.8 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat s500[prompt] | +345.4 ± 2.2 * | +677.1 ± 6.5 * | +480.8 ± 14.8 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees[shared] | +0.4 ± 0.0 * | +1.7 ± 0.2 * | +4.5 ± 0.5 * |
| prompt | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | +0.0 ± 0.1 | -1.0 ± 0.2 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat[shared] | +121.1 ± 0.7 * | +188.1 ± 0.7 * | +105.3 ± 0.6 * |
| prompt | | trees flat[shared] minus trees flat[prompt] | -9.5 ± 0.5 * | -1.4 ± 0.6 * | -4.8 ± 0.2 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees s500[shared] | +12.7 ± 0.2 * | +93.2 ± 4.3 * | +312.3 ± 20.1 * |
| prompt | | trees s500[shared] minus trees s500[prompt] | +1.3 ± 0.1 * | +4.1 ± 2.1 * | -41.1 ± 8.8 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | trees flat s500[shared] | +330.7 ± 1.7 * | +630.9 ± 3.7 * | +410.5 ± 11.7 * |
| prompt | | trees flat s500[shared] minus trees flat s500[prompt] | -14.7 ± 1.3 * | -46.2 ± 5.7 * | -70.4 ± 7.0 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees[prompt] | -0.4 ± 0.4 | -3.2 ± 1.2 * | +3.0 ± 3.2 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat[prompt] | -40.6 ± 14.0 * | -139.2 ± 34.5 * | -43.6 ± 9.2 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees s500[prompt] | +2.4 ± 6.8 | +19.0 ± 47.6 | +111.6 ± 72.6 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat s500[prompt] | +20.1 ± 18.8 | -129.0 ± 73.3 | +34.0 ± 45.5 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees[shared] | -0.3 ± 0.4 | -2.6 ± 1.4 | +1.5 ± 1.8 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.0 ± 0.2 | +0.6 ± 0.7 | -1.5 ± 1.4 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat[shared] | -42.0 ± 14.2 * | -132.1 ± 36.0 * | -42.9 ± 9.6 * |
| b/c daughters | | trees flat[shared] minus trees flat[prompt] | -1.4 ± 4.3 | +7.2 ± 12.9 | +0.7 ± 0.8 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees s500[shared] | +4.8 ± 6.8 | +24.6 ± 56.8 | +67.6 ± 52.7 |
| b/c daughters | | trees s500[shared] minus trees s500[prompt] | +2.4 ± 3.4 | +5.5 ± 27.1 | -44.0 ± 22.7 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | trees flat s500[shared] | +21.1 ± 19.0 | -199.5 ± 61.1 * | -19.8 ± 29.0 |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[prompt] | +1.0 ± 5.8 | -70.5 ± 52.2 | -53.8 ± 24.4 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees[prompt] | -54.5 ± 26.2 * | -48.0 ± 43.3 | -34.7 ± 1.3 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat[prompt] | -160.3 ± 29.4 * | -163.5 ± 47.5 * | -85.6 ± 1.9 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees s500[prompt] | -1025.8 ± 110.0 * | -2298.8 ± 252.0 * | -1052.5 ± 40.0 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat s500[prompt] | -1189.6 ± 86.4 * | -2324.5 ± 212.5 * | -1032.3 ± 32.7 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees[shared] | -36.9 ± 24.3 | -31.0 ± 44.1 | -33.5 ± 1.3 * |
| displaced | | trees[shared] minus trees[prompt] | +17.6 ± 9.3 | +17.0 ± 19.6 | +1.2 ± 0.6 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat[shared] | -147.9 ± 29.3 * | -155.6 ± 42.3 * | -80.7 ± 1.8 * |
| displaced | | trees flat[shared] minus trees flat[prompt] | +12.4 ± 13.5 | +7.9 ± 21.8 | +5.0 ± 0.6 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees s500[shared] | -985.7 ± 100.9 * | -2270.7 ± 259.0 * | -975.1 ± 35.7 * |
| displaced | | trees s500[shared] minus trees s500[prompt] | +40.1 ± 40.1 | +28.1 ± 179.5 | +77.4 ± 17.2 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | trees flat s500[shared] | -913.2 ± 70.8 * | -1626.6 ± 266.4 * | -710.5 ± 32.5 * |
| displaced | | trees flat s500[shared] minus trees flat s500[prompt] | +276.4 ± 70.4 * | +697.8 ± 182.8 * | +321.8 ± 20.9 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees[prompt] | +0.5 ± 0.1 * | -9.3 ± 16.6 | -12.1 ± 0.4 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat[prompt] | +142.7 ± 0.8 * | -174.8 ± 21.4 * | -26.8 ± 0.8 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees s500[prompt] | +14.2 ± 0.2 * | -233.2 ± 105.4 * | -335.3 ± 14.6 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat s500[prompt] | +371.7 ± 2.3 * | -300.8 ± 96.8 * | -301.5 ± 13.1 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees[shared] | +0.5 ± 0.1 * | -9.7 ± 13.7 | -11.7 ± 0.5 * |
| all matched | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | -0.4 ± 12.5 | +0.4 ± 0.2 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat[shared] | +134.6 ± 1.0 * | -168.9 ± 23.8 * | -25.3 ± 0.7 * |
| all matched | | trees flat[shared] minus trees flat[prompt] | -8.2 ± 0.5 * | +5.9 ± 13.9 | +1.5 ± 0.2 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees s500[shared] | +15.4 ± 0.2 * | -223.0 ± 87.9 * | -315.6 ± 12.6 * |
| all matched | | trees s500[shared] minus trees s500[prompt] | +1.2 ± 0.1 * | +10.3 ± 38.6 | +19.7 ± 6.1 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | trees flat s500[shared] | +359.2 ± 2.6 * | -379.0 ± 82.1 * | -207.1 ± 12.0 * |
| all matched | | trees flat s500[shared] minus trees flat s500[prompt] | -12.4 ± 1.4 * | -78.2 ± 50.9 | +94.4 ± 7.7 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | trees[prompt] | -110.1 ± 19.7 * | -531.4 ± 106.6 * | -256.0 ± 21.7 * |
| prompt (17,634) | 2527.4 / 10353.7 / 9166.4 | trees[shared] | -110.6 ± 20.0 * | -515.9 ± 106.8 * | -310.2 ± 35.9 * |
| prompt | | trees[shared] minus trees[prompt] | -0.5 ± 8.5 | +15.5 ± 51.2 | -54.2 ± 28.1 |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | trees[prompt] | -37.3 ± 42.1 | -271.6 ± 470.0 | -299.4 ± 94.9 * |
| b/c daughters (711) | 1840.2 / 6622.2 / 8056.3 | trees[shared] | -43.6 ± 41.1 | -708.7 ± 414.3 | -511.0 ± 294.0 |
| b/c daughters | | trees[shared] minus trees[prompt] | -6.4 ± 27.4 | -437.1 ± 399.9 | -211.5 ± 210.9 |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | trees[prompt] | -339.9 ± 73.3 * | -746.5 ± 576.5 | -503.3 ± 51.9 * |
| displaced (2,468) | 4490.4 / 22913.3 / 16149.1 | trees[shared] | -381.0 ± 69.4 * | -659.2 ± 504.0 | -586.1 ± 109.7 * |
| displaced | | trees[shared] minus trees[prompt] | -41.0 ± 67.3 | +87.2 ± 359.1 | -82.8 ± 88.6 |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | trees[prompt] | -141.5 ± 16.3 * | -803.9 ± 110.2 * | -297.2 ± 19.8 * |
| all matched (20,102) | 2692.6 / 11981.1 / 10282.3 | trees[shared] | -128.6 ± 16.1 * | -562.9 ± 110.6 * | -355.6 ± 37.8 * |
| all matched | | trees[shared] minus trees[prompt] | +12.9 ± 9.6 | +241.0 ± 87.1 * | -58.3 ± 27.9 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | trees[prompt] | -55.0 ± 6.6 * | -136.8 ± 45.0 * | -83.2 ± 7.5 * |
| prompt (17,634) | 922.3 / 4385.6 / 3114.7 | trees[shared] | -55.2 ± 6.8 * | -136.7 ± 39.6 * | -82.1 ± 7.6 * |
| prompt | | trees[shared] minus trees[prompt] | -0.2 ± 3.6 | +0.1 ± 22.7 | +1.1 ± 7.3 |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | trees[prompt] | -4.2 ± 16.2 | +11.7 ± 132.2 | -93.1 ± 36.6 * |
| b/c daughters (711) | 509.3 / 2107.1 / 1693.1 | trees[shared] | -7.5 ± 14.9 | +24.9 ± 83.8 | -144.5 ± 79.4 |
| b/c daughters | | trees[shared] minus trees[prompt] | -3.3 ± 10.3 | +13.2 ± 128.4 | -51.4 ± 46.1 |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | trees[prompt] | -128.5 ± 31.9 * | -618.2 ± 210.9 * | -177.4 ± 17.6 * |
| displaced (2,468) | 1309.7 / 6693.9 / 3454.8 | trees[shared] | -102.5 ± 31.0 * | -475.4 ± 245.4 | -170.7 ± 22.9 * |
| displaced | | trees[shared] minus trees[prompt] | +26.1 ± 22.0 | +142.8 ± 179.2 | +6.7 ± 18.3 |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | trees[prompt] | -62.0 ± 6.8 * | -188.0 ± 52.6 * | -95.7 ± 7.1 * |
| all matched (20,102) | 959.6 / 4647.0 / 3158.4 | trees[shared] | -60.4 ± 6.7 * | -178.5 ± 49.7 * | -93.8 ± 7.1 * |
| all matched | | trees[shared] minus trees[prompt] | +1.6 ± 3.9 | +9.5 ± 27.9 | +1.8 ± 6.6 |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 54.5 / 206.5 / 172.0 | trees[prompt] | -1.5 ± 0.2 * | -6.6 ± 2.7 * | -9.1 ± 2.2 * |
| prompt (17,634) | 54.5 / 206.5 / 172.0 | trees[shared] | -1.3 ± 0.2 * | -4.9 ± 2.2 * | -7.4 ± 1.5 * |
| prompt | | trees[shared] minus trees[prompt] | +0.2 ± 0.2 | +1.8 ± 1.4 | +1.6 ± 1.3 |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | trees[prompt] | +1.3 ± 1.1 | -2.9 ± 6.5 | +28.9 ± 11.1 * |
| b/c daughters (711) | 28.2 / 127.1 / 141.0 | trees[shared] | +0.6 ± 0.9 | -6.8 ± 4.7 | +17.5 ± 9.4 |
| b/c daughters | | trees[shared] minus trees[prompt] | -0.6 ± 0.7 | -4.0 ± 5.0 | -11.4 ± 4.0 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | trees[prompt] | -72.3 ± 9.3 * | -143.9 ± 53.9 * | -68.8 ± 5.6 * |
| displaced (2,468) | 245.0 / 1532.7 / 686.5 | trees[shared] | -51.8 ± 7.7 * | -143.3 ± 48.6 * | -46.6 ± 4.7 * |
| displaced | | trees[shared] minus trees[prompt] | +20.5 ± 4.1 * | +0.7 ± 30.7 | +22.2 ± 3.2 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | trees[prompt] | -2.3 ± 0.3 * | -51.5 ± 7.6 * | -24.7 ± 2.0 * |
| all matched (20,102) | 60.4 / 348.3 / 289.5 | trees[shared] | -1.9 ± 0.3 * | -42.2 ± 6.1 * | -17.4 ± 1.5 * |
| all matched | | trees[shared] minus trees[prompt] | +0.4 ± 0.2 | +9.2 ± 4.1 * | +7.2 ± 1.1 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (17,634) | 1472.6 / 4468.3 / 3786.4 | trees[prompt] | +4.7 ± 4.6 | +188.3 ± 50.0 * | +486.4 ± 99.9 * |
| prompt (17,634) | 1472.6 / 4468.3 / 3786.4 | trees[shared] | +9.4 ± 4.4 * | +134.6 ± 36.0 * | +274.2 ± 58.2 * |
| prompt | | trees[shared] minus trees[prompt] | +4.7 ± 4.4 | -53.7 ± 35.2 | -212.2 ± 52.0 * |
| b/c daughters (711) | 1502.1 / 5149.6 / 2686.8 | trees[prompt] | +8.0 ± 28.6 | +30.2 ± 171.7 | +1126.9 ± 467.6 * |
| b/c daughters (711) | 1502.1 / 5149.6 / 2686.8 | trees[shared] | +3.6 ± 28.7 | +107.9 ± 196.1 | +583.1 ± 295.7 |
| b/c daughters | | trees[shared] minus trees[prompt] | -4.4 ± 25.8 | +77.8 ± 61.7 | -543.8 ± 212.2 * |
| displaced (2,468) | 15688.0 / 64282.4 / 28563.2 | trees[prompt] | -3457.5 ± 606.8 * | -10544.9 ± 1358.4 * | -4394.4 ± 199.2 * |
| displaced (2,468) | 15688.0 / 64282.4 / 28563.2 | trees[shared] | -2791.1 ± 487.3 * | -5986.5 ± 1246.8 * | -2753.7 ± 129.1 * |
| displaced | | trees[shared] minus trees[prompt] | +666.4 ± 240.6 * | +4558.3 ± 1263.4 * | +1640.7 ± 143.6 * |
| all matched (20,102) | 1710.6 / 14425.7 / 10618.0 | trees[prompt] | +5.3 ± 7.5 | -1660.0 ± 346.2 * | -1251.5 ± 75.9 * |
| all matched (20,102) | 1710.6 / 14425.7 / 10618.0 | trees[shared] | +8.9 ± 6.2 | -1434.5 ± 275.2 * | -807.4 ± 48.0 * |
| all matched | | trees[shared] minus trees[prompt] | +3.6 ± 5.7 | +225.5 ± 230.3 | +444.1 ± 47.6 * |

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
| net_low_s1500_dist0.5_cs[prompt] | float | start radius | d0 width |
| net_low_s1500_dist0.5_cs[prompt] | qat6 | start radius | d0 width |
| net_low_s3000_dist0.5_cs[prompt] | float | start radius | none |
| net_low_s3000_dist0.5_cs[prompt] | qat6 | start radius | none |
| net_low_s6000_dist0.5_cs[prompt] | float | none | start radius |
| net_low_s6000_dist0.5_cs[prompt] | qat6 | none | none |
| net_low_s1500_dist0.5_cs[shared] | float | start radius | d0 width |
| net_low_s1500_dist0.5_cs[shared] | qat6 | start radius | d0 width |
| net_low_s3000_dist0.5_cs[shared] | float | none | d0 width, start radius |
| net_low_s3000_dist0.5_cs[shared] | qat6 | none | d0 width |
| net_low_s6000_dist0.5_cs[shared] | float | none | d0 width, start radius |
| net_low_s6000_dist0.5_cs[shared] | qat6 | none | d0 width, start radius |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.2799 ± 0.0987 | 0.081 | 1.591 |
| trees, around their d0 estimate[prompt] | d0 | 2.3297 ± 0.0946 | 0.082 | 1.560 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.3058 ± 0.1089 | 0.187 | 1.592 |
| trees[shared] | d0 | 2.3312 ± 0.0662 | 0.069 | 1.488 |
| trees, around their d0 estimate[shared] | d0 | 2.3103 ± 0.0715 | 0.069 | 1.517 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3205 ± 0.0727 | 0.174 | 1.460 |
| net_low_s1500_dist0.5_cs[prompt]|qat6 | d0 | 2.4295 ± 0.0886 | 0.207 | 1.455 |
| net_low_s3000_dist0.5_cs[prompt]|qat6 | d0 | 2.3161 ± 0.2255 | 0.218 | 1.419 |
| net_low_s6000_dist0.5_cs[prompt]|qat6 | d0 | 2.3507 ± 0.1890 | 0.183 | 1.427 |
| net_low_s1500_dist0.5_cs[shared]|qat6 | d0 | 2.4620 ± 0.0378 | 0.201 | 1.273 |
| net_low_s3000_dist0.5_cs[shared]|qat6 | d0 | 2.4457 ± 0.0811 | 0.200 | 1.230 |
| net_low_s6000_dist0.5_cs[shared]|qat6 | d0 | 2.4919 ± 0.0496 | 0.181 | 1.330 |
| trees[prompt] | z0 | 1.3108 ± 0.0109 | 0.883 | 1.898 |
| trees[shared] | z0 | 1.3153 ± 0.0101 | 0.859 | 1.879 |
| trees[prompt] | tanL | 0.8969 ± 0.0178 | 0.774 | 1.838 |
| trees[shared] | tanL | 0.8952 ± 0.0167 | 0.753 | 1.809 |
| trees[prompt] | 1/R | 1.2772 ± 0.0278 | 0.848 | 1.916 |
| trees[shared] | 1/R | 1.2764 ± 0.0272 | 0.816 | 1.876 |
| trees[prompt] | φ0 | 1.4079 ± 0.0359 | 0.735 | 1.866 |
| trees[shared] | φ0 | 1.4221 ± 0.0302 | 0.696 | 1.789 |

| comparison | head | difference |
|---|---|---|
| net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[prompt]|qat6 | d0 | +0.0325 ± 0.0823 |
| net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[prompt]|qat6 | d0 | +0.1296 ± 0.1461 |
| net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[prompt]|qat6 | d0 | +0.1412 ± 0.1651 |
| net_low_s1500_dist0.5_cs[prompt]|qat6 minus trees s500, around their d0 estimate[prompt] | d0 | +0.1237 ± 0.0282 * |
| net_low_s3000_dist0.5_cs[prompt]|qat6 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0103 ± 0.1387 |
| net_low_s6000_dist0.5_cs[prompt]|qat6 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0450 ± 0.1038 |
| net_low_s1500_dist0.5_cs[shared]|qat6 minus trees s500, around their d0 estimate[shared] | d0 | +0.1414 ± 0.0577 * |
| net_low_s3000_dist0.5_cs[shared]|qat6 minus trees s500, around their d0 estimate[shared] | d0 | +0.1252 ± 0.0313 * |
| net_low_s6000_dist0.5_cs[shared]|qat6 minus trees s500, around their d0 estimate[shared] | d0 | +0.1714 ± 0.0469 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.20241 ± 0.00245 |
| trees[shared] | 0.20293 ± 0.00247 |
| net_low_s1500_dist0.5_cs[prompt]|qat6 | 0.20715 ± 0.00264 |
| net_low_s3000_dist0.5_cs[prompt]|qat6 | 0.20403 ± 0.00260 |
| net_low_s6000_dist0.5_cs[prompt]|qat6 | 0.20262 ± 0.00258 |
| net_low_s1500_dist0.5_cs[shared]|qat6 | 0.20821 ± 0.00255 |
| net_low_s3000_dist0.5_cs[shared]|qat6 | 0.20304 ± 0.00256 |
| net_low_s6000_dist0.5_cs[shared]|qat6 | 0.20080 ± 0.00258 |
| net_low_s1500_dist0.5_cs[prompt]|qat6 gain over trees[prompt] | -0.0047 ± 0.0006 * |
| net_low_s3000_dist0.5_cs[prompt]|qat6 gain over trees[prompt] | -0.0016 ± 0.0005 * |
| net_low_s6000_dist0.5_cs[prompt]|qat6 gain over trees[prompt] | -0.0002 ± 0.0005 |
| net_low_s1500_dist0.5_cs[shared]|qat6 gain over trees[shared] | -0.0053 ± 0.0006 * |
| net_low_s1500_dist0.5_cs[shared]|qat6 gain over net_low_s1500_dist0.5_cs[prompt]|qat6 | -0.0011 ± 0.0004 * |
| net_low_s3000_dist0.5_cs[shared]|qat6 gain over trees[shared] | -0.0001 ± 0.0005 |
| net_low_s3000_dist0.5_cs[shared]|qat6 gain over net_low_s3000_dist0.5_cs[prompt]|qat6 | +0.0010 ± 0.0004 * |
| net_low_s6000_dist0.5_cs[shared]|qat6 gain over trees[shared] | +0.0021 ± 0.0005 * |
| net_low_s6000_dist0.5_cs[shared]|qat6 gain over net_low_s6000_dist0.5_cs[prompt]|qat6 | +0.0018 ± 0.0004 * |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit (the fit has d0 = 0)):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees[prompt] | +0.3 ± 0.0 * | +2.4 ± 0.2 * | +5.1 ± 0.4 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat[prompt] | +130.8 ± 0.5 * | +188.3 ± 0.3 * | +107.6 ± 0.8 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees s500[prompt] | +10.9 ± 0.1 * | +90.0 ± 2.9 * | +380.3 ± 19.1 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat s500[prompt] | +342.2 ± 1.3 * | +678.6 ± 4.6 * | +503.1 ± 13.4 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees[shared] | +0.3 ± 0.0 * | +2.4 ± 0.2 * | +4.5 ± 0.4 * |
| prompt | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | +0.0 ± 0.1 | -0.6 ± 0.2 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat[shared] | +120.5 ± 0.4 * | +187.6 ± 0.4 * | +103.0 ± 0.8 * |
| prompt | | trees flat[shared] minus trees flat[prompt] | -10.3 ± 0.4 * | -0.7 ± 0.4 | -4.6 ± 0.2 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees s500[shared] | +12.3 ± 0.1 * | +94.8 ± 3.1 * | +343.9 ± 15.8 * |
| prompt | | trees s500[shared] minus trees s500[prompt] | +1.4 ± 0.1 * | +4.8 ± 1.7 * | -36.5 ± 6.9 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | trees flat s500[shared] | +331.0 ± 1.5 * | +629.8 ± 2.3 * | +418.9 ± 9.2 * |
| prompt | | trees flat s500[shared] minus trees flat s500[prompt] | -11.2 ± 1.0 * | -48.8 ± 4.0 * | -84.2 ± 6.8 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_cs[prompt]|qat6 | +20.0 ± 0.2 * | +75.9 ± 1.6 * | +639.3 ± 26.5 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s3000_dist0.5_cs[prompt]|qat6 | +20.2 ± 0.2 * | +92.8 ± 2.1 * | +659.1 ± 28.0 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s6000_dist0.5_cs[prompt]|qat6 | +15.1 ± 0.2 * | +134.2 ± 2.7 * | +741.6 ± 28.4 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_cs[shared]|qat6 | +18.3 ± 0.2 * | +159.0 ± 3.6 * | +696.7 ± 27.5 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[prompt]|qat6 | -1.6 ± 0.2 * | +83.1 ± 2.7 * | +57.4 ± 6.5 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s3000_dist0.5_cs[shared]|qat6 | +22.3 ± 0.3 * | +114.2 ± 2.4 * | +684.1 ± 28.2 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[prompt]|qat6 | +2.1 ± 0.3 * | +21.4 ± 1.6 * | +25.0 ± 6.6 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s6000_dist0.5_cs[shared]|qat6 | +16.3 ± 0.2 * | +112.4 ± 1.8 * | +683.3 ± 30.2 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[prompt]|qat6 | +1.2 ± 0.2 * | -21.8 ± 1.8 * | -58.3 ± 7.7 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees[prompt] | -0.4 ± 0.9 | -0.8 ± 4.1 | -1.7 ± 0.6 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat[prompt] | -26.6 ± 13.4 | -156.1 ± 27.3 * | -48.1 ± 2.9 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees s500[prompt] | +0.9 ± 5.3 | -46.2 ± 37.8 | -9.8 ± 13.7 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat s500[prompt] | +32.5 ± 23.3 | -225.5 ± 53.2 * | -56.0 ± 15.7 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees[shared] | -0.4 ± 0.9 | -1.1 ± 3.1 | -1.3 ± 0.3 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.0 ± 0.4 | -0.3 ± 2.3 | +0.4 ± 0.3 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat[shared] | -27.5 ± 13.5 * | -172.0 ± 25.9 * | -48.0 ± 3.2 * |
| b/c daughters | | trees flat[shared] minus trees flat[prompt] | -0.9 ± 3.7 | -15.9 ± 14.6 | +0.0 ± 1.0 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees s500[shared] | +3.1 ± 6.0 | -20.3 ± 34.8 | -1.1 ± 16.2 |
| b/c daughters | | trees s500[shared] minus trees s500[prompt] | +2.2 ± 3.7 | +26.0 ± 24.2 | +8.7 ± 6.8 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | trees flat s500[shared] | +41.3 ± 22.9 | -267.7 ± 50.4 * | -63.8 ± 12.1 * |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[prompt] | +8.8 ± 6.3 | -42.2 ± 33.9 | -7.8 ± 10.5 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_cs[prompt]|qat6 | +2.9 ± 5.5 | -11.6 ± 35.6 | +65.8 ± 32.1 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s3000_dist0.5_cs[prompt]|qat6 | +6.7 ± 6.3 | -47.3 ± 36.8 | +42.9 ± 31.3 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s6000_dist0.5_cs[prompt]|qat6 | -4.6 ± 8.5 | -64.7 ± 45.6 | +74.0 ± 44.8 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_cs[shared]|qat6 | -1.2 ± 8.3 | +14.2 ± 46.9 | +68.1 ± 39.1 |
| b/c daughters | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[prompt]|qat6 | -4.0 ± 7.1 | +25.8 ± 32.6 | +2.4 ± 14.1 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s3000_dist0.5_cs[shared]|qat6 | -3.8 ± 8.5 | +5.6 ± 44.1 | +69.1 ± 37.1 |
| b/c daughters | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[prompt]|qat6 | -10.6 ± 6.6 | +53.0 ± 36.4 | +26.2 ± 12.0 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s6000_dist0.5_cs[shared]|qat6 | -9.3 ± 7.9 | -26.9 ± 50.0 | +53.7 ± 29.9 |
| b/c daughters | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[prompt]|qat6 | -4.7 ± 6.3 | +37.8 ± 30.5 | -20.3 ± 29.1 |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees[prompt] | -40.7 ± 19.4 * | -118.5 ± 34.2 * | -29.8 ± 1.5 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat[prompt] | -184.4 ± 25.0 * | -164.9 ± 42.7 * | -78.5 ± 2.3 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees s500[prompt] | -887.3 ± 99.5 * | -2441.2 ± 199.3 * | -954.3 ± 51.3 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat s500[prompt] | -1064.3 ± 91.9 * | -2369.0 ± 185.8 * | -970.0 ± 44.4 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees[shared] | -41.6 ± 16.5 * | -110.5 ± 36.3 * | -28.8 ± 1.4 * |
| displaced | | trees[shared] minus trees[prompt] | -0.9 ± 11.3 | +8.1 ± 13.2 | +1.0 ± 0.5 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat[shared] | -183.3 ± 24.2 * | -166.5 ± 42.3 * | -73.2 ± 2.0 * |
| displaced | | trees flat[shared] minus trees flat[prompt] | +1.1 ± 11.3 | -1.6 ± 18.2 | +5.3 ± 0.5 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees s500[shared] | -875.0 ± 90.7 * | -2368.1 ± 177.0 * | -882.3 ± 44.0 * |
| displaced | | trees s500[shared] minus trees s500[prompt] | +12.3 ± 27.6 | +73.1 ± 123.1 | +72.0 ± 11.8 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | trees flat s500[shared] | -846.2 ± 59.6 * | -1683.9 ± 177.2 * | -686.5 ± 34.1 * |
| displaced | | trees flat s500[shared] minus trees flat s500[prompt] | +218.1 ± 52.5 * | +685.1 ± 156.2 * | +283.6 ± 20.7 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_cs[prompt]|qat6 | -1388.3 ± 127.4 * | -5021.3 ± 275.9 * | -1893.7 ± 85.0 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s3000_dist0.5_cs[prompt]|qat6 | -1457.4 ± 125.8 * | -4974.3 ± 288.6 * | -1906.5 ± 89.8 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s6000_dist0.5_cs[prompt]|qat6 | -1579.9 ± 138.5 * | -5142.1 ± 277.4 * | -2069.0 ± 94.4 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_cs[shared]|qat6 | -1443.8 ± 134.5 * | -5289.0 ± 264.1 * | -1994.1 ± 89.0 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[prompt]|qat6 | -55.6 ± 35.2 | -267.8 ± 127.2 * | -100.4 ± 16.8 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s3000_dist0.5_cs[shared]|qat6 | -1468.2 ± 135.3 * | -5184.2 ± 260.7 * | -1998.3 ± 89.4 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[prompt]|qat6 | -10.8 ± 28.1 | -209.9 ± 141.1 | -91.8 ± 21.7 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s6000_dist0.5_cs[shared]|qat6 | -1514.7 ± 131.0 * | -5069.5 ± 286.0 * | -1968.4 ± 94.0 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[prompt]|qat6 | +65.2 ± 29.0 * | +72.6 ± 158.1 | +100.6 ± 21.1 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees[prompt] | +0.4 ± 0.1 * | -7.9 ± 7.1 | -10.4 ± 0.5 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat[prompt] | +143.0 ± 0.7 * | -162.8 ± 18.5 * | -24.4 ± 0.9 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees s500[prompt] | +13.8 ± 0.2 * | -23.7 ± 84.2 | -297.3 ± 19.5 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat s500[prompt] | +370.4 ± 1.7 * | -57.2 ± 86.0 | -276.3 ± 16.4 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees[shared] | +0.4 ± 0.1 * | -7.1 ± 7.4 | -10.1 ± 0.5 * |
| all matched | | trees[shared] minus trees[prompt] | +0.0 ± 0.0 | +0.8 ± 4.0 | +0.3 ± 0.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat[shared] | +134.8 ± 0.6 * | -155.2 ± 19.8 * | -22.8 ± 0.8 * |
| all matched | | trees flat[shared] minus trees flat[prompt] | -8.1 ± 0.4 * | +7.6 ± 8.6 | +1.6 ± 0.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees s500[shared] | +15.0 ± 0.2 * | +31.6 ± 78.6 | -279.0 ± 16.6 * |
| all matched | | trees s500[shared] minus trees s500[prompt] | +1.2 ± 0.1 * | +55.3 ± 35.1 | +18.3 ± 4.6 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | trees flat s500[shared] | +359.6 ± 2.2 * | -155.2 ± 61.3 * | -198.0 ± 12.3 * |
| all matched | | trees flat s500[shared] minus trees flat s500[prompt] | -10.8 ± 1.4 * | -98.0 ± 41.0 * | +78.3 ± 7.7 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_cs[prompt]|qat6 | +26.2 ± 0.3 * | -48.1 ± 93.3 | -542.8 ± 33.1 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s3000_dist0.5_cs[prompt]|qat6 | +26.6 ± 0.4 * | -105.8 ± 93.7 | -539.7 ± 35.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s6000_dist0.5_cs[prompt]|qat6 | +21.4 ± 0.4 * | -173.5 ± 102.4 | -559.1 ± 36.3 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_cs[shared]|qat6 | +25.8 ± 0.4 * | -55.9 ± 101.9 | -553.6 ± 34.0 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[prompt]|qat6 | -0.4 ± 0.3 | -7.8 ± 39.3 | -10.8 ± 5.4 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s3000_dist0.5_cs[shared]|qat6 | +31.1 ± 0.5 * | -80.7 ± 106.5 | -559.8 ± 34.8 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[prompt]|qat6 | +4.5 ± 0.4 * | +25.1 ± 34.9 | -20.1 ± 7.4 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s6000_dist0.5_cs[shared]|qat6 | +23.7 ± 0.4 * | -148.1 ± 100.8 | -550.5 ± 37.7 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[prompt]|qat6 | +2.3 ± 0.3 * | +25.4 ± 30.3 | +8.6 ± 7.6 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | trees[prompt] | -84.5 ± 11.7 * | -528.1 ± 85.4 * | -227.5 ± 12.9 * |
| prompt (35,833) | 2464.1 / 10080.9 / 9009.5 | trees[shared] | -81.0 ± 11.1 * | -506.9 ± 80.5 * | -206.3 ± 17.7 * |
| prompt | | trees[shared] minus trees[prompt] | +3.5 ± 7.3 | +21.1 ± 50.2 | +21.2 ± 11.1 |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | trees[prompt] | -33.9 ± 40.7 | -381.7 ± 415.4 | -113.8 ± 50.3 * |
| b/c daughters (1,474) | 1938.9 / 8442.0 / 9619.8 | trees[shared] | -38.4 ± 44.2 | -636.7 ± 367.8 | -111.1 ± 53.5 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -4.5 ± 19.4 | -255.0 ± 313.2 | +2.7 ± 13.1 |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | trees[prompt] | -276.1 ± 85.3 * | -829.2 ± 549.4 | -388.5 ± 40.8 * |
| displaced (5,028) | 4364.2 / 24386.1 / 16720.9 | trees[shared] | -198.2 ± 83.0 * | -536.2 ± 529.6 | -412.7 ± 89.3 * |
| displaced | | trees[shared] minus trees[prompt] | +77.9 ± 52.1 | +293.0 ± 329.9 | -24.2 ± 67.5 |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | trees[prompt] | -96.5 ± 11.9 * | -561.6 ± 62.3 * | -252.7 ± 12.1 * |
| all matched (40,861) | 2622.2 / 11749.0 / 10275.5 | trees[shared] | -90.4 ± 10.1 * | -515.5 ± 63.4 * | -241.2 ± 23.7 * |
| all matched | | trees[shared] minus trees[prompt] | +6.1 ± 7.4 | +46.0 ± 42.7 | +11.5 ± 18.3 |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | trees[prompt] | -52.3 ± 5.2 * | -84.4 ± 27.2 * | -70.6 ± 4.8 * |
| prompt (35,833) | 909.4 / 4208.2 / 3235.4 | trees[shared] | -50.1 ± 4.9 * | -103.8 ± 24.8 * | -64.6 ± 5.4 * |
| prompt | | trees[shared] minus trees[prompt] | +2.2 ± 2.4 | -19.4 ± 20.0 | +6.0 ± 2.7 * |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | trees[prompt] | -17.5 ± 15.8 | -111.2 ± 101.6 | -22.1 ± 21.1 |
| b/c daughters (1,474) | 544.3 / 2486.7 / 2152.5 | trees[shared] | -14.9 ± 16.0 | -116.2 ± 90.7 | -11.6 ± 18.9 |
| b/c daughters | | trees[shared] minus trees[prompt] | +2.6 ± 6.3 | -5.0 ± 44.8 | +10.5 ± 6.1 |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | trees[prompt] | -107.7 ± 27.9 * | -394.3 ± 144.4 * | -154.0 ± 18.8 * |
| displaced (5,028) | 1323.1 / 6847.8 / 3584.7 | trees[shared] | -95.1 ± 23.1 * | -250.6 ± 132.9 | -132.4 ± 23.5 * |
| displaced | | trees[shared] minus trees[prompt] | +12.7 ± 14.1 | +143.7 ± 116.9 | +21.7 ± 19.1 |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | trees[prompt] | -55.3 ± 4.7 * | -155.3 ± 24.6 * | -81.7 ± 4.5 * |
| all matched (40,861) | 948.6 / 4540.1 / 3280.4 | trees[shared] | -53.6 ± 4.3 * | -116.5 ± 19.9 * | -73.6 ± 5.7 * |
| all matched | | trees[shared] minus trees[prompt] | +1.7 ± 2.1 | +38.8 ± 19.3 * | +8.1 ± 3.5 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 53.2 / 198.2 / 169.8 | trees[prompt] | -1.2 ± 0.2 * | -5.2 ± 1.6 * | -12.7 ± 1.6 * |
| prompt (35,833) | 53.2 / 198.2 / 169.8 | trees[shared] | -0.8 ± 0.2 * | -5.9 ± 1.2 * | -10.6 ± 1.1 * |
| prompt | | trees[shared] minus trees[prompt] | +0.4 ± 0.1 * | -0.8 ± 1.0 | +2.1 ± 0.8 * |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | trees[prompt] | -0.4 ± 0.6 | -7.3 ± 6.2 | -0.5 ± 0.7 |
| b/c daughters (1,474) | 32.4 / 145.2 / 117.4 | trees[shared] | -0.4 ± 0.5 | -7.5 ± 6.3 | -0.2 ± 0.8 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.0 ± 0.4 | -0.3 ± 4.8 | +0.3 ± 0.9 |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | trees[prompt] | -62.0 ± 6.2 * | -184.0 ± 33.6 * | -68.0 ± 4.8 * |
| displaced (5,028) | 249.8 / 1508.5 / 703.0 | trees[shared] | -53.7 ± 5.1 * | -161.4 ± 24.5 * | -48.1 ± 3.7 * |
| displaced | | trees[shared] minus trees[prompt] | +8.3 ± 3.7 * | +22.6 ± 18.9 | +19.9 ± 2.4 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | trees[prompt] | -2.0 ± 0.3 * | -49.3 ± 4.6 * | -26.5 ± 1.5 * |
| all matched (40,861) | 59.9 / 345.5 / 293.4 | trees[shared] | -1.9 ± 0.3 * | -35.7 ± 3.8 * | -19.6 ± 1.2 * |
| all matched | | trees[shared] minus trees[prompt] | +0.2 ± 0.1 | +13.6 ± 2.6 * | +6.9 ± 0.7 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (35,833) | 1452.7 / 4515.4 / 4444.8 | trees[prompt] | -1.7 ± 3.3 | +212.2 ± 38.9 * | +438.2 ± 59.5 * |
| prompt (35,833) | 1452.7 / 4515.4 / 4444.8 | trees[shared] | -5.8 ± 2.9 | +147.0 ± 28.2 * | +257.5 ± 40.1 * |
| prompt | | trees[shared] minus trees[prompt] | -4.1 ± 2.7 | -65.2 ± 32.7 | -180.7 ± 24.9 * |
| b/c daughters (1,474) | 1700.0 / 6133.4 / 2981.0 | trees[prompt] | +14.8 ± 22.3 | -88.6 ± 133.6 | -50.7 ± 39.6 |
| b/c daughters (1,474) | 1700.0 / 6133.4 / 2981.0 | trees[shared] | -4.0 ± 15.8 | +50.2 ± 149.0 | -40.4 ± 29.3 |
| b/c daughters | | trees[shared] minus trees[prompt] | -18.9 ± 18.1 | +138.7 ± 115.2 | +10.3 ± 18.5 |
| displaced (5,028) | 15635.6 / 64228.9 / 29054.8 | trees[prompt] | -3653.2 ± 373.0 * | -9538.7 ± 762.4 * | -4034.5 ± 250.9 * |
| displaced (5,028) | 15635.6 / 64228.9 / 29054.8 | trees[shared] | -3080.4 ± 336.9 * | -5265.0 ± 695.2 * | -2487.5 ± 136.4 * |
| displaced | | trees[shared] minus trees[prompt] | +572.7 ± 144.0 * | +4273.7 ± 656.5 * | +1547.0 ± 133.4 * |
| all matched (40,861) | 1701.6 / 14508.2 / 11009.2 | trees[prompt] | -0.4 ± 4.4 | -1452.4 ± 189.9 * | -1112.7 ± 93.0 * |
| all matched (40,861) | 1701.6 / 14508.2 / 11009.2 | trees[shared] | -3.7 ± 5.2 | -1332.4 ± 197.1 * | -701.8 ± 51.4 * |
| all matched | | trees[shared] minus trees[prompt] | -3.3 ± 3.5 | +120.0 ± 125.6 | +410.9 ± 47.5 * |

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
| net_low_s1500_dist0.5_cs[prompt] | float | none | none |
| net_low_s1500_dist0.5_cs[prompt] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[prompt] | float | none | none |
| net_low_s3000_dist0.5_cs[prompt] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[prompt] | float | none | none |
| net_low_s6000_dist0.5_cs[prompt] | qat6 | none | none |
| net_low_s1500_dist0.5_cs[shared] | float | none | none |
| net_low_s1500_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[shared] | float | none | none |
| net_low_s3000_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[shared] | float | none | none |
| net_low_s6000_dist0.5_cs[shared] | qat6 | none | none |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4705 ± 0.0499 | 0.076 | 1.353 |
| trees, around their d0 estimate[prompt] | d0 | 2.4689 ± 0.0545 | 0.077 | 1.315 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4847 ± 0.0586 | 0.181 | 1.318 |
| trees[shared] | d0 | 2.4194 ± 0.0492 | 0.065 | 1.317 |
| trees, around their d0 estimate[shared] | d0 | 2.4026 ± 0.0549 | 0.065 | 1.319 |
| trees s500, around their d0 estimate[shared] | d0 | 2.4334 ± 0.0512 | 0.168 | 1.230 |
| trees[prompt] | z0 | 1.2892 ± 0.0123 | 0.887 | 1.902 |
| trees[shared] | z0 | 1.2907 ± 0.0117 | 0.863 | 1.873 |
| trees[prompt] | tanL | 0.8596 ± 0.0149 | 0.778 | 1.859 |
| trees[shared] | tanL | 0.8550 ± 0.0147 | 0.759 | 1.823 |
| trees[prompt] | 1/R | 1.3268 ± 0.0177 | 0.859 | 1.914 |
| trees[shared] | 1/R | 1.3265 ± 0.0118 | 0.831 | 1.865 |
| trees[prompt] | φ0 | 1.4073 ± 0.0266 | 0.735 | 1.824 |
| trees[shared] | φ0 | 1.4038 ± 0.0238 | 0.703 | 1.751 |

| comparison | head | difference |
|---|---|---|

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.17974 ± 0.00219 |
| trees[shared] | 0.18104 ± 0.00213 |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit (the fit has d0 = 0)):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees[prompt] | +0.4 ± 0.0 * | +1.9 ± 0.1 * | +5.3 ± 0.3 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat[prompt] | +131.0 ± 0.5 * | +188.7 ± 0.4 * | +111.1 ± 0.4 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees s500[prompt] | +11.2 ± 0.1 * | +88.4 ± 2.4 * | +355.4 ± 11.4 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat s500[prompt] | +344.5 ± 1.4 * | +680.1 ± 3.8 * | +485.3 ± 6.5 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees[shared] | +0.4 ± 0.0 * | +2.0 ± 0.1 * | +5.0 ± 0.3 * |
| prompt | | trees[shared] minus trees[prompt] | +0.0 ± 0.0 | +0.0 ± 0.1 | -0.3 ± 0.1 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat[shared] | +121.1 ± 0.4 * | +187.5 ± 0.5 * | +106.2 ± 0.4 * |
| prompt | | trees flat[shared] minus trees flat[prompt] | -10.0 ± 0.4 * | -1.2 ± 0.3 * | -4.8 ± 0.1 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees s500[shared] | +12.5 ± 0.1 * | +89.5 ± 2.2 * | +320.6 ± 9.7 * |
| prompt | | trees s500[shared] minus trees s500[prompt] | +1.4 ± 0.0 * | +1.1 ± 1.5 | -34.8 ± 4.2 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | trees flat s500[shared] | +330.5 ± 1.1 * | +630.8 ± 2.9 * | +415.5 ± 6.5 * |
| prompt | | trees flat s500[shared] minus trees flat s500[prompt] | -14.0 ± 0.9 * | -49.3 ± 3.1 * | -69.8 ± 5.8 * |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees[prompt] | -0.1 ± 1.0 | -0.7 ± 0.9 | -0.3 ± 0.2 * |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat[prompt] | +38.4 ± 17.6 * | -54.9 ± 61.9 | -10.1 ± 9.5 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees s500[prompt] | +2.7 ± 6.3 | +82.9 ± 55.1 | +1.8 ± 6.8 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat s500[prompt] | +144.0 ± 34.4 * | +221.4 ± 157.7 | +67.9 ± 39.0 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees[shared] | -0.2 ± 0.8 | -0.7 ± 1.4 | -0.3 ± 0.1 * |
| b/c daughters | | trees[shared] minus trees[prompt] | -0.0 ± 0.3 | -0.0 ± 0.7 | +0.0 ± 0.1 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat[shared] | +31.8 ± 16.5 | -65.2 ± 63.1 | -11.2 ± 9.0 |
| b/c daughters | | trees flat[shared] minus trees flat[prompt] | -6.6 ± 7.0 | -10.3 ± 9.3 | -1.2 ± 1.3 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees s500[shared] | +4.7 ± 7.0 | +105.0 ± 115.8 | +82.0 ± 75.1 |
| b/c daughters | | trees s500[shared] minus trees s500[prompt] | +2.0 ± 6.3 | +22.2 ± 105.4 | +80.1 ± 69.1 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | trees flat s500[shared] | +163.1 ± 40.2 * | +300.4 ± 159.6 | +86.3 ± 39.4 * |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[prompt] | +19.1 ± 22.9 | +79.0 ± 60.9 | +18.4 ± 14.1 |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees[prompt] | -44.9 ± 20.4 * | -63.6 ± 30.4 * | -37.0 ± 1.3 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat[prompt] | -154.8 ± 24.7 * | -131.2 ± 39.1 * | -88.3 ± 1.8 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees s500[prompt] | -1295.5 ± 89.9 * | -2281.2 ± 217.8 * | -1159.5 ± 36.3 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat s500[prompt] | -1491.0 ± 71.1 * | -2256.5 ± 175.6 * | -1145.1 ± 32.7 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees[shared] | -37.6 ± 17.6 * | -55.5 ± 39.1 | -35.6 ± 1.2 * |
| displaced | | trees[shared] minus trees[prompt] | +7.2 ± 11.5 | +8.1 ± 15.7 | +1.4 ± 0.5 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat[shared] | -146.7 ± 25.5 * | -103.5 ± 34.0 * | -81.4 ± 1.7 * |
| displaced | | trees flat[shared] minus trees flat[prompt] | +8.1 ± 9.6 | +27.7 ± 17.3 | +6.9 ± 0.5 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees s500[shared] | -1189.2 ± 84.7 * | -1977.5 ± 213.8 * | -1044.9 ± 30.0 * |
| displaced | | trees s500[shared] minus trees s500[prompt] | +106.3 ± 25.4 * | +303.7 ± 132.4 * | +114.6 ± 13.1 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | trees flat s500[shared] | -1202.5 ± 66.1 * | -1471.5 ± 194.9 * | -805.6 ± 24.6 * |
| displaced | | trees flat s500[shared] minus trees flat s500[prompt] | +288.5 ± 59.4 * | +785.0 ± 163.3 * | +339.5 ± 18.6 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees[prompt] | +0.5 ± 0.0 * | -24.4 ± 8.3 * | -11.8 ± 0.4 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat[prompt] | +141.9 ± 0.5 * | -180.7 ± 16.4 * | -25.1 ± 0.6 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees s500[prompt] | +13.4 ± 0.1 * | -142.4 ± 49.8 * | -337.8 ± 12.2 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat s500[prompt] | +373.7 ± 1.4 * | -188.7 ± 58.2 * | -306.6 ± 11.0 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees[shared] | +0.5 ± 0.0 * | -18.3 ± 8.3 * | -11.3 ± 0.4 * |
| all matched | | trees[shared] minus trees[prompt] | -0.0 ± 0.0 | +6.1 ± 6.3 | +0.4 ± 0.1 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat[shared] | +132.7 ± 0.5 * | -178.9 ± 16.5 * | -23.1 ± 0.5 * |
| all matched | | trees flat[shared] minus trees flat[prompt] | -9.2 ± 0.3 * | +1.8 ± 7.2 | +2.0 ± 0.2 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees s500[shared] | +14.6 ± 0.1 * | -96.1 ± 41.2 * | -307.5 ± 10.0 * |
| all matched | | trees s500[shared] minus trees s500[prompt] | +1.2 ± 0.1 * | +46.3 ± 26.0 | +30.3 ± 4.1 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | trees flat s500[shared] | +360.6 ± 1.5 * | -296.6 ± 53.6 * | -215.8 ± 8.5 * |
| all matched | | trees flat s500[shared] minus trees flat s500[prompt] | -13.2 ± 0.9 * | -107.9 ± 26.7 * | +90.8 ± 6.1 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | trees[prompt] | -105.1 ± 11.1 * | -446.9 ± 70.0 * | -238.6 ± 9.9 * |
| prompt (41,827) | 2536.2 / 10152.3 / 9017.8 | trees[shared] | -90.7 ± 10.9 * | -422.6 ± 75.1 * | -231.5 ± 15.9 * |
| prompt | | trees[shared] minus trees[prompt] | +14.4 ± 5.4 * | +24.3 ± 36.4 | +7.1 ± 13.0 |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | trees[prompt] | -99.0 ± 155.4 | -582.2 ± 351.4 | -141.8 ± 73.4 |
| b/c daughters (131) | 1767.3 / 8348.8 / 11264.3 | trees[shared] | -93.8 ± 146.5 | -570.9 ± 310.3 | -152.6 ± 74.8 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +5.2 ± 112.9 | +11.3 ± 163.8 | -10.9 ± 16.9 |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | trees[prompt] | -389.5 ± 79.8 * | -2488.0 ± 600.3 * | -527.7 ± 36.7 * |
| displaced (4,757) | 5069.8 / 29016.3 / 17240.4 | trees[shared] | -292.6 ± 81.7 * | -1976.2 ± 662.5 * | -548.3 ± 70.1 * |
| displaced | | trees[shared] minus trees[prompt] | +96.9 ± 45.8 * | +511.8 ± 346.1 | -20.6 ± 62.8 |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | trees[prompt] | -122.0 ± 10.2 * | -476.9 ± 74.3 * | -281.4 ± 11.0 * |
| all matched (46,584) | 2716.3 / 11834.3 / 10167.0 | trees[shared] | -111.1 ± 9.2 * | -456.0 ± 64.2 * | -279.3 ± 16.9 * |
| all matched | | trees[shared] minus trees[prompt] | +10.9 ± 5.6 | +20.8 ± 50.0 | +2.1 ± 14.8 |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | trees[prompt] | -55.5 ± 5.4 * | -115.9 ± 24.7 * | -70.2 ± 3.9 * |
| prompt (41,827) | 940.2 / 4444.9 / 3100.6 | trees[shared] | -54.7 ± 5.3 * | -89.7 ± 22.9 * | -66.7 ± 4.8 * |
| prompt | | trees[shared] minus trees[prompt] | +0.8 ± 2.3 | +26.2 ± 15.8 | +3.6 ± 3.6 |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | trees[prompt] | -5.8 ± 42.8 | -194.4 ± 112.6 | -60.0 ± 14.8 * |
| b/c daughters (131) | 497.7 / 2416.8 / 2325.1 | trees[shared] | -4.9 ± 47.0 | -292.5 ± 142.1 * | -58.1 ± 16.6 * |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.9 ± 29.2 | -98.1 ± 47.1 * | +1.9 ± 4.1 |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | trees[prompt] | -85.9 ± 22.6 * | -688.1 ± 148.0 * | -208.8 ± 16.2 * |
| displaced (4,757) | 1556.7 / 7702.8 / 3889.6 | trees[shared] | -106.7 ± 19.6 * | -453.7 ± 152.5 * | -187.4 ± 16.0 * |
| displaced | | trees[shared] minus trees[prompt] | -20.9 ± 15.4 | +234.4 ± 95.1 * | +21.4 ± 10.6 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | trees[prompt] | -60.4 ± 4.4 * | -119.0 ± 25.2 * | -87.1 ± 4.1 * |
| all matched (46,584) | 992.2 / 4718.2 / 3190.1 | trees[shared] | -62.1 ± 4.0 * | -96.6 ± 23.9 * | -81.4 ± 4.7 * |
| all matched | | trees[shared] minus trees[prompt] | -1.7 ± 2.3 | +22.4 ± 13.2 | +5.7 ± 3.4 |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 54.9 / 197.0 / 151.6 | trees[prompt] | -1.0 ± 0.2 * | -5.5 ± 1.3 * | -11.1 ± 1.5 * |
| prompt (41,827) | 54.9 / 197.0 / 151.6 | trees[shared] | -0.8 ± 0.2 * | -5.3 ± 1.1 * | -9.0 ± 1.1 * |
| prompt | | trees[shared] minus trees[prompt] | +0.2 ± 0.1 | +0.2 ± 1.0 | +2.1 ± 0.6 * |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | trees[prompt] | +2.5 ± 2.6 | -1.2 ± 7.3 | -2.8 ± 2.4 |
| b/c daughters (131) | 21.9 / 124.1 / 102.9 | trees[shared] | +2.6 ± 2.8 | +0.7 ± 5.8 | -9.8 ± 8.1 |
| b/c daughters | | trees[shared] minus trees[prompt] | +0.2 ± 1.6 | +1.9 ± 4.4 | -7.0 ± 5.8 |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | trees[prompt] | -89.3 ± 6.0 * | -274.6 ± 32.2 * | -84.5 ± 5.2 * |
| displaced (4,757) | 336.0 / 1901.1 / 825.5 | trees[shared] | -70.5 ± 6.0 * | -173.2 ± 34.0 * | -59.2 ± 3.1 * |
| displaced | | trees[shared] minus trees[prompt] | +18.8 ± 4.1 * | +101.5 ± 28.3 * | +25.3 ± 2.9 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | trees[prompt] | -2.0 ± 0.2 * | -48.3 ± 3.7 * | -28.7 ± 1.5 * |
| all matched (46,584) | 61.8 / 349.2 / 300.4 | trees[shared] | -1.6 ± 0.2 * | -36.1 ± 3.1 * | -20.7 ± 0.9 * |
| all matched | | trees[shared] minus trees[prompt] | +0.4 ± 0.2 * | +12.2 ± 2.1 * | +8.0 ± 0.8 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (41,827) | 1505.1 / 4488.5 / 3853.7 | trees[prompt] | +4.2 ± 4.0 | +198.0 ± 29.1 * | +424.1 ± 50.5 * |
| prompt (41,827) | 1505.1 / 4488.5 / 3853.7 | trees[shared] | +1.5 ± 3.4 | +162.4 ± 29.5 * | +266.9 ± 29.2 * |
| prompt | | trees[shared] minus trees[prompt] | -2.7 ± 3.0 | -35.7 ± 19.6 | -157.2 ± 26.5 * |
| b/c daughters (131) | 1124.9 / 4541.2 / 3085.7 | trees[prompt] | +17.6 ± 30.7 | +1182.9 ± 357.7 * | +76.6 ± 72.9 |
| b/c daughters (131) | 1124.9 / 4541.2 / 3085.7 | trees[shared] | +37.9 ± 48.1 | +569.2 ± 184.4 * | +46.8 ± 37.3 |
| b/c daughters | | trees[shared] minus trees[prompt] | +20.3 ± 51.7 | -613.7 ± 180.0 * | -29.8 ± 36.0 |
| displaced (4,757) | 20539.2 / 74854.7 / 33203.2 | trees[prompt] | -4672.4 ± 420.2 * | -10665.0 ± 1164.6 * | -5162.8 ± 168.5 * |
| displaced (4,757) | 20539.2 / 74854.7 / 33203.2 | trees[shared] | -3627.7 ± 371.9 * | -5953.2 ± 790.8 * | -3107.2 ± 95.6 * |
| displaced | | trees[shared] minus trees[prompt] | +1044.7 ± 193.8 * | +4711.8 ± 912.6 * | +2055.7 ± 115.8 * |
| all matched (46,584) | 1732.2 / 15046.9 / 11221.1 | trees[prompt] | +5.9 ± 3.7 | -1595.7 ± 233.4 * | -1386.4 ± 55.2 * |
| all matched (46,584) | 1732.2 / 15046.9 / 11221.1 | trees[shared] | +5.5 ± 3.8 | -1349.4 ± 218.3 * | -841.3 ± 32.1 * |
| all matched | | trees[shared] minus trees[prompt] | -0.3 ± 2.6 | +246.3 ± 102.4 * | +545.1 ± 35.0 * |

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
| net_low_s1500_dist0.5_cs[displaced] | float | none | none |
| net_low_s1500_dist0.5_cs[displaced] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[displaced] | float | none | none |
| net_low_s3000_dist0.5_cs[displaced] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[displaced] | float | none | none |
| net_low_s6000_dist0.5_cs[displaced] | qat6 | none | none |
| net_low_s1500_dist0.5_cs[shared] | float | none | none |
| net_low_s1500_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[shared] | float | none | none |
| net_low_s3000_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[shared] | float | none | none |
| net_low_s6000_dist0.5_cs[shared] | qat6 | none | none |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6094 ± 0.0857 | 0.906 | 2.036 |
| trees, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees[shared] | d0 | 1.4154 ± 0.0788 | 0.837 | 2.287 |
| trees, around their d0 estimate[shared] | d0 | 1.4216 ± 0.0839 | 0.820 | 2.264 |
| trees s500, around their d0 estimate[shared] | d0 | 1.4676 ± 0.0789 | 0.771 | 2.457 |
| trees[displaced] | z0 | 1.8221 ± 0.0838 | 0.868 | 1.924 |
| trees[shared] | z0 | 1.6968 ± 0.0847 | 0.816 | 1.970 |
| trees[displaced] | tanL | 1.1688 ± 0.0754 | 0.895 | 1.951 |
| trees[shared] | tanL | 1.1205 ± 0.0537 | 0.885 | 1.982 |
| trees[displaced] | 1/R | 0.9120 ± 0.1024 | 0.882 | 2.052 |
| trees[shared] | 1/R | 0.8408 ± 0.0913 | 0.790 | 2.125 |
| trees[displaced] | φ0 | 1.1494 ± 0.0733 | 0.894 | 2.113 |
| trees[shared] | φ0 | 1.0469 ± 0.0683 | 0.847 | 2.428 |

| comparison | head | difference |
|---|---|---|

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37586 ± 0.00985 |
| trees[shared] | 0.38023 ± 0.00919 |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees[displaced] | -2165.1 ± 166.0 * | -1407.3 ± 415.8 * | -885.3 ± 63.2 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat[displaced] | -1394.8 ± 192.3 * | -448.7 ± 484.3 | -506.4 ± 83.9 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees s500[displaced] | -2165.1 ± 166.0 * | -1407.3 ± 415.8 * | -885.3 ± 63.2 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat s500[displaced] | -1394.8 ± 192.3 * | -448.7 ± 484.3 | -506.4 ± 83.9 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees[shared] | -25.7 ± 15.8 | -37.3 ± 24.6 | -8.4 ± 1.0 * |
| prompt | | trees[shared] minus trees[displaced] | +2139.4 ± 165.4 * | +1370.0 ± 412.1 * | +877.0 ± 62.8 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat[shared] | +53.6 ± 29.3 | -43.3 ± 32.6 | +3.9 ± 1.2 * |
| prompt | | trees flat[shared] minus trees flat[displaced] | +1448.4 ± 187.8 * | +405.4 ± 485.2 | +510.4 ± 84.0 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees s500[shared] | -1438.1 ± 161.4 * | -902.9 ± 427.9 * | -519.9 ± 43.3 * |
| prompt | | trees s500[shared] minus trees s500[displaced] | +727.0 ± 114.4 * | +504.4 ± 299.9 | +365.4 ± 45.3 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | trees flat s500[shared] | -1514.0 ± 166.3 * | -875.2 ± 434.3 * | -479.0 ± 33.5 * |
| prompt | | trees flat s500[shared] minus trees flat s500[displaced] | -119.2 ± 142.9 | -426.5 ± 655.7 | +27.4 ± 76.2 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees[displaced] | -538.4 ± 736.0 | +1088.2 ± 847.6 | -231.5 ± 130.8 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat[displaced] | -778.1 ± 674.5 | -1900.1 ± 1042.8 | -187.0 ± 153.9 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees s500[displaced] | -538.4 ± 736.0 | +1088.2 ± 847.6 | -231.5 ± 130.8 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat s500[displaced] | -778.1 ± 674.5 | -1900.1 ± 1042.8 | -187.0 ± 153.9 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees[shared] | +21.8 ± 17.4 | +45.5 ± 17.3 * | +8.1 ± 4.4 |
| b/c daughters | | trees[shared] minus trees[displaced] | +560.2 ± 738.6 | -1042.7 ± 844.8 | +239.5 ± 129.1 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat[shared] | +48.4 ± 40.7 | -17.5 ± 26.9 | -3.0 ± 4.7 |
| b/c daughters | | trees flat[shared] minus trees flat[displaced] | +826.5 ± 673.6 | +1882.6 ± 1043.1 | +184.0 ± 155.1 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees s500[shared] | +214.7 ± 326.1 | +1569.9 ± 674.8 * | +136.7 ± 132.2 |
| b/c daughters | | trees s500[shared] minus trees s500[displaced] | +753.2 ± 731.3 | +481.7 ± 674.8 | +368.2 ± 133.3 * |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | trees flat s500[shared] | +124.2 ± 543.4 | +671.9 ± 489.8 | +42.1 ± 143.1 |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[displaced] | +902.2 ± 708.1 | +2572.0 ± 1204.9 * | +229.1 ± 215.9 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees[displaced] | -772.1 ± 218.3 * | -575.2 ± 774.5 | -397.4 ± 112.7 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat[displaced] | -322.2 ± 208.3 | -133.9 ± 842.6 | -116.9 ± 126.8 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees s500[displaced] | -772.1 ± 218.3 * | -575.2 ± 774.5 | -397.4 ± 112.7 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat s500[displaced] | -322.2 ± 208.3 | -133.9 ± 842.6 | -116.9 ± 126.8 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees[shared] | -17.1 ± 21.8 | -40.0 ± 27.2 | -4.5 ± 1.9 * |
| displaced | | trees[shared] minus trees[displaced] | +755.0 ± 220.3 * | +535.2 ± 777.3 | +392.9 ± 112.6 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat[shared] | +26.0 ± 32.8 | +9.7 ± 40.4 | -1.6 ± 2.0 |
| displaced | | trees flat[shared] minus trees flat[displaced] | +348.2 ± 207.9 | +143.6 ± 856.7 | +115.3 ± 127.8 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees s500[shared] | -170.0 ± 177.3 | -719.1 ± 597.0 | -240.2 ± 73.8 * |
| displaced | | trees s500[shared] minus trees s500[displaced] | +602.1 ± 174.0 * | -143.9 ± 773.0 | +157.3 ± 71.9 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | trees flat s500[shared] | -309.6 ± 179.3 | -370.2 ± 532.1 | -136.0 ± 59.0 * |
| displaced | | trees flat s500[shared] minus trees flat s500[displaced] | +12.6 ± 183.0 | -236.3 ± 1005.1 | -19.1 ± 107.0 |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees[displaced] | -2019.2 ± 123.0 * | -951.2 ± 336.1 * | -737.9 ± 55.0 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat[displaced] | -1328.2 ± 149.0 * | -324.1 ± 375.4 | -389.1 ± 71.0 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees s500[displaced] | -2019.2 ± 123.0 * | -951.2 ± 336.1 * | -737.9 ± 55.0 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat s500[displaced] | -1328.2 ± 149.0 * | -324.1 ± 375.4 | -389.1 ± 71.0 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees[shared] | -20.7 ± 15.9 | -22.0 ± 27.1 | -7.2 ± 0.9 * |
| all matched | | trees[shared] minus trees[displaced] | +1998.5 ± 121.6 * | +929.2 ± 332.2 * | +730.7 ± 54.7 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat[shared] | +19.2 ± 22.0 | -43.0 ± 34.3 | +2.3 ± 0.9 * |
| all matched | | trees flat[shared] minus trees flat[displaced] | +1347.4 ± 142.6 * | +281.1 ± 373.6 | +391.4 ± 71.1 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees s500[shared] | -1267.0 ± 122.3 * | -740.2 ± 317.0 * | -436.0 ± 37.8 * |
| all matched | | trees s500[shared] minus trees s500[displaced] | +752.1 ± 97.7 * | +211.0 ± 292.7 | +301.9 ± 37.9 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | trees flat s500[shared] | -1323.0 ± 123.9 * | -605.1 ± 317.7 | -375.9 ± 30.2 * |
| all matched | | trees flat s500[shared] minus trees flat s500[displaced] | +5.2 ± 120.4 | -281.0 ± 456.6 | +13.2 ± 62.5 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 27921.4 / 94919.6 / 42992.1 | trees[displaced] | -11252.5 ± 705.5 * | -29886.8 ± 3374.3 * | -14290.3 ± 774.8 * |
| prompt (2,334) | 27921.4 / 94919.6 / 42992.1 | trees[shared] | -9073.9 ± 647.0 * | -16848.6 ± 2390.4 * | -8194.4 ± 353.4 * |
| prompt | | trees[shared] minus trees[displaced] | +2178.7 ± 438.7 * | +13038.3 ± 3007.5 * | +6095.9 ± 542.5 * |
| b/c daughters (123) | 34747.5 / 102374.1 / 50245.1 | trees[displaced] | -8384.4 ± 4699.9 | -22453.8 ± 14441.7 | -15264.7 ± 5313.9 * |
| b/c daughters (123) | 34747.5 / 102374.1 / 50245.1 | trees[shared] | -5646.7 ± 4760.8 | -9346.3 ± 6527.8 | -8025.4 ± 2191.2 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +2737.7 ± 2548.8 | +13107.4 ± 11813.8 | +7239.3 ± 3473.0 * |
| displaced (1,019) | 16548.5 / 86768.5 / 35378.0 | trees[displaced] | -3710.1 ± 869.8 * | -29101.9 ± 5929.6 * | -9176.1 ± 1642.6 * |
| displaced (1,019) | 16548.5 / 86768.5 / 35378.0 | trees[shared] | -2562.5 ± 746.0 * | -19883.1 ± 4188.6 * | -6001.1 ± 765.5 * |
| displaced | | trees[shared] minus trees[displaced] | +1147.6 ± 766.9 | +9218.8 ± 4617.5 | +3175.0 ± 1009.8 * |
| all matched (3,353) | 25030.0 / 92037.1 / 40828.6 | trees[displaced] | -9679.2 ± 658.9 * | -28349.1 ± 2445.8 * | -12862.9 ± 668.0 * |
| all matched (3,353) | 25030.0 / 92037.1 / 40828.6 | trees[shared] | -8034.6 ± 514.5 * | -18322.5 ± 2536.5 * | -7584.7 ± 296.2 * |
| all matched | | trees[shared] minus trees[displaced] | +1644.7 ± 395.0 * | +10026.6 ± 3034.9 * | +5278.2 ± 453.7 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | trees[displaced] | -3038.6 ± 174.8 * | -6384.1 ± 595.1 * | -3099.5 ± 144.7 * |
| prompt (2,334) | 7373.7 / 19061.3 / 8972.5 | trees[shared] | -2378.0 ± 168.3 * | -4155.6 ± 460.7 * | -2128.3 ± 89.5 * |
| prompt | | trees[shared] minus trees[displaced] | +660.6 ± 129.7 * | +2228.5 ± 333.7 * | +971.2 ± 78.3 * |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | trees[displaced] | -2117.7 ± 1529.3 | -6636.2 ± 3646.3 | -3070.2 ± 1304.7 * |
| b/c daughters (123) | 7022.3 / 20645.4 / 9759.7 | trees[shared] | -1399.4 ± 1090.4 | -5834.6 ± 2173.1 * | -2148.9 ± 608.3 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +718.3 ± 730.0 | +801.6 ± 2478.1 | +921.4 ± 785.4 |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | trees[displaced] | -638.2 ± 232.5 * | -4217.7 ± 909.0 * | -1771.5 ± 356.3 * |
| displaced (1,019) | 3580.3 / 15650.8 / 6939.7 | trees[shared] | -429.2 ± 221.8 | -3236.5 ± 708.3 * | -1442.7 ± 195.8 * |
| displaced | | trees[shared] minus trees[displaced] | +209.0 ± 140.7 | +981.2 ± 493.3 | +328.8 ± 192.7 |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | trees[displaced] | -2589.6 ± 115.9 * | -6235.4 ± 555.9 * | -2738.8 ± 130.4 * |
| all matched (3,353) | 6475.2 / 18627.2 / 8406.9 | trees[shared] | -2074.4 ± 104.7 * | -4108.3 ± 467.1 * | -1942.3 ± 77.0 * |
| all matched | | trees[shared] minus trees[displaced] | +515.2 ± 89.8 * | +2127.1 ± 283.7 * | +796.5 ± 74.1 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | trees[displaced] | -194.0 ± 12.7 * | -208.0 ± 44.1 * | -113.3 ± 7.8 * |
| prompt (2,334) | 547.1 / 1519.2 / 795.3 | trees[shared] | -153.3 ± 13.4 * | -149.2 ± 39.4 * | -90.5 ± 6.4 * |
| prompt | | trees[shared] minus trees[displaced] | +40.7 ± 8.4 * | +58.9 ± 28.3 * | +22.8 ± 3.8 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | trees[displaced] | -117.0 ± 29.6 * | -49.9 ± 52.0 | -78.7 ± 29.4 * |
| b/c daughters (123) | 456.2 / 1374.4 / 690.0 | trees[shared] | -83.3 ± 25.7 * | +21.1 ± 47.6 | -34.5 ± 9.9 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +33.8 ± 24.3 | +71.0 ± 28.7 * | +44.2 ± 24.2 |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | trees[displaced] | -63.8 ± 12.6 * | -134.6 ± 76.7 | -37.3 ± 15.1 * |
| displaced (1,019) | 338.4 / 1636.9 / 826.2 | trees[shared] | -31.3 ± 12.7 * | -75.3 ± 54.2 | -21.4 ± 8.7 * |
| displaced | | trees[shared] minus trees[displaced] | +32.5 ± 12.1 * | +59.3 ± 49.1 | +15.9 ± 8.0 |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | trees[displaced] | -156.7 ± 11.5 * | -183.2 ± 39.6 * | -88.7 ± 7.0 * |
| all matched (3,353) | 491.0 / 1552.9 / 804.8 | trees[shared] | -121.3 ± 11.3 * | -135.2 ± 38.7 * | -68.2 ± 5.3 * |
| all matched | | trees[shared] minus trees[displaced] | +35.3 ± 8.3 * | +47.9 ± 23.7 * | +20.5 ± 3.5 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (2,334) | 27958.0 / 80167.6 / 40246.4 | trees[displaced] | -9755.2 ± 552.0 * | -6802.4 ± 1644.7 * | -4766.7 ± 312.1 * |
| prompt (2,334) | 27958.0 / 80167.6 / 40246.4 | trees[shared] | -6518.3 ± 577.6 * | -2434.4 ± 1391.8 | -2792.1 ± 194.3 * |
| prompt | | trees[shared] minus trees[displaced] | +3236.9 ± 373.5 * | +4368.0 ± 1514.2 * | +1974.6 ± 210.2 * |
| b/c daughters (123) | 24839.9 / 79459.2 / 36548.9 | trees[displaced] | -4615.7 ± 1992.3 * | +671.5 ± 2817.5 | -1795.2 ± 669.2 * |
| b/c daughters (123) | 24839.9 / 79459.2 / 36548.9 | trees[shared] | -1301.9 ± 1458.4 | -364.8 ± 1402.8 | -321.4 ± 335.5 |
| b/c daughters | | trees[shared] minus trees[displaced] | +3313.8 ± 1603.0 * | -1036.3 ± 2430.6 | +1473.7 ± 738.6 |
| displaced (1,019) | 17176.2 / 80833.8 / 38340.9 | trees[displaced] | -3558.5 ± 844.3 * | -4253.6 ± 3748.7 | -2006.4 ± 539.9 * |
| displaced (1,019) | 17176.2 / 80833.8 / 38340.9 | trees[shared] | -1801.6 ± 630.0 * | -1841.6 ± 3254.9 | -903.3 ± 331.8 * |
| displaced | | trees[shared] minus trees[displaced] | +1757.0 ± 704.5 * | +2412.0 ± 1830.8 | +1103.1 ± 324.6 * |
| all matched (3,353) | 25269.3 / 80119.1 / 39677.0 | trees[displaced] | -8374.1 ± 487.3 * | -6132.5 ± 1374.1 * | -3935.4 ± 256.7 * |
| all matched (3,353) | 25269.3 / 80119.1 / 39677.0 | trees[shared] | -5724.6 ± 475.2 * | -2194.4 ± 1015.4 * | -2227.8 ± 172.6 * |
| all matched | | trees[shared] minus trees[displaced] | +2649.5 ± 379.2 * | +3938.1 ± 1239.5 * | +1707.6 ± 159.8 * |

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
| net_low_s1500_dist0.5_cs[displaced] | float | start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_cs[displaced] | qat6 | start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[displaced] | float | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[displaced] | qat6 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s6000_dist0.5_cs[displaced] | float | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s6000_dist0.5_cs[displaced] | qat6 | none | d0 width, start radius, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_cs[shared] | float | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_cs[shared] | qat6 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[shared] | float | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[shared] | qat6 | start radius | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s6000_dist0.5_cs[shared] | float | none | d0 width, start radius, d0 corr. prompt, d0 corr. displaced |
| net_low_s6000_dist0.5_cs[shared] | qat6 | none | d0 width, d0 corr. prompt, d0 corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.8475 ± 0.0708 | 0.902 | 1.983 |
| trees, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees s500, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees[shared] | d0 | 1.6802 ± 0.0688 | 0.813 | 2.259 |
| trees, around their d0 estimate[shared] | d0 | 1.6896 ± 0.0694 | 0.809 | 2.163 |
| trees s500, around their d0 estimate[shared] | d0 | 1.7532 ± 0.0693 | 0.787 | 2.339 |
| net_low_s1500_dist0.5_cs[displaced]|qat6 | d0 | 2.0332 ± 0.0700 | 0.749 | 1.997 |
| net_low_s3000_dist0.5_cs[displaced]|qat6 | d0 | 2.0653 ± 0.0704 | 0.704 | 1.932 |
| net_low_s6000_dist0.5_cs[displaced]|qat6 | d0 | 2.0743 ± 0.0709 | 0.723 | 1.989 |
| net_low_s1500_dist0.5_cs[shared]|qat6 | d0 | 1.8050 ± 0.0669 | 0.777 | 2.449 |
| net_low_s3000_dist0.5_cs[shared]|qat6 | d0 | 1.8921 ± 0.0693 | 0.679 | 2.105 |
| net_low_s6000_dist0.5_cs[shared]|qat6 | d0 | 1.9483 ± 0.0687 | 0.669 | 2.062 |
| trees[displaced] | z0 | 1.9884 ± 0.0741 | 0.895 | 1.919 |
| trees[shared] | z0 | 1.8996 ± 0.0703 | 0.834 | 2.014 |
| trees[displaced] | tanL | 1.4188 ± 0.0542 | 0.911 | 1.883 |
| trees[shared] | tanL | 1.3157 ± 0.0540 | 0.883 | 1.962 |
| trees[displaced] | 1/R | 1.0723 ± 0.0568 | 0.882 | 1.990 |
| trees[shared] | 1/R | 0.9751 ± 0.0591 | 0.792 | 2.121 |
| trees[displaced] | φ0 | 1.3599 ± 0.0552 | 0.899 | 2.045 |
| trees[shared] | φ0 | 1.2563 ± 0.0512 | 0.847 | 2.301 |

| comparison | head | difference |
|---|---|---|
| net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[displaced]|qat6 | d0 | -0.2282 ± 0.0133 * |
| net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[displaced]|qat6 | d0 | -0.1732 ± 0.0108 * |
| net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[displaced]|qat6 | d0 | -0.1261 ± 0.0114 * |
| net_low_s1500_dist0.5_cs[displaced]|qat6 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0018 ± 0.0109 |
| net_low_s3000_dist0.5_cs[displaced]|qat6 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0303 ± 0.0105 * |
| net_low_s6000_dist0.5_cs[displaced]|qat6 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0393 ± 0.0105 * |
| net_low_s1500_dist0.5_cs[shared]|qat6 minus trees s500, around their d0 estimate[shared] | d0 | +0.0519 ± 0.0157 * |
| net_low_s3000_dist0.5_cs[shared]|qat6 minus trees s500, around their d0 estimate[shared] | d0 | +0.1390 ± 0.0130 * |
| net_low_s6000_dist0.5_cs[shared]|qat6 minus trees s500, around their d0 estimate[shared] | d0 | +0.1951 ± 0.0147 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37192 ± 0.00719 |
| trees[shared] | 0.38006 ± 0.00704 |
| net_low_s1500_dist0.5_cs[displaced]|qat6 | 0.37938 ± 0.00730 |
| net_low_s3000_dist0.5_cs[displaced]|qat6 | 0.37302 ± 0.00705 |
| net_low_s6000_dist0.5_cs[displaced]|qat6 | 0.36660 ± 0.00736 |
| net_low_s1500_dist0.5_cs[shared]|qat6 | 0.39525 ± 0.00778 |
| net_low_s3000_dist0.5_cs[shared]|qat6 | 0.38873 ± 0.00743 |
| net_low_s6000_dist0.5_cs[shared]|qat6 | 0.37796 ± 0.00712 |
| net_low_s1500_dist0.5_cs[displaced]|qat6 gain over trees[displaced] | -0.0075 ± 0.0026 * |
| net_low_s3000_dist0.5_cs[displaced]|qat6 gain over trees[displaced] | -0.0011 ± 0.0026 |
| net_low_s6000_dist0.5_cs[displaced]|qat6 gain over trees[displaced] | +0.0053 ± 0.0026 * |
| net_low_s1500_dist0.5_cs[shared]|qat6 gain over trees[shared] | -0.0152 ± 0.0029 * |
| net_low_s1500_dist0.5_cs[shared]|qat6 gain over net_low_s1500_dist0.5_cs[displaced]|qat6 | -0.0159 ± 0.0025 * |
| net_low_s3000_dist0.5_cs[shared]|qat6 gain over trees[shared] | -0.0087 ± 0.0025 * |
| net_low_s3000_dist0.5_cs[shared]|qat6 gain over net_low_s3000_dist0.5_cs[displaced]|qat6 | -0.0157 ± 0.0025 * |
| net_low_s6000_dist0.5_cs[shared]|qat6 gain over trees[shared] | +0.0021 ± 0.0026 |
| net_low_s6000_dist0.5_cs[shared]|qat6 gain over net_low_s6000_dist0.5_cs[displaced]|qat6 | -0.0114 ± 0.0022 * |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees[displaced] | -2091.9 ± 110.4 * | -1969.3 ± 249.6 * | -993.2 ± 48.9 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat[displaced] | -1452.4 ± 143.6 * | -1197.7 ± 394.0 * | -482.3 ± 63.0 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees s500[displaced] | -2091.9 ± 110.4 * | -1969.3 ± 249.6 * | -993.2 ± 48.9 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat s500[displaced] | -1452.4 ± 143.6 * | -1197.7 ± 394.0 * | -482.3 ± 63.0 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees[shared] | -15.5 ± 13.6 | -51.4 ± 21.1 * | -8.6 ± 0.7 * |
| prompt | | trees[shared] minus trees[displaced] | +2076.4 ± 110.7 * | +1917.9 ± 248.4 * | +984.6 ± 48.5 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat[shared] | -5.5 ± 14.6 | -11.9 ± 26.6 | +1.6 ± 0.9 |
| prompt | | trees flat[shared] minus trees flat[displaced] | +1446.9 ± 147.0 * | +1185.8 ± 394.7 * | +483.8 ± 63.3 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees s500[shared] | -1199.8 ± 123.4 * | -1057.7 ± 300.3 * | -563.4 ± 35.3 * |
| prompt | | trees s500[shared] minus trees s500[displaced] | +892.1 ± 96.1 * | +911.6 ± 307.5 * | +429.9 ± 29.8 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | trees flat s500[shared] | -1276.2 ± 118.6 * | -547.0 ± 185.7 * | -434.0 ± 32.7 * |
| prompt | | trees flat s500[shared] minus trees flat s500[displaced] | +176.2 ± 113.6 | +650.7 ± 317.4 * | +48.3 ± 57.4 |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_cs[displaced]|qat6 | -2314.4 ± 109.9 * | -5428.2 ± 471.0 * | -1814.5 ± 119.9 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s3000_dist0.5_cs[displaced]|qat6 | -2366.2 ± 128.9 * | -5857.7 ± 501.4 * | -1953.9 ± 131.4 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s6000_dist0.5_cs[displaced]|qat6 | -2463.1 ± 115.4 * | -6218.1 ± 636.8 * | -2185.8 ± 136.4 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_cs[shared]|qat6 | -1165.7 ± 92.1 * | -1860.0 ± 372.3 * | -626.6 ± 82.6 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[displaced]|qat6 | +1148.7 ± 109.3 * | +3568.1 ± 434.7 * | +1187.9 ± 106.4 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s3000_dist0.5_cs[shared]|qat6 | -1944.2 ± 116.2 * | -3316.4 ± 534.7 * | -1211.8 ± 79.8 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[displaced]|qat6 | +422.0 ± 91.3 * | +2541.3 ± 408.3 * | +742.0 ± 99.5 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s6000_dist0.5_cs[shared]|qat6 | -2017.3 ± 114.8 * | -4424.4 ± 596.4 * | -1522.7 ± 109.7 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[displaced]|qat6 | +445.8 ± 107.4 * | +1793.7 ± 457.8 * | +663.0 ± 83.0 * |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees[displaced] | -1270.9 ± 699.5 | +1068.4 ± 1127.4 | -127.6 ± 121.7 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat[displaced] | -1762.2 ± 583.6 * | -373.6 ± 1661.9 | -371.6 ± 222.6 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees s500[displaced] | -1270.9 ± 699.5 | +1068.4 ± 1127.4 | -127.6 ± 121.7 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat s500[displaced] | -1762.2 ± 583.6 * | -373.6 ± 1661.9 | -371.6 ± 222.6 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees[shared] | +25.6 ± 27.3 | -45.9 ± 27.3 | +5.2 ± 2.5 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +1296.5 ± 700.8 | -1114.3 ± 1114.4 | +132.8 ± 120.5 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat[shared] | +49.2 ± 39.6 | -24.1 ± 31.9 | +15.5 ± 4.7 * |
| b/c daughters | | trees flat[shared] minus trees flat[displaced] | +1811.5 ± 581.3 * | +349.5 ± 1661.6 | +387.1 ± 222.5 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees s500[shared] | -936.3 ± 396.5 * | -60.4 ± 728.6 | -82.9 ± 83.8 |
| b/c daughters | | trees s500[shared] minus trees s500[displaced] | +334.6 ± 485.7 | -1128.7 ± 676.1 | +44.7 ± 98.7 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | trees flat s500[shared] | -888.1 ± 454.6 | -347.0 ± 660.3 | -241.9 ± 60.7 * |
| b/c daughters | | trees flat s500[shared] minus trees flat s500[displaced] | +874.1 ± 476.6 | +26.7 ± 1439.0 | +129.7 ± 200.5 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_cs[displaced]|qat6 | -1807.1 ± 679.1 * | -1469.5 ± 2503.4 | +48.3 ± 485.2 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s3000_dist0.5_cs[displaced]|qat6 | -1702.7 ± 635.3 * | +1902.0 ± 2316.6 | +479.9 ± 583.7 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s6000_dist0.5_cs[displaced]|qat6 | -2510.6 ± 634.3 * | +1584.2 ± 1888.0 | -40.0 ± 510.9 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_cs[shared]|qat6 | -404.2 ± 489.0 | +465.0 ± 1217.7 | +52.5 ± 195.5 |
| b/c daughters | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[displaced]|qat6 | +1402.9 ± 583.0 * | +1934.5 ± 2339.7 | +4.2 ± 412.2 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s3000_dist0.5_cs[shared]|qat6 | -1446.5 ± 618.6 * | +1960.9 ± 1627.3 | +98.1 ± 246.1 |
| b/c daughters | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[displaced]|qat6 | +256.2 ± 677.8 | +58.9 ± 2316.9 | -381.8 ± 504.2 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s6000_dist0.5_cs[shared]|qat6 | -1109.6 ± 718.7 | +450.3 ± 2033.0 | +345.9 ± 408.9 |
| b/c daughters | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[displaced]|qat6 | +1400.9 ± 684.8 * | -1134.0 ± 1891.8 | +385.9 ± 304.0 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees[displaced] | -1115.3 ± 177.7 * | -1451.8 ± 522.4 * | -452.2 ± 71.5 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat[displaced] | -491.8 ± 150.7 * | -661.5 ± 707.5 | -222.4 ± 79.9 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees s500[displaced] | -1115.3 ± 177.7 * | -1451.8 ± 522.4 * | -452.2 ± 71.5 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat s500[displaced] | -491.8 ± 150.7 * | -661.5 ± 707.5 | -222.4 ± 79.9 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees[shared] | -27.3 ± 20.6 | -20.0 ± 28.8 | -7.2 ± 1.4 * |
| displaced | | trees[shared] minus trees[displaced] | +1088.0 ± 175.2 * | +1431.8 ± 523.7 * | +445.0 ± 70.8 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat[shared] | +24.3 ± 28.3 | -7.2 ± 31.7 | -0.3 ± 0.8 |
| displaced | | trees flat[shared] minus trees flat[displaced] | +516.1 ± 152.4 * | +654.3 ± 706.3 | +222.1 ± 80.1 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees s500[shared] | -562.9 ± 126.7 * | -1338.8 ± 385.1 * | -331.1 ± 41.2 * |
| displaced | | trees s500[shared] minus trees s500[displaced] | +552.4 ± 168.0 * | +113.0 ± 461.0 | +121.2 ± 60.6 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | trees flat s500[shared] | -866.9 ± 112.1 * | -588.7 ± 368.3 | -235.9 ± 34.1 * |
| displaced | | trees flat s500[shared] minus trees flat s500[displaced] | -375.1 ± 143.0 * | +72.8 ± 649.4 | -13.5 ± 82.7 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_cs[displaced]|qat6 | -789.5 ± 172.9 * | -2700.2 ± 955.3 * | -924.0 ± 121.8 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s3000_dist0.5_cs[displaced]|qat6 | -783.2 ± 164.5 * | -2551.6 ± 1054.5 * | -844.3 ± 118.3 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s6000_dist0.5_cs[displaced]|qat6 | -718.9 ± 159.5 * | -2821.9 ± 1102.8 * | -857.3 ± 142.2 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_cs[shared]|qat6 | -643.4 ± 130.0 * | +372.3 ± 616.8 | -338.4 ± 167.9 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[displaced]|qat6 | +146.1 ± 144.0 | +3072.5 ± 749.6 * | +585.5 ± 147.1 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s3000_dist0.5_cs[shared]|qat6 | -718.4 ± 162.6 * | -1814.4 ± 693.6 * | -524.2 ± 73.6 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[displaced]|qat6 | +64.8 ± 124.6 | +737.2 ± 1018.9 | +320.1 ± 109.8 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s6000_dist0.5_cs[shared]|qat6 | -769.0 ± 200.2 * | -1435.9 ± 863.4 | -613.4 ± 112.2 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[displaced]|qat6 | -50.0 ± 128.4 | +1385.9 ± 898.6 | +243.8 ± 160.9 |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees[displaced] | -1956.1 ± 96.4 * | -1941.0 ± 256.0 * | -813.3 ± 40.8 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat[displaced] | -1308.2 ± 108.1 * | -1207.3 ± 353.7 * | -396.9 ± 49.6 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees s500[displaced] | -1956.1 ± 96.4 * | -1941.0 ± 256.0 * | -813.3 ± 40.8 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat s500[displaced] | -1308.2 ± 108.1 * | -1207.3 ± 353.7 * | -396.9 ± 49.6 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees[shared] | -30.4 ± 10.1 * | -27.8 ± 23.8 | -8.1 ± 0.7 * |
| all matched | | trees[shared] minus trees[displaced] | +1925.7 ± 96.0 * | +1913.2 ± 256.1 * | +805.2 ± 40.4 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat[shared] | +5.5 ± 16.9 | -43.9 ± 29.5 | +0.9 ± 0.7 |
| all matched | | trees flat[shared] minus trees flat[displaced] | +1313.7 ± 108.3 * | +1163.4 ± 350.7 * | +397.8 ± 49.8 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees s500[shared] | -1134.9 ± 103.2 * | -1169.7 ± 263.6 * | -486.8 ± 28.5 * |
| all matched | | trees s500[shared] minus trees s500[displaced] | +821.2 ± 81.7 * | +771.4 ± 273.8 * | +326.5 ± 29.1 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | trees flat s500[shared] | -1218.4 ± 87.0 * | -756.0 ± 177.2 * | -368.9 ± 24.8 * |
| all matched | | trees flat s500[shared] minus trees flat s500[displaced] | +89.8 ± 78.6 | +451.3 ± 310.5 | +28.0 ± 47.8 |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_cs[displaced]|qat6 | -1966.6 ± 86.0 * | -4938.9 ± 418.3 * | -1512.4 ± 88.0 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s3000_dist0.5_cs[displaced]|qat6 | -2084.5 ± 99.4 * | -5196.1 ± 456.1 * | -1575.1 ± 100.3 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s6000_dist0.5_cs[displaced]|qat6 | -2103.5 ± 90.5 * | -5536.7 ± 468.3 * | -1728.5 ± 124.6 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_cs[shared]|qat6 | -1053.8 ± 83.4 * | -1485.8 ± 325.6 * | -531.6 ± 51.7 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat6 minus net_low_s1500_dist0.5_cs[displaced]|qat6 | +912.7 ± 85.2 * | +3453.1 ± 353.2 * | +980.8 ± 75.9 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s3000_dist0.5_cs[shared]|qat6 | -1702.5 ± 84.6 * | -3264.4 ± 393.9 * | -981.8 ± 53.9 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat6 minus net_low_s3000_dist0.5_cs[displaced]|qat6 | +382.1 ± 84.0 * | +1931.7 ± 441.4 * | +593.3 ± 76.3 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s6000_dist0.5_cs[shared]|qat6 | -1744.7 ± 93.1 * | -3809.5 ± 474.5 * | -1215.8 ± 87.8 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat6 minus net_low_s6000_dist0.5_cs[displaced]|qat6 | +358.8 ± 83.0 * | +1727.2 ± 399.1 * | +512.7 ± 86.8 * |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 31020.2 / 103280.9 / 45675.9 | trees[displaced] | -13014.3 ± 682.2 * | -35370.7 ± 3143.3 * | -16040.8 ± 738.7 * |
| prompt (4,934) | 31020.2 / 103280.9 / 45675.9 | trees[shared] | -11027.4 ± 536.3 * | -19144.6 ± 2117.5 * | -8752.9 ± 256.9 * |
| prompt | | trees[shared] minus trees[displaced] | +1986.9 ± 553.1 * | +16226.1 ± 1796.8 * | +7287.9 ± 547.9 * |
| b/c daughters (246) | 37960.7 / 99171.4 / 52058.7 | trees[displaced] | -12018.8 ± 4109.2 * | -25345.9 ± 8295.4 * | -16339.4 ± 2988.3 * |
| b/c daughters (246) | 37960.7 / 99171.4 / 52058.7 | trees[shared] | -7362.0 ± 3340.4 * | -19365.0 ± 5779.1 * | -8834.8 ± 1158.4 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +4656.8 ± 2366.3 | +5980.9 ± 6475.7 | +7504.7 ± 2076.1 * |
| displaced (2,077) | 15414.0 / 78369.5 / 38753.5 | trees[displaced] | -1143.3 ± 701.8 | -13703.6 ± 3678.1 * | -7274.0 ± 1107.8 * |
| displaced (2,077) | 15414.0 / 78369.5 / 38753.5 | trees[shared] | -2372.5 ± 683.4 * | -8389.0 ± 2832.0 * | -4870.4 ± 480.1 * |
| displaced | | trees[shared] minus trees[displaced] | -1229.2 ± 591.4 * | +5314.6 ± 2023.6 * | +2403.6 ± 727.8 * |
| all matched (7,011) | 26489.8 / 96647.2 / 43739.5 | trees[displaced] | -9715.9 ± 607.9 * | -29695.1 ± 2211.9 * | -13546.3 ± 612.2 * |
| all matched (7,011) | 26489.8 / 96647.2 / 43739.5 | trees[shared] | -8737.0 ± 460.8 * | -17121.3 ± 1346.4 * | -7690.4 ± 227.6 * |
| all matched | | trees[shared] minus trees[displaced] | +978.9 ± 338.6 * | +12573.8 ± 1461.4 * | +5855.9 ± 439.5 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 7828.0 / 20845.4 / 9620.5 | trees[displaced] | -3457.3 ± 158.2 * | -7112.3 ± 385.7 * | -3394.6 ± 123.5 * |
| prompt (4,934) | 7828.0 / 20845.4 / 9620.5 | trees[shared] | -2677.6 ± 129.8 * | -4892.4 ± 322.7 * | -2273.3 ± 53.2 * |
| prompt | | trees[shared] minus trees[displaced] | +779.7 ± 80.5 * | +2219.9 ± 269.9 * | +1121.3 ± 83.5 * |
| b/c daughters (246) | 8096.3 / 19836.8 / 11111.9 | trees[displaced] | -3189.8 ± 929.3 * | -6142.2 ± 1724.9 * | -3150.9 ± 449.9 * |
| b/c daughters (246) | 8096.3 / 19836.8 / 11111.9 | trees[shared] | -1587.4 ± 681.4 * | -6289.7 ± 1670.5 * | -2305.2 ± 341.0 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +1602.4 ± 425.2 * | -147.6 ± 1460.2 | +845.7 ± 196.3 * |
| displaced (2,077) | 3343.9 / 15833.8 / 7668.7 | trees[displaced] | -235.6 ± 168.9 | -3665.0 ± 731.4 * | -1395.5 ± 226.2 * |
| displaced (2,077) | 3343.9 / 15833.8 / 7668.7 | trees[shared] | -409.5 ± 168.5 * | -2988.1 ± 528.7 * | -1160.0 ± 137.1 * |
| displaced | | trees[shared] minus trees[displaced] | -173.8 ± 102.9 | +677.0 ± 453.7 | +235.5 ± 114.9 * |
| all matched (7,011) | 6781.1 / 19943.5 / 9086.1 | trees[displaced] | -2790.7 ± 152.1 * | -6480.3 ± 378.6 * | -2846.1 ± 116.2 * |
| all matched (7,011) | 6781.1 / 19943.5 / 9086.1 | trees[shared] | -2300.5 ± 124.2 * | -4688.3 ± 296.1 * | -1976.9 ± 58.0 * |
| all matched | | trees[shared] minus trees[displaced] | +490.3 ± 75.4 * | +1792.0 ± 215.4 * | +869.2 ± 71.7 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | trees[displaced] | -213.5 ± 8.6 * | -125.4 ± 23.0 * | -110.4 ± 7.2 * |
| prompt (4,934) | 571.2 / 1571.2 / 874.9 | trees[shared] | -151.6 ± 10.2 * | -98.3 ± 25.3 * | -82.5 ± 6.9 * |
| prompt | | trees[shared] minus trees[displaced] | +61.9 ± 6.4 * | +27.1 ± 18.6 | +28.0 ± 3.3 * |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | trees[displaced] | -229.7 ± 44.0 * | -165.3 ± 161.0 | -89.4 ± 15.4 * |
| b/c daughters (246) | 555.5 / 1605.1 / 728.9 | trees[shared] | -158.7 ± 44.7 * | -58.5 ± 94.7 | -50.4 ± 13.5 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +71.0 ± 33.8 * | +106.9 ± 107.9 | +39.0 ± 10.9 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | trees[displaced] | -71.6 ± 13.7 * | -123.5 ± 54.6 * | -32.5 ± 5.8 * |
| displaced (2,077) | 322.9 / 1726.8 / 914.0 | trees[shared] | -48.6 ± 13.0 * | -59.7 ± 48.7 | -22.8 ± 4.0 * |
| displaced | | trees[shared] minus trees[displaced] | +23.0 ± 9.3 * | +63.7 ± 45.7 | +9.6 ± 4.4 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | trees[displaced] | -184.1 ± 7.1 * | -132.7 ± 22.9 * | -85.7 ± 5.2 * |
| all matched (7,011) | 519.0 / 1613.6 / 886.6 | trees[shared] | -133.7 ± 7.6 * | -94.5 ± 23.1 * | -63.8 ± 4.8 * |
| all matched | | trees[shared] minus trees[displaced] | +50.4 ± 4.8 * | +38.2 ± 18.3 * | +22.0 ± 2.7 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (4,934) | 28528.5 / 86530.2 / 42554.3 | trees[displaced] | -10289.7 ± 351.0 * | -7713.0 ± 1162.2 * | -4926.9 ± 284.6 * |
| prompt (4,934) | 28528.5 / 86530.2 / 42554.3 | trees[shared] | -6031.7 ± 380.3 * | -1732.0 ± 878.6 | -2500.8 ± 201.7 * |
| prompt | | trees[shared] minus trees[displaced] | +4258.0 ± 303.6 * | +5981.1 ± 1183.8 * | +2426.0 ± 125.9 * |
| b/c daughters (246) | 26913.4 / 76332.0 / 35736.9 | trees[displaced] | -8312.9 ± 1926.7 * | +1287.6 ± 4432.8 | -1758.4 ± 681.7 * |
| b/c daughters (246) | 26913.4 / 76332.0 / 35736.9 | trees[shared] | -6881.8 ± 1648.8 * | -1646.0 ± 1515.0 | -1149.1 ± 463.0 * |
| b/c daughters | | trees[shared] minus trees[displaced] | +1431.1 ± 1621.6 | -2933.6 ± 4210.4 | +609.3 ± 548.9 |
| displaced (2,077) | 16100.1 / 78186.3 / 43213.1 | trees[displaced] | -3675.6 ± 656.3 * | -2661.8 ± 2471.7 | -2075.3 ± 252.1 * |
| displaced (2,077) | 16100.1 / 78186.3 / 43213.1 | trees[shared] | -2553.5 ± 517.0 * | -457.8 ± 1436.3 | -1050.8 ± 125.9 * |
| displaced | | trees[shared] minus trees[displaced] | +1122.1 ± 530.3 * | +2204.0 ± 2491.1 | +1024.5 ± 228.0 * |
| all matched (7,011) | 25780.0 / 84921.6 / 42750.5 | trees[displaced] | -9105.3 ± 376.8 * | -6764.5 ± 937.8 * | -4049.9 ± 205.4 * |
| all matched (7,011) | 25780.0 / 84921.6 / 42750.5 | trees[shared] | -5485.6 ± 306.2 * | -1960.8 ± 725.6 * | -2060.9 ± 150.0 * |
| all matched | | trees[shared] minus trees[displaced] | +3619.7 ± 264.1 * | +4803.7 ± 1001.1 * | +1989.0 ± 111.0 * |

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
| net_low_s1500_dist0.5_cs[displaced] | float | none | none |
| net_low_s1500_dist0.5_cs[displaced] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[displaced] | float | none | none |
| net_low_s3000_dist0.5_cs[displaced] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[displaced] | float | none | none |
| net_low_s6000_dist0.5_cs[displaced] | qat6 | none | none |
| net_low_s1500_dist0.5_cs[shared] | float | none | none |
| net_low_s1500_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s3000_dist0.5_cs[shared] | float | none | none |
| net_low_s3000_dist0.5_cs[shared] | qat6 | none | none |
| net_low_s6000_dist0.5_cs[shared] | float | none | none |
| net_low_s6000_dist0.5_cs[shared] | qat6 | none | none |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6146 ± 0.0597 | 0.903 | 1.928 |
| trees, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees[shared] | d0 | 1.4704 ± 0.0619 | 0.807 | 2.093 |
| trees, around their d0 estimate[shared] | d0 | 1.4717 ± 0.0620 | 0.804 | 2.094 |
| trees s500, around their d0 estimate[shared] | d0 | 1.5423 ± 0.0623 | 0.765 | 2.241 |
| trees[displaced] | z0 | 1.7467 ± 0.0591 | 0.896 | 1.895 |
| trees[shared] | z0 | 1.6965 ± 0.0487 | 0.838 | 1.953 |
| trees[displaced] | tanL | 1.2183 ± 0.0414 | 0.914 | 1.905 |
| trees[shared] | tanL | 1.1431 ± 0.0362 | 0.884 | 1.950 |
| trees[displaced] | 1/R | 0.8946 ± 0.0811 | 0.867 | 1.941 |
| trees[shared] | 1/R | 0.8873 ± 0.0607 | 0.776 | 1.992 |
| trees[displaced] | φ0 | 1.2274 ± 0.0495 | 0.886 | 1.939 |
| trees[shared] | φ0 | 1.1292 ± 0.0471 | 0.831 | 2.181 |

| comparison | head | difference |
|---|---|---|

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.34478 ± 0.00575 |
| trees[shared] | 0.35122 ± 0.00553 |

**d0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees[displaced] | -2161.1 ± 101.3 * | -1397.2 ± 266.4 * | -955.4 ± 48.2 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat[displaced] | -1417.6 ± 98.9 * | -512.2 ± 308.6 | -438.1 ± 62.9 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees s500[displaced] | -2161.1 ± 101.3 * | -1397.2 ± 266.4 * | -955.4 ± 48.2 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat s500[displaced] | -1417.6 ± 98.9 * | -512.2 ± 308.6 | -438.1 ± 62.9 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees[shared] | -14.3 ± 16.3 | +3.3 ± 27.3 | -7.6 ± 0.6 * |
| prompt | | trees[shared] minus trees[displaced] | +2146.8 ± 98.9 * | +1400.5 ± 258.3 * | +947.8 ± 47.9 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat[shared] | +25.5 ± 19.3 | -10.8 ± 34.4 | +5.0 ± 0.8 * |
| prompt | | trees flat[shared] minus trees flat[displaced] | +1443.1 ± 99.7 * | +501.4 ± 305.9 | +443.2 ± 63.1 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees s500[shared] | -1194.3 ± 86.1 * | -637.1 ± 225.6 * | -503.5 ± 33.1 * |
| prompt | | trees s500[shared] minus trees s500[displaced] | +966.8 ± 98.8 * | +760.1 ± 230.8 * | +451.9 ± 27.9 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | trees flat s500[shared] | -1302.3 ± 77.0 * | -494.8 ± 223.7 * | -458.1 ± 25.6 * |
| prompt | | trees flat s500[shared] minus trees flat s500[displaced] | +115.3 ± 84.5 | +17.5 ± 280.5 | -19.9 ± 50.7 |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees[displaced] | -921.6 ± 166.2 * | -1464.7 ± 677.6 * | -687.7 ± 66.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat[displaced] | -218.3 ± 178.0 | -822.7 ± 680.6 | -310.6 ± 113.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees s500[displaced] | -921.6 ± 166.2 * | -1464.7 ± 677.6 * | -687.7 ± 66.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat s500[displaced] | -218.3 ± 178.0 | -822.7 ± 680.6 | -310.6 ± 113.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees[shared] | -59.4 ± 16.1 * | -23.4 ± 34.3 | -10.8 ± 1.0 * |
| displaced | | trees[shared] minus trees[displaced] | +862.1 ± 162.6 * | +1441.3 ± 676.1 * | +676.9 ± 66.4 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat[shared] | -2.8 ± 23.9 | -39.2 ± 35.7 | -1.2 ± 1.4 |
| displaced | | trees flat[shared] minus trees flat[displaced] | +215.4 ± 181.2 | +783.5 ± 675.4 | +309.4 ± 114.0 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees s500[shared] | -741.5 ± 141.9 * | -934.0 ± 582.4 | -514.4 ± 39.4 * |
| displaced | | trees s500[shared] minus trees s500[displaced] | +180.1 ± 113.1 | +530.8 ± 362.8 | +173.3 ± 43.0 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | trees flat s500[shared] | -607.6 ± 133.2 * | -598.5 ± 461.7 | -303.8 ± 36.7 * |
| displaced | | trees flat s500[shared] minus trees flat s500[displaced] | -389.3 ± 128.8 * | +224.2 ± 521.8 | +6.8 ± 118.0 |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees[displaced] | -1949.8 ± 88.4 * | -1336.5 ± 251.3 * | -880.0 ± 37.0 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat[displaced] | -1140.4 ± 91.0 * | -501.8 ± 265.4 | -402.6 ± 58.4 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees s500[displaced] | -1949.8 ± 88.4 * | -1336.5 ± 251.3 * | -880.0 ± 37.0 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat s500[displaced] | -1140.4 ± 91.0 * | -501.8 ± 265.4 | -402.6 ± 58.4 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees[shared] | -9.1 ± 15.0 | -54.8 ± 26.4 * | -8.5 ± 0.5 * |
| all matched | | trees[shared] minus trees[displaced] | +1940.7 ± 88.2 * | +1281.7 ± 247.7 * | +871.5 ± 36.7 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat[shared] | +12.3 ± 15.7 | +4.1 ± 35.7 | +3.3 ± 0.6 * |
| all matched | | trees flat[shared] minus trees flat[displaced] | +1152.7 ± 90.0 * | +505.9 ± 265.1 | +405.9 ± 58.4 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees s500[shared] | -1108.2 ± 78.2 * | -700.3 ± 175.9 * | -506.1 ± 27.5 * |
| all matched | | trees s500[shared] minus trees s500[displaced] | +841.6 ± 73.0 * | +636.2 ± 200.4 * | +374.0 ± 20.3 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | trees flat s500[shared] | -1110.2 ± 69.3 * | -448.2 ± 184.2 * | -415.1 ± 21.8 * |
| all matched | | trees flat s500[shared] minus trees flat s500[displaced] | +30.2 ± 73.6 | +53.6 ± 232.9 | -12.5 ± 51.0 |

**z0 output** (µm; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 28424.9 / 92538.4 / 41620.0 | trees[displaced] | -12007.4 ± 589.8 * | -28667.2 ± 1806.5 * | -13673.2 ± 509.8 * |
| prompt (5,740) | 28424.9 / 92538.4 / 41620.0 | trees[shared] | -9660.3 ± 462.8 * | -16857.9 ± 1275.5 * | -7941.1 ± 252.3 * |
| prompt | | trees[shared] minus trees[displaced] | +2347.1 ± 376.7 * | +11809.3 ± 1278.9 * | +5732.1 ± 326.0 * |
| displaced (1,983) | 15585.5 / 80878.6 / 36208.5 | trees[displaced] | -1989.3 ± 710.9 * | -19535.3 ± 4700.4 * | -8712.2 ± 960.4 * |
| displaced (1,983) | 15585.5 / 80878.6 / 36208.5 | trees[shared] | -3112.0 ± 607.5 * | -11115.5 ± 3466.0 * | -5687.9 ± 528.6 * |
| displaced | | trees[shared] minus trees[displaced] | -1122.7 ± 474.3 * | +8419.7 ± 2180.1 * | +3024.4 ± 565.7 * |
| all matched (7,723) | 25557.6 / 90751.4 / 40299.9 | trees[displaced] | -9923.1 ± 453.3 * | -27574.5 ± 1779.8 * | -12468.1 ± 508.5 * |
| all matched (7,723) | 25557.6 / 90751.4 / 40299.9 | trees[shared] | -8409.3 ± 348.4 * | -16559.4 ± 1459.2 * | -7403.0 ± 251.4 * |
| all matched | | trees[shared] minus trees[displaced] | +1513.8 ± 343.7 * | +11015.1 ± 1130.4 * | +5065.1 ± 305.0 * |

**tanL output** (10⁻⁵; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | trees[displaced] | -3379.0 ± 153.6 * | -5532.4 ± 308.3 * | -2927.4 ± 102.9 * |
| prompt (5,740) | 7500.9 / 18771.2 / 8897.7 | trees[shared] | -2689.9 ± 113.7 * | -3845.2 ± 293.8 * | -2116.3 ± 70.0 * |
| prompt | | trees[shared] minus trees[displaced] | +689.1 ± 73.2 * | +1687.2 ± 235.4 * | +811.1 ± 47.2 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | trees[displaced] | -358.5 ± 188.7 | -4602.2 ± 861.8 * | -1845.8 ± 210.5 * |
| displaced (1,983) | 3421.7 / 16160.4 / 7033.9 | trees[shared] | -438.7 ± 145.7 * | -3524.3 ± 694.2 * | -1498.4 ± 151.5 * |
| displaced | | trees[shared] minus trees[displaced] | -80.1 ± 115.3 | +1078.0 ± 453.2 * | +347.4 ± 111.9 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | trees[displaced] | -2829.4 ± 114.5 * | -5338.9 ± 295.1 * | -2678.9 ± 99.5 * |
| all matched (7,723) | 6743.8 / 18235.9 / 8458.4 | trees[shared] | -2405.8 ± 97.3 * | -3874.1 ± 265.5 * | -1974.0 ± 69.2 * |
| all matched | | trees[shared] minus trees[displaced] | +423.6 ± 67.9 * | +1464.8 ± 186.6 * | +704.8 ± 46.2 * |

**1/R output** (10⁻⁶ cm⁻¹; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | trees[displaced] | -200.9 ± 7.2 * | -217.4 ± 27.3 * | -117.1 ± 6.6 * |
| prompt (5,740) | 544.1 / 1560.5 / 764.4 | trees[shared] | -139.8 ± 6.4 * | -166.5 ± 26.7 * | -91.1 ± 4.3 * |
| prompt | | trees[shared] minus trees[displaced] | +61.1 ± 6.6 * | +50.9 ± 19.4 * | +26.0 ± 3.4 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | trees[displaced] | -56.4 ± 10.3 * | -104.8 ± 66.0 | -43.1 ± 9.2 * |
| displaced (1,983) | 307.6 / 1639.6 / 761.7 | trees[shared] | -38.8 ± 9.4 * | -74.2 ± 59.9 | -32.8 ± 6.4 * |
| displaced | | trees[shared] minus trees[displaced] | +17.6 ± 9.3 | +30.6 ± 37.2 | +10.3 ± 4.2 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | trees[displaced] | -175.7 ± 7.7 * | -196.6 ± 25.9 * | -97.4 ± 5.3 * |
| all matched (7,723) | 502.8 / 1585.4 / 763.7 | trees[shared] | -126.5 ± 5.8 * | -164.7 ± 27.3 * | -75.7 ± 3.5 * |
| all matched | | trees[shared] minus trees[displaced] | +49.2 ± 4.5 * | +31.9 ± 17.2 | +21.7 ± 2.6 * |

**φ0 output** (µrad; core / 95 % / RMS of estimate − truth; change against the chain's fit):

| class (tracks) | fit core / 95 % / RMS | model | core change | 95 % change | RMS change |
|---|---|---|---|---|---|
| prompt (5,740) | 27223.1 / 80006.1 / 38339.4 | trees[displaced] | -9689.0 ± 417.9 * | -8631.5 ± 1215.7 * | -5026.2 ± 222.2 * |
| prompt (5,740) | 27223.1 / 80006.1 / 38339.4 | trees[shared] | -6291.2 ± 376.2 * | -3243.2 ± 1024.6 * | -2761.5 ± 150.4 * |
| prompt | | trees[shared] minus trees[displaced] | +3397.8 ± 366.9 * | +5388.3 ± 944.6 * | +2264.7 ± 106.7 * |
| displaced (1,983) | 15188.7 / 85595.6 / 38053.0 | trees[displaced] | -2775.1 ± 555.0 * | -9702.5 ± 2182.0 * | -2882.3 ± 314.6 * |
| displaced (1,983) | 15188.7 / 85595.6 / 38053.0 | trees[shared] | -2068.0 ± 423.1 * | -3249.5 ± 1710.3 | -1554.5 ± 190.6 * |
| displaced | | trees[shared] minus trees[displaced] | +707.2 ± 396.3 | +6453.0 ± 1798.8 * | +1327.8 ± 208.8 * |
| all matched (7,723) | 24948.3 / 81591.3 / 38266.1 | trees[displaced] | -8622.7 ± 343.3 * | -8535.2 ± 1198.2 * | -4466.2 ± 175.5 * |
| all matched (7,723) | 24948.3 / 81591.3 / 38266.1 | trees[shared] | -5559.4 ± 308.8 * | -3772.3 ± 849.6 * | -2449.5 ± 124.6 * |
| all matched | | trees[shared] minus trees[displaced] | +3063.3 ± 297.6 * | +4762.9 ± 1086.9 * | +2016.7 ± 85.2 * |

**Clean forests** (AUC; efficiency of clean tracks at 1 / 10 / 30 % of non-clean kept; information):

| forest | AUC | eff 1 % | eff 10 % | eff 30 % | information |
|---|---|---|---|---|---|
| clean_d3_n100[displaced] | 0.9058 | 0.3837 | 0.7495 | 0.8992 | 0.2453 ± 0.0045 |
| clean_d4_n100[displaced] | 0.9127 | 0.4010 | 0.7665 | 0.9055 | 0.2586 ± 0.0046 |
| clean_d3_n100_hw7[displaced] | 0.8564 | 0.3149 | 0.6441 | 0.8185 | 0.1872 ± 0.0041 |
| clean_d3_n100[shared] | 0.8950 | 0.3414 | 0.7192 | 0.8875 | 0.2249 ± 0.0043 |
| clean_d4_n100[shared] | 0.9045 | 0.3646 | 0.7462 | 0.8966 | 0.2402 ± 0.0044 |
| clean_d3_n100_hw7[shared] | 0.8124 | 0.3114 | 0.5731 | 0.7342 | 0.1351 ± 0.0054 |
