# Plan: the BR-GBL chain in 4 angle scenarios × 4 quantization scenarios (pre-declared)

Written 2026-11-24, 22:41-22:55 CST (clock read with `date`), **before any validation width and before any test
number of this study.** Looked at before writing: the code (chain, spixbits emulation, registry `arms.json`), and one
probe on 5 events of a TRAINING file (`scenarios/probe_frames.py`, `scenarios/logs/probe_frames.log` on WDMac):
cluster alignment, module frames, the global direction rebuilt from the local angles, what each quantization
scenario changes. No resolution of any kind was computed.

Naming (physicist's ruling of 2026-11-25, applied to labels only, on 2026-11-25; nothing else in this plan was changed after 22:55): combination sets are named by what each surface of a pair may take, with the count: "outer top, inner top, second or skip (9 combinations)" (formerly "inner 3 × 3") and "outer top, inner top" (formerly "top choice").

Names: the input tracks of everything here are `_BRGBL` (the chain's own tracks). Output folders and stored tables
carry `BRGBL`, the detector scenario, the angle scenario and the quantization scenario, e.g.
`scenarios/BRGBL_AAAA_bending-only_trunc4744/`. The angles are placeholders from a stand-in CNN (and, in the
truncated scenarios, the stand-in network's residual library): the sweep measures how the machinery depends on the
angles and the bits, not the real sensor.

## 1. Definitions

### Which angle is which (from the code and the D121 geometry; probe)

- Module frames (median |cos| with the global directions at the module origin): **barrel** local x = φ̂, local y = ẑ,
  local normal = r̂; **disc** local x = φ̂, local y = r̂, normal = ẑ.
- So the CMS local cot α = (d · x̂)/(d · n̂) is the **bending-plane angle** on barrel and discs (SmartPixels β), and
  the CMS local cot β = (d · ŷ)/(d · n̂) the **non-bending angle** (SmartPixels α), as `emulate.py` states.
- The ranker's two angle inputs (both steps, every slot):
  - **dph** = cluster direction azimuth − track direction azimuth at the cluster radius: the bending-plane input. On
    the barrel it depends on cot α only (azimuth − φ_module = atan cot α); on a disc on both (azimuth relative to the
    radial direction = atan2(cot α, cot β)).
  - **dct** = cluster direction cot θ − track tan λ: the non-bending input. Barrel: cot θ = cot β / √(1 + cot²α);
    disc: cot θ = 1 / √(cot²α + cot²β); on both mostly cot β.
- The nano's global direction is rebuilt from the local angles and the frame to 9 × 10⁻⁵ rad (azimuth) and 0.0045
  (cot θ) at the 99 % point (probe); positions to 0.2 µm (r) and 2.4 µm (z, float32).

### Angle scenarios (the whole algorithm: both ranker steps and the cluster cap)

| scenario | cot α (bending) | cot β (non-bending) | dph input | dct input | cap ranking (truncated scenarios) |
|---|---|---|---|---|---|
| both angles | measured | measured | yes | yes | pT from the bending angle |
| bending only | measured | absent | yes | removed | pT from the bending angle |
| non-bending only | absent | measured | removed | yes | three at random (cluster hash) |
| neither | absent | absent | removed | removed | three at random (cluster hash) |

- An **absent** angle is replaced by the angle of the straight line from the origin through the cluster (no
  measurement in it); the remaining input is then formed exactly as today. A **removed** input is set to a missing
  value (NaN) in every candidate, so no tree can split on it. Rankers of both steps are retrained per scenario.
- The fits (step 1 and final) use positions only, as today: no angle enters them in any scenario.
- **Cap choice (to be weighed):** a chip without the bending angle cannot rank by pT, so it keeps three at random by the
  cluster hash (`emulate` "random"). The alternative (the chip ranks by an internal bending angle it does not send)
  would keep the cap's cluster set equal across angle scenarios.

### Quantization scenarios (`arms.json` registry, emulated with `spixbits/emulate.py`: `base` + `emulate`)

| scenario (registry key) | positions (CMS local x = SmartPixels y; local y = SmartPixels x) | angles | cap |
|---|---|---|---|
| notruncfloat (`implemented_now`) | float (today) | today's CMSSW emulator angles | none |
| truncfloat (`network_float`) | float | network float: clusters with angle truth = true cot + a residual drawn from the full-MLP network library; others keep today's | 3 per 2.4 mm sub-area per event, highest pT from the bending angle |
| trunc4744 (`up_y_7b`) | local y step 150 µm, local x step 18.75 µm, per-cluster grid phase | network, 4 bits per link range (14 value codes + underflow / overflow, decoded to the code centre or the range edge) | as truncfloat |
| trunc4444 (`alloc_4444`) | both steps 150 µm | as trunc4744 | as truncfloat |

- Hashes, grid phases, network draws and cap ties are the emulation's own (the same in every scenario).
- Global positions are recomputed from the quantized local positions with the module frame; global directions from
  the scenario's local angles with the frame, oriented as the nano's direction of that cluster. **The reference
  (both angles, notruncfloat) reads the nano's own columns unchanged**, so it is the reported chain.
- An unsent cluster (cap) is in no window and is not counted as an existing own cluster (it does not exist for the
  chain). The share of own clusters the cap removes is reported.
- Not applied (they belong to the Kalman refit, not to BR-GBL): the refit's size-blind position errors and per-link
  angle-error tables. Flagged (under/overflow) angles enter as their decoded edge value; no flag input.

### Coefficient tables and errors

**Yes, the coefficient tables need per-scenario cluster errors.** They are re-derived per scenario from that
scenario's training clusters, by the unchanged code:
- the prior, the fitted measurement errors (core of the true-cluster residuals per surface, |η| and coordinate), the
  ladder-bit tables and the model-computed sets;
- the fitted errors then absorb the quantization step (about step/√12) and the cap's effect on the training sample.

Angles do not enter the fit, so scenarios with the same sent clusters get identical tables. The narrowed step-2 windows
are re-derived per scenario the same way; the OT-only windows of the occupancy study stay.

## 2. Per-scenario recipe

The same code and settings as the reported chain:
- mixed roles: training TTbar 1, 2, 3, 5, 7 + H→ττ 1, 2, 3; validation TTbar 8 + H→ττ 4; test TTbar 9, 10 + H→ττ 5;
  TTbar 4, 6 and H→ττ 7, 8 never read;
- slots 8 / 4 / 8 / 4, score threshold 0.1, price 100, broken-line step 1 and final fit (ladder bits, no disc bits).

Steps:
1. Emulation per file (all quantization scenarios at once).
2. Tables and step-1 candidates per (quantization, cap kind), angle features per angle scenario.
3. One-stage rankers (outer surfaces) and resel; broken-line step 1; own pairs and windows; step-2 candidates;
   step-2 forests; choices on validation and test.
4. Final fit: outer top, inner top, second or skip (9 combinations) at price 100; and outer top, inner top (1).

**Rankers:** 50 trees × depth 3 (the recommended selection) and 50 trees × depth 4 (best resolution), both steps the
same size.

**Trials:**
- 3 per (scenario, ranker): xgboost seeds 1, 2, 3, the same seed in both steps;
- the kept trial = the smallest **prompt z0 core of outer top, inner top, second or skip (9 combinations) on the combined validation set**; a tie goes to the
  smaller b/c-daughter d0 core;
- a trial whose validation prompt z0 is more than 5 µm from the median of the three is recorded as failed and not
  eligible;
- the test files are run for the kept trial only, once.

**Check:** trial 1 of (both angles, notruncfloat) must reproduce the reported chain's stored step-1, choices and
estimates. These exist for 50 trees × depth 4 and, from the price study, for 50 trees × depth 3. Equality is required;
a difference stops the sweep.

## 3. Metrics and what counts as significant

- Per scenario, ranker and option (outer top, inner top, second or skip (9 combinations); outer top, inner top (1)); TTbar test, H→ττ test and combined:
  - core widths of b/c-daughter d0 (H→ττ: prompt d0), prompt z0 (core and 95 % width), displaced d0, prompt d0;
  - own cluster kept on IL1, wrong IL1 offers left out, own IL1 top-ranked clusters dropped;
  - the χ² tail share; the own clusters removed by the cap.
- Paired against (both angles, notruncfloat) of the same ranker and form, on the same tracks (the same per-file tables
  give the same tracks; asserted by (file, event, track)). Event bootstrap with 200 draws.
- **Significant** = beyond 2 paired errors. **Relevant** (reported in bold, the physicist's attention) = significant
  and at least 1 µm in prompt z0 or b/c-daughter d0, or 30 µm in displaced d0.
- Track MVAs (phase 2) as the track-MVA agent's recipe defines; added when it exists.

## 4. Deviations

- **Material** (stop and ask before shipping):
  - a test file in any choice, or a test file read before its scenario's kept trial is fixed;
  - a change of the angle definitions, the quantization emulation, the trial rule or the significance rule after a
    test number is seen;
  - truth as an input (truth is used to emulate the measured angles of clusters with angle truth, as the emulation
    defines, and for labels and evaluation);
  - the reference not reproducing the reported chain.
- **Minor** (ship documented):
  - fewer than 3 trials for a scenario because of lane time (stated per scenario);
  - numerical tolerances of the rebuild checks;
  - extra report lines;
  - the stored-track format adjusted to the track-MVA agent's plan.

## 5. Stored tracks for the track-MVA agent (phase 1 output)

Per scenario and kept trial, per file (all 13 role files): `scenarios/BRGBL_AAAA_<angle>_<quant>/brgbl/<sample>_f<NN>_<ranker>.npz`.
The layout follows `track_mva_shared_network/reg_brgbl_features.py`:
- ids, run / lumi / event, ot, truth (TRUTH-ONLY), refit;
- fit estimate (outer top, inner top; outer top, inner top, second or skip), χ², coordinates, pattern, ladder code;
- chosen clusters per surface (U, V, R, Z, dct, dph, scores);
- own (TRUTH-ONLY).

Adjusted to `BRGBL_MVA_PLAN.md` when it appears.
