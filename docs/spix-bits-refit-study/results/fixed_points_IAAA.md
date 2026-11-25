### IAAA: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 81.0 ± 0.5 | 183.1 ± 1.5 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.992 [0.989, 0.995] | 1.000 [0.996, 1.004] | 0.9967 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 81.6 ± 0.5 | 184.0 ± 1.5 | 1.007 [1.005, 1.008] | 1.005 [1.002, 1.006] | 0.998 [0.996, 1.001] | 1.004 [1.001, 1.007] | 0.9967 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 81.5 ± 0.5 | 183.9 ± 1.5 | 1.006 [1.004, 1.008] | 1.004 [1.002, 1.006] | 0.998 [0.995, 1.001] | 1.004 [1.000, 1.008] | 0.9967 |
| network, float | F/F/F/F | 81.7 ± 0.5 | 183.2 ± 1.6 | 1.008 [1.005, 1.011] | 1.000 [0.996, 1.004] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9966 |
| 4/4/4/4, sub-area | 4/4/4/4 | 128.8 ± 0.6 | 227.7 ± 1.5 | 1.589 [1.580, 1.597] | 1.244 [1.236, 1.251] | 1.576 [1.568, 1.585] | 1.243 [1.236, 1.251] | 0.9969 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 253.3 ± 1.0 | 399.9 ± 2.6 | 3.125 [3.105, 3.143] | 2.184 [2.166, 2.198] | 3.100 [3.079, 3.118] | 2.183 [2.166, 2.198] | 0.9981 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 89.4 ± 0.4 | 187.4 ± 1.6 | 1.103 [1.098, 1.108] | 1.023 [1.019, 1.028] | 1.095 [1.090, 1.099] | 1.023 [1.019, 1.028] | 0.9967 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 129.4 ± 0.6 | 229.5 ± 1.7 | 1.596 [1.588, 1.605] | 1.253 [1.246, 1.261] | 1.583 [1.575, 1.592] | 1.252 [1.245, 1.261] | 0.9969 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 81.8 ± 0.4 | 184.2 ± 1.5 | 1.010 [1.007, 1.012] | 1.006 [1.002, 1.009] | 1.001 [1.000, 1.003] | 1.005 [1.003, 1.008] | 0.9967 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9460 ± 0.0010 | 1.000 | 0.92 / 0.96 / 0.98 / 1.00 | 1.11 | 1.19 |
| unquantized, no cluster limit, size-blind | 1.009 [1.007, 1.011] | 0.998 [0.996, 0.998] | 1.003 [1.001, 1.005] | 1.002 [1.000, 1.002] | 0.9451 ± 0.0010 | 0.985 | 0.93 / 0.95 / 0.98 / 1.00 | 1.14 | 1.19 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.001] | 1.005 [1.004, 1.007] | 1.000 [1.000, 1.000] | 1.004 [1.002, 1.006] | 0.9428 ± 0.0010 | 0.894 | 0.92 / 0.96 / 1.02 / 1.00 | 1.12 | 1.19 |
| network, float | 1.009 [1.007, 1.011] | 0.999 [0.997, 1.001] | 1.003 [1.001, 1.005] | 0.997 [0.994, 1.000] | 0.9427 ± 0.0010 | 0.806 | 0.93 / 0.96 / 1.06 / 0.99 | 1.14 | 1.19 |
| 4/4/4/4, sub-area | 1.588 [1.580, 1.597] | 1.001 [0.998, 1.003] | 1.257 [1.250, 1.265] | 0.990 [0.986, 0.993] | 0.9513 ± 0.0010 | 0.790 | 0.96 / 0.97 / 1.06 / 0.98 | 1.08 | 1.15 |
| 4/4/4/4, whole sensor | 3.054 [3.035, 3.073] | 1.023 [1.021, 1.025] | 2.145 [2.129, 2.159] | 1.018 [1.015, 1.021] | 0.9454 ± 0.0010 | 0.749 | 0.98 / 0.98 / 1.05 / 0.98 | 1.12 | 1.12 |
| bending-angle only 6/6/0/4, sub-area | 1.108 [1.103, 1.111] | 0.996 [0.994, 0.999] | 1.024 [1.021, 1.028] | 0.999 [0.996, 1.002] | 0.9439 ± 0.0010 | 0.803 | 0.94 / 0.96 / 1.05 / not used | 1.12 | 1.18 |
| bending-angle only 6/6/0/4, whole sensor | 1.589 [1.580, 1.597] | 1.005 [1.002, 1.007] | 1.258 [1.250, 1.266] | 0.996 [0.993, 1.000] | 0.9482 ± 0.0010 | 0.789 | 0.95 / 0.96 / 1.05 / not used | 1.09 | 1.15 |
| bending-angle only, float (F/F/0/F) | 1.009 [1.007, 1.011] | 1.001 [0.998, 1.003] | 1.003 [1.001, 1.005] | 1.002 [1.000, 1.006] | 0.9406 ± 0.0010 | 0.810 | 0.93 / 0.95 / 1.06 / not used | 1.14 | 1.19 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 58.2 (1.000 ± 0.000) | 26.5 (1.000 ± 0.000) | 99.2 (1.000 ± 0.000) | 42.8 (1.000 ± 0.000) | 140.4 (1.000 ± 0.000) | 72.1 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 58.3 (1.001 ± 0.002) | 25.7 (0.971 ± 0.017) | 99.8 (1.006 ± 0.003) | 42.6 (0.996 ± 0.014) | 141.9 (1.010 ± 0.003) | 73.5 (1.019 ± 0.022) |
| unquantized, no cluster limit, new angle table | 58.4 (1.003 ± 0.001) | 26.5 (1.000 ± 0.005) | 99.6 (1.004 ± 0.003) | 42.9 (1.004 ± 0.010) | 142.3 (1.013 ± 0.004) | 73.2 (1.016 ± 0.023) |
| network, float | 58.3 (1.002 ± 0.003) | 25.9 (0.977 ± 0.017) | 100.5 (1.013 ± 0.005) | 42.2 (0.987 ± 0.019) | 142.4 (1.014 ± 0.006) | 74.1 (1.028 ± 0.035) |
| 4/4/4/4, sub-area | 102.8 (1.765 ± 0.011) | 63.8 (2.411 ± 0.068) | 146.1 (1.473 ± 0.015) | 87.7 (2.051 ± 0.074) | 204.5 (1.456 ± 0.015) | 136.6 (1.894 ± 0.101) |
| 4/4/4/4, whole sensor | 212.4 (3.646 ± 0.026) | 144.3 (5.449 ± 0.164) | 288.0 (2.903 ± 0.030) | 199.2 (4.659 ± 0.186) | 343.2 (2.444 ± 0.029) | 247.8 (3.436 ± 0.185) |
| bending-angle only 6/6/0/4, sub-area | 66.1 (1.135 ± 0.006) | 36.0 (1.360 ± 0.035) | 106.8 (1.077 ± 0.008) | 53.4 (1.249 ± 0.040) | 152.8 (1.088 ± 0.010) | 85.1 (1.180 ± 0.063) |
| bending-angle only 6/6/0/4, whole sensor | 103.1 (1.770 ± 0.011) | 63.7 (2.405 ± 0.068) | 147.4 (1.486 ± 0.015) | 87.6 (2.049 ± 0.073) | 204.8 (1.458 ± 0.015) | 133.1 (1.845 ± 0.098) |
| bending-angle only, float (F/F/0/F) | 58.4 (1.002 ± 0.003) | 25.8 (0.973 ± 0.017) | 101.4 (1.022 ± 0.005) | 42.6 (0.997 ± 0.018) | 142.3 (1.013 ± 0.006) | 73.4 (1.017 ± 0.033) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 80.7 (1.000 ± 0.000) | 42.7 (1.000 ± 0.000) | 236.4 (1.000 ± 0.000) | 102.6 (1.000 ± 0.000) | 579.3 (1.000 ± 0.000) | 281.9 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 80.9 (1.002 ± 0.002) | 42.8 (1.000 ± 0.009) | 235.9 (0.998 ± 0.002) | 103.3 (1.007 ± 0.014) | 582.4 (1.005 ± 0.004) | 289.2 (1.026 ± 0.017) |
| unquantized, no cluster limit, new angle table | 81.0 (1.003 ± 0.001) | 42.6 (0.998 ± 0.004) | 237.2 (1.003 ± 0.003) | 102.5 (1.000 ± 0.014) | 583.5 (1.007 ± 0.005) | 284.2 (1.008 ± 0.024) |
| network, float | 80.9 (1.002 ± 0.002) | 43.3 (1.013 ± 0.011) | 234.4 (0.991 ± 0.005) | 101.7 (0.991 ± 0.019) | 581.7 (1.004 ± 0.006) | 295.1 (1.047 ± 0.031) |
| 4/4/4/4, sub-area | 119.7 (1.483 ± 0.009) | 91.3 (2.136 ± 0.053) | 274.9 (1.163 ± 0.011) | 155.0 (1.511 ± 0.058) | 756.5 (1.306 ± 0.014) | 417.7 (1.482 ± 0.065) |
| 4/4/4/4, whole sensor | 243.3 (3.015 ± 0.023) | 202.0 (4.727 ± 0.130) | 447.1 (1.891 ± 0.022) | 322.6 (3.145 ± 0.142) | 1224.2 (2.113 ± 0.026) | 796.4 (2.826 ± 0.133) |
| bending-angle only 6/6/0/4, sub-area | 84.4 (1.046 ± 0.005) | 49.2 (1.150 ± 0.023) | 240.9 (1.019 ± 0.007) | 107.2 (1.045 ± 0.026) | 597.0 (1.031 ± 0.007) | 314.5 (1.116 ± 0.036) |
| bending-angle only 6/6/0/4, whole sensor | 119.8 (1.484 ± 0.010) | 91.4 (2.138 ± 0.052) | 278.2 (1.177 ± 0.011) | 156.8 (1.529 ± 0.058) | 764.0 (1.319 ± 0.014) | 427.3 (1.516 ± 0.066) |
| bending-angle only, float (F/F/0/F) | 80.8 (1.002 ± 0.002) | 43.3 (1.013 ± 0.010) | 238.3 (1.008 ± 0.005) | 104.4 (1.018 ± 0.022) | 582.6 (1.006 ± 0.006) | 298.3 (1.058 ± 0.032) |

Flags:

- IAAA: unquantized, no cluster limit: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: unquantized, no cluster limit, size-blind: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: unquantized, no cluster limit, new angle table: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: network, float: z0 pull RMS 1.19 outside 1 ± 0.15
- IAAA: 4/4/4/4, sub-area: z0 pull RMS 1.15 outside 1 ± 0.15
- IAAA: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.18 outside 1 ± 0.15
- IAAA: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.15 outside 1 ± 0.15
- IAAA: bending-angle only, float (F/F/0/F): z0 pull RMS 1.19 outside 1 ± 0.15
