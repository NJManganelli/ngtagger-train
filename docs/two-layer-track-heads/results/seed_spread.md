# Seed spread of the track-quality heads: single deterministic fit against best-of-20

2026-11-21 CST. Answer to the physicist's question on choice 3 (the CMSSW heads are one deterministic fit, not the best
of 20 seeds), from trainings that already exist; no new training. Placeholder angles: numbers only, no design
conclusion. Code: ngtagger-train `twolayer-heads`, `eval_refitq/tagger_sp/seed_spread.py` (test numbers from the stored
boosters) and `seed_spread_tables.py`; outputs `/Volumes/WDMac/smartpixels_scratch/two_layer_heads/results/seed_spread_*.json`.

## Conclusions

1. **The seed spread is small against the test-sample error.** Over 102 (collection, detector scenario, window, head)
   cases of the 20-trial trainings (AAAA, AAAI, IAAA, IIAA, IIII; prompt and extended collections), the standard
   deviation of the test information across the 20 seeds is 0.12 of the test sample's event-bootstrap error (median;
   range 0.02-0.23). (measured)
2. **Best-of-20 gains nothing on the test events.** Chosen on validation and scored on test, best-of-20 minus the
   deterministic trial 0 is +0.0002 nats per track (median; range −0.020 to +0.021), 0.2 paired-bootstrap errors
   (median); 4 of 102 cases lie beyond +2 errors and 4 beyond −2. Trial 0 sits in the middle of the 20 (median rank 13
   on validation, 12 on test). (measured)
3. **A best-3 ensemble gains a little, consistently:** mean margin of the three best on validation minus trial 0: +0.0016
   nats per track (median; range −0.008 to +0.025), 1.4 paired errors (median), beyond +2 errors in 25 of 102 cases —
   mostly the clean head (11 of 17). (measured)
4. **The per-quantization-scenario trainings look the same:** test information of the five width heads summed, the 20
   trials' standard deviation is 0.002-0.017 nats; best-of-20 minus trial 0 ranges from −0.032 to +0.033, both signs.
   (measured; no ensemble and no paired bootstrap there: that recipe keeps only each training's best booster, and
   all 20 only for its "implemented now" reference)
5. **Cost:** 20 trials take 35-80 s per model set (both windows); "every scenario" (49 model sets) is under one hour
   of training, about 2.2-2.6 lane hours of replay refits for the training inputs of the quantization scenarios, and
   minutes of input caches for the nano-based sets (table 1). (training measured per set; totals estimated)
6. Reading for choice 3: on these samples, choosing one of 20 seeds is not distinguishable from the deterministic fit;
   averaging three is a small, mostly significant improvement for the clean head. This is a statement about these
   samples and placeholder angles only.

## Table 1: time and memory (measured per item; totals estimated)

| item | what | measured | peak memory | lane |
|---|---|---|---|---|
| 20 trials, six heads jointly, one detector scenario, one collection, nano inputs (notruncfloat) | XGBoost hist, depth 3, 100 rounds; the six heads are one six-output model per window, so a head has no separate time | 54-80 s for both windows (sum of the trials' fit times; prompt window 35-43 s, displaced 15-41 s); IIII, one window: 35 s | 1.0 GB for the whole job (IIAA, both collections, with its input caches) | not by memory (below 1.5 GB); it ran in the lane as a step of the chain |
| input caches for the above | track caches from the study-tier nano, 13 files | about 1 min per detector scenario and collection (part of the 2.9 min IIAA job for both collections) | inside the 1.0 GB | as above |
| 20 trials per quantization scenario, prompt collection, replay inputs | the same recipe on the replay's tracks of the enlarged sample | 59-61 s per quantization scenario (AAAA, AAAI, IAAA), 40 s (IIAA), both windows | 5.1 GB for the IIAA job with its scans | yes (the scans) |
| replay refits for those inputs | ext_scan.py p2 (five files), p2x / p2z (further files), the four quantization scenarios | about 11 min of the 14.7 min IIAA job (23:06-23:17 CST, 3 workers side by side; one file with 8 quantization scenarios: 93-102 s, with 5 or 1: 19-64 s) | 5.1 GB | yes |
| start-radius head, step 1, 5 trials | XGBoost hist, depth 4, 150 rounds; quantile and cumulative forms, one collection | 13-16 s (cumulative), 29-34 s (quantiles), IIAA | 1.7 GB for the IIAA job of both collections with its caches (4.6 min) | yes |
| start-radius head, 20 trials | the same | estimated 4 x the 5-trial time: about 3 min per detector scenario and collection | as above | yes |

Count for "every scenario": SmartPixels detector scenarios AAAA, AAAI, IAAA, IIAA, AAII, IAAI (6) x quantization scenarios
notruncfloat, truncfloat, trunc4744, trunc4444 (4) x collections prompt, extended (2) = 48 model sets, plus IIII's
outer-tracker head set (`OT/IIII/all`: no quantization scenario, one collection, one window) = **49 model sets**, 97
windows.
- Training, 20 trials each: about 49 x 1 min = **0.8 h** (estimated from the measured 35-80 s per set).
- Training inputs: replay refits for the quantization scenarios, 6 detector scenarios x 2 collections x about 11-13 min
  (IIAA lacks H->tautau files 4, 5, 7 and 8, which the others have) = **about 2.2-2.6 lane hours** (estimated from IIAA prompt). The
  per-quantization-scenario recipe exists for the prompt collection only (scans p2 / p2x on the enlarged sample); the
  extended collection's scan (v2) covers the five scan files, so an extended-collection enlarged sample is new
  work whose cost is estimated here, not measured. Nano caches for notruncfloat: about 12 x 1 min. The study-tier
  productions themselves exist.
- Start-radius head (step 1, 20 trials): about 12 x 3 min = 0.6 h (estimated). The reduced form per quantization
  scenario waits for the four-variant embedding plan's recipe (package 7).
- Lane: the replay scans (5 GB) and every job that loads the caches of several files (1-2.4 GB) go through the lane;
  the trainings alone would fit below the 1.5 GB line.

## Table 2: seed spread per head

The full per-head table (validation mean ± sd [min, max] and trial 0's rank; test trial 0 ± event bootstrap; the 20
trials' test sd; best-of-20 and best-3 ensemble minus trial 0 with paired bootstrap) follows, then the
per-quantization-scenario trials and the start-radius head.

- "Best" is chosen on the validation events (sum of the five width heads' information, the recipe's rule) and scored
  on the test events; the best-3 ensemble averages the margins of the three best on validation.
- Test events: the recipe's (TTbar files 4 and 6 left out): 215 for AAAA / AAAI / IAAA / IIII, 175 for IIAA (no
  H->tautau files 4, 5, 7, 8).

### Retrained heads from the nano columns (notruncfloat), prompt collection

Information over the constant, nats per track. Validation: 20 trials' mean ± sd [min, max], trial 0's rank (1 = best). Test: trial 0 ± event bootstrap, the 20 trials' sd; best-of-20 (chosen on validation) and the best-3 ensemble (mean margin of the three best on validation) minus trial 0 on the test events, ± paired event bootstrap.

| scenario | window | head | validation: mean ± sd [min, max], trial 0 rank | test: trial 0 ± boot | test: seed sd | best-of-20 − trial 0 | best-3 ensemble − trial 0 |
|---|---|---|---|---|---|---|---|
| IIII | all | clean | 0.0894 ± 0.0003 [0.0889, 0.0899], 14 | 0.0956 ± 0.0032 | 0.0002 | -0.0002 ± 0.0002 | +0.0002 ± 0.0001 |
| IIII | all | d0 | 0.6316 ± 0.0010 [0.6296, 0.6332], 9 | 0.7053 ± 0.0150 | 0.0010 | -0.0013 ± 0.0009 | +0.0005 ± 0.0006 |
| IIII | all | z0 | 0.6917 ± 0.0029 [0.6868, 0.6976], 19 | 0.7313 ± 0.0196 | 0.0026 | +0.0004 ± 0.0026 | +0.0024 ± 0.0028 |
| IIII | all | tanl | 0.6081 ± 0.0026 [0.6037, 0.6136], 17 | 0.6602 ± 0.0194 | 0.0017 | +0.0006 ± 0.0019 | +0.0037 ± 0.0022 |
| IIII | all | rinv | 0.6254 ± 0.0039 [0.6181, 0.6323], 7 | 0.7047 ± 0.0254 | 0.0033 | +0.0019 ± 0.0049 | +0.0054 ± 0.0039 |
| IIII | all | phi | 0.5003 ± 0.0011 [0.4983, 0.5019], 6 | 0.5642 ± 0.0157 | 0.0012 | -0.0014 ± 0.0017 | +0.0023 ± 0.0014 |
| AAAA | prompt | clean | 0.0309 ± 0.0002 [0.0304, 0.0311], 13 | 0.0369 ± 0.0020 | 0.0001 | +0.0001 ± 0.0002 | +0.0003 ± 0.0001 |
| AAAA | prompt | d0 | 0.1939 ± 0.0006 [0.1928, 0.1950], 17 | 0.1844 ± 0.0054 | 0.0006 | -0.0005 ± 0.0012 | +0.0005 ± 0.0006 |
| AAAA | prompt | z0 | 0.9138 ± 0.0117 [0.8792, 0.9284], 11 | 0.8531 ± 0.0635 | 0.0049 | -0.0029 ± 0.0072 | +0.0059 ± 0.0050 |
| AAAA | prompt | tanl | 0.6787 ± 0.0065 [0.6666, 0.6876], 3 | 0.6060 ± 0.0337 | 0.0032 | -0.0016 ± 0.0026 | +0.0048 ± 0.0018 |
| AAAA | prompt | rinv | 0.4616 ± 0.0014 [0.4580, 0.4637], 18 | 0.4564 ± 0.0060 | 0.0008 | +0.0005 ± 0.0009 | +0.0010 ± 0.0009 |
| AAAA | prompt | phi | 0.1803 ± 0.0005 [0.1791, 0.1811], 8 | 0.1641 ± 0.0062 | 0.0008 | +0.0000 ± 0.0005 | -0.0001 ± 0.0013 |
| AAAA | displaced | clean | 0.4555 ± 0.0009 [0.4534, 0.4570], 18 | 0.4613 ± 0.0069 | 0.0009 | +0.0014 ± 0.0008 | +0.0013 ± 0.0007 |
| AAAA | displaced | d0 | 1.0343 ± 0.0041 [1.0274, 1.0426], 20 | 1.0485 ± 0.0360 | 0.0045 | +0.0044 ± 0.0078 | +0.0104 ± 0.0080 |
| AAAA | displaced | z0 | 1.3030 ± 0.0091 [1.2866, 1.3214], 19 | 1.2805 ± 0.0389 | 0.0082 | +0.0049 ± 0.0086 | +0.0109 ± 0.0061 |
| AAAA | displaced | tanl | 0.5153 ± 0.0117 [0.4962, 0.5374], 14 | 0.5345 ± 0.0311 | 0.0045 | +0.0067 ± 0.0059 | +0.0068 ± 0.0046 |
| AAAA | displaced | rinv | 0.9143 ± 0.0082 [0.9040, 0.9326], 11 | 0.8729 ± 0.0603 | 0.0059 | +0.0001 ± 0.0102 | +0.0100 ± 0.0082 |
| AAAA | displaced | phi | 0.4805 ± 0.0124 [0.4515, 0.5000], 1 | 0.5322 ± 0.0314 | 0.0073 | -0.0066 ± 0.0078 | +0.0019 ± 0.0049 |
| AAAI | prompt | clean | 0.0320 ± 0.0003 [0.0315, 0.0328], 6 | 0.0413 ± 0.0021 | 0.0002 | +0.0004 ± 0.0002 | +0.0004 ± 0.0001 |
| AAAI | prompt | d0 | 0.1953 ± 0.0006 [0.1940, 0.1963], 11 | 0.1860 ± 0.0056 | 0.0008 | +0.0025 ± 0.0016 | +0.0015 ± 0.0007 |
| AAAI | prompt | z0 | 1.0189 ± 0.0055 [1.0083, 1.0315], 6 | 0.9708 ± 0.0721 | 0.0066 | +0.0068 ± 0.0085 | +0.0100 ± 0.0052 |
| AAAI | prompt | tanl | 0.6668 ± 0.0053 [0.6586, 0.6765], 3 | 0.6108 ± 0.0366 | 0.0032 | +0.0021 ± 0.0028 | +0.0064 ± 0.0022 |
| AAAI | prompt | rinv | 0.4815 ± 0.0012 [0.4796, 0.4846], 5 | 0.4713 ± 0.0067 | 0.0009 | +0.0006 ± 0.0009 | +0.0016 ± 0.0005 |
| AAAI | prompt | phi | 0.1840 ± 0.0006 [0.1827, 0.1849], 18 | 0.1633 ± 0.0062 | 0.0014 | +0.0023 ± 0.0016 | +0.0012 ± 0.0003 |
| AAAI | displaced | clean | 0.4340 ± 0.0011 [0.4318, 0.4357], 18 | 0.4361 ± 0.0067 | 0.0010 | +0.0012 ± 0.0007 | +0.0016 ± 0.0006 |
| AAAI | displaced | d0 | 0.9795 ± 0.0029 [0.9741, 0.9866], 16 | 0.9975 ± 0.0349 | 0.0031 | +0.0021 ± 0.0079 | +0.0041 ± 0.0063 |
| AAAI | displaced | z0 | 1.2264 ± 0.0055 [1.2151, 1.2337], 8 | 1.1658 ± 0.0345 | 0.0071 | -0.0036 ± 0.0082 | +0.0094 ± 0.0051 |
| AAAI | displaced | tanl | 0.4560 ± 0.0177 [0.4061, 0.4849], 3 | 0.4980 ± 0.0274 | 0.0050 | -0.0062 ± 0.0039 | +0.0008 ± 0.0032 |
| AAAI | displaced | rinv | 0.8340 ± 0.0095 [0.8168, 0.8532], 9 | 0.8436 ± 0.0658 | 0.0094 | +0.0068 ± 0.0140 | +0.0127 ± 0.0102 |
| AAAI | displaced | phi | 0.4677 ± 0.0103 [0.4472, 0.4841], 18 | 0.5175 ± 0.0296 | 0.0051 | +0.0029 ± 0.0077 | +0.0033 ± 0.0045 |
| IAAA | prompt | clean | 0.0280 ± 0.0004 [0.0275, 0.0294], 17 | 0.0310 ± 0.0020 | 0.0002 | +0.0004 ± 0.0003 | +0.0006 ± 0.0002 |
| IAAA | prompt | d0 | 0.1088 ± 0.0002 [0.1083, 0.1093], 15 | 0.1017 ± 0.0026 | 0.0003 | -0.0006 ± 0.0002 | +0.0003 ± 0.0002 |
| IAAA | prompt | z0 | 0.7464 ± 0.0055 [0.7339, 0.7559], 6 | 0.7536 ± 0.0253 | 0.0020 | +0.0001 ± 0.0026 | +0.0018 ± 0.0022 |
| IAAA | prompt | tanl | 0.6608 ± 0.0047 [0.6519, 0.6696], 17 | 0.6184 ± 0.0282 | 0.0041 | +0.0063 ± 0.0044 | +0.0073 ± 0.0052 |
| IAAA | prompt | rinv | 0.4209 ± 0.0010 [0.4186, 0.4229], 6 | 0.4058 ± 0.0066 | 0.0008 | -0.0002 ± 0.0008 | +0.0010 ± 0.0005 |
| IAAA | prompt | phi | 0.1231 ± 0.0003 [0.1227, 0.1237], 17 | 0.1136 ± 0.0032 | 0.0003 | -0.0003 ± 0.0004 | +0.0004 ± 0.0003 |
| IAAA | displaced | clean | 0.4348 ± 0.0011 [0.4331, 0.4375], 7 | 0.4404 ± 0.0062 | 0.0006 | +0.0000 ± 0.0006 | +0.0005 ± 0.0005 |
| IAAA | displaced | d0 | 1.1220 ± 0.0040 [1.1153, 1.1301], 12 | 1.1338 ± 0.0373 | 0.0019 | +0.0081 ± 0.0075 | +0.0117 ± 0.0068 |
| IAAA | displaced | z0 | 1.3351 ± 0.0153 [1.3018, 1.3630], 14 | 1.3659 ± 0.0468 | 0.0071 | -0.0004 ± 0.0073 | +0.0070 ± 0.0054 |
| IAAA | displaced | tanl | 0.3784 ± 0.0115 [0.3584, 0.4067], 18 | 0.5034 ± 0.0263 | 0.0043 | -0.0053 ± 0.0047 | -0.0013 ± 0.0038 |
| IAAA | displaced | rinv | 0.7627 ± 0.0066 [0.7501, 0.7762], 9 | 0.7543 ± 0.0943 | 0.0084 | +0.0149 ± 0.0125 | +0.0063 ± 0.0123 |
| IAAA | displaced | phi | 0.4897 ± 0.0053 [0.4823, 0.5006], 5 | 0.5292 ± 0.0297 | 0.0040 | +0.0055 ± 0.0068 | +0.0140 ± 0.0066 |
| IIAA | prompt | clean | 0.0244 ± 0.0004 [0.0239, 0.0251], 13 | 0.0301 ± 0.0022 | 0.0003 | +0.0000 ± 0.0004 | +0.0007 ± 0.0003 |
| IIAA | prompt | d0 | 0.0489 ± 0.0004 [0.0480, 0.0495], 15 | 0.0543 ± 0.0024 | 0.0002 | +0.0000 ± 0.0004 | +0.0003 ± 0.0003 |
| IIAA | prompt | z0 | 0.8928 ± 0.0032 [0.8865, 0.8977], 18 | 0.9088 ± 0.0215 | 0.0034 | -0.0020 ± 0.0031 | +0.0056 ± 0.0034 |
| IIAA | prompt | tanl | 0.6762 ± 0.0034 [0.6704, 0.6818], 19 | 0.6623 ± 0.0197 | 0.0027 | -0.0043 ± 0.0041 | -0.0005 ± 0.0025 |
| IIAA | prompt | rinv | 0.3551 ± 0.0021 [0.3506, 0.3579], 3 | 0.3457 ± 0.0102 | 0.0010 | +0.0008 ± 0.0012 | +0.0018 ± 0.0011 |
| IIAA | prompt | phi | 0.0992 ± 0.0008 [0.0974, 0.1006], 20 | 0.0926 ± 0.0042 | 0.0006 | +0.0005 ± 0.0006 | +0.0016 ± 0.0006 |
| IIAA | displaced | clean | 0.2920 ± 0.0007 [0.2906, 0.2932], 10 | 0.3148 ± 0.0072 | 0.0005 | +0.0010 ± 0.0005 | +0.0014 ± 0.0004 |
| IIAA | displaced | d0 | 0.9575 ± 0.0033 [0.9509, 0.9643], 19 | 1.0278 ± 0.0316 | 0.0031 | -0.0059 ± 0.0041 | +0.0003 ± 0.0017 |
| IIAA | displaced | z0 | 1.2654 ± 0.0078 [1.2482, 1.2782], 14 | 1.2463 ± 0.0622 | 0.0096 | +0.0131 ± 0.0074 | +0.0245 ± 0.0074 |
| IIAA | displaced | tanl | 0.4837 ± 0.0104 [0.4660, 0.5104], 2 | 0.5518 ± 0.0320 | 0.0040 | -0.0049 ± 0.0070 | +0.0006 ± 0.0051 |
| IIAA | displaced | rinv | 0.7479 ± 0.0079 [0.7338, 0.7654], 19 | 0.7937 ± 0.0602 | 0.0058 | -0.0067 ± 0.0104 | +0.0034 ± 0.0090 |
| IIAA | displaced | phi | 0.4780 ± 0.0028 [0.4732, 0.4841], 20 | 0.5532 ± 0.0273 | 0.0032 | +0.0062 ± 0.0047 | +0.0096 ± 0.0052 |

### Retrained heads from the nano columns (notruncfloat), extended collection

Information over the constant, nats per track. Validation: 20 trials' mean ± sd [min, max], trial 0's rank (1 = best). Test: trial 0 ± event bootstrap, the 20 trials' sd; best-of-20 (chosen on validation) and the best-3 ensemble (mean margin of the three best on validation) minus trial 0 on the test events, ± paired event bootstrap.

| scenario | window | head | validation: mean ± sd [min, max], trial 0 rank | test: trial 0 ± boot | test: seed sd | best-of-20 − trial 0 | best-3 ensemble − trial 0 |
|---|---|---|---|---|---|---|---|
| AAAA | prompt | clean | 0.0475 ± 0.0002 [0.0471, 0.0480], 13 | 0.0512 ± 0.0021 | 0.0002 | -0.0002 ± 0.0003 | +0.0003 ± 0.0002 |
| AAAA | prompt | d0 | 0.1922 ± 0.0006 [0.1915, 0.1932], 19 | 0.1814 ± 0.0052 | 0.0007 | +0.0001 ± 0.0007 | +0.0012 ± 0.0004 |
| AAAA | prompt | z0 | 0.8485 ± 0.0098 [0.8324, 0.8657], 11 | 0.8225 ± 0.0503 | 0.0044 | -0.0163 ± 0.0117 | -0.0043 ± 0.0074 |
| AAAA | prompt | tanl | 0.6631 ± 0.0071 [0.6528, 0.6764], 9 | 0.5981 ± 0.0306 | 0.0028 | +0.0026 ± 0.0040 | +0.0052 ± 0.0032 |
| AAAA | prompt | rinv | 0.4529 ± 0.0013 [0.4510, 0.4552], 1 | 0.4497 ± 0.0060 | 0.0011 | -0.0031 ± 0.0006 | -0.0013 ± 0.0005 |
| AAAA | prompt | phi | 0.1748 ± 0.0005 [0.1738, 0.1762], 7 | 0.1593 ± 0.0069 | 0.0010 | +0.0014 ± 0.0013 | +0.0012 ± 0.0007 |
| AAAA | displaced | clean | 0.3132 ± 0.0004 [0.3124, 0.3139], 18 | 0.3121 ± 0.0063 | 0.0002 | -0.0001 ± 0.0002 | +0.0004 ± 0.0002 |
| AAAA | displaced | d0 | 0.8623 ± 0.0049 [0.8540, 0.8738], 19 | 0.8042 ± 0.0287 | 0.0033 | +0.0004 ± 0.0046 | +0.0062 ± 0.0041 |
| AAAA | displaced | z0 | 1.1606 ± 0.0060 [1.1505, 1.1745], 14 | 1.1712 ± 0.0315 | 0.0040 | +0.0094 ± 0.0045 | +0.0120 ± 0.0038 |
| AAAA | displaced | tanl | 0.4944 ± 0.0080 [0.4836, 0.5095], 9 | 0.5054 ± 0.0197 | 0.0030 | -0.0012 ± 0.0044 | +0.0060 ± 0.0033 |
| AAAA | displaced | rinv | 0.7350 ± 0.0095 [0.7098, 0.7507], 6 | 0.7058 ± 0.0600 | 0.0122 | -0.0139 ± 0.0223 | -0.0014 ± 0.0159 |
| AAAA | displaced | phi | 0.3970 ± 0.0043 [0.3880, 0.4046], 11 | 0.3079 ± 0.0745 | 0.0132 | +0.0005 ± 0.0089 | +0.0124 ± 0.0113 |
| AAAI | prompt | clean | 0.0472 ± 0.0003 [0.0465, 0.0479], 6 | 0.0532 ± 0.0023 | 0.0002 | -0.0001 ± 0.0002 | -0.0001 ± 0.0002 |
| AAAI | prompt | d0 | 0.1913 ± 0.0006 [0.1904, 0.1923], 6 | 0.1814 ± 0.0053 | 0.0007 | -0.0012 ± 0.0006 | -0.0003 ± 0.0005 |
| AAAI | prompt | z0 | 0.9715 ± 0.0082 [0.9550, 0.9901], 20 | 0.9309 ± 0.0632 | 0.0070 | -0.0033 ± 0.0059 | -0.0028 ± 0.0050 |
| AAAI | prompt | tanl | 0.6480 ± 0.0051 [0.6397, 0.6610], 15 | 0.5974 ± 0.0323 | 0.0034 | +0.0027 ± 0.0036 | +0.0088 ± 0.0037 |
| AAAI | prompt | rinv | 0.4721 ± 0.0007 [0.4708, 0.4733], 13 | 0.4619 ± 0.0063 | 0.0007 | +0.0004 ± 0.0007 | +0.0022 ± 0.0005 |
| AAAI | prompt | phi | 0.1790 ± 0.0004 [0.1784, 0.1798], 9 | 0.1609 ± 0.0053 | 0.0012 | +0.0001 ± 0.0005 | +0.0006 ± 0.0004 |
| AAAI | displaced | clean | 0.2896 ± 0.0004 [0.2889, 0.2903], 16 | 0.2854 ± 0.0062 | 0.0003 | -0.0000 ± 0.0003 | +0.0003 ± 0.0002 |
| AAAI | displaced | d0 | 0.8036 ± 0.0068 [0.7954, 0.8210], 8 | 0.7634 ± 0.0257 | 0.0037 | +0.0011 ± 0.0034 | +0.0025 ± 0.0030 |
| AAAI | displaced | z0 | 1.0753 ± 0.0055 [1.0636, 1.0860], 20 | 1.0811 ± 0.0299 | 0.0042 | +0.0076 ± 0.0053 | +0.0173 ± 0.0046 |
| AAAI | displaced | tanl | 0.4268 ± 0.0149 [0.4035, 0.4494], 4 | 0.4763 ± 0.0198 | 0.0026 | +0.0007 ± 0.0036 | +0.0050 ± 0.0023 |
| AAAI | displaced | rinv | 0.6493 ± 0.0177 [0.6168, 0.6804], 7 | 0.7008 ± 0.0453 | 0.0095 | -0.0124 ± 0.0228 | +0.0016 ± 0.0164 |
| AAAI | displaced | phi | 0.3726 ± 0.0052 [0.3643, 0.3837], 7 | 0.3370 ± 0.0421 | 0.0082 | -0.0037 ± 0.0055 | +0.0080 ± 0.0064 |
| IAAA | prompt | clean | 0.0482 ± 0.0003 [0.0477, 0.0486], 15 | 0.0473 ± 0.0022 | 0.0002 | +0.0005 ± 0.0002 | +0.0010 ± 0.0002 |
| IAAA | prompt | d0 | 0.1071 ± 0.0003 [0.1065, 0.1076], 17 | 0.0991 ± 0.0027 | 0.0003 | +0.0002 ± 0.0003 | +0.0004 ± 0.0002 |
| IAAA | prompt | z0 | 0.6900 ± 0.0066 [0.6758, 0.7010], 18 | 0.7199 ± 0.0218 | 0.0022 | -0.0020 ± 0.0030 | +0.0029 ± 0.0023 |
| IAAA | prompt | tanl | 0.6314 ± 0.0051 [0.6247, 0.6408], 19 | 0.6148 ± 0.0246 | 0.0023 | +0.0014 ± 0.0046 | +0.0022 ± 0.0036 |
| IAAA | prompt | rinv | 0.4082 ± 0.0006 [0.4070, 0.4092], 4 | 0.3994 ± 0.0063 | 0.0006 | -0.0019 ± 0.0006 | +0.0000 ± 0.0005 |
| IAAA | prompt | phi | 0.1195 ± 0.0003 [0.1190, 0.1202], 3 | 0.1122 ± 0.0032 | 0.0003 | +0.0003 ± 0.0006 | +0.0005 ± 0.0004 |
| IAAA | displaced | clean | 0.4307 ± 0.0004 [0.4298, 0.4314], 13 | 0.4276 ± 0.0055 | 0.0003 | +0.0002 ± 0.0003 | +0.0007 ± 0.0002 |
| IAAA | displaced | d0 | 1.0009 ± 0.0025 [0.9961, 1.0067], 13 | 0.9437 ± 0.0267 | 0.0043 | +0.0051 ± 0.0051 | +0.0019 ± 0.0041 |
| IAAA | displaced | z0 | 1.2558 ± 0.0078 [1.2454, 1.2691], 11 | 1.2358 ± 0.0398 | 0.0091 | -0.0201 ± 0.0189 | -0.0050 ± 0.0083 |
| IAAA | displaced | tanl | 0.4101 ± 0.0101 [0.3827, 0.4305], 20 | 0.4655 ± 0.0206 | 0.0033 | -0.0007 ± 0.0037 | +0.0046 ± 0.0038 |
| IAAA | displaced | rinv | 0.6474 ± 0.0177 [0.6125, 0.6785], 17 | 0.6600 ± 0.0598 | 0.0105 | -0.0125 ± 0.0081 | -0.0077 ± 0.0091 |
| IAAA | displaced | phi | 0.4120 ± 0.0033 [0.4062, 0.4161], 17 | 0.3995 ± 0.0245 | 0.0044 | +0.0098 ± 0.0123 | +0.0091 ± 0.0087 |
| IIAA | prompt | clean | 0.0414 ± 0.0003 [0.0408, 0.0419], 16 | 0.0473 ± 0.0029 | 0.0003 | +0.0008 ± 0.0003 | +0.0006 ± 0.0002 |
| IIAA | prompt | d0 | 0.0489 ± 0.0003 [0.0483, 0.0495], 7 | 0.0545 ± 0.0024 | 0.0003 | -0.0000 ± 0.0002 | +0.0000 ± 0.0002 |
| IIAA | prompt | z0 | 0.8708 ± 0.0038 [0.8635, 0.8767], 17 | 0.8916 ± 0.0206 | 0.0022 | +0.0002 ± 0.0021 | +0.0025 ± 0.0019 |
| IIAA | prompt | tanl | 0.6565 ± 0.0030 [0.6503, 0.6609], 10 | 0.6535 ± 0.0180 | 0.0023 | +0.0006 ± 0.0037 | +0.0000 ± 0.0028 |
| IIAA | prompt | rinv | 0.3505 ± 0.0013 [0.3481, 0.3526], 5 | 0.3403 ± 0.0103 | 0.0012 | -0.0010 ± 0.0012 | +0.0004 ± 0.0010 |
| IIAA | prompt | phi | 0.0991 ± 0.0004 [0.0985, 0.0999], 3 | 0.0909 ± 0.0043 | 0.0007 | +0.0004 ± 0.0012 | +0.0009 ± 0.0007 |
| IIAA | displaced | clean | 0.5558 ± 0.0003 [0.5553, 0.5562], 11 | 0.5477 ± 0.0035 | 0.0003 | -0.0001 ± 0.0003 | +0.0006 ± 0.0003 |
| IIAA | displaced | d0 | 0.9344 ± 0.0041 [0.9278, 0.9414], 17 | 0.9280 ± 0.0258 | 0.0032 | +0.0012 ± 0.0043 | +0.0049 ± 0.0037 |
| IIAA | displaced | z0 | 1.2155 ± 0.0051 [1.2062, 1.2250], 16 | 1.1887 ± 0.0500 | 0.0093 | +0.0211 ± 0.0135 | +0.0178 ± 0.0109 |
| IIAA | displaced | tanl | 0.4668 ± 0.0051 [0.4589, 0.4760], 20 | 0.4893 ± 0.0266 | 0.0040 | +0.0096 ± 0.0052 | +0.0090 ± 0.0046 |
| IIAA | displaced | rinv | 0.6609 ± 0.0123 [0.6382, 0.6813], 9 | 0.6984 ± 0.0536 | 0.0073 | -0.0007 ± 0.0100 | +0.0070 ± 0.0079 |
| IIAA | displaced | phi | 0.4693 ± 0.0031 [0.4636, 0.4746], 4 | 0.4932 ± 0.0212 | 0.0027 | -0.0023 ± 0.0040 | +0.0036 ± 0.0030 |

### Heads retrained per quantization scenario (prompt collection, replay inputs, enlarged sample)

Sum of the five width heads' information on the test events, nats per track: the 20 trials' mean ± sd [min, max]; trial 0; best-of-20 (chosen on validation). No booster but the best is stored, so no ensemble and no paired bootstrap here.

| scenario | quantization scenario | window | test, 20 trials: mean ± sd [min, max] | trial 0 | best-of-20 − trial 0 | seconds for 20 trials (both windows) |
|---|---|---|---|---|---|---|
| AAAA | notruncfloat | prompt | 2.2687 ± 0.0063 [2.2541, 2.2786] | 2.2693 | -0.0095 | 60 |
| AAAA | notruncfloat | displaced | 4.2678 ± 0.0151 [4.2434, 4.3004] | 4.2527 | -0.0093 | 60 |
| AAAA | truncfloat | prompt | 2.2215 ± 0.0081 [2.2076, 2.2356] | 2.2142 | +0.0088 | 61 |
| AAAA | truncfloat | displaced | 4.3219 ± 0.0090 [4.3052, 4.3393] | 4.3216 | +0.0041 | 61 |
| AAAA | trunc4744 | prompt | 2.0158 ± 0.0056 [2.0003, 2.0231] | 2.0170 | -0.0020 | 60 |
| AAAA | trunc4744 | displaced | 4.2979 ± 0.0102 [4.2773, 4.3265] | 4.2956 | -0.0021 | 60 |
| AAAA | trunc4444 | prompt | 1.8065 ± 0.0024 [1.8021, 1.8106] | 1.8073 | -0.0014 | 59 |
| AAAA | trunc4444 | displaced | 4.3722 ± 0.0132 [4.3427, 4.3965] | 4.3747 | -0.0320 | 59 |
| AAAI | notruncfloat | prompt | 2.4087 ± 0.0101 [2.3850, 2.4250] | 2.4059 | +0.0175 | 60 |
| AAAI | notruncfloat | displaced | 4.0239 ± 0.0111 [4.0066, 4.0413] | 4.0123 | +0.0151 | 60 |
| AAAI | truncfloat | prompt | 2.3674 ± 0.0059 [2.3542, 2.3779] | 2.3758 | -0.0095 | 61 |
| AAAI | truncfloat | displaced | 4.1156 ± 0.0109 [4.0936, 4.1293] | 4.1064 | +0.0123 | 61 |
| AAAI | trunc4744 | prompt | 2.1549 ± 0.0049 [2.1437, 2.1645] | 2.1521 | +0.0046 | 60 |
| AAAI | trunc4744 | displaced | 4.1098 ± 0.0119 [4.0863, 4.1357] | 4.1052 | -0.0179 | 60 |
| AAAI | trunc4444 | prompt | 1.9013 ± 0.0049 [1.8899, 1.9132] | 1.9132 | -0.0091 | 59 |
| AAAI | trunc4444 | displaced | 4.3053 ± 0.0119 [4.2809, 4.3269] | 4.3233 | -0.0252 | 59 |
| IAAA | notruncfloat | prompt | 1.9939 ± 0.0044 [1.9860, 2.0024] | 1.9952 | -0.0028 | 60 |
| IAAA | notruncfloat | displaced | 4.2956 ± 0.0143 [4.2734, 4.3220] | 4.2890 | +0.0329 | 60 |
| IAAA | truncfloat | prompt | 1.9693 ± 0.0042 [1.9597, 1.9740] | 1.9622 | +0.0079 | 61 |
| IAAA | truncfloat | displaced | 4.3124 ± 0.0125 [4.2897, 4.3391] | 4.3127 | -0.0070 | 61 |
| IAAA | trunc4744 | prompt | 1.8693 ± 0.0031 [1.8634, 1.8754] | 1.8645 | +0.0000 | 60 |
| IAAA | trunc4744 | displaced | 4.3896 ± 0.0146 [4.3702, 4.4165] | 4.3766 | +0.0234 | 60 |
| IAAA | trunc4444 | prompt | 1.7412 ± 0.0028 [1.7353, 1.7471] | 1.7401 | +0.0001 | 59 |
| IAAA | trunc4444 | displaced | 4.7191 ± 0.0140 [4.6864, 4.7452] | 4.7241 | +0.0211 | 59 |
| IIAA | notruncfloat | prompt | 2.0603 ± 0.0051 [2.0497, 2.0668] | 2.0639 | -0.0003 | 40 |
| IIAA | notruncfloat | displaced | 4.1697 ± 0.0170 [4.1359, 4.1950] | 4.1588 | +0.0085 | 40 |
| IIAA | truncfloat | prompt | 2.0677 ± 0.0043 [2.0613, 2.0776] | 2.0684 | -0.0071 | 40 |
| IIAA | truncfloat | displaced | 4.2093 ± 0.0129 [4.1942, 4.2334] | 4.2260 | -0.0229 | 40 |
| IIAA | trunc4744 | prompt | 1.8738 ± 0.0036 [1.8649, 1.8795] | 1.8772 | +0.0008 | 40 |
| IIAA | trunc4744 | displaced | 4.1919 ± 0.0134 [4.1682, 4.2165] | 4.1813 | -0.0072 | 40 |
| IIAA | trunc4444 | prompt | 1.8583 ± 0.0032 [1.8526, 1.8640] | 1.8610 | +0.0011 | 40 |
| IIAA | trunc4444 | displaced | 4.4232 ± 0.0157 [4.3840, 4.4462] | 4.4287 | -0.0032 | 40 |

### Start-radius head, step 1 (5 trials, best by validation loss)

Spread over the 5 trials against the event bootstrap of the test events, for the head's main figures (cumulative form): efficiency for "beyond the first surface" at 10 % of "0.1 cm to the first surface", and the ln r half-width at 0.1-1 cm.

| collection | scenario | efficiency: value, boot sd, trial sd | half-width 0.1-1 cm: value, boot sd, trial sd |
|---|---|---|---|
| prompt | AAAA | 0.794, 0.018, 0.014 | 2.05, 0.04, 0.01 |
| prompt | AAAI | 0.819, 0.016, 0.011 | 2.02, 0.04, 0.02 |
| prompt | IAAA | 0.813, 0.021, 0.011 | 2.23, 0.04, 0.03 |
| prompt | IIAA | 0.836, 0.022, 0.009 | 2.12, 0.08, 0.02 |
| extended | AAAA | 0.824, 0.016, 0.007 | 2.08, 0.04, 0.03 |
| extended | AAAI | 0.817, 0.019, 0.009 | 2.07, 0.04, 0.01 |
| extended | IAAA | 0.818, 0.015, 0.003 | 2.35, 0.04, 0.02 |
| extended | IIAA | 0.844, 0.015, 0.005 | 2.18, 0.08, 0.01 |

## Table 3: what is random in a trial, and what is fixed

| | trial 0 | trials 1-19 |
|---|---|---|
| boosting | XGBoost hist, depth 3, 100 rounds, learning rate 0.1, six heads jointly (lambda 0) | the same |
| row subsampling | none | 0.8 per tree (seed = trial number) |
| column sampling | none | 0.8 per node (seed = trial number) |
| seed | 0 (no effect: hist without subsampling is seed-independent) | the trial number |
| training / validation / test events | fixed: the canon split by event identity, the same for every trial | the same |
| winsorisation cap, base margins | from the training tracks, fixed | the same |
| selection | — | the best on validation (sum of the five width heads' information); a trial with a non-finite validation loss is failed (none was) |

Start-radius head: XGBoost hist, depth 4, 150 rounds, 5 trials; trial 0 without subsampling, trials 1-4 with the same
row and column subsampling (seed = trial); in the cumulative form the prompt tracks are thinned to one in four (weight 4)
with seed 1000 + trial, trial 0 included, so every trial is reproducible but trial 0's thinning differs from the
others'. The best by validation loss.

The CMSSW reference heads use trial 0's settings (no subsampling) on the training events of every canon file (TTbar
files 4 and 6 included), so they are this table's "trial 0" on a slightly larger sample.
