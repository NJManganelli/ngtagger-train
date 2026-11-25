## AAAI: scans, allocations, controls

Run 2026-11-17 21:20 CST. Quantization scenarios analysed: 123 of 123 (complete on all five scan files). Prompt tracks unless stated: n = 73,135. Widths = 68 % of |delivered − true| about zero in µm ± bootstrap sd; ratios with 68 % paired bootstrap bands. In-sample; the angles are placeholders.

### AAAI: scan of y, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y 600um / alpha F / beta F | 175.2 ± 0.7 | 102.9 ± 0.8 | 5.059 [5.030, 5.091] | 1.249 [1.241, 1.257] | 4.928 [4.904, 4.958] | 1.224 [1.216, 1.232] | 600 / 2 / 4 | 1.24 / 1.19 | 511 / 1231 | 0.9221 ± 0.0012 | 0.0358 / 0.0277 | 0.5583 |
| x F / y 300um / alpha F / beta F | 116.0 ± 0.5 | 92.1 ± 0.8 | 3.350 [3.331, 3.368] | 1.117 [1.110, 1.123] | 3.263 [3.247, 3.281] | 1.094 [1.089, 1.101] | 300 / 3 / 5 | 1.18 / 1.17 | 407 / 1220 | 0.9240 ± 0.0011 | 0.0280 / 0.0229 | 0.3868 |
| x F / y 150um / alpha F / beta F | 78.4 ± 0.3 | 86.8 ± 0.7 | 2.264 [2.252, 2.276] | 1.053 [1.047, 1.058] | 2.205 [2.195, 2.218] | 1.031 [1.026, 1.037] | 150 / 4 / 6 | 1.15 / 1.18 | 399 / 1326 | 0.9224 ± 0.0011 | 0.0248 / 0.0209 | 0.2174 |
| x F / y 75um / alpha F / beta F | 55.5 ± 0.3 | 84.4 ± 0.7 | 1.604 [1.595, 1.611] | 1.024 [1.018, 1.029] | 1.562 [1.555, 1.569] | 1.003 [0.999, 1.008] | 75 / 5 / 7 | 1.17 / 1.20 | 430 / 1379 | 0.9198 ± 0.0012 | 0.0230 / 0.0199 | 0.1290 |
| x F / y 37.5um / alpha F / beta F | 43.5 ± 0.2 | 84.4 ± 0.6 | 1.254 [1.249, 1.260] | 1.024 [1.019, 1.027] | 1.222 [1.217, 1.228] | 1.003 [0.999, 1.006] | 37.5 / 6 / 8 | 1.19 / 1.21 | 452 / 1408 | 0.9164 ± 0.0012 | 0.0228 / 0.0196 | 0.1050 |
| x F / y 18.75um / alpha F / beta F | 37.7 ± 0.2 | 84.3 ± 0.7 | 1.088 [1.084, 1.092] | 1.023 [1.018, 1.026] | 1.060 [1.056, 1.063] | 1.002 [0.999, 1.004] | 18.8 / 7 / 9 | 1.20 / 1.22 | 458 / 1438 | 0.9139 ± 0.0012 | 0.0226 / 0.0196 | 0.1007 |
| x F / y 9.375um / alpha F / beta F | 36.1 ± 0.2 | 83.9 ± 0.7 | 1.043 [1.040, 1.047] | 1.018 [1.015, 1.022] | 1.016 [1.014, 1.019] | 0.998 [0.996, 1.001] | 9.38 / 8 / 10 | 1.21 / 1.22 | 465 / 1448 | 0.9126 ± 0.0012 | 0.0227 / 0.0195 | 0.0993 |
| x F / y 4.6875um / alpha F / beta F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.029 [1.027, 1.033] | 1.020 [1.017, 1.024] | 1.002 [1.001, 1.005] | 1.000 [0.999, 1.002] | 4.69 / 9 / 11 | 1.21 / 1.22 | 464 / 1444 | 0.9125 ± 0.0012 | 0.0227 / 0.0195 | 0.0992 |
| x F / y 2.34375um / alpha F / beta F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.028 [1.025, 1.031] | 1.020 [1.016, 1.023] | 1.001 [1.000, 1.003] | 0.999 [0.998, 1.000] | 2.34 / 10 / 12 | 1.22 / 1.22 | 466 / 1448 | 0.9124 ± 0.0012 | 0.0227 / 0.0195 | 0.0997 |

### AAAI: scan of y, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 600um / alpha 4b / beta 4b | 178.6 ± 0.7 | 131.5 ± 0.8 | 5.155 [5.126, 5.186] | 1.596 [1.585, 1.608] | 5.021 [4.996, 5.052] | 1.564 [1.553, 1.577] | 600 / 2 / 4 | 1.18 / 1.16 | 497 / 1253 | 0.9246 ± 0.0011 | 0.0429 / 0.0320 | 0.5692 |
| x 150um / y 300um / alpha 4b / beta 4b | 116.4 ± 0.4 | 123.7 ± 0.7 | 3.362 [3.345, 3.380] | 1.501 [1.491, 1.511] | 3.275 [3.262, 3.292] | 1.470 [1.461, 1.481] | 300 / 3 / 5 | 1.14 / 1.15 | 393 / 1225 | 0.9282 ± 0.0011 | 0.0332 / 0.0258 | 0.3894 |
| 4/4/4/4, sub-area | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 150 / 4 / 6 | 1.13 / 1.16 | 355 / 1270 | 0.9282 ± 0.0011 | 0.0280 / 0.0225 | 0.2146 |
| x 150um / y 75um / alpha 4b / beta 4b | 55.1 ± 0.3 | 119.8 ± 0.6 | 1.590 [1.582, 1.598] | 1.454 [1.444, 1.464] | 1.548 [1.542, 1.556] | 1.424 [1.415, 1.435] | 75 / 5 / 7 | 1.16 / 1.17 | 401 / 1334 | 0.9257 ± 0.0012 | 0.0254 / 0.0213 | 0.1265 |
| x 150um / y 37.5um / alpha 4b / beta 4b | 43.1 ± 0.2 | 119.2 ± 0.6 | 1.245 [1.240, 1.250] | 1.447 [1.437, 1.457] | 1.213 [1.208, 1.218] | 1.417 [1.408, 1.428] | 37.5 / 6 / 8 | 1.18 / 1.17 | 428 / 1366 | 0.9231 ± 0.0012 | 0.0250 / 0.0210 | 0.1024 |
| x 150um / y 18.75um / alpha 4b / beta 4b | 37.3 ± 0.2 | 119.3 ± 0.6 | 1.078 [1.074, 1.082] | 1.447 [1.437, 1.457] | 1.050 [1.047, 1.054] | 1.418 [1.409, 1.428] | 18.8 / 7 / 9 | 1.20 / 1.17 | 431 / 1383 | 0.9211 ± 0.0012 | 0.0244 / 0.0207 | 0.0977 |
| x 150um / y 9.375um / alpha 4b / beta 4b | 35.8 ± 0.2 | 119.3 ± 0.6 | 1.034 [1.030, 1.037] | 1.448 [1.438, 1.458] | 1.007 [1.004, 1.010] | 1.419 [1.409, 1.429] | 9.38 / 8 / 10 | 1.21 / 1.17 | 436 / 1383 | 0.9202 ± 0.0012 | 0.0244 / 0.0207 | 0.0966 |
| x 150um / y 4.6875um / alpha 4b / beta 4b | 35.3 ± 0.2 | 119.5 ± 0.5 | 1.020 [1.017, 1.023] | 1.450 [1.440, 1.460] | 0.993 [0.992, 0.996] | 1.420 [1.411, 1.431] | 4.69 / 9 / 11 | 1.21 / 1.17 | 435 / 1390 | 0.9197 ± 0.0012 | 0.0244 / 0.0207 | 0.0963 |
| x 150um / y 2.34375um / alpha 4b / beta 4b | 35.3 ± 0.2 | 119.4 ± 0.6 | 1.020 [1.017, 1.023] | 1.448 [1.439, 1.458] | 0.993 [0.992, 0.996] | 1.419 [1.409, 1.429] | 2.34 / 10 / 12 | 1.21 / 1.17 | 435 / 1392 | 0.9197 ± 0.0012 | 0.0245 / 0.0207 | 0.0965 |
| x 150um / y 1.17188um / alpha 4b / beta 4b | 35.3 ± 0.2 | 119.4 ± 0.6 | 1.018 [1.015, 1.021] | 1.449 [1.439, 1.459] | 0.992 [0.990, 0.994] | 1.419 [1.410, 1.431] | 1.17 / 11 / 13 | 1.21 / 1.17 | 435 / 1394 | 0.9196 ± 0.0012 | 0.0245 / 0.0207 | 0.0962 |
| x 150um / y F / alpha 4b / beta 4b | 35.2 ± 0.2 | 119.3 ± 0.6 | 1.017 [1.014, 1.020] | 1.448 [1.438, 1.458] | 0.991 [0.989, 0.993] | 1.419 [1.410, 1.430] | unquantized | 1.21 / 1.17 | 434 / 1392 | 0.9196 ± 0.0012 | 0.0245 / 0.0207 | 0.0964 |

### AAAI: scan of x, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y F / alpha F / beta F | 35.4 ± 0.2 | 244.6 ± 1.1 | 1.021 [1.018, 1.024] | 2.968 [2.945, 2.989] | 0.995 [0.993, 0.997] | 2.907 [2.884, 2.932] | 600 / 2 / 4 | 1.22 / 1.12 | 417 / 1442 | 0.9209 ± 0.0012 | 0.0285 / 0.0238 | 0.0960 |
| x 300um / y F / alpha F / beta F | 35.2 ± 0.2 | 164.2 ± 0.8 | 1.017 [1.014, 1.020] | 1.993 [1.978, 2.007] | 0.990 [0.989, 0.993] | 1.952 [1.938, 1.968] | 300 / 3 / 5 | 1.22 / 1.14 | 431 / 1368 | 0.9209 ± 0.0012 | 0.0249 / 0.0213 | 0.0963 |
| x 150um / y F / alpha F / beta F | 35.2 ± 0.2 | 119.3 ± 0.6 | 1.017 [1.015, 1.020] | 1.447 [1.437, 1.458] | 0.991 [0.990, 0.993] | 1.417 [1.409, 1.429] | 150 / 4 / 6 | 1.22 / 1.17 | 446 / 1373 | 0.9189 ± 0.0012 | 0.0234 / 0.0203 | 0.0966 |
| x 75um / y F / alpha F / beta F | 35.4 ± 0.2 | 95.8 ± 0.7 | 1.021 [1.018, 1.023] | 1.162 [1.156, 1.168] | 0.994 [0.993, 0.996] | 1.138 [1.133, 1.145] | 75 / 5 / 7 | 1.22 / 1.19 | 452 / 1391 | 0.9166 ± 0.0012 | 0.0224 / 0.0197 | 0.0976 |
| x 37.5um / y F / alpha F / beta F | 35.5 ± 0.2 | 87.5 ± 0.6 | 1.025 [1.022, 1.027] | 1.062 [1.056, 1.066] | 0.998 [0.997, 0.999] | 1.040 [1.036, 1.044] | 37.5 / 6 / 8 | 1.22 / 1.21 | 462 / 1427 | 0.9140 ± 0.0012 | 0.0227 / 0.0196 | 0.0988 |
| x 18.75um / y F / alpha F / beta F | 35.5 ± 0.2 | 84.7 ± 0.6 | 1.025 [1.023, 1.028] | 1.028 [1.024, 1.032] | 0.998 [0.998, 1.000] | 1.007 [1.005, 1.011] | 18.8 / 7 / 9 | 1.22 / 1.22 | 465 / 1447 | 0.9129 ± 0.0012 | 0.0226 / 0.0195 | 0.0993 |
| x 9.375um / y F / alpha F / beta F | 35.5 ± 0.2 | 84.4 ± 0.7 | 1.025 [1.022, 1.028] | 1.024 [1.020, 1.028] | 0.999 [0.998, 0.999] | 1.003 [1.001, 1.006] | 9.38 / 8 / 10 | 1.22 / 1.22 | 464 / 1448 | 0.9125 ± 0.0012 | 0.0227 / 0.0195 | 0.0994 |

### AAAI: scan of x, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y 150um / alpha 4b / beta 4b | 78.6 ± 0.3 | 245.6 ± 1.1 | 2.270 [2.259, 2.283] | 2.981 [2.958, 3.003] | 2.211 [2.202, 2.224] | 2.920 [2.896, 2.946] | 600 / 2 / 4 | 1.14 / 1.13 | 353 / 1351 | 0.9269 ± 0.0011 | 0.0381 / 0.0292 | 0.2165 |
| x 300um / y 150um / alpha 4b / beta 4b | 78.3 ± 0.3 | 165.5 ± 0.8 | 2.261 [2.249, 2.272] | 2.009 [1.993, 2.024] | 2.202 [2.192, 2.214] | 1.968 [1.953, 1.984] | 300 / 3 / 5 | 1.13 / 1.14 | 357 / 1276 | 0.9289 ± 0.0011 | 0.0314 / 0.0248 | 0.2150 |
| 4/4/4/4, sub-area | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 150 / 4 / 6 | 1.13 / 1.16 | 355 / 1270 | 0.9282 ± 0.0011 | 0.0280 / 0.0225 | 0.2146 |
| x 75um / y 150um / alpha 4b / beta 4b | 78.3 ± 0.3 | 97.4 ± 0.7 | 2.261 [2.249, 2.272] | 1.182 [1.175, 1.188] | 2.202 [2.192, 2.213] | 1.157 [1.151, 1.165] | 75 / 5 / 7 | 1.14 / 1.17 | 372 / 1306 | 0.9259 ± 0.0011 | 0.0266 / 0.0217 | 0.2158 |
| x 37.5um / y 150um / alpha 4b / beta 4b | 78.4 ± 0.3 | 89.7 ± 0.7 | 2.264 [2.252, 2.275] | 1.089 [1.082, 1.094] | 2.205 [2.195, 2.217] | 1.067 [1.061, 1.073] | 37.5 / 6 / 8 | 1.14 / 1.18 | 385 / 1318 | 0.9240 ± 0.0011 | 0.0263 / 0.0214 | 0.2159 |
| x 18.75um / y 150um / alpha 4b / beta 4b | 78.4 ± 0.3 | 87.4 ± 0.7 | 2.265 [2.252, 2.277] | 1.060 [1.054, 1.065] | 2.206 [2.195, 2.218] | 1.038 [1.033, 1.044] | 18.8 / 7 / 9 | 1.15 / 1.19 | 394 / 1329 | 0.9230 ± 0.0011 | 0.0260 / 0.0213 | 0.2176 |
| x 9.375um / y 150um / alpha 4b / beta 4b | 78.5 ± 0.3 | 87.1 ± 0.7 | 2.266 [2.254, 2.277] | 1.057 [1.051, 1.062] | 2.207 [2.197, 2.218] | 1.036 [1.030, 1.041] | 9.38 / 8 / 10 | 1.15 / 1.19 | 394 / 1337 | 0.9227 ± 0.0011 | 0.0261 / 0.0213 | 0.2174 |
| x 4.6875um / y 150um / alpha 4b / beta 4b | 78.4 ± 0.3 | 86.8 ± 0.7 | 2.264 [2.253, 2.275] | 1.054 [1.047, 1.058] | 2.205 [2.196, 2.217] | 1.032 [1.026, 1.037] | 4.69 / 9 / 11 | 1.15 / 1.19 | 390 / 1326 | 0.9226 ± 0.0011 | 0.0261 / 0.0212 | 0.2178 |
| x F / y 150um / alpha 4b / beta 4b | 78.4 ± 0.3 | 86.8 ± 0.7 | 2.263 [2.252, 2.275] | 1.053 [1.048, 1.058] | 2.204 [2.195, 2.216] | 1.032 [1.027, 1.038] | unquantized | 1.15 / 1.19 | 392 / 1328 | 0.9227 ± 0.0011 | 0.0260 / 0.0212 | 0.2175 |

### AAAI: scan of alpha, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha 0 / beta F | 35.7 ± 0.2 | 84.8 ± 0.7 | 1.030 [1.027, 1.032] | 1.029 [1.025, 1.032] | 1.003 [1.002, 1.005] | 1.008 [1.006, 1.011] | not sent | 1.22 / 1.23 | 488 / 1601 | 0.9095 ± 0.0012 | 0.0281 / 0.0214 | 0.1014 |
| x F / y F / alpha 2b / beta F | 35.6 ± 0.2 | 84.6 ± 0.7 | 1.027 [1.024, 1.029] | 1.026 [1.022, 1.029] | 1.000 [0.999, 1.002] | 1.005 [1.003, 1.007] | 2 | 1.22 / 1.22 | 460 / 1492 | 0.9111 ± 0.0012 | 0.0265 / 0.0206 | 0.1000 |
| x F / y F / alpha 3b / beta F | 35.5 ± 0.2 | 84.2 ± 0.7 | 1.026 [1.023, 1.028] | 1.022 [1.018, 1.025] | 0.999 [0.998, 1.000] | 1.001 [1.000, 1.003] | 3 | 1.22 / 1.23 | 464 / 1463 | 0.9122 ± 0.0012 | 0.0247 / 0.0201 | 0.0997 |
| x F / y F / alpha 4b / beta F | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.025 [1.022, 1.027] | 1.020 [1.016, 1.023] | 0.998 [0.997, 0.999] | 0.999 [0.998, 1.001] | 4 | 1.21 / 1.22 | 456 / 1437 | 0.9129 ± 0.0012 | 0.0237 / 0.0198 | 0.0989 |
| x F / y F / alpha 5b / beta F | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.026 [1.023, 1.028] | 1.021 [1.017, 1.024] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.001] | 5 | 1.22 / 1.22 | 464 / 1448 | 0.9127 ± 0.0012 | 0.0228 / 0.0195 | 0.0993 |
| x F / y F / alpha 6b / beta F | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.026 [1.023, 1.028] | 1.021 [1.017, 1.024] | 0.999 [0.999, 1.000] | 1.000 [1.000, 1.001] | 6 | 1.22 / 1.22 | 463 / 1447 | 0.9125 ± 0.0012 | 0.0227 / 0.0195 | 0.0991 |
| x F / y F / alpha 7b / beta F | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.026 [1.023, 1.028] | 1.021 [1.017, 1.024] | 1.000 [0.999, 1.000] | 1.000 [1.000, 1.001] | 7 | 1.22 / 1.22 | 463 / 1443 | 0.9125 ± 0.0012 | 0.0226 / 0.0195 | 0.0992 |

### AAAI: scan of alpha, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 0 / beta 4b | 78.8 ± 0.3 | 121.6 ± 0.7 | 2.275 [2.264, 2.287] | 1.476 [1.466, 1.486] | 2.216 [2.207, 2.228] | 1.445 [1.436, 1.457] | not sent | 1.14 / 1.17 | 398 / 1405 | 0.9217 ± 0.0011 | 0.0360 / 0.0250 | 0.2184 |
| x 150um / y 150um / alpha 2b / beta 4b | 78.4 ± 0.3 | 121.3 ± 0.7 | 2.265 [2.253, 2.277] | 1.471 [1.461, 1.482] | 2.206 [2.197, 2.219] | 1.441 [1.432, 1.452] | 2 | 1.14 / 1.16 | 372 / 1333 | 0.9249 ± 0.0011 | 0.0324 / 0.0238 | 0.2156 |
| x 150um / y 150um / alpha 3b / beta 4b | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.262 [2.250, 2.274] | 1.462 [1.452, 1.472] | 2.203 [2.194, 2.215] | 1.432 [1.423, 1.443] | 3 | 1.13 / 1.16 | 362 / 1304 | 0.9272 ± 0.0011 | 0.0299 / 0.0231 | 0.2150 |
| 4/4/4/4, sub-area | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 4 | 1.13 / 1.16 | 355 / 1270 | 0.9282 ± 0.0011 | 0.0280 / 0.0225 | 0.2146 |
| x 150um / y 150um / alpha 5b / beta 4b | 78.2 ± 0.3 | 120.2 ± 0.7 | 2.258 [2.247, 2.270] | 1.459 [1.449, 1.469] | 2.200 [2.190, 2.212] | 1.429 [1.419, 1.440] | 5 | 1.13 / 1.15 | 359 / 1264 | 0.9282 ± 0.0011 | 0.0271 / 0.0222 | 0.2142 |
| x 150um / y 150um / alpha 6b / beta 4b | 78.3 ± 0.3 | 120.2 ± 0.7 | 2.261 [2.248, 2.272] | 1.459 [1.449, 1.469] | 2.202 [2.192, 2.214] | 1.429 [1.420, 1.440] | 6 | 1.13 / 1.15 | 362 / 1268 | 0.9281 ± 0.0011 | 0.0266 / 0.0221 | 0.2147 |
| x 150um / y 150um / alpha 7b / beta 4b | 78.3 ± 0.3 | 120.3 ± 0.7 | 2.260 [2.248, 2.271] | 1.460 [1.449, 1.469] | 2.201 [2.191, 2.212] | 1.430 [1.420, 1.440] | 7 | 1.13 / 1.15 | 362 / 1265 | 0.9281 ± 0.0011 | 0.0265 / 0.0220 | 0.2146 |
| x 150um / y 150um / alpha F / beta 4b | 78.3 ± 0.3 | 120.3 ± 0.7 | 2.261 [2.249, 2.273] | 1.460 [1.450, 1.470] | 2.202 [2.193, 2.214] | 1.430 [1.420, 1.441] | unquantized | 1.13 / 1.15 | 363 / 1266 | 0.9279 ± 0.0011 | 0.0267 / 0.0220 | 0.2149 |

### AAAI: scan of beta (bending angle), others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha F / beta 0 | 35.6 ± 0.2 | 84.4 ± 0.7 | 1.028 [1.025, 1.030] | 1.024 [1.020, 1.027] | 1.001 [1.000, 1.003] | 1.003 [1.001, 1.005] | not sent | 1.22 / 1.22 | 488 / 1566 | 0.9113 ± 0.0012 | 0.0235 / 0.0207 | 0.1008 |
| x F / y F / alpha F / beta 2b | 35.5 ± 0.2 | 84.6 ± 0.7 | 1.026 [1.023, 1.029] | 1.027 [1.023, 1.030] | 1.000 [0.998, 1.001] | 1.006 [1.004, 1.008] | 2 | 1.22 / 1.22 | 480 / 1516 | 0.9118 ± 0.0012 | 0.0233 / 0.0202 | 0.1003 |
| x F / y F / alpha F / beta 3b | 35.5 ± 0.2 | 83.9 ± 0.7 | 1.026 [1.023, 1.028] | 1.018 [1.014, 1.021] | 0.999 [0.998, 1.000] | 0.997 [0.996, 1.000] | 3 | 1.22 / 1.22 | 467 / 1462 | 0.9122 ± 0.0012 | 0.0230 / 0.0198 | 0.0997 |
| x F / y F / alpha F / beta 4b | 35.5 ± 0.2 | 84.3 ± 0.7 | 1.026 [1.023, 1.028] | 1.023 [1.018, 1.025] | 0.999 [0.999, 1.000] | 1.002 [1.000, 1.003] | 4 | 1.22 / 1.22 | 461 / 1455 | 0.9125 ± 0.0012 | 0.0228 / 0.0196 | 0.0994 |
| x F / y F / alpha F / beta 5b | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.026 [1.022, 1.028] | 1.021 [1.017, 1.024] | 0.999 [0.998, 0.999] | 1.000 [0.999, 1.001] | 5 | 1.22 / 1.22 | 466 / 1442 | 0.9125 ± 0.0012 | 0.0227 / 0.0196 | 0.0994 |
| x F / y F / alpha F / beta 6b | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.025 [1.022, 1.028] | 1.021 [1.017, 1.024] | 0.999 [0.998, 0.999] | 1.000 [0.999, 1.001] | 6 | 1.22 / 1.22 | 464 / 1447 | 0.9126 ± 0.0012 | 0.0228 / 0.0196 | 0.0993 |
| x F / y F / alpha F / beta 7b | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.026 [1.023, 1.028] | 1.021 [1.016, 1.024] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.000] | 7 | 1.22 / 1.22 | 467 / 1454 | 0.9125 ± 0.0012 | 0.0228 / 0.0196 | 0.0995 |

### AAAI: scan of beta (bending angle), others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 4b / beta 0 | 78.7 ± 0.3 | 120.6 ± 0.7 | 2.271 [2.258, 2.282] | 1.464 [1.455, 1.475] | 2.212 [2.201, 2.224] | 1.434 [1.425, 1.446] | not sent | 1.13 / 1.16 | 402 / 1322 | 0.9270 ± 0.0011 | 0.0286 / 0.0234 | 0.2171 |
| x 150um / y 150um / alpha 4b / beta 2b | 78.5 ± 0.3 | 120.7 ± 0.7 | 2.265 [2.253, 2.277] | 1.465 [1.456, 1.476] | 2.207 [2.197, 2.218] | 1.435 [1.426, 1.447] | 2 | 1.13 / 1.16 | 394 / 1310 | 0.9272 ± 0.0011 | 0.0284 / 0.0232 | 0.2159 |
| x 150um / y 150um / alpha 4b / beta 3b | 78.3 ± 0.3 | 120.5 ± 0.7 | 2.261 [2.249, 2.273] | 1.462 [1.452, 1.472] | 2.202 [2.192, 2.214] | 1.432 [1.423, 1.444] | 3 | 1.13 / 1.15 | 362 / 1275 | 0.9279 ± 0.0011 | 0.0283 / 0.0227 | 0.2153 |
| 4/4/4/4, sub-area | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 4 | 1.13 / 1.16 | 355 / 1270 | 0.9282 ± 0.0011 | 0.0280 / 0.0225 | 0.2146 |
| x 150um / y 150um / alpha 4b / beta 5b | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.249, 2.273] | 1.461 [1.451, 1.471] | 2.202 [2.192, 2.214] | 1.431 [1.422, 1.442] | 5 | 1.13 / 1.16 | 365 / 1270 | 0.9279 ± 0.0011 | 0.0281 / 0.0226 | 0.2148 |
| x 150um / y 150um / alpha 4b / beta 6b | 78.2 ± 0.3 | 120.4 ± 0.7 | 2.259 [2.248, 2.271] | 1.461 [1.451, 1.471] | 2.200 [2.191, 2.213] | 1.431 [1.421, 1.442] | 6 | 1.13 / 1.15 | 363 / 1268 | 0.9283 ± 0.0011 | 0.0280 / 0.0225 | 0.2145 |
| x 150um / y 150um / alpha 4b / beta 7b | 78.2 ± 0.3 | 120.4 ± 0.7 | 2.259 [2.247, 2.271] | 1.460 [1.451, 1.470] | 2.200 [2.191, 2.213] | 1.431 [1.421, 1.442] | 7 | 1.13 / 1.16 | 366 / 1276 | 0.9280 ± 0.0011 | 0.0280 / 0.0227 | 0.2146 |
| x 150um / y 150um / alpha 4b / beta F | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.248, 2.272] | 1.461 [1.451, 1.471] | 2.201 [2.192, 2.213] | 1.431 [1.422, 1.442] | unquantized | 1.13 / 1.16 | 365 / 1270 | 0.9278 ± 0.0011 | 0.0280 / 0.0226 | 0.2147 |

### AAAI: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 8) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 5 (median 5) | 7 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.223, upper 90 % bound 1.230) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.289, upper 90 % bound 1.302) | more than 7 bits (ratio at 7 bits 1.763, upper 90 % bound 1.801) | more than 7 bits (ratio at 7 bits 1.179, upper 90 % bound 1.190) | more than 7 bits (ratio at 7 bits 1.666, upper 90 % bound 1.727) | more than 7 bits (ratio at 7 bits 1.116, upper 90 % bound 1.129) | more than 7 bits (ratio at 7 bits 1.470, upper 90 % bound 1.555) | more than 7 bits (ratio at 7 bits 1.313, upper 90 % bound 1.351) | more than 7 bits (ratio at 7 bits 1.581, upper 90 % bound 1.659) | more than 7 bits (ratio at 7 bits 1.192, upper 90 % bound 1.228) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.146, upper 90 % bound 1.156) | more than 7 bits (ratio at 7 bits 1.613, upper 90 % bound 1.659) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.077, upper 90 % bound 1.111) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- alpha, prompt, |eta| 1.8-2.4, pT >= 5 GeV: 6 bits worse than 5 by 0.019 (2.1 sd)

### AAAI: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.7 ± 0.2 | 84.8 ± 0.7 | 1.030 [1.027, 1.032] | 1.029 [1.025, 1.032] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.7 ± 0.2 | 88.5 ± 0.7 | 1.261 [1.256, 1.267] | 1.074 [1.068, 1.079] | 1.225 [1.220, 1.230] | 1.044 [1.038, 1.049] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.6 ± 0.2 | 88.1 ± 0.7 | 1.258 [1.253, 1.264] | 1.069 [1.064, 1.075] | 1.222 [1.217, 1.227] | 1.039 [1.034, 1.044] |
| bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 87.9 ± 0.6 | 1.258 [1.253, 1.265] | 1.066 [1.061, 1.072] | 1.222 [1.217, 1.228] | 1.036 [1.032, 1.041] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.6 ± 0.2 | 88.1 ± 0.7 | 1.259 [1.253, 1.265] | 1.069 [1.064, 1.074] | 1.223 [1.218, 1.228] | 1.039 [1.034, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.259 [1.253, 1.265] | 1.068 [1.063, 1.073] | 1.223 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.259 [1.253, 1.265] | 1.068 [1.063, 1.073] | 1.223 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 150um / y 150um / alpha 0 / beta 4b | 78.8 ± 0.3 | 121.6 ± 0.7 | 2.275 [2.264, 2.287] | 1.476 [1.466, 1.486] | 2.210 [2.199, 2.221] | 1.434 [1.425, 1.444] |
| x 75um / y 75um / alpha 0 / beta 4b | 55.6 ± 0.3 | 96.3 ± 0.6 | 1.605 [1.596, 1.612] | 1.169 [1.163, 1.176] | 1.559 [1.551, 1.565] | 1.136 [1.130, 1.143] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 37.8 ± 0.2 | 85.2 ± 0.7 | 1.090 [1.086, 1.094] | 1.033 [1.029, 1.037] | 1.059 [1.055, 1.062] | 1.004 [1.001, 1.008] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.2 ± 0.2 | 84.9 ± 0.7 | 1.046 [1.043, 1.050] | 1.030 [1.026, 1.034] | 1.016 [1.013, 1.019] | 1.001 [0.999, 1.004] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 43.8 ± 0.2 | 88.6 ± 0.7 | 1.265 [1.259, 1.270] | 1.075 [1.070, 1.081] | 1.228 [1.223, 1.233] | 1.045 [1.040, 1.050] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.7 ± 0.2 | 88.1 ± 0.7 | 1.261 [1.256, 1.268] | 1.069 [1.064, 1.075] | 1.225 [1.220, 1.231] | 1.039 [1.035, 1.044] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.258 [1.253, 1.265] | 1.068 [1.063, 1.074] | 1.222 [1.217, 1.228] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.6 ± 0.2 | 88.0 ± 0.6 | 1.259 [1.253, 1.265] | 1.068 [1.063, 1.073] | 1.223 [1.218, 1.228] | 1.038 [1.033, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.6 ± 0.2 | 88.1 ± 0.7 | 1.259 [1.254, 1.265] | 1.069 [1.063, 1.074] | 1.223 [1.218, 1.229] | 1.038 [1.034, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.259 [1.254, 1.265] | 1.068 [1.063, 1.074] | 1.223 [1.218, 1.229] | 1.038 [1.034, 1.043] |
| bending-angle only 6/6/0/4, whole sensor | 78.8 ± 0.3 | 121.6 ± 0.7 | 2.275 [2.264, 2.287] | 1.476 [1.466, 1.486] | 2.210 [2.199, 2.221] | 1.434 [1.425, 1.444] |

### AAAI: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 55.3 ± 0.3 | 95.8 ± 0.6 | 1.596 [1.588, 1.604] | 1.163 [1.156, 1.169] | 1.554 [1.548, 1.562] | 1.139 [1.133, 1.147] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.5 ± 0.2 | 87.9 ± 0.6 | 1.256 [1.250, 1.262] | 1.067 [1.062, 1.072] | 1.223 [1.219, 1.229] | 1.045 [1.041, 1.051] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.4 ± 0.2 | 95.9 ± 0.6 | 1.252 [1.246, 1.257] | 1.164 [1.157, 1.170] | 1.219 [1.215, 1.225] | 1.140 [1.134, 1.147] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 43.1 ± 0.2 | 119.4 ± 0.6 | 1.246 [1.240, 1.251] | 1.449 [1.439, 1.458] | 1.213 [1.209, 1.219] | 1.419 [1.410, 1.430] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.5 ± 0.2 | 119.7 ± 0.6 | 1.082 [1.077, 1.086] | 1.452 [1.442, 1.462] | 1.053 [1.050, 1.057] | 1.423 [1.414, 1.434] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.7 ± 0.2 | 96.0 ± 0.6 | 1.087 [1.083, 1.091] | 1.165 [1.159, 1.172] | 1.059 [1.056, 1.063] | 1.142 [1.136, 1.149] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 37.8 ± 0.2 | 88.0 ± 0.6 | 1.092 [1.088, 1.096] | 1.068 [1.063, 1.073] | 1.063 [1.060, 1.067] | 1.046 [1.042, 1.051] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 87.9 ± 0.6 | 1.258 [1.253, 1.265] | 1.066 [1.061, 1.072] | 1.226 [1.221, 1.232] | 1.044 [1.041, 1.051] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 37.9 ± 0.2 | 85.8 ± 0.7 | 1.096 [1.091, 1.099] | 1.041 [1.036, 1.045] | 1.067 [1.064, 1.070] | 1.020 [1.016, 1.024] | 0.00 / 0.69 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.5 ± 0.2 | 85.9 ± 0.7 | 1.055 [1.052, 1.058] | 1.043 [1.039, 1.047] | 1.028 [1.025, 1.031] | 1.022 [1.019, 1.026] | 1.00 / 0.31 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 78.5 ± 0.3 | 120.6 ± 0.7 | 2.266 [2.254, 2.278] | 1.463 [1.453, 1.473] | 2.207 [2.197, 2.219] | 1.433 [1.424, 1.444] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 55.5 ± 0.3 | 96.1 ± 0.6 | 1.604 [1.595, 1.612] | 1.166 [1.159, 1.172] | 1.562 [1.555, 1.570] | 1.142 [1.135, 1.149] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.7 ± 0.2 | 88.3 ± 0.7 | 1.263 [1.257, 1.269] | 1.072 [1.066, 1.077] | 1.230 [1.225, 1.235] | 1.050 [1.045, 1.056] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.5 ± 0.2 | 96.2 ± 0.6 | 1.255 [1.250, 1.261] | 1.167 [1.161, 1.174] | 1.222 [1.218, 1.228] | 1.143 [1.138, 1.151] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 119.7 ± 0.6 | 1.249 [1.244, 1.255] | 1.452 [1.442, 1.462] | 1.216 [1.212, 1.222] | 1.422 [1.413, 1.433] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.6 ± 0.2 | 119.9 ± 0.6 | 1.085 [1.080, 1.088] | 1.454 [1.445, 1.464] | 1.057 [1.053, 1.060] | 1.425 [1.415, 1.436] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 37.8 ± 0.2 | 96.5 ± 0.7 | 1.091 [1.087, 1.095] | 1.171 [1.164, 1.177] | 1.063 [1.060, 1.066] | 1.147 [1.141, 1.154] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 37.8 ± 0.2 | 88.2 ± 0.6 | 1.092 [1.089, 1.096] | 1.070 [1.064, 1.075] | 1.064 [1.061, 1.068] | 1.048 [1.044, 1.053] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.6 ± 0.2 | 88.0 ± 0.7 | 1.258 [1.253, 1.265] | 1.068 [1.063, 1.074] | 1.226 [1.222, 1.232] | 1.046 [1.042, 1.052] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 37.9 ± 0.2 | 85.9 ± 0.7 | 1.096 [1.092, 1.099] | 1.043 [1.039, 1.047] | 1.067 [1.064, 1.071] | 1.021 [1.018, 1.026] | – |

### AAAI: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 78.5 ± 0.3 | 1.003 [1.003, 1.004] | 121.0 ± 0.7 | 1.005 [1.004, 1.007] | 0.9241 (0.9282) |
| flagged angles unusable | 4/4/4/4, sub-area | 78.3 ± 0.3 | 1.000 [1.000, 1.001] | 120.5 ± 0.7 | 1.001 [1.000, 1.002] | 0.9283 (0.9282) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 77.6 ± 0.3 | 0.992 [0.991, 0.993] | 119.0 ± 0.7 | 0.988 [0.987, 0.990] | 0.9417 (0.9282) |
| cap of three chosen at random (the first scan's rule) | 4/4/4/4, sub-area | 78.6 ± 0.3 | 1.004 [1.004, 1.006] | 121.1 ± 0.8 | 1.006 [1.004, 1.007] | 0.9226 (0.9282) |
| one global angle range | 4/4/4/4, sub-area | 78.5 ± 0.3 | 1.003 [1.001, 1.004] | 120.6 ± 0.7 | 1.001 [0.999, 1.003] | 0.9274 (0.9282) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.7 ± 0.2 | 1.002 [1.001, 1.002] | 88.1 ± 0.7 | 1.002 [1.002, 1.003] | 0.9139 (0.9152) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 1.000 [1.000, 1.001] | 88.0 ± 0.6 | 1.001 [1.001, 1.002] | 0.9148 (0.9152) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 43.1 ± 0.2 | 0.989 [0.988, 0.990] | 86.8 ± 0.6 | 0.988 [0.986, 0.989] | 0.9288 (0.9152) |
| cap of three chosen at random (the first scan's rule) | bending-angle only 6/6/0/4, sub-area | 43.9 ± 0.2 | 1.006 [1.004, 1.007] | 88.5 ± 0.7 | 1.007 [1.005, 1.008] | 0.9096 (0.9152) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.6 ± 0.2 | 1.000 [0.999, 1.001] | 88.0 ± 0.7 | 1.002 [1.000, 1.003] | 0.9157 (0.9152) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.1 ± 0.2 | 0.987 [0.986, 0.989] | 82.8 ± 0.7 | 0.985 [0.984, 0.987] | 0.9260 (0.9124) |
| cap of three chosen at random (the first scan's rule) | network, float | 35.7 ± 0.2 | 1.004 [1.003, 1.005] | 84.6 ± 0.7 | 1.006 [1.004, 1.008] | 0.9068 (0.9124) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 182.2 ± 0.7 | 0.993 [0.991, 0.993] | 252.1 ± 1.3 | 0.991 [0.989, 0.992] | 0.9257 (0.9150) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.2 ± 0.2 | 0.988 [0.987, 0.989] | 83.5 ± 0.7 | 0.985 [0.983, 0.986] | 0.9230 (0.9095) |
| no angles at all, float positions (F/F/0/0) | network, float | 36.0 ± 0.2 | 1.012 [1.010, 1.014] | 85.6 ± 0.7 | 1.018 [1.016, 1.022] | 0.9059 (0.9124) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.5 ± 0.2 | 1.016 [1.014, 1.019] | 85.9 ± 0.7 | 1.003 [1.001, 1.006] | 0.9067 (0.9059) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 35.8 ± 0.2 | 1.007 [1.006, 1.009] | 85.4 ± 0.7 | 1.015 [1.013, 1.019] | 0.9066 (0.9124) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 35.9 ± 0.2 | 1.008 [1.006, 1.009] | 86.1 ± 0.7 | 1.016 [1.012, 1.018] | 0.9040 (0.9095) |

### AAAI: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.6 | 54.7 | -0.022 ± 0.004 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.3 | 71.5 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 91.0 | 92.3 | -0.014 ± 0.008 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.973 [0.969, 0.978] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.973 [0.968, 0.977] | |
| y step 150 um | z0, |eta| 0-1.1 | 46.6 | 46.8 | -0.004 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.2 | 106.0 | +0.002 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 271.6 | 270.8 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.993 [0.988, 0.997] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.990 [0.986, 0.996] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.6 | 33.6 | -0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.1 | 47.0 | +0.001 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 63.8 | 64.8 | -0.015 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.994 [0.989, 0.998] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 46.2 | 46.2 | -0.000 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 103.7 | 103.5 | +0.002 ± 0.004 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 263.6 | 263.2 | +0.001 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.996 [0.992, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.995, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.0 | 28.0 | +0.000 ± 0.000 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.6 | 42.6 | -0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 60.4 | 60.5 | -0.001 ± 0.003 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.000 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.001 [1.000, 1.003] | |
| x step 150 um | z0, |eta| 0-1.1 | 71.4 | 72.4 | -0.013 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 123.7 | 123.9 | -0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 287.5 | 289.0 | -0.005 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.988 [0.983, 0.993] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.987 [0.982, 0.991] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.0 | 28.1 | -0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.5 | 42.5 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 60.3 | 60.4 | -0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.998, 1.000] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 49.1 | 49.0 | +0.003 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 105.3 | 105.5 | -0.001 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 264.3 | 264.2 | +0.001 ± 0.004 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.997, 1.005] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.002] | |

### AAAI: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.8 (1.000 ± 0.000) | 15.8 (1.000 ± 0.000) | 36.4 (1.000 ± 0.000) | 16.6 (1.000 ± 0.000) | 20.8 (1.000 ± 0.000) | 34.2 (1.000 ± 0.000) | 1352.2 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.9 (1.003 ± 0.019) | 16.2 (1.025 ± 0.019) | 37.0 (1.015 ± 0.010) | 16.2 (0.979 ± 0.040) | 21.7 (1.045 ± 0.016) | 35.0 (1.023 ± 0.011) | 1353.6 (1.001 ± 0.005) |
| unquantized, no cluster limit, new angle table | 29.8 (0.998 ± 0.010) | 15.8 (1.000 ± 0.008) | 36.8 (1.010 ± 0.009) | 17.2 (1.040 ± 0.033) | 20.9 (1.006 ± 0.007) | 34.6 (1.011 ± 0.008) | 1351.5 (0.999 ± 0.013) |
| network, float | 30.8 (1.031 ± 0.026) | 17.6 (1.116 ± 0.029) | 37.5 (1.029 ± 0.017) | 16.3 (0.982 ± 0.045) | 22.6 (1.089 ± 0.022) | 35.4 (1.035 ± 0.017) | 1368.7 (1.012 ± 0.019) |
| 4/4/4/4, sub-area | 74.1 (2.482 ± 0.096) | 58.2 (3.691 ± 0.109) | 78.9 (2.168 ± 0.063) | 65.0 (3.925 ± 0.364) | 64.5 (3.105 ± 0.097) | 77.5 (2.266 ± 0.063) | 1363.4 (1.008 ± 0.023) |
| 4/4/4/4, whole sensor | 179.3 (6.009 ± 0.230) | 149.3 (9.462 ± 0.343) | 197.2 (5.418 ± 0.172) | 151.9 (9.173 ± 0.764) | 163.9 (7.885 ± 0.248) | 192.6 (5.631 ± 0.166) | 1429.4 (1.057 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.3 (1.350 ± 0.044) | 27.5 (1.742 ± 0.048) | 44.8 (1.231 ± 0.030) | 27.4 (1.654 ± 0.151) | 32.5 (1.566 ± 0.043) | 42.3 (1.237 ± 0.032) | 1327.5 (0.982 ± 0.022) |
| bending-angle only 6/6/0/4, whole sensor | 75.5 (2.530 ± 0.101) | 58.2 (3.689 ± 0.110) | 78.5 (2.156 ± 0.065) | 65.4 (3.953 ± 0.366) | 65.0 (3.127 ± 0.096) | 77.0 (2.250 ± 0.064) | 1312.5 (0.971 ± 0.024) |
| bending-angle only, float (F/F/0/F) | 30.8 (1.031 ± 0.026) | 17.3 (1.098 ± 0.031) | 37.6 (1.032 ± 0.017) | 16.2 (0.977 ± 0.044) | 22.6 (1.088 ± 0.022) | 35.4 (1.036 ± 0.016) | 1320.5 (0.977 ± 0.021) |
| positions only, float (F/F/0/0) | 31.3 (1.049 ± 0.027) | 17.0 (1.080 ± 0.030) | 37.1 (1.020 ± 0.015) | 16.5 (0.999 ± 0.048) | 22.5 (1.084 ± 0.022) | 35.4 (1.036 ± 0.015) | 1296.4 (0.959 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 52.4 (1.754 ± 0.064) | 40.1 (2.540 ± 0.074) | 57.3 (1.575 ± 0.044) | 38.8 (2.345 ± 0.185) | 44.3 (2.133 ± 0.060) | 55.0 (1.609 ± 0.044) | 1300.6 (0.962 ± 0.019) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 40.8 (1.366 ± 0.043) | 27.7 (1.757 ± 0.049) | 44.9 (1.233 ± 0.029) | 27.3 (1.648 ± 0.138) | 32.5 (1.566 ± 0.042) | 42.7 (1.250 ± 0.032) | 1345.2 (0.995 ± 0.018) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 40.2 (1.346 ± 0.044) | 27.6 (1.750 ± 0.052) | 44.6 (1.225 ± 0.028) | 28.3 (1.711 ± 0.145) | 32.5 (1.564 ± 0.041) | 42.8 (1.251 ± 0.030) | 1295.5 (0.958 ± 0.021) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 40.0 (1.340 ± 0.044) | 27.6 (1.747 ± 0.050) | 44.7 (1.227 ± 0.030) | 28.6 (1.728 ± 0.153) | 31.9 (1.535 ± 0.043) | 42.7 (1.247 ± 0.029) | 1295.5 (0.958 ± 0.020) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 32.8 (1.098 ± 0.035) | 20.7 (1.313 ± 0.042) | 38.9 (1.069 ± 0.022) | 20.8 (1.259 ± 0.083) | 25.5 (1.226 ± 0.033) | 36.8 (1.077 ± 0.023) | 1318.5 (0.975 ± 0.020) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 33.8 (1.131 ± 0.039) | 21.0 (1.328 ± 0.043) | 38.2 (1.049 ± 0.022) | 21.2 (1.282 ± 0.090) | 25.9 (1.245 ± 0.032) | 36.4 (1.063 ± 0.021) | 1336.5 (0.988 ± 0.019) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 34.2 (1.146 ± 0.040) | 20.7 (1.311 ± 0.039) | 38.5 (1.059 ± 0.021) | 20.4 (1.233 ± 0.084) | 25.7 (1.236 ± 0.032) | 36.4 (1.063 ± 0.022) | 1307.4 (0.967 ± 0.020) |
| bending-angle only 6/6/0/4, sub-area | 40.3 (1.350 ± 0.044) | 27.5 (1.742 ± 0.048) | 44.8 (1.231 ± 0.030) | 27.4 (1.654 ± 0.151) | 32.5 (1.566 ± 0.043) | 42.3 (1.237 ± 0.032) | 1327.5 (0.982 ± 0.022) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 33.9 (1.136 ± 0.037) | 20.8 (1.320 ± 0.041) | 38.7 (1.063 ± 0.022) | 21.6 (1.303 ± 0.095) | 25.7 (1.239 ± 0.032) | 36.5 (1.067 ± 0.021) | 1327.2 (0.982 ± 0.023) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 32.7 (1.095 ± 0.034) | 18.4 (1.163 ± 0.034) | 38.1 (1.045 ± 0.017) | 17.4 (1.053 ± 0.074) | 23.2 (1.116 ± 0.025) | 35.9 (1.048 ± 0.020) | 1295.6 (0.958 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (0.995 ± 0.021) | 16.5 (1.043 ± 0.022) | 36.8 (1.010 ± 0.016) | 16.0 (0.969 ± 0.042) | 21.6 (1.040 ± 0.017) | 34.8 (1.017 ± 0.017) | 1357.3 (1.004 ± 0.018) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 72.3 (2.422 ± 0.088) | 56.9 (3.607 ± 0.108) | 78.8 (2.165 ± 0.061) | 61.6 (3.723 ± 0.360) | 62.6 (3.013 ± 0.092) | 77.2 (2.256 ± 0.062) | 1364.2 (1.009 ± 0.022) |

### AAAI: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 63.2 (1.000 ± 0.000) | 40.2 (1.000 ± 0.000) | 89.1 (1.000 ± 0.000) | 40.6 (1.000 ± 0.000) | 48.5 (1.000 ± 0.000) | 82.7 (1.000 ± 0.000) | 3718.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 61.9 (0.980 ± 0.014) | 40.0 (0.994 ± 0.011) | 91.0 (1.021 ± 0.017) | 40.7 (1.002 ± 0.032) | 47.9 (0.986 ± 0.011) | 81.8 (0.989 ± 0.015) | 3718.0 (1.000 ± 0.005) |
| unquantized, no cluster limit, new angle table | 63.4 (1.004 ± 0.011) | 40.7 (1.011 ± 0.012) | 89.9 (1.009 ± 0.012) | 39.7 (0.978 ± 0.021) | 49.2 (1.014 ± 0.009) | 82.9 (1.002 ± 0.011) | 3743.5 (1.007 ± 0.019) |
| network, float | 63.7 (1.008 ± 0.023) | 41.8 (1.039 ± 0.020) | 89.7 (1.006 ± 0.022) | 41.2 (1.013 ± 0.043) | 50.9 (1.048 ± 0.017) | 82.4 (0.996 ± 0.019) | 3761.5 (1.012 ± 0.025) |
| 4/4/4/4, sub-area | 105.7 (1.673 ± 0.076) | 82.8 (2.057 ± 0.055) | 124.3 (1.395 ± 0.050) | 79.9 (1.967 ± 0.134) | 89.2 (1.838 ± 0.051) | 116.7 (1.411 ± 0.050) | 3810.5 (1.025 ± 0.028) |
| 4/4/4/4, whole sensor | 249.3 (3.945 ± 0.170) | 202.9 (5.041 ± 0.174) | 259.8 (2.916 ± 0.122) | 189.3 (4.657 ± 0.429) | 215.5 (4.439 ± 0.125) | 249.0 (3.010 ± 0.126) | 4115.7 (1.107 ± 0.036) |
| bending-angle only 6/6/0/4, sub-area | 70.2 (1.112 ± 0.038) | 47.5 (1.181 ± 0.029) | 93.9 (1.053 ± 0.028) | 47.1 (1.159 ± 0.058) | 56.1 (1.156 ± 0.024) | 87.9 (1.063 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| bending-angle only 6/6/0/4, whole sensor | 107.5 (1.701 ± 0.074) | 82.7 (2.055 ± 0.055) | 124.7 (1.399 ± 0.051) | 81.7 (2.010 ± 0.138) | 89.3 (1.840 ± 0.051) | 117.0 (1.414 ± 0.051) | 3641.8 (0.979 ± 0.027) |
| bending-angle only, float (F/F/0/F) | 65.1 (1.030 ± 0.023) | 42.2 (1.047 ± 0.021) | 91.9 (1.031 ± 0.020) | 40.7 (1.002 ± 0.042) | 51.1 (1.053 ± 0.017) | 84.2 (1.017 ± 0.019) | 3583.1 (0.964 ± 0.026) |
| positions only, float (F/F/0/0) | 65.1 (1.030 ± 0.021) | 42.3 (1.051 ± 0.019) | 91.7 (1.030 ± 0.020) | 41.3 (1.016 ± 0.034) | 51.2 (1.054 ± 0.016) | 83.7 (1.011 ± 0.020) | 3420.1 (0.920 ± 0.023) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 79.5 (1.258 ± 0.048) | 59.3 (1.474 ± 0.040) | 100.7 (1.130 ± 0.031) | 56.2 (1.384 ± 0.100) | 67.5 (1.390 ± 0.037) | 94.7 (1.145 ± 0.032) | 3525.1 (0.948 ± 0.025) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 70.2 (1.111 ± 0.038) | 47.9 (1.190 ± 0.029) | 94.1 (1.056 ± 0.029) | 47.2 (1.162 ± 0.061) | 56.3 (1.160 ± 0.024) | 87.1 (1.053 ± 0.028) | 3531.8 (0.950 ± 0.025) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 79.5 (1.259 ± 0.046) | 59.9 (1.489 ± 0.037) | 101.4 (1.138 ± 0.032) | 56.6 (1.392 ± 0.081) | 66.6 (1.371 ± 0.033) | 94.8 (1.146 ± 0.032) | 3489.7 (0.939 ± 0.027) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 106.9 (1.692 ± 0.065) | 82.2 (2.044 ± 0.054) | 126.5 (1.419 ± 0.051) | 81.2 (1.997 ± 0.123) | 90.1 (1.855 ± 0.053) | 120.2 (1.453 ± 0.051) | 3578.4 (0.962 ± 0.026) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 102.8 (1.627 ± 0.077) | 81.6 (2.028 ± 0.052) | 126.9 (1.424 ± 0.051) | 78.7 (1.937 ± 0.120) | 88.9 (1.831 ± 0.049) | 118.8 (1.436 ± 0.053) | 3523.2 (0.948 ± 0.027) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 79.7 (1.262 ± 0.046) | 59.5 (1.479 ± 0.038) | 102.6 (1.152 ± 0.032) | 56.4 (1.387 ± 0.089) | 65.5 (1.348 ± 0.032) | 95.4 (1.153 ± 0.032) | 3489.7 (0.939 ± 0.025) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 68.1 (1.078 ± 0.038) | 46.8 (1.163 ± 0.032) | 94.7 (1.063 ± 0.026) | 47.1 (1.159 ± 0.065) | 56.2 (1.157 ± 0.022) | 86.7 (1.047 ± 0.028) | 3542.7 (0.953 ± 0.027) |
| bending-angle only 6/6/0/4, sub-area | 70.2 (1.112 ± 0.038) | 47.5 (1.181 ± 0.029) | 93.9 (1.053 ± 0.028) | 47.1 (1.159 ± 0.058) | 56.1 (1.156 ± 0.024) | 87.9 (1.063 ± 0.028) | 3544.2 (0.953 ± 0.028) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 64.9 (1.027 ± 0.026) | 44.0 (1.094 ± 0.024) | 95.8 (1.075 ± 0.026) | 42.9 (1.056 ± 0.045) | 52.2 (1.075 ± 0.019) | 86.7 (1.048 ± 0.026) | 3513.8 (0.945 ± 0.024) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 66.5 (1.053 ± 0.025) | 42.8 (1.063 ± 0.020) | 90.4 (1.014 ± 0.021) | 41.1 (1.011 ± 0.043) | 51.2 (1.056 ± 0.016) | 83.7 (1.011 ± 0.022) | 3439.8 (0.925 ± 0.023) |
| x F / y F / alpha F / beta F, all clusters sent | 61.8 (0.978 ± 0.019) | 39.7 (0.986 ± 0.014) | 87.5 (0.982 ± 0.020) | 39.9 (0.983 ± 0.041) | 47.9 (0.988 ± 0.013) | 80.6 (0.974 ± 0.018) | 3772.5 (1.015 ± 0.025) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 101.5 (1.606 ± 0.074) | 78.7 (1.955 ± 0.049) | 121.6 (1.365 ± 0.049) | 79.2 (1.948 ± 0.130) | 84.9 (1.749 ± 0.043) | 114.5 (1.384 ± 0.048) | 3813.9 (1.026 ± 0.028) |

### AAAI: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three of highest pT from the bending angle. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.8 (1.000 [1.000, 1.000]; forced 1.000) | 29.8 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 16.2 (1.025 [1.014, 1.052]; forced 1.022) | 29.9 (1.003 [0.985, 1.021]; forced 1.013) | 35.2 (1.016 [1.014, 1.018]; forced 1.018) |
| unquantized, no cluster limit, new angle table | 15.8 (1.000 [0.992, 1.007]; forced 1.000) | 29.8 (0.998 [0.985, 1.001]; forced 1.002) | 34.6 (1.000 [0.999, 1.001]; forced 1.000) |
| network, float | 17.6 (1.116 [1.086, 1.142]; forced 1.022) | 30.8 (1.031 [1.011, 1.065]; forced 1.013) | 35.6 (1.027 [1.024, 1.029]; forced 1.018) |
| x F / y F / alpha F / beta F, cap of three chosen at random | 17.5 (1.109 [1.076, 1.134]; forced 1.022) | 31.3 (1.050 [1.016, 1.069]; forced 1.013) | 35.7 (1.030 [1.028, 1.033]; forced 1.018) |
| x F / y F / alpha F / beta F, all clusters sent | 16.5 (1.043 [1.024, 1.069]; forced 1.022) | 29.7 (0.995 [0.974, 1.015]; forced 1.013) | 35.1 (1.014 [1.011, 1.016]; forced 1.018) |
| bending-angle only, float (F/F/0/F) | 17.3 (1.098 [1.064, 1.128]; forced 1.022) | 30.8 (1.031 [1.015, 1.068]; forced 1.013) | 35.7 (1.030 [1.027, 1.032]; forced 1.018) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.1 (1.019 [1.008, 1.045]; forced 1.022) | 29.7 (0.996 [0.975, 1.015]; forced 1.013) | 35.2 (1.017 [1.015, 1.020]; forced 1.018) |
| 4/4/4/4, sub-area | 58.2 (3.691 [3.594, 3.808]; forced 3.569) | 74.1 (2.482 [2.390, 2.572]; forced 2.436) | 78.3 (2.260 [2.247, 2.271]; forced 2.244) |
| 4/4/4/4 (x 150 µm, y 150 µm), cap of three chosen at random | 58.8 (3.728 [3.627, 3.848]; forced 3.569) | 74.1 (2.482 [2.392, 2.573]; forced 2.436) | 78.6 (2.270 [2.258, 2.282]; forced 2.244) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.9 (3.607 [3.496, 3.712]; forced 3.569) | 72.3 (2.422 [2.340, 2.503]; forced 2.436) | 77.6 (2.242 [2.230, 2.254]; forced 2.244) |
| bending-angle only 6/6/0/4, sub-area | 27.5 (1.742 [1.697, 1.790]; forced 1.674) | 40.3 (1.350 [1.299, 1.389]; forced 1.318) | 43.6 (1.258 [1.253, 1.265]; forced 1.244) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), cap of three chosen at random | 27.6 (1.746 [1.703, 1.804]; forced 1.674) | 40.1 (1.344 [1.290, 1.385]; forced 1.318) | 43.9 (1.266 [1.260, 1.272]; forced 1.244) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.674 [1.635, 1.719]; forced 1.674) | 38.7 (1.295 [1.259, 1.340]; forced 1.318) | 43.1 (1.244 [1.239, 1.250]; forced 1.244) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.935 [0.921, 0.957] (-3.7 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.965 [0.942, 0.975] (-2.1 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.987 [0.986, 0.989] (-10.3 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 0.994 [0.976, 1.006] (-0.4 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.018 [0.992, 1.021] (+1.1 sd)
- network, float, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.003, 1.005] (+3.2 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.927 [0.916, 0.957] (-3.7 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.966 [0.938, 0.974] (-2.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.988 [0.987, 0.989] (-11.2 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.977 [0.963, 0.983] (-2.4 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.976 [0.966, 0.988] (-2.2 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.992 [0.991, 0.993] (-9.0 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.010 [1.000, 1.019] (+1.0 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.000 [0.989, 1.012] (+0.0 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.004, 1.006] (+4.4 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.961 [0.951, 0.974] (-3.4 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.960 [0.953, 0.980] (-3.1 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.989 [0.988, 0.990] (-10.9 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.002 [0.994, 1.015] (+0.2 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 0.995 [0.984, 1.006] (-0.4 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.006 [1.004, 1.007] (+5.4 sd)

### AAAI: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7894 (+0.0000 ± 0.0000) | 0.8641 (+0.0000 ± 0.0000) | 0.6934 (+0.0000 ± 0.0000) | 0.7972 (+0.0000 ± 0.0000) | 0.0929 ± 0.0012 |
| unquantized, no cluster limit, size-blind | 0.7869 (-0.0024 ± 0.0011) | 0.8630 (-0.0011 ± 0.0014) | 0.6897 (-0.0037 ± 0.0018) | 0.7951 (-0.0021 ± 0.0022) | 0.0978 ± 0.0012 |
| unquantized, no cluster limit, new angle table | 0.7894 (+0.0001 ± 0.0007) | 0.8636 (-0.0005 ± 0.0007) | 0.6935 (+0.0001 ± 0.0010) | 0.7963 (-0.0009 ± 0.0010) | 0.0932 ± 0.0011 |
| network, float | 0.7880 (-0.0014 ± 0.0017) | 0.8573 (-0.0068 ± 0.0021) | 0.6928 (-0.0006 ± 0.0025) | 0.7886 (-0.0086 ± 0.0031) | 0.0993 ± 0.0012 |
| 4/4/4/4, sub-area | 0.7302 (-0.0592 ± 0.0040) | 0.7655 (-0.0987 ± 0.0046) | 0.6030 (-0.0904 ± 0.0062) | 0.6525 (-0.1448 ± 0.0069) | 0.2146 ± 0.0015 |
| 4/4/4/4, whole sensor | 0.6334 (-0.1560 ± 0.0053) | 0.6717 (-0.1924 ± 0.0056) | 0.4960 (-0.1974 ± 0.0076) | 0.5451 (-0.2522 ± 0.0077) | 0.5818 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7784 (-0.0110 ± 0.0029) | 0.8257 (-0.0384 ± 0.0035) | 0.6777 (-0.0156 ± 0.0045) | 0.7415 (-0.0557 ± 0.0055) | 0.1065 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7283 (-0.0611 ± 0.0040) | 0.7631 (-0.1010 ± 0.0046) | 0.6009 (-0.0925 ± 0.0062) | 0.6495 (-0.1478 ± 0.0069) | 0.2184 ± 0.0015 |
| bending-angle only, float (F/F/0/F) | 0.7864 (-0.0029 ± 0.0016) | 0.8555 (-0.0086 ± 0.0022) | 0.6911 (-0.0023 ± 0.0025) | 0.7867 (-0.0105 ± 0.0032) | 0.1014 ± 0.0012 |
| positions only, float (F/F/0/0) | 0.7828 (-0.0065 ± 0.0015) | 0.8533 (-0.0108 ± 0.0020) | 0.6867 (-0.0067 ± 0.0024) | 0.7831 (-0.0141 ± 0.0030) | 0.1055 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7581 (-0.0313 ± 0.0036) | 0.7970 (-0.0671 ± 0.0044) | 0.6447 (-0.0487 ± 0.0056) | 0.6974 (-0.0999 ± 0.0068) | 0.1279 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7784 (-0.0110 ± 0.0029) | 0.8257 (-0.0385 ± 0.0035) | 0.6779 (-0.0155 ± 0.0046) | 0.7420 (-0.0553 ± 0.0055) | 0.1059 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7791 (-0.0103 ± 0.0029) | 0.8264 (-0.0377 ± 0.0035) | 0.6784 (-0.0149 ± 0.0046) | 0.7430 (-0.0542 ± 0.0054) | 0.1048 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7806 (-0.0088 ± 0.0029) | 0.8275 (-0.0367 ± 0.0036) | 0.6799 (-0.0135 ± 0.0046) | 0.7434 (-0.0538 ± 0.0055) | 0.1029 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7845 (-0.0049 ± 0.0024) | 0.8439 (-0.0202 ± 0.0031) | 0.6868 (-0.0066 ± 0.0037) | 0.7688 (-0.0284 ± 0.0048) | 0.0995 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7832 (-0.0062 ± 0.0023) | 0.8429 (-0.0212 ± 0.0031) | 0.6851 (-0.0083 ± 0.0036) | 0.7672 (-0.0301 ± 0.0048) | 0.1008 ± 0.0012 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7826 (-0.0068 ± 0.0023) | 0.8425 (-0.0216 ± 0.0031) | 0.6846 (-0.0088 ± 0.0036) | 0.7663 (-0.0309 ± 0.0047) | 0.1029 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7784 (-0.0110 ± 0.0029) | 0.8257 (-0.0384 ± 0.0035) | 0.6777 (-0.0156 ± 0.0045) | 0.7415 (-0.0557 ± 0.0055) | 0.1065 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7801 (-0.0093 ± 0.0022) | 0.8404 (-0.0237 ± 0.0030) | 0.6813 (-0.0121 ± 0.0034) | 0.7631 (-0.0341 ± 0.0046) | 0.1045 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7807 (-0.0087 ± 0.0019) | 0.8474 (-0.0167 ± 0.0023) | 0.6831 (-0.0103 ± 0.0030) | 0.7739 (-0.0233 ± 0.0036) | 0.1054 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7877 (-0.0016 ± 0.0015) | 0.8630 (-0.0011 ± 0.0017) | 0.6921 (-0.0013 ± 0.0023) | 0.7964 (-0.0008 ± 0.0027) | 0.0974 ± 0.0012 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7296 (-0.0598 ± 0.0039) | 0.7683 (-0.0959 ± 0.0046) | 0.6003 (-0.0931 ± 0.0061) | 0.6545 (-0.1428 ± 0.0069) | 0.2108 ± 0.0015 |

### AAAI: flags outside the fixed points

A quantization scenario better than its float anchor by more than its band and 2 sd; correct-hit pull RMS outside 1 ± 0.15 (all surfaces); d0 or z0 pull RMS outside 1 ± 0.15 and more than 0.03 further from 1 than its float anchor (whose own pulls are outside, like those of "unquantized, no cluster limit").

- x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.988 [0.987, 0.989], 11.2 sd)
- x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.985 [0.983, 0.986], 9.9 sd)
- x F / y F / alpha 4b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.4 sd)
- x F / y F / alpha 6b / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.0 sd)
- x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.7 sd)
- x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.997], 2.6 sd)
- x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.990 [0.989, 0.993], 5.2 sd)
- x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.991 [0.990, 0.993], 5.4 sd)
- x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.994 [0.993, 0.996], 4.5 sd)
- x 37.5um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.1 sd)
- x 18.75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 1.000], 2.1 sd)
- x 9.375um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.998, 0.999], 2.4 sd)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.36 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.987 [0.986, 0.989], 10.3 sd)
- x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.985 [0.984, 0.987], 9.7 sd)
- x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.992 [0.991, 0.995], 4.6 sd)
- x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 2.8 sd)
- x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.992, 0.996], 3.2 sd)
- x 150um / y 1.17188um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.992 [0.990, 0.994], 4.0 sd)
- x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.992, 0.996], 3.1 sd)
- x 150um / y F / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.991 [0.989, 0.993], 5.2 sd)

