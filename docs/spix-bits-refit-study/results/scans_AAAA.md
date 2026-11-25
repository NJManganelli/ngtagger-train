## AAAA: scans, allocations, controls

Run 2026-11-17 21:21 CST. Quantization scenarios analysed: 114 of 114 (complete on all five scan files). Prompt tracks unless stated: n = 73,135. Widths = 68 % of |delivered − true| about zero in µm ± bootstrap sd; ratios with 68 % paired bootstrap bands. In-sample; the angles are placeholders.

### AAAA: scan of y, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y 600um / alpha F / beta F | 173.8 ± 0.7 | 101.9 ± 0.8 | 5.021 [4.990, 5.049] | 1.240 [1.232, 1.248] | 4.881 [4.853, 4.908] | 1.212 [1.205, 1.221] | 600 / 2 / 4 | 1.26 / 1.19 | 493 / 989 | 0.9173 ± 0.0012 | 0.0364 / 0.0222 | 0.5547 |
| x F / y 300um / alpha F / beta F | 115.5 ± 0.5 | 91.4 ± 0.8 | 3.337 [3.316, 3.357] | 1.112 [1.105, 1.119] | 3.244 [3.225, 3.263] | 1.087 [1.082, 1.095] | 300 / 3 / 5 | 1.18 / 1.18 | 373 / 1002 | 0.9184 ± 0.0011 | 0.0283 / 0.0181 | 0.3853 |
| x F / y 150um / alpha F / beta F | 77.5 ± 0.3 | 86.1 ± 0.6 | 2.239 [2.226, 2.251] | 1.048 [1.043, 1.053] | 2.176 [2.165, 2.187] | 1.024 [1.020, 1.031] | 150 / 4 / 6 | 1.15 / 1.19 | 343 / 1030 | 0.9167 ± 0.0012 | 0.0249 / 0.0164 | 0.2139 |
| x F / y 75um / alpha F / beta F | 55.2 ± 0.2 | 84.3 ± 0.7 | 1.594 [1.585, 1.602] | 1.025 [1.020, 1.030] | 1.549 [1.542, 1.556] | 1.002 [0.999, 1.008] | 75 / 5 / 7 | 1.16 / 1.20 | 368 / 1094 | 0.9136 ± 0.0012 | 0.0234 / 0.0158 | 0.1274 |
| x F / y 37.5um / alpha F / beta F | 43.4 ± 0.2 | 84.2 ± 0.7 | 1.253 [1.247, 1.259] | 1.024 [1.019, 1.028] | 1.218 [1.213, 1.223] | 1.001 [0.998, 1.005] | 37.5 / 6 / 8 | 1.18 / 1.22 | 393 / 1121 | 0.9103 ± 0.0012 | 0.0231 / 0.0155 | 0.1037 |
| x F / y 18.75um / alpha F / beta F | 37.8 ± 0.2 | 84.3 ± 0.7 | 1.092 [1.087, 1.096] | 1.026 [1.022, 1.030] | 1.061 [1.057, 1.065] | 1.003 [1.001, 1.006] | 18.8 / 7 / 9 | 1.20 / 1.22 | 394 / 1129 | 0.9075 ± 0.0012 | 0.0227 / 0.0154 | 0.0998 |
| x F / y 9.375um / alpha F / beta F | 36.3 ± 0.2 | 84.1 ± 0.7 | 1.048 [1.045, 1.051] | 1.022 [1.019, 1.026] | 1.019 [1.016, 1.021] | 1.000 [0.998, 1.002] | 9.38 / 8 / 10 | 1.22 / 1.22 | 401 / 1139 | 0.9062 ± 0.0012 | 0.0229 / 0.0154 | 0.0983 |
| x F / y 4.6875um / alpha F / beta F | 35.9 ± 0.2 | 84.1 ± 0.7 | 1.036 [1.033, 1.039] | 1.022 [1.019, 1.026] | 1.007 [1.005, 1.009] | 1.000 [0.999, 1.002] | 4.69 / 9 / 11 | 1.22 / 1.22 | 401 / 1124 | 0.9060 ± 0.0012 | 0.0229 / 0.0154 | 0.0982 |
| x F / y 2.34375um / alpha F / beta F | 35.7 ± 0.2 | 83.9 ± 0.7 | 1.031 [1.028, 1.033] | 1.020 [1.017, 1.024] | 1.002 [1.001, 1.003] | 0.997 [0.997, 1.000] | 2.34 / 10 / 12 | 1.22 / 1.22 | 403 / 1136 | 0.9057 ± 0.0012 | 0.0228 / 0.0154 | 0.0982 |

### AAAA: scan of y, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 600um / alpha 4b / beta 4b | 176.8 ± 0.7 | 127.5 ± 0.7 | 5.108 [5.078, 5.138] | 1.551 [1.539, 1.561] | 4.965 [4.939, 4.994] | 1.516 [1.506, 1.529] | 600 / 2 / 4 | 1.18 / 1.16 | 475 / 964 | 0.9225 ± 0.0011 | 0.0440 / 0.0256 | 0.5656 |
| x 150um / y 300um / alpha 4b / beta 4b | 115.5 ± 0.4 | 120.2 ± 0.7 | 3.336 [3.317, 3.354] | 1.462 [1.453, 1.472] | 3.243 [3.226, 3.260] | 1.430 [1.421, 1.441] | 300 / 3 / 5 | 1.14 / 1.16 | 353 / 938 | 0.9252 ± 0.0011 | 0.0341 / 0.0205 | 0.3856 |
| 4/4/4/4, sub-area | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 150 / 4 / 6 | 1.13 / 1.16 | 313 / 965 | 0.9245 ± 0.0012 | 0.0286 / 0.0179 | 0.2097 |
| x 150um / y 75um / alpha 4b / beta 4b | 54.6 ± 0.2 | 116.6 ± 0.7 | 1.579 [1.570, 1.586] | 1.418 [1.409, 1.428] | 1.534 [1.527, 1.542] | 1.386 [1.378, 1.398] | 75 / 5 / 7 | 1.15 / 1.17 | 338 / 1029 | 0.9215 ± 0.0012 | 0.0260 / 0.0170 | 0.1236 |
| x 150um / y 37.5um / alpha 4b / beta 4b | 42.9 ± 0.2 | 116.2 ± 0.6 | 1.240 [1.234, 1.245] | 1.413 [1.404, 1.423] | 1.206 [1.200, 1.210] | 1.382 [1.373, 1.393] | 37.5 / 6 / 8 | 1.18 / 1.17 | 363 / 1060 | 0.9187 ± 0.0012 | 0.0254 / 0.0166 | 0.0999 |
| x 150um / y 18.75um / alpha 4b / beta 4b | 37.3 ± 0.2 | 116.2 ± 0.6 | 1.077 [1.072, 1.081] | 1.413 [1.404, 1.423] | 1.047 [1.043, 1.050] | 1.382 [1.374, 1.394] | 18.8 / 7 / 9 | 1.20 / 1.17 | 369 / 1054 | 0.9162 ± 0.0012 | 0.0249 / 0.0164 | 0.0959 |
| x 150um / y 9.375um / alpha 4b / beta 4b | 35.8 ± 0.2 | 116.3 ± 0.6 | 1.035 [1.031, 1.038] | 1.414 [1.405, 1.423] | 1.006 [1.003, 1.008] | 1.383 [1.374, 1.394] | 9.38 / 8 / 10 | 1.22 / 1.17 | 373 / 1064 | 0.9151 ± 0.0012 | 0.0249 / 0.0164 | 0.0946 |
| x 150um / y 4.6875um / alpha 4b / beta 4b | 35.4 ± 0.2 | 116.4 ± 0.7 | 1.022 [1.019, 1.025] | 1.416 [1.407, 1.426] | 0.993 [0.991, 0.996] | 1.385 [1.377, 1.396] | 4.69 / 9 / 11 | 1.22 / 1.17 | 376 / 1064 | 0.9147 ± 0.0012 | 0.0250 / 0.0164 | 0.0943 |
| x 150um / y 2.34375um / alpha 4b / beta 4b | 35.2 ± 0.2 | 116.5 ± 0.6 | 1.017 [1.014, 1.021] | 1.417 [1.407, 1.426] | 0.989 [0.987, 0.991] | 1.385 [1.377, 1.396] | 2.34 / 10 / 12 | 1.22 / 1.17 | 376 / 1066 | 0.9144 ± 0.0012 | 0.0248 / 0.0164 | 0.0945 |

### AAAA: scan of x, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y F / alpha F / beta F | 35.3 ± 0.2 | 241.9 ± 1.1 | 1.021 [1.018, 1.023] | 2.943 [2.920, 2.965] | 0.992 [0.990, 0.994] | 2.877 [2.858, 2.903] | 600 / 2 / 4 | 1.22 / 1.11 | 352 / 1234 | 0.9163 ± 0.0012 | 0.0291 / 0.0190 | 0.0938 |
| x 300um / y F / alpha F / beta F | 35.3 ± 0.2 | 160.2 ± 0.7 | 1.019 [1.015, 1.021] | 1.949 [1.936, 1.962] | 0.990 [0.988, 0.992] | 1.906 [1.893, 1.923] | 300 / 3 / 5 | 1.22 / 1.14 | 366 / 1096 | 0.9161 ± 0.0012 | 0.0252 / 0.0169 | 0.0939 |
| x 150um / y F / alpha F / beta F | 35.2 ± 0.2 | 116.5 ± 0.6 | 1.016 [1.013, 1.019] | 1.417 [1.407, 1.426] | 0.988 [0.986, 0.989] | 1.385 [1.377, 1.397] | 150 / 4 / 6 | 1.22 / 1.17 | 381 / 1057 | 0.9138 ± 0.0012 | 0.0235 / 0.0159 | 0.0946 |
| x 75um / y F / alpha F / beta F | 35.4 ± 0.2 | 94.8 ± 0.7 | 1.023 [1.020, 1.026] | 1.153 [1.146, 1.158] | 0.995 [0.993, 0.996] | 1.127 [1.121, 1.134] | 75 / 5 / 7 | 1.22 / 1.20 | 395 / 1091 | 0.9107 ± 0.0012 | 0.0227 / 0.0156 | 0.0960 |
| x 37.5um / y F / alpha F / beta F | 35.5 ± 0.2 | 87.2 ± 0.6 | 1.025 [1.022, 1.027] | 1.061 [1.056, 1.066] | 0.996 [0.995, 0.997] | 1.037 [1.034, 1.042] | 37.5 / 6 / 8 | 1.22 / 1.21 | 400 / 1114 | 0.9079 ± 0.0012 | 0.0228 / 0.0154 | 0.0971 |
| x 18.75um / y F / alpha F / beta F | 35.6 ± 0.2 | 84.9 ± 0.7 | 1.027 [1.025, 1.030] | 1.033 [1.030, 1.038] | 0.999 [0.998, 0.999] | 1.010 [1.009, 1.015] | 18.8 / 7 / 9 | 1.22 / 1.22 | 402 / 1129 | 0.9063 ± 0.0012 | 0.0229 / 0.0154 | 0.0979 |
| x 9.375um / y F / alpha F / beta F | 35.6 ± 0.2 | 84.2 ± 0.7 | 1.027 [1.025, 1.030] | 1.024 [1.020, 1.027] | 0.998 [0.998, 0.999] | 1.001 [1.000, 1.004] | 9.38 / 8 / 10 | 1.22 / 1.22 | 403 / 1137 | 0.9058 ± 0.0012 | 0.0228 / 0.0154 | 0.0983 |

### AAAA: scan of x, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y 150um / alpha 4b / beta 4b | 77.6 ± 0.3 | 243.2 ± 1.0 | 2.241 [2.229, 2.253] | 2.958 [2.936, 2.982] | 2.179 [2.167, 2.190] | 2.893 [2.872, 2.920] | 600 / 2 / 4 | 1.13 / 1.13 | 303 / 1147 | 0.9243 ± 0.0012 | 0.0394 / 0.0237 | 0.2122 |
| x 300um / y 150um / alpha 4b / beta 4b | 77.1 ± 0.3 | 161.2 ± 0.7 | 2.229 [2.216, 2.240] | 1.960 [1.945, 1.975] | 2.167 [2.155, 2.177] | 1.917 [1.903, 1.934] | 300 / 3 / 5 | 1.12 / 1.14 | 303 / 1011 | 0.9257 ± 0.0011 | 0.0324 / 0.0199 | 0.2108 |
| 4/4/4/4, sub-area | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 150 / 4 / 6 | 1.13 / 1.16 | 313 / 965 | 0.9245 ± 0.0012 | 0.0286 / 0.0179 | 0.2097 |
| x 75um / y 150um / alpha 4b / beta 4b | 77.1 ± 0.4 | 95.9 ± 0.7 | 2.229 [2.216, 2.241] | 1.166 [1.160, 1.174] | 2.166 [2.155, 2.178] | 1.140 [1.135, 1.149] | 75 / 5 / 7 | 1.14 / 1.17 | 326 / 996 | 0.9213 ± 0.0012 | 0.0270 / 0.0173 | 0.2114 |
| x 37.5um / y 150um / alpha 4b / beta 4b | 77.3 ± 0.3 | 88.8 ± 0.7 | 2.235 [2.222, 2.246] | 1.080 [1.074, 1.086] | 2.172 [2.161, 2.183] | 1.056 [1.050, 1.062] | 37.5 / 6 / 8 | 1.14 / 1.18 | 341 / 1004 | 0.9190 ± 0.0012 | 0.0265 / 0.0169 | 0.2123 |
| x 18.75um / y 150um / alpha 4b / beta 4b | 77.5 ± 0.3 | 86.8 ± 0.7 | 2.239 [2.226, 2.250] | 1.056 [1.050, 1.061] | 2.176 [2.165, 2.187] | 1.033 [1.028, 1.038] | 18.8 / 7 / 9 | 1.15 / 1.19 | 347 / 1024 | 0.9176 ± 0.0012 | 0.0263 / 0.0169 | 0.2143 |
| x 9.375um / y 150um / alpha 4b / beta 4b | 77.4 ± 0.3 | 86.5 ± 0.7 | 2.237 [2.225, 2.249] | 1.052 [1.046, 1.057] | 2.175 [2.163, 2.186] | 1.028 [1.024, 1.034] | 9.38 / 8 / 10 | 1.15 / 1.19 | 348 / 1043 | 0.9170 ± 0.0012 | 0.0263 / 0.0169 | 0.2138 |

### AAAA: scan of alpha, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha 0 / beta F | 35.6 ± 0.2 | 84.4 ± 0.8 | 1.029 [1.027, 1.032] | 1.027 [1.023, 1.031] | 1.001 [1.000, 1.002] | 1.004 [1.003, 1.007] | not sent | 1.22 / 1.23 | 410 / 1183 | 0.9046 ± 0.0013 | 0.0270 / 0.0163 | 0.0990 |
| x F / y F / alpha 2b / beta F | 35.6 ± 0.2 | 84.2 ± 0.8 | 1.027 [1.025, 1.030] | 1.024 [1.020, 1.028] | 0.999 [0.998, 1.000] | 1.002 [1.000, 1.004] | 2 | 1.22 / 1.22 | 403 / 1171 | 0.9052 ± 0.0012 | 0.0261 / 0.0160 | 0.0986 |
| x F / y F / alpha 3b / beta F | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.027 [1.024, 1.029] | 1.023 [1.019, 1.026] | 0.998 [0.997, 0.999] | 1.001 [0.999, 1.002] | 3 | 1.22 / 1.23 | 405 / 1156 | 0.9055 ± 0.0012 | 0.0249 / 0.0158 | 0.0983 |
| x F / y F / alpha 4b / beta F | 35.6 ± 0.2 | 84.0 ± 0.7 | 1.027 [1.025, 1.030] | 1.021 [1.017, 1.025] | 0.998 [0.998, 0.999] | 0.999 [0.998, 1.000] | 4 | 1.22 / 1.23 | 401 / 1126 | 0.9062 ± 0.0012 | 0.0239 / 0.0156 | 0.0982 |
| x F / y F / alpha 5b / beta F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.028 [1.025, 1.030] | 1.023 [1.018, 1.026] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.001] | 5 | 1.22 / 1.22 | 401 / 1144 | 0.9059 ± 0.0012 | 0.0230 / 0.0155 | 0.0982 |
| x F / y F / alpha 6b / beta F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.028 [1.025, 1.031] | 1.023 [1.018, 1.026] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.001] | 6 | 1.22 / 1.22 | 401 / 1135 | 0.9059 ± 0.0012 | 0.0229 / 0.0154 | 0.0981 |
| x F / y F / alpha 7b / beta F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.028 [1.026, 1.031] | 1.022 [1.018, 1.025] | 1.000 [0.999, 1.000] | 1.000 [0.999, 1.000] | 7 | 1.22 / 1.22 | 401 / 1134 | 0.9059 ± 0.0012 | 0.0228 / 0.0154 | 0.0982 |

### AAAA: scan of alpha, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 0 / beta 4b | 77.5 ± 0.3 | 118.1 ± 0.7 | 2.240 [2.228, 2.253] | 1.437 [1.427, 1.447] | 2.178 [2.167, 2.189] | 1.405 [1.397, 1.416] | not sent | 1.14 / 1.17 | 331 / 1034 | 0.9194 ± 0.0012 | 0.0353 / 0.0195 | 0.2132 |
| x 150um / y 150um / alpha 2b / beta 4b | 77.2 ± 0.3 | 117.9 ± 0.7 | 2.232 [2.219, 2.244] | 1.434 [1.424, 1.444] | 2.169 [2.158, 2.180] | 1.402 [1.393, 1.413] | 2 | 1.13 / 1.16 | 323 / 1024 | 0.9215 ± 0.0012 | 0.0325 / 0.0188 | 0.2113 |
| x 150um / y 150um / alpha 3b / beta 4b | 77.0 ± 0.3 | 117.6 ± 0.7 | 2.226 [2.213, 2.237] | 1.430 [1.420, 1.440] | 2.164 [2.152, 2.174] | 1.398 [1.389, 1.409] | 3 | 1.13 / 1.16 | 316 / 992 | 0.9232 ± 0.0012 | 0.0303 / 0.0184 | 0.2102 |
| 4/4/4/4, sub-area | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 4 | 1.13 / 1.16 | 313 / 965 | 0.9245 ± 0.0012 | 0.0286 / 0.0179 | 0.2097 |
| x 150um / y 150um / alpha 5b / beta 4b | 77.0 ± 0.3 | 116.9 ± 0.7 | 2.225 [2.212, 2.236] | 1.422 [1.414, 1.434] | 2.162 [2.151, 2.173] | 1.391 [1.383, 1.403] | 5 | 1.13 / 1.16 | 310 / 966 | 0.9245 ± 0.0012 | 0.0279 / 0.0177 | 0.2099 |
| x 150um / y 150um / alpha 6b / beta 4b | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.225 [2.213, 2.237] | 1.424 [1.415, 1.434] | 2.163 [2.152, 2.174] | 1.392 [1.384, 1.404] | 6 | 1.13 / 1.16 | 310 / 970 | 0.9244 ± 0.0012 | 0.0275 / 0.0177 | 0.2103 |
| x 150um / y 150um / alpha 7b / beta 4b | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.226 [2.214, 2.238] | 1.424 [1.415, 1.435] | 2.164 [2.153, 2.174] | 1.392 [1.384, 1.404] | 7 | 1.13 / 1.16 | 311 / 969 | 0.9243 ± 0.0012 | 0.0275 / 0.0177 | 0.2104 |

### AAAA: scan of beta (bending angle), others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha F / beta 0 | 35.6 ± 0.2 | 84.5 ± 0.7 | 1.030 [1.027, 1.032] | 1.028 [1.025, 1.031] | 1.001 [1.000, 1.002] | 1.005 [1.004, 1.008] | not sent | 1.22 / 1.23 | 423 / 1250 | 0.9050 ± 0.0012 | 0.0236 / 0.0163 | 0.0995 |
| x F / y F / alpha F / beta 2b | 35.6 ± 0.2 | 84.4 ± 0.7 | 1.029 [1.026, 1.032] | 1.027 [1.023, 1.030] | 1.000 [0.999, 1.001] | 1.004 [1.002, 1.007] | 2 | 1.22 / 1.23 | 414 / 1185 | 0.9055 ± 0.0012 | 0.0233 / 0.0159 | 0.0989 |
| x F / y F / alpha F / beta 3b | 35.6 ± 0.2 | 83.9 ± 0.7 | 1.028 [1.026, 1.031] | 1.021 [1.017, 1.024] | 1.000 [0.999, 1.001] | 0.998 [0.997, 1.000] | 3 | 1.22 / 1.23 | 407 / 1146 | 0.9060 ± 0.0012 | 0.0232 / 0.0156 | 0.0984 |
| x F / y F / alpha F / beta 4b | 35.6 ± 0.2 | 84.0 ± 0.7 | 1.028 [1.025, 1.031] | 1.021 [1.017, 1.024] | 0.999 [0.999, 1.000] | 0.998 [0.998, 1.000] | 4 | 1.22 / 1.23 | 403 / 1148 | 0.9060 ± 0.0012 | 0.0231 / 0.0155 | 0.0984 |
| x F / y F / alpha F / beta 5b | 35.6 ± 0.2 | 83.9 ± 0.7 | 1.028 [1.025, 1.030] | 1.020 [1.016, 1.023] | 0.999 [0.998, 0.999] | 0.997 [0.997, 0.999] | 5 | 1.22 / 1.22 | 403 / 1141 | 0.9059 ± 0.0012 | 0.0229 / 0.0155 | 0.0983 |
| x F / y F / alpha F / beta 6b | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.028 [1.025, 1.030] | 1.023 [1.018, 1.025] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.001] | 6 | 1.22 / 1.23 | 402 / 1141 | 0.9060 ± 0.0012 | 0.0229 / 0.0155 | 0.0983 |
| x F / y F / alpha F / beta 7b | 35.6 ± 0.2 | 84.0 ± 0.7 | 1.028 [1.025, 1.031] | 1.022 [1.018, 1.025] | 0.999 [0.999, 1.000] | 0.999 [0.999, 1.000] | 7 | 1.22 / 1.22 | 403 / 1149 | 0.9059 ± 0.0012 | 0.0230 / 0.0155 | 0.0983 |

### AAAA: scan of beta (bending angle), others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 4b / beta 0 | 77.1 ± 0.3 | 117.8 ± 0.7 | 2.229 [2.216, 2.240] | 1.432 [1.422, 1.442] | 2.166 [2.155, 2.177] | 1.401 [1.391, 1.412] | not sent | 1.13 / 1.16 | 326 / 1019 | 0.9237 ± 0.0012 | 0.0288 / 0.0186 | 0.2112 |
| x 150um / y 150um / alpha 4b / beta 2b | 77.1 ± 0.3 | 117.5 ± 0.7 | 2.228 [2.215, 2.239] | 1.430 [1.420, 1.440] | 2.166 [2.154, 2.176] | 1.398 [1.389, 1.410] | 2 | 1.13 / 1.16 | 320 / 994 | 0.9238 ± 0.0012 | 0.0289 / 0.0183 | 0.2105 |
| x 150um / y 150um / alpha 4b / beta 3b | 77.0 ± 0.3 | 117.4 ± 0.7 | 2.225 [2.212, 2.236] | 1.427 [1.418, 1.438] | 2.163 [2.152, 2.174] | 1.396 [1.387, 1.408] | 3 | 1.13 / 1.16 | 313 / 959 | 0.9243 ± 0.0012 | 0.0287 / 0.0181 | 0.2105 |
| 4/4/4/4, sub-area | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 4 | 1.13 / 1.16 | 313 / 965 | 0.9245 ± 0.0012 | 0.0286 / 0.0179 | 0.2097 |
| x 150um / y 150um / alpha 4b / beta 5b | 77.0 ± 0.3 | 117.2 ± 0.7 | 2.224 [2.212, 2.236] | 1.425 [1.416, 1.436] | 2.162 [2.151, 2.173] | 1.394 [1.385, 1.405] | 5 | 1.13 / 1.16 | 317 / 963 | 0.9243 ± 0.0012 | 0.0286 / 0.0180 | 0.2102 |
| x 150um / y 150um / alpha 4b / beta 6b | 77.0 ± 0.3 | 117.2 ± 0.7 | 2.224 [2.212, 2.236] | 1.425 [1.415, 1.435] | 2.162 [2.151, 2.173] | 1.393 [1.384, 1.405] | 6 | 1.13 / 1.16 | 316 / 962 | 0.9243 ± 0.0012 | 0.0286 / 0.0179 | 0.2102 |
| x 150um / y 150um / alpha 4b / beta 7b | 76.9 ± 0.3 | 117.2 ± 0.7 | 2.223 [2.211, 2.235] | 1.426 [1.416, 1.437] | 2.161 [2.150, 2.171] | 1.394 [1.385, 1.406] | 7 | 1.13 / 1.16 | 316 / 959 | 0.9242 ± 0.0012 | 0.0286 / 0.0180 | 0.2102 |

### AAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 9) | 9 (median 8) | 8 (median 7) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 9 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 5) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 6) | 7 (median 6) | 6 (median 6) | 7 (median 6) | 5 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 5) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.216, upper 90 % bound 1.223) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.285, upper 90 % bound 1.295) | more than 7 bits (ratio at 7 bits 1.685, upper 90 % bound 1.732) | more than 7 bits (ratio at 7 bits 1.178, upper 90 % bound 1.191) | more than 7 bits (ratio at 7 bits 1.653, upper 90 % bound 1.708) | more than 7 bits (ratio at 7 bits 1.117, upper 90 % bound 1.130) | more than 7 bits (ratio at 7 bits 1.410, upper 90 % bound 1.494) | more than 7 bits (ratio at 7 bits 1.313, upper 90 % bound 1.355) | more than 7 bits (ratio at 7 bits 1.603, upper 90 % bound 1.680) | more than 7 bits (ratio at 7 bits 1.195, upper 90 % bound 1.228) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.144, upper 90 % bound 1.153) | more than 7 bits (ratio at 7 bits 1.553, upper 90 % bound 1.613) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | more than 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.087, upper 90 % bound 1.112) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.069, upper 90 % bound 1.105) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 8 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- alpha, prompt, |eta| 1.1-1.8, pT 2-5 GeV: 5 bits worse than 4 by 0.004 (2.2 sd)
- beta, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 7 bits worse than 6 by 0.002 (2.4 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 4 bits worse than 3 by 0.013 (2.0 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 5 bits worse than 4 by 0.003 (2.6 sd)

### AAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.6 ± 0.2 | 84.4 ± 0.8 | 1.029 [1.027, 1.032] | 1.027 [1.023, 1.031] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.5 ± 0.2 | 87.4 ± 0.7 | 1.255 [1.249, 1.260] | 1.063 [1.059, 1.070] | 1.220 [1.214, 1.224] | 1.036 [1.031, 1.041] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.3 ± 0.2 | 87.1 ± 0.6 | 1.251 [1.245, 1.256] | 1.059 [1.054, 1.065] | 1.215 [1.210, 1.220] | 1.031 [1.027, 1.037] |
| bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 87.1 ± 0.7 | 1.253 [1.248, 1.258] | 1.059 [1.054, 1.065] | 1.217 [1.213, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.247, 1.257] | 1.060 [1.055, 1.065] | 1.216 [1.212, 1.222] | 1.032 [1.027, 1.038] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.246, 1.257] | 1.060 [1.055, 1.065] | 1.216 [1.212, 1.221] | 1.032 [1.027, 1.038] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.246, 1.257] | 1.060 [1.054, 1.065] | 1.216 [1.211, 1.221] | 1.032 [1.026, 1.038] |
| x 150um / y 150um / alpha 0 / beta 4b | 77.5 ± 0.3 | 118.1 ± 0.7 | 2.240 [2.228, 2.253] | 1.437 [1.427, 1.447] | 2.176 [2.165, 2.187] | 1.399 [1.389, 1.410] |
| x 75um / y 75um / alpha 0 / beta 4b | 55.0 ± 0.2 | 94.9 ± 0.7 | 1.589 [1.580, 1.596] | 1.155 [1.148, 1.161] | 1.543 [1.536, 1.550] | 1.124 [1.117, 1.132] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 37.8 ± 0.2 | 84.9 ± 0.7 | 1.091 [1.086, 1.095] | 1.033 [1.028, 1.037] | 1.060 [1.056, 1.063] | 1.006 [1.002, 1.009] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.3 ± 0.2 | 84.6 ± 0.7 | 1.049 [1.045, 1.052] | 1.029 [1.025, 1.033] | 1.019 [1.016, 1.021] | 1.002 [0.999, 1.005] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 43.5 ± 0.2 | 87.6 ± 0.7 | 1.256 [1.250, 1.261] | 1.066 [1.060, 1.071] | 1.220 [1.215, 1.225] | 1.038 [1.032, 1.043] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.4 ± 0.2 | 87.2 ± 0.7 | 1.255 [1.249, 1.260] | 1.061 [1.056, 1.067] | 1.219 [1.214, 1.224] | 1.033 [1.028, 1.039] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 87.1 ± 0.6 | 1.251 [1.246, 1.257] | 1.059 [1.054, 1.065] | 1.216 [1.211, 1.221] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.4 ± 0.2 | 87.1 ± 0.6 | 1.253 [1.247, 1.258] | 1.059 [1.054, 1.064] | 1.217 [1.212, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.3 ± 0.2 | 87.2 ± 0.7 | 1.252 [1.246, 1.257] | 1.061 [1.055, 1.066] | 1.216 [1.212, 1.221] | 1.033 [1.028, 1.039] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.252 [1.246, 1.257] | 1.060 [1.055, 1.066] | 1.216 [1.212, 1.221] | 1.032 [1.027, 1.038] |
| bending-angle only 6/6/0/4, whole sensor | 77.5 ± 0.3 | 118.1 ± 0.7 | 2.240 [2.228, 2.253] | 1.437 [1.427, 1.447] | 2.176 [2.165, 2.187] | 1.399 [1.389, 1.410] |

### AAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 54.9 ± 0.2 | 94.6 ± 0.7 | 1.586 [1.578, 1.594] | 1.151 [1.144, 1.157] | 1.542 [1.534, 1.549] | 1.125 [1.119, 1.133] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.4 ± 0.2 | 87.3 ± 0.6 | 1.253 [1.247, 1.258] | 1.062 [1.057, 1.068] | 1.218 [1.213, 1.223] | 1.038 [1.034, 1.045] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.1 ± 0.2 | 94.4 ± 0.6 | 1.247 [1.241, 1.252] | 1.148 [1.142, 1.154] | 1.212 [1.207, 1.217] | 1.122 [1.117, 1.129] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 43.0 ± 0.2 | 116.7 ± 0.6 | 1.242 [1.236, 1.248] | 1.419 [1.411, 1.429] | 1.208 [1.202, 1.213] | 1.388 [1.379, 1.399] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.3 ± 0.2 | 116.1 ± 0.6 | 1.078 [1.074, 1.082] | 1.413 [1.404, 1.423] | 1.048 [1.044, 1.051] | 1.381 [1.373, 1.393] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.6 ± 0.2 | 94.8 ± 0.6 | 1.086 [1.082, 1.090] | 1.153 [1.147, 1.159] | 1.056 [1.052, 1.059] | 1.128 [1.122, 1.135] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 37.7 ± 0.2 | 87.4 ± 0.6 | 1.089 [1.085, 1.093] | 1.064 [1.058, 1.068] | 1.059 [1.055, 1.062] | 1.040 [1.036, 1.045] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 87.1 ± 0.7 | 1.253 [1.248, 1.258] | 1.059 [1.054, 1.065] | 1.218 [1.213, 1.223] | 1.036 [1.031, 1.042] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 37.9 ± 0.2 | 85.7 ± 0.7 | 1.095 [1.090, 1.099] | 1.042 [1.038, 1.047] | 1.064 [1.060, 1.068] | 1.019 [1.016, 1.024] | 0.00 / 0.04 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.6 ± 0.2 | 85.2 ± 0.7 | 1.057 [1.053, 1.060] | 1.036 [1.032, 1.040] | 1.027 [1.024, 1.030] | 1.013 [1.010, 1.017] | 1.00 / 0.96 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 77.1 ± 0.3 | 116.9 ± 0.7 | 2.228 [2.215, 2.239] | 1.422 [1.413, 1.432] | 2.165 [2.154, 2.176] | 1.390 [1.382, 1.402] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 55.0 ± 0.2 | 94.8 ± 0.6 | 1.588 [1.580, 1.596] | 1.153 [1.146, 1.159] | 1.544 [1.537, 1.551] | 1.127 [1.121, 1.134] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.4 ± 0.2 | 87.5 ± 0.7 | 1.255 [1.250, 1.260] | 1.064 [1.059, 1.070] | 1.220 [1.215, 1.225] | 1.040 [1.036, 1.047] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 94.8 ± 0.6 | 1.251 [1.245, 1.256] | 1.152 [1.146, 1.159] | 1.216 [1.211, 1.221] | 1.127 [1.121, 1.135] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 43.1 ± 0.2 | 116.6 ± 0.6 | 1.244 [1.238, 1.250] | 1.418 [1.409, 1.428] | 1.210 [1.204, 1.215] | 1.387 [1.378, 1.398] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.4 ± 0.2 | 116.6 ± 0.6 | 1.080 [1.076, 1.084] | 1.418 [1.409, 1.427] | 1.050 [1.046, 1.054] | 1.386 [1.378, 1.398] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 37.7 ± 0.2 | 95.1 ± 0.7 | 1.088 [1.084, 1.092] | 1.156 [1.150, 1.163] | 1.057 [1.054, 1.061] | 1.131 [1.125, 1.139] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 37.8 ± 0.2 | 87.6 ± 0.6 | 1.091 [1.087, 1.095] | 1.065 [1.060, 1.070] | 1.060 [1.057, 1.064] | 1.041 [1.037, 1.047] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 87.1 ± 0.6 | 1.251 [1.246, 1.257] | 1.059 [1.054, 1.065] | 1.216 [1.212, 1.222] | 1.035 [1.032, 1.042] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 37.9 ± 0.2 | 85.6 ± 0.7 | 1.096 [1.091, 1.100] | 1.041 [1.037, 1.046] | 1.065 [1.061, 1.069] | 1.018 [1.015, 1.023] | – |

### AAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 77.3 ± 0.3 | 1.004 [1.004, 1.005] | 117.9 ± 0.7 | 1.006 [1.006, 1.008] | 0.9198 (0.9245) |
| flagged angles unusable | 4/4/4/4, sub-area | 77.0 ± 0.3 | 1.000 [1.000, 1.001] | 117.3 ± 0.7 | 1.002 [1.001, 1.002] | 0.9246 (0.9245) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 76.0 ± 0.3 | 0.987 [0.986, 0.988] | 115.4 ± 0.7 | 0.985 [0.984, 0.987] | 0.9437 (0.9245) |
| one global angle range | 4/4/4/4, sub-area | 77.1 ± 0.3 | 1.002 [1.000, 1.003] | 116.9 ± 0.7 | 0.998 [0.997, 1.000] | 0.9246 (0.9245) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 1.001 [1.001, 1.002] | 87.3 ± 0.7 | 1.003 [1.002, 1.004] | 0.9092 (0.9108) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 1.001 [1.000, 1.001] | 87.2 ± 0.7 | 1.002 [1.001, 1.002] | 0.9103 (0.9108) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 42.8 ± 0.2 | 0.986 [0.985, 0.987] | 85.8 ± 0.6 | 0.985 [0.984, 0.986] | 0.9298 (0.9108) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.3 ± 0.2 | 0.999 [0.998, 1.000] | 87.1 ± 0.6 | 1.000 [0.999, 1.001] | 0.9112 (0.9108) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.0 ± 0.2 | 0.984 [0.982, 0.985] | 82.6 ± 0.7 | 0.982 [0.981, 0.985] | 0.9247 (0.9058) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 180.1 ± 0.7 | 0.988 [0.987, 0.989] | 248.3 ± 1.1 | 0.985 [0.984, 0.986] | 0.9305 (0.9140) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.1 ± 0.2 | 0.985 [0.983, 0.985] | 83.0 ± 0.7 | 0.982 [0.981, 0.984] | 0.9235 (0.9046) |
| no angles at all, float positions (F/F/0/0) | network, float | 35.9 ± 0.2 | 1.008 [1.006, 1.009] | 85.1 ± 0.7 | 1.012 [1.009, 1.015] | 0.9019 (0.9058) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.6 ± 0.2 | 1.019 [1.017, 1.022] | 85.2 ± 0.7 | 1.001 [0.999, 1.004] | 0.9022 (0.9019) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 36.0 ± 0.2 | 1.011 [1.009, 1.012] | 85.7 ± 0.7 | 1.020 [1.017, 1.023] | 0.8984 (0.9058) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 36.0 ± 0.2 | 1.011 [1.010, 1.013] | 86.2 ± 0.7 | 1.021 [1.017, 1.024] | 0.8974 (0.9046) |

### AAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.4 | 54.4 | -0.018 ± 0.005 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.6 | 71.7 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 88.9 | 89.9 | -0.011 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.977 [0.973, 0.983] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.975 [0.970, 0.981] | |
| y step 150 um | z0, |eta| 0-1.1 | 45.8 | 45.7 | +0.001 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.9 | 106.8 | +0.001 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 265.1 | 264.2 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.989, 0.999] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.992 [0.987, 0.997] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.5 | 33.5 | +0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.2 | 47.2 | +0.000 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 62.7 | 62.9 | -0.004 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.994 [0.990, 0.998] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 45.3 | 45.2 | +0.002 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 104.5 | 104.5 | +0.000 ± 0.003 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 258.1 | 257.4 | +0.003 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.991, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.999 [0.995, 1.002] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.001 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | +0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 58.8 | 58.8 | +0.001 ± 0.002 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.003 [1.001, 1.004] | |
| x step 150 um | z0, |eta| 0-1.1 | 68.0 | 68.6 | -0.009 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 124.5 | 124.2 | +0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 279.8 | 279.9 | -0.000 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.989 [0.984, 0.994] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.987 [0.982, 0.992] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 58.8 | 58.7 | +0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 47.7 | 47.6 | +0.002 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 106.1 | 106.1 | -0.000 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 259.1 | 258.9 | +0.000 ± 0.003 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.999 [0.996, 1.004] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.998 [0.994, 1.002] | |

### AAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.7 (1.000 ± 0.000) | 15.6 (1.000 ± 0.000) | 35.9 (1.000 ± 0.000) | 17.0 (1.000 ± 0.000) | 20.7 (1.000 ± 0.000) | 33.3 (1.000 ± 0.000) | 1243.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.8 (1.002 ± 0.017) | 15.8 (1.014 ± 0.018) | 36.5 (1.016 ± 0.013) | 16.2 (0.951 ± 0.042) | 21.4 (1.032 ± 0.016) | 34.5 (1.036 ± 0.012) | 1252.9 (1.007 ± 0.006) |
| unquantized, no cluster limit, new angle table | 29.7 (1.000 ± 0.009) | 15.6 (1.001 ± 0.009) | 36.0 (1.003 ± 0.009) | 17.8 (1.046 ± 0.024) | 20.8 (1.005 ± 0.007) | 33.5 (1.008 ± 0.009) | 1239.7 (0.997 ± 0.016) |
| network, float | 30.6 (1.030 ± 0.026) | 17.5 (1.121 ± 0.031) | 37.4 (1.042 ± 0.018) | 16.2 (0.951 ± 0.045) | 22.8 (1.100 ± 0.021) | 35.4 (1.064 ± 0.017) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4, sub-area | 73.5 (2.476 ± 0.089) | 58.1 (3.735 ± 0.121) | 77.8 (2.166 ± 0.066) | 59.4 (3.487 ± 0.385) | 63.4 (3.062 ± 0.091) | 76.4 (2.294 ± 0.069) | 1212.9 (0.975 ± 0.022) |
| 4/4/4/4, whole sensor | 171.6 (5.779 ± 0.226) | 148.1 (9.513 ± 0.319) | 193.0 (5.378 ± 0.187) | 144.7 (8.499 ± 0.664) | 159.3 (7.692 ± 0.229) | 188.1 (5.652 ± 0.176) | 1325.4 (1.066 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.0 (1.346 ± 0.041) | 27.6 (1.774 ± 0.053) | 44.8 (1.247 ± 0.032) | 27.7 (1.624 ± 0.124) | 32.2 (1.555 ± 0.040) | 42.2 (1.267 ± 0.032) | 1204.8 (0.969 ± 0.021) |
| bending-angle only 6/6/0/4, whole sensor | 74.0 (2.492 ± 0.095) | 58.0 (3.728 ± 0.119) | 77.7 (2.164 ± 0.067) | 59.5 (3.492 ± 0.387) | 63.3 (3.059 ± 0.091) | 76.2 (2.289 ± 0.069) | 1178.3 (0.947 ± 0.022) |
| bending-angle only, float (F/F/0/F) | 30.4 (1.024 ± 0.024) | 17.2 (1.105 ± 0.031) | 37.5 (1.045 ± 0.019) | 16.1 (0.943 ± 0.046) | 22.8 (1.100 ± 0.021) | 35.5 (1.065 ± 0.017) | 1206.3 (0.970 ± 0.021) |
| positions only, float (F/F/0/0) | 30.6 (1.032 ± 0.024) | 16.7 (1.074 ± 0.027) | 37.6 (1.048 ± 0.019) | 16.2 (0.951 ± 0.045) | 22.6 (1.093 ± 0.020) | 35.6 (1.069 ± 0.017) | 1193.8 (0.960 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 51.4 (1.730 ± 0.072) | 38.9 (2.500 ± 0.076) | 57.6 (1.605 ± 0.046) | 38.1 (2.236 ± 0.178) | 42.8 (2.067 ± 0.057) | 54.8 (1.648 ± 0.044) | 1220.1 (0.981 ± 0.021) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 39.9 (1.343 ± 0.041) | 27.8 (1.786 ± 0.054) | 44.9 (1.251 ± 0.031) | 27.7 (1.626 ± 0.122) | 32.0 (1.547 ± 0.039) | 42.6 (1.279 ± 0.032) | 1232.6 (0.991 ± 0.020) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 40.0 (1.345 ± 0.043) | 27.9 (1.795 ± 0.057) | 44.5 (1.239 ± 0.030) | 29.0 (1.703 ± 0.132) | 32.2 (1.554 ± 0.040) | 42.7 (1.282 ± 0.032) | 1219.8 (0.981 ± 0.021) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 39.5 (1.330 ± 0.041) | 27.5 (1.765 ± 0.054) | 44.7 (1.245 ± 0.033) | 28.0 (1.643 ± 0.130) | 31.6 (1.527 ± 0.039) | 42.1 (1.264 ± 0.034) | 1223.6 (0.984 ± 0.020) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 33.0 (1.111 ± 0.035) | 20.4 (1.310 ± 0.044) | 38.3 (1.068 ± 0.023) | 20.7 (1.218 ± 0.101) | 25.4 (1.229 ± 0.030) | 36.1 (1.085 ± 0.022) | 1204.8 (0.969 ± 0.021) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 32.8 (1.106 ± 0.034) | 20.5 (1.317 ± 0.043) | 38.2 (1.064 ± 0.023) | 22.1 (1.296 ± 0.101) | 25.8 (1.245 ± 0.031) | 35.7 (1.074 ± 0.022) | 1220.6 (0.981 ± 0.020) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 33.6 (1.130 ± 0.037) | 20.5 (1.316 ± 0.044) | 38.6 (1.074 ± 0.022) | 20.5 (1.201 ± 0.103) | 25.7 (1.242 ± 0.031) | 36.1 (1.085 ± 0.022) | 1199.3 (0.964 ± 0.022) |
| bending-angle only 6/6/0/4, sub-area | 40.0 (1.346 ± 0.041) | 27.6 (1.774 ± 0.053) | 44.8 (1.247 ± 0.032) | 27.7 (1.624 ± 0.124) | 32.2 (1.555 ± 0.040) | 42.2 (1.267 ± 0.032) | 1204.8 (0.969 ± 0.021) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 34.0 (1.144 ± 0.035) | 20.7 (1.332 ± 0.042) | 38.7 (1.077 ± 0.023) | 21.9 (1.284 ± 0.118) | 26.0 (1.256 ± 0.030) | 36.1 (1.085 ± 0.021) | 1215.4 (0.977 ± 0.021) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 33.1 (1.116 ± 0.036) | 18.0 (1.160 ± 0.032) | 37.9 (1.057 ± 0.019) | 16.4 (0.965 ± 0.061) | 22.9 (1.106 ± 0.023) | 35.5 (1.066 ± 0.020) | 1190.4 (0.957 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (1.000 ± 0.018) | 16.4 (1.051 ± 0.023) | 36.6 (1.020 ± 0.016) | 16.2 (0.951 ± 0.043) | 21.4 (1.033 ± 0.018) | 34.7 (1.041 ± 0.015) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 71.6 (2.411 ± 0.083) | 56.0 (3.597 ± 0.118) | 77.0 (2.144 ± 0.065) | 56.8 (3.334 ± 0.371) | 61.2 (2.955 ± 0.079) | 75.4 (2.266 ± 0.068) | 1218.2 (0.979 ± 0.023) |

### AAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 60.9 (1.000 ± 0.000) | 36.2 (1.000 ± 0.000) | 88.3 (1.000 ± 0.000) | 37.4 (1.000 ± 0.000) | 45.5 (1.000 ± 0.000) | 81.2 (1.000 ± 0.000) | 3410.5 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 59.7 (0.981 ± 0.015) | 36.1 (0.998 ± 0.013) | 87.4 (0.990 ± 0.016) | 35.7 (0.954 ± 0.037) | 45.1 (0.992 ± 0.011) | 80.2 (0.987 ± 0.014) | 3394.9 (0.995 ± 0.005) |
| unquantized, no cluster limit, new angle table | 61.0 (1.003 ± 0.012) | 36.8 (1.018 ± 0.010) | 88.2 (0.999 ± 0.011) | 37.8 (1.009 ± 0.019) | 46.0 (1.012 ± 0.008) | 81.4 (1.002 ± 0.012) | 3458.4 (1.014 ± 0.019) |
| network, float | 61.2 (1.005 ± 0.021) | 38.3 (1.059 ± 0.023) | 87.2 (0.988 ± 0.020) | 36.4 (0.972 ± 0.046) | 47.7 (1.050 ± 0.017) | 80.2 (0.987 ± 0.019) | 3391.8 (0.995 ± 0.026) |
| 4/4/4/4, sub-area | 100.3 (1.647 ± 0.073) | 78.9 (2.181 ± 0.072) | 117.9 (1.335 ± 0.048) | 78.1 (2.086 ± 0.147) | 85.7 (1.886 ± 0.050) | 112.6 (1.386 ± 0.052) | 3452.8 (1.012 ± 0.026) |
| 4/4/4/4, whole sensor | 238.2 (3.915 ± 0.182) | 201.2 (5.565 ± 0.208) | 262.7 (2.977 ± 0.116) | 182.5 (4.875 ± 0.457) | 212.5 (4.675 ± 0.138) | 252.7 (3.111 ± 0.130) | 3812.2 (1.118 ± 0.038) |
| bending-angle only 6/6/0/4, sub-area | 69.0 (1.134 ± 0.041) | 43.1 (1.193 ± 0.036) | 93.2 (1.057 ± 0.028) | 40.8 (1.091 ± 0.067) | 53.3 (1.172 ± 0.026) | 85.1 (1.048 ± 0.029) | 3068.7 (0.900 ± 0.025) |
| bending-angle only 6/6/0/4, whole sensor | 101.4 (1.666 ± 0.076) | 79.3 (2.192 ± 0.071) | 119.2 (1.351 ± 0.050) | 78.3 (2.090 ± 0.149) | 85.9 (1.890 ± 0.049) | 113.0 (1.391 ± 0.052) | 3172.2 (0.930 ± 0.029) |
| bending-angle only, float (F/F/0/F) | 61.7 (1.015 ± 0.022) | 38.1 (1.054 ± 0.023) | 90.9 (1.030 ± 0.021) | 37.2 (0.994 ± 0.045) | 47.8 (1.051 ± 0.017) | 83.2 (1.025 ± 0.020) | 3104.0 (0.910 ± 0.026) |
| positions only, float (F/F/0/0) | 62.3 (1.024 ± 0.022) | 38.8 (1.072 ± 0.022) | 89.8 (1.018 ± 0.020) | 38.1 (1.016 ± 0.046) | 47.8 (1.052 ± 0.017) | 81.8 (1.007 ± 0.018) | 3123.5 (0.916 ± 0.027) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 80.2 (1.317 ± 0.049) | 54.2 (1.499 ± 0.045) | 100.4 (1.137 ± 0.032) | 47.5 (1.269 ± 0.093) | 63.1 (1.387 ± 0.033) | 93.8 (1.154 ± 0.035) | 3245.1 (0.951 ± 0.026) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 69.5 (1.142 ± 0.040) | 43.5 (1.204 ± 0.035) | 93.3 (1.057 ± 0.029) | 41.5 (1.110 ± 0.067) | 53.8 (1.184 ± 0.027) | 85.6 (1.054 ± 0.028) | 3234.9 (0.949 ± 0.028) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 78.2 (1.285 ± 0.046) | 54.5 (1.507 ± 0.045) | 100.1 (1.134 ± 0.032) | 47.8 (1.276 ± 0.082) | 61.5 (1.352 ± 0.031) | 93.0 (1.145 ± 0.033) | 3216.3 (0.943 ± 0.028) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 101.4 (1.666 ± 0.067) | 77.1 (2.132 ± 0.074) | 121.9 (1.381 ± 0.047) | 76.2 (2.036 ± 0.135) | 85.2 (1.875 ± 0.050) | 115.8 (1.425 ± 0.053) | 3381.4 (0.991 ± 0.028) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 98.2 (1.613 ± 0.071) | 77.5 (2.144 ± 0.069) | 122.8 (1.391 ± 0.049) | 78.7 (2.102 ± 0.130) | 84.4 (1.856 ± 0.049) | 115.7 (1.424 ± 0.054) | 3297.4 (0.967 ± 0.030) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 78.5 (1.289 ± 0.045) | 54.4 (1.505 ± 0.041) | 101.0 (1.145 ± 0.032) | 49.9 (1.332 ± 0.087) | 61.8 (1.359 ± 0.031) | 93.0 (1.145 ± 0.034) | 3255.0 (0.954 ± 0.027) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 67.0 (1.101 ± 0.035) | 42.8 (1.185 ± 0.031) | 93.2 (1.056 ± 0.029) | 42.4 (1.131 ± 0.069) | 52.2 (1.148 ± 0.023) | 83.8 (1.032 ± 0.030) | 3140.2 (0.921 ± 0.028) |
| bending-angle only 6/6/0/4, sub-area | 69.0 (1.134 ± 0.041) | 43.1 (1.193 ± 0.036) | 93.2 (1.057 ± 0.028) | 40.8 (1.091 ± 0.067) | 53.3 (1.172 ± 0.026) | 85.1 (1.048 ± 0.029) | 3068.7 (0.900 ± 0.025) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 61.6 (1.011 ± 0.028) | 40.2 (1.112 ± 0.026) | 92.6 (1.049 ± 0.025) | 40.4 (1.080 ± 0.045) | 48.2 (1.060 ± 0.021) | 84.0 (1.034 ± 0.025) | 3240.8 (0.950 ± 0.026) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 64.6 (1.062 ± 0.026) | 39.1 (1.082 ± 0.026) | 89.3 (1.012 ± 0.019) | 37.6 (1.004 ± 0.042) | 48.1 (1.059 ± 0.018) | 81.9 (1.009 ± 0.020) | 3115.7 (0.914 ± 0.026) |
| x F / y F / alpha F / beta F, all clusters sent | 59.3 (0.975 ± 0.018) | 35.8 (0.990 ± 0.016) | 85.9 (0.973 ± 0.020) | 35.2 (0.940 ± 0.042) | 45.2 (0.994 ± 0.014) | 78.3 (0.964 ± 0.018) | 3377.4 (0.990 ± 0.026) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 96.5 (1.587 ± 0.069) | 75.0 (2.075 ± 0.066) | 115.8 (1.312 ± 0.045) | 74.7 (1.996 ± 0.147) | 82.1 (1.806 ± 0.049) | 110.6 (1.361 ± 0.051) | 3443.3 (1.010 ± 0.027) |

### AAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three at random. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.6 (1.000 [1.000, 1.000]; forced 1.000) | 29.7 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 15.8 (1.014 [1.002, 1.037]; forced 1.030) | 29.8 (1.002 [0.987, 1.018]; forced 1.004) | 35.1 (1.013 [1.011, 1.015]; forced 1.017) |
| unquantized, no cluster limit, new angle table | 15.6 (1.001 [0.998, 1.013]; forced 1.000) | 29.7 (1.000 [0.987, 1.003]; forced 1.000) | 34.6 (1.001 [0.999, 1.002]; forced 1.000) |
| network, float | 17.5 (1.121 [1.088, 1.154]; forced 1.028) | 30.6 (1.030 [1.016, 1.067]; forced 1.005) | 35.6 (1.029 [1.026, 1.031]; forced 1.017) |
| x F / y F / alpha F / beta F, all clusters sent | 16.4 (1.051 [1.031, 1.077]; forced 1.028) | 29.7 (1.000 [0.984, 1.018]; forced 1.005) | 35.0 (1.012 [1.009, 1.014]; forced 1.017) |
| bending-angle only, float (F/F/0/F) | 17.2 (1.105 [1.072, 1.137]; forced 1.028) | 30.4 (1.024 [1.006, 1.053]; forced 1.005) | 35.6 (1.029 [1.027, 1.032]; forced 1.017) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.0 (1.031 [1.015, 1.058]; forced 1.028) | 29.4 (0.990 [0.975, 1.006]; forced 1.005) | 35.1 (1.014 [1.010, 1.015]; forced 1.017) |
| 4/4/4/4, sub-area | 58.1 (3.735 [3.634, 3.862]; forced 3.574) | 73.5 (2.476 [2.402, 2.569]; forced 2.452) | 77.0 (2.224 [2.211, 2.235]; forced 2.214) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.0 (3.597 [3.500, 3.722]; forced 3.574) | 71.6 (2.411 [2.342, 2.504]; forced 2.452) | 76.0 (2.196 [2.183, 2.207]; forced 2.214) |
| bending-angle only 6/6/0/4, sub-area | 27.6 (1.774 [1.734, 1.835]; forced 1.667) | 40.0 (1.346 [1.304, 1.386]; forced 1.309) | 43.4 (1.253 [1.248, 1.258]; forced 1.241) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.695 [1.654, 1.744]; forced 1.667) | 38.9 (1.309 [1.278, 1.352]; forced 1.309) | 42.8 (1.236 [1.230, 1.241]; forced 1.241) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.938 [0.922, 0.959] (-3.5 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.970 [0.944, 0.979] (-1.7 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.984 [0.982, 0.985] (-12.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.933 [0.919, 0.957] (-3.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.968 [0.947, 0.979] (-2.0 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.985 [0.983, 0.985] (-11.9 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.963 [0.953, 0.974] (-3.3 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.974 [0.965, 0.986] (-2.4 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.987 [0.986, 0.988] (-12.5 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.955 [0.941, 0.966] (-3.6 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.972 [0.967, 0.991] (-2.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.986 [0.985, 0.987] (-11.4 sd)

### AAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7925 (+0.0000 ± 0.0000) | 0.8681 (+0.0000 ± 0.0000) | 0.6970 (+0.0000 ± 0.0000) | 0.8028 (+0.0000 ± 0.0000) | 0.0909 ± 0.0011 |
| unquantized, no cluster limit, size-blind | 0.7889 (-0.0036 ± 0.0011) | 0.8648 (-0.0034 ± 0.0015) | 0.6917 (-0.0053 ± 0.0017) | 0.7977 (-0.0052 ± 0.0024) | 0.0957 ± 0.0011 |
| unquantized, no cluster limit, new angle table | 0.7911 (-0.0014 ± 0.0006) | 0.8668 (-0.0013 ± 0.0006) | 0.6950 (-0.0020 ± 0.0008) | 0.8009 (-0.0019 ± 0.0009) | 0.0915 ± 0.0011 |
| network, float | 0.7876 (-0.0050 ± 0.0016) | 0.8566 (-0.0115 ± 0.0022) | 0.6906 (-0.0064 ± 0.0025) | 0.7864 (-0.0165 ± 0.0034) | 0.0983 ± 0.0011 |
| 4/4/4/4, sub-area | 0.7337 (-0.0588 ± 0.0038) | 0.7679 (-0.1002 ± 0.0043) | 0.6051 (-0.0919 ± 0.0060) | 0.6530 (-0.1498 ± 0.0066) | 0.2097 ± 0.0016 |
| 4/4/4/4, whole sensor | 0.6333 (-0.1592 ± 0.0053) | 0.6722 (-0.1960 ± 0.0056) | 0.4925 (-0.2045 ± 0.0076) | 0.5421 (-0.2607 ± 0.0078) | 0.5786 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7800 (-0.0125 ± 0.0028) | 0.8266 (-0.0415 ± 0.0034) | 0.6786 (-0.0185 ± 0.0045) | 0.7416 (-0.0612 ± 0.0054) | 0.1039 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7323 (-0.0602 ± 0.0038) | 0.7662 (-0.1019 ± 0.0043) | 0.6036 (-0.0934 ± 0.0060) | 0.6507 (-0.1521 ± 0.0066) | 0.2132 ± 0.0016 |
| bending-angle only, float (F/F/0/F) | 0.7871 (-0.0055 ± 0.0016) | 0.8556 (-0.0126 ± 0.0022) | 0.6904 (-0.0067 ± 0.0025) | 0.7856 (-0.0173 ± 0.0034) | 0.0990 ± 0.0011 |
| positions only, float (F/F/0/0) | 0.7852 (-0.0073 ± 0.0015) | 0.8544 (-0.0137 ± 0.0021) | 0.6884 (-0.0086 ± 0.0023) | 0.7840 (-0.0189 ± 0.0032) | 0.1021 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7610 (-0.0315 ± 0.0038) | 0.8000 (-0.0681 ± 0.0045) | 0.6480 (-0.0490 ± 0.0059) | 0.7015 (-0.1014 ± 0.0069) | 0.1257 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7791 (-0.0134 ± 0.0028) | 0.8262 (-0.0420 ± 0.0035) | 0.6775 (-0.0195 ± 0.0045) | 0.7418 (-0.0611 ± 0.0054) | 0.1045 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7795 (-0.0130 ± 0.0028) | 0.8264 (-0.0418 ± 0.0034) | 0.6778 (-0.0192 ± 0.0044) | 0.7423 (-0.0605 ± 0.0053) | 0.1026 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7817 (-0.0108 ± 0.0029) | 0.8283 (-0.0399 ± 0.0035) | 0.6802 (-0.0168 ± 0.0046) | 0.7440 (-0.0589 ± 0.0054) | 0.1005 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7870 (-0.0055 ± 0.0023) | 0.8454 (-0.0228 ± 0.0031) | 0.6893 (-0.0078 ± 0.0036) | 0.7706 (-0.0323 ± 0.0047) | 0.0970 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7859 (-0.0066 ± 0.0023) | 0.8449 (-0.0232 ± 0.0030) | 0.6882 (-0.0088 ± 0.0035) | 0.7699 (-0.0329 ± 0.0046) | 0.0992 ± 0.0012 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7853 (-0.0072 ± 0.0023) | 0.8439 (-0.0243 ± 0.0029) | 0.6870 (-0.0100 ± 0.0035) | 0.7673 (-0.0355 ± 0.0046) | 0.1003 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7800 (-0.0125 ± 0.0028) | 0.8266 (-0.0415 ± 0.0034) | 0.6786 (-0.0185 ± 0.0045) | 0.7416 (-0.0612 ± 0.0054) | 0.1039 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7844 (-0.0081 ± 0.0022) | 0.8436 (-0.0246 ± 0.0030) | 0.6862 (-0.0108 ± 0.0035) | 0.7673 (-0.0355 ± 0.0046) | 0.1018 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7827 (-0.0098 ± 0.0019) | 0.8478 (-0.0204 ± 0.0025) | 0.6845 (-0.0126 ± 0.0030) | 0.7737 (-0.0291 ± 0.0038) | 0.1022 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7881 (-0.0045 ± 0.0014) | 0.8636 (-0.0045 ± 0.0018) | 0.6913 (-0.0057 ± 0.0021) | 0.7967 (-0.0061 ± 0.0028) | 0.0956 ± 0.0011 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7329 (-0.0596 ± 0.0038) | 0.7702 (-0.0980 ± 0.0044) | 0.6035 (-0.0935 ± 0.0059) | 0.6562 (-0.1467 ± 0.0067) | 0.2042 ± 0.0016 |

### AAAA: flags outside the fixed points

A quantization scenario better than its float anchor by more than its band and 2 sd; correct-hit pull RMS outside 1 ± 0.15 (all surfaces); d0 or z0 pull RMS outside 1 ± 0.15 and more than 0.03 further from 1 than its float anchor (whose own pulls are outside, like those of "unquantized, no cluster limit").

- x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.985 [0.983, 0.985], 11.9 sd)
- x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.982 [0.981, 0.984], 9.1 sd)
- x F / y F / alpha 3b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.5 sd)
- x F / y F / alpha 4b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.2 sd)
- x F / y F / alpha F / beta 5b: z0 better than "network, float" by more than its band (ratio 0.997 [0.997, 0.999], 2.6 sd)
- x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.2 sd)
- x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.992 [0.990, 0.994], 3.8 sd)
- x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.990 [0.988, 0.992], 5.4 sd)
- x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.988 [0.986, 0.989], 8.0 sd)
- x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.995 [0.993, 0.996], 3.7 sd)
- x 37.5um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.996 [0.995, 0.997], 4.0 sd)
- x 9.375um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.4 sd)
- x F / y 2.34375um / alpha F / beta F: z0 better than "network, float" by more than its band (ratio 0.997 [0.997, 1.000], 2.2 sd)
- x F / y 600um / alpha F / beta F: d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.984 [0.982, 0.985], 12.6 sd)
- x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.982 [0.981, 0.985], 9.5 sd)
- x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.990 [0.989, 0.992], 5.8 sd)
- x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 3.2 sd)
- x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.989 [0.987, 0.991], 5.0 sd)
- x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.991, 0.996], 3.0 sd)

