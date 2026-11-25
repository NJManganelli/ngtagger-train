### AAAA: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 ± 0.2 | 82.2 ± 0.7 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.972 [0.970, 0.975] | 0.978 [0.975, 0.982] | 0.9997 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.1 ± 0.2 | 82.7 ± 0.7 | 1.013 [1.011, 1.015] | 1.006 [1.005, 1.009] | 0.985 [0.983, 0.987] | 0.984 [0.982, 0.988] | 0.9997 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 ± 0.2 | 82.3 ± 0.7 | 1.001 [0.999, 1.002] | 1.001 [0.999, 1.003] | 0.973 [0.970, 0.975] | 0.979 [0.976, 0.983] | 0.9997 |
| network, float | F/F/F/F | 35.6 ± 0.2 | 84.1 ± 0.7 | 1.029 [1.026, 1.031] | 1.023 [1.018, 1.026] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9997 |
| 4/4/4/4, sub-area | 4/4/4/4 | 77.0 ± 0.3 | 117.1 ± 0.7 | 2.224 [2.211, 2.235] | 1.425 [1.415, 1.435] | 2.162 [2.150, 2.172] | 1.393 [1.384, 1.404] | 0.9997 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 182.3 ± 0.7 | 252.2 ± 1.2 | 5.268 [5.235, 5.295] | 3.067 [3.043, 3.090] | 5.120 [5.091, 5.146] | 2.999 [2.976, 3.026] | 0.9999 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.4 ± 0.2 | 87.1 ± 0.7 | 1.253 [1.248, 1.258] | 1.059 [1.054, 1.065] | 1.218 [1.213, 1.223] | 1.036 [1.031, 1.042] | 0.9997 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 77.5 ± 0.3 | 118.1 ± 0.7 | 2.240 [2.228, 2.253] | 1.437 [1.427, 1.447] | 2.178 [2.167, 2.189] | 1.405 [1.397, 1.416] | 0.9997 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.6 ± 0.2 | 84.4 ± 0.8 | 1.029 [1.027, 1.032] | 1.027 [1.023, 1.031] | 1.001 [1.000, 1.002] | 1.004 [1.003, 1.007] | 0.9997 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9266 ± 0.0011 | 1.000 | 0.93 / 0.97 / 0.99 / 1.00 | 1.18 | 1.22 |
| unquantized, no cluster limit, size-blind | 1.017 [1.015, 1.019] | 0.996 [0.995, 0.997] | 1.007 [1.006, 1.010] | 0.999 [0.998, 1.000] | 0.9250 ± 0.0011 | 0.962 | 0.94 / 0.97 / 0.99 / 1.00 | 1.22 | 1.23 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.000] | 1.001 [0.999, 1.002] | 1.000 [1.000, 1.000] | 1.001 [0.999, 1.003] | 0.9247 ± 0.0011 | 0.849 | 0.93 / 0.97 / 1.02 / 1.00 | 1.18 | 1.22 |
| network, float | 1.017 [1.015, 1.019] | 1.012 [1.009, 1.014] | 1.007 [1.006, 1.010] | 1.015 [1.010, 1.017] | 0.9058 ± 0.0012 | 0.711 | 0.94 / 0.97 / 1.06 / 0.99 | 1.22 | 1.22 |
| 4/4/4/4, sub-area | 2.214 [2.203, 2.227] | 1.005 [1.002, 1.006] | 1.425 [1.415, 1.435] | 1.000 [0.997, 1.002] | 0.9245 ± 0.0012 | 0.672 | 0.96 / 0.98 / 1.05 / 0.99 | 1.13 | 1.16 |
| 4/4/4/4, whole sensor | 5.085 [5.055, 5.114] | 1.036 [1.032, 1.038] | 2.958 [2.937, 2.984] | 1.037 [1.033, 1.039] | 0.9140 ± 0.0012 | 0.610 | 0.98 / 0.99 / 1.05 / 0.98 | 1.16 | 1.16 |
| bending-angle only 6/6/0/4, sub-area | 1.241 [1.235, 1.245] | 1.010 [1.008, 1.012] | 1.051 [1.047, 1.057] | 1.007 [1.004, 1.010] | 0.9108 ± 0.0012 | 0.699 | 0.95 / 0.97 / 1.05 / not used | 1.19 | 1.21 |
| bending-angle only 6/6/0/4, whole sensor | 2.214 [2.202, 2.226] | 1.012 [1.010, 1.014] | 1.425 [1.416, 1.435] | 1.008 [1.005, 1.011] | 0.9194 ± 0.0012 | 0.668 | 0.96 / 0.98 / 1.05 / not used | 1.14 | 1.17 |
| bending-angle only, float (F/F/0/F) | 1.017 [1.015, 1.019] | 1.012 [1.010, 1.014] | 1.007 [1.006, 1.010] | 1.019 [1.015, 1.022] | 0.9046 ± 0.0013 | 0.716 | 0.94 / 0.97 / 1.05 / not used | 1.22 | 1.23 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 26.7 (1.000 ± 0.000) | 13.0 (1.000 ± 0.000) | 40.4 (1.000 ± 0.000) | 18.6 (1.000 ± 0.000) | 56.1 (1.000 ± 0.000) | 24.7 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 26.8 (1.005 ± 0.003) | 13.2 (1.015 ± 0.014) | 41.2 (1.019 ± 0.004) | 18.8 (1.010 ± 0.020) | 57.3 (1.020 ± 0.005) | 25.5 (1.031 ± 0.021) |
| unquantized, no cluster limit, new angle table | 26.7 (1.001 ± 0.001) | 12.9 (0.996 ± 0.004) | 40.3 (0.997 ± 0.002) | 18.3 (0.986 ± 0.010) | 56.5 (1.006 ± 0.004) | 24.8 (1.006 ± 0.021) |
| network, float | 27.3 (1.026 ± 0.004) | 13.7 (1.060 ± 0.016) | 41.7 (1.030 ± 0.005) | 19.0 (1.022 ± 0.026) | 58.1 (1.035 ± 0.007) | 26.9 (1.090 ± 0.038) |
| 4/4/4/4, sub-area | 65.9 (2.472 ± 0.019) | 48.0 (3.703 ± 0.092) | 83.7 (2.069 ± 0.020) | 62.3 (3.355 ± 0.150) | 104.0 (1.854 ± 0.020) | 86.8 (3.513 ± 0.182) |
| 4/4/4/4, whole sensor | 164.7 (6.180 ± 0.053) | 127.4 (9.820 ± 0.240) | 193.5 (4.784 ± 0.046) | 154.5 (8.320 ± 0.321) | 221.1 (3.940 ± 0.049) | 188.0 (7.611 ± 0.435) |
| bending-angle only 6/6/0/4, sub-area | 35.1 (1.317 ± 0.009) | 23.3 (1.794 ± 0.034) | 49.2 (1.217 ± 0.009) | 31.1 (1.673 ± 0.059) | 65.2 (1.162 ± 0.011) | 38.0 (1.536 ± 0.069) |
| bending-angle only 6/6/0/4, whole sensor | 66.1 (2.481 ± 0.019) | 48.7 (3.751 ± 0.095) | 84.3 (2.085 ± 0.021) | 63.3 (3.410 ± 0.154) | 105.7 (1.884 ± 0.021) | 85.0 (3.443 ± 0.196) |
| bending-angle only, float (F/F/0/F) | 27.3 (1.026 ± 0.004) | 13.8 (1.065 ± 0.016) | 41.8 (1.033 ± 0.005) | 18.9 (1.018 ± 0.025) | 58.2 (1.038 ± 0.007) | 26.9 (1.090 ± 0.034) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 43.8 (1.000 ± 0.000) | 26.7 (1.000 ± 0.000) | 99.6 (1.000 ± 0.000) | 44.3 (1.000 ± 0.000) | 247.0 (1.000 ± 0.000) | 110.9 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 44.0 (1.004 ± 0.002) | 27.0 (1.010 ± 0.009) | 100.7 (1.011 ± 0.004) | 44.5 (1.004 ± 0.018) | 249.8 (1.011 ± 0.004) | 109.0 (0.983 ± 0.022) |
| unquantized, no cluster limit, new angle table | 44.0 (1.003 ± 0.001) | 26.9 (1.005 ± 0.005) | 99.2 (0.996 ± 0.003) | 42.8 (0.966 ± 0.014) | 247.9 (1.003 ± 0.005) | 113.9 (1.027 ± 0.022) |
| network, float | 44.6 (1.017 ± 0.003) | 27.4 (1.026 ± 0.011) | 102.0 (1.024 ± 0.005) | 46.1 (1.040 ± 0.028) | 252.5 (1.022 ± 0.007) | 117.8 (1.062 ± 0.035) |
| 4/4/4/4, sub-area | 74.6 (1.702 ± 0.012) | 60.3 (2.255 ± 0.059) | 134.1 (1.347 ± 0.014) | 85.9 (1.940 ± 0.079) | 291.5 (1.180 ± 0.013) | 162.6 (1.465 ± 0.068) |
| 4/4/4/4, whole sensor | 183.7 (4.190 ± 0.032) | 161.7 (6.047 ± 0.164) | 280.4 (2.815 ± 0.034) | 202.0 (4.561 ± 0.208) | 478.6 (1.937 ± 0.026) | 340.8 (3.072 ± 0.169) |
| bending-angle only 6/6/0/4, sub-area | 47.9 (1.093 ± 0.006) | 30.7 (1.147 ± 0.022) | 104.3 (1.047 ± 0.008) | 51.7 (1.168 ± 0.042) | 256.3 (1.037 ± 0.008) | 120.9 (1.090 ± 0.040) |
| bending-angle only 6/6/0/4, whole sensor | 74.8 (1.706 ± 0.011) | 60.3 (2.255 ± 0.058) | 135.1 (1.357 ± 0.014) | 85.9 (1.938 ± 0.078) | 293.7 (1.189 ± 0.012) | 163.3 (1.472 ± 0.070) |
| bending-angle only, float (F/F/0/F) | 44.7 (1.019 ± 0.003) | 27.5 (1.027 ± 0.011) | 102.2 (1.027 ± 0.006) | 45.7 (1.032 ± 0.025) | 252.9 (1.024 ± 0.007) | 117.2 (1.057 ± 0.033) |

Flags:

- AAAA: unquantized, no cluster limit: d0 pull RMS 1.18 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, size-blind: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, size-blind: z0 pull RMS 1.23 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, new angle table: d0 pull RMS 1.18 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, new angle table: z0 better than 'unquantized, no cluster limit' by more than 2 sd in prompt, |eta| 1.1-1.8, pT >= 5 GeV (ratio 0.966 [0.961, 0.991])
- AAAA: unquantized, no cluster limit, new angle table: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: network, float: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: network, float: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: 4/4/4/4, sub-area: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: 4/4/4/4, whole sensor: d0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: 4/4/4/4, whole sensor: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, sub-area: d0 pull RMS 1.19 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAA: bending-angle only, float (F/F/0/F): d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: bending-angle only, float (F/F/0/F): z0 pull RMS 1.23 outside 1 ± 0.15
