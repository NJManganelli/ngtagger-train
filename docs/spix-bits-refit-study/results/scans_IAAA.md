## IAAA: scans, allocations, controls

Run 2026-11-17 21:21 CST. Quantization scenarios analysed: 114 of 114 (complete on all five scan files). Prompt tracks unless stated: n = 73,135. Widths = 68 % of |delivered − true| about zero in µm ± bootstrap sd; ratios with 68 % paired bootstrap bands. In-sample; the angles are placeholders.

### IAAA: scan of y, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y 600um / alpha F / beta F | 251.3 ± 1.0 | 188.3 ± 1.6 | 3.101 [3.082, 3.120] | 1.028 [1.024, 1.033] | 3.076 [3.058, 3.095] | 1.028 [1.024, 1.033] | 600 / 2 / 4 | 1.15 / 1.18 | 673 / 1583 | 0.9477 ± 0.0010 | 0.0224 / 0.0195 | 0.6834 |
| x F / y 300um / alpha F / beta F | 173.6 ± 0.7 | 182.9 ± 1.4 | 2.142 [2.129, 2.154] | 0.999 [0.996, 1.004] | 2.125 [2.112, 2.136] | 0.999 [0.996, 1.003] | 300 / 3 / 5 | 1.10 / 1.18 | 547 / 1557 | 0.9484 ± 0.0009 | 0.0195 / 0.0168 | 0.5544 |
| x F / y 150um / alpha F / beta F | 129.3 ± 0.6 | 182.6 ± 1.7 | 1.595 [1.586, 1.603] | 0.997 [0.992, 1.001] | 1.582 [1.574, 1.590] | 0.997 [0.993, 1.000] | 150 / 4 / 6 | 1.09 / 1.18 | 495 / 1561 | 0.9477 ± 0.0010 | 0.0180 / 0.0158 | 0.4283 |
| x F / y 75um / alpha F / beta F | 103.2 ± 0.5 | 182.4 ± 1.5 | 1.273 [1.267, 1.279] | 0.996 [0.992, 1.000] | 1.263 [1.257, 1.269] | 0.996 [0.993, 0.999] | 75 / 5 / 7 | 1.10 / 1.18 | 475 / 1570 | 0.9464 ± 0.0010 | 0.0174 / 0.0154 | 0.3318 |
| x F / y 37.5um / alpha F / beta F | 89.3 ± 0.4 | 182.5 ± 1.6 | 1.102 [1.098, 1.107] | 0.997 [0.993, 1.000] | 1.093 [1.089, 1.098] | 0.996 [0.994, 0.999] | 37.5 / 6 / 8 | 1.11 / 1.19 | 486 / 1572 | 0.9449 ± 0.0010 | 0.0173 / 0.0152 | 0.2804 |
| x F / y 18.75um / alpha F / beta F | 83.8 ± 0.4 | 182.7 ± 1.6 | 1.034 [1.030, 1.037] | 0.998 [0.994, 1.002] | 1.025 [1.022, 1.029] | 0.997 [0.996, 0.999] | 18.8 / 7 / 9 | 1.12 / 1.19 | 496 / 1591 | 0.9435 ± 0.0010 | 0.0174 / 0.0152 | 0.2618 |
| x F / y 9.375um / alpha F / beta F | 82.5 ± 0.5 | 182.6 ± 1.6 | 1.018 [1.014, 1.021] | 0.997 [0.994, 1.001] | 1.009 [1.007, 1.012] | 0.997 [0.996, 0.999] | 9.38 / 8 / 10 | 1.13 / 1.19 | 492 / 1589 | 0.9430 ± 0.0010 | 0.0173 / 0.0152 | 0.2576 |
| x F / y 4.6875um / alpha F / beta F | 81.7 ± 0.5 | 183.1 ± 1.6 | 1.008 [1.004, 1.010] | 1.000 [0.996, 1.003] | 0.999 [0.998, 1.001] | 0.999 [0.998, 1.000] | 4.69 / 9 / 11 | 1.13 / 1.19 | 491 / 1590 | 0.9429 ± 0.0010 | 0.0173 / 0.0152 | 0.2556 |
| x F / y 2.34375um / alpha F / beta F | 81.8 ± 0.4 | 183.1 ± 1.6 | 1.009 [1.005, 1.011] | 1.000 [0.996, 1.004] | 1.001 [0.999, 1.001] | 0.999 [0.999, 1.001] | 2.34 / 10 / 12 | 1.13 / 1.19 | 492 / 1590 | 0.9427 ± 0.0010 | 0.0173 / 0.0152 | 0.2547 |

### IAAA: scan of y, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 600um / alpha 4b / beta 4b | 251.8 ± 0.9 | 233.8 ± 1.8 | 3.107 [3.089, 3.125] | 1.276 [1.269, 1.285] | 3.082 [3.065, 3.100] | 1.276 [1.269, 1.285] | 600 / 2 / 4 | 1.12 / 1.16 | 668 / 1741 | 0.9502 ± 0.0010 | 0.0248 / 0.0212 | 0.6850 |
| x 150um / y 300um / alpha 4b / beta 4b | 172.0 ± 0.8 | 229.8 ± 1.7 | 2.122 [2.111, 2.135] | 1.255 [1.247, 1.262] | 2.105 [2.094, 2.118] | 1.254 [1.247, 1.263] | 300 / 3 / 5 | 1.09 / 1.15 | 538 / 1709 | 0.9519 ± 0.0009 | 0.0207 / 0.0178 | 0.5545 |
| 4/4/4/4, sub-area | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 150 / 4 / 6 | 1.08 / 1.15 | 490 / 1715 | 0.9513 ± 0.0010 | 0.0189 / 0.0163 | 0.4261 |
| x 150um / y 75um / alpha 4b / beta 4b | 102.7 ± 0.5 | 228.3 ± 1.7 | 1.267 [1.260, 1.273] | 1.247 [1.239, 1.255] | 1.256 [1.250, 1.263] | 1.246 [1.240, 1.255] | 75 / 5 / 7 | 1.09 / 1.15 | 473 / 1738 | 0.9505 ± 0.0009 | 0.0182 / 0.0159 | 0.3304 |
| x 150um / y 37.5um / alpha 4b / beta 4b | 89.0 ± 0.4 | 228.4 ± 1.6 | 1.099 [1.094, 1.103] | 1.247 [1.240, 1.255] | 1.090 [1.085, 1.094] | 1.247 [1.240, 1.255] | 37.5 / 6 / 8 | 1.11 / 1.15 | 478 / 1735 | 0.9490 ± 0.0009 | 0.0179 / 0.0156 | 0.2789 |
| x 150um / y 18.75um / alpha 4b / beta 4b | 83.4 ± 0.4 | 228.7 ± 1.7 | 1.029 [1.025, 1.033] | 1.249 [1.242, 1.257] | 1.020 [1.017, 1.024] | 1.248 [1.242, 1.257] | 18.8 / 7 / 9 | 1.12 / 1.16 | 483 / 1752 | 0.9477 ± 0.0010 | 0.0179 / 0.0155 | 0.2609 |
| x 150um / y 9.375um / alpha 4b / beta 4b | 82.2 ± 0.5 | 228.7 ± 1.6 | 1.015 [1.011, 1.018] | 1.249 [1.241, 1.257] | 1.006 [1.004, 1.009] | 1.248 [1.242, 1.257] | 9.38 / 8 / 10 | 1.13 / 1.15 | 484 / 1758 | 0.9472 ± 0.0010 | 0.0178 / 0.0155 | 0.2560 |
| x 150um / y 4.6875um / alpha 4b / beta 4b | 81.5 ± 0.5 | 228.7 ± 1.6 | 1.006 [1.002, 1.009] | 1.249 [1.242, 1.257] | 0.998 [0.995, 1.000] | 1.248 [1.242, 1.257] | 4.69 / 9 / 11 | 1.13 / 1.16 | 482 / 1756 | 0.9470 ± 0.0010 | 0.0178 / 0.0155 | 0.2536 |
| x 150um / y 2.34375um / alpha 4b / beta 4b | 81.7 ± 0.4 | 228.5 ± 1.6 | 1.008 [1.004, 1.010] | 1.248 [1.241, 1.256] | 1.000 [0.997, 1.001] | 1.247 [1.241, 1.256] | 2.34 / 10 / 12 | 1.13 / 1.15 | 481 / 1756 | 0.9471 ± 0.0010 | 0.0178 / 0.0155 | 0.2532 |

### IAAA: scan of x, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y F / alpha F / beta F | 82.4 ± 0.5 | 390.7 ± 2.1 | 1.017 [1.013, 1.020] | 2.133 [2.118, 2.148] | 1.009 [1.006, 1.012] | 2.132 [2.118, 2.148] | 600 / 2 / 4 | 1.14 / 1.10 | 472 / 2371 | 0.9474 ± 0.0010 | 0.0200 / 0.0172 | 0.2574 |
| x 300um / y F / alpha F / beta F | 82.0 ± 0.5 | 292.1 ± 1.9 | 1.012 [1.008, 1.015] | 1.595 [1.583, 1.605] | 1.003 [1.001, 1.006] | 1.595 [1.583, 1.606] | 300 / 3 / 5 | 1.14 / 1.12 | 479 / 2021 | 0.9465 ± 0.0010 | 0.0187 / 0.0160 | 0.2565 |
| x 150um / y F / alpha F / beta F | 81.6 ± 0.4 | 228.7 ± 1.7 | 1.007 [1.005, 1.010] | 1.249 [1.241, 1.257] | 0.999 [0.998, 1.002] | 1.248 [1.242, 1.257] | 150 / 4 / 6 | 1.13 / 1.15 | 483 / 1750 | 0.9459 ± 0.0010 | 0.0177 / 0.0154 | 0.2540 |
| x 75um / y F / alpha F / beta F | 81.7 ± 0.5 | 196.9 ± 1.5 | 1.008 [1.005, 1.011] | 1.075 [1.069, 1.081] | 1.000 [0.999, 1.002] | 1.075 [1.070, 1.080] | 75 / 5 / 7 | 1.13 / 1.17 | 488 / 1633 | 0.9445 ± 0.0010 | 0.0174 / 0.0153 | 0.2543 |
| x 37.5um / y F / alpha F / beta F | 81.6 ± 0.4 | 187.0 ± 1.6 | 1.007 [1.004, 1.010] | 1.021 [1.016, 1.026] | 0.999 [0.998, 1.000] | 1.021 [1.017, 1.025] | 37.5 / 6 / 8 | 1.13 / 1.18 | 489 / 1601 | 0.9439 ± 0.0010 | 0.0173 / 0.0152 | 0.2541 |
| x 18.75um / y F / alpha F / beta F | 81.8 ± 0.5 | 184.4 ± 1.7 | 1.009 [1.006, 1.012] | 1.007 [1.003, 1.011] | 1.001 [1.000, 1.002] | 1.006 [1.004, 1.010] | 18.8 / 7 / 9 | 1.14 / 1.19 | 493 / 1589 | 0.9429 ± 0.0010 | 0.0173 / 0.0152 | 0.2551 |
| x 9.375um / y F / alpha F / beta F | 81.7 ± 0.5 | 183.3 ± 1.7 | 1.008 [1.005, 1.011] | 1.001 [0.997, 1.006] | 1.000 [0.999, 1.001] | 1.001 [0.999, 1.004] | 9.38 / 8 / 10 | 1.14 / 1.19 | 491 / 1594 | 0.9427 ± 0.0010 | 0.0173 / 0.0152 | 0.2550 |

### IAAA: scan of x, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y 150um / alpha 4b / beta 4b | 128.7 ± 0.6 | 394.7 ± 2.4 | 1.588 [1.578, 1.596] | 2.155 [2.140, 2.170] | 1.575 [1.566, 1.583] | 2.154 [2.140, 2.171] | 600 / 2 / 4 | 1.09 / 1.11 | 481 / 2390 | 0.9506 ± 0.0010 | 0.0234 / 0.0197 | 0.4264 |
| x 300um / y 150um / alpha 4b / beta 4b | 128.4 ± 0.6 | 292.6 ± 1.9 | 1.584 [1.575, 1.592] | 1.598 [1.587, 1.607] | 1.571 [1.562, 1.580] | 1.597 [1.586, 1.608] | 300 / 3 / 5 | 1.08 / 1.13 | 487 / 2020 | 0.9510 ± 0.0010 | 0.0206 / 0.0175 | 0.4253 |
| 4/4/4/4, sub-area | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 150 / 4 / 6 | 1.08 / 1.15 | 490 / 1715 | 0.9513 ± 0.0010 | 0.0189 / 0.0163 | 0.4261 |
| x 75um / y 150um / alpha 4b / beta 4b | 128.6 ± 0.6 | 195.6 ± 1.5 | 1.587 [1.578, 1.596] | 1.068 [1.062, 1.074] | 1.574 [1.566, 1.583] | 1.067 [1.062, 1.074] | 75 / 5 / 7 | 1.08 / 1.17 | 489 / 1620 | 0.9502 ± 0.0010 | 0.0182 / 0.0160 | 0.4260 |
| x 37.5um / y 150um / alpha 4b / beta 4b | 128.7 ± 0.6 | 186.4 ± 1.6 | 1.588 [1.579, 1.596] | 1.018 [1.013, 1.022] | 1.575 [1.567, 1.584] | 1.017 [1.013, 1.022] | 37.5 / 6 / 8 | 1.09 / 1.17 | 490 / 1576 | 0.9494 ± 0.0009 | 0.0182 / 0.0159 | 0.4272 |
| x 18.75um / y 150um / alpha 4b / beta 4b | 129.0 ± 0.6 | 183.5 ± 1.5 | 1.592 [1.582, 1.599] | 1.002 [0.997, 1.005] | 1.579 [1.570, 1.587] | 1.001 [0.998, 1.005] | 18.8 / 7 / 9 | 1.09 / 1.18 | 490 / 1561 | 0.9489 ± 0.0009 | 0.0180 / 0.0159 | 0.4277 |
| x 9.375um / y 150um / alpha 4b / beta 4b | 129.0 ± 0.6 | 182.6 ± 1.6 | 1.591 [1.582, 1.599] | 0.997 [0.993, 1.001] | 1.579 [1.570, 1.587] | 0.997 [0.993, 1.001] | 9.38 / 8 / 10 | 1.09 / 1.18 | 490 / 1569 | 0.9488 ± 0.0009 | 0.0179 / 0.0159 | 0.4276 |

### IAAA: scan of alpha, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha 0 / beta F | 81.8 ± 0.4 | 184.2 ± 1.5 | 1.010 [1.007, 1.012] | 1.006 [1.002, 1.009] | 1.001 [1.000, 1.003] | 1.005 [1.003, 1.008] | not sent | 1.14 / 1.19 | 508 / 1672 | 0.9406 ± 0.0010 | 0.0211 / 0.0164 | 0.2561 |
| x F / y F / alpha 2b / beta F | 81.7 ± 0.4 | 184.2 ± 1.5 | 1.009 [1.006, 1.011] | 1.006 [1.002, 1.008] | 1.000 [0.999, 1.002] | 1.005 [1.003, 1.007] | 2 | 1.14 / 1.19 | 495 / 1621 | 0.9419 ± 0.0010 | 0.0193 / 0.0158 | 0.2554 |
| x F / y F / alpha 3b / beta F | 81.6 ± 0.5 | 183.5 ± 1.6 | 1.007 [1.004, 1.009] | 1.002 [0.998, 1.005] | 0.999 [0.998, 0.999] | 1.002 [1.000, 1.003] | 3 | 1.14 / 1.19 | 494 / 1606 | 0.9430 ± 0.0010 | 0.0181 / 0.0155 | 0.2549 |
| x F / y F / alpha 4b / beta F | 81.6 ± 0.5 | 182.8 ± 1.6 | 1.007 [1.005, 1.010] | 0.998 [0.994, 1.001] | 0.999 [0.999, 1.000] | 0.998 [0.997, 0.999] | 4 | 1.14 / 1.19 | 489 / 1594 | 0.9431 ± 0.0010 | 0.0176 / 0.0152 | 0.2551 |
| x F / y F / alpha 5b / beta F | 81.6 ± 0.4 | 183.1 ± 1.6 | 1.007 [1.004, 1.010] | 1.000 [0.996, 1.003] | 0.999 [0.998, 0.999] | 1.000 [0.999, 1.000] | 5 | 1.13 / 1.19 | 493 / 1592 | 0.9430 ± 0.0010 | 0.0174 / 0.0152 | 0.2550 |
| x F / y F / alpha 6b / beta F | 81.7 ± 0.4 | 183.2 ± 1.6 | 1.008 [1.005, 1.011] | 1.001 [0.997, 1.004] | 1.000 [0.999, 1.000] | 1.000 [1.000, 1.001] | 6 | 1.14 / 1.19 | 492 / 1591 | 0.9428 ± 0.0010 | 0.0173 / 0.0152 | 0.2551 |
| x F / y F / alpha 7b / beta F | 81.7 ± 0.4 | 183.2 ± 1.6 | 1.008 [1.005, 1.011] | 1.000 [0.996, 1.003] | 1.000 [1.000, 1.000] | 1.000 [0.999, 1.000] | 7 | 1.14 / 1.19 | 492 / 1589 | 0.9429 ± 0.0010 | 0.0173 / 0.0152 | 0.2552 |

### IAAA: scan of alpha, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 0 / beta 4b | 129.4 ± 0.6 | 229.5 ± 1.7 | 1.596 [1.588, 1.605] | 1.253 [1.246, 1.261] | 1.583 [1.575, 1.592] | 1.252 [1.245, 1.261] | not sent | 1.09 / 1.15 | 502 / 1783 | 0.9482 ± 0.0010 | 0.0234 / 0.0178 | 0.4280 |
| x 150um / y 150um / alpha 2b / beta 4b | 129.2 ± 0.6 | 229.1 ± 1.6 | 1.594 [1.586, 1.602] | 1.251 [1.243, 1.259] | 1.581 [1.573, 1.590] | 1.250 [1.243, 1.259] | 2 | 1.09 / 1.15 | 496 / 1774 | 0.9494 ± 0.0010 | 0.0215 / 0.0173 | 0.4276 |
| x 150um / y 150um / alpha 3b / beta 4b | 128.7 ± 0.6 | 228.3 ± 1.6 | 1.589 [1.580, 1.597] | 1.247 [1.239, 1.254] | 1.576 [1.567, 1.584] | 1.246 [1.240, 1.254] | 3 | 1.08 / 1.15 | 491 / 1725 | 0.9509 ± 0.0009 | 0.0198 / 0.0167 | 0.4258 |
| 4/4/4/4, sub-area | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 4 | 1.08 / 1.15 | 490 / 1715 | 0.9513 ± 0.0010 | 0.0189 / 0.0163 | 0.4261 |
| x 150um / y 150um / alpha 5b / beta 4b | 128.8 ± 0.6 | 227.9 ± 1.5 | 1.589 [1.580, 1.597] | 1.245 [1.237, 1.252] | 1.576 [1.568, 1.584] | 1.244 [1.237, 1.252] | 5 | 1.08 / 1.15 | 490 / 1709 | 0.9513 ± 0.0009 | 0.0188 / 0.0163 | 0.4260 |
| x 150um / y 150um / alpha 6b / beta 4b | 128.7 ± 0.6 | 227.8 ± 1.5 | 1.588 [1.580, 1.596] | 1.244 [1.237, 1.252] | 1.576 [1.567, 1.583] | 1.244 [1.237, 1.251] | 6 | 1.08 / 1.15 | 490 / 1714 | 0.9512 ± 0.0009 | 0.0187 / 0.0164 | 0.4259 |
| x 150um / y 150um / alpha 7b / beta 4b | 128.8 ± 0.6 | 227.9 ± 1.6 | 1.589 [1.580, 1.597] | 1.245 [1.237, 1.252] | 1.576 [1.568, 1.584] | 1.244 [1.237, 1.252] | 7 | 1.08 / 1.15 | 491 / 1716 | 0.9511 ± 0.0009 | 0.0188 / 0.0164 | 0.4260 |

### IAAA: scan of beta (bending angle), others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha F / beta 0 | 81.8 ± 0.5 | 184.7 ± 1.5 | 1.009 [1.006, 1.012] | 1.009 [1.005, 1.012] | 1.001 [0.999, 1.003] | 1.008 [1.006, 1.011] | not sent | 1.14 / 1.19 | 507 / 1695 | 0.9420 ± 0.0010 | 0.0175 / 0.0163 | 0.2560 |
| x F / y F / alpha F / beta 2b | 81.8 ± 0.5 | 183.8 ± 1.5 | 1.009 [1.007, 1.012] | 1.004 [1.000, 1.007] | 1.001 [1.000, 1.003] | 1.003 [1.001, 1.005] | 2 | 1.14 / 1.19 | 498 / 1647 | 0.9422 ± 0.0010 | 0.0176 / 0.0159 | 0.2556 |
| x F / y F / alpha F / beta 3b | 81.6 ± 0.5 | 183.1 ± 1.6 | 1.007 [1.004, 1.010] | 1.000 [0.996, 1.003] | 0.999 [0.998, 1.000] | 0.999 [0.997, 1.001] | 3 | 1.14 / 1.19 | 488 / 1599 | 0.9434 ± 0.0010 | 0.0174 / 0.0154 | 0.2549 |
| x F / y F / alpha F / beta 4b | 81.6 ± 0.5 | 183.1 ± 1.6 | 1.007 [1.004, 1.010] | 1.000 [0.996, 1.003] | 0.999 [0.998, 1.000] | 1.000 [0.998, 1.001] | 4 | 1.14 / 1.19 | 490 / 1601 | 0.9430 ± 0.0010 | 0.0174 / 0.0153 | 0.2548 |
| x F / y F / alpha F / beta 5b | 81.6 ± 0.5 | 183.0 ± 1.6 | 1.007 [1.004, 1.009] | 0.999 [0.996, 1.003] | 0.999 [0.998, 0.999] | 0.999 [0.998, 1.000] | 5 | 1.14 / 1.19 | 493 / 1595 | 0.9433 ± 0.0010 | 0.0173 / 0.0153 | 0.2549 |
| x F / y F / alpha F / beta 6b | 81.6 ± 0.5 | 183.1 ± 1.6 | 1.007 [1.004, 1.010] | 1.000 [0.996, 1.004] | 0.999 [0.998, 0.999] | 1.000 [0.999, 1.000] | 6 | 1.14 / 1.19 | 492 / 1592 | 0.9433 ± 0.0010 | 0.0172 / 0.0152 | 0.2550 |
| x F / y F / alpha F / beta 7b | 81.6 ± 0.5 | 183.1 ± 1.6 | 1.007 [1.005, 1.010] | 1.000 [0.996, 1.003] | 0.999 [0.999, 1.000] | 0.999 [0.999, 1.000] | 7 | 1.14 / 1.19 | 493 / 1593 | 0.9431 ± 0.0010 | 0.0173 / 0.0152 | 0.2551 |

### IAAA: scan of beta (bending angle), others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 4b / beta 0 | 129.0 ± 0.6 | 228.5 ± 1.6 | 1.591 [1.582, 1.599] | 1.248 [1.241, 1.256] | 1.578 [1.570, 1.587] | 1.247 [1.241, 1.257] | not sent | 1.08 / 1.16 | 502 / 1791 | 0.9501 ± 0.0010 | 0.0192 / 0.0173 | 0.4265 |
| x 150um / y 150um / alpha 4b / beta 2b | 128.8 ± 0.6 | 228.4 ± 1.6 | 1.590 [1.581, 1.598] | 1.247 [1.240, 1.256] | 1.577 [1.568, 1.585] | 1.247 [1.240, 1.256] | 2 | 1.08 / 1.15 | 496 / 1766 | 0.9504 ± 0.0009 | 0.0195 / 0.0170 | 0.4261 |
| x 150um / y 150um / alpha 4b / beta 3b | 128.9 ± 0.6 | 227.8 ± 1.5 | 1.591 [1.581, 1.599] | 1.244 [1.237, 1.252] | 1.578 [1.569, 1.586] | 1.244 [1.237, 1.252] | 3 | 1.08 / 1.15 | 491 / 1714 | 0.9513 ± 0.0009 | 0.0190 / 0.0165 | 0.4260 |
| 4/4/4/4, sub-area | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 4 | 1.08 / 1.15 | 490 / 1715 | 0.9513 ± 0.0010 | 0.0189 / 0.0163 | 0.4261 |
| x 150um / y 150um / alpha 4b / beta 5b | 128.6 ± 0.6 | 227.7 ± 1.5 | 1.587 [1.578, 1.595] | 1.243 [1.236, 1.251] | 1.574 [1.565, 1.582] | 1.243 [1.236, 1.251] | 5 | 1.08 / 1.15 | 490 / 1710 | 0.9515 ± 0.0009 | 0.0190 / 0.0164 | 0.4256 |
| x 150um / y 150um / alpha 4b / beta 6b | 128.7 ± 0.6 | 227.4 ± 1.5 | 1.588 [1.579, 1.596] | 1.242 [1.235, 1.249] | 1.575 [1.566, 1.583] | 1.241 [1.235, 1.249] | 6 | 1.08 / 1.15 | 490 / 1710 | 0.9512 ± 0.0009 | 0.0191 / 0.0164 | 0.4259 |
| x 150um / y 150um / alpha 4b / beta 7b | 128.7 ± 0.6 | 227.4 ± 1.5 | 1.588 [1.579, 1.596] | 1.242 [1.234, 1.249] | 1.575 [1.567, 1.584] | 1.241 [1.235, 1.249] | 7 | 1.08 / 1.15 | 491 / 1711 | 0.9513 ± 0.0009 | 0.0191 / 0.0165 | 0.4260 |

### IAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 7 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 7) |
| x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| up from 4/4/4/4: x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | 4 (median 2) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.134, upper 90 % bound 1.141) | more than 7 bits (ratio at 7 bits 1.399, upper 90 % bound 1.443) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.250, upper 90 % bound 1.298) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.157, upper 90 % bound 1.224) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.356, upper 90 % bound 1.404) | more than 7 bits (ratio at 7 bits 1.085, upper 90 % bound 1.111) | not read: fewer than 1,000 tracks | 2 or fewer | more than 7 bits (ratio at 7 bits 1.211, upper 90 % bound 1.254) |
| bending-angle-only family, x = y (d0) (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 6 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 5) | 6 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- up from 4/4/4/4: beta, prompt, |eta| 1.1-1.8, pT >= 5 GeV: 4 bits worse than 3 by 0.016 (2.1 sd)
- up from 4/4/4/4: beta, b/c daughters, pT 2-5 GeV: 6 bits worse than 5 by 0.003 (2.1 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 5 bits worse than 4 by 0.012 (2.2 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT >= 5 GeV: 4 bits worse than 3 by 0.017 (2.1 sd)

### IAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 81.8 ± 0.4 | 184.2 ± 1.5 | 1.010 [1.007, 1.012] | 1.006 [1.002, 1.009] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 89.8 ± 0.4 | 188.8 ± 1.6 | 1.109 [1.103, 1.113] | 1.031 [1.026, 1.035] | 1.098 [1.094, 1.102] | 1.025 [1.021, 1.029] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 89.5 ± 0.5 | 187.9 ± 1.6 | 1.105 [1.100, 1.109] | 1.026 [1.022, 1.031] | 1.094 [1.090, 1.099] | 1.020 [1.016, 1.024] |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 89.5 ± 0.4 | 187.3 ± 1.6 | 1.104 [1.099, 1.108] | 1.023 [1.018, 1.028] | 1.094 [1.089, 1.098] | 1.017 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 89.5 ± 0.4 | 187.7 ± 1.6 | 1.105 [1.100, 1.109] | 1.025 [1.020, 1.030] | 1.094 [1.090, 1.098] | 1.019 [1.015, 1.023] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 89.5 ± 0.4 | 187.4 ± 1.6 | 1.104 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.017 [1.014, 1.021] |
| x 150um / y 150um / alpha 0 / beta 4b | 129.4 ± 0.6 | 229.5 ± 1.7 | 1.596 [1.588, 1.605] | 1.253 [1.246, 1.261] | 1.581 [1.573, 1.589] | 1.246 [1.239, 1.253] |
| x 75um / y 75um / alpha 0 / beta 4b | 102.9 ± 0.5 | 198.0 ± 1.6 | 1.270 [1.264, 1.277] | 1.081 [1.076, 1.087] | 1.258 [1.253, 1.264] | 1.075 [1.070, 1.081] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 83.7 ± 0.4 | 184.8 ± 1.7 | 1.032 [1.028, 1.036] | 1.009 [1.004, 1.012] | 1.023 [1.019, 1.026] | 1.003 [0.999, 1.006] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 82.5 ± 0.5 | 184.1 ± 1.6 | 1.018 [1.015, 1.021] | 1.005 [1.001, 1.009] | 1.008 [1.006, 1.011] | 0.999 [0.997, 1.002] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 89.6 ± 0.4 | 188.9 ± 1.6 | 1.105 [1.100, 1.109] | 1.032 [1.027, 1.036] | 1.095 [1.090, 1.098] | 1.026 [1.021, 1.030] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 89.5 ± 0.4 | 187.9 ± 1.7 | 1.104 [1.099, 1.109] | 1.026 [1.022, 1.031] | 1.094 [1.090, 1.098] | 1.020 [1.017, 1.025] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 187.1 ± 1.5 | 1.106 [1.101, 1.110] | 1.022 [1.017, 1.026] | 1.095 [1.091, 1.099] | 1.016 [1.012, 1.020] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.019, 1.028] | 1.093 [1.088, 1.097] | 1.017 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.018, 1.028] | 1.093 [1.089, 1.097] | 1.017 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.104 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| bending-angle only 6/6/0/4, whole sensor | 129.4 ± 0.6 | 229.5 ± 1.7 | 1.596 [1.588, 1.605] | 1.253 [1.246, 1.261] | 1.581 [1.573, 1.589] | 1.246 [1.239, 1.253] |

### IAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 102.6 ± 0.5 | 197.2 ± 1.6 | 1.266 [1.260, 1.273] | 1.077 [1.071, 1.083] | 1.256 [1.250, 1.263] | 1.077 [1.071, 1.083] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 89.7 ± 0.4 | 187.9 ± 1.6 | 1.107 [1.102, 1.112] | 1.026 [1.021, 1.031] | 1.098 [1.094, 1.103] | 1.026 [1.021, 1.031] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 89.4 ± 0.4 | 198.7 ± 1.6 | 1.103 [1.098, 1.108] | 1.085 [1.079, 1.091] | 1.094 [1.090, 1.099] | 1.084 [1.079, 1.091] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 89.3 ± 0.4 | 229.9 ± 1.8 | 1.101 [1.096, 1.106] | 1.255 [1.248, 1.264] | 1.093 [1.088, 1.097] | 1.255 [1.248, 1.264] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 83.6 ± 0.4 | 231.2 ± 1.9 | 1.032 [1.028, 1.036] | 1.263 [1.255, 1.272] | 1.023 [1.020, 1.027] | 1.262 [1.255, 1.271] | 0.06 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 84.0 ± 0.5 | 198.9 ± 1.6 | 1.036 [1.032, 1.040] | 1.086 [1.080, 1.092] | 1.028 [1.024, 1.032] | 1.085 [1.080, 1.092] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 83.9 ± 0.4 | 188.5 ± 1.7 | 1.035 [1.031, 1.038] | 1.030 [1.025, 1.034] | 1.026 [1.022, 1.030] | 1.029 [1.025, 1.034] | 0.01 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.095 [1.090, 1.099] | 1.023 [1.019, 1.028] | 0.00 / 0.02 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 84.2 ± 0.5 | 186.1 ± 1.6 | 1.039 [1.035, 1.043] | 1.016 [1.011, 1.019] | 1.031 [1.027, 1.035] | 1.016 [1.011, 1.019] | 0.00 / 0.80 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 83.1 ± 0.5 | 186.5 ± 1.5 | 1.026 [1.022, 1.029] | 1.019 [1.016, 1.022] | 1.018 [1.015, 1.021] | 1.018 [1.015, 1.022] | 0.94 / 0.17 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 129.0 ± 0.6 | 227.8 ± 1.5 | 1.592 [1.583, 1.601] | 1.244 [1.237, 1.252] | 1.579 [1.571, 1.588] | 1.243 [1.237, 1.251] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 102.7 ± 0.5 | 197.5 ± 1.6 | 1.268 [1.262, 1.274] | 1.078 [1.073, 1.084] | 1.258 [1.252, 1.264] | 1.078 [1.073, 1.085] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 188.9 ± 1.7 | 1.106 [1.101, 1.110] | 1.032 [1.026, 1.036] | 1.097 [1.092, 1.101] | 1.031 [1.026, 1.036] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 198.1 ± 1.6 | 1.105 [1.101, 1.110] | 1.082 [1.076, 1.088] | 1.096 [1.092, 1.101] | 1.081 [1.076, 1.088] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 89.4 ± 0.4 | 229.5 ± 1.8 | 1.103 [1.098, 1.107] | 1.253 [1.247, 1.262] | 1.094 [1.089, 1.098] | 1.253 [1.246, 1.262] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 83.9 ± 0.4 | 231.2 ± 2.0 | 1.035 [1.031, 1.038] | 1.262 [1.254, 1.271] | 1.027 [1.022, 1.030] | 1.262 [1.254, 1.270] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 84.2 ± 0.5 | 199.9 ± 1.6 | 1.039 [1.035, 1.042] | 1.091 [1.086, 1.098] | 1.030 [1.027, 1.034] | 1.091 [1.086, 1.098] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 84.1 ± 0.5 | 188.5 ± 1.7 | 1.038 [1.034, 1.042] | 1.029 [1.024, 1.034] | 1.030 [1.026, 1.033] | 1.029 [1.024, 1.034] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.6 ± 0.4 | 187.1 ± 1.5 | 1.106 [1.101, 1.110] | 1.022 [1.017, 1.026] | 1.097 [1.092, 1.101] | 1.021 [1.017, 1.026] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 84.3 ± 0.5 | 186.1 ± 1.6 | 1.041 [1.037, 1.044] | 1.016 [1.012, 1.019] | 1.032 [1.029, 1.036] | 1.016 [1.011, 1.020] | – |

### IAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 129.1 ± 0.6 | 1.003 [1.002, 1.003] | 228.5 ± 1.6 | 1.003 [1.003, 1.004] | 0.9489 (0.9513) |
| flagged angles unusable | 4/4/4/4, sub-area | 128.8 ± 0.6 | 1.000 [1.000, 1.001] | 227.4 ± 1.5 | 0.998 [0.998, 1.000] | 0.9519 (0.9513) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 128.7 ± 0.6 | 0.999 [0.999, 1.000] | 227.4 ± 1.5 | 0.998 [0.998, 0.999] | 0.9530 (0.9513) |
| one global angle range | 4/4/4/4, sub-area | 129.0 ± 0.6 | 1.002 [1.000, 1.003] | 227.8 ± 1.5 | 1.000 [0.998, 1.002] | 0.9508 (0.9513) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 89.5 ± 0.4 | 1.001 [1.001, 1.001] | 187.8 ± 1.6 | 1.002 [1.001, 1.003] | 0.9431 (0.9439) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 89.6 ± 0.4 | 1.001 [1.001, 1.002] | 187.8 ± 1.6 | 1.002 [1.001, 1.003] | 0.9431 (0.9439) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 89.3 ± 0.4 | 0.999 [0.999, 0.999] | 187.2 ± 1.5 | 0.999 [0.998, 0.999] | 0.9456 (0.9439) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 89.6 ± 0.4 | 1.002 [1.001, 1.003] | 187.1 ± 1.5 | 0.999 [0.996, 1.000] | 0.9438 (0.9439) |
| all clusters sent (no cap of three per sub-area) | network, float | 81.6 ± 0.4 | 0.999 [0.999, 1.000] | 183.0 ± 1.6 | 0.999 [0.999, 1.000] | 0.9445 (0.9427) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 253.1 ± 1.0 | 0.999 [0.999, 1.000] | 399.6 ± 2.6 | 0.999 [0.999, 1.000] | 0.9468 (0.9454) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 81.7 ± 0.4 | 0.999 [0.999, 0.999] | 184.0 ± 1.5 | 0.999 [0.998, 0.999] | 0.9423 (0.9406) |
| no angles at all, float positions (F/F/0/0) | network, float | 82.3 ± 0.5 | 1.008 [1.005, 1.010] | 186.4 ± 1.6 | 1.017 [1.015, 1.022] | 0.9374 (0.9427) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 83.1 ± 0.5 | 1.010 [1.007, 1.012] | 186.5 ± 1.5 | 1.001 [0.998, 1.002] | 0.9377 (0.9374) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 82.7 ± 0.5 | 1.012 [1.011, 1.014] | 184.3 ± 1.7 | 1.006 [1.003, 1.009] | 0.9395 (0.9427) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 82.9 ± 0.5 | 1.013 [1.011, 1.015] | 185.3 ± 1.7 | 1.006 [1.003, 1.009] | 0.9373 (0.9406) |

### IAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 93.8 | 94.0 | -0.003 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 134.6 | 134.9 | -0.002 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 189.5 | 189.6 | -0.001 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.984 [0.979, 0.990] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.983 [0.978, 0.989] | |
| y step 150 um | z0, |eta| 0-1.1 | 84.4 | 84.5 | -0.001 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 252.7 | 252.7 | -0.000 ± 0.003 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 607.0 | 607.2 | -0.000 ± 0.002 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.998, 1.004] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.997 [0.994, 1.001] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 66.6 | 66.8 | -0.002 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 110.1 | 110.7 | -0.005 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 156.2 | 158.3 | -0.013 ± 0.005 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.997, 1.006] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.995, 1.004] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 84.5 | 84.4 | +0.001 ± 0.001 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 252.0 | 251.6 | +0.002 ± 0.001 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 605.7 | 605.7 | +0.000 ± 0.001 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.998 [0.996, 1.000] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.997, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 61.9 | 61.9 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 106.4 | 106.3 | +0.002 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 149.4 | 148.9 | +0.003 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.998, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.996, 1.000] | |
| x step 150 um | z0, |eta| 0-1.1 | 113.4 | 114.2 | -0.007 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 278.3 | 281.6 | -0.012 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 720.2 | 731.4 | -0.015 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.988, 0.999] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.995 [0.989, 1.000] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 61.9 | 61.9 | -0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 106.4 | 106.3 | +0.001 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 148.7 | 148.9 | -0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.999 [0.998, 1.000] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.997, 0.999] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 87.1 | 87.0 | +0.001 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 253.8 | 257.3 | -0.013 ± 0.004 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 614.6 | 618.2 | -0.006 ± 0.003 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.996 [0.991, 1.000] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.003] | |

### IAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 69.3 (1.000 ± 0.000) | 33.1 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 34.9 (1.000 ± 0.000) | 45.9 (1.000 ± 0.000) | 83.7 (1.000 ± 0.000) | 1294.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 70.7 (1.020 ± 0.019) | 31.9 (0.963 ± 0.019) | 89.5 (1.005 ± 0.009) | 34.1 (0.976 ± 0.039) | 46.2 (1.008 ± 0.015) | 84.3 (1.006 ± 0.009) | 1295.2 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 70.7 (1.021 ± 0.012) | 33.5 (1.013 ± 0.010) | 88.1 (0.990 ± 0.009) | 35.2 (1.007 ± 0.023) | 46.5 (1.015 ± 0.009) | 83.4 (0.997 ± 0.008) | 1278.7 (0.988 ± 0.017) |
| network, float | 71.0 (1.024 ± 0.023) | 32.7 (0.987 ± 0.022) | 89.3 (1.002 ± 0.013) | 34.3 (0.981 ± 0.042) | 47.5 (1.037 ± 0.018) | 83.9 (1.002 ± 0.013) | 1276.9 (0.987 ± 0.023) |
| 4/4/4/4, sub-area | 113.6 (1.640 ± 0.069) | 78.9 (2.383 ± 0.075) | 134.4 (1.509 ± 0.044) | 86.4 (2.473 ± 0.165) | 92.3 (2.012 ± 0.055) | 129.0 (1.540 ± 0.042) | 1236.6 (0.956 ± 0.025) |
| 4/4/4/4, whole sensor | 235.4 (3.396 ± 0.158) | 177.5 (5.359 ± 0.191) | 274.9 (3.086 ± 0.092) | 200.9 (5.751 ± 0.447) | 201.3 (4.390 ± 0.137) | 264.3 (3.157 ± 0.096) | 1251.2 (0.967 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 72.0 (1.039 ± 0.038) | 44.8 (1.353 ± 0.042) | 96.3 (1.082 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.8 (1.195 ± 0.033) | 90.4 (1.080 ± 0.021) | 1238.0 (0.957 ± 0.025) |
| bending-angle only 6/6/0/4, whole sensor | 112.5 (1.623 ± 0.070) | 78.2 (2.362 ± 0.074) | 134.1 (1.506 ± 0.042) | 86.3 (2.472 ± 0.163) | 92.3 (2.012 ± 0.055) | 128.5 (1.535 ± 0.041) | 1189.9 (0.920 ± 0.026) |
| bending-angle only, float (F/F/0/F) | 70.8 (1.022 ± 0.022) | 33.0 (0.997 ± 0.025) | 89.3 (1.003 ± 0.013) | 34.7 (0.994 ± 0.047) | 47.2 (1.029 ± 0.019) | 84.5 (1.010 ± 0.013) | 1222.9 (0.945 ± 0.025) |
| positions only, float (F/F/0/0) | 70.8 (1.022 ± 0.022) | 32.5 (0.981 ± 0.023) | 88.7 (0.996 ± 0.012) | 34.4 (0.984 ± 0.045) | 46.7 (1.019 ± 0.018) | 84.0 (1.004 ± 0.013) | 1257.8 (0.972 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 84.1 (1.214 ± 0.052) | 55.6 (1.679 ± 0.054) | 107.7 (1.210 ± 0.031) | 60.9 (1.744 ± 0.143) | 66.4 (1.449 ± 0.039) | 103.0 (1.231 ± 0.030) | 1244.3 (0.962 ± 0.024) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 72.9 (1.052 ± 0.039) | 44.7 (1.351 ± 0.042) | 96.8 (1.087 ± 0.022) | 47.8 (1.369 ± 0.118) | 55.4 (1.207 ± 0.033) | 90.7 (1.084 ± 0.022) | 1285.1 (0.993 ± 0.022) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 72.1 (1.041 ± 0.041) | 44.2 (1.334 ± 0.043) | 96.8 (1.087 ± 0.025) | 47.5 (1.359 ± 0.112) | 54.9 (1.197 ± 0.033) | 90.4 (1.079 ± 0.022) | 1223.2 (0.945 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 73.3 (1.058 ± 0.040) | 44.7 (1.349 ± 0.043) | 98.3 (1.104 ± 0.022) | 47.0 (1.345 ± 0.106) | 54.9 (1.198 ± 0.033) | 91.8 (1.096 ± 0.023) | 1281.1 (0.990 ± 0.024) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 71.3 (1.029 ± 0.029) | 38.4 (1.161 ± 0.033) | 92.5 (1.039 ± 0.021) | 38.7 (1.109 ± 0.080) | 49.8 (1.086 ± 0.024) | 87.6 (1.047 ± 0.018) | 1232.1 (0.952 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 70.5 (1.017 ± 0.030) | 37.7 (1.138 ± 0.033) | 91.9 (1.032 ± 0.022) | 40.0 (1.144 ± 0.077) | 50.1 (1.093 ± 0.023) | 87.1 (1.040 ± 0.018) | 1275.6 (0.986 ± 0.021) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 70.3 (1.015 ± 0.029) | 38.9 (1.176 ± 0.036) | 91.9 (1.031 ± 0.021) | 39.0 (1.118 ± 0.088) | 50.4 (1.100 ± 0.023) | 86.9 (1.038 ± 0.018) | 1212.2 (0.937 ± 0.024) |
| bending-angle only 6/6/0/4, sub-area | 72.0 (1.039 ± 0.038) | 44.8 (1.353 ± 0.042) | 96.3 (1.082 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.8 (1.195 ± 0.033) | 90.4 (1.080 ± 0.021) | 1238.0 (0.957 ± 0.025) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 70.4 (1.016 ± 0.030) | 38.3 (1.157 ± 0.032) | 91.3 (1.025 ± 0.023) | 39.0 (1.117 ± 0.083) | 50.3 (1.098 ± 0.023) | 87.2 (1.041 ± 0.017) | 1261.9 (0.975 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 72.5 (1.046 ± 0.026) | 34.1 (1.030 ± 0.027) | 89.7 (1.007 ± 0.014) | 34.6 (0.991 ± 0.060) | 48.2 (1.051 ± 0.021) | 84.0 (1.003 ± 0.017) | 1253.5 (0.969 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 70.2 (1.013 ± 0.022) | 32.4 (0.979 ± 0.021) | 89.1 (1.000 ± 0.013) | 34.3 (0.981 ± 0.042) | 46.7 (1.019 ± 0.017) | 83.8 (1.000 ± 0.013) | 1273.0 (0.984 ± 0.023) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 112.7 (1.626 ± 0.069) | 78.9 (2.383 ± 0.075) | 134.5 (1.510 ± 0.043) | 86.4 (2.473 ± 0.165) | 91.7 (1.999 ± 0.055) | 129.1 (1.542 ± 0.042) | 1236.6 (0.956 ± 0.025) |

### IAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 121.8 (1.000 ± 0.000) | 69.9 (1.000 ± 0.000) | 192.3 (1.000 ± 0.000) | 64.3 (1.000 ± 0.000) | 89.0 (1.000 ± 0.000) | 176.1 (1.000 ± 0.000) | 3509.0 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 120.3 (0.988 ± 0.016) | 69.5 (0.994 ± 0.013) | 192.6 (1.002 ± 0.010) | 65.6 (1.021 ± 0.034) | 89.6 (1.008 ± 0.010) | 179.7 (1.020 ± 0.011) | 3507.7 (1.000 ± 0.004) |
| unquantized, no cluster limit, new angle table | 124.4 (1.022 ± 0.014) | 70.3 (1.005 ± 0.008) | 192.4 (1.001 ± 0.015) | 64.1 (0.998 ± 0.026) | 89.5 (1.006 ± 0.008) | 177.7 (1.009 ± 0.015) | 3531.2 (1.006 ± 0.016) |
| network, float | 119.3 (0.980 ± 0.023) | 71.2 (1.018 ± 0.017) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.038) | 89.5 (1.006 ± 0.013) | 180.0 (1.022 ± 0.020) | 3457.4 (0.985 ± 0.022) |
| 4/4/4/4, sub-area | 174.2 (1.431 ± 0.062) | 123.6 (1.767 ± 0.060) | 234.8 (1.221 ± 0.045) | 124.5 (1.937 ± 0.161) | 138.7 (1.559 ± 0.045) | 221.8 (1.260 ± 0.044) | 3390.9 (0.966 ± 0.022) |
| 4/4/4/4, whole sensor | 317.5 (2.608 ± 0.132) | 278.5 (3.981 ± 0.133) | 418.2 (2.175 ± 0.088) | 264.3 (4.112 ± 0.375) | 291.8 (3.279 ± 0.107) | 399.4 (2.268 ± 0.086) | 3534.3 (1.007 ± 0.030) |
| bending-angle only 6/6/0/4, sub-area | 128.5 (1.056 ± 0.033) | 77.7 (1.110 ± 0.030) | 197.6 (1.028 ± 0.026) | 68.3 (1.063 ± 0.067) | 96.3 (1.082 ± 0.024) | 180.0 (1.022 ± 0.027) | 3295.2 (0.939 ± 0.024) |
| bending-angle only 6/6/0/4, whole sensor | 175.3 (1.440 ± 0.061) | 124.9 (1.786 ± 0.060) | 234.3 (1.219 ± 0.045) | 123.6 (1.923 ± 0.160) | 141.1 (1.586 ± 0.046) | 220.7 (1.254 ± 0.045) | 3235.5 (0.922 ± 0.023) |
| bending-angle only, float (F/F/0/F) | 119.4 (0.981 ± 0.021) | 71.6 (1.024 ± 0.018) | 195.1 (1.015 ± 0.020) | 63.6 (0.989 ± 0.040) | 90.0 (1.011 ± 0.013) | 180.9 (1.027 ± 0.020) | 3337.1 (0.951 ± 0.024) |
| positions only, float (F/F/0/0) | 121.3 (0.996 ± 0.022) | 71.9 (1.027 ± 0.018) | 192.1 (0.999 ± 0.019) | 65.6 (1.021 ± 0.041) | 90.8 (1.021 ± 0.014) | 178.9 (1.016 ± 0.018) | 3358.2 (0.957 ± 0.022) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 144.6 (1.187 ± 0.046) | 91.9 (1.315 ± 0.042) | 222.0 (1.155 ± 0.038) | 83.9 (1.306 ± 0.102) | 110.9 (1.247 ± 0.032) | 198.2 (1.125 ± 0.037) | 3488.9 (0.994 ± 0.023) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 129.9 (1.067 ± 0.034) | 77.2 (1.104 ± 0.030) | 197.5 (1.027 ± 0.026) | 68.3 (1.062 ± 0.068) | 96.3 (1.083 ± 0.023) | 180.0 (1.022 ± 0.027) | 3365.1 (0.959 ± 0.024) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 140.2 (1.152 ± 0.038) | 92.3 (1.320 ± 0.044) | 215.9 (1.123 ± 0.038) | 86.9 (1.353 ± 0.103) | 110.6 (1.243 ± 0.032) | 196.2 (1.114 ± 0.035) | 3372.8 (0.961 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 175.4 (1.441 ± 0.062) | 123.1 (1.760 ± 0.060) | 234.1 (1.217 ± 0.045) | 121.8 (1.895 ± 0.151) | 140.3 (1.577 ± 0.045) | 217.9 (1.238 ± 0.043) | 3388.8 (0.966 ± 0.024) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 177.0 (1.454 ± 0.063) | 123.9 (1.771 ± 0.060) | 236.9 (1.232 ± 0.044) | 122.2 (1.901 ± 0.168) | 140.2 (1.575 ± 0.046) | 218.6 (1.242 ± 0.041) | 3301.0 (0.941 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 139.9 (1.149 ± 0.039) | 93.1 (1.331 ± 0.042) | 213.3 (1.109 ± 0.034) | 86.9 (1.351 ± 0.104) | 111.1 (1.249 ± 0.032) | 197.7 (1.123 ± 0.031) | 3364.6 (0.959 ± 0.024) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 129.2 (1.061 ± 0.034) | 77.9 (1.113 ± 0.028) | 197.8 (1.029 ± 0.026) | 68.5 (1.066 ± 0.075) | 97.1 (1.091 ± 0.022) | 183.2 (1.040 ± 0.025) | 3323.6 (0.947 ± 0.026) |
| bending-angle only 6/6/0/4, sub-area | 128.5 (1.056 ± 0.033) | 77.7 (1.110 ± 0.030) | 197.6 (1.028 ± 0.026) | 68.3 (1.063 ± 0.067) | 96.3 (1.082 ± 0.024) | 180.0 (1.022 ± 0.027) | 3295.2 (0.939 ± 0.024) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 128.1 (1.052 ± 0.028) | 74.5 (1.065 ± 0.024) | 193.9 (1.008 ± 0.022) | 66.5 (1.035 ± 0.063) | 93.7 (1.053 ± 0.019) | 179.1 (1.017 ± 0.025) | 3370.7 (0.961 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 124.3 (1.021 ± 0.023) | 72.2 (1.033 ± 0.022) | 190.8 (0.992 ± 0.021) | 70.4 (1.095 ± 0.060) | 90.7 (1.020 ± 0.016) | 176.2 (1.000 ± 0.018) | 3330.5 (0.949 ± 0.022) |
| x F / y F / alpha F / beta F, all clusters sent | 119.1 (0.978 ± 0.022) | 69.6 (0.995 ± 0.015) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.038) | 88.7 (0.997 ± 0.012) | 180.0 (1.022 ± 0.020) | 3420.5 (0.975 ± 0.022) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 173.1 (1.422 ± 0.063) | 122.1 (1.745 ± 0.060) | 234.7 (1.221 ± 0.045) | 124.5 (1.937 ± 0.161) | 137.4 (1.545 ± 0.046) | 221.7 (1.259 ± 0.044) | 3381.3 (0.964 ± 0.022) |

### IAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three at random. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 33.1 (1.000 [1.000, 1.000]; forced 1.000) | 69.3 (1.000 [1.000, 1.000]; forced 1.000) | 81.0 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 31.9 (0.963 [0.951, 0.989]; forced 0.982) | 70.7 (1.020 [0.999, 1.036]; forced 1.027) | 81.6 (1.007 [1.005, 1.008]; forced 1.009) |
| unquantized, no cluster limit, new angle table | 33.5 (1.013 [1.006, 1.027]; forced 0.999) | 70.7 (1.021 [1.001, 1.025]; forced 0.997) | 81.5 (1.006 [1.004, 1.008]; forced 1.000) |
| network, float | 32.7 (0.987 [0.974, 1.017]; forced 0.983) | 71.0 (1.024 [0.998, 1.043]; forced 1.031) | 81.7 (1.008 [1.005, 1.011]; forced 1.009) |
| x F / y F / alpha F / beta F, all clusters sent | 32.4 (0.979 [0.964, 1.004]; forced 0.983) | 70.2 (1.013 [0.986, 1.028]; forced 1.031) | 81.6 (1.007 [1.005, 1.010]; forced 1.009) |
| bending-angle only, float (F/F/0/F) | 33.0 (0.997 [0.981, 1.032]; forced 0.983) | 70.8 (1.022 [0.994, 1.038]; forced 1.031) | 81.8 (1.010 [1.007, 1.012]; forced 1.009) |
| x F / y F / alpha 0 / beta F, all clusters sent | 32.8 (0.989 [0.972, 1.021]; forced 0.983) | 70.1 (1.012 [0.983, 1.023]; forced 1.031) | 81.7 (1.008 [1.006, 1.011]; forced 1.009) |
| 4/4/4/4, sub-area | 78.9 (2.383 [2.332, 2.483]; forced 2.368) | 113.6 (1.640 [1.574, 1.712]; forced 1.600) | 128.8 (1.589 [1.580, 1.597]; forced 1.588) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 78.9 (2.383 [2.334, 2.482]; forced 2.368) | 112.7 (1.626 [1.565, 1.703]; forced 1.600) | 128.7 (1.588 [1.579, 1.596]; forced 1.588) |
| bending-angle only 6/6/0/4, sub-area | 44.8 (1.353 [1.316, 1.398]; forced 1.351) | 72.0 (1.039 [1.007, 1.080]; forced 1.050) | 89.4 (1.103 [1.098, 1.108]; forced 1.108) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 44.8 (1.353 [1.314, 1.398]; forced 1.351) | 71.2 (1.027 [0.995, 1.068]; forced 1.050) | 89.3 (1.102 [1.097, 1.107]; forced 1.108) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.991 [0.982, 0.997] (-1.1 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.989 [0.978, 0.996] (-1.2 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 1.000] (-2.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.993 [0.982, 0.998] (-1.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.991 [0.978, 0.996] (-1.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 0.999] (-2.5 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 1.000 [0.996, 1.004] (+0.0 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.991 [0.991, 1.000] (-1.8 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 1.000] (-1.9 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 1.000 [0.996, 1.004] (+0.0 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.989 [0.980, 0.997] (-1.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 0.999] (-2.8 sd)

### IAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7069 (+0.0000 ± 0.0000) | 0.7953 (+0.0000 ± 0.0000) | 0.5685 (+0.0000 ± 0.0000) | 0.6936 (+0.0000 ± 0.0000) | 0.2514 ± 0.0017 |
| unquantized, no cluster limit, size-blind | 0.7052 (-0.0017 ± 0.0011) | 0.7923 (-0.0031 ± 0.0019) | 0.5666 (-0.0018 ± 0.0017) | 0.6888 (-0.0048 ± 0.0029) | 0.2542 ± 0.0017 |
| unquantized, no cluster limit, new angle table | 0.7058 (-0.0011 ± 0.0007) | 0.7937 (-0.0017 ± 0.0008) | 0.5673 (-0.0011 ± 0.0010) | 0.6913 (-0.0022 ± 0.0011) | 0.2539 ± 0.0017 |
| network, float | 0.7058 (-0.0011 ± 0.0016) | 0.7909 (-0.0044 ± 0.0022) | 0.5683 (-0.0002 ± 0.0024) | 0.6875 (-0.0061 ± 0.0034) | 0.2552 ± 0.0017 |
| 4/4/4/4, sub-area | 0.6605 (-0.0464 ± 0.0043) | 0.7207 (-0.0747 ± 0.0050) | 0.5113 (-0.0572 ± 0.0065) | 0.5935 (-0.1001 ± 0.0075) | 0.4261 ± 0.0020 |
| 4/4/4/4, whole sensor | 0.5797 (-0.1272 ± 0.0055) | 0.6414 (-0.1540 ± 0.0061) | 0.4470 (-0.1214 ± 0.0076) | 0.5198 (-0.1737 ± 0.0088) | 0.6863 ± 0.0018 |
| bending-angle only 6/6/0/4, sub-area | 0.7022 (-0.0047 ± 0.0029) | 0.7725 (-0.0229 ± 0.0038) | 0.5656 (-0.0029 ± 0.0044) | 0.6630 (-0.0306 ± 0.0057) | 0.2807 ± 0.0017 |
| bending-angle only 6/6/0/4, whole sensor | 0.6600 (-0.0469 ± 0.0042) | 0.7202 (-0.0752 ± 0.0050) | 0.5115 (-0.0570 ± 0.0064) | 0.5936 (-0.1000 ± 0.0074) | 0.4280 ± 0.0020 |
| bending-angle only, float (F/F/0/F) | 0.7044 (-0.0025 ± 0.0016) | 0.7904 (-0.0050 ± 0.0022) | 0.5671 (-0.0014 ± 0.0024) | 0.6871 (-0.0065 ± 0.0034) | 0.2561 ± 0.0017 |
| positions only, float (F/F/0/0) | 0.7017 (-0.0052 ± 0.0015) | 0.7879 (-0.0074 ± 0.0022) | 0.5642 (-0.0042 ± 0.0023) | 0.6841 (-0.0095 ± 0.0033) | 0.2580 ± 0.0018 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.6850 (-0.0219 ± 0.0033) | 0.7476 (-0.0477 ± 0.0040) | 0.5390 (-0.0295 ± 0.0051) | 0.6260 (-0.0676 ± 0.0061) | 0.3304 ± 0.0019 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7007 (-0.0062 ± 0.0027) | 0.7713 (-0.0241 ± 0.0037) | 0.5635 (-0.0049 ± 0.0042) | 0.6619 (-0.0316 ± 0.0056) | 0.2819 ± 0.0018 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7006 (-0.0063 ± 0.0028) | 0.7712 (-0.0241 ± 0.0037) | 0.5626 (-0.0059 ± 0.0044) | 0.6612 (-0.0323 ± 0.0057) | 0.2812 ± 0.0017 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7038 (-0.0031 ± 0.0028) | 0.7745 (-0.0209 ± 0.0036) | 0.5667 (-0.0017 ± 0.0044) | 0.6651 (-0.0284 ± 0.0055) | 0.2802 ± 0.0018 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7056 (-0.0013 ± 0.0022) | 0.7836 (-0.0117 ± 0.0031) | 0.5691 (+0.0007 ± 0.0034) | 0.6783 (-0.0152 ± 0.0047) | 0.2619 ± 0.0017 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7036 (-0.0033 ± 0.0021) | 0.7818 (-0.0136 ± 0.0030) | 0.5667 (-0.0018 ± 0.0033) | 0.6761 (-0.0175 ± 0.0046) | 0.2632 ± 0.0017 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7042 (-0.0027 ± 0.0022) | 0.7826 (-0.0128 ± 0.0030) | 0.5675 (-0.0009 ± 0.0034) | 0.6766 (-0.0170 ± 0.0046) | 0.2627 ± 0.0017 |
| bending-angle only 6/6/0/4, sub-area | 0.7022 (-0.0047 ± 0.0029) | 0.7725 (-0.0229 ± 0.0038) | 0.5656 (-0.0029 ± 0.0044) | 0.6630 (-0.0306 ± 0.0057) | 0.2807 ± 0.0017 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7043 (-0.0026 ± 0.0022) | 0.7825 (-0.0129 ± 0.0030) | 0.5682 (-0.0002 ± 0.0033) | 0.6767 (-0.0169 ± 0.0046) | 0.2642 ± 0.0017 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7025 (-0.0044 ± 0.0017) | 0.7857 (-0.0096 ± 0.0025) | 0.5659 (-0.0025 ± 0.0026) | 0.6814 (-0.0122 ± 0.0038) | 0.2607 ± 0.0018 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7058 (-0.0011 ± 0.0015) | 0.7923 (-0.0030 ± 0.0021) | 0.5681 (-0.0004 ± 0.0024) | 0.6893 (-0.0042 ± 0.0032) | 0.2549 ± 0.0017 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.6601 (-0.0468 ± 0.0043) | 0.7211 (-0.0743 ± 0.0050) | 0.5105 (-0.0580 ± 0.0065) | 0.5938 (-0.0997 ± 0.0075) | 0.4257 ± 0.0020 |

### IAAA: flags outside the fixed points

A quantization scenario better than its float anchor by more than its band and 2 sd; correct-hit pull RMS outside 1 ± 0.15 (all surfaces); d0 or z0 pull RMS outside 1 ± 0.15 and more than 0.03 further from 1 than its float anchor (whose own pulls are outside, like those of "unquantized, no cluster limit").

- x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.999 [0.999, 0.999], 2.5 sd)
- x F / y F / alpha 4b / beta F: z0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.1 sd)
- x F / y F / alpha 5b / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.3 sd)
- x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.1 sd)
- x F / y 9.375um / alpha F / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.999], 2.2 sd)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.6 sd)
- x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.2 sd)
- x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 2.2 sd)
- x F / y 37.5um / alpha F / beta F, Gaussian noise in place of quantization: z0 better than "network, float" by more than its band (ratio 0.995 [0.994, 0.998], 2.2 sd)

