### AAAA: fixed points, prompt tracks (n = 73,135 of 84,148 in the population; 500 events)

Widths: 68 % of |delivered − true| about zero, µm, ± bootstrap sd. Ratios with 68 % paired bootstrap bands. x = along the 50 µm pitch (z in the barrel, drives z0); y = along the 12.5 µm pitch (r-φ, drives d0); β = bending angle.

| quantization scenario | x/y/α/β bits | d0 [µm] | z0 [µm] | d0 ÷ unquantized, no cluster limit | z0 ÷ unquantized, no cluster limit | d0 ÷ network, float | z0 ÷ network, float | refit fraction |
|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | F/F/F/F | 34.6 ± 0.2 | 82.2 ± 0.7 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.976 [0.974, 0.979] | 0.983 [0.980, 0.986] | 0.9997 |
| unquantized, no cluster limit, size-blind | F/F/F/F | 35.1 ± 0.2 | 82.7 ± 0.7 | 1.013 [1.011, 1.015] | 1.006 [1.005, 1.009] | 0.989 [0.988, 0.991] | 0.990 [0.987, 0.993] | 0.9997 |
| unquantized, no cluster limit, new angle table | F/F/F/F | 34.6 ± 0.2 | 82.3 ± 0.7 | 1.001 [0.999, 1.002] | 1.001 [0.999, 1.003] | 0.977 [0.975, 0.980] | 0.984 [0.981, 0.987] | 0.9997 |
| network, float | F/F/F/F | 35.5 ± 0.2 | 83.6 ± 0.7 | 1.024 [1.021, 1.026] | 1.017 [1.014, 1.021] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9996 |
| 4/4/4/4, sub-area | 4/4/4/4 | 76.6 ± 0.3 | 116.5 ± 0.7 | 2.212 [2.200, 2.224] | 1.417 [1.408, 1.427] | 2.160 [2.150, 2.172] | 1.394 [1.383, 1.404] | 0.9997 |
| 4/4/4/4, whole sensor | 4/4/4/4 | 181.4 ± 0.7 | 250.3 ± 1.2 | 5.242 [5.211, 5.273] | 3.045 [3.022, 3.069] | 5.118 [5.093, 5.150] | 2.994 [2.969, 3.019] | 0.9999 |
| bending-angle only 6/6/0/4, sub-area | 6/6/0/4 | 43.2 ± 0.2 | 86.7 ± 0.7 | 1.248 [1.242, 1.253] | 1.054 [1.049, 1.060] | 1.218 [1.214, 1.224] | 1.036 [1.031, 1.042] | 0.9997 |
| bending-angle only 6/6/0/4, whole sensor | 6/6/0/4 | 77.1 ± 0.3 | 117.6 ± 0.7 | 2.229 [2.217, 2.241] | 1.430 [1.420, 1.439] | 2.176 [2.166, 2.188] | 1.406 [1.395, 1.416] | 0.9997 |
| bending-angle only, float (F/F/0/F) | F/F/0/F | 35.5 ± 0.2 | 84.1 ± 0.8 | 1.025 [1.022, 1.027] | 1.022 [1.019, 1.025] | 1.000 [0.999, 1.002] | 1.005 [1.003, 1.007] | 0.9997 |
| outer tracker only (no refit: the five-parameter track fed into the refit) | – | 587.6 ± 3.8 | 2183.2 ± 12.2 | – | – | – | – | – |

Outer-tracker track alone, same prompt tracks and definitions (corrected 2026-11-17: its d0 is a measurement, the track is a five-parameter fit): prompt share with |d0 − truth| > 100 µm 0.8443 ± 0.0014; d0 pull RMS 1.62, z0 pull RMS 1.32 (within ±5; shares beyond 5: 0.023, 0.019; median σ(d0) 351 µm, σ(z0) 1626 µm); b/c daughters against prompt, area under the curve: by |d0| 0.450 ± 0.006, by |d0|/σ(d0) 0.624 ± 0.006 (true |d0| < 200 µm: 0.364 ± 0.007, 0.550 ± 0.007). d0 residual = track minus particle, the two in the same sign convention (checked on the 1,872 tracks with |true d0| > 3 mm: correlation +0.75, same sign for 93 %).

Why it moved, and honesty of the errors. Precision effect = the quantization scenario's measurements and errors on the clusters "unquantized, no cluster limit" accepted, ÷ "unquantized, no cluster limit". Hit-choice effect = free-running ÷ that (in quantization scenarios with the cap of three clusters per sub-area it includes the cap). Attachment = share of prompt tracks with a crossing cluster on their innermost visited surface that accepted it. Pull RMS within ±5; hit pulls are the innovation pulls of accepted crossing clusters, all surfaces.

| quantization scenario | d0 precision | d0 hit choice | z0 precision | z0 hit choice | correct cluster attached, innermost | same clusters as unquantized, no cluster limit | hit pull RMS y / x / β / α | d0 pull RMS | z0 pull RMS |
|---|---|---|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.9266 ± 0.0011 | 1.000 | 0.93 / 0.97 / 0.99 / 1.00 | 1.18 | 1.22 |
| unquantized, no cluster limit, size-blind | 1.017 [1.015, 1.019] | 0.996 [0.995, 0.997] | 1.007 [1.006, 1.010] | 0.999 [0.998, 1.000] | 0.9250 ± 0.0011 | 0.962 | 0.94 / 0.97 / 0.99 / 1.00 | 1.22 | 1.23 |
| unquantized, no cluster limit, new angle table | 1.000 [1.000, 1.000] | 1.001 [0.999, 1.002] | 1.000 [1.000, 1.000] | 1.001 [0.999, 1.003] | 0.9247 ± 0.0011 | 0.849 | 0.93 / 0.97 / 1.02 / 1.00 | 1.18 | 1.22 |
| network, float | 1.017 [1.015, 1.019] | 1.007 [1.005, 1.009] | 1.007 [1.006, 1.010] | 1.009 [1.006, 1.012] | 0.9113 ± 0.0012 | 0.715 | 0.94 / 0.97 / 1.05 / 0.99 | 1.22 | 1.23 |
| 4/4/4/4, sub-area | 2.214 [2.203, 2.227] | 0.999 [0.997, 1.001] | 1.425 [1.415, 1.435] | 0.995 [0.992, 0.997] | 0.9303 ± 0.0011 | 0.676 | 0.96 / 0.98 / 1.05 / 0.99 | 1.12 | 1.16 |
| 4/4/4/4, whole sensor | 5.085 [5.055, 5.114] | 1.031 [1.028, 1.033] | 2.958 [2.937, 2.984] | 1.029 [1.026, 1.032] | 0.9198 ± 0.0012 | 0.615 | 0.98 / 0.99 / 1.04 / 0.98 | 1.16 | 1.15 |
| bending-angle only 6/6/0/4, sub-area | 1.241 [1.235, 1.245] | 1.006 [1.004, 1.008] | 1.051 [1.047, 1.057] | 1.002 [1.000, 1.005] | 0.9164 ± 0.0012 | 0.704 | 0.95 / 0.97 / 1.04 / not used | 1.19 | 1.21 |
| bending-angle only 6/6/0/4, whole sensor | 2.214 [2.202, 2.226] | 1.007 [1.005, 1.009] | 1.425 [1.416, 1.435] | 1.003 [1.000, 1.006] | 0.9252 ± 0.0011 | 0.672 | 0.96 / 0.98 / 1.05 / not used | 1.13 | 1.17 |
| bending-angle only, float (F/F/0/F) | 1.017 [1.015, 1.019] | 1.007 [1.005, 1.009] | 1.007 [1.006, 1.010] | 1.015 [1.011, 1.017] | 0.9102 ± 0.0012 | 0.721 | 0.94 / 0.97 / 1.05 / not used | 1.22 | 1.23 |

By cell (six prompt cells; counts 31,437, 3,211, 19,682, 1,585, 16,225, 995): width in µm and, in brackets, ratio to "unquantized, no cluster limit".

| d0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 26.7 (1.000 ± 0.000) | 13.0 (1.000 ± 0.000) | 40.4 (1.000 ± 0.000) | 18.6 (1.000 ± 0.000) | 56.1 (1.000 ± 0.000) | 24.7 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 26.8 (1.005 ± 0.003) | 13.2 (1.015 ± 0.014) | 41.2 (1.019 ± 0.004) | 18.8 (1.010 ± 0.020) | 57.3 (1.020 ± 0.005) | 25.5 (1.031 ± 0.021) |
| unquantized, no cluster limit, new angle table | 26.7 (1.001 ± 0.001) | 12.9 (0.996 ± 0.004) | 40.3 (0.997 ± 0.002) | 18.3 (0.986 ± 0.010) | 56.5 (1.006 ± 0.004) | 24.8 (1.006 ± 0.021) |
| network, float | 27.3 (1.022 ± 0.004) | 13.6 (1.047 ± 0.016) | 41.3 (1.020 ± 0.005) | 18.8 (1.014 ± 0.025) | 57.6 (1.026 ± 0.007) | 26.5 (1.072 ± 0.036) |
| 4/4/4/4, sub-area | 65.7 (2.465 ± 0.018) | 48.3 (3.721 ± 0.095) | 83.2 (2.057 ± 0.020) | 61.9 (3.335 ± 0.145) | 103.7 (1.847 ± 0.020) | 85.8 (3.475 ± 0.179) |
| 4/4/4/4, whole sensor | 164.2 (6.161 ± 0.053) | 126.6 (9.755 ± 0.236) | 192.5 (4.759 ± 0.045) | 154.7 (8.328 ± 0.314) | 220.3 (3.926 ± 0.047) | 186.9 (7.565 ± 0.432) |
| bending-angle only 6/6/0/4, sub-area | 35.0 (1.312 ± 0.009) | 23.3 (1.797 ± 0.035) | 48.8 (1.207 ± 0.009) | 30.8 (1.656 ± 0.059) | 65.0 (1.157 ± 0.010) | 37.6 (1.522 ± 0.066) |
| bending-angle only 6/6/0/4, whole sensor | 65.9 (2.474 ± 0.018) | 48.9 (3.772 ± 0.097) | 83.8 (2.072 ± 0.020) | 62.4 (3.359 ± 0.148) | 105.3 (1.876 ± 0.021) | 84.2 (3.408 ± 0.190) |
| bending-angle only, float (F/F/0/F) | 27.3 (1.022 ± 0.004) | 13.7 (1.057 ± 0.016) | 41.4 (1.024 ± 0.005) | 18.7 (1.010 ± 0.024) | 57.9 (1.031 ± 0.006) | 26.5 (1.072 ± 0.034) |

| z0 [µm] | |eta| 0-1.1, pT 2-5 GeV | |eta| 0-1.1, pT >= 5 GeV | |eta| 1.1-1.8, pT 2-5 GeV | |eta| 1.1-1.8, pT >= 5 GeV | |eta| 1.8-2.4, pT 2-5 GeV | |eta| 1.8-2.4, pT >= 5 GeV |
|---|---|---|---|---|---|---|
| unquantized, no cluster limit | 43.8 (1.000 ± 0.000) | 26.7 (1.000 ± 0.000) | 99.6 (1.000 ± 0.000) | 44.3 (1.000 ± 0.000) | 247.0 (1.000 ± 0.000) | 110.9 (1.000 ± 0.000) |
| unquantized, no cluster limit, size-blind | 44.0 (1.004 ± 0.002) | 27.0 (1.010 ± 0.009) | 100.7 (1.011 ± 0.004) | 44.5 (1.004 ± 0.018) | 249.8 (1.011 ± 0.004) | 109.0 (0.983 ± 0.022) |
| unquantized, no cluster limit, new angle table | 44.0 (1.003 ± 0.001) | 26.9 (1.005 ± 0.005) | 99.2 (0.996 ± 0.003) | 42.8 (0.966 ± 0.014) | 247.9 (1.003 ± 0.005) | 113.9 (1.027 ± 0.022) |
| network, float | 44.4 (1.014 ± 0.003) | 27.4 (1.024 ± 0.011) | 101.4 (1.018 ± 0.005) | 45.6 (1.030 ± 0.027) | 250.8 (1.015 ± 0.006) | 116.4 (1.050 ± 0.032) |
| 4/4/4/4, sub-area | 74.4 (1.696 ± 0.011) | 60.7 (2.271 ± 0.058) | 133.4 (1.339 ± 0.014) | 84.8 (1.915 ± 0.075) | 289.3 (1.171 ± 0.013) | 157.1 (1.417 ± 0.066) |
| 4/4/4/4, whole sensor | 182.6 (4.163 ± 0.032) | 159.2 (5.955 ± 0.162) | 278.2 (2.793 ± 0.034) | 203.2 (4.587 ± 0.209) | 475.9 (1.926 ± 0.026) | 338.0 (3.047 ± 0.170) |
| bending-angle only 6/6/0/4, sub-area | 47.7 (1.088 ± 0.006) | 30.7 (1.149 ± 0.023) | 103.8 (1.042 ± 0.008) | 51.1 (1.154 ± 0.039) | 255.1 (1.032 ± 0.008) | 119.3 (1.075 ± 0.038) |
| bending-angle only 6/6/0/4, whole sensor | 74.6 (1.701 ± 0.011) | 60.7 (2.271 ± 0.057) | 134.4 (1.349 ± 0.014) | 84.9 (1.916 ± 0.075) | 291.4 (1.180 ± 0.012) | 157.1 (1.416 ± 0.069) |
| bending-angle only, float (F/F/0/F) | 44.5 (1.016 ± 0.003) | 27.4 (1.025 ± 0.011) | 101.7 (1.021 ± 0.005) | 45.1 (1.017 ± 0.024) | 250.9 (1.016 ± 0.007) | 116.0 (1.046 ± 0.031) |

Flags:

- AAAA: unquantized, no cluster limit: d0 pull RMS 1.18 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, size-blind: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, size-blind: z0 pull RMS 1.23 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, new angle table: d0 pull RMS 1.18 outside 1 ± 0.15
- AAAA: unquantized, no cluster limit, new angle table: z0 better than 'unquantized, no cluster limit' by more than 2 sd in prompt, |eta| 1.1-1.8, pT >= 5 GeV (ratio 0.966 [0.961, 0.991])
- AAAA: unquantized, no cluster limit, new angle table: z0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: network, float: d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: network, float: z0 pull RMS 1.23 outside 1 ± 0.15
- AAAA: 4/4/4/4, sub-area: z0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: 4/4/4/4, whole sensor: d0 pull RMS 1.16 outside 1 ± 0.15
- AAAA: 4/4/4/4, whole sensor: z0 pull RMS 1.15 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, sub-area: d0 pull RMS 1.19 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, sub-area: z0 pull RMS 1.21 outside 1 ± 0.15
- AAAA: bending-angle only 6/6/0/4, whole sensor: z0 pull RMS 1.17 outside 1 ± 0.15
- AAAA: bending-angle only, float (F/F/0/F): d0 pull RMS 1.22 outside 1 ± 0.15
- AAAA: bending-angle only, float (F/F/0/F): z0 pull RMS 1.23 outside 1 ± 0.15
