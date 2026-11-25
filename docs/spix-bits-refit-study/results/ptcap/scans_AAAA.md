## AAAA: scans, allocations, controls

Run 2026-11-17 21:20 CST. Quantization scenarios analysed: 123 of 123 (complete on all five scan files). Prompt tracks unless stated: n = 73,135. Widths = 68 % of |delivered − true| about zero in µm ± bootstrap sd; ratios with 68 % paired bootstrap bands. In-sample; the angles are placeholders.

### AAAA: scan of y, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y 600um / alpha F / beta F | 173.3 ± 0.7 | 101.4 ± 0.8 | 5.008 [4.978, 5.036] | 1.234 [1.226, 1.242] | 4.889 [4.864, 4.920] | 1.213 [1.205, 1.221] | 600 / 2 / 4 | 1.26 / 1.19 | 486 / 973 | 0.9231 ± 0.0011 | 0.0344 / 0.0216 | 0.5537 |
| x F / y 300um / alpha F / beta F | 115.4 ± 0.5 | 90.9 ± 0.8 | 3.334 [3.313, 3.353] | 1.105 [1.098, 1.112] | 3.255 [3.238, 3.274] | 1.087 [1.080, 1.093] | 300 / 3 / 5 | 1.18 / 1.18 | 368 / 1003 | 0.9241 ± 0.0011 | 0.0275 / 0.0179 | 0.3846 |
| x F / y 150um / alpha F / beta F | 77.2 ± 0.3 | 85.8 ± 0.6 | 2.229 [2.217, 2.241] | 1.044 [1.038, 1.048] | 2.177 [2.166, 2.188] | 1.026 [1.020, 1.031] | 150 / 4 / 6 | 1.15 / 1.19 | 345 / 1028 | 0.9225 ± 0.0011 | 0.0245 / 0.0163 | 0.2121 |
| x F / y 75um / alpha F / beta F | 55.0 ± 0.2 | 83.9 ± 0.7 | 1.588 [1.580, 1.596] | 1.021 [1.016, 1.026] | 1.551 [1.544, 1.558] | 1.004 [0.999, 1.008] | 75 / 5 / 7 | 1.16 / 1.20 | 368 / 1095 | 0.9193 ± 0.0012 | 0.0231 / 0.0157 | 0.1262 |
| x F / y 37.5um / alpha F / beta F | 43.2 ± 0.2 | 83.8 ± 0.7 | 1.247 [1.241, 1.253] | 1.019 [1.015, 1.023] | 1.217 [1.213, 1.223] | 1.002 [0.998, 1.005] | 37.5 / 6 / 8 | 1.19 / 1.22 | 394 / 1123 | 0.9159 ± 0.0012 | 0.0228 / 0.0154 | 0.1025 |
| x F / y 18.75um / alpha F / beta F | 37.6 ± 0.2 | 83.9 ± 0.7 | 1.086 [1.082, 1.090] | 1.021 [1.016, 1.024] | 1.060 [1.057, 1.064] | 1.004 [1.001, 1.006] | 18.8 / 7 / 9 | 1.20 / 1.22 | 395 / 1135 | 0.9131 ± 0.0012 | 0.0225 / 0.0153 | 0.0988 |
| x F / y 9.375um / alpha F / beta F | 36.1 ± 0.2 | 83.6 ± 0.7 | 1.042 [1.039, 1.045] | 1.017 [1.014, 1.020] | 1.018 [1.015, 1.021] | 1.000 [0.998, 1.002] | 9.38 / 8 / 10 | 1.22 / 1.22 | 402 / 1148 | 0.9118 ± 0.0012 | 0.0226 / 0.0153 | 0.0973 |
| x F / y 4.6875um / alpha F / beta F | 35.7 ± 0.2 | 83.8 ± 0.7 | 1.031 [1.027, 1.033] | 1.019 [1.015, 1.022] | 1.006 [1.005, 1.008] | 1.002 [1.000, 1.003] | 4.69 / 9 / 11 | 1.22 / 1.22 | 402 / 1132 | 0.9115 ± 0.0012 | 0.0226 / 0.0153 | 0.0973 |
| x F / y 2.34375um / alpha F / beta F | 35.5 ± 0.2 | 83.5 ± 0.7 | 1.026 [1.023, 1.028] | 1.015 [1.012, 1.019] | 1.001 [1.000, 1.003] | 0.998 [0.997, 1.000] | 2.34 / 10 / 12 | 1.22 / 1.23 | 403 / 1145 | 0.9112 ± 0.0012 | 0.0226 / 0.0153 | 0.0973 |

### AAAA: scan of y, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 600um / alpha 4b / beta 4b | 176.2 ± 0.7 | 126.7 ± 0.7 | 5.091 [5.059, 5.121] | 1.541 [1.530, 1.552] | 4.970 [4.944, 5.000] | 1.516 [1.503, 1.527] | 600 / 2 / 4 | 1.18 / 1.16 | 466 / 949 | 0.9283 ± 0.0011 | 0.0412 / 0.0249 | 0.5647 |
| x 150um / y 300um / alpha 4b / beta 4b | 115.1 ± 0.4 | 119.4 ± 0.7 | 3.326 [3.307, 3.345] | 1.453 [1.444, 1.464] | 3.247 [3.232, 3.267] | 1.429 [1.419, 1.440] | 300 / 3 / 5 | 1.13 / 1.15 | 347 / 920 | 0.9309 ± 0.0011 | 0.0325 / 0.0201 | 0.3847 |
| 4/4/4/4, sub-area | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.212 [2.200, 2.224] | 1.417 [1.408, 1.427] | 2.160 [2.150, 2.172] | 1.394 [1.383, 1.404] | 150 / 4 / 6 | 1.12 / 1.16 | 310 / 954 | 0.9303 ± 0.0011 | 0.0278 / 0.0177 | 0.2076 |
| x 150um / y 75um / alpha 4b / beta 4b | 54.5 ± 0.2 | 116.2 ± 0.7 | 1.574 [1.565, 1.582] | 1.413 [1.404, 1.423] | 1.537 [1.529, 1.545] | 1.390 [1.380, 1.399] | 75 / 5 / 7 | 1.15 / 1.17 | 338 / 1023 | 0.9273 ± 0.0011 | 0.0256 / 0.0169 | 0.1224 |
| x 150um / y 37.5um / alpha 4b / beta 4b | 42.7 ± 0.2 | 115.7 ± 0.6 | 1.234 [1.228, 1.240] | 1.408 [1.399, 1.417] | 1.205 [1.200, 1.210] | 1.384 [1.374, 1.394] | 37.5 / 6 / 8 | 1.18 / 1.17 | 363 / 1054 | 0.9244 ± 0.0011 | 0.0250 / 0.0165 | 0.0987 |
| x 150um / y 18.75um / alpha 4b / beta 4b | 37.1 ± 0.2 | 115.7 ± 0.6 | 1.072 [1.068, 1.076] | 1.408 [1.399, 1.418] | 1.047 [1.043, 1.051] | 1.384 [1.374, 1.395] | 18.8 / 7 / 9 | 1.20 / 1.17 | 371 / 1051 | 0.9217 ± 0.0012 | 0.0247 / 0.0163 | 0.0950 |
| x 150um / y 9.375um / alpha 4b / beta 4b | 35.6 ± 0.2 | 115.8 ± 0.6 | 1.030 [1.026, 1.033] | 1.408 [1.400, 1.418] | 1.005 [1.003, 1.008] | 1.385 [1.375, 1.395] | 9.38 / 8 / 10 | 1.21 / 1.17 | 374 / 1060 | 0.9207 ± 0.0012 | 0.0246 / 0.0163 | 0.0936 |
| x 150um / y 4.6875um / alpha 4b / beta 4b | 35.2 ± 0.2 | 115.9 ± 0.6 | 1.017 [1.014, 1.020] | 1.410 [1.401, 1.420] | 0.993 [0.991, 0.996] | 1.387 [1.376, 1.397] | 4.69 / 9 / 11 | 1.21 / 1.17 | 377 / 1059 | 0.9203 ± 0.0012 | 0.0246 / 0.0163 | 0.0933 |
| x 150um / y 2.34375um / alpha 4b / beta 4b | 35.0 ± 0.2 | 116.0 ± 0.6 | 1.012 [1.010, 1.015] | 1.411 [1.402, 1.421] | 0.988 [0.987, 0.991] | 1.387 [1.377, 1.398] | 2.34 / 10 / 12 | 1.22 / 1.17 | 376 / 1059 | 0.9200 ± 0.0012 | 0.0245 / 0.0163 | 0.0936 |
| x 150um / y 1.17188um / alpha 4b / beta 4b | 35.0 ± 0.2 | 116.0 ± 0.6 | 1.011 [1.008, 1.014] | 1.411 [1.402, 1.421] | 0.987 [0.985, 0.990] | 1.388 [1.377, 1.398] | 1.17 / 11 / 13 | 1.22 / 1.17 | 376 / 1058 | 0.9201 ± 0.0012 | 0.0246 / 0.0163 | 0.0935 |
| x 150um / y F / alpha 4b / beta 4b | 35.0 ± 0.2 | 116.0 ± 0.6 | 1.011 [1.008, 1.014] | 1.411 [1.402, 1.421] | 0.987 [0.986, 0.989] | 1.388 [1.377, 1.398] | unquantized | 1.22 / 1.17 | 376 / 1057 | 0.9201 ± 0.0012 | 0.0246 / 0.0163 | 0.0936 |

### AAAA: scan of x, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y F / alpha F / beta F | 35.2 ± 0.2 | 241.3 ± 1.1 | 1.016 [1.013, 1.019] | 2.935 [2.913, 2.958] | 0.992 [0.991, 0.995] | 2.886 [2.863, 2.910] | 600 / 2 / 4 | 1.22 / 1.11 | 350 / 1222 | 0.9219 ± 0.0012 | 0.0284 / 0.0188 | 0.0929 |
| x 300um / y F / alpha F / beta F | 35.1 ± 0.2 | 159.8 ± 0.7 | 1.014 [1.011, 1.016] | 1.944 [1.930, 1.957] | 0.990 [0.988, 0.992] | 1.911 [1.896, 1.926] | 300 / 3 / 5 | 1.22 / 1.14 | 365 / 1084 | 0.9217 ± 0.0011 | 0.0247 / 0.0168 | 0.0928 |
| x 150um / y F / alpha F / beta F | 35.0 ± 0.2 | 116.0 ± 0.6 | 1.012 [1.009, 1.014] | 1.411 [1.402, 1.420] | 0.988 [0.987, 0.990] | 1.387 [1.377, 1.398] | 150 / 4 / 6 | 1.22 / 1.17 | 384 / 1052 | 0.9194 ± 0.0011 | 0.0232 / 0.0159 | 0.0938 |
| x 75um / y F / alpha F / beta F | 35.2 ± 0.2 | 94.4 ± 0.7 | 1.018 [1.015, 1.020] | 1.148 [1.142, 1.154] | 0.993 [0.993, 0.996] | 1.129 [1.122, 1.135] | 75 / 5 / 7 | 1.22 / 1.20 | 396 / 1093 | 0.9163 ± 0.0011 | 0.0225 / 0.0155 | 0.0951 |
| x 37.5um / y F / alpha F / beta F | 35.3 ± 0.2 | 86.8 ± 0.6 | 1.020 [1.017, 1.022] | 1.055 [1.051, 1.060] | 0.996 [0.995, 0.997] | 1.038 [1.033, 1.042] | 37.5 / 6 / 8 | 1.22 / 1.21 | 401 / 1119 | 0.9133 ± 0.0012 | 0.0226 / 0.0154 | 0.0962 |
| x 18.75um / y F / alpha F / beta F | 35.4 ± 0.2 | 84.5 ± 0.6 | 1.023 [1.020, 1.025] | 1.028 [1.024, 1.032] | 0.999 [0.998, 0.999] | 1.011 [1.008, 1.014] | 18.8 / 7 / 9 | 1.22 / 1.22 | 402 / 1134 | 0.9118 ± 0.0012 | 0.0226 / 0.0154 | 0.0970 |
| x 9.375um / y F / alpha F / beta F | 35.4 ± 0.2 | 83.7 ± 0.7 | 1.023 [1.020, 1.025] | 1.018 [1.015, 1.022] | 0.998 [0.998, 0.999] | 1.001 [0.999, 1.003] | 9.38 / 8 / 10 | 1.22 / 1.22 | 404 / 1141 | 0.9113 ± 0.0012 | 0.0226 / 0.0153 | 0.0974 |

### AAAA: scan of x, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | step [µm] / sub-area bits / whole-sensor bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 600um / y 150um / alpha 4b / beta 4b | 77.2 ± 0.3 | 242.4 ± 1.0 | 2.231 [2.218, 2.243] | 2.948 [2.925, 2.971] | 2.178 [2.167, 2.190] | 2.899 [2.875, 2.923] | 600 / 2 / 4 | 1.13 / 1.12 | 295 / 1136 | 0.9300 ± 0.0011 | 0.0372 / 0.0231 | 0.2103 |
| x 300um / y 150um / alpha 4b / beta 4b | 76.8 ± 0.3 | 160.4 ± 0.7 | 2.218 [2.205, 2.229] | 1.950 [1.936, 1.965] | 2.165 [2.155, 2.177] | 1.918 [1.903, 1.934] | 300 / 3 / 5 | 1.12 / 1.14 | 297 / 1002 | 0.9316 ± 0.0010 | 0.0310 / 0.0196 | 0.2089 |
| 4/4/4/4, sub-area | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.212 [2.200, 2.224] | 1.417 [1.408, 1.427] | 2.160 [2.150, 2.172] | 1.394 [1.383, 1.404] | 150 / 4 / 6 | 1.12 / 1.16 | 310 / 954 | 0.9303 ± 0.0011 | 0.0278 / 0.0177 | 0.2076 |
| x 75um / y 150um / alpha 4b / beta 4b | 76.8 ± 0.3 | 95.5 ± 0.6 | 2.218 [2.206, 2.230] | 1.161 [1.155, 1.168] | 2.165 [2.156, 2.178] | 1.142 [1.135, 1.149] | 75 / 5 / 7 | 1.13 / 1.17 | 324 / 990 | 0.9271 ± 0.0011 | 0.0265 / 0.0171 | 0.2097 |
| x 37.5um / y 150um / alpha 4b / beta 4b | 77.0 ± 0.3 | 88.3 ± 0.7 | 2.226 [2.213, 2.238] | 1.073 [1.067, 1.079] | 2.173 [2.163, 2.185] | 1.056 [1.049, 1.060] | 37.5 / 6 / 8 | 1.14 / 1.18 | 340 / 1006 | 0.9247 ± 0.0011 | 0.0260 / 0.0168 | 0.2104 |
| x 18.75um / y 150um / alpha 4b / beta 4b | 77.2 ± 0.3 | 86.3 ± 0.6 | 2.230 [2.217, 2.241] | 1.049 [1.044, 1.055] | 2.177 [2.166, 2.188] | 1.032 [1.027, 1.037] | 18.8 / 7 / 9 | 1.15 / 1.19 | 347 / 1019 | 0.9233 ± 0.0011 | 0.0257 / 0.0167 | 0.2124 |
| x 9.375um / y 150um / alpha 4b / beta 4b | 77.1 ± 0.3 | 86.0 ± 0.7 | 2.228 [2.216, 2.239] | 1.045 [1.040, 1.050] | 2.175 [2.165, 2.187] | 1.028 [1.023, 1.033] | 9.38 / 8 / 10 | 1.15 / 1.19 | 346 / 1038 | 0.9228 ± 0.0011 | 0.0258 / 0.0167 | 0.2120 |
| x 4.6875um / y 150um / alpha 4b / beta 4b | 77.1 ± 0.3 | 85.9 ± 0.6 | 2.229 [2.216, 2.241] | 1.045 [1.040, 1.050] | 2.176 [2.165, 2.188] | 1.027 [1.022, 1.032] | 4.69 / 9 / 11 | 1.15 / 1.19 | 345 / 1037 | 0.9227 ± 0.0011 | 0.0257 / 0.0166 | 0.2121 |
| x F / y 150um / alpha 4b / beta 4b | 77.1 ± 0.3 | 85.8 ± 0.6 | 2.229 [2.216, 2.241] | 1.044 [1.039, 1.049] | 2.176 [2.165, 2.188] | 1.026 [1.021, 1.031] | unquantized | 1.15 / 1.19 | 346 / 1036 | 0.9227 ± 0.0011 | 0.0257 / 0.0166 | 0.2119 |

### AAAA: scan of alpha, others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha 0 / beta F | 35.5 ± 0.2 | 84.1 ± 0.8 | 1.025 [1.022, 1.027] | 1.022 [1.019, 1.025] | 1.000 [0.999, 1.002] | 1.005 [1.003, 1.007] | not sent | 1.22 / 1.23 | 411 / 1187 | 0.9102 ± 0.0012 | 0.0267 / 0.0162 | 0.0980 |
| x F / y F / alpha 2b / beta F | 35.4 ± 0.2 | 83.8 ± 0.8 | 1.023 [1.020, 1.025] | 1.020 [1.016, 1.023] | 0.999 [0.998, 1.000] | 1.003 [1.000, 1.005] | 2 | 1.22 / 1.23 | 402 / 1169 | 0.9107 ± 0.0012 | 0.0259 / 0.0159 | 0.0977 |
| x F / y F / alpha 3b / beta F | 35.4 ± 0.2 | 83.7 ± 0.7 | 1.022 [1.020, 1.025] | 1.018 [1.015, 1.022] | 0.998 [0.997, 0.999] | 1.002 [1.000, 1.003] | 3 | 1.22 / 1.23 | 406 / 1164 | 0.9110 ± 0.0012 | 0.0246 / 0.0158 | 0.0974 |
| x F / y F / alpha 4b / beta F | 35.4 ± 0.2 | 83.5 ± 0.7 | 1.023 [1.020, 1.025] | 1.016 [1.013, 1.020] | 0.998 [0.998, 0.999] | 0.999 [0.998, 1.001] | 4 | 1.22 / 1.23 | 401 / 1140 | 0.9117 ± 0.0012 | 0.0236 / 0.0156 | 0.0973 |
| x F / y F / alpha 5b / beta F | 35.4 ± 0.2 | 83.6 ± 0.7 | 1.023 [1.020, 1.025] | 1.017 [1.014, 1.021] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.001] | 5 | 1.22 / 1.23 | 402 / 1149 | 0.9115 ± 0.0012 | 0.0228 / 0.0154 | 0.0973 |
| x F / y F / alpha 6b / beta F | 35.4 ± 0.2 | 83.6 ± 0.7 | 1.023 [1.021, 1.025] | 1.016 [1.013, 1.020] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.000] | 6 | 1.22 / 1.23 | 401 / 1143 | 0.9114 ± 0.0012 | 0.0226 / 0.0154 | 0.0973 |
| x F / y F / alpha 7b / beta F | 35.4 ± 0.2 | 83.6 ± 0.7 | 1.024 [1.021, 1.026] | 1.017 [1.013, 1.020] | 1.000 [0.999, 1.000] | 1.000 [0.999, 1.000] | 7 | 1.22 / 1.23 | 401 / 1141 | 0.9114 ± 0.0012 | 0.0226 / 0.0153 | 0.0973 |

### AAAA: scan of alpha, others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 0 / beta 4b | 77.1 ± 0.3 | 117.6 ± 0.7 | 2.229 [2.217, 2.241] | 1.430 [1.420, 1.439] | 2.176 [2.166, 2.188] | 1.406 [1.395, 1.416] | not sent | 1.13 / 1.17 | 326 / 1018 | 0.9252 ± 0.0011 | 0.0342 / 0.0192 | 0.2109 |
| x 150um / y 150um / alpha 2b / beta 4b | 76.9 ± 0.3 | 117.2 ± 0.7 | 2.222 [2.208, 2.233] | 1.426 [1.417, 1.437] | 2.169 [2.158, 2.180] | 1.402 [1.392, 1.413] | 2 | 1.13 / 1.16 | 319 / 1007 | 0.9274 ± 0.0011 | 0.0313 / 0.0185 | 0.2093 |
| x 150um / y 150um / alpha 3b / beta 4b | 76.7 ± 0.3 | 116.9 ± 0.7 | 2.215 [2.204, 2.227] | 1.422 [1.412, 1.432] | 2.163 [2.153, 2.175] | 1.398 [1.388, 1.409] | 3 | 1.13 / 1.16 | 314 / 983 | 0.9290 ± 0.0011 | 0.0293 / 0.0181 | 0.2082 |
| 4/4/4/4, sub-area | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.212 [2.200, 2.224] | 1.417 [1.408, 1.427] | 2.160 [2.150, 2.172] | 1.394 [1.383, 1.404] | 4 | 1.12 / 1.16 | 310 / 954 | 0.9303 ± 0.0011 | 0.0278 / 0.0177 | 0.2076 |
| x 150um / y 150um / alpha 5b / beta 4b | 76.6 ± 0.3 | 116.4 ± 0.7 | 2.213 [2.200, 2.224] | 1.415 [1.406, 1.426] | 2.160 [2.150, 2.172] | 1.392 [1.381, 1.402] | 5 | 1.12 / 1.16 | 308 / 952 | 0.9304 ± 0.0011 | 0.0269 / 0.0175 | 0.2078 |
| x 150um / y 150um / alpha 6b / beta 4b | 76.6 ± 0.3 | 116.4 ± 0.7 | 2.214 [2.202, 2.226] | 1.416 [1.407, 1.426] | 2.161 [2.152, 2.173] | 1.393 [1.382, 1.403] | 6 | 1.12 / 1.16 | 309 / 961 | 0.9302 ± 0.0011 | 0.0266 / 0.0174 | 0.2082 |
| x 150um / y 150um / alpha 7b / beta 4b | 76.6 ± 0.3 | 116.4 ± 0.7 | 2.215 [2.203, 2.227] | 1.416 [1.407, 1.427] | 2.162 [2.152, 2.174] | 1.393 [1.382, 1.403] | 7 | 1.12 / 1.16 | 309 / 958 | 0.9301 ± 0.0011 | 0.0266 / 0.0174 | 0.2083 |
| x 150um / y 150um / alpha F / beta 4b | 76.7 ± 0.3 | 116.4 ± 0.7 | 2.215 [2.204, 2.227] | 1.416 [1.407, 1.427] | 2.163 [2.153, 2.175] | 1.393 [1.382, 1.403] | unquantized | 1.12 / 1.16 | 311 / 961 | 0.9300 ± 0.0011 | 0.0267 / 0.0174 | 0.2085 |

### AAAA: scan of beta (bending angle), others float (down from "network, float")

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x F / y F / alpha F / beta 0 | 35.5 ± 0.2 | 84.1 ± 0.7 | 1.025 [1.023, 1.028] | 1.023 [1.019, 1.026] | 1.001 [1.000, 1.002] | 1.006 [1.003, 1.008] | not sent | 1.22 / 1.23 | 424 / 1249 | 0.9105 ± 0.0012 | 0.0233 / 0.0162 | 0.0986 |
| x F / y F / alpha F / beta 2b | 35.5 ± 0.2 | 84.0 ± 0.7 | 1.024 [1.021, 1.027] | 1.022 [1.018, 1.025] | 1.000 [0.999, 1.001] | 1.005 [1.002, 1.006] | 2 | 1.22 / 1.23 | 414 / 1185 | 0.9110 ± 0.0012 | 0.0229 / 0.0158 | 0.0980 |
| x F / y F / alpha F / beta 3b | 35.4 ± 0.2 | 83.5 ± 0.7 | 1.024 [1.021, 1.026] | 1.016 [1.013, 1.019] | 1.000 [0.999, 1.001] | 0.999 [0.997, 1.000] | 3 | 1.22 / 1.23 | 406 / 1153 | 0.9115 ± 0.0012 | 0.0229 / 0.0155 | 0.0975 |
| x F / y F / alpha F / beta 4b | 35.4 ± 0.2 | 83.4 ± 0.7 | 1.024 [1.021, 1.026] | 1.015 [1.012, 1.019] | 1.000 [0.999, 1.000] | 0.998 [0.997, 1.000] | 4 | 1.22 / 1.23 | 404 / 1151 | 0.9115 ± 0.0012 | 0.0229 / 0.0154 | 0.0975 |
| x F / y F / alpha F / beta 5b | 35.4 ± 0.2 | 83.4 ± 0.7 | 1.023 [1.020, 1.025] | 1.014 [1.012, 1.018] | 0.998 [0.998, 0.999] | 0.998 [0.997, 0.999] | 5 | 1.22 / 1.23 | 403 / 1146 | 0.9114 ± 0.0012 | 0.0226 / 0.0154 | 0.0975 |
| x F / y F / alpha F / beta 6b | 35.4 ± 0.2 | 83.6 ± 0.7 | 1.023 [1.020, 1.025] | 1.017 [1.014, 1.020] | 0.999 [0.999, 1.000] | 1.000 [0.999, 1.000] | 6 | 1.22 / 1.23 | 402 / 1147 | 0.9115 ± 0.0012 | 0.0226 / 0.0154 | 0.0974 |
| x F / y F / alpha F / beta 7b | 35.4 ± 0.2 | 83.6 ± 0.7 | 1.024 [1.021, 1.026] | 1.016 [1.013, 1.020] | 0.999 [0.999, 1.000] | 0.999 [0.999, 1.000] | 7 | 1.22 / 1.23 | 404 / 1154 | 0.9114 ± 0.0012 | 0.0227 / 0.0154 | 0.0975 |

### AAAA: scan of beta (bending angle), others at 4 bits (up from 4/4/4/4)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | bits | d0 / z0 pull RMS | d0 / z0 95 % half-width [µm] (plotted, not read) | correct cluster attached, innermost | wrong-cluster share: innermost / all accepted hits | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x 150um / y 150um / alpha 4b / beta 0 | 76.8 ± 0.3 | 117.1 ± 0.7 | 2.218 [2.205, 2.229] | 1.424 [1.415, 1.435] | 2.165 [2.155, 2.177] | 1.400 [1.390, 1.411] | not sent | 1.12 / 1.16 | 322 / 1012 | 0.9293 ± 0.0011 | 0.0280 / 0.0184 | 0.2089 |
| x 150um / y 150um / alpha 4b / beta 2b | 76.7 ± 0.3 | 116.9 ± 0.7 | 2.217 [2.204, 2.228] | 1.422 [1.412, 1.433] | 2.164 [2.153, 2.176] | 1.398 [1.388, 1.409] | 2 | 1.12 / 1.16 | 317 / 981 | 0.9295 ± 0.0011 | 0.0280 / 0.0181 | 0.2083 |
| x 150um / y 150um / alpha 4b / beta 3b | 76.7 ± 0.3 | 116.7 ± 0.7 | 2.215 [2.203, 2.227] | 1.420 [1.411, 1.431] | 2.163 [2.152, 2.174] | 1.396 [1.386, 1.407] | 3 | 1.12 / 1.16 | 309 / 951 | 0.9301 ± 0.0011 | 0.0279 / 0.0178 | 0.2085 |
| 4/4/4/4, sub-area | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.212 [2.200, 2.224] | 1.417 [1.408, 1.427] | 2.160 [2.150, 2.172] | 1.394 [1.383, 1.404] | 4 | 1.12 / 1.16 | 310 / 954 | 0.9303 ± 0.0011 | 0.0278 / 0.0177 | 0.2076 |
| x 150um / y 150um / alpha 4b / beta 5b | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.214 [2.201, 2.225] | 1.417 [1.408, 1.428] | 2.161 [2.151, 2.173] | 1.394 [1.383, 1.404] | 5 | 1.12 / 1.16 | 314 / 955 | 0.9301 ± 0.0011 | 0.0277 / 0.0177 | 0.2080 |
| x 150um / y 150um / alpha 4b / beta 6b | 76.6 ± 0.3 | 116.6 ± 0.7 | 2.214 [2.201, 2.225] | 1.418 [1.408, 1.428] | 2.161 [2.151, 2.173] | 1.394 [1.383, 1.405] | 6 | 1.12 / 1.16 | 313 / 950 | 0.9301 ± 0.0011 | 0.0278 / 0.0177 | 0.2080 |
| x 150um / y 150um / alpha 4b / beta 7b | 76.6 ± 0.3 | 116.6 ± 0.7 | 2.212 [2.200, 2.224] | 1.418 [1.409, 1.429] | 2.160 [2.149, 2.171] | 1.394 [1.384, 1.405] | 7 | 1.12 / 1.16 | 313 / 948 | 0.9301 ± 0.0011 | 0.0278 / 0.0178 | 0.2081 |
| x 150um / y 150um / alpha 4b / beta F | 76.6 ± 0.3 | 116.6 ± 0.7 | 2.213 [2.201, 2.224] | 1.418 [1.409, 1.429] | 2.160 [2.150, 2.172] | 1.395 [1.384, 1.406] | unquantized | 1.12 / 1.16 | 313 / 944 | 0.9299 ± 0.0011 | 0.0276 / 0.0177 | 0.2081 |

### AAAA: bits needed to stay within +10 % of the float reference (today's position base, measured)

Reference: "network, float" for the down-scans (others float); "bending-angle only, float" for the bending-angle-only family; for the up-scans from 4/4/4/4 (others at 4 bits) the same output unquantized with the other three at 4 bits where the scan has that end point (the rerun with the pT-ranked cap), otherwise the finest scanned value (the first scan). Rule: 68 % width only; in each replica the ratio curve is replaced by its running maximum from the finest value; the smallest passing bit count; quoted = 90 % quantile over replicas (median in brackets). Position bits are sub-area bits (whole sensor = +2). The design number holds for all its cells at once. The six-cell design number includes the cell |η| 1.8-2.4, pT ≥ 5 GeV with 995 tracks (5 below the 1,000 rule: minor deviation); the four-cell one pools the two forward |η| ranges as the plan's pooling order says.

| output (quantity read) | prompt, all | design number, six prompt cells | design number, forward |η| ranges pooled (four cells) | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | b/c daughters, pT >= 5 GeV | displaced inside IL1, pT 2-5 GeV | displaced inside IL1, pT >= 5 GeV | |eta| 1.1-2.4, pT 2-5 GeV | |eta| 1.1-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | 9 (median 8) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| up from 4/4/4/4: y (d0) | 7 (median 7) | 9 (median 8) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 7 (median 7) | 8 (median 8) | 8 (median 7) | 9 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 7 (median 5) | 7 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |
| up from 4/4/4/4: x (z0) | 6 (median 6) | 7 (median 7) | 7 (median 6) | 6 (median 6) | 7 (median 6) | 6 (median 5) | 6 (median 6) | 5 (median 5) | 6 (median 5) | 6 (median 6) | 7 (median 6) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 6 (median 6) |
| alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: alpha (z0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| up from 4/4/4/4: beta (d0) | not sent passes | not sent (median not sent) | not sent (median not sent) | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not sent passes | not read: fewer than 1,000 tracks | not sent passes | not sent passes |
| bending-angle-only family, beta (d0) (d0) | more than 7 bits (ratio at 7 bits 1.217, upper 90 % bound 1.223) | more than 7 (median more than 7) | more than 7 (median more than 7) | more than 7 bits (ratio at 7 bits 1.285, upper 90 % bound 1.296) | more than 7 bits (ratio at 7 bits 1.701, upper 90 % bound 1.758) | more than 7 bits (ratio at 7 bits 1.179, upper 90 % bound 1.192) | more than 7 bits (ratio at 7 bits 1.658, upper 90 % bound 1.714) | more than 7 bits (ratio at 7 bits 1.119, upper 90 % bound 1.133) | more than 7 bits (ratio at 7 bits 1.410, upper 90 % bound 1.494) | more than 7 bits (ratio at 7 bits 1.317, upper 90 % bound 1.357) | more than 7 bits (ratio at 7 bits 1.589, upper 90 % bound 1.654) | more than 7 bits (ratio at 7 bits 1.193, upper 90 % bound 1.222) | not read: fewer than 1,000 tracks | more than 7 bits (ratio at 7 bits 1.147, upper 90 % bound 1.156) | more than 7 bits (ratio at 7 bits 1.572, upper 90 % bound 1.623) |
| bending-angle-only family, x = y (d0) (d0) | 7 (median 7) | more than 8 (median 8) | 8 (median 8) | 8 (median 7) | 8 (median 8) | 7 (median 7) | more than 8 bits (ratio at 8 bits 1.073, upper 90 % bound 1.109) | 7 (median 7) | 8 (median 7) | 8 (median 7) | 8 (median 8) | 7 (median 7) | not read: fewer than 1,000 tracks | 7 (median 7) | 8 (median 8) |
| bending-angle-only family, x = y (z0) (z0) | 6 (median 6) | 7 (median 7) | 7 (median 7) | 6 (median 6) | 7 (median 7) | 6 (median 5) | 7 (median 7) | 5 (median 5) | 6 (median 6) | 7 (median 6) | 7 (median 7) | 6 (median 6) | not read: fewer than 1,000 tracks | 5 (median 5) | 7 (median 6) |

Non-monotonic steps (a finer value worse than the next coarser one by more than 2 paired sd; reported, not smoothed):

- beta, displaced inside IL1, pT 2-5 GeV: 4 bits worse than 3 by 0.014 (2.1 sd)
- up from 4/4/4/4: beta, displaced inside IL1, pT 2-5 GeV: 4 bits worse than 3 by 0.017 (2.7 sd)
- up from 4/4/4/4: beta, prompt, |eta| 1.1-2.4, pT 2-5 GeV: 5 bits worse than 4 by 0.003 (2.4 sd)

### AAAA: bending-angle-only family (comparison only: whether a one-angle refit is implementable is doubtful)

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ bending-angle only, float (F/F/0/F) | z0 ÷ bending-angle only, float (F/F/0/F) |
|---|---|---|---|---|---|---|
| bending-angle only, float (F/F/0/F) | 35.5 ± 0.2 | 84.1 ± 0.8 | 1.025 [1.022, 1.027] | 1.022 [1.019, 1.025] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b | 43.3 ± 0.2 | 87.0 ± 0.7 | 1.250 [1.244, 1.255] | 1.058 [1.054, 1.064] | 1.220 [1.215, 1.225] | 1.035 [1.030, 1.041] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b | 43.1 ± 0.2 | 86.7 ± 0.6 | 1.246 [1.240, 1.251] | 1.054 [1.050, 1.060] | 1.216 [1.212, 1.222] | 1.031 [1.027, 1.038] |
| bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.248 [1.242, 1.253] | 1.054 [1.049, 1.060] | 1.218 [1.213, 1.223] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.212, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.213, 1.222] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.213, 1.222] | 1.031 [1.026, 1.037] |
| x 150um / y 150um / alpha 0 / beta 4b | 77.1 ± 0.3 | 117.6 ± 0.7 | 2.229 [2.217, 2.241] | 1.430 [1.420, 1.439] | 2.175 [2.165, 2.187] | 1.399 [1.388, 1.409] |
| x 75um / y 75um / alpha 0 / beta 4b | 54.8 ± 0.2 | 94.5 ± 0.7 | 1.584 [1.575, 1.592] | 1.149 [1.142, 1.156] | 1.546 [1.539, 1.553] | 1.124 [1.117, 1.132] |
| x 18.75um / y 18.75um / alpha 0 / beta 4b | 37.5 ± 0.2 | 84.4 ± 0.7 | 1.084 [1.081, 1.088] | 1.026 [1.022, 1.030] | 1.058 [1.056, 1.062] | 1.004 [1.001, 1.008] |
| x 9.375um / y 9.375um / alpha 0 / beta 4b | 36.1 ± 0.2 | 84.2 ± 0.7 | 1.043 [1.039, 1.045] | 1.024 [1.020, 1.027] | 1.018 [1.015, 1.020] | 1.002 [0.999, 1.004] |
| x 37.5um / y 37.5um / alpha 0 / beta 2b, one global angle range | 43.3 ± 0.2 | 87.2 ± 0.7 | 1.251 [1.245, 1.256] | 1.061 [1.056, 1.067] | 1.221 [1.216, 1.226] | 1.038 [1.033, 1.044] |
| x 37.5um / y 37.5um / alpha 0 / beta 3b, one global angle range | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.249 [1.244, 1.255] | 1.055 [1.050, 1.061] | 1.219 [1.215, 1.225] | 1.032 [1.027, 1.038] |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.2 ± 0.2 | 86.7 ± 0.6 | 1.247 [1.241, 1.252] | 1.055 [1.049, 1.060] | 1.217 [1.212, 1.222] | 1.031 [1.027, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 5b, one global angle range | 43.2 ± 0.2 | 86.6 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.059] | 1.218 [1.213, 1.223] | 1.031 [1.026, 1.037] |
| x 37.5um / y 37.5um / alpha 0 / beta 6b, one global angle range | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.055 [1.050, 1.061] | 1.217 [1.212, 1.222] | 1.032 [1.027, 1.038] |
| x 37.5um / y 37.5um / alpha 0 / beta 7b, one global angle range | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.247 [1.241, 1.252] | 1.054 [1.049, 1.060] | 1.217 [1.212, 1.222] | 1.031 [1.027, 1.038] |
| bending-angle only 6/6/0/4, whole sensor | 77.1 ± 0.3 | 117.6 ± 0.7 | 2.229 [2.217, 2.241] | 1.430 [1.420, 1.439] | 2.175 [2.165, 2.187] | 1.399 [1.388, 1.409] |

### AAAA: allocations with 16 bits in total (sub-area), per-link angle ranges, and their one-global-range twins

| quantization scenario | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | share of replicas best among the listed per-link allocations, d0 / z0 |
|---|---|---|---|---|---|---|---|
| 4/4/4/4, sub-area | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.212 [2.200, 2.224] | 1.417 [1.408, 1.427] | 2.160 [2.150, 2.172] | 1.394 [1.383, 1.404] | 0.00 / 0.00 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 54.7 ± 0.2 | 94.3 ± 0.7 | 1.582 [1.573, 1.590] | 1.146 [1.140, 1.153] | 1.544 [1.537, 1.552] | 1.127 [1.120, 1.134] | 0.00 / 0.00 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 43.2 ± 0.2 | 86.9 ± 0.6 | 1.247 [1.242, 1.253] | 1.057 [1.052, 1.063] | 1.218 [1.213, 1.224] | 1.039 [1.034, 1.045] | 0.00 / 0.00 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 43.0 ± 0.2 | 94.0 ± 0.6 | 1.242 [1.236, 1.247] | 1.143 [1.137, 1.149] | 1.212 [1.208, 1.218] | 1.124 [1.117, 1.130] | 0.00 / 0.00 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 42.8 ± 0.2 | 116.2 ± 0.6 | 1.236 [1.231, 1.242] | 1.413 [1.405, 1.423] | 1.207 [1.202, 1.213] | 1.390 [1.380, 1.400] | 0.00 / 0.00 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 37.1 ± 0.2 | 115.8 ± 0.6 | 1.073 [1.069, 1.077] | 1.408 [1.400, 1.418] | 1.048 [1.045, 1.052] | 1.385 [1.375, 1.395] | 0.00 / 0.00 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 37.4 ± 0.2 | 94.5 ± 0.6 | 1.081 [1.077, 1.085] | 1.149 [1.143, 1.156] | 1.056 [1.052, 1.059] | 1.130 [1.123, 1.137] | 0.00 / 0.00 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 37.5 ± 0.2 | 87.0 ± 0.6 | 1.084 [1.080, 1.088] | 1.058 [1.053, 1.063] | 1.058 [1.056, 1.063] | 1.041 [1.036, 1.045] | 0.00 / 0.00 |
| bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.248 [1.242, 1.253] | 1.054 [1.049, 1.060] | 1.218 [1.214, 1.224] | 1.036 [1.031, 1.042] | 0.00 / 0.00 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 37.7 ± 0.2 | 85.2 ± 0.7 | 1.090 [1.085, 1.093] | 1.037 [1.032, 1.040] | 1.064 [1.060, 1.068] | 1.020 [1.015, 1.023] | 0.00 / 0.08 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 36.4 ± 0.2 | 84.7 ± 0.7 | 1.051 [1.047, 1.054] | 1.031 [1.027, 1.034] | 1.026 [1.023, 1.029] | 1.014 [1.010, 1.017] | 1.00 / 0.92 |
| 4/4/4/4 (x 150 µm, y 150 µm), one global angle range | 76.7 ± 0.3 | 116.3 ± 0.7 | 2.217 [2.205, 2.229] | 1.414 [1.406, 1.425] | 2.164 [2.154, 2.176] | 1.391 [1.381, 1.402] | – |
| 5/5/3/3 (x 75 µm, y 75 µm), one global angle range | 54.8 ± 0.2 | 94.4 ± 0.7 | 1.585 [1.577, 1.593] | 1.148 [1.141, 1.155] | 1.547 [1.540, 1.555] | 1.129 [1.122, 1.136] | – |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm), one global angle range | 43.3 ± 0.2 | 87.1 ± 0.7 | 1.250 [1.244, 1.255] | 1.060 [1.054, 1.065] | 1.221 [1.216, 1.226] | 1.042 [1.037, 1.047] | – |
| 5/6/2/3 (x 75 µm, y 37.5 µm), one global angle range | 43.1 ± 0.2 | 94.4 ± 0.6 | 1.246 [1.240, 1.251] | 1.148 [1.142, 1.154] | 1.216 [1.211, 1.222] | 1.129 [1.122, 1.135] | – |
| 4/6/3/3 (x 150 µm, y 37.5 µm), one global angle range | 42.8 ± 0.2 | 116.2 ± 0.6 | 1.238 [1.232, 1.243] | 1.414 [1.404, 1.423] | 1.209 [1.204, 1.214] | 1.390 [1.380, 1.399] | – |
| 4/7/2/3 (x 150 µm, y 18.75 µm), one global angle range | 37.2 ± 0.2 | 116.1 ± 0.6 | 1.075 [1.071, 1.079] | 1.412 [1.404, 1.423] | 1.050 [1.046, 1.054] | 1.389 [1.379, 1.399] | – |
| 5/7/2/2 (x 75 µm, y 18.75 µm), one global angle range | 37.5 ± 0.2 | 94.7 ± 0.6 | 1.083 [1.079, 1.087] | 1.152 [1.146, 1.158] | 1.058 [1.054, 1.062] | 1.133 [1.126, 1.140] | – |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm), one global angle range | 37.6 ± 0.2 | 87.3 ± 0.6 | 1.086 [1.082, 1.089] | 1.061 [1.056, 1.066] | 1.060 [1.057, 1.064] | 1.044 [1.038, 1.048] | – |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), one global angle range | 43.2 ± 0.2 | 86.7 ± 0.6 | 1.247 [1.241, 1.252] | 1.055 [1.049, 1.060] | 1.217 [1.212, 1.223] | 1.037 [1.032, 1.042] | – |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm), one global angle range | 37.7 ± 0.2 | 85.2 ± 0.7 | 1.090 [1.086, 1.094] | 1.036 [1.031, 1.039] | 1.064 [1.061, 1.068] | 1.019 [1.014, 1.022] | – |

### AAAA: controls (ratio = control ÷ its base quantization scenario, same tracks)

| control | base quantization scenario | d0 [µm] | d0 ratio | z0 [µm] | z0 ratio | correct cluster attached, innermost (base) |
|---|---|---|---|---|---|---|
| v3 window unchanged | 4/4/4/4, sub-area | 77.0 ± 0.3 | 1.005 [1.004, 1.006] | 117.3 ± 0.7 | 1.007 [1.006, 1.007] | 0.9255 (0.9303) |
| flagged angles unusable | 4/4/4/4, sub-area | 76.6 ± 0.3 | 1.000 [0.999, 1.000] | 116.7 ± 0.7 | 1.001 [1.001, 1.002] | 0.9304 (0.9303) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, sub-area | 76.0 ± 0.3 | 0.992 [0.991, 0.993] | 115.4 ± 0.7 | 0.990 [0.989, 0.991] | 0.9437 (0.9303) |
| cap of three chosen at random (the first scan's rule) | 4/4/4/4, sub-area | 77.0 ± 0.3 | 1.005 [1.004, 1.006] | 117.1 ± 0.7 | 1.005 [1.004, 1.006] | 0.9245 (0.9303) |
| one global angle range | 4/4/4/4, sub-area | 76.7 ± 0.3 | 1.002 [1.001, 1.003] | 116.3 ± 0.7 | 0.998 [0.997, 1.000] | 0.9305 (0.9303) |
| v3 window unchanged | bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 1.001 [1.001, 1.002] | 86.9 ± 0.7 | 1.003 [1.002, 1.004] | 0.9148 (0.9164) |
| flagged angles unusable | bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 1.001 [1.000, 1.001] | 86.8 ± 0.7 | 1.002 [1.001, 1.003] | 0.9158 (0.9164) |
| all clusters sent (no cap of three per sub-area) | bending-angle only 6/6/0/4, sub-area | 42.8 ± 0.2 | 0.990 [0.990, 0.992] | 85.8 ± 0.6 | 0.990 [0.989, 0.991] | 0.9298 (0.9164) |
| cap of three chosen at random (the first scan's rule) | bending-angle only 6/6/0/4, sub-area | 43.4 ± 0.2 | 1.004 [1.003, 1.005] | 87.1 ± 0.7 | 1.005 [1.004, 1.006] | 0.9108 (0.9164) |
| one global angle range | bending-angle only 6/6/0/4, sub-area | 43.2 ± 0.2 | 0.999 [0.998, 1.000] | 86.7 ± 0.6 | 1.000 [0.999, 1.002] | 0.9167 (0.9164) |
| all clusters sent (no cap of three per sub-area) | network, float | 35.0 ± 0.2 | 0.988 [0.987, 0.989] | 82.6 ± 0.7 | 0.987 [0.986, 0.989] | 0.9247 (0.9113) |
| cap of three chosen at random (the first scan's rule) | network, float | 35.6 ± 0.2 | 1.004 [1.004, 1.006] | 84.1 ± 0.7 | 1.006 [1.003, 1.006] | 0.9058 (0.9113) |
| all clusters sent (no cap of three per sub-area) | 4/4/4/4, whole sensor | 180.1 ± 0.7 | 0.992 [0.991, 0.993] | 248.3 ± 1.1 | 0.992 [0.991, 0.993] | 0.9305 (0.9198) |
| all clusters sent (no cap of three per sub-area) | bending-angle only, float (F/F/0/F) | 35.1 ± 0.2 | 0.989 [0.988, 0.990] | 83.0 ± 0.7 | 0.987 [0.986, 0.989] | 0.9235 (0.9102) |
| no angles at all, float positions (F/F/0/0) | network, float | 35.7 ± 0.2 | 1.007 [1.005, 1.009] | 84.7 ± 0.7 | 1.013 [1.009, 1.015] | 0.9073 (0.9113) |
| 8/8/0/0 against float positions without angles | positions only, float (F/F/0/0) | 36.4 ± 0.2 | 1.019 [1.016, 1.021] | 84.7 ± 0.7 | 1.001 [0.999, 1.004] | 0.9076 (0.9073) |
| position errors scaled to the network (forecast; positions unchanged) | network, float | 35.8 ± 0.2 | 1.009 [1.008, 1.012] | 85.3 ± 0.7 | 1.020 [1.017, 1.023] | 0.9038 (0.9113) |
| position errors scaled to the network (forecast; positions unchanged) | bending-angle only, float (F/F/0/F) | 35.8 ± 0.2 | 1.010 [1.009, 1.012] | 85.7 ± 0.7 | 1.020 [1.017, 1.024] | 0.9029 (0.9102) |

### AAAA: Gaussian noise in place of quantization (same single-hit variance), judged in RMS on forced refits

D = RMS(noise) ÷ RMS(quantized) − 1 on the clusters "unquantized, no cluster limit" accepted, residuals inside 5 × the 68 % width of "network, float"; minor if |D| > max(3 %, 3 sd). The 68 % width ratio is the expected shape effect (a uniform error has a 68 % width 1.18 × its RMS... of the added term only).

| point | quantity, cell | RMS noise [µm] | RMS quantized [µm] | D ± sd | flag |
|---|---|---|---|---|---|
| y step 150 um | d0, |eta| 0-1.1 | 53.4 | 54.4 | -0.018 ± 0.005 |  |
| y step 150 um | d0, |eta| 1.1-1.8 | 70.6 | 71.7 | -0.016 ± 0.006 |  |
| y step 150 um | d0, |eta| 1.8-2.4 | 88.9 | 89.9 | -0.011 ± 0.007 |  |
| y step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.977 [0.973, 0.983] | |
| y step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.977 [0.972, 0.982] | |
| y step 150 um | z0, |eta| 0-1.1 | 45.8 | 45.7 | +0.001 ± 0.002 |  |
| y step 150 um | z0, |eta| 1.1-1.8 | 106.9 | 106.8 | +0.001 ± 0.005 |  |
| y step 150 um | z0, |eta| 1.8-2.4 | 265.1 | 264.2 | +0.003 ± 0.005 |  |
| y step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.989, 0.999] | |
| y step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.990 [0.986, 0.995] | |
| y step 37.5 um | d0, |eta| 0-1.1 | 33.5 | 33.5 | +0.000 ± 0.004 |  |
| y step 37.5 um | d0, |eta| 1.1-1.8 | 47.2 | 47.2 | +0.000 ± 0.005 |  |
| y step 37.5 um | d0, |eta| 1.8-2.4 | 62.7 | 62.9 | -0.004 ± 0.006 |  |
| y step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.992 [0.988, 0.996] | |
| y step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 0.995 [0.991, 1.000] | |
| y step 37.5 um | z0, |eta| 0-1.1 | 45.3 | 45.2 | +0.002 ± 0.002 |  |
| y step 37.5 um | z0, |eta| 1.1-1.8 | 104.5 | 104.5 | +0.000 ± 0.003 |  |
| y step 37.5 um | z0, |eta| 1.8-2.4 | 258.1 | 257.4 | +0.003 ± 0.003 |  |
| y step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.994 [0.991, 0.999] | |
| y step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.997 [0.993, 1.001] | |
| x step 150 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.001 ± 0.001 |  |
| x step 150 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | +0.001 ± 0.002 |  |
| x step 150 um | d0, |eta| 1.8-2.4 | 58.8 | 58.8 | +0.001 ± 0.002 |  |
| x step 150 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [0.999, 1.002] | |
| x step 150 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.002 [1.001, 1.004] | |
| x step 150 um | z0, |eta| 0-1.1 | 68.0 | 68.6 | -0.009 ± 0.005 |  |
| x step 150 um | z0, |eta| 1.1-1.8 | 124.5 | 124.2 | +0.002 ± 0.006 |  |
| x step 150 um | z0, |eta| 1.8-2.4 | 279.8 | 279.9 | -0.000 ± 0.007 |  |
| x step 150 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.989 [0.984, 0.994] | |
| x step 150 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.985 [0.980, 0.990] | |
| x step 37.5 um | d0, |eta| 0-1.1 | 28.1 | 28.1 | +0.000 ± 0.000 |  |
| x step 37.5 um | d0, |eta| 1.1-1.8 | 42.9 | 42.9 | -0.000 ± 0.001 |  |
| x step 37.5 um | d0, |eta| 1.8-2.4 | 58.8 | 58.7 | +0.001 ± 0.001 |  |
| x step 37.5 um | d0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | d0, free-running 68 % width, noise / quantized | – | – | ratio 1.001 [1.000, 1.002] | |
| x step 37.5 um | z0, |eta| 0-1.1 | 47.7 | 47.6 | +0.002 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.1-1.8 | 106.1 | 106.1 | -0.000 ± 0.003 |  |
| x step 37.5 um | z0, |eta| 1.8-2.4 | 259.1 | 258.9 | +0.000 ± 0.003 |  |
| x step 37.5 um | z0, forced 68 % width, noise / quantized (shape effect) | – | – | ratio 0.999 [0.996, 1.004] | |
| x step 37.5 um | z0, free-running 68 % width, noise / quantized | – | – | ratio 0.997 [0.993, 1.001] | |

### AAAA: b/c daughters and displaced tracks, d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 29.7 (1.000 ± 0.000) | 15.6 (1.000 ± 0.000) | 35.9 (1.000 ± 0.000) | 17.0 (1.000 ± 0.000) | 20.7 (1.000 ± 0.000) | 33.3 (1.000 ± 0.000) | 1243.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 29.8 (1.002 ± 0.017) | 15.8 (1.014 ± 0.018) | 36.5 (1.016 ± 0.013) | 16.2 (0.951 ± 0.042) | 21.4 (1.032 ± 0.016) | 34.5 (1.036 ± 0.012) | 1252.9 (1.007 ± 0.006) |
| unquantized, no cluster limit, new angle table | 29.7 (1.000 ± 0.009) | 15.6 (1.001 ± 0.009) | 36.0 (1.003 ± 0.009) | 17.8 (1.046 ± 0.024) | 20.8 (1.005 ± 0.007) | 33.5 (1.008 ± 0.009) | 1239.7 (0.997 ± 0.016) |
| network, float | 30.6 (1.031 ± 0.026) | 17.3 (1.109 ± 0.028) | 37.3 (1.038 ± 0.018) | 16.5 (0.966 ± 0.046) | 22.6 (1.093 ± 0.021) | 35.1 (1.053 ± 0.016) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4, sub-area | 73.2 (2.463 ± 0.085) | 57.9 (3.722 ± 0.124) | 77.6 (2.161 ± 0.065) | 58.1 (3.415 ± 0.382) | 62.9 (3.036 ± 0.088) | 75.9 (2.281 ± 0.069) | 1210.1 (0.973 ± 0.023) |
| 4/4/4/4, whole sensor | 171.6 (5.779 ± 0.220) | 147.0 (9.443 ± 0.315) | 192.9 (5.374 ± 0.189) | 146.5 (8.603 ± 0.678) | 159.0 (7.678 ± 0.223) | 187.7 (5.640 ± 0.178) | 1323.5 (1.064 ± 0.029) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.349 ± 0.041) | 27.3 (1.756 ± 0.050) | 44.6 (1.242 ± 0.032) | 26.7 (1.568 ± 0.118) | 32.0 (1.544 ± 0.040) | 41.7 (1.254 ± 0.033) | 1198.8 (0.964 ± 0.021) |
| bending-angle only 6/6/0/4, whole sensor | 73.5 (2.476 ± 0.090) | 58.0 (3.727 ± 0.120) | 77.0 (2.145 ± 0.066) | 59.5 (3.492 ± 0.384) | 63.0 (3.040 ± 0.088) | 75.6 (2.272 ± 0.069) | 1173.5 (0.943 ± 0.022) |
| bending-angle only, float (F/F/0/F) | 30.4 (1.025 ± 0.024) | 17.1 (1.098 ± 0.029) | 37.4 (1.042 ± 0.018) | 16.4 (0.962 ± 0.047) | 22.6 (1.092 ± 0.020) | 35.3 (1.060 ± 0.016) | 1205.6 (0.969 ± 0.020) |
| positions only, float (F/F/0/0) | 30.8 (1.038 ± 0.024) | 16.6 (1.068 ± 0.025) | 37.3 (1.040 ± 0.018) | 16.4 (0.964 ± 0.046) | 22.4 (1.080 ± 0.021) | 35.3 (1.060 ± 0.016) | 1193.8 (0.960 ± 0.021) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 51.2 (1.723 ± 0.067) | 39.1 (2.514 ± 0.076) | 57.2 (1.595 ± 0.046) | 38.3 (2.248 ± 0.180) | 43.2 (2.087 ± 0.057) | 54.7 (1.644 ± 0.044) | 1218.5 (0.980 ± 0.021) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 40.0 (1.346 ± 0.040) | 27.4 (1.761 ± 0.051) | 44.6 (1.244 ± 0.031) | 26.9 (1.581 ± 0.116) | 32.0 (1.544 ± 0.040) | 42.1 (1.265 ± 0.033) | 1232.2 (0.991 ± 0.020) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 40.0 (1.348 ± 0.041) | 27.6 (1.772 ± 0.054) | 44.2 (1.233 ± 0.031) | 28.6 (1.680 ± 0.132) | 31.9 (1.541 ± 0.040) | 42.0 (1.263 ± 0.032) | 1212.8 (0.975 ± 0.021) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 39.8 (1.339 ± 0.040) | 27.3 (1.752 ± 0.052) | 44.2 (1.232 ± 0.033) | 27.2 (1.596 ± 0.126) | 31.4 (1.516 ± 0.039) | 41.7 (1.252 ± 0.034) | 1216.0 (0.978 ± 0.020) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 33.1 (1.116 ± 0.035) | 20.6 (1.324 ± 0.047) | 38.1 (1.060 ± 0.022) | 20.5 (1.203 ± 0.100) | 25.6 (1.234 ± 0.032) | 35.9 (1.079 ± 0.022) | 1203.3 (0.967 ± 0.020) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 33.1 (1.113 ± 0.035) | 20.5 (1.316 ± 0.044) | 38.0 (1.059 ± 0.023) | 21.3 (1.250 ± 0.101) | 25.7 (1.239 ± 0.033) | 35.7 (1.073 ± 0.022) | 1218.4 (0.980 ± 0.019) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 33.9 (1.141 ± 0.038) | 20.4 (1.312 ± 0.045) | 38.3 (1.068 ± 0.022) | 20.1 (1.180 ± 0.101) | 25.6 (1.234 ± 0.033) | 36.1 (1.085 ± 0.022) | 1194.8 (0.961 ± 0.021) |
| bending-angle only 6/6/0/4, sub-area | 40.1 (1.349 ± 0.041) | 27.3 (1.756 ± 0.050) | 44.6 (1.242 ± 0.032) | 26.7 (1.568 ± 0.118) | 32.0 (1.544 ± 0.040) | 41.7 (1.254 ± 0.033) | 1198.8 (0.964 ± 0.021) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 34.1 (1.147 ± 0.036) | 20.5 (1.315 ± 0.043) | 38.6 (1.075 ± 0.023) | 21.4 (1.254 ± 0.117) | 25.8 (1.247 ± 0.032) | 36.2 (1.088 ± 0.022) | 1209.5 (0.972 ± 0.021) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 33.1 (1.116 ± 0.035) | 17.9 (1.151 ± 0.030) | 37.9 (1.055 ± 0.019) | 16.6 (0.975 ± 0.064) | 22.9 (1.106 ± 0.023) | 35.4 (1.063 ± 0.019) | 1190.4 (0.957 ± 0.021) |
| x F / y F / alpha F / beta F, all clusters sent | 29.7 (1.000 ± 0.018) | 16.4 (1.051 ± 0.023) | 36.6 (1.020 ± 0.016) | 16.2 (0.951 ± 0.043) | 21.4 (1.033 ± 0.018) | 34.7 (1.041 ± 0.015) | 1236.4 (0.994 ± 0.020) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 71.6 (2.411 ± 0.083) | 56.0 (3.597 ± 0.118) | 77.0 (2.144 ± 0.065) | 56.8 (3.334 ± 0.371) | 61.2 (2.955 ± 0.079) | 75.4 (2.266 ± 0.068) | 1218.2 (0.979 ± 0.023) |

### AAAA: b/c daughters and displaced tracks, z0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" ± sd); |η| inclusive; per cell, not simultaneous

| quantization scenario | b/c daughters, pT 2-5 GeV (n = 1,380) | b/c daughters, pT >= 5 GeV (n = 2,153) | displaced inside IL1, pT 2-5 GeV (n = 2,586) | displaced inside IL1, pT >= 5 GeV (n = 317) | b/c daughters, all pT (n = 3,533) | displaced inside IL1, all pT (n = 2,903) | born beyond IL1, all pT (n = 4,577) |
|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 60.9 (1.000 ± 0.000) | 36.2 (1.000 ± 0.000) | 88.3 (1.000 ± 0.000) | 37.4 (1.000 ± 0.000) | 45.5 (1.000 ± 0.000) | 81.2 (1.000 ± 0.000) | 3410.5 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 59.7 (0.981 ± 0.015) | 36.1 (0.998 ± 0.013) | 87.4 (0.990 ± 0.016) | 35.7 (0.954 ± 0.037) | 45.1 (0.992 ± 0.011) | 80.2 (0.987 ± 0.014) | 3394.9 (0.995 ± 0.005) |
| unquantized, no cluster limit, new angle table | 61.0 (1.003 ± 0.012) | 36.8 (1.018 ± 0.010) | 88.2 (0.999 ± 0.011) | 37.8 (1.009 ± 0.019) | 46.0 (1.012 ± 0.008) | 81.4 (1.002 ± 0.012) | 3458.4 (1.014 ± 0.019) |
| network, float | 60.9 (1.001 ± 0.022) | 38.1 (1.053 ± 0.023) | 86.8 (0.983 ± 0.021) | 36.3 (0.971 ± 0.047) | 47.3 (1.041 ± 0.016) | 78.8 (0.970 ± 0.019) | 3362.7 (0.986 ± 0.027) |
| 4/4/4/4, sub-area | 99.4 (1.634 ± 0.073) | 78.9 (2.181 ± 0.074) | 118.0 (1.337 ± 0.048) | 75.4 (2.014 ± 0.150) | 85.5 (1.880 ± 0.054) | 112.2 (1.381 ± 0.052) | 3439.6 (1.009 ± 0.026) |
| 4/4/4/4, whole sensor | 239.7 (3.939 ± 0.185) | 197.9 (5.475 ± 0.214) | 260.8 (2.956 ± 0.117) | 182.5 (4.874 ± 0.459) | 211.6 (4.656 ± 0.137) | 251.8 (3.099 ± 0.131) | 3809.5 (1.117 ± 0.037) |
| bending-angle only 6/6/0/4, sub-area | 66.6 (1.094 ± 0.038) | 42.3 (1.169 ± 0.032) | 91.7 (1.039 ± 0.027) | 41.2 (1.102 ± 0.067) | 52.4 (1.152 ± 0.026) | 83.9 (1.033 ± 0.029) | 3066.3 (0.899 ± 0.026) |
| bending-angle only 6/6/0/4, whole sensor | 101.1 (1.662 ± 0.078) | 79.2 (2.190 ± 0.073) | 119.5 (1.354 ± 0.050) | 75.8 (2.024 ± 0.152) | 85.7 (1.886 ± 0.053) | 112.9 (1.389 ± 0.052) | 3171.3 (0.930 ± 0.030) |
| bending-angle only, float (F/F/0/F) | 61.2 (1.006 ± 0.023) | 37.7 (1.044 ± 0.022) | 89.9 (1.019 ± 0.022) | 36.4 (0.972 ± 0.047) | 47.3 (1.041 ± 0.015) | 81.6 (1.005 ± 0.020) | 3115.5 (0.913 ± 0.027) |
| positions only, float (F/F/0/0) | 61.7 (1.013 ± 0.021) | 38.4 (1.063 ± 0.022) | 88.6 (1.004 ± 0.020) | 37.2 (0.994 ± 0.044) | 47.3 (1.041 ± 0.015) | 80.7 (0.993 ± 0.018) | 3117.8 (0.914 ± 0.027) |
| 5/5/3/3 (x 75 µm, y 75 µm) | 79.3 (1.303 ± 0.048) | 54.2 (1.499 ± 0.045) | 99.1 (1.122 ± 0.032) | 44.3 (1.183 ± 0.095) | 62.6 (1.378 ± 0.032) | 92.6 (1.140 ± 0.034) | 3207.1 (0.940 ± 0.026) |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 66.6 (1.095 ± 0.036) | 42.9 (1.186 ± 0.033) | 91.7 (1.040 ± 0.027) | 41.5 (1.110 ± 0.071) | 53.1 (1.169 ± 0.026) | 84.4 (1.039 ± 0.028) | 3220.2 (0.944 ± 0.028) |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 76.4 (1.255 ± 0.048) | 54.7 (1.514 ± 0.046) | 100.1 (1.134 ± 0.032) | 47.8 (1.276 ± 0.083) | 61.2 (1.347 ± 0.032) | 92.6 (1.140 ± 0.033) | 3189.2 (0.935 ± 0.028) |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 99.5 (1.636 ± 0.067) | 77.1 (2.132 ± 0.074) | 121.7 (1.379 ± 0.048) | 76.3 (2.038 ± 0.137) | 84.2 (1.851 ± 0.051) | 116.3 (1.432 ± 0.053) | 3366.2 (0.987 ± 0.028) |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 96.8 (1.590 ± 0.068) | 77.8 (2.153 ± 0.069) | 122.5 (1.388 ± 0.049) | 77.5 (2.069 ± 0.137) | 84.2 (1.852 ± 0.050) | 115.7 (1.424 ± 0.054) | 3278.3 (0.961 ± 0.030) |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 77.5 (1.273 ± 0.046) | 54.4 (1.505 ± 0.042) | 100.5 (1.138 ± 0.032) | 49.0 (1.308 ± 0.088) | 61.6 (1.356 ± 0.031) | 92.1 (1.133 ± 0.034) | 3231.9 (0.948 ± 0.026) |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 66.1 (1.085 ± 0.033) | 42.0 (1.162 ± 0.031) | 92.6 (1.049 ± 0.030) | 42.3 (1.130 ± 0.072) | 51.3 (1.129 ± 0.022) | 83.0 (1.022 ± 0.028) | 3137.3 (0.920 ± 0.028) |
| bending-angle only 6/6/0/4, sub-area | 66.6 (1.094 ± 0.038) | 42.3 (1.169 ± 0.032) | 91.7 (1.039 ± 0.027) | 41.2 (1.102 ± 0.067) | 52.4 (1.152 ± 0.026) | 83.9 (1.033 ± 0.029) | 3066.3 (0.899 ± 0.026) |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 61.1 (1.003 ± 0.027) | 40.2 (1.112 ± 0.026) | 91.8 (1.041 ± 0.025) | 38.9 (1.040 ± 0.044) | 48.0 (1.056 ± 0.019) | 83.5 (1.027 ± 0.025) | 3240.5 (0.950 ± 0.026) |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 63.6 (1.046 ± 0.023) | 38.3 (1.060 ± 0.026) | 88.5 (1.003 ± 0.019) | 37.2 (0.993 ± 0.039) | 48.1 (1.059 ± 0.017) | 80.1 (0.986 ± 0.021) | 3107.8 (0.911 ± 0.026) |
| x F / y F / alpha F / beta F, all clusters sent | 59.3 (0.975 ± 0.018) | 35.8 (0.990 ± 0.016) | 85.9 (0.973 ± 0.020) | 35.2 (0.940 ± 0.042) | 45.2 (0.994 ± 0.014) | 78.3 (0.964 ± 0.018) | 3377.4 (0.990 ± 0.026) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 96.5 (1.587 ± 0.069) | 75.0 (2.075 ± 0.066) | 115.8 (1.312 ± 0.045) | 74.7 (1.996 ± 0.147) | 82.1 (1.806 ± 0.049) | 110.6 (1.361 ± 0.051) | 3443.3 (1.010 ± 0.027) |

### AAAA: the cap of three clusters per sub-area and the d0 of b/c daughters

Cap in this scan's quantization scenarios unless stated: three of highest pT from the bending angle. d0 68 % half-width [µm] (ratio to "unquantized, no cluster limit" with 68 % band). "Forced" = the quantization scenario's measurements on the clusters "unquantized, no cluster limit" accepted (no hit choice, no cap).

| quantization scenario | b/c daughters, pT >= 5 GeV | b/c daughters, pT 2-5 GeV | prompt, all |
|---|---|---|---|
| unquantized, no cluster limit | 15.6 (1.000 [1.000, 1.000]; forced 1.000) | 29.7 (1.000 [1.000, 1.000]; forced 1.000) | 34.6 (1.000 [1.000, 1.000]; forced 1.000) |
| unquantized, no cluster limit, size-blind | 15.8 (1.014 [1.002, 1.037]; forced 1.030) | 29.8 (1.002 [0.987, 1.018]; forced 1.004) | 35.1 (1.013 [1.011, 1.015]; forced 1.017) |
| unquantized, no cluster limit, new angle table | 15.6 (1.001 [0.998, 1.013]; forced 1.000) | 29.7 (1.000 [0.987, 1.003]; forced 1.000) | 34.6 (1.001 [0.999, 1.002]; forced 1.000) |
| network, float | 17.3 (1.109 [1.081, 1.138]; forced 1.028) | 30.6 (1.031 [1.017, 1.066]; forced 1.005) | 35.5 (1.024 [1.021, 1.026]; forced 1.017) |
| x F / y F / alpha F / beta F, cap of three chosen at random | 17.5 (1.121 [1.088, 1.154]; forced 1.028) | 30.6 (1.030 [1.016, 1.067]; forced 1.005) | 35.6 (1.029 [1.026, 1.031]; forced 1.017) |
| x F / y F / alpha F / beta F, all clusters sent | 16.4 (1.051 [1.031, 1.077]; forced 1.028) | 29.7 (1.000 [0.984, 1.018]; forced 1.005) | 35.0 (1.012 [1.009, 1.014]; forced 1.017) |
| bending-angle only, float (F/F/0/F) | 17.1 (1.098 [1.068, 1.127]; forced 1.028) | 30.4 (1.025 [1.010, 1.055]; forced 1.005) | 35.5 (1.025 [1.022, 1.027]; forced 1.017) |
| x F / y F / alpha 0 / beta F, all clusters sent | 16.0 (1.031 [1.015, 1.058]; forced 1.028) | 29.4 (0.990 [0.975, 1.006]; forced 1.005) | 35.1 (1.014 [1.010, 1.015]; forced 1.017) |
| 4/4/4/4, sub-area | 57.9 (3.722 [3.618, 3.856]; forced 3.574) | 73.2 (2.463 [2.388, 2.548]; forced 2.452) | 76.6 (2.212 [2.200, 2.224]; forced 2.214) |
| 4/4/4/4 (x 150 µm, y 150 µm), cap of three chosen at random | 58.1 (3.735 [3.634, 3.862]; forced 3.574) | 73.5 (2.476 [2.402, 2.569]; forced 2.452) | 77.0 (2.224 [2.211, 2.235]; forced 2.214) |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 56.0 (3.597 [3.500, 3.722]; forced 3.574) | 71.6 (2.411 [2.342, 2.504]; forced 2.452) | 76.0 (2.196 [2.183, 2.207]; forced 2.214) |
| bending-angle only 6/6/0/4, sub-area | 27.3 (1.756 [1.705, 1.801]; forced 1.667) | 40.1 (1.349 [1.310, 1.392]; forced 1.309) | 43.2 (1.248 [1.242, 1.253]; forced 1.241) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), cap of three chosen at random | 27.6 (1.774 [1.734, 1.835]; forced 1.667) | 40.0 (1.346 [1.304, 1.386]; forced 1.309) | 43.4 (1.253 [1.248, 1.258]; forced 1.241) |
| 6/6/0/4 (x 37.5 µm, y 37.5 µm), all clusters sent | 26.4 (1.695 [1.654, 1.744]; forced 1.667) | 38.9 (1.309 [1.278, 1.352]; forced 1.309) | 42.8 (1.236 [1.230, 1.241]; forced 1.241) |

- network, float, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.948 [0.935, 0.967] (-3.1 sd)
- network, float, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.970 [0.944, 0.977] (-1.7 sd)
- network, float, all clusters sent ÷ capped, prompt, all: 0.988 [0.987, 0.989] (-10.7 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.011 [0.996, 1.027] (+0.7 sd)
- network, float, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.000 [0.987, 1.012] (-0.0 sd)
- network, float, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.004, 1.006] (+4.1 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.939 [0.927, 0.961] (-3.6 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.966 [0.944, 0.975] (-2.1 sd)
- bending-angle only, float (F/F/0/F), all clusters sent ÷ capped, prompt, all: 0.989 [0.988, 0.990] (-9.6 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.966 [0.956, 0.979] (-2.9 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.979 [0.973, 0.991] (-2.3 sd)
- 4/4/4/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.992 [0.991, 0.993] (-8.6 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.004 [0.994, 1.015] (+0.3 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 1.005 [0.999, 1.017] (+0.5 sd)
- 4/4/4/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.005 [1.004, 1.006] (+5.1 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT >= 5 GeV: 0.965 [0.959, 0.980] (-3.3 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, b/c daughters, pT 2-5 GeV: 0.970 [0.960, 0.987] (-2.4 sd)
- bending-angle only 6/6/0/4, sub-area, all clusters sent ÷ capped, prompt, all: 0.990 [0.990, 0.992] (-9.4 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT >= 5 GeV: 1.010 [1.006, 1.029] (+0.9 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, b/c daughters, pT 2-5 GeV: 0.998 [0.983, 1.004] (-0.2 sd)
- bending-angle only 6/6/0/4, sub-area, cap at random ÷ this scan's cap, prompt, all: 1.004 [1.003, 1.005] (+4.5 sd)

### AAAA: secondary: separation of b/c-daughter tracks from prompt tracks (area under the curve), and prompt tails

Differences are to "unquantized, no cluster limit" with the paired bootstrap sd. The |d0| separation saturates on long-lived daughters, so it is also given for daughters with true |d0| < 200 µm.

| quantization scenario | by \|d0\| | by \|d0\|/σ(d0) | by \|d0\|, true \|d0\| < 200 µm | by \|d0\|/σ(d0), true \|d0\| < 200 µm | prompt share with \|d0 − true\| > 100 µm |
|---|---|---|---|---|---|
| unquantized, no cluster limit | 0.7925 (+0.0000 ± 0.0000) | 0.8681 (+0.0000 ± 0.0000) | 0.6970 (+0.0000 ± 0.0000) | 0.8028 (+0.0000 ± 0.0000) | 0.0909 ± 0.0011 |
| unquantized, no cluster limit, size-blind | 0.7889 (-0.0036 ± 0.0011) | 0.8648 (-0.0034 ± 0.0015) | 0.6917 (-0.0053 ± 0.0017) | 0.7977 (-0.0052 ± 0.0024) | 0.0957 ± 0.0011 |
| unquantized, no cluster limit, new angle table | 0.7911 (-0.0014 ± 0.0006) | 0.8668 (-0.0013 ± 0.0006) | 0.6950 (-0.0020 ± 0.0008) | 0.8009 (-0.0019 ± 0.0009) | 0.0915 ± 0.0011 |
| network, float | 0.7876 (-0.0049 ± 0.0015) | 0.8572 (-0.0109 ± 0.0021) | 0.6908 (-0.0063 ± 0.0023) | 0.7876 (-0.0152 ± 0.0031) | 0.0974 ± 0.0011 |
| 4/4/4/4, sub-area | 0.7329 (-0.0597 ± 0.0038) | 0.7669 (-0.1013 ± 0.0044) | 0.6047 (-0.0923 ± 0.0059) | 0.6527 (-0.1502 ± 0.0066) | 0.2076 ± 0.0015 |
| 4/4/4/4, whole sensor | 0.6332 (-0.1593 ± 0.0053) | 0.6723 (-0.1958 ± 0.0055) | 0.4927 (-0.2043 ± 0.0077) | 0.5431 (-0.2597 ± 0.0077) | 0.5773 ± 0.0019 |
| bending-angle only 6/6/0/4, sub-area | 0.7804 (-0.0122 ± 0.0028) | 0.8275 (-0.0407 ± 0.0035) | 0.6791 (-0.0179 ± 0.0044) | 0.7434 (-0.0595 ± 0.0054) | 0.1024 ± 0.0012 |
| bending-angle only 6/6/0/4, whole sensor | 0.7315 (-0.0610 ± 0.0038) | 0.7651 (-0.1031 ± 0.0044) | 0.6035 (-0.0936 ± 0.0059) | 0.6505 (-0.1524 ± 0.0066) | 0.2109 ± 0.0015 |
| bending-angle only, float (F/F/0/F) | 0.7872 (-0.0053 ± 0.0015) | 0.8565 (-0.0117 ± 0.0021) | 0.6906 (-0.0064 ± 0.0023) | 0.7873 (-0.0155 ± 0.0032) | 0.0980 ± 0.0011 |
| positions only, float (F/F/0/0) | 0.7855 (-0.0071 ± 0.0014) | 0.8557 (-0.0125 ± 0.0021) | 0.6889 (-0.0081 ± 0.0022) | 0.7863 (-0.0165 ± 0.0031) | 0.1011 ± 0.0012 |
| 5/5/3/3 (x 75 µm, y 75 µm) | 0.7605 (-0.0321 ± 0.0036) | 0.7992 (-0.0689 ± 0.0045) | 0.6471 (-0.0500 ± 0.0057) | 0.7003 (-0.1025 ± 0.0069) | 0.1244 ± 0.0014 |
| 6/6/2/2 (x 37.5 µm, y 37.5 µm) | 0.7795 (-0.0131 ± 0.0028) | 0.8272 (-0.0410 ± 0.0035) | 0.6780 (-0.0191 ± 0.0044) | 0.7435 (-0.0594 ± 0.0054) | 0.1032 ± 0.0012 |
| 5/6/2/3 (x 75 µm, y 37.5 µm) | 0.7801 (-0.0125 ± 0.0028) | 0.8274 (-0.0407 ± 0.0035) | 0.6784 (-0.0186 ± 0.0044) | 0.7440 (-0.0588 ± 0.0054) | 0.1012 ± 0.0012 |
| 4/6/3/3 (x 150 µm, y 37.5 µm) | 0.7815 (-0.0111 ± 0.0029) | 0.8286 (-0.0395 ± 0.0035) | 0.6798 (-0.0172 ± 0.0045) | 0.7447 (-0.0582 ± 0.0055) | 0.0993 ± 0.0012 |
| 4/7/2/3 (x 150 µm, y 18.75 µm) | 0.7872 (-0.0053 ± 0.0023) | 0.8459 (-0.0223 ± 0.0031) | 0.6894 (-0.0076 ± 0.0036) | 0.7714 (-0.0314 ± 0.0048) | 0.0960 ± 0.0012 |
| 5/7/2/2 (x 75 µm, y 18.75 µm) | 0.7859 (-0.0066 ± 0.0023) | 0.8452 (-0.0229 ± 0.0030) | 0.6880 (-0.0090 ± 0.0035) | 0.7704 (-0.0324 ± 0.0047) | 0.0981 ± 0.0012 |
| 6/7/0/3 (x 37.5 µm, y 18.75 µm) | 0.7848 (-0.0077 ± 0.0023) | 0.8439 (-0.0242 ± 0.0030) | 0.6861 (-0.0109 ± 0.0036) | 0.7677 (-0.0351 ± 0.0046) | 0.0991 ± 0.0012 |
| bending-angle only 6/6/0/4, sub-area | 0.7804 (-0.0122 ± 0.0028) | 0.8275 (-0.0407 ± 0.0035) | 0.6791 (-0.0179 ± 0.0044) | 0.7434 (-0.0595 ± 0.0054) | 0.1024 ± 0.0012 |
| 7/7/0/2 (x 18.75 µm, y 18.75 µm) | 0.7840 (-0.0086 ± 0.0022) | 0.8438 (-0.0244 ± 0.0030) | 0.6854 (-0.0116 ± 0.0035) | 0.7679 (-0.0349 ± 0.0046) | 0.1006 ± 0.0012 |
| 8/8/0/0 (x 9.375 µm, y 9.375 µm) | 0.7833 (-0.0092 ± 0.0018) | 0.8492 (-0.0189 ± 0.0023) | 0.6853 (-0.0117 ± 0.0028) | 0.7763 (-0.0266 ± 0.0035) | 0.1011 ± 0.0012 |
| x F / y F / alpha F / beta F, all clusters sent | 0.7881 (-0.0045 ± 0.0014) | 0.8636 (-0.0045 ± 0.0018) | 0.6913 (-0.0057 ± 0.0021) | 0.7967 (-0.0061 ± 0.0028) | 0.0956 ± 0.0011 |
| 4/4/4/4 (x 150 µm, y 150 µm), all clusters sent | 0.7329 (-0.0596 ± 0.0038) | 0.7702 (-0.0980 ± 0.0044) | 0.6035 (-0.0935 ± 0.0059) | 0.6562 (-0.1467 ± 0.0067) | 0.2042 ± 0.0016 |

### AAAA: flags outside the fixed points

A quantization scenario better than its float anchor by more than its band and 2 sd; correct-hit pull RMS outside 1 ± 0.15 (all surfaces); d0 or z0 pull RMS outside 1 ± 0.15 and more than 0.03 further from 1 than its float anchor (whose own pulls are outside, like those of "unquantized, no cluster limit").

- x F / y F / alpha 0 / beta F, all clusters sent: d0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.989 [0.988, 0.990], 9.6 sd)
- x F / y F / alpha 0 / beta F, all clusters sent: z0 better than "bending-angle only, float (F/F/0/F)" by more than its band (ratio 0.987 [0.986, 0.989], 8.2 sd)
- x F / y F / alpha 3b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.2 sd)
- x F / y F / alpha 4b / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.3 sd)
- x F / y F / alpha 6b / beta F: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.1 sd)
- x F / y F / alpha F / beta 5b: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.8 sd)
- x F / y F / alpha F / beta 5b: z0 better than "network, float" by more than its band (ratio 0.998 [0.997, 0.999], 2.5 sd)
- x F / y F / alpha F / beta 6b: d0 better than "network, float" by more than its band (ratio 0.999 [0.999, 1.000], 2.7 sd)
- x 600um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.992 [0.991, 0.995], 3.7 sd)
- x 300um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.990 [0.988, 0.992], 5.7 sd)
- x 150um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.988 [0.987, 0.990], 7.2 sd)
- x 75um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.993 [0.993, 0.996], 4.5 sd)
- x 37.5um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.996 [0.995, 0.997], 3.9 sd)
- x 9.375um / y F / alpha F / beta F: d0 better than "network, float" by more than its band (ratio 0.998 [0.998, 0.999], 2.5 sd)
- x F / y 600um / alpha F / beta F: d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha 0 / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.23)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): d0 pull RMS 1.26 outside 1 ± 0.15 and further out than its float anchor (1.22)
- x F / y F / alpha F / beta F, position errors scaled to the network (forecast): z0 pull RMS 1.35 outside 1 ± 0.15 and further out than its float anchor (1.23)
- x F / y F / alpha F / beta F, all clusters sent: d0 better than "network, float" by more than its band (ratio 0.988 [0.987, 0.989], 10.7 sd)
- x F / y F / alpha F / beta F, all clusters sent: z0 better than "network, float" by more than its band (ratio 0.987 [0.986, 0.989], 7.7 sd)
- x 150um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.990 [0.989, 0.992], 5.8 sd)
- x 37.5um / y F / alpha F / beta F, Gaussian noise in place of quantization: d0 better than "network, float" by more than its band (ratio 0.997 [0.996, 0.998], 3.3 sd)
- x 150um / y 2.34375um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.988 [0.987, 0.991], 5.6 sd)
- x 150um / y 1.17188um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.987 [0.985, 0.990], 6.0 sd)
- x 150um / y 4.6875um / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.993 [0.991, 0.996], 3.1 sd)
- x 150um / y F / alpha 4b / beta 4b: d0 better than "network, float" by more than its band (ratio 0.987 [0.986, 0.989], 7.1 sd)

