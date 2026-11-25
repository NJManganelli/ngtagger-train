# Displacement heads per quantization scenario (second version, head level only)

2026-11-15. Stage B of the displacement-head follow-ups. Code: branch `spixbits`, `eval_refitq/spixbits/displacement_heads_q.py`
(heads), `ext_scan.py --version p3 | x3` (the per-track scans with the per-surface record), `displacement_q_run.py` (lane
driver). Numbers: `report_q_<collection>.json` beside this file. Lane job 12:08–13:54 CST (two scan workers, normal Docker
check; the first attempt of 2026-11-14 19:40 stopped on the 12 GB rule after 16 scan units, which were reused).
**No tagger runs**: the tagger gain of the first version did not survive the second (`displacement_heads_v2.md`, section 5).
SmartPixels angles are placeholders: no design conclusion is drawn; in particular the angle pulls describe the placeholder.

## What was done

- Quantization scenarios (bits for x / y / alpha / beta): "unquantized, no cluster limit", network float, 6/6/0/4, 6/6/2/2, 5/5/3/3, 4/4/4/4,
  each replayed in Python on the enlarged sample (canon_v5 TTbar files 1–3, 5, 7–10 and seven H→ττ files; files 4 and 6
  not read), prompt and extended collection, AAAA / AAAI / IAAA. The stored scans of the first pass kept no per-surface
  quantities, so these scans were run again with them (WDMac `spixbits/prompt_tracks_v3`, `spixbits/ext_v3`).
- Per quantization scenario the second version's class model was retrained on that scenario's own tracks (same classes,
  same settings, 20 trials, none failed; 72 models per collection), once with and once without per-surface inputs.
- **Per-surface inputs here are a reduced list**: the replay records, per accepted hit, the absolute pulls in x, y and of
  both angles, and the number of candidates in the window — not the signed residuals in cm of the CMSSW table. Stage A's
  list cannot be evaluated on a replayed scenario. With the reduced list the replay's "unquantized, no cluster limit" gives, AAAA prompt:
  efficiency 0.481, log loss among displaced 1.389, right class 81.8 %, against 0.472, 1.401, 81.3 % for stage A's full
  list on CMSSW's tracks: nothing is lost by the reduction.
- Read-out on the test events (215 events; prompt 38,586 matched test tracks, 35,737 produced inside 1 cm; extended 42,117
  and 37,911). The same outer-tracker tracks in every quantization scenario, so every difference from "unquantized, no cluster limit" is
  paired, with a bootstrap over events (200 replicates). "Retrained" = the scenario's own model on its tracks; "today's head
  applied" = the model trained on the replay's "unquantized, no cluster limit" applied to the scenario's inputs.

## Result

**At head level the displacement heads barely notice the quantization scenario.** Over the 15 combinations of detector
scenario and quantization scenario, change against "unquantized, no cluster limit":

| | prompt, with per-surface inputs | prompt, without | extended, with | extended, without |
|---|---|---|---|---|
| efficiency at 1 % for "beyond the first crossed surface", retrained | −0.020 … +0.018 (1 of 15 beyond 2 errors) | −0.016 … +0.015 (0) | −0.036 … +0.003 (3) | −0.017 … +0.007 (0) |
| the same, K0S pions | −0.038 … +0.032 (2) | −0.032 … +0.019 (1) | −0.040 … +0.008 (3) | −0.037 … +0.009 (1) |
| log loss among displaced tracks, retrained | −0.011 … +0.024 (0) | −0.018 … +0.052 (4) | −0.014 … +0.020 (1) | −0.014 … +0.035 (6) |
| right class among displaced, retrained | −0.009 … +0.007 (0) | −0.016 … +0.009 (1) | −0.006 … +0.004 (0) | −0.003 … +0.008 (1) |
| log loss among displaced, today's head applied | −0.033 … +0.136 (10) | −0.044 … +0.007 (6) | −0.025 … +0.068 (10) | −0.042 … −0.001 (6) |

Reading:
- **Retrained on its own tracks, a quantization scenario costs the displacement head nothing that is clearly visible**: the
  efficiency changes by at most 0.02 on the prompt collection (errors 0.01–0.02); the largest shifts are on the extended
  collection at 4/4/4/4, AAAA (−0.036 ± 0.011; K0S pions −0.040 ± 0.014). Individual entries beyond 2 errors are few and
  not ordered by bits (network float, the scenario closest to "unquantized, no cluster limit" in the track fits, has the largest prompt
  shift, −0.020 ± 0.010).
- **Saying where the track starts** (log loss, right class among displaced) is as good in every quantization scenario once
  the head is retrained: the gain from the per-surface inputs is the same in all six (log loss −0.10 to −0.14, right class
  +5 points in AAAA prompt, table below).
- **Today's head applied to another scenario's inputs is where a cost shows**: with per-surface inputs the log loss among
  displaced tracks rises in 10 of 15 combinations, up to +0.136 ± 0.013 (AAAI, 6/6/0/4) and +0.105 ± 0.016 (AAAA,
  4/4/4/4): the pulls of a quantized cluster have another scale than those the head was trained on. Without per-surface
  inputs today's head transfers unchanged (or slightly better). So a head that reads per-surface pulls has to be retrained
  with the quantization scenario; one that reads only track quantities does not.
- This is the stage where the bits were expected to act ("the per-layer residual and angle pulls are exactly where the
  bits act"). At this figure of merit they do not, visibly. Two cautions: the figure of merit (displaced against
  produced-inside-1-cm at 1 %) is the one the design review calls unable to show what per-surface inputs do; and the
  angles are placeholders, so nothing here says what real angle pulls would do.

## Tables (change against "unquantized, no cluster limit" in brackets, ± paired event bootstrap)

Prompt collection, with per-surface inputs:

| detector scenario | quantization scenario | beyond 1st surface, eff. at 1 %: retrained | today's head applied | K0S pions, retrained | beyond last boundary, retrained | log loss among displaced: retrained | today's head applied | right class among displaced: retrained |
|---|---|---|---|---|---|---|---|---|
| AAAA | unquantized, no cluster limit | 0.481 ± 0.017 | — | 0.514 ± 0.025 | 0.649 ± 0.025 | 1.389 ± 0.032 | — | 0.818 ± 0.010 |
| AAAA | network float | 0.461 (-0.020 ± 0.010) | 0.485 (+0.004 ± 0.009) | 0.476 (-0.038 ± 0.015) | 0.668 (+0.019 ± 0.012) | 1.398 (+0.008 ± 0.012) | 1.367 (-0.023 ± 0.011) | 0.821 (+0.004 ± 0.005) |
| AAAA | 6/6/0/4 | 0.481 (+0.000 ± 0.009) | 0.465 (-0.015 ± 0.009) | 0.507 (-0.008 ± 0.014) | 0.653 (+0.004 ± 0.014) | 1.407 (+0.018 ± 0.012) | 1.460 (+0.071 ± 0.012) | 0.818 (+0.000 ± 0.006) |
| AAAA | 6/6/2/2 | 0.467 (-0.014 ± 0.010) | 0.470 (-0.011 ± 0.009) | 0.490 (-0.025 ± 0.014) | 0.637 (-0.012 ± 0.013) | 1.413 (+0.024 ± 0.012) | 1.418 (+0.028 ± 0.012) | 0.814 (-0.004 ± 0.005) |
| AAAA | 5/5/3/3 | 0.473 (-0.008 ± 0.012) | 0.485 (+0.004 ± 0.011) | 0.482 (-0.032 ± 0.016) | 0.662 (+0.013 ± 0.014) | 1.402 (+0.013 ± 0.014) | 1.435 (+0.046 ± 0.014) | 0.815 (-0.002 ± 0.006) |
| AAAA | 4/4/4/4 | 0.477 (-0.004 ± 0.016) | 0.476 (-0.005 ± 0.011) | 0.503 (-0.011 ± 0.025) | 0.676 (+0.027 ± 0.013) | 1.413 (+0.023 ± 0.015) | 1.494 (+0.105 ± 0.016) | 0.809 (-0.009 ± 0.006) |
| AAAI | unquantized, no cluster limit | 0.449 ± 0.016 | — | 0.453 ± 0.029 | 0.549 ± 0.024 | 1.305 ± 0.030 | — | 0.846 ± 0.010 |
| AAAI | network float | 0.455 (+0.006 ± 0.010) | 0.454 (+0.005 ± 0.008) | 0.448 (-0.006 ± 0.015) | 0.544 (-0.006 ± 0.012) | 1.303 (-0.002 ± 0.009) | 1.276 (-0.029 ± 0.008) | 0.849 (+0.003 ± 0.004) |
| AAAI | 6/6/0/4 | 0.450 (+0.001 ± 0.013) | 0.417 (-0.031 ± 0.015) | 0.451 (-0.002 ± 0.017) | 0.557 (+0.007 ± 0.012) | 1.321 (+0.016 ± 0.012) | 1.441 (+0.136 ± 0.013) | 0.848 (+0.002 ± 0.004) |
| AAAI | 6/6/2/2 | 0.456 (+0.007 ± 0.010) | 0.456 (+0.007 ± 0.008) | 0.453 (+0.000 ± 0.015) | 0.541 (-0.008 ± 0.012) | 1.314 (+0.009 ± 0.011) | 1.302 (-0.003 ± 0.010) | 0.849 (+0.004 ± 0.005) |
| AAAI | 5/5/3/3 | 0.465 (+0.016 ± 0.013) | 0.461 (+0.013 ± 0.009) | 0.461 (+0.008 ± 0.018) | 0.549 (-0.001 ± 0.012) | 1.301 (-0.005 ± 0.012) | 1.320 (+0.015 ± 0.012) | 0.852 (+0.007 ± 0.005) |
| AAAI | 4/4/4/4 | 0.462 (+0.013 ± 0.011) | 0.460 (+0.011 ± 0.010) | 0.461 (+0.008 ± 0.017) | 0.557 (+0.007 ± 0.016) | 1.317 (+0.012 ± 0.013) | 1.364 (+0.058 ± 0.013) | 0.845 (-0.001 ± 0.005) |
| IAAA | unquantized, no cluster limit | 0.513 ± 0.021 | — | 0.504 ± 0.031 | 0.751 ± 0.024 | 1.485 ± 0.041 | — | 0.801 ± 0.013 |
| IAAA | network float | 0.512 (-0.001 ± 0.012) | 0.510 (-0.003 ± 0.010) | 0.504 (+0.000 ± 0.018) | 0.736 (-0.015 ± 0.014) | 1.474 (-0.011 ± 0.012) | 1.452 (-0.033 ± 0.011) | 0.800 (-0.002 ± 0.006) |
| IAAA | 6/6/0/4 | 0.525 (+0.012 ± 0.010) | 0.529 (+0.016 ± 0.009) | 0.536 (+0.032 ± 0.019) | 0.740 (-0.012 ± 0.014) | 1.490 (+0.005 ± 0.014) | 1.460 (-0.025 ± 0.013) | 0.800 (-0.002 ± 0.007) |
| IAAA | 6/6/2/2 | 0.530 (+0.018 ± 0.011) | 0.517 (+0.004 ± 0.008) | 0.536 (+0.032 ± 0.022) | 0.749 (-0.003 ± 0.015) | 1.501 (+0.016 ± 0.014) | 1.504 (+0.019 ± 0.013) | 0.797 (-0.005 ± 0.007) |
| IAAA | 5/5/3/3 | 0.514 (+0.001 ± 0.012) | 0.510 (-0.002 ± 0.010) | 0.499 (-0.005 ± 0.021) | 0.746 (-0.005 ± 0.016) | 1.502 (+0.017 ± 0.017) | 1.513 (+0.028 ± 0.015) | 0.797 (-0.005 ± 0.007) |
| IAAA | 4/4/4/4 | 0.522 (+0.009 ± 0.012) | 0.506 (-0.007 ± 0.011) | 0.520 (+0.016 ± 0.021) | 0.756 (+0.005 ± 0.014) | 1.491 (+0.006 ± 0.017) | 1.538 (+0.053 ± 0.017) | 0.805 (+0.004 ± 0.007) |

Prompt collection, without per-surface inputs:

| detector scenario | quantization scenario | beyond 1st surface, eff. at 1 %: retrained | today's head applied | K0S pions, retrained | beyond last boundary, retrained | log loss among displaced: retrained | today's head applied | right class among displaced: retrained |
|---|---|---|---|---|---|---|---|---|
| AAAA | unquantized, no cluster limit | 0.484 ± 0.019 | — | 0.501 ± 0.027 | 0.661 ± 0.027 | 1.495 ± 0.031 | — | 0.768 ± 0.010 |
| AAAA | network float | 0.481 (-0.004 ± 0.010) | 0.491 (+0.006 ± 0.008) | 0.482 (-0.019 ± 0.015) | 0.645 (-0.017 ± 0.013) | 1.511 (+0.015 ± 0.010) | 1.494 (-0.002 ± 0.010) | 0.767 (-0.001 ± 0.004) |
| AAAA | 6/6/0/4 | 0.480 (-0.004 ± 0.009) | 0.486 (+0.001 ± 0.010) | 0.490 (-0.011 ± 0.014) | 0.660 (-0.002 ± 0.015) | 1.525 (+0.030 ± 0.011) | 1.483 (-0.012 ± 0.011) | 0.767 (-0.001 ± 0.004) |
| AAAA | 6/6/2/2 | 0.485 (+0.001 ± 0.010) | 0.489 (+0.005 ± 0.009) | 0.501 (+0.000 ± 0.015) | 0.647 (-0.014 ± 0.013) | 1.522 (+0.027 ± 0.010) | 1.482 (-0.014 ± 0.011) | 0.760 (-0.008 ± 0.005) |
| AAAA | 5/5/3/3 | 0.473 (-0.011 ± 0.011) | 0.489 (+0.004 ± 0.011) | 0.469 (-0.032 ± 0.016) | 0.651 (-0.010 ± 0.013) | 1.524 (+0.029 ± 0.013) | 1.477 (-0.018 ± 0.013) | 0.764 (-0.004 ± 0.006) |
| AAAA | 4/4/4/4 | 0.472 (-0.012 ± 0.013) | 0.467 (-0.018 ± 0.014) | 0.472 (-0.029 ± 0.019) | 0.656 (-0.006 ± 0.015) | 1.548 (+0.052 ± 0.015) | 1.497 (+0.001 ± 0.016) | 0.752 (-0.016 ± 0.006) |
| AAAI | unquantized, no cluster limit | 0.459 ± 0.018 | — | 0.453 ± 0.031 | 0.547 ± 0.025 | 1.380 ± 0.029 | — | 0.822 ± 0.010 |
| AAAI | network float | 0.469 (+0.010 ± 0.011) | 0.468 (+0.009 ± 0.009) | 0.440 (-0.013 ± 0.016) | 0.542 (-0.005 ± 0.015) | 1.381 (+0.001 ± 0.010) | 1.361 (-0.018 ± 0.009) | 0.825 (+0.004 ± 0.005) |
| AAAI | 6/6/0/4 | 0.461 (+0.001 ± 0.008) | 0.460 (+0.001 ± 0.008) | 0.457 (+0.004 ± 0.014) | 0.555 (+0.008 ± 0.016) | 1.389 (+0.009 ± 0.011) | 1.358 (-0.022 ± 0.011) | 0.831 (+0.009 ± 0.006) |
| AAAI | 6/6/2/2 | 0.460 (+0.000 ± 0.010) | 0.457 (-0.003 ± 0.008) | 0.455 (+0.002 ± 0.014) | 0.544 (-0.004 ± 0.014) | 1.386 (+0.006 ± 0.010) | 1.348 (-0.031 ± 0.010) | 0.826 (+0.004 ± 0.005) |
| AAAI | 5/5/3/3 | 0.462 (+0.003 ± 0.011) | 0.470 (+0.011 ± 0.010) | 0.432 (-0.021 ± 0.017) | 0.552 (+0.005 ± 0.015) | 1.372 (-0.007 ± 0.012) | 1.335 (-0.044 ± 0.012) | 0.829 (+0.007 ± 0.006) |
| AAAI | 4/4/4/4 | 0.443 (-0.016 ± 0.012) | 0.469 (+0.010 ± 0.012) | 0.430 (-0.023 ± 0.019) | 0.546 (-0.001 ± 0.016) | 1.405 (+0.026 ± 0.013) | 1.341 (-0.039 ± 0.014) | 0.814 (-0.008 ± 0.006) |
| IAAA | unquantized, no cluster limit | 0.511 ± 0.018 | — | 0.496 ± 0.031 | 0.747 ± 0.022 | 1.606 ± 0.039 | — | 0.764 ± 0.013 |
| IAAA | network float | 0.515 (+0.004 ± 0.011) | 0.508 (-0.003 ± 0.009) | 0.483 (-0.013 ± 0.016) | 0.740 (-0.008 ± 0.012) | 1.588 (-0.018 ± 0.009) | 1.575 (-0.031 ± 0.008) | 0.763 (-0.001 ± 0.005) |
| IAAA | 6/6/0/4 | 0.524 (+0.013 ± 0.012) | 0.509 (-0.002 ± 0.009) | 0.507 (+0.011 ± 0.016) | 0.744 (-0.004 ± 0.011) | 1.606 (-0.001 ± 0.010) | 1.596 (-0.011 ± 0.010) | 0.758 (-0.006 ± 0.006) |
| IAAA | 6/6/2/2 | 0.527 (+0.015 ± 0.011) | 0.509 (-0.002 ± 0.011) | 0.509 (+0.013 ± 0.015) | 0.741 (-0.006 ± 0.011) | 1.629 (+0.023 ± 0.013) | 1.613 (+0.007 ± 0.011) | 0.760 (-0.004 ± 0.006) |
| IAAA | 5/5/3/3 | 0.517 (+0.006 ± 0.010) | 0.515 (+0.004 ± 0.008) | 0.496 (+0.000 ± 0.016) | 0.745 (-0.003 ± 0.012) | 1.625 (+0.019 ± 0.014) | 1.609 (+0.002 ± 0.013) | 0.755 (-0.009 ± 0.006) |
| IAAA | 4/4/4/4 | 0.524 (+0.012 ± 0.013) | 0.519 (+0.008 ± 0.010) | 0.515 (+0.019 ± 0.019) | 0.753 (+0.005 ± 0.012) | 1.620 (+0.014 ± 0.016) | 1.611 (+0.005 ± 0.016) | 0.762 (-0.002 ± 0.006) |

Prompt collection, what the per-surface inputs add within each quantization scenario (with minus without):

| detector scenario | quantization scenario | eff. at 1 %, beyond 1st surface | log loss among displaced | right class among displaced |
|---|---|---|---|---|
| AAAA | unquantized, no cluster limit | -0.004 ± 0.010 | -0.106 ± 0.011 | +0.049 ± 0.007 |
| AAAA | network float | -0.020 ± 0.012 | -0.113 ± 0.011 | +0.054 ± 0.007 |
| AAAA | 6/6/0/4 | +0.000 ± 0.008 | -0.118 ± 0.010 | +0.051 ± 0.006 |
| AAAA | 6/6/2/2 | -0.019 ± 0.010 | -0.109 ± 0.011 | +0.053 ± 0.007 |
| AAAA | 5/5/3/3 | -0.000 ± 0.011 | -0.122 ± 0.011 | +0.051 ± 0.006 |
| AAAA | 4/4/4/4 | +0.005 ± 0.013 | -0.135 ± 0.012 | +0.056 ± 0.008 |
| AAAI | unquantized, no cluster limit | -0.011 ± 0.011 | -0.074 ± 0.008 | +0.024 ± 0.006 |
| AAAI | network float | -0.014 ± 0.013 | -0.078 ± 0.010 | +0.023 ± 0.006 |
| AAAI | 6/6/0/4 | -0.011 ± 0.014 | -0.068 ± 0.009 | +0.017 ± 0.006 |
| AAAI | 6/6/2/2 | -0.004 ± 0.012 | -0.071 ± 0.009 | +0.023 ± 0.006 |
| AAAI | 5/5/3/3 | +0.003 ± 0.012 | -0.072 ± 0.011 | +0.024 ± 0.007 |
| AAAI | 4/4/4/4 | +0.019 ± 0.012 | -0.088 ± 0.011 | +0.031 ± 0.006 |
| IAAA | unquantized, no cluster limit | +0.001 ± 0.011 | -0.121 ± 0.013 | +0.037 ± 0.009 |
| IAAA | network float | -0.003 ± 0.014 | -0.114 ± 0.015 | +0.037 ± 0.010 |
| IAAA | 6/6/0/4 | +0.001 ± 0.011 | -0.115 ± 0.014 | +0.041 ± 0.010 |
| IAAA | 6/6/2/2 | +0.004 ± 0.011 | -0.128 ± 0.011 | +0.037 ± 0.009 |
| IAAA | 5/5/3/3 | -0.004 ± 0.012 | -0.123 ± 0.013 | +0.042 ± 0.009 |
| IAAA | 4/4/4/4 | -0.002 ± 0.011 | -0.129 ± 0.014 | +0.043 ± 0.011 |

Extended collection (beyond baseline), with per-surface inputs:

| detector scenario | quantization scenario | beyond 1st surface, eff. at 1 %: retrained | today's head applied | K0S pions, retrained | beyond last boundary, retrained | log loss among displaced: retrained | today's head applied | right class among displaced: retrained |
|---|---|---|---|---|---|---|---|---|
| AAAA | unquantized, no cluster limit | 0.500 ± 0.017 | — | 0.513 ± 0.025 | 0.638 ± 0.023 | 1.200 ± 0.026 | — | 0.832 ± 0.007 |
| AAAA | network float | 0.471 (-0.029 ± 0.009) | 0.486 (-0.014 ± 0.010) | 0.487 (-0.027 ± 0.012) | 0.634 (-0.004 ± 0.011) | 1.207 (+0.008 ± 0.008) | 1.191 (-0.009 ± 0.008) | 0.832 (+0.000 ± 0.004) |
| AAAA | 6/6/0/4 | 0.483 (-0.017 ± 0.011) | 0.485 (-0.015 ± 0.010) | 0.499 (-0.014 ± 0.013) | 0.659 (+0.021 ± 0.012) | 1.211 (+0.012 ± 0.009) | 1.225 (+0.025 ± 0.009) | 0.830 (-0.002 ± 0.004) |
| AAAA | 6/6/2/2 | 0.484 (-0.015 ± 0.012) | 0.496 (-0.004 ± 0.009) | 0.510 (-0.004 ± 0.013) | 0.645 (+0.007 ± 0.010) | 1.207 (+0.008 ± 0.008) | 1.217 (+0.017 ± 0.008) | 0.827 (-0.006 ± 0.004) |
| AAAA | 5/5/3/3 | 0.477 (-0.023 ± 0.011) | 0.482 (-0.017 ± 0.010) | 0.488 (-0.026 ± 0.013) | 0.657 (+0.019 ± 0.011) | 1.205 (+0.006 ± 0.010) | 1.230 (+0.030 ± 0.011) | 0.828 (-0.004 ± 0.004) |
| AAAA | 4/4/4/4 | 0.464 (-0.036 ± 0.011) | 0.480 (-0.019 ± 0.010) | 0.474 (-0.040 ± 0.014) | 0.661 (+0.024 ± 0.012) | 1.208 (+0.009 ± 0.010) | 1.267 (+0.068 ± 0.012) | 0.826 (-0.006 ± 0.005) |
| AAAI | unquantized, no cluster limit | 0.469 ± 0.016 | — | 0.464 ± 0.025 | 0.574 ± 0.016 | 1.084 ± 0.023 | — | 0.866 ± 0.007 |
| AAAI | network float | 0.455 (-0.013 ± 0.011) | 0.462 (-0.007 ± 0.009) | 0.456 (-0.008 ± 0.015) | 0.568 (-0.007 ± 0.008) | 1.084 (-0.001 ± 0.008) | 1.064 (-0.021 ± 0.007) | 0.870 (+0.004 ± 0.003) |
| AAAI | 6/6/0/4 | 0.452 (-0.017 ± 0.011) | 0.457 (-0.012 ± 0.009) | 0.450 (-0.014 ± 0.014) | 0.577 (+0.002 ± 0.009) | 1.104 (+0.020 ± 0.008) | 1.107 (+0.023 ± 0.007) | 0.868 (+0.002 ± 0.004) |
| AAAI | 6/6/2/2 | 0.469 (+0.001 ± 0.009) | 0.480 (+0.012 ± 0.008) | 0.462 (-0.001 ± 0.013) | 0.583 (+0.009 ± 0.008) | 1.087 (+0.003 ± 0.007) | 1.081 (-0.004 ± 0.007) | 0.868 (+0.001 ± 0.003) |
| AAAI | 5/5/3/3 | 0.471 (+0.002 ± 0.010) | 0.464 (-0.005 ± 0.009) | 0.464 (+0.000 ± 0.013) | 0.585 (+0.011 ± 0.009) | 1.078 (-0.007 ± 0.010) | 1.090 (+0.005 ± 0.009) | 0.870 (+0.004 ± 0.004) |
| AAAI | 4/4/4/4 | 0.470 (+0.002 ± 0.009) | 0.467 (-0.002 ± 0.008) | 0.471 (+0.008 ± 0.014) | 0.566 (-0.008 ± 0.009) | 1.079 (-0.005 ± 0.009) | 1.115 (+0.031 ± 0.010) | 0.869 (+0.003 ± 0.004) |
| IAAA | unquantized, no cluster limit | 0.528 ± 0.018 | — | 0.497 ± 0.028 | 0.717 ± 0.018 | 1.215 ± 0.030 | — | 0.840 ± 0.009 |
| IAAA | network float | 0.529 (+0.001 ± 0.009) | 0.514 (-0.014 ± 0.008) | 0.497 (+0.000 ± 0.012) | 0.727 (+0.010 ± 0.010) | 1.201 (-0.014 ± 0.007) | 1.197 (-0.018 ± 0.007) | 0.843 (+0.003 ± 0.004) |
| IAAA | 6/6/0/4 | 0.531 (+0.003 ± 0.008) | 0.524 (-0.004 ± 0.008) | 0.497 (+0.000 ± 0.012) | 0.724 (+0.007 ± 0.008) | 1.214 (-0.001 ± 0.008) | 1.190 (-0.025 ± 0.008) | 0.844 (+0.004 ± 0.004) |
| IAAA | 6/6/2/2 | 0.530 (+0.001 ± 0.008) | 0.523 (-0.005 ± 0.008) | 0.487 (-0.010 ± 0.014) | 0.714 (-0.003 ± 0.009) | 1.216 (+0.001 ± 0.008) | 1.224 (+0.009 ± 0.008) | 0.840 (+0.000 ± 0.004) |
| IAAA | 5/5/3/3 | 0.520 (-0.008 ± 0.009) | 0.515 (-0.013 ± 0.008) | 0.484 (-0.013 ± 0.013) | 0.721 (+0.004 ± 0.009) | 1.228 (+0.013 ± 0.010) | 1.231 (+0.016 ± 0.010) | 0.839 (-0.001 ± 0.004) |
| IAAA | 4/4/4/4 | 0.531 (+0.003 ± 0.009) | 0.525 (-0.003 ± 0.008) | 0.505 (+0.008 ± 0.015) | 0.727 (+0.010 ± 0.009) | 1.223 (+0.008 ± 0.011) | 1.245 (+0.030 ± 0.011) | 0.841 (+0.001 ± 0.004) |

Extended collection, without per-surface inputs:

| detector scenario | quantization scenario | beyond 1st surface, eff. at 1 %: retrained | today's head applied | K0S pions, retrained | beyond last boundary, retrained | log loss among displaced: retrained | today's head applied | right class among displaced: retrained |
|---|---|---|---|---|---|---|---|---|
| AAAA | unquantized, no cluster limit | 0.481 ± 0.020 | — | 0.485 ± 0.029 | 0.648 ± 0.018 | 1.300 ± 0.024 | — | 0.779 ± 0.009 |
| AAAA | network float | 0.473 (-0.008 ± 0.010) | 0.485 (+0.004 ± 0.010) | 0.475 (-0.010 ± 0.012) | 0.641 (-0.008 ± 0.010) | 1.313 (+0.012 ± 0.007) | 1.296 (-0.004 ± 0.007) | 0.785 (+0.007 ± 0.003) |
| AAAA | 6/6/0/4 | 0.477 (-0.005 ± 0.010) | 0.492 (+0.010 ± 0.009) | 0.481 (-0.004 ± 0.012) | 0.645 (-0.003 ± 0.009) | 1.318 (+0.018 ± 0.007) | 1.288 (-0.012 ± 0.008) | 0.783 (+0.005 ± 0.004) |
| AAAA | 6/6/2/2 | 0.474 (-0.007 ± 0.011) | 0.487 (+0.005 ± 0.010) | 0.465 (-0.020 ± 0.013) | 0.638 (-0.011 ± 0.008) | 1.320 (+0.019 ± 0.008) | 1.286 (-0.014 ± 0.008) | 0.780 (+0.002 ± 0.003) |
| AAAA | 5/5/3/3 | 0.477 (-0.004 ± 0.012) | 0.487 (+0.006 ± 0.010) | 0.465 (-0.020 ± 0.015) | 0.644 (-0.004 ± 0.009) | 1.312 (+0.012 ± 0.009) | 1.280 (-0.020 ± 0.009) | 0.781 (+0.003 ± 0.005) |
| AAAA | 4/4/4/4 | 0.464 (-0.017 ± 0.012) | 0.480 (-0.001 ± 0.011) | 0.448 (-0.037 ± 0.017) | 0.656 (+0.008 ± 0.009) | 1.335 (+0.035 ± 0.010) | 1.294 (-0.006 ± 0.011) | 0.776 (-0.002 ± 0.005) |
| AAAI | unquantized, no cluster limit | 0.455 ± 0.019 | — | 0.432 ± 0.030 | 0.584 ± 0.020 | 1.140 ± 0.023 | — | 0.846 ± 0.007 |
| AAAI | network float | 0.456 (+0.001 ± 0.011) | 0.450 (-0.005 ± 0.011) | 0.438 (+0.006 ± 0.014) | 0.572 (-0.013 ± 0.009) | 1.141 (+0.001 ± 0.007) | 1.126 (-0.014 ± 0.006) | 0.846 (+0.001 ± 0.003) |
| AAAI | 6/6/0/4 | 0.459 (+0.004 ± 0.012) | 0.457 (+0.002 ± 0.011) | 0.438 (+0.006 ± 0.016) | 0.576 (-0.009 ± 0.010) | 1.161 (+0.021 ± 0.008) | 1.127 (-0.013 ± 0.007) | 0.850 (+0.004 ± 0.004) |
| AAAI | 6/6/2/2 | 0.461 (+0.005 ± 0.011) | 0.469 (+0.014 ± 0.010) | 0.441 (+0.009 ± 0.015) | 0.589 (+0.004 ± 0.010) | 1.154 (+0.014 ± 0.008) | 1.121 (-0.019 ± 0.007) | 0.847 (+0.002 ± 0.003) |
| AAAI | 5/5/3/3 | 0.462 (+0.006 ± 0.012) | 0.459 (+0.004 ± 0.011) | 0.434 (+0.003 ± 0.016) | 0.574 (-0.010 ± 0.011) | 1.147 (+0.007 ± 0.008) | 1.103 (-0.038 ± 0.008) | 0.845 (-0.001 ± 0.004) |
| AAAI | 4/4/4/4 | 0.459 (+0.004 ± 0.012) | 0.462 (+0.006 ± 0.011) | 0.416 (-0.015 ± 0.015) | 0.575 (-0.009 ± 0.010) | 1.159 (+0.019 ± 0.009) | 1.098 (-0.042 ± 0.010) | 0.842 (-0.003 ± 0.004) |
| IAAA | unquantized, no cluster limit | 0.526 ± 0.018 | — | 0.498 ± 0.028 | 0.690 ± 0.019 | 1.350 ± 0.026 | — | 0.774 ± 0.010 |
| IAAA | network float | 0.526 (+0.000 ± 0.008) | 0.512 (-0.014 ± 0.008) | 0.490 (-0.008 ± 0.012) | 0.691 (+0.001 ± 0.008) | 1.336 (-0.014 ± 0.005) | 1.335 (-0.015 ± 0.005) | 0.782 (+0.008 ± 0.004) |
| IAAA | 6/6/0/4 | 0.529 (+0.003 ± 0.009) | 0.523 (-0.003 ± 0.008) | 0.485 (-0.013 ± 0.014) | 0.699 (+0.008 ± 0.008) | 1.352 (+0.002 ± 0.006) | 1.342 (-0.008 ± 0.006) | 0.779 (+0.005 ± 0.004) |
| IAAA | 6/6/2/2 | 0.524 (-0.002 ± 0.007) | 0.518 (-0.009 ± 0.008) | 0.488 (-0.010 ± 0.011) | 0.697 (+0.007 ± 0.008) | 1.350 (+0.001 ± 0.006) | 1.345 (-0.005 ± 0.006) | 0.780 (+0.005 ± 0.004) |
| IAAA | 5/5/3/3 | 0.526 (+0.000 ± 0.009) | 0.514 (-0.012 ± 0.009) | 0.493 (-0.005 ± 0.013) | 0.702 (+0.012 ± 0.010) | 1.359 (+0.009 ± 0.008) | 1.348 (-0.002 ± 0.008) | 0.776 (+0.002 ± 0.004) |
| IAAA | 4/4/4/4 | 0.533 (+0.007 ± 0.008) | 0.532 (+0.005 ± 0.008) | 0.505 (+0.007 ± 0.013) | 0.703 (+0.012 ± 0.009) | 1.357 (+0.008 ± 0.008) | 1.349 (-0.001 ± 0.009) | 0.773 (-0.001 ± 0.004) |

Extended collection, what the per-surface inputs add (with minus without):

| detector scenario | quantization scenario | eff. at 1 %, beyond 1st surface | log loss among displaced | right class among displaced |
|---|---|---|---|---|
| AAAA | unquantized, no cluster limit | +0.019 ± 0.011 | -0.101 ± 0.011 | +0.054 ± 0.007 |
| AAAA | network float | -0.002 ± 0.009 | -0.106 ± 0.010 | +0.047 ± 0.006 |
| AAAA | 6/6/0/4 | +0.006 ± 0.011 | -0.107 ± 0.010 | +0.047 ± 0.006 |
| AAAA | 6/6/2/2 | +0.010 ± 0.010 | -0.113 ± 0.011 | +0.046 ± 0.007 |
| AAAA | 5/5/3/3 | -0.001 ± 0.008 | -0.106 ± 0.011 | +0.047 ± 0.005 |
| AAAA | 4/4/4/4 | +0.000 ± 0.010 | -0.127 ± 0.012 | +0.050 ± 0.007 |
| AAAI | unquantized, no cluster limit | +0.013 ± 0.011 | -0.056 ± 0.007 | +0.021 ± 0.004 |
| AAAI | network float | -0.001 ± 0.009 | -0.057 ± 0.008 | +0.024 ± 0.004 |
| AAAI | 6/6/0/4 | -0.007 ± 0.009 | -0.057 ± 0.007 | +0.019 ± 0.004 |
| AAAI | 6/6/2/2 | +0.008 ± 0.007 | -0.067 ± 0.006 | +0.020 ± 0.003 |
| AAAI | 5/5/3/3 | +0.009 ± 0.010 | -0.070 ± 0.007 | +0.025 ± 0.004 |
| AAAI | 4/4/4/4 | +0.011 ± 0.009 | -0.080 ± 0.008 | +0.027 ± 0.005 |
| IAAA | unquantized, no cluster limit | +0.002 ± 0.009 | -0.134 ± 0.012 | +0.066 ± 0.007 |
| IAAA | network float | +0.003 ± 0.009 | -0.135 ± 0.012 | +0.061 ± 0.007 |
| IAAA | 6/6/0/4 | +0.002 ± 0.010 | -0.138 ± 0.014 | +0.065 ± 0.007 |
| IAAA | 6/6/2/2 | +0.005 ± 0.009 | -0.134 ± 0.012 | +0.060 ± 0.007 |
| IAAA | 5/5/3/3 | -0.006 ± 0.010 | -0.131 ± 0.011 | +0.063 ± 0.007 |
| IAAA | 4/4/4/4 | -0.002 ± 0.010 | -0.134 ± 0.014 | +0.068 ± 0.008 |

## Choices and limits

1. Reduced per-surface input list (absolute pulls only), for every scenario including the reference; see above.
2. The reference is the replay's "unquantized, no cluster limit", not CMSSW's tracks: like for like with the other scenarios.
3. One trained model per case (best of 20 trials by validation loss); the errors are event bootstraps of the test events and
   do not contain the training spread (trial-to-trial sd of the validation loss: 0.001 in the displaced window).
4. Window routing by each scenario's own fitted |d0| at 0.02 cm; tracks migrate between windows from scenario to scenario.
5. A tagger run through the parametrization could only use the heads without per-surface inputs (the parametrization does
   not emulate per-surface quantities). Not run.
