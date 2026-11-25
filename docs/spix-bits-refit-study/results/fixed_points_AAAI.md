### AAAI: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.971 [0.968, 0.973] | 0.974 [0.971, 0.978] | 0.9996 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.2 ± 0.2 | 83.3 ± 0.7 | 1.016 [1.014, 1.018] | 1.011 [1.008, 1.013] | 0.986 [0.984, 0.988] | 0.984 [0.982, 0.988] | 0.9996 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 ± 0.2 | 82.4 ± 0.7 | 1.000 [0.999, 1.001] | 1.000 [0.998, 1.002] | 0.971 [0.968, 0.973] | 0.974 [0.971, 0.978] | 0.9997 |
| network, float | F/F/F/F | 35.7 ± 0.2 | 84.6 ± 0.7 | 1.030 [1.028, 1.033] | 1.027 [1.022, 1.030] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9996 |
| 4/4/4/4, sub-area | 4/4/4/4 | 78.6 ± 0.3 | 121.1 ± 0.8 | 2.270 [2.258, 2.282] | 1.469 [1.459, 1.480] | 2.203 [2.192, 2.214] | 1.430 [1.422, 1.442] | 0.9997 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 184.3 ± 0.7 | 256.0 ± 1.3 | 5.320 [5.291, 5.352] | 3.106 [3.083, 3.130] | 5.163 [5.137, 5.192] | 3.024 [3.002, 3.052] | 0.9999 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.9 ± 0.2 | 88.5 ± 0.7 | 1.266 [1.260, 1.272] | 1.074 [1.068, 1.079] | 1.229 [1.223, 1.234] | 1.045 [1.041, 1.051] | 0.9997 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 79.2 ± 0.3 | 122.3 ± 0.7 | 2.287 [2.275, 2.299] | 1.484 [1.474, 1.494] | 2.220 [2.208, 2.230] | 1.445 [1.436, 1.456] | 0.9997 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.8 ± 0.2 | 85.3 ± 0.7 | 1.034 [1.032, 1.037] | 1.035 [1.031, 1.039] | 1.004 [1.003, 1.005] | 1.008 [1.006, 1.011] | 0.9997 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9278 ± 0.0011 | 1.000 | 0.93 / 0.97 / 0.98 / 1.00 | 1.17 | 1.21 |
| unquantized, no cluster limit, size-blind | 1.018 [1.016, 1.020] | 0.998 [0.997, 0.999] | 1.010 [1.009, 1.013] | 1.000 [0.999, 1.001] | 0.9262 ± 0.0011 | 0.970 | 0.95 / 0.97 / 0.98 / 1.00 | 1.22 | 1.22 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.000] | 1.000 [0.999, 1.001] | 0.999 [0.999, 1.000] | 1.001 [0.998, 1.002] | 0.9264 ± 0.0011 | 0.858 | 0.93 / 0.97 / 1.02 / 1.00 | 1.17 | 1.21 |
| network, float | 1.018 [1.016, 1.020] | 1.012 [1.010, 1.015] | 1.011 [1.008, 1.013] | 1.016 [1.012, 1.019] | 0.9068 ± 0.0013 | 0.722 | 0.95 / 0.97 / 1.05 / 0.98 | 1.22 | 1.22 |
| 4/4/4/4, sub-area | 2.244 [2.232, 2.255] | 1.011 [1.010, 1.014] | 1.461 [1.451, 1.470] | 1.006 [1.003, 1.009] | 0.9226 ± 0.0012 | 0.687 | 0.96 / 0.98 / 1.05 / 0.98 | 1.14 | 1.16 |
| 4/4/4/4, whole sensor | 5.117 [5.089, 5.145] | 1.040 [1.037, 1.042] | 2.980 [2.955, 3.002] | 1.042 [1.040, 1.046] | 0.9093 ± 0.0013 | 0.628 | 0.98 / 0.99 / 1.04 / 0.98 | 1.17 | 1.17 |
| bending-angle only 6/6/0/4, sub-area | 1.244 [1.238, 1.249] | 1.018 [1.016, 1.020] | 1.058 [1.053, 1.062] | 1.015 [1.012, 1.018] | 0.9096 ± 0.0013 | 0.711 | 0.95 / 0.97 / 1.04 / not used | 1.19 | 1.21 |
| bending-angle only 6/6/0/4, whole sensor | 2.244 [2.232, 2.255] | 1.019 [1.017, 1.021] | 1.461 [1.451, 1.470] | 1.016 [1.014, 1.019] | 0.9159 ± 0.0012 | 0.683 | 0.96 / 0.97 / 1.04 / not used | 1.15 | 1.17 |
| bending-angle only, float (F/F/0/F) | 1.018 [1.016, 1.020] | 1.016 [1.014, 1.019] | 1.010 [1.008, 1.012] | 1.025 [1.021, 1.028] | 0.9039 ± 0.0013 | 0.727 | 0.94 / 0.97 / 1.04 / not used | 1.22 | 1.22 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 26.5 (1.000 ± 0.000) | 12.7 (1.000 ± 0.000) | 40.1 (1.000 ± 0.000) | 18.1 (1.000 ± 0.000) | 59.0 (1.000 ± 0.000) | 25.4 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 26.7 (1.006 ± 0.003) | 13.2 (1.036 ± 0.013) | 40.8 (1.017 ± 0.004) | 18.4 (1.013 ± 0.018) | 60.1 (1.019 ± 0.005) | 26.2 (1.029 ± 0.026) |
| unquantized, no cluster limit, new angle table | 26.6 (1.003 ± 0.001) | 12.7 (0.999 ± 0.004) | 40.1 (0.999 ± 0.002) | 18.1 (0.997 ± 0.009) | 58.7 (0.995 ± 0.004) | 25.1 (0.986 ± 0.017) |
| network, float | 27.2 (1.027 ± 0.004) | 13.7 (1.076 ± 0.017) | 41.3 (1.030 ± 0.004) | 18.8 (1.036 ± 0.023) | 60.6 (1.028 ± 0.007) | 26.8 (1.054 ± 0.034) |
| 4/4/4/4, sub-area | 67.4 (2.543 ± 0.018) | 48.5 (3.812 ± 0.091) | 83.4 (2.079 ± 0.020) | 62.3 (3.438 ± 0.141) | 109.5 (1.858 ± 0.021) | 91.1 (3.582 ± 0.167) |
| 4/4/4/4, whole sensor | 167.4 (6.316 ± 0.050) | 132.4 (10.411 ± 0.290) | 192.8 (4.810 ± 0.047) | 153.8 (8.488 ± 0.303) | 227.9 (3.866 ± 0.048) | 189.9 (7.465 ± 0.353) |
| bending-angle only 6/6/0/4, sub-area | 35.2 (1.330 ± 0.009) | 23.6 (1.858 ± 0.038) | 48.9 (1.219 ± 0.009) | 30.6 (1.688 ± 0.055) | 68.3 (1.159 ± 0.011) | 39.1 (1.537 ± 0.057) |
| bending-angle only 6/6/0/4, whole sensor | 67.8 (2.558 ± 0.019) | 48.7 (3.832 ± 0.093) | 84.0 (2.095 ± 0.020) | 64.0 (3.531 ± 0.144) | 111.1 (1.885 ± 0.021) | 89.6 (3.521 ± 0.173) |
| bending-angle only, float (F/F/0/F) | 27.3 (1.031 ± 0.004) | 13.6 (1.071 ± 0.017) | 41.5 (1.036 ± 0.004) | 18.7 (1.032 ± 0.022) | 60.9 (1.032 ± 0.007) | 26.7 (1.048 ± 0.033) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 44.6 (1.000 ± 0.000) | 29.4 (1.000 ± 0.000) | 98.1 (1.000 ± 0.000) | 43.5 (1.000 ± 0.000) | 258.9 (1.000 ± 0.000) | 110.8 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 44.9 (1.006 ± 0.002) | 29.4 (0.999 ± 0.009) | 99.1 (1.011 ± 0.003) | 43.2 (0.994 ± 0.018) | 260.7 (1.007 ± 0.004) | 114.0 (1.029 ± 0.021) |
| unquantized, no cluster limit, new angle table | 44.9 (1.006 ± 0.002) | 29.5 (1.004 ± 0.005) | 97.9 (0.998 ± 0.002) | 42.5 (0.977 ± 0.013) | 257.5 (0.994 ± 0.005) | 113.4 (1.023 ± 0.027) |
| network, float | 45.5 (1.021 ± 0.003) | 30.1 (1.025 ± 0.012) | 100.8 (1.027 ± 0.005) | 44.9 (1.034 ± 0.027) | 264.5 (1.021 ± 0.007) | 120.7 (1.089 ± 0.037) |
| 4/4/4/4, sub-area | 79.6 (1.786 ± 0.012) | 66.1 (2.250 ± 0.063) | 133.3 (1.359 ± 0.013) | 84.2 (1.938 ± 0.079) | 307.6 (1.188 ± 0.014) | 175.7 (1.586 ± 0.085) |
| 4/4/4/4, whole sensor | 185.4 (4.157 ± 0.032) | 164.7 (5.603 ± 0.145) | 278.9 (2.843 ± 0.031) | 201.3 (4.632 ± 0.206) | 504.3 (1.947 ± 0.024) | 350.6 (3.164 ± 0.200) |
| bending-angle only 6/6/0/4, sub-area | 49.2 (1.103 ± 0.006) | 34.2 (1.162 ± 0.023) | 103.5 (1.056 ± 0.008) | 50.0 (1.150 ± 0.039) | 268.1 (1.035 ± 0.008) | 121.5 (1.096 ± 0.047) |
| bending-angle only 6/6/0/4, whole sensor | 80.1 (1.796 ± 0.013) | 66.4 (2.259 ± 0.063) | 134.4 (1.371 ± 0.013) | 84.2 (1.936 ± 0.076) | 313.7 (1.211 ± 0.013) | 175.6 (1.585 ± 0.086) |
| bending-angle only, float (F/F/0/F) | 45.8 (1.028 ± 0.004) | 30.3 (1.030 ± 0.012) | 101.3 (1.033 ± 0.005) | 44.7 (1.029 ± 0.025) | 265.1 (1.024 ± 0.007) | 121.6 (1.097 ± 0.035) |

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
- AAAI: 4/4/4/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: d0 pull RMS 1.19 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAI: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): d0 pull RMS 1.22 outside 1 ± 0.15
- AAAI: bending-angle only, float (F/F/0/F): z0 pull RMS 1.22 outside 1 ± 0.15
