# Summary: network_OT per target, size and format (verdicts: worse / better beyond 2 paired errors)

Track rate: {'nonant_events': 5400, 'mean': 20.69185185185185, 'median': 20.0, 'q99': 42.0, 'q999': 54.40399999999863, 'max': 62}; copies per Apollo: 1

| network | stage | test TTbar | H→ττ | validation |
|---|---|---|---|---|
| net_low_s1500_dist0.5_OT | float | pass | pass | pass |
| net_low_s1500_dist0.5_OT | qat8 | pass | pass | pass |
| net_low_s1500_dist0.5_OT | qat6 | worse: start radius | pass | pass |
| net_low_s3000_dist0.5_OT | float | pass | pass | pass |
| net_low_s3000_dist0.5_OT | qat8 | pass | pass | pass |
| net_low_s3000_dist0.5_OT | qat6 | pass | pass | pass |
| net_low_s6000_dist0.5_OT | float | pass | pass | pass |
| net_low_s6000_dist0.5_OT | qat8 | pass | pass | pass |
| net_low_s6000_dist0.5_OT | qat6 | pass | pass | pass |
| net_low_s1500_dist0_OT | float | worse: start radius | pass | pass |
| net_low_s1500_dist0_OT | qat8 | worse: start radius | worse: start radius | pass |
| net_low_s1500_dist0_OT | qat6 | worse: start radius | worse: start radius | worse: start radius |
| net_low_s1500_dist0.5_flat_OT | float | pass | pass | pass |
| net_low_s1500_dist0.5_flat_OT | qat8 | pass | pass | pass |
| net_low_s1500_dist0.5_flat_OT | qat6 | worse: start radius | pass | worse: start radius |
| net_next_s1500_dist0.5_OT | float | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s1500_dist0.5_OT | qat8 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s1500_dist0.5_OT | qat6 | worse: z0 width, start radius | worse: z0 width | worse: z0 width |
| net_next_s3000_dist0.5_OT | float | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s3000_dist0.5_OT | qat8 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s3000_dist0.5_OT | qat6 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s6000_dist0.5_OT | float | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s6000_dist0.5_OT | qat8 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s6000_dist0.5_OT | qat6 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s1500_dist0.5_flat_OT | float | worse: z0 width | not stored | not stored |
| net_next_s1500_dist0.5_flat_OT | qat8 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_next_s1500_dist0.5_flat_OT | qat6 | worse: z0 width | not stored | not stored |
| net_ideal_s1500_dist0.5_OT | float | worse: z0 width, start radius | worse: z0 width | worse: z0 width |
| net_ideal_s1500_dist0.5_OT | qat8 | worse: z0 width, start radius | worse: z0 width | worse: z0 width |
| net_ideal_s1500_dist0.5_OT | qat6 | worse: z0 width, start radius | worse: z0 width, start radius | worse: z0 width, start radius |
| net_ideal_s3000_dist0.5_OT | float | pass | worse: z0 width | worse: z0 width |
| net_ideal_s3000_dist0.5_OT | qat8 | pass | worse: z0 width | worse: z0 width |
| net_ideal_s3000_dist0.5_OT | qat6 | pass | worse: z0 width | worse: z0 width |
| net_ideal_s6000_dist0.5_OT | float | pass | not stored | not stored |
| net_ideal_s6000_dist0.5_OT | qat8 | pass | worse: z0 width | pass |
| net_ideal_s6000_dist0.5_OT | qat6 | worse: z0 width | not stored | not stored |
| net_stretch_s1500_dist0.5_OT | float | worse: z0 width, tanL width, start radius | not stored | not stored |
| net_stretch_s1500_dist0.5_OT | qat8 | worse: z0 width, tanL width, start radius | worse: z0 width | worse: z0 width |
| net_stretch_s1500_dist0.5_OT | qat6 | worse: z0 width, tanL width, start radius | not stored | not stored |
| net_stretch_s3000_dist0.5_OT | float | worse: z0 width | not stored | not stored |
| net_stretch_s3000_dist0.5_OT | qat8 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_stretch_s3000_dist0.5_OT | qat6 | worse: z0 width, start radius | not stored | not stored |
| net_stretch_s6000_dist0.5_OT | float | worse: z0 width | not stored | not stored |
| net_stretch_s6000_dist0.5_OT | qat8 | worse: z0 width | worse: z0 width | worse: z0 width |
| net_stretch_s6000_dist0.5_OT | qat6 | worse: z0 width | not stored | not stored |

## Head numbers on test (TTbar 9, 10)

| network | stage | widths: network − trees (nats) | start: gain over trees | corrections: core change (prompt / b/c / displaced) |
|---|---|---|---|---|
| net_low_s1500_dist0.5_OT | float | d0 +0.0233 ± 0.0020 * | -0.0005 ± 0.0004 | d0 -194.3±4.0 / -23.8±12.5 / -74.4±21.0 |
| net_low_s1500_dist0.5_OT | qat8 | d0 +0.0224 ± 0.0019 * | -0.0006 ± 0.0004 | d0 -198.2±3.9 / -23.8±12.3 / -73.8±21.6 |
| net_low_s1500_dist0.5_OT | qat6 | d0 +0.0026 ± 0.0032 | -0.0020 ± 0.0005 * | d0 -196.6±4.0 / -20.6±12.3 / -76.7±21.3 |
| net_low_s3000_dist0.5_OT | float | d0 +0.0377 ± 0.0015 * | +0.0004 ± 0.0004 | d0 -212.3±4.1 / -27.3±12.0 / -64.6±22.0 |
| net_low_s3000_dist0.5_OT | qat8 | d0 +0.0355 ± 0.0014 * | +0.0003 ± 0.0004 | d0 -216.0±4.0 / -27.2±11.6 / -54.0±22.8 |
| net_low_s3000_dist0.5_OT | qat6 | d0 +0.0169 ± 0.0027 * | -0.0009 ± 0.0005 | d0 -212.9±4.0 / -25.0±11.4 / -62.6±23.4 |
| net_low_s6000_dist0.5_OT | float | d0 +0.0480 ± 0.0018 * | +0.0019 ± 0.0004 * | d0 -232.1±4.0 / -31.6±12.3 / -44.0±25.7 |
| net_low_s6000_dist0.5_OT | qat8 | d0 +0.0458 ± 0.0019 * | +0.0015 ± 0.0004 * | d0 -239.0±4.2 / -28.0±13.6 / -46.9±25.2 |
| net_low_s6000_dist0.5_OT | qat6 | d0 +0.0297 ± 0.0021 * | +0.0008 ± 0.0004 | d0 -234.7±4.0 / -30.0±14.1 / -51.9±25.7 |
| net_low_s1500_dist0_OT | float | d0 +0.0454 ± 0.0029 * | -0.0020 ± 0.0005 * | d0 -193.3±4.0 / -28.6±12.9 / -84.3±22.1 |
| net_low_s1500_dist0_OT | qat8 | d0 +0.0440 ± 0.0030 * | -0.0022 ± 0.0005 * | d0 -195.3±4.0 / -28.4±12.9 / -82.1±21.8 |
| net_low_s1500_dist0_OT | qat6 | d0 +0.0277 ± 0.0035 * | -0.0031 ± 0.0006 * | d0 -195.0±3.9 / -29.5±12.0 / -82.7±22.5 |
| net_low_s1500_dist0.5_flat_OT | float | d0 +0.0235 ± 0.0014 * | -0.0003 ± 0.0004 | d0 -102.2±2.9 / -24.0±8.8 / -88.9±15.2 |
| net_low_s1500_dist0.5_flat_OT | qat8 | d0 +0.0204 ± 0.0016 * | -0.0006 ± 0.0004 | d0 -110.3±3.1 / -26.3±8.6 / -89.7±16.5 |
| net_low_s1500_dist0.5_flat_OT | qat6 | d0 +0.0020 ± 0.0025 | -0.0018 ± 0.0004 * | d0 -110.1±3.1 / -25.2±8.6 / -89.2±16.2 |
| net_next_s1500_dist0.5_OT | float | d0 +0.0143 ± 0.0043 *; z0 -0.0286 ± 0.0049 * | -0.0002 ± 0.0004 | d0 -186.0±4.0 / -17.3±13.9 / -83.0±21.1; z0 -0.4±1.0 / +0.7±1.0 / +1.0±1.7 |
| net_next_s1500_dist0.5_OT | qat8 | d0 +0.0135 ± 0.0047 *; z0 -0.0309 ± 0.0051 * | -0.0004 ± 0.0004 | d0 -187.7±4.0 / -21.5±13.8 / -81.1±21.3; z0 -0.4±1.0 / +0.6±0.9 / +1.0±1.6 |
| net_next_s1500_dist0.5_OT | qat6 | d0 +0.0005 ± 0.0079; z0 -0.0416 ± 0.0050 * | -0.0013 ± 0.0004 * | d0 -186.5±4.0 / -23.5±12.7 / -77.3±20.8; z0 +0.1±0.7 / +0.1±0.6 / +1.0±1.1 |
| net_next_s3000_dist0.5_OT | float | d0 +0.0395 ± 0.0016 *; z0 -0.0209 ± 0.0045 * | +0.0012 ± 0.0004 * | d0 -194.1±4.0 / -35.1±12.9 / -80.1±21.1; z0 +0.1±0.4 / -0.9±0.4 / -0.3±1.0 |
| net_next_s3000_dist0.5_OT | qat8 | d0 +0.0383 ± 0.0020 *; z0 -0.0213 ± 0.0046 * | +0.0012 ± 0.0004 * | d0 -200.3±4.1 / -34.3±12.4 / -70.8±21.6; z0 +0.1±0.5 / -1.0±0.4 / -0.5±1.0 |
| net_next_s3000_dist0.5_OT | qat6 | d0 +0.0184 ± 0.0052 *; z0 -0.0273 ± 0.0050 * | +0.0006 ± 0.0004 | d0 -199.6±4.0 / -36.6±12.6 / -76.8±21.6; z0 +0.3±0.4 / -0.8±0.4 / -0.5±0.9 |
| net_next_s6000_dist0.5_OT | float | d0 +0.0494 ± 0.0019 *; z0 -0.0159 ± 0.0050 * | +0.0021 ± 0.0004 * | d0 -204.3±4.2 / -32.7±11.8 / -64.5±21.0; z0 -0.4±1.0 / -2.0±1.2 / +0.3±2.0 |
| net_next_s6000_dist0.5_OT | qat8 | d0 +0.0477 ± 0.0020 *; z0 -0.0170 ± 0.0051 * | +0.0021 ± 0.0004 * | d0 -209.6±4.0 / -34.3±12.4 / -75.6±21.3; z0 -0.6±1.1 / -2.3±1.4 / +0.4±2.3 |
| net_next_s6000_dist0.5_OT | qat6 | d0 +0.0325 ± 0.0016 *; z0 -0.0231 ± 0.0047 * | +0.0017 ± 0.0004 * | d0 -207.6±4.1 / -34.7±12.8 / -79.2±20.9; z0 -0.7±1.1 / -1.9±1.4 / +0.5±2.4 |
| net_next_s1500_dist0.5_flat_OT | float | d0 +0.0329 ± 0.0019 *; z0 -0.0263 ± 0.0048 * | +0.0001 ± 0.0004 | d0 -15.5±1.0 / -7.7±3.9 / -6.9±5.7; z0 -0.5±0.6 / -0.8±0.7 / +1.1±0.9 |
| net_next_s1500_dist0.5_flat_OT | qat8 | d0 +0.0312 ± 0.0017 *; z0 -0.0271 ± 0.0049 * | -0.0000 ± 0.0004 | d0 -28.8±1.3 / -11.3±5.0 / -21.2±8.0; z0 -0.8±0.6 / -0.8±0.8 / +1.3±1.0 |
| net_next_s1500_dist0.5_flat_OT | qat6 | d0 +0.0160 ± 0.0029 *; z0 -0.0327 ± 0.0052 * | -0.0002 ± 0.0004 | d0 -26.2±1.2 / -11.3±4.9 / -18.5±7.9; z0 -0.7±0.7 / -0.6±0.8 / +0.9±1.0 |
| net_ideal_s1500_dist0.5_OT | float | d0 +0.0222 ± 0.0022 *; z0 -0.0334 ± 0.0050 *; tanL -0.0101 ± 0.0063; 1/R +0.0080 ± 0.0035 *; φ0 +0.0159 ± 0.0033 * | -0.0016 ± 0.0005 * | - |
| net_ideal_s1500_dist0.5_OT | qat8 | d0 +0.0228 ± 0.0023 *; z0 -0.0325 ± 0.0051 *; tanL -0.0084 ± 0.0063; 1/R +0.0081 ± 0.0035 *; φ0 +0.0172 ± 0.0033 * | -0.0015 ± 0.0005 * | - |
| net_ideal_s1500_dist0.5_OT | qat6 | d0 +0.0032 ± 0.0050; z0 -0.0333 ± 0.0055 *; tanL -0.0054 ± 0.0055; 1/R +0.0077 ± 0.0061; φ0 +0.0098 ± 0.0034 * | -0.0028 ± 0.0004 * | - |
| net_ideal_s3000_dist0.5_OT | float | d0 +0.0374 ± 0.0015 *; z0 -0.0077 ± 0.0049; tanL +0.0094 ± 0.0059; 1/R +0.0170 ± 0.0055 *; φ0 +0.0339 ± 0.0033 * | +0.0005 ± 0.0004 | - |
| net_ideal_s3000_dist0.5_OT | qat8 | d0 +0.0365 ± 0.0016 *; z0 -0.0065 ± 0.0047; tanL +0.0110 ± 0.0062; 1/R +0.0169 ± 0.0057 *; φ0 +0.0340 ± 0.0035 * | +0.0005 ± 0.0004 | - |
| net_ideal_s3000_dist0.5_OT | qat6 | d0 +0.0257 ± 0.0025 *; z0 -0.0076 ± 0.0046; tanL +0.0047 ± 0.0053; 1/R +0.0163 ± 0.0064 *; φ0 +0.0232 ± 0.0036 * | +0.0004 ± 0.0004 | - |
| net_ideal_s6000_dist0.5_OT | float | d0 +0.0437 ± 0.0015 *; z0 -0.0074 ± 0.0046; tanL +0.0083 ± 0.0066; 1/R +0.0148 ± 0.0045 *; φ0 +0.0390 ± 0.0038 * | +0.0017 ± 0.0004 * | - |
| net_ideal_s6000_dist0.5_OT | qat8 | d0 +0.0431 ± 0.0014 *; z0 -0.0079 ± 0.0047; tanL +0.0067 ± 0.0067; 1/R +0.0143 ± 0.0045 *; φ0 +0.0395 ± 0.0040 * | +0.0017 ± 0.0004 * | - |
| net_ideal_s6000_dist0.5_OT | qat6 | d0 +0.0297 ± 0.0026 *; z0 -0.0108 ± 0.0047 *; tanL +0.0077 ± 0.0062; 1/R +0.0137 ± 0.0058 *; φ0 +0.0299 ± 0.0039 * | +0.0015 ± 0.0004 * | - |
| net_stretch_s1500_dist0.5_OT | float | d0 +0.0191 ± 0.0017 *; z0 -0.0414 ± 0.0070 *; tanL -0.0131 ± 0.0065 *; 1/R +0.0149 ± 0.0047 *; φ0 +0.0107 ± 0.0033 * | -0.0024 ± 0.0005 * | d0 -80.3±2.6 / -28.5±7.6 / -75.5±13.5; z0 -0.3±1.5 / -3.0±1.9 / -2.1±3.3; tanL +0.1±0.3 / -0.1±0.5 / -0.6±1.1; 1/R -26.7±0.5 / -11.1±1.6 / -23.2±2.7; φ0 -111.3±6.9 / -44.4±20.8 / -139.2±38.7 |
| net_stretch_s1500_dist0.5_OT | qat8 | d0 +0.0174 ± 0.0021 *; z0 -0.0427 ± 0.0070 *; tanL -0.0146 ± 0.0067 *; 1/R +0.0141 ± 0.0047 *; φ0 +0.0110 ± 0.0033 * | -0.0022 ± 0.0005 * | d0 -95.8±2.9 / -27.9±8.2 / -88.1±14.9; z0 +0.1±1.6 / -3.3±2.0 / -2.2±3.5; tanL +0.3±0.4 / -0.0±0.6 / -0.3±1.2; 1/R -26.7±0.5 / -10.7±1.6 / -22.4±2.7; φ0 -132.0±7.2 / -54.9±22.6 / -167.3±42.9 |
| net_stretch_s1500_dist0.5_OT | qat6 | d0 +0.0053 ± 0.0046; z0 -0.0441 ± 0.0062 *; tanL -0.0162 ± 0.0065 *; 1/R +0.0090 ± 0.0064; φ0 +0.0014 ± 0.0034 | -0.0030 ± 0.0005 * | d0 -94.7±3.0 / -29.8±7.9 / -86.7±14.7; z0 -0.3±1.6 / -3.4±2.2 / -2.7±3.7; tanL +0.0±0.3 / -0.0±0.5 / -0.7±1.1; 1/R -26.6±0.5 / -10.6±1.7 / -21.5±2.6; φ0 -130.3±6.9 / -54.8±21.9 / -161.9±42.4 |
| net_stretch_s3000_dist0.5_OT | float | d0 +0.0302 ± 0.0016 *; z0 -0.0233 ± 0.0051 *; tanL -0.0006 ± 0.0056; 1/R +0.0187 ± 0.0048 *; φ0 +0.0270 ± 0.0038 * | +0.0000 ± 0.0004 | d0 -139.3±3.9 / -37.1±10.1 / -112.0±17.5; z0 +1.0±2.1 / -5.2±3.2 / -6.1±5.5; tanL +0.5±0.5 / -0.5±1.0 / -0.5±1.9; 1/R -27.0±0.5 / -11.6±1.7 / -23.3±2.7; φ0 -277.2±10.6 / -98.8±34.7 / -332.2±63.0 |
| net_stretch_s3000_dist0.5_OT | qat8 | d0 +0.0290 ± 0.0017 *; z0 -0.0228 ± 0.0049 *; tanL -0.0004 ± 0.0060; 1/R +0.0181 ± 0.0050 *; φ0 +0.0261 ± 0.0036 * | -0.0001 ± 0.0004 | d0 -155.5±4.1 / -39.4±10.8 / -108.8±18.9; z0 +0.9±2.1 / -5.6±3.2 / -5.3±5.4; tanL +0.6±0.6 / -0.5±1.2 / -0.4±2.2; 1/R -27.2±0.5 / -11.9±1.6 / -23.3±2.7; φ0 -325.6±10.9 / -95.7±34.5 / -349.0±71.3 |
| net_stretch_s3000_dist0.5_OT | qat6 | d0 +0.0100 ± 0.0035 *; z0 -0.0263 ± 0.0051 *; tanL -0.0051 ± 0.0060; 1/R +0.0143 ± 0.0065 *; φ0 +0.0090 ± 0.0034 * | -0.0016 ± 0.0005 * | d0 -154.4±3.9 / -39.5±11.0 / -106.9±18.4; z0 +0.2±2.0 / -5.5±2.9 / -4.8±5.2; tanL +0.6±0.5 / -0.8±1.1 / -0.1±1.9; 1/R -27.1±0.5 / -11.9±1.6 / -22.8±2.7; φ0 -318.4±10.5 / -99.3±34.1 / -344.0±69.6 |
| net_stretch_s6000_dist0.5_OT | float | d0 +0.0402 ± 0.0016 *; z0 -0.0104 ± 0.0042 *; tanL +0.0120 ± 0.0060; 1/R +0.0177 ± 0.0055 *; φ0 +0.0352 ± 0.0032 * | +0.0008 ± 0.0004 | d0 -170.3±4.2 / -35.7±11.9 / -98.3±20.8; z0 -0.6±2.1 / -8.2±3.4 / +1.2±5.3; tanL +0.6±0.8 / -1.0±1.5 / -1.3±2.5; 1/R -28.3±0.5 / -11.7±1.7 / -25.3±2.9; φ0 -412.0±12.0 / -112.3±38.8 / -388.8±71.9 |
| net_stretch_s6000_dist0.5_OT | qat8 | d0 +0.0393 ± 0.0020 *; z0 -0.0119 ± 0.0044 *; tanL +0.0106 ± 0.0058; 1/R +0.0178 ± 0.0055 *; φ0 +0.0353 ± 0.0034 * | +0.0008 ± 0.0004 | d0 -175.2±4.3 / -32.4±12.2 / -90.7±20.7; z0 -0.6±2.2 / -8.8±3.7 / +1.9±5.8; tanL +0.5±0.8 / -0.7±1.6 / -1.6±2.6; 1/R -28.4±0.5 / -11.6±1.7 / -25.4±3.0; φ0 -465.8±12.4 / -99.6±43.9 / -418.8±74.7 |
| net_stretch_s6000_dist0.5_OT | qat6 | d0 +0.0248 ± 0.0035 *; z0 -0.0139 ± 0.0045 *; tanL +0.0064 ± 0.0059; 1/R +0.0145 ± 0.0060 *; φ0 +0.0234 ± 0.0036 * | +0.0007 ± 0.0005 | d0 -177.0±4.2 / -35.0±12.0 / -88.9±20.8; z0 -0.8±2.3 / -9.1±4.0 / +2.0±6.0; tanL +0.5±0.8 / -1.2±1.7 / -1.9±2.7; 1/R -28.4±0.6 / -11.4±1.8 / -25.6±3.0; φ0 -459.9±12.1 / -87.6±44.4 / -411.9±74.2 |

## Costs [estimated], per copy (= per Apollo: one copy), 8 bits / 6 bits

| network | multiplications (needing a DSP) | DSP48E2 packed / unpacked (8 b) | % VU13P / Apollo (packed) | LUTs 8 b / 6 b | % VU13P (8 b) | FFs 8 b | clocks at 360 MHz |
|---|---|---|---|---|---|---|---|
| net_low_s1500_dist0.5_OT | 1,352 (991) | 567 / 991 | 4.6 / 2.3 | 26,412 / 21,180 | 1.53 | 23,944 | 33-46 |
| net_low_s3000_dist0.5_OT | 2,944 (2,149) | 1,228 / 2,149 | 10.0 / 5.0 | 53,684 / 42,430 | 3.11 | 49,320 | 35-48 |
| net_low_s6000_dist0.5_OT | 5,776 (4,299) | 2,457 / 4,299 | 20.0 / 10.0 | 102,476 / 80,440 | 5.93 | 95,128 | 36-50 |
| net_next_s1500_dist0.5_OT | 1,376 (1,015) | 580 / 1,015 | 4.7 / 2.4 | 26,844 / 21,516 | 1.55 | 24,376 | 33-46 |
| net_next_s3000_dist0.5_OT | 2,976 (2,181) | 1,247 / 2,181 | 10.1 / 5.1 | 54,260 / 42,878 | 3.14 | 49,896 | 35-48 |
| net_next_s6000_dist0.5_OT | 5,824 (4,347) | 2,484 / 4,347 | 20.2 / 10.1 | 103,340 / 81,112 | 5.98 | 95,992 | 36-50 |
| net_next_s1500_dist0.5_flat_OT | 1,376 (1,015) | 580 / 1,015 | 4.7 / 2.4 | 26,844 / 21,516 | 1.55 | 24,376 | 33-46 |
| net_ideal_s1500_dist0.5_OT | 1,388 (1,027) | 587 / 1,027 | 4.8 / 2.4 | 27,060 / 21,684 | 1.57 | 24,592 | 33-46 |
| net_ideal_s3000_dist0.5_OT | 2,992 (2,197) | 1,256 / 2,197 | 10.2 / 5.1 | 54,548 / 43,102 | 3.16 | 50,184 | 35-48 |
| net_ideal_s6000_dist0.5_OT | 5,848 (4,371) | 2,498 / 4,371 | 20.3 / 10.2 | 103,772 / 81,448 | 6.01 | 96,424 | 36-50 |
| net_stretch_s1500_dist0.5_OT | 1,448 (1,087) | 622 / 1,087 | 5.1 / 2.5 | 28,140 / 22,524 | 1.63 | 25,672 | 33-46 |
| net_stretch_s3000_dist0.5_OT | 3,072 (2,277) | 1,302 / 2,277 | 10.6 / 5.3 | 55,988 / 44,222 | 3.24 | 51,624 | 35-48 |
| net_stretch_s6000_dist0.5_OT | 5,968 (4,491) | 2,567 / 4,491 | 20.9 / 10.4 | 105,932 / 83,128 | 6.13 | 98,584 | 36-50 |

| forest | comparators | LUTs | % VU13P | FFs | clocks |
|---|---|---|---|---|---|
| clean_d3_n100_OT | 693 | 8,316 | 0.48 | 1,893 | 12 |
| clean_d3_n100_hw7_OT | 690 | 8,280 | 0.48 | 1,890 | 12 |
| clean_d4_n100_OT | 1,417 | 17,004 | 0.98 | 2,617 | 13 |
