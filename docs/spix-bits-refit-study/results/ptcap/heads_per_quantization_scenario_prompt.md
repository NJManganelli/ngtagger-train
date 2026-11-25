# Track-quality heads retrained per quantization scenario — prompt collection (the baseline)

2026-11-13. The same study as `heads_per_quantization_scenario.md` (extended collection, a beyond-baseline track
scenario), repeated on the **prompt collection** (`L1TTrack` → `L1TSmartPixelsTrack`, the 5-parameter prompt fit) after
the physicist's ruling that the prompt collection is the baseline. Same recipe, same event split, same reading rules
(statistics review 3); read that file for the method. Full tables: `heads_per_quantization_scenario_prompt_tables.md`;
every number: `heads_per_quantization_scenario_prompt.json`.

## What was trained

- **Per detector scenario, on today's prompt tracks** (full sample: canon_v5 TTbar files 1–3, 5, 7–10 and seven
  H→ττ files; about 830 training events, 155,000 training tracks): AAAA, AAAI, IAAA with two windows, and IIII as
  OT-only heads (13 inputs, one window; canon_v4). 20 trials, the best kept, no failed trial.
  `scratch_local/spixbits/heads_retrained_prompt/`.
- **Per quantization scenario** (64 sub-area scenarios × 3 detector scenarios, both windows) and a five-file
  "unquantized, no cluster limit" reference, on the prompt per-track scan (`WDMac/…/spixbits/prompt_tracks_v2`; TTbar files 5, 7, 8,
  9, 10): 338 training, 40 validation, 122 test events (prompt window about 54,000 / 6,000 / 19,000 tracks; displaced
  about 10,000 / 1,000 / 3,500). 195 models, no failed trial, model files against the boosters to 1.4e-5.
  `scratch_local/spixbits/heads_retrained_per_quantization_prompt/`.
- **Windows:** the prompt collection keeps a displaced window (|d0| > 0.02 cm): 15 % of today's prompt tracks in AAAA
  and AAAI, 19 % in IAAA. Both windows are kept, as on the extended collection.
- **Enlarged sample for the first-pass quantization scenarios** (4/4/4/4, 6/6/0/4, 6/6/2/2, network float and their
  "unquantized, no cluster limit" reference): see the last section.

## Result: the same as on the extended collection

Prompt window, d0 head. Each entry: effective width W of own heads / today's (five-file) heads on the scenario's tracks /
today, in µm; G = own minus today's heads in nats per track ± total uncertainty (recalibration + retraining proper);
recovered share.

| y bits (others unquantized) | AAAA | AAAI | IAAA |
|---|---|---|---|
| 2 | 104.2 / 144.7 / 35.2; +0.328 ± 0.023 (0.324 + 0.004); 23 % | 104.4 / 152.8 / 35.6; +0.381 ± 0.047 (0.375 + 0.006); 26 % | 112.6 / 145.2 / 66.8; +0.254 ± 0.015 (0.248 + 0.006); 33 % |
| 3 | 89.6 / 110.4 / 35.1; +0.209 ± 0.012 (0.198 + 0.011); 18 % | 89.8 / 114.8 / 35.3; +0.245 ± 0.018 (0.234 + 0.011); 21 % | 102.7 / 122.5 / 66.3; +0.176 ± 0.010 (0.171 + 0.005); 29 % |
| 4 | 68.5 / 74.8 / 35.0; +0.088 ± 0.005 (0.069 + 0.019); 12 % | 69.3 / 77.5 / 35.3; +0.112 ± 0.008 (0.096 + 0.015); 14 % | 91.2 / 98.8 / 66.2; +0.080 ± 0.005 (0.077 + 0.004); 20 % |
| 5 | 51.8 / 54.1 / 35.0; +0.045 ± 0.004 (0.026 + 0.019); 10 % | 52.0 / 54.7 / 35.2; +0.051 ± 0.005 (0.038 + 0.013); 12 % | 79.3 / 81.5 / 66.2; +0.027 ± 0.003 (0.024 + 0.003); 13 % |
| 6 | 42.5 / 43.5 / 34.9; +0.025 ± 0.004 (0.012 + 0.013); 11 % | 42.6 / 43.7 / 35.2; +0.026 ± 0.005 (0.018 + 0.008); 12 % | 71.9 / 72.5 / 66.2; +0.008 ± 0.002 (0.007 + 0.001); 8 % |
| 7 | 38.0 / 38.6 / 34.9; +0.015 ± 0.003 (0.003 + 0.012); 15 % | 38.2 / 38.7 / 35.2; +0.014 ± 0.004 (0.005 + 0.009); 14 % | 68.6 / 68.8 / 66.2; +0.003 ± 0.002 (0.002 + 0.001); 8 % |
| 8 | 36.7 / 37.2 / 34.9; +0.013 ± 0.004 (0.004 + 0.010); 21 % | 36.8 / 37.3 / 35.2; +0.015 ± 0.004 (0.005 + 0.010); 25 % | 66.8 / 67.0 / 66.2; +0.003 ± 0.001 (0.000 + 0.003); 28 % |
| unquantized | 36.1 / 36.6 / 34.9; +0.013 ± 0.003 (0.004 + 0.008); 28 % | 36.2 / 36.8 / 35.2; +0.015 ± 0.004 (0.006 + 0.009); 34 % | 66.4 / 66.5 / 66.2; +0.001 ± 0.002 |

16-bit allocations, prompt window (d0 head; then z0 head as W own / today's heads / today):

| x/y/α/β | AAAA d0 | AAAI d0 | IAAA d0 | AAAA z0 | AAAI z0 | IAAA z0 |
|---|---|---|---|---|---|---|
| 4/4/4/4 | 68.5 / 70.3 / 35.0; +0.027 ± 0.003; 4 % | 69.3 / 71.5 / 35.3; +0.032 ± 0.004; 5 % | 90.9 / 94.4 / 66.3; +0.037 ± 0.004; 10 % | 138 / 155 / 103; +0.12 ± 0.06 | 153 / 174 / 115; +0.14 ± 0.07 | 239 / 243 / 188; +0.02 ± 0.02 |
| 5/5/3/3 | 51.8 / 53.4 / 34.9; +0.030 ± 0.003; 7 % | 52.0 / 53.4 / 35.2; +0.026 ± 0.003; 6 % | 79.4 / 80.4 / 66.2; +0.013 ± 0.002; 7 % | 123 / 132 / 103; +0.07 ± 0.06 | 129 / 139 / 116; +0.07 ± 0.06 | 214 / 210 / 187; −0.02 ± 0.02 |
| 6/6/2/2 | 42.5 / 43.4 / 34.9; +0.019 ± 0.004; 9 % | 42.7 / 43.6 / 35.2; +0.021 ± 0.004; 10 % | 71.8 / 72.2 / 66.2; +0.006 ± 0.002; 6 % | 111 / 112 / 104; +0.01 ± 0.06 | 116 / 118 / 117; +0.02 ± 0.06 | 194 / 196 / 187; +0.01 ± 0.02 |
| 6/6/0/4 | 42.6 / 43.6 / 34.9; +0.022 ± 0.003; 10 % | 42.8 / 43.7 / 35.2; +0.021 ± 0.004; 10 % | 71.9 / 72.3 / 66.2; +0.005 ± 0.002; 5 % | 113 / 111 / 103; −0.02 ± 0.06 | 117 / 118 / 117; +0.01 ± 0.06 | 195 / 198 / 186; +0.01 ± 0.02 |
| 8/8/0/0 | 36.8 / 37.1 / 34.9; +0.010 ± 0.023 | 37.0 / 40.0 / 35.2; +0.078 ± 0.047 | 66.8 / 66.9 / 66.2; +0.002 ± 0.003 | 111 / 111 / 105 (± 1.0) | 125 / 125 / 122 (± 1.0) | 190 / 203 / 188 (± 0.4) |

Reading (each point as on the extended collection, to within the uncertainties):
1. **The d0 head's width follows the y bits**: 35 µm today; 68.5 / 51.8 / 42.5 / 38.0 µm at 4 / 5 / 6 / 7 bits in y and
   36.1 µm with y unquantized (AAAA; AAAI the same; IAAA 66 µm today, 91 / 79 / 72 / 69). The same series, within
   0.2 µm, whether the other three outputs are at 4 bits (4/4/4/4: 68.5; up-scan 51.7 / 42.4 / 38.0) or unquantized.
2. **Retraining recovers little of it**: 4–5 % at 4/4/4/4 in AAAA and AAAI (10 % in IAAA), 8–20 % for a y-only
   quantization at 4–6 bits.
3. **Where today's heads are far off, one constant per head repairs most of it** (y at 2 bits, AAAA: 0.328 nats, of
   which 0.324 recalibration).
4. **z0 head**: gains where x is coarse (x at 2 bits: 252 µm own against 480 µm with today's heads, AAAA; slope of G
   −0.099 ± 0.004 nats per bit, claimed in all three detector scenarios); from 5 bits in x upwards nothing is
   resolved (uncertainty ± 0.06 nats in AAAA and AAAI, ± 0.02 in IAAA).
5. **An angle not sent**: today's heads on such tracks vary by up to 1.0 nats between training seeds (AAAA, AAAI; 0.4
   in IAAA), hence the ± 1.0 at 8/8/0/0 above; such a scenario needs its own or recalibrated heads.
6. **Angle bits show in neither head; the displaced window is not resolved** except where coarse y moves many prompt
   tracks into it (slope of G for the y down-scan claimed there too: −0.012 to −0.016 ± 0.003–0.005 nats per bit).
7. Claimed trends (slope beyond 3 sd): 21 of 72, all in the y and x scans. Scenarios with a gain beyond twice the
   uncertainty, prompt window: d0 head 62 / 62 / 36 of 64 (AAAA / AAAI / IAAA), z0 head 6 / 5 / 13; displaced
   window 1 / 1 / 1 and 4 / 0 / 1.
8. Clean head (information over the label entropy; no conclusion drawn, see the extended file): 4/4/4/4 own / today's
   heads / with an offset: 0.27 / 0.26 / 0.26 (AAAA), 0.28 / 0.27 / 0.28 (AAAI), 0.34 / 0.33 / 0.33 (IAAA); clean
   fraction 0.97–0.98.
9. Window migration at 4/4/4/4 (test tracks, of 22,777): prompt → displaced / back 518 / 373 (AAAA), 578 / 400 (AAAI),
   2,049 / 656 (IAAA).

The limitations and the items of the statistics review that could not be done are those of the extended file (own
heads' 20-trial mean without per-event sums; each scenario's own bending constant, range 0.011408–0.011433 GeV/cm;
no class-C share; no "bits where retraining stops mattering" rule).

## Enlarged sample for the first-pass quantization scenarios

The physicist asked why the per-quantization-scenario heads see so many fewer events (338 training events against
about 830 for the per-detector-scenario heads). The reason was only that the per-track scans cover five TTbar files.
For the quantization scenarios of the tagger step's first pass — 4/4/4/4, 6/6/0/4, 6/6/2/2, network float — and
"unquantized, no cluster limit" as their reference, the prompt per-track scan was therefore run on the further files the
per-detector-scenario heads use (canon_v5 TTbar files 1, 2, 3 and H→ττ files 1–5, 7, 8;
`WDMac/…/spixbits/prompt_tracks_v2x`), and the heads retrained on all of them with the tagger study's event split.

- **Sample:** 1,150 events = 844 training, 91 validation, 215 test (TTbar files 1 and 2 are training-only in that
  split). Prompt window 132,000 / 14,000 / 33,000 tracks (five files: 54,000 / 6,000 / 19,000); displaced 23,000 /
  2,400 / 6,000 (IAAA 38,000 / 4,000 / 9,900). 20 trials, the best kept, no failed trial; 15 models
  (`scratch_local/spixbits/heads_retrained_per_quantization_prompt_enlarged/`, shipped as
  `parametrization/prompt_v2/heads/per_quantization_enlarged/`; the five-file models are untouched).
- **Result, prompt window, on the 215 test events** (W own heads / reference heads on the scenario's tracks / today,
  µm; G = own minus reference, nats per track, with its recalibration + retraining parts):

| quantization scenario | AAAA d0 head | AAAI d0 head | IAAA d0 head | z0 head W (AAAA · AAAI · IAAA) |
|---|---|---|---|---|
| network float | 36.2 / 36.5 / 35.0; +0.009 (0.002 + 0.007) | 36.3 / 36.6 / 35.1; +0.007 (0.002 + 0.005) | 66.6 / 66.7 / 66.6; +0.002 | 113 / 114 / 112 · 117 / 117 / 116 · 188 / 187 / 187 |
| 4/4/4/4 | 68.8 / 70.6 / 35.1; +0.026 (0.004 + 0.022) | 69.4 / 71.2 / 35.2; +0.026 (0.008 + 0.018) | 91.1 / 94.4 / 66.6; +0.035 (0.032 + 0.003) | 139 / 174 / 112 · 150 / 186 / 116 · 233 / 242 / 187 |
| 6/6/0/4 | 42.6 / 43.3 / 35.0; +0.016 (0.002 + 0.014) | 42.7 / 43.3 / 35.1; +0.014 (0.004 + 0.010) | 71.9 / 72.2 / 66.6; +0.004 | 116 / 119 / 112 · 123 / 123 / 118 · 196 / 196 / 187 |
| 6/6/2/2 | 42.5 / 43.2 / 35.0; +0.015 (0.002 + 0.013) | 42.6 / 43.1 / 35.1; +0.014 (0.004 + 0.010) | 71.8 / 72.1 / 66.6; +0.004 | 115 / 118 / 112 · 120 / 121 / 116 · 193 / 194 / 187 |

  The widths and the gains are those of the five-file heads (4/4/4/4, AAAA: 68.5 / 70.3 / 35.0 µm and +0.027 there):
  **2.5 times more training events change nothing in the picture** — the loss with fewer bits is the tracks' own, and
  retraining recovers 4–5 % of it at 4/4/4/4. The trial-to-trial spread of G is 0.001–0.002 nats (five files:
  0.003–0.004). The z0 head keeps its larger gain at 4/4/4/4 (139 against 174 µm in AAAA).
- **Why files 1, 2, 3 and H→ττ were not scanned before, and whether it matters:** the scan plan fixed five TTbar
  files for cost; file 4 is the development file and file 6 the gate (both stay out). Files 1 and 2 are the cluster
  CNN's training files. A cluster with angle truth gets its emulated angle as true angle + a drawn network residual,
  so the CNN plays no role for it; a cluster without angle truth keeps the CNN stand-in's angle, which is in-sample
  on files 1 and 2. The per-detector-scenario heads have the same feature, and no head is tested on those two files.
  The scan's per-link ranges and angle-error tables were fitted on the ten TTbar files; H→ττ tracks are read with
  them.
- The parametrization stays fitted on the five scan files; the closure with these heads is in
  `parametrization/prompt_v2/README.md`.
