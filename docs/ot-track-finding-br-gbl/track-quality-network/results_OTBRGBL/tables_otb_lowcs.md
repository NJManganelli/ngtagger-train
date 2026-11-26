# Tables_OTBRGBL: lowcs (the chain's tracks; test TTbar 9, 10; H→ττ 1-5; validation TTbar 8)

| network [layout] | stage | chosen seed | trials | failed | outlying | multiplications (needing a DSP) |
|---|---|---|---|---|---|---|
| net_low_s1500_dist0.5_cs[prompt] | qat8 | 3 | 3 | 0 | 0 | 1,676 (1,088) |
| net_low_s3000_dist0.5_cs[prompt] | qat8 | 1 | 3 | 0 | 0 | 3,646 (2,372) |
| net_low_s6000_dist0.5_cs[prompt] | qat8 | 3 | 3 | 0 | 0 | 7,072 (4,720) |
| net_low_s1500_dist0.5_flat_cs[prompt] | qat8 | 3 | 3 | 0 | 1 | 1,676 (1,088) |
| net_low_s1500_dist0.5_noscore_cs[prompt] | qat8 | 2 | 3 | 0 | 0 | 1,544 (956) |
| net_low_s1500_dist0.5_cs[displaced] | qat8 | 1 | 3 | 0 | 0 | 1,628 (1,052) |
| net_low_s3000_dist0.5_cs[displaced] | qat8 | 1 | 3 | 0 | 0 | 3,542 (2,294) |
| net_low_s6000_dist0.5_cs[displaced] | qat8 | 2 | 3 | 0 | 0 | 6,880 (4,576) |
| net_low_s1500_dist0.5_flat_cs[displaced] | qat8 | 3 | 3 | 0 | 1 | 1,628 (1,052) |
| net_low_s1500_dist0.5_noscore_cs[displaced] | qat8 | 2 | 3 | 0 | 1 | 1,496 (920) |
| net_low_s1500_dist0.5_cs[shared] | qat8 | 3 | 3 | 0 | 0 | 1,724 (1,088) |
| net_low_s3000_dist0.5_cs[shared] | qat8 | 3 | 3 | 0 | 0 | 3,750 (2,372) |
| net_low_s6000_dist0.5_cs[shared] | qat8 | 2 | 3 | 0 | 0 | 7,264 (4,720) |
| net_low_s1500_dist0.5_flat_cs[shared] | qat8 | 3 | 3 | 0 | 0 | 1,724 (1,088) |
| net_low_s1500_dist0.5_noscore_cs[shared] | qat8 | 3 | 3 | 0 | 0 | 1,592 (956) |

# Chain: prompt


## prompt, val: 100 events, 20,332 tracks; clean fraction 0.954

| network [layout] | stage | worse | better |
|---|---|---|---|
| net_low_s1500_dist0.5_cs[prompt] | qat8 | start radius | none |
| net_low_s3000_dist0.5_cs[prompt] | qat8 | start radius | d0 width |
| net_low_s6000_dist0.5_cs[prompt] | qat8 | none | d0 width |
| net_low_s1500_dist0.5_flat_cs[prompt] | qat8 | d0 width, start radius | none |
| net_low_s1500_dist0.5_noscore_cs[prompt] | qat8 | start radius | none |
| net_low_s1500_dist0.5_cs[shared] | qat8 | start radius | d0 width |
| net_low_s3000_dist0.5_cs[shared] | qat8 | none | d0 width |
| net_low_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, start radius |
| net_low_s1500_dist0.5_flat_cs[shared] | qat8 | d0 width, start radius | none |
| net_low_s1500_dist0.5_noscore_cs[shared] | qat8 | start radius | none |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4103 ± 0.1063 | 0.081 | 1.540 |
| trees, around their d0 estimate[prompt] | d0 | 2.4136 ± 0.1268 | 0.082 | 1.545 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4455 ± 0.1138 | 0.186 | 1.538 |
| trees[shared] | d0 | 2.3565 ± 0.1214 | 0.069 | 1.461 |
| trees, around their d0 estimate[shared] | d0 | 2.3433 ± 0.1271 | 0.069 | 1.461 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3712 ± 0.1290 | 0.173 | 1.414 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 | d0 | 2.5125 ± 0.0817 | 0.197 | 1.377 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 | d0 | 2.5506 ± 0.0922 | 0.200 | 1.387 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 | d0 | 2.5210 ± 0.1026 | 0.171 | 1.329 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | d0 | 2.1670 ± 0.1042 | 0.490 | 1.596 |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | d0 | 2.4860 ± 0.1176 | 0.190 | 1.374 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | d0 | 2.4670 ± 0.1110 | 0.180 | 1.246 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | d0 | 2.5108 ± 0.1019 | 0.187 | 1.319 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | d0 | 2.5049 ± 0.0944 | 0.157 | 1.259 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | d0 | 1.9921 ± 0.0410 | 1.144 | 1.626 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | d0 | 2.4583 ± 0.0860 | 0.235 | 1.262 |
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
| net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | d0 | -0.0455 ± 0.0452 |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | d0 | -0.0398 ± 0.0182 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | d0 | -0.0161 ± 0.0273 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | d0 | -0.1749 ± 0.0672 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | d0 | -0.0277 ± 0.0426 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0669 ± 0.0454 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.1051 ± 0.0287 * |
| net_low_s6000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0755 ± 0.0328 * |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | -0.2785 ± 0.0222 * |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0405 ± 0.0394 |
| net_low_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0958 ± 0.0216 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1396 ± 0.0314 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1337 ± 0.0377 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | -0.3791 ± 0.0913 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0871 ± 0.0458 |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.19546 ± 0.00326 |
| trees[shared] | 0.19654 ± 0.00327 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 | 0.20090 ± 0.00341 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 | 0.19719 ± 0.00333 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 | 0.19577 ± 0.00329 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | 0.22071 ± 0.00338 |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | 0.19789 ± 0.00346 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | 0.20189 ± 0.00336 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | 0.19695 ± 0.00320 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | 0.19519 ± 0.00334 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | 0.20452 ± 0.00315 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | 0.20207 ± 0.00337 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0054 ± 0.0009 * |
| net_low_s3000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0017 ± 0.0007 * |
| net_low_s6000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0003 ± 0.0007 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 gain over trees[prompt] | -0.0253 ± 0.0012 * |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 gain over trees[prompt] | -0.0024 ± 0.0009 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0053 ± 0.0008 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over net_low_s1500_dist0.5_cs[prompt]|qat8 | -0.0010 ± 0.0006 |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0004 ± 0.0006 |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over net_low_s3000_dist0.5_cs[prompt]|qat8 | +0.0002 ± 0.0005 |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0014 ± 0.0006 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over net_low_s6000_dist0.5_cs[prompt]|qat8 | +0.0006 ± 0.0006 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over trees[shared] | -0.0080 ± 0.0009 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +0.0162 ± 0.0010 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over trees[shared] | -0.0055 ± 0.0008 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -0.0042 ± 0.0006 * |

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
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +19.7 ± 0.3 * | +77.5 ± 2.3 * | +649.5 ± 32.6 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +18.1 ± 0.3 * | +95.6 ± 3.1 * | +623.2 ± 32.5 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s6000_dist0.5_cs[prompt]|qat8 | +14.8 ± 0.2 * | +130.9 ± 3.3 * | +609.8 ± 32.1 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +71.4 ± 0.7 * | +150.2 ± 0.9 * | +70.1 ± 0.6 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +17.4 ± 0.3 * | +67.2 ± 2.2 * | +605.7 ± 30.1 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s1500_dist0.5_cs[shared]|qat8 | +18.7 ± 0.4 * | +184.9 ± 5.4 * | +675.6 ± 32.5 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | -1.0 ± 0.4 * | +107.3 ± 4.3 * | +26.1 ± 7.7 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s3000_dist0.5_cs[shared]|qat8 | +19.1 ± 0.3 * | +111.7 ± 3.4 * | +632.6 ± 32.4 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +1.1 ± 0.3 * | +16.1 ± 2.3 * | +9.4 ± 9.3 |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s6000_dist0.5_cs[shared]|qat8 | +15.2 ± 0.3 * | +102.9 ± 2.8 * | +596.9 ± 31.9 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +0.4 ± 0.3 | -28.0 ± 2.6 * | -12.9 ± 12.4 |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +370.4 ± 2.1 * | +719.8 ± 8.2 * | +583.9 ± 20.3 * |
| prompt | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +299.0 ± 2.2 * | +569.6 ± 8.2 * | +513.8 ± 20.3 * |
| prompt (17,634) | 8.5 / 18.8 / 13.6 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +28.3 ± 0.4 * | +138.1 ± 3.4 * | +603.1 ± 30.7 * |
| prompt | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +10.9 ± 0.4 * | +70.9 ± 2.8 * | -2.7 ± 8.7 |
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
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s1500_dist0.5_cs[prompt]|qat8 | -13.3 ± 7.3 | +3.8 ± 45.0 | +238.1 ± 91.9 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s3000_dist0.5_cs[prompt]|qat8 | -1.0 ± 6.7 | +2.1 ± 52.0 | +188.4 ± 77.9 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s6000_dist0.5_cs[prompt]|qat8 | -10.6 ± 8.1 | -46.0 ± 51.9 | +84.8 ± 54.2 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -12.1 ± 10.1 | -29.5 ± 23.0 | -11.1 ± 4.8 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -7.9 ± 7.8 | +16.2 ± 51.6 | +195.1 ± 80.3 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s1500_dist0.5_cs[shared]|qat8 | -7.7 ± 7.9 | +26.6 ± 55.3 | +299.9 ± 111.9 * |
| b/c daughters | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | +5.6 ± 8.6 | +22.8 ± 48.5 | +61.8 ± 39.3 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s3000_dist0.5_cs[shared]|qat8 | -13.0 ± 7.0 | -15.8 ± 50.9 | +191.3 ± 80.2 * |
| b/c daughters | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | -12.0 ± 6.4 | -17.9 ± 27.0 | +2.9 ± 26.9 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s6000_dist0.5_cs[shared]|qat8 | -7.5 ± 8.1 | -51.5 ± 58.0 | +188.8 ± 76.8 * |
| b/c daughters | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +3.1 ± 8.8 | -5.5 ± 33.5 | +104.0 ± 41.0 * |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +26.4 ± 21.8 | -137.7 ± 72.9 | +25.6 ± 37.6 |
| b/c daughters | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +38.6 ± 18.6 * | -108.2 ± 68.6 | +36.7 ± 36.1 |
| b/c daughters (711) | 246.0 / 880.0 / 418.7 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1.2 ± 7.8 | -14.5 ± 44.1 | +164.0 ± 79.9 * |
| b/c daughters | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +6.7 ± 8.8 | -30.6 ± 46.4 | -31.1 ± 22.7 |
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
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s1500_dist0.5_cs[prompt]|qat8 | -1612.1 ± 140.9 * | -5043.8 ± 386.8 * | -2107.7 ± 90.3 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s3000_dist0.5_cs[prompt]|qat8 | -1640.1 ± 141.2 * | -5169.1 ± 421.3 * | -2123.2 ± 93.2 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s6000_dist0.5_cs[prompt]|qat8 | -1709.0 ± 142.5 * | -5112.8 ± 353.9 * | -2109.3 ± 93.6 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -75.2 ± 23.4 * | -23.2 ± 16.6 | -20.3 ± 2.1 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -1637.6 ± 139.0 * | -4976.2 ± 365.4 * | -2038.1 ± 86.9 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1728.9 ± 145.3 * | -5311.3 ± 347.3 * | -2175.4 ± 90.2 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | -116.8 ± 52.0 * | -267.5 ± 242.0 | -67.7 ± 23.2 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s3000_dist0.5_cs[shared]|qat8 | -1697.8 ± 140.3 * | -5244.1 ± 389.8 * | -2125.2 ± 92.5 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | -57.7 ± 49.7 | -75.0 ± 216.7 | -2.0 ± 19.2 |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s6000_dist0.5_cs[shared]|qat8 | -1662.6 ± 142.5 * | -4951.3 ± 424.1 * | -2024.0 ± 89.5 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +46.4 ± 44.7 | +161.5 ± 299.7 | +85.2 ± 47.2 |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -1290.5 ± 112.4 * | -2912.5 ± 257.5 * | -1263.4 ± 70.8 * |
| displaced | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -1215.3 ± 108.8 * | -2889.3 ± 258.2 * | -1243.2 ± 71.5 * |
| displaced (2,468) | 3587.2 / 13558.8 / 6027.4 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1607.3 ± 142.5 * | -4948.0 ± 439.1 * | -2024.7 ± 79.3 * |
| displaced | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +30.3 ± 48.8 | +28.1 ± 245.2 | +13.4 ± 23.1 |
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
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +25.7 ± 0.4 * | -310.7 ± 124.7 * | -604.7 ± 33.9 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +24.8 ± 0.5 * | -373.8 ± 120.4 * | -619.6 ± 34.7 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s6000_dist0.5_cs[prompt]|qat8 | +21.7 ± 0.5 * | -496.3 ± 135.7 * | -620.1 ± 34.5 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +84.6 ± 0.9 * | -75.7 ± 23.5 * | -5.7 ± 0.7 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +22.3 ± 0.4 * | -358.0 ± 132.9 * | -598.6 ± 31.2 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s1500_dist0.5_cs[shared]|qat8 | +28.9 ± 0.8 * | -385.9 ± 136.5 * | -615.8 ± 33.8 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | +3.2 ± 0.7 * | -75.2 ± 50.6 | -11.2 ± 8.6 |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s3000_dist0.5_cs[shared]|qat8 | +25.9 ± 0.5 * | -456.7 ± 131.7 * | -616.7 ± 34.4 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +1.1 ± 0.5 * | -83.0 ± 50.1 | +2.9 ± 6.7 |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s6000_dist0.5_cs[shared]|qat8 | +22.9 ± 0.6 * | -473.1 ± 141.4 * | -597.2 ± 33.3 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +1.2 ± 0.5 * | +23.2 ± 42.1 | +22.9 ± 16.1 |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +396.8 ± 2.3 * | -177.3 ± 129.8 | -351.4 ± 25.4 * |
| all matched | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +312.2 ± 2.4 * | -101.7 ± 127.7 | -345.7 ± 25.7 * |
| all matched (20,102) | 10.8 / 2325.0 / 2112.0 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +36.5 ± 0.6 * | -361.6 ± 129.1 * | -595.2 ± 29.1 * |
| all matched | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +14.2 ± 0.5 * | -3.6 ± 47.4 | +3.4 ± 8.0 |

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
| net_low_s1500_dist0.5_cs[prompt] | qat8 | start radius | d0 width |
| net_low_s3000_dist0.5_cs[prompt] | qat8 | start radius | none |
| net_low_s6000_dist0.5_cs[prompt] | qat8 | none | none |
| net_low_s1500_dist0.5_flat_cs[prompt] | qat8 | d0 width, start radius | none |
| net_low_s1500_dist0.5_noscore_cs[prompt] | qat8 | start radius | none |
| net_low_s1500_dist0.5_cs[shared] | qat8 | start radius | d0 width |
| net_low_s3000_dist0.5_cs[shared] | qat8 | none | none |
| net_low_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, start radius |
| net_low_s1500_dist0.5_flat_cs[shared] | qat8 | d0 width, start radius | none |
| net_low_s1500_dist0.5_noscore_cs[shared] | qat8 | start radius | none |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.2799 ± 0.0987 | 0.081 | 1.591 |
| trees, around their d0 estimate[prompt] | d0 | 2.3297 ± 0.0946 | 0.082 | 1.560 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.3058 ± 0.1089 | 0.187 | 1.592 |
| trees[shared] | d0 | 2.3312 ± 0.0662 | 0.069 | 1.488 |
| trees, around their d0 estimate[shared] | d0 | 2.3103 ± 0.0715 | 0.069 | 1.517 |
| trees s500, around their d0 estimate[shared] | d0 | 2.3205 ± 0.0727 | 0.174 | 1.460 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 | d0 | 2.4098 ± 0.1056 | 0.196 | 1.412 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 | d0 | 2.2841 ± 0.2600 | 0.201 | 1.426 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 | d0 | 2.3623 ± 0.1871 | 0.173 | 1.369 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | d0 | 2.0846 ± 0.0919 | 0.490 | 1.616 |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | d0 | 2.3805 ± 0.1161 | 0.193 | 1.391 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | d0 | 2.4845 ± 0.0377 | 0.183 | 1.320 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | d0 | 2.4224 ± 0.1444 | 0.189 | 1.363 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | d0 | 2.4661 ± 0.0610 | 0.161 | 1.309 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | d0 | 1.9469 ± 0.0466 | 1.146 | 1.640 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | d0 | 2.4366 ± 0.0522 | 0.236 | 1.281 |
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
| net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | d0 | +0.0747 ± 0.0903 |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | d0 | +0.1383 ± 0.1176 |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | d0 | +0.1038 ± 0.1618 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | d0 | -0.1377 ± 0.0756 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | d0 | +0.0562 ± 0.1038 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.1040 ± 0.0330 * |
| net_low_s3000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | -0.0217 ± 0.1719 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0565 ± 0.1018 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | -0.2212 ± 0.0421 * |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0747 ± 0.0456 |
| net_low_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1640 ± 0.0526 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1019 ± 0.0887 |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1455 ± 0.0453 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | -0.3737 ± 0.0318 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1161 ± 0.0641 |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.20241 ± 0.00245 |
| trees[shared] | 0.20293 ± 0.00247 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 | 0.20697 ± 0.00267 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 | 0.20370 ± 0.00258 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 | 0.20222 ± 0.00253 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | 0.22464 ± 0.00280 |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | 0.20406 ± 0.00259 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | 0.20745 ± 0.00267 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | 0.20293 ± 0.00251 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | 0.20125 ± 0.00254 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | 0.21005 ± 0.00264 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | 0.20865 ± 0.00271 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0046 ± 0.0006 * |
| net_low_s3000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0013 ± 0.0005 * |
| net_low_s6000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | +0.0002 ± 0.0004 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 gain over trees[prompt] | -0.0222 ± 0.0010 * |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 gain over trees[prompt] | -0.0016 ± 0.0005 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0045 ± 0.0006 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over net_low_s1500_dist0.5_cs[prompt]|qat8 | -0.0005 ± 0.0004 |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0000 ± 0.0005 |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over net_low_s3000_dist0.5_cs[prompt]|qat8 | +0.0008 ± 0.0004 |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0017 ± 0.0005 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over net_low_s6000_dist0.5_cs[prompt]|qat8 | +0.0010 ± 0.0004 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over trees[shared] | -0.0071 ± 0.0007 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +0.0146 ± 0.0008 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over trees[shared] | -0.0057 ± 0.0006 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -0.0046 ± 0.0005 * |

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
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +18.8 ± 0.2 * | +76.7 ± 2.0 * | +702.6 ± 26.3 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +17.8 ± 0.2 * | +93.3 ± 2.3 * | +688.8 ± 26.9 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s6000_dist0.5_cs[prompt]|qat8 | +14.0 ± 0.2 * | +129.3 ± 3.1 * | +684.3 ± 26.3 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +71.2 ± 0.5 * | +149.1 ± 0.8 * | +67.6 ± 0.8 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +17.3 ± 0.2 * | +67.1 ± 1.5 * | +670.2 ± 24.8 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_cs[shared]|qat8 | +18.2 ± 0.3 * | +180.8 ± 5.0 * | +731.6 ± 26.4 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | -0.7 ± 0.3 * | +104.1 ± 3.7 * | +28.9 ± 7.1 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s3000_dist0.5_cs[shared]|qat8 | +18.5 ± 0.2 * | +109.0 ± 2.7 * | +701.3 ± 27.1 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +0.7 ± 0.2 * | +15.8 ± 1.7 * | +12.4 ± 7.2 |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s6000_dist0.5_cs[shared]|qat8 | +14.7 ± 0.2 * | +103.7 ± 2.2 * | +672.8 ± 28.3 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +0.8 ± 0.2 * | -25.7 ± 2.1 * | -11.5 ± 7.5 |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +368.0 ± 1.8 * | +715.2 ± 6.3 * | +606.3 ± 17.5 * |
| prompt | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +296.8 ± 1.8 * | +566.1 ± 6.3 * | +538.7 ± 17.5 * |
| prompt (35,833) | 8.5 / 18.9 / 15.8 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +27.8 ± 0.3 * | +139.2 ± 3.1 * | +674.7 ± 25.7 * |
| prompt | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +10.6 ± 0.2 * | +72.0 ± 2.2 * | +4.5 ± 6.4 |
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
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +4.3 ± 6.0 | +2.8 ± 37.5 | +76.7 ± 43.3 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +4.2 ± 6.5 | -12.9 ± 41.4 | +47.4 ± 35.7 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s6000_dist0.5_cs[prompt]|qat8 | -5.2 ± 8.5 | -64.5 ± 45.3 | +56.4 ± 44.7 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -11.2 ± 9.3 | -70.8 ± 25.6 * | -15.4 ± 2.6 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +4.4 ± 6.6 | +12.7 ± 38.1 | +78.7 ± 40.1 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_cs[shared]|qat8 | -5.6 ± 8.2 | -6.6 ± 45.0 | +73.7 ± 51.6 |
| b/c daughters | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | -9.9 ± 7.6 | -9.4 ± 31.0 | -3.0 ± 13.8 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s3000_dist0.5_cs[shared]|qat8 | -7.6 ± 8.5 | -14.4 ± 47.7 | +104.1 ± 49.9 * |
| b/c daughters | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | -11.7 ± 6.2 | -1.4 ± 33.5 | +56.7 ± 25.9 * |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s6000_dist0.5_cs[shared]|qat8 | -14.1 ± 7.8 | -34.6 ± 41.2 | +71.2 ± 42.5 |
| b/c daughters | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | -8.8 ± 6.4 | +30.0 ± 35.5 | +14.7 ± 23.4 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +45.4 ± 23.5 | -185.5 ± 62.2 * | +3.0 ± 37.7 |
| b/c daughters | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +56.5 ± 20.3 * | -114.7 ± 60.0 | +18.4 ± 37.9 |
| b/c daughters (1,474) | 268.0 / 1091.5 / 516.6 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +3.8 ± 8.5 | -59.3 ± 41.7 | +66.2 ± 48.1 |
| b/c daughters | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -0.6 ± 6.8 | -72.0 ± 32.8 * | -12.5 ± 24.1 |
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
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_cs[prompt]|qat8 | -1481.5 ± 139.2 * | -5254.2 ± 245.7 * | -2019.8 ± 81.1 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s3000_dist0.5_cs[prompt]|qat8 | -1495.8 ± 141.1 * | -5081.7 ± 255.5 * | -1973.7 ± 79.6 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s6000_dist0.5_cs[prompt]|qat8 | -1549.2 ± 144.1 * | -4945.9 ± 260.9 * | -1983.6 ± 77.2 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -39.6 ± 18.0 * | -50.0 ± 16.1 * | -21.0 ± 1.4 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -1449.6 ± 138.1 * | -5238.7 ± 257.7 * | -1960.3 ± 75.0 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1499.3 ± 140.6 * | -5344.6 ± 265.0 * | -2038.4 ± 80.7 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | -17.8 ± 27.0 | -90.3 ± 126.0 | -18.6 ± 20.7 |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s3000_dist0.5_cs[shared]|qat8 | -1478.9 ± 142.6 * | -5194.2 ± 262.1 * | -2018.8 ± 78.7 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +16.9 ± 27.0 | -112.5 ± 128.9 | -45.1 ± 20.2 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s6000_dist0.5_cs[shared]|qat8 | -1463.8 ± 136.9 * | -4855.4 ± 271.8 * | -1897.5 ± 78.7 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +85.4 ± 32.9 * | +90.5 ± 150.4 | +86.1 ± 19.3 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -1174.9 ± 101.1 * | -3270.5 ± 203.2 * | -1206.2 ± 54.1 * |
| displaced | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -1135.3 ± 99.6 * | -3220.6 ± 198.9 * | -1185.1 ± 54.6 * |
| displaced (5,028) | 3347.4 / 13717.6 / 6132.6 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1425.1 ± 141.8 * | -5110.0 ± 258.5 * | -1912.4 ± 77.0 * |
| displaced | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +24.5 ± 31.8 | +128.7 ± 134.4 | +47.9 ± 17.5 * |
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
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +24.9 ± 0.3 * | -68.9 ± 103.4 | -559.4 ± 30.2 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +23.9 ± 0.4 * | -114.7 ± 98.7 | -550.1 ± 29.6 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s6000_dist0.5_cs[prompt]|qat8 | +20.8 ± 0.4 * | -192.1 ± 108.3 | -555.0 ± 29.0 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +84.2 ± 0.6 * | -78.2 ± 17.2 * | -6.0 ± 0.5 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +22.2 ± 0.3 * | -40.9 ± 103.0 | -552.9 ± 28.3 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_cs[shared]|qat8 | +27.7 ± 0.4 * | -39.9 ± 104.7 | -553.6 ± 29.1 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | +2.8 ± 0.3 * | +29.0 ± 30.0 | +5.8 ± 6.9 |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s3000_dist0.5_cs[shared]|qat8 | +25.1 ± 0.4 * | -64.6 ± 104.6 | -559.6 ± 29.3 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +1.1 ± 0.3 * | +50.1 ± 31.1 | -9.5 ± 7.2 |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s6000_dist0.5_cs[shared]|qat8 | +22.3 ± 0.4 * | -105.1 ± 102.7 | -531.8 ± 30.0 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +1.5 ± 0.3 * | +87.0 ± 35.6 * | +23.3 ± 6.7 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +396.0 ± 1.9 * | +110.6 ± 99.2 | -327.6 ± 19.5 * |
| all matched | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +311.8 ± 1.8 * | +188.8 ± 95.8 | -321.6 ± 19.6 * |
| all matched (40,861) | 10.6 / 2044.6 / 2151.3 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +36.0 ± 0.4 * | -36.8 ± 102.1 | -535.8 ± 28.5 * |
| all matched | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +13.8 ± 0.3 * | +4.1 ± 29.9 | +17.1 ± 6.0 * |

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
| net_low_s1500_dist0.5_cs[prompt] | qat8 | start radius | none |
| net_low_s3000_dist0.5_cs[prompt] | qat8 | none | none |
| net_low_s6000_dist0.5_cs[prompt] | qat8 | none | d0 width, start radius |
| net_low_s1500_dist0.5_flat_cs[prompt] | qat8 | d0 width, start radius | none |
| net_low_s1500_dist0.5_noscore_cs[prompt] | qat8 | start radius | none |
| net_low_s1500_dist0.5_cs[shared] | qat8 | start radius | d0 width |
| net_low_s3000_dist0.5_cs[shared] | qat8 | none | d0 width |
| net_low_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, start radius |
| net_low_s1500_dist0.5_flat_cs[shared] | qat8 | d0 width, start radius | none |
| net_low_s1500_dist0.5_noscore_cs[shared] | qat8 | start radius | d0 width |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[prompt] | d0 | 2.4705 ± 0.0499 | 0.076 | 1.353 |
| trees, around their d0 estimate[prompt] | d0 | 2.4689 ± 0.0545 | 0.077 | 1.315 |
| trees s500, around their d0 estimate[prompt] | d0 | 2.4847 ± 0.0586 | 0.181 | 1.318 |
| trees[shared] | d0 | 2.4194 ± 0.0492 | 0.065 | 1.317 |
| trees, around their d0 estimate[shared] | d0 | 2.4026 ± 0.0549 | 0.065 | 1.319 |
| trees s500, around their d0 estimate[shared] | d0 | 2.4334 ± 0.0512 | 0.168 | 1.230 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 | d0 | 2.5466 ± 0.0782 | 0.188 | 1.168 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 | d0 | 2.5157 ± 0.1250 | 0.193 | 1.179 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 | d0 | 2.5881 ± 0.0688 | 0.162 | 1.137 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | d0 | 2.0640 ± 0.1140 | 0.475 | 1.550 |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | d0 | 2.5055 ± 0.0994 | 0.183 | 1.127 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | d0 | 2.5907 ± 0.0211 | 0.172 | 1.090 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | d0 | 2.5506 ± 0.0747 | 0.181 | 1.114 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | d0 | 2.5746 ± 0.0500 | 0.153 | 1.092 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | d0 | 2.0211 ± 0.0223 | 1.153 | 1.624 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | d0 | 2.5247 ± 0.0502 | 0.231 | 1.060 |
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
| net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | d0 | +0.0442 ± 0.0649 |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | d0 | +0.0349 ± 0.0524 |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | d0 | -0.0135 ± 0.0208 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | d0 | -0.0429 ± 0.1114 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | d0 | +0.0192 ± 0.0531 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0618 ± 0.0348 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0310 ± 0.0764 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.1034 ± 0.0265 * |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | -0.4207 ± 0.1139 * |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 minus trees s500, around their d0 estimate[prompt] | d0 | +0.0208 ± 0.0548 |
| net_low_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1573 ± 0.0370 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1172 ± 0.0323 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1412 ± 0.0181 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | -0.4123 ± 0.0329 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0913 ± 0.0158 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[prompt] | 0.17974 ± 0.00219 |
| trees[shared] | 0.18104 ± 0.00213 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 | 0.18352 ± 0.00222 |
| net_low_s3000_dist0.5_cs[prompt]|qat8 | 0.18030 ± 0.00215 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 | 0.17882 ± 0.00214 |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | 0.20070 ± 0.00228 |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | 0.18153 ± 0.00221 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | 0.18426 ± 0.00222 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | 0.18128 ± 0.00207 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | 0.17874 ± 0.00212 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | 0.18670 ± 0.00209 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | 0.18475 ± 0.00220 |
| net_low_s1500_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0038 ± 0.0005 * |
| net_low_s3000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | -0.0006 ± 0.0004 |
| net_low_s6000_dist0.5_cs[prompt]|qat8 gain over trees[prompt] | +0.0009 ± 0.0004 * |
| net_low_s1500_dist0.5_flat_cs[prompt]|qat8 gain over trees[prompt] | -0.0210 ± 0.0009 * |
| net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 gain over trees[prompt] | -0.0018 ± 0.0005 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0032 ± 0.0005 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over net_low_s1500_dist0.5_cs[prompt]|qat8 | -0.0007 ± 0.0003 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0002 ± 0.0004 |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over net_low_s3000_dist0.5_cs[prompt]|qat8 | -0.0010 ± 0.0004 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0023 ± 0.0004 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over net_low_s6000_dist0.5_cs[prompt]|qat8 | +0.0001 ± 0.0004 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over trees[shared] | -0.0057 ± 0.0005 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +0.0140 ± 0.0008 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over trees[shared] | -0.0037 ± 0.0005 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -0.0032 ± 0.0004 * |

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
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +19.4 ± 0.2 * | +78.0 ± 1.9 * | +679.5 ± 18.6 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +18.1 ± 0.2 * | +95.3 ± 1.9 * | +659.0 ± 19.9 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s6000_dist0.5_cs[prompt]|qat8 | +13.6 ± 0.2 * | +124.3 ± 2.3 * | +650.8 ± 19.6 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +71.0 ± 0.5 * | +149.5 ± 1.0 * | +70.6 ± 0.4 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +17.3 ± 0.2 * | +67.6 ± 1.6 * | +638.8 ± 17.7 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s1500_dist0.5_cs[shared]|qat8 | +17.8 ± 0.2 * | +174.4 ± 3.7 * | +701.3 ± 18.5 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | -1.5 ± 0.2 * | +96.4 ± 2.7 * | +21.9 ± 5.6 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s3000_dist0.5_cs[shared]|qat8 | +18.7 ± 0.2 * | +107.1 ± 2.2 * | +670.8 ± 18.9 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +0.5 ± 0.2 * | +11.8 ± 1.5 * | +11.8 ± 5.8 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s6000_dist0.5_cs[shared]|qat8 | +15.1 ± 0.2 * | +101.8 ± 1.8 * | +625.8 ± 20.2 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +1.6 ± 0.2 * | -22.5 ± 1.5 * | -25.0 ± 7.6 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +372.8 ± 1.4 * | +709.2 ± 4.2 * | +587.2 ± 14.3 * |
| prompt | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +301.7 ± 1.4 * | +559.7 ± 4.2 * | +516.7 ± 14.3 * |
| prompt (41,827) | 8.5 / 18.8 / 12.7 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +28.4 ± 0.2 * | +136.2 ± 2.8 * | +663.9 ± 17.9 * |
| prompt | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +11.0 ± 0.2 * | +68.6 ± 2.1 * | +25.2 ± 6.5 * |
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
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +15.2 ± 10.1 | +93.4 ± 116.5 | +92.4 ± 78.3 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +1.4 ± 6.8 | +86.8 ± 126.9 | +194.1 ± 144.9 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s6000_dist0.5_cs[prompt]|qat8 | +7.2 ± 8.9 | +87.4 ± 108.0 | +86.8 ± 76.1 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +22.2 ± 13.5 | -52.6 ± 35.7 | -4.9 ± 5.9 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +10.6 ± 8.3 | +106.7 ± 180.4 | +136.5 ± 96.3 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s1500_dist0.5_cs[shared]|qat8 | +29.2 ± 11.1 * | +83.0 ± 117.7 | +127.3 ± 94.1 |
| b/c daughters | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | +14.0 ± 8.3 | -10.4 ± 28.0 | +34.9 ± 16.8 * |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s3000_dist0.5_cs[shared]|qat8 | +5.9 ± 8.1 | +85.8 ± 120.7 | +141.2 ± 111.2 |
| b/c daughters | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +4.5 ± 8.8 | -1.1 ± 20.2 | -52.9 ± 34.1 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s6000_dist0.5_cs[shared]|qat8 | +5.5 ± 8.3 | +70.1 ± 120.3 | +226.3 ± 172.0 |
| b/c daughters | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | -1.7 ± 9.6 | -17.3 ± 34.0 | +139.5 ± 96.9 |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +201.4 ± 40.9 * | +287.5 ± 195.7 | +167.6 ± 64.2 * |
| b/c daughters | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +179.2 ± 36.4 * | +340.1 ± 186.6 | +172.5 ± 63.4 * |
| b/c daughters (131) | 69.3 / 327.4 / 265.0 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +19.4 ± 12.5 | +132.5 ± 123.0 | +170.6 ± 125.8 |
| b/c daughters | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +8.8 ± 11.4 | +25.8 ± 118.9 | +34.1 ± 33.5 |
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
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s1500_dist0.5_cs[prompt]|qat8 | -2236.7 ± 143.6 * | -5287.6 ± 225.5 * | -2268.5 ± 80.2 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s3000_dist0.5_cs[prompt]|qat8 | -2199.2 ± 138.5 * | -5256.8 ± 231.1 * | -2268.7 ± 81.9 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s6000_dist0.5_cs[prompt]|qat8 | -2212.5 ± 138.2 * | -5102.4 ± 224.6 * | -2267.4 ± 81.2 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -61.5 ± 19.1 * | -15.0 ± 16.4 | -21.5 ± 1.6 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -2159.5 ± 136.6 * | -5038.8 ± 257.9 * | -2221.5 ± 77.8 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s1500_dist0.5_cs[shared]|qat8 | -2252.6 ± 139.7 * | -5462.4 ± 211.8 * | -2332.6 ± 82.5 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | -15.9 ± 34.3 | -174.8 ± 142.4 | -64.1 ± 20.1 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s3000_dist0.5_cs[shared]|qat8 | -2181.3 ± 138.8 * | -5234.3 ± 239.0 * | -2292.3 ± 80.9 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +17.9 ± 28.6 | +22.5 ± 146.5 | -23.6 ± 19.0 |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s6000_dist0.5_cs[shared]|qat8 | -2093.5 ± 131.2 * | -4899.9 ± 302.0 * | -2197.0 ± 74.8 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +119.0 ± 30.2 * | +202.5 ± 194.3 | +70.4 ± 22.8 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -1649.1 ± 101.8 * | -3108.6 ± 204.8 * | -1441.7 ± 51.9 * |
| displaced | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | -1587.6 ± 101.5 * | -3093.6 ± 205.5 * | -1420.2 ± 52.4 * |
| displaced (4,757) | 4592.0 / 14856.5 / 6917.9 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -2160.5 ± 135.7 * | -5067.5 ± 237.6 * | -2236.7 ± 76.9 * |
| displaced | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | -1.1 ± 32.7 | -28.7 ± 159.2 | -15.2 ± 20.0 |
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
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s1500_dist0.5_cs[prompt]|qat8 | +24.1 ± 0.2 * | -146.0 ± 78.1 | -586.6 ± 25.4 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s3000_dist0.5_cs[prompt]|qat8 | +23.0 ± 0.2 * | -196.5 ± 75.8 * | -594.4 ± 26.4 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s6000_dist0.5_cs[prompt]|qat8 | +18.5 ± 0.3 * | -239.5 ± 75.5 * | -597.1 ± 26.3 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +81.8 ± 0.5 * | -77.9 ± 15.4 * | -5.5 ± 0.5 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +21.4 ± 0.2 * | -130.7 ± 69.2 | -587.9 ± 24.8 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s1500_dist0.5_cs[shared]|qat8 | +24.9 ± 0.3 * | -201.6 ± 76.2 * | -596.8 ± 26.8 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[prompt]|qat8 | +0.9 ± 0.3 * | -55.6 ± 33.7 | -10.1 ± 6.4 |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s3000_dist0.5_cs[shared]|qat8 | +23.8 ± 0.3 * | -188.4 ± 76.3 * | -596.9 ± 26.2 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[prompt]|qat8 | +0.8 ± 0.2 * | +8.1 ± 25.0 | -2.5 ± 6.1 |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s6000_dist0.5_cs[shared]|qat8 | +20.8 ± 0.3 * | -187.8 ± 71.5 * | -585.3 ± 24.3 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[prompt]|qat8 | +2.3 ± 0.3 * | +51.8 ± 31.6 | +11.8 ± 7.2 |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | +401.1 ± 1.5 * | -99.0 ± 82.9 | -370.7 ± 17.4 * |
| all matched | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[prompt]|qat8 | +319.3 ± 1.5 * | -21.0 ± 80.7 | -365.2 ± 17.5 * |
| all matched (46,584) | 10.1 / 2231.6 / 2210.7 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | +34.7 ± 0.3 * | -104.0 ± 75.2 | -583.2 ± 24.7 * |
| all matched | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[prompt]|qat8 | +13.3 ± 0.3 * | +26.7 ± 28.2 | +4.8 ± 6.5 |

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
| net_low_s1500_dist0.5_cs[displaced] | qat8 | start radius | d0 corr. prompt |
| net_low_s3000_dist0.5_cs[displaced] | qat8 | none | d0 width, d0 corr. prompt |
| net_low_s6000_dist0.5_cs[displaced] | qat8 | none | d0 width, d0 corr. prompt |
| net_low_s1500_dist0.5_flat_cs[displaced] | qat8 | d0 width, start radius | d0 corr. prompt |
| net_low_s1500_dist0.5_noscore_cs[displaced] | qat8 | d0 width | d0 corr. prompt |
| net_low_s1500_dist0.5_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt |
| net_low_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, d0 corr. prompt |
| net_low_s1500_dist0.5_flat_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt |
| net_low_s1500_dist0.5_noscore_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6094 ± 0.0857 | 0.906 | 2.036 |
| trees, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.7930 ± 0.0874 | 0.789 | 2.260 |
| trees[shared] | d0 | 1.4154 ± 0.0788 | 0.837 | 2.287 |
| trees, around their d0 estimate[shared] | d0 | 1.4216 ± 0.0839 | 0.820 | 2.264 |
| trees s500, around their d0 estimate[shared] | d0 | 1.4676 ± 0.0789 | 0.771 | 2.457 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 | d0 | 1.7768 ± 0.0878 | 0.813 | 2.169 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 | d0 | 1.8319 ± 0.0881 | 0.767 | 2.086 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 | d0 | 1.8310 ± 0.0891 | 0.747 | 2.162 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | d0 | 1.6792 ± 0.0908 | 0.878 | 2.177 |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | d0 | 1.7446 ± 0.0902 | 0.720 | 2.128 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | d0 | 1.6149 ± 0.0854 | 0.709 | 2.187 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | d0 | 1.6609 ± 0.0843 | 0.709 | 2.199 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | d0 | 1.6804 ± 0.0836 | 0.679 | 2.307 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | d0 | 1.5456 ± 0.0849 | 0.828 | 2.256 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | d0 | 1.5954 ± 0.0845 | 0.616 | 2.197 |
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
| net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | d0 | -0.1620 ± 0.0246 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | d0 | -0.1711 ± 0.0182 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | d0 | -0.1506 ± 0.0222 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | d0 | -0.1336 ± 0.0188 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | d0 | -0.1491 ± 0.0180 * |
| net_low_s1500_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0162 ± 0.0110 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0389 ± 0.0117 * |
| net_low_s6000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0380 ± 0.0152 * |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.1138 ± 0.0139 * |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0484 ± 0.0165 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1473 ± 0.0300 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1933 ± 0.0340 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.2129 ± 0.0358 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0781 ± 0.0346 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1279 ± 0.0361 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37586 ± 0.00985 |
| trees[shared] | 0.38023 ± 0.00919 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 | 0.38629 ± 0.01088 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 | 0.37845 ± 0.01079 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 | 0.37536 ± 0.01078 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | 0.39738 ± 0.01081 |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | 0.38288 ± 0.01077 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | 0.40451 ± 0.01173 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | 0.39575 ± 0.01170 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | 0.38564 ± 0.01168 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | 0.40604 ± 0.01145 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | 0.40206 ± 0.01126 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0104 ± 0.0041 * |
| net_low_s3000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0026 ± 0.0039 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | +0.0005 ± 0.0042 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 gain over trees[displaced] | -0.0215 ± 0.0049 * |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 gain over trees[displaced] | -0.0070 ± 0.0046 |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0243 ± 0.0048 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over net_low_s1500_dist0.5_cs[displaced]|qat8 | -0.0182 ± 0.0040 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0155 ± 0.0050 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over net_low_s3000_dist0.5_cs[displaced]|qat8 | -0.0173 ± 0.0041 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0054 ± 0.0045 |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over net_low_s6000_dist0.5_cs[displaced]|qat8 | -0.0103 ± 0.0037 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over trees[shared] | -0.0258 ± 0.0044 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -0.0087 ± 0.0029 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over trees[shared] | -0.0218 ± 0.0047 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -0.0192 ± 0.0034 * |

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
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -2192.8 ± 195.7 * | -2618.6 ± 792.3 * | -1591.9 ± 164.7 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -2347.6 ± 209.1 * | -2716.8 ± 823.0 * | -1661.0 ± 156.3 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -2693.2 ± 171.8 * | -3229.0 ± 818.5 * | -1838.8 ± 196.1 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -1207.6 ± 196.0 * | -1489.1 ± 610.5 * | -688.9 ± 99.3 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -2061.7 ± 190.2 * | -1799.0 ± 689.5 * | -1163.6 ± 125.4 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1805.2 ± 165.2 * | -1628.3 ± 675.1 * | -883.9 ± 104.7 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +387.5 ± 146.2 * | +990.3 ± 650.0 | +708.0 ± 132.2 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s3000_dist0.5_cs[shared]|qat8 | -1982.1 ± 194.4 * | -1520.7 ± 660.3 * | -1095.3 ± 115.7 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +365.6 ± 168.2 * | +1196.1 ± 583.5 * | +565.7 ± 120.9 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s6000_dist0.5_cs[shared]|qat8 | -2085.9 ± 159.4 * | -2316.8 ± 795.8 * | -1260.2 ± 139.8 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +607.3 ± 136.5 * | +912.2 ± 646.3 | +578.6 ± 148.3 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -781.6 ± 212.6 * | -1105.9 ± 687.5 | -381.7 ± 109.0 * |
| prompt | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +426.0 ± 193.7 * | +383.2 ± 639.8 | +307.2 ± 111.2 * |
| prompt (2,334) | 6421.8 / 22341.0 / 10476.8 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1830.7 ± 158.9 * | -1436.4 ± 619.1 * | -877.4 ± 69.6 * |
| prompt | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +231.0 ± 155.2 | +362.5 ± 641.6 | +286.2 ± 91.1 * |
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
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -1233.4 ± 776.8 | +1777.3 ± 3281.1 | +568.5 ± 642.3 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -1689.7 ± 888.1 | +4657.2 ± 3088.6 | +374.9 ± 600.1 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -1095.7 ± 936.5 | +518.4 ± 4118.6 | -30.9 ± 633.8 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -887.8 ± 828.5 | +1262.9 ± 1600.2 | -112.5 ± 333.4 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -809.5 ± 813.3 | +3192.8 ± 1887.6 | +620.5 ± 520.7 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s1500_dist0.5_cs[shared]|qat8 | -164.8 ± 598.4 | +1915.9 ± 1551.4 | +370.6 ± 485.4 |
| b/c daughters | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +1068.6 ± 813.9 | +138.5 ± 2578.7 | -197.9 ± 474.5 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s3000_dist0.5_cs[shared]|qat8 | -422.2 ± 679.2 | +1182.1 ± 1959.6 | -34.2 ± 599.4 |
| b/c daughters | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +1267.5 ± 787.7 | -3475.1 ± 2244.8 | -409.1 ± 395.2 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s6000_dist0.5_cs[shared]|qat8 | -1092.9 ± 1086.6 | +5443.6 ± 2872.9 | +895.3 ± 592.2 |
| b/c daughters | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +2.8 ± 897.1 | +4925.3 ± 4380.4 | +926.2 ± 654.2 |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -12.4 ± 702.8 | +3400.1 ± 2422.8 | +1035.5 ± 590.5 |
| b/c daughters | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +875.4 ± 853.0 | +2137.2 ± 1927.1 | +1148.1 ± 522.0 * |
| b/c daughters (123) | 6761.4 / 22289.1 / 10550.0 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -527.0 ± 721.3 | +913.9 ± 939.3 | +2.7 ± 288.6 |
| b/c daughters | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +282.5 ± 789.2 | -2278.9 ± 1134.1 * | -617.9 ± 290.8 * |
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
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -322.1 ± 274.5 | -832.1 ± 1056.2 | -811.1 ± 273.2 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -485.6 ± 272.1 | -1010.9 ± 1029.4 | -773.6 ± 236.7 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -438.2 ± 292.4 | -445.6 ± 1164.8 | -726.3 ± 292.0 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +113.2 ± 282.4 | -1022.6 ± 946.2 | -186.7 ± 144.5 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -447.9 ± 257.8 | -1002.4 ± 887.0 | -602.1 ± 188.0 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s1500_dist0.5_cs[shared]|qat8 | -565.6 ± 210.4 * | -829.0 ± 954.1 | -496.6 ± 165.7 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | -243.5 ± 237.3 | +3.2 ± 937.9 | +314.5 ± 224.8 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s3000_dist0.5_cs[shared]|qat8 | -395.7 ± 284.6 | -1850.5 ± 1029.5 | -428.7 ± 189.6 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +89.9 ± 198.5 | -839.5 ± 895.3 | +345.0 ± 145.6 * |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s6000_dist0.5_cs[shared]|qat8 | -251.3 ± 252.4 | -907.7 ± 1138.0 | -578.3 ± 268.9 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +186.9 ± 248.0 | -462.1 ± 1250.5 | +148.0 ± 268.3 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -26.3 ± 253.0 | +766.9 ± 937.3 | +116.0 ± 180.8 |
| displaced | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -139.6 ± 207.5 | +1789.5 ± 897.1 | +302.7 ± 169.4 |
| displaced (1,019) | 3952.0 / 21967.6 / 10142.7 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -485.9 ± 207.8 * | -778.4 ± 839.1 | -502.6 ± 110.3 * |
| displaced | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -38.0 ± 218.5 | +224.0 ± 693.7 | +99.4 ± 120.4 |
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
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -1871.0 ± 148.7 * | -1681.4 ± 621.6 * | -1353.4 ± 146.1 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -2124.1 ± 166.6 * | -1956.6 ± 615.9 * | -1388.8 ± 132.5 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -2238.2 ± 150.2 * | -2286.7 ± 622.7 * | -1494.6 ± 169.6 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -1109.7 ± 145.8 * | -1220.6 ± 478.3 * | -537.1 ± 82.4 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -1756.3 ± 151.1 * | -1370.7 ± 468.0 * | -993.5 ± 99.2 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1591.6 ± 130.9 * | -1159.2 ± 545.7 * | -767.3 ± 90.5 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +279.4 ± 126.7 * | +522.2 ± 551.7 | +586.1 ± 111.6 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s3000_dist0.5_cs[shared]|qat8 | -1725.2 ± 150.1 * | -1183.2 ± 534.7 * | -892.6 ± 99.9 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +398.9 ± 133.3 * | +773.4 ± 510.2 | +496.2 ± 87.9 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s6000_dist0.5_cs[shared]|qat8 | -1765.2 ± 123.8 * | -1847.0 ± 629.8 * | -1052.7 ± 126.6 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +473.0 ± 136.5 * | +439.8 ± 521.8 | +441.9 ± 135.1 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -736.7 ± 179.0 * | -452.3 ± 519.8 | -231.3 ± 99.5 * |
| all matched | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +373.0 ± 145.6 * | +768.2 ± 513.5 | +305.8 ± 94.5 * |
| all matched (3,353) | 5940.8 / 22169.2 / 10376.4 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1649.4 ± 124.1 * | -1114.1 ± 416.1 * | -764.6 ± 57.0 * |
| all matched | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +106.9 ± 126.6 | +256.7 ± 434.2 | +228.8 ± 74.8 * |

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
| net_low_s1500_dist0.5_cs[displaced] | qat8 | start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[displaced] | qat8 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s6000_dist0.5_cs[displaced] | qat8 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_cs[displaced] | qat8 | d0 width, start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_noscore_cs[displaced] | qat8 | d0 width, start radius | d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[shared] | qat8 | none | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, d0 corr. prompt, d0 corr. b/c daughters, d0 corr. displaced |
| net_low_s1500_dist0.5_flat_cs[shared] | qat8 | start radius | d0 corr. prompt |
| net_low_s1500_dist0.5_noscore_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.8475 ± 0.0708 | 0.902 | 1.983 |
| trees, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees s500, around their d0 estimate[displaced] | d0 | 2.0350 ± 0.0684 | 0.813 | 2.162 |
| trees[shared] | d0 | 1.6802 ± 0.0688 | 0.813 | 2.259 |
| trees, around their d0 estimate[shared] | d0 | 1.6896 ± 0.0694 | 0.809 | 2.163 |
| trees s500, around their d0 estimate[shared] | d0 | 1.7532 ± 0.0693 | 0.787 | 2.339 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 | d0 | 2.0434 ± 0.0703 | 0.763 | 2.067 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 | d0 | 2.0678 ± 0.0702 | 0.724 | 2.020 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 | d0 | 2.0754 ± 0.0706 | 0.722 | 2.004 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | d0 | 1.9186 ± 0.0716 | 0.845 | 2.100 |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | d0 | 1.9906 ± 0.0722 | 0.723 | 2.004 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | d0 | 1.8908 ± 0.0684 | 0.686 | 2.142 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | d0 | 1.9238 ± 0.0701 | 0.692 | 2.084 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | d0 | 1.9528 ± 0.0690 | 0.668 | 2.124 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | d0 | 1.7777 ± 0.0690 | 0.807 | 2.270 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | d0 | 1.8414 ± 0.0691 | 0.611 | 2.131 |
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
| net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | d0 | -0.1526 ± 0.0124 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | d0 | -0.1440 ± 0.0115 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | d0 | -0.1226 ± 0.0144 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | d0 | -0.1408 ± 0.0133 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | d0 | -0.1492 ± 0.0112 * |
| net_low_s1500_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0085 ± 0.0109 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0328 ± 0.0097 * |
| net_low_s6000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0404 ± 0.0113 * |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.1164 ± 0.0113 * |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0443 ± 0.0151 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1377 ± 0.0137 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1706 ± 0.0126 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1996 ± 0.0140 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0246 ± 0.0158 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0883 ± 0.0132 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.37192 ± 0.00719 |
| trees[shared] | 0.38006 ± 0.00704 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 | 0.37872 ± 0.00738 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 | 0.37325 ± 0.00744 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 | 0.36996 ± 0.00744 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | 0.38471 ± 0.00740 |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | 0.37814 ± 0.00711 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | 0.39004 ± 0.00755 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | 0.38423 ± 0.00747 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | 0.37522 ± 0.00762 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | 0.39308 ± 0.00759 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | 0.39244 ± 0.00764 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0068 ± 0.0026 * |
| net_low_s3000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0013 ± 0.0024 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | +0.0020 ± 0.0025 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 gain over trees[displaced] | -0.0128 ± 0.0029 * |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 gain over trees[displaced] | -0.0062 ± 0.0028 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0100 ± 0.0028 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over net_low_s1500_dist0.5_cs[displaced]|qat8 | -0.0113 ± 0.0025 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0042 ± 0.0023 |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over net_low_s3000_dist0.5_cs[displaced]|qat8 | -0.0110 ± 0.0022 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0048 ± 0.0027 |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over net_low_s6000_dist0.5_cs[displaced]|qat8 | -0.0053 ± 0.0024 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over trees[shared] | -0.0130 ± 0.0027 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -0.0084 ± 0.0020 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over trees[shared] | -0.0124 ± 0.0028 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -0.0143 ± 0.0022 * |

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
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -2373.8 ± 121.6 * | -5762.9 ± 567.7 * | -1902.5 ± 127.8 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -2370.4 ± 125.5 * | -5888.0 ± 606.1 * | -1898.5 ± 127.6 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -2698.8 ± 115.6 * | -6211.0 ± 632.3 * | -2206.1 ± 163.4 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -1190.8 ± 133.0 * | -2837.6 ± 431.3 * | -790.6 ± 61.5 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -2105.0 ± 128.4 * | -4432.2 ± 480.9 * | -1406.8 ± 103.5 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1793.4 ± 112.6 * | -2554.4 ± 419.3 * | -1077.7 ± 88.7 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +580.4 ± 108.2 * | +3208.5 ± 452.5 * | +824.7 ± 106.9 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s3000_dist0.5_cs[shared]|qat8 | -2026.7 ± 119.8 * | -3714.3 ± 505.9 * | -1367.3 ± 87.3 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +343.7 ± 105.1 * | +2173.6 ± 451.3 * | +531.2 ± 81.1 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s6000_dist0.5_cs[shared]|qat8 | -2109.0 ± 119.0 * | -4048.8 ± 614.9 * | -1452.0 ± 109.4 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +589.8 ± 98.0 * | +2162.2 ± 540.8 * | +754.2 ± 150.3 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -842.7 ± 120.6 * | -1229.0 ± 556.9 * | -357.9 ± 92.0 * |
| prompt | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +348.1 ± 120.6 * | +1608.6 ± 473.5 * | +432.7 ± 73.3 * |
| prompt (4,934) | 6532.1 / 25138.8 / 11032.0 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1795.9 ± 96.6 * | -2875.2 ± 396.9 * | -1022.5 ± 67.3 * |
| prompt | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +309.1 ± 97.9 * | +1557.0 ± 366.0 * | +384.2 ± 69.7 * |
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
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -1784.3 ± 684.2 * | +2130.3 ± 2551.8 | +272.3 ± 539.6 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -2127.1 ± 567.2 * | +1389.4 ± 2559.6 | +218.3 ± 573.3 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -2158.9 ± 600.4 * | +2787.5 ± 2963.4 | +449.1 ± 688.9 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -1446.4 ± 552.1 * | +502.1 ± 1577.2 | -252.9 ± 250.2 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -2237.5 ± 592.9 * | +193.7 ± 1927.3 | +15.9 ± 354.8 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_cs[shared]|qat8 | -909.9 ± 603.6 | +1295.7 ± 1904.6 | +201.2 ± 273.9 |
| b/c daughters | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +874.4 ± 549.7 | -834.6 ± 2466.1 | -71.0 ± 432.5 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s3000_dist0.5_cs[shared]|qat8 | -1279.0 ± 681.5 | +360.5 ± 2013.3 | +228.1 ± 351.5 |
| b/c daughters | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +848.1 ± 563.7 | -1028.8 ± 2033.2 | +9.8 ± 369.2 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s6000_dist0.5_cs[shared]|qat8 | -1492.6 ± 628.9 * | -440.7 ± 2627.9 | +305.9 ± 552.3 |
| b/c daughters | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +666.4 ± 643.5 | -3228.2 ± 2906.5 | -143.3 ± 624.0 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -1094.7 ± 574.7 | +2989.1 ± 1730.8 | +208.4 ± 243.7 |
| b/c daughters | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +351.6 ± 538.1 | +2487.0 ± 1685.0 | +461.3 ± 267.8 |
| b/c daughters (246) | 6849.2 / 22682.0 / 10235.6 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1131.6 ± 607.4 | +1729.0 ± 1560.9 | +98.5 ± 290.4 |
| b/c daughters | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +1105.8 ± 580.4 | +1535.3 ± 1179.7 | +82.6 ± 178.8 |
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
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -869.5 ± 188.9 * | -2546.0 ± 1037.5 * | -986.6 ± 153.3 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -828.2 ± 191.6 * | -2502.8 ± 1100.9 * | -817.7 ± 162.9 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -773.6 ± 194.4 * | -2081.7 ± 1194.5 | -896.4 ± 206.8 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -420.2 ± 198.0 * | -1125.4 ± 780.7 | -386.2 ± 103.1 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -937.5 ± 206.6 * | -2081.9 ± 799.7 * | -726.3 ± 121.8 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_cs[shared]|qat8 | -907.6 ± 178.1 * | -1102.0 ± 718.7 | -609.6 ± 159.0 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | -38.1 ± 125.4 | +1444.1 ± 924.1 | +377.1 ± 135.4 * |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s3000_dist0.5_cs[shared]|qat8 | -733.3 ± 191.2 * | -1596.1 ± 864.5 | -642.2 ± 124.7 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +94.9 ± 122.4 | +906.8 ± 848.3 | +175.5 ± 98.1 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s6000_dist0.5_cs[shared]|qat8 | -980.2 ± 198.3 * | -1978.6 ± 880.9 * | -631.0 ± 134.0 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | -206.6 ± 128.6 | +103.1 ± 1041.8 | +265.3 ± 190.2 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -20.8 ± 177.8 | -11.0 ± 785.0 | -157.8 ± 171.9 |
| displaced | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +399.4 ± 155.5 * | +1114.4 ± 780.3 | +228.4 ± 164.2 |
| displaced (2,077) | 4005.4 / 23313.3 / 12479.5 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -985.9 ± 171.8 * | -1475.5 ± 669.6 * | -614.1 ± 85.3 * |
| displaced | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -48.5 ± 150.6 | +606.4 ± 655.8 | +112.3 ± 100.1 |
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
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -2041.4 ± 99.3 * | -5126.5 ± 517.6 * | -1591.1 ± 98.0 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -2080.1 ± 109.4 * | -5040.9 ± 527.1 * | -1530.1 ± 105.2 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -2221.5 ± 98.9 * | -5505.1 ± 571.9 * | -1755.3 ± 141.0 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -1130.3 ± 101.1 * | -2642.1 ± 427.5 * | -656.7 ± 50.4 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -1833.4 ± 103.0 * | -4269.8 ± 438.2 * | -1178.3 ± 68.1 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1689.0 ± 98.0 * | -2436.2 ± 366.4 * | -921.8 ± 55.2 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +352.4 ± 93.1 * | +2690.3 ± 366.5 * | +669.3 ± 79.7 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s3000_dist0.5_cs[shared]|qat8 | -1755.9 ± 93.8 * | -3457.4 ± 433.3 * | -1123.9 ± 68.5 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +324.2 ± 89.0 * | +1583.5 ± 394.8 * | +406.2 ± 68.9 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s6000_dist0.5_cs[shared]|qat8 | -1875.0 ± 102.4 * | -3753.6 ± 506.8 * | -1175.6 ± 86.6 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +346.5 ± 90.3 * | +1751.5 ± 451.8 * | +579.7 ± 121.3 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -745.7 ± 91.9 * | -1162.5 ± 457.3 * | -292.3 ± 80.1 * |
| all matched | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +384.6 ± 78.8 * | +1479.6 ± 412.1 * | +364.4 ± 77.0 * |
| all matched (7,011) | 5919.1 / 24943.4 / 11479.9 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1653.1 ± 99.8 * | -2773.2 ± 369.7 * | -886.6 ± 46.4 * |
| all matched | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +180.3 ± 93.5 | +1496.6 ± 337.7 * | +291.7 ± 53.5 * |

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
| net_low_s1500_dist0.5_cs[displaced] | qat8 | start radius | d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[displaced] | qat8 | none | d0 corr. prompt, d0 corr. displaced |
| net_low_s6000_dist0.5_cs[displaced] | qat8 | none | d0 width, d0 corr. prompt |
| net_low_s1500_dist0.5_flat_cs[displaced] | qat8 | d0 width, start radius | d0 corr. prompt |
| net_low_s1500_dist0.5_noscore_cs[displaced] | qat8 | d0 width, start radius | d0 corr. prompt, d0 corr. displaced |
| net_low_s1500_dist0.5_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |
| net_low_s3000_dist0.5_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt |
| net_low_s6000_dist0.5_cs[shared] | qat8 | none | d0 width, d0 corr. prompt |
| net_low_s1500_dist0.5_flat_cs[shared] | qat8 | start radius | d0 corr. prompt |
| net_low_s1500_dist0.5_noscore_cs[shared] | qat8 | start radius | d0 width, d0 corr. prompt, d0 corr. displaced |

**Widths** (information against the common constant, nats per track; pull core / 95 % half-width):

| model | head | information | pull core | pull 95 % |
|---|---|---|---|---|
| trees[displaced] | d0 | 1.6146 ± 0.0597 | 0.903 | 1.928 |
| trees, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees s500, around their d0 estimate[displaced] | d0 | 1.8117 ± 0.0603 | 0.801 | 2.070 |
| trees[shared] | d0 | 1.4704 ± 0.0619 | 0.807 | 2.093 |
| trees, around their d0 estimate[shared] | d0 | 1.4717 ± 0.0620 | 0.804 | 2.094 |
| trees s500, around their d0 estimate[shared] | d0 | 1.5423 ± 0.0623 | 0.765 | 2.241 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 | d0 | 1.8029 ± 0.0630 | 0.762 | 2.082 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 | d0 | 1.8367 ± 0.0625 | 0.734 | 1.975 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 | d0 | 1.8545 ± 0.0622 | 0.728 | 1.964 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | d0 | 1.6921 ± 0.0624 | 0.845 | 2.011 |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | d0 | 1.7451 ± 0.0630 | 0.693 | 2.021 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | d0 | 1.6584 ± 0.0596 | 0.635 | 2.051 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | d0 | 1.6993 ± 0.0606 | 0.664 | 2.021 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | d0 | 1.7143 ± 0.0594 | 0.630 | 2.052 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | d0 | 1.5534 ± 0.0600 | 0.794 | 2.184 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | d0 | 1.6122 ± 0.0601 | 0.606 | 2.011 |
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
| net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | d0 | -0.1445 ± 0.0136 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | d0 | -0.1375 ± 0.0125 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | d0 | -0.1402 ± 0.0122 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | d0 | -0.1387 ± 0.0150 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | d0 | -0.1329 ± 0.0157 * |
| net_low_s1500_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0088 ± 0.0159 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0250 ± 0.0138 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | +0.0427 ± 0.0158 * |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.1196 ± 0.0140 * |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 minus trees s500, around their d0 estimate[displaced] | d0 | -0.0667 ± 0.0187 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1161 ± 0.0154 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1570 ± 0.0174 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.1720 ± 0.0170 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0112 ± 0.0195 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus trees s500, around their d0 estimate[shared] | d0 | +0.0699 ± 0.0168 * |

**Start radius** (log-loss per (track, threshold); gain positive = better):

| model / comparison | value |
|---|---|
| trees[displaced] | 0.34478 ± 0.00575 |
| trees[shared] | 0.35122 ± 0.00553 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 | 0.35244 ± 0.00585 |
| net_low_s3000_dist0.5_cs[displaced]|qat8 | 0.34793 ± 0.00597 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 | 0.34450 ± 0.00592 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | 0.35436 ± 0.00568 |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | 0.34931 ± 0.00588 |
| net_low_s1500_dist0.5_cs[shared]|qat8 | 0.36177 ± 0.00593 |
| net_low_s3000_dist0.5_cs[shared]|qat8 | 0.35613 ± 0.00586 |
| net_low_s6000_dist0.5_cs[shared]|qat8 | 0.34675 ± 0.00590 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 | 0.36321 ± 0.00577 |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | 0.36031 ± 0.00583 |
| net_low_s1500_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0077 ± 0.0021 * |
| net_low_s3000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | -0.0031 ± 0.0021 |
| net_low_s6000_dist0.5_cs[displaced]|qat8 gain over trees[displaced] | +0.0003 ± 0.0021 |
| net_low_s1500_dist0.5_flat_cs[displaced]|qat8 gain over trees[displaced] | -0.0096 ± 0.0024 * |
| net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 gain over trees[displaced] | -0.0045 ± 0.0022 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0105 ± 0.0025 * |
| net_low_s1500_dist0.5_cs[shared]|qat8 gain over net_low_s1500_dist0.5_cs[displaced]|qat8 | -0.0093 ± 0.0021 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over trees[shared] | -0.0049 ± 0.0021 * |
| net_low_s3000_dist0.5_cs[shared]|qat8 gain over net_low_s3000_dist0.5_cs[displaced]|qat8 | -0.0082 ± 0.0019 * |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over trees[shared] | +0.0045 ± 0.0023 |
| net_low_s6000_dist0.5_cs[shared]|qat8 gain over net_low_s6000_dist0.5_cs[displaced]|qat8 | -0.0022 ± 0.0021 |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over trees[shared] | -0.0120 ± 0.0025 * |
| net_low_s1500_dist0.5_flat_cs[shared]|qat8 gain over net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -0.0088 ± 0.0021 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over trees[shared] | -0.0091 ± 0.0024 * |
| net_low_s1500_dist0.5_noscore_cs[shared]|qat8 gain over net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -0.0110 ± 0.0020 * |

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
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -2335.7 ± 112.5 * | -3164.8 ± 572.4 * | -1597.0 ± 119.9 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -2331.5 ± 109.8 * | -3379.1 ± 508.5 * | -1502.3 ± 119.1 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -2518.9 ± 116.4 * | -3835.4 ± 498.6 * | -1658.7 ± 141.3 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -1149.6 ± 122.1 * | -983.3 ± 409.0 * | -663.0 ± 77.4 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -2030.4 ± 111.6 * | -2072.6 ± 413.1 * | -1194.2 ± 89.5 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1952.3 ± 89.5 * | -1742.9 ± 393.0 * | -883.9 ± 75.9 * |
| prompt | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +383.3 ± 87.5 * | +1421.9 ± 487.8 * | +713.1 ± 88.9 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s3000_dist0.5_cs[shared]|qat8 | -2089.7 ± 114.4 * | -2120.4 ± 450.8 * | -1137.4 ± 92.1 * |
| prompt | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +241.8 ± 87.9 * | +1258.6 ± 377.3 * | +364.9 ± 64.7 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s6000_dist0.5_cs[shared]|qat8 | -2178.4 ± 108.8 * | -2402.8 ± 484.6 * | -1235.2 ± 96.2 * |
| prompt | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +340.5 ± 80.2 * | +1432.6 ± 448.1 * | +423.5 ± 100.7 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -708.1 ± 123.4 * | -239.2 ± 387.4 | -258.1 ± 85.3 * |
| prompt | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +441.5 ± 113.8 * | +744.0 ± 416.3 | +404.9 ± 80.3 * |
| prompt (5,740) | 6141.4 / 21962.3 / 9971.3 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1837.3 ± 113.0 * | -1576.5 ± 344.1 * | -852.9 ± 59.7 * |
| prompt | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +193.1 ± 91.6 * | +496.1 ± 341.4 | +341.3 ± 55.1 * |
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
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -457.3 ± 193.2 * | -3530.9 ± 1140.6 * | -1094.6 ± 241.6 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -456.2 ± 189.0 * | -3059.1 ± 1195.5 * | -966.6 ± 233.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -156.2 ± 214.9 | -4030.4 ± 1217.6 * | -1008.8 ± 321.0 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +38.4 ± 179.0 | -2342.3 ± 844.2 * | -646.2 ± 117.6 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -545.3 ± 181.5 * | -2958.5 ± 1030.0 * | -1128.4 ± 155.6 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s1500_dist0.5_cs[shared]|qat8 | -528.6 ± 167.0 * | -1513.2 ± 957.7 | -717.1 ± 117.8 * |
| displaced | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | -71.3 ± 121.6 | +2017.7 ± 829.4 * | +377.5 ± 187.5 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s3000_dist0.5_cs[shared]|qat8 | -352.7 ± 193.8 | -2753.9 ± 1077.9 * | -871.5 ± 173.7 * |
| displaced | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +103.5 ± 153.3 | +305.2 ± 870.4 | +95.1 ± 146.9 |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s6000_dist0.5_cs[shared]|qat8 | -339.5 ± 192.5 | -3107.9 ± 989.7 * | -993.3 ± 221.7 * |
| displaced | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | -183.3 ± 154.9 | +922.5 ± 918.4 | +15.5 ± 267.0 |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -39.2 ± 185.3 | -905.9 ± 888.9 | -203.8 ± 109.8 |
| displaced | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -77.6 ± 148.1 | +1436.4 ± 698.4 * | +442.4 ± 120.3 * |
| displaced (1,983) | 3715.3 / 23940.0 / 10905.6 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -649.3 ± 169.5 * | -2613.2 ± 833.7 * | -821.0 ± 80.5 * |
| displaced | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -104.0 ± 121.8 | +345.3 ± 812.6 | +307.4 ± 111.4 * |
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
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s1500_dist0.5_cs[displaced]|qat8 | -1910.0 ± 95.4 * | -3158.0 ± 483.6 * | -1453.7 ± 115.6 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s3000_dist0.5_cs[displaced]|qat8 | -1950.0 ± 100.8 * | -3411.8 ± 469.8 * | -1349.6 ± 116.1 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s6000_dist0.5_cs[displaced]|qat8 | -2017.3 ± 103.3 * | -3843.5 ± 476.5 * | -1472.6 ± 144.6 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | -915.7 ± 96.3 * | -1251.9 ± 333.1 * | -657.8 ± 69.2 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | -1699.3 ± 101.0 * | -2379.0 ± 358.8 * | -1174.9 ± 82.4 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s1500_dist0.5_cs[shared]|qat8 | -1670.1 ± 79.1 * | -1640.3 ± 340.7 * | -836.9 ± 66.2 * |
| all matched | | net_low_s1500_dist0.5_cs[shared]|qat8 minus net_low_s1500_dist0.5_cs[displaced]|qat8 | +239.9 ± 70.0 * | +1517.7 ± 454.0 * | +616.8 ± 79.1 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s3000_dist0.5_cs[shared]|qat8 | -1740.8 ± 95.2 * | -2253.8 ± 384.0 * | -1062.3 ± 86.1 * |
| all matched | | net_low_s3000_dist0.5_cs[shared]|qat8 minus net_low_s3000_dist0.5_cs[displaced]|qat8 | +209.2 ± 69.4 * | +1158.0 ± 344.7 * | +287.4 ± 65.6 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s6000_dist0.5_cs[shared]|qat8 | -1795.9 ± 97.9 * | -2489.4 ± 402.3 * | -1166.7 ± 96.5 * |
| all matched | | net_low_s6000_dist0.5_cs[shared]|qat8 minus net_low_s6000_dist0.5_cs[displaced]|qat8 | +221.4 ± 72.8 * | +1354.1 ± 388.6 * | +305.9 ± 105.2 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s1500_dist0.5_flat_cs[shared]|qat8 | -592.9 ± 109.2 * | -166.3 ± 324.1 | -243.0 ± 69.7 * |
| all matched | | net_low_s1500_dist0.5_flat_cs[shared]|qat8 minus net_low_s1500_dist0.5_flat_cs[displaced]|qat8 | +322.8 ± 86.9 * | +1085.6 ± 355.0 * | +414.8 ± 69.6 * |
| all matched (7,723) | 5612.1 / 22427.5 / 10219.3 | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 | -1642.1 ± 92.0 * | -1677.8 ± 320.4 * | -843.3 ± 51.4 * |
| all matched | | net_low_s1500_dist0.5_noscore_cs[shared]|qat8 minus net_low_s1500_dist0.5_noscore_cs[displaced]|qat8 | +57.1 ± 75.1 | +701.2 ± 334.9 * | +331.5 ± 51.9 * |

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
