## IAAA: scans, allocations, controls

Run 2026-11-17 21:20 CST. Quantization scenarios analysed: 123 of 123 (complete on all five scan files). Prompt tracks unless stated: n = 73,135. Widths = 68 % of |delivered − true| about zero in µm ± bootstrap sd; ratios with 68 % paired bootstrap bands. In-sample; the angles are placeholders.

### IAAA: scan of y, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y 600um / alpha F / beta F | 251.3 ± 1.0 | 188.2 ± 1.6 | 3.100 [3.082, 3.120] | 1.028 [1.024, 1.033] | 3.077 [3.059, 3.095] | 1.028 [1.024, 1.033] | 600 / 2 / 4 | 1.15 / 1.18 | 673 / 1583 | 0.9486 ± 0.0010 | 0.0221 / 0.0195 | 0.6834 |
| x F / y 300um / alpha F / beta F | 173.5 ± 0.7 | 182.9 ± 1.4 | 2.141 [2.128, 2.154] | 0.999 [0.995, 1.004] | 2.125 [2.112, 2.136] | 0.999 [0.996, 1.004] | 300 / 3 / 5 | 1.10 / 1.18 | 546 / 1558 | 0.9493 ± 0.0009 | 0.0192 / 0.0167 | 0.5544 |
| x F / y 150um / alpha F / beta F | 129.2 ± 0.6 | 182.5 ± 1.7 | 1.594 [1.585, 1.602] | 0.997 [0.992, 1.000] | 1.582 [1.573, 1.590] | 0.996 [0.993, 1.000] | 150 / 4 / 6 | 1.09 / 1.18 | 495 / 1561 | 0.9485 ± 0.0010 | 0.0179 / 0.0157 | 0.4281 |
| x F / y 75um / alpha F / beta F | 103.1 ± 0.5 | 182.4 ± 1.5 | 1.272 [1.266, 1.279] | 0.996 [0.992, 1.000] | 1.263 [1.256, 1.269] | 0.996 [0.993, 0.999] | 75 / 5 / 7 | 1.09 / 1.18 | 475 / 1570 | 0.9472 ± 0.0010 | 0.0173 / 0.0153 | 0.3315 |
| x F / y 37.5um / alpha F / beta F | 89.3 ± 0.4 | 182.5 ± 1.6 | 1.101 [1.097, 1.106] | 0.997 [0.993, 1.000] | 1.093 [1.089, 1.097] | 0.996 [0.994, 0.999] | 37.5 / 6 / 8 | 1.11 / 1.19 | 486 / 1574 | 0.9458 ± 0.0010 | 0.0172 / 0.0152 | 0.2802 |
| x F / y 18.75um / alpha F / beta F | 83.7 ± 0.4 | 182.7 ± 1.6 | 1.033 [1.029, 1.037] | 0.998 [0.994, 1.001] | 1.025 [1.022, 1.029] | 0.997 [0.996, 1.000] | 18.8 / 7 / 9 | 1.12 / 1.19 | 496 / 1591 | 0.9444 ± 0.0010 | 0.0174 / 0.0152 | 0.2616 |
| x F / y 9.375um / alpha F / beta F | 82.4 ± 0.5 | 182.6 ± 1.6 | 1.017 [1.014, 1.020] | 0.997 [0.994, 1.001] | 1.010 [1.007, 1.012] | 0.997 [0.996, 0.999] | 9.38 / 8 / 10 | 1.13 / 1.19 | 492 / 1590 | 0.9439 ± 0.0010 | 0.0173 / 0.0152 | 0.2574 |
| x F / y 4.6875um / alpha F / beta F | 81.6 ± 0.5 | 183.0 ± 1.6 | 1.007 [1.004, 1.010] | 0.999 [0.995, 1.003] | 0.999 [0.998, 1.001] | 0.999 [0.998, 1.000] | 4.69 / 9 / 11 | 1.13 / 1.19 | 492 / 1590 | 0.9438 ± 0.0010 | 0.0173 / 0.0152 | 0.2554 |
| x F / y 2.34375um / alpha F / beta F | 81.8 ± 0.4 | 183.0 ± 1.6 | 1.009 [1.005, 1.011] | 0.999 [0.996, 1.003] | 1.001 [0.999, 1.001] | 0.999 [0.999, 1.001] | 2.34 / 10 / 12 | 1.13 / 1.19 | 492 / 1590 | 0.9436 ± 0.0010 | 0.0172 / 0.0152 | 0.2546 |

### IAAA: scan of y, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 600um / alpha 4b / beta 4b | 251.8 ± 0.9 | 233.5 ± 1.8 | 3.107 [3.089, 3.125] | 1.275 [1.267, 1.283] | 3.083 [3.065, 3.101] | 1.275 [1.267, 1.283] | 600 / 2 / 4 | 1.12 / 1.16 | 668 / 1742 | 0.9509 ± 0.0010 | 0.0244 / 0.0211 | 0.6849 |
| x 150um / y 300um / alpha 4b / beta 4b | 171.9 ± 0.7 | 229.5 ± 1.7 | 2.121 [2.109, 2.135] | 1.253 [1.246, 1.261] | 2.105 [2.093, 2.118] | 1.253 [1.246, 1.262] | 300 / 3 / 5 | 1.09 / 1.15 | 537 / 1708 | 0.9527 ± 0.0009 | 0.0203 / 0.0178 | 0.5544 |
| 4/4/4/4, sub-area | 128.7 ± 0.6 | 227.6 ± 1.5 | 1.588 [1.580, 1.596] | 1.243 [1.236, 1.250] | 1.576 [1.567, 1.584] | 1.243 [1.236, 1.251] | 150 / 4 / 6 | 1.08 / 1.15 | 489 / 1716 | 0.9522 ± 0.0010 | 0.0186 / 0.0162 | 0.4259 |
| x 150um / y 75um / alpha 4b / beta 4b | 102.5 ± 0.5 | 228.3 ± 1.7 | 1.265 [1.259, 1.272] | 1.246 [1.239, 1.255] | 1.256 [1.250, 1.262] | 1.246 [1.240, 1.255] | 75 / 5 / 7 | 1.09 / 1.15 | 472 / 1740 | 0.9513 ± 0.0009 | 0.0180 / 0.0158 | 0.3300 |
| x 150um / y 37.5um / alpha 4b / beta 4b | 89.0 ± 0.4 | 228.3 ± 1.6 | 1.098 [1.093, 1.102] | 1.247 [1.239, 1.254] | 1.090 [1.085, 1.094] | 1.247 [1.240, 1.255] | 37.5 / 6 / 8 | 1.11 / 1.15 | 478 / 1737 | 0.9498 ± 0.0009 | 0.0177 / 0.0155 | 0.2786 |
| x 150um / y 18.75um / alpha 4b / beta 4b | 83.3 ± 0.4 | 228.6 ± 1.6 | 1.028 [1.024, 1.032] | 1.248 [1.241, 1.256] | 1.021 [1.017, 1.024] | 1.248 [1.241, 1.257] | 18.8 / 7 / 9 | 1.12 / 1.15 | 484 / 1751 | 0.9486 ± 0.0010 | 0.0179 / 0.0156 | 0.2607 |
| x 150um / y 9.375um / alpha 4b / beta 4b | 82.2 ± 0.5 | 228.7 ± 1.6 | 1.014 [1.011, 1.018] | 1.249 [1.241, 1.256] | 1.007 [1.004, 1.009] | 1.249 [1.241, 1.257] | 9.38 / 8 / 10 | 1.13 / 1.15 | 485 / 1758 | 0.9481 ± 0.0010 | 0.0177 / 0.0155 | 0.2558 |
| x 150um / y 4.6875um / alpha 4b / beta 4b | 81.5 ± 0.5 | 228.6 ± 1.6 | 1.006 [1.002, 1.009] | 1.248 [1.241, 1.256] | 0.998 [0.995, 1.000] | 1.248 [1.241, 1.257] | 4.69 / 9 / 11 | 1.13 / 1.15 | 482 / 1756 | 0.9478 ± 0.0010 | 0.0178 / 0.0155 | 0.2535 |
| x 150um / y 2.34375um / alpha 4b / beta 4b | 81.6 ± 0.4 | 228.5 ± 1.6 | 1.007 [1.004, 1.010] | 1.248 [1.241, 1.256] | 1.000 [0.997, 1.001] | 1.247 [1.241, 1.256] | 2.34 / 10 / 12 | 1.13 / 1.15 | 481 / 1756 | 0.9480 ± 0.0010 | 0.0178 / 0.0155 | 0.2531 |
| x 150um / y 1.17188um / alpha 4b / beta 4b | 81.5 ± 0.4 | 228.6 ± 1.6 | 1.005 [1.003, 1.008] | 1.248 [1.241, 1.257] | 0.998 [0.996, 1.000] | 1.248 [1.242, 1.257] | 1.17 / 11 / 13 | 1.13 / 1.15 | 483 / 1756 | 0.9479 ± 0.0010 | 0.0178 / 0.0155 | 0.2532 |
| x 150um / y F / alpha 4b / beta 4b | 81.5 ± 0.4 | 228.7 ± 1.6 | 1.005 [1.002, 1.008] | 1.249 [1.241, 1.257] | 0.998 [0.995, 1.000] | 1.249 [1.242, 1.257] | unquantized | 1.13 / 1.15 | 483 / 1756 | 0.9479 ± 0.0010 | 0.0177 / 0.0155 | 0.2533 |

### IAAA: scan of x, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y F / alpha F / beta F | 82.4 ± 0.5 | 390.6 ± 2.1 | 1.016 [1.013, 1.020] | 2.133 [2.118, 2.148] | 1.009 [1.006, 1.011] | 2.133 [2.118, 2.148] | 600 / 2 / 4 | 1.14 / 1.10 | 472 / 2376 | 0.9482 ± 0.0010 | 0.0198 / 0.0172 | 0.2572 |
| x 300um / y F / alpha F / beta F | 81.9 ± 0.5 | 292.1 ± 1.9 | 1.011 [1.008, 1.014] | 1.595 [1.583, 1.605] | 1.003 [1.001, 1.006] | 1.595 [1.584, 1.606] | 300 / 3 / 5 | 1.14 / 1.13 | 479 / 2021 | 0.9474 ± 0.0010 | 0.0186 / 0.0160 | 0.2563 |
| x 150um / y F / alpha F / beta F | 81.6 ± 0.4 | 228.6 ± 1.7 | 1.007 [1.004, 1.010] | 1.248 [1.241, 1.257] | 0.999 [0.998, 1.002] | 1.248 [1.242, 1.257] | 150 / 4 / 6 | 1.13 / 1.15 | 483 / 1750 | 0.9468 ± 0.0010 | 0.0177 / 0.0154 | 0.2539 |
| x 75um / y F / alpha F / beta F | 81.7 ± 0.5 | 196.9 ± 1.5 | 1.008 [1.005, 1.011] | 1.075 [1.070, 1.081] | 1.000 [0.999, 1.001] | 1.075 [1.070, 1.081] | 75 / 5 / 7 | 1.14 / 1.18 | 488 / 1632 | 0.9454 ± 0.0010 | 0.0174 / 0.0153 | 0.2542 |
| x 37.5um / y F / alpha F / beta F | 81.6 ± 0.4 | 187.0 ± 1.7 | 1.007 [1.004, 1.010] | 1.021 [1.017, 1.026] | 0.999 [0.998, 1.000] | 1.021 [1.017, 1.026] | 37.5 / 6 / 8 | 1.13 / 1.18 | 489 / 1601 | 0.9448 ± 0.0010 | 0.0173 / 0.0152 | 0.2540 |
| x 18.75um / y F / alpha F / beta F | 81.7 ± 0.5 | 184.2 ± 1.7 | 1.008 [1.006, 1.011] | 1.006 [1.002, 1.011] | 1.001 [1.000, 1.002] | 1.006 [1.003, 1.009] | 18.8 / 7 / 9 | 1.13 / 1.19 | 493 / 1589 | 0.9438 ± 0.0010 | 0.0173 / 0.0152 | 0.2550 |
| x 9.375um / y F / alpha F / beta F | 81.7 ± 0.5 | 183.3 ± 1.7 | 1.008 [1.005, 1.010] | 1.001 [0.997, 1.005] | 1.000 [0.999, 1.001] | 1.001 [0.999, 1.003] | 9.38 / 8 / 10 | 1.14 / 1.19 | 491 / 1594 | 0.9436 ± 0.0010 | 0.0173 / 0.0152 | 0.2549 |

### IAAA: scan of x, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y 150um / alpha 4b / beta 4b | 128.6 ± 0.6 | 394.5 ± 2.4 | 1.587 [1.577, 1.595] | 2.154 [2.139, 2.169] | 1.575 [1.565, 1.582] | 2.154 [2.139, 2.170] | 600 / 2 / 4 | 1.09 / 1.11 | 479 / 2396 | 0.9513 ± 0.0010 | 0.0231 / 0.0195 | 0.4261 |
| x 300um / y 150um / alpha 4b / beta 4b | 128.3 ± 0.6 | 292.6 ± 1.9 | 1.583 [1.574, 1.591] | 1.598 [1.587, 1.607] | 1.571 [1.562, 1.579] | 1.598 [1.587, 1.608] | 300 / 3 / 5 | 1.08 / 1.13 | 486 / 2018 | 0.9518 ± 0.0010 | 0.0202 / 0.0174 | 0.4250 |
| 4/4/4/4, sub-area | 128.7 ± 0.6 | 227.6 ± 1.5 | 1.588 [1.580, 1.596] | 1.243 [1.236, 1.250] | 1.576 [1.567, 1.584] | 1.243 [1.236, 1.251] | 150 / 4 / 6 | 1.08 / 1.15 | 489 / 1716 | 0.9522 ± 0.0010 | 0.0186 / 0.0162 | 0.4259 |
| x 75um / y 150um / alpha 4b / beta 4b | 128.6 ± 0.6 | 195.5 ± 1.5 | 1.586 [1.577, 1.595] | 1.068 [1.062, 1.074] | 1.574 [1.565, 1.582] | 1.067 [1.062, 1.074] | 75 / 5 / 7 | 1.08 / 1.17 | 489 / 1625 | 0.9510 ± 0.0010 | 0.0180 / 0.0160 | 0.4258 |
| x 37.5um / y 150um / alpha 4b / beta 4b | 128.6 ± 0.6 | 186.3 ± 1.6 | 1.587 [1.578, 1.595] | 1.017 [1.013, 1.022] | 1.575 [1.566, 1.583] | 1.017 [1.013, 1.022] | 37.5 / 6 / 8 | 1.09 / 1.17 | 490 / 1580 | 0.9502 ± 0.0010 | 0.0180 / 0.0158 | 0.4270 |
| x 18.75um / y 150um / alpha 4b / beta 4b | 129.0 ± 0.6 | 183.4 ± 1.5 | 1.591 [1.581, 1.599] | 1.001 [0.997, 1.005] | 1.579 [1.569, 1.587] | 1.001 [0.997, 1.005] | 18.8 / 7 / 9 | 1.09 / 1.18 | 489 / 1562 | 0.9497 ± 0.0010 | 0.0179 / 0.0158 | 0.4275 |
| x 9.375um / y 150um / alpha 4b / beta 4b | 128.9 ± 0.6 | 182.5 ± 1.6 | 1.591 [1.581, 1.598] | 0.996 [0.992, 1.001] | 1.579 [1.570, 1.586] | 0.996 [0.993, 1.000] | 9.38 / 8 / 10 | 1.09 / 1.18 | 490 / 1569 | 0.9496 ± 0.0009 | 0.0177 / 0.0158 | 0.4274 |
| x 4.6875um / y 150um / alpha 4b / beta 4b | 129.0 ± 0.6 | 182.5 ± 1.7 | 1.592 [1.582, 1.599] | 0.996 [0.992, 1.001] | 1.580 [1.570, 1.587] | 0.996 [0.993, 1.001] | 4.69 / 9 / 11 | 1.09 / 1.18 | 489 / 1569 | 0.9496 ± 0.0009 | 0.0178 / 0.0158 | 0.4271 |
| x F / y 150um / alpha 4b / beta 4b | 129.0 ± 0.6 | 182.1 ± 1.7 | 1.591 [1.582, 1.599] | 0.995 [0.990, 0.999] | 1.579 [1.570, 1.587] | 0.995 [0.991, 0.998] | unquantized | 1.09 / 1.18 | 490 / 1567 | 0.9497 ± 0.0009 | 0.0177 / 0.0158 | 0.4271 |

### IAAA: scan of alpha, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha 0 / beta F | 81.8 ± 0.4 | 184.1 ± 1.5 | 1.009 [1.006, 1.011] | 1.005 [1.002, 1.008] | 1.001 [1.000, 1.002] | 1.005 [1.003, 1.007] | not sent | 1.14 / 1.19 | 507 / 1673 | 0.9415 ± 0.0010 | 0.0210 / 0.0163 | 0.2559 |
| x F / y F / alpha 2b / beta F | 81.7 ± 0.4 | 184.1 ± 1.5 | 1.008 [1.005, 1.011] | 1.005 [1.002, 1.008] | 1.001 [0.999, 1.002] | 1.005 [1.003, 1.007] | 2 | 1.14 / 1.19 | 494 / 1622 | 0.9427 ± 0.0010 | 0.0192 / 0.0158 | 0.2553 |
| x F / y F / alpha 3b / beta F | 81.6 ± 0.4 | 183.5 ± 1.6 | 1.006 [1.003, 1.009] | 1.002 [0.998, 1.005] | 0.999 [0.997, 0.999] | 1.002 [1.000, 1.003] | 3 | 1.14 / 1.19 | 494 / 1606 | 0.9438 ± 0.0010 | 0.0180 / 0.0155 | 0.2547 |
| x F / y F / alpha 4b / beta F | 81.6 ± 0.4 | 182.7 ± 1.6 | 1.007 [1.005, 1.010] | 0.998 [0.994, 1.001] | 1.000 [0.999, 1.000] | 0.997 [0.997, 0.999] | 4 | 1.14 / 1.19 | 489 / 1593 | 0.9440 ± 0.0010 | 0.0175 / 0.0152 | 0.2550 |
| x F / y F / alpha 5b / beta F | 81.6 ± 0.4 | 183.1 ± 1.6 | 1.007 [1.004, 1.009] | 1.000 [0.996, 1.003] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.000] | 5 | 1.13 / 1.19 | 493 / 1591 | 0.9438 ± 0.0010 | 0.0174 / 0.0152 | 0.2549 |
| x F / y F / alpha 6b / beta F | 81.6 ± 0.4 | 183.2 ± 1.5 | 1.007 [1.005, 1.010] | 1.000 [0.996, 1.003] | 1.000 [1.000, 1.000] | 1.000 [0.999, 1.001] | 6 | 1.14 / 1.19 | 492 / 1591 | 0.9437 ± 0.0010 | 0.0172 / 0.0152 | 0.2550 |
| x F / y F / alpha 7b / beta F | 81.6 ± 0.4 | 183.1 ± 1.6 | 1.007 [1.005, 1.010] | 1.000 [0.996, 1.003] | 1.000 [1.000, 1.000] | 1.000 [0.999, 1.000] | 7 | 1.14 / 1.19 | 492 / 1589 | 0.9437 ± 0.0010 | 0.0173 / 0.0152 | 0.2551 |

### IAAA: scan of alpha, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 0 / beta 4b | 129.3 ± 0.6 | 229.4 ± 1.7 | 1.596 [1.587, 1.604] | 1.252 [1.245, 1.261] | 1.584 [1.575, 1.591] | 1.252 [1.245, 1.261] | not sent | 1.09 / 1.15 | 502 / 1786 | 0.9490 ± 0.0010 | 0.0230 / 0.0177 | 0.4278 |
| x 150um / y 150um / alpha 2b / beta 4b | 129.2 ± 0.6 | 228.9 ± 1.6 | 1.594 [1.585, 1.602] | 1.250 [1.243, 1.259] | 1.582 [1.573, 1.589] | 1.250 [1.243, 1.258] | 2 | 1.09 / 1.15 | 496 / 1778 | 0.9502 ± 0.0010 | 0.0212 / 0.0172 | 0.4274 |
| x 150um / y 150um / alpha 3b / beta 4b | 128.7 ± 0.6 | 228.2 ± 1.6 | 1.588 [1.579, 1.596] | 1.246 [1.239, 1.254] | 1.576 [1.567, 1.584] | 1.246 [1.239, 1.254] | 3 | 1.08 / 1.15 | 491 / 1727 | 0.9517 ± 0.0009 | 0.0196 / 0.0166 | 0.4256 |
| 4/4/4/4, sub-area | 128.7 ± 0.6 | 227.6 ± 1.5 | 1.588 [1.580, 1.596] | 1.243 [1.236, 1.250] | 1.576 [1.567, 1.584] | 1.243 [1.236, 1.251] | 4 | 1.08 / 1.15 | 489 / 1716 | 0.9522 ± 0.0010 | 0.0186 / 0.0162 | 0.4259 |
| x 150um / y 150um / alpha 5b / beta 4b | 128.7 ± 0.6 | 227.9 ± 1.5 | 1.588 [1.579, 1.596] | 1.244 [1.237, 1.252] | 1.576 [1.567, 1.584] | 1.244 [1.237, 1.252] | 5 | 1.08 / 1.15 | 490 / 1710 | 0.9521 ± 0.0009 | 0.0185 / 0.0163 | 0.4258 |
| x 150um / y 150um / alpha 6b / beta 4b | 128.7 ± 0.6 | 227.7 ± 1.5 | 1.588 [1.579, 1.596] | 1.244 [1.236, 1.251] | 1.576 [1.567, 1.583] | 1.243 [1.237, 1.251] | 6 | 1.08 / 1.15 | 490 / 1715 | 0.9521 ± 0.0009 | 0.0184 / 0.0163 | 0.4257 |
| x 150um / y 150um / alpha 7b / beta 4b | 128.7 ± 0.6 | 227.8 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.237, 1.252] | 1.577 [1.568, 1.584] | 1.244 [1.237, 1.252] | 7 | 1.08 / 1.15 | 491 / 1720 | 0.9520 ± 0.0010 | 0.0185 / 0.0163 | 0.4258 |
| x 150um / y 150um / alpha F / beta 4b | 128.7 ± 0.6 | 228.0 ± 1.5 | 1.589 [1.580, 1.597] | 1.245 [1.237, 1.252] | 1.577 [1.568, 1.584] | 1.245 [1.238, 1.252] | unquantized | 1.08 / 1.15 | 490 / 1727 | 0.9518 ± 0.0009 | 0.0186 / 0.0163 | 0.4258 |

### IAAA: scan of beta (bending angle), others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha F / beta 0 | 81.7 ± 0.5 | 184.6 ± 1.5 | 1.008 [1.006, 1.011] | 1.008 [1.004, 1.011] | 1.001 [0.999, 1.002] | 1.008 [1.006, 1.010] | not sent | 1.14 / 1.19 | 507 / 1695 | 0.9429 ± 0.0010 | 0.0174 / 0.0163 | 0.2558 |
| x F / y F / alpha F / beta 2b | 81.8 ± 0.4 | 183.8 ± 1.5 | 1.009 [1.006, 1.012] | 1.004 [1.000, 1.007] | 1.001 [1.000, 1.003] | 1.003 [1.001, 1.005] | 2 | 1.14 / 1.19 | 497 / 1648 | 0.9430 ± 0.0010 | 0.0176 / 0.0159 | 0.2555 |
| x F / y F / alpha F / beta 3b | 81.6 ± 0.4 | 183.1 ± 1.6 | 1.006 [1.004, 1.009] | 1.000 [0.996, 1.003] | 0.999 [0.998, 1.000] | 1.000 [0.997, 1.001] | 3 | 1.14 / 1.19 | 487 / 1599 | 0.9443 ± 0.0010 | 0.0173 / 0.0153 | 0.2547 |
| x F / y F / alpha F / beta 4b | 81.6 ± 0.5 | 183.1 ± 1.6 | 1.007 [1.004, 1.009] | 1.000 [0.996, 1.003] | 0.999 [0.998, 1.000] | 1.000 [0.999, 1.001] | 4 | 1.14 / 1.19 | 491 / 1602 | 0.9439 ± 0.0010 | 0.0173 / 0.0153 | 0.2547 |
| x F / y F / alpha F / beta 5b | 81.6 ± 0.5 | 183.0 ± 1.6 | 1.007 [1.004, 1.009] | 0.999 [0.995, 1.002] | 0.999 [0.998, 0.999] | 0.999 [0.998, 1.000] | 5 | 1.14 / 1.19 | 493 / 1595 | 0.9442 ± 0.0010 | 0.0172 / 0.0153 | 0.2548 |
| x F / y F / alpha F / beta 6b | 81.6 ± 0.5 | 183.1 ± 1.6 | 1.007 [1.004, 1.009] | 1.000 [0.996, 1.003] | 0.999 [0.998, 0.999] | 1.000 [0.999, 1.000] | 6 | 1.14 / 1.19 | 492 / 1591 | 0.9442 ± 0.0010 | 0.0172 / 0.0152 | 0.2549 |
| x F / y F / alpha F / beta 7b | 81.6 ± 0.5 | 183.0 ± 1.6 | 1.007 [1.005, 1.010] | 0.999 [0.995, 1.003] | 1.000 [0.999, 1.000] | 0.999 [0.999, 1.000] | 7 | 1.14 / 1.19 | 493 / 1593 | 0.9440 ± 0.0010 | 0.0172 / 0.0152 | 0.2550 |

### IAAA: scan of beta (bending angle), others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 4b / beta 0 | 128.9 ± 0.6 | 228.5 ± 1.5 | 1.590 [1.581, 1.598] | 1.248 [1.240, 1.255] | 1.578 [1.569, 1.587] | 1.247 [1.241, 1.256] | not sent | 1.08 / 1.16 | 501 / 1792 | 0.9510 ± 0.0010 | 0.0189 / 0.0173 | 0.4263 |
| x 150um / y 150um / alpha 4b / beta 2b | 128.8 ± 0.6 | 228.4 ± 1.6 | 1.589 [1.580, 1.597] | 1.247 [1.240, 1.255] | 1.577 [1.568, 1.585] | 1.247 [1.240, 1.255] | 2 | 1.08 / 1.15 | 495 / 1769 | 0.9512 ± 0.0009 | 0.0192 / 0.0169 | 0.4259 |
| x 150um / y 150um / alpha 4b / beta 3b | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.590 [1.580, 1.598] | 1.244 [1.236, 1.251] | 1.578 [1.568, 1.585] | 1.243 [1.236, 1.251] | 3 | 1.08 / 1.15 | 490 / 1714 | 0.9522 ± 0.0009 | 0.0187 / 0.0165 | 0.4259 |
| 4/4/4/4, sub-area | 128.7 ± 0.6 | 227.6 ± 1.5 | 1.588 [1.580, 1.596] | 1.243 [1.236, 1.250] | 1.576 [1.567, 1.584] | 1.243 [1.236, 1.251] | 4 | 1.08 / 1.15 | 489 / 1716 | 0.9522 ± 0.0010 | 0.0186 / 0.0162 | 0.4259 |
| x 150um / y 150um / alpha 4b / beta 5b | 128.6 ± 0.6 | 227.5 ± 1.5 | 1.586 [1.577, 1.595] | 1.243 [1.235, 1.250] | 1.574 [1.565, 1.582] | 1.242 [1.235, 1.250] | 5 | 1.08 / 1.15 | 490 / 1710 | 0.9523 ± 0.0009 | 0.0187 / 0.0163 | 0.4254 |
| x 150um / y 150um / alpha 4b / beta 6b | 128.7 ± 0.6 | 227.3 ± 1.5 | 1.587 [1.578, 1.596] | 1.241 [1.234, 1.249] | 1.575 [1.566, 1.583] | 1.241 [1.234, 1.249] | 6 | 1.08 / 1.15 | 490 / 1711 | 0.9521 ± 0.0009 | 0.0188 / 0.0164 | 0.4257 |
| x 150um / y 150um / alpha 4b / beta 7b | 128.7 ± 0.6 | 227.3 ± 1.5 | 1.588 [1.579, 1.596] | 1.241 [1.234, 1.249] | 1.576 [1.566, 1.584] | 1.241 [1.234, 1.249] | 7 | 1.08 / 1.15 | 490 / 1714 | 0.9522 ± 0.0009 | 0.0188 / 0.0164 | 0.4258 |
| x 150um / y 150um / alpha 4b / beta F | 128.8 ± 0.6 | 227.3 ± 1.5 | 1.589 [1.580, 1.597] | 1.241 [1.234, 1.249] | 1.577 [1.568, 1.585] | 1.241 [1.235, 1.249] | unquantized | 1.08 / 1.15 | 491 / 1711 | 0.9518 ± 0.0010 | 0.0189 / 0.0163 | 0.4260 |

### IAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 6 (median 6) | 8 (median 7) | 7 (median 6) | 8 (median 8) | 7 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| up from 4/4/4/4: x (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | 4 (median 2) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.134, upper 90 % bound 1.141) | more than 7 bits (ratio at 7 bits 1.399, upper 90 % bound 1.445) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.255, upper 90 % bound 1.303) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.156, upper 90 % bound 1.220) | 2 or fewer | more than 7 bits (ratio at 7 bits 1.368, upper 90 % bound 1.420) | more than 7 bits (ratio at 7 bits 1.084, upper 90 % bound 1.107) | not read: fewer than 1,000 tracks | 2 or fewer | more than 7 bits (ratio at 7 bits 1.214, upper 90 % bound 1.255) |
| bending-angle-only family, x = y (d0) (d0) | 6 (median 6) | 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 6 (median 6) | 8 (median 8) | 6 (median 6) | 8 (median 7) | 6 (median 6) | 8 (median 8) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 6) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 5 (median 5) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 6 (median 5) | 6 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- alpha, b/c daughters, pT >= 5 GeV: 5 bits worse than 4 by 0.009 (2.1 sd)
- alpha, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 5 bits worse than 4 by 0.004 (2.2 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-1.8, pT >= 5 GeV: 4 bits worse than 3 by 0.015 (2.1 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 5 bits worse than 4 by 0.012 (2.2 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT >= 5 GeV: 4 bits worse than 3 by 0.017 (2.1 sd)
- bending-angle-only family, beta (d0), prompt, |eta| 0-1.1, pT 2-5 GeV: 6 bits worse than 5 by 0.002 (2.0 sd)
- bending-angle-only family, beta (d0), prompt, |eta| 0-1.1, pT >= 5 GeV: 6 bits worse than 5 by 0.007 (2.1 sd)

### IAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 81.8 ± 0.4 | 184.1 ± 1.5 | 1.009 [1.006, 1.011] | 1.005 [1.002, 1.008] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 89.7 ± 0.4 | 188.8 ± 1.6 | 1.107 [1.102, 1.112] | 1.031 [1.026, 1.036] | 1.098 [1.094, 1.102] | 1.025 [1.022, 1.030] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 89.5 ± 0.5 | 187.9 ± 1.6 | 1.104 [1.099, 1.108] | 1.026 [1.022, 1.030] | 1.094 [1.090, 1.098] | 1.020 [1.017, 1.025] |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.018, 1.028] | 1.093 [1.089, 1.097] | 1.017 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.018, 1.027] | 1.094 [1.090, 1.098] | 1.017 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 89.5 ± 0.4 | 187.6 ± 1.6 | 1.104 [1.099, 1.108] | 1.024 [1.020, 1.029] | 1.095 [1.090, 1.098] | 1.019 [1.016, 1.024] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| x 150um / y 150um / alpha 0 / beta 4b | 129.3 ± 0.6 | 229.4 ± 1.7 | 1.596 [1.587, 1.604] | 1.252 [1.245, 1.261] | 1.582 [1.574, 1.589] | 1.246 [1.239, 1.254] |
| x 75um / y 75um / alpha 0 / beta 4b | 102.9 ± 0.5 | 198.0 ± 1.6 | 1.269 [1.263, 1.276] | 1.081 [1.076, 1.087] | 1.258 [1.252, 1.265] | 1.076 [1.071, 1.082] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 83.6 ± 0.4 | 184.7 ± 1.7 | 1.032 [1.028, 1.035] | 1.008 [1.003, 1.012] | 1.023 [1.019, 1.026] | 1.003 [0.999, 1.006] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 82.5 ± 0.5 | 183.9 ± 1.7 | 1.017 [1.014, 1.020] | 1.004 [1.000, 1.008] | 1.009 [1.006, 1.011] | 0.999 [0.996, 1.002] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 89.5 ± 0.4 | 188.9 ± 1.6 | 1.104 [1.099, 1.108] | 1.032 [1.027, 1.036] | 1.095 [1.090, 1.098] | 1.026 [1.022, 1.031] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 89.4 ± 0.4 | 187.8 ± 1.7 | 1.103 [1.098, 1.108] | 1.026 [1.022, 1.031] | 1.093 [1.090, 1.098] | 1.020 [1.017, 1.026] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 187.1 ± 1.5 | 1.104 [1.100, 1.109] | 1.022 [1.017, 1.026] | 1.095 [1.091, 1.099] | 1.016 [1.013, 1.021] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 89.3 ± 0.4 | 187.3 ± 1.6 | 1.102 [1.097, 1.107] | 1.023 [1.018, 1.028] | 1.093 [1.088, 1.097] | 1.017 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.018, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.019, 1.028] | 1.093 [1.089, 1.097] | 1.018 [1.014, 1.022] |
| bending-angle only 6/6/0/4, whole sensor | 129.3 ± 0.6 | 229.4 ± 1.7 | 1.596 [1.587, 1.604] | 1.252 [1.245, 1.261] | 1.582 [1.574, 1.589] | 1.246 [1.239, 1.254] |

### IAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 128.7 ± 0.6 | 227.6 ± 1.5 | 1.588 [1.580, 1.596] | 1.243 [1.236, 1.250] | 1.576 [1.567, 1.584] | 1.243 [1.236, 1.251] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 102.6 ± 0.5 | 197.2 ± 1.6 | 1.266 [1.260, 1.272] | 1.077 [1.071, 1.083] | 1.256 [1.250, 1.262] | 1.077 [1.071, 1.083] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 89.7 ± 0.4 | 187.9 ± 1.6 | 1.106 [1.102, 1.111] | 1.026 [1.022, 1.031] | 1.098 [1.093, 1.102] | 1.026 [1.022, 1.031] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 89.3 ± 0.4 | 198.7 ± 1.6 | 1.102 [1.098, 1.107] | 1.085 [1.079, 1.091] | 1.094 [1.090, 1.099] | 1.085 [1.079, 1.092] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 89.2 ± 0.4 | 229.8 ± 1.8 | 1.101 [1.096, 1.105] | 1.255 [1.247, 1.263] | 1.092 [1.087, 1.096] | 1.255 [1.248, 1.264] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 83.6 ± 0.4 | 231.1 ± 1.9 | 1.031 [1.027, 1.035] | 1.262 [1.254, 1.271] | 1.024 [1.020, 1.027] | 1.262 [1.254, 1.271] | 0.06 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 84.0 ± 0.5 | 198.8 ± 1.6 | 1.036 [1.032, 1.040] | 1.086 [1.080, 1.091] | 1.028 [1.024, 1.032] | 1.086 [1.080, 1.092] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 83.8 ± 0.4 | 188.5 ± 1.7 | 1.034 [1.030, 1.038] | 1.029 [1.025, 1.034] | 1.026 [1.022, 1.030] | 1.029 [1.025, 1.034] | 0.01 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 187.3 ± 1.6 | 1.103 [1.098, 1.107] | 1.023 [1.018, 1.028] | 1.094 [1.090, 1.099] | 1.023 [1.019, 1.028] | 0.00 / 0.02 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 84.2 ± 0.5 | 186.0 ± 1.6 | 1.039 [1.035, 1.043] | 1.016 [1.011, 1.019] | 1.031 [1.027, 1.035] | 1.016 [1.011, 1.019] | 0.00 / 0.81 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 83.1 ± 0.5 | 186.5 ± 1.5 | 1.026 [1.022, 1.029] | 1.018 [1.015, 1.022] | 1.018 [1.015, 1.021] | 1.018 [1.015, 1.022] | 0.93 / 0.17 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 129.0 ± 0.6 | 227.8 ± 1.5 | 1.591 [1.582, 1.600] | 1.244 [1.237, 1.252] | 1.579 [1.570, 1.587] | 1.244 [1.237, 1.252] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 102.7 ± 0.5 | 197.5 ± 1.6 | 1.267 [1.261, 1.273] | 1.078 [1.073, 1.084] | 1.257 [1.251, 1.264] | 1.078 [1.073, 1.085] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 188.8 ± 1.7 | 1.105 [1.100, 1.109] | 1.031 [1.026, 1.036] | 1.097 [1.092, 1.100] | 1.031 [1.026, 1.036] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 198.0 ± 1.7 | 1.104 [1.100, 1.109] | 1.081 [1.076, 1.088] | 1.096 [1.092, 1.100] | 1.081 [1.076, 1.088] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 89.3 ± 0.4 | 229.4 ± 1.8 | 1.102 [1.097, 1.106] | 1.253 [1.246, 1.261] | 1.094 [1.089, 1.097] | 1.253 [1.246, 1.262] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 83.9 ± 0.4 | 231.1 ± 2.0 | 1.035 [1.030, 1.038] | 1.262 [1.254, 1.270] | 1.027 [1.022, 1.030] | 1.262 [1.254, 1.271] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 84.1 ± 0.5 | 199.7 ± 1.6 | 1.038 [1.034, 1.042] | 1.090 [1.085, 1.097] | 1.030 [1.026, 1.034] | 1.090 [1.085, 1.097] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 84.1 ± 0.5 | 188.3 ± 1.7 | 1.038 [1.034, 1.041] | 1.028 [1.023, 1.033] | 1.030 [1.026, 1.033] | 1.028 [1.024, 1.033] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 89.5 ± 0.4 | 187.1 ± 1.5 | 1.104 [1.100, 1.109] | 1.022 [1.017, 1.026] | 1.096 [1.092, 1.100] | 1.022 [1.017, 1.026] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 84.3 ± 0.5 | 185.9 ± 1.6 | 1.040 [1.036, 1.044] | 1.015 [1.011, 1.018] | 1.032 [1.029, 1.036] | 1.015 [1.011, 1.019] | – |

### IAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 129.1 ± 0.6 | 1.002 [1.002, 1.003] | 228.4 ± 1.5 | 1.003 [1.003, 1.004] | 0.9498 (0.9522) |
| flagged angles unusable | 4/4/4/4, sub-area | 128.8 ± 0.6 | 1.000 [1.000, 1.001] | 227.2 ± 1.5 | 0.998 [0.998, 0.999] | 0.9528 (0.9522) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 128.7 ± 0.6 | 1.000 [0.999, 1.000] | 227.4 ± 1.5 | 0.999 [0.999, 1.000] | 0.9530 (0.9522) |
| cap of three chosen at random (the first scan's rule) | 4/4/4/4, sub-area | 128.8 ± 0.6 | 1.000 [1.000, 1.001] | 227.7 ± 1.5 | 1.001 [1.000, 1.001] | 0.9513 (0.9522) |
| one global angle range | 4/4/4/4, sub-area | 129.0 ± 0.6 | 1.002 [1.000, 1.003] | 227.8 ± 1.5 | 1.001 [0.999, 1.003] | 0.9516 (0.9522) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 1.001 [1.001, 1.001] | 187.7 ± 1.6 | 1.002 [1.001, 1.003] | 0.9440 (0.9448) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 89.5 ± 0.4 | 1.001 [1.001, 1.002] | 187.7 ± 1.6 | 1.002 [1.001, 1.003] | 0.9440 (0.9448) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 89.3 ± 0.4 | 0.999 [0.999, 1.000] | 187.2 ± 1.5 | 0.999 [0.999, 1.000] | 0.9456 (0.9448) |
| cap of three chosen at random (the first scan's rule) | bending-angle only 6/6/0/4, sub-area | 89.4 ± 0.4 | 1.001 [1.000, 1.001] | 187.4 ± 1.6 | 1.000 [1.000, 1.001] | 0.9439 (0.9448) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 89.5 ± 0.4 | 1.002 [1.001, 1.003] | 187.1 ± 1.5 | 0.999 [0.997, 1.000] | 0.9446 (0.9448) |
| all clusters sent (no cap of three per sub-area) | network, float | 81.6 ± 0.4 | 1.000 [0.999, 1.000] | 183.0 ± 1.6 | 0.999 [0.999, 1.000] | 0.9445 (0.9436) |
| cap of three chosen at random (the first scan's rule) | network, float | 81.7 ± 0.5 | 1.000 [1.000, 1.001] | 183.2 ± 1.6 | 1.000 [1.000, 1.001] | 0.9427 (0.9436) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 253.1 ± 1.0 | 1.000 [1.000, 1.000] | 399.6 ± 2.6 | 1.000 [0.999, 1.000] | 0.9468 (0.9461) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 81.7 ± 0.4 | 1.000 [0.999, 1.000] | 184.0 ± 1.5 | 0.999 [0.999, 1.000] | 0.9423 (0.9415) |
| no angles at all, float positions (F/F/0/0) | network, float | 82.3 ± 0.5 | 1.008 [1.005, 1.010] | 186.3 ± 1.6 | 1.017 [1.015, 1.022] | 0.9383 (0.9436) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 83.1 ± 0.5 | 1.010 [1.008, 1.012] | 186.5 ± 1.5 | 1.001 [0.998, 1.003] | 0.9386 (0.9383) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 82.7 ± 0.5 | 1.012 [1.011, 1.014] | 184.2 ± 1.7 | 1.006 [1.003, 1.009] | 0.9404 (0.9436) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 82.8 ± 0.5 | 1.013 [1.011, 1.015] | 185.2 ± 1.7 | 1.006 [1.003, 1.009] | 0.9382 (0.9415) |

### IAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 93.8 | 94.0 | -0.003 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 134.6 | 134.9 | -0.002 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 189.5 | 189.6 | -0.001 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.984 [0.979, 0.990] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.984 [0.979, 0.989] | |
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
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.996, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 61.9 | 61.9 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 106.4 | 106.3 | +0.002 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 149.4 | 148.9 | +0.003 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.998, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.995, 1.000] | |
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
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.002] | |

### IAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 69.3 (1.000 ± 0.000) | 33.1 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 34.9 (1.000 ± 0.000) | 45.9 (1.000 ± 0.000) | 83.7 (1.000 ± 0.000) | 1294.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 70.7 (1.020 ± 0.019) | 31.9 (0.963 ± 0.019) | 89.5 (1.005 ± 0.009) | 34.1 (0.976 ± 0.039) | 46.2 (1.008 ± 0.015) | 84.3 (1.006 ± 0.009) | 1295.2 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 70.7 (1.021 ± 0.012) | 33.5 (1.013 ± 0.010) | 88.1 (0.990 ± 0.009) | 35.2 (1.007 ± 0.023) | 46.5 (1.015 ± 0.009) | 83.4 (0.997 ± 0.008) | 1278.7 (0.988 ± 0.017) |
| network, float | 70.2 (1.012 ± 0.022) | 32.5 (0.982 ± 0.021) | 89.1 (1.000 ± 0.013) | 34.6 (0.992 ± 0.043) | 46.9 (1.022 ± 0.018) | 83.8 (1.000 ± 0.013) | 1273.0 (0.984 ± 0.023) |
| 4/4/4/4, sub-area | 112.9 (1.628 ± 0.070) | 79.6 (2.405 ± 0.076) | 134.5 (1.510 ± 0.044) | 86.8 (2.486 ± 0.164) | 92.3 (2.013 ± 0.055) | 129.1 (1.542 ± 0.042) | 1234.4 (0.954 ± 0.025) |
| 4/4/4/4, whole sensor | 234.7 (3.386 ± 0.158) | 176.8 (5.340 ± 0.194) | 274.8 (3.085 ± 0.092) | 201.4 (5.768 ± 0.454) | 201.2 (4.388 ± 0.137) | 264.1 (3.155 ± 0.096) | 1252.6 (0.968 ± 0.030) |
| bending-angle only 6/6/0/4, sub-area | 71.2 (1.027 ± 0.037) | 44.9 (1.356 ± 0.042) | 95.5 (1.073 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.5 (1.188 ± 0.034) | 90.1 (1.076 ± 0.021) | 1231.9 (0.952 ± 0.025) |
| bending-angle only 6/6/0/4, whole sensor | 112.3 (1.620 ± 0.070) | 78.9 (2.383 ± 0.074) | 134.3 (1.508 ± 0.043) | 86.8 (2.486 ± 0.162) | 92.3 (2.012 ± 0.056) | 128.6 (1.536 ± 0.041) | 1190.0 (0.920 ± 0.026) |
| bending-angle only, float (F/F/0/F) | 70.1 (1.011 ± 0.021) | 32.8 (0.989 ± 0.024) | 89.0 (1.000 ± 0.013) | 35.0 (1.002 ± 0.049) | 46.6 (1.016 ± 0.019) | 84.4 (1.008 ± 0.013) | 1222.6 (0.945 ± 0.025) |
| positions only, float (F/F/0/0) | 69.7 (1.006 ± 0.021) | 32.3 (0.975 ± 0.022) | 88.5 (0.994 ± 0.012) | 34.6 (0.990 ± 0.045) | 46.2 (1.007 ± 0.017) | 83.8 (1.001 ± 0.013) | 1254.6 (0.969 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 83.9 (1.210 ± 0.052) | 55.8 (1.684 ± 0.054) | 107.7 (1.209 ± 0.031) | 61.4 (1.759 ± 0.142) | 66.4 (1.448 ± 0.039) | 103.0 (1.230 ± 0.030) | 1242.3 (0.960 ± 0.024) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 72.1 (1.040 ± 0.038) | 44.9 (1.357 ± 0.043) | 96.4 (1.082 ± 0.022) | 47.8 (1.369 ± 0.118) | 55.1 (1.202 ± 0.034) | 90.6 (1.082 ± 0.022) | 1282.8 (0.991 ± 0.022) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 71.5 (1.031 ± 0.040) | 44.3 (1.337 ± 0.044) | 96.0 (1.078 ± 0.025) | 47.5 (1.359 ± 0.112) | 54.3 (1.185 ± 0.033) | 89.9 (1.074 ± 0.021) | 1219.8 (0.943 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 73.1 (1.054 ± 0.039) | 44.7 (1.350 ± 0.043) | 97.5 (1.095 ± 0.022) | 47.0 (1.345 ± 0.106) | 54.7 (1.192 ± 0.032) | 91.4 (1.092 ± 0.022) | 1277.7 (0.987 ± 0.025) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 70.0 (1.010 ± 0.029) | 38.8 (1.172 ± 0.034) | 92.3 (1.037 ± 0.021) | 38.7 (1.109 ± 0.076) | 49.8 (1.086 ± 0.024) | 87.2 (1.041 ± 0.018) | 1231.9 (0.952 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 69.8 (1.008 ± 0.030) | 38.0 (1.148 ± 0.035) | 91.3 (1.026 ± 0.021) | 40.0 (1.144 ± 0.078) | 50.1 (1.093 ± 0.024) | 86.9 (1.037 ± 0.017) | 1273.9 (0.984 ± 0.021) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 69.5 (1.003 ± 0.029) | 39.0 (1.177 ± 0.036) | 90.9 (1.021 ± 0.021) | 39.0 (1.116 ± 0.085) | 50.1 (1.092 ± 0.023) | 86.6 (1.035 ± 0.018) | 1211.1 (0.936 ± 0.024) |
| bending-angle only 6/6/0/4, sub-area | 71.2 (1.027 ± 0.037) | 44.9 (1.356 ± 0.042) | 95.5 (1.073 ± 0.022) | 46.4 (1.328 ± 0.117) | 54.5 (1.188 ± 0.034) | 90.1 (1.076 ± 0.021) | 1231.9 (0.952 ± 0.025) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 69.8 (1.007 ± 0.031) | 38.4 (1.161 ± 0.032) | 90.9 (1.020 ± 0.022) | 39.0 (1.117 ± 0.082) | 50.1 (1.092 ± 0.023) | 86.9 (1.037 ± 0.016) | 1260.9 (0.974 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 71.9 (1.037 ± 0.026) | 34.0 (1.026 ± 0.027) | 89.4 (1.004 ± 0.014) | 34.6 (0.991 ± 0.060) | 47.8 (1.042 ± 0.020) | 84.0 (1.003 ± 0.017) | 1252.8 (0.968 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 70.2 (1.013 ± 0.022) | 32.4 (0.979 ± 0.021) | 89.1 (1.000 ± 0.013) | 34.3 (0.981 ± 0.042) | 46.7 (1.019 ± 0.017) | 83.8 (1.000 ± 0.013) | 1273.0 (0.984 ± 0.023) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 112.7 (1.626 ± 0.069) | 78.9 (2.383 ± 0.075) | 134.5 (1.510 ± 0.043) | 86.4 (2.473 ± 0.165) | 91.7 (1.999 ± 0.055) | 129.1 (1.542 ± 0.042) | 1236.6 (0.956 ± 0.025) |

### IAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 121.8 (1.000 ± 0.000) | 69.9 (1.000 ± 0.000) | 192.3 (1.000 ± 0.000) | 64.3 (1.000 ± 0.000) | 89.0 (1.000 ± 0.000) | 176.1 (1.000 ± 0.000) | 3509.0 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 120.3 (0.988 ± 0.016) | 69.5 (0.994 ± 0.013) | 192.6 (1.002 ± 0.010) | 65.6 (1.021 ± 0.034) | 89.6 (1.008 ± 0.010) | 179.7 (1.020 ± 0.011) | 3507.7 (1.000 ± 0.004) |
| unquantized, no cluster limit, new angle table | 124.4 (1.022 ± 0.014) | 70.3 (1.005 ± 0.008) | 192.4 (1.001 ± 0.015) | 64.1 (0.998 ± 0.026) | 89.5 (1.006 ± 0.008) | 177.7 (1.009 ± 0.015) | 3531.2 (1.006 ± 0.016) |
| network, float | 119.3 (0.980 ± 0.023) | 70.5 (1.008 ± 0.016) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.037) | 89.4 (1.004 ± 0.013) | 180.0 (1.022 ± 0.020) | 3435.1 (0.979 ± 0.022) |
| 4/4/4/4, sub-area | 173.6 (1.426 ± 0.063) | 123.1 (1.760 ± 0.061) | 234.8 (1.221 ± 0.045) | 124.5 (1.937 ± 0.164) | 138.3 (1.555 ± 0.045) | 221.8 (1.260 ± 0.044) | 3391.4 (0.966 ± 0.022) |
| 4/4/4/4, whole sensor | 318.6 (2.617 ± 0.130) | 278.5 (3.981 ± 0.130) | 417.5 (2.172 ± 0.089) | 264.3 (4.112 ± 0.370) | 292.8 (3.290 ± 0.107) | 398.6 (2.264 ± 0.085) | 3534.3 (1.007 ± 0.030) |
| bending-angle only 6/6/0/4, sub-area | 128.7 (1.057 ± 0.032) | 77.4 (1.106 ± 0.029) | 197.5 (1.027 ± 0.026) | 68.8 (1.070 ± 0.069) | 95.6 (1.074 ± 0.023) | 179.9 (1.022 ± 0.026) | 3279.4 (0.935 ± 0.024) |
| bending-angle only 6/6/0/4, whole sensor | 174.7 (1.435 ± 0.062) | 124.7 (1.783 ± 0.062) | 234.3 (1.219 ± 0.045) | 123.6 (1.923 ± 0.162) | 140.6 (1.581 ± 0.046) | 220.7 (1.254 ± 0.045) | 3235.5 (0.922 ± 0.023) |
| bending-angle only, float (F/F/0/F) | 119.1 (0.978 ± 0.021) | 70.8 (1.013 ± 0.016) | 195.1 (1.015 ± 0.020) | 63.6 (0.989 ± 0.038) | 89.6 (1.007 ± 0.013) | 180.9 (1.027 ± 0.020) | 3332.0 (0.950 ± 0.024) |
| positions only, float (F/F/0/0) | 121.3 (0.996 ± 0.021) | 71.0 (1.015 ± 0.018) | 191.4 (0.995 ± 0.018) | 65.6 (1.021 ± 0.042) | 90.7 (1.019 ± 0.014) | 178.5 (1.014 ± 0.018) | 3345.8 (0.953 ± 0.022) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 144.6 (1.187 ± 0.045) | 91.5 (1.309 ± 0.041) | 221.9 (1.154 ± 0.038) | 86.8 (1.350 ± 0.104) | 110.6 (1.243 ± 0.032) | 198.2 (1.125 ± 0.037) | 3466.2 (0.988 ± 0.023) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 129.9 (1.067 ± 0.033) | 76.7 (1.096 ± 0.031) | 197.4 (1.027 ± 0.026) | 69.1 (1.075 ± 0.071) | 95.7 (1.075 ± 0.023) | 179.9 (1.022 ± 0.027) | 3354.8 (0.956 ± 0.024) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 140.2 (1.152 ± 0.038) | 92.1 (1.317 ± 0.043) | 215.6 (1.122 ± 0.038) | 86.9 (1.353 ± 0.103) | 110.5 (1.242 ± 0.031) | 195.5 (1.110 ± 0.035) | 3370.7 (0.961 ± 0.024) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 175.4 (1.441 ± 0.062) | 122.3 (1.749 ± 0.059) | 234.1 (1.217 ± 0.045) | 121.8 (1.895 ± 0.151) | 139.1 (1.563 ± 0.045) | 217.9 (1.238 ± 0.043) | 3387.7 (0.965 ± 0.023) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 177.0 (1.454 ± 0.065) | 122.9 (1.758 ± 0.061) | 236.3 (1.229 ± 0.044) | 122.2 (1.901 ± 0.168) | 139.9 (1.572 ± 0.046) | 218.2 (1.239 ± 0.041) | 3301.0 (0.941 ± 0.023) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 140.2 (1.151 ± 0.039) | 92.8 (1.327 ± 0.042) | 213.3 (1.109 ± 0.034) | 87.0 (1.353 ± 0.105) | 111.1 (1.249 ± 0.032) | 197.7 (1.123 ± 0.031) | 3347.1 (0.954 ± 0.024) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 129.2 (1.061 ± 0.034) | 77.8 (1.112 ± 0.028) | 197.3 (1.026 ± 0.025) | 69.2 (1.076 ± 0.078) | 97.0 (1.090 ± 0.022) | 182.8 (1.038 ± 0.025) | 3321.2 (0.946 ± 0.026) |
| bending-angle only 6/6/0/4, sub-area | 128.7 (1.057 ± 0.032) | 77.4 (1.106 ± 0.029) | 197.5 (1.027 ± 0.026) | 68.8 (1.070 ± 0.069) | 95.6 (1.074 ± 0.023) | 179.9 (1.022 ± 0.026) | 3279.4 (0.935 ± 0.024) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 128.1 (1.052 ± 0.028) | 73.1 (1.046 ± 0.023) | 193.4 (1.006 ± 0.022) | 68.0 (1.059 ± 0.061) | 93.6 (1.052 ± 0.019) | 179.1 (1.017 ± 0.025) | 3363.4 (0.958 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 124.0 (1.018 ± 0.023) | 71.5 (1.022 ± 0.020) | 190.7 (0.992 ± 0.020) | 70.4 (1.095 ± 0.057) | 90.4 (1.016 ± 0.015) | 175.2 (0.995 ± 0.018) | 3329.3 (0.949 ± 0.022) |
| x F / y F / alpha F / beta F, all clusters sent | 119.1 (0.978 ± 0.022) | 69.6 (0.995 ± 0.015) | 194.9 (1.014 ± 0.020) | 64.3 (1.000 ± 0.038) | 88.7 (0.997 ± 0.012) | 180.0 (1.022 ± 0.020) | 3420.5 (0.975 ± 0.022) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 173.1 (1.422 ± 0.063) | 122.1 (1.745 ± 0.060) | 234.7 (1.221 ± 0.045) | 124.5 (1.937 ± 0.161) | 137.4 (1.545 ± 0.046) | 221.7 (1.259 ± 0.044) | 3381.3 (0.964 ± 0.022) |

### IAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three of highest pT from the bending angle. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 33.1 (1.000 [1.000, 1.000]; forced 1.000) | 69.3 (1.000 [1.000, 1.000]; forced 1.000) | 81.0 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 31.9 (0.963 [0.951, 0.989]; forced 0.982) | 70.7 (1.020 [0.999, 1.036]; forced 1.027) | 81.6 (1.007 [1.005, 1.008]; forced 1.009) |
| unquantized, no cluster limit, new angle table | 33.5 (1.013 [1.006, 1.027]; forced 0.999) | 70.7 (1.021 [1.001, 1.025]; forced 0.997) | 81.5 (1.006 [1.004, 1.008]; forced 1.000) |
| network, float | 32.5 (0.982 [0.967, 1.008]; forced 0.983) | 70.2 (1.012 [0.986, 1.028]; forced 1.031) | 81.7 (1.008 [1.005, 1.010]; forced 1.009) |
| x F / y F / alpha F / beta F, cap of three chosen at random | 32.7 (0.987 [0.974, 1.017]; forced 0.983) | 71.0 (1.024 [0.998, 1.043]; forced 1.031) | 81.7 (1.008 [1.005, 1.011]; forced 1.009) |
| x F / y F / alpha F / beta F, all clusters sent | 32.4 (0.979 [0.964, 1.004]; forced 0.983) | 70.2 (1.013 [0.986, 1.028]; forced 1.031) | 81.6 (1.007 [1.005, 1.010]; forced 1.009) |
| bending-angle only, float (F/F/0/F) | 32.8 (0.989 [0.974, 1.021]; forced 0.983) | 70.1 (1.011 [0.982, 1.022]; forced 1.031) | 81.8 (1.009 [1.006, 1.011]; forced 1.009) |
| x F / y F / alpha 0 / beta F, all clusters sent | 32.8 (0.989 [0.972, 1.021]; forced 0.983) | 70.1 (1.012 [0.983, 1.023]; forced 1.031) | 81.7 (1.008 [1.006, 1.011]; forced 1.009) |
| 4/4/4/4, sub-area | 79.6 (2.405 [2.350, 2.503]; forced 2.368) | 112.9 (1.628 [1.568, 1.709]; forced 1.600) | 128.7 (1.588 [1.580, 1.596]; forced 1.588) |
| 4/4/4/4 (x 150 µm, y 150 µm), cap of three chosen at random | 78.9 (2.383 [2.332, 2.483]; forced 2.368) | 113.6 (1.640 [1.574, 1.712]; forced 1.600) | 128.8 (1.589 [1.580, 1.597]; forced 1.588) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 78.9 (2.383 [2.334, 2.482]; forced 2.368) | 112.7 (1.626 [1.565, 1.703]; forced 1.600) | 128.7 (1.588 [1.579, 1.596]; forced 1.588) |
| bending-angle only 6/6/0/4, sub-area | 44.9 (1.356 [1.319, 1.403]; forced 1.351) | 71.2 (1.027 [0.996, 1.068]; forced 1.050) | 89.4 (1.103 [1.098, 1.107]; forced 1.108) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), cap of three chosen at random | 44.8 (1.353 [1.316, 1.398]; forced 1.351) | 72.0 (1.039 [1.007, 1.080]; forced 1.050) | 89.4 (1.103 [1.098, 1.108]; forced 1.108) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 44.8 (1.353 [1.314, 1.398]; forced 1.351) | 71.2 (1.027 [0.995, 1.068]; forced 1.050) | 89.3 (1.102 [1.097, 1.107]; forced 1.108) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.997 [0.994, 1.001] (-0.6 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 1.001 [1.000, 1.004] (+0.1 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 1.000 [0.999, 1.000] (-1.8 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.006 [1.002, 1.016] (+0.7 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.012 [1.005, 1.024] (+1.2 sd)
- network, float, cap at random ÷ this scan's cap, prompt, all: 1.000 [1.000, 1.001] (+1.4 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 1.000 [0.994, 1.001] (-0.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 1.001 [1.000, 1.004] (+0.3 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 1.000 [0.999, 1.000] (-1.1 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.991 [0.987, 0.997] (-1.7 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.998 [0.996, 1.000] (-0.5 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 1.000 [0.999, 1.000] (-0.9 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 0.991 [0.986, 0.998] (-1.5 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.007 [1.000, 1.007] (+1.4 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.000 [1.000, 1.001] (+1.2 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.998 [0.992, 1.000] (-0.5 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 1.000 [0.999, 1.003] (+0.0 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.999 [0.999, 1.000] (-2.1 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 0.998 [0.992, 1.000] (-0.4 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.012 [1.003, 1.021] (+1.3 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.001 [1.000, 1.001] (+1.7 sd)

### IAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7069 (+0.0000 ± 0.0000) | 0.7953 (+0.0000 ± 0.0000) | 0.5685 (+0.0000 ± 0.0000) | 0.6936 (+0.0000 ± 0.0000) | 0.2514 ± 0.0017 |
| unquantized, no cluster limit, size-blind | 0.7052 (-0.0017 ± 0.0011) | 0.7923 (-0.0031 ± 0.0019) | 0.5666 (-0.0018 ± 0.0017) | 0.6888 (-0.0048 ± 0.0029) | 0.2542 ± 0.0017 |
| unquantized, no cluster limit, new angle table | 0.7058 (-0.0011 ± 0.0007) | 0.7937 (-0.0017 ± 0.0008) | 0.5673 (-0.0011 ± 0.0010) | 0.6913 (-0.0022 ± 0.0011) | 0.2539 ± 0.0017 |
| network, float | 0.7059 (-0.0010 ± 0.0016) | 0.7911 (-0.0043 ± 0.0022) | 0.5684 (-0.0001 ± 0.0024) | 0.6877 (-0.0059 ± 0.0034) | 0.2551 ± 0.0017 |
| 4/4/4/4, sub-area | 0.6609 (-0.0460 ± 0.0043) | 0.7215 (-0.0738 ± 0.0050) | 0.5120 (-0.0565 ± 0.0064) | 0.5949 (-0.0986 ± 0.0074) | 0.4259 ± 0.0020 |
| 4/4/4/4, whole sensor | 0.5791 (-0.1278 ± 0.0055) | 0.6407 (-0.1547 ± 0.0061) | 0.4457 (-0.1227 ± 0.0076) | 0.5185 (-0.1750 ± 0.0088) | 0.6861 ± 0.0018 |
| bending-angle only 6/6/0/4, sub-area | 0.7027 (-0.0042 ± 0.0029) | 0.7733 (-0.0221 ± 0.0038) | 0.5663 (-0.0022 ± 0.0045) | 0.6642 (-0.0294 ± 0.0057) | 0.2804 ± 0.0017 |
| bending-angle only 6/6/0/4, whole sensor | 0.6600 (-0.0469 ± 0.0042) | 0.7206 (-0.0747 ± 0.0050) | 0.5119 (-0.0566 ± 0.0064) | 0.5947 (-0.0989 ± 0.0074) | 0.4278 ± 0.0020 |
| bending-angle only, float (F/F/0/F) | 0.7047 (-0.0022 ± 0.0015) | 0.7908 (-0.0045 ± 0.0022) | 0.5676 (-0.0008 ± 0.0023) | 0.6878 (-0.0058 ± 0.0033) | 0.2559 ± 0.0017 |
| positions only, float (F/F/0/0) | 0.7019 (-0.0050 ± 0.0015) | 0.7882 (-0.0071 ± 0.0022) | 0.5645 (-0.0040 ± 0.0022) | 0.6845 (-0.0090 ± 0.0033) | 0.2579 ± 0.0018 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.6853 (-0.0216 ± 0.0033) | 0.7483 (-0.0471 ± 0.0040) | 0.5393 (-0.0291 ± 0.0051) | 0.6269 (-0.0666 ± 0.0061) | 0.3302 ± 0.0019 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7008 (-0.0061 ± 0.0028) | 0.7717 (-0.0236 ± 0.0037) | 0.5636 (-0.0048 ± 0.0043) | 0.6625 (-0.0310 ± 0.0056) | 0.2816 ± 0.0018 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7009 (-0.0060 ± 0.0029) | 0.7719 (-0.0234 ± 0.0038) | 0.5630 (-0.0054 ± 0.0045) | 0.6622 (-0.0313 ± 0.0057) | 0.2810 ± 0.0017 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7043 (-0.0026 ± 0.0028) | 0.7752 (-0.0202 ± 0.0036) | 0.5673 (-0.0011 ± 0.0044) | 0.6662 (-0.0273 ± 0.0056) | 0.2799 ± 0.0018 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7061 (-0.0008 ± 0.0022) | 0.7843 (-0.0110 ± 0.0031) | 0.5699 (+0.0015 ± 0.0033) | 0.6794 (-0.0141 ± 0.0047) | 0.2618 ± 0.0017 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7037 (-0.0032 ± 0.0021) | 0.7820 (-0.0134 ± 0.0030) | 0.5668 (-0.0016 ± 0.0033) | 0.6764 (-0.0171 ± 0.0046) | 0.2630 ± 0.0017 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7044 (-0.0026 ± 0.0022) | 0.7828 (-0.0126 ± 0.0030) | 0.5677 (-0.0007 ± 0.0034) | 0.6770 (-0.0166 ± 0.0046) | 0.2625 ± 0.0017 |
| bending-angle only 6/6/0/4, sub-area | 0.7027 (-0.0042 ± 0.0029) | 0.7733 (-0.0221 ± 0.0038) | 0.5663 (-0.0022 ± 0.0045) | 0.6642 (-0.0294 ± 0.0057) | 0.2804 ± 0.0017 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7043 (-0.0026 ± 0.0022) | 0.7826 (-0.0128 ± 0.0030) | 0.5683 (-0.0002 ± 0.0033) | 0.6769 (-0.0167 ± 0.0046) | 0.2641 ± 0.0017 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7025 (-0.0044 ± 0.0017) | 0.7859 (-0.0094 ± 0.0025) | 0.5659 (-0.0026 ± 0.0026) | 0.6817 (-0.0118 ± 0.0038) | 0.2606 ± 0.0018 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7058 (-0.0011 ± 0.0015) | 0.7923 (-0.0030 ± 0.0021) | 0.5681 (-0.0004 ± 0.0024) | 0.6893 (-0.0042 ± 0.0032) | 0.2549 ± 0.0017 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.6601 (-0.0468 ± 0.0043) | 0.7211 (-0.0743 ± 0.0050) | 0.5105 (-0.0580 ± 0.0065) | 0.5938 (-0.0997 ± 0.0075) | 0.4257 ± 0.0020 |

### IAAA: flags outside the fixed points

A quantization scenario better than its float anchor by more than its band and 2 sd; correct-hit pull RMS outside 1 ± 0.15 (all surfaces); d0 or z0 pull RMS outside 1 ± 0.15 and more than 0.03 further from 1 than its float anchor (whose own pulls are outside, like those of "unquantized, no cluster limit").

- x F / y F / alpha 4b / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.997, 0.999], 2.2 sd)
- x F / y 9.375um / alpha F / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.999], 2.2 sd)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.17 outside 1 ± 0.15 and further out than its float anchor (1.14)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.28 outside 1 ± 0.15 and further out than its float anchor (1.19)
- x F / y 37.5um / alpha F / beta F, Gaussian noise in place of quantization: z0 better than "network, float" by more than its band (ratio 0.995 [0.994, 0.998], 2.1 sd)

