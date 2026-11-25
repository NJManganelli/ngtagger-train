## AAAI: scans, allocations, controls

Run 2026-11-17 21:21 CST. Quantization scenarios analysed: 114 of 114 (complete on all five scan files). Prompt tracks unless stated: n = 73,135. Widths = 68 % of |delivered − true| about zero in µm ± bootstrap sd; ratios with 68 % paired bootstrap bands. In-sample; the angles are placeholders.

### AAAI: scan of y, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y 600um / alpha F / beta F | 175.6 ± 0.7 | 103.5 ± 0.8 | 5.070 [5.041, 5.101] | 1.256 [1.248, 1.264] | 4.920 [4.896, 4.946] | 1.223 [1.216, 1.233] | 600 / 2 / 4 | 1.24 / 1.19 | 518 / 1253 | 0.9163 ± 0.0012 | 0.0374 / 0.0283 | 0.5589 |
| x F / y 300um / alpha F / beta F | 116.2 ± 0.5 | 92.7 ± 0.7 | 3.355 [3.337, 3.374] | 1.125 [1.118, 1.130] | 3.256 [3.240, 3.273] | 1.095 [1.089, 1.102] | 300 / 3 / 5 | 1.18 / 1.18 | 412 / 1221 | 0.9184 ± 0.0012 | 0.0290 / 0.0232 | 0.3876 |
| x F / y 150um / alpha F / beta F | 78.8 ± 0.3 | 87.3 ± 0.7 | 2.275 [2.261, 2.286] | 1.059 [1.053, 1.064] | 2.208 [2.195, 2.218] | 1.031 [1.026, 1.037] | 150 / 4 / 6 | 1.15 / 1.18 | 402 / 1334 | 0.9168 ± 0.0012 | 0.0254 / 0.0211 | 0.2193 |
| x F / y 75um / alpha F / beta F | 55.7 ± 0.2 | 84.9 ± 0.7 | 1.609 [1.600, 1.616] | 1.030 [1.024, 1.035] | 1.561 [1.553, 1.567] | 1.003 [0.999, 1.008] | 75 / 5 / 7 | 1.17 / 1.20 | 426 / 1385 | 0.9142 ± 0.0012 | 0.0233 / 0.0200 | 0.1303 |
| x F / y 37.5um / alpha F / beta F | 43.7 ± 0.2 | 84.8 ± 0.6 | 1.261 [1.255, 1.267] | 1.030 [1.025, 1.033] | 1.224 [1.218, 1.229] | 1.002 [1.000, 1.006] | 37.5 / 6 / 8 | 1.19 / 1.21 | 452 / 1428 | 0.9108 ± 0.0013 | 0.0232 / 0.0198 | 0.1062 |
| x F / y 18.75um / alpha F / beta F | 37.9 ± 0.2 | 84.8 ± 0.7 | 1.093 [1.089, 1.097] | 1.029 [1.024, 1.033] | 1.061 [1.057, 1.064] | 1.002 [1.000, 1.005] | 18.8 / 7 / 9 | 1.20 / 1.22 | 456 / 1445 | 0.9084 ± 0.0013 | 0.0229 / 0.0197 | 0.1017 |
| x F / y 9.375um / alpha F / beta F | 36.3 ± 0.2 | 84.5 ± 0.7 | 1.048 [1.045, 1.052] | 1.025 [1.021, 1.029] | 1.017 [1.015, 1.020] | 0.998 [0.997, 1.001] | 9.38 / 8 / 10 | 1.21 / 1.22 | 464 / 1462 | 0.9071 ± 0.0013 | 0.0231 / 0.0197 | 0.1003 |
| x F / y 4.6875um / alpha F / beta F | 35.8 ± 0.2 | 84.5 ± 0.7 | 1.035 [1.032, 1.038] | 1.026 [1.022, 1.030] | 1.004 [1.002, 1.006] | 0.999 [0.998, 1.001] | 4.69 / 9 / 11 | 1.22 / 1.22 | 464 / 1450 | 0.9069 ± 0.0013 | 0.0231 / 0.0196 | 0.1002 |
| x F / y 2.34375um / alpha F / beta F | 35.8 ± 0.2 | 84.6 ± 0.7 | 1.033 [1.030, 1.036] | 1.026 [1.022, 1.029] | 1.003 [1.001, 1.004] | 0.999 [0.998, 1.000] | 2.34 / 10 / 12 | 1.22 / 1.22 | 464 / 1458 | 0.9068 ± 0.0013 | 0.0231 / 0.0197 | 0.1006 |

### AAAI: scan of y, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 600um / alpha 4b / beta 4b | 179.0 ± 0.7 | 132.5 ± 0.8 | 5.169 [5.142, 5.201] | 1.607 [1.596, 1.619] | 5.017 [4.991, 5.044] | 1.565 [1.554, 1.577] | 600 / 2 / 4 | 1.18 / 1.17 | 506 / 1285 | 0.9189 ± 0.0012 | 0.0460 / 0.0330 | 0.5699 |
| x 150um / y 300um / alpha 4b / beta 4b | 116.7 ± 0.4 | 124.3 ± 0.7 | 3.370 [3.352, 3.388] | 1.508 [1.498, 1.519] | 3.270 [3.255, 3.286] | 1.468 [1.460, 1.480] | 300 / 3 / 5 | 1.15 / 1.16 | 401 / 1230 | 0.9226 ± 0.0012 | 0.0347 / 0.0263 | 0.3905 |
| 4/4/4/4, sub-area | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 150 / 4 / 6 | 1.14 / 1.16 | 359 / 1273 | 0.9226 ± 0.0012 | 0.0289 / 0.0228 | 0.2167 |
| x 150um / y 75um / alpha 4b / beta 4b | 55.3 ± 0.3 | 120.3 ± 0.6 | 1.596 [1.587, 1.604] | 1.460 [1.450, 1.470] | 1.549 [1.541, 1.556] | 1.421 [1.412, 1.432] | 75 / 5 / 7 | 1.16 / 1.17 | 404 / 1350 | 0.9200 ± 0.0012 | 0.0260 / 0.0215 | 0.1279 |
| x 150um / y 37.5um / alpha 4b / beta 4b | 43.3 ± 0.2 | 119.7 ± 0.6 | 1.252 [1.246, 1.257] | 1.453 [1.443, 1.462] | 1.215 [1.209, 1.219] | 1.414 [1.405, 1.425] | 37.5 / 6 / 8 | 1.18 / 1.17 | 429 / 1376 | 0.9173 ± 0.0013 | 0.0255 / 0.0212 | 0.1039 |
| x 150um / y 18.75um / alpha 4b / beta 4b | 37.5 ± 0.2 | 119.8 ± 0.6 | 1.084 [1.079, 1.088] | 1.453 [1.443, 1.463] | 1.052 [1.047, 1.055] | 1.415 [1.406, 1.426] | 18.8 / 7 / 9 | 1.20 / 1.17 | 429 / 1395 | 0.9155 ± 0.0013 | 0.0248 / 0.0208 | 0.0988 |
| x 150um / y 9.375um / alpha 4b / beta 4b | 36.0 ± 0.2 | 119.8 ± 0.6 | 1.038 [1.035, 1.042] | 1.454 [1.444, 1.463] | 1.008 [1.005, 1.010] | 1.416 [1.407, 1.426] | 9.38 / 8 / 10 | 1.21 / 1.17 | 436 / 1400 | 0.9145 ± 0.0013 | 0.0249 / 0.0209 | 0.0978 |
| x 150um / y 4.6875um / alpha 4b / beta 4b | 35.5 ± 0.2 | 119.9 ± 0.6 | 1.024 [1.022, 1.028] | 1.455 [1.445, 1.465] | 0.994 [0.992, 0.997] | 1.417 [1.408, 1.428] | 4.69 / 9 / 11 | 1.21 / 1.17 | 435 / 1402 | 0.9140 ± 0.0013 | 0.0249 / 0.0209 | 0.0975 |
| x 150um / y 2.34375um / alpha 4b / beta 4b | 35.5 ± 0.2 | 119.8 ± 0.6 | 1.025 [1.022, 1.028] | 1.453 [1.443, 1.463] | 0.995 [0.993, 0.997] | 1.415 [1.406, 1.426] | 2.34 / 10 / 12 | 1.22 / 1.17 | 434 / 1406 | 0.9140 ± 0.0013 | 0.0249 / 0.0209 | 0.0976 |

### AAAI: scan of x, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y F / alpha F / beta F | 35.5 ± 0.2 | 245.2 ± 1.1 | 1.026 [1.023, 1.028] | 2.976 [2.952, 2.998] | 0.995 [0.993, 0.997] | 2.897 [2.877, 2.923] | 600 / 2 / 4 | 1.22 / 1.12 | 417 / 1457 | 0.9151 ± 0.0013 | 0.0292 / 0.0241 | 0.0972 |
| x 300um / y F / alpha F / beta F | 35.4 ± 0.2 | 164.9 ± 0.8 | 1.021 [1.019, 1.024] | 2.001 [1.986, 2.015] | 0.991 [0.989, 0.993] | 1.948 [1.935, 1.964] | 300 / 3 / 5 | 1.22 / 1.14 | 431 / 1392 | 0.9152 ± 0.0013 | 0.0254 / 0.0215 | 0.0974 |
| x 150um / y F / alpha F / beta F | 35.4 ± 0.2 | 119.8 ± 0.6 | 1.022 [1.019, 1.025] | 1.454 [1.443, 1.463] | 0.992 [0.990, 0.993] | 1.416 [1.406, 1.426] | 150 / 4 / 6 | 1.22 / 1.17 | 446 / 1390 | 0.9133 ± 0.0013 | 0.0237 / 0.0204 | 0.0976 |
| x 75um / y F / alpha F / beta F | 35.5 ± 0.2 | 96.2 ± 0.7 | 1.025 [1.023, 1.028] | 1.167 [1.161, 1.174] | 0.995 [0.994, 0.996] | 1.137 [1.131, 1.144] | 75 / 5 / 7 | 1.22 / 1.19 | 451 / 1406 | 0.9110 ± 0.0013 | 0.0228 / 0.0198 | 0.0986 |
| x 37.5um / y F / alpha F / beta F | 35.6 ± 0.2 | 88.0 ± 0.6 | 1.029 [1.026, 1.031] | 1.068 [1.062, 1.072] | 0.998 [0.997, 0.999] | 1.040 [1.036, 1.044] | 37.5 / 6 / 8 | 1.22 / 1.21 | 461 / 1440 | 0.9085 ± 0.0013 | 0.0230 / 0.0197 | 0.0997 |
| x 18.75um / y F / alpha F / beta F | 35.7 ± 0.2 | 85.4 ± 0.7 | 1.030 [1.027, 1.032] | 1.036 [1.032, 1.040] | 0.999 [0.998, 1.000] | 1.009 [1.006, 1.012] | 18.8 / 7 / 9 | 1.22 / 1.22 | 464 / 1458 | 0.9074 ± 0.0013 | 0.0230 / 0.0197 | 0.1003 |
| x 9.375um / y F / alpha F / beta F | 35.7 ± 0.2 | 84.9 ± 0.7 | 1.030 [1.027, 1.032] | 1.030 [1.026, 1.034] | 0.999 [0.998, 1.000] | 1.003 [1.001, 1.006] | 9.38 / 8 / 10 | 1.22 / 1.22 | 464 / 1455 | 0.9070 ± 0.0013 | 0.0230 / 0.0197 | 0.1003 |

### AAAI: scan of x, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y 150um / alpha 4b / beta 4b | 79.0 ± 0.3 | 246.5 ± 1.1 | 2.280 [2.269, 2.292] | 2.992 [2.969, 3.014] | 2.213 [2.202, 2.223] | 2.913 [2.891, 2.940] | 600 / 2 / 4 | 1.14 / 1.13 | 359 / 1364 | 0.9212 ± 0.0012 | 0.0404 / 0.0299 | 0.2184 |
| x 300um / y 150um / alpha 4b / beta 4b | 78.6 ± 0.3 | 166.5 ± 0.8 | 2.270 [2.259, 2.282] | 2.020 [2.004, 2.035] | 2.204 [2.193, 2.214] | 1.967 [1.953, 1.982] | 300 / 3 / 5 | 1.14 / 1.14 | 361 / 1281 | 0.9231 ± 0.0012 | 0.0328 / 0.0252 | 0.2171 |
| 4/4/4/4, sub-area | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 150 / 4 / 6 | 1.14 / 1.16 | 359 / 1273 | 0.9226 ± 0.0012 | 0.0289 / 0.0228 | 0.2167 |
| x 75um / y 150um / alpha 4b / beta 4b | 78.6 ± 0.3 | 97.9 ± 0.7 | 2.269 [2.258, 2.281] | 1.188 [1.181, 1.195] | 2.202 [2.192, 2.212] | 1.157 [1.151, 1.164] | 75 / 5 / 7 | 1.14 / 1.17 | 374 / 1314 | 0.9203 ± 0.0012 | 0.0273 / 0.0219 | 0.2177 |
| x 37.5um / y 150um / alpha 4b / beta 4b | 78.7 ± 0.3 | 90.3 ± 0.7 | 2.273 [2.261, 2.284] | 1.096 [1.089, 1.101] | 2.206 [2.195, 2.216] | 1.067 [1.062, 1.073] | 37.5 / 6 / 8 | 1.15 / 1.18 | 388 / 1323 | 0.9184 ± 0.0012 | 0.0269 / 0.0216 | 0.2179 |
| x 18.75um / y 150um / alpha 4b / beta 4b | 78.8 ± 0.3 | 88.0 ± 0.7 | 2.275 [2.262, 2.286] | 1.068 [1.062, 1.074] | 2.208 [2.196, 2.218] | 1.040 [1.035, 1.046] | 18.8 / 7 / 9 | 1.15 / 1.19 | 398 / 1331 | 0.9174 ± 0.0012 | 0.0268 / 0.0215 | 0.2196 |
| x 9.375um / y 150um / alpha 4b / beta 4b | 78.7 ± 0.3 | 87.6 ± 0.6 | 2.273 [2.262, 2.285] | 1.063 [1.057, 1.068] | 2.206 [2.196, 2.217] | 1.035 [1.030, 1.041] | 9.38 / 8 / 10 | 1.15 / 1.19 | 397 / 1340 | 0.9171 ± 0.0012 | 0.0269 / 0.0215 | 0.2194 |

### AAAI: scan of alpha, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha 0 / beta F | 35.8 ± 0.2 | 85.3 ± 0.7 | 1.034 [1.032, 1.037] | 1.035 [1.031, 1.039] | 1.004 [1.003, 1.005] | 1.008 [1.006, 1.011] | not sent | 1.22 / 1.22 | 490 / 1598 | 0.9039 ± 0.0013 | 0.0285 / 0.0216 | 0.1026 |
| x F / y F / alpha 2b / beta F | 35.7 ± 0.2 | 85.0 ± 0.7 | 1.031 [1.029, 1.034] | 1.031 [1.027, 1.035] | 1.001 [1.000, 1.002] | 1.004 [1.003, 1.007] | 2 | 1.22 / 1.22 | 461 / 1511 | 0.9055 ± 0.0013 | 0.0269 / 0.0207 | 0.1011 |
| x F / y F / alpha 3b / beta F | 35.7 ± 0.2 | 84.7 ± 0.7 | 1.029 [1.027, 1.032] | 1.028 [1.023, 1.031] | 0.999 [0.998, 1.000] | 1.001 [0.999, 1.002] | 3 | 1.22 / 1.22 | 464 / 1467 | 0.9067 ± 0.0013 | 0.0252 / 0.0203 | 0.1006 |
| x F / y F / alpha 4b / beta F | 35.6 ± 0.2 | 84.5 ± 0.7 | 1.029 [1.026, 1.032] | 1.025 [1.021, 1.029] | 0.999 [0.998, 0.999] | 0.998 [0.998, 1.000] | 4 | 1.22 / 1.22 | 455 / 1449 | 0.9074 ± 0.0013 | 0.0241 / 0.0200 | 0.0999 |
| x F / y F / alpha 5b / beta F | 35.7 ± 0.2 | 84.7 ± 0.7 | 1.030 [1.027, 1.033] | 1.027 [1.023, 1.030] | 0.999 [0.999, 1.000] | 1.000 [1.000, 1.001] | 5 | 1.22 / 1.22 | 463 / 1455 | 0.9071 ± 0.0013 | 0.0232 / 0.0197 | 0.1002 |
| x F / y F / alpha 6b / beta F | 35.7 ± 0.2 | 84.7 ± 0.7 | 1.029 [1.027, 1.032] | 1.028 [1.023, 1.030] | 0.999 [0.999, 1.000] | 1.001 [1.000, 1.001] | 6 | 1.22 / 1.22 | 462 / 1457 | 0.9070 ± 0.0013 | 0.0231 / 0.0197 | 0.1001 |
| x F / y F / alpha 7b / beta F | 35.7 ± 0.2 | 84.6 ± 0.7 | 1.030 [1.028, 1.033] | 1.027 [1.023, 1.030] | 1.000 [0.999, 1.000] | 1.000 [1.000, 1.001] | 7 | 1.22 / 1.22 | 462 / 1454 | 0.9070 ± 0.0013 | 0.0230 / 0.0196 | 0.1002 |

### AAAI: scan of alpha, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 0 / beta 4b | 79.2 ± 0.3 | 122.3 ± 0.7 | 2.287 [2.275, 2.299] | 1.484 [1.474, 1.494] | 2.220 [2.208, 2.230] | 1.445 [1.436, 1.456] | not sent | 1.15 / 1.17 | 403 / 1401 | 0.9159 ± 0.0012 | 0.0370 / 0.0254 | 0.2206 |
| x 150um / y 150um / alpha 2b / beta 4b | 78.8 ± 0.3 | 122.0 ± 0.7 | 2.276 [2.264, 2.288] | 1.481 [1.470, 1.490] | 2.209 [2.197, 2.219] | 1.442 [1.432, 1.452] | 2 | 1.14 / 1.16 | 377 / 1336 | 0.9191 ± 0.0012 | 0.0335 / 0.0241 | 0.2176 |
| x 150um / y 150um / alpha 3b / beta 4b | 78.7 ± 0.3 | 121.1 ± 0.7 | 2.272 [2.260, 2.284] | 1.469 [1.460, 1.480] | 2.205 [2.194, 2.216] | 1.431 [1.422, 1.442] | 3 | 1.14 / 1.16 | 365 / 1304 | 0.9214 ± 0.0012 | 0.0309 / 0.0234 | 0.2171 |
| 4/4/4/4, sub-area | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 4 | 1.14 / 1.16 | 359 / 1273 | 0.9226 ± 0.0012 | 0.0289 / 0.0228 | 0.2167 |
| x 150um / y 150um / alpha 5b / beta 4b | 78.6 ± 0.3 | 120.9 ± 0.8 | 2.269 [2.257, 2.282] | 1.467 [1.457, 1.478] | 2.202 [2.191, 2.213] | 1.428 [1.420, 1.440] | 5 | 1.14 / 1.16 | 363 / 1270 | 0.9225 ± 0.0012 | 0.0280 / 0.0225 | 0.2164 |
| x 150um / y 150um / alpha 6b / beta 4b | 78.6 ± 0.3 | 120.9 ± 0.8 | 2.271 [2.259, 2.283] | 1.467 [1.458, 1.478] | 2.204 [2.193, 2.214] | 1.429 [1.420, 1.441] | 6 | 1.14 / 1.16 | 364 / 1271 | 0.9224 ± 0.0012 | 0.0275 / 0.0223 | 0.2168 |
| x 150um / y 150um / alpha 7b / beta 4b | 78.6 ± 0.3 | 120.9 ± 0.8 | 2.270 [2.258, 2.282] | 1.467 [1.458, 1.478] | 2.203 [2.192, 2.214] | 1.429 [1.421, 1.441] | 7 | 1.14 / 1.16 | 365 / 1271 | 0.9224 ± 0.0012 | 0.0273 / 0.0222 | 0.2167 |

### AAAI: scan of beta (bending angle), others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha F / beta 0 | 35.7 ± 0.2 | 84.9 ± 0.7 | 1.032 [1.030, 1.035] | 1.030 [1.026, 1.034] | 1.001 [1.000, 1.003] | 1.003 [1.002, 1.006] | not sent | 1.22 / 1.22 | 487 / 1567 | 0.9058 ± 0.0012 | 0.0239 / 0.0209 | 0.1019 |
| x F / y F / alpha F / beta 2b | 35.7 ± 0.2 | 85.1 ± 0.7 | 1.031 [1.029, 1.034] | 1.033 [1.029, 1.036] | 1.000 [0.999, 1.002] | 1.006 [1.004, 1.008] | 2 | 1.22 / 1.22 | 478 / 1517 | 0.9063 ± 0.0013 | 0.0237 / 0.0203 | 0.1013 |
| x F / y F / alpha F / beta 3b | 35.6 ± 0.2 | 84.5 ± 0.7 | 1.029 [1.027, 1.032] | 1.025 [1.021, 1.028] | 0.999 [0.998, 1.000] | 0.998 [0.997, 1.000] | 3 | 1.22 / 1.22 | 464 / 1464 | 0.9067 ± 0.0012 | 0.0234 / 0.0199 | 0.1006 |
| x F / y F / alpha F / beta 4b | 35.7 ± 0.2 | 84.8 ± 0.7 | 1.030 [1.028, 1.033] | 1.029 [1.024, 1.032] | 1.000 [0.999, 1.000] | 1.002 [1.000, 1.003] | 4 | 1.22 / 1.22 | 459 / 1460 | 0.9070 ± 0.0013 | 0.0231 / 0.0198 | 0.1002 |
| x F / y F / alpha F / beta 5b | 35.7 ± 0.2 | 84.6 ± 0.7 | 1.029 [1.027, 1.032] | 1.027 [1.022, 1.030] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.001] | 5 | 1.22 / 1.22 | 465 / 1455 | 0.9069 ± 0.0013 | 0.0231 / 0.0198 | 0.1004 |
| x F / y F / alpha F / beta 6b | 35.7 ± 0.2 | 84.6 ± 0.7 | 1.029 [1.027, 1.032] | 1.027 [1.023, 1.030] | 0.999 [0.999, 0.999] | 1.000 [1.000, 1.001] | 6 | 1.22 / 1.22 | 464 / 1456 | 0.9070 ± 0.0013 | 0.0231 / 0.0197 | 0.1003 |
| x F / y F / alpha F / beta 7b | 35.7 ± 0.2 | 84.6 ± 0.7 | 1.030 [1.027, 1.033] | 1.027 [1.022, 1.030] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.000] | 7 | 1.22 / 1.22 | 466 / 1462 | 0.9069 ± 0.0013 | 0.0232 / 0.0198 | 0.1005 |

### AAAI: scan of beta (bending angle), others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 4b / beta 0 | 79.0 ± 0.3 | 121.4 ± 0.8 | 2.281 [2.269, 2.293] | 1.474 [1.463, 1.484] | 2.214 [2.202, 2.224] | 1.435 [1.425, 1.446] | not sent | 1.14 / 1.16 | 404 / 1323 | 0.9213 ± 0.0012 | 0.0295 / 0.0237 | 0.2191 |
| x 150um / y 150um / alpha 4b / beta 2b | 78.8 ± 0.3 | 121.6 ± 0.8 | 2.274 [2.263, 2.287] | 1.476 [1.464, 1.485] | 2.208 [2.197, 2.218] | 1.437 [1.426, 1.448] | 2 | 1.14 / 1.16 | 395 / 1313 | 0.9216 ± 0.0012 | 0.0293 / 0.0234 | 0.2179 |
| x 150um / y 150um / alpha 4b / beta 3b | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.259, 2.283] | 1.469 [1.460, 1.481] | 2.204 [2.193, 2.215] | 1.431 [1.422, 1.443] | 3 | 1.14 / 1.16 | 365 / 1278 | 0.9223 ± 0.0012 | 0.0290 / 0.0229 | 0.2173 |
| 4/4/4/4, sub-area | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 4 | 1.14 / 1.16 | 359 / 1273 | 0.9226 ± 0.0012 | 0.0289 / 0.0228 | 0.2167 |
| x 150um / y 150um / alpha 4b / beta 5b | 78.7 ± 0.3 | 121.1 ± 0.8 | 2.271 [2.259, 2.284] | 1.469 [1.459, 1.480] | 2.204 [2.193, 2.215] | 1.430 [1.422, 1.443] | 5 | 1.14 / 1.16 | 370 / 1277 | 0.9222 ± 0.0012 | 0.0290 / 0.0229 | 0.2169 |
| x 150um / y 150um / alpha 4b / beta 6b | 78.6 ± 0.3 | 121.0 ± 0.7 | 2.270 [2.258, 2.282] | 1.468 [1.459, 1.479] | 2.203 [2.192, 2.213] | 1.429 [1.421, 1.441] | 6 | 1.14 / 1.16 | 366 / 1277 | 0.9225 ± 0.0012 | 0.0289 / 0.0228 | 0.2166 |
| x 150um / y 150um / alpha 4b / beta 7b | 78.6 ± 0.3 | 121.0 ± 0.7 | 2.270 [2.258, 2.282] | 1.468 [1.459, 1.479] | 2.204 [2.192, 2.214] | 1.429 [1.421, 1.441] | 7 | 1.14 / 1.16 | 370 / 1285 | 0.9223 ± 0.0012 | 0.0290 / 0.0229 | 0.2167 |

### AAAI: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 8) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 9 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 5) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.224, upper 90 % bound 1.230) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.291, upper 90 % bound 1.302) | more than 7 bits (ratio at 7 bits 1.739, upper 90 % bound 1.787) | more than 7 bits (ratio at 7 bits 1.176, upper 90 % bound 1.190) | more than 7 bits (ratio at 7 bits 1.643, upper 90 % bound 1.709) | more than 7 bits (ratio at 7 bits 1.119, upper 90 % bound 1.129) | more than 7 bits (ratio at 7 bits 1.462, upper 90 % bound 1.558) | more than 7 bits (ratio at 7 bits 1.269, upper 90 % bound 1.324) | more than 7 bits (ratio at 7 bits 1.600, upper 90 % bound 1.681) | more than 7 bits (ratio at 7 bits 1.194, upper 90 % bound 1.232) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.145, upper 90 % bound 1.155) | more than 7 bits (ratio at 7 bits 1.575, upper 90 % bound 1.639) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | more than 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.090, upper 90 % bound 1.110) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.067, upper 90 % bound 1.100) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 8 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 8 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- none

### AAAI: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.8 ± 0.2 | 85.3 ± 0.7 | 1.034 [1.032, 1.037] | 1.035 [1.031, 1.039] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.9 ± 0.2 | 89.1 ± 0.7 | 1.268 [1.262, 1.274] | 1.081 [1.076, 1.087] | 1.226 [1.220, 1.231] | 1.044 [1.039, 1.050] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.8 ± 0.2 | 88.7 ± 0.7 | 1.264 [1.259, 1.271] | 1.077 [1.071, 1.082] | 1.223 [1.217, 1.228] | 1.040 [1.035, 1.045] |
| bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 88.5 ± 0.7 | 1.266 [1.260, 1.272] | 1.074 [1.068, 1.079] | 1.224 [1.218, 1.229] | 1.037 [1.032, 1.042] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.8 ± 0.2 | 88.7 ± 0.7 | 1.265 [1.260, 1.272] | 1.076 [1.070, 1.081] | 1.224 [1.218, 1.228] | 1.039 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.260, 1.272] | 1.075 [1.070, 1.080] | 1.223 [1.218, 1.228] | 1.038 [1.034, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.8 ± 0.2 | 88.5 ± 0.7 | 1.265 [1.260, 1.272] | 1.074 [1.069, 1.080] | 1.224 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 150um / y 150um / alpha 0 / beta 4b | 79.2 ± 0.3 | 122.3 ± 0.7 | 2.287 [2.275, 2.299] | 1.484 [1.474, 1.494] | 2.212 [2.199, 2.221] | 1.434 [1.424, 1.444] |
| x 75um / y 75um / alpha 0 / beta 4b | 55.7 ± 0.3 | 96.8 ± 0.6 | 1.609 [1.602, 1.618] | 1.175 [1.168, 1.182] | 1.556 [1.548, 1.563] | 1.135 [1.128, 1.141] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 38.0 ± 0.2 | 85.8 ± 0.7 | 1.096 [1.092, 1.100] | 1.041 [1.036, 1.045] | 1.060 [1.056, 1.063] | 1.006 [1.002, 1.009] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.4 ± 0.2 | 85.5 ± 0.7 | 1.052 [1.048, 1.055] | 1.037 [1.032, 1.041] | 1.017 [1.014, 1.019] | 1.002 [0.999, 1.004] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 44.0 ± 0.2 | 89.3 ± 0.7 | 1.271 [1.265, 1.277] | 1.083 [1.077, 1.089] | 1.229 [1.223, 1.234] | 1.046 [1.041, 1.052] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.9 ± 0.2 | 88.7 ± 0.7 | 1.268 [1.263, 1.274] | 1.077 [1.072, 1.083] | 1.227 [1.220, 1.231] | 1.040 [1.036, 1.046] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.259, 1.271] | 1.075 [1.069, 1.081] | 1.223 [1.217, 1.228] | 1.038 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.260, 1.272] | 1.075 [1.069, 1.080] | 1.224 [1.218, 1.229] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.266 [1.260, 1.272] | 1.076 [1.070, 1.081] | 1.224 [1.219, 1.229] | 1.039 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.9 ± 0.2 | 88.6 ± 0.7 | 1.266 [1.260, 1.272] | 1.075 [1.070, 1.081] | 1.224 [1.218, 1.229] | 1.039 [1.034, 1.044] |
| bending-angle only 6/6/0/4, whole sensor | 79.2 ± 0.3 | 122.3 ± 0.7 | 2.287 [2.275, 2.299] | 1.484 [1.474, 1.494] | 2.212 [2.199, 2.221] | 1.434 [1.424, 1.444] |

### AAAI: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 55.4 ± 0.3 | 96.2 ± 0.7 | 1.600 [1.593, 1.609] | 1.167 [1.160, 1.174] | 1.553 [1.546, 1.561] | 1.136 [1.130, 1.144] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.7 ± 0.2 | 88.5 ± 0.7 | 1.262 [1.257, 1.268] | 1.074 [1.069, 1.079] | 1.225 [1.220, 1.230] | 1.046 [1.042, 1.052] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.6 ± 0.2 | 96.3 ± 0.6 | 1.258 [1.252, 1.264] | 1.168 [1.162, 1.175] | 1.221 [1.216, 1.226] | 1.137 [1.132, 1.145] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 43.4 ± 0.2 | 119.9 ± 0.6 | 1.252 [1.247, 1.258] | 1.455 [1.445, 1.465] | 1.215 [1.210, 1.220] | 1.417 [1.408, 1.428] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.7 ± 0.2 | 120.3 ± 0.6 | 1.087 [1.083, 1.091] | 1.459 [1.449, 1.468] | 1.055 [1.051, 1.058] | 1.421 [1.411, 1.432] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.8 ± 0.2 | 96.4 ± 0.7 | 1.093 [1.089, 1.097] | 1.170 [1.164, 1.177] | 1.061 [1.057, 1.064] | 1.139 [1.134, 1.147] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 38.0 ± 0.2 | 88.6 ± 0.6 | 1.097 [1.093, 1.101] | 1.075 [1.069, 1.079] | 1.065 [1.061, 1.068] | 1.046 [1.043, 1.051] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 88.5 ± 0.7 | 1.266 [1.260, 1.272] | 1.074 [1.068, 1.079] | 1.229 [1.223, 1.234] | 1.045 [1.041, 1.051] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 38.1 ± 0.2 | 86.3 ± 0.7 | 1.100 [1.096, 1.104] | 1.048 [1.043, 1.052] | 1.067 [1.064, 1.071] | 1.020 [1.017, 1.025] | 0.00 / 0.64 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.7 ± 0.2 | 86.5 ± 0.7 | 1.059 [1.056, 1.063] | 1.050 [1.045, 1.054] | 1.028 [1.026, 1.032] | 1.022 [1.019, 1.026] | 1.00 / 0.36 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 78.9 ± 0.3 | 121.3 ± 0.7 | 2.277 [2.264, 2.288] | 1.472 [1.462, 1.482] | 2.210 [2.198, 2.219] | 1.433 [1.424, 1.444] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 55.7 ± 0.3 | 96.5 ± 0.6 | 1.608 [1.600, 1.616] | 1.171 [1.164, 1.178] | 1.561 [1.553, 1.568] | 1.140 [1.134, 1.148] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.9 ± 0.2 | 88.9 ± 0.7 | 1.269 [1.263, 1.275] | 1.078 [1.073, 1.084] | 1.231 [1.226, 1.236] | 1.050 [1.046, 1.056] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.7 ± 0.2 | 96.7 ± 0.6 | 1.261 [1.255, 1.267] | 1.173 [1.167, 1.180] | 1.224 [1.218, 1.229] | 1.143 [1.137, 1.150] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 43.5 ± 0.2 | 120.2 ± 0.6 | 1.255 [1.250, 1.261] | 1.459 [1.449, 1.469] | 1.218 [1.213, 1.223] | 1.421 [1.411, 1.431] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.7 ± 0.2 | 120.4 ± 0.6 | 1.089 [1.085, 1.093] | 1.461 [1.450, 1.470] | 1.057 [1.053, 1.060] | 1.422 [1.413, 1.433] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 38.0 ± 0.2 | 96.9 ± 0.7 | 1.096 [1.092, 1.100] | 1.176 [1.169, 1.182] | 1.064 [1.060, 1.067] | 1.145 [1.140, 1.152] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 38.0 ± 0.2 | 88.7 ± 0.6 | 1.097 [1.093, 1.101] | 1.077 [1.071, 1.082] | 1.065 [1.061, 1.068] | 1.048 [1.044, 1.054] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.259, 1.271] | 1.075 [1.069, 1.081] | 1.228 [1.222, 1.233] | 1.047 [1.043, 1.052] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 38.1 ± 0.2 | 86.6 ± 0.7 | 1.101 [1.097, 1.105] | 1.051 [1.047, 1.056] | 1.069 [1.065, 1.072] | 1.024 [1.020, 1.028] | – |

### AAAI: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 78.9 ± 0.3 | 1.003 [1.003, 1.004] | 121.8 ± 0.8 | 1.006 [1.005, 1.007] | 0.9185 (0.9226) |
| flagged angles unusable | 4/4/4/4, sub-area | 78.7 ± 0.3 | 1.001 [1.000, 1.001] | 121.3 ± 0.8 | 1.002 [1.001, 1.002] | 0.9226 (0.9226) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 77.6 ± 0.3 | 0.988 [0.987, 0.989] | 119.0 ± 0.7 | 0.983 [0.981, 0.984] | 0.9417 (0.9226) |
| one global angle range | 4/4/4/4, sub-area | 78.9 ± 0.3 | 1.003 [1.001, 1.004] | 121.3 ± 0.7 | 1.002 [1.000, 1.004] | 0.9216 (0.9226) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 1.002 [1.001, 1.002] | 88.7 ± 0.7 | 1.003 [1.002, 1.003] | 0.9082 (0.9096) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 1.000 [1.000, 1.001] | 88.6 ± 0.7 | 1.001 [1.001, 1.002] | 0.9093 (0.9096) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 43.1 ± 0.2 | 0.983 [0.982, 0.984] | 86.8 ± 0.6 | 0.981 [0.979, 0.983] | 0.9288 (0.9096) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.8 ± 0.2 | 0.999 [0.998, 1.000] | 88.6 ± 0.7 | 1.001 [1.000, 1.003] | 0.9101 (0.9096) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.1 ± 0.2 | 0.984 [0.982, 0.985] | 82.8 ± 0.7 | 0.979 [0.978, 0.982] | 0.9260 (0.9068) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 182.2 ± 0.7 | 0.989 [0.987, 0.989] | 252.1 ± 1.3 | 0.985 [0.983, 0.986] | 0.9257 (0.9093) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.2 ± 0.2 | 0.983 [0.982, 0.984] | 83.5 ± 0.7 | 0.979 [0.977, 0.981] | 0.9230 (0.9039) |
| no angles at all, float positions (F/F/0/0) | network, float | 36.1 ± 0.2 | 1.013 [1.011, 1.014] | 86.2 ± 0.7 | 1.018 [1.016, 1.021] | 0.9004 (0.9068) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.7 ± 0.2 | 1.015 [1.013, 1.018] | 86.5 ± 0.7 | 1.004 [1.001, 1.007] | 0.9012 (0.9004) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 36.0 ± 0.2 | 1.008 [1.007, 1.011] | 86.0 ± 0.7 | 1.016 [1.013, 1.019] | 0.9011 (0.9068) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 36.1 ± 0.2 | 1.009 [1.007, 1.010] | 86.6 ± 0.6 | 1.015 [1.012, 1.019] | 0.8983 (0.9039) |

### AAAI: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.6 | 54.7 | -0.022 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.3 | 71.5 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 91.0 | 92.3 | -0.014 ± 0.008 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.973 [0.969, 0.978] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.971 [0.967, 0.976] | |
| y step 150 um | z0, |eta| 0-1.1 | 46.6 | 46.8 | -0.004 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.2 | 106.0 | +0.002 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 271.6 | 270.8 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.993 [0.988, 0.997] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.993 [0.987, 0.998] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.6 | 33.6 | -0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.1 | 47.0 | +0.001 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 63.8 | 64.8 | -0.015 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.993 [0.988, 0.997] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 46.2 | 46.2 | -0.000 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 103.7 | 103.5 | +0.002 ± 0.004 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 263.6 | 263.2 | +0.001 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.996 [0.992, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.995, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.0 | 28.0 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.6 | 42.6 | -0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 60.4 | 60.5 | -0.001 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.002 [1.000, 1.003] | |
| x step 150 um | z0, |eta| 0-1.1 | 71.4 | 72.4 | -0.013 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 123.7 | 123.9 | -0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 287.5 | 289.0 | -0.005 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.988 [0.983, 0.993] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.987 [0.982, 0.992] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.0 | 28.1 | -0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.5 | 42.5 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 60.3 | 60.4 | -0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.998, 1.001] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 49.1 | 49.0 | +0.003 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 105.3 | 105.5 | -0.001 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 264.3 | 264.2 | +0.001 ± 0.004 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.997, 1.005] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.995, 1.002] | |

### AAAI: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.8 (1.000 ± 0.000) | 15.8 (1.000 ± 0.000) | 36.4 (1.000 ± 0.000) | 16.6 (1.000 ± 0.000) | 20.8 (1.000 ± 0.000) | 34.2 (1.000 ± 0.000) | 1352.2 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.9 (1.003 ± 0.019) | 16.2 (1.025 ± 0.019) | 37.0 (1.015 ± 0.010) | 16.2 (0.979 ± 0.040) | 21.7 (1.045 ± 0.016) | 35.0 (1.023 ± 0.011) | 1353.6 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 29.8 (0.998 ± 0.010) | 15.8 (1.000 ± 0.008) | 36.8 (1.010 ± 0.009) | 17.2 (1.040 ± 0.033) | 20.9 (1.006 ± 0.007) | 34.6 (1.011 ± 0.008) | 1351.5 (0.999 ± 0.013) |
| network, float | 31.3 (1.050 ± 0.026) | 17.5 (1.109 ± 0.029) | 37.5 (1.030 ± 0.017) | 16.0 (0.969 ± 0.043) | 22.7 (1.091 ± 0.021) | 35.5 (1.037 ± 0.017) | 1367.9 (1.012 ± 0.019) |
| 4/4/4/4, sub-area | 74.1 (2.482 ± 0.096) | 58.8 (3.728 ± 0.111) | 79.7 (2.190 ± 0.063) | 64.4 (3.890 ± 0.354) | 65.7 (3.163 ± 0.097) | 78.2 (2.285 ± 0.063) | 1365.5 (1.010 ± 0.022) |
| 4/4/4/4, whole sensor | 179.6 (6.018 ± 0.238) | 152.8 (9.684 ± 0.358) | 196.7 (5.404 ± 0.170) | 154.8 (9.351 ± 0.751) | 164.4 (7.912 ± 0.253) | 191.6 (5.601 ± 0.162) | 1438.2 (1.064 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.344 ± 0.045) | 27.6 (1.746 ± 0.053) | 45.1 (1.238 ± 0.029) | 28.1 (1.698 ± 0.151) | 32.5 (1.563 ± 0.043) | 42.8 (1.250 ± 0.031) | 1318.0 (0.975 ± 0.022) |
| bending-angle only 6/6/0/4, whole sensor | 75.3 (2.523 ± 0.103) | 58.8 (3.728 ± 0.111) | 79.4 (2.181 ± 0.065) | 65.0 (3.927 ± 0.354) | 66.0 (3.177 ± 0.096) | 77.7 (2.272 ± 0.064) | 1313.5 (0.971 ± 0.023) |
| bending-angle only, float (F/F/0/F) | 31.6 (1.059 ± 0.027) | 17.2 (1.089 ± 0.031) | 37.7 (1.036 ± 0.017) | 16.0 (0.969 ± 0.042) | 22.7 (1.091 ± 0.022) | 35.5 (1.039 ± 0.016) | 1321.1 (0.977 ± 0.021) |
| positions only, float (F/F/0/0) | 31.6 (1.060 ± 0.027) | 17.0 (1.078 ± 0.030) | 37.5 (1.031 ± 0.016) | 16.4 (0.991 ± 0.046) | 22.7 (1.092 ± 0.021) | 35.6 (1.042 ± 0.016) | 1294.8 (0.958 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 52.4 (1.754 ± 0.066) | 39.8 (2.525 ± 0.073) | 57.6 (1.583 ± 0.044) | 38.5 (2.327 ± 0.182) | 43.8 (2.106 ± 0.059) | 55.2 (1.615 ± 0.043) | 1298.5 (0.960 ± 0.019) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 40.4 (1.354 ± 0.044) | 28.0 (1.776 ± 0.055) | 45.3 (1.243 ± 0.028) | 28.0 (1.693 ± 0.141) | 32.4 (1.561 ± 0.042) | 43.1 (1.259 ± 0.031) | 1341.8 (0.992 ± 0.018) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 39.7 (1.329 ± 0.044) | 27.8 (1.765 ± 0.058) | 44.9 (1.234 ± 0.027) | 28.3 (1.711 ± 0.142) | 32.6 (1.570 ± 0.042) | 43.0 (1.258 ± 0.029) | 1308.6 (0.968 ± 0.020) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 39.7 (1.330 ± 0.045) | 27.8 (1.760 ± 0.054) | 45.2 (1.241 ± 0.029) | 28.6 (1.728 ± 0.155) | 31.9 (1.537 ± 0.043) | 42.9 (1.254 ± 0.029) | 1308.6 (0.968 ± 0.021) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 32.7 (1.096 ± 0.035) | 20.6 (1.309 ± 0.040) | 39.1 (1.073 ± 0.022) | 20.9 (1.259 ± 0.081) | 25.5 (1.226 ± 0.031) | 36.9 (1.080 ± 0.023) | 1318.9 (0.975 ± 0.020) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 33.3 (1.117 ± 0.036) | 21.0 (1.332 ± 0.042) | 38.4 (1.055 ± 0.022) | 21.2 (1.282 ± 0.086) | 25.9 (1.246 ± 0.031) | 36.6 (1.069 ± 0.021) | 1336.0 (0.988 ± 0.019) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 34.1 (1.143 ± 0.038) | 20.7 (1.312 ± 0.039) | 38.6 (1.061 ± 0.021) | 20.4 (1.233 ± 0.081) | 25.8 (1.243 ± 0.031) | 36.6 (1.071 ± 0.021) | 1313.4 (0.971 ± 0.020) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.344 ± 0.045) | 27.6 (1.746 ± 0.053) | 45.1 (1.238 ± 0.029) | 28.1 (1.698 ± 0.151) | 32.5 (1.563 ± 0.043) | 42.8 (1.250 ± 0.031) | 1318.0 (0.975 ± 0.022) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 33.8 (1.134 ± 0.036) | 20.9 (1.326 ± 0.039) | 38.8 (1.066 ± 0.022) | 21.3 (1.286 ± 0.089) | 25.8 (1.242 ± 0.031) | 36.5 (1.067 ± 0.020) | 1324.8 (0.980 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 33.1 (1.110 ± 0.035) | 18.5 (1.170 ± 0.033) | 38.3 (1.051 ± 0.017) | 17.2 (1.039 ± 0.070) | 23.3 (1.120 ± 0.024) | 36.2 (1.058 ± 0.020) | 1293.6 (0.957 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (0.995 ± 0.021) | 16.5 (1.043 ± 0.022) | 36.8 (1.010 ± 0.016) | 16.0 (0.969 ± 0.042) | 21.6 (1.040 ± 0.017) | 34.8 (1.017 ± 0.017) | 1357.3 (1.004 ± 0.018) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 72.3 (2.422 ± 0.088) | 56.9 (3.607 ± 0.108) | 78.8 (2.165 ± 0.061) | 61.6 (3.723 ± 0.360) | 62.6 (3.013 ± 0.092) | 77.2 (2.256 ± 0.062) | 1364.2 (1.009 ± 0.022) |

### AAAI: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 63.2 (1.000 ± 0.000) | 40.2 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 40.6 (1.000 ± 0.000) | 48.5 (1.000 ± 0.000) | 82.7 (1.000 ± 0.000) | 3718.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 61.9 (0.980 ± 0.014) | 40.0 (0.994 ± 0.011) | 91.0 (1.021 ± 0.017) | 40.7 (1.002 ± 0.032) | 47.9 (0.986 ± 0.011) | 81.8 (0.989 ± 0.015) | 3718.0 (1.000 ± 0.005) |
| unquantized, no cluster limit, new angle table | 63.4 (1.004 ± 0.011) | 40.7 (1.011 ± 0.012) | 89.9 (1.009 ± 0.012) | 39.7 (0.978 ± 0.021) | 49.2 (1.014 ± 0.009) | 82.9 (1.002 ± 0.011) | 3743.5 (1.007 ± 0.019) |
| network, float | 64.6 (1.022 ± 0.025) | 41.8 (1.039 ± 0.020) | 90.3 (1.014 ± 0.021) | 41.3 (1.017 ± 0.045) | 50.9 (1.049 ± 0.017) | 83.0 (1.003 ± 0.019) | 3784.8 (1.018 ± 0.025) |
| 4/4/4/4, sub-area | 107.8 (1.705 ± 0.075) | 82.8 (2.057 ± 0.053) | 124.8 (1.400 ± 0.050) | 81.7 (2.011 ± 0.133) | 89.6 (1.847 ± 0.051) | 117.1 (1.415 ± 0.049) | 3819.5 (1.027 ± 0.028) |
| 4/4/4/4, whole sensor | 244.6 (3.872 ± 0.170) | 205.7 (5.112 ± 0.163) | 262.2 (2.942 ± 0.122) | 186.9 (4.598 ± 0.413) | 215.6 (4.442 ± 0.127) | 249.9 (3.020 ± 0.126) | 4153.5 (1.117 ± 0.036) |
| bending-angle only 6/6/0/4, sub-area | 72.2 (1.143 ± 0.042) | 47.7 (1.186 ± 0.028) | 94.9 (1.065 ± 0.028) | 45.7 (1.124 ± 0.055) | 56.7 (1.168 ± 0.024) | 88.0 (1.064 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| bending-angle only 6/6/0/4, whole sensor | 108.2 (1.713 ± 0.071) | 82.9 (2.060 ± 0.054) | 124.5 (1.397 ± 0.051) | 82.6 (2.033 ± 0.137) | 89.8 (1.850 ± 0.051) | 116.9 (1.412 ± 0.050) | 3646.4 (0.981 ± 0.027) |
| bending-angle only, float (F/F/0/F) | 66.3 (1.049 ± 0.025) | 42.3 (1.052 ± 0.021) | 93.0 (1.043 ± 0.021) | 41.3 (1.016 ± 0.044) | 51.4 (1.058 ± 0.017) | 84.6 (1.023 ± 0.020) | 3580.4 (0.963 ± 0.026) |
| positions only, float (F/F/0/0) | 66.4 (1.051 ± 0.024) | 42.5 (1.057 ± 0.020) | 93.0 (1.043 ± 0.021) | 41.9 (1.031 ± 0.042) | 51.4 (1.059 ± 0.017) | 84.1 (1.017 ± 0.021) | 3425.4 (0.921 ± 0.023) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 82.2 (1.301 ± 0.049) | 59.4 (1.476 ± 0.040) | 101.8 (1.142 ± 0.031) | 57.9 (1.424 ± 0.099) | 67.9 (1.399 ± 0.037) | 95.1 (1.149 ± 0.032) | 3554.9 (0.956 ± 0.025) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 72.2 (1.142 ± 0.043) | 48.1 (1.194 ± 0.028) | 95.7 (1.074 ± 0.029) | 47.2 (1.162 ± 0.057) | 57.2 (1.179 ± 0.025) | 87.8 (1.062 ± 0.028) | 3531.3 (0.950 ± 0.025) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 81.9 (1.296 ± 0.046) | 59.8 (1.486 ± 0.037) | 102.3 (1.148 ± 0.032) | 57.1 (1.405 ± 0.081) | 66.9 (1.378 ± 0.035) | 94.8 (1.146 ± 0.032) | 3506.2 (0.943 ± 0.027) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 106.5 (1.685 ± 0.064) | 82.3 (2.044 ± 0.056) | 126.6 (1.421 ± 0.050) | 81.2 (1.997 ± 0.123) | 90.4 (1.862 ± 0.053) | 120.5 (1.457 ± 0.051) | 3610.2 (0.971 ± 0.026) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 104.0 (1.646 ± 0.077) | 81.8 (2.033 ± 0.054) | 127.0 (1.425 ± 0.050) | 79.5 (1.957 ± 0.117) | 89.4 (1.843 ± 0.050) | 119.4 (1.443 ± 0.052) | 3525.0 (0.948 ± 0.027) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 81.2 (1.284 ± 0.047) | 59.3 (1.472 ± 0.036) | 103.2 (1.159 ± 0.031) | 58.8 (1.448 ± 0.090) | 65.8 (1.356 ± 0.033) | 96.6 (1.168 ± 0.031) | 3492.2 (0.939 ± 0.025) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 69.2 (1.094 ± 0.042) | 47.9 (1.189 ± 0.032) | 94.9 (1.065 ± 0.026) | 47.5 (1.170 ± 0.062) | 56.8 (1.170 ± 0.023) | 87.4 (1.057 ± 0.029) | 3542.7 (0.953 ± 0.027) |
| bending-angle only 6/6/0/4, sub-area | 72.2 (1.143 ± 0.042) | 47.7 (1.186 ± 0.028) | 94.9 (1.065 ± 0.028) | 45.7 (1.124 ± 0.055) | 56.7 (1.168 ± 0.024) | 88.0 (1.064 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 64.9 (1.028 ± 0.028) | 44.7 (1.112 ± 0.024) | 96.6 (1.084 ± 0.027) | 43.3 (1.065 ± 0.047) | 52.9 (1.090 ± 0.020) | 87.2 (1.054 ± 0.028) | 3512.6 (0.945 ± 0.024) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 67.5 (1.067 ± 0.025) | 43.0 (1.069 ± 0.020) | 92.1 (1.034 ± 0.022) | 41.3 (1.016 ± 0.048) | 51.7 (1.065 ± 0.017) | 84.9 (1.026 ± 0.021) | 3444.3 (0.926 ± 0.023) |
| x F / y F / alpha F / beta F, all clusters sent | 61.8 (0.978 ± 0.019) | 39.7 (0.986 ± 0.014) | 87.5 (0.982 ± 0.020) | 39.9 (0.983 ± 0.041) | 47.9 (0.988 ± 0.013) | 80.6 (0.974 ± 0.018) | 3772.5 (1.015 ± 0.025) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 101.5 (1.606 ± 0.074) | 78.7 (1.955 ± 0.049) | 121.6 (1.365 ± 0.049) | 79.2 (1.948 ± 0.130) | 84.9 (1.749 ± 0.043) | 114.5 (1.384 ± 0.048) | 3813.9 (1.026 ± 0.028) |

### AAAI: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three at random. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.8 (1.000 [1.000, 1.000]; forced 1.000) | 29.8 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 16.2 (1.025 [1.014, 1.052]; forced 1.022) | 29.9 (1.003 [0.985, 1.021]; forced 1.013) | 35.2 (1.016 [1.014, 1.018]; forced 1.018) |
| unquantized, no cluster limit, new angle table | 15.8 (1.000 [0.992, 1.007]; forced 1.000) | 29.8 (0.998 [0.985, 1.001]; forced 1.002) | 34.6 (1.000 [0.999, 1.001]; forced 1.000) |
| network, float | 17.5 (1.109 [1.076, 1.134]; forced 1.022) | 31.3 (1.050 [1.016, 1.069]; forced 1.013) | 35.7 (1.030 [1.028, 1.033]; forced 1.018) |
| x F / y F / alpha F / beta F, all clusters sent | 16.5 (1.043 [1.024, 1.069]; forced 1.022) | 29.7 (0.995 [0.974, 1.015]; forced 1.013) | 35.1 (1.014 [1.011, 1.016]; forced 1.018) |
| bending-angle only, float (F/F/0/F) | 17.2 (1.089 [1.059, 1.120]; forced 1.022) | 31.6 (1.059 [1.024, 1.078]; forced 1.013) | 35.8 (1.034 [1.032, 1.037]; forced 1.018) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.1 (1.019 [1.008, 1.045]; forced 1.022) | 29.7 (0.996 [0.975, 1.015]; forced 1.013) | 35.2 (1.017 [1.015, 1.020]; forced 1.018) |
| 4/4/4/4, sub-area | 58.8 (3.728 [3.627, 3.848]; forced 3.569) | 74.1 (2.482 [2.392, 2.573]; forced 2.436) | 78.6 (2.270 [2.258, 2.282]; forced 2.244) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.9 (3.607 [3.496, 3.712]; forced 3.569) | 72.3 (2.422 [2.340, 2.503]; forced 2.436) | 77.6 (2.242 [2.230, 2.254]; forced 2.244) |
| bending-angle only 6/6/0/4, sub-area | 27.6 (1.746 [1.703, 1.804]; forced 1.674) | 40.1 (1.344 [1.290, 1.385]; forced 1.318) | 43.9 (1.266 [1.260, 1.272]; forced 1.244) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.674 [1.635, 1.719]; forced 1.674) | 38.7 (1.295 [1.259, 1.340]; forced 1.318) | 43.1 (1.244 [1.239, 1.250]; forced 1.244) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.941 [0.930, 0.963] (-3.5 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.948 [0.936, 0.971] (-3.1 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.984 [0.982, 0.985] (-11.4 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.935 [0.924, 0.961] (-3.5 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.940 [0.929, 0.964] (-3.4 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.983 [0.982, 0.984] (-12.9 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.967 [0.953, 0.975] (-3.1 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.976 [0.966, 0.987] (-2.2 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.988 [0.987, 0.989] (-12.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.959 [0.945, 0.970] (-3.0 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.964 [0.958, 0.985] (-2.8 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.983 [0.982, 0.984] (-14.0 sd)

### AAAI: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7894 (+0.0000 ± 0.0000) | 0.8641 (+0.0000 ± 0.0000) | 0.6934 (+0.0000 ± 0.0000) | 0.7972 (+0.0000 ± 0.0000) | 0.0929 ± 0.0012 |
| unquantized, no cluster limit, size-blind | 0.7869 (-0.0024 ± 0.0011) | 0.8630 (-0.0011 ± 0.0014) | 0.6897 (-0.0037 ± 0.0018) | 0.7951 (-0.0021 ± 0.0022) | 0.0978 ± 0.0012 |
| unquantized, no cluster limit, new angle table | 0.7894 (+0.0001 ± 0.0007) | 0.8636 (-0.0005 ± 0.0007) | 0.6935 (+0.0001 ± 0.0010) | 0.7963 (-0.0009 ± 0.0010) | 0.0932 ± 0.0011 |
| network, float | 0.7876 (-0.0018 ± 0.0017) | 0.8568 (-0.0073 ± 0.0021) | 0.6921 (-0.0013 ± 0.0027) | 0.7876 (-0.0097 ± 0.0033) | 0.1002 ± 0.0012 |
| 4/4/4/4, sub-area | 0.7309 (-0.0585 ± 0.0039) | 0.7665 (-0.0976 ± 0.0045) | 0.6028 (-0.0906 ± 0.0062) | 0.6522 (-0.1450 ± 0.0069) | 0.2167 ± 0.0016 |
| 4/4/4/4, whole sensor | 0.6334 (-0.1560 ± 0.0052) | 0.6712 (-0.1929 ± 0.0056) | 0.4958 (-0.1976 ± 0.0077) | 0.5437 (-0.2535 ± 0.0079) | 0.5833 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7779 (-0.0115 ± 0.0028) | 0.8253 (-0.0388 ± 0.0034) | 0.6771 (-0.0163 ± 0.0045) | 0.7405 (-0.0567 ± 0.0053) | 0.1082 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7288 (-0.0606 ± 0.0039) | 0.7639 (-0.1002 ± 0.0045) | 0.6001 (-0.0933 ± 0.0062) | 0.6486 (-0.1486 ± 0.0068) | 0.2206 ± 0.0015 |
| bending-angle only, float (F/F/0/F) | 0.7862 (-0.0032 ± 0.0017) | 0.8552 (-0.0089 ± 0.0021) | 0.6909 (-0.0025 ± 0.0025) | 0.7860 (-0.0112 ± 0.0032) | 0.1026 ± 0.0012 |
| positions only, float (F/F/0/0) | 0.7828 (-0.0066 ± 0.0016) | 0.8528 (-0.0113 ± 0.0020) | 0.6867 (-0.0067 ± 0.0024) | 0.7821 (-0.0151 ± 0.0031) | 0.1064 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7584 (-0.0310 ± 0.0037) | 0.7975 (-0.0666 ± 0.0045) | 0.6453 (-0.0481 ± 0.0058) | 0.6980 (-0.0992 ± 0.0068) | 0.1293 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7779 (-0.0115 ± 0.0029) | 0.8250 (-0.0391 ± 0.0034) | 0.6773 (-0.0161 ± 0.0045) | 0.7409 (-0.0563 ± 0.0053) | 0.1073 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7782 (-0.0112 ± 0.0029) | 0.8252 (-0.0389 ± 0.0034) | 0.6772 (-0.0162 ± 0.0046) | 0.7411 (-0.0561 ± 0.0053) | 0.1063 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7803 (-0.0091 ± 0.0029) | 0.8267 (-0.0374 ± 0.0035) | 0.6796 (-0.0138 ± 0.0046) | 0.7421 (-0.0551 ± 0.0054) | 0.1043 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7844 (-0.0050 ± 0.0024) | 0.8434 (-0.0208 ± 0.0030) | 0.6869 (-0.0065 ± 0.0036) | 0.7679 (-0.0293 ± 0.0046) | 0.1006 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7836 (-0.0058 ± 0.0023) | 0.8428 (-0.0213 ± 0.0029) | 0.6861 (-0.0073 ± 0.0036) | 0.7671 (-0.0302 ± 0.0044) | 0.1020 ± 0.0011 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7828 (-0.0065 ± 0.0023) | 0.8425 (-0.0216 ± 0.0029) | 0.6850 (-0.0084 ± 0.0035) | 0.7661 (-0.0311 ± 0.0045) | 0.1040 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7779 (-0.0115 ± 0.0028) | 0.8253 (-0.0388 ± 0.0034) | 0.6771 (-0.0163 ± 0.0045) | 0.7405 (-0.0567 ± 0.0053) | 0.1082 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7804 (-0.0090 ± 0.0022) | 0.8407 (-0.0234 ± 0.0028) | 0.6819 (-0.0115 ± 0.0034) | 0.7634 (-0.0338 ± 0.0044) | 0.1056 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7805 (-0.0089 ± 0.0019) | 0.8467 (-0.0174 ± 0.0023) | 0.6828 (-0.0106 ± 0.0030) | 0.7726 (-0.0246 ± 0.0036) | 0.1064 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7877 (-0.0016 ± 0.0015) | 0.8630 (-0.0011 ± 0.0017) | 0.6921 (-0.0013 ± 0.0023) | 0.7964 (-0.0008 ± 0.0027) | 0.0974 ± 0.0012 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7296 (-0.0598 ± 0.0039) | 0.7683 (-0.0959 ± 0.0046) | 0.6003 (-0.0931 ± 0.0061) | 0.6545 (-0.1428 ± 0.0069) | 0.2108 ± 0.0015 |

### AAAI: flags outside the fixed points

A quantization scenario better than its float anchor by more than its band and 2 sd; correct-hit pull RMS outside 1 ± 0.15 (all surfaces); d0 or z0 pull RMS outside 1 ± 0.15 and more than 0.03 further from 1 than its float anchor (whose own pulls are outside, like those of "unquantized, no cluster limit").

- x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.983 [0.982, 0.984], 12.9 sd)
- x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.979 [0.977, 0.981], 11.7 sd)
- x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 0.999], 2.3 sd)
- x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.997], 2.4 sd)
- x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.991 [0.989, 0.993], 4.8 sd)
- x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.992 [0.990, 0.993], 5.0 sd)
- x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.994, 0.996], 3.9 sd)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.984 [0.982, 0.985], 11.4 sd)
- x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.979 [0.978, 0.982], 11.6 sd)
- x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.993 [0.991, 0.995], 3.8 sd)
- x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.998 [0.996, 0.999], 2.1 sd)
- x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.997], 2.6 sd)
- x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.994 [0.992, 0.997], 2.5 sd)

