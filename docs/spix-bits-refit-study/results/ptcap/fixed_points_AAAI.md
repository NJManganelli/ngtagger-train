### AAAI: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.974 [0.972, 0.977] | 0.980 [0.977, 0.984] | 0.9996 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.2 ± 0.2 | 83.3 ± 0.7 | 1.016 [1.014, 1.018] | 1.011 [1.008, 1.013] | 0.989 [0.988, 0.992] | 0.990 [0.988, 0.994] | 0.9996 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [0.999, 1.001] | 1.000 [0.998, 1.002] | 0.974 [0.972, 0.977] | 0.980 [0.977, 0.984] | 0.9997 |
| network, float | F/F/F/F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.027 [1.024, 1.029] | 1.021 [1.017, 1.024] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9996 |
| 4/4/4/4, sub-area | 4/4/4/4 | 78.3 ± 0.3 | 120.4 ± 0.7 | 2.260 [2.247, 2.271] | 1.461 [1.451, 1.471] | 2.201 [2.191, 2.213] | 1.431 [1.422, 1.442] | 0.9996 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 183.5 ± 0.7 | 254.5 ± 1.3 | 5.298 [5.271, 5.330] | 3.088 [3.063, 3.111] | 5.161 [5.137, 5.192] | 3.025 [2.999, 3.052] | 0.9999 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.6 ± 0.2 | 87.9 ± 0.6 | 1.258 [1.253, 1.265] | 1.066 [1.061, 1.072] | 1.226 [1.221, 1.232] | 1.044 [1.041, 1.051] | 0.9997 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 78.8 ± 0.3 | 121.6 ± 0.7 | 2.275 [2.264, 2.287] | 1.476 [1.466, 1.486] | 2.216 [2.207, 2.228] | 1.445 [1.436, 1.457] | 0.9997 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.7 ± 0.2 | 84.8 ± 0.7 | 1.030 [1.027, 1.032] | 1.029 [1.025, 1.032] | 1.003 [1.002, 1.005] | 1.008 [1.006, 1.011] | 0.9997 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9278 ± 0.0011 | 1.000 | 0.93 / 0.97 / 0.98 / 1.00 | 1.17 | 1.21 |
| unquantized, no cluster limit, size-blind | 1.018 [1.016, 1.020] | 0.998 [0.997, 0.999] | 1.010 [1.009, 1.013] | 1.000 [0.999, 1.001] | 0.9262 ± 0.0011 | 0.970 | 0.95 / 0.97 / 0.98 / 1.00 | 1.22 | 1.22 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.000] | 1.000 [0.999, 1.001] | 0.999 [0.999, 1.000] | 1.001 [0.998, 1.002] | 0.9264 ± 0.0011 | 0.858 | 0.93 / 0.97 / 1.02 / 1.00 | 1.17 | 1.21 |
| network, float | 1.018 [1.016, 1.020] | 1.009 [1.006, 1.010] | 1.011 [1.008, 1.013] | 1.010 [1.006, 1.013] | 0.9124 ± 0.0012 | 0.727 | 0.95 / 0.97 / 1.05 / 0.98 | 1.22 | 1.22 |
| 4/4/4/4, sub-area | 2.244 [2.232, 2.255] | 1.007 [1.005, 1.009] | 1.461 [1.451, 1.470] | 1.000 [0.998, 1.003] | 0.9282 ± 0.0011 | 0.691 | 0.96 / 0.98 / 1.05 / 0.98 | 1.13 | 1.16 |
| 4/4/4/4, whole sensor | 5.117 [5.089, 5.145] | 1.035 [1.033, 1.038] | 2.980 [2.955, 3.002] | 1.036 [1.033, 1.039] | 0.9150 ± 0.0012 | 0.632 | 0.98 / 0.99 / 1.03 / 0.98 | 1.17 | 1.16 |
| bending-angle only 6/6/0/4, sub-area | 1.244 [1.238, 1.249] | 1.012 [1.010, 1.014] | 1.058 [1.053, 1.062] | 1.008 [1.005, 1.012] | 0.9152 ± 0.0012 | 0.716 | 0.95 / 0.97 / 1.04 / not used | 1.19 | 1.21 |
| bending-angle only 6/6/0/4, whole sensor | 2.244 [2.232, 2.255] | 1.014 [1.012, 1.016] | 1.461 [1.451, 1.470] | 1.010 [1.008, 1.014] | 0.9217 ± 0.0011 | 0.688 | 0.96 / 0.97 / 1.04 / not used | 1.14 | 1.17 |
| bending-angle only, float (F/F/0/F) | 1.018 [1.016, 1.020] | 1.011 [1.009, 1.014] | 1.010 [1.008, 1.012] | 1.018 [1.015, 1.022] | 0.9095 ± 0.0012 | 0.731 | 0.94 / 0.97 / 1.04 / not used | 1.22 | 1.23 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 26.5 (1.000 ± 0.000) | 12.7 (1.000 ± 0.000) | 40.1 (1.000 ± 0.000) | 18.1 (1.000 ± 0.000) | 59.0 (1.000 ± 0.000) | 25.4 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 26.7 (1.006 ± 0.003) | 13.2 (1.036 ± 0.013) | 40.8 (1.017 ± 0.004) | 18.4 (1.013 ± 0.018) | 60.1 (1.019 ± 0.005) | 26.2 (1.029 ± 0.026) |
| unquantized, no cluster limit, new angle table | 26.6 (1.003 ± 0.001) | 12.7 (0.999 ± 0.004) | 40.1 (0.999 ± 0.002) | 18.1 (0.997 ± 0.009) | 58.7 (0.995 ± 0.004) | 25.1 (0.986 ± 0.017) |
| network, float | 27.1 (1.023 ± 0.004) | 13.5 (1.065 ± 0.016) | 41.0 (1.024 ± 0.004) | 18.6 (1.027 ± 0.022) | 60.4 (1.024 ± 0.007) | 26.0 (1.024 ± 0.031) |
| 4/4/4/4, sub-area | 67.2 (2.537 ± 0.018) | 48.8 (3.838 ± 0.093) | 82.9 (2.068 ± 0.020) | 61.7 (3.406 ± 0.136) | 108.9 (1.847 ± 0.021) | 89.2 (3.507 ± 0.169) |
| 4/4/4/4, whole sensor | 167.0 (6.302 ± 0.050) | 131.0 (10.303 ± 0.282) | 191.8 (4.785 ± 0.047) | 153.7 (8.482 ± 0.296) | 227.3 (3.855 ± 0.048) | 187.9 (7.384 ± 0.352) |
| bending-angle only 6/6/0/4, sub-area | 35.0 (1.322 ± 0.009) | 23.7 (1.860 ± 0.037) | 48.6 (1.212 ± 0.009) | 30.5 (1.681 ± 0.054) | 68.1 (1.154 ± 0.011) | 38.6 (1.519 ± 0.054) |
| bending-angle only 6/6/0/4, whole sensor | 67.6 (2.550 ± 0.018) | 49.0 (3.856 ± 0.095) | 83.3 (2.078 ± 0.019) | 62.3 (3.436 ± 0.139) | 110.4 (1.873 ± 0.021) | 87.0 (3.418 ± 0.170) |
| bending-angle only, float (F/F/0/F) | 27.2 (1.027 ± 0.004) | 13.5 (1.059 ± 0.016) | 41.2 (1.029 ± 0.004) | 18.4 (1.015 ± 0.021) | 60.7 (1.029 ± 0.007) | 26.0 (1.024 ± 0.029) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 44.6 (1.000 ± 0.000) | 29.4 (1.000 ± 0.000) | 98.1 (1.000 ± 0.000) | 43.5 (1.000 ± 0.000) | 258.9 (1.000 ± 0.000) | 110.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 44.9 (1.006 ± 0.002) | 29.4 (0.999 ± 0.009) | 99.1 (1.011 ± 0.003) | 43.2 (0.994 ± 0.018) | 260.7 (1.007 ± 0.004) | 114.0 (1.029 ± 0.021) |
| unquantized, no cluster limit, new angle table | 44.9 (1.006 ± 0.002) | 29.5 (1.004 ± 0.005) | 97.9 (0.998 ± 0.002) | 42.5 (0.977 ± 0.013) | 257.5 (0.994 ± 0.005) | 113.4 (1.023 ± 0.027) |
| network, float | 45.4 (1.017 ± 0.003) | 30.0 (1.022 ± 0.012) | 100.3 (1.022 ± 0.004) | 44.4 (1.022 ± 0.026) | 262.9 (1.015 ± 0.007) | 117.2 (1.057 ± 0.034) |
| 4/4/4/4, sub-area | 79.3 (1.778 ± 0.012) | 66.1 (2.249 ± 0.063) | 132.4 (1.350 ± 0.013) | 83.4 (1.919 ± 0.073) | 306.2 (1.183 ± 0.013) | 172.0 (1.552 ± 0.083) |
| 4/4/4/4, whole sensor | 184.0 (4.127 ± 0.030) | 163.1 (5.548 ± 0.147) | 277.1 (2.825 ± 0.031) | 202.9 (4.668 ± 0.206) | 502.7 (1.941 ± 0.024) | 342.3 (3.089 ± 0.199) |
| bending-angle only 6/6/0/4, sub-area | 49.0 (1.099 ± 0.006) | 34.1 (1.161 ± 0.023) | 103.0 (1.050 ± 0.007) | 50.3 (1.158 ± 0.038) | 266.5 (1.029 ± 0.008) | 118.0 (1.065 ± 0.046) |
| bending-angle only 6/6/0/4, whole sensor | 79.7 (1.787 ± 0.012) | 66.3 (2.253 ± 0.063) | 133.8 (1.364 ± 0.013) | 83.3 (1.917 ± 0.071) | 311.3 (1.202 ± 0.013) | 171.5 (1.547 ± 0.084) |
| bending-angle only, float (F/F/0/F) | 45.6 (1.023 ± 0.003) | 30.0 (1.020 ± 0.012) | 100.7 (1.027 ± 0.005) | 44.4 (1.021 ± 0.023) | 263.7 (1.019 ± 0.007) | 117.1 (1.057 ± 0.033) |

Flags:

- AAAI: unquantized, no cluster limit: d0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, size-blind: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, size-blind: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, new angle table: d0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: unquantized, no cluster limit, new angle table: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: network, float: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: network, float: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: 4/4/4/4, sub-area: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAI: 4/4/4/4, whole sensor: d0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: 4/4/4/4, whole sensor: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: d0 pull RMS 1.19 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): z0 pull RMS 1.23 outside 1 ± 0.15
